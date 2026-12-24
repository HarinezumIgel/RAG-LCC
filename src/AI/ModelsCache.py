# Helpers/ModelsCache.py
"""
Centralised model cache for HuggingFace embeddings, quantized
SentenceTransformers, and CrossEncoder models.

Extracted from AIHelpers so that any component can load / reuse
models without pulling in the full AIHelpers dependency graph.
"""

import os
import time
from typing import Any, Dict, List, Optional

import sentence_transformers.sentence_transformer.modules as models
import torch
from langchain_huggingface import HuggingFaceEmbeddings
from sentence_transformers import CrossEncoder, SentenceTransformer
from transformers import AutoTokenizer, PreTrainedTokenizerBase
from transformers import logging as hf_logging

from AI.VllmClients import VllmCrossEncoder, VllmEmbeddings
from Commons.DriveRootGuard import HomeShorthandPathError, require_direct_path
from Commons.Exceptions import (ConfigurationError, HFDownloaderError,
                                ModelLoadError)
from Commons.SingletonMixin import SingletonMixin
from Compliance.HFDownloader import HFDownloader
from Config.Config import Config
from Gui.Colors import ORANGE, TURQUOISE
from Gui.PrettyWriter import PrettyWriter
from Helpers.DebugHelper import DebugHelper
from Helpers.Helpers import Helpers
from Helpers.PerfLogger import PerfLogger


class ModelsCache(SingletonMixin):
    """Thread-safe singleton that owns every cached model instance.

    Public API
    ----------
    - :py:meth:`get_hf_embeddings`       – returns (cached) ``HuggingFaceEmbeddings``
    - :py:meth:`invalidate_hf_embeddings` – evicts cached embeddings
    - :py:meth:`load_quantized_model`     – returns (cached) quantized ``SentenceTransformer``
    - :py:meth:`get_cross_encoder`        – returns a ``CrossEncoder``
    - :py:meth:`truncate_texts`           – tokeniser-based text truncation
    - :py:meth:`switch2device`            – device / dtype selection
    - :py:meth:`fallback_to_cpu`          – persist GPU → CPU fallback
    """

    def __init__(
        self,
        *,
        cfg: "Config | None" = None,
        pretty: "PrettyWriter | None" = None,
        helpers: "Helpers | None" = None,
    ):
        if getattr(self, "_initialized", False):
            return
        config = cfg or Config()
        try:
            cache_dir = require_direct_path(config.get_str("_HF_HUB_CACHE"))
        except HomeShorthandPathError as exc:
            raise ConfigurationError(
                f"Invalid _HF_HUB_CACHE: {exc} Update _HF_HUB_CACHE in "
                "src/Configuration/Config_Global.py."
            ) from exc
        self._initialized = True

        # --- injected deps ---
        self.pretty: PrettyWriter = pretty or PrettyWriter()
        self.cfg: Config = config
        self.helpers: Helpers = helpers or Helpers()
        self.perf_logger: PerfLogger = PerfLogger()

        # --- caches ---
        self.hf_embeddings_cache: Dict[str, HuggingFaceEmbeddings] = {}
        self.sentence_transformer_cache: List[Dict[str, SentenceTransformer]] = []

        # --- config values used for model loading ---
        self.cache_dir: str = cache_dir
        self.chunk_size: int = self.helpers.get_chunker_max_size()
        self.hf_hub_offline: str = os.environ.get("HF_HUB_OFFLINE", "1")
        self.use_cpu: bool = self.cfg.get_bool("USE_CPU")
        self.bits: int = self.cfg.get_int("EMBEDDER_BITS", 32)
        self.lastDeviceBitSize: int = 0
        self._logged_embedding_models: set[str] = set()

    # -----------------------------------------------------------------
    # GPU → CPU fallback
    # -----------------------------------------------------------------
    def fallback_to_cpu(self, reason: str) -> None:
        """Persist a GPU → CPU fallback.

        Called by:
          - switch2device()       (CUDA probe failure)
          - get_hf_embeddings()   (CUDA OOM)
          - get_cross_encoder()   (CUDA OOM)
          - Informer._fallback_to_cpu() performs the same steps externally.
        """
        self.use_cpu = True
        self.cfg.set("USE_CPU", True, force=True)
        self.cfg.set("EMBEDDER_BITS", 32, force=True)
        self.pretty.write("W", "HF", reason, color=ORANGE)

    @staticmethod
    def _legacy_model_dir_note(include_note: bool) -> str:
        if not include_note:
            return ""
        return (
            "\nNote: existing download metadata for this model predates "
            "the 'model_dir' field. The explicit model directory will "
            "be stored again after the next successful model download."
        )

    def _resolve_model_dir_for_hint(
        self,
        *,
        downloader: HFDownloader,
        meta: Dict[str, Any],
        model_key: str,
        model_name: str,
        fallback_from_cache_dir: bool,
    ) -> tuple[str, bool]:
        """Resolve model dir for cleanup hints and detect legacy metadata."""
        model_dir = str(meta.get("model_dir", "") or "").strip()
        legacy_meta_missing_model_dir = not model_dir

        if not model_dir:
            model_dir = str(downloader.get_model_dir(model_key) or "").strip()

        if not model_dir and fallback_from_cache_dir:
            model_dir = os.path.join(
                self.cache_dir,
                f"models--{model_name.replace('/', '--')}",
            )

        return model_dir, legacy_meta_missing_model_dir

    # -----------------------------------------------------------------
    # Device selection
    # -----------------------------------------------------------------
    def switch2device(self) -> tuple[torch.device, str, torch.dtype, int]:
        """Select device for computation (CPU or CUDA), returning device info and dtype.

        Reads USE_CPU live from config so runtime changes (e.g. Informer
        fallback) are always respected regardless of call-order.
        """
        if self._vllm_endpoint_active():
            return torch.device("cpu"), "cpu", torch.float32, 0
        bits: int = self.cfg.get_int("EMBEDDER_BITS", 32)
        target_dtype: torch.dtype = self.helpers.bit_to_dtype(bits)

        use_cpu: bool = self.use_cpu or self.cfg.get_bool("USE_CPU")

        if use_cpu or not torch.cuda.is_available():
            return torch.device("cpu"), "cpu", target_dtype, 0

        if torch.cuda.device_count() == 0:
            return torch.device("cpu"), "cpu", target_dtype, -1

        try:
            torch.zeros(1, device="cuda")
        except RuntimeError:
            self.fallback_to_cpu("CUDA probe failed – falling back to CPU.")
            return torch.device("cpu"), "cpu", target_dtype, 0

        idx = torch.cuda.current_device()
        device = torch.device(f"cuda:{idx}")
        target_dtype = torch.float16

        if self.lastDeviceBitSize != bits and self.lastDeviceBitSize != 0:
            self.pretty.write(
                "I",
                "Device",
                f"Found device: {device}, Device type: cuda, Current bits: {self.lastDeviceBitSize} Target bits: {bits}, Device index: {idx}",
            )
        self.lastDeviceBitSize = bits

        return device, "cuda", target_dtype, idx

    # -----------------------------------------------------------------
    # Quantized SentenceTransformer
    # -----------------------------------------------------------------
    def load_quantized_model(
        self, model_name: str
    ) -> SentenceTransformer | VllmEmbeddings:
        """Load a quantized SentenceTransformer model, using cache if available."""
        if self._vllm_endpoint_active():
            return VllmEmbeddings(**self._vllm_client_kwargs("_ACTIVE_EMBED"))
        device, device_type, target_dtype, _ = self.switch2device()
        hf_args: Dict[str, Any] = self.helpers.get_model_args("_ACTIVE_EMBED")
        revision: str | None = hf_args.get("revision")

        cache_key: str = f"{model_name}_{revision}_{target_dtype}"
        for entry in self.sentence_transformer_cache:
            if cache_key in entry:
                return entry[cache_key]

        def _init_transformer(use_local_only: bool):
            return models.Transformer(
                model_name_or_path=model_name,
                model_kwargs={
                    "cache_dir": self.cache_dir,
                    **({"revision": revision} if revision else {}),
                    "dtype": target_dtype,
                    "local_files_only": use_local_only,
                },
                config_kwargs={
                    "local_files_only": use_local_only,
                },
                processor_kwargs={
                    "local_files_only": use_local_only,
                },
            )

        try:
            transformer = _init_transformer(True)
        except Exception as e:
            self.pretty.write(
                "W",
                "Embedder",
                f"Local load failed ({e}); requesting download via HFDownloader.",
            )
            HFDownloader().download("_MODELS._EMBED")
            hf_args = self.helpers.get_model_args("_ACTIVE_EMBED")
            revision = hf_args.get("revision")
            cache_key = f"{model_name}_{revision}_{target_dtype}"
            try:
                transformer = _init_transformer(True)
            except Exception as retry_err:
                raise ModelLoadError(
                    f"Failed to load embedding model '{model_name}'"
                ) from retry_err

        if self.bits and device_type == "cpu" and target_dtype != torch.float32:
            transformer.auto_model = torch.quantization.quantize_dynamic(  # type: ignore[reportUnknownMemberType]
                transformer.auto_model, {torch.nn.Linear}, dtype=target_dtype  # type: ignore[reportUnknownMemberType]
            )
        pooling = models.Pooling(
            embedding_dimension=transformer.get_embedding_dimension(),
            pooling_mode="cls",
        )

        # BGE-M3 / Arctic-Embed v2 use CLS pooling and expect normalized vectors.
        model = SentenceTransformer(
            modules=[transformer, pooling, models.Normalize()], device=str(device)
        )
        model.to(target_dtype).eval()

        self.sentence_transformer_cache.append({cache_key: model})
        return model

    # -----------------------------------------------------------------
    # vLLM-served embedder / cross-encoder
    # -----------------------------------------------------------------
    def _vllm_endpoint_active(self) -> bool:
        """Embedder/cross-encoder follow _ACTIVE_ENDPOINT: vllm -> vLLM, else HF."""
        return (
            str(self.cfg.get_str("_ACTIVE_ENDPOINT", "ollama")).strip().lower()
            == "vllm"
        )

    def _vllm_client_kwargs(self, active: str) -> Dict[str, Any]:
        model_args: Dict[str, Any] = self.helpers.get_model_args(active)
        # Generic _VLLM server entry, superseded by the model's "VLLM" slot.
        server: Dict[str, Any] = self.helpers.get_active_endpoint_args(active)
        # Without an own CONNECTION block the model shares the chat server; the
        # client needs its root because it appends /embeddings, /rerank or /score.
        base_url = str(server.get("BASE_URL", "")).rstrip("/")
        base_url = base_url.removesuffix("/chat/completions")
        return {
            "base_url": base_url,
            "model": str(model_args.get("MODEL") or model_args["model_name"]),
            "api_key": str(server.get("API_KEY", "")),
            "timeout": float(server.get("REQUEST_TIMEOUT", 120.0)),
            "verify_tls": server.get("VERIFY_TLS", True),
            "batch_size": int(server.get("BATCH_SIZE", 64)),
            "call_logger": self._log_vllm_call,
            "cfg": self.cfg,
            "pretty": self.pretty,
        }

    def _log_vllm_call(self, stage: str, purpose: str, model: str) -> None:
        """Show the first embedding call per model, then require component detail."""
        logged_models = self._logged_embedding_models
        level = 5500 if stage == "Encode" and model in logged_models else 3000
        if not DebugHelper.check(self.cfg, level):
            return
        self.pretty.write("I", "Call LLM", f"Stage: {stage}", color=TURQUOISE)
        self.pretty.write(
            "I",
            "Call LLM",
            f"Model: {model} prompt template: None purpose: {purpose}",
            color=TURQUOISE,
        )
        if stage == "Encode":
            logged_models.add(model)

    # -----------------------------------------------------------------
    # HuggingFace Embeddings
    # -----------------------------------------------------------------
    def get_hf_embeddings(self) -> HuggingFaceEmbeddings | VllmEmbeddings:
        """Load HuggingFace embeddings, using cache if available.

        With ``_ACTIVE_ENDPOINT = "vllm"`` a :class:`VllmEmbeddings` client is
        returned instead (same ``embed_documents`` / ``embed_query`` surface).
        """
        if self._vllm_endpoint_active():
            kwargs = self._vllm_client_kwargs("_ACTIVE_EMBED")
            self.pretty.write(
                "I",
                "vLLM",
                f"Using vLLM embeddings '{kwargs['model']}' at {kwargs['base_url']}",
            )
            return VllmEmbeddings(**kwargs)

        model_args: Dict[str, Any] = self.helpers.get_model_args("_ACTIVE_EMBED")
        model_name: str = model_args["model_name"]
        revision: str | None = model_args.get("revision")
        device, _, _, _ = self.switch2device()
        dtype: torch.dtype = self.helpers.bit_to_dtype(self.bits)

        # normalize device to stable string
        try:
            device_type = device.type
            device_index = getattr(device, "index", None)
            device_key = (
                f"{device_type}:{device_index}"
                if device_index is not None
                else device_type
            )
        except Exception:
            device_key = str(device)

        dtype_key = str(dtype)
        rev_key = revision if revision else "none"
        cache_key = f"{model_name}_{rev_key}_{device_key}_{dtype_key}"

        cached: HuggingFaceEmbeddings | None = self.hf_embeddings_cache.get(cache_key)
        if cached is not None:
            self.pretty.write(
                "I",
                "HF",
                f"Reusing cached embeddings for {model_name} rev='{revision}' device={device_key} dtype={dtype_key}",
            )
            self.perf_logger.log(
                "ModelsCache.get_hf_embeddings",
                "cache",
                f"cache hit model={model_name!r} key={cache_key}",
            )
            return cached

        self.perf_logger.log(
            "ModelsCache.get_hf_embeddings",
            "cache",
            f"start load model={model_name!r} device={device_key}",
        )
        _t0 = time.perf_counter()
        base_kwargs: dict[str, Any] = {
            "model_name": model_name,
            "cache_folder": self.cache_dir,
            "encode_kwargs": {},
        }
        local_kwargs: dict[str, Any] = {
            "device": device,
            "local_files_only": True,
            "revision": revision,
        }

        try:
            self.pretty.write(
                "I",
                "HF",
                f"Try to load {model_name} revision '{revision}' key: {cache_key} from cache.",
            )
            embeddings = HuggingFaceEmbeddings(**base_kwargs, model_kwargs=local_kwargs)
        except torch.cuda.OutOfMemoryError:
            self.fallback_to_cpu(
                f"CUDA out of memory loading {model_name} – falling back to CPU."
            )
            device = torch.device("cpu")
            dtype = self.helpers.bit_to_dtype(32)
            cpu_kwargs: dict[str, Any] = {
                "device": device,
                "local_files_only": True,
                "revision": revision,
            }
            embeddings = HuggingFaceEmbeddings(**base_kwargs, model_kwargs=cpu_kwargs)
            cache_key = f"{model_name}_{rev_key}_cpu_{str(dtype)}"
        except Exception as e:
            self.pretty.write(
                "W",
                "HuggingFace embeddings",
                f"{type(e).__name__}: {e} – requesting download via HFDownloader.",
            )
            downloader = HFDownloader()
            download_meta: Dict[str, Any] = downloader.download("_MODELS._EMBED")
            model_args = self.helpers.get_model_args("_ACTIVE_EMBED")
            revision = model_args.get("revision")
            rev_key = revision if revision else "none"
            cache_key = f"{model_name}_{rev_key}_{device_key}_{dtype_key}"
            local_kwargs["revision"] = revision
            try:
                embeddings = HuggingFaceEmbeddings(
                    **base_kwargs, model_kwargs=local_kwargs
                )
            except Exception as retry_err:
                model_dir, legacy_meta_missing_model_dir = (
                    self._resolve_model_dir_for_hint(
                        downloader=downloader,
                        meta=download_meta,
                        model_key="_MODELS._EMBED",
                        model_name=model_name,
                        fallback_from_cache_dir=False,
                    )
                )

                cleanup_hint = f"\nConsider cleaning: {model_dir}" if model_dir else ""
                legacy_hint = self._legacy_model_dir_note(legacy_meta_missing_model_dir)
                raise ModelLoadError(
                    f"Failed to load HuggingFace embeddings '{model_name}'. "
                    "Maybe the HF cache for this model is corrupted?"
                    f"{cleanup_hint}{legacy_hint}"
                ) from retry_err

        try:
            embeddings._client.to(dtype)  # type: ignore[reportPrivateUsage, reportUnknownMemberType]
        except Exception:
            self.pretty.write(
                "W",
                "HuggingFace embeddings",
                f"Failed to convert embeddings client to {dtype}; leaving as-is",
            )

        self.hf_embeddings_cache[cache_key] = embeddings
        self.perf_logger.log(
            "ModelsCache.get_hf_embeddings",
            "cache",
            f"stop  load model={model_name!r} device={device_key} elapsed={time.perf_counter() - _t0:.3f}s",
        )
        return embeddings

    def invalidate_hf_embeddings(
        self, model_name: Optional[str] = None, revision: Optional[str] = None
    ) -> None:
        """Invalidate cached embeddings. If model_name is None, clear entire cache."""
        if model_name is None:
            self.hf_embeddings_cache.clear()
            return
        keys_to_remove = [
            k
            for k in self.hf_embeddings_cache
            if k[0] == model_name and (revision is None or k[1] == (revision or ""))
        ]
        for k in keys_to_remove:
            del self.hf_embeddings_cache[k]

    # -----------------------------------------------------------------
    # CrossEncoder
    # -----------------------------------------------------------------
    def get_cross_encoder(self) -> CrossEncoder | VllmCrossEncoder:
        """Load a CrossEncoder model via HFDownloader.

        When HF_HUB_OFFLINE=1 and the model is already downloaded this is a
        fast one-JSON-read no-op.  When the model is not yet downloaded:
          - offline → raises InternetConnectionDisabledError (clear message)
          - online  → consent prompt, then downloads
        Config changes (new REVISION / hash) are detected automatically by
        download() and trigger the re-download consent prompt.
        """
        from pathlib import Path as _Path

        if self._vllm_endpoint_active():
            kwargs = self._vllm_client_kwargs("_ACTIVE_CROSS")
            self.pretty.write(
                "I",
                "vLLM",
                f"Using vLLM cross-encoder '{kwargs['model']}' at {kwargs['base_url']}",
            )
            return VllmCrossEncoder(
                **kwargs,
                api_style=str(
                    self.helpers.get_active_endpoint_args("_ACTIVE_CROSS").get(
                        "API_STYLE", "score"
                    )
                ),
            )

        args: Dict[str, Any] = self.helpers.get_model_args("_ACTIVE_CROSS")
        model_name: str = args["model_name"]

        device, _, _, _ = self.switch2device()

        self.pretty.write(
            "I",
            "HF",
            f"Try to load cross-encoder '{model_name}' revision '{args.get('revision')}' device={device} from cache.",
        )

        def _load(name_or_path: str, dev: Any) -> CrossEncoder:
            return CrossEncoder(
                model_name_or_path=name_or_path,
                device=dev,
                trust_remote_code=False,
                processor_kwargs={"use_fast": True},
                max_length=self.chunk_size,
            )

        def _load_from_meta(meta: Dict[str, Any], dev: Any) -> CrossEncoder:
            local_path: str = meta.get("local_path", "")
            if local_path and _Path(local_path).exists():
                return _load(local_path, dev)
            raise ModelLoadError(
                f"Cross-encoder '{model_name}' download metadata exists but "
                f"local_path is missing or gone: '{local_path}'"
            )

        prev_level: int = hf_logging.get_verbosity()
        hf_logging.set_verbosity_error()
        try:
            # download() is a fast no-op when revision+config hash match.
            # When offline+not-downloaded it raises InternetConnectionDisabledError.
            # When online+not-downloaded it runs the consent+download flow.
            downloader = HFDownloader()
            meta: Dict[str, Any] = {}
            try:
                meta = downloader.download("_MODELS._CROSS")
                return _load_from_meta(meta, device)
            except torch.cuda.OutOfMemoryError:
                self.fallback_to_cpu(
                    f"CUDA out of memory loading cross-encoder '{model_name}' – falling back to CPU."
                )
                meta = downloader.download("_MODELS._CROSS")
                return _load_from_meta(meta, torch.device("cpu"))
            except (HFDownloaderError, ModelLoadError):
                raise
            except Exception as err:
                model_dir, legacy_meta_missing_model_dir = (
                    self._resolve_model_dir_for_hint(
                        downloader=downloader,
                        meta=meta,
                        model_key="_MODELS._CROSS",
                        model_name=model_name,
                        fallback_from_cache_dir=True,
                    )
                )
                legacy_hint = self._legacy_model_dir_note(legacy_meta_missing_model_dir)

                raise ModelLoadError(
                    f"Failed to load cross-encoder '{model_name}'. "
                    "Maybe the HF cache for this model is corrupted?\n"
                    f"Consider deleting cache for model '{model_name}' at: {model_dir}"
                    f"{legacy_hint}"
                ) from err
        finally:
            hf_logging.set_verbosity(prev_level)

    # -----------------------------------------------------------------
    # Text truncation
    # -----------------------------------------------------------------
    def get_embedding_tokenizer(self, model_name: str) -> PreTrainedTokenizerBase:
        """Use the same tokenizer and credentials for counting and truncation."""
        model_args: Dict[str, Any] = self.helpers.get_model_args("_ACTIVE_EMBED")
        hf_api_key: str = model_args.get("hf_api_key", "")
        return AutoTokenizer.from_pretrained(  # type: ignore[reportUnknownMemberType]
            model_name,
            use_fast=True,
            cache_dir=self.cache_dir,
            token=hf_api_key or None,
        )

    def truncate_texts(
        self,
        texts: list[str],
        model_name: str,
        max_length: int,
        padding: bool = False,
    ) -> list[str]:
        """Truncate and decode texts using a tokenizer for a given model.

        The HF API token is resolved via ``get_model_args`` (per-model key,
        falling back to the global ``_HF_API_KEY`` when the per-model key is
        empty).
        """
        if not texts:
            return []
        tokenizer = self.get_embedding_tokenizer(model_name)
        enc: Any = tokenizer(  # type: ignore[reportUnknownVariableType]
            texts,
            truncation=True,
            max_length=max_length,
            padding="max_length" if padding else False,
            return_tensors=None,
        )
        return [
            tokenizer.decode(  # type: ignore[reportUnknownMemberType]
                ids, skip_special_tokens=True, clean_up_tokenization_spaces=True
            )
            for ids in enc["input_ids"]  # type: ignore[reportUnknownVariableType]
        ]
