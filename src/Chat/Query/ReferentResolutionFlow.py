"""Coordinate history, resolution, guarded fallback, and diagnostics for one turn."""

from __future__ import annotations

import json
import re
from typing import TYPE_CHECKING, Any

from Chat.ChatContext import ChatContext, fetch_rewrite_history
from Chat.Query.ChatHistoryMetadata import ChatHistoryMetadata
from Chat.Query.QueryRewriteMode import (can_use_rewrite_history,
                                         mark_rewrite_failure)
from Chat.Query.ReferentResolver import (Mention, ReferentDecision,
                                         ReferentResolution, ReferentResolver,
                                         ReferentSource, close_candidates)
from Chat.Query.RewriteGrounding import lemma_terms, word_pattern
from Chat.Query.SubjectQuery import analyze_subject_query
from Globals.Session import Session
from Gui.Colors import BROWN
from Helpers.DebugHelper import DebugHelper

if TYPE_CHECKING:
    from Chat.Query.PromptRewrite import PromptRewrite
    from Gui.PrettyWriter import PrettyWriter
    from Helpers.ConfidenceLogger import ConfidenceLogger


class ReferentResolutionFlow:
    """Run reference resolution for one query without retaining state between turns."""

    def __init__(
        self,
        session: Session,
        query: str,
        context: ChatContext,
        rewriter: PromptRewrite,
        pretty: PrettyWriter,
        confidence_logger: ConfidenceLogger,
    ) -> None:
        self.session = session
        self.query = query
        self.context = context
        self.rewriter = rewriter
        self.pretty = pretty
        self.confidence_logger = confidence_logger
        # References must be analyzed in the user's language before translation.
        self.nlp: Any = (
            rewriter._nlp_for_session(  # pyright: ignore[reportPrivateUsage]
                session, language=session.user_language
            )
        )
        self.can_use_history = can_use_rewrite_history(
            session, default_enabled=lambda: rewriter.enabled
        )
        self.history: list[ReferentSource] = []
        self.cached_mentions: dict[tuple[str, int], list[Mention]] = {}
        self.cached_turns: list[int] = []
        self.skipped_history: list[int] = []
        self.latest_annotations: ChatHistoryMetadata | None = None
        self.resolution: ReferentResolution
        self.trace: dict[str, Any]
        self.unresolved: list[ReferentDecision] = []
        self.ambiguous = False

    def resolve(self) -> str:
        """Prepare scoped history, resolve, validate fallback, then log the outcome."""
        # Restrict history to this conversation's scope and validate cached mentions.
        self._collect_history()
        # Score references and record unresolved candidates for clarification.
        self._resolve_deterministically()
        # Attempt an LLM rewrite only when enabled, and reject unsafe changes.
        expanded_query, fallback = self._run_fallback()
        # Keep the structured trace and the debug summary in sync.
        self._log_outcome(expanded_query, fallback)
        return expanded_query

    def _collect_history(self) -> None:
        """Load compatible turns and reuse only source-validated annotations."""
        if not self.can_use_history:
            if DebugHelper.check_session(self.session, 3010):
                self.pretty.write(
                    "D",
                    "ChatHistoryMetadata",
                    "Chat history not fetched: history or reference resolution is disabled.",
                    color=BROWN,
                )
            return
        session = self.session
        # ChatContext applies conversation, chat name, file and language
        # filters; the rewrite window further limits the turns we inspect.
        docs = fetch_rewrite_history(self.context, session)
        if not docs and DebugHelper.check_session(session, 3010):
            self.pretty.write(
                "D",
                "ChatHistoryMetadata",
                "Chat history is empty in the current scope and rewrite window.",
                color=BROWN,
            )
        corroborating_words: set[str] = set()
        for doc in docs:
            turn = doc.metadata.get("turn_index")
            if not isinstance(turn, int) or isinstance(turn, bool):
                raise ValueError("Invalid turn index in referent-resolution history")
            if DebugHelper.check_session(session, 3010):
                metadata = dict(doc.metadata)
                encoded = metadata.get("conversation_metadata")
                if isinstance(encoded, str):
                    try:
                        metadata["conversation_metadata"] = json.loads(encoded)
                    except (ValueError, RecursionError) as exc:
                        metadata["conversation_metadata_json_error"] = str(exc)
                self.pretty.write(
                    "D",
                    "ChatHistoryMetadata",
                    f"Scoped chat history turn {turn} (before resolver filtering):\n"
                    + json.dumps(
                        {"page_content": doc.page_content, "metadata": metadata},
                        ensure_ascii=False,
                        indent=2,
                    ),
                    color=BROWN,
                )
            compatible_source = (
                isinstance(doc.metadata.get("subject_web_search"), bool)
                and doc.metadata.get("subject_web_search") == bool(session.web_search)
                and isinstance(doc.metadata.get("subject_fetch_page_content"), bool)
                and doc.metadata.get("subject_fetch_page_content")
                == bool(session.fetch_page_content)
            )
            if not compatible_source:
                self.skipped_history.append(turn)
                if DebugHelper.check_session(session, 2900):
                    self.pretty.write(
                        "D",
                        "QueryRewrite",
                        f"Skipped history turn {turn}: web/page-fetch settings are incompatible.",
                        color=BROWN,
                    )
                continue
            # Aggregated or malformed entries cannot reliably be split by role.
            original = doc.metadata.get("query_user_original")
            turn_content = ChatContext.split_history_turn(doc.page_content, original)
            if turn_content is None or not isinstance(original, str):
                self.skipped_history.append(turn)
                if DebugHelper.check_session(session, 2900):
                    self.pretty.write(
                        "D",
                        "QueryRewrite",
                        f"Skipped history turn {turn}: its original query or role-separated text is invalid.",
                        color=BROWN,
                    )
                continue
            _, _, answer = turn_content
            annotations = self._reuse_history_annotations(
                doc.metadata.get("conversation_metadata"),
                turn,
                original,
                answer,
                resolved_subject=doc.metadata.get("resolved_subject_query"),
                expanded_query=doc.metadata.get("referent_expanded_query"),
                is_latest=doc is docs[-1] and compatible_source,
            )
            if original.strip():
                self.history.append(ReferentSource(original, "user", turn))
            if compatible_source:
                corroborating_words.update(
                    re.findall(r"\w+", f"{original}\n{answer}".casefold())
                )
            subject_query = (
                annotations.subject_query
                if annotations and annotations.subject_query
                else doc.metadata.get("resolved_subject_query")
            )
            self._add_resolved_subject(
                subject_query,
                original,
                turn,
                compatible_source,
                corroborating_words,
            )
            if answer.strip():
                self.history.append(ReferentSource(answer.strip(), "assistant", turn))

    def _reuse_history_annotations(
        self,
        encoded: Any,
        turn: int,
        original: str,
        answer: str,
        *,
        resolved_subject: Any,
        expanded_query: Any,
        is_latest: bool,
    ) -> ChatHistoryMetadata | None:
        """Validate and cache persisted annotations for one history turn."""
        if encoded is None:
            return
        try:
            annotations = ChatHistoryMetadata.from_history(
                encoded,
                turn,
                original,
                answer,
                self.nlp,
                resolved_subject=resolved_subject,
                expanded_query=expanded_query,
            )
        except ValueError as exc:
            self.pretty.write(
                "W",
                "QueryRewrite",
                f"Invalid history annotations for turn {turn}: {exc}; "
                "using the original history text.",
            )
            return

        for role in ("user", "assistant"):
            self.cached_mentions[(role, turn)] = [
                mention for mention in annotations.mentions if mention.role == role
            ]
        if annotations.subject_query:
            self.cached_mentions[("user_subject", turn)] = annotations.subjects
        self.cached_turns.append(turn)
        if is_latest:
            self.latest_annotations = annotations
        if DebugHelper.check_session(self.session, 3010):
            self.pretty.write(
                "D",
                "ChatHistoryMetadata",
                f"Reused ChatHistoryMetadata for turn {turn}:\n"
                f"{json.dumps(json.loads(encoded), ensure_ascii=False, indent=2)}",
                color=BROWN,
            )
        return annotations

    def _add_resolved_subject(
        self,
        subject_query: Any,
        original: str,
        turn: int,
        compatible_source: bool,
        corroborating_words: set[str],
    ) -> None:
        """Add a resolved subject only when it is compatible with source language."""
        if not (
            compatible_source
            and isinstance(subject_query, str)
            and subject_query.strip()
            and subject_query.strip().casefold() != original.strip().casefold()
        ):
            return
        # Translated subjects are only reusable if their noun roots occur in
        # corroborated original-language history from this turn.
        language = str(self.session.user_language or "english").casefold()
        nouns = (
            [
                token.text.casefold()
                for token in self.nlp(subject_query)
                if token.pos_ in {"NOUN", "PROPN"}
            ]
            if language != "english"
            else []
        )
        if language == "english" or (
            nouns and all(noun in corroborating_words for noun in nouns)
        ):
            self.history.append(
                ReferentSource(subject_query.strip(), "user_subject", turn)
            )

    def _resolve_deterministically(self) -> None:
        """Score references and record unresolved or ambiguous decisions for the gate."""
        session = self.session
        self.resolution = ReferentResolver(nlp=self.nlp, session=session).resolve(
            self.query, self.history, cached_mentions=self.cached_mentions
        )
        self.trace = self.resolution.trace()
        session.referent_resolution = self.trace
        self.trace["skipped_history_turns"] = self.skipped_history
        self.trace["metadata_turns"] = self.cached_turns
        session.referent_expanded_query = self.resolution.expanded_query
        self.unresolved = [
            decision
            for decision in self.resolution.decisions
            if decision.selected_referent is None
        ]
        ambiguous_choices = [
            [
                item.candidate
                for item in close_candidates(
                    decision.candidate_scores, self.resolution.ambiguity_margin
                )
            ]
            for decision in self.resolution.decisions
        ]
        self.ambiguous = any(
            decision.selected_referent is None and len(choices) > 1
            for decision, choices in zip(self.resolution.decisions, ambiguous_choices)
        )
        for decision, choices in zip(self.trace["decisions"], ambiguous_choices):
            decision["ambiguity_candidates"] = choices
        # Fragments and references outside the resolver's spans also need a gate.
        if (
            self.unresolved
            or analyze_subject_query(
                self.resolution.expanded_query, self.nlp
            ).needs_resolution
        ):
            mark_rewrite_failure(
                session,
                (
                    "; ".join(
                        f"{item.pronoun!r}: {item.reason}" for item in self.unresolved
                    )
                    if self.unresolved
                    else "the contextual reference or fragment could not be resolved"
                ),
                "missing_referent",
            )
        self.trace["status"] = (
            "unresolved"
            if session.rewrite_was_underspecified
            else "resolved" if self.resolution.decisions else "not_needed"
        )
        self.trace["reason"] = (
            session.rewrite_underspecified_reason
            if session.rewrite_was_underspecified
            else ""
        )

    def _fallback_context(self, previous: str) -> str:
        """Append bounded annotations and candidate evidence to the latest answer."""
        annotations = self.latest_annotations
        if annotations is None:
            return previous
        latest_turn = self.cached_turns[-1]
        subject = self._latest_history_text("user_subject", latest_turn)
        state = annotations.fallback_context(
            self._latest_history_text("user", latest_turn),
            subject,
        )
        state["resolver_candidates"] = [
            {
                "reference": decision.pronoun,
                "candidates": [
                    {
                        "name": item.candidate,
                        "heuristic_score": item.score,
                        "roles": sorted({mention.role for mention in item.mentions}),
                    }
                    for item in decision.candidate_scores
                    if item.compatible
                ][:10],
            }
            for decision in self.unresolved
        ]
        self.trace["fallback_context"] = state
        return previous + (
            "\n\nEarlier conversation metadata (context only; "
            "do not add an earlier action to a new request):\n"
            + json.dumps(state, ensure_ascii=False)
        )

    def _latest_history_text(self, role: str, turn: int) -> str:
        """Get the first matching source text for a role and turn."""
        return next(
            (
                source.text
                for source in self.history
                if source.role == role and source.turn == turn
            ),
            "",
        )

    def _lemma_terms(self, text: str, positions: set[str]) -> set[str]:
        """Return normalized lemma terms matching the requested POS classes."""
        return lemma_terms(self.nlp(text), positions)

    def _validate_fallback(self, candidate: str) -> tuple[str, set[str]]:
        """Reject guesses, lost query content, or actions carried over from history."""
        selected = [
            decision.selected_referent
            for decision in self.resolution.decisions
            if decision.selected_referent
        ]
        remaining = [
            decision.pronoun
            for decision in self.resolution.decisions
            if re.search(word_pattern(decision.pronoun), candidate, re.IGNORECASE)
        ]
        reason = self.session.rewrite_underspecified_reason
        query_doc = self.nlp(self.query)
        candidate_doc = self.nlp(candidate)
        original_terms = self._lemma_terms(self.query, {"NOUN", "PROPN", "ADJ"})
        introduced_terms = (
            self._lemma_terms(candidate, {"NOUN", "PROPN", "ADJ"}) - original_terms
        )
        retained_terms = {
            token.lemma_.casefold()
            for token in query_doc
            if token.pos_ in {"NOUN", "PROPN", "ADJ", "VERB", "NUM"}
            and not any(
                token.idx < ref.end and token.idx + len(token.text) > ref.start
                for ref in self.resolution.references
            )
        }
        candidate_terms = {
            token.lemma_.casefold()
            for token in candidate_doc
            if token.pos_ in {"NOUN", "PROPN", "ADJ", "VERB", "NUM"}
        }
        annotations = self.latest_annotations
        prior_action_verbs = (
            {
                token.lemma_.casefold()
                for token in self.nlp(annotations.action)
                if token.pos_ == "VERB"
            }
            if annotations is not None and annotations.action
            else set()
        )
        query_verbs = {
            token.lemma_.casefold() for token in query_doc if token.pos_ == "VERB"
        }
        candidate_verbs = {
            token.lemma_.casefold() for token in candidate_doc if token.pos_ == "VERB"
        }
        if not candidate.strip() or candidate.strip() == self.query.strip():
            reason = reason or "rewrite did not change the query"
        elif self.ambiguous:
            reason = "multiple plausible referents require clarification"
        elif (prior_action_verbs - query_verbs) & candidate_verbs:
            reason = "rewrite reintroduced an earlier answer action"
        elif remaining or analyze_subject_query(candidate, self.nlp).needs_resolution:
            reason = reason or "rewrite still contains unresolved references"
        elif len(self.unresolved) > 1:
            reason = (
                "cannot validate multiple unresolved references in a fallback rewrite"
            )
        elif self.unresolved and not introduced_terms:
            reason = (
                reason
                or "rewrite removed references without identifying their referents"
            )
        elif any(name.casefold() not in candidate.casefold() for name in selected):
            reason = "rewrite lost a previously selected referent"
        elif retained_terms - candidate_terms:
            reason = "rewrite lost content from the original question"
        return reason, introduced_terms

    def _run_fallback(self) -> tuple[str, dict[str, Any]]:
        """Try the optional latest-answer rewrite without overriding unresolved ambiguity."""
        session = self.session
        expanded_query = self.resolution.expanded_query
        mode = getattr(session, "active_query_rewrite_mode", None) or "salient"
        fallback: dict[str, Any] = {"status": "not_needed", "reason": ""}
        if session.rewrite_was_underspecified and mode == "salient_fallback":
            fallback["status"] = "unavailable"
            fallback["reason"] = "history or rewriting is disabled"
            if self.can_use_history:
                previous = self.context.fetch_previous_answer(session)
                fallback["reason"] = "no compatible latest answer"
                if previous:
                    candidate = self._generate_fallback_candidate(previous)
                    fallback["candidate"] = candidate
                    reason, introduced_terms = self._validate_fallback(candidate)
                    expanded_query = self._apply_fallback_result(
                        candidate, reason, introduced_terms, fallback
                    )
            if fallback["status"] == "unavailable":
                session.rewrite_underspecified_reason += (
                    f"; fallback: {fallback['reason']}"
                )
                self.trace["reason"] = session.rewrite_underspecified_reason
        elif session.rewrite_was_underspecified:
            fallback.update(status="disabled", reason="salient-only mode")
        self.trace["mode"] = mode
        self.trace["fallback"] = fallback
        return expanded_query, fallback

    def _generate_fallback_candidate(self, previous: str) -> str:
        """Run the latest-answer rewriter while preserving the caller's session query."""
        # Supply candidate evidence as context, not as instructions.
        previous = self._fallback_context(previous)
        if DebugHelper.check_session(self.session, 2900):
            self.pretty.write(
                "D",
                "QueryRewrite",
                f"Latest-answer fallback: attempting rewrite for {self.query!r}",
                color=BROWN,
            )
        prior_query = self.session.query
        self._fallback_prior_referents = self.session.last_topic_referents
        self._fallback_prior_reason = self.session.rewrite_underspecified_reason
        try:
            self.session.query = self.query
            return self.rewriter.rewrite(self.session, previous_answer=previous)
        finally:
            self.session.query = prior_query

    def _apply_fallback_result(
        self,
        candidate: str,
        reason: str,
        introduced_terms: set[str],
        fallback: dict[str, Any],
    ) -> str:
        """Accept or reject a fallback candidate and keep trace/session state in sync."""
        session = self.session
        if session.rewrite_was_underspecified or reason:
            fallback.update(status="rejected", reason=reason)
            session.last_topic_referents = getattr(
                self, "_fallback_prior_referents", session.last_topic_referents
            )
            mark_rewrite_failure(
                session,
                reason
                or getattr(
                    self,
                    "_fallback_prior_reason",
                    session.rewrite_underspecified_reason,
                ),
                session.rewrite_failure_kind or "failed_rewrite",
            )
            self.trace["reason"] = session.rewrite_underspecified_reason
            return self.resolution.expanded_query

        fallback.update(
            status="accepted",
            reason="",
            added_terms=sorted(introduced_terms),
        )
        session.referent_expanded_query = candidate
        self.trace["expanded_query"] = candidate
        self.trace["status"] = "resolved_by_fallback"
        self.trace["reason"] = ""
        return candidate

    def _log_outcome(self, expanded_query: str, fallback: dict[str, Any]) -> None:
        """Expose a concise debug summary and the complete structured trace."""
        session = self.session
        resolution = self.resolution
        if DebugHelper.check_session(session, 2900):
            lines = [
                f"Referent resolution: {self.trace['status']}"
                f"  mode={self.trace['mode']}  fallback={fallback['status']}"
                f"  sources={len(self.history)}  history_allowed={self.can_use_history}"
                f"  skipped_turns={len(self.skipped_history)}"
                f"  threshold={resolution.confidence_threshold}"
                f"  margin={resolution.ambiguity_margin}"
                f"  input={resolution.original_query!r}"
                f"  output={expanded_query!r}"
                f"  use_chat_context={session.use_chat_context}"
                f"  force_skip_rewrite={session.force_skip_rewrite}"
                f"  enable_query_rewrite={session.enable_query_rewrite}"
                f"  enable_pronoun_substitution={session.enable_pronoun_substitution}",
            ]
            raw_turns = sorted(
                {
                    source.turn
                    for source in self.history
                    if source.role in {"user", "assistant"}
                    and source.turn not in self.cached_turns
                }
            )
            lines.append(
                f"History annotations: cached_turns={self.cached_turns}, "
                f"reparsed_turns={raw_turns}, skipped_turns={self.skipped_history}, "
                f"cached_mentions={sum(len(items) for items in self.cached_mentions.values())}"
            )
            if "fallback_context" in self.trace:
                lines.append("Latest-answer fallback used conversation metadata.")
            if self.trace["reason"] and not self.unresolved:
                lines.append(f"Reason: {self.trace['reason']}")
            if not resolution.decisions:
                lines.append("References: none")
            for decision in resolution.decisions:
                eligible = [
                    item for item in decision.candidate_scores if item.compatible
                ]
                score = f"{decision.confidence:.3f}" if eligible else "n/a"
                lines.append(
                    f"  {decision.pronoun!r} -> {decision.selected_referent!r}"
                    f"  score={score}  {decision.reason}"
                )
                candidates = ", ".join(
                    f"{(item.candidate[:45] + '...' if len(item.candidate) > 48 else item.candidate)!r}"
                    f"={item.score:.3f}"
                    for item in eligible[:3]
                )
                lines.append(
                    f"  Top candidates: {candidates or '(none)'}"
                    f"  (compatible={len(eligible)}, "
                    f"incompatible={len(decision.candidate_scores) - len(eligible)})"
                )
            if resolution.expanded_query != resolution.original_query:
                lines.append(f"Expanded query: {resolution.expanded_query!r}")
            if fallback["status"] != "not_needed":
                fallback_line = f"Latest-answer fallback: {fallback['status']}"
                if fallback["reason"]:
                    fallback_line += f"; reason: {fallback['reason']}"
                if "candidate" in fallback:
                    fallback_line += f"; returned query: {fallback['candidate']!r}"
                lines.append(fallback_line)
            if expanded_query != resolution.expanded_query:
                lines.append(f"Fallback query: {expanded_query!r}")
            self.pretty.write("D", "QueryRewrite", "\n".join(lines), color=BROWN)
        detail = json.dumps(self.trace, ensure_ascii=False, sort_keys=True)
        self.confidence_logger.log_step(
            session,
            step_name="referent resolution",
            status="executed",
            confidence_level="LOW" if session.rewrite_was_underspecified else "N/A",
            detail=detail,
            source="referent_resolution",
        )
