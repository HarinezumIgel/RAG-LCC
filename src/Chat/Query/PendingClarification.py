"""Persist an unambiguous user choice without adding synthetic history turns."""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from typing import TYPE_CHECKING, Any, cast

from Gui.Colors import BROWN
from Helpers.DebugHelper import DebugHelper

if TYPE_CHECKING:
    from Chat.ChatContext import ChatContext
    from Globals.Session import Session


@dataclass(frozen=True)
class PendingClarification:
    query: str
    reference: str
    start: int
    end: int
    candidates: list[str]
    file_tag: str
    language: str
    web_search: bool
    fetch_page_content: bool


@dataclass(frozen=True)
class ClarificationReply:
    resumed_query: str
    selected_referent: str
    original_reference: str
    original_query: str


class PendingClarificationStore:
    """Keep the pending question on the latest existing turn for this chat."""

    KEY = "pending_clarification"

    def __init__(self, context: ChatContext) -> None:
        """Bind the history store used to persist pending clarification state."""
        self.context = context

    def _debug(self, session: Session, message: str) -> None:
        """Write a pending-clarification diagnostic when debug output is enabled."""
        if DebugHelper.check_session(session, 2900):
            self.context.pretty.write("D", "QueryRewrite", message, color=BROWN)

    def _debug_pending(
        self, session: Session, pending: PendingClarification, operation: str
    ) -> None:
        """Log a pending clarification payload for high-level debugging."""
        if DebugHelper.check_session(session, 3000):
            self.context.pretty.write(
                "D",
                "QueryRewrite",
                f"PendingClarification {operation}:\n"
                + json.dumps(asdict(pending), ensure_ascii=False, indent=2),
                color=BROWN,
            )

    def _latest(
        self, session: Session, *, include_disabled: bool = False
    ) -> tuple[Any, str, dict[str, Any]] | None:
        """Locate the newest history entry for the current conversation."""
        if (
            not session.use_chat_context and not include_disabled
        ) or not self.context.conversation_id:
            return None
        collection = self.context._init_chat_collection(
            session
        )  # pyright: ignore[reportPrivateUsage]
        result = collection.get(
            where={
                "$and": [
                    {"conversation_id": self.context.conversation_id},
                    {"chat_name": session.chat_name},
                ]
            },
            include=["metadatas"],
        )
        ids = result.get("ids") or []
        metadata = result.get("metadatas") or []
        if len(ids) != len(metadata):
            raise ValueError("Chat history IDs and metadata are misaligned")
        if not ids:
            return None
        index = 0
        newest = -1
        for i, item in enumerate(metadata):
            turn: Any = (item or {}).get("turn_index")
            if type(turn) is not int:
                raise ValueError(f"Invalid turn index for chat history entry {ids[i]}")
            if turn > newest:
                newest, index = turn, i
        return collection, ids[index], dict(metadata[index] or {})

    def discard(self, session: Session) -> None:
        """Invalidate a pending question without using history to resolve a query."""
        latest = self._latest(session, include_disabled=True)
        if latest is not None:
            collection, entry_id, meta = latest
            if meta.get(self.KEY):
                collection.update(ids=[entry_id], metadatas=[{self.KEY: ""}])
                self._debug(
                    session,
                    "Pending clarification discarded: history or rewriting disabled.",
                )

    def save(self, session: Session) -> list[str]:
        """Persist a single unresolved referent choice on the latest history turn."""
        trace = session.referent_resolution
        if not isinstance(trace, dict) or trace.get("status") != "unresolved":
            return []
        decisions = trace.get("decisions")
        if not isinstance(decisions, list):
            return []
        unresolved = [
            cast(dict[str, Any], item)
            for item in cast(list[object], decisions)
            if isinstance(item, dict)
            and cast(dict[str, Any], item).get("selected_referent") is None
        ]
        if len(unresolved) != 1:
            return []
        decision = unresolved[0]
        candidates = decision.get("ambiguity_candidates")
        query = trace.get("original_query")
        reference, start, end = (
            decision.get("pronoun"),
            decision.get("start"),
            decision.get("end"),
        )
        if (
            not isinstance(candidates, list)
            or not isinstance(query, str)
            or any(
                not isinstance(item, str) or not item.strip()
                for item in cast(list[object], candidates)
            )
            or not isinstance(reference, str)
            or type(start) is not int
            or type(end) is not int
            or not 0 <= start < end <= len(query)
            or query[start:end] != reference
        ):
            raise ValueError("Invalid pending clarification trace")
        candidates = cast(list[str], candidates)
        if len(candidates) < 2:
            return []
        latest = self._latest(session)
        if latest is None:
            self._debug(
                session, "Pending clarification not saved: no previous history turn."
            )
            return []
        collection, entry_id, meta = latest
        pending = PendingClarification(
            query,
            reference,
            start,
            end,
            candidates,
            session.file_name or session.file_path or "",
            session.current_query_lang or "english",
            bool(session.web_search),
            bool(session.fetch_page_content),
        )
        # A previous turn from another scope must never acquire this pending question.
        if not self._scope_matches(pending, meta):
            self._debug(
                session,
                "Pending clarification not saved: latest history scope differs.",
            )
            return []
        collection.update(
            ids=[entry_id],
            metadatas=[{self.KEY: json.dumps(asdict(pending), ensure_ascii=False)}],
        )
        self._debug(
            session,
            f"Pending clarification saved: reference={reference!r}, candidates={candidates!r}.",
        )
        self._debug_pending(session, pending, "saved")
        return candidates

    @staticmethod
    def _scope_matches(pending: PendingClarification, meta: dict[str, Any]) -> bool:
        """Check that saved clarification state matches its history turn scope."""
        return (
            pending.file_tag == meta.get("file_tag")
            and pending.language == meta.get("query_lang")
            and pending.web_search == meta.get("subject_web_search")
            and pending.fetch_page_content == meta.get("subject_fetch_page_content")
        )

    def consume(self, session: Session, reply: str) -> ClarificationReply | None:
        """Consume a matching pending choice once and expand the original query."""
        latest = self._latest(session)
        if latest is None:
            return None
        collection, entry_id, meta = latest
        encoded = meta.get(self.KEY)
        if not encoded:
            return None
        # Consume exactly once, including when the user has started a different request.
        collection.update(ids=[entry_id], metadatas=[{self.KEY: ""}])
        try:
            if not isinstance(encoded, str):
                raise ValueError("pending clarification must be a JSON string")
            data: Any = json.loads(encoded)
            pending = PendingClarification(**data)
            if (
                not isinstance(data["query"], str)
                or not isinstance(data["reference"], str)
                or type(pending.start) is not int
                or type(pending.end) is not int
                or not 0 <= pending.start < pending.end <= len(pending.query)
                or pending.query[pending.start : pending.end] != pending.reference
                or not isinstance(data["candidates"], list)
                or any(
                    not isinstance(item, str) or not item for item in data["candidates"]
                )
                or not isinstance(data["file_tag"], str)
                or not isinstance(data["language"], str)
                or type(pending.web_search) is not bool
                or type(pending.fetch_page_content) is not bool
            ):
                raise ValueError("invalid pending clarification fields")
        except (json.JSONDecodeError, TypeError, ValueError) as exc:
            self.context.pretty.write(
                "W", "QueryRewrite", f"Invalid pending clarification: {exc}"
            )
            return None
        if not self._scope_matches(pending, meta) or (
            pending.file_tag != (session.file_name or session.file_path or "")
            or pending.language != (session.current_query_lang or "english")
            or pending.web_search != bool(session.web_search)
            or pending.fetch_page_content != bool(session.fetch_page_content)
        ):
            self._debug(
                session, "Pending clarification discarded: conversation scope changed."
            )
            return None
        self._debug_pending(session, pending, "loaded")
        choice = reply.strip().rstrip(".!?").strip().casefold()
        matches = [
            candidate
            for candidate in pending.candidates
            if choice in {candidate.casefold(), f"the {candidate.casefold()}"}
        ]
        if len(matches) != 1:
            self._debug(
                session,
                "Pending clarification discarded: reply did not select one candidate.",
            )
            return None
        selected = matches[0]
        expanded = (
            pending.query[: pending.start] + selected + pending.query[pending.end :]
        )
        self._debug(
            session,
            f"Pending clarification resolved: selected={selected!r}, query={expanded!r}.",
        )
        return ClarificationReply(expanded, selected, pending.reference, pending.query)
