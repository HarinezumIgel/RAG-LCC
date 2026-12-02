"""Experimental conversation metadata and clarification integration."""

from copy import deepcopy
import json
from types import SimpleNamespace
from typing import Any
from unittest.mock import MagicMock, Mock
from uuid import uuid4

import chromadb
import numpy as np
import pytest
import spacy
from chromadb.api.types import Metadata

from Chat.ChatContext import ChatContext
from Chat.Chatter import Chatter, _store_chat_turn
from Chat.Query.ChatHistoryMetadata import ChatHistoryMetadata
from Chat.Query.PendingClarification import (
    ClarificationReply,
    PendingClarificationStore,
)
from Chat.Query.QueryNormalizer import QueryNormalizer
from Chat.Query.ReferentResolver import (
    CandidateScore,
    ReferentResolver,
    ReferentSource,
    close_candidates,
)
from Chat.RAGChatImpl import RAGChatImpl
from Configuration.Config_RAGChat_Rewrite import _REFERENT_RESOLUTION
from Globals.Session import Session
from Gui.Colors import BROWN
from Orchestrator.Orchestrator import Orchestrator


@pytest.fixture(scope="module")
def nlp():
    pytest.importorskip("en_core_web_sm")
    return spacy.load("en_core_web_sm")


@pytest.fixture
def context(monkeypatch):
    settings = Mock()
    settings.get_dict.return_value = deepcopy(_REFERENT_RESOLUTION)
    monkeypatch.setattr(
        "Chat.Query.ReferentResolver.Config", Mock(return_value=settings)
    )
    client = chromadb.EphemeralClient()
    collection = client.create_collection(f"conversation-metadata-{uuid4().hex}")

    class Context:
        add_chat_turn = ChatContext.add_chat_turn
        _fetch_context_docs = ChatContext._fetch_context_docs
        fetch_context_docs = ChatContext.fetch_context_docs
        fetch_previous_answer = ChatContext.fetch_previous_answer
        fetch_previous_subject = ChatContext.fetch_previous_subject
        _latest_compatible_turn = ChatContext._latest_compatible_turn
        _clean_assistant_response = staticmethod(ChatContext._clean_assistant_response)
        _strip_sources_section = staticmethod(ChatContext._strip_sources_section)
        split_history_turn = staticmethod(ChatContext.split_history_turn)

        def __init__(self):
            self.conversation_id = "conversation"
            self.collection_name = "test"
            self.turn_index = 0
            self.pretty = Mock()

        def _init_chat_collection(self, session):
            return collection

        def _prune_chat_context(self, session):
            pass

        def _upsert_to_collection(self, session, docs, ids, metadatas):
            cleaned: list[Metadata] = [
                {
                    key: (
                        value
                        if isinstance(value, (str, int, float, bool))
                        else str(value)
                    )
                    for key, value in meta.items()
                }
                for meta in metadatas
            ]
            collection.add(
                ids=ids,
                documents=docs,
                metadatas=cleaned,
                embeddings=np.ones((len(ids), 1), dtype=np.float32),
            )

        def add_annotated_turn(self, session, user, answer, nlp):
            split = session.keyword_action_split
            metadata = ChatHistoryMetadata.create(
                ReferentResolver(nlp=nlp, session=session),
                self.turn_index + 1,
                user,
                self._clean_assistant_response(answer).strip(),
                (split.action_part or "") if split is not None else "",
                session.referent_resolution,
            )
            self.add_chat_turn(
                session, user, answer, metadata_json=metadata.serialize()
            )

    return Context(), collection


@pytest.fixture
def session():
    value = Session()
    value.chat_name = "chat"
    value.collection_name = "test"
    value.use_chat_context = True
    value.current_query_lang = value.user_language = "english"
    value.turns = 20
    value.max_history_turns = 10
    value.enable_query_rewrite = True
    value.enable_pronoun_substitution = True
    value.active_query_rewrite_mode = "salient"
    value.referent_confidence_threshold = 0.0
    value.referent_ambiguity_margin = 1.0
    return value


def _host(context, nlp) -> Any:
    cfg = Mock()
    cfg.get_dict.return_value = {}
    return SimpleNamespace(
        cfg=cfg,
        chatContext=context,
        pretty=Mock(),
        confidence_logger=Mock(),
        promptRewrite=SimpleNamespace(
            _nlp_for_session=Mock(return_value=nlp), enabled=True, rewrite=Mock()
        ),
    )


def test_stored_mentions_preserve_legacy_resolution_and_original_history(
    context, session, nlp
):
    ctx, collection = context
    session.resolved_subject_query = "What do cats and dogs eat?"
    session.keyword_action_split = SimpleNamespace(action_part="make a table")
    ctx.add_annotated_turn(
        session, "Tell me about cats and dogs.", "Cats and dogs eat food.", nlp
    )
    stored = collection.get(include=["documents", "metadatas"])
    annotation = ChatHistoryMetadata.deserialize(
        stored["metadatas"][0]["conversation_metadata"], 1
    )
    assert "resolved_subject" not in json.loads(annotation.serialize())
    assert (
        stored["metadatas"][0]["resolved_subject_query"] == "What do cats and dogs eat?"
    )
    assert annotation.action == "make a table"
    assert {mention.role for mention in annotation.mentions} == {"user", "assistant"}
    assert "USER: Tell me about cats and dogs." in stored["documents"][0]

    host = _host(ctx, nlp)
    query = "Do they sleep?"
    result = QueryNormalizer._resolve_referents(host, session, query)
    assert result == query
    trace = session.referent_resolution
    assert trace["metadata_turns"] == [1]
    assert trace["decisions"][0]["reason"] == "candidate scores are too close"

    # Removing cached annotations must produce the same resolver scores.
    collection.update(ids=stored["ids"], metadatas=[{"conversation_metadata": ""}])
    session.rewrite_was_underspecified = False
    QueryNormalizer._resolve_referents(host, session, query)
    assert session.referent_resolution["decisions"] == trace["decisions"]
    assert (
        host.pretty.write.called
    )  # Invalid stored JSON is reported, not silently trusted.


def test_completed_turn_stores_and_reuses_resolved_subject_and_reference(
    context,
    session,
    nlp,
    monkeypatch,
):
    ctx, collection = context
    ctx.add_chat_turn(session, "Tell me about hedgehogs.", "Hedgehogs sleep.")
    session.referent_confidence_threshold = 0.6
    session.referent_ambiguity_margin = 0.05
    host = _host(ctx, nlp)
    assert QueryNormalizer._resolve_referents(host, session, "Are they mammals?") == (
        "Are hedgehogs mammals?"
    )
    chatter = Mock(
        spec=Chatter,
        chatContext=ctx,
        rag=SimpleNamespace(promptRewrite=host.promptRewrite),
    )
    _store_chat_turn(chatter, session, "Are they mammals?", "Yes.")
    latest = ctx.fetch_context_docs(session)[-1]
    data = json.loads(latest.metadata["conversation_metadata"])
    assert data["subject_query"] == "Are hedgehogs mammals?"
    assert "hedgehogs" in [item["text"].casefold() for item in data["subjects"]]
    assert data["references"] == [
        {
            "reference": "they",
            "start": 4,
            "end": 8,
            "referent": "hedgehogs",
            "status": "resolved",
        }
    ]
    assert data["ellipsis"] == []

    extracted = []
    original_extract = ReferentResolver.extract_mentions

    def track_extraction(resolver, sources):
        extracted.extend(source.role for source in sources)
        return original_extract(resolver, sources)

    monkeypatch.setattr(ReferentResolver, "extract_mentions", track_extraction)
    session.max_history_turns = 1
    session.rewrite_was_underspecified = False
    assert QueryNormalizer._resolve_referents(host, session, "Do they sleep?") == (
        "Do hedgehogs sleep?"
    )
    assert session.referent_resolution["metadata_turns"] == [2]
    assert extracted == []
    assert any(
        mention["role"] == "user_subject"
        for score in session.referent_resolution["decisions"][0]["candidate_scores"]
        for mention in score["mentions"]
    )

    stored = collection.get(where={"turn_index": 2}, include=["metadatas"])
    collection.update(
        ids=stored["ids"], metadatas=[{"referent_expanded_query": "Are cats mammals?"}]
    )
    session.rewrite_was_underspecified = False
    fallback = QueryNormalizer._resolve_referents(host, session, "Do they sleep?")
    assert "hedgehogs" not in fallback.casefold() and "cats" not in fallback.casefold()
    assert session.referent_resolution["metadata_turns"] == []
    assert any(
        "subject does not match" in str(call)
        for call in host.pretty.write.call_args_list
    )


def test_ellipsis_is_recorded_and_provided_to_fallback(context, session, nlp):
    ctx, _ = context
    host = _host(ctx, nlp)
    chatter = Mock(
        spec=Chatter,
        chatContext=ctx,
        rag=SimpleNamespace(promptRewrite=host.promptRewrite),
    )
    session.resolved_subject_query = "What do hedgehogs eat?"
    session.subject_reuse_eligible = True
    _store_chat_turn(chatter, session, "Make a table.", "Hedgehogs eat insects.")
    annotation = json.loads(
        ctx.fetch_context_docs(session)[0].metadata["conversation_metadata"]
    )
    assert annotation["ellipsis"] == [
        {
            "kind": "inherited_subject",
            "text": "Make a table.",
            "status": "resolved",
        }
    ]

    session.active_query_rewrite_mode = "salient_fallback"
    session.subject_reuse_eligible = False
    session.rewrite_was_underspecified = False
    host.promptRewrite.rewrite.return_value = "Which eat plants?"
    QueryNormalizer._resolve_referents(host, session, "Which eat plants?")
    supplied = host.promptRewrite.rewrite.call_args.kwargs["previous_answer"]
    assert '"kind": "inherited_subject"' in supplied
    assert (
        session.referent_resolution["fallback_context"]["ellipsis"]
        == annotation["ellipsis"]
    )


def test_inherited_subject_retains_validated_mentions(context, session, nlp):
    ctx, _ = context
    host = _host(ctx, nlp)
    chatter = Mock(
        spec=Chatter,
        chatContext=ctx,
        rag=SimpleNamespace(promptRewrite=host.promptRewrite),
    )
    ctx.add_chat_turn(session, "Tell me about hedgehogs.", "Hedgehogs sleep.")
    session.referent_confidence_threshold = 0.6
    session.referent_ambiguity_margin = 0.05
    QueryNormalizer._resolve_referents(host, session, "Are they mammals?")
    session.resolved_subject_query = "Are hedgehogs mammals?"
    _store_chat_turn(chatter, session, "Are they mammals?", "Yes.")

    session.subject_reuse_eligible = True
    session.referent_resolution = None
    _store_chat_turn(chatter, session, "Make a table.", "Yes.")
    annotation = json.loads(
        ctx.fetch_context_docs(session)[-1].metadata["conversation_metadata"]
    )
    assert [item["text"].casefold() for item in annotation["subjects"]] == ["hedgehogs"]
    assert annotation["ellipsis"][0]["kind"] == "inherited_subject"

    session.subject_reuse_eligible = False
    session.max_history_turns = 1
    session.rewrite_was_underspecified = False
    assert QueryNormalizer._resolve_referents(host, session, "Do they sleep?") == (
        "Do hedgehogs sleep?"
    )


def test_service_prefix_is_not_included_in_structured_subject(context, session, nlp):
    ctx, _ = context
    host = _host(ctx, nlp)
    chatter = Mock(
        spec=Chatter,
        chatContext=ctx,
        rag=SimpleNamespace(promptRewrite=host.promptRewrite),
    )
    ctx.add_chat_turn(session, "Tell me about hedgehogs.", "Hedgehogs sleep.")
    session.referent_confidence_threshold = 0.6
    session.referent_ambiguity_margin = 0.05
    QueryNormalizer._resolve_referents(host, session, "Are they mammals?")
    prefix = "Use clear language.\n\n"
    session.referent_expanded_query = prefix + "Are hedgehogs mammals?"
    _store_chat_turn(chatter, session, prefix + "Are they mammals?", "Yes.")

    stored = ctx.fetch_context_docs(session)[-1].metadata
    metadata = json.loads(stored["conversation_metadata"])
    assert metadata["subject_query"] == "Are hedgehogs mammals?"
    assert stored["referent_expanded_query"] == "Are hedgehogs mammals?"
    assert [item["text"].casefold() for item in metadata["subjects"]] == ["hedgehogs"]
    reference = metadata["references"][0]
    assert reference["referent"] == "hedgehogs"
    assert reference["start"] == len(prefix) + 4
    assert (prefix + "Are they mammals?")[
        reference["start"] : reference["end"]
    ] == "they"
    session.max_history_turns = 1
    session.rewrite_was_underspecified = False
    assert QueryNormalizer._resolve_referents(host, session, "Do they sleep?") == (
        "Do hedgehogs sleep?"
    )


@pytest.mark.parametrize(
    "subject,source,status",
    [
        ("Which eat plants?", "original", "unresolved"),
        ("Which animals eat plants?", "expanded", "resolved"),
    ],
)
def test_elliptical_selection_records_resolution_status(
    context, session, nlp, subject, source, status
):
    metadata = ChatHistoryMetadata.create(
        ReferentResolver(nlp=nlp, session=session),
        1,
        "Which eat plants?",
        "An answer.",
        "",
        None,
        subject_query=subject,
        subject_source=source,
    )
    assert metadata.ellipsis == [
        {"kind": "selection", "text": "Which", "status": status}
    ]


def test_fallback_resolution_does_not_invent_reference_mapping(context, session, nlp):
    metadata = ChatHistoryMetadata.create(
        ReferentResolver(nlp=nlp, session=session),
        1,
        "Are they mammals?",
        "Yes.",
        "",
        {
            "original_query": "Are they mammals?",
            "status": "resolved_by_fallback",
            "decisions": [
                {"pronoun": "they", "start": 4, "end": 8, "selected_referent": None}
            ],
        },
        subject_query="Are hedgehogs mammals?",
        subject_source="expanded",
    )
    assert metadata.references == [
        {
            "reference": "they",
            "start": 4,
            "end": 8,
            "referent": None,
            "status": "resolved_by_fallback",
        }
    ]
    assert (
        ChatHistoryMetadata.deserialize(metadata.serialize(), 1).references
        == metadata.references
    )


def test_fallback_subject_candidates_are_reused_without_inventing_a_mapping(
    context, session, nlp
):
    ctx, _ = context
    ctx.add_chat_turn(session, "Tell me about hedgehogs.", "Hedgehogs sleep.")
    host = _host(ctx, nlp)
    session.active_query_rewrite_mode = "salient_fallback"
    session.referent_confidence_threshold = 1.0
    session.referent_ambiguity_margin = 0.05

    def rewrite(current, **_kwargs):
        current.rewrite_was_underspecified = False
        current.rewrite_underspecified_reason = ""
        current.rewrite_failure_kind = ""
        return "Are hedgehogs mammals?"

    host.promptRewrite.rewrite.side_effect = rewrite
    assert QueryNormalizer._resolve_referents(host, session, "Are they mammals?") == (
        "Are hedgehogs mammals?"
    )
    chatter = Mock(
        spec=Chatter,
        chatContext=ctx,
        rag=SimpleNamespace(promptRewrite=host.promptRewrite),
    )
    _store_chat_turn(chatter, session, "Are they mammals?", "Yes.")
    annotation = json.loads(
        ctx.fetch_context_docs(session)[-1].metadata["conversation_metadata"]
    )
    assert annotation["references"][0]["status"] == "resolved_by_fallback"
    assert annotation["references"][0]["referent"] is None
    assert [item["text"].casefold() for item in annotation["subjects"]] == ["hedgehogs"]

    session.active_query_rewrite_mode = "salient"
    session.referent_confidence_threshold = 0.6
    session.max_history_turns = 1
    session.rewrite_was_underspecified = False
    assert QueryNormalizer._resolve_referents(host, session, "Do they sleep?") == (
        "Do hedgehogs sleep?"
    )


def test_oversized_annotations_are_reported_and_raw_turn_is_stored(
    context,
    session,
    nlp,
    monkeypatch,
):
    ctx, collection = context
    host = _host(ctx, nlp)
    chatter = Mock(
        spec=Chatter,
        chatContext=ctx,
        rag=SimpleNamespace(promptRewrite=host.promptRewrite),
    )
    monkeypatch.setattr(ChatHistoryMetadata, "MAX_BYTES", 1)
    _store_chat_turn(chatter, session, "Tell me about cats.", "Cats sleep.")
    stored = collection.get(include=["documents", "metadatas"])
    assert "conversation_metadata" not in stored["metadatas"][0]
    assert "USER: Tell me about cats." in stored["documents"][0]
    assert any(
        "exceeds the per-turn size limit" in str(call)
        for call in ctx.pretty.write.call_args_list
    )


def test_stale_annotations_are_reported_and_reparsed(context, session, nlp):
    ctx, collection = context
    ctx.add_annotated_turn(session, "Tell me about cats.", "Cats sleep.", nlp)
    session.debug_level = 3010
    session.debug_mode = "is"
    stored = collection.get(include=["metadatas"])
    annotation = json.loads(stored["metadatas"][0]["conversation_metadata"])
    annotation["source_digest"] = "stale"
    collection.update(
        ids=stored["ids"], metadatas=[{"conversation_metadata": json.dumps(annotation)}]
    )
    host = _host(ctx, nlp)
    QueryNormalizer._resolve_referents(host, session, "Do they sleep?")
    assert session.referent_resolution["metadata_turns"] == []
    assert any("do not match" in str(call) for call in host.pretty.write.call_args_list)
    assert not any(
        "Reused ChatHistoryMetadata" in call.args[2]
        for call in host.pretty.write.call_args_list
    )
    assert (
        session.referent_resolution["decisions"][0]["selected_referent"].casefold()
        == "cats"
    )


def test_version_one_annotations_remain_usable(context, session, nlp):
    ctx, collection = context
    ctx.add_annotated_turn(session, "Tell me about cats.", "Cats sleep.", nlp)
    stored = collection.get(include=["metadatas"])
    annotation = json.loads(stored["metadatas"][0]["conversation_metadata"])
    for key in (
        "subject_query",
        "subject_source",
        "subjects",
        "references",
        "ellipsis",
    ):
        annotation.pop(key)
    annotation.update(version=1, resolved_subject="Tell me about cats.")
    collection.update(
        ids=stored["ids"], metadatas=[{"conversation_metadata": json.dumps(annotation)}]
    )

    host = _host(ctx, nlp)
    QueryNormalizer._resolve_referents(host, session, "Do they sleep?")
    assert session.referent_resolution["metadata_turns"] == [1]
    assert (
        session.referent_resolution["decisions"][0]["selected_referent"].casefold()
        == "cats"
    )
    migrated = ChatHistoryMetadata.deserialize(json.dumps(annotation), 1)
    assert json.loads(migrated.serialize())["version"] == 3
    assert "resolved_subject" not in json.loads(migrated.serialize())
    for invalid in (None, 42):
        annotation["resolved_subject"] = invalid
        with pytest.raises(ValueError, match="invalid chat history metadata fields"):
            ChatHistoryMetadata.deserialize(json.dumps(annotation), 1)
    del annotation["resolved_subject"]
    with pytest.raises(ValueError, match="invalid chat history metadata fields"):
        ChatHistoryMetadata.deserialize(json.dumps(annotation), 1)


def test_version_two_annotations_remain_usable(context, session, nlp):
    ctx, collection = context
    ctx.add_annotated_turn(session, "Tell me about cats.", "Cats sleep.", nlp)
    stored = collection.get(include=["metadatas"])
    annotation = json.loads(stored["metadatas"][0]["conversation_metadata"])
    for key in (
        "subject_query",
        "subject_source",
        "subjects",
        "references",
        "ellipsis",
    ):
        annotation.pop(key)
    annotation["version"] = 2
    collection.update(
        ids=stored["ids"], metadatas=[{"conversation_metadata": json.dumps(annotation)}]
    )
    QueryNormalizer._resolve_referents(_host(ctx, nlp), session, "Do they sleep?")
    assert session.referent_resolution["metadata_turns"] == [1]
    assert (
        session.referent_resolution["decisions"][0]["selected_referent"].casefold()
        == "cats"
    )


def test_empty_cached_mentions_do_not_trigger_reparsing(context, session, nlp):
    parser = Mock(side_effect=nlp)
    resolver = ReferentResolver(nlp=parser, session=session)
    result = resolver.resolve(
        "Do they sleep?",
        [
            ReferentSource("Cats sleep.", "user", 1),
            ReferentSource("Dogs sleep.", "assistant", 1),
        ],
        cached_mentions={("user", 1): []},
    )
    assert all(call.args[0] != "Cats sleep." for call in parser.call_args_list)
    assert any(call.args[0] == "Dogs sleep." for call in parser.call_args_list)
    assert result.decisions[0].candidate_scores[0].candidate.casefold() == "dogs"


def test_close_candidates_respect_compatibility_and_strict_margin():
    scores = [
        CandidateScore("incompatible", 1.0, {}, False, []),
        CandidateScore("first", 0.75, {}, True, []),
        CandidateScore("second", 0.5, {}, True, []),
    ]
    assert [item.candidate for item in close_candidates(scores, 0.25)] == ["first"]
    assert [item.candidate for item in close_candidates(scores, 0.26)] == [
        "first",
        "second",
    ]
    assert close_candidates(scores, 0.0) == []


def test_ambiguous_clarification_persists_and_resumes_once(context, session, nlp):
    ctx, collection = context
    ctx.add_annotated_turn(
        session, "Tell me about cats and dogs.", "Cats and dogs sleep.", nlp
    )
    host = _host(ctx, nlp)
    QueryNormalizer._resolve_referents(host, session, "Do they sleep?")
    store = PendingClarificationStore(ctx)
    choices = store.save(session)
    assert {"cats", "dogs"} <= {item.casefold() for item in choices}
    assert collection.count() == 1
    # A new request/session sees the stored pending question, without a synthetic turn.
    next_session = Session()
    next_session.chat_name = session.chat_name
    next_session.use_chat_context = True
    next_session.current_query_lang = "english"
    resumed = store.consume(next_session, "cats")
    assert resumed == ClarificationReply(
        "Do cats sleep?", "cats", "they", "Do they sleep?"
    )
    assert store.consume(next_session, "cats") is None
    assert collection.count() == 1


@pytest.mark.parametrize("level,visible", [(2900, True), (2901, False), (0, False)])
def test_metadata_and_clarification_debug_respects_query_rewrite_level(
    context, session, nlp, level, visible
):
    ctx, _ = context
    session.debug_level = level
    session.debug_mode = "is"
    ctx.add_annotated_turn(
        session, "Tell me about cats and dogs.", "Cats and dogs sleep.", nlp
    )
    host = _host(ctx, nlp)
    QueryNormalizer._resolve_referents(host, session, "Do they sleep?")
    store = PendingClarificationStore(ctx)
    assert store.save(session)
    assert store.consume(session, "cats") is not None

    messages = [call.args[2] for call in ctx.pretty.write.call_args_list]
    assert (
        any("Stored conversation annotations" in message for message in messages)
        is visible
    )
    assert (
        any("Pending clarification saved" in message for message in messages) is visible
    )
    assert (
        any("Pending clarification resolved" in message for message in messages)
        is visible
    )
    for call in ctx.pretty.write.call_args_list:
        assert call.kwargs["color"] == BROWN
    resolver_messages = [call.args[2] for call in host.pretty.write.call_args_list]
    assert (
        any("cached_turns=[1]" in message for message in resolver_messages) is visible
    )


@pytest.mark.parametrize(
    "level,mode,show_metadata,show_pending",
    [
        (0, "le", False, False),
        (2900, "is", False, False),
        (3000, "is", False, True),
        (3010, "is", True, False),
        (3000, "le", False, True),
        (3010, "le", True, True),
        (3010, "ge", True, False),
    ],
)
def test_full_metadata_and_pending_debug_respect_level_and_mode(
    context, session, nlp, level, mode, show_metadata, show_pending
):
    ctx, collection = context
    session.debug_level = level
    session.debug_mode = mode
    ctx.add_annotated_turn(
        session, "Tell me about cats and dogs.", "Cats and dogs sleep.", nlp
    )
    stored = collection.get(include=["metadatas"])
    annotation = json.loads(stored["metadatas"][0]["conversation_metadata"])
    host = _host(ctx, nlp)
    QueryNormalizer._resolve_referents(host, session, "Do they sleep?")
    store = PendingClarificationStore(ctx)
    assert store.save(session)
    stored_pending = json.loads(
        collection.get(include=["metadatas"])["metadatas"][0]["pending_clarification"]
    )
    assert store.consume(session, "cats") is not None

    calls = [call for call in ctx.pretty.write.call_args_list if call.args[0] == "D"]
    stored_output = [
        call for call in calls if "Stored ChatHistoryMetadata" in call.args[2]
    ]
    pending_output = [call for call in calls if "PendingClarification " in call.args[2]]
    reused_output = [
        call
        for call in host.pretty.write.call_args_list
        if "Reused ChatHistoryMetadata" in call.args[2]
    ]
    assert len(stored_output) == len(reused_output) == int(show_metadata)
    assert len(pending_output) == 2 * int(show_pending)
    for call in stored_output + reused_output:
        assert json.loads(call.args[2].split("\n", 1)[1]) == annotation
        assert '\n  "mentions": [' in call.args[2]
        assert call.kwargs["color"] == BROWN
    for call in pending_output:
        assert json.loads(call.args[2].split("\n", 1)[1]) == stored_pending
        assert call.kwargs["color"] == BROWN
    if show_pending:
        assert stored_pending["query"] == "Do they sleep?"
        assert stored_pending["reference"] == "they"
        assert {"cats", "dogs"} <= {
            item.casefold() for item in stored_pending["candidates"]
        }


def test_metadata_debug_does_not_invent_annotations_for_raw_history(
    context, session, nlp
):
    ctx, _ = context
    session.debug_level = 3010
    session.debug_mode = "is"
    ctx.add_chat_turn(session, "Tell me about cats.", "Cats sleep.")
    host = _host(ctx, nlp)
    QueryNormalizer._resolve_referents(host, session, "Do they sleep?")
    assert not any(
        "ChatHistoryMetadata" in call.args[2]
        for call in ctx.pretty.write.call_args_list
    )
    assert not any(
        "ChatHistoryMetadata" in call.args[2]
        for call in host.pretty.write.call_args_list
    )


@pytest.mark.parametrize(
    "level,mode,visible",
    [
        (2900, "is", False),
        (3010, "is", True),
        (3010, "le", True),
        (3000, "le", False),
        (3010, "ge", True),
    ],
)
def test_scoped_history_json_is_visible_without_annotations(
    context,
    session,
    nlp,
    level,
    mode,
    visible,
):
    ctx, _ = context
    session.debug_level = level
    session.debug_mode = mode
    ctx.add_chat_turn(session, "Tell me about cats.", "Cats sleep.")
    host = _host(ctx, nlp)
    QueryNormalizer._resolve_referents(host, session, "Do they sleep?")

    messages = [
        call.args[2]
        for call in host.pretty.write.call_args_list
        if "Scoped chat history turn" in call.args[2]
    ]
    assert len(messages) == int(visible)
    if visible:
        history = json.loads(messages[0].split("\n", 1)[1])
        assert history["metadata"]["query_user_original"] == "Tell me about cats."
        assert "conversation_metadata" not in history["metadata"]
        assert "ASSISTANT: Cats sleep." in history["page_content"]


@pytest.mark.parametrize(
    "encoded,expected",
    [
        ('{"version": 2}', {"version": 2}),
        ("invalid json", "invalid json"),
    ],
)
def test_scoped_history_json_shows_invalid_annotations_before_rejection(
    context,
    session,
    nlp,
    encoded,
    expected,
):
    ctx, collection = context
    session.debug_level = 3010
    session.debug_mode = "is"
    ctx.add_chat_turn(session, "Tell me about cats.", "Cats sleep.")
    stored = collection.get(include=["metadatas"])
    collection.update(ids=stored["ids"], metadatas=[{"conversation_metadata": encoded}])
    host = _host(ctx, nlp)

    QueryNormalizer._resolve_referents(host, session, "Do they sleep?")

    messages = [call.args[2] for call in host.pretty.write.call_args_list]
    history = json.loads(
        next(
            message.split("\n", 1)[1]
            for message in messages
            if "Scoped chat history turn" in message
        )
    )
    assert history["metadata"]["conversation_metadata"] == expected
    assert ("conversation_metadata_json_error" in history["metadata"]) == (
        encoded == "invalid json"
    )
    assert any("Invalid history annotations" in message for message in messages)
    assert session.referent_resolution["metadata_turns"] == []


@pytest.mark.parametrize(
    "use_history,expected",
    [
        (True, "Chat history is empty"),
        (False, "Chat history not fetched"),
    ],
)
def test_history_debug_explains_empty_or_disabled_history(
    context,
    session,
    nlp,
    use_history,
    expected,
):
    ctx, _ = context
    session.debug_level = 3010
    session.debug_mode = "is"
    session.use_chat_context = use_history
    host = _host(ctx, nlp)

    QueryNormalizer._resolve_referents(host, session, "What do cats eat?")

    assert any(expected in call.args[2] for call in host.pretty.write.call_args_list)


def test_incompatible_history_is_shown_then_excluded(context, session, nlp):
    ctx, collection = context
    session.debug_level = 3010
    session.debug_mode = "le"
    ctx.add_chat_turn(session, "Tell me about cats.", "Cats sleep.")
    stored = collection.get(include=["metadatas"])
    collection.update(ids=stored["ids"], metadatas=[{"subject_web_search": True}])
    host = _host(ctx, nlp)

    QueryNormalizer._resolve_referents(host, session, "Do they sleep?")

    messages = [call.args[2] for call in host.pretty.write.call_args_list]
    history = json.loads(
        next(
            message.split("\n", 1)[1]
            for message in messages
            if "Scoped chat history turn" in message
        )
    )
    assert history["metadata"]["subject_web_search"] is True
    assert any("Skipped history turn 1" in message for message in messages)
    assert session.referent_resolution["skipped_history_turns"] == [1]
    assert session.referent_resolution["sources"] == []


def test_pending_debug_does_not_expose_mismatched_scope(context, session, nlp):
    ctx, _ = context
    ctx.add_annotated_turn(
        session, "Tell me about cats and dogs.", "Cats and dogs sleep.", nlp
    )
    QueryNormalizer._resolve_referents(_host(ctx, nlp), session, "Do they sleep?")
    store = PendingClarificationStore(ctx)
    assert store.save(session)
    session.debug_level = 3000
    session.debug_mode = "is"
    session.file_name = "another.pdf"
    ctx.pretty.reset_mock()
    assert store.consume(session, "cats") is None
    assert not any(
        "PendingClarification" in call.args[2]
        for call in ctx.pretty.write.call_args_list
    )


@pytest.mark.parametrize("change", ["file", "language", "web", "unrelated"])
def test_pending_choice_is_not_reused_outside_its_scope(context, session, nlp, change):
    ctx, _ = context
    ctx.add_annotated_turn(
        session, "Tell me about cats and dogs.", "Cats and dogs sleep.", nlp
    )
    QueryNormalizer._resolve_referents(_host(ctx, nlp), session, "Do they sleep?")
    store = PendingClarificationStore(ctx)
    assert store.save(session)
    session.debug_level = 2900
    session.debug_mode = "is"
    ctx.pretty.reset_mock()
    if change == "file":
        session.file_name = "another.pdf"
    elif change == "language":
        session.current_query_lang = "german"
    elif change == "web":
        session.web_search = True
    assert (
        store.consume(session, "What about birds?" if change == "unrelated" else "cats")
        is None
    )
    expected = "reply did not select" if change == "unrelated" else "scope changed"
    assert expected in ctx.pretty.write.call_args.args[2]
    assert ctx.pretty.write.call_args.kwargs["color"] == BROWN
    session.file_name = None
    session.current_query_lang = "english"
    session.web_search = False
    assert store.consume(session, "cats") is None


@pytest.mark.parametrize("threshold", [0.0, 1.0])
def test_ambiguous_llm_fallback_is_recorded_but_not_accepted(
    context, session, nlp, threshold
):
    from test_prompt_rewrite import _json_resp, _make_rewriter

    ctx, _ = context
    ctx.add_annotated_turn(
        session, "Tell me about cats and dogs.", "Cats and dogs sleep.", nlp
    )
    host = _host(ctx, nlp)
    session.active_query_rewrite_mode = "salient_fallback"
    session.referent_confidence_threshold = threshold
    host.promptRewrite = _make_rewriter(
        llm_response=_json_resp(
            contextual="Do cats sleep?", standalone="Do cats sleep?"
        )
    )
    host.promptRewrite._nlp = nlp
    result = QueryNormalizer._resolve_referents(host, session, "Do they sleep?")
    assert result == "Do they sleep?"
    assert session.referent_resolution["fallback"]["status"] == "rejected"
    assert session.referent_resolution["fallback"]["candidate"] == "Do cats sleep?"
    assert "multiple plausible" in session.referent_resolution["fallback"]["reason"]
    assert session.rewrite_was_underspecified
    assert {"cats", "dogs"} <= {
        item.casefold() for item in PendingClarificationStore(ctx).save(session)
    }


def test_elliptical_followup_passes_previous_question_to_fallback(
    context, session, nlp
):
    from test_prompt_rewrite import _json_resp, _make_rewriter

    ctx, _ = context
    session.resolved_subject_query = "What do hedgehogs eat?"
    ctx.add_annotated_turn(session, "What do hedgehogs eat?", "They eat insects.", nlp)
    host = _host(ctx, nlp)
    host.promptRewrite = _make_rewriter(
        llm_response=_json_resp(
            contextual="What do cats eat?", standalone="What do cats eat?"
        )
    )
    host.promptRewrite._nlp = nlp
    session.active_query_rewrite_mode = "salient_fallback"
    session.debug_level = 2900
    session.debug_mode = "is"
    assert (
        QueryNormalizer._resolve_referents(host, session, "What about cats?")
        == "What do cats eat?"
    )
    assert (
        session.referent_resolution["fallback_context"]["previous_user_query"]
        == "What do hedgehogs eat?"
    )
    assert session.referent_resolution["fallback"]["status"] == "accepted"
    assert any(
        "fallback used conversation metadata" in call.args[2]
        and call.kwargs.get("color") == BROWN
        for call in host.pretty.write.call_args_list
    )


def test_fallback_does_not_repeat_a_previous_answer_action(context, session, nlp):
    from test_prompt_rewrite import _json_resp, _make_rewriter

    ctx, _ = context
    session.resolved_subject_query = "What do hedgehogs eat?"
    session.keyword_action_split = SimpleNamespace(action_part="Make a table")
    ctx.add_annotated_turn(
        session, "What do hedgehogs eat? Make a table.", "They eat insects.", nlp
    )
    session.keyword_action_split = None
    host = _host(ctx, nlp)
    candidate = "What do cats eat? Make a table."
    host.promptRewrite = _make_rewriter(
        llm_response=_json_resp(contextual=candidate, standalone=candidate)
    )
    host.promptRewrite._nlp = nlp
    session.active_query_rewrite_mode = "salient_fallback"
    assert (
        QueryNormalizer._resolve_referents(host, session, "What about cats?")
        == "What about cats?"
    )
    assert session.referent_resolution["fallback"]["status"] == "rejected"
    assert "earlier answer action" in session.referent_resolution["fallback"]["reason"]


def test_history_window_selects_newest_turns(context, session):
    ctx, _ = context
    for animal in ("cats", "dogs", "birds"):
        ctx.add_chat_turn(session, f"Tell me about {animal}.", f"{animal} sleep.")
    session.turns = 2
    assert [doc.metadata["turn_index"] for doc in ctx.fetch_context_docs(session)] == [
        2,
        3,
    ]


def test_metadata_does_not_read_incompatible_web_history(context, session, nlp):
    ctx, _ = context
    session.web_search = True
    ctx.add_annotated_turn(session, "Tell me about cats.", "Cats sleep.", nlp)
    session.web_search = False
    ctx.add_annotated_turn(session, "Tell me about dogs.", "Dogs sleep.", nlp)
    QueryNormalizer._resolve_referents(_host(ctx, nlp), session, "Do they sleep?")
    trace = session.referent_resolution
    assert trace["skipped_history_turns"] == [1]
    assert {source["turn"] for source in trace["sources"]} == {2}


def test_assistant_introduced_competitor_is_not_silently_discarded(
    context, session, nlp
):
    ctx, _ = context
    ctx.add_annotated_turn(session, "Tell me about cats.", "Cats and dogs sleep.", nlp)
    QueryNormalizer._resolve_referents(_host(ctx, nlp), session, "Do they sleep?")
    choices = PendingClarificationStore(ctx).save(session)
    assert {"cats", "dogs"} <= {item.casefold() for item in choices}
    assert session.referent_resolution["status"] == "unresolved"


def test_pruned_summary_is_reported_not_used_as_entity_state(context, session, nlp):
    ctx, _ = context
    for animal in ("cats", "dogs", "birds"):
        ctx.add_annotated_turn(
            session, f"Tell me about {animal}.", f"{animal} sleep.", nlp
        )
    session.turns = 2
    session.prune_batch = 2
    ChatContext._prune_chat_context(ctx, session)
    QueryNormalizer._resolve_referents(_host(ctx, nlp), session, "Do they sleep?")
    assert session.referent_resolution["skipped_history_turns"] == [2]
    assert {source["turn"] for source in session.referent_resolution["sources"]} == {3}


@pytest.mark.parametrize("disabled", ["history", "rewrite", "pronouns"])
def test_disabling_context_controls_discards_pending_choice(
    context, session, nlp, disabled
):
    ctx, _ = context
    ctx.add_annotated_turn(
        session, "Tell me about cats and dogs.", "Cats and dogs sleep.", nlp
    )
    QueryNormalizer._resolve_referents(_host(ctx, nlp), session, "Do they sleep?")
    store = PendingClarificationStore(ctx)
    assert store.save(session)
    session.debug_level = 2900
    session.debug_mode = "is"
    ctx.pretty.reset_mock()
    session.query = "cats"
    session.rewrite_was_underspecified = False
    session.enable_keyword_action_splitter = False
    if disabled == "history":
        session.use_chat_context = False
    elif disabled == "rewrite":
        session.enable_query_rewrite = False
    else:
        session.enable_pronoun_substitution = False
    host = _host(ctx, nlp)
    host.cfg.get_dict.return_value = {"mode": "salient"}
    host.helperInstance = Mock()
    host._prepare_session = Mock(return_value="cats")
    host._detect_raw_query_language = Mock()
    host._resolve_referents = Mock(return_value="cats")
    host._normalize_query = Mock(return_value=("cats", []))
    Orchestrator(host)._resolve_plan(session)
    assert "history or rewriting disabled" in ctx.pretty.write.call_args.args[2]
    assert ctx.pretty.write.call_args.kwargs["color"] == BROWN
    session.use_chat_context = True
    assert store.consume(session, "cats") is None


def test_chatter_persists_the_question_when_showing_clarification(
    context, session, nlp
):
    ctx, _ = context
    ctx.add_annotated_turn(
        session, "Tell me about cats and dogs.", "Cats and dogs sleep.", nlp
    )
    QueryNormalizer._resolve_referents(_host(ctx, nlp), session, "Do they sleep?")
    session.query = "Do they sleep?"
    session.clarification_response = "Please clarify your query."
    session.retriever_k = 1
    session.max_output_tokens = 20
    session.temperature = 0.1
    session.top_k = 1
    session.top_p = 0.9
    chatter = object.__new__(Chatter)
    chatter.rag = Mock()
    chatter.rag.parse_chat_command.return_value = ("", "")
    chatter.rag.retrieve.return_value = ("", 0)
    chatter.cfg = Mock()
    chatter.cfg.get_bool.return_value = True
    chatter.cfg.get.return_value = 80
    chatter.chatContext = ctx
    chatter.pretty = Mock()
    chatter.confidence_logger = Mock()
    chatter.is_streaming = False
    chatter.llm_model = "test"
    chatter.prompt = "{context} {input} {response_language}"
    chatter._build_query_notice = Mock(return_value="")
    chatter.print_llm_answer = Mock()
    success, answer = chatter.run(session)
    assert success
    assert answer is not None
    assert "Please choose one:" in answer
    session.reset_turn_state()
    session.query = "cats"
    session.user_language = session.current_query_lang = "english"
    session.enable_keyword_action_splitter = False

    host: Any = object.__new__(RAGChatImpl)
    host.cfg = Mock()
    host.cfg.get_dict.return_value = {"mode": "salient"}
    host.chatContext = ctx
    host.pretty = Mock()
    host.confidence_logger = Mock()
    host.promptRewrite = SimpleNamespace(
        _nlp_for_session=Mock(return_value=nlp), enabled=True
    )
    host.helperInstance = Mock()
    host._prepare_session = Mock(return_value="cats")
    host._detect_raw_query_language = Mock()
    host._normalize_query = Mock(return_value=("Do cats sleep?", []))
    plan = Orchestrator(host)._resolve_plan(session)
    assert plan.final_query == "Do cats sleep?"
    assert (
        session.referent_resolution["clarification_reply"]["selected_referent"]
        == "cats"
    )
    assert session.referent_resolution["original_query"] == "Do cats sleep?"
    ctx.add_annotated_turn(session, "cats", "Cats sleep.", nlp)
    annotation = ChatHistoryMetadata.deserialize(
        ctx.fetch_context_docs(session)[-1].metadata["conversation_metadata"], 2
    )
    assert annotation.resumed_query == "Do cats sleep?"
    assert {"reference": "they", "referent": "cats"} in annotation.resolutions


def test_chatter_writes_metadata_with_completed_answer(context, session, nlp):
    ctx, collection = context
    chatter = MagicMock()
    chatter.rag.parse_chat_command.return_value = ("", "")
    chatter.rag.retrieve.return_value = ("Cats sleep.", 1)
    chatter.rag.promptRewrite._nlp_for_session.return_value = nlp
    chatter.cfg.get_bool.return_value = True
    chatter.chatContext = ctx
    chatter.prompt = "{context} {input} {response_language}"
    chatter._build_query_notice.return_value = ""
    chatter._resolve_token_params.return_value = (8192, 20)
    chatter.llmCaller.call_llm.return_value = {"content": "Cats sleep."}
    chatter.modelOutputAdapter.interpret.return_value = SimpleNamespace(
        content="Cats sleep."
    )
    chatter._check_answer_compliance.return_value = False
    chatter.masker.mask.return_value = "Cats sleep."
    chatter._build_answer_confidence_notice.return_value = ""
    chatter.helpers.build_selected_sources_md.return_value = ""
    session.query = "Do cats sleep?"
    session.retriever_k = 1
    session.max_output_tokens = 20
    session.temperature = 0.1
    session.top_k = 1
    session.top_p = 0.9
    session.mark_text = False
    session.answer_confidence_result = MagicMock()
    success, _ = Chatter.run(chatter, session, is_streaming=False)
    assert success
    stored = collection.get(include=["metadatas"])
    annotation = ChatHistoryMetadata.deserialize(
        stored["metadatas"][0]["conversation_metadata"], 1
    )
    assert {item.role for item in annotation.mentions} == {"user", "assistant"}


def test_orchestrator_uses_selected_choice_as_original_question(context, session, nlp):
    ctx, _ = context
    ctx.add_annotated_turn(
        session, "Tell me about cats and dogs.", "Cats and dogs sleep.", nlp
    )
    host = _host(ctx, nlp)
    QueryNormalizer._resolve_referents(host, session, "Do they sleep?")
    assert PendingClarificationStore(ctx).save(session)
    session.query = "cats"
    session.enable_keyword_action_splitter = False
    session.rewrite_was_underspecified = False
    host.cfg.get_dict.return_value = {"mode": "salient"}
    host._prepare_session = Mock(return_value="cats")
    host._detect_raw_query_language = Mock()
    host._resolve_referents = Mock(return_value="Do cats sleep?")
    host._normalize_query = Mock(return_value=("Do cats sleep?", []))
    host.helperInstance = Mock()
    plan = Orchestrator(host)._resolve_plan(session)
    host._resolve_referents.assert_called_once_with(session, "Do cats sleep?")
    assert plan.final_query == "Do cats sleep?"
    assert (
        session.referent_resolution["clarification_reply"]["selected_referent"]
        == "cats"
    )


def test_service_continuation_keeps_system_prefix(context, session, nlp):
    ctx, _ = context
    ctx.add_annotated_turn(
        session, "Tell me about cats and dogs.", "Cats and dogs sleep.", nlp
    )
    host = _host(ctx, nlp)
    QueryNormalizer._resolve_referents(host, session, "Do they sleep?")
    assert PendingClarificationStore(ctx).save(session)
    session.is_service = True
    session.user_query_input = "cats"
    session.query = "System instruction\n\ncats"
    session.enable_keyword_action_splitter = False
    session.rewrite_was_underspecified = False
    host.cfg.get_dict.return_value = {"mode": "salient"}
    host._prepare_session = Mock(return_value=session.query)
    host._detect_raw_query_language = Mock()
    host.parse_chat_command = Mock(return_value=("", ""))
    host._resolve_referents = Mock(return_value="Do cats sleep?")
    host._normalize_query = Mock(
        return_value=("System instruction\n\nDo cats sleep?", [])
    )
    host.helperInstance = Mock()
    plan = Orchestrator(host)._resolve_plan(session)
    host._resolve_referents.assert_called_once_with(session, "Do cats sleep?")
    assert session.query == "System instruction\n\nDo cats sleep?"
    assert plan.final_query == session.query


def test_invalid_metadata_version_is_reported():
    with pytest.raises(ValueError, match="unsupported"):
        ChatHistoryMetadata.deserialize('{"version":99}', 1)
