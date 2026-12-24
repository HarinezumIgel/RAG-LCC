# pyright: reportUnknownParameterType=false, reportMissingParameterType=false
# pyright: reportUnknownVariableType=false, reportUnknownMemberType=false
# pyright: reportArgumentType=false, reportPrivateUsage=false
# pyright: reportUnknownArgumentType=false, reportMissingTypeArgument=false
# pyright: reportAttributeAccessIssue=false, reportUnusedImport=false
"""
Tests for language-scoped chat context (ChatContext.add_chat_turn / _fetch_context_docs).

Verifies that:
  - add_chat_turn stores 'query_lang' in turn metadata
  - _fetch_context_docs filters by 'query_lang' in the WHERE clause
  - German turns are invisible to English sessions and vice versa
  - Sessions with current_query_lang=None default to 'english'
  - Switching back to a language restores its original context
"""

import os
import re
import sys
import textwrap
import uuid as _uuid
from datetime import datetime, timezone
from typing import Any, List
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
import chromadb

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from langchain_core.documents import Document as LangchainDocument
from Helpers.DebugHelper import DebugHelper as _DebugHelper
from Helpers.ChromaDBHelper import ChromaDBHelper
from Chat.ChatContext import ChatContext, fetch_rewrite_history
from Grounding.Grounder import Grounder

# ---------------------------------------------------------------------------
# In-memory ChromaDB collection stub
# ---------------------------------------------------------------------------


def _where_matches(meta: dict, where: dict) -> bool:
    """Recursive evaluation of ChromaDB-style $and / field-equality filters."""
    if "$and" in where:
        return all(_where_matches(meta, cond) for cond in where["$and"])
    for key, value in where.items():
        if meta.get(key) != value:
            return False
    return True


class FakeCollection:
    def __init__(self):
        self.stored: list[dict] = []
        self.last_where: Any = None  # captured from the most recent get()

    def add(self, ids, embeddings, metadatas, documents):
        for doc_id, doc, meta in zip(ids, documents, metadatas):
            self.stored.append({"id": doc_id, "document": doc, "metadata": dict(meta)})

    def get(self, where, include, limit=None):
        self.last_where = where
        matched = [
            item for item in self.stored if _where_matches(item["metadata"], where)
        ]
        if limit:
            matched = matched[:limit]
        return {
            "documents": [r["document"] for r in matched],
            "metadatas": [r["metadata"] for r in matched],
            "ids": [r.get("id", str(i)) for i, r in enumerate(matched)],
        }

    def delete(self, ids):
        self.stored = [item for item in self.stored if item.get("id") not in ids]


# ---------------------------------------------------------------------------
# Stubs
# ---------------------------------------------------------------------------


class StubPrettyWriter:
    def __init__(self):
        self.calls: list = []

    def write(self, *a, **k):
        self.calls.append((a, k))


class StubSession:
    def __init__(
        self,
        chat_name: str = "MyChat",
        collection_name: str = "TestCol",
        current_query_lang: str | None = None,
        file_name: str | None = None,
        file_path: str | None = None,
        turns: int = 20,
        prune_batch: int = 2,
        debug_level: int = 0,
    ):
        self.chat_name = chat_name
        self.collection_name = collection_name
        self.current_query_lang = current_query_lang
        self.file_name = file_name
        self.file_path = file_path
        self.turns = turns
        self.prune_batch = prune_batch
        self.debug_level = debug_level
        self.history_rewrite_input_query: str | None = None
        self.final_retrieval_query: str | None = None
        self.effective_query: str | None = None
        self.effective_query_reason: str | None = None


# ---------------------------------------------------------------------------
# Load add_chat_turn and _fetch_context_docs from source without heavy imports
# ---------------------------------------------------------------------------

_SRC = os.path.join(os.path.dirname(__file__), "..", "src", "Chat", "ChatContext.py")


def _extract_method(source: str, method_name: str) -> str:
    match = re.search(
        rf"(    def {re.escape(method_name)}\(.*?)(?=\n    def |\nclass |\Z)",
        source,
        re.DOTALL,
    )
    assert match, f"Could not find {method_name}() in ChatContext.py"
    return textwrap.dedent(match.group(1))


with open(_SRC, encoding="utf-8") as _f:
    _CHAT_SOURCE = _f.read()

_add_chat_turn_src = _extract_method(_CHAT_SOURCE, "add_chat_turn")
_fetch_context_docs_src = _extract_method(_CHAT_SOURCE, "_fetch_context_docs")


def _compile_methods():
    ns: dict[str, Any] = {
        "datetime": datetime,
        "timezone": timezone,
        "uuid": _uuid,
        "Any": Any,
        "List": List,
        "LangchainDocument": LangchainDocument,
        "Session": StubSession,  # satisfies type annotation at def time
        "getattr": getattr,
        "DebugHelper": _DebugHelper,
    }
    exec(compile(_add_chat_turn_src, _SRC, "exec"), ns)
    exec(compile(_fetch_context_docs_src, _SRC, "exec"), ns)
    return ns["add_chat_turn"], ns["_fetch_context_docs"]


_add_chat_turn, _fetch_context_docs = _compile_methods()


# ---------------------------------------------------------------------------
# ContextShell — lightweight ChatContext stand-in
# ---------------------------------------------------------------------------


class ContextShell:
    """Binds the real add_chat_turn / _fetch_context_docs to a stub body."""

    add_chat_turn = _add_chat_turn
    _fetch_context_docs = _fetch_context_docs
    _clean_assistant_response = staticmethod(ChatContext._clean_assistant_response)
    split_history_turn = staticmethod(ChatContext.split_history_turn)

    def __init__(self, conversation_id: str = "conv-1"):
        self.conversation_id: str = conversation_id
        self.collection_name: str = "TestCol_ChatContext"
        self.turn_index: int = 0
        self.pretty = StubPrettyWriter()
        self._fake: FakeCollection = FakeCollection()
        self._upserted: list[dict] = []  # captured upsert calls

    def _init_chat_collection(self, session):
        return self._fake

    def _prune_chat_context(self, session, summary_model=None):
        pass  # not under test

    def _start_conversation(self):
        pass  # conversation_id already set by __init__

    def _upsert_to_collection(self, session, docs, ids, metadatas):
        self._upserted.append({"docs": list(docs), "metadatas": list(metadatas)})
        self._fake.add(
            ids=ids,
            embeddings=[[0.0] * 3] * len(docs),
            metadatas=metadatas,
            documents=docs,
        )


@pytest.mark.parametrize(
    "answer,expected",
    [
        (
            "### Answer\nCats and hedgehogs are listed.\n\n### Sources\n"
            "- FileName: Cats.md\n  - FilePath: TestDocs/Cats.md\n"
            "- FileName: Hedgehogs.pdf",
            "### Answer\nCats and hedgehogs are listed.",
        ),
        (
            "Cats and hedgehogs.\n\n## sources:\n- Cats.md\n\n## Notes\nDiet is not stated.",
            "Cats and hedgehogs.\n\n## Notes\nDiet is not stated.",
        ),
        (
            "Example:\n```markdown\n### Sources\n- example.md\n```\n",
            "Example:\n```markdown\n### Sources\n- example.md\n```\n",
        ),
        (
            "No source section; sources are discussed in prose.\n",
            "No source section; sources are discussed in prose.\n",
        ),
        ("### Sources\n- Cats.md", ""),
        (
            "Answer.\n\n### Grounded docs, sources and metadata\n"
            "| File/Path | Metadata |\n| --- | --- |\n| Source: doc.pdf | Author: A |\n"
            "\n### Answer confidence\nHIGH",
            "Answer.\n\n### Answer confidence\nHIGH",
        ),
        (
            "Answer.\n\n### Sources and metadata\n"
            "| File/Path | Metadata |\n| --- | --- |\n| Source: old.pdf | Author: A |",
            "Answer.",
        ),
    ],
)
def test_stored_history_omits_only_assistant_source_sections(answer, expected):
    ctx = ContextShell()
    session = StubSession()
    question = "Explain this heading:\n### Sources\nKeep the original question."

    ctx.add_chat_turn(session, question, answer)

    assert ctx._upserted[0]["docs"] == [
        f"[No file filter]\nUSER: {question}\nASSISTANT: {expected}",
    ]
    assert ctx._upserted[0]["metadatas"][0]["query_user_original"] == question


@pytest.mark.parametrize("partial", [True, False])
def test_stored_history_omits_verification_notice_and_sources(partial):
    ctx = ContextShell()
    answer = "| Entity | Diet |\n|---|---|\n| Hedgehog | Worms |"
    ctx.add_chat_turn(
        StubSession(),
        "What do they eat?",
        Grounder.unverified_answer_notice(partial=partial)
        + answer
        + "\n\n### Sources\n- Hedgehog.pdf",
    )
    assert ctx._upserted[0]["docs"] == [
        f"[No file filter]\nUSER: What do they eat?\nASSISTANT: {answer}"
    ]


def test_history_preserves_user_answer_that_mentions_a_warning():
    answer = "⚠️ **Answer not completely verified.**\n\nThis is my own explanation."
    assert ChatContext._clean_assistant_response(answer) == answer


@pytest.mark.parametrize(
    "maximum,expected", [(None, [1, 2, 3]), (0, [1, 2, 3]), (1, [3]), (5, [1, 2, 3])]
)
def test_rewrite_history_applies_turn_limit(maximum, expected):
    docs = [LangchainDocument(page_content=str(turn)) for turn in (1, 2, 3)]
    context = SimpleNamespace(fetch_context_docs=Mock(return_value=docs))
    session = SimpleNamespace(max_history_turns=maximum)

    assert [
        int(doc.page_content) for doc in fetch_rewrite_history(context, session)
    ] == expected
    context.fetch_context_docs.assert_called_once_with(session)


@pytest.mark.parametrize("original", [None, "different question"])
def test_split_history_turn_rejects_missing_or_mismatched_original(original):
    text = "[No file filter]\nUSER: question\nASSISTANT: answer"
    assert ChatContext.split_history_turn(text, original) is None


@pytest.mark.parametrize("partial", [True, False])
def test_existing_history_removes_notice_and_sources_without_mutating_storage(partial):
    ctx = object.__new__(ChatContext)
    ctx.conversation_id = "conv-1"
    ctx.collection_name = "TestCol_ChatContext"
    coll = FakeCollection()
    ctx._init_chat_collection = Mock(return_value=coll)
    prefix = "[No file filter]\nUSER: What eats worms?\nASSISTANT: "
    answer = "| Entity | Diet |\n|---|---|\n| Hedgehog | Worms |"
    stored = (
        prefix
        + Grounder.unverified_answer_notice(partial=partial)
        + answer
        + "\n\n### Sources\n- Hedgehog.pdf"
    )
    coll.stored = [
        {
            "document": stored,
            "metadata": {
                "conversation_id": "conv-1",
                "chat_name": "A",
                "file_tag": "",
                "query_lang": "english",
                "subject_web_search": False,
                "subject_fetch_page_content": False,
                "turn_index": 1,
                "query_user_original": "What eats worms?",
            },
        }
    ]
    session = SimpleNamespace(
        use_chat_context=True,
        chat_name="A",
        file_name=None,
        file_path=None,
        current_query_lang="english",
        web_search=False,
        fetch_page_content=False,
        turns=20,
    )
    assert ctx.fetch_previous_answer(session) == answer
    assert [doc.page_content for doc in ctx.fetch_context_docs(session)] == [
        prefix + answer
    ]
    assert coll.stored[0]["document"] == stored


def test_existing_history_sources_are_excluded_from_both_answer_and_context_reads():
    ctx = object.__new__(ChatContext)
    ctx.conversation_id = "conv-1"
    ctx.collection_name = "TestCol_ChatContext"
    coll = FakeCollection()
    ctx._init_chat_collection = Mock(return_value=coll)
    question = "Explain this heading:\n### Sources\nKeep the original question."
    prefix = f"[No file filter]\nUSER: {question}\nASSISTANT: "
    answer = "### Answer\nCats and hedgehogs are listed."
    coll.stored = [
        {
            "document": prefix + answer + "\n\n### Sources\n- FileName: Lions.pptx",
            "metadata": {
                "conversation_id": "conv-1",
                "chat_name": "A",
                "file_tag": "",
                "query_lang": "english",
                "subject_web_search": False,
                "subject_fetch_page_content": False,
                "turn_index": 1,
                "query_user_original": question,
            },
        }
    ]
    session = SimpleNamespace(
        use_chat_context=True,
        chat_name="A",
        file_name=None,
        file_path=None,
        current_query_lang="english",
        web_search=False,
        fetch_page_content=False,
        turns=20,
    )

    assert ctx.fetch_previous_answer(session) == answer
    assert [doc.page_content for doc in ctx.fetch_context_docs(session)] == [
        prefix + answer
    ]
    assert "Lions.pptx" in coll.stored[0]["document"]


def test_previous_answer_uses_latest_matching_turn_without_older_fallback():
    ctx = object.__new__(ChatContext)
    ctx.conversation_id = "conv-1"
    coll = FakeCollection()
    ctx._init_chat_collection = Mock(return_value=coll)
    session = SimpleNamespace(
        use_chat_context=True,
        chat_name="A",
        file_name=None,
        file_path=None,
        current_query_lang="english",
        web_search=False,
        fetch_page_content=False,
    )
    base = {
        "conversation_id": "conv-1",
        "chat_name": "A",
        "file_tag": "",
        "query_lang": "english",
        "subject_web_search": False,
        "subject_fetch_page_content": False,
    }
    coll.stored = [
        {
            "document": "[No file filter]\nUSER: old question\nASSISTANT: old answer",
            "metadata": {
                **base,
                "turn_index": 1,
                "query_user_original": "old question",
            },
        },
        {
            "document": "[No file filter]\nUSER: what animals?\nASSISTANT: hedgehogs, fish, camels, apes",
            "metadata": {
                **base,
                "turn_index": 2,
                "query_user_original": "what animals?",
            },
        },
    ]
    assert ctx.fetch_previous_answer(session) == "hedgehogs, fish, camels, apes"
    coll.stored.append(
        {
            "document": "different language",
            "metadata": {
                **base,
                "turn_index": 3,
                "query_lang": "german",
                "query_user_original": "andere Frage",
            },
        }
    )
    assert ctx.fetch_previous_answer(session) is None
    coll.stored.pop()
    session.web_search = True
    assert ctx.fetch_previous_answer(session) is None
    session.web_search = False
    coll.stored[-1]["document"] = "malformed"
    assert ctx.fetch_previous_answer(session) is None


def test_only_answer_lookup_requires_aligned_documents():
    ctx = object.__new__(ChatContext)
    ctx.conversation_id = "conv-1"
    meta = {
        "turn_index": 1,
        "file_tag": "",
        "query_lang": "english",
        "subject_web_search": False,
        "subject_fetch_page_content": False,
        "resolved_subject_query": "hedgehogs",
    }
    coll = Mock()
    coll.get.return_value = {"metadatas": [meta], "documents": []}
    ctx._init_chat_collection = Mock(return_value=coll)
    session = SimpleNamespace(
        use_chat_context=True,
        chat_name="A",
        file_name=None,
        file_path=None,
        current_query_lang="english",
        web_search=False,
        fetch_page_content=False,
    )

    assert ctx.fetch_previous_subject(session) == "hedgehogs"
    assert coll.get.call_args.kwargs["include"] == ["metadatas"]
    with pytest.raises(ValueError, match="misaligned"):
        ctx.fetch_previous_answer(session)


def test_previous_subject_uses_latest_metadata_not_previous_action():
    ctx = object.__new__(ChatContext)
    ctx.conversation_id = "conv-1"
    coll = FakeCollection()
    ctx._init_chat_collection = Mock(return_value=coll)
    session = SimpleNamespace(
        use_chat_context=True,
        chat_name="A",
        file_name=None,
        file_path=None,
        current_query_lang="english",
        web_search=False,
        fetch_page_content=False,
    )
    base = {
        "conversation_id": "conv-1",
        "chat_name": "A",
        "file_tag": "",
        "query_lang": "english",
        "subject_web_search": False,
        "subject_fetch_page_content": False,
    }
    coll.stored = [
        {
            "document": "USER: create a mermaid diagram",
            "metadata": {
                **base,
                "turn_index": 1,
                "resolved_subject_query": "old subject",
            },
        },
        {
            "document": "USER: list the compliance filters",
            "metadata": {
                **base,
                "turn_index": 2,
                "resolved_subject_query": "compliance filters",
            },
        },
        {
            "document": "another chat",
            "metadata": {
                **base,
                "chat_name": "B",
                "turn_index": 3,
                "resolved_subject_query": "other",
            },
        },
    ]
    assert ctx.fetch_previous_subject(session) == "compliance filters"
    coll.stored.append(
        {
            "document": "different language",
            "metadata": {
                **base,
                "query_lang": "german",
                "turn_index": 4,
                "resolved_subject_query": "neues Thema",
            },
        }
    )
    # Never fall back to an older same-language subject.
    assert ctx.fetch_previous_subject(session) is None
    coll.stored.pop()
    session.web_search = True
    assert ctx.fetch_previous_subject(session) is None


# ---------------------------------------------------------------------------
# Tests — add_chat_turn stores query_lang
# ---------------------------------------------------------------------------


class TestAddChatTurnQueryLang:

    def test_stores_english_when_lang_is_none(self):
        ctx = ContextShell()
        session = StubSession(current_query_lang=None)
        ctx.add_chat_turn(session, "hello", "hi")
        assert ctx._upserted[0]["metadatas"][0]["query_lang"] == "english"

    def test_stores_german_when_lang_is_german(self):
        ctx = ContextShell()
        session = StubSession(current_query_lang="german")
        ctx.add_chat_turn(session, "haben igel flügel?", "Nein.")
        assert ctx._upserted[0]["metadatas"][0]["query_lang"] == "german"

    def test_stores_english_when_lang_is_empty_string(self):
        ctx = ContextShell()
        session = StubSession(current_query_lang="")
        ctx.add_chat_turn(session, "q", "a")
        assert ctx._upserted[0]["metadatas"][0]["query_lang"] == "english"

    def test_stores_french(self):
        ctx = ContextShell()
        session = StubSession(current_query_lang="french")
        ctx.add_chat_turn(session, "Bonjour", "Salut")
        assert ctx._upserted[0]["metadatas"][0]["query_lang"] == "french"

    def test_stores_chat_name_and_file_tag(self):
        ctx = ContextShell()
        session = StubSession(
            chat_name="MyChatName",
            file_name="report.pdf",
            current_query_lang="english",
        )
        ctx.add_chat_turn(session, "q", "a")
        meta = ctx._upserted[0]["metadatas"][0]
        assert meta["chat_name"] == "MyChatName"
        assert meta["file_tag"] == "report.pdf"

    def test_combined_text_includes_user_and_assistant(self):
        ctx = ContextShell()
        session = StubSession()
        ctx.add_chat_turn(session, "do bees sting?", "Yes, bees sting.")
        doc = ctx._upserted[0]["docs"][0]
        assert "USER: do bees sting?" in doc
        assert "ASSISTANT: Yes, bees sting." in doc

    def test_turn_index_increments_per_turn(self):
        ctx = ContextShell()
        session = StubSession()
        ctx.add_chat_turn(session, "q1", "a1")
        ctx.add_chat_turn(session, "q2", "a2")
        metas = [u["metadatas"][0] for u in ctx._upserted]
        assert metas[0]["turn_index"] == 1
        assert metas[1]["turn_index"] == 2

    def test_conversation_id_present_in_metadata(self):
        ctx = ContextShell(conversation_id="my-unique-conv")
        session = StubSession()
        ctx.add_chat_turn(session, "q", "a")
        assert ctx._upserted[0]["metadatas"][0]["conversation_id"] == "my-unique-conv"

    def test_stores_query_forms_in_metadata(self):
        ctx = ContextShell()
        session = StubSession(current_query_lang="german")
        session.history_rewrite_input_query = "what do hedgehogs eat"
        session.final_retrieval_query = "what do hedgehogs eat in winter"
        session.effective_query = "what do hedgehogs eat in winter"
        session.effective_query_reason = "translated+rewritten"

        ctx.add_chat_turn(session, "was essen igel", "Sie essen ...")

        meta = ctx._upserted[0]["metadatas"][0]
        assert meta["query_user_original"] == "was essen igel"
        assert meta["query_orig_translated_en"] == "what do hedgehogs eat"
        assert meta["query_post_rewrite_en"] == "what do hedgehogs eat in winter"
        assert meta["query_effective"] == "what do hedgehogs eat in winter"
        assert meta["query_effective_reason"] == "translated+rewritten"

    def test_history_text_keeps_original_user_query(self):
        ctx = ContextShell()
        session = StubSession(current_query_lang="german")
        session.history_rewrite_input_query = "what do hedgehogs eat"
        session.final_retrieval_query = "what do hedgehogs eat in winter"

        ctx.add_chat_turn(session, "was essen igel", "Sie essen ...")

        doc = ctx._upserted[0]["docs"][0]
        assert "USER: was essen igel" in doc
        assert "USER: what do hedgehogs eat" not in doc


# ---------------------------------------------------------------------------
# Tests — _fetch_context_docs filters by query_lang
# ---------------------------------------------------------------------------


class TestFetchContextDocsQueryLang:

    def _ctx_with_turns(
        self,
        turns: list[tuple[str, str]],  # (query_lang, content)
        conv_id: str = "conv-1",
        chat_name: str = "MyChat",
    ) -> ContextShell:
        """Pre-populate a ContextShell with turns tagged by language."""
        ctx = ContextShell(conversation_id=conv_id)
        for i, (lang, content) in enumerate(turns):
            ctx._fake.stored.append(
                {
                    "document": content,
                    "metadata": {
                        "conversation_id": conv_id,
                        "chat_name": chat_name,
                        "file_tag": "",
                        "query_lang": lang,
                        "turn_index": i + 1,
                    },
                }
            )
        return ctx

    def test_where_filter_includes_query_lang_english_by_default(self):
        ctx = self._ctx_with_turns([])
        session = StubSession(current_query_lang=None)
        ctx._fetch_context_docs(session)
        conditions = ctx._fake.last_where.get("$and", [])
        lang_conds = [c for c in conditions if "query_lang" in c]
        assert len(lang_conds) == 1
        assert lang_conds[0]["query_lang"] == "english"

    def test_where_filter_reflects_current_query_lang(self):
        ctx = self._ctx_with_turns([])
        session = StubSession(current_query_lang="german")
        ctx._fetch_context_docs(session)
        conditions = ctx._fake.last_where.get("$and", [])
        lang_conds = [c for c in conditions if "query_lang" in c]
        assert lang_conds[0]["query_lang"] == "german"

    def test_english_session_sees_only_english_turns(self):
        ctx = self._ctx_with_turns(
            [
                ("english", "[No file filter]\nUSER: do bees sting?\nASSISTANT: Yes."),
                (
                    "german",
                    "[No file filter]\nUSER: haben igel flügel?\nASSISTANT: Nein.",
                ),
            ]
        )
        docs = ctx._fetch_context_docs(StubSession(current_query_lang="english"))
        assert len(docs) == 1
        assert "do bees sting?" in docs[0].page_content

    def test_german_session_sees_only_german_turns(self):
        ctx = self._ctx_with_turns(
            [
                ("english", "[No file filter]\nUSER: do bees sting?\nASSISTANT: Yes."),
                (
                    "german",
                    "[No file filter]\nUSER: haben igel flügel?\nASSISTANT: Nein.",
                ),
            ]
        )
        docs = ctx._fetch_context_docs(StubSession(current_query_lang="german"))
        assert len(docs) == 1
        assert "igel" in docs[0].page_content

    def test_none_lang_session_sees_only_english_turns(self):
        ctx = self._ctx_with_turns(
            [
                ("english", "english turn"),
                ("german", "german turn"),
            ]
        )
        docs = ctx._fetch_context_docs(StubSession(current_query_lang=None))
        assert len(docs) == 1
        assert docs[0].page_content == "english turn"

    def test_no_conversation_id_returns_empty(self):
        ctx = ContextShell(conversation_id="")
        docs = ctx._fetch_context_docs(StubSession())
        assert docs == []

    def test_turns_sorted_by_turn_index(self):
        ctx = self._ctx_with_turns([])
        for turn_index, content in [(3, "third"), (1, "first"), (2, "second")]:
            ctx._fake.stored.append(
                {
                    "document": content,
                    "metadata": {
                        "conversation_id": "conv-1",
                        "chat_name": "MyChat",
                        "file_tag": "",
                        "query_lang": "english",
                        "turn_index": turn_index,
                    },
                }
            )
        docs = ctx._fetch_context_docs(StubSession(current_query_lang="english"))
        assert [d.page_content for d in docs] == ["first", "second", "third"]

    def test_multi_turn_same_language_all_returned(self):
        turns = [("german", f"german turn {i}") for i in range(4)]
        ctx = self._ctx_with_turns(turns)
        docs = ctx._fetch_context_docs(
            StubSession(current_query_lang="german", turns=10)
        )
        assert len(docs) == 4

    def test_language_switch_and_back_recovers_original_context(self):
        """Switching EN → DE → EN re-exposes the original English turns."""
        ctx = ContextShell(conversation_id="conv-1")
        session_en = StubSession(current_query_lang="english", chat_name="MyChat")
        session_de = StubSession(current_query_lang="german", chat_name="MyChat")

        ctx.add_chat_turn(session_en, "do bees sting?", "Yes.")
        ctx.add_chat_turn(session_de, "haben igel flügel?", "Nein.")
        ctx.add_chat_turn(session_en, "do ants bite?", "Yes.")

        # English session — must see exactly 2 English turns, no German
        docs = ctx._fetch_context_docs(session_en)
        content = " ".join(d.page_content for d in docs)
        assert "bees" in content
        assert "ants" in content
        assert "igel" not in content

    def test_german_history_invisible_to_english_query_rewriter(self):
        """The bee/hedgehog cross-contamination bug: German question must not
        see English bee history when the rewriter calls fetch_context_docs."""
        ctx = ContextShell(conversation_id="conv-1")
        session_en = StubSession(current_query_lang="english", chat_name="MyChat")
        session_de = StubSession(current_query_lang="german", chat_name="MyChat")

        # English conversation about bees
        ctx.add_chat_turn(
            session_en, "do bees have stingers?", "Yes, bees have stingers."
        )

        # German question — must see an empty history (no bee contamination)
        docs = ctx._fetch_context_docs(session_de)
        assert docs == []


class TestPruneContextQueryLang:
    def test_aggregate_is_fetchable_from_chroma(self):
        ctx = ContextShell()
        ctx._fake = chromadb.EphemeralClient().create_collection(
            name=f"chat-context-test-{_uuid.uuid4()}"
        )
        ctx.embedder = SimpleNamespace(
            embed_documents=lambda docs: [[1.0, 0.0] for _ in docs]
        )
        ctx.chromaDBHelper = SimpleNamespace(
            clean_metadata=lambda meta: ChromaDBHelper.clean_metadata(None, meta)
        )
        ctx._upsert_to_collection = ChatContext._upsert_to_collection.__get__(ctx)
        session = StubSession(current_query_lang="english", turns=2, prune_batch=2)
        for question in ("one", "two", "three"):
            ctx.add_chat_turn(session, question, "answer")

        ChatContext._prune_chat_context(ctx, session)

        docs = ctx._fetch_context_docs(session)
        assert len(docs) == 2
        assert "USER: one" in docs[0].page_content
        assert "USER: two" in docs[0].page_content
        assert docs[0].metadata["query_lang"] == "english"

    def test_pruning_preserves_language_and_oldest_entries(self):
        ctx = ContextShell()
        english = StubSession(current_query_lang="english", turns=2, prune_batch=2)
        german = StubSession(current_query_lang="german", turns=2, prune_batch=2)
        ctx.add_chat_turn(english, "first", "one")
        ctx.add_chat_turn(german, "deutsch", "antwort")
        ctx.add_chat_turn(english, "second", "two")
        ctx.add_chat_turn(english, "third", "three")
        ctx._fake.stored.reverse()

        ChatContext._prune_chat_context(ctx, english)

        docs = ctx._fetch_context_docs(english)
        assert len(docs) == 2
        assert "USER: first" in docs[0].page_content
        assert "USER: second" in docs[0].page_content
        assert docs[0].metadata["query_lang"] == "english"
        assert docs[0].metadata["is_summary"] is True
        assert "USER: third" in docs[1].page_content
        assert [doc.page_content for doc in ctx._fetch_context_docs(german)] == [
            "[No file filter]\nUSER: deutsch\nASSISTANT: antwort"
        ]

    def test_threshold_is_per_language_and_defaults_to_english(self):
        ctx = ContextShell()
        english = StubSession(current_query_lang=None, turns=2, prune_batch=2)
        german = StubSession(current_query_lang="german", turns=2, prune_batch=2)
        ctx.add_chat_turn(english, "one", "answer")
        ctx.add_chat_turn(english, "two", "answer")
        ctx.add_chat_turn(german, "eins", "antwort")

        ChatContext._prune_chat_context(ctx, english)
        assert len(ctx._fake.stored) == 3

        ctx.add_chat_turn(english, "three", "answer")
        ChatContext._prune_chat_context(ctx, english)
        docs = ctx._fetch_context_docs(english)
        assert len(docs) == 2
        assert docs[0].metadata["query_lang"] == "english"
        assert "USER: eins" not in docs[0].page_content

    def test_failed_aggregation_preserves_original_entries(self):
        ctx = ContextShell()
        session = StubSession(current_query_lang="english", turns=1, prune_batch=2)
        ctx.add_chat_turn(session, "one", "answer")
        ctx.add_chat_turn(session, "two", "answer")
        before = list(ctx._fake.stored)

        def fail(_text):
            raise RuntimeError("aggregation failed")

        with pytest.raises(RuntimeError, match="aggregation failed"):
            ChatContext._prune_chat_context(ctx, session, summary_model=fail)

        assert ctx._fake.stored == before

    def test_invalid_turn_index_preserves_original_entries(self):
        ctx = ContextShell()
        session = StubSession(current_query_lang="english", turns=1, prune_batch=2)
        ctx.add_chat_turn(session, "one", "answer")
        ctx.add_chat_turn(session, "two", "answer")
        ctx._fake.stored[0]["metadata"]["turn_index"] = "invalid"
        before = list(ctx._fake.stored)

        with pytest.raises(ValueError, match="Invalid turn_index"):
            ChatContext._prune_chat_context(ctx, session)

        assert ctx._fake.stored == before
