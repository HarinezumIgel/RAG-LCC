"""Shared lexical checks for validating query rewrites against their sources."""

import re
from collections.abc import Iterable, Set
from typing import Any

# POS tags whose tokens qualify as content words for rewrite-context validation.
CONTENT_POS: frozenset[str] = frozenset({"NOUN", "PROPN", "VERB", "ADJ", "ADV"})


def word_pattern(text: str) -> str:
    """Return a regex matching *text* only at word boundaries."""
    return rf"(?<!\w){re.escape(text)}(?!\w)"


def contains_word(text: str, word: str) -> bool:
    """Case-insensitively test whether *word* occurs as a whole word in *text*."""
    return re.search(word_pattern(word), text, re.IGNORECASE) is not None


def lemma_terms(
    tokens: Iterable[Any], positions: Set[str], *, min_length: int = 0
) -> set[str]:
    """Return casefolded lemmas of tokens with the given POS and text length."""
    return {
        token.lemma_.casefold()
        for token in tokens
        if token.pos_ in positions and len(token.text) >= min_length
    }


def surface_forms(*docs: Iterable[Any]) -> set[str]:
    """Return casefolded text and lemma forms of all non-punctuation tokens."""
    return {
        form.casefold()
        for doc in docs
        for token in doc
        for form in (token.text, token.lemma_)
        if not token.is_punct
    }


def unsupported_terms(
    tokens: Iterable[Any],
    allowed: Set[str],
    positions: Set[str],
    *,
    min_length: int = 0,
) -> set[str]:
    """Return lemmas of content tokens whose text and lemma are both unsupported."""
    return {
        token.lemma_.casefold()
        for token in tokens
        if token.pos_ in positions
        and len(token.text) >= min_length
        and token.text.casefold() not in allowed
        and token.lemma_.casefold() not in allowed
    }
