# pyright: reportUnknownParameterType=false, reportMissingParameterType=false, reportUnknownVariableType=false, reportUnknownMemberType=false, reportArgumentType=false, reportUnknownArgumentType=false, reportPrivateUsage=false, reportAttributeAccessIssue=false, reportUnusedImport=false, reportReturnType=false
"""
Tests for ModelsCache — model lifecycle management (device selection,
caching, quantization, embedding loading, cross-encoder loading).

Uses DI + attribute injection to bypass heavy __init__ and real model
downloads.  No monkeypatching or sys.modules manipulation needed.
"""

import pytest
import sys
import os
from unittest.mock import MagicMock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

import importlib
import torch
import AI.ModelsCache as _mc_mod
from AI.ModelsCache import ModelsCache

# ---------------------------------------------------------------------------
# Stubs
# ---------------------------------------------------------------------------


def test_models_cache_rejects_home_shorthand_before_initialization():
    from Commons.Exceptions import ConfigurationError

    class ConfigStub:
        def get_str(self, key):
            return "~/hf-cache"

    cache = object.__new__(ModelsCache)
    with pytest.raises(ConfigurationError, match="Home shorthand") as caught:
        ModelsCache.__init__(cache, cfg=ConfigStub())
    assert "_HF_HUB_CACHE" in str(caught.value)
    assert "~/hf-cache" in str(caught.value)
    assert "Config_Global.py" in str(caught.value)
    assert isinstance(caught.value.__cause__, ValueError)
    assert not getattr(cache, "_initialized", False)


@pytest.mark.parametrize(
    "debug,stage,expected",
    [
        ("le 3000", "Encode", True),
        ("le 5500", "Encode", True),
        ("le 3000", "Cross-encode", True),
        ("le 2000", "Cross-encode", False),
        ("ge 2000", "Cross-encode", True),
        ("ge 5500", "Cross-encode", False),
    ],
)
def test_vllm_embedding_traces_require_component_debug(debug, stage, expected):
    mc = _build_models_cache({"DEBUG_LEVEL": debug})
    mc._log_vllm_call(stage, "test purpose", "test-model")
    assert len(mc.pretty.messages) == (2 if expected else 0)


def test_vllm_first_embedding_trace_per_model_at_level_30():
    mc = _build_models_cache({"DEBUG_LEVEL": "le 3000"})
    mc._log_vllm_call("Encode", "first", "model-a")
    mc._log_vllm_call("Encode", "repeat", "model-a")
    mc._log_vllm_call("Encode", "other model", "model-b")
    assert len(mc.pretty.messages) == 4
    mc.cfg.set("DEBUG_LEVEL", "le 5500")
    mc._log_vllm_call("Encode", "detail", "model-a")
    assert len(mc.pretty.messages) == 6


@pytest.mark.parametrize(
    "loader", ["get_hf_embeddings", "load_quantized_model", "get_cross_encoder"]
)
def test_remote_loaders_never_construct_local_models(monkeypatch, loader):
    mc = _build_models_cache({"_ACTIVE_ENDPOINT": "vllm"})
    monkeypatch.setattr(
        mc,
        "_vllm_client_kwargs",
        lambda *args: {"base_url": "http://localhost:8001/v1", "model": "remote-model"},
    )

    def forbidden(*args, **kwargs):
        pytest.fail("vLLM must not construct local models or select a GPU")

    monkeypatch.setattr(mc, "switch2device", forbidden)
    monkeypatch.setattr(_mc_mod, "SentenceTransformer", forbidden)
    monkeypatch.setattr(_mc_mod, "HuggingFaceEmbeddings", forbidden)
    monkeypatch.setattr(_mc_mod, "CrossEncoder", forbidden)
    if loader == "get_cross_encoder":
        mc.helpers.get_model_args = lambda *args, **kwargs: {}
    method = getattr(mc, loader)
    result = method("remote-model") if loader == "load_quantized_model" else method()
    assert result.model == "remote-model"


def test_remote_device_does_not_probe_cuda(monkeypatch):
    mc = _build_models_cache({"_ACTIVE_ENDPOINT": "vllm"})
    monkeypatch.setattr(torch.cuda, "is_available", lambda: pytest.fail("CUDA probe"))
    assert mc.switch2device() == (torch.device("cpu"), "cpu", torch.float32, 0)


def test_remote_embeddings_support_tensor_and_keybert_interfaces(monkeypatch):
    from AI.VllmClients import VllmEmbeddings
    from keybert.backend._utils import select_backend

    remote = VllmEmbeddings("http://localhost:8001/v1", "remote-model")
    calls = []

    def post(endpoint, payload):
        calls.append((endpoint, payload))
        return {
            "data": [
                {"index": i, "embedding": [1.0, 2.0]}
                for i in range(len(payload["input"]))
            ]
        }

    monkeypatch.setattr(remote, "_post", post)
    assert select_backend(remote) is remote
    assert remote.embed(["first", "second"]).shape == (2, 2)
    assert torch.equal(
        remote.encode("first", convert_to_tensor=True), torch.tensor([1.0, 2.0])
    )
    assert remote.encode(["first"], convert_to_tensor=True).shape == (1, 2)
    assert remote.get_sentence_embedding_dimension() == 2
    assert all(endpoint == "embeddings" for endpoint, _ in calls)


@pytest.mark.parametrize("model_name", ["bge-m3-embedder", "snowflake-embedder"])
def test_remote_keybert_serializes_candidate_batches(monkeypatch, model_name):
    from typing import cast
    import requests
    from keybert import KeyBERT
    from AI.VllmClients import VllmEmbeddings

    batches = []

    def post(url, json, headers, timeout, verify=True):
        requests.Request("POST", url, json=json, headers=headers).prepare()
        batches.append(json["input"])
        response = MagicMock()
        response.json.return_value = {
            "data": [
                {"index": i, "embedding": [1.0, float(len(text))]}
                for i, text in enumerate(json["input"])
            ]
        }
        return response

    monkeypatch.setattr(requests, "post", post)
    remote = VllmEmbeddings("http://localhost:8001/v1", model_name, batch_size=2)
    document = "hedgehogs eat insects and hedgehogs like gardens"
    document_embedding = remote.embed([document])
    model = KeyBERT(model=remote)
    first = cast(
        list[tuple[str, float]],
        model.extract_keywords(
            document,
            keyphrase_ngram_range=(1, 2),
            top_n=4,
            doc_embeddings=document_embedding,
        ),
    )
    second = model.extract_keywords(
        " ".join(keyword for keyword, _ in first),
        top_n=2,
        doc_embeddings=document_embedding,
    )
    assert first and second
    assert len(batches) > 2
    assert batches[0] == [document]
    assert all(isinstance(batch, list) and len(batch) <= 2 for batch in batches)
    assert all(isinstance(text, str) for batch in batches for text in batch)


def test_remote_keybert_propagates_request_failure(monkeypatch):
    import numpy as np
    import requests
    from AI.VllmClients import VllmEmbeddings
    from Commons.Exceptions import ModelLoadError

    def post(*args, **kwargs):
        raise requests.ConnectionError("server unavailable")

    monkeypatch.setattr(requests, "post", post)
    remote = VllmEmbeddings("http://localhost:8001/v1", "remote-model")
    with pytest.raises(ModelLoadError, match="server unavailable"):
        remote.embed(np.array(["hedgehog", "garden"]))


@pytest.mark.parametrize("verify", [False, "C:/certs/ca-bundle.pem"])
def test_remote_client_passes_tls_certificate_setting(monkeypatch, verify):
    import requests
    from AI.VllmClients import VllmEmbeddings

    captured = []
    response = MagicMock()
    response.json.return_value = {"data": []}

    def post(url, **kwargs):
        captured.append((url, kwargs))
        return response

    monkeypatch.setattr(requests, "post", post)
    remote = VllmEmbeddings(
        "https://models.example/v1", "remote-model", verify_tls=verify
    )

    remote._post("embeddings", {"model": "remote-model", "input": []})

    assert captured[0][1]["verify"] == verify


def test_remote_client_logs_tls_failure_at_level_8100(monkeypatch):
    import requests
    from AI.VllmClients import VllmEmbeddings
    from Commons.Exceptions import ModelLoadError

    cfg = StubConfig({"DEBUG_LEVEL": "is 8100"})
    pretty = MagicMock()
    failure = requests.exceptions.SSLError("handshake failed")
    post = MagicMock(side_effect=failure)
    monkeypatch.setattr(requests, "post", post)
    remote = VllmEmbeddings(
        "https://models.example/v1",
        "remote-model",
        api_key="secret",
        cfg=cfg,
        pretty=pretty,
    )
    with pytest.raises(ModelLoadError) as caught:
        remote._post("embeddings", {"input": ["private text"]})
    assert caught.value.__cause__ is failure
    output = str(pretty.write.call_args_list)
    assert "requests.exceptions.SSLError" in output
    assert "secret" not in output
    assert "private text" not in output
    assert post.call_count == 1


class StubConfig:
    """Provides the config keys ModelsCache reads."""

    def __init__(self, overrides=None):
        self._overrides = overrides or {}
        self._sets: list[tuple[str, object]] = []

    def get(self, key, default=None):
        if key in self._overrides:
            return self._overrides[key]
        mapping = {
            "_HF_HUB_CACHE": "fake_cache_dir",
            "_ACTIVE_CHROMA_EMBED_AND_RETRIEVE_PARAMS_CONFIG": "THOROUGH",
            "_ACTIVE_CHUNKER_CONFIG": "DETAILED",
            "_CHUNK_STRATEGY.DETAILED.DEFAULT": "RECURSIVE",
            "_CHUNKERS.RECURSIVE.CHUNK_SIZE": 512,
            "USE_CPU": True,
            "EMBEDDER_BITS": 32,
            "_MODELS": {
                "_EMBED": {
                    "MODEL": "test-embed-model",
                    "REVISION": "",
                    "FRIENDLY_NAME": "Test Embed",
                    "SOURCE": "test",
                },
                "_CROSS": {
                    "MODEL": "test-cross-model",
                    "REVISION": "",
                    "FRIENDLY_NAME": "Test Cross",
                    "SOURCE": "test",
                },
            },
        }
        if key in mapping:
            return mapping[key]
        if default is not None:
            return default
        return None

    def get_int(self, key, default=0):
        val = self.get(key, default)
        return int(val) if val is not None else default

    def get_str(self, key, default=""):
        val = self.get(key, default)
        return str(val) if val is not None else default

    def get_bool(self, key, default=False):
        val = self.get(key, default)
        return bool(val) if val is not None else default

    def get_float(self, key, default=0.0):
        val = self.get(key, default)
        return float(val) if val is not None else default

    def get_list(self, key, default=None):
        return self.get(key, default if default is not None else [])

    def get_dict(self, key, default=None):
        return self.get(key, default if default is not None else {})

    def set(self, key, value, force=False):
        self._sets.append((key, value))
        self._overrides[key] = value


class StubPrettyWriter:
    def __init__(self):
        self.messages: list[tuple[object, ...]] = []

    def write(self, *a, **kw):
        self.messages.append(a)
        return None


class StubHelpers:
    """Provides get_model_args and bit_to_dtype stubs."""

    def __init__(self, model_args=None, dtype=None):
        self._model_args = model_args or {
            "model_name": "test-embed-model",
            "revision": "abc123",
            "local_files_only": True,
            "friendly_name": "Test Embed",
            "source": "test",
            "hf_api_key": "",
        }
        self._dtype = dtype or torch.float32

    def get_model_args(self, what):
        if what in ("_CROSS", "_ACTIVE_CROSS"):
            return {
                "model_name": "test-cross-model",
                "revision": "def456",
                "local_files_only": True,
                "friendly_name": "Test Cross",
                "source": "test",
                "hf_api_key": "",
            }
        return dict(self._model_args)

    def get_active_endpoint_args(self, model_role=None):
        return {"BASE_URL": "http://localhost:8001/v1", "API_STYLE": "rerank"}

    def bit_to_dtype(self, bits=32):
        dtype_map = {32: torch.float32, 16: torch.float16, 8: torch.qint8}
        return dtype_map.get(bits, self._dtype)

    def get_chroma_config_slot(self) -> str:
        return "_CHROMA_EMBED_AND_RETRIEVE_PARAMS.THOROUGH"

    def get_chunker_config_slot(self) -> str:
        return "_CHUNKERS.RECURSIVE"

    def get_chunker_max_size(self) -> int:
        return 512


# ---------------------------------------------------------------------------
# Fake model classes
# ---------------------------------------------------------------------------


class FakeHFEmbeddings:
    """Mimics HuggingFaceEmbeddings for caching tests."""

    def __init__(self, **kwargs):
        self.kwargs = kwargs
        self._client = FakeClient()


class FakeClient:
    def to(self, dtype):
        return self


class FakeSentenceTransformer:
    """Mimics SentenceTransformer."""

    def __init__(self, modules=None, device=None):
        self.modules = modules
        self.device_str = device

    def to(self, dtype):
        return self

    def eval(self):
        return self


class FakeTransformerModule:
    """Mimics sentence_transformers.models.Transformer."""

    def __init__(self, **kwargs):
        self.kwargs = kwargs
        self.auto_model = FakeAutoModel()

    def get_embedding_dimension(self):
        return 384


class FakeAutoModel:
    pass


class FakePooling:
    def __init__(
        self, embedding_dimension=None, pooling_mode=None, pooling_mode_mean_tokens=None
    ):
        self.dim = embedding_dimension
        self.pooling_mode = pooling_mode


class FakeCrossEncoder:
    def __init__(self, **kwargs):
        self.kwargs = kwargs


class FakeTokenizer:
    def __init__(self):
        pass

    def __call__(
        self, texts, truncation=True, max_length=512, padding=False, return_tensors=None
    ):
        # Simulate tokenization: return fake input_ids
        return {"input_ids": [[1, 2, 3] for _ in texts]}

    def decode(self, ids, skip_special_tokens=True, clean_up_tokenization_spaces=True):
        return "truncated text"


class FakeHFDownloader:
    """Records calls instead of performing real downloads."""

    def __init__(self):
        self.download_calls: list[str] = []

    def download(self, key):
        self.download_calls.append(key)
        return {"model_id": "test", "revision": "abc"}


# ---------------------------------------------------------------------------
# Builder
# ---------------------------------------------------------------------------


def _build_models_cache(cfg_overrides=None, helpers=None, pretty=None):
    """Build a ModelsCache singleton with all deps stubbed."""
    mc = ModelsCache.__new__(ModelsCache)
    mc._initialized = True

    mc.cfg = StubConfig(cfg_overrides)
    mc.pretty = pretty or StubPrettyWriter()
    mc.helpers = helpers or StubHelpers()

    mc.hf_embeddings_cache = {}
    mc.sentence_transformer_cache = []

    mc.cache_dir = mc.cfg.get_str("_HF_HUB_CACHE")
    mc.chunk_size = mc.helpers.get_chunker_max_size()
    mc.hf_hub_offline = "1"
    mc.use_cpu = mc.cfg.get_bool("USE_CPU")
    mc.bits = mc.cfg.get_int("EMBEDDER_BITS", 32)
    mc.lastDeviceBitSize = 0
    mc._logged_embedding_models = set()
    mc.perf_logger = MagicMock()

    return mc


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture(autouse=True)
def reset():
    # Reload the module to undo any cross-test pollution (e.g. test_ensemble.py
    # deleting AI.ModelsCache from sys.modules and reimporting it with a
    # fake langchain_huggingface).
    global ModelsCache, _mc_mod
    if "AI.ModelsCache" in sys.modules:
        _mc_mod = sys.modules["AI.ModelsCache"]
        importlib.reload(_mc_mod)
    else:
        _mc_mod = importlib.import_module("AI.ModelsCache")
    ModelsCache = _mc_mod.ModelsCache

    ModelsCache._reset()
    yield
    ModelsCache._reset()


# ===================================================================
# switch2device
# ===================================================================


class TestSwitch2Device:
    def test_cpu_when_use_cpu_flag_set(self):
        """When USE_CPU is True, should return CPU device."""
        mc = _build_models_cache()
        mc.use_cpu = True

        device, device_type, _, idx = mc.switch2device()

        assert device == torch.device("cpu")
        assert device_type == "cpu"
        assert idx == 0

    def test_cpu_when_config_use_cpu_true(self):
        """When config USE_CPU=True, should return CPU."""
        mc = _build_models_cache(cfg_overrides={"USE_CPU": True})
        mc.use_cpu = False  # Instance flag off, but config on

        device, device_type, _, _ = mc.switch2device()

        assert device == torch.device("cpu")
        assert device_type == "cpu"

    def test_cpu_when_cuda_not_available(self, monkeypatch):
        """When CUDA is not available, should return CPU."""
        mc = _build_models_cache(cfg_overrides={"USE_CPU": False})
        mc.use_cpu = False
        monkeypatch.setattr(torch.cuda, "is_available", lambda: False)

        device, device_type, _, _ = mc.switch2device()

        assert device == torch.device("cpu")
        assert device_type == "cpu"

    def test_returns_dtype_from_bits_config(self):
        """dtype should reflect the EMBEDDER_BITS config value."""
        mc = _build_models_cache(cfg_overrides={"EMBEDDER_BITS": 16})
        mc.use_cpu = True

        _, _, dtype, _ = mc.switch2device()

        assert dtype == torch.float16

    def test_default_bits_32_returns_float32(self):
        """Default 32-bit should return float32."""
        mc = _build_models_cache(cfg_overrides={"EMBEDDER_BITS": 32})
        mc.use_cpu = True

        _, _, dtype, _ = mc.switch2device()

        assert dtype == torch.float32

    def test_cuda_no_devices_returns_cpu(self, monkeypatch):
        """CUDA available but no devices → CPU with idx=-1."""
        mc = _build_models_cache(cfg_overrides={"USE_CPU": False})
        mc.use_cpu = False
        monkeypatch.setattr(torch.cuda, "is_available", lambda: True)
        monkeypatch.setattr(torch.cuda, "device_count", lambda: 0)

        device, device_type, _, idx = mc.switch2device()

        assert device == torch.device("cpu")
        assert device_type == "cpu"
        assert idx == -1


# ===================================================================
# fallback_to_cpu
# ===================================================================


class TestFallbackToCpu:
    def test_sets_use_cpu_flag(self):
        mc = _build_models_cache()
        mc.use_cpu = False

        mc.fallback_to_cpu("test reason")

        assert mc.use_cpu is True

    def test_persists_to_config(self):
        mc = _build_models_cache()

        mc.fallback_to_cpu("GPU failed")

        sets = mc.cfg._sets
        assert ("USE_CPU", True) in sets
        assert ("EMBEDDER_BITS", 32) in sets

    def test_logs_warning(self):
        pw = StubPrettyWriter()
        mc = _build_models_cache(pretty=pw)

        mc.fallback_to_cpu("CUDA exploded")

        # Should have written a warning message
        assert any("CUDA exploded" in str(m) for m in pw.messages)


# ===================================================================
# get_hf_embeddings — caching behaviour
# ===================================================================


class TestGetHFEmbeddings:
    def test_returns_cached_embeddings_on_second_call(self, monkeypatch):
        """Second call for same model should return the cached instance."""
        mc = _build_models_cache()

        monkeypatch.setattr(_mc_mod, "HuggingFaceEmbeddings", FakeHFEmbeddings)

        emb1 = mc.get_hf_embeddings()
        emb2 = mc.get_hf_embeddings()

        assert emb1 is emb2

    def test_cache_key_includes_revision_and_device(self, monkeypatch):
        """Different revisions should produce different cache entries."""
        mc = _build_models_cache()

        monkeypatch.setattr(_mc_mod, "HuggingFaceEmbeddings", FakeHFEmbeddings)

        # Load first with default args
        emb1 = mc.get_hf_embeddings()

        # Now change revision
        mc.helpers = StubHelpers(
            model_args={
                "model_name": "test-embed-model",
                "revision": "different_rev",
                "local_files_only": True,
                "friendly_name": "Test",
                "source": "test",
            }
        )
        emb2 = mc.get_hf_embeddings()

        assert emb1 is not emb2
        assert len(mc.hf_embeddings_cache) == 2

    def test_hfdownloader_fallback_on_load_failure(self, monkeypatch):
        """When local load fails, HFDownloader should be called."""
        mc = _build_models_cache()

        call_count = 0

        def failing_then_succeeding(**kwargs):
            nonlocal call_count
            call_count += 1
            if call_count == 1:
                raise OSError("Model not found locally")
            return FakeHFEmbeddings(**kwargs)

        monkeypatch.setattr(_mc_mod, "HuggingFaceEmbeddings", failing_then_succeeding)

        download_calls = []

        class PatchedHFDownloader:
            def __init__(self):
                pass

            def download(self, key):
                download_calls.append(key)

        monkeypatch.setattr(_mc_mod, "HFDownloader", PatchedHFDownloader)

        emb = mc.get_hf_embeddings()

        assert len(download_calls) == 1
        assert download_calls[0] == "_MODELS._EMBED"
        assert emb is not None

    def test_retry_failure_message_includes_model_dir(self, monkeypatch):
        """Retry failure should include concrete cache directory guidance."""
        mc = _build_models_cache()

        def always_fail(**kwargs):
            raise OSError("Model still unavailable")

        monkeypatch.setattr(_mc_mod, "HuggingFaceEmbeddings", always_fail)

        class PatchedHFDownloader:
            def __init__(self):
                pass

            def download(self, key):
                return {"model_dir": "C:/hf-cache/models--test-org--test-embed"}

        monkeypatch.setattr(_mc_mod, "HFDownloader", PatchedHFDownloader)

        from Commons.Exceptions import ModelLoadError

        with pytest.raises(
            ModelLoadError,
            match=("Consider cleaning: " "C:/hf-cache/models--test-org--test-embed"),
        ):
            mc.get_hf_embeddings()

    def test_retry_failure_message_mentions_legacy_model_dir_metadata(
        self, monkeypatch
    ):
        """When model_dir is absent in metadata, explain legacy field behavior."""
        mc = _build_models_cache()

        def always_fail(**kwargs):
            raise OSError("Model still unavailable")

        monkeypatch.setattr(_mc_mod, "HuggingFaceEmbeddings", always_fail)

        class PatchedHFDownloader:
            def __init__(self):
                pass

            def download(self, key):
                return {}

            def get_model_dir(self, key):
                return ""

        monkeypatch.setattr(_mc_mod, "HFDownloader", PatchedHFDownloader)

        from Commons.Exceptions import ModelLoadError

        with pytest.raises(
            ModelLoadError,
            match="predates the 'model_dir' field",
        ):
            mc.get_hf_embeddings()

    def test_cuda_oom_falls_back_to_cpu(self, monkeypatch):
        """CUDA OOM during load should trigger CPU fallback."""
        mc = _build_models_cache(cfg_overrides={"USE_CPU": False})
        mc.use_cpu = False

        call_count = 0

        def oom_then_ok(**kwargs):
            nonlocal call_count
            call_count += 1
            if call_count == 1:
                raise torch.cuda.OutOfMemoryError("CUDA OOM")
            return FakeHFEmbeddings(**kwargs)

        monkeypatch.setattr(_mc_mod, "HuggingFaceEmbeddings", oom_then_ok)
        # Force CPU path on switch2device
        monkeypatch.setattr(torch.cuda, "is_available", lambda: False)

        emb = mc.get_hf_embeddings()

        assert mc.use_cpu is True
        assert emb is not None


# ===================================================================
# invalidate_hf_embeddings
# ===================================================================


class TestInvalidateHFEmbeddings:
    def test_clear_all(self):
        mc = _build_models_cache()
        mc.hf_embeddings_cache = {"key1": "emb1", "key2": "emb2"}

        mc.invalidate_hf_embeddings()

        assert len(mc.hf_embeddings_cache) == 0

    def test_clear_all_with_none_model_name(self):
        mc = _build_models_cache()
        mc.hf_embeddings_cache = {"key1": "emb1"}

        mc.invalidate_hf_embeddings(model_name=None)

        assert len(mc.hf_embeddings_cache) == 0


# ===================================================================
# load_quantized_model — caching behaviour
# ===================================================================


class TestLoadQuantizedModel:
    def test_returns_cached_model_on_second_call(self, monkeypatch):
        """Second call with the same model should return cached instance."""
        mc = _build_models_cache()

        monkeypatch.setattr(_mc_mod.models, "Transformer", FakeTransformerModule)
        monkeypatch.setattr(_mc_mod.models, "Pooling", FakePooling)
        monkeypatch.setattr(_mc_mod, "SentenceTransformer", FakeSentenceTransformer)

        model1 = mc.load_quantized_model("test-model")
        model2 = mc.load_quantized_model("test-model")

        assert model1 is model2

    def test_different_models_get_separate_cache_entries(self, monkeypatch):
        """Different model names should produce different cache entries."""
        mc = _build_models_cache()

        monkeypatch.setattr(_mc_mod.models, "Transformer", FakeTransformerModule)
        monkeypatch.setattr(_mc_mod.models, "Pooling", FakePooling)
        monkeypatch.setattr(_mc_mod, "SentenceTransformer", FakeSentenceTransformer)

        model1 = mc.load_quantized_model("model-a")
        model2 = mc.load_quantized_model("model-b")

        assert model1 is not model2
        assert len(mc.sentence_transformer_cache) == 2

    def test_hfdownloader_fallback_on_local_failure(self, monkeypatch):
        """When local model load fails, HFDownloader should be called."""
        mc = _build_models_cache()

        call_count = 0

        def transformer_stub(**kwargs):
            nonlocal call_count
            call_count += 1
            if call_count == 1:
                raise OSError("Model not in cache")
            return FakeTransformerModule(**kwargs)

        monkeypatch.setattr(_mc_mod.models, "Transformer", transformer_stub)
        monkeypatch.setattr(_mc_mod.models, "Pooling", FakePooling)
        monkeypatch.setattr(_mc_mod, "SentenceTransformer", FakeSentenceTransformer)

        download_calls = []

        class PatchedHFDownloader:
            def __init__(self):
                pass

            def download(self, key):
                download_calls.append(key)

        monkeypatch.setattr(_mc_mod, "HFDownloader", PatchedHFDownloader)

        model = mc.load_quantized_model("test-model")

        assert len(download_calls) == 1
        assert download_calls[0] == "_MODELS._EMBED"
        assert model is not None

    def test_cache_key_includes_dtype(self, monkeypatch):
        """Cache key should incorporate dtype (via bits) for uniqueness."""
        mc = _build_models_cache()

        monkeypatch.setattr(_mc_mod.models, "Transformer", FakeTransformerModule)
        monkeypatch.setattr(_mc_mod.models, "Pooling", FakePooling)
        monkeypatch.setattr(_mc_mod, "SentenceTransformer", FakeSentenceTransformer)

        _ = mc.load_quantized_model("same-model")

        # After first load, the cache key contains the revision and dtype
        assert len(mc.sentence_transformer_cache) == 1
        key1 = list(mc.sentence_transformer_cache[0].keys())[0]

        # Check that the dtype component is present in the key
        assert "float32" in key1 or "abc123" in key1


# ===================================================================
# get_cross_encoder
# ===================================================================


class TestGetCrossEncoder:
    def test_downloader_path_error_is_not_replaced_by_cache_cleanup_hint(
        self, monkeypatch
    ):
        from Commons.Exceptions import HFDownloaderError

        mc = _build_models_cache()
        original = HFDownloaderError(
            "Invalid _HF_HUB_CACHE '~/cache'. Use an explicit path."
        )

        class BadHFDownloader:
            def download(self, key):
                raise original

        monkeypatch.setattr(_mc_mod, "HFDownloader", BadHFDownloader)
        with pytest.raises(HFDownloaderError) as caught:
            mc.get_cross_encoder()
        assert caught.value is original

    def test_returns_cross_encoder(self, monkeypatch, tmp_path):
        """Should load and return a CrossEncoder instance."""
        mc = _build_models_cache()

        # Create a fake local path so _load_from_meta considers it valid.
        fake_local = tmp_path / "test-cross-model"
        fake_local.mkdir()

        class _FakeHFDownloader:
            def __init__(self):
                pass

            def download(self, key):
                return {"local_path": str(fake_local)}

        monkeypatch.setattr(_mc_mod, "HFDownloader", _FakeHFDownloader)
        monkeypatch.setattr(_mc_mod, "CrossEncoder", FakeCrossEncoder)

        encoder = mc.get_cross_encoder()

        assert isinstance(encoder, FakeCrossEncoder)
        assert encoder.kwargs["model_name_or_path"] == str(fake_local)

    def test_passes_chunk_size_as_max_length(self, monkeypatch, tmp_path):
        """max_length should be set to the configured chunk_size."""
        mc = _build_models_cache()
        mc.chunk_size = 1024
        fake_local = tmp_path / "cross-model"
        fake_local.mkdir()

        class PatchedHFDownloader:
            def __init__(self):
                pass

            def download(self, key):
                return {"local_path": str(fake_local)}

        monkeypatch.setattr(_mc_mod, "HFDownloader", PatchedHFDownloader)
        monkeypatch.setattr(_mc_mod, "CrossEncoder", FakeCrossEncoder)

        encoder = mc.get_cross_encoder()
        assert isinstance(encoder, FakeCrossEncoder)

        assert encoder.kwargs["max_length"] == 1024

    def test_hfdownloader_fallback_on_local_failure(self, monkeypatch, tmp_path):
        """When the downloaded local_path does not exist on disk, ModelLoadError is raised."""
        mc = _build_models_cache()

        class PatchedHFDownloader:
            def __init__(self):
                pass

            def download(self, key):
                # Return a path that does not exist on disk
                return {"local_path": str(tmp_path / "nonexistent_model")}

        monkeypatch.setattr(_mc_mod, "HFDownloader", PatchedHFDownloader)
        monkeypatch.setattr(_mc_mod, "CrossEncoder", FakeCrossEncoder)

        from Commons.Exceptions import ModelLoadError

        with pytest.raises(ModelLoadError):
            mc.get_cross_encoder()

    def test_cuda_oom_falls_back_to_cpu(self, monkeypatch, tmp_path):
        """CUDA OOM during cross-encoder load should trigger CPU fallback."""
        mc = _build_models_cache(cfg_overrides={"USE_CPU": False})
        mc.use_cpu = False
        fake_local = tmp_path / "cross-model"
        fake_local.mkdir()

        class PatchedHFDownloader:
            def __init__(self):
                pass

            def download(self, key):
                return {"local_path": str(fake_local)}

        call_count = 0

        def oom_then_ok(**kwargs):
            nonlocal call_count
            call_count += 1
            if call_count == 1:
                raise torch.cuda.OutOfMemoryError("CUDA OOM")
            return FakeCrossEncoder(**kwargs)

        monkeypatch.setattr(_mc_mod, "HFDownloader", PatchedHFDownloader)
        monkeypatch.setattr(_mc_mod, "CrossEncoder", oom_then_ok)
        # Force CPU on switch2device
        monkeypatch.setattr(torch.cuda, "is_available", lambda: False)

        encoder = mc.get_cross_encoder()

        assert mc.use_cpu is True
        assert encoder is not None

    def test_failure_message_includes_model_name_and_model_dir(
        self, monkeypatch, tmp_path
    ):
        """Failure hint should include model name and concrete model directory."""
        mc = _build_models_cache()
        fake_local = tmp_path / "cross-model"
        fake_local.mkdir()

        class PatchedHFDownloader:
            def __init__(self):
                pass

            def download(self, key):
                return {
                    "local_path": str(fake_local),
                    "model_dir": "C:/hf-cache/models--cross-encoder--mmarco-mMiniLMv2-L12-H384-v1",
                }

        def failing_cross_encoder(**kwargs):
            raise RuntimeError("simulated cross-encoder init failure")

        monkeypatch.setattr(_mc_mod, "HFDownloader", PatchedHFDownloader)
        monkeypatch.setattr(_mc_mod, "CrossEncoder", failing_cross_encoder)

        from Commons.Exceptions import ModelLoadError

        with pytest.raises(
            ModelLoadError,
            match=(
                "Consider deleting cache for model 'test-cross-model' at: "
                "C:/hf-cache/models--cross-encoder--mmarco-mMiniLMv2-L12-H384-v1"
            ),
        ):
            mc.get_cross_encoder()

    def test_cross_failure_message_mentions_legacy_model_dir_metadata(
        self,
        monkeypatch,
        tmp_path,
    ):
        """Cross-encoder failure should explain missing legacy model_dir field."""
        mc = _build_models_cache()
        fake_local = tmp_path / "cross-model"
        fake_local.mkdir()

        class PatchedHFDownloader:
            def __init__(self):
                pass

            def download(self, key):
                return {"local_path": str(fake_local)}

            def get_model_dir(self, key):
                return ""

        def failing_cross_encoder(**kwargs):
            raise RuntimeError("simulated cross-encoder init failure")

        monkeypatch.setattr(_mc_mod, "HFDownloader", PatchedHFDownloader)
        monkeypatch.setattr(_mc_mod, "CrossEncoder", failing_cross_encoder)

        from Commons.Exceptions import ModelLoadError

        with pytest.raises(
            ModelLoadError,
            match="predates the 'model_dir' field",
        ):
            mc.get_cross_encoder()


# ===================================================================
# truncate_texts
# ===================================================================


class TestTruncateTexts:
    def test_returns_decoded_strings(self, monkeypatch):
        """Should return a list of truncated strings."""
        mc = _build_models_cache()

        monkeypatch.setattr(
            _mc_mod,
            "AutoTokenizer",
            type(
                "FakeAutoTokenizer",
                (),
                {"from_pretrained": staticmethod(lambda *a, **kw: FakeTokenizer())},
            ),
        )

        result = mc.truncate_texts(
            ["hello world", "another text"], "test-model", max_length=128
        )

        assert len(result) == 2
        assert all(isinstance(t, str) for t in result)

    def test_result_count_matches_input(self, monkeypatch):
        """Output list should have the same length as input."""
        mc = _build_models_cache()

        monkeypatch.setattr(
            _mc_mod,
            "AutoTokenizer",
            type(
                "FakeAutoTokenizer",
                (),
                {"from_pretrained": staticmethod(lambda *a, **kw: FakeTokenizer())},
            ),
        )

        texts = ["a", "b", "c", "d", "e"]
        result = mc.truncate_texts(texts, "test-model", max_length=64)

        assert len(result) == 5


# ===================================================================
# Singleton behaviour
# ===================================================================


class TestSingleton:
    def test_same_instance_returned(self, monkeypatch):
        """ModelsCache() should always return the same instance."""
        mc1 = _build_models_cache()
        # Store it as the singleton
        ModelsCache._instance = mc1
        mc2 = ModelsCache.__new__(ModelsCache)

        assert mc2 is mc1

    def test_reset_clears_instance(self):
        """_reset() should destroy the singleton."""
        mc = _build_models_cache()
        ModelsCache._instance = mc

        ModelsCache._reset()

        assert ModelsCache._instance is None


@pytest.mark.parametrize(
    ("server_url", "expected"),
    [
        ("http://h:4000/v1/chat/completions", "http://h:4000/v1"),
        ("http://h:8001/v1/", "http://h:8001/v1"),
    ],
)
def test_vllm_client_uses_server_root(server_url, expected):
    mc = _build_models_cache({"_ACTIVE_ENDPOINT": "vllm"})

    class Helpers:
        def get_model_args(self, what):
            return {"MODEL": "m-embed", "model_name": "m-embed"}

        def get_active_endpoint_args(self, model_role=None):
            return {
                "BASE_URL": server_url,
                "API_KEY": "k",
                "BATCH_SIZE": 8,
                "VERIFY_TLS": "C:/certs/ca-bundle.pem",
            }

    mc.helpers = Helpers()
    kwargs = mc._vllm_client_kwargs("_ACTIVE_EMBED")
    assert kwargs["base_url"] == expected
    assert kwargs["model"] == "m-embed" and kwargs["batch_size"] == 8
    assert kwargs["verify_tls"] == "C:/certs/ca-bundle.pem"
