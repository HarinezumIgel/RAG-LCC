"""Focused tests for action-free subject resolution."""

from unittest.mock import Mock
from types import SimpleNamespace
from typing import Any, Callable

import pytest
import spacy

from Chat.Query.SubjectQuery import (
    SubjectQueryAnalysis,
    SubjectQueryVocabulary,
    analyze_subject_query,
    is_subjectless_query,
    is_unbound_third_person_reference,
    technical_identifiers,
)
from Chat.Query.QueryNormalizer import QueryNormalizer
from Commons.Exceptions import QueryTranslationError


def resolve_subject_query(
    subject_query: str,
    previous_topic: str | None,
    nlp: Any,
    rewrite: Callable[[str, str], str],
    *,
    analysis: SubjectQueryAnalysis | None = None,
) -> tuple[str, bool]:
    """Test helper for subject resolution and direct-swap eligibility."""
    subject_analysis = (
        analysis if analysis is not None else analyze_subject_query(subject_query, nlp)
    )
    if not subject_analysis.needs_resolution:
        return subject_query, False
    if not subject_analysis.has_nouns and previous_topic:
        return previous_topic, True
    if previous_topic:
        return rewrite(subject_query, previous_topic), False
    return subject_query, False


@pytest.fixture
def selector_translations(monkeypatch):
    translations = {
        "de": ("Welche?", "Welche?"),
        "fr": ("Lequel ?", "Lesquels ?"),
        "es": ("¿Cuál?", "¿Cuáles?"),
        "it": ("Quale?", "Quali?"),
    }
    shared = SimpleNamespace(
        translate_query_text=Mock(
            side_effect=lambda seed, language, _source: translations[language][
                0 if seed == "Which one?" else 1
            ]
        ),
        pretty=Mock(),
    )
    SubjectQueryVocabulary._reset()
    monkeypatch.setattr("Compliance.SharedHelpers.SharedHelpers", lambda: shared)
    yield shared
    SubjectQueryVocabulary._reset()


@pytest.fixture(scope="module")
def english_nlp():
    pytest.importorskip("en_core_web_sm")
    return spacy.load("en_core_web_sm")


@pytest.fixture(scope="module")
def german_nlp():
    pytest.importorskip("de_core_news_sm")
    return spacy.load("de_core_news_sm")


def test_standalone_and_action_followup_skip_rewriter(english_nlp):
    rewrite = Mock()
    subject = "compliance filters"
    assert resolve_subject_query(subject, None, english_nlp, rewrite) == (
        subject,
        False,
    )
    assert resolve_subject_query("of it", subject, english_nlp, rewrite) == (
        subject,
        True,
    )
    rewrite.assert_not_called()


def test_hyphenated_device_identifier_is_a_standalone_subject(english_nlp):
    query = "tell me about manual-dut2-pro"
    assert analyze_subject_query(query, english_nlp) == SubjectQueryAnalysis(
        needs_resolution=False, has_nouns=True
    )


@pytest.mark.parametrize(
    "text",
    [
        "well-known",
        "state-of-the-art",
        "2-year-old",
        "v1-2-3",
        "192.168.1.2",
        "manual-dut2-pro.pdf",
        r"C:\devices\manual-dut2-pro",
        "https://example.test/manual-dut2-pro",
    ],
)
def test_identifier_helper_does_not_match_ordinary_words_or_path_fragments(text):
    assert technical_identifiers(text) == []


def test_identifier_helper_preserves_literal_and_offsets():
    text = "Tell me about `Manual-dut2-Pro`."
    (match,) = technical_identifiers(text)
    assert match.group() == "Manual-dut2-Pro"
    assert text[match.start() : match.end()] == "Manual-dut2-Pro"


def test_mixed_subject_rewrites_only_with_previous_subject(english_nlp):
    rewrite = Mock(
        return_value="how do compliance filters affect the fallback penalty?"
    )
    current = "how does it affect the fallback penalty?"
    result = resolve_subject_query(current, "compliance filters", english_nlp, rewrite)
    assert result == ("how do compliance filters affect the fallback penalty?", False)
    rewrite.assert_called_once_with(current, "compliance filters")


def test_missing_history_and_ellipsis(english_nlp):
    rewrite = Mock(return_value="Linux compliance filters")
    assert resolve_subject_query("of it", None, english_nlp, rewrite) == (
        "of it",
        False,
    )
    rewrite.assert_not_called()
    assert analyze_subject_query("And on Linux?", english_nlp) == SubjectQueryAnalysis(
        needs_resolution=True, has_nouns=True
    )
    assert analyze_subject_query(
        ", and on Linux?", english_nlp
    ) == SubjectQueryAnalysis(needs_resolution=False, has_nouns=True)
    assert resolve_subject_query(
        "And on Linux?", "compliance filters", english_nlp, rewrite
    ) == ("Linux compliance filters", False)
    rewrite.assert_called_once_with("And on Linux?", "compliance filters")


def test_german_pronominal_adverbs_and_mixed_subject(german_nlp):
    rewrite = Mock(
        return_value="Wie wirken sich Compliance-Filter auf den Fallback aus?"
    )
    for subject in ("davon", "daraus", "dazu"):
        assert resolve_subject_query(
            subject, "Compliance-Filter", german_nlp, rewrite
        ) == ("Compliance-Filter", True)
    rewrite.assert_not_called()
    current = "Wie wirkt sich das auf den Fallback aus?"
    assert resolve_subject_query(current, "Compliance-Filter", german_nlp, rewrite) == (
        "Wie wirken sich Compliance-Filter auf den Fallback aus?",
        False,
    )
    rewrite.assert_called_once_with(current, "Compliance-Filter")
    assert analyze_subject_query(
        "Auch unter Linux?", german_nlp
    ) == SubjectQueryAnalysis(needs_resolution=True, has_nouns=True)


def test_german_subject_is_analyzed_before_translation(english_nlp, german_nlp):
    rewriter = Mock()
    rewriter.enabled = True
    rewriter._nlp_for_session.side_effect = lambda _session, language=None: (
        german_nlp if language == "german" else english_nlp
    )
    rewriter.rewrite.return_value = "compliance filters"
    session: Any = SimpleNamespace(
        query="in addition",
        user_language="german",
        use_chat_context=True,
        force_skip_rewrite=False,
        enable_query_rewrite=True,
        enable_pronoun_substitution=True,
        keyword_action_split=SimpleNamespace(subject_query="daraus"),
    )
    host: Any = SimpleNamespace(
        promptRewrite=rewriter,
        chatContext=SimpleNamespace(
            fetch_previous_answer=Mock(return_value="compliance filters")
        ),
        _fileUtils=SimpleNamespace(get_user_text_language=Mock(return_value="english")),
        _drain_lang_detection_confidence_events=Mock(),
    )

    language, changed = QueryNormalizer._rewrite_subject_query(
        host, session, "in addition"
    )

    assert session.query == "compliance filters"
    assert (language, changed) == ("english", True)
    rewriter.rewrite.assert_called_once_with(
        session, previous_answer="compliance filters"
    )


def test_failed_rewrite_is_marked_underspecified(english_nlp):
    current = "how does it affect the fallback penalty?"
    rewriter = Mock()
    rewriter.enabled = True
    rewriter._nlp_for_session.return_value = english_nlp
    rewriter.rewrite.return_value = current
    session: Any = SimpleNamespace(
        query=current,
        user_language="english",
        use_chat_context=True,
        force_skip_rewrite=False,
        enable_query_rewrite=True,
        enable_pronoun_substitution=True,
        keyword_action_split=SimpleNamespace(subject_query=current),
    )
    host: Any = SimpleNamespace(
        promptRewrite=rewriter,
        chatContext=SimpleNamespace(
            fetch_previous_answer=Mock(return_value="compliance filters")
        ),
        _fileUtils=SimpleNamespace(get_user_text_language=Mock(return_value="english")),
        _drain_lang_detection_confidence_events=Mock(),
    )

    QueryNormalizer._rewrite_subject_query(host, session, current)

    assert session.query == current
    assert session.rewrite_was_underspecified
    rewriter.rewrite.assert_called_once_with(
        session, previous_answer="compliance filters"
    )


@pytest.mark.parametrize(
    ("query", "expected"),
    [
        ("What do hedgehogs eat?", (False, True)),
        ("What do they eat?", (True, False)),
        ("which eat plants", (True, True)),
        ("Which are mammals?", (True, True)),
        ("Which animals eat plants?", (False, True)),
        ("Which of the animals eat plants?", (False, True)),
        ("What are these?", (True, False)),
        ("Can you list hedgehogs?", (False, True)),
        ("I want a list of animals.", (False, True)),
        (
            "From cats, hedgehogs, lions, and apes, tell which are mammals. Create a table.",
            (False, True),
        ),
        ("Tell which of them are mammals.", (True, True)),
        ("what about cats?", (True, True)),
        ("How about cats?", (True, True)),
        ("What do cats eat?", (False, True)),
    ],
)
def test_interrogative_pronouns_are_not_anaphora(english_nlp, query, expected):
    assert analyze_subject_query(query, english_nlp) == SubjectQueryAnalysis(
        needs_resolution=expected[0], has_nouns=expected[1]
    )


def test_german_interrogative_and_reflexive_pronouns_are_not_anaphora(german_nlp):
    assert analyze_subject_query("Was essen Igel?", german_nlp) == SubjectQueryAnalysis(
        needs_resolution=False, has_nouns=True
    )
    assert analyze_subject_query("Was essen sie?", german_nlp) == SubjectQueryAnalysis(
        needs_resolution=True, has_nouns=False
    )
    resolved = "Wie wirken sich Compliance-Filter auf den Fallback aus?"
    assert analyze_subject_query(resolved, german_nlp) == SubjectQueryAnalysis(
        needs_resolution=False, has_nouns=True
    )
    from Chat.RetrievalGate import RetrievalGate

    gate = RetrievalGate(
        cfg=Mock(get=Mock(return_value=[])), pretty=Mock(), nlp=german_nlp
    )
    session: Any = SimpleNamespace(query=resolved, rewrite_was_underspecified=False)
    assert gate.check_pronouns_resolved(session) is False


@pytest.mark.parametrize(
    ("current", "previous", "resolved", "called"),
    [
        ("What do hedgehogs eat?", None, "What do hedgehogs eat?", False),
        ("What do they eat?", "Hedgehogs.", "What do hedgehogs eat?", True),
        (
            "What do they eat in winter?",
            "hedgehogs",
            "What do hedgehogs eat in winter?",
            True,
        ),
        (
            "From them, tell which are mammals. Create a table.",
            "Cats, hedgehogs, lions, and apes.",
            "From cats, hedgehogs, lions, and apes, tell which are mammals. Create a table.",
            True,
        ),
        (
            "From cats, hedgehogs, lions, and apes, tell which are mammals. Create a table.",
            None,
            "From cats, hedgehogs, lions, and apes, tell which are mammals. Create a table.",
            False,
        ),
    ],
)
def test_resolved_questions_pass_retrieval_gate(
    english_nlp, current, previous, resolved, called
):
    from Chat.RetrievalGate import RetrievalGate

    rewriter = Mock()
    rewriter.enabled = True
    rewriter._nlp_for_session.return_value = english_nlp
    rewriter.rewrite.return_value = resolved
    session: Any = SimpleNamespace(
        query=current,
        user_language="english",
        use_chat_context=True,
        force_skip_rewrite=False,
        enable_query_rewrite=True,
        enable_pronoun_substitution=True,
        rewrite_was_underspecified=False,
        keyword_action_split=SimpleNamespace(subject_query=current),
    )
    host: Any = SimpleNamespace(
        promptRewrite=rewriter,
        chatContext=SimpleNamespace(fetch_previous_answer=Mock(return_value=previous)),
        _fileUtils=SimpleNamespace(get_user_text_language=Mock(return_value="english")),
        _drain_lang_detection_confidence_events=Mock(),
    )

    QueryNormalizer._rewrite_subject_query(host, session, current)

    assert session.query == resolved
    assert session.rewrite_was_underspecified is False
    gate = RetrievalGate(
        cfg=Mock(get=Mock(return_value=[])), pretty=Mock(), nlp=english_nlp
    )
    assert gate.check_pronouns_resolved(session) is False
    assert rewriter.rewrite.called is called


def test_unresolved_question_without_history_remains_blocked(english_nlp):
    from Chat.RetrievalGate import RetrievalGate

    current = "What do they eat?"
    rewriter = Mock()
    rewriter.enabled = True
    rewriter._nlp_for_session.return_value = english_nlp
    session: Any = SimpleNamespace(
        query=current,
        user_language="english",
        use_chat_context=True,
        force_skip_rewrite=False,
        enable_query_rewrite=True,
        enable_pronoun_substitution=True,
        rewrite_was_underspecified=False,
        keyword_action_split=SimpleNamespace(subject_query=current),
    )
    host: Any = SimpleNamespace(
        promptRewrite=rewriter,
        chatContext=SimpleNamespace(
            fetch_previous_answer=Mock(return_value=None),
            fetch_previous_subject=Mock(return_value="old subject"),
        ),
        _fileUtils=SimpleNamespace(get_user_text_language=Mock(return_value="english")),
        _drain_lang_detection_confidence_events=Mock(),
    )

    QueryNormalizer._rewrite_subject_query(host, session, current)

    gate = RetrievalGate(
        cfg=Mock(get=Mock(return_value=[])), pretty=Mock(), nlp=english_nlp
    )
    assert gate.check_pronouns_resolved(session) is True
    assert session.rewrite_was_underspecified
    rewriter.rewrite.assert_not_called()
    host.chatContext.fetch_previous_subject.assert_not_called()


@pytest.mark.parametrize(
    "query,expected",
    [
        ("", (True, False)),
        ("now", (True, False)),
        ("also", (True, False)),
        ("with examples", (True, True)),
        ("in detail", (True, True)),
        ("compliance filters", (False, True)),
        ("encoder", (False, True)),
    ],
)
def test_subjectless_and_modifier_fragments_are_not_standalone(
    english_nlp, query, expected
):
    assert analyze_subject_query(query, english_nlp) == SubjectQueryAnalysis(
        needs_resolution=expected[0], has_nouns=expected[1]
    )


@pytest.mark.parametrize(
    "query,expected",
    [
        ("mit Beispielen", (True, True)),
        ("Compliance-Filter", (False, True)),
    ],
)
def test_german_modifier_does_not_replace_valid_topics(german_nlp, query, expected):
    assert analyze_subject_query(query, german_nlp) == SubjectQueryAnalysis(
        needs_resolution=expected[0], has_nouns=expected[1]
    )


def test_pronoun_is_not_treated_as_an_empty_subject(english_nlp):
    assert not is_subjectless_query("it", english_nlp)
    assert not is_subjectless_query("they", english_nlp)
    assert not is_subjectless_query("not", english_nlp)
    assert not is_subjectless_query("without", english_nlp)
    assert analyze_subject_query(
        "Can bees fly and how long can they fly?", english_nlp
    ) == SubjectQueryAnalysis(needs_resolution=False, has_nouns=True)


@pytest.mark.parametrize(
    "query,expected,rewrites",
    [
        ("now", "compliance filters", False),
        ("with examples", "compliance filters with examples", True),
    ],
)
def test_fragments_use_previous_subject_not_previous_answer(
    english_nlp, query, expected, rewrites
):
    rewriter = Mock()
    rewriter.enabled = True
    rewriter._nlp_for_session.return_value = english_nlp
    rewriter.rewrite.return_value = expected
    session: Any = SimpleNamespace(
        query=query,
        user_language="english",
        use_chat_context=True,
        force_skip_rewrite=False,
        enable_query_rewrite=True,
        enable_pronoun_substitution=True,
        rewrite_was_underspecified=False,
        keyword_action_split=SimpleNamespace(subject_query=query),
    )
    host: Any = SimpleNamespace(
        promptRewrite=rewriter,
        chatContext=SimpleNamespace(
            fetch_previous_subject=Mock(return_value="compliance filters"),
            fetch_previous_answer=Mock(),
        ),
        _fileUtils=SimpleNamespace(get_user_text_language=Mock(return_value="english")),
        _drain_lang_detection_confidence_events=Mock(),
    )
    QueryNormalizer._rewrite_subject_query(host, session, query)
    assert session.query == expected
    assert not session.rewrite_was_underspecified
    host.chatContext.fetch_previous_answer.assert_not_called()
    if rewrites:
        rewriter.rewrite.assert_called_once_with(
            session, previous_topic="compliance filters"
        )
    else:
        rewriter.rewrite.assert_not_called()


@pytest.mark.parametrize(
    ("model", "reference", "standalone", "selection", "named_group"),
    [
        (
            "de_core_news_sm",
            "Wie viele Beine haben diese Tiere?",
            "Was fressen Igel?",
            "Welche fressen Pflanzen?",
            "Welche Tiere fressen Pflanzen?",
        ),
        (
            "fr_core_news_sm",
            "Combien de pattes ont ces animaux ?",
            "Que mangent les animaux ?",
            "Lesquels mangent des plantes ?",
            "Quels animaux mangent des plantes ?",
        ),
        (
            "es_core_news_sm",
            "Cuántas patas tienen estos animales?",
            "Qué comen los animales?",
            "Cuáles comen plantas?",
            "Qué animales comen plantas?",
        ),
        (
            "it_core_news_sm",
            "Quante zampe hanno questi animali?",
            "Cosa mangiano gli animali?",
            "Quali mangiano piante?",
            "Quali animali mangiano piante?",
        ),
    ],
)
def test_multilingual_reference_and_selection_checks(
    selector_translations, model, reference, standalone, selection, named_group
):
    pytest.importorskip(model)
    nlp = spacy.load(model)
    for query, dependent in (
        (reference, True),
        (standalone, False),
        (selection, True),
        (named_group, False),
    ):
        assert analyze_subject_query(query, nlp).needs_resolution is dependent, query
    assert not is_subjectless_query(reference, nlp)


def test_selector_vocabulary_is_cached_without_cross_language_leakage(
    selector_translations,
):
    french, spanish = spacy.blank("fr"), spacy.blank("es")
    first = SubjectQueryVocabulary().selectors("fr", french)
    assert SubjectQueryVocabulary().selectors("fr", french) is first
    assert selector_translations.translate_query_text.call_count == 2
    other = SubjectQueryVocabulary().selectors("es", spanish)
    assert "lesquels" in first and "cuáles" not in first
    assert "cuáles" in other and "lesquels" not in other
    assert selector_translations.translate_query_text.call_count == 4
    SubjectQueryVocabulary().selectors("fr", spacy.blank("fr"))
    assert selector_translations.translate_query_text.call_count == 6


def test_failed_selector_translation_warns_and_can_recover(selector_translations):
    french = spacy.blank("fr")
    selector_translations.translate_query_text.side_effect = QueryTranslationError(
        "No Argos translation pair en->fr installed"
    )
    for _ in range(2):
        assert not SubjectQueryVocabulary().selectors("fr", french)
    assert selector_translations.pretty.write.call_count == 1
    assert (
        "without lexical fallback"
        in selector_translations.pretty.write.call_args.args[2]
    )
    selector_translations.translate_query_text.side_effect = ("Lequel ?", "Lesquels ?")
    assert "lesquels" in SubjectQueryVocabulary().selectors("fr", french)


@pytest.mark.parametrize(
    ("query", "expected"),
    [
        ("Do hedgehogs clean their spines?", set()),
        ("Does the encoder support its own batching?", set()),
        ("Do they clean their spines?", {"they", "their"}),
        ("Does it have spines?", {"it"}),
        ("Do cats like it?", {"it"}),
        ("Which eat plants?", {"which"}),
    ],
)
def test_unbound_reference_ignores_only_locally_bound_possessives(
    english_nlp, query, expected
):
    doc = english_nlp(query)

    assert {
        token.text.casefold()
        for token in doc
        if is_unbound_third_person_reference(token, doc, nlp=english_nlp)
    } == expected
