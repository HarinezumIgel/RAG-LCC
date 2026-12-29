"""Interactive metadata filter picker for RAGChat.

Reads the active ChromaDB collection's chunk metadata, aggregates the
available fields and their distinct values, and lets the user pick a field
and its value. The result is a ``{field: value}`` dict stored on the
session and applied as an extra ChromaDB ``where`` condition during retrieval.
"""

import os
from typing import Any

from InquirerPy import inquirer as _inquirer  # type: ignore[attr-defined]
from InquirerPy.base.control import Choice  # type: ignore[attr-defined]

inquirer: Any = _inquirer

from Commons.SingletonMixin import SingletonMixin
from Config.Config import Config
from Gui.Picker import FilterRemoved, PickerCancelled, pick_value
from Gui.PrettyWriter import PrettyWriter
from Helpers.ChromaDBHelper import ChromaDBHelper
from Helpers.FilterConditions import (check_value, is_comparable,
                                      split_conditions)

# Pipeline/internal metadata fields that must not be offered as filters.
_EXCLUDED_KEYS: frozenset[str] = frozenset(
    {
        "MyChunk",
        "FileHash",
        # FileName/FilePath are covered by the dedicated file/path filter;
        # offering them here would be redundant.
        "FileName",
        "FilePath",
        "chunk_id",
        "id",
        "retriever_sources",
        "chroma_score",
        "chroma_sim",
        "dist",
        "rerank_score",
        "raw_rerank_score",
        "rrf_score",
        "bm25_score",
        "graph_score",
        "regex_score",
        "regex_verb_hits",
        "regex_noun_hits",
        "regex_match_mode",
        "regex_verb_matches",
        "regex_noun_matches",
        "position",
        "ImageBottom",
        "ImageTop",
        "ImageX0",
        "ImageX1",
        "ImageLine",
        "HeadingPath",
        "snippet",
    }
)

# Max chunks sampled when aggregating available metadata values.
_SAMPLE_LIMIT: int = 5000
# Sentinel returned by the value picker when the user wants to type a value.
_CUSTOM = "\0__custom__\0"
# Returned by the field picker when the user wants to drop all filters.
_REMOVE_ALL = "\0__remove_all__\0"
_CONDITIONS: tuple[tuple[str, str], ...] = (
    ("=", "equal"),
    (">=", "this or more, from this date"),
    ("<=", "this or less, up to this date"),
    (">", "more, after this date"),
    ("<", "less, before this date"),
)
# Width of the values shown next to a field.
_PREVIEW_WIDTH: int = 60


def _ordered(values: set[str]) -> list[str]:
    """Sort numbers by value, before other texts."""
    return sorted(
        values, key=lambda v: (not v.isdecimal(), int(v) if v.isdecimal() else 0, v)
    )


def _preview(values: list[str], active: str | None) -> str:
    """Show the active filter, or as many values as fit."""
    if active is not None:
        return active if active[0] in "<>" else f"= {active}"
    text = ", ".join(values)
    if len(text) <= _PREVIEW_WIDTH:
        return text
    return f"{text[:_PREVIEW_WIDTH].rstrip(', ')}…  ({len(values)} value{'s' if len(values) > 1 else ''})"


class MetadataPicker(SingletonMixin):
    """Thread-safe singleton that drives the interactive metadata filter UI."""

    def __init__(self) -> None:
        if self._initialized:
            return
        self._initialized = True
        self.cfg: Config = Config()
        self.pretty: PrettyWriter = PrettyWriter()
        self.chromaDBHelper: ChromaDBHelper = ChromaDBHelper()

    def pick(
        self, collection_name: "str | None", current: dict[str, str]
    ) -> dict[str, str]:
        """Return the filters after picking one field and its value.

        The other *current* filters are kept, so entering ``metadata`` again
        combines several. Returning from the values leads back to the fields.
        """
        fields = self._collect_fields(collection_name)
        if not fields:
            print("⚠ No filterable metadata found in this collection.")
            return current

        width = max(map(len, fields))
        choices = [
            Choice(
                key,
                name=f"{key:<{width}}  {_preview(_ordered(values), current.get(key))}",
            )
            for key, values in sorted(fields.items())
        ]
        if current:
            choices.append(Choice(_REMOVE_ALL, name="Remove all filters"))
        # Without a default, the list would start on its return entry.
        key = next((name for name in current if name in fields), min(fields))
        while True:
            try:
                key = str(
                    pick_value(
                        inquirer,
                        message="Filter on which field?",
                        choices=choices,
                        default=key,
                    )
                )
            except PickerCancelled:
                return current
            if key == _REMOVE_ALL:
                return {}
            try:
                value = self._pick_value(key, _ordered(fields[key]), current.get(key))
            except FilterRemoved:
                return {name: kept for name, kept in current.items() if name != key}
            except PickerCancelled:
                continue
            if value:
                return {**current, key: value}

    def _pick_value(
        self, key: str, values: list[str], active: "str | None"
    ) -> "str | None":
        """Pick a value, for numbers and dates after its condition."""
        chosen, condition = active, "="
        comparable = all(map(is_comparable, values))
        if comparable:
            chosen, condition = self._pick_condition(key, active)
        typed = "⌨  type a value"
        if comparable:
            typed += (
                ", e.g. 500"
                if values[0].isdecimal()
                else ", e.g. 2026-01-31, 2026-01 or 2026"
            )
        picked: str = pick_value(
            inquirer,
            message=f"{key} {condition}",
            choices=[Choice(_CUSTOM, name=typed), *(Choice(v, name=v) for v in values)],
            default=chosen if chosen in values else _CUSTOM if chosen else values[0],
            removable=active is not None and not comparable,
        )
        if picked == _CUSTOM:
            picked = (
                inquirer.text(
                    message=f"{key} {condition}", default=chosen or ""
                ).execute()
                or ""
            )
            if not picked.strip():
                return None
        try:
            # A typed condition, such as ">=100 <=500", replaces the picked one.
            return check_value(
                picked
                if condition == "=" or picked.strip()[0] in "<>"
                else condition + picked
            )
        except ValueError as error:
            print(f"⚠ {error}")
            return None

    @staticmethod
    def _pick_condition(key: str, active: "str | None") -> "tuple[str | None, str]":
        """Return the active value without its condition, and the picked condition."""
        parts = split_conditions(active or "")
        current, value = parts[0] if len(parts) == 1 else ("=", active)
        condition: str = pick_value(
            inquirer,
            message=f"Condition for '{key}':",
            choices=[
                Choice(sign, name=f"{sign:<2}  {text}") for sign, text in _CONDITIONS
            ],
            default=current,
            removable=active is not None,
        )
        return value, condition

    def _collect_fields(self, collection_name: "str | None") -> dict[str, set[str]]:
        """Aggregate ``{field: {values}}`` from the collection's chunk metadata."""
        try:
            name, persist_dir = self.chromaDBHelper.change_chroma_collection(
                collection_name
            )
            if not persist_dir or not os.path.isdir(persist_dir):
                return {}
            _, collection = self.chromaDBHelper.get_chroma_client_and_collection(
                persist_dir, name
            )
            data = collection.get(include=["metadatas"], limit=_SAMPLE_LIMIT)
        except Exception as exc:
            self.pretty.write(
                "W", "MetadataPicker", f"Could not read collection metadata: {exc}"
            )
            return {}

        metadatas = data["metadatas"] or []
        fields: dict[str, set[str]] = {}
        for meta in metadatas:
            if not isinstance(meta, dict):
                continue
            for key, value in meta.items():
                if key in _EXCLUDED_KEYS or value is None:
                    continue
                text = str(value).strip()
                if text:
                    fields.setdefault(str(key), set()).add(text)
        return fields
