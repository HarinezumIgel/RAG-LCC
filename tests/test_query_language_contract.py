# pyright: reportUnknownParameterType=false, reportMissingParameterType=false
# pyright: reportUnknownVariableType=false, reportUnknownMemberType=false
# pyright: reportArgumentType=false, reportPrivateUsage=false
# pyright: reportUnknownArgumentType=false, reportMissingTypeArgument=false
# pyright: reportAttributeAccessIssue=false, reportUnusedImport=false
"""Tests for the retrieval-language contract in RAGChatImpl.

Covers:
- _normalize_query tracks user_language vs retrieval_language and
    orig/post-rewrite English retrieval queries
- post-rewrite language handling (direct English translation and native retry)
- _fetch_local_docs runs both post-rewrite and orig-translated retrieval legs
    and fuses them
"""

import os
import re
import sys
import textwrap
import time
from collections.abc import Callable
from types import SimpleNamespace
from typing import Any, cast
from unittest.mock import Mock

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from Orchestrator.Orchestrator import Orchestrator
from Orchestrator.OrchestratorMessages import OrchestratorMessages
from Orchestrator.OrchestratorHelper import OrchestratorHelper
from Chat.Query.QueryNormalizer import QueryNormalizer
from Chat.Query.SubjectQuery import analyze_subject_query
from Commons.Exceptions import QueryTranslationError
from Config.Config import Config
from Orchestrator import FlowConfig

_RAG_IMPL_SRC = os.path.join(
    os.path.dirname(__file__), "..", "src", "Chat", "RAGChatImpl.py"
)


class _DebugHelperStub:
    @staticmethod
    def check_session(_session: Any, _level: int) -> bool:
        return False


class StubPrettyWriter:
    def __init__(self) -> None:
        self.calls: list[tuple[tuple[Any, ...], dict[str, Any]]] = []

    def write(self, *a: Any, **k: Any) -> None:
        self.calls.append((a, k))


class StubSession:
    def __init__(self, query: str) -> None:
        self.cfg = Config()
        self.query = query
        self.retriever_best_scores = {}
        self.retriever_language_scores = {}
        self.use_chat_context = True
        self.force_skip_rewrite = False
        self.preferred_response_language: str | None = None

        self.current_query_lang: str | None = None
        self.user_language: str | None = None
        self.retrieval_language: str | None = None
        self.history_rewrite_input_query: str | None = None
        self.final_retrieval_query: str | None = None
        self.guardrail_retrieval_hit_count: int | None = None
        self.main_retrieval_hit_count: int | None = None
        self.history_rewrite_output_query: str | None = None
        self.rewrite_language: str | None = None
        self.effective_query: str | None = None
        self.effective_query_reason: str | None = None

        self.vector_weight: float | None = None
        self.bm25_weight: float | None = None
        self.graph_weight: float | None = None
        self.regex_weight: float | None = None
        self.retriever_k: int | None = 5
        self.base_kwargs: dict[str, Any] | None = None
        self.debug_level: int | None = 0
        self.debug_mode: str = "ge"


@pytest.mark.parametrize("service", [False, True])
def test_final_query_checks_run_once_before_retrieval(service: bool) -> None:
    final = "compliance filters"
    session = SimpleNamespace(
        query="create a diagram of it",
        is_service=service,
        final_prompt_check_md="",
        final_query_compliance_blocked=False,
    )
    ai = SimpleNamespace(
        accumulator=Mock(),
        check_user_prompt_with_filter_chain=Mock(return_value=(False, [])),
        check_prompt_with_llm_guard=Mock(return_value=(False, "")),
    )
    host = SimpleNamespace(
        aiHelpers=ai,
        cfg=SimpleNamespace(get_bool=Mock(return_value=False)),
        pretty=Mock(),
        _log_final_query_check=Mock(),
        retrievalGate=SimpleNamespace(check_pronouns_resolved=Mock(return_value=False)),
        intent_filter=SimpleNamespace(score_query=Mock(return_value=(0, "ALLOW", []))),
    )
    assert QueryNormalizer._check_gates(host, session, final) is False
    ai.check_user_prompt_with_filter_chain.assert_called_once_with(
        final, "PROMPT_CHECK"
    )
    ai.check_prompt_with_llm_guard.assert_called_once_with(final)
    assert host._log_final_query_check.call_count == 2
    paths = [
        call.kwargs["path"] for call in host.intent_filter.score_query.call_args_list
    ]
    assert paths == (["service", "local"] if service else ["local"])
    assert all(
        call.args[0] == final for call in host.intent_filter.score_query.call_args_list
    )


@pytest.mark.parametrize("stage", ["filter", "guard", "service"])
def test_final_query_rejection_blocks_retrieval(stage: str) -> None:
    session = SimpleNamespace(
        query="original action",
        is_service=True,
        final_prompt_check_md="",
        final_query_compliance_blocked=False,
        clarification_response=None,
    )
    ai = SimpleNamespace(
        check_user_prompt_with_filter_chain=Mock(return_value=(stage == "filter", [])),
        check_prompt_with_llm_guard=Mock(return_value=(stage == "guard", "reason")),
    )
    host = SimpleNamespace(
        aiHelpers=ai,
        cfg=SimpleNamespace(get_bool=Mock(return_value=False)),
        pretty=Mock(),
        _log_final_query_check=Mock(),
        retrievalGate=SimpleNamespace(check_pronouns_resolved=Mock(return_value=False)),
        intent_filter=SimpleNamespace(
            score_query=Mock(return_value=(9, "REFUSE", ["test"]))
        ),
    )
    assert QueryNormalizer._check_gates(host, session, "resolved subject") is True
    assert session.final_query_compliance_blocked
    assert "can't help" in session.clarification_response
    host.retrievalGate.check_pronouns_resolved.assert_not_called()
    if stage == "filter":
        ai.check_prompt_with_llm_guard.assert_not_called()
    if stage != "service":
        host.intent_filter.score_query.assert_not_called()


@pytest.mark.parametrize("service", [False, True])
def test_prompt_guard_refusal_has_red_exclamation_in_cli_and_service(
    service: bool,
) -> None:
    from Chat.Chatter import Chatter

    session = SimpleNamespace(
        is_service=service,
        final_prompt_check_md="",
        final_query_compliance_blocked=False,
        clarification_response=None,
    )
    accumulator = Mock()
    accumulator.format_results_as_md.return_value = "query check"
    host = SimpleNamespace(
        aiHelpers=SimpleNamespace(
            accumulator=accumulator,
            check_user_prompt_with_filter_chain=Mock(return_value=(False, [])),
            check_prompt_with_llm_guard=Mock(return_value=(True, "unsafe")),
        ),
        cfg=SimpleNamespace(get_bool=Mock(return_value=False)),
        pretty=Mock(),
        _log_final_query_check=Mock(),
        terminal_line_size=100,
        print_llm_answer=Mock(),
    )
    assert QueryNormalizer._check_gates(host, session, "resolved subject")
    delivered: list[str] = []
    success, message = Chatter._handle_no_results(
        host,
        session,
        "resolved subject",
        "",
        delivered.append if service else None,
        "original",
    )
    assert success and message is not None
    assert "❗ **Guard:** unsafe" in message
    assert "❗ **Guard:** unsafe" in host.print_llm_answer.call_args_list[0].args[0]
    if service:
        assert "".join(delivered) == message


@pytest.mark.parametrize(
    ("underspecified", "compliance_blocked", "query_check", "show_results"),
    [
        (True, False, "query compliance results", False),
        (True, False, "", False),
        (False, False, "query compliance results", True),
        (True, True, "query compliance results", True),
    ],
)
def test_reference_clarification_omits_cli_filter_results(
    underspecified: bool,
    compliance_blocked: bool,
    query_check: str,
    show_results: bool,
) -> None:
    from Chat.Chatter import Chatter

    clarification = "Please clarify the reference in your question."
    session = SimpleNamespace(
        clarification_response=clarification,
        rewrite_was_underspecified=underspecified,
        final_query_compliance_blocked=compliance_blocked,
        final_prompt_check_md=query_check,
    )
    host = SimpleNamespace(terminal_line_size=100, print_llm_answer=Mock())
    success, message = Chatter._handle_no_results(
        host,
        session,
        "Are they mammals?",
        "",
        None,
        None,
    )

    assert success and message is not None and clarification in message
    printed = [call.args[0] for call in host.print_llm_answer.call_args_list]
    assert clarification in printed[0]
    assert any("Filter chain algo results" in part for part in printed) is show_results
    assert any("query compliance results" in part for part in printed) is show_results


def test_final_guard_failure_is_not_treated_as_success() -> None:
    session = SimpleNamespace(
        query="original",
        is_service=False,
        final_prompt_check_md="",
        final_query_compliance_blocked=False,
    )
    ai = SimpleNamespace(
        accumulator=Mock(),
        check_user_prompt_with_filter_chain=Mock(return_value=(False, [])),
        check_prompt_with_llm_guard=Mock(side_effect=RuntimeError("guard unavailable")),
    )
    host = SimpleNamespace(
        aiHelpers=ai,
        cfg=SimpleNamespace(get_bool=Mock(return_value=False)),
        pretty=Mock(),
        _log_final_query_check=Mock(),
    )
    with pytest.raises(RuntimeError, match="guard unavailable"):
        QueryNormalizer._check_gates(host, session, "resolved subject")


def test_final_query_checks_write_audit_rows(monkeypatch: pytest.MonkeyPatch) -> None:
    import importlib

    module = importlib.import_module("Chat.Query.QueryValidation")
    collector = Mock()
    collector.prepare_for_csv_print.return_value = ["filter-row"]
    collector.prepare_print_for_chat.return_value = ["guard-row"]
    writer = Mock()
    monkeypatch.setattr(module, "BannedPhraseCollector", lambda: collector)
    monkeypatch.setattr(module, "CSVWriter", lambda: writer)
    host = SimpleNamespace()
    QueryNormalizer._log_final_query_check(host, True, [SimpleNamespace(phrase="test")])
    QueryNormalizer._log_final_query_check(host, False, [])
    assert collector.prepare_for_csv_print.call_args.args[1]["Status"] == "NOT_OK"
    assert collector.prepare_print_for_chat.call_args.args[0]["Status"] == "OK"
    assert writer.write_json2csv.call_args_list[0].args == (
        ["filter-row"],
        "HUMAN_REVIEW",
    )
    assert writer.write_json2csv.call_args_list[1].args == (
        ["guard-row"],
        "HUMAN_REVIEW",
    )


def test_guard_model_failure_propagates(monkeypatch: pytest.MonkeyPatch) -> None:
    import importlib
    from AI.AIHelpers import AIHelpers
    from Commons.Exceptions import LLMComplianceCheckError

    budget = SimpleNamespace(
        compute_dynamic_max_tokens=Mock(return_value=100),
        get_context_limit=Mock(return_value=1000),
    )
    monkeypatch.setattr(
        importlib.import_module("AI.TokenBudget"), "TokenBudget", lambda: budget
    )
    helper: Any = object.__new__(AIHelpers)
    helper.helpers = SimpleNamespace(
        get_compliance_config_slot=Mock(return_value="slot"),
        get_model_args=Mock(return_value={"MODEL": "guard", "PROMPT_CHAT": "prompt"}),
        get_active_endpoint_args=Mock(return_value={}),
    )
    helper.cfg = SimpleNamespace(
        get_bool=Mock(return_value=True),
        get_float=Mock(return_value=0.1),
        get_int=Mock(return_value=1),
        indirect_get=Mock(return_value=("{USER_MESSAGE}", "prompt")),
    )
    helper.check_provided_prompt = Mock(side_effect=LLMComplianceCheckError("failed"))
    with pytest.raises(LLMComplianceCheckError, match="failed"):
        helper.check_prompt_with_llm_guard("resolved subject")


class StubFileUtils:
    def __init__(self, mapping: dict[str, str]) -> None:
        self._mapping = mapping
        self._events: list[dict[str, Any]] = []

    def get_user_text_language(
        self,
        text: str,
        output: str = "nltk",
        native_lang: str | None = None,
        stage_label: str = "",
    ) -> str:
        _ = output
        _ = native_lang
        self._events.append(
            {
                "stage": stage_label or "test",
                "language": self._mapping.get(text, "english"),
                "confidence": 1.0,
                "threshold": 0.6,
                "fell_back": False,
                "too_short": False,
                "override_applied": False,
                "override_source": "",
                "level": "HIGH",
            }
        )
        return self._mapping.get(text, "english")

    def pop_lang_detection_events(self) -> list[dict[str, Any]]:
        events = list(self._events)
        self._events = []
        return events


class StubConfidenceLogger:
    def log_step(self, *a: Any, **k: Any) -> None:
        _ = (a, k)

    def log_language_detection(self, *a: Any, **k: Any) -> None:
        _ = (a, k)


class StubTranslator:
    def __init__(self, mapping: dict[tuple[str, str], str]) -> None:
        self._mapping = mapping
        self.calls: list[tuple[str, str, str]] = []

    def translate_text(
        self, text: str, target_lang: str, source_lang: str = "auto"
    ) -> str:
        self.calls.append((text, target_lang, source_lang))
        return self._mapping.get((text, source_lang), text)


class StubSharedTranslate:
    def __init__(self, mapping: dict[tuple[str, str, str], str]) -> None:
        self._mapping = mapping
        self.calls: list[tuple[str, str, str]] = []
        self.lang_name_to_code: dict[str, str] = {
            "english": "en",
            "german": "de",
        }

    def translate_query_text(
        self, text: str, target_lang: str, source_lang: str
    ) -> str:
        self.calls.append((text, target_lang, source_lang))
        return self._mapping.get((text, target_lang, source_lang), text)


class StubPromptRewrite:
    def __init__(self, normal: str, strict: str | None = None) -> None:
        self.normal = normal
        self.strict = strict if strict is not None else normal
        self.calls: list[bool] = []

    def rewrite(
        self,
        _session: StubSession,
        *,
        strict_english: bool = False,
        strict_language: str | None = None,
    ) -> str:
        strict = bool(strict_english or strict_language)
        self.calls.append(strict)
        return self.strict if strict else self.normal


class StubDoc:
    def __init__(self, doc_id: str, text: str = "") -> None:
        self.page_content = text or doc_id
        self.metadata: dict[str, Any] = {"id": doc_id}


class StubBM25RetrieverClass:
    @staticmethod
    def reciprocal_rank_fusion(
        *ranked_lists: list[StubDoc],
        k: int = 60,
        labels: list[str] | None = None,
        weights: list[float] | None = None,
    ) -> list[StubDoc]:
        _ = k
        _ = labels
        _ = weights
        seen: set[str] = set()
        merged: list[StubDoc] = []
        for docs in ranked_lists:
            for d in docs:
                doc_id = str(d.metadata.get("id", d.page_content))
                if doc_id in seen:
                    continue
                seen.add(doc_id)
                merged.append(d)
        return merged


class StubBM25Runtime:
    def __init__(self, query_map: dict[str, list[StubDoc]]) -> None:
        self.query_map = query_map
        self.queries: list[str] = []
        self.rrf_k = 60

    def get_bm25_dir(self, _collection_name: str) -> str:
        return "bm25"

    def load_or_rebuild(self, *a: Any, **k: Any) -> None:
        _ = a
        _ = k

    def query(
        self, query: str, k: int, file_filter: dict[str, Any] | None = None
    ) -> list[StubDoc]:
        _ = k
        _ = file_filter
        self.queries.append(query)
        return list(self.query_map.get(query, []))


class StubGraphRuntime:
    def get_graph_dir(self, _collection_name: str) -> str:
        return "graph"

    def load_or_rebuild(self, *a: Any, **k: Any) -> None:
        _ = a
        _ = k

    def query(
        self, query: str, k: int, file_filter: dict[str, Any] | None = None
    ) -> list[StubDoc]:
        _ = query
        _ = k
        _ = file_filter
        return []


class StubRegexRuntime(StubGraphRuntime):
    def get_regex_dir(self, _collection_name: str) -> str:
        return "regex"


class StubPerfLogger:
    def log(self, *_a: Any, **_k: Any) -> None:
        return None


def _extract_method(method_name: str) -> str:
    for filename in (
        "RAGChatImpl.py",
        os.path.join("Query", "QueryNormalizer.py"),
        "LocalRetrieverExecutor.py",
    ):
        path = os.path.join(os.path.dirname(_RAG_IMPL_SRC), filename)
        with open(path, encoding="utf-8") as fh:
            source = fh.read()
        match = re.search(
            rf"(    def {re.escape(method_name)}\(.*?)(?=\n    @|\n    def |\nclass |\Z)",
            source,
            re.DOTALL,
        )
        if match:
            return textwrap.dedent(match.group(1))
    raise AssertionError(
        f"Could not find {method_name}() in retrieval responsibility classes"
    )


from Chat.Query.QueryRewriteMode import (  # noqa: E402
    RewriteFailureState,
    can_use_rewrite_history,
    mark_rewrite_failure,
)


def _load_method(name: str) -> Any:
    from Orchestrator.FlowVisionalizer import FlowVisionalizer

    ns: dict[str, Any] = {
        "FlowVisionalizer": FlowVisionalizer,
        "Any": Any,
        "Callable": Callable,
        "cast": cast,
        "Session": StubSession,
        "CYAN": "CYAN",
        "BROWN": "BROWN",
        "BRIGHT_BROWN": "BRIGHT_BROWN",
        "YELLOW": "YELLOW",
        "time": time,
        "DebugHelper": _DebugHelperStub,
        "BM25Retriever": StubBM25RetrieverClass,
        "QueryTranslationError": QueryTranslationError,
        "FlowConfig": FlowConfig,
        "OrchestratorMessages": OrchestratorMessages,
        "OrchestratorHelper": OrchestratorHelper,
        "analyze_subject_query": analyze_subject_query,
        "RewriteFailureState": RewriteFailureState,
        "can_use_rewrite_history": can_use_rewrite_history,
        "mark_rewrite_failure": mark_rewrite_failure,
    }
    exec(compile(_extract_method(name), _RAG_IMPL_SRC, "exec"), ns)
    return ns[name]


_normalize_query = _load_method("_normalize_query")
_resolve_turn_translation_backend = _load_method("_resolve_turn_translation_backend")
_detect_raw_query_language = _load_method("_detect_raw_query_language")
_fetch_local_docs = _load_method("_fetch_local_docs")
resolve_file_filter = _load_method("resolve_file_filter")
normalize_language_bucket = _load_method("normalize_language_bucket")
_query_language_label = _load_method("_query_language_label")
_run_indexed_retriever_with_guardrail = _load_method(
    "_run_indexed_retriever_with_guardrail"
)
mode_flags_for_local_retrievers = _load_method("mode_flags_for_local_retrievers")
_is_guardrail_query_active = _load_method("_is_guardrail_query_active")
_resolve_guardrail_queries = _load_method("_resolve_guardrail_queries")
accumulate_retrieval_hit_counts = _load_method("accumulate_retrieval_hit_counts")
indexed_retriever_specs = _load_method("indexed_retriever_specs")
run_indexed_local_retrievers = _load_method("run_indexed_local_retrievers")
store_guardrail_retrieval_hit_counts = _load_method(
    "store_guardrail_retrieval_hit_counts"
)
_apply_post_rewrite_translation = _load_method("_apply_post_rewrite_translation")
_rewrite_query = _load_method("_rewrite_query")
_retry_native_rewrite_language = _load_method("_retry_native_rewrite_language")
_log_query_language_drift = _load_method("_log_query_language_drift")
_set_effective_query_metadata = _load_method("_set_effective_query_metadata")
_translate_query_to_english = _load_method("_translate_query_to_english")
shape_indexed_stage_queries = _load_method("shape_indexed_stage_queries")
_is_native_retrieval = _load_method("_is_native_retrieval")


class NormalizeShell:
    _is_native_retrieval = staticmethod(_is_native_retrieval)
    _normalize_query = _normalize_query
    _resolve_turn_translation_backend = _resolve_turn_translation_backend
    _detect_raw_query_language = _detect_raw_query_language
    _apply_post_rewrite_translation = _apply_post_rewrite_translation
    _rewrite_query = _rewrite_query
    _rewrite_latest_answer = QueryNormalizer._rewrite_latest_answer
    _retry_native_rewrite_language = _retry_native_rewrite_language
    _rewrite_subject_query = QueryNormalizer._rewrite_subject_query
    _log_query_language_drift = _log_query_language_drift
    _set_effective_query_metadata = _set_effective_query_metadata
    _translate_query_to_english = _translate_query_to_english

    def __init__(
        self,
        *,
        language_map: dict[str, str],
        translations: dict[tuple[str, str], str],
        rewrite_normal: str,
        rewrite_strict: str,
    ) -> None:
        self._translation_backend = "argos"
        self._fileUtils = StubFileUtils(language_map)
        self.confidence_logger = StubConfidenceLogger()
        self.pretty = StubPrettyWriter()
        self.promptRewrite = StubPromptRewrite(rewrite_normal, rewrite_strict)
        self._translator = StubTranslator(translations)

    def _get_translator(self, backend: str) -> StubTranslator | None:
        _ = backend
        return self._translator

    def _drain_lang_detection_confidence_events(self, session: StubSession) -> None:
        for event in self._fileUtils.pop_lang_detection_events():
            self.confidence_logger.log_language_detection(session, event)

    def _generate_alternate_queries(
        self, _query: str, _session: StubSession
    ) -> list[str]:
        return []


def test_deterministic_resolution_does_not_invoke_rewriter_or_llm_alternates():
    shell = NormalizeShell(
        language_map={},
        translations={},
        rewrite_normal="wrong",
        rewrite_strict="wrong",
    )
    shell.promptRewrite.rewrite = Mock(side_effect=AssertionError("unexpected rewrite"))
    shell._generate_alternate_queries = Mock(
        side_effect=AssertionError("unexpected expansion")
    )
    session = StubSession("Are hedgehogs mammals?")
    session.referent_resolution = {"decisions": [{"pronoun": "they"}]}

    final, alternatives = shell._normalize_query(session, "Are they mammals?")

    assert final == "Are hedgehogs mammals?"
    assert alternatives == []
    assert session.effective_query_reason == "rewritten"
    shell.promptRewrite.rewrite.assert_not_called()
    shell._generate_alternate_queries.assert_not_called()


@pytest.mark.parametrize(
    "strict_candidate,expected_reason",
    [
        ("nonenglish retry", "initial failure"),
        ("", "initial failure"),
        ("english retry", "retry failure"),
    ],
)
def test_native_retry_keeps_reason_of_selected_rewrite(
    strict_candidate, expected_reason
):
    shell = NormalizeShell(
        language_map={
            "nonenglish": "german",
            "nonenglish retry": "german",
            "english retry": "english",
        },
        translations={},
        rewrite_normal="",
        rewrite_strict="",
    )
    session = StubSession("original")
    session.retrieval_language_mode = "NATIVE"

    def rewrite(s, *, strict_language=None):
        s.rewrite_was_underspecified = True
        s.rewrite_underspecified_reason = (
            "retry failure" if strict_language else "initial failure"
        )
        return strict_candidate if strict_language else "nonenglish"

    shell.promptRewrite.rewrite = rewrite
    shell._normalize_query(session, "original")
    assert session.rewrite_was_underspecified
    assert session.rewrite_underspecified_reason == expected_reason


@pytest.mark.parametrize("mode", ["ENGLISH", "NATIVE"])
@pytest.mark.parametrize("failure_kind", ["ambiguous_reference", "missing_referent"])
def test_unresolved_reference_is_not_guessed_again_during_language_enforcement(
    mode, failure_kind
):
    shell = NormalizeShell(
        language_map={"Hat es RAM?": "german"},
        translations={},
        rewrite_normal="",
        rewrite_strict="",
    )
    session = StubSession("Does it have RAM?")
    session.retrieval_language_mode = mode
    calls = []

    def rewrite(s, *, strict_language=None):
        calls.append(strict_language)
        s.rewrite_was_underspecified = True
        s.rewrite_failure_kind = failure_kind
        s.rewrite_underspecified_reason = 'the reference "es" could not be resolved'
        return "Hat es RAM?"

    shell.promptRewrite.rewrite = rewrite
    shell._normalize_query(session, "Does it have RAM?")
    assert calls == [None]
    assert session.rewrite_failure_kind == failure_kind
    assert (
        session.rewrite_underspecified_reason
        == 'the reference "es" could not be resolved'
    )


def test_inherited_subject_uses_its_own_language_and_skips_rewriting():
    subject = "compliance filters"
    command = "Mach ein Diagramm."
    shell = NormalizeShell(
        language_map={command: "german", subject: "english"},
        translations={(subject, "german"): "incorrect translation"},
        rewrite_normal="unwanted rewrite",
        rewrite_strict="unwanted retry",
    )
    session = StubSession(subject)
    session.user_query_input = command
    session.keyword_action_split = SimpleNamespace(subject_query=subject)
    session.subject_reuse_eligible = True

    final, _ = shell._normalize_query(session, command)

    assert final == subject
    assert session.user_language == "german"
    assert session.effective_query_reason == "rewritten"
    assert shell.promptRewrite.calls == []
    assert shell._translator.calls == []


def test_self_contained_split_does_not_retry_history_for_native_language_drift():
    query = "Welche Tiere werden beschrieben?"
    shell = NormalizeShell(
        language_map={query: "german"},
        translations={},
        rewrite_normal="Camel diet",
        rewrite_strict="Camel diet",
    )
    session = StubSession(query)
    session.user_query_input = "Find all animals and classify them."
    session.keyword_action_split = SimpleNamespace(subject_query=query)
    session.split_request_needs_context = False
    session.retrieval_language_mode = "NATIVE"

    final, _ = shell._normalize_query(session, session.user_query_input)

    assert final == query
    assert shell.promptRewrite.calls == []


class FetchShell:
    _is_native_retrieval = staticmethod(_is_native_retrieval)
    _fetch_local_docs = _fetch_local_docs
    shape_indexed_stage_queries = shape_indexed_stage_queries
    normalize_language_bucket = normalize_language_bucket
    _query_language_label = _query_language_label
    resolve_file_filter = staticmethod(resolve_file_filter)
    _run_indexed_retriever_with_guardrail = _run_indexed_retriever_with_guardrail
    mode_flags_for_local_retrievers = staticmethod(mode_flags_for_local_retrievers)
    _is_guardrail_query_active = staticmethod(_is_guardrail_query_active)
    _resolve_guardrail_queries = _resolve_guardrail_queries
    accumulate_retrieval_hit_counts = staticmethod(accumulate_retrieval_hit_counts)
    indexed_retriever_specs = indexed_retriever_specs
    run_indexed_local_retrievers = run_indexed_local_retrievers
    store_guardrail_retrieval_hit_counts = store_guardrail_retrieval_hit_counts

    def _expand_indexed_query_with_synonyms(self, query: str) -> str:
        return query

    def __init__(self, bm25_map: dict[str, list[StubDoc]]) -> None:
        self.pretty = StubPrettyWriter()
        self.persist_directory = "db"
        self.collection_name = "Test"

        class _Collection:
            def get(self, **kwargs: Any) -> dict[str, Any]:
                return {"metadatas": [{"Language": "en"}]}

        class _Config:
            def get_list(self, key: str, default: Any, **kwargs: Any) -> list[str]:
                return ["en"]

            def indirect_dict(
                self, key: str, default: Any, **kwargs: Any
            ) -> dict[str, Any]:
                return default

            indirect_list = get_list

        self.collection = _Collection()
        self.cfg = _Config()
        self.perf_logger = StubPerfLogger()
        self.bm25_retriever = StubBM25Runtime(bm25_map)
        self.graph_retriever = StubGraphRuntime()
        self.regex_retriever = StubRegexRuntime()
        self._translation_backend = "off"
        self._shared = StubSharedTranslate({})
        self.orchestrator = Orchestrator(self)

    def _vector_kwargs(self, _session: StubSession) -> dict[str, Any]:
        return {}

    def _print_bm25_debug(self, _docs: list[Any]) -> None:
        return None

    def _print_graph_debug(self, _docs: list[Any]) -> None:
        return None

    def _print_regex_debug(self, _docs: list[Any]) -> None:
        return None


class TestNormalizeQueryContract:
    @pytest.mark.parametrize("debug", [0, 3000])
    def test_native_rewrite_precedes_alternative_generation(
        self, monkeypatch, debug
    ) -> None:
        def check_session(session: Any, level: int) -> bool:
            return level == 3000 and session.debug_level == 3000

        monkeypatch.setattr(
            _DebugHelperStub,
            "check_session",
            staticmethod(check_session),
        )
        shell = NormalizeShell(
            language_map={"raw": "german", "resolved": "german"},
            translations={},
            rewrite_normal="resolved",
            rewrite_strict="resolved",
        )
        events = []
        original_rewrite = shell.promptRewrite.rewrite

        def rewrite(*args, **kwargs):
            events.append("rewrite")
            return original_rewrite(*args, **kwargs)

        def alternatives(query, session):
            events.append(("alternatives", query))
            return ["alternative"]

        shell.promptRewrite.rewrite = rewrite
        shell._generate_alternate_queries = alternatives
        session = StubSession("raw")
        session.retrieval_language_mode = "NATIVE"
        session.debug_level = debug
        shell._normalize_query(session, "raw")
        assert events == ["rewrite", ("alternatives", "resolved")]
        steps = [args[2] for args, _ in shell.pretty.calls if args[1] == "QueryPlan"]
        if debug == 3000:
            assert [message.split(":")[0] for message in steps] == [
                "Step 1",
                "Step 2",
                "Step 3",
            ]
            assert any(
                args[1] == "QueryPlan"
                and "Step 2: rewrite completed" in args[2]
                and kwargs.get("color") == "BROWN"
                for args, kwargs in shell.pretty.calls
            )
        else:
            assert steps == []

    def test_native_mode_keeps_query_language_without_translation(self) -> None:
        raw = "was ist eine schenkung mit auflage"
        rewritten = "was ist eine schenkung mit auflage im erbrecht"
        shell = NormalizeShell(
            language_map={raw: "german", rewritten: "german"},
            translations={(raw, "german"): "What is a gift with circumstance"},
            rewrite_normal=rewritten,
            rewrite_strict="should not be used",
        )
        session = StubSession(raw)
        session.retrieval_language_mode = "NATIVE"

        final_query, _ = shell._normalize_query(session, user_query_original=raw)

        assert final_query == rewritten
        assert session.retrieval_language == "german"
        assert session.history_rewrite_input_query == raw
        assert shell._translator.calls == []
        assert shell.promptRewrite.calls == [False]

    def test_tracks_user_and_retrieval_languages(self) -> None:
        raw = "was essen igel"
        history_rewrite_input_query = "what do hedgehogs eat"
        rewritten_non_en = "was essen igel im winter"
        rewritten_strict_en = "what do hedgehogs eat in winter?"

        shell = NormalizeShell(
            language_map={
                raw: "german",
                history_rewrite_input_query: "english",
                rewritten_non_en: "german",
                rewritten_strict_en: "english",
            },
            translations={
                (raw, "german"): history_rewrite_input_query,
                (rewritten_non_en, "german"): rewritten_strict_en,
            },
            rewrite_normal=rewritten_non_en,
            rewrite_strict=rewritten_strict_en,
        )
        session = StubSession(raw)

        final_query, alt = shell._normalize_query(session, user_query_original=raw)

        assert final_query == rewritten_strict_en
        assert alt == []
        assert session.user_language == "german"
        assert session.current_query_lang == "german"
        assert session.retrieval_language == "english"
        assert session.history_rewrite_input_query == history_rewrite_input_query
        assert session.history_rewrite_output_query == rewritten_non_en
        assert session.rewrite_language == "german"
        assert session.final_retrieval_query == rewritten_strict_en
        assert not hasattr(session, "t2_query")
        assert session.effective_query_reason == "translated+rewritten"
        assert shell.promptRewrite.calls == [False]
        assert shell._translator.calls == [
            (raw, "en", "german"),
            (rewritten_non_en, "en", "german"),
        ]

    def test_translates_rewrite_without_retrying_resolution(self) -> None:
        raw = "was essen igel"
        history_rewrite_input_query = "what do hedgehogs eat"
        rewritten_non_en = "was essen igel im winter"
        final_retrieval_query = "what do hedgehogs eat in winter"

        shell = NormalizeShell(
            language_map={
                raw: "german",
                history_rewrite_input_query: "english",
                rewritten_non_en: "german",
                final_retrieval_query: "english",
            },
            translations={
                (raw, "german"): history_rewrite_input_query,
                (rewritten_non_en, "german"): final_retrieval_query,
            },
            rewrite_normal=rewritten_non_en,
            rewrite_strict=rewritten_non_en,
        )
        session = StubSession(raw)

        final_query, _ = shell._normalize_query(session, user_query_original=raw)

        assert final_query == final_retrieval_query
        assert session.rewrite_language == "german"
        assert session.final_retrieval_query == final_retrieval_query
        assert shell.promptRewrite.calls == [False]
        assert shell._translator.calls == [
            (raw, "en", "german"),
            (rewritten_non_en, "en", "german"),
        ]

    def test_native_language_drift_still_retries_without_translation(self) -> None:
        raw = "Was essen sie?"
        drifted = "What do hedgehogs eat?"
        resolved = "Was essen Igel?"
        shell = NormalizeShell(
            language_map={raw: "german", drifted: "english", resolved: "german"},
            translations={},
            rewrite_normal=drifted,
            rewrite_strict=resolved,
        )
        session = StubSession(raw)
        session.retrieval_language_mode = "NATIVE"

        final, _ = shell._normalize_query(session, raw)

        assert final == resolved
        assert session.history_rewrite_output_query == resolved
        assert session.rewrite_language == session.retrieval_language == "german"
        assert session.effective_query_reason == "rewritten"
        assert shell.promptRewrite.calls == [False, True]
        assert shell._translator.calls == []

    def test_missing_translator_warns_without_another_rewrite(self) -> None:
        rewritten = "Was essen Igel?"
        shell = NormalizeShell(
            language_map={rewritten: "german"},
            translations={},
            rewrite_normal=rewritten,
            rewrite_strict="unwanted retry",
        )
        shell._get_translator = Mock(return_value=None)
        session = StubSession("What do they eat?")

        final, _ = shell._normalize_query(session, "What do they eat?")

        assert final == rewritten
        assert shell.promptRewrite.calls == [False]
        assert any(
            args[0] == "W" and "no translator is active" in args[2]
            for args, _ in shell.pretty.calls
        )

    def test_post_rewrite_translation_failure_propagates_without_retry(self) -> None:
        rewritten = "Was essen Igel?"
        shell = NormalizeShell(
            language_map={rewritten: "german"},
            translations={},
            rewrite_normal=rewritten,
            rewrite_strict="unwanted retry",
        )
        shell._translator.translate_text = Mock(
            side_effect=QueryTranslationError("translation unavailable")
        )
        session = StubSession("What do they eat?")

        with pytest.raises(QueryTranslationError, match="translation unavailable"):
            shell._normalize_query(session, "What do they eat?")

        assert shell.promptRewrite.calls == [False]
        shell._translator.translate_text.assert_called_once_with(
            rewritten, target_lang="en", source_lang="german"
        )


class TestDualQueryFusion:
    def test_runs_post_rewrite_and_orig_translated_bm25_legs_and_logs_topk(
        self,
    ) -> None:
        final_retrieval_query = "what do hedgehogs eat in winter"
        history_rewrite_input_query = "what do hedgehogs eat"

        shell = FetchShell(
            bm25_map={
                final_retrieval_query: [StubDoc("A"), StubDoc("B")],
                history_rewrite_input_query: [StubDoc("B"), StubDoc("C")],
            }
        )
        session = StubSession(query=final_retrieval_query)

        vector_docs, bm25_docs, graph_docs, regex_docs = shell._fetch_local_docs(
            session,
            retrieve_mode="BM25",
            main_retrieval_query=final_retrieval_query,
            alternate_queries=[],
            flow_translation_source_query=history_rewrite_input_query,
        )

        assert vector_docs == []
        assert graph_docs == []
        assert regex_docs == []
        assert shell.bm25_retriever.queries == [
            final_retrieval_query,
            history_rewrite_input_query,
        ]
        assert session.guardrail_retrieval_hit_count == 2
        assert session.main_retrieval_hit_count == 2
        for alias in (
            "retrieval_top_k_seed_query",
            "retrieval_top_k_final_query",
            "retrieval_top_k_before_t2",
            "retrieval_top_k_after_t2",
        ):
            assert not hasattr(session, alias)
        assert {d.metadata["id"] for d in bm25_docs} == {"A", "B", "C"}

    def test_skips_guardrail_leg_when_queries_match(self) -> None:
        query = "what do hedgehogs eat"
        shell = FetchShell(bm25_map={query: [StubDoc("A")]})
        session = StubSession(query=query)

        _, bm25_docs, _, regex_docs = shell._fetch_local_docs(
            session,
            retrieve_mode="BM25",
            main_retrieval_query=query,
            alternate_queries=[],
            flow_translation_source_query=query,
        )

        assert shell.bm25_retriever.queries == [query]
        assert len(bm25_docs) == 1
        assert regex_docs == []
        assert session.guardrail_retrieval_hit_count is None
        assert session.main_retrieval_hit_count is None


class TestIndexedStageQueryShaping:
    def test_native_mode_translates_from_query_language_and_skips_same_bucket(
        self,
    ) -> None:
        shell = FetchShell(bm25_map={})
        shell._translation_backend = "argos"
        shared = StubSharedTranslate({("Q2", "en", "de"): "Q2|en"})
        shell._shared = shared
        expanded: list[str] = []
        shell._expand_indexed_query_with_synonyms = lambda q: expanded.append(q) or q
        session = StubSession(query="Q2")
        session.retrieval_language_mode = "NATIVE"
        session.retrieval_language = "german"

        same_primary, _ = shell.shape_indexed_stage_queries(
            session,
            language_bucket="german",
            main_retrieval_query="Q2",
            secondary_guardrail_query="Q2",
        )
        en_primary, _ = shell.shape_indexed_stage_queries(
            session,
            language_bucket="english",
            main_retrieval_query="Q2",
            secondary_guardrail_query="Q2",
        )

        assert same_primary == "Q2"
        assert en_primary == "Q2|en"
        assert shared.calls == [("Q2", "en", "de")]
        assert expanded == []

    def test_translates_non_english_bucket_when_argos_enabled(self) -> None:
        shell = FetchShell(bm25_map={})
        shell._translation_backend = "argos"
        shared = StubSharedTranslate(
            {
                ("Q2", "de", "en"): "Q2|de",
                ("Q1", "de", "en"): "Q1|de",
            }
        )
        shell._shared = shared

        main_retrieval_query, secondary_guardrail_query = (
            shell.shape_indexed_stage_queries(
                StubSession(query="Q2"),
                language_bucket="german",
                main_retrieval_query="Q2",
                secondary_guardrail_query="Q1",
            )
        )

        assert main_retrieval_query == "Q2|de"
        assert secondary_guardrail_query == "Q1|de"
        assert shared.calls == [
            ("Q2", "de", "en"),
            ("Q1", "de", "en"),
        ]

    def test_keeps_queries_for_english_bucket(self) -> None:
        shell = FetchShell(bm25_map={})
        shell._translation_backend = "argos"
        shared = StubSharedTranslate(
            {
                ("Q2", "de", "en"): "Q2|de",
                ("Q1", "de", "en"): "Q1|de",
            }
        )
        shell._shared = shared

        main_retrieval_query, secondary_guardrail_query = (
            shell.shape_indexed_stage_queries(
                StubSession(query="Q2"),
                language_bucket="english",
                main_retrieval_query="Q2",
                secondary_guardrail_query="Q1",
            )
        )

        assert main_retrieval_query == "Q2"
        assert secondary_guardrail_query == "Q1"
        assert shared.calls == []

    def test_accepts_successful_unchanged_translation_for_identifiers(self) -> None:
        shell = FetchShell(bm25_map={})
        shell._translation_backend = "argos"
        shell._shared = StubSharedTranslate({})

        first_primary, first_guardrail = shell.shape_indexed_stage_queries(
            StubSession(query="Q2"),
            language_bucket="german",
            main_retrieval_query="Q2",
            secondary_guardrail_query="Q1",
        )
        second_primary, second_guardrail = shell.shape_indexed_stage_queries(
            StubSession(query="Q2"),
            language_bucket="german",
            main_retrieval_query="Q2",
            secondary_guardrail_query="Q1",
        )

        assert first_primary == "Q2"
        assert first_guardrail == "Q1"
        assert second_primary == "Q2"
        assert second_guardrail == "Q1"

        warning_messages = [
            str(args[2])
            for args, _kwargs in shell.pretty.calls
            if len(args) >= 3 and args[1] == "Translate"
        ]
        unchanged_warnings = [
            message
            for message in warning_messages
            if "Indexed query translation for en->de returned unchanged text" in message
        ]
        assert unchanged_warnings == []

    def test_propagates_translation_failure_to_the_shared_policy(self) -> None:
        class _FailingShared:
            lang_name_to_code: dict[str, str] = {
                "english": "en",
                "german": "de",
            }

            def translate_query_text(
                self,
                _text: str,
                _target_lang: str,
                _source_lang: str = "auto",
            ) -> str:
                raise RuntimeError("missing model files")

        shell = FetchShell(bm25_map={})
        shell._translation_backend = "argos"
        shell._shared = _FailingShared()

        with pytest.raises(QueryTranslationError, match="missing model files"):
            shell.shape_indexed_stage_queries(
                StubSession(query="Q2"),
                language_bucket="german",
                main_retrieval_query="Q2",
                secondary_guardrail_query="Q1",
            )


class TestLocalRetrieverModeFlags:
    @pytest.mark.parametrize(
        ("mode", "expected"),
        [
            ("ALL", (True, True, True, True)),
            ("VECTOR", (True, False, False, False)),
            ("BM25_GRAPH", (False, True, True, False)),
            ("regex_vector", (True, False, False, True)),
            ("WEB", (False, False, False, False)),
        ],
    )
    def test_mode_flags(
        self, mode: str, expected: tuple[bool, bool, bool, bool]
    ) -> None:
        assert FetchShell.mode_flags_for_local_retrievers(mode) == expected


class TestGuardrailActivation:
    @pytest.mark.parametrize(
        ("primary", "guardrail", "expected"),
        [
            ("what do hedgehogs eat", "what do hedgehogs eat", False),
            ("what do hedgehogs eat", "what do hedgehogs eat in winter", True),
            ("What Do Hedgehogs Eat", "what do hedgehogs eat", False),
            ("what do hedgehogs eat", "", False),
        ],
    )
    def test_is_guardrail_query_active(
        self,
        primary: str,
        guardrail: str,
        expected: bool,
    ) -> None:
        assert FetchShell._is_guardrail_query_active(primary, guardrail) is expected


class TestGuardrailQueryResolution:
    @pytest.mark.parametrize(
        ("main_retrieval_query", "history_rewrite_input_query", "expected"),
        [
            (
                "what do hedgehogs eat",
                "what do hedgehogs eat",
                ("what do hedgehogs eat", "what do hedgehogs eat", False),
            ),
            (
                "what do hedgehogs eat in winter",
                "what do hedgehogs eat",
                ("what do hedgehogs eat in winter", "what do hedgehogs eat", True),
            ),
            (
                "what do hedgehogs eat",
                "  what do hedgehogs eat in winter  ",
                ("what do hedgehogs eat", "what do hedgehogs eat in winter", True),
            ),
        ],
    )
    def test_resolve_guardrail_queries(
        self,
        main_retrieval_query: str,
        history_rewrite_input_query: str,
        expected: tuple[str, str, bool],
    ) -> None:
        shell = FetchShell(bm25_map={})
        assert (
            shell._resolve_guardrail_queries(
                main_retrieval_query=main_retrieval_query,
                flow_translation_source_query=history_rewrite_input_query,
            )
            == expected
        )


class TestTopKAccumulator:
    @pytest.mark.parametrize(
        ("start_orig", "start_post", "add_orig", "add_post", "expected"),
        [
            (0, 0, 2, 3, (2, 3)),
            (2, 3, 1, 4, (3, 7)),
            (10, 12, 0, 0, (10, 12)),
        ],
    )
    def test_accumulate_topk_counts(
        self,
        start_orig: int,
        start_post: int,
        add_orig: int,
        add_post: int,
        expected: tuple[int, int],
    ) -> None:
        assert (
            FetchShell.accumulate_retrieval_hit_counts(
                start_orig,
                start_post,
                add_orig,
                add_post,
            )
            == expected
        )
