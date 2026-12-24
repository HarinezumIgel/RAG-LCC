"""Final-query compliance and retrieval eligibility checks."""

from collections import defaultdict
from datetime import datetime
from typing import Any

from Algos.ComplianceAlgoResult import ResultsForPrint
from Chat.RagRetrievalContext import RagRetrievalContext
from Compliance.BannedPhraseCollector import BannedPhraseCollector
from Globals.Session import Session
from Helpers.CSVWriter import CSVWriter
from Helpers.DebugHelper import DebugHelper
from Orchestrator.FlowVisionalizer import FlowVisionalizer


def _format_validation_details(phrase_table: list[ResultsForPrint]) -> str:
    """Format the filter-chain evidence for a blocked final query."""
    by_phrase: dict[str, list[ResultsForPrint]] = defaultdict(list)
    for result in phrase_table:
        by_phrase[result.phrase].append(result)
    lines = ["\n\n---\n**Validation details:**"]
    for phrase in sorted(by_phrase, key=str.lower):
        entries = by_phrase[phrase]
        lines.append(
            f"\n**Phrase:** `{phrase}`  (dpt/brth: {entries[0].algos_matched or ''})"
        )
        for entry in entries:
            lines.append(f"- {entry.algo}: {entry.score_str}")
    return "\n".join(lines)


class QueryValidation(RagRetrievalContext):
    def _log_final_query_check(
        self, rejected: bool, phrase_table: list[ResultsForPrint]
    ) -> None:
        meta: dict[str, Any] = {
            "Stage": "PROMPT_CHECK",
            "Time": datetime.now(),
            "Status": "NOT_OK" if rejected else "OK",
        }
        collector = BannedPhraseCollector()
        rows = (
            collector.prepare_for_csv_print(phrase_table, meta) if phrase_table else []
        )
        if not rows:
            rows = collector.prepare_print_for_chat(meta)
        CSVWriter().write_json2csv(rows, "HUMAN_REVIEW")

    def check_gates(self, mySession: Session, final_query: str) -> bool:
        """Apply query validation gates before retrieval proceeds."""
        return self._check_gates(mySession, final_query)

    def _check_gates(self, mySession: Session, final_query: str) -> bool:
        """Check the final query before retrieval and run the eligibility gates.

        Returns True if retrieval should be aborted (caller returns "", 0).
        """
        show_results = (
            self.cfg.get_bool("SHOW_CLI_LIKE_ALGO_RESULTS", False)
            or not mySession.is_service
        )
        if show_results:
            self.aiHelpers.accumulator.last_ensemble_data = {}
            self.aiHelpers.accumulator.last_phrase_table_for_md = []
        FlowVisionalizer.print_label(mySession, "F09", "started")
        human_review, phrase_table = self.aiHelpers.check_user_prompt_with_filter_chain(
            final_query, "PROMPT_CHECK"
        )
        self._log_final_query_check(human_review, phrase_table)
        if show_results:
            mySession.final_prompt_check_md = (
                self.aiHelpers.accumulator.format_results_as_md(
                    "Query compliance check"
                )
            )
        if human_review:
            FlowVisionalizer.abort(mySession, "query blocked by compliance filter")
            self.pretty.write(
                "W",
                "FinalQueryCompliance",
                "The resolved retrieval query was blocked by the compliance filter.",
            )
            mySession.final_query_compliance_blocked = True
            matched = sorted(
                {item.phrase for item in phrase_table if item.phrase}, key=str.lower
            )
            hint = (
                f" Your query contained content related to: {', '.join(matched)}."
                if matched
                else ""
            )
            details = (
                _format_validation_details(phrase_table)
                if phrase_table and not mySession.final_prompt_check_md
                else ""
            )
            mySession.clarification_response = (
                "I'm sorry, but I can't help with that query."
                f"{hint} Please rephrase your request.{details}"
            )
            return True

        FlowVisionalizer.print_label(mySession, "F10", "started")
        rejected, reason = self.aiHelpers.check_prompt_with_llm_guard(final_query)
        self._log_final_query_check(rejected, [])
        if rejected:
            FlowVisionalizer.abort(mySession, "query blocked by prompt guard")
            self.pretty.write(
                "W",
                "FinalQueryCompliance",
                f"The resolved retrieval query was blocked by the prompt guard: {reason}",
            )
            mySession.final_query_compliance_blocked = True
            mySession.clarification_response = (
                "I'm sorry, but I can't help with that query. "
                f"Please rephrase your request.\n\n---\n\u2757 **Guard:** {reason}"
            )
            return True

        if mySession.is_service:
            FlowVisionalizer.print_label(mySession, "F11", "started")
            score, outcome, reasons = self.intent_filter.score_query(
                final_query, path="service"
            )
            reason_str = ", ".join(reasons) if reasons else "intent score"
            if outcome == "REFUSE":
                FlowVisionalizer.abort(
                    mySession, "query blocked by service intent filter"
                )
                mySession.final_query_compliance_blocked = True
                mySession.clarification_response = (
                    "I'm sorry, but I can't help with that query. "
                    "Please rephrase your question or ask about a different topic."
                    f"\n\n---\n**IntentFilter:** intent score {score} — {reason_str}"
                )
                self.pretty.write(
                    "W",
                    "FinalQueryCompliance",
                    f"Service intent filter blocked the final query: {reason_str}",
                )
                return True
            if outcome == "ALLOW_WITH_SAFETY_FRAMING":
                self.pretty.write(
                    "W",
                    "FinalQueryCompliance",
                    f"Dual-use query detected — score={score}, reasons={reasons}. Proceeding.",
                )
            if self.cfg.get_bool("SHOW_CLI_LIKE_ALGO_RESULTS", False):
                icon = "\u2705" if outcome == "ALLOW" else "\u26a0\ufe0f"
                detail = f" — {', '.join(reasons)}" if reasons else ""
                mySession.final_prompt_check_md += (
                    f"\n{icon} **IntentFilter:** score {score}{detail}\n"
                )

        resolution: dict[str, Any] | None = getattr(
            mySession, "referent_resolution", None
        )
        resolved_user_query = (
            resolution.get("expanded_query") if isinstance(resolution, dict) else None
        )
        service_user_suffix = (
            mySession.is_service
            and getattr(mySession, "keyword_action_split", None) is None
            and isinstance(resolved_user_query, str)
            and bool(resolved_user_query)
            and final_query.endswith(resolved_user_query)
        )
        previous_query = mySession.query
        if service_user_suffix:
            mySession.query = resolved_user_query
        try:
            FlowVisionalizer.print_label(mySession, "F12", "started")
            pronoun_blocked = self.retrievalGate.check_pronouns_resolved(mySession)
        finally:
            mySession.query = previous_query
        if pronoun_blocked:
            FlowVisionalizer.abort(
                mySession, "pronoun resolution gate blocked the query"
            )
            return True

        FlowVisionalizer.print_label(mySession, "F13", "started")
        score, outcome, reasons = self.intent_filter.score_query(
            final_query, path="local"
        )
        if outcome == "REFUSE":
            FlowVisionalizer.abort(mySession, "query blocked by local intent filter")
            reason_str = ", ".join(reasons) if reasons else "intent score"
            mySession.clarification_response = (
                f"Your query was blocked by the content policy "
                f"(intent score {score} — {reason_str})."
            )
            if DebugHelper.check_session(mySession, 3000):
                self.pretty.write(
                    "W",
                    "IntentFilter",
                    f"Query blocked \u2014 score={score}, reasons={reasons}",
                )
            return True
        if outcome == "ALLOW_WITH_SAFETY_FRAMING":
            if DebugHelper.check_session(mySession, 3000):
                self.pretty.write(
                    "W",
                    "IntentFilter",
                    f"Dual-use query detected \u2014 score={score}, reasons={reasons}. "
                    "Proceeding with retrieval.",
                )
        return False
