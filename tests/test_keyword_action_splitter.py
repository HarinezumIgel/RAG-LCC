# pyright: reportArgumentType=false, reportAttributeAccessIssue=false
# pyright: reportUnknownMemberType=false, reportUnknownVariableType=false
"""Focused decomposition, local dispatch, coverage and answer-wiring regressions."""

from __future__ import annotations

import json
import threading
from types import SimpleNamespace
from typing import Any
from unittest.mock import MagicMock

import pytest
from langchain_core.documents import Document

from Chat.Chatter import Chatter
from Chat.Query.KeywordActionSplitter import KeywordActionSplit, KeywordActionSplitter
from Chat.RAGChatImpl import RAGChatImpl
from Config.Config import Config
from Configuration.Config_KeywordActionSplitter import (
    _KEYWORD_ACTION_SPLITTER,
    _PROMPT_KEYWORD_ACTION_SPLITTER,
)
from Configuration.Config_RAGChat_Prompts import (
    _PROMPT_KEYWORD_ACTION_ANSWER,
    _PROMPT_KEYWORD_ACTION_OPERATION,
)
from Globals.Session import Session
from Gui.Colors import BROWN
from Helpers.FileUtils import FileUtils
from Orchestrator.Orchestrator import Orchestrator
from Orchestrator.FlowVisionalizer import FlowVisionalizer
from Orchestrator.OrchestratorTypes import (
    LocalStageInputs,
    OriginalQueryLeg,
    VectorStageResult,
)
from Strategies.HomeBrewChunkSelector import ScoreRankedSelector, PerFileCapSelector


def _payload() -> dict[str, Any]:
    return {
        "requires_previous_context": False,
        "subject_query": "Where do hedgehogs live and what do they eat?",
        "retrieval_queries": ["Where do hedgehogs live?", "What do hedgehogs eat?"],
        "action_part": "Create a list of foods hedgehogs eat.",
        "answer_instruction": "Using only the retrieved context, describe where hedgehogs live and list foods hedgehogs eat.",
        "entities": ["hedgehogs"],
        "key_words": ["hedgehog", "habitat", "diet"],
    }


@pytest.fixture
def splitter() -> KeywordActionSplitter:
    cfg: Any = object.__new__(Config)
    cfg._initialized = True
    cfg._lock = threading.RLock()
    cfg.cfg = {
        "_QUERY_REWRITE": {"mode": "last_answer"},
        "_KEYWORD_ACTION_SPLITTER": _KEYWORD_ACTION_SPLITTER,
        "_PROMPT_KEYWORD_ACTION_SPLITTER": _PROMPT_KEYWORD_ACTION_SPLITTER,
        "_PROMPT_KEYWORD_ACTION_ANSWER": _PROMPT_KEYWORD_ACTION_ANSWER,
        "_PROMPT_KEYWORD_ACTION_OPERATION": _PROMPT_KEYWORD_ACTION_OPERATION,
    }
    cfg.args = {}
    cfg.pretty = MagicMock()
    result = object.__new__(KeywordActionSplitter)
    result.cfg = cfg
    result.pretty = MagicMock()
    result.file_utils = object.__new__(FileUtils)
    result.helpers = MagicMock()
    result.helpers.get_model_args.return_value = {"MODEL": "test"}
    result.helpers.get_active_endpoint_args.return_value = {"OLLAMA_USES_GPU": True}
    result.llm_caller = MagicMock()
    result.token_budget = MagicMock()
    result.token_budget.get_effective_context_limit.return_value = 4096
    result.perf_logger = MagicMock()
    return result


def _session(split: KeywordActionSplit | None = None) -> Any:
    return SimpleNamespace(
        query="Where do hedgehogs live and what do they eat? Create a list of foods.",
        user_query_original="Where do hedgehogs live and what do they eat? Create a list of foods.",
        history_rewrite_input_query="Where do hedgehogs live and what do they eat? Create a list of foods.",
        history_rewrite_output_query=None,
        history_rewrite_query_pairs=[],
        retrieval_language="english",
        enable_pronoun_substitution=True,
        debug_level=3000,
        debug_mode="is",
        keyword_action_split=split,
        keyword_action_query_ids={},
        keyword_action_scores={},
        keyword_action_language_queries={},
        keyword_action_status="not_run",
        keyword_action_local_needs=0,
        keyword_action_keyword_leg=False,
    )


def test_shared_json_parser_and_complete_instruction(
    splitter: KeywordActionSplitter,
) -> None:
    result = splitter.parse("```json\n" + json.dumps(_payload()) + "\n```")
    assert result.retrieval_queries == _payload()["retrieval_queries"]
    assert "live" in result.answer_instruction and "foods" in result.answer_instruction
    assert splitter.parse(json.dumps(_payload()).replace('"', "'")) == result


@pytest.mark.parametrize(
    "update",
    [
        {"intent": "retrieve_and_transform"},
        {"requires_previous_context": "false"},
        {"requires_previous_context": 0},
        {"requires_previous_context": None},
        {"action_part": ""},
        {"retrieval_queries": [123]},
        {"answer_instruction": None},
        {"answer_instruction": "Hedgehogs live in forests and eat insects."},
        {"retrieval_queries": ["need " + str(i) for i in range(9)]},
        {"subject_query": "", "retrieval_queries": []},
        {"key_words": [f"keyword {i}" for i in range(9)]},
    ],
)
def test_invalid_contract_rejected(
    splitter: KeywordActionSplitter, update: dict[str, Any]
) -> None:
    payload = _payload()
    payload.update(update)
    with pytest.raises(ValueError):
        splitter.parse(json.dumps(payload))


def test_missing_history_dependency_flag_rejected(
    splitter: KeywordActionSplitter,
) -> None:
    payload = _payload()
    del payload["requires_previous_context"]
    with pytest.raises(ValueError, match="requires_previous_context"):
        splitter.parse(json.dumps(payload))


def test_generic_keywords_are_removed_without_losing_valid_decomposition(
    splitter: KeywordActionSplitter,
) -> None:
    payload = _payload()
    payload["key_words"] = [
        "hedgehog",
        " LIST ",
        "habitat",
        "Create",
        "diet",
        "card list",
    ]
    result = splitter.parse(json.dumps(payload))
    assert result.key_words == ["hedgehog", "habitat", "diet", "card list"]
    assert result.retrieval_queries == payload["retrieval_queries"]
    assert result.action_part == payload["action_part"]
    assert result.answer_instruction == payload["answer_instruction"]
    assert splitter.pretty.write.call_args.args[0] == "W"
    assert "['LIST', 'Create']" in splitter.pretty.write.call_args.args[2]


def test_keyword_cleanup_does_not_invent_replacement_keywords(
    splitter: KeywordActionSplitter,
) -> None:
    payload = _payload()
    payload["key_words"] = ["animal", "mammal", "list"]
    result = splitter.parse(json.dumps(payload))
    assert result.key_words == ["animal", "mammal"]
    assert "['list']" in splitter.pretty.write.call_args.args[2]


def test_missing_queries_with_keywords_uses_subject_not_format_terms(
    splitter: KeywordActionSplitter,
) -> None:
    payload = _payload()
    payload.update(
        subject_query="them",
        retrieval_queries=[],
        key_words=["diagram", "mermaid"],
        action_part="Create a mermaid diagram.",
    )
    result = splitter.parse(json.dumps(payload))
    assert result.retrieval_queries == ["them"]
    assert result.key_words == []
    assert result.action_part == "Create a mermaid diagram."
    assert "discarding the unpaired keywords" in splitter.pretty.write.call_args.args[2]


@pytest.mark.parametrize(
    "level,mode,visible",
    [
        (0, "is", False),
        (1000, "is", False),
        (2900, "is", False),
        (3000, "is", True),
        (3000, "ge", True),
        (4000, "le", True),
        (4000, "ge", False),
    ],
)
def test_call_language_pronoun_contract_and_debug_messages(
    splitter: KeywordActionSplitter,
    level: int,
    mode: str,
    visible: bool,
) -> None:
    session = _session()
    session.debug_level = level
    session.debug_mode = mode
    session.retrieval_language = "german"
    session.enable_pronoun_substitution = False
    splitter.llm_caller.call_llm.return_value = {"content": json.dumps(_payload())}
    assert splitter.split(session) is not None
    request = splitter.llm_caller.call_llm.call_args.kwargs
    assert "MUST be in german" in request["prompt"]
    assert "Pronoun substitution enabled: False" in request["prompt"]
    assert request["streaming"] is False
    assert request["model_role"] == "_ACTIVE_LLM_REWRITE_PROMPT"
    messages = splitter.pretty.write.call_args_list
    assert len(messages) == int(visible)
    if visible:
        assert messages[0].args[2] == (
            "Query: Where do hedgehogs live?\nQuery: What do hedgehogs eat?\n"
            "Action: Create a list of foods hedgehogs eat."
        )
    assert session.query == session.user_query_original


@pytest.mark.parametrize("action_part", [None, "Create a list of foods hedgehogs eat."])
def test_decomposition_has_readable_fields(
    splitter: KeywordActionSplitter, action_part: str | None
) -> None:
    payload = _payload()
    payload["action_part"] = action_part
    splitter.llm_caller.call_llm.return_value = {"content": json.dumps(payload)}
    session = _session()
    session.debug_level = 3000
    assert splitter.split(session) is not None
    message = splitter.pretty.write.call_args.args[2]
    assert message.splitlines() == [
        "Query: Where do hedgehogs live?",
        "Query: What do hedgehogs eat?",
        f"Action: {action_part or '(none)'}",
    ]


@pytest.mark.parametrize("response", [{"content": "not JSON"}, {"error": "offline"}])
def test_failures_warn_even_with_debug_off(
    splitter: KeywordActionSplitter, response: dict[str, str]
) -> None:
    session = _session()
    session.debug_level = 0
    splitter.llm_caller.call_llm.return_value = response
    assert splitter.split(session) is None
    assert splitter.pretty.write.call_args.args[0] == "W"
    assert (
        "unable to safely identify the retrieval subject"
        in splitter.pretty.write.call_args.args[2]
    )


def test_plain_retrieval_needs_no_action(splitter: KeywordActionSplitter) -> None:
    payload = _payload()
    payload.update(
        subject_query="hedgehogs",
        retrieval_queries=["hedgehogs"],
        action_part=None,
        answer_instruction="Using only the retrieved context, show the hedgehogs.",
    )
    splitter.llm_caller.call_llm.return_value = {"content": json.dumps(payload)}

    result = splitter.split(_session())

    assert result is not None
    assert result.action_part is None
    assert result.subject_query == "hedgehogs"


def test_unresolved_subject_needs_no_invented_keywords(
    splitter: KeywordActionSplitter,
) -> None:
    payload = _payload()
    payload.update(subject_query="of it", retrieval_queries=["of it"], key_words=[])
    result = splitter.parse(json.dumps(payload))
    assert result.subject_query == "of it"
    assert result.key_words == []


@pytest.mark.parametrize(
    ("user_request", "final_query"),
    [
        (
            "what animals are contained in the documents",
            "what animals are contained in the documents",
        ),
        (
            "create a mermaid diagram showing them",
            "create a mermaid diagram showing hedgehogs and fish",
        ),
        (
            "Are they mammals?",
            "Are hedgehogs and fish mammals?",
        ),
    ],
)
def test_splitter_separates_request_before_rewriting(
    splitter: KeywordActionSplitter,
    monkeypatch: pytest.MonkeyPatch,
    user_request: str,
    final_query: str,
) -> None:
    import importlib
    from test_orchestrator import HostStub, StubSession

    payload = _payload()
    payload.update(
        subject_query=final_query,
        retrieval_queries=[final_query],
        entities=[],
        key_words=[],
    )
    splitter.llm_caller.call_llm.return_value = {"content": json.dumps(payload)}
    module = importlib.import_module("Orchestrator.Orchestrator")
    monkeypatch.setattr(module, "KeywordActionSplitter", lambda **_kwargs: splitter)

    host = HostStub()
    host.cfg = splitter.cfg
    host.helperInstance = MagicMock()
    host.promptRewrite = MagicMock()
    host._detect_raw_query_language = MagicMock(return_value="english")
    host._prepare_session = MagicMock(return_value=user_request)
    host._normalize_query = MagicMock(return_value=(final_query, []))
    session: Any = StubSession()
    session.query = session.user_query_input = user_request
    session.history_rewrite_input_query = "What animals are described in the documents?"
    session.enable_keyword_action_splitter = True
    session.user_language = session.retrieval_language = "english"
    session.enable_pronoun_substitution = True
    session.rewrite_was_underspecified = False

    orchestrator = Orchestrator(host)
    plan = orchestrator._resolve_plan(session)

    assert plan is not None
    assert plan.final_query == final_query
    assert session.keyword_action_split.retrieval_queries == [final_query]
    assert session.keyword_action_split.key_words == []
    assert session.keyword_action_split.action_part == payload["action_part"]
    host.promptRewrite.rewrite.assert_not_called()
    assert splitter.llm_caller.call_llm.call_count == 1
    prompt = splitter.llm_caller.call_llm.call_args.kwargs["prompt"]
    assert '"accepted_rewrite": ""' in prompt
    assert f'"original_request": "{user_request}"' in prompt
    assert '"translated_request": ""' in prompt


@pytest.mark.parametrize("deterministic", [False, True])
@pytest.mark.parametrize(
    "level,mode,visible",
    [
        (0, "is", False),
        (2800, "is", False),
        (2900, "is", True),
        (3000, "le", True),
        (3000, "ge", False),
    ],
)
def test_final_query_and_action_debug_for_both_resolution_paths(
    splitter: KeywordActionSplitter,
    monkeypatch: pytest.MonkeyPatch,
    deterministic: bool,
    level: int,
    mode: str,
    visible: bool,
) -> None:
    from test_orchestrator import HostStub

    splitter.cfg.cfg["_QUERY_REWRITE"] = {
        "mode": "salient" if deterministic else "last_answer"
    }
    splitter.split = MagicMock(
        return_value=KeywordActionSplit(
            ["Where do hedgehogs live?", "What do hedgehogs eat?"],
            "Create a table.",
            "Using only the retrieved context, create a table.",
            ["hedgehogs"],
            [],
            "hedgehog habitat and diet",
        )
    )
    monkeypatch.setattr(
        "Orchestrator.Orchestrator.KeywordActionSplitter", lambda **_kwargs: splitter
    )
    host = HostStub()
    host.cfg = splitter.cfg
    host.helperInstance = MagicMock()
    host.promptRewrite = SimpleNamespace(_nlp_for_session=MagicMock())
    host._prepare_session = MagicMock(return_value="Tell me about hedgehogs in a table")
    host._detect_raw_query_language = MagicMock(return_value="english")
    host._normalize_query = MagicMock(
        side_effect=lambda s, _: (f"normalized {s.query}", [])
    )

    def resolve(session: Session, query: str) -> str:
        session.referent_resolution = {"decisions": []}
        return query

    host._resolve_referents = MagicMock(side_effect=resolve)
    session = Session()
    session.query = "Tell me about hedgehogs in a table"
    session.user_language = session.retrieval_language = "english"
    session.enable_keyword_action_splitter = True
    session.debug_level = level
    session.debug_mode = mode
    orchestrator = Orchestrator(host)
    orchestrator.orchestratorMessages = SimpleNamespace(
        write=host.pretty.write,
        trace=MagicMock(),
        trace_stage=MagicMock(),
        emit_query_language_rewrite_status=MagicMock(),
    )

    plan = orchestrator._normalize_user_query(session)

    assert host._resolve_referents.called is deterministic
    assert plan.final_query == (
        "normalized Where do hedgehogs live?\nnormalized What do hedgehogs eat?"
    )
    logs = [
        str(args[2])
        for args, _ in host.pretty.calls
        if args[1] == "QueryRewrite"
        and "Final rewritten retrieval query" in str(args[2])
    ]
    assert bool(logs) is visible
    if visible:
        assert "before retrieval gates" in logs[0]
        assert "1: 'normalized Where do hedgehogs live?'" in logs[0]
        assert "2: 'normalized What do hedgehogs eat?'" in logs[0]
        assert "Final action: 'Create a table.'" in logs[0]


@pytest.mark.parametrize(
    "mode,split,expected",
    [
        ("disabled", None, "(not separately extracted)"),
        (
            "no_action",
            KeywordActionSplit(
                ["What do hedgehogs eat?"],
                None,
                "Using only the retrieved context, answer the question.",
                [],
                [],
                "What do hedgehogs eat?",
            ),
            "(none)",
        ),
        ("failed", None, "(unavailable)"),
        (
            "no_subject",
            KeywordActionSplit(
                [],
                "Create a table.",
                "Using only the retrieved context, create a table.",
                [],
                [],
                "",
            ),
            "'Create a table.' (not finalized)",
        ),
    ],
)
def test_final_query_debug_reports_missing_or_unfinalized_actions(
    splitter: KeywordActionSplitter,
    monkeypatch: pytest.MonkeyPatch,
    mode: str,
    split: KeywordActionSplit | None,
    expected: str,
) -> None:
    from test_orchestrator import HostStub

    splitter.cfg.cfg["_QUERY_REWRITE"] = {"mode": "last_answer"}
    splitter.split = MagicMock(return_value=split)
    monkeypatch.setattr(
        "Orchestrator.Orchestrator.KeywordActionSplitter", lambda **_kwargs: splitter
    )
    host = HostStub()
    host.cfg = splitter.cfg
    host.helperInstance = MagicMock()
    host.promptRewrite = SimpleNamespace(_nlp_for_session=MagicMock(), enabled=True)
    host._prepare_session = MagicMock(return_value="What do hedgehogs eat?")
    host._detect_raw_query_language = MagicMock()
    host._normalize_query = MagicMock(return_value=("normalized question", []))
    session = Session()
    session.query = "What do hedgehogs eat?"
    session.user_language = session.retrieval_language = "english"
    session.enable_keyword_action_splitter = mode != "disabled"
    session.use_chat_context = False
    session.debug_level = 2900
    session.debug_mode = "is"
    orchestrator = Orchestrator(host)
    orchestrator.orchestratorMessages = SimpleNamespace(
        write=host.pretty.write,
        trace=MagicMock(),
        trace_stage=MagicMock(),
        emit_query_language_rewrite_status=MagicMock(),
    )

    plan = orchestrator._normalize_user_query(session)

    output = next(
        str(args[2])
        for args, _ in host.pretty.calls
        if args[1] == "QueryRewrite"
        and "Final rewritten retrieval query" in str(args[2])
    )
    assert f"Final action: {expected}" in output
    if mode in ("failed", "no_subject"):
        assert plan.final_query == ""
        assert "(unavailable)" in output
    else:
        assert plan.final_query == "normalized question"
        assert "'normalized question'" in output


@pytest.mark.parametrize(
    ("user_request", "question", "resolved", "action", "outcome"),
    [
        (
            "which eat plants",
            "which eat plants",
            "Which of chimpanzees, orangutans, gorillas, cats, hedgehogs, dogs and elephants eat plants?",
            None,
            "retrieve",
        ),
        (
            "Which eat plants? create a table",
            "Which eat plants?",
            "Which of chimpanzees, orangutans, gorillas, cats, hedgehogs, dogs and elephants eat plants?",
            "create a table",
            "retrieve",
        ),
        (
            "which eat plants",
            "which eat plants",
            "which eat plants",
            None,
            "no_history",
        ),
        (
            "which of the found animals bark?",
            "which of the found animals bark?",
            "which of chimpanzees, orangutans, gorillas, cats, hedgehogs, dogs and elephants bark?",
            None,
            "retrieve",
        ),
        (
            "from the found animals, tell which are mammals. create a table",
            "Which of the found animals are mammals?",
            "Which of chimpanzees, orangutans, gorillas, cats, hedgehogs, dogs and elephants are mammals?",
            "create a table",
            "retrieve",
        ),
        (
            "Which of them bark? create a table",
            "Which of them bark?",
            "Which dragons bark?",
            "create a table",
            "invented",
        ),
        (
            "Which of them bark?",
            "Which of them bark?",
            "Which of them bark?",
            None,
            "unresolved",
        ),
        (
            "Are they mammals?",
            "Are they mammals?",
            "Are they mammals?",
            None,
            "no_history",
        ),
        (
            "do they eat meat",
            "do they eat meat",
            "do Chimpanzees, Orangutans, Gorillas, Cats, Hedgehogs, Dogs and Elephants eat meat",
            None,
            "retrieve",
        ),
        (
            "Do they eat meat? create a table",
            "Do they eat meat?",
            "Do Chimpanzees, Orangutans, Gorillas, Cats, Hedgehogs, Dogs and Elephants eat meat?",
            "create a table",
            "retrieve",
        ),
        (
            "do they eat meat",
            "do they eat meat",
            "do they eat meat",
            None,
            "no_history",
        ),
    ],
)
def test_split_followups_rewrite_questions_only_and_gate_before_retrieval(
    splitter: KeywordActionSplitter,
    monkeypatch: pytest.MonkeyPatch,
    user_request: str,
    question: str,
    resolved: str,
    action: str | None,
    outcome: str,
) -> None:
    import importlib
    import spacy
    from Chat.RetrievalGate import RetrievalGate
    from Chat.Query.QueryNormalizer import QueryNormalizer
    from Chat.Query.SubjectQuery import analyze_subject_query
    from test_orchestrator import HostStub, StubSession
    from test_prompt_rewrite import _json_resp, _make_rewriter
    from test_query_language_contract import NormalizeShell

    pytest.importorskip("en_core_web_sm")
    nlp = spacy.load("en_core_web_sm")
    previous_answer = (
        "| Animal | Mammal Status |\n| --- | --- |\n"
        "| Chimpanzees | Yes |\n| Orangutans | Yes |\n| Gorillas | Yes |\n"
        "| Cats | Yes |\n| Hedgehogs | Yes |\n| Dogs | Yes |\n| Elephants | Yes |"
    )
    payload = _payload()
    payload.update(
        requires_previous_context=True,
        subject_query=question,
        retrieval_queries=[question],
        key_words=[],
        entities=[],
        action_part=action,
        answer_instruction=f"Using only the retrieved context, answer: {question}",
    )
    splitter.llm_caller.call_llm.return_value = {"content": json.dumps(payload)}
    if question == "which eat plants" or question.lower().startswith("do they"):
        invented = dict(payload)
        if question == "which eat plants":
            invented.update(
                subject_query="Which animals eat plants?",
                retrieval_queries=["Which animals eat plants?"],
                entities=["animals", "plants"],
            )
        else:
            # Only literal entities are reported, so entity grounding alone
            # cannot catch the splitter replacing "they" with generic "animals".
            invented.update(
                subject_query="Do animals eat meat?",
                retrieval_queries=["Do animals eat meat?"],
                entities=["meat"],
            )
        splitter.llm_caller.call_llm.side_effect = [
            {"content": json.dumps(invented)},
            {"content": json.dumps(payload)},
        ]
    module = importlib.import_module("Orchestrator.Orchestrator")
    monkeypatch.setattr(module, "KeywordActionSplitter", lambda **_kwargs: splitter)

    host = HostStub()
    host.cfg = splitter.cfg
    host.helperInstance = MagicMock()
    host.parse_chat_command = MagicMock(return_value=("", ""))
    host.promptRewrite = _make_rewriter(
        llm_response=_json_resp(
            contextual=(
                "Do animals eat meat?"
                if question.lower().startswith("do they")
                else resolved
            ),
            standalone=(
                "Do animals eat meat?"
                if question.lower().startswith("do they")
                else resolved
            ),
            resolution=(
                {
                    "status": "resolved",
                    "reference": "they",
                    "candidates": [
                        "Chimpanzees",
                        "Orangutans",
                        "Gorillas",
                        "Cats",
                        "Hedgehogs",
                        "Dogs",
                        "Elephants",
                    ],
                }
                if question.lower().startswith("do they")
                else None
            ),
        ),
    )
    host.promptRewrite._nlp = nlp
    host.promptRewrite.rewrite = MagicMock(wraps=host.promptRewrite.rewrite)
    host.promptRewrite.chatContext.fetch_previous_answer = MagicMock(
        return_value=None if outcome == "no_history" else previous_answer
    )
    host._fileUtils = SimpleNamespace(
        get_user_text_language=MagicMock(return_value="english")
    )
    host._drain_lang_detection_confidence_events = MagicMock()
    host.confidence_logger = MagicMock()
    host._is_native_retrieval = MagicMock(return_value=True)
    host._prepare_session = lambda s: user_request
    normalizer = NormalizeShell(
        language_map={}, translations={}, rewrite_normal="", rewrite_strict=""
    )
    normalizer.promptRewrite = host.promptRewrite
    normalizer.chatContext = host.promptRewrite.chatContext
    host._normalize_query = normalizer._normalize_query
    host._detect_raw_query_language = normalizer._detect_raw_query_language
    session: Any = StubSession()
    session.query = session.user_query_input = user_request
    session.enable_keyword_action_splitter = True
    session.user_language = session.retrieval_language = "english"
    session.use_chat_context = True
    session.force_skip_rewrite = False
    session.enable_query_rewrite = True
    session.enable_pronoun_substitution = True
    session.rewrite_was_underspecified = False
    session.last_topic_referents = None
    session.file_name = session.file_path = None
    session.context_size_override = None
    session.preferred_response_language = None
    session.retrieval_language_mode = "NATIVE"
    session.is_service = False
    gate: Any = object.__new__(RetrievalGate)
    gate._nlp = nlp
    gate.meta_descriptors = frozenset()
    gate.pretty = MagicMock()
    host.retrievalGate = gate
    host.aiHelpers = SimpleNamespace(
        accumulator=SimpleNamespace(format_results_as_md=MagicMock(return_value="")),
        check_user_prompt_with_filter_chain=MagicMock(return_value=(False, [])),
        check_prompt_with_llm_guard=MagicMock(return_value=(False, "")),
    )
    host._log_final_query_check = MagicMock()
    host.intent_filter = SimpleNamespace(
        score_query=MagicMock(return_value=(0, "ALLOW", []))
    )
    seen: list[str] = []
    expected_query = resolved if outcome == "retrieve" else question

    def check(s: Any, query: str) -> bool:
        assert query == expected_query
        seen.append(query)
        return QueryNormalizer._check_gates(host, s, query)

    host._check_gates = check

    orchestrator = Orchestrator(host)
    retrieve = MagicMock(return_value=("context", 1))
    monkeypatch.setattr(orchestrator, "_run_post_gate_pipeline", retrieve)
    assert orchestrator.run(session) == (
        ("context", 1) if outcome == "retrieve" else ("", 0)
    )

    assert seen == [expected_query]
    assert session.keyword_action_split.retrieval_queries == [expected_query]
    assert session.keyword_action_split.action_part == action
    assert (
        session.keyword_action_split.answer_instruction == payload["answer_instruction"]
    )
    if outcome == "no_history":
        host.promptRewrite.rewrite.assert_not_called()
    elif analyze_subject_query(question, nlp).needs_resolution:
        host.promptRewrite.rewrite.assert_called_once_with(
            session, previous_answer=previous_answer
        )
    else:
        host.promptRewrite.rewrite.assert_called_once_with(
            session, previous_answer=previous_answer
        )
    if outcome != "no_history":
        rewrite_prompt = host.promptRewrite.llmCaller.last_kwargs["prompt"]
        assert f"[No file filter] {question}" in rewrite_prompt
        assert "create a table" not in rewrite_prompt.lower()
    prompt = splitter.llm_caller.call_llm.call_args.kwargs["prompt"]
    assert f'"original_request": "{user_request}"' in prompt
    assert '"accepted_rewrite": ""' in prompt
    if question == "which eat plants" or question.lower().startswith("do they"):
        assert splitter.llm_caller.call_llm.call_count == 2
        assert "Validation correction" in prompt
    assert session.query == expected_query
    host.aiHelpers.check_user_prompt_with_filter_chain.assert_called_once_with(
        expected_query, "PROMPT_CHECK"
    )
    host.aiHelpers.check_prompt_with_llm_guard.assert_called_once_with(expected_query)
    if outcome == "retrieve":
        retrieve.assert_called_once()
    else:
        retrieve.assert_not_called()
        assert "_set_vector_store" not in host.calls
        assert session.clarification_response


@pytest.mark.parametrize("invalid", [False, True])
def test_failed_decomposition_stops_without_retrieval_or_retry(
    splitter: KeywordActionSplitter,
    monkeypatch: pytest.MonkeyPatch,
    invalid: bool,
) -> None:
    import importlib
    from test_orchestrator import HostStub, StubSession

    resolved = "Create a mermaid diagram of hedgehogs, fish, camels and apes."
    empty = KeywordActionSplit(
        [],
        "Create a mermaid diagram.",
        "Using only the retrieved context, create a mermaid diagram.",
        [],
        [],
        "",
    )
    splitter.split = MagicMock(return_value=None if invalid else empty)
    module = importlib.import_module("Orchestrator.Orchestrator")
    monkeypatch.setattr(module, "KeywordActionSplitter", lambda **_kwargs: splitter)
    host = HostStub()
    host.cfg = splitter.cfg
    host.helperInstance = MagicMock()
    host.parse_chat_command = MagicMock(return_value=("", ""))
    host.promptRewrite = MagicMock()
    host.chatContext = SimpleNamespace(
        conversation_id=None, fetch_previous_subject=MagicMock(return_value=None)
    )
    host._detect_raw_query_language = MagicMock(return_value="english")
    host._normalize_query = lambda s, _: (resolved, [])
    session: Any = StubSession()
    session.query = session.user_query_input = "from them create a mermaid diagram"
    session.enable_keyword_action_splitter = True
    session.user_language = session.retrieval_language = "english"
    session.use_chat_context = True
    session.force_skip_rewrite = False
    session.enable_query_rewrite = True
    session.enable_pronoun_substitution = True
    session.rewrite_was_underspecified = False

    orchestrator = Orchestrator(host)
    post_gate = MagicMock()
    monkeypatch.setattr(orchestrator, "_run_post_gate_pipeline", post_gate)
    result = orchestrator.run(session)

    assert result == ("", 0)
    assert session.keyword_action_status == (
        "failed" if invalid else "unsupported_no_retrieval"
    )
    assert session.clarification_response
    assert "_set_vector_store" not in host.calls
    post_gate.assert_not_called()
    host.promptRewrite.rewrite.assert_not_called()
    assert splitter.split.call_count == 1
    assert splitter.split.call_args.kwargs == {
        "request": "USER_ORIG",
        "nlp": host.promptRewrite._nlp_for_session.return_value,
    }


@pytest.mark.parametrize("mode", ["ENGLISH", "NATIVE"])
@pytest.mark.parametrize(
    "user_request",
    [
        "find all animals described and create a table mammal yes/no",
        "Find all animals and classify them as mammals in a table.",
        "List the animals described in the documents and create a mammal table.",
        "Find all the described animals in the documents and classify them.",
        "Trouve tous les animaux décrits et crée un tableau mammifère oui/non.",
        "記載されている動物をすべて探し、哺乳類かどうかの表を作成してください。",
    ],
)
def test_self_contained_compound_request_does_not_inherit_camel_history(
    splitter: KeywordActionSplitter,
    monkeypatch: pytest.MonkeyPatch,
    mode: str,
    user_request: str,
) -> None:
    import importlib
    import spacy
    from test_orchestrator import HostStub, StubSession
    from test_query_language_contract import NormalizeShell

    nlp = spacy.load("en_core_web_sm")
    questions = [
        "Which animals are described?",
        "What mammal classifications are explicitly stated for the described animals?",
    ]
    split = KeywordActionSplit(
        questions,
        "Create a table.",
        "Using only the retrieved context, list the animals and their mammal status.",
        [],
        [],
        "Animals described and their mammal classifications",
    )
    splitter.split = MagicMock(return_value=split)
    monkeypatch.setattr(
        importlib.import_module("Orchestrator.Orchestrator"),
        "KeywordActionSplitter",
        lambda **_kwargs: splitter,
    )
    normalizer = NormalizeShell(
        language_map={},
        translations={},
        rewrite_normal="",
        rewrite_strict="",
    )
    rewriter = MagicMock()
    rewriter._nlp_for_session.return_value = nlp
    rewriter.rewrite.side_effect = AssertionError("Standalone request used history")
    normalizer.promptRewrite = rewriter
    normalizer.chatContext = MagicMock()
    normalizer.chatContext.conversation_id = None
    normalizer.chatContext.fetch_previous_answer.return_value = (
        "Camels eat dry, spiny and salty plants."
    )
    host = HostStub()
    host.cfg = splitter.cfg
    host.helperInstance = MagicMock()
    host.promptRewrite = rewriter
    host.chatContext = normalizer.chatContext
    host._normalize_query = normalizer._normalize_query
    host._detect_raw_query_language = normalizer._detect_raw_query_language
    host._prepare_session = lambda s: s.query
    orchestrator = Orchestrator(host)
    retrieve = MagicMock(return_value=("all animal evidence", 2))
    monkeypatch.setattr(orchestrator, "_run_post_gate_pipeline", retrieve)
    session: Any = StubSession()
    session.query = session.user_query_input = user_request
    session.use_chat_context = True
    session.enable_query_rewrite = session.enable_keyword_action_splitter = True
    session.force_skip_rewrite = False
    session.retrieve_mode = "ALL"
    session.retrieval_language_mode = mode
    session.preferred_response_language = None

    assert orchestrator.run(session) == ("all animal evidence", 2)

    assert session.split_request_needs_context is False
    assert session.keyword_action_split.retrieval_queries == questions
    assert session.resolved_subject_query == "\n".join(questions)
    assert session.final_retrieval_query == "\n".join(questions)
    assert session.history_rewrite_input_query is None
    assert session.history_rewrite_output_query is None
    assert session.history_rewrite_query_pairs == [(q, q) for q in questions]
    assert session.keyword_action_split.action_part == "Create a table."
    assert "camel" not in session.query.lower()
    rewriter.rewrite.assert_not_called()
    normalizer.chatContext.fetch_previous_answer.assert_not_called()
    normalizer.chatContext.fetch_previous_subject.assert_not_called()
    retrieve.assert_called_once()


@pytest.mark.parametrize("blocked_query", [None, 0, 1])
def test_split_runs_before_each_question_is_normalized_and_gated(
    splitter: KeywordActionSplitter,
    monkeypatch: pytest.MonkeyPatch,
    blocked_query: int | None,
) -> None:
    import importlib
    from test_orchestrator import HostStub, StubSession

    split = splitter.parse(json.dumps(_payload()))
    module = importlib.import_module("Orchestrator.Orchestrator")
    monkeypatch.setattr(module, "KeywordActionSplitter", lambda **_kwargs: splitter)
    splitter.split = MagicMock(return_value=split)
    host = HostStub()
    host.cfg = splitter.cfg
    host.helperInstance = MagicMock()
    host._detect_raw_query_language = MagicMock(return_value="english")
    session = StubSession()
    session.enable_keyword_action_splitter = True
    session.query = "create a list of hedgehogs"
    session.enable_query_rewrite = True
    session.enable_pronoun_substitution = True
    session.retrieval_language = "english"
    session.rewrite_was_underspecified = False
    events: list[str] = []

    def normalize(s: Any, _original: str) -> tuple[str, list[str]]:
        events.append("normalize")
        assert s.keyword_action_split is split
        assert s.query in split.retrieval_queries
        s.history_rewrite_input_query = s.query
        s.query = s.query + " resolved"
        s.history_rewrite_output_query = s.query
        return s.query, []

    def gate(s: Any, final: str) -> bool:
        events.append("gate")
        assert final == s.query
        assert final in [query + " resolved" for query in split.retrieval_queries]
        splitter.split.assert_called_once()
        return blocked_query is not None and events.count("gate") == blocked_query + 1

    def decompose(*_args: Any, **kwargs: Any) -> KeywordActionSplit:
        events.append("split")
        assert kwargs == {
            "request": "USER_ORIG",
            "nlp": host.promptRewrite._nlp_for_session.return_value,
        }
        return split

    host._normalize_query = normalize
    host._check_gates = gate
    splitter.split.side_effect = decompose
    orchestrator = Orchestrator(host)

    def store(_session: Any) -> bool:
        events.append("store")
        return True

    def retrieve(s: Any, *, pipeline_inputs: Any) -> tuple[str, int]:
        events.append("retrieve")
        assert s.keyword_action_split.retrieval_queries == [
            query + " resolved" for query in split.retrieval_queries
        ]
        assert pipeline_inputs.alternate_queries == []
        assert pipeline_inputs.flow_translation_source_query == "\n".join(
            query + " resolved" for query in split.retrieval_queries
        )
        return "context", 2

    host._set_vector_store = store
    post_gate = MagicMock(side_effect=retrieve)
    monkeypatch.setattr(orchestrator, "_run_post_gate_pipeline", post_gate)
    result = orchestrator.run(session)
    blocked = blocked_query is not None
    assert result == (("", 0) if blocked else ("context", 2))
    assert events == (
        ["split", "normalize", "normalize"] + ["gate"] * (blocked_query + 1)
        if blocked_query is not None
        else ["split", "normalize", "normalize", "gate", "gate", "store", "retrieve"]
    )
    if blocked:
        post_gate.assert_not_called()
    if not blocked:
        assert session.keyword_action_split.action_part == split.action_part
        assert (
            session.query
            == session.resolved_subject_query
            == "\n".join(query + " resolved" for query in split.retrieval_queries)
        )
    assert session.history_rewrite_input_query is None
    assert session.history_rewrite_output_query is None
    assert session.history_rewrite_query_pairs == [
        (query, query + " resolved") for query in split.retrieval_queries
    ]


def test_underspecified_first_need_cannot_be_cleared_by_later_rewrite(
    splitter: KeywordActionSplitter,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    import importlib
    from test_orchestrator import HostStub, StubSession

    split = splitter.parse(json.dumps(_payload()))
    splitter.split = MagicMock(return_value=split)
    module = importlib.import_module("Orchestrator.Orchestrator")
    monkeypatch.setattr(module, "KeywordActionSplitter", lambda **_kwargs: splitter)
    host = HostStub()
    host.cfg = splitter.cfg
    host.helperInstance = MagicMock()
    host._detect_raw_query_language = MagicMock(return_value="english")
    session: Any = StubSession()
    session.enable_keyword_action_splitter = True
    session.rewrite_was_underspecified = False

    def normalize(s: Any, _original: str) -> tuple[str, list[str]]:
        s.rewrite_was_underspecified = s.query == split.retrieval_queries[0]
        s.rewrite_underspecified_reason = (
            "first reference has no referent" if s.rewrite_was_underspecified else ""
        )
        return s.query, []

    host._normalize_query = normalize
    host._check_gates = lambda s, _: s.rewrite_was_underspecified
    orchestrator = Orchestrator(host)
    post_gate = MagicMock()
    monkeypatch.setattr(orchestrator, "_run_post_gate_pipeline", post_gate)
    assert orchestrator.run(session) == ("", 0)
    assert session.rewrite_was_underspecified
    assert split.retrieval_queries[0] in session.rewrite_underspecified_reason
    assert "first reference has no referent" in session.rewrite_underspecified_reason
    assert "_set_vector_store" not in host.calls
    post_gate.assert_not_called()


@pytest.mark.parametrize(
    "question,action,previous,force_new,expected,reason",
    [
        (
            "",
            "Create a mermaid diagram.",
            "compliance filters",
            False,
            "compliance filters",
            "",
        ),
        ("", "Mit Beispielen.", "Compliance-Filter", False, "Compliance-Filter", ""),
        (
            "now",
            "Create a diagram.",
            "compliance filters",
            False,
            "compliance filters",
            "",
        ),
        (
            "with examples",
            "Add examples.",
            "compliance filters",
            False,
            "compliance filters with examples",
            "",
        ),
        ("", "Create a diagram.", None, False, "", "no eligible previous subject"),
        ("with examples", "Add examples.", None, False, "", "no previous subject"),
        ("now", "Create a diagram.", None, False, "", "no previous subject"),
        (
            "",
            "Create a diagram.",
            "compliance filters",
            True,
            "",
            "new: starts a new topic",
        ),
        (
            "Does it support batching?",
            None,
            "encoder and reranker",
            False,
            "",
            "multiple possible referents",
        ),
    ],
)
def test_two_turn_followups_retrieve_fresh_or_request_clarification(
    splitter: KeywordActionSplitter,
    monkeypatch: pytest.MonkeyPatch,
    question: str,
    action: str | None,
    previous: str | None,
    force_new: bool,
    expected: str,
    reason: str,
) -> None:
    import importlib
    import spacy
    from Chat.Query.QueryNormalizer import QueryNormalizer
    from Chat.RetrievalGate import RetrievalGate
    from test_orchestrator import HostStub
    from test_prompt_rewrite import _json_resp, _make_rewriter
    from test_query_language_contract import NormalizeShell

    nlp = spacy.load("en_core_web_sm")
    history: dict[str, str | None] = {"subject": None, "answer": None}
    context = SimpleNamespace(
        conversation_id=None,
        fetch_previous_subject=MagicMock(side_effect=lambda _s: history["subject"]),
        fetch_previous_answer=MagicMock(side_effect=lambda _s: history["answer"]),
        fetch_context_docs=MagicMock(return_value=[]),
    )
    initial = _payload()
    initial.update(
        subject_query=previous or "compliance filters",
        retrieval_queries=[previous or "compliance filters"],
        entities=[],
        key_words=[],
        action_part=None,
    )
    followup = _payload()
    followup.update(
        requires_previous_context=True,
        subject_query=question,
        retrieval_queries=[question] if question else [],
        action_part=action,
        entities=[],
        key_words=[],
        answer_instruction="Using only the retrieved context, " + (action or question),
    )
    splitter.llm_caller.call_llm.side_effect = [
        {"content": json.dumps(initial)},
        {"content": json.dumps(followup)},
    ]
    module = importlib.import_module("Orchestrator.Orchestrator")
    monkeypatch.setattr(module, "KeywordActionSplitter", lambda **_kwargs: splitter)
    rewriter = _make_rewriter(
        llm_response=_json_resp(
            contextual="compliance filters with examples",
            standalone="compliance filters with examples",
            resolution=(
                {
                    "status": "ambiguous",
                    "reference": "it",
                    "candidates": ["encoder", "reranker"],
                }
                if question == "Does it support batching?"
                else None
            ),
        )
    )
    rewriter._nlp = nlp
    rewriter.chatContext = context
    rewriter.rewrite = MagicMock(wraps=rewriter.rewrite)
    normalizer = NormalizeShell(
        language_map={},
        translations={},
        rewrite_normal="",
        rewrite_strict="",
    )
    normalizer.promptRewrite = rewriter
    normalizer.chatContext = context
    normalizer._log_final_query_check = MagicMock()
    normalizer.cfg = splitter.cfg
    normalizer.aiHelpers = SimpleNamespace(
        accumulator=SimpleNamespace(format_results_as_md=MagicMock(return_value="")),
        check_user_prompt_with_filter_chain=MagicMock(return_value=(False, [])),
        check_prompt_with_llm_guard=MagicMock(return_value=(False, "")),
    )
    normalizer.intent_filter = SimpleNamespace(
        score_query=MagicMock(return_value=(0, "ALLOW", [])),
    )
    normalizer.retrievalGate = RetrievalGate(
        cfg=splitter.cfg, pretty=MagicMock(), nlp=nlp
    )
    host = HostStub()
    host.cfg = splitter.cfg
    host.helperInstance = MagicMock()
    host.chatContext = context
    host.promptRewrite = rewriter
    host._normalize_query = normalizer._normalize_query
    host._detect_raw_query_language = normalizer._detect_raw_query_language
    host._check_gates = lambda s, q: QueryNormalizer._check_gates(normalizer, s, q)

    def prepare(s: Any) -> str:
        s.subject_reuse_eligible = False
        s.keyword_action_status = "not_run"
        s.keyword_action_split = None
        s.rewrite_was_underspecified = False
        s.rewrite_underspecified_reason = ""
        s.rewrite_failure_kind = ""
        return s.query

    host._prepare_session = prepare
    orchestrator = Orchestrator(host)
    retrieval_queries: list[str] = []

    def retrieve(s: Any, **_kwargs: Any) -> tuple[str, int]:
        retrieval_queries.append(s.query)
        history["subject"] = s.resolved_subject_query
        history["answer"] = "The encoder and reranker support batching."
        return "fresh context", 1

    post_gate = MagicMock(side_effect=retrieve)
    monkeypatch.setattr(orchestrator, "_run_post_gate_pipeline", post_gate)
    session = _session()
    session.retrieve_mode = "ALL"
    session.web_search = False
    session.use_chat_context = True
    session.enable_query_rewrite = True
    session.enable_keyword_action_splitter = True
    session.force_skip_rewrite = False
    session.preferred_response_language = None
    session.retrieval_language_mode = "NATIVE"
    session.file_name = session.file_path = None
    session.is_service = False
    session.last_topic_referents = None
    session.context_size_override = None
    session.query = session.user_query_input = initial["subject_query"]
    assert orchestrator.run(session) == ("fresh context", 1)

    history["subject"] = previous
    session.force_skip_rewrite = force_new
    session.query = session.user_query_input = question or action
    rewriter.rewrite.reset_mock()
    result = orchestrator.run(session)
    if expected:
        assert result == ("fresh context", 1)
        assert retrieval_queries == [initial["subject_query"], expected]
        assert post_gate.call_count == 2
        assert session.keyword_action_split.action_part == action
        assert (
            session.keyword_action_split.answer_instruction
            == followup["answer_instruction"]
        )
        if not question or question == "now":
            rewriter.rewrite.assert_not_called()
    else:
        assert result == ("", 0)
        assert post_gate.call_count == 1
        assert reason in session.clarification_response
        if reason == "multiple possible referents":
            assert '"it"' in session.clarification_response
            assert '"encoder"' in session.clarification_response
            assert '"reranker"' in session.clarification_response
            chatter = object.__new__(Chatter)
            chatter.cfg = MagicMock()
            chatter.cfg.get.return_value = 120
            chatter.print_llm_answer = MagicMock()
            chunks: list[str] = []
            handled, response = chatter._handle_no_results(
                session,
                question,
                "",
                chunks.append,
                None,
            )
            assert handled and response is not None
            assert "(Reason:" in response and reason in response
            assert "".join(chunks) == response
            assert chatter.print_llm_answer.call_args.args[0] == response


@pytest.mark.parametrize(
    "setting,global_enabled,chat_enabled",
    [
        (False, True, True),
        (None, False, True),
        (True, True, False),
    ],
)
def test_action_only_followup_respects_disabled_history_or_rewrite(
    splitter: KeywordActionSplitter,
    monkeypatch: pytest.MonkeyPatch,
    setting: bool | None,
    global_enabled: bool,
    chat_enabled: bool,
) -> None:
    import importlib
    from test_orchestrator import HostStub, StubSession

    split = KeywordActionSplit(
        [],
        "Create a diagram.",
        "Using only the retrieved context, create a diagram.",
        [],
        [],
        "",
    )
    splitter.split = MagicMock(return_value=split)
    module = importlib.import_module("Orchestrator.Orchestrator")
    monkeypatch.setattr(module, "KeywordActionSplitter", lambda **_kwargs: splitter)
    host = HostStub()
    host.cfg = splitter.cfg
    if not global_enabled:
        splitter.cfg.cfg["_QUERY_REWRITE"] = {"mode": "off"}
    host.helperInstance = MagicMock()
    host.promptRewrite = SimpleNamespace(
        enabled=global_enabled,
        _nlp_for_session=MagicMock(),
    )
    host.chatContext = SimpleNamespace(
        conversation_id=None,
        fetch_previous_subject=MagicMock(return_value="compliance filters"),
    )
    host._normalize_query = MagicMock()
    host._detect_raw_query_language = MagicMock()
    session: Any = StubSession()
    session.enable_keyword_action_splitter = True
    session.enable_query_rewrite = setting
    session.enable_pronoun_substitution = True
    session.use_chat_context = chat_enabled
    session.force_skip_rewrite = False

    plan = Orchestrator(host)._resolve_plan(session)

    assert plan.final_query == ""
    assert "disabled" in session.clarification_response
    host.chatContext.fetch_previous_subject.assert_not_called()
    host._normalize_query.assert_not_called()


@pytest.mark.parametrize(
    "previous,level,mode,expected_message",
    [
        ("Are hedgehogs mammals?", 2900, "is", "inherited the previous subject"),
        (None, 2900, "is", "no eligible previous subject"),
        ("Are hedgehogs mammals?", 3010, "is", None),
        ("Are hedgehogs mammals?", 3010, "le", "inherited the previous subject"),
    ],
)
def test_action_only_subject_decision_debug(
    splitter: KeywordActionSplitter,
    monkeypatch: pytest.MonkeyPatch,
    previous: str | None,
    level: int,
    mode: str,
    expected_message: str | None,
) -> None:
    import importlib
    from test_orchestrator import HostStub

    split = KeywordActionSplit(
        [],
        "Create a diagram.",
        "Using only the retrieved context, create a diagram.",
        [],
        [],
        "",
        requires_previous_context=True,
    )
    splitter.split = MagicMock(return_value=split)
    module = importlib.import_module("Orchestrator.Orchestrator")
    monkeypatch.setattr(module, "KeywordActionSplitter", lambda **_kwargs: splitter)
    host = HostStub()
    host.cfg = splitter.cfg
    host.helperInstance = MagicMock()
    host.promptRewrite = SimpleNamespace(enabled=True, _nlp_for_session=MagicMock())
    host.chatContext = SimpleNamespace(
        conversation_id=None, fetch_previous_subject=MagicMock(return_value=previous)
    )
    host._normalize_query = lambda s, _: (s.query, [])
    host._detect_raw_query_language = MagicMock()
    session = Session()
    session.query = "create a diagram"
    session.debug_level = level
    session.debug_mode = mode
    session.use_chat_context = True
    session.enable_query_rewrite = True
    session.enable_pronoun_substitution = True
    session.active_query_rewrite_mode = "salient_fallback"

    plan = Orchestrator(host)._resolve_split_plan(session, session.query)

    messages = [args[2] for args, _ in host.pretty.calls if args[0] == "D"]
    assert any("Action-only request:" in message for message in messages) is (
        expected_message is not None
    )
    if expected_message is not None:
        assert any(expected_message in message for message in messages)
    assert plan.final_query == (previous or "")


def test_live_model_answer_entities_are_rejected(
    splitter: KeywordActionSplitter,
) -> None:
    payload = _payload()
    payload["entities"] = ["hedgehogs", "forests", "insects"]
    splitter.llm_caller.call_llm.return_value = {"content": json.dumps(payload)}
    assert splitter.split(_session()) is None
    assert "not grounded" in splitter.pretty.write.call_args.args[2]
    assert splitter.llm_caller.call_llm.call_count == 2


@pytest.mark.parametrize(
    "question, subject, entity, keywords",
    [
        (
            "tellme about the meerkat lookout duty",
            "meerkat lookout duty",
            "meerkat",
            ["meerkat", "lookout", "duty"],
        ),
        (
            "tell me about ip address  172.16.3.35",
            "ip address 172.16.3.35",
            "ip address 172.16.3.35",
            ["ip", "address", "172.16.3.35"],
        ),
    ],
)
def test_first_turn_definite_topic_reaches_real_splitter(
    splitter: KeywordActionSplitter,
    monkeypatch: pytest.MonkeyPatch,
    question: str,
    subject: str,
    entity: str,
    keywords: list[str],
) -> None:
    import spacy
    from Chat.Query.QueryNormalizer import QueryNormalizer
    from Chat.RetrievalGate import RetrievalGate
    from Configuration.Config_RAGChat_Rewrite import _REFERENT_RESOLUTION
    from test_orchestrator import HostStub

    nlp = spacy.load("en_core_web_sm")
    payload = _payload()
    payload.update(
        subject_query=subject,
        retrieval_queries=[subject],
        entities=[entity],
        key_words=keywords,
        action_part=None,
        answer_instruction="Using only the retrieved context, describe meerkat lookout duty.",
    )
    splitter.llm_caller.call_llm.return_value = {"content": json.dumps(payload)}
    splitter.cfg.cfg["_REFERENT_RESOLUTION"] = dict(_REFERENT_RESOLUTION)
    splitter.cfg.cfg["_QUERY_REWRITE"] = {"mode": "salient_fallback"}
    monkeypatch.setattr("Chat.Query.ReferentResolver.Config", lambda: splitter.cfg)
    monkeypatch.setattr(
        "Orchestrator.Orchestrator.KeywordActionSplitter", lambda **_kwargs: splitter
    )
    host = HostStub()
    host.cfg = splitter.cfg
    host.helperInstance = MagicMock()
    host.chatContext = MagicMock()
    host.chatContext.conversation_id = None
    host.chatContext.fetch_context_docs.return_value = []
    host.promptRewrite = SimpleNamespace(
        enabled=True,
        _nlp_for_session=MagicMock(return_value=nlp),
        rewrite=MagicMock(),
    )
    host.confidence_logger = MagicMock()
    host._prepare_session = MagicMock(return_value=question)
    host._detect_raw_query_language = MagicMock(return_value="english")
    host._normalize_query = MagicMock(side_effect=lambda s, _: (s.query, []))
    session = Session()
    session.query = session.user_query_original = question
    session.user_language = session.retrieval_language = "english"
    session.use_chat_context = True
    session.enable_keyword_action_splitter = True
    session.enable_pronoun_substitution = True
    orchestrator = Orchestrator(host)
    orchestrator.orchestratorMessages = MagicMock()
    host._resolve_referents = lambda s, q: QueryNormalizer._resolve_referents(
        host, s, q
    )

    plan = orchestrator._resolve_plan(session)

    assert plan.final_query == subject
    assert session.keyword_action_status == "split"
    assert session.clarification_response is None
    assert not session.rewrite_was_underspecified
    assert not RetrievalGate(
        cfg=splitter.cfg, pretty=MagicMock(), nlp=nlp
    ).check_pronouns_resolved(session)
    splitter.llm_caller.call_llm.assert_called_once()
    host.promptRewrite.rewrite.assert_not_called()


def test_whitespace_normalization_does_not_ground_a_different_ip(
    splitter: KeywordActionSplitter,
) -> None:
    session = _session()
    session.query = session.user_query_original = (
        "tell me about ip address  172.16.3.35"
    )
    payload = _payload()
    payload.update(
        subject_query="ip address 172.16.3.36",
        retrieval_queries=["ip address 172.16.3.36"],
        entities=["ip address 172.16.3.36"],
        key_words=["ip", "address"],
        action_part=None,
    )
    splitter.llm_caller.call_llm.return_value = {"content": json.dumps(payload)}

    assert splitter.split(session) is None
    assert splitter.llm_caller.call_llm.call_count == 2
    assert "not grounded" in splitter.pretty.write.call_args.args[2]


def test_standalone_question_with_corrected_entity_uses_original_after_retries(
    splitter: KeywordActionSplitter,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    import spacy
    from Chat.Query.QueryNormalizer import QueryNormalizer
    from Chat.RetrievalGate import RetrievalGate
    from Configuration.Config_RAGChat_Rewrite import _REFERENT_RESOLUTION
    from test_orchestrator import HostStub

    nlp = spacy.load("en_core_web_sm")
    question = "what do elefants eat"
    payload = _payload()
    payload.update(
        subject_query="What do elephants eat?",
        retrieval_queries=["What do elephants eat?"],
        entities=["elephants"],
        key_words=["elephants", "diet"],
        action_part=None,
        answer_instruction="Using only the retrieved context, describe what elephants eat.",
    )
    splitter.llm_caller.call_llm.return_value = {"content": json.dumps(payload)}
    splitter.cfg.cfg["_REFERENT_RESOLUTION"] = dict(_REFERENT_RESOLUTION)
    splitter.cfg.cfg["_QUERY_REWRITE"] = {"mode": "salient_fallback"}
    monkeypatch.setattr("Chat.Query.ReferentResolver.Config", lambda: splitter.cfg)
    monkeypatch.setattr(
        "Orchestrator.Orchestrator.KeywordActionSplitter", lambda **_kwargs: splitter
    )
    host = HostStub()
    host.cfg = splitter.cfg
    host.helperInstance = MagicMock()
    host.chatContext = MagicMock()
    host.chatContext.conversation_id = None
    host.promptRewrite = SimpleNamespace(
        enabled=True,
        _nlp_for_session=MagicMock(return_value=nlp),
    )
    host.confidence_logger = MagicMock()
    host._prepare_session = MagicMock(return_value=question)
    host._detect_raw_query_language = MagicMock(return_value="english")
    host._normalize_query = MagicMock(side_effect=lambda s, _: (s.query, []))
    session = Session()
    session.query = session.user_query_original = question
    session.user_language = session.retrieval_language = "english"
    session.use_chat_context = False
    session.enable_keyword_action_splitter = True
    session.enable_pronoun_substitution = True
    orchestrator = Orchestrator(host)
    orchestrator.orchestratorMessages = MagicMock()
    host.orchestrator = orchestrator
    host._resolve_referents = lambda s, q: QueryNormalizer._resolve_referents(
        host, s, q
    )

    plan = orchestrator._resolve_plan(session)

    assert session.referent_resolution is not None
    assert session.referent_resolution["status"] == "not_needed"
    assert plan.final_query == question
    assert session.keyword_action_status == "split"
    assert session.keyword_action_split is not None
    assert session.keyword_action_split.retrieval_queries == [question]
    assert session.keyword_action_split.key_words == []
    assert session.keyword_action_split.entities == []
    gate = RetrievalGate(cfg=splitter.cfg, pretty=MagicMock(), nlp=nlp)
    assert not gate.check_pronouns_resolved(session)
    assert splitter.llm_caller.call_llm.call_count == 2
    assert any(
        "original standalone question" in call.args[2]
        for call in splitter.pretty.write.call_args_list
    )


@pytest.mark.parametrize(
    "question",
    [
        "What do they eat?",
        "What do elephants eat? Create a table.",
        "What do elephants eat in a table?",
        "What do elephants eat and what do lions eat?",
    ],
)
def test_ungrounded_split_does_not_fall_back_for_context_or_complex_requests(
    splitter: KeywordActionSplitter,
    question: str,
) -> None:
    import spacy

    session = _session()
    session.query = session.user_query_original = question
    payload = _payload()
    payload.update(
        subject_query="What do elephants eat?",
        retrieval_queries=["What do elephants eat?"],
        entities=["invented"],
        key_words=["invented"],
        action_part=None,
        requires_previous_context=False,
    )
    splitter.llm_caller.call_llm.return_value = {"content": json.dumps(payload)}
    assert splitter.split(session, nlp=spacy.load("en_core_web_sm")) is None


def test_referent_fallback_does_not_hide_backend_errors(
    splitter: KeywordActionSplitter,
) -> None:
    import spacy

    session = _session()
    session.query = session.user_query_original = "what do elefants eat"
    splitter.llm_caller.call_llm.return_value = {"error": "backend unavailable"}
    assert splitter.split(session, nlp=spacy.load("en_core_web_sm")) is None
    assert "backend unavailable" in splitter.pretty.write.call_args.args[2]


@pytest.mark.parametrize(
    "update",
    [
        {"action_part": "Create a table."},
        {"requires_previous_context": True},
    ],
)
def test_ungrounded_split_with_action_or_context_never_falls_back(
    splitter: KeywordActionSplitter,
    update: dict[str, Any],
) -> None:
    import spacy

    session = _session()
    session.query = session.user_query_original = "what do elefants eat"
    payload = _payload()
    payload.update(
        subject_query="What do elephants eat?",
        retrieval_queries=["What do elephants eat?"],
        entities=["elephants"],
        key_words=[],
        action_part=None,
    )
    payload.update(update)
    splitter.llm_caller.call_llm.return_value = {"content": json.dumps(payload)}
    assert splitter.split(session, nlp=spacy.load("en_core_web_sm")) is None


def test_splitter_blocks_repeated_loss_of_a_group_reference(
    splitter: KeywordActionSplitter,
) -> None:
    import spacy

    session = _session()
    session.query = session.user_query_original = "do they eat meat"
    payload = _payload()
    payload.update(
        subject_query="Do animals eat meat?",
        retrieval_queries=["Do animals eat meat?"],
        entities=["meat"],
        key_words=["meat"],
        action_part=None,
    )
    splitter.llm_caller.call_llm.return_value = {"content": json.dumps(payload)}

    assert splitter.split(session, nlp=spacy.load("en_core_web_sm")) is None
    assert splitter.llm_caller.call_llm.call_count == 2
    assert (
        "Unresolved references were dropped: ['they']"
        in splitter.pretty.write.call_args.args[2]
    )


def test_splitter_can_resolve_a_within_request_antecedent(
    splitter: KeywordActionSplitter,
) -> None:
    import spacy

    splitter.llm_caller.call_llm.return_value = {"content": json.dumps(_payload())}

    assert splitter.split(_session(), nlp=spacy.load("en_core_web_sm")) is not None
    assert splitter.llm_caller.call_llm.call_count == 1


def test_no_retrieval_and_no_action_contract(splitter: KeywordActionSplitter) -> None:
    payload = _payload()
    payload.update(retrieval_queries=[], key_words=[], action_part=None)
    assert splitter.parse(json.dumps(payload)).retrieval_queries == []


def test_missing_subject_does_not_fall_back_to_output_keywords(
    splitter: KeywordActionSplitter,
) -> None:
    payload = _payload()
    payload.update(subject_query="", retrieval_queries=[], key_words=["diagram"])
    with pytest.raises(ValueError, match="subject_query"):
        splitter.parse(json.dumps(payload))


def test_no_retrieval_with_nonreferential_subject_still_stops(
    splitter: KeywordActionSplitter,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    import importlib
    import spacy
    from test_orchestrator import HostStub, StubSession

    pytest.importorskip("en_core_web_sm")
    payload = _payload()
    payload.update(
        subject_query="a joke", retrieval_queries=[], key_words=[], entities=[]
    )
    splitter.llm_caller.call_llm.return_value = {"content": json.dumps(payload)}
    module = importlib.import_module("Orchestrator.Orchestrator")
    monkeypatch.setattr(module, "KeywordActionSplitter", lambda **_kwargs: splitter)
    host = HostStub()
    host.cfg = splitter.cfg
    host.helperInstance = MagicMock()
    host.parse_chat_command = MagicMock(return_value=("", ""))
    host._detect_raw_query_language = MagicMock(return_value="english")
    host.promptRewrite = MagicMock()
    host.promptRewrite._nlp_for_session.return_value = spacy.load("en_core_web_sm")
    host._normalize_query = MagicMock(return_value=("tell a joke", []))
    session: Any = StubSession()
    session.query = session.user_query_input = "tell a joke"
    session.enable_keyword_action_splitter = True
    session.user_language = session.retrieval_language = "english"
    session.enable_pronoun_substitution = True

    orchestrator = Orchestrator(host)
    plan = orchestrator._resolve_plan(session)

    assert plan.final_query == ""
    assert session.keyword_action_status == "unsupported_no_retrieval"
    host._normalize_query.assert_not_called()


@pytest.mark.parametrize(
    ("level", "mode", "enabled"),
    [(2900, "is", True), (3000, "le", True), (3000, "is", False), (3000, "ge", False)],
)
@pytest.mark.parametrize(
    ("query", "identifiers"),
    [
        ("from them create a mermaid diagram", []),
        ("tell me about manual-dut2-pro", ["manual-dut2-pro"]),
    ],
)
def test_query_grammar_is_shown_before_split_failure_at_rewrite_debug_level(
    splitter: KeywordActionSplitter,
    monkeypatch: pytest.MonkeyPatch,
    level: int,
    mode: str,
    enabled: bool,
    query: str,
    identifiers: list[str],
) -> None:
    import importlib
    import spacy
    from Chat.Query.PromptRewrite import PromptRewrite
    from Chat.Query.QueryNormalizer import QueryNormalizer
    from test_orchestrator import HostStub, StubSession

    pytest.importorskip("en_core_web_sm")
    nlp = MagicMock(wraps=spacy.load("en_core_web_sm"))
    module = importlib.import_module("Orchestrator.Orchestrator")
    monkeypatch.setattr(module, "KeywordActionSplitter", lambda **_kwargs: splitter)
    splitter.split = MagicMock(
        return_value=KeywordActionSplit(
            [],
            "Create a diagram.",
            "Using only the retrieved context, create a diagram.",
            [],
            [],
            "",
        )
    )
    host = HostStub()
    host.cfg = splitter.cfg
    host.helperInstance = MagicMock()
    host.parse_chat_command = MagicMock(return_value=("", ""))
    host._fileUtils = SimpleNamespace(
        get_user_text_language=MagicMock(return_value="english")
    )
    host._drain_lang_detection_confidence_events = MagicMock()
    host._is_native_retrieval = QueryNormalizer._is_native_retrieval
    rewriter = SimpleNamespace(
        _nlp_for_session=MagicMock(return_value=nlp), pretty=host.pretty
    )
    rewriter.log_query_grammar = (
        lambda s, q, *, language: PromptRewrite.log_query_grammar(
            rewriter, s, q, language=language
        )
    )
    host.promptRewrite = rewriter
    host._prepare_session = lambda s: s.query
    host._detect_raw_query_language = (
        lambda s, q: QueryNormalizer._detect_raw_query_language(host, s, q)
    )

    def normalize(s: Any, _original: str) -> tuple[str, list[str]]:
        host._detect_raw_query_language(s, s.query)
        return s.query, []

    host._normalize_query = normalize
    session: Any = StubSession()
    session.query = session.user_query_input = query
    session.preferred_response_language = None
    session.enable_keyword_action_splitter = True
    session.debug_level = level
    session.debug_mode = mode

    orchestrator = Orchestrator(host)
    plan = orchestrator._resolve_plan(session)

    assert plan.final_query == ""
    messages = [
        str(args[2])
        for args, _ in host.pretty.calls
        if args[1] == "QueryRewrite" and str(args[2]).startswith("Original query:")
    ]
    identifier_messages = [
        str(args[2])
        for args, _ in host.pretty.calls
        if args[0] == "D"
        and args[1] == "QueryRewrite"
        and str(args[2]).startswith("Technical identifier detection:")
    ]
    if enabled:
        assert len(messages) == 1
        assert messages[0].startswith(f"Original query: {query!r}\n")
        assert identifier_messages == [
            f"Technical identifier detection: identified={bool(identifiers)}; "
            f"matches={identifiers!r}; query={query!r}"
        ]
        token_rows = messages[0].splitlines()[2:]
        normalized_rows = [" ".join(row.split()) for row in token_rows]
        if identifiers:
            assert any(row.startswith("'dut2': ") for row in normalized_rows)
        else:
            assert any("'them': POS=PRON TAG=PRP " in row for row in normalized_rows)
            assert any("'diagram': POS=NOUN TAG=NN " in row for row in normalized_rows)
        for column in ("POS=", "TAG=", "DEP=", "MORPH="):
            assert len({row.index(column) for row in token_rows}) == 1
        assert rewriter._nlp_for_session.call_count == 2
        rewriter._nlp_for_session.assert_called_with(session, language="english")
        nlp.assert_called_once_with(session.query)
    else:
        assert messages == []
        assert identifier_messages == []
        rewriter._nlp_for_session.assert_called_once_with(session, language="english")


def test_query_grammar_does_not_repeat_after_successful_split() -> None:
    from Chat.Query.QueryNormalizer import QueryNormalizer

    session: Any = SimpleNamespace(
        preferred_response_language=None,
        retrieval_language_mode="NATIVE",
        debug_level=2900,
        debug_mode="is",
        keyword_action_split=None,
    )
    host: Any = SimpleNamespace(
        _fileUtils=SimpleNamespace(
            get_user_text_language=MagicMock(return_value="german")
        ),
        _drain_lang_detection_confidence_events=MagicMock(),
        _is_native_retrieval=QueryNormalizer._is_native_retrieval,
        promptRewrite=SimpleNamespace(log_query_grammar=MagicMock()),
    )
    query = "Zeige sie als Diagramm"
    QueryNormalizer._detect_raw_query_language(host, session, query)
    session.keyword_action_split = object()
    QueryNormalizer._detect_raw_query_language(host, session, query)

    host.promptRewrite.log_query_grammar.assert_called_once_with(
        session, query, language="german"
    )


def test_raw_query_language_detected_once_per_turn_for_same_text() -> None:
    from Chat.Query.QueryNormalizer import QueryNormalizer

    session: Any = SimpleNamespace(
        preferred_response_language=None,
        retrieval_language_mode="ENGLISH",
        debug_level=2900,
        debug_mode="is",
        keyword_action_split=None,
        interim_query_language=None,
    )
    detect = MagicMock(side_effect=["german", "english"])
    host: Any = SimpleNamespace(
        _fileUtils=SimpleNamespace(get_user_text_language=detect),
        _drain_lang_detection_confidence_events=MagicMock(),
        _is_native_retrieval=QueryNormalizer._is_native_retrieval,
        promptRewrite=SimpleNamespace(log_query_grammar=MagicMock()),
    )
    query = "Was fressen Igel?"
    assert QueryNormalizer._detect_raw_query_language(host, session, query) == "german"
    session.user_language = None
    assert QueryNormalizer._detect_raw_query_language(host, session, query) == "german"

    detect.assert_called_once()
    host._drain_lang_detection_confidence_events.assert_called_once()
    host.promptRewrite.log_query_grammar.assert_called_once()
    assert session.user_language == "german"
    assert session.retrieval_language == "english"

    assert (
        QueryNormalizer._detect_raw_query_language(host, session, "expanded text")
        == "english"
    )
    assert detect.call_count == 2


def test_split_dispatch_reuses_real_local_stages(
    splitter: KeywordActionSplitter,
) -> None:
    from test_orchestrator import LocalHostStub

    class Host(LocalHostStub):
        def _run_indexed_local_retrievers(self, *args: Any, **kwargs: Any) -> Any:
            docs, seed, final = super()._run_indexed_local_retrievers(*args, **kwargs)
            return (
                {
                    label: [
                        Document(
                            page_content=f"{kwargs['main_retrieval_query']} {text}",
                            metadata={
                                "chunk_id": f"{label}-{kwargs['main_retrieval_query']}-{text}"
                            },
                        )
                        for text in texts
                    ]
                    for label, texts in docs.items()
                },
                seed,
                final,
            )

    host = Host(use_guardrail=True, mode_flags=(False, True, True, True))
    host.bm25_retriever = SimpleNamespace(rrf_k=60)
    split = splitter.parse(json.dumps(_payload()))
    session = _session(split)
    session.vector_weight = 0
    session.bm25_weight = 1
    session.graph_weight = 1
    session.regex_weight = 1
    session.retriever_k = 8
    session.collection_name = "TestCollection"
    session.web_search = False
    orchestrator = Orchestrator(host)
    inputs = LocalStageInputs(
        False,
        True,
        True,
        True,
        True,
        "legacy",
        "guardrail",
        True,
        [],
        None,
        OriginalQueryLeg(False, "", None, "not needed"),
    )
    result = orchestrator.localRetrievalPipeline._run_split_local_stages(
        session, inputs
    )
    keywords = "hedgehog habitat diet"
    assert keywords in host.run_indexed_primary_queries
    assert host.run_indexed_primary_queries.count(split.retrieval_queries[0]) == 3
    assert host.run_indexed_primary_queries.count(split.retrieval_queries[1]) == 3
    assert host.indexed_stage_labels[-1] == ["BM25"]
    assert host.run_indexed_guardrail_queries[-1] == ""
    assert result.local_docs.bm25_docs and result.local_docs.graph_docs
    assert session.keyword_action_query_ids
    assert session.query == session.user_query_original


def test_all_four_local_indexes_receive_only_resolved_subject(
    splitter: KeywordActionSplitter,
) -> None:
    from dataclasses import replace
    from test_orchestrator import LocalHostStub

    class Host(LocalHostStub):
        def run_vector_retriever_with_guardrail(self, **kwargs: Any) -> Any:
            self.vector_inputs = kwargs
            return VectorStageResult(
                [Document(page_content="vector", metadata={"chunk_id": "v"})], 0, 1, []
            )

        def _run_indexed_local_retrievers(self, *args: Any, **kwargs: Any) -> Any:
            docs, seed, final = super()._run_indexed_local_retrievers(*args, **kwargs)
            return (
                {
                    label: [
                        Document(
                            page_content=text, metadata={"chunk_id": f"{label}-{text}"}
                        )
                        for text in texts
                    ]
                    for label, texts in docs.items()
                },
                seed,
                final,
            )

    host = Host(use_guardrail=True, mode_flags=(True, True, True, True))
    host.bm25_retriever = SimpleNamespace(rrf_k=60)
    split = replace(
        splitter.parse(json.dumps(_payload())),
        retrieval_queries=["compliance filters"],
        key_words=[],
    )
    session = _session(split)
    session.vector_weight = session.bm25_weight = session.graph_weight = (
        session.regex_weight
    ) = 1
    session.retriever_k = 8
    session.collection_name = "TestCollection"
    session.web_search = False
    orchestrator = Orchestrator(host)
    inputs = LocalStageInputs(
        True,
        True,
        True,
        True,
        True,
        "compliance filters",
        "compliance filters",
        True,
        [],
        None,
        OriginalQueryLeg(False, "", None, "not needed"),
    )
    orchestrator.localRetrievalPipeline._run_split_local_stages(session, inputs)

    assert host.vector_inputs["main_retrieval_query"] == "compliance filters"
    assert host.vector_inputs["secondary_guardrail_query"] == "compliance filters"
    assert host.run_indexed_primary_queries == ["compliance filters"] * 3
    assert host.run_indexed_guardrail_queries == ["compliance filters"] * 3
    assert {label for labels in host.indexed_stage_labels for label in labels} == {
        "BM25",
        "Graph",
        "Regex",
    }


@pytest.mark.parametrize("selector_class", [ScoreRankedSelector, PerFileCapSelector])
def test_existing_selection_is_not_replaced_by_query_quotas(
    splitter: KeywordActionSplitter, selector_class: Any
) -> None:
    from test_chunk_selector import _StubSession

    session = _StubSession(threshold=0.5, boost=1.0)
    session.keyword_action_split = splitter.parse(json.dumps(_payload()))
    session.final_chunks_to_llm = 2
    session.per_file_limit = 1
    session.keyword_action_scores = {}
    first = Document(
        page_content="A RAM",
        metadata={
            "chunk_id": "a",
            "FilePath": "A",
            "raw_rerank_score": 4.0,
            "rerank_score": 1.0,
        },
    )
    second = Document(
        page_content="A more RAM",
        metadata={
            "chunk_id": "a2",
            "FilePath": "A",
            "raw_rerank_score": 3.0,
            "rerank_score": 0.9,
        },
    )
    other = Document(
        page_content="B RAM",
        metadata={
            "chunk_id": "b",
            "FilePath": "B",
            "raw_rerank_score": 2.0,
            "rerank_score": 0.5,
        },
    )
    missing = Document(
        page_content="unrelated C",
        metadata={
            "chunk_id": "c",
            "FilePath": "C",
            "raw_rerank_score": -5.0,
            "rerank_score": 0.0,
        },
    )
    session.keyword_action_query_ids = {
        "id:a": [0],
        "id:a2": [0],
        "id:b": [1],
        "id:c": [2],
    }
    selector = selector_class(session)
    selector.fileHist = MagicMock()
    expected = (
        [first, second] if selector_class is ScoreRankedSelector else [first, other]
    )
    assert selector.select([first, second, other, missing]) == expected


def test_reranking_uses_need_language_and_keeps_web_query(
    splitter: KeywordActionSplitter,
) -> None:
    impl: Any = object.__new__(RAGChatImpl)
    impl.pretty = MagicMock()
    impl.cross_encoder_query_instruction = ""
    impl._shared = SimpleNamespace(lang_name_to_code={})
    impl.x_encoder = MagicMock()
    impl.x_encoder.predict.side_effect = [[4.0, 0.3], [2.0, 5.0], [1.0]]
    session = _session(splitter.parse(json.dumps(_payload())))
    session.keyword_action_query_ids = {"id:a": [0], "id:b": [1]}
    session.keyword_action_language_queries = {
        0: {"de": "Lebensraum Igel"},
        1: {"de": "Nahrung Igel"},
    }
    docs = [
        Document(page_content="habitat", metadata={"chunk_id": "a", "Language": "de"}),
        Document(page_content="diet", metadata={"chunk_id": "b", "Language": "de"}),
        Document(
            page_content="keyword-only hit",
            metadata={"chunk_id": "c", "Language": "de"},
        ),
        Document(page_content="web", metadata={"Source": "Web"}),
    ]
    pairs = [("unchanged web query", doc.page_content) for doc in docs]
    tracker = FlowVisionalizer(impl.pretty, include_answer=False)
    tracker.rendered = True
    session._flow_visualizer = tracker
    assert impl._predict_keyword_action_scores(session, docs, pairs) == [
        4.0,
        2.0,
        5.0,
        1.0,
    ]
    assert session.keyword_action_scores["id:c"] == {0: 0.3, 1: 5.0}
    assert [call.args[0][0][0] for call in impl.x_encoder.predict.call_args_list] == [
        "Lebensraum Igel",
        "Nahrung Igel",
        "unchanged web query",
    ]
    flow_lines = [
        call.args[2]
        for call in impl.pretty.write.call_args_list
        if len(call.args) >= 3 and call.args[1] == "Flow"
    ]
    assert len(flow_lines) == 2
    assert "[F42] * per-question Reranking: question=1" in flow_lines[0]
    assert "Where do hedgehogs live?" in flow_lines[0]
    assert "[F42] * per-question Reranking: question=2" in flow_lines[1]
    assert "What do hedgehogs eat?" in flow_lines[1]


def test_reranking_does_not_report_unscored_questions(
    splitter: KeywordActionSplitter,
) -> None:
    impl: Any = object.__new__(RAGChatImpl)
    impl.pretty = MagicMock()
    impl.cross_encoder_query_instruction = ""
    impl._shared = SimpleNamespace(lang_name_to_code={})
    impl.x_encoder = MagicMock()
    impl.x_encoder.predict.side_effect = [[2.0], [1.0]]
    session = _session(splitter.parse(json.dumps(_payload())))
    session.keyword_action_query_ids = {"id:a": [1]}
    docs = [
        Document(page_content="diet", metadata={"chunk_id": "a", "Language": "de"}),
        Document(page_content="web", metadata={"Source": "Web"}),
    ]
    tracker = FlowVisionalizer(impl.pretty, include_answer=False)
    tracker.rendered = True
    session._flow_visualizer = tracker
    assert impl._predict_keyword_action_scores(
        session, docs, [("query", doc.page_content) for doc in docs]
    ) == [2.0, 1.0]
    flow_lines = [
        call.args[2]
        for call in impl.pretty.write.call_args_list
        if len(call.args) >= 3 and call.args[1] == "Flow"
    ]
    assert len(flow_lines) == 1
    assert "[F42] * per-question Reranking: question=2" in flow_lines[0]


def test_reranking_reports_question_before_encoder_failure(
    splitter: KeywordActionSplitter,
) -> None:
    impl: Any = object.__new__(RAGChatImpl)
    impl.pretty = MagicMock()
    impl.cross_encoder_query_instruction = ""
    impl._shared = SimpleNamespace(lang_name_to_code={})
    impl.x_encoder = MagicMock()
    impl.x_encoder.predict.side_effect = RuntimeError("encoder failed")
    session = _session(splitter.parse(json.dumps(_payload())))
    session.keyword_action_query_ids = {"id:a": [0]}
    docs = [Document(page_content="habitat", metadata={"chunk_id": "a"})]
    tracker = FlowVisionalizer(impl.pretty, include_answer=False)
    tracker.rendered = True
    session._flow_visualizer = tracker
    with pytest.raises(RuntimeError, match="encoder failed"):
        impl._predict_keyword_action_scores(session, docs, [("query", "habitat")])
    assert any(
        "[F42] * per-question Reranking: question=1" in call.args[2]
        for call in impl.pretty.write.call_args_list
        if len(call.args) >= 3
    )


@pytest.mark.parametrize(
    ("prompt_case", "query", "mark_text", "enable_grounding", "add_evidence"),
    [
        ("default", "normalized request", True, True, True),
        ("custom", "normalized request", False, True, False),
        ("no_action", "normalized request", True, True, False),
        ("invalid", "normalized request", False, True, False),
        ("disabled", "Create a table of animals.", True, True, True),
        ("disabled", "List all animals.", True, True, True),
        ("disabled", "Show the results in a table.", True, False, False),
        ("disabled", "Show the results as a list.", False, True, False),
        ("disabled", "Create a table. Also add evidence phrases.", True, True, False),
        ("disabled", "Create a table with supporting evidence.", True, True, False),
        ("disabled", "Make a Mermaid diagram.", True, True, False),
        ("disabled", "What information is in the table?", True, True, False),
    ],
)
def test_answer_prompt_uses_complete_request_and_history_keeps_original(
    splitter: KeywordActionSplitter,
    monkeypatch: pytest.MonkeyPatch,
    prompt_case: str,
    query: str,
    mark_text: bool,
    enable_grounding: bool,
    add_evidence: bool,
) -> None:
    payload = _payload()
    if prompt_case == "no_action":
        payload["action_part"] = None
    session = _session(
        splitter.parse(json.dumps(payload)) if prompt_case != "disabled" else None
    )
    session.debug_level = 0
    if prompt_case == "custom":
        splitter.cfg.cfg["_PROMPT_KEYWORD_ACTION_ANSWER"] = (
            "Custom request: {user_query}\nInstruction: {answer_instruction}{action_instruction}"
        )
        splitter.cfg.cfg["_PROMPT_KEYWORD_ACTION_OPERATION"] = (
            "\nCustom operation: {action_part}"
        )
    elif prompt_case == "invalid":
        splitter.cfg.cfg["_PROMPT_KEYWORD_ACTION_ANSWER"] = "{unknown_placeholder}"
    session.query = query
    session.resolved_subject_query = (
        "hedgehog habitat and diet" if prompt_case == "default" else None
    )
    session.history_rewrite_input_query = query
    session.retriever_k = 5
    session.max_output_tokens = 256
    session.temperature = 0.1
    session.top_k = 10
    session.top_p = 0.9
    session.preferred_response_language = "english"
    session.user_language = "english"
    session.max_output_tokens_override = None
    session.context_size_override = None
    session.extraOllamaOptions = None
    session.mark_text = mark_text
    session.enable_grounding = enable_grounding
    session.web_search = False
    session.ollamaTopLevelParams = None
    chatter: Any = object.__new__(Chatter)
    chatter.cfg = splitter.cfg
    chatter.prompt = "Context: {context}\nQuery: {input}\nLanguage: {response_language}"
    chatter.prompt_name = "test"
    chatter.pretty = MagicMock()
    chatter.pretty_always = MagicMock()
    chatter.llm_model = "test"
    chatter.is_streaming = False
    chatter.ollama_uses_gpu = False
    chatter.rag = MagicMock()
    chatter.rag.parse_chat_command.return_value = ("", "")
    chatter.rag.retrieve.return_value = ("habitat and food evidence", 2)
    chatter._build_query_notice = MagicMock(return_value="")
    chatter._resolve_token_params = MagicMock(return_value=(4096, 256))
    chatter.llmCaller = MagicMock()
    chatter.modelOutputAdapter = MagicMock()
    chatter.modelOutputAdapter.interpret.side_effect = RuntimeError(
        "stop after capture"
    )
    monkeypatch.setenv("WEB_SEARCH_MODE", "0")
    if prompt_case == "invalid":
        with pytest.raises(KeyError, match="unknown_placeholder"):
            Chatter.run(chatter, session)
        chatter.llmCaller.call_llm.assert_not_called()
        return
    with pytest.raises(RuntimeError, match="stop after capture"):
        Chatter.run(chatter, session)
    prompt = chatter.llmCaller.call_llm.call_args.args[1]
    if prompt_case != "disabled":
        assert payload["answer_instruction"] in prompt
    chatter.pretty_always.write.assert_not_called()
    if prompt_case == "custom":
        assert "Custom request: normalized request" in prompt
        assert "Custom operation: Create a list of foods hedgehogs eat." in prompt
        assert "Requested operation to execute on the retrieved evidence:" not in prompt
        assert "For a requested list, use Markdown bullets" not in prompt
    elif prompt_case == "default":
        assert "Requested operation to execute on the retrieved evidence:" in prompt
        assert "Create a list of foods hedgehogs eat." in prompt
        assert "Resolved information subject:\nhedgehog habitat and diet" in prompt
        assert "For a requested list, use Markdown bullets" in prompt
    else:
        assert "Requested operation to execute on the retrieved evidence:" not in prompt
        assert "Create a list of foods hedgehogs eat." not in prompt
    assert prompt.count("\n\nAdd evidence phrases.") == int(add_evidence)
    if add_evidence:
        assert "\n\nAdd evidence phrases.\nLanguage:" in prompt
    assert query in prompt
    assert session.query == query


def test_reset_clears_decomposition_not_feature_override() -> None:
    session: Any = object.__new__(Session)
    session.enable_keyword_action_splitter = True
    session.keyword_action_split = _payload()
    session.split_request_needs_context = False
    session.keyword_action_query_ids = {"id:a": [0]}
    session.keyword_action_scores = {"id:a": {0: 1.0}}
    Session.reset_turn_state(session)
    assert session.keyword_action_split is None
    assert session.split_request_needs_context is None
    assert session.keyword_action_query_ids == {}
    assert session.keyword_action_scores == {}
    assert session.enable_keyword_action_splitter is True


@pytest.mark.parametrize("emoji", [True, False])
@pytest.mark.parametrize("level", [0, 3000])
def test_splitter_output_is_concise_and_respects_debug_level(
    splitter: KeywordActionSplitter,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    emoji: bool,
    level: int,
) -> None:
    from Gui.Colors import BRIGHT_BLUE, RESET
    from Gui.PrettyWriter import PrettyWriter
    from Gui.Symbols import Symbols

    splitter.cfg.cfg.update(DEBUG_LEVEL=level, TERMINAL_LINE_SIZE=2000)
    monkeypatch.setattr(Symbols, "_use_emoji", staticmethod(lambda: emoji))
    monkeypatch.setattr(
        "Chat.Query.KeywordActionSplitter.FileUtils",
        MagicMock(return_value=splitter.file_utils),
    )
    monkeypatch.setattr(
        "Chat.Query.KeywordActionSplitter.TokenBudget",
        MagicMock(return_value=splitter.token_budget),
    )
    monkeypatch.setattr(
        "Chat.Query.KeywordActionSplitter.PerfLogger",
        MagicMock(return_value=splitter.perf_logger),
    )
    normal_writer = PrettyWriter(cfg=splitter.cfg)
    actual = KeywordActionSplitter(
        cfg=splitter.cfg,
        pretty=normal_writer,
        helpers=splitter.helpers,
        llm_caller=splitter.llm_caller,
    )
    splitter.llm_caller.call_llm.return_value = {"content": json.dumps(_payload())}
    session = _session()
    session.debug_level = level

    assert actual.split(session) is not None

    lines = capsys.readouterr().out.splitlines()
    messages = [line for line in lines if "KeywordActionSplitter" in line]
    if not level:
        assert lines == []
        return
    blue_bullet = "🔵 " if emoji else f"{BRIGHT_BLUE}●{BROWN}  "
    assert len(messages) == 1
    assert messages[0].startswith(f"{BROWN}{blue_bullet}")
    assert "Query: Where do hedgehogs live?" in messages[0]
    output = "\n".join(lines)
    assert "Query: What do hedgehogs eat?" in output
    assert "Action: Create a list of foods hedgehogs eat." in output
    assert "inputs=" not in output and "Answer instruction:" not in output
    assert lines[-1].endswith(RESET)
    assert all(not line.startswith(" ") for line in lines)
    assert normal_writer.always_on is False
