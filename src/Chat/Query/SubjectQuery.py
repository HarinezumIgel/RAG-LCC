"""Resolve an action-free retrieval subject without consulting raw chat turns."""

from __future__ import annotations

import re
from dataclasses import dataclass
from threading import RLock
from typing import Any

from Commons.Exceptions import QueryTranslationError
from Commons.SingletonMixin import SingletonMixin

_TECHNICAL_IDENTIFIER = re.compile(
    r"(?<![\w./\\-])[A-Za-z][A-Za-z0-9]*(?:-[A-Za-z][A-Za-z0-9]*){2,}"
    r"(?![\w/\\-]|\.[A-Za-z0-9])"
)


def technical_identifiers(text: str) -> list[re.Match[str]]:
    """Recognize letter-led, multi-segment identifiers containing a digit."""
    return [
        match
        for match in _TECHNICAL_IDENTIFIER.finditer(text)
        if any(char.isdigit() for char in match.group())
    ]


class SubjectQueryVocabulary(SingletonMixin):
    """Cache grammatical selector forms derived from contextual English seeds."""

    def __init__(self) -> None:
        with self._instance_lock:
            if self._initialized:
                return
            self._lock = RLock()
            self._selectors: dict[
                tuple[str, Any], tuple[frozenset[str], frozenset[str]]
            ] = {}
            self._warned_languages: set[str] = set()
            self._initialized = True

    def selectors(self, language: str, nlp: Any) -> frozenset[str]:
        if language == "en":
            return frozenset({"which"})
        key = (language, nlp)
        with self._lock:
            cached = self._selectors.get(key)
            if cached is not None:
                return cached[0]
            from Compliance.SharedHelpers import SharedHelpers

            shared = SharedHelpers()
            forms: set[str] = set()
            singular_forms: set[str] = set()
            plural_forms: set[str] = set()
            try:
                for seed in ("Which one?", "Which ones?"):
                    translated = shared.translate_query_text(seed, language, "en")
                    first = next(
                        (
                            token
                            for token in nlp(translated)
                            if not token.is_space and not token.is_punct
                        ),
                        None,
                    )
                    if first is None:
                        raise QueryTranslationError(
                            f"Selector translation for '{language}' contained no words"
                        )
                    forms.update(
                        value.casefold()
                        for value in (first.text, first.lemma_)
                        if value
                    )
                    number_forms = (
                        plural_forms if seed == "Which ones?" else singular_forms
                    )
                    number_forms.add(first.text.casefold())
            except QueryTranslationError as exc:
                if language not in self._warned_languages:
                    shared.pretty.write(
                        "W",
                        "SubjectQuery",
                        f"Selector translation unavailable for '{language}': {exc}. "
                        "Using grammatical reference checks without lexical fallback.",
                    )
                    self._warned_languages.add(language)
                return frozenset()
            result = frozenset(forms)
            self._selectors[key] = (result, frozenset(plural_forms - singular_forms))
            return result

    def is_plural_selector(self, token: Any, nlp: Any) -> bool:
        language = getattr(token, "lang_", "en")
        if not isinstance(language, str) or not language or language == "en":
            return False
        self.selectors(language, nlp)
        with self._lock:
            cached = self._selectors.get((language, nlp))
            return cached is not None and token.text.casefold() in cached[1]


@dataclass(frozen=True, slots=True)
class SubjectQueryAnalysis:
    """Context requirement and noun presence for an action-free subject."""

    needs_resolution: bool
    has_nouns: bool


def has_noun_antecedent(token: Any, tokens: Any) -> bool:
    """True when a noun earlier in the same query can bind *token*."""
    return any(
        other.i < token.i and other.pos_ in {"NOUN", "PROPN"} for other in tokens
    )


def has_explicit_reflexive_subject(token: Any, tokens: Any) -> bool:
    """Identify a reflexive linked to a noun subject in the same clause."""
    return "Yes" in token.morph.get("Reflex") and any(
        subject.pos_ in {"NOUN", "PROPN"}
        and subject.dep_ in {"sb", "nsubj", "nsubjpass"}
        and subject.head == token.head
        for subject in tokens
    )


def is_elliptical_selection_pronoun(
    token: Any, tokens: Any, *, nlp: Any = None
) -> bool:
    """Recognize an unbound selector, but not a question naming its group."""
    # "Which eat plants?" needs a group from context; "Which animals eat plants?"
    # names the group and is not an elliptical selection.
    if token.pos_ not in {"PRON", "DET", "PROPN", "NOUN"}:
        return False
    pron_types = token.morph.get("PronType")
    if pron_types and "Int" not in pron_types:
        return False
    # A determiner attached to a noun already identifies the group.
    if token.pos_ == "DET" and token.head.pos_ in {"NOUN", "PROPN"}:
        return False
    language = getattr(token, "lang_", "en")
    if not isinstance(language, str) or not language:
        language = "en"
    grammatical_selector = "Int" in pron_types and "Plur" in token.morph.get("Number")
    if not grammatical_selector:
        # Fall back to translated selector forms when morphology is insufficient.
        if language != "en" and nlp is None:
            return False
        selectors = SubjectQueryVocabulary().selectors(language, nlp)
        if (
            token.lemma_.casefold() not in selectors
            and token.text.casefold() not in selectors
        ):
            return False
    # An earlier noun can supply the selection group within the same query.
    has_antecedent = has_noun_antecedent(token, tokens)
    # Partitive groups already supply a slot; their pronouns are checked separately.
    has_explicit_group = any(child.pos_ == "ADP" for child in token.subtree)
    return not has_antecedent and not has_explicit_group


def _is_reference_marker(token: Any) -> bool:
    return (token.pos_ in {"DET", "ADV"} and "Dem" in token.morph.get("PronType")) or (
        token.pos_ == "ADV" and token.tag_ == "PROAV"
    )


def is_contextual_plural_pronoun(token: Any, tokens: Any) -> bool:
    """Identify group references such as "they", excluding local antecedents."""
    return (
        token.pos_ == "PRON"
        and "3" in token.morph.get("Person")
        and "Plur" in token.morph.get("Number")
        and "Yes" not in token.morph.get("Poss")
        and "Yes" not in token.morph.get("Reflex")
        and not has_noun_antecedent(token, tokens)
    )


def is_context_reference_pronoun(token: Any, tokens: Any, *, nlp: Any = None) -> bool:
    """Identify a pronoun or selector whose referent must come from context."""
    if is_elliptical_selection_pronoun(token, tokens, nlp=nlp):
        return True
    if token.pos_ != "PRON":
        return False
    if any(person in {"1", "2"} for person in token.morph.get("Person")):
        return False
    # Some pipelines expose interrogatives only through language-specific tags.
    if "Int" in token.morph.get("PronType") or token.tag_ in {"WP", "WP$", "WDT"}:
        return False
    # Reflexives such as German "sich" refer to an explicit clause subject.
    if has_explicit_reflexive_subject(token, tokens):
        return False
    return not has_noun_antecedent(token, tokens)


def is_unbound_third_person_reference(
    token: Any, tokens: Any, *, nlp: Any = None
) -> bool:
    """Identify third-person pronouns and selectors a rewrite must resolve.

    Possessives and reflexives bound within the query are self-contained:
    "Do hedgehogs clean their spines?" or "Does the encoder batch itself?".
    Other pronouns keep requiring a referent even after a noun, because
    "Do cats like it?" usually points back to the conversation.
    """
    if is_elliptical_selection_pronoun(token, tokens, nlp=nlp):
        return True
    if token.pos_ != "PRON" or "3" not in token.morph.get("Person"):
        return False
    morph = token.morph
    if (
        "Yes" in morph.get("Poss") or "Yes" in morph.get("Reflex")
    ) and has_noun_antecedent(token, tokens):
        return False
    return not has_explicit_reflexive_subject(token, tokens)


def is_subjectless_query(subject_query: str, nlp: Any) -> bool:
    """True for empty/stopword-only fragments, but not unresolved references."""
    return not any(
        not token.is_space
        and not token.is_punct
        and (
            not token.is_stop
            or token.pos_ in {"PRON", "PROPN", "VERB", "AUX", "ADP", "NUM"}
            or token.dep_ == "neg"
            or "Neg" in token.morph.get("Polarity")
            or _is_reference_marker(token)
        )
        for token in nlp(subject_query)
    )


def analyze_subject_query(subject_query: str, nlp: Any) -> SubjectQueryAnalysis:
    """Describe whether the subject needs context and contains domain nouns.

    "with examples" needs context and has nouns; "now" needs context but has
    no nouns. A standalone topic such as "compliance filters" needs no context.
    """
    doc = list(nlp(subject_query))
    tokens = [token for token in doc if not token.is_space and not token.is_punct]
    first = next((token for token in doc if not token.is_space), None)
    has_nouns = bool(technical_identifiers(subject_query)) or any(
        token.pos_ in {"NOUN", "PROPN"}
        and not is_elliptical_selection_pronoun(token, tokens, nlp=nlp)
        for token in tokens
    )

    references = any(
        is_context_reference_pronoun(token, tokens, nlp=nlp)
        or _is_reference_marker(token)
        for token in tokens
    )
    # A verbless, noun-bearing fragment such as "And on Linux?" or "What about
    # cats?" inherits its predicate from the prior topic.
    fragment = bool(
        first
        and has_nouns
        and not any(token.pos_ in {"VERB", "AUX"} for token in tokens)
        and (
            first.pos_ in {"CCONJ", "ADV", "ADP"}
            or (
                # "What/How about cats?": the interrogative modifies a
                # preposition, unlike the partitive "Which of the animals ...?".
                (
                    "Int" in first.morph.get("PronType")
                    or first.tag_ in {"WP", "WP$", "WDT", "WRB"}
                )
                and first.head is not first
                and first.head.pos_ == "ADP"
            )
        )
    )
    stopword_only = not has_nouns and all(token.is_stop for token in tokens)
    return SubjectQueryAnalysis(
        needs_resolution=references or fragment or stopword_only,
        has_nouns=has_nouns,
    )
