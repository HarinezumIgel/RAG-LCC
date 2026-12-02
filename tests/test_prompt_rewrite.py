# pyright: reportUnknownParameterType=false, reportMissingParameterType=false
# pyright: reportUnknownVariableType=false, reportUnknownMemberType=false
# pyright: reportArgumentType=false, reportPrivateUsage=false
# pyright: reportUnknownArgumentType=false, reportMissingTypeArgument=false
# pyright: reportAttributeAccessIssue=false, reportUnusedImport=false
"""
Tests for Chat.Query.PromptRewrite:

  - rewrite() returns original query when disabled
  - rewrite() returns original query when no history
  - rewrite() returns rewritten query on success
  - rewrite() returns original query on empty LLM response
  - rewrite() returns original query on LLM exception
  - rewrite() logs purple output on success
  - rewrite() logs debug prompt at debug_level >= 6000
  - backend options built correctly (incl. num_gpu when GPU disabled)

All LLM calls are stubbed — no real Ollama required.
"""

import json
import os
import sys
from typing import Any

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

# ---------------------------------------------------------------------------
# We cannot import Chat.Query.PromptRewrite directly because its transitive import
# chain (ChatContext → ModelsCache → sentence_transformers/torch) is
# incompatible with the test environment.  Instead we load only the module
# source, extract the rewrite() method, and bind it to a lightweight stand-in.
# ---------------------------------------------------------------------------

from Gui.Colors import BROWN, BRIGHT_BROWN  # lightweight — always importable
from Helpers.DebugHelper import DebugHelper as _DebugHelper
from AI.LLMOptions import build_sampling_options
from Configuration.Config_RAGChat_Prompts import (
    _PROMPT_SUBJECT_QUERY_RESOLUTION,
    _PROMPT_TOPIC_DETECT_GROUP_REFERENCE,
    _PROMPT_TOPIC_DETECT_REFERENCE_CHECK,
    _PROMPT_TOPIC_DETECT_SPLIT_QUESTION,
    _PROMPT_TOPIC_DETECT_STRICT_ENGLISH,
    _PROMPT_TOPIC_DETECT_STRICT_LANGUAGE,
)
from Chat.Query.QueryRewriteMode import (
    clear_rewrite_failure,
    mark_rewrite_failure,
    rewrite_enabled,
)
from Chat.Query.RewriteGrounding import (
    CONTENT_POS,
    contains_word,
    lemma_terms,
    surface_forms,
    unsupported_terms,
    word_pattern,
)
from Chat.Query.RewritePrompt import RewriteFields, parse_rewrite_fields
from Chat.Query.SubjectQuery import (
    SubjectQueryVocabulary,
    is_contextual_plural_pronoun,
    is_elliptical_selection_pronoun,
    is_unbound_third_person_reference,
)

# ---------------------------------------------------------------------------
# Stubs
# ---------------------------------------------------------------------------


class StubPrettyWriter:
    def __init__(self, *a, **k):
        self.calls: list[tuple[tuple[object, ...], dict[str, object]]] = []

    def write(self, *a, **k):
        self.calls.append((a, k))
        return ""


class StubPerfLogger:
    def __init__(self):
        self.calls: list[tuple[str, str, str]] = []

    def log(self, category: str, subcategory: str, message: str) -> None:
        self.calls.append((category, subcategory, message))


# ---------------------------------------------------------------------------
# Minimal spaCy stubs — no real model needed in tests
# ---------------------------------------------------------------------------


class SpacyMorph:
    """Minimal spaCy Morphology stub supporting .get()."""

    def __init__(self, features: dict[str, list[str]] | None = None):
        self._features = features or {}

    def get(self, feature: str, default: list[str] | None = None) -> list[str]:
        return self._features.get(feature, default or [])


class SpacyToken:
    """Minimal spaCy token stub."""

    def __init__(
        self,
        text: str,
        pos_: str,
        lemma_: str | None = None,
        is_stop: bool = False,
        is_punct: bool = False,
        morph: SpacyMorph | None = None,
        ent_type_: str = "",
    ):
        self.text = text
        self.pos_ = pos_
        self.lemma_ = lemma_ or text.lower()
        self.is_stop = is_stop
        self.is_punct = is_punct
        self.morph = morph or SpacyMorph()
        self.ent_type_ = ent_type_
        self.i = 0
        self.idx = 0


class SpacyDoc:
    """Minimal spaCy Doc stub."""

    def __init__(self, tokens: list[SpacyToken]):
        self._tokens = tokens

    def __iter__(self):
        return iter(self._tokens)


class StubNlp:
    """Minimal spaCy model stub. Sets Person=3 morph on 3rd-person pronouns,
    Person=1/2 on 1st/2nd-person pronouns, and tags content words as NOUN."""

    _PRON_3RD = frozenset(
        {
            "it",
            "its",
            "itself",
            "he",
            "him",
            "his",
            "himself",
            "she",
            "her",
            "hers",
            "herself",
            "they",
            "them",
            "their",
            "theirs",
            "themselves",
            "that",
            "those",
            "these",
        }
    )
    _PRON_1ST_2ND = frozenset(
        {
            "i",
            "me",
            "my",
            "mine",
            "myself",
            "we",
            "us",
            "our",
            "ours",
            "ourselves",
            "you",
            "your",
            "yours",
            "yourself",
            "yourselves",
        }
    )
    _STOP = frozenset(
        {
            "what",
            "are",
            "is",
            "the",
            "a",
            "an",
            "of",
            "for",
            "to",
            "do",
            "does",
            "have",
            "has",
            "about",
            "with",
            "in",
            "on",
            "at",
            "and",
            "or",
            "but",
            "so",
            "as",
            "be",
            "been",
            "being",
            "will",
            "would",
            "could",
            "should",
            "may",
            "might",
            "shall",
            "can",
            "not",
            "no",
            "tell",
        }
    )

    def __call__(self, text: str) -> SpacyDoc:
        import re as _re

        tokens: list[SpacyToken] = []
        for match in _re.finditer(r"\w+|[^\w\s]", text):
            word = match.group()
            lw = word.lower()
            if not word.isalnum() and len(word) == 1:
                tokens.append(SpacyToken(word, "PUNCT", lemma_=lw, is_punct=True))
            elif lw in self._PRON_3RD:
                tokens.append(
                    SpacyToken(
                        word,
                        "PRON",
                        lemma_=lw,
                        morph=SpacyMorph(
                            {
                                "Person": ["3"],
                                "Number": [
                                    (
                                        "Plur"
                                        if lw
                                        in {
                                            "they",
                                            "them",
                                            "their",
                                            "theirs",
                                            "themselves",
                                            "those",
                                            "these",
                                        }
                                        else "Sing"
                                    )
                                ],
                                "Poss": ["Yes"] if lw in {"their", "theirs"} else [],
                                "Reflex": ["Yes"] if lw == "themselves" else [],
                            }
                        ),
                    )
                )
            elif lw in self._PRON_1ST_2ND:
                tokens.append(
                    SpacyToken(
                        word, "PRON", lemma_=lw, morph=SpacyMorph({"Person": ["1"]})
                    )
                )
            elif lw in self._STOP:
                tokens.append(SpacyToken(word, "AUX", lemma_=lw, is_stop=True))
            else:
                tokens.append(SpacyToken(word, "NOUN", lemma_=lw))
            tokens[-1].i = len(tokens) - 1
            tokens[-1].idx = match.start()
        return SpacyDoc(tokens)


class StubConfig:
    def __init__(self, overrides: dict[str, Any] | None = None):
        self._data: dict[str, Any] = {
            "_QUERY_REWRITE.mode": "salient_fallback",
            "_QUERY_REWRITE.LLM_PARAM.temperature": 0.05,
            "_QUERY_REWRITE.LLM_PARAM.top_k": 10,
            "_QUERY_REWRITE.LLM_PARAM.top_p": 0.9,
            "_QUERY_REWRITE.LLM_PARAM.num_predict": 256,
            "_QUERY_REWRITE.topic_confidence_threshold": 0.5,
            "_PROMPT_SUBJECT_QUERY_RESOLUTION": _PROMPT_SUBJECT_QUERY_RESOLUTION,
            "_PROMPT_TOPIC_DETECT_SPLIT_QUESTION": _PROMPT_TOPIC_DETECT_SPLIT_QUESTION,
            "_PROMPT_TOPIC_DETECT_STRICT_LANGUAGE": _PROMPT_TOPIC_DETECT_STRICT_LANGUAGE,
            "_PROMPT_TOPIC_DETECT_STRICT_ENGLISH": _PROMPT_TOPIC_DETECT_STRICT_ENGLISH,
            "_PROMPT_TOPIC_DETECT_REFERENCE_CHECK": _PROMPT_TOPIC_DETECT_REFERENCE_CHECK,
            "_PROMPT_TOPIC_DETECT_GROUP_REFERENCE": _PROMPT_TOPIC_DETECT_GROUP_REFERENCE,
        }
        if overrides:
            self._data.update(overrides)

    def get(self, key, default=None, allow_indirect=True, *, silent=False):
        if key.startswith("$"):
            template = (
                "Previous user utterance : {previous_user_utterance}\n"
                "Rolling topic summary   : {rolling_topic_summary}\n"
                "Current user utterance  : {current_user_utterance}\n"
            )
            return template, "_PROMPT_TOPIC_DETECT"
        return self._data.get(key, default)

    def get_str(self, key, default="") -> str:
        return str(self._data.get(key, default))

    def get_int(self, key, default=0) -> int:
        return int(self._data.get(key, default))

    def get_bool(self, key, default=False) -> bool:
        return bool(self._data.get(key, default))

    def get_float(self, key, default=0.0) -> float:
        return float(self._data.get(key, default))

    def set(self, key, value):
        self._data[key] = value


class StubHelpers:
    def get_model_args(self, key):
        return {
            "MODEL": "mistral:7b",
            "PROMPT_TOPIC_DETECT": "_PROMPT_TOPIC_DETECT",
        }

    def get_active_endpoint_args(self, model_role=None):
        return {"OLLAMA_USES_GPU": True}


class StubTokenBudget:
    def get_context_limit(self, model=None):
        return 8192

    def get_effective_context_limit(self, model_name=None, session=None) -> int:
        ctx_limit = self.get_context_limit(model_name)
        ctx_override = getattr(session, "context_size_override", None)
        return min(ctx_override, ctx_limit) if ctx_override is not None else ctx_limit


class StubDoc:
    """Mimics a LangchainDocument."""

    def __init__(self, content: str):
        self.page_content = content
        self.metadata: dict[str, Any] = {}


class StubChatContext:
    def __init__(self, docs: list[StubDoc] | None = None):
        self.docs = docs or []

    def fetch_context_docs(self, session):
        return self.docs


class StubSharedHelpers:
    """Lightweight stand-in for Compliance.SharedHelpers."""

    @staticmethod
    def tokenize(text: str) -> list[str]:
        import re as _re

        if not text:
            return []
        toks = _re.findall(r"[A-Za-z0-9]+", text)
        return [t.lower() for t in toks if t.strip()]

    @staticmethod
    def jaccard(a: list[str], b: list[str]) -> float:
        A, B = set(a), set(b)
        return len(A & B) / len(A | B) if A and B else 0.0


class StubFileUtils:
    def get_text_language(self, text: str, fmt: str = "iso") -> str:
        return "en"

    def get_user_text_language(
        self,
        text: str,
        output: str = "nltk",
        native_lang: str | None = None,
        installed_codes=None,
    ) -> str:
        return "en"


class StubLLMCaller:
    def __init__(self, response: str = "", raise_exc: Exception | None = None):
        self.response = response
        self.raise_exc = raise_exc
        self.last_kwargs: dict[str, Any] = {}

    def call_llm(self, **kwargs):
        self.last_kwargs = kwargs
        if self.raise_exc:
            raise self.raise_exc
        return {"content": self.response, "thinking": "", "raw": ""}


class StubSession:
    def __init__(
        self,
        query: str = "are they mammals",
        debug_level: int = 0,
        turns: int = 10,
        chat_name: str = "TestChat",
        collection_name: str = "TestCol",
        max_history_turns: int = 3,
        file_name: str | None = None,
        file_path: str | None = None,
        context_size_override: int | None = None,
    ):
        self.query: str | None = query
        self.debug_level: int | None = debug_level
        self.turns: int | None = turns
        self.chat_name: str = chat_name
        self.collection_name: str | None = collection_name
        self.use_chat_context: bool | None = True
        self.max_history_turns: int | None = max_history_turns
        self.last_topic_referents: list[str] | None = None
        self.file_name: str | None = file_name
        self.file_path: str | None = file_path
        self.force_skip_rewrite: bool = False
        self.enable_query_rewrite: bool | None = None
        self.enable_pronoun_substitution: bool | None = None
        self.rewrite_was_underspecified: bool = False
        self.rewrite_underspecified_reason: str = ""
        self.rewrite_failure_kind: str = ""
        self.clarification_response: str | None = None
        self.context_size_override: int | None = context_size_override


# ---------------------------------------------------------------------------
# Load the rewrite() method without importing the module
# ---------------------------------------------------------------------------

import importlib.util
import types

_spec = importlib.util.spec_from_file_location(
    "Chat.Query.PromptRewrite",
    os.path.join(
        os.path.dirname(__file__), "..", "src", "Chat", "Query", "PromptRewrite.py"
    ),
    submodule_search_locations=[],
)


def _load_rewriter_methods() -> dict[str, Any]:
    """Extract PromptRewrite methods and compile them in an isolated namespace."""
    src_path = os.path.join(
        os.path.dirname(__file__), "..", "src", "Chat", "Query", "PromptRewrite.py"
    )
    with open(src_path, "r", encoding="utf-8") as f:
        source = f.read()
    helper_path = os.path.join(os.path.dirname(src_path), "RewritePrompt.py")
    with open(helper_path, "r", encoding="utf-8") as f:
        helper_source = f.read()
    context_path = os.path.join(os.path.dirname(src_path), "..", "ChatContext.py")
    with open(context_path, "r", encoding="utf-8") as f:
        context_source = f.read()

    # Compile only the methods we need in the lightweight shell.
    import textwrap, re, json, time

    from typing import cast

    # Module-level constants from PromptRewrite that rewrite() references as globals
    _FIRST_SECOND_PERSON: frozenset[str] = frozenset(
        {
            "i",
            "me",
            "my",
            "mine",
            "myself",
            "we",
            "us",
            "our",
            "ours",
            "ourselves",
            "you",
            "your",
            "yours",
            "yourself",
            "yourselves",
        }
    )
    ns: dict[str, Any] = {
        "BROWN": BROWN,
        "BRIGHT_BROWN": BRIGHT_BROWN,
        "Session": StubSession,
        "Any": Any,
        "cast": cast,
        "SharedHelpers": StubSharedHelpers,
        "re": re,
        "json": json,
        "time": time,
        "_FIRST_SECOND_PERSON": _FIRST_SECOND_PERSON,
        "CONTENT_POS": CONTENT_POS,
        "build_sampling_options": build_sampling_options,
        "contains_word": contains_word,
        "word_pattern": word_pattern,
        "lemma_terms": lemma_terms,
        "surface_forms": surface_forms,
        "unsupported_terms": unsupported_terms,
        "RewriteFields": RewriteFields,
        "parse_rewrite_fields": parse_rewrite_fields,
        "clear_rewrite_failure": clear_rewrite_failure,
        "mark_rewrite_failure": mark_rewrite_failure,
        "rewrite_enabled": rewrite_enabled,
        "is_unbound_third_person_reference": is_unbound_third_person_reference,
        "DebugHelper": _DebugHelper,
        "SubjectQueryVocabulary": SubjectQueryVocabulary,
        "is_elliptical_selection_pronoun": is_elliptical_selection_pronoun,
        "is_contextual_plural_pronoun": is_contextual_plural_pronoun,
    }
    method_names: list[str] = [
        "_log_no_history_skip",
        "_extract_previous_user_utterance",
        "_build_rolling_topic_summary",
        "_strip_context_tag",
        "_build_topic_detect_prompt",
        "_build_rewrite_options",
        "_nlp_for_session",
        "_reference_failure",
        "_reject_rewrite",
        "_resolve_history_context",
        "_parse_rewrite_response",
        "rewrite",
    ]
    history_helper = re.search(
        r"(def fetch_rewrite_history\(.*?)(?=\n\nclass )",
        context_source,
        re.DOTALL,
    )
    assert history_helper, "Could not find fetch_rewrite_history() in ChatContext.py"
    exec(
        compile(
            "from __future__ import annotations\n" + history_helper.group(1),
            context_path,
            "exec",
        ),
        ns,
    )
    loaded: dict[str, Any] = {}
    for method_name in method_names:
        method_source = (
            helper_source
            if method_name in {"_build_topic_detect_prompt", "_reference_failure"}
            else source
        )
        match = re.search(
            rf"(    def {re.escape(method_name)}\(.*?)(?=\n    @|\n    def |\nclass |\Z)",
            method_source,
            re.DOTALL,
        )
        assert match, f"Could not find {method_name}() in PromptRewrite.py"
        method_src = textwrap.dedent(match.group(1))
        exec(compile(method_src, src_path, "exec"), ns)
        loaded[method_name] = ns[method_name]
    return loaded


_REWRITER_METHODS = _load_rewriter_methods()
_STATIC_METHODS: set[str] = {
    "_extract_previous_user_utterance",
    "_strip_context_tag",
    "_reference_failure",
}


class _RewriterShell:
    """Lightweight stand-in for PromptRewrite with rewrite() bound."""

    _nlp: Any
    pretty: StubPrettyWriter


for _method_name, _method in _REWRITER_METHODS.items():
    if _method_name in _STATIC_METHODS:
        setattr(_RewriterShell, _method_name, staticmethod(_method))
    else:
        setattr(_RewriterShell, _method_name, _method)

    # Default attributes safely attached to avoid missing-attribute errors
    fileUtils = None
    _shared = None


# ---------------------------------------------------------------------------
# Factory — build a rewriter shell with all deps replaced
# ---------------------------------------------------------------------------


def _make_rewriter(
    *,
    cfg_overrides: dict[str, Any] | None = None,
    history_docs: list[StubDoc] | None = None,
    llm_response: str = "",
    llm_exception: Exception | None = None,
    ollama_uses_gpu: bool = True,
):
    pw = _RewriterShell()

    pw.cfg = StubConfig(cfg_overrides)
    pw.pretty = StubPrettyWriter()
    pw.helpers = StubHelpers()
    pw.tokenBudget = StubTokenBudget()
    pw.chatContext = StubChatContext(history_docs)
    pw.llmCaller = StubLLMCaller(llm_response, llm_exception)
    pw.fileUtils = StubFileUtils()
    pw._shared = StubSharedHelpers()
    pw.perf_logger = StubPerfLogger()

    # Populate fields that __init__ would compute from config
    pw.llm_model = "mistral:7b"
    prompt_cfg = pw.cfg.get("$_PROMPT_TOPIC_DETECT")
    assert isinstance(prompt_cfg, tuple)
    template, name = prompt_cfg
    pw.prompt_template = template
    pw.prompt_name = name
    pw.subject_prompt_template = _PROMPT_SUBJECT_QUERY_RESOLUTION
    pw.subject_prompt_name = "_PROMPT_SUBJECT_QUERY_RESOLUTION"
    pw.enabled = pw.cfg.get_str("_QUERY_REWRITE.mode") != "off"
    pw.temperature = pw.cfg.get_float("_QUERY_REWRITE.LLM_PARAM.temperature")
    pw.top_k = pw.cfg.get_int("_QUERY_REWRITE.LLM_PARAM.top_k")
    pw.top_p = pw.cfg.get_float("_QUERY_REWRITE.LLM_PARAM.top_p")
    pw.num_predict = pw.cfg.get_int("_QUERY_REWRITE.LLM_PARAM.num_predict")
    pw.ollama_uses_gpu = ollama_uses_gpu
    pw.topic_confidence_threshold = pw.cfg.get_float(
        "_QUERY_REWRITE.topic_confidence_threshold"
    )
    pw._nlp = StubNlp()

    return pw


def _pretty_calls(pw) -> list[tuple[tuple[object, ...], dict[str, object]]]:
    return pw.pretty.calls


# ---------------------------------------------------------------------------
# Tests — disabled / no history early returns
# ---------------------------------------------------------------------------
# Helper JSON builder
# ---------------------------------------------------------------------------


def _json_resp(
    depends: bool = True,
    confidence: float = 0.9,
    reasoning: str = "follow-up",
    contextual: str | None = "contextual rewrite",
    standalone: str = "standalone rewrite",
    referents: list | None = None,
    resolution: dict[str, Any] | None = None,
) -> str:
    import json

    data = {
        "depends_on_previous_turn": depends,
        "confidence": confidence,
        "reasoning": reasoning,
        "contextual_rewrite": contextual,
        "standalone_rewrite": standalone,
        "salient_referents": referents or [],
    }
    if resolution is not None:
        data["reference_resolution"] = resolution
    return json.dumps(data)


def test_rewriter_uses_entities_from_previous_answer():
    answer = "hedgehogs, fish, camels, apes"
    resolved = "are hedgehogs, fish, camels and apes mammals"
    rw = _make_rewriter(
        llm_response=_json_resp(contextual=resolved, standalone=resolved),
    )
    session = StubSession(query="are they mammals")

    assert rw.rewrite(session, previous_answer=answer) == resolved
    assert answer in rw.llmCaller.last_kwargs["prompt"]
    assert session.rewrite_was_underspecified is False


def test_elliptical_selection_accepts_only_history_grounded_members():
    import spacy

    rw = _make_rewriter(
        llm_response=_json_resp(
            depends=False,
            contextual=None,
            standalone="Which of cats, lions, apes, hedgehogs, fish and elephants eat plants?",
        )
    )
    rw._nlp = spacy.load("en_core_web_sm")
    session = StubSession(query="which eat plants")
    result = rw.rewrite(
        session, previous_answer="cats, lions, apes, hedgehogs, fish, elephants"
    )

    assert (
        result
        == "Which of cats, lions, apes, hedgehogs, fish and elephants eat plants?"
    )
    assert not session.rewrite_was_underspecified


def test_elliptical_selection_expands_validated_group_instead_of_generic_subject():
    import spacy

    rw = _make_rewriter(
        llm_response=_json_resp(
            contextual="Which of the found animals eat plants?",
            standalone="Which animals eat plants?",
            resolution={
                "status": "resolved",
                "reference": "which",
                "candidates": ["cats", "fish", "elephants"],
            },
        )
    )
    rw._nlp = spacy.load("en_core_web_sm")
    session = StubSession(query="which eat plants")
    result = rw.rewrite(session, previous_answer="cats, fish, elephants")

    assert result == "which of cats, fish and elephants eat plants"
    assert not session.rewrite_was_underspecified
    assert (
        'group reference in this question is "which"'
        in rw.llmCaller.last_kwargs["prompt"]
    )


@pytest.mark.parametrize(
    ("model", "query", "generic", "reference", "members", "expected", "blocked"),
    [
        (
            "de_core_news_sm",
            "Welche fressen Pflanzen?",
            "Welche Tiere fressen Pflanzen?",
            "Welche",
            ["Katzen", "Elefanten"],
            "Katzen, Elefanten fressen Pflanzen?",
            False,
        ),
        (
            "fr_core_news_sm",
            "Lesquels mangent des plantes ?",
            "Quels animaux mangent des plantes ?",
            "Lesquels",
            ["chats", "lapins"],
            "chats, lapins mangent des plantes ?",
            False,
        ),
        (
            "fr_core_news_sm",
            "Lequel mange des plantes ?",
            "Quels animaux mangent des plantes ?",
            "Lequel",
            ["chats", "lapins"],
            "Lequel mange des plantes ?",
            True,
        ),
    ],
)
def test_native_selection_expansion_does_not_insert_english_connector(
    monkeypatch, model, query, generic, reference, members, expected, blocked
):
    import spacy
    from types import SimpleNamespace

    translated = {"Which one?": "Lequel ?", "Which ones?": "Lesquels ?"}
    shared = SimpleNamespace(
        translate_query_text=lambda seed, *_args: translated[seed],
        pretty=StubPrettyWriter(),
    )
    monkeypatch.setattr("Compliance.SharedHelpers.SharedHelpers", lambda: shared)

    rw = _make_rewriter(
        llm_response=_json_resp(
            contextual=generic,
            standalone=generic,
            resolution={
                "status": "resolved",
                "reference": reference,
                "candidates": members,
            },
        )
    )
    pytest.importorskip(model)
    rw._nlp = spacy.load(model)
    session = StubSession(query=query)
    assert rw.rewrite(session, previous_answer=", ".join(members)) == expected
    assert session.rewrite_was_underspecified is blocked


@pytest.mark.parametrize(
    "query,expected",
    [
        (
            "do they eat meat",
            "do cats, hedgehogs, lions, apes, elephants and fish eat meat",
        ),
        (
            "Do they not eat meat in winter?",
            "Do cats, hedgehogs, lions, apes, elephants and fish not eat meat in winter?",
        ),
        (
            "Can I feed them?",
            "Can I feed cats, hedgehogs, lions, apes, elephants and fish?",
        ),
    ],
)
def test_plural_group_expands_every_validated_member(query, expected):
    import spacy

    reference = "them" if "them" in query else "they"
    rw = _make_rewriter(
        llm_response=_json_resp(
            contextual="Do animals eat meat?",
            standalone="Do cats and lions eat meat?",
            resolution={
                "status": "resolved",
                "reference": reference,
                "candidates": [
                    "cats",
                    "hedgehogs",
                    "lions",
                    "apes",
                    "elephants",
                    "fish",
                ],
            },
        )
    )
    rw._nlp = spacy.load("en_core_web_sm")
    session = StubSession(query=query)

    assert (
        rw.rewrite(
            session, previous_answer="cats, hedgehogs, lions, apes, elephants, fish"
        )
        == expected
    )
    assert not session.rewrite_was_underspecified
    assert f'question is "{reference}"' in rw.llmCaller.last_kwargs["prompt"]


@pytest.mark.parametrize(
    "status,candidates,kind",
    [
        ("missing", [], "missing_referent"),
        ("ambiguous", ["cats", "fish"], "ambiguous_reference"),
        ("resolved", ["cats", "dragons"], "failed_rewrite"),
    ],
)
def test_plural_group_expansion_does_not_override_reference_failures(
    status, candidates, kind
):
    rw = _make_rewriter(
        llm_response=_json_resp(
            contextual="Do animals eat meat?",
            standalone="Do animals eat meat?",
            resolution={
                "status": status,
                "reference": "they",
                "candidates": candidates,
            },
        )
    )
    session = StubSession(query="Do they eat meat?")
    session.last_topic_referents = ["previous subject"]

    assert rw.rewrite(session, previous_answer="cats, fish") == session.query
    assert session.rewrite_was_underspecified
    assert session.rewrite_failure_kind == kind
    assert session.last_topic_referents == ["previous subject"]


def test_subject_rewriter_does_not_read_raw_history():
    rw = _make_rewriter(
        history_docs=[
            StubDoc("USER: create a mermaid diagram\nASSISTANT: secret action")
        ],
        llm_response=_json_resp(
            contextual="how compliance filters affect fallback penalty",
            standalone="how compliance filters affect fallback penalty",
        ),
    )
    session = StubSession(query="how it affect fallback penalty")
    result = rw.rewrite(session, previous_topic="compliance filters")
    assert result == "how compliance filters affect fallback penalty"
    prompt = rw.llmCaller.last_kwargs["prompt"]
    assert "compliance filters" in prompt
    assert "mermaid" not in prompt
    assert "secret action" not in prompt


@pytest.mark.parametrize("context_key", ["previous_topic", "previous_answer"])
def test_subject_rewriter_rejects_ungrounded_invention(context_key):
    rw = _make_rewriter(
        llm_response=_json_resp(
            contextual="how compliance filters affect imaginary dragon penalty",
            standalone="how compliance filters affect imaginary dragon penalty",
        ),
    )
    session = StubSession(query="how it affect fallback penalty")
    session.last_topic_referents = ["previous subject"]
    assert rw.rewrite(session, **{context_key: "compliance filters"}) == session.query
    assert session.rewrite_was_underspecified
    assert session.last_topic_referents == ["previous subject"]
    assert (
        'proposed rewrite: "how compliance filters affect imaginary dragon penalty"'
        in (session.rewrite_underspecified_reason)
    )


@pytest.mark.parametrize(
    "rewrite,expected",
    [
        ("how compliance filters affect fallback penalty", "accepted"),
        ("how compliance filters affect imaginary dragon penalty", "rejected"),
    ],
)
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
def test_subject_rewrite_grounding_debug(
    rewrite,
    expected,
    level,
    mode,
    visible,
):
    rw = _make_rewriter(llm_response=_json_resp(contextual=rewrite, standalone=rewrite))
    session = StubSession(query="how it affect fallback penalty", debug_level=level)
    session.debug_mode = mode
    rw.rewrite(session, previous_topic="compliance filters")

    messages = [
        args[2]
        for args, _ in _pretty_calls(rw)
        if args[0] == "D"
        and args[1] == "QueryRewrite"
        and "Rewrite grounding (subject)" in str(args[2])
    ]
    assert bool(messages) is visible
    if visible:
        assert f"(subject): {expected}" in str(messages[0])
        assert rewrite in str(messages[0])
        if expected == "rejected":
            assert "dragon" in str(messages[0])


@pytest.mark.parametrize(
    "standalone,expected",
    [
        ("What are the RAM specifications of hedgehogs?", "rejected"),
        ("What are the RAM specifications of servers?", "accepted"),
        ("What are the RAM specifications?", "did not resolve the reference"),
    ],
)
def test_standalone_rewrite_grounding_debug(standalone, expected):
    rw = _make_rewriter(
        history_docs=[StubDoc("USER: what server\nASSISTANT: servers are fast")],
        llm_response=_json_resp(depends=False, standalone=standalone, referents=[]),
    )
    session = StubSession(query="What are its RAM specifications?", debug_level=2900)
    rw.rewrite(session)
    messages = [
        str(args[2])
        for args, _ in _pretty_calls(rw)
        if args[0] == "D"
        and args[1] == "QueryRewrite"
        and "Rewrite grounding (standalone)" in str(args[2])
    ]
    assert len(messages) == 1
    assert expected in messages[0]


def test_subject_rewrite_grounding_debug_reports_when_not_checked():
    rw = _make_rewriter(
        history_docs=[StubDoc("USER: what animal\nASSISTANT: hedgehogs")],
        llm_response=_json_resp(
            depends=True,
            contextual="What are hedgehog spines?",
            standalone="What are hedgehog spines?",
            referents=["hedgehogs"],
        ),
    )
    session = StubSession(query="What are its spines?", debug_level=2900)
    rw.rewrite(session)
    assert any(
        "Rewrite grounding (subject): not evaluated" in str(args[2])
        for args, _ in _pretty_calls(rw)
        if len(args) >= 3 and args[0] == "D"
    )


def test_rejected_rewrite_shows_supported_group_and_unsupported_word():
    rewrite = "do beetles, caterpillars and other animals have spines"
    rw = _make_rewriter(llm_response=_json_resp(contextual=rewrite, standalone=rewrite))
    session = StubSession(query="do they have spines")

    assert (
        rw.rewrite(session, previous_answer="beetles, caterpillars and animals")
        == session.query
    )
    assert session.rewrite_failure_kind == "ungrounded_rewrite"
    assert session.rewrite_underspecified_reason == (
        f'the rewrite introduced unsupported words: other; proposed rewrite: "{rewrite}"'
    )


@pytest.mark.parametrize(
    "status,candidates,kind,detail",
    [
        ("missing", [], "missing_referent", 'no referent for "it"'),
        (
            "ambiguous",
            ["encoder", "reranker"],
            "ambiguous_reference",
            '"it" has multiple possible referents: "encoder", "reranker"',
        ),
        (
            "resolved",
            ["encoder", "reranker"],
            "ambiguous_reference",
            '"it" has multiple possible referents: "encoder", "reranker"',
        ),
        ("none", [], "missing_referent", 'no referent for "it"'),
        (
            "ambiguous",
            ["encoder", "invented dragon"],
            "failed_rewrite",
            "candidate is not present",
        ),
        (
            "ambiguous",
            ["encoder", "ENCODER"],
            "failed_rewrite",
            "at least two distinct candidates",
        ),
    ],
)
def test_unresolved_reference_reports_grounded_reason(status, candidates, kind, detail):
    session = StubSession(query="Does it support batching?")
    session.last_topic_referents = ["previous subject"]
    rw = _make_rewriter(
        llm_response=_json_resp(
            resolution={"status": status, "reference": "it", "candidates": candidates},
        )
    )
    original = session.query
    assert (
        rw.rewrite(
            session, previous_answer="The encoder and reranker support batching."
        )
        == original
    )
    assert session.rewrite_was_underspecified
    assert session.rewrite_failure_kind == kind
    assert detail in session.rewrite_underspecified_reason
    assert "invented dragon" not in session.rewrite_underspecified_reason
    assert session.last_topic_referents == ["previous subject"]


def test_explicit_plural_group_is_not_ambiguous():
    resolved = "Do the encoder and reranker support batching?"
    session = StubSession(query="Do they support batching?")
    rw = _make_rewriter(
        llm_response=_json_resp(
            contextual=resolved,
            standalone=resolved,
            resolution={
                "status": "resolved",
                "reference": "they",
                "candidates": ["encoder", "reranker"],
            },
        )
    )
    assert (
        rw.rewrite(
            session, previous_answer="The encoder and reranker support batching."
        )
        == resolved
    )
    assert not session.rewrite_was_underspecified


@pytest.mark.parametrize("debug_level,logged", [(3000, True), (0, False)])
def test_invalid_reference_logs_model_fields_without_accepting_candidate(
    debug_level, logged
):
    session = StubSession(query="Do they have spines?", debug_level=debug_level)
    rw = _make_rewriter(
        llm_response=_json_resp(
            contextual="Do hedgehogs have spines?",
            resolution={
                "status": "resolved",
                "reference": "they",
                "candidates": ["hedgehogs"],
            },
        )
    )
    previous_answer = "| Entity | Diet |\n|---|---|\n| Hedgehog | Invertebrates |"

    assert rw.rewrite(session, previous_answer=previous_answer) == session.query
    assert session.rewrite_failure_kind == "failed_rewrite"
    logs = [
        str(args[2])
        for args, _ in _pretty_calls(rw)
        if len(args) >= 3
        and "Model rewrite proposal rejected before grounding:" in str(args[2])
    ]
    assert bool(logs) is logged
    grounding = [
        str(args[2])
        for args, _ in _pretty_calls(rw)
        if len(args) >= 3
        and args[0] == "D"
        and "Rewrite grounding: not evaluated" in str(args[2])
    ]
    assert bool(grounding) is logged
    if logged:
        assert "'candidates': ['hedgehogs']" in logs[0]
    rewrite_calls = [
        (args, kwargs)
        for args, kwargs in _pretty_calls(rw)
        if len(args) >= 2 and args[1] == "QueryRewrite"
    ]
    assert rewrite_calls
    assert all(
        kwargs.get("color") in (BROWN, BRIGHT_BROWN) for _, kwargs in rewrite_calls
    )
    assert any(
        args[0] == "W" and kwargs.get("color") == BRIGHT_BROWN
        for args, kwargs in rewrite_calls
    )


def test_reference_must_come_from_query_not_metadata():
    rw = _make_rewriter(
        llm_response=_json_resp(
            contextual="No compliance filters with examples",
            resolution={
                "status": "resolved",
                "reference": "No file filter",
                "candidates": ["compliance filters"],
            },
        )
    )
    session = StubSession(query="with examples")
    assert rw.rewrite(session, previous_topic="compliance filters") == session.query
    assert session.rewrite_failure_kind == "failed_rewrite"
    assert "reference is not present" in session.rewrite_underspecified_reason
    assert "[No file filter]" not in rw.llmCaller.last_kwargs["prompt"]


@pytest.mark.parametrize("response", ["", "not JSON", "[]"])
def test_reference_model_failure_is_not_reported_as_missing_referent(response):
    rw = _make_rewriter(llm_response=response)
    session = StubSession(query="Does it support batching?")
    assert (
        rw.rewrite(session, previous_answer="The encoder supports batching.")
        == session.query
    )
    assert session.rewrite_failure_kind == "failed_rewrite"
    assert "rewrite failed" in session.rewrite_underspecified_reason


# ---------------------------------------------------------------------------


class TestRewriteEarlyReturn:
    def test_disabled_returns_original(self):
        rw = _make_rewriter(cfg_overrides={"_QUERY_REWRITE.mode": "off"})
        session = StubSession()
        assert rw.rewrite(session) == "are they mammals"
        assert len(_pretty_calls(rw)) == 0

    def test_active_mode_overrides_config_and_off_blocks_rewriting(self):
        rw = _make_rewriter(
            cfg_overrides={"_QUERY_REWRITE.mode": "off"},
            llm_response=_json_resp(
                contextual="are hedgehogs mammals", standalone="are hedgehogs mammals"
            ),
        )
        session = StubSession()
        session.active_query_rewrite_mode = "last_answer"
        assert (
            rw.rewrite(session, previous_answer="hedgehogs eat worms")
            == "are hedgehogs mammals"
        )
        session.active_query_rewrite_mode = "off"
        session.enable_query_rewrite = True
        assert (
            rw.rewrite(session, previous_answer="hedgehogs eat worms") == session.query
        )

    def test_no_history_returns_original(self):
        rw = _make_rewriter(history_docs=[])
        session = StubSession()
        result = rw.rewrite(session)
        assert result == "are they mammals"
        calls = _pretty_calls(rw)
        assert any("skipping rewrite" in str(c) for c in calls)

    def test_none_query_returns_empty(self):
        rw = _make_rewriter()
        session = StubSession(query=None)
        # No history, disabled path - query is ""
        assert rw.rewrite(session) == ""

    def test_session_switch_disables_rewrite(self):
        docs = [StubDoc("USER: what animals\nASSISTANT: cats, dogs")]
        rw = _make_rewriter(
            history_docs=docs,
            llm_response=_json_resp(
                depends=True,
                confidence=0.9,
                contextual="Which of cats, dogs are mammals?",
                standalone="Which animals are mammals?",
            ),
        )
        session = StubSession()
        session.enable_query_rewrite = False
        result = rw.rewrite(session)
        assert result == "are they mammals"
        assert any(
            "Query rewrite disabled for this turn" in str(c) for c in _pretty_calls(rw)
        )


# ---------------------------------------------------------------------------
# Tests - successful rewrite
# ---------------------------------------------------------------------------


class TestRewriteSuccess:
    def test_returns_contextual_rewrite(self):
        docs = [StubDoc("USER: what animals are described\nASSISTANT: cats, dogs")]
        rw = _make_rewriter(
            history_docs=docs,
            llm_response=_json_resp(
                depends=True,
                confidence=0.9,
                contextual="Which of cats, dogs are mammals?",
                standalone="Which animals are mammals?",
            ),
        )
        session = StubSession()
        result = rw.rewrite(session)
        assert result == "Which of cats, dogs are mammals?"

    def test_strips_whitespace_from_contextual(self):
        docs = [StubDoc("USER: hi\nASSISTANT: hello")]
        rw = _make_rewriter(
            history_docs=docs,
            llm_response=_json_resp(
                contextual="  What are mammals?  ", standalone="mammals?"
            ),
        )
        session = StubSession()
        assert rw.rewrite(session) == "What are mammals?"

    def test_logs_bright_brown_on_success(self):
        docs = [StubDoc("USER: q\nASSISTANT: a")]
        rw = _make_rewriter(
            history_docs=docs,
            llm_response=_json_resp(
                contextual="rewritten", standalone="rewritten standalone"
            ),
        )
        session = StubSession()
        rw.rewrite(session)

        found = False
        for _, kwargs in _pretty_calls(rw):
            if kwargs.get("color") == BRIGHT_BROWN:
                found = True
                break
        assert found, "Expected a bright brown log message on successful rewrite"
        assert all(
            kwargs.get("color") in (BROWN, BRIGHT_BROWN)
            for args, kwargs in _pretty_calls(rw)
            if len(args) >= 2 and args[1] == "QueryRewrite"
        )

    def test_logs_debug_prompt_at_level_60(self):
        docs = [StubDoc("USER: q\nASSISTANT: a")]
        rw = _make_rewriter(
            history_docs=docs,
            llm_response=_json_resp(
                contextual="rewritten", standalone="rewritten standalone"
            ),
        )
        session = StubSession(debug_level=6000)
        rw.rewrite(session)

        found = False
        for args, _ in _pretty_calls(rw):
            if len(args) >= 3 and "Topic-detect prompt:" in str(args[2]):
                found = True
                break
        assert found, "Expected debug-level prompt dump at debug_level=6000"

    def test_no_debug_prompt_at_level_59(self):
        docs = [StubDoc("USER: q\nASSISTANT: a")]
        rw = _make_rewriter(
            history_docs=docs,
            llm_response=_json_resp(
                contextual="rewritten", standalone="rewritten standalone"
            ),
        )
        session = StubSession(debug_level=5900)
        session.debug_mode = "le"
        rw.rewrite(session)

        for args, _ in _pretty_calls(rw):
            if len(args) >= 3:
                assert "Topic-detect prompt:" not in str(args[2])

    @pytest.mark.parametrize("debug_level,shown", [(2900, True), (2800, False)])
    def test_considered_history_logged_only_at_rewrite_debug_level(
        self, debug_level, shown
    ):
        docs = [
            StubDoc("USER: old question\nASSISTANT: old answer"),
            StubDoc("USER: recent question\nASSISTANT: recent answer"),
        ]
        rw = _make_rewriter(history_docs=docs)
        session = StubSession(debug_level=debug_level)
        session.debug_mode = "le"
        rw.rewrite(session)
        logs = [
            str(args[2])
            for args, _ in _pretty_calls(rw)
            if len(args) >= 3
            and "History considered for query rewrite:" in str(args[2])
        ]
        assert bool(logs) is shown
        if shown:
            assert "Previous user utterance: recent question" in logs[0]
            assert "ASSISTANT: recent answer" in logs[0]
            assert "old answer" not in logs[0]

    def test_considered_previous_answer_logged(self):
        rw = _make_rewriter()
        session = StubSession(debug_level=2900)
        rw.rewrite(session, previous_answer="the considered answer")
        assert any(
            "Rolling topic summary / previous answer: the considered answer"
            in str(args[2])
            for args, _ in _pretty_calls(rw)
            if len(args) >= 3
        )


# ---------------------------------------------------------------------------
# Tests - failure paths
# ---------------------------------------------------------------------------


class TestRewriteFailure:
    def test_empty_response_returns_original(self):
        docs = [StubDoc("USER: q\nASSISTANT: a")]
        rw = _make_rewriter(history_docs=docs, llm_response="")
        session = StubSession()
        result = rw.rewrite(session)
        assert result == "are they mammals"
        assert any("Empty response" in str(c) for c in _pretty_calls(rw))

    def test_whitespace_only_response_returns_original(self):
        docs = [StubDoc("USER: q\nASSISTANT: a")]
        rw = _make_rewriter(history_docs=docs, llm_response="   \n  ")
        session = StubSession()
        assert rw.rewrite(session) == "are they mammals"

    def test_llm_exception_returns_original(self):
        docs = [StubDoc("USER: q\nASSISTANT: a")]
        rw = _make_rewriter(
            history_docs=docs,
            llm_exception=ConnectionError("timeout"),
        )
        session = StubSession()
        result = rw.rewrite(session)
        assert result == "are they mammals"
        assert any("LLM call failed" in str(c) for c in _pretty_calls(rw))


# ---------------------------------------------------------------------------
# Tests - backend options assembly
# ---------------------------------------------------------------------------


class TestRewriteOptions:
    def test_default_options(self):
        docs = [StubDoc("USER: q\nASSISTANT: a")]
        rw = _make_rewriter(
            history_docs=docs,
            llm_response=_json_resp(contextual="rewritten", standalone="r"),
        )
        session = StubSession()
        rw.rewrite(session)

        opts = rw.llmCaller.last_kwargs.get("options", {})
        assert opts["temperature"] == 0.05
        assert opts["top_k"] == 10
        assert opts["top_p"] == 0.9
        assert opts["num_predict"] == 256
        assert opts["num_ctx"] == 8192
        assert "num_gpu" not in opts

    def test_gpu_disabled_adds_num_gpu_0(self):
        docs = [StubDoc("USER: q\nASSISTANT: a")]
        rw = _make_rewriter(
            history_docs=docs,
            llm_response=_json_resp(contextual="r", standalone="r"),
            ollama_uses_gpu=False,
        )
        session = StubSession()
        rw.rewrite(session)

        opts = rw.llmCaller.last_kwargs.get("options", {})
        assert opts["num_gpu"] == 0

    def test_call_llm_receives_correct_params(self):
        docs = [StubDoc("USER: q\nASSISTANT: a")]
        rw = _make_rewriter(
            history_docs=docs, llm_response=_json_resp(contextual="r", standalone="r")
        )
        session = StubSession()
        rw.rewrite(session)

        kw = rw.llmCaller.last_kwargs
        assert kw["model"] == "mistral:7b"
        assert kw["answer_is_json"] is True
        assert "streaming" not in kw
        assert kw["stage"] == "Topic detect / query rewrite"
        assert kw["template_name"] == "_PROMPT_TOPIC_DETECT"

    def test_context_size_override_applied(self):
        """session.context_size_override < auto → num_ctx uses override."""
        docs = [StubDoc("USER: q\nASSISTANT: a")]
        rw = _make_rewriter(
            history_docs=docs, llm_response=_json_resp(contextual="r", standalone="r")
        )
        session = StubSession(context_size_override=4000)
        rw.rewrite(session)

        opts = rw.llmCaller.last_kwargs.get("options", {})
        assert opts["num_ctx"] == 4000

    def test_context_size_override_clamped_to_auto(self):
        """session.context_size_override > auto (8192) → num_ctx clamped to auto."""
        docs = [StubDoc("USER: q\nASSISTANT: a")]
        rw = _make_rewriter(
            history_docs=docs, llm_response=_json_resp(contextual="r", standalone="r")
        )
        session = StubSession(context_size_override=99999)
        rw.rewrite(session)

        opts = rw.llmCaller.last_kwargs.get("options", {})
        assert opts["num_ctx"] == 8192  # clamped to StubTokenBudget limit

    def test_no_override_uses_auto(self):
        """session.context_size_override is None → num_ctx uses auto-detected limit."""
        docs = [StubDoc("USER: q\nASSISTANT: a")]
        rw = _make_rewriter(
            history_docs=docs, llm_response=_json_resp(contextual="r", standalone="r")
        )
        session = StubSession(context_size_override=None)
        rw.rewrite(session)

        opts = rw.llmCaller.last_kwargs.get("options", {})
        assert opts["num_ctx"] == 8192


# ---------------------------------------------------------------------------
# Tests - prompt formatting
# ---------------------------------------------------------------------------


class TestPromptFormatting:
    def test_prompt_contains_previous_utterance_and_query(self):
        docs = [
            StubDoc("USER: what animals\nASSISTANT: cats and dogs"),
            StubDoc("USER: tell me more\nASSISTANT: they are pets"),
        ]
        rw = _make_rewriter(
            history_docs=docs, llm_response=_json_resp(contextual="r", standalone="r")
        )
        # max_history_turns=0 disables slicing
        session = StubSession(query="are they mammals", max_history_turns=0)
        rw.rewrite(session)

        prompt = rw.llmCaller.last_kwargs.get("prompt", "")
        assert "tell me more" in prompt  # previous_user_utterance from last turn
        assert "they are pets" in prompt  # rolling_topic_summary
        assert "cats and dogs" not in prompt
        assert "are they mammals" in prompt  # current_user_utterance

    def test_prompt_sliced_to_max_history_turns(self):
        docs = [
            StubDoc("USER: what animals\nASSISTANT: cats and dogs"),
            StubDoc("USER: tell me more\nASSISTANT: they are pets"),
        ]
        rw = _make_rewriter(
            history_docs=docs, llm_response=_json_resp(contextual="r", standalone="r")
        )
        session = StubSession(query="are they mammals", max_history_turns=1)
        rw.rewrite(session)

        prompt = rw.llmCaller.last_kwargs.get("prompt", "")
        # Only last turn
        assert "what animals" not in prompt
        assert "tell me more" in prompt
        assert "are they mammals" in prompt

    def test_info_log_shows_history_count(self):
        docs = [
            StubDoc("USER: t1\nASSISTANT: a1"),
            StubDoc("USER: t2\nASSISTANT: a2"),
            StubDoc("USER: t3\nASSISTANT: a3"),
        ]
        rw = _make_rewriter(
            history_docs=docs, llm_response=_json_resp(contextual="r", standalone="r")
        )
        session = StubSession(max_history_turns=0)
        rw.rewrite(session)

        assert any("3 history turns" in str(c) for c in _pretty_calls(rw))


# ---------------------------------------------------------------------------
# Tests - topic detection logic
# ---------------------------------------------------------------------------


class TestTopicDetection:
    def test_depends_false_no_pronoun_returns_original_query(self):
        # depends=False + no 3rd-person pronoun: the LLM standalone_rewrite is
        # discarded to prevent hallucinated entities; the original query is returned.
        docs = [StubDoc("USER: what animals\nASSISTANT: cats and dogs")]
        rw = _make_rewriter(
            history_docs=docs,
            llm_response=_json_resp(
                depends=False,
                confidence=0.1,
                contextual=None,
                standalone="standalone answer",
            ),
        )
        session = StubSession(query="what are mammals")
        assert rw.rewrite(session) == "what are mammals"

    def test_depends_true_returns_contextual_rewrite(self):
        docs = [StubDoc("USER: what animals\nASSISTANT: cats and dogs")]
        rw = _make_rewriter(
            history_docs=docs,
            llm_response=_json_resp(
                depends=True,
                confidence=0.9,
                contextual="Are cats and dogs mammals?",
                standalone="Are animals mammals?",
            ),
        )
        session = StubSession()
        assert rw.rewrite(session) == "Are cats and dogs mammals?"

    def test_low_confidence_returns_standalone(self):
        docs = [StubDoc("USER: what animals\nASSISTANT: cats and dogs")]
        rw = _make_rewriter(
            history_docs=docs,
            llm_response=_json_resp(
                depends=True,
                confidence=0.3,  # below threshold 0.5
                contextual="Are cats and dogs mammals?",
                standalone="standalone fallback",
            ),
        )
        session = StubSession()
        assert rw.rewrite(session) == "standalone fallback"

    def test_json_parse_failure_falls_back_to_original(self):
        docs = [StubDoc("USER: q\nASSISTANT: a")]
        rw = _make_rewriter(history_docs=docs, llm_response="not valid json at all")
        session = StubSession()
        result = rw.rewrite(session)
        assert result == "are they mammals"
        assert any("JSON parse failed" in str(c) for c in _pretty_calls(rw))

    def test_null_contextual_rewrite_falls_back_to_standalone(self):
        docs = [StubDoc("USER: what animals\nASSISTANT: cats and dogs")]
        rw = _make_rewriter(
            history_docs=docs,
            llm_response=_json_resp(
                depends=True,
                confidence=0.9,
                contextual=None,
                standalone="standalone fallback",
            ),
        )
        session = StubSession()
        assert rw.rewrite(session) == "standalone fallback"

    def test_logs_reasoning_and_referents(self):
        docs = [StubDoc("USER: what animals\nASSISTANT: cats and dogs")]
        rw = _make_rewriter(
            history_docs=docs,
            llm_response=_json_resp(
                depends=True,
                confidence=0.85,
                reasoning="query refers to previously listed animals",
                contextual="Are cats and dogs mammals?",
                standalone="Are animals mammals?",
                referents=["cats", "dogs"],
            ),
        )
        session = StubSession()
        rw.rewrite(session)

        all_msgs = str(_pretty_calls(rw))
        assert "depends=True" in all_msgs
        assert "0.85" in all_msgs
        assert "reasoning" in all_msgs
        assert "cats" in all_msgs

    def test_referents_saved_and_used_as_compact_summary_on_next_turn(self):
        """After turn 1 extracts referents, turn 2 should receive them as the
        rolling_topic_summary instead of the ASSISTANT prose block."""
        docs = [
            StubDoc(
                "USER: what animals\nASSISTANT: A very long prose answer about cats and dogs."
            )
        ]

        # Turn 1: LLM returns referents ["cats", "dogs"]
        rw = _make_rewriter(
            history_docs=docs,
            llm_response=_json_resp(
                depends=True,
                confidence=0.9,
                contextual="Are cats and dogs mammals?",
                standalone="Are animals mammals?",
                referents=["cats", "dogs"],
            ),
        )
        session = StubSession()
        rw.rewrite(session)

        # Session should now have referents saved
        assert session.last_topic_referents == ["cats", "dogs"]

        # Turn 2: reuse same session (referents now set); check prompt content
        rw2 = _make_rewriter(
            history_docs=docs,
            llm_response=_json_resp(contextual="r", standalone="r"),
        )
        rw2.rewrite(session)

        prompt = rw2.llmCaller.last_kwargs.get("prompt", "")
        assert "Key entities from previous turn: cats, dogs" in prompt
        assert "A very long prose answer" not in prompt

    def test_history_grounded_resolution_accepted(self):
        """Bee case: 'bee' in standalone is not in original query but IS in history.
        → true_hallucinations empty → rewrite accepted, NOT underspecified.

        Turn 1: 'do bees have stings?'
        Turn 2: 'can they fly?'   LLM standalone: 'can bees fly?'
        """
        docs = [StubDoc("USER: do bees have stings\nASSISTANT: Yes bees have stingers")]
        rw = _make_rewriter(
            history_docs=docs,
            llm_response=_json_resp(
                depends=False,
                confidence=1.0,
                contextual=None,
                standalone="can bees fly?",
                referents=[],
            ),
        )
        session = StubSession(query="can they fly?")
        result = rw.rewrite(session)

        assert result == "can bees fly?"
        assert session.rewrite_was_underspecified is False
        # Rewrite supported by history log emitted (I-level)
        info = [c for c, _ in _pretty_calls(rw) if c[0] == "I"]
        assert any("Standalone rewrite supported by history" in str(i) for i in info)

    def test_pronoun_dropped_without_entity_is_underspecified(self):
        """Hedgehog/RAM: LLM strips 'they' but adds no entity → underspecified.

        Turn 1: 'do hedgehogs hibernate?'
        Turn 2: 'do they have RAM?'   LLM standalone: 'do have RAM?'
        The pronoun was dropped but no referent was substituted → ask for clarification.
        """
        docs = [
            StubDoc(
                "USER: do hedgehogs hibernate\nASSISTANT: Yes hedgehogs hibernate in winter"
            )
        ]
        rw = _make_rewriter(
            history_docs=docs,
            llm_response=_json_resp(
                depends=False,
                confidence=1.0,
                contextual=None,
                standalone="do have RAM?",
                referents=[],
            ),
        )
        session = StubSession(query="do they have RAM?")
        rw.rewrite(session)

        assert session.rewrite_was_underspecified is True
        assert session.rewrite_underspecified_reason == (
            "the rewrite did not identify a referent for they"
        )

    def test_hedgehog_ram_pronoun_resolved_via_history_is_accepted(self):
        """Hedgehog/RAM: LLM correctly substitutes 'they' → 'hedgehogs'.
        'hedgehog' is in the history → no true hallucination → accepted.
        Retrieval proceeds (may return no results, but pronoun is resolved).
        """
        docs = [
            StubDoc(
                "USER: do hedgehogs hibernate\nASSISTANT: Yes hedgehogs hibernate in winter"
            )
        ]
        rw = _make_rewriter(
            history_docs=docs,
            llm_response=_json_resp(
                depends=False,
                confidence=1.0,
                contextual=None,
                standalone="do hedgehogs have RAM?",
                referents=[],
            ),
        )
        session = StubSession(query="do they have RAM?")
        result = rw.rewrite(session)

        assert result == "do hedgehogs have RAM?"
        assert session.rewrite_was_underspecified is False

    def test_true_hallucination_not_in_history_is_rejected(self):
        """LLM invents 'computers' — not in hedgehog/hibernation history → rejected."""
        docs = [
            StubDoc(
                "USER: do hedgehogs hibernate\nASSISTANT: Yes hedgehogs hibernate in winter"
            )
        ]
        rw = _make_rewriter(
            history_docs=docs,
            llm_response=_json_resp(
                depends=False,
                confidence=1.0,
                contextual=None,
                standalone="can computers fly?",
                referents=[],
            ),
        )
        session = StubSession(query="can they fly?")
        rw.rewrite(session)

        assert session.rewrite_was_underspecified is True
        warns = [c for c, _ in _pretty_calls(rw) if c[0] == "W"]
        assert any("Standalone rejected" in str(w) for w in warns)
        assert "computer" in session.rewrite_underspecified_reason
        assert "unsupported words" in session.rewrite_underspecified_reason
        assert (
            'proposed rewrite: "can computers fly?"'
            in session.rewrite_underspecified_reason
        )

    def test_referents_cleared_on_topic_switch(self):
        session = StubSession()
        session.last_topic_referents = ["cats", "dogs"]
        session.force_skip_rewrite = True

        rw = _make_rewriter(history_docs=[StubDoc("USER: q\nASSISTANT: a")])
        rw.rewrite(session)

        assert session.last_topic_referents is None

    def test_pronoun_substitution_disabled_preserves_original_pronoun_form(self):
        docs = [
            StubDoc("USER: what is blazingfast\nASSISTANT: blazingfast is an animal")
        ]
        rw = _make_rewriter(
            history_docs=docs,
            llm_response=_json_resp(
                depends=True,
                confidence=0.95,
                contextual="does blazingfast have spines",
                standalone="does blazingfast have spines",
                referents=["blazingfast"],
            ),
        )
        session = StubSession(query="does it have spines")
        session.enable_pronoun_substitution = False

        result = rw.rewrite(session)

        assert result == "does it have spines"
        assert session.rewrite_was_underspecified is False
        assert any("Pronoun substitution disabled" in str(c) for c in _pretty_calls(rw))


class TestGroundingCheck:
    """Post-hoc grounding check: reject standalone rewrites that invent entities
    when depends=False, referents=[], and the original query contains a pronoun."""

    def test_entity_invention_rejected_when_original_has_pronoun(self):
        """Standalone invents 'hedgehogs' — rejected because 'hedgehog' is NOT in history."""
        docs = [StubDoc("USER: what is the top speed\nASSISTANT: very fast")]
        rw = _make_rewriter(
            history_docs=docs,
            llm_response=_json_resp(
                depends=False,
                confidence=1.0,
                standalone="What are the RAM specifications of hedgehogs?",
                referents=[],
            ),
        )
        session = StubSession(query="What are its RAM specifications?")
        result = rw.rewrite(session)

        # Pronoun stripped, hallucinated entity not present
        assert "hedgehog" not in result.lower()
        assert "RAM" in result or "ram" in result.lower()

        # W-level rejection log emitted
        warns = [c for c, _ in _pretty_calls(rw) if c[0] == "W"]
        assert any("rewrite_context_score" in str(w) for w in warns)
        assert any("hedgehog" in str(w) for w in warns)

    def test_depends_false_no_pronoun_discards_standalone_rewrite(self):
        """No pronoun in original + depends=False: standalone_rewrite is discarded
        (it may contain hallucinated entities such as 'Igel')."""
        docs = [StubDoc("USER: what animal\nASSISTANT: hedgehogs")]
        rw = _make_rewriter(
            history_docs=docs,
            llm_response=_json_resp(
                depends=False,
                confidence=0.9,
                standalone="What animals are commonly kept as pets?",
                referents=[],
            ),
        )
        session = StubSession(query="Tell me about animals.")
        result = rw.rewrite(session)

        # Standalone discarded — original query returned unchanged
        assert result == "Tell me about animals."
        warns = [c for c, _ in _pretty_calls(rw) if c[0] == "W"]
        assert not any("rewrite_context_score" in str(w) for w in warns)

    def test_standalone_accepted_when_depends_true(self):
        """depends=True with referents — grounding check is skipped entirely."""
        docs = [StubDoc("USER: what animal\nASSISTANT: hedgehogs")]
        rw = _make_rewriter(
            history_docs=docs,
            llm_response=_json_resp(
                depends=True,
                confidence=0.9,
                contextual="What are hedgehog spines made of?",
                standalone="What are hedgehog spines made of?",
                referents=["hedgehogs"],
            ),
        )
        session = StubSession(query="What are its spines made of?")
        result = rw.rewrite(session)

        assert result == "What are hedgehog spines made of?"
        warns = [c for c, _ in _pretty_calls(rw) if c[0] == "W"]
        assert not any("rewrite_context_score" in str(w) for w in warns)

    def test_standalone_kept_when_no_invention_despite_pronoun(self):
        """Original has 'its', standalone introduces no new content words — rewrite
        is kept, but rewrite_was_underspecified is still set because the pronoun
        had no resolvable referent."""
        docs = [StubDoc("USER: what spec\nASSISTANT: speed")]
        rw = _make_rewriter(
            history_docs=docs,
            llm_response=_json_resp(
                depends=False,
                confidence=0.8,
                standalone="What are the specifications?",
                referents=[],
            ),
        )
        session = StubSession(query="What are its specifications?")
        result = rw.rewrite(session)

        assert result == "What are the specifications?"
        # No W log because no entity was invented
        warns = [c for c, _ in _pretty_calls(rw) if c[0] == "W"]
        assert not any("rewrite_context_score" in str(w) for w in warns)
        # Flag is set regardless — pronoun with no referent is always underspecified
        assert session.rewrite_was_underspecified is True


class TestUnderspecifiedFlag:
    """rewrite_was_underspecified is set when grounding check fires and rejects."""

    def test_flag_set_when_invention_rejected(self):
        docs = [StubDoc("USER: what is the top speed\nASSISTANT: very fast")]
        rw = _make_rewriter(
            history_docs=docs,
            llm_response=_json_resp(
                depends=False,
                confidence=1.0,
                standalone="What are the RAM specifications of hedgehogs?",
                referents=[],
            ),
        )
        session = StubSession(query="What are its RAM specifications?")
        rw.rewrite(session)
        assert session.rewrite_was_underspecified is True

    def test_flag_set_even_when_no_invention(self):
        """Pronoun + depends=False + referents=[] is underspecified even if rewrite is clean."""
        docs = [StubDoc("USER: what spec\nASSISTANT: speed")]
        rw = _make_rewriter(
            history_docs=docs,
            llm_response=_json_resp(
                depends=False,
                confidence=0.8,
                standalone="What are the specifications?",
                referents=[],
            ),
        )
        session = StubSession(query="Does it have spines?")
        rw.rewrite(session)
        assert session.rewrite_was_underspecified is True

    def test_flag_not_set_when_no_pronoun(self):
        docs = [StubDoc("USER: what animal\nASSISTANT: cats")]
        rw = _make_rewriter(
            history_docs=docs,
            llm_response=_json_resp(
                depends=False,
                confidence=0.9,
                standalone="What animals are kept as pets?",
                referents=[],
            ),
        )
        session = StubSession(query="Tell me about animals.")
        rw.rewrite(session)
        assert session.rewrite_was_underspecified is False

    def test_flag_reset_at_start_of_each_rewrite(self):
        """Flag from a prior turn must be cleared even if this turn has no pronoun."""
        docs = [StubDoc("USER: what\nASSISTANT: a")]
        rw = _make_rewriter(
            history_docs=docs,
            llm_response=_json_resp(
                depends=False, standalone="normal query", referents=[]
            ),
        )
        session = StubSession(query="what are mammals")
        session.rewrite_was_underspecified = True  # stale from previous turn
        session.rewrite_underspecified_reason = "stale reason"
        rw.rewrite(session)
        assert session.rewrite_was_underspecified is False
        assert session.rewrite_underspecified_reason == ""


# ---------------------------------------------------------------------------
# Malformed model payloads
# ---------------------------------------------------------------------------

_MALFORMED_FIELDS = [
    ("confidence", "high", "confidence"),
    ("confidence", 1.5, "confidence"),
    ("confidence", True, "confidence"),
    ("depends_on_previous_turn", "false", "depends_on_previous_turn"),
    ("contextual_rewrite", {"text": "cats"}, "contextual_rewrite"),
    ("standalone_rewrite", 42, "standalone_rewrite"),
    ("salient_referents", "cats", "salient_referents"),
    ("salient_referents", ["cats", 3], "salient_referents"),
    ("depends_on_previous_turn", None, "depends_on_previous_turn must not be null"),
    ("confidence", None, "confidence must not be null"),
    ("reasoning", None, "reasoning must not be null"),
    ("standalone_rewrite", None, "standalone_rewrite must not be null"),
    ("salient_referents", None, "salient_referents must not be null"),
    ("standalone_rewrite", "", "standalone_rewrite must not be blank"),
    ("standalone_rewrite", "   ", "standalone_rewrite must not be blank"),
]


def _malformed_resp(field: str, value: Any) -> str:
    data = json.loads(
        _json_resp(contextual="are cats mammals", standalone="are cats mammals")
    )
    data[field] = value
    return json.dumps(data)


@pytest.mark.parametrize(("field", "value", "named"), _MALFORMED_FIELDS)
def test_malformed_fields_reject_previous_answer_rewrite(field, value, named):
    rw = _make_rewriter(llm_response=_malformed_resp(field, value))
    session = StubSession(query="are they mammals")

    assert rw.rewrite(session, previous_answer="cats") == "are they mammals"
    assert session.rewrite_was_underspecified is True
    assert session.rewrite_failure_kind == "failed_rewrite"
    assert named in session.rewrite_underspecified_reason
    warns = [str(c) for c, _ in _pretty_calls(rw) if c[0] == "W"]
    assert any("invalid rewrite fields" in w for w in warns)


@pytest.mark.parametrize(("field", "value", "named"), _MALFORMED_FIELDS)
def test_malformed_fields_keep_original_query_on_history_path(field, value, named):
    rw = _make_rewriter(
        history_docs=[StubDoc("USER: what animal\nASSISTANT: cats")],
        llm_response=_malformed_resp(field, value),
    )
    session = StubSession(query="are they mammals")

    assert rw.rewrite(session) == "are they mammals"
    warns = [str(c) for c, _ in _pretty_calls(rw) if c[0] == "W"]
    assert any("Invalid rewrite fields" in w and named in w for w in warns)


def test_omitted_fields_use_defaults_and_contextual_may_be_null():
    fields = parse_rewrite_fields({"contextual_rewrite": None}, "are they mammals")

    assert fields == RewriteFields(
        depends=False,
        confidence=0.0,
        reasoning="",
        contextual=None,
        standalone="are they mammals",
        referents=[],
    )


@pytest.mark.parametrize("value", [float("nan"), float("inf"), -0.1])
def test_non_finite_or_negative_confidence_is_rejected(value):
    with pytest.raises(ValueError, match="confidence"):
        parse_rewrite_fields({"confidence": value}, "q")


# ---------------------------------------------------------------------------
# Locally bound pronouns in the standalone check (real spaCy)
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "query",
    ["Do hedgehogs clean their spines?", "Does the encoder support its own batching?"],
)
def test_locally_bound_possessive_is_not_an_unresolved_reference(query):
    import spacy

    rw = _make_rewriter(
        history_docs=[StubDoc("USER: what animal\nASSISTANT: hedgehogs")],
        llm_response=_json_resp(depends=False, contextual=None, standalone=query),
    )
    rw._nlp = spacy.load("en_core_web_sm")
    session = StubSession(query=query)

    assert rw.rewrite(session) == query
    assert session.rewrite_was_underspecified is False


def test_unbound_pronoun_without_referent_is_still_underspecified():
    import spacy

    query = "Does it have spines?"
    rw = _make_rewriter(
        history_docs=[StubDoc("USER: what animal\nASSISTANT: hedgehogs")],
        llm_response=_json_resp(depends=False, contextual=None, standalone=query),
    )
    rw._nlp = spacy.load("en_core_web_sm")
    session = StubSession(query=query)

    rw.rewrite(session)

    assert session.rewrite_was_underspecified is True
    assert session.rewrite_failure_kind == "missing_referent"


# ---------------------------------------------------------------------------
# Shared rewrite gating and failure state
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("mode", "setting", "default", "expected"),
    [
        ("off", True, True, False),
        (None, False, True, False),
        (None, True, False, True),
        ("salient", None, False, True),
        (None, None, True, True),
        (None, None, False, False),
    ],
)
def test_rewrite_enabled_precedence(mode, setting, default, expected):
    from types import SimpleNamespace

    session = SimpleNamespace(
        active_query_rewrite_mode=mode, enable_query_rewrite=setting
    )

    assert rewrite_enabled(session, default_enabled=default) is expected


def test_rewrite_enabled_reads_default_only_when_needed():
    from types import SimpleNamespace

    def unavailable() -> bool:
        raise AssertionError("default must not be read")

    session = SimpleNamespace(
        active_query_rewrite_mode="salient", enable_query_rewrite=None
    )

    assert rewrite_enabled(session, default_enabled=unavailable) is True


def test_failure_state_snapshot_restores_previous_reason():
    from types import SimpleNamespace
    from Chat.Query.QueryRewriteMode import RewriteFailureState

    session = SimpleNamespace()
    mark_rewrite_failure(session, "first", "missing_referent")
    snapshot = RewriteFailureState.capture(session)
    mark_rewrite_failure(session, "second", "failed_rewrite")

    snapshot.restore(session)

    assert (
        session.rewrite_was_underspecified,
        session.rewrite_underspecified_reason,
        session.rewrite_failure_kind,
    ) == (True, "first", "missing_referent")
    clear_rewrite_failure(session)
    assert RewriteFailureState.capture(session) == RewriteFailureState(False, "", "")
