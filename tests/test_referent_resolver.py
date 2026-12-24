"""Tests for deterministic referent selection and its pipeline integration."""

from copy import deepcopy
import json
from types import SimpleNamespace
from typing import Any
from unittest.mock import Mock

import pytest
import spacy

from Chat.Query.QueryNormalizer import QueryNormalizer
from Chat.Query.ReferentResolver import ReferentResolver, ReferentSource
from Chat.Query.KeywordActionSplitter import KeywordActionSplit
from Chat.RetrievalGate import RetrievalGate
from Chat.RAGChatImpl import RAGChatImpl
from Configuration.Config_RAGChat_Rewrite import _REFERENT_RESOLUTION
from Globals.Session import Session
from Orchestrator.Orchestrator import Orchestrator
from Orchestrator.OrchestratorTypes import RetrievalPlan


@pytest.fixture(scope="module")
def nlp():
    pytest.importorskip("en_core_web_sm")
    return spacy.load("en_core_web_sm")


@pytest.fixture(autouse=True)
def referent_settings(monkeypatch):
    settings = deepcopy(_REFERENT_RESOLUTION)
    cfg = Mock()
    cfg.get_dict.return_value = settings
    monkeypatch.setattr("Chat.Query.ReferentResolver.Config", Mock(return_value=cfg))
    return settings, cfg


@pytest.fixture
def resolver(nlp):
    return ReferentResolver(nlp=nlp)


def test_scoring_and_trace_include_both_roles_and_features(resolver):
    result = resolver.resolve(
        "Are they mammals?",
        [
            ReferentSource("Tell me about hedgehogs.", "user", 1),
            ReferentSource("Hedgehogs eat worms.", "assistant", 1),
        ],
    )
    decision = result.decisions[0]
    assert result.original_query == "Are they mammals?"
    assert result.expanded_query.casefold() == "are hedgehogs mammals?"
    assert decision.selected_referent.casefold() == "hedgehogs"
    candidates = {c.candidate.casefold(): c for c in decision.candidate_scores}
    assert {"hedgehogs", "worms"} <= candidates.keys()
    assert {m.role for m in candidates["hedgehogs"].mentions} == {"user", "assistant"}
    assert set(candidates["hedgehogs"].features) == set(resolver.FEATURE_NAMES)
    assert result.trace()["decisions"][0]["candidate_scores"]


@pytest.mark.parametrize(
    "text",
    [
        "tell me about manual-dut2-pro",
        "manual-dut2-pro",
    ],
)
def test_device_identifier_is_one_complete_mention_and_resolves_it(resolver, text):
    from Chat.Query.ChatHistoryMetadata import ChatHistoryMetadata

    history = [ReferentSource(text, "user", 1)]
    mentions = resolver.extract_mentions(history)
    assert [mention.text for mention in mentions] == ["manual-dut2-pro"]
    mention = mentions[0]
    assert text[mention.start : mention.end] == mention.text
    assert mention.root_pos == "PROPN"
    result = resolver.resolve("What does it do?", history)
    assert result.expanded_query == "What does manual-dut2-pro do?"
    assert result.decisions[0].selected_referent == "manual-dut2-pro"
    annotations = ChatHistoryMetadata.create(resolver, 1, text, "", "", None)
    restored = ChatHistoryMetadata.deserialize(annotations.serialize(), 1)
    restored.validate_source(text, "", resolver.nlp)
    cached_result = resolver.resolve(
        "What does it do?",
        history,
        cached_mentions={("user", 1): restored.mentions},
    )
    assert cached_result.expanded_query == result.expanded_query


def test_two_device_identifiers_preserve_ambiguity_abstention(resolver):
    result = resolver.resolve(
        "What does it do?",
        [ReferentSource("Compare manual-dut2-pro and manual-dut3-pro.", "user", 1)],
    )
    assert result.expanded_query == "What does it do?"
    assert result.decisions[0].selected_referent is None
    assert {score.candidate for score in result.decisions[0].candidate_scores} == {
        "manual-dut2-pro",
        "manual-dut3-pro",
    }


@pytest.mark.parametrize("compatible", [True, False])
def test_salient_resolution_uses_compatible_validated_subject_from_action_turn(
    nlp, compatible
):
    question = "create a table"
    answer = (
        "| Entity | Diet |\n|--------|------|\n"
        "| Hedgehog | Invertebrates (beetles, caterpillars, earthworms, slugs, snails), "
        "amphibians, small rodents, eggs, carrion, and fallen fruit |"
    )
    doc = SimpleNamespace(
        page_content=f"[No file filter]\nUSER: {question}\nASSISTANT: {answer}",
        metadata={
            "turn_index": 2,
            "query_user_original": question,
            "resolved_subject_query": "What do hedgehogs eat?",
            "subject_web_search": not compatible,
            "subject_fetch_page_content": False,
        },
    )
    session = Session()
    session.query = "are they mammals"
    session.user_language = "english"
    session.web_search = False
    session.fetch_page_content = False
    session.use_chat_context = True
    session.enable_query_rewrite = True
    session.enable_pronoun_substitution = True
    session.active_query_rewrite_mode = "salient_fallback"
    session.debug_level = 2900
    session.debug_mode = "is"
    rewriter = SimpleNamespace(
        _nlp_for_session=Mock(return_value=nlp), enabled=True, rewrite=Mock()
    )
    context = SimpleNamespace(
        fetch_context_docs=Mock(return_value=[doc]),
        fetch_previous_answer=Mock(return_value=None),
    )
    host: Any = SimpleNamespace(
        promptRewrite=rewriter,
        chatContext=context,
        confidence_logger=Mock(),
        pretty=Mock(),
    )

    result = QueryNormalizer._resolve_referents(host, session, session.query)

    assert session.referent_resolution is not None
    trace = session.referent_resolution
    subjects = [
        item["text"] for item in trace["sources"] if item["role"] == "user_subject"
    ]
    if compatible:
        assert result == "are hedgehogs mammals"
        assert subjects == ["What do hedgehogs eat?"]
        assert trace["fallback"]["status"] == "not_needed"
        assert trace["decisions"][0]["selected_referent"] == "hedgehogs"
        assert trace["decisions"][0]["confidence"] > trace["confidence_threshold"]
        context.fetch_previous_answer.assert_not_called()
    else:
        assert result == session.query
        assert not subjects
        assert trace["fallback"]["status"] == "unavailable"
    rewriter.rewrite.assert_not_called()


def test_salient_resolution_reads_persisted_action_subject(nlp):
    from Chat.ChatContext import ChatContext
    from test_chat_context_lang import ContextShell

    session = Session()
    session.chat_name = "A"
    session.user_language = "english"
    session.current_query_lang = "english"
    session.retrieval_language = "english"
    session.use_chat_context = True
    session.resolved_subject_query = "What do hedgehogs eat?"
    answer = (
        "| Entity | Diet |\n|---|---|\n"
        "| Hedgehog | Invertebrates, amphibians, small rodents, eggs, and fruit |"
    )
    store = ContextShell()
    store.add_chat_turn(session, "create a table", answer)
    assert (
        store._upserted[0]["metadatas"][0]["resolved_subject_query"]
        == "What do hedgehogs eat?"
    )
    context = object.__new__(ChatContext)
    context.conversation_id = store.conversation_id
    context.collection_name = store.collection_name
    context._init_chat_collection = Mock(return_value=store._fake)
    session.query = "are they mammals"
    session.active_query_rewrite_mode = "salient_fallback"
    rewriter = SimpleNamespace(
        _nlp_for_session=Mock(return_value=nlp), enabled=True, rewrite=Mock()
    )
    host: Any = SimpleNamespace(
        promptRewrite=rewriter,
        chatContext=context,
        confidence_logger=Mock(),
        pretty=Mock(),
    )

    assert (
        QueryNormalizer._resolve_referents(host, session, session.query)
        == "are hedgehogs mammals"
    )
    assert session.referent_resolution is not None
    assert session.referent_resolution["fallback"]["status"] == "not_needed"
    rewriter.rewrite.assert_not_called()


def test_salient_resolution_does_not_apply_english_subject_to_german_query(nlp):
    session = Session()
    session.query = "are they mammals"
    session.user_language = "german"
    session.use_chat_context = True
    session.active_query_rewrite_mode = "salient_fallback"
    doc = SimpleNamespace(
        page_content="[No file filter]\nUSER: create a table\nASSISTANT: Table.",
        metadata={
            "turn_index": 1,
            "query_user_original": "create a table",
            "resolved_subject_query": "What do hedgehogs eat?",
            "subject_web_search": False,
            "subject_fetch_page_content": False,
        },
    )
    host: Any = SimpleNamespace(
        promptRewrite=SimpleNamespace(
            _nlp_for_session=Mock(return_value=nlp), enabled=True, rewrite=Mock()
        ),
        chatContext=SimpleNamespace(
            fetch_context_docs=Mock(return_value=[doc]),
            fetch_previous_answer=Mock(return_value=None),
        ),
        confidence_logger=Mock(),
        pretty=Mock(),
    )
    QueryNormalizer._resolve_referents(host, session, session.query)
    assert session.referent_resolution is not None
    assert not any(
        item["role"] == "user_subject"
        for item in session.referent_resolution["sources"]
    )


@pytest.mark.parametrize("history_turns", [1, 2])
def test_salient_resolution_reuses_corroborated_german_subject(history_turns):
    pytest.importorskip("de_core_news_sm")
    german_nlp = spacy.load("de_core_news_sm")
    session = Session()
    session.query = "sind sie säugetiere"
    session.user_language = "german"
    session.use_chat_context = True
    session.active_query_rewrite_mode = "salient_fallback"
    session.max_history_turns = history_turns
    docs = [
        SimpleNamespace(
            page_content="[No file filter]\nUSER: was essen kamele\nASSISTANT: Kamele essen Pflanzen.",
            metadata={
                "turn_index": 1,
                "query_user_original": "was essen kamele",
                "resolved_subject_query": "was kamele essen?",
                "subject_web_search": False,
                "subject_fetch_page_content": False,
            },
        ),
        SimpleNamespace(
            page_content=(
                "[No file filter]\nUSER: erstelle eine tabelle\nASSISTANT: "
                "| Was Kamele Essen? |\n|---|\n| Pflanzenfresser (Herbivoren) |\n"
                "| Trockene, dornige und salzhaltige Pflanzen |\n"
                "| Krill, Fische, und Squid |"
            ),
            metadata={
                "turn_index": 2,
                "query_user_original": "erstelle eine tabelle",
                "resolved_subject_query": "was kamele essen?",
                "subject_web_search": False,
                "subject_fetch_page_content": False,
            },
        ),
    ]
    rewriter = SimpleNamespace(
        _nlp_for_session=Mock(return_value=german_nlp), enabled=True, rewrite=Mock()
    )
    host: Any = SimpleNamespace(
        promptRewrite=rewriter,
        chatContext=SimpleNamespace(
            fetch_context_docs=Mock(return_value=docs),
            fetch_previous_answer=Mock(return_value=None),
        ),
        confidence_logger=Mock(),
        pretty=Mock(),
    )

    result = QueryNormalizer._resolve_referents(host, session, session.query)

    assert result.casefold() == "sind kamele säugetiere"
    assert session.referent_resolution is not None
    assert (
        session.referent_resolution["decisions"][0]["selected_referent"].casefold()
        == "kamele"
    )
    assert session.referent_resolution["fallback"]["status"] == "not_needed"
    rewriter.rewrite.assert_not_called()


def test_salient_resolution_rejects_uncorroborated_german_subject():
    pytest.importorskip("de_core_news_sm")
    german_nlp = spacy.load("de_core_news_sm")
    session = Session()
    session.query = "sind sie säugetiere"
    session.user_language = "german"
    session.use_chat_context = True
    session.active_query_rewrite_mode = "salient_fallback"
    doc = SimpleNamespace(
        page_content="[No file filter]\nUSER: erstelle eine tabelle\nASSISTANT: Kamele essen Pflanzen.",
        metadata={
            "turn_index": 1,
            "query_user_original": "erstelle eine tabelle",
            "resolved_subject_query": "What do hedgehogs eat?",
            "subject_web_search": False,
            "subject_fetch_page_content": False,
        },
    )
    host: Any = SimpleNamespace(
        promptRewrite=SimpleNamespace(
            _nlp_for_session=Mock(return_value=german_nlp), enabled=True, rewrite=Mock()
        ),
        chatContext=SimpleNamespace(
            fetch_context_docs=Mock(return_value=[doc]),
            fetch_previous_answer=Mock(return_value=None),
        ),
        confidence_logger=Mock(),
        pretty=Mock(),
    )

    QueryNormalizer._resolve_referents(host, session, session.query)

    assert session.referent_resolution is not None
    assert not any(
        item["role"] == "user_subject"
        for item in session.referent_resolution["sources"]
    )


def test_missing_incompatible_and_ambiguous_do_not_expand(resolver):
    empty = resolver.resolve("Does it work?", [])
    assert empty.expanded_query == "Does it work?"
    assert empty.decisions[0].reason == "no compatible candidates"
    incompatible = resolver.resolve(
        "Are they fast?", [ReferentSource("The card is fast.", "user", 1)]
    )
    assert incompatible.decisions[0].selected_referent is None
    ambiguous = resolver.resolve(
        "Are they fast?", [ReferentSource("The cards and slots are fast.", "user", 1)]
    )
    assert ambiguous.decisions[0].selected_referent is None


def test_resolves_possessive_pronoun_and_preserves_local_antecedent(resolver):
    history = [
        ReferentSource("Tell me about mealworms.", "user", 1),
        ReferentSource("Mealworms are beetle larvae.", "assistant", 1),
    ]

    resolved = resolver.resolve("Tell me about their biology.", history)
    local = resolver.resolve("Mealworms have their own life cycle.", [])

    assert resolved.decisions[0].selected_referent == "mealworms"
    assert resolved.expanded_query == "Tell me about mealworms' biology."
    assert not local.references
    assert not local.decisions


def test_descriptions_ordinals_and_optional_chunks(resolver):
    chunk = ReferentSource("The graphics card has a connector.", "chunk", 1)
    result = resolver.resolve("Is the card compatible?", [], [chunk])
    assert result.expanded_query == "Is the graphics card compatible?"
    assert result.decisions[0].candidate_scores[0].mentions[0].role == "chunk"
    history = [ReferentSource("The card and the slot are compatible.", "user", 1)]
    assert (
        resolver.resolve("Does the former work?", history)
        .decisions[0]
        .selected_referent
        == "card"
    )
    assert (
        resolver.resolve("Does the latter work?", history)
        .decisions[0]
        .selected_referent
        == "slot"
    )
    assert (
        resolver.resolve(
            "Does the latter work?",
            [ReferentSource("The card, slot and connector work.", "user", 1)],
        )
        .decisions[0]
        .selected_referent
        is None
    )
    assert (
        resolver.resolve(
            "Does the latter work?",
            [ReferentSource("Cats chase dogs and sleep.", "user", 1)],
        )
        .decisions[0]
        .selected_referent
        is None
    )
    singular = resolver.resolve(
        "Does it work?", [ReferentSource("A graphics card works.", "user", 1)]
    )
    assert singular.expanded_query == "Does the graphics card work?"


def test_named_topic_after_unrelated_history_is_not_a_reference(resolver):
    query = "tell me about the kim dojo zürich karate club"
    result = resolver.resolve(
        query, [ReferentSource("Hedgehogs are mammals.", "assistant", 1)]
    )
    assert result.expanded_query == query
    assert not result.decisions


def test_named_topic_reaches_web_stage_after_unrelated_history(nlp, monkeypatch):
    query = "tell me about the kim dojo zürich karate club"
    document = SimpleNamespace(
        page_content="[No file filter]\nUSER: Are they mammals?\n"
        "ASSISTANT: Hedgehogs are mammals.",
        metadata={"turn_index": 1, "query_user_original": "Are they mammals?"},
    )
    session = Session()
    session.query = query
    session.user_query_input = query
    session.is_service = True
    session.user_language = "english"
    session.use_chat_context = True
    session.web_search = True
    session.enable_query_rewrite = True
    session.enable_pronoun_substitution = True
    session.enable_keyword_action_splitter = True
    host: Any = SimpleNamespace(
        cfg=SimpleNamespace(
            get_dict=lambda key, default=None: (
                {"mode": "salient_fallback"} if key == "_QUERY_REWRITE" else default
            ),
            get_int=Mock(return_value=10),
            get_float=Mock(return_value=0.0),
        ),
        promptRewrite=SimpleNamespace(
            _nlp_for_session=Mock(return_value=nlp), enabled=True, rewrite=Mock()
        ),
        chatContext=SimpleNamespace(
            conversation_id=None,
            fetch_context_docs=Mock(return_value=[document]),
            fetch_previous_answer=Mock(return_value="Hedgehogs are mammals."),
        ),
        confidence_logger=Mock(),
        pretty=Mock(),
        perf_logger=Mock(),
        prepare_session=Mock(return_value=query),
        _detect_raw_query_language=Mock(return_value="english"),
        parse_chat_command=RAGChatImpl.parse_chat_command,
        web_retriever=SimpleNamespace(query=Mock(return_value=[])),
    )
    host._resolve_referents = lambda s, q: QueryNormalizer._resolve_referents(
        host, s, q
    )
    orchestrator = Orchestrator(host)
    orchestrator.orchestratorMessages = Mock()
    plan = RetrievalPlan(query, query, [], "ALL", query, query, None)
    monkeypatch.setattr(orchestrator, "_resolve_split_plan", Mock(return_value=plan))
    monkeypatch.setenv("WEB_SEARCH_MODE", "1")

    resolved = orchestrator._resolve_plan(session)
    assert resolved is plan
    assert not session.rewrite_was_underspecified
    assert session.clarification_response is None
    host.promptRewrite.rewrite.assert_not_called()
    assert orchestrator._resolve_stage_execution_gates(
        session, retrieve_mode=resolved.retrieve_mode
    ).web_stage_enabled
    orchestrator.run_web_retriever(
        session, retrieve_mode=resolved.retrieve_mode, user_query_original=query
    )
    host.web_retriever.query.assert_called_once_with(
        query,
        k=10,
        fetch_page_content=False,
        original_query=query,
        collection=session.collection_name or "",
    )


def test_distinguishes_local_subject_from_other_clause_references(resolver):
    local = resolver.resolve("Can bees fly and how long can they do so?", [])
    assert not local.decisions
    result = resolver.resolve("Does it connect the card to them?", [])
    assert [decision.pronoun for decision in result.decisions] == ["it", "them"]
    assert result.expanded_query == result.original_query


@pytest.mark.parametrize(
    "history",
    [
        [],
        [ReferentSource("Hedgehogs are mammals.", "assistant", 1)],
        [ReferentSource("The guard duty is difficult.", "assistant", 1)],
    ],
)
def test_standalone_definite_topic_is_not_replaced_or_blocked(resolver, history):
    query = "tellme about the meerkat lookout duty"
    result = resolver.resolve(query, history)
    assert result.expanded_query == query
    assert not result.decisions


@pytest.mark.parametrize(
    "query",
    [
        "Is the 4090 graphics card compatible?",
        "Is the installed graphics card compatible?",
    ],
)
def test_new_description_does_not_lose_modifiers_to_history(resolver, query):
    history = [ReferentSource("The graphics card is compatible.", "assistant", 1)]
    result = resolver.resolve(query, history)
    assert result.expanded_query == query
    assert not result.decisions


@pytest.mark.parametrize("query", ["Does it work?", "Does this card work?"])
def test_context_dependent_reference_still_requires_an_antecedent(resolver, query):
    result = resolver.resolve(query, [])
    assert result.decisions
    assert result.decisions[0].selected_referent is None


@pytest.mark.parametrize(
    "query",
    [
        "tellme about the meerkat lookout duty",
        "tell me about the meerkat lookout duty",
        "tell me about the card",
    ],
)
def test_first_turn_definite_topic_reaches_split_plan(nlp, query, monkeypatch):
    session = Session()
    session.query = query
    session.user_language = "english"
    session.use_chat_context = True
    session.enable_query_rewrite = True
    session.enable_pronoun_substitution = True
    session.enable_keyword_action_splitter = True
    host: Any = SimpleNamespace(
        cfg=SimpleNamespace(
            get_dict=lambda key, default=None: (
                {"mode": "salient_fallback"} if key == "_QUERY_REWRITE" else default
            )
        ),
        promptRewrite=SimpleNamespace(
            _nlp_for_session=Mock(return_value=nlp), enabled=True, rewrite=Mock()
        ),
        chatContext=SimpleNamespace(
            conversation_id=None,
            fetch_context_docs=Mock(return_value=[]),
            fetch_previous_answer=Mock(return_value=None),
        ),
        confidence_logger=Mock(),
        pretty=Mock(),
        prepare_session=Mock(return_value=query),
        _detect_raw_query_language=Mock(return_value="english"),
    )
    host._resolve_referents = lambda s, q: QueryNormalizer._resolve_referents(
        host, s, q
    )
    orchestrator = Orchestrator(host)
    orchestrator.orchestratorMessages = Mock()
    plan = RetrievalPlan(query, query, [], "ALL", query, query, None)
    split = Mock(return_value=plan)
    monkeypatch.setattr(orchestrator, "_resolve_split_plan", split)

    assert orchestrator._resolve_plan(session) is plan
    split.assert_called_once_with(session, query)
    assert session.referent_expanded_query == query
    assert not session.rewrite_was_underspecified
    assert session.clarification_response is None
    host.promptRewrite.rewrite.assert_not_called()
    gate = RetrievalGate(cfg=Mock(get=Mock(return_value=[])), pretty=Mock(), nlp=nlp)
    assert not gate.check_pronouns_resolved(session)


@pytest.mark.parametrize(
    "key,value",
    [
        ("confidence_threshold", float("nan")),
        ("ambiguity_margin", -0.1),
        ("confidence_threshold", True),
    ],
)
def test_invalid_config_is_rejected(nlp, key, value, referent_settings):
    config, _ = referent_settings
    config[key] = value
    with pytest.raises(ValueError):
        ReferentResolver(nlp=nlp)


def test_threshold_and_invalid_weights(nlp, referent_settings):
    config, cfg = referent_settings
    config["confidence_threshold"] = 1.0
    result = ReferentResolver(nlp=nlp).resolve(
        "Are they mammals?", [ReferentSource("Hedgehogs eat worms.", "user", 1)]
    )
    cfg.get_dict.assert_called_once_with("_REFERENT_RESOLUTION")
    assert result.decisions[0].reason == "does not exceed confidence threshold"
    config["weights"]["frequency"] = 0.9
    with pytest.raises(ValueError, match="sum to 1"):
        ReferentResolver(nlp=nlp)


def test_config_read_error_is_not_hidden(nlp, referent_settings):
    _, cfg = referent_settings
    cfg.get_dict.side_effect = RuntimeError("configuration unavailable")
    with pytest.raises(RuntimeError, match="configuration unavailable"):
        ReferentResolver(nlp=nlp)


def test_session_threshold_and_margin_override_selection_without_mutating_config(
    nlp, referent_settings
):
    config, _ = referent_settings
    history = [ReferentSource("Hedgehogs eat worms.", "user", 1)]
    session = Session()
    session.referent_confidence_threshold = 0.0
    session.referent_ambiguity_margin = 0.0
    accepted = ReferentResolver(nlp=nlp, session=session).resolve(
        "Are they mammals?", history
    )
    assert accepted.decisions[0].selected_referent == "hedgehogs"
    session.referent_confidence_threshold = 1.0
    rejected = ReferentResolver(nlp=nlp, session=session).resolve(
        "Are they mammals?", history
    )
    assert rejected.decisions[0].reason == "does not exceed confidence threshold"
    session.referent_confidence_threshold = 0.0
    session.referent_ambiguity_margin = 1.0
    ambiguous = ReferentResolver(nlp=nlp, session=session).resolve(
        "Are they mammals?", history
    )
    assert ambiguous.decisions[0].selected_referent is None
    assert config == _REFERENT_RESOLUTION
    assert (
        ReferentResolver(nlp=nlp, session=Session()).threshold
        == config["confidence_threshold"]
    )


@pytest.mark.parametrize(
    "configured,override,expected",
    [
        ("last_answer", None, False),
        ("salient", None, True),
        ("last_answer", "salient", True),
        ("salient", "last_answer", False),
    ],
)
def test_orchestrator_session_mode_override(configured, override, expected):
    config = {"mode": configured}
    session = Session()
    session.query = "What is it?"
    session.query_rewrite_mode = override
    session.rewrite_was_underspecified = False
    session.enable_keyword_action_splitter = False
    session.retrieve_mode = "VECTOR"
    session.force_skip_rewrite = False
    session.use_chat_context = True
    session.enable_query_rewrite = True
    session.enable_pronoun_substitution = True
    host = SimpleNamespace(
        cfg=SimpleNamespace(get_dict=Mock(return_value=config)),
        chatContext=SimpleNamespace(conversation_id=None),
        prepare_session=Mock(return_value=session.query),
        _detect_raw_query_language=Mock(),
        _resolve_referents=Mock(return_value=session.query),
        normalize_query=Mock(return_value=(session.query, [])),
    )
    Orchestrator(host)._resolve_plan(session)
    assert host._resolve_referents.called is expected
    assert config["mode"] == configured


@pytest.mark.parametrize(
    "mode,expected",
    [
        ("salient", True),
        ("salient_fallback", True),
        ("last_answer", False),
        ("off", False),
    ],
)
def test_orchestrator_selects_rewrite_mode(mode, expected):
    session = Session()
    session.query = "Are they mammals?"
    session.query_rewrite_mode = mode
    session.enable_query_rewrite = mode != "off"
    session.enable_keyword_action_splitter = False
    host = SimpleNamespace(
        cfg=SimpleNamespace(get_dict=Mock(return_value={})),
        chatContext=SimpleNamespace(conversation_id=None),
        prepare_session=Mock(return_value=session.query),
        _detect_raw_query_language=Mock(),
        _resolve_referents=Mock(return_value=session.query),
        normalize_query=Mock(return_value=(session.query, [])),
    )
    Orchestrator(host)._resolve_plan(session)
    assert host._resolve_referents.called is expected
    assert session.active_query_rewrite_mode == mode


@pytest.mark.parametrize(
    "candidate,expected",
    [
        ("Are hedgehogs mammals?", "accepted"),
        ("Are elephants mammals?", "rejected"),
        ("Are they mammals?", "rejected"),
        ("Are mammals?", "rejected"),
        ("Are hedgehogs mammals and do they sleep?", "rejected"),
    ],
)
def test_latest_answer_fallback_is_grounded_and_complete(nlp, candidate, expected):
    from test_prompt_rewrite import _json_resp, _make_rewriter

    answer = "Hedgehogs eat worms."
    rewriter = _make_rewriter(
        llm_response=_json_resp(contextual=candidate, standalone=candidate)
    )
    rewriter._nlp = nlp
    document = SimpleNamespace(
        page_content="[No file filter]\nUSER: Tell me about hedgehogs.\n"
        f"ASSISTANT: {answer}",
        metadata={"turn_index": 1, "query_user_original": "Tell me about hedgehogs."},
    )
    session = Session()
    session.query = "Are they mammals?"
    session.user_language = "english"
    session.use_chat_context = True
    session.enable_query_rewrite = True
    session.enable_pronoun_substitution = True
    session.active_query_rewrite_mode = "salient_fallback"
    session.referent_confidence_threshold = 1.0
    session.debug_level = 2900
    session.debug_mode = "is"
    host: Any = SimpleNamespace(
        promptRewrite=rewriter,
        chatContext=SimpleNamespace(
            fetch_context_docs=Mock(return_value=[document]),
            fetch_previous_answer=Mock(return_value=answer),
        ),
        confidence_logger=Mock(),
        pretty=Mock(),
    )

    result = QueryNormalizer._resolve_referents(host, session, session.query)

    assert session.referent_resolution is not None
    assert session.referent_resolution["fallback"]["status"] == expected
    assert result == (candidate if expected == "accepted" else "Are they mammals?")
    assert session.rewrite_was_underspecified is (expected != "accepted")
    assert session.query == "Are they mammals?"
    debug_output = host.pretty.write.call_args.args[2]
    assert f"Latest-answer fallback: {expected}" in debug_output
    assert "returned query:" in debug_output
    logged = json.loads(host.confidence_logger.log_step.call_args.kwargs["detail"])
    assert logged["fallback"]["status"] == expected


def test_what_about_fragment_inherits_previous_predicate_via_fallback(nlp):
    from test_prompt_rewrite import _json_resp, _make_rewriter

    answer = "Hedgehogs eat insects, worms and beetles."
    candidate = "What do cats eat?"
    rewriter = _make_rewriter(
        llm_response=_json_resp(contextual=candidate, standalone=candidate)
    )
    rewriter._nlp = nlp
    document = SimpleNamespace(
        page_content="[No file filter]\nUSER: what do hedgehogs eat?\n"
        f"ASSISTANT: {answer}",
        metadata={"turn_index": 1, "query_user_original": "what do hedgehogs eat?"},
    )
    session = Session()
    session.query = "what about cats?"
    session.user_language = "english"
    session.use_chat_context = True
    session.enable_query_rewrite = True
    session.enable_pronoun_substitution = True
    session.active_query_rewrite_mode = "salient_fallback"
    host: Any = SimpleNamespace(
        promptRewrite=rewriter,
        chatContext=SimpleNamespace(
            fetch_context_docs=Mock(return_value=[document]),
            fetch_previous_answer=Mock(return_value=answer),
        ),
        confidence_logger=Mock(),
        pretty=Mock(),
    )

    result = QueryNormalizer._resolve_referents(host, session, session.query)

    assert session.referent_resolution is not None
    assert session.referent_resolution["fallback"]["status"] == "accepted"
    assert result == candidate
    assert session.rewrite_was_underspecified is False


def test_latest_answer_fallback_receives_clean_legacy_history(nlp):
    from Chat.ChatContext import ChatContext
    from Grounding.Grounder import Grounder
    from test_chat_context_lang import FakeCollection
    from test_prompt_rewrite import _json_resp, _make_rewriter

    answer = "| Entity | Diet |\n|---|---|\n| Hedgehog | Invertebrates |"
    original = "What does the animal eat?"
    coll = FakeCollection()
    coll.stored = [
        {
            "document": (
                f"[No file filter]\nUSER: {original}\nASSISTANT: "
                + Grounder.unverified_answer_notice(partial=True)
                + answer
                + "\n\n### Sources\n- Animals.pdf"
            ),
            "metadata": {
                "conversation_id": "conv-1",
                "chat_name": "A",
                "file_tag": "",
                "query_lang": "english",
                "subject_web_search": False,
                "subject_fetch_page_content": False,
                "turn_index": 1,
                "query_user_original": original,
            },
        }
    ]
    context = object.__new__(ChatContext)
    context.conversation_id = "conv-1"
    context.collection_name = "test"
    context._init_chat_collection = Mock(return_value=coll)
    rewriter = _make_rewriter(
        llm_response=_json_resp(
            contextual="Are hedgehogs mammals?",
            standalone="Are hedgehogs mammals?",
            resolution={
                "status": "resolved",
                "reference": "they",
                "candidates": ["Hedgehog"],
            },
        )
    )
    rewriter._nlp = nlp
    session = Session()
    session.query = "Are they mammals?"
    session.chat_name = "A"
    session.user_language = "english"
    session.current_query_lang = "english"
    session.use_chat_context = True
    session.enable_query_rewrite = True
    session.enable_pronoun_substitution = True
    session.active_query_rewrite_mode = "salient_fallback"
    session.referent_confidence_threshold = 1.0
    host: Any = SimpleNamespace(
        promptRewrite=rewriter,
        chatContext=context,
        confidence_logger=Mock(),
        pretty=Mock(),
    )

    assert (
        QueryNormalizer._resolve_referents(host, session, session.query)
        == "Are Hedgehog mammals?"
    )
    assert session.referent_resolution is not None
    assert session.referent_resolution["fallback"]["status"] == "accepted"
    assert context.fetch_previous_answer(session) == answer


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
def test_fallback_debug_explains_attempt_and_early_model_rejection(
    nlp, level, mode, visible
):
    from test_prompt_rewrite import _json_resp, _make_rewriter

    answer = "Hedgehog eats worms."
    proposal = "Are hedgehogs mammals?"
    rewriter = _make_rewriter(
        llm_response=_json_resp(
            contextual=proposal,
            standalone=proposal,
            resolution={
                "status": "resolved",
                "reference": "they",
                "candidates": ["hedgehogs"],
            },
        )
    )
    rewriter._nlp = nlp
    document = SimpleNamespace(
        page_content="[No file filter]\nUSER: Tell me about hedgehogs.\n"
        f"ASSISTANT: {answer}",
        metadata={"turn_index": 1, "query_user_original": "Tell me about hedgehogs."},
    )
    session = Session()
    session.query = "Are they mammals?"
    session.user_language = "english"
    session.use_chat_context = True
    session.enable_query_rewrite = True
    session.enable_pronoun_substitution = True
    session.active_query_rewrite_mode = "salient_fallback"
    session.referent_confidence_threshold = 1.0
    session.debug_level = level
    session.debug_mode = mode
    host: Any = SimpleNamespace(
        promptRewrite=rewriter,
        chatContext=SimpleNamespace(
            fetch_context_docs=Mock(return_value=[document]),
            fetch_previous_answer=Mock(return_value=answer),
        ),
        confidence_logger=Mock(),
        pretty=rewriter.pretty,
    )

    assert (
        QueryNormalizer._resolve_referents(host, session, session.query)
        == session.query
    )
    messages = [
        str(args[2])
        for args, _ in rewriter.pretty.calls
        if args[0] == "D" and args[1] == "QueryRewrite"
    ]
    assert bool(messages) is visible
    if visible:
        output = "\n".join(messages)
        assert "Latest-answer fallback: attempting rewrite" in output
        assert "Latest-answer fallback: rejected" in output
        assert "candidate is not present in the supplied context" in output
        assert "Model rewrite proposal rejected before grounding" in output
        assert "Contextual rewrite: 'Are hedgehogs mammals?'" in output
        assert "'candidates': ['hedgehogs']" in output
        assert "returned query: 'Are they mammals?'" in output
    assert any(
        "Topic detection using the latest compatible answer (1 turn)" in str(args[2])
        for args, _ in rewriter.pretty.calls
        if args[0] == "I"
    )


@pytest.mark.parametrize("disabled", ["history", "new", "pronouns", "missing_answer"])
def test_fallback_does_not_run_without_eligible_latest_answer(nlp, disabled):
    session = Session()
    session.query = "Are they mammals?"
    session.user_language = "english"
    session.use_chat_context = disabled != "history"
    session.force_skip_rewrite = disabled == "new"
    session.enable_pronoun_substitution = disabled != "pronouns"
    session.enable_query_rewrite = True
    session.active_query_rewrite_mode = "salient_fallback"
    session.debug_level = 2900
    session.debug_mode = "is"
    rewriter = SimpleNamespace(
        _nlp_for_session=Mock(return_value=nlp), enabled=True, rewrite=Mock()
    )
    context = SimpleNamespace(
        fetch_context_docs=Mock(return_value=[]),
        fetch_previous_answer=Mock(return_value=None),
    )
    host: Any = SimpleNamespace(
        promptRewrite=rewriter,
        chatContext=context,
        confidence_logger=Mock(),
        pretty=Mock(),
    )
    assert (
        QueryNormalizer._resolve_referents(host, session, session.query)
        == session.query
    )
    assert session.referent_resolution is not None
    assert session.referent_resolution["fallback"]["status"] == "unavailable"
    assert session.rewrite_was_underspecified
    output = host.pretty.write.call_args.args[2]
    assert "Latest-answer fallback: unavailable" in output
    assert session.referent_resolution["fallback"]["reason"] in output
    rewriter.rewrite.assert_not_called()
    if disabled != "missing_answer":
        context.fetch_previous_answer.assert_not_called()


def test_fallback_is_not_called_after_deterministic_success(nlp):
    session = Session()
    session.query = "Are they mammals?"
    session.user_language = "english"
    session.use_chat_context = True
    session.enable_query_rewrite = True
    session.enable_pronoun_substitution = True
    session.active_query_rewrite_mode = "salient_fallback"
    document = SimpleNamespace(
        page_content="[No file filter]\nUSER: Tell me about hedgehogs.\n"
        "ASSISTANT: Hedgehogs eat worms.",
        metadata={
            "turn_index": 1,
            "query_user_original": "Tell me about hedgehogs.",
            "subject_web_search": False,
            "subject_fetch_page_content": False,
        },
    )
    rewriter = SimpleNamespace(
        _nlp_for_session=Mock(return_value=nlp), enabled=True, rewrite=Mock()
    )
    context = SimpleNamespace(
        fetch_context_docs=Mock(return_value=[document]), fetch_previous_answer=Mock()
    )
    host: Any = SimpleNamespace(
        promptRewrite=rewriter,
        chatContext=context,
        confidence_logger=Mock(),
        pretty=Mock(),
    )
    assert (
        QueryNormalizer._resolve_referents(host, session, session.query)
        == "Are hedgehogs mammals?"
    )
    context.fetch_previous_answer.assert_not_called()
    rewriter.rewrite.assert_not_called()
    assert session.referent_resolution is not None
    assert session.referent_resolution["fallback"]["status"] == "not_needed"


@pytest.mark.parametrize(
    "query,candidate,reason",
    [
        ("Are they mammals? Create a table.", "Are hedgehogs mammals?", "lost content"),
        (
            "Does it connect to them?",
            "Does the card connect to slots?",
            "multiple unresolved",
        ),
    ],
)
def test_fallback_does_not_drop_actions_or_multiple_references(
    nlp, query, candidate, reason
):
    session = Session()
    session.query = query
    session.user_language = "english"
    session.use_chat_context = True
    session.enable_query_rewrite = True
    session.enable_pronoun_substitution = True
    session.active_query_rewrite_mode = "salient_fallback"
    rewriter = SimpleNamespace(_nlp_for_session=Mock(return_value=nlp), enabled=True)

    def rewrite(s, **_kwargs):
        s.rewrite_was_underspecified = False
        s.rewrite_underspecified_reason = ""
        s.rewrite_failure_kind = ""
        return candidate

    rewriter.rewrite = Mock(side_effect=rewrite)
    host: Any = SimpleNamespace(
        promptRewrite=rewriter,
        chatContext=SimpleNamespace(
            fetch_context_docs=Mock(return_value=[]),
            fetch_previous_answer=Mock(return_value="Hedgehogs, the card and slots."),
        ),
        confidence_logger=Mock(),
        pretty=Mock(),
    )
    assert QueryNormalizer._resolve_referents(host, session, query) == query
    assert session.referent_resolution is not None
    assert session.referent_resolution["fallback"]["status"] == "rejected"
    assert reason in session.referent_resolution["fallback"]["reason"]


def test_pipeline_resolver_respects_history_switch_and_exports_trace(nlp):
    document = SimpleNamespace(
        page_content="[No file filter]\nUSER: Tell me about hedgehogs.\n"
        "ASSISTANT: Hedgehogs eat worms.",
        metadata={
            "turn_index": 1,
            "query_user_original": "Tell me about hedgehogs.",
            "subject_web_search": False,
            "subject_fetch_page_content": False,
        },
    )
    cfg = Mock()
    cfg.get_dict.return_value = deepcopy(_REFERENT_RESOLUTION)
    logger = Mock()
    messages = Mock()
    host: Any = SimpleNamespace(
        cfg=cfg,
        promptRewrite=SimpleNamespace(
            _nlp_for_session=Mock(return_value=nlp), enabled=True
        ),
        chatContext=SimpleNamespace(fetch_context_docs=Mock(return_value=[document])),
        orchestrator=SimpleNamespace(orchestratorMessages=messages),
        confidence_logger=logger,
        pretty=Mock(),
    )
    session: Any = SimpleNamespace(
        user_language="english",
        use_chat_context=True,
        force_skip_rewrite=False,
        enable_pronoun_substitution=True,
        enable_query_rewrite=True,
        max_history_turns=3,
        rewrite_was_underspecified=False,
        web_search=False,
        fetch_page_content=False,
    )
    expanded = QueryNormalizer._resolve_referents(host, session, "Are they mammals?")
    assert expanded.casefold() == "are hedgehogs mammals?"
    assert session.referent_resolution["original_query"] == "Are they mammals?"
    messages.trace_stage.assert_not_called()
    logger.log_step.assert_called_once()
    assert '"candidate_scores"' in logger.log_step.call_args.kwargs["detail"]
    session.referent_confidence_threshold = 1.0
    assert (
        QueryNormalizer._resolve_referents(host, session, "Are they mammals?")
        == "Are they mammals?"
    )
    assert session.referent_resolution["confidence_threshold"] == 1.0
    assert session.rewrite_was_underspecified
    session.rewrite_was_underspecified = False
    session.use_chat_context = False
    QueryNormalizer._resolve_referents(host, session, "Are they mammals?")
    assert session.rewrite_was_underspecified
    assert session.referent_expanded_query == "Are they mammals?"
    assert host.chatContext.fetch_context_docs.call_count == 2


def test_pipeline_resolves_possessive_follow_up_from_history(nlp):
    question = "Tell me about their biology."
    document = SimpleNamespace(
        page_content="[No file filter]\nUSER: Tell me about mealworms.\n"
        "ASSISTANT: Mealworms are beetle larvae.",
        metadata={
            "turn_index": 1,
            "query_user_original": "Tell me about mealworms.",
            "subject_web_search": False,
            "subject_fetch_page_content": False,
        },
    )
    host: Any = SimpleNamespace(
        promptRewrite=SimpleNamespace(
            _nlp_for_session=Mock(return_value=nlp), enabled=True
        ),
        chatContext=SimpleNamespace(fetch_context_docs=Mock(return_value=[document])),
        confidence_logger=Mock(),
        pretty=Mock(),
    )
    session: Any = SimpleNamespace(
        user_language="english",
        use_chat_context=True,
        force_skip_rewrite=False,
        enable_pronoun_substitution=True,
        enable_query_rewrite=True,
        max_history_turns=3,
        rewrite_was_underspecified=False,
        web_search=False,
        fetch_page_content=False,
    )

    expanded = QueryNormalizer._resolve_referents(host, session, question)

    assert expanded == "Tell me about mealworms' biology."
    assert session.referent_resolution["decisions"][0]["pronoun"] == "their"
    assert not session.rewrite_was_underspecified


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
def test_referent_debug_respects_query_rewrite_level(nlp, level, mode, visible):
    document = SimpleNamespace(
        page_content="[No file filter]\nUSER: Tell me about hedgehogs.\n"
        "ASSISTANT: Hedgehogs eat worms.",
        metadata={
            "turn_index": 1,
            "query_user_original": "Tell me about hedgehogs.",
            "subject_web_search": False,
            "subject_fetch_page_content": False,
        },
    )
    pretty = Mock()
    messages = Mock()
    logger = Mock()
    host: Any = SimpleNamespace(
        pretty=pretty,
        promptRewrite=SimpleNamespace(
            _nlp_for_session=Mock(return_value=nlp), enabled=True
        ),
        chatContext=SimpleNamespace(fetch_context_docs=Mock(return_value=[document])),
        orchestrator=SimpleNamespace(orchestratorMessages=messages),
        confidence_logger=logger,
    )
    session: Any = SimpleNamespace(
        user_language="english",
        use_chat_context=True,
        force_skip_rewrite=False,
        enable_pronoun_substitution=True,
        enable_query_rewrite=True,
        max_history_turns=3,
        rewrite_was_underspecified=False,
        debug_level=level,
        debug_mode=mode,
        web_search=False,
        fetch_page_content=False,
    )

    QueryNormalizer._resolve_referents(host, session, "Are they mammals?")

    messages.trace_stage.assert_not_called()
    rewrite_calls = [
        call for call in pretty.write.call_args_list if call.args[1] == "QueryRewrite"
    ]
    assert bool(rewrite_calls) is visible
    detail = logger.log_step.call_args.kwargs["detail"]
    assert "Hedgehogs eat worms." in detail
    if visible:
        severity, label, output = rewrite_calls[-1].args
        assert (severity, label) == ("D", "QueryRewrite")
        assert "Referent resolution: resolved" in output
        assert "input='Are they mammals?'" in output
        assert "output='Are hedgehogs mammals?'" in output
        assert "History annotations:" in output
        assert "'they' -> 'hedgehogs'" in output
        assert "Top candidates: 'hedgehogs'=" in output
        assert "compatible=" in output and "incompatible=" in output
        assert "features=[" not in output and "mentions=[" not in output
        assert '"features"' in detail and '"mentions"' in detail
        assert "Hedgehogs eat worms." not in output


@pytest.mark.parametrize(
    "query,history,expected",
    [
        ("What do elephants eat?", True, "References: none"),
        ("Are they mammals?", False, "no compatible candidates"),
    ],
)
def test_referent_debug_explains_no_reference_or_unresolved(
    nlp, query, history, expected
):
    pretty = Mock()
    host: Any = SimpleNamespace(
        pretty=pretty,
        promptRewrite=SimpleNamespace(
            _nlp_for_session=Mock(return_value=nlp), enabled=True
        ),
        chatContext=SimpleNamespace(fetch_context_docs=Mock(return_value=[])),
        confidence_logger=Mock(),
    )
    session: Any = SimpleNamespace(
        user_language="english",
        use_chat_context=history,
        force_skip_rewrite=False,
        enable_pronoun_substitution=True,
        enable_query_rewrite=True,
        max_history_turns=3,
        rewrite_was_underspecified=False,
        debug_level=2900,
        debug_mode="is",
    )
    QueryNormalizer._resolve_referents(host, session, query)
    assert expected in pretty.write.call_args.args[2]


def test_new_topic_with_explicit_of_complement_is_not_blocked(nlp):
    query = "tell me about the biology of mealworms"
    session = Session()
    session.query = f"new: {query}"
    session.user_language = "english"
    session.use_chat_context = True
    session.enable_pronoun_substitution = True
    session.enable_query_rewrite = True
    session.active_query_rewrite_mode = "salient_fallback"
    context = SimpleNamespace(
        reset_conversation=Mock(),
        fetch_context_docs=Mock(return_value=[]),
    )
    host: Any = SimpleNamespace(
        promptRewrite=SimpleNamespace(
            _nlp_for_session=Mock(return_value=nlp), enabled=True
        ),
        chatContext=context,
        confidence_logger=Mock(),
        _fileUtils=SimpleNamespace(reset_lang_detection_events=Mock()),
        pretty=Mock(),
        parse_chat_command=RAGChatImpl.parse_chat_command,
    )

    clean_query = RAGChatImpl._prepare_session(host, session)
    result = QueryNormalizer._resolve_referents(host, session, query)
    gate = RetrievalGate(cfg=Mock(get=Mock(return_value=[])), pretty=Mock(), nlp=nlp)

    assert clean_query == query
    assert result == query
    assert session.force_skip_rewrite
    context.reset_conversation.assert_called_once()
    assert session.referent_resolution is not None
    assert session.referent_resolution["references"] == []
    assert not session.rewrite_was_underspecified
    assert not gate.check_pronouns_resolved(session)


def test_referent_debug_aggregates_many_candidates_but_keeps_full_trace(nlp):
    document = SimpleNamespace(
        page_content="[No file filter]\nUSER: Tell me about hedgehogs.\n"
        "ASSISTANT: Hedgehogs eat beetles, worms, slugs, snails, crickets, "
        "ants, spiders, caterpillars, rodents, frogs and birds.",
        metadata={
            "turn_index": 1,
            "query_user_original": "Tell me about hedgehogs.",
            "subject_web_search": False,
            "subject_fetch_page_content": False,
        },
    )
    pretty = Mock()
    logger = Mock()
    host: Any = SimpleNamespace(
        pretty=pretty,
        promptRewrite=SimpleNamespace(
            _nlp_for_session=Mock(return_value=nlp), enabled=True
        ),
        chatContext=SimpleNamespace(fetch_context_docs=Mock(return_value=[document])),
        confidence_logger=logger,
    )
    session: Any = SimpleNamespace(
        user_language="english",
        use_chat_context=True,
        force_skip_rewrite=False,
        enable_pronoun_substitution=True,
        enable_query_rewrite=True,
        max_history_turns=3,
        rewrite_was_underspecified=False,
        debug_level=2900,
        debug_mode="is",
        web_search=False,
        fetch_page_content=False,
    )

    QueryNormalizer._resolve_referents(host, session, "Are they mammals?")

    output = pretty.write.call_args.args[2]
    decision = session.referent_resolution["decisions"][0]
    eligible = [item for item in decision["candidate_scores"] if item["compatible"]]
    assert len(eligible) > 3
    assert len(output.splitlines()) <= 5
    assert f"compatible={len(eligible)}" in output
    for candidate in eligible[:3]:
        assert f"{candidate['candidate']!r}={candidate['score']:.3f}" in output
    assert f"{eligible[3]['candidate']!r}=" not in output
    assert (
        json.loads(logger.log_step.call_args.kwargs["detail"])
        == session.referent_resolution
    )
    assert len(decision["candidate_scores"]) > 3


@pytest.mark.parametrize("history_available", [True, False])
def test_orchestrator_plan_runs_resolver_before_normalization(nlp, history_available):
    query = "Are they mammals?"
    document = SimpleNamespace(
        page_content="[No file filter]\nUSER: Tell me about hedgehogs.\n"
        "ASSISTANT: Hedgehogs eat worms.",
        metadata={
            "turn_index": 1,
            "query_user_original": "Tell me about hedgehogs.",
            "subject_web_search": False,
            "subject_fetch_page_content": False,
        },
    )
    config = {"mode": "salient"}
    cfg = Mock()
    cfg.get_dict.return_value = config
    session: Any = SimpleNamespace(
        query=query,
        user_language="english",
        use_chat_context=history_available,
        force_skip_rewrite=False,
        enable_pronoun_substitution=True,
        enable_query_rewrite=True,
        max_history_turns=3,
        rewrite_was_underspecified=False,
        enable_keyword_action_splitter=False,
        history_rewrite_input_query=None,
        retrieve_mode="VECTOR",
        web_search=False,
        fetch_page_content=False,
    )
    host: Any = SimpleNamespace(
        cfg=cfg,
        promptRewrite=SimpleNamespace(
            _nlp_for_session=Mock(return_value=nlp),
            enabled=True,
        ),
        chatContext=SimpleNamespace(
            conversation_id=None, fetch_context_docs=Mock(return_value=[document])
        ),
        confidence_logger=Mock(),
        pretty=Mock(),
        prepare_session=Mock(return_value=query),
        _detect_raw_query_language=Mock(return_value="english"),
        normalize_language_bucket=Mock(return_value="en"),
    )
    orchestrator = Orchestrator(host)
    orchestrator.orchestratorMessages = Mock()
    host.orchestrator = orchestrator
    host._resolve_referents = lambda s, q: QueryNormalizer._resolve_referents(
        host, s, q
    )
    host.normalize_query = Mock(side_effect=lambda s, _: (s.query, []))
    gate_cfg: Any = SimpleNamespace(get=Mock(return_value=[]))
    gate = RetrievalGate(cfg=gate_cfg, pretty=Mock(), nlp=nlp)
    host.check_gates = lambda s, _q: gate.check_pronouns_resolved(s)

    plan = orchestrator._resolve_plan(session)

    assert plan.user_query_original == query
    assert plan.final_query == (
        "Are hedgehogs mammals?" if history_available else query
    )
    assert session.rewrite_was_underspecified is not history_available
    assert host.normalize_query.call_args.args[0].query == plan.final_query
    assert session.referent_resolution["status"] == (
        "resolved" if history_available else "unresolved"
    )
    assert orchestrator._is_retrieval_gated(session, plan) is not history_available
    if not history_available:
        assert "clarify" in session.clarification_response.lower()


def test_resolution_state_is_reset_each_turn():
    session = Session()
    session.referent_resolution = {"decisions": ["old"]}
    session.referent_expanded_query = "old query"
    session.reset_turn_state()
    assert session.referent_resolution is None
    assert session.referent_expanded_query is None


def test_service_prefix_is_preserved_through_latest_answer_fallback(nlp):
    from test_prompt_rewrite import _json_resp, _make_rewriter

    user_query = "Are they mammals?"
    original = "Do not replace it in this instruction.\n\n" + user_query
    answer = "Hedgehogs eat worms."
    rewriter = _make_rewriter(
        llm_response=_json_resp(
            contextual="Are hedgehogs mammals?", standalone="Are hedgehogs mammals?"
        )
    )
    rewriter._nlp = nlp
    session = Session()
    session.query = original
    session.user_query_input = user_query
    session.is_service = True
    session.use_chat_context = True
    session.enable_query_rewrite = True
    session.enable_pronoun_substitution = True
    session.enable_keyword_action_splitter = False
    session.referent_confidence_threshold = 1.0
    cfg = SimpleNamespace(
        get_dict=lambda key, default=None: (
            {"mode": "salient_fallback"} if key == "_QUERY_REWRITE" else default
        )
    )
    document = SimpleNamespace(
        page_content="[No file filter]\nUSER: Tell me about hedgehogs.\n"
        f"ASSISTANT: {answer}",
        metadata={
            "turn_index": 1,
            "query_user_original": "Tell me about hedgehogs.",
            "subject_web_search": False,
            "subject_fetch_page_content": False,
        },
    )
    host: Any = SimpleNamespace(
        cfg=cfg,
        promptRewrite=rewriter,
        chatContext=SimpleNamespace(
            conversation_id=None,
            fetch_context_docs=Mock(return_value=[document]),
            fetch_previous_answer=Mock(return_value=answer),
        ),
        confidence_logger=Mock(),
        pretty=Mock(),
        prepare_session=Mock(return_value=original),
        _detect_raw_query_language=Mock(return_value="english"),
        parse_chat_command=RAGChatImpl.parse_chat_command,
        normalize_query=Mock(side_effect=lambda s, _: (s.query, [])),
    )
    host._resolve_referents = lambda s, q: QueryNormalizer._resolve_referents(
        host, s, q
    )
    plan = Orchestrator(host)._resolve_plan(session)
    assert (
        plan.final_query
        == "Do not replace it in this instruction.\n\nAre hedgehogs mammals?"
    )
    assert session.referent_resolution is not None
    assert session.referent_resolution["fallback"]["status"] == "accepted"
    assert not session.rewrite_was_underspecified


def test_service_system_prefix_is_not_analyzed_or_substituted(nlp):
    user_query = "Are they mammals?"
    original = "Do not replace it in this instruction.\n\n" + user_query
    config = {"mode": "salient"}
    cfg = Mock()
    cfg.get_dict.return_value = config
    session: Any = SimpleNamespace(
        query=original,
        user_query_input=user_query,
        is_service=True,
        user_language="english",
        use_chat_context=True,
        force_skip_rewrite=False,
        enable_pronoun_substitution=True,
        enable_query_rewrite=True,
        max_history_turns=3,
        rewrite_was_underspecified=False,
        enable_keyword_action_splitter=False,
        retrieve_mode="VECTOR",
        history_rewrite_input_query=None,
        web_search=False,
        fetch_page_content=False,
    )
    document = SimpleNamespace(
        page_content="[No file filter]\nUSER: Tell me about hedgehogs.\n"
        "ASSISTANT: Hedgehogs eat worms.",
        metadata={
            "turn_index": 1,
            "query_user_original": "Tell me about hedgehogs.",
            "subject_web_search": False,
            "subject_fetch_page_content": False,
        },
    )
    host: Any = SimpleNamespace(
        cfg=cfg,
        promptRewrite=SimpleNamespace(
            _nlp_for_session=Mock(return_value=nlp),
            enabled=True,
        ),
        chatContext=SimpleNamespace(
            conversation_id=None, fetch_context_docs=Mock(return_value=[document])
        ),
        confidence_logger=Mock(),
        pretty=Mock(),
        prepare_session=Mock(return_value=original),
        _detect_raw_query_language=Mock(return_value="english"),
        normalize_language_bucket=Mock(return_value="en"),
        parse_chat_command=RAGChatImpl.parse_chat_command,
    )
    orchestrator = Orchestrator(host)
    orchestrator.orchestratorMessages = Mock()
    host.orchestrator = orchestrator
    host._resolve_referents = lambda s, q: QueryNormalizer._resolve_referents(
        host, s, q
    )
    host.normalize_query = Mock(side_effect=lambda s, _: (s.query, []))

    plan = orchestrator._resolve_plan(session)

    assert (
        plan.final_query
        == "Do not replace it in this instruction.\n\nAre hedgehogs mammals?"
    )
    assert session.referent_resolution["original_query"] == user_query
    assert [item["pronoun"] for item in session.referent_resolution["decisions"]] == [
        "they"
    ]
    gate_cfg: Any = SimpleNamespace(
        get=Mock(return_value=[]), get_bool=Mock(return_value=False)
    )
    host.cfg = gate_cfg
    host.aiHelpers = SimpleNamespace(
        check_user_prompt_with_filter_chain=Mock(return_value=(False, [])),
        check_prompt_with_llm_guard=Mock(return_value=(False, "")),
    )
    host._log_final_query_check = Mock()
    host.pretty = Mock()
    host.retrievalGate = RetrievalGate(cfg=gate_cfg, pretty=Mock(), nlp=nlp)
    host.intent_filter = SimpleNamespace(
        score_query=Mock(return_value=(0, "ALLOW", []))
    )
    assert not QueryNormalizer._check_gates(host, session, plan.final_query)
    assert session.query == plan.final_query
    host.aiHelpers.check_user_prompt_with_filter_chain.assert_called_once_with(
        plan.final_query, "PROMPT_CHECK"
    )


def test_original_query_selector_uses_expanded_form_for_retrieval():
    query = "Are they mammals?"
    expanded = "Are hedgehogs mammals?"
    session: Any = SimpleNamespace(
        keyword_action_split=None,
        user_query_original=query,
        referent_expanded_query=expanded,
        user_language="english",
    )
    orchestrator = Orchestrator(
        SimpleNamespace(normalize_language_bucket=Mock(return_value="en"))
    )
    plan = RetrievalPlan(query, expanded, [], "VECTOR", expanded, expanded)
    assert (
        orchestrator.orchestratorOverrides.query_from_source(
            session, plan=plan, source_name="ORIGINAL_QUERY"
        )
        == expanded
    )


@pytest.mark.parametrize(
    "resolution",
    [
        {"decisions": [{"selected_referent": "hedgehogs"}]},
        {
            "decisions": [{"selected_referent": None}],
            "fallback": {"status": "accepted", "added_terms": ["hedgehog"]},
        },
    ],
)
def test_splitter_receives_resolved_query_and_rejects_lost_referent(
    nlp, monkeypatch, resolution
):
    query = "Are they mammals?"
    expanded = "Are hedgehogs mammals?"
    split = KeywordActionSplit(
        retrieval_queries=["Are animals mammals?"],
        action_part=None,
        answer_instruction="",
        entities=[],
        key_words=[],
    )
    splitter = Mock()
    splitter.split.return_value = split
    monkeypatch.setattr(
        "Orchestrator.Orchestrator.KeywordActionSplitter", lambda **_: splitter
    )
    host: Any = SimpleNamespace(
        cfg=Mock(),
        pretty=Mock(),
        helperInstance=Mock(),
        promptRewrite=SimpleNamespace(_nlp_for_session=Mock(return_value=nlp)),
        _detect_raw_query_language=Mock(),
        normalize_language_bucket=Mock(),
    )
    session: Any = SimpleNamespace(
        user_language="english",
        referent_expanded_query=expanded,
        referent_resolution=resolution,
    )
    orchestrator = Orchestrator(host)
    plan = orchestrator._resolve_split_plan(session, query)
    assert splitter.split.call_args.kwargs["request"] == expanded
    assert session.keyword_action_status == "failed"
    assert "losing a resolved reference" in session.clarification_response
    assert plan.final_query == ""
