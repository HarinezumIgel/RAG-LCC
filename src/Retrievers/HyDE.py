"""Hypothetical-document generation used only to search the existing vector store."""

from __future__ import annotations

import math
import re
import time
from typing import TYPE_CHECKING, Any

from AI.LLMCaller import LLMCaller
from Commons.Exceptions import ConfigurationError, QueryTranslationError
from Gui.Colors import PASTEL_YELLOW
from Helpers.DebugHelper import DebugHelper
from Orchestrator.FlowVisionalizer import FlowVisionalizer
from Orchestrator.OrchestratorHelper import OrchestratorHelper

if TYPE_CHECKING:
    from Chat.RagRetrievalContext import RagRetrievalContext
    from Globals.Session import Session


class HyDE:
    def __init__(self, retriever: RagRetrievalContext) -> None:
        self._retriever = retriever
        self._helper = OrchestratorHelper()

    def _settings(self) -> dict[str, Any]:
        settings = self._retriever.cfg.get_dict("_HYDE")
        if "weight" in settings:
            raise ConfigurationError(
                "_HYDE.weight was removed; set _STRATEGIES.<strategy>.hyde_weight instead"
            )
        for key in ("max_output_tokens", "max_input_chars", "max_passage_chars"):
            value = settings.get(key)
            if isinstance(value, bool) or not isinstance(value, int) or value < 1:
                raise ConfigurationError(f"_HYDE.{key} must be a positive integer")
        for key in ("timeout_seconds", "temperature"):
            value = settings.get(key)
            if (
                isinstance(value, bool)
                or not isinstance(value, (int, float))
                or not math.isfinite(value)
            ):
                raise ConfigurationError(f"_HYDE.{key} must be a finite number")
        if settings["timeout_seconds"] <= 0 or settings["temperature"] < 0:
            raise ConfigurationError(
                "_HYDE temperature must be nonnegative and timeout positive"
            )
        return settings

    def _status(
        self, session: Session, message: str, *, color: str | None = None
    ) -> None:
        if DebugHelper.check_session(session, 3000):
            self._retriever.pretty.write("I", "HyDE", message, color=color)

    def _passage_language(self, passage: str) -> str | None:
        # A low-confidence detection or different sentence languages is not
        # safe to use as an Argos source language.
        parts = [
            part.strip()
            for part in re.split(r"(?<=[.!?])\s+|\n+", passage)
            if part.strip()
        ]
        samples = [part for part in parts if len(part.split()) >= 3]
        if not samples:
            samples = [passage]
        languages: set[str] = set()
        for sample in samples:
            language, fallback, _, _, _, _ = (
                self._retriever._fileUtils._detect_lang_iso(  # pyright: ignore[reportPrivateUsage]
                    sample, installed_codes=set()
                )
            )
            if fallback:
                return None
            languages.add(language)
        return next(iter(languages)) if len(languages) == 1 else None

    def retrieve(
        self,
        session: Session,
        query: str,
        language_legs: list[tuple[str, dict[str, Any] | None]],
        *,
        translate_legs: bool,
    ) -> list[Any]:
        """Return corpus documents; the generated passage remains local to this call."""
        settings = self._settings()
        weight = getattr(session, "hyde_weight", None)
        if weight is None:
            weight = 1.0
        if (
            isinstance(weight, bool)
            or not isinstance(weight, (int, float))
            or not math.isfinite(weight)
            or weight < 0
        ):
            raise ConfigurationError("hyde_weight must be a finite nonnegative number")
        if weight == 0:
            FlowVisionalizer.print_label(session, "F30", "skipped: HyDE weight is zero")
            self._status(session, "Skipped: HyDE weight is zero.")
            return []
        if not query.strip() or len(query) > settings["max_input_chars"]:
            FlowVisionalizer.print_label(
                session, "F30", "skipped: query is empty or exceeds the input limit"
            )
            self._retriever.pretty.write(
                "W", "HyDE", "Skipped: query is empty or exceeds the HyDE input limit."
            )
            return []
        vector_store = self._retriever.vector_store
        if vector_store is None:
            raise RuntimeError("HyDE requires an initialized vector store")

        model = self._retriever.helperInstance.get_model_args(
            "_ACTIVE_LLM_REWRITE_PROMPT"
        )["MODEL"]
        prompt = self._retriever.cfg.get_str("_PROMPT_HYDE").format(query=query)
        options: dict[str, Any] = {
            "temperature": settings["temperature"],
            "num_ctx": self._retriever.tokenBudget.get_effective_context_limit(
                model, session
            ),
        }
        if not self._retriever.helperInstance.get_active_endpoint_args(
            "_ACTIVE_LLM_REWRITE_PROMPT"
        ).get("OLLAMA_USES_GPU", True):
            options["num_gpu"] = 0
        self._status(
            session, "Generating hypothetical passage for retrieval (not evidence)."
        )
        start = time.perf_counter()
        try:
            FlowVisionalizer.print_label(session, "F30", "started")
            result = LLMCaller().call_llm(
                model=model,
                prompt=prompt,
                options=options,
                answer_is_json=False,
                timeout=float(settings["timeout_seconds"]),
                streaming=False,
                stage="HyDE",
                purpose="Hypothetical retrieval passage",
                model_role="_ACTIVE_LLM_REWRITE_PROMPT",
                output_token_cap=settings["max_output_tokens"],
                sensitive=True,
            )
            passage = result.get("content", "").strip()
            if (
                result.get("error")
                or not passage
                or len(passage) > settings["max_passage_chars"]
            ):
                raise ValueError(
                    "model returned an error, empty passage, or oversized passage"
                )
        except Exception as exc:
            FlowVisionalizer.print_label(session, "F30", "failed: passage generation")
            self._retriever.pretty.write(
                "W",
                "HyDE",
                f"Generation failed ({type(exc).__name__}); other retrieval legs continue.",
            )
            return []
        finally:
            self._retriever.perf_logger.log(
                "HyDE.generate",
                "retriever",
                f"elapsed={time.perf_counter() - start:.3f}s",
            )

        base_kwargs = self._retriever._vector_kwargs(
            session
        )  # pyright: ignore[reportPrivateUsage]
        ranked: list[tuple[list[Any], float]] = []

        def search(
            text: str, kwargs: dict[str, Any], label: str, language: str | None
        ) -> None:
            self._status(session, label)
            started = time.perf_counter()
            try:
                FlowVisionalizer.print_label(
                    session, "F31", f"started Lang={language or 'unknown'}"
                )
                embedding = self._retriever.embedder.embed_query(text)
                hits = vector_store.similarity_search_by_vector_with_relevance_scores(
                    embedding, **kwargs
                )
                if session.vector_hyde_search_languages is not None:
                    session.vector_hyde_search_languages.add(language or "unknown")
                docs = self._retriever.chatContext.annotate_chunks(hits)
                self._helper.record_retriever_scores(session, "HyDE", docs)
                for doc in docs:
                    doc.metadata["retriever_sources"] = "HyDE"
                ranked.append((docs, 1.0))
            except Exception as exc:
                FlowVisionalizer.print_label(
                    session, "F31", f"failed Lang={language or 'unknown'}"
                )
                self._retriever.pretty.write(
                    "W", "HyDE", f"{label} failed ({type(exc).__name__}); continuing."
                )
                return
            finally:
                self._retriever.perf_logger.log(
                    "HyDE.search",
                    "retriever",
                    f"elapsed={time.perf_counter() - started:.3f}s",
                )
            FlowVisionalizer.print_label(
                session,
                "F31",
                f"completed Lang={language or 'unknown'} hits={len(docs)}",
            )
            self._status(session, f"{label}: {len(docs)} document(s).")
            if DebugHelper.check_session(session, 1000):
                self._retriever.pretty.write("D", "HyDE", f"Results: {label}")
                self._retriever._print_chroma_debug(
                    docs, channel="HyDE"
                )  # pyright: ignore[reportPrivateUsage]

        source = self._passage_language(passage)
        self._status(
            session,
            f"Hypothetical answer for language {source or 'undetermined'} "
            f"(search aid, not evidence):\n{passage}",
            color=PASTEL_YELLOW,
        )
        _flow_context = FlowVisionalizer.set_context(session, leg="primary")
        try:
            search(
                passage,
                base_kwargs,
                f"HyDE for language {source or 'undetermined'} (primary leg)",
                source,
            )
        finally:
            FlowVisionalizer.restore_context(session, _flow_context)
        if translate_legs and language_legs:
            if source is None:
                self._retriever.pretty.write(
                    "W",
                    "HyDE",
                    "Passage language is mixed or uncertain; multilingual translation legs skipped.",
                )
            else:
                backend = str(
                    getattr(session, "translation_backend", None)
                    or self._retriever._translation_backend
                ).lower()  # pyright: ignore[reportPrivateUsage]
                for target, file_filter in language_legs:
                    if target == source:
                        self._status(
                            session,
                            f"HyDE for language {target} (multilingual leg): translation skipped; primary search already covers it.",
                        )
                        continue
                    if backend != "argos":
                        self._retriever.pretty.write(
                            "W",
                            "HyDE",
                            f"Translation {source} to {target} (multilingual leg) skipped: Argos is not enabled.",
                        )
                        continue
                    self._status(
                        session,
                        f"Translating HyDE from {source} to {target} (multilingual leg).",
                    )
                    try:
                        FlowVisionalizer.print_label(
                            session, "F32", f"started Lang={target}"
                        )
                        translated = self._retriever._shared.translate_query_text(  # pyright: ignore[reportPrivateUsage]
                            passage, target, source, cache=False
                        )
                    except QueryTranslationError as exc:
                        FlowVisionalizer.print_label(
                            session, "F32", f"failed Lang={target}"
                        )
                        self._retriever.pretty.write(
                            "W",
                            "HyDE",
                            f"Translation {source} to {target} failed ({type(exc).__name__}); coverage is incomplete.",
                        )
                        continue
                    self._status(
                        session,
                        f"HyDE translation from {source} to {target} "
                        f"(multilingual leg; search aid, not evidence):\n{translated}",
                        color=PASTEL_YELLOW,
                    )
                    kwargs = dict(base_kwargs)
                    kwargs["filter"] = self._retriever._chroma_where(
                        file_filter
                    )  # pyright: ignore[reportPrivateUsage]
                    _flow_context = FlowVisionalizer.set_context(
                        session, leg="translated"
                    )
                    try:
                        search(
                            translated,
                            kwargs,
                            f"HyDE for language {target} (multilingual leg)",
                            target,
                        )
                    finally:
                        FlowVisionalizer.restore_context(session, _flow_context)

        FlowVisionalizer.print_label(session, "F33", "started")
        return self._helper.merge_ranked_variants(
            ranked, rrf_k=self._retriever.bm25_retriever.rrf_k
        )
