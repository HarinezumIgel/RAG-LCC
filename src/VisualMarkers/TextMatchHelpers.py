"""Shared text matching for visual markers."""

from __future__ import annotations

import re
from collections.abc import Iterator

_MIN_PARA_TOKENS = 4
_MIN_FRAGMENT_LEN = 12
_PUNCT_RX = re.compile(r"[^\w\s]")


def para_matches(
    para_tokens: list[str],
    snippet_tokens: list[str],
    snippet_text: str,
) -> bool:
    """Match a paragraph within the snippet, or a snippet fragment within it."""
    if len(para_tokens) >= _MIN_PARA_TOKENS and _contains_sequence(
        snippet_tokens, para_tokens
    ):
        return True
    for frag in iter_fragments(snippet_text):
        frag_tokens = tokenize(frag)
        if frag_tokens and _contains_sequence(para_tokens, frag_tokens):
            return True
    return False


def _contains_sequence(haystack: list[str], needle: list[str]) -> bool:
    n = len(needle)
    if n == 0 or len(haystack) < n:
        return False
    for i in range(len(haystack) - n + 1):
        if haystack[i : i + n] == needle:
            return True
    return False


def tokenize(text: str) -> list[str]:
    """Lower-case, replace punctuation with spaces, and split into tokens."""
    return _PUNCT_RX.sub(" ", text.lower()).split()


def iter_fragments(text: str) -> Iterator[str]:
    """Yield distinct substantial lines, followed by sentence fragments."""
    seen: set[str] = set()
    for line in text.splitlines():
        stripped = line.strip()
        if len(stripped) >= _MIN_FRAGMENT_LEN and stripped not in seen:
            seen.add(stripped)
            yield stripped
    for sent in re.split(r"(?<=[\.\!\?])\s+", text):
        stripped = sent.strip()
        if len(stripped) >= _MIN_FRAGMENT_LEN and stripped not in seen:
            seen.add(stripped)
            yield stripped
