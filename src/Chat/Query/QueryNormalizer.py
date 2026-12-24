"""Extracted QueryNormalizer behavior; the coordinating facade owns shared state."""

from __future__ import annotations

from typing import Any

from Chat.Query.QueryExpansion import QueryExpansion
from Chat.Query.QueryRewriteMode import (RewriteFailureState,
                                         can_use_rewrite_history,
                                         mark_rewrite_failure)
from Chat.Query.QueryValidation import QueryValidation
from Chat.Query.ReferentResolutionFlow import ReferentResolutionFlow
from Chat.Query.SubjectQuery import analyze_subject_query, is_subjectless_query
from Globals.Session import Session
from Gui.Colors import BRIGHT_BROWN, BROWN, CYAN
from Helpers.DebugHelper import DebugHelper
from Orchestrator.FlowVisionalizer import FlowVisionalizer


class QueryNormalizer(QueryValidation, QueryExpansion):
    def _resolve_referents(self, mySession: Session, query: str) -> str:
        """Resolve references before splitting or translation and record the trace."""
        # The per-turn flow scopes history, resolves references, validates any
        # fallback rewrite, and logs the resulting decision.
        return ReferentResolutionFlow(
            mySession,
            query,
            self.chatContext,
            self.promptRewrite,
            self.pretty,
            self.confidence_logger,
        ).resolve()

    def _get_translator(self, backend: str) -> Any:
        """Return translator for *backend*.

        Supported values:
        - ``"argos"``
        - ``"off"``

        Unknown or ``"off"`` values return ``None`` so callers can skip
        translation with a simple ``if translator is not None`` guard.
        """
        b = (backend or "off").lower()
        if b == "argos":
            return self._shared
        return None

    def _drain_lang_detection_confidence_events(self, mySession: Session) -> None:
        """Forward buffered language-detection confidence events to Session telemetry."""
        events = self._fileUtils.pop_lang_detection_events()
        for event in events:
            self.confidence_logger.log_language_detection(mySession, event)

    def _resolve_turn_translation_backend(self, mySession: Session) -> tuple[str, Any]:
        """Resolve the per-turn translation backend and translator instance."""
        backend: str = (
            getattr(mySession, "translation_backend", None)
            or self._translation_backend
            or "off"
        ).lower()
        return backend, self._get_translator(backend)

    def _detect_raw_query_language(self, mySession: Session, raw_query: str) -> str:
        """Detect and persist the user query language for this turn."""
        FlowVisionalizer.print_label(mySession, "F02", "started")
        interim: tuple[str, str] | None = getattr(
            mySession, "interim_query_language", None
        )
        if raw_query and interim is not None and interim[0] == raw_query:
            raw_query_language = interim[1]
            mySession.user_language = raw_query_language
            mySession.current_query_lang = raw_query_language
            mySession.retrieval_language = (
                raw_query_language
                if self._is_native_retrieval(mySession)
                else "english"
            )
            return raw_query_language
        raw_query_language = (
            self._fileUtils.get_user_text_language(
                raw_query,
                output="nltk",
                native_lang=mySession.preferred_response_language,
                stage_label="raw_user_query",
            )
            if raw_query
            else "english"
        )
        self._drain_lang_detection_confidence_events(mySession)
        if raw_query:
            mySession.interim_query_language = (raw_query, raw_query_language)
        # Keep chat-history language filtering on the user language, not the
        # retrieval language, so language-specific contexts remain isolated.
        mySession.user_language = raw_query_language
        mySession.current_query_lang = raw_query_language
        mySession.retrieval_language = (
            raw_query_language if self._is_native_retrieval(mySession) else "english"
        )
        if (
            raw_query
            and getattr(mySession, "keyword_action_split", None) is None
            and DebugHelper.check_session(mySession, 2900)
        ):
            self.promptRewrite.log_query_grammar(
                mySession, raw_query, language=raw_query_language
            )
        return raw_query_language

    @staticmethod
    def _is_native_retrieval(mySession: Session) -> bool:
        """True when the flow keeps the query in the user's language."""
        mode = str(getattr(mySession, "retrieval_language_mode", "") or "").upper()
        return mode == "NATIVE"

    def _translate_query_to_english(
        self,
        query_text: str,
        source_language: str,
        translator: Any,
        backend: str,
        log_prefix: str,
    ) -> tuple[str, bool]:
        """Translate query_text to English when required; return (text, translated?)."""
        if translator is None or not query_text or source_language == "english":
            return query_text, False

        translated: str = translator.translate_text(
            query_text,
            target_lang="en",
            source_lang=source_language,
        )
        if translated and translated != query_text:
            self.pretty.write(
                "I",
                "QueryNorm",
                f"{log_prefix} [{source_language}→english, "
                f"backend={backend}]: "
                f"{query_text!r} → {translated!r}",
            )
            return translated, True
        return query_text, False

    def _rewrite_query(
        self,
        mySession: Session,
        *,
        original_subject: str | None = None,
    ) -> tuple[str, bool]:
        """Resolve the subject once and record the rewrite's language."""
        pre_rewrite_query: str = mySession.query or ""
        split_subject_needs_context = False
        reuse_subject = bool(getattr(mySession, "subject_reuse_eligible", False))
        history_allowed = (
            getattr(mySession, "split_request_needs_context", None) is not False
        )
        # A split information need is rewritten only when its original subject
        # depends on context. Already-inherited and self-contained subjects
        # must not trigger another history-dependent rewrite.
        if (
            getattr(mySession, "keyword_action_split", None) is not None
            and not reuse_subject
            and history_allowed
        ):
            input_nlp = self.promptRewrite._nlp_for_session(  # pyright: ignore[reportPrivateUsage]
                mySession, language=mySession.user_language
            )
            split_subject_needs_context = analyze_subject_query(
                pre_rewrite_query if original_subject is None else original_subject,
                input_nlp,
            ).needs_resolution
        if split_subject_needs_context:
            self._rewrite_subject_query(
                mySession, pre_rewrite_query, original_subject=original_subject
            )
        elif mySession.use_chat_context and not reuse_subject and history_allowed:
            mode = getattr(mySession, "active_query_rewrite_mode", None)
            if mode == "last_answer":
                input_nlp = self.promptRewrite._nlp_for_session(  # pyright: ignore[reportPrivateUsage]
                    mySession, language=mySession.user_language
                )
                self._rewrite_latest_answer(mySession, pre_rewrite_query, input_nlp)
            elif mode != "off":
                FlowVisionalizer.print_label(mySession, "F06", "started")
                mySession.query = self.promptRewrite.rewrite(mySession)

        rewritten_query: str = mySession.query or ""
        was_rewritten: bool = rewritten_query != pre_rewrite_query or reuse_subject

        rewrite_language: str = (
            self._fileUtils.get_user_text_language(
                rewritten_query,
                output="nltk",
                native_lang=None,
                stage_label="rewrite_query",
            )
            if rewritten_query
            else "english"
        )
        self._drain_lang_detection_confidence_events(mySession)
        mySession.history_rewrite_output_query = rewritten_query
        mySession.rewrite_language = rewrite_language

        return rewrite_language, was_rewritten

    def _rewrite_latest_answer(self, session: Session, query: str, nlp: Any) -> None:
        needs_resolution = analyze_subject_query(query, nlp).needs_resolution
        can_use_history = can_use_rewrite_history(
            session, default_enabled=lambda: self.promptRewrite.enabled
        )
        previous = (
            self.chatContext.fetch_previous_answer(session) if can_use_history else None
        )
        if previous:
            previous_referents = session.last_topic_referents
            FlowVisionalizer.print_label(session, "F06", "started")
            candidate = self.promptRewrite.rewrite(session, previous_answer=previous)
            if (
                candidate != query
                and not session.rewrite_was_underspecified
                and not analyze_subject_query(candidate, nlp).needs_resolution
            ):
                session.query = candidate
                return
            session.last_topic_referents = previous_referents
            if not needs_resolution and not session.rewrite_was_underspecified:
                return
        elif not needs_resolution:
            return
        mark_rewrite_failure(
            session,
            session.rewrite_underspecified_reason
            or "no compatible latest answer or the rewrite did not resolve the reference",
            session.rewrite_failure_kind or "missing_referent",
        )

    def _retry_native_rewrite_language(
        self, mySession: Session, rewrite_language: str
    ) -> None:
        """Correct native-language drift where translation is intentionally off."""
        target_language = str(mySession.retrieval_language or "english")
        # Never use a language retry to replace an explicit missing or ambiguous
        # reference decision: changing language cannot resolve that uncertainty.
        if (
            rewrite_language != target_language
            and getattr(mySession, "active_query_rewrite_mode", None)
            not in {"off", "last_answer"}
            and mySession.use_chat_context
            and not mySession.force_skip_rewrite
            and not getattr(mySession, "subject_reuse_eligible", False)
            and getattr(mySession, "split_request_needs_context", None) is not False
            and getattr(mySession, "rewrite_failure_kind", "")
            not in {"ambiguous_reference", "missing_referent"}
        ):
            previous_failure = RewriteFailureState.capture(mySession)
            strict_accepted = False
            self.confidence_logger.log_step(
                mySession,
                step_name="strict rewrite retry",
                status="executing",
                confidence_level="PENDING",
                detail=(
                    f"rewrite output is not {target_language}; retrying with strict prompt"
                ),
                source="query_rewrite",
            )
            FlowVisionalizer.print_label(
                mySession, "F07", f"started Lang={target_language}"
            )
            strict_candidate: str = (
                self.promptRewrite.rewrite(mySession, strict_language=target_language)
                or ""
            ).strip()
            if strict_candidate:
                strict_lang: str = self._fileUtils.get_user_text_language(
                    strict_candidate,
                    output="nltk",
                    native_lang=None,
                    stage_label="strict_rewrite_candidate",
                )
                self._drain_lang_detection_confidence_events(mySession)
                if strict_lang == target_language:
                    strict_accepted = True
                    mySession.query = strict_candidate
                    mySession.history_rewrite_output_query = strict_candidate
                    mySession.rewrite_language = strict_lang
                    self.pretty.write(
                        "I",
                        "QueryNorm",
                        f"Strict {target_language} rewrite retry succeeded.",
                        color=BRIGHT_BROWN,
                    )
                    self.confidence_logger.log_step(
                        mySession,
                        step_name="strict rewrite retry",
                        status="executed",
                        confidence_level="HIGH",
                        confidence_score=1.0,
                        detail=f"strict retry produced {target_language} rewrite",
                        source="query_rewrite",
                    )
                else:
                    self.confidence_logger.log_step(
                        mySession,
                        step_name="strict rewrite retry",
                        status="executed",
                        confidence_level="LOW",
                        confidence_score=0.0,
                        detail=f"strict retry did not produce {target_language} rewrite",
                        source="query_rewrite",
                    )
            else:
                self.confidence_logger.log_step(
                    mySession,
                    step_name="strict rewrite retry",
                    status="skipped",
                    confidence_level="N/A",
                    detail="strict retry returned empty candidate",
                    source="query_rewrite",
                )
            if not strict_accepted:
                # The failed retry may have mutated the session's failure flags.
                # Restore the reason associated with the candidate we retained.
                previous_failure.restore(mySession)
        else:
            self.confidence_logger.log_step(
                mySession,
                step_name="strict rewrite retry",
                status="skipped",
                confidence_level="N/A",
                detail="conditions not met (rewrite already in target language or retry disabled)",
                source="query_rewrite",
            )

    def _rewrite_subject_query(
        self, mySession: Session, subject: str, *, original_subject: str | None = None
    ) -> tuple[str, bool]:
        """Resolve only the extracted subject; leave generation history untouched."""
        nlp = self.promptRewrite._nlp_for_session(
            mySession
        )  # pyright: ignore[reportPrivateUsage]
        input_nlp = (
            self.promptRewrite._nlp_for_session(  # pyright: ignore[reportPrivateUsage]
                mySession, language=mySession.user_language
            )
        )
        split = mySession.keyword_action_split
        if split is None:
            raise ValueError("Subject resolution requires a validated split")
        # Analyze before translation so German pronominal adverbs survive.
        original = split.subject_query if original_subject is None else original_subject
        analysis = analyze_subject_query(original, input_nlp)
        if analysis.needs_resolution:
            can_resolve = can_use_rewrite_history(
                mySession, default_enabled=lambda: self.promptRewrite.enabled
            )
            reason = "reference resolution is disabled or this query starts a new topic"
            previous: str | None = None
            if can_resolve:
                tokens = [
                    token
                    for token in input_nlp(original)
                    if not token.is_space and not token.is_punct
                ]
                # Empty/filler-only subjects (e.g. "" or "now") reuse the prior topic.
                subjectless = is_subjectless_query(original, input_nlp)
                # Modifiers such as "with examples", "mit Beispielen", or
                # "And on Linux?" extend the prior topic rather than replacing it.
                # Exclude verbs and references: those need the previous answer.
                modifier_fragment = bool(
                    tokens
                    and analysis.has_nouns
                    and tokens[0].pos_ in {"ADP", "ADV", "CCONJ"}
                    and not any(
                        token.pos_ in {"VERB", "AUX", "PRON", "DET"} for token in tokens
                    )
                )
                previous = (
                    self.chatContext.fetch_previous_subject(mySession)
                    if subjectless or modifier_fragment
                    else self.chatContext.fetch_previous_answer(mySession)
                )
                reason = (
                    f"no previous subject is available for the follow-up {original!r}"
                    if subjectless or modifier_fragment
                    else f"no referent for the reference in {original!r} is available in a previous answer"
                )
                if previous and subjectless:
                    mySession.query = previous
                    mySession.subject_reuse_eligible = True
                elif previous:
                    mySession.query = subject
                    previous_referents = getattr(
                        mySession, "last_topic_referents", None
                    )
                    FlowVisionalizer.print_label(mySession, "F06", "started")
                    result = (
                        self.promptRewrite.rewrite(mySession, previous_topic=previous)
                        if modifier_fragment
                        else self.promptRewrite.rewrite(
                            mySession, previous_answer=previous
                        )
                    )
                    if (
                        result == subject
                        or analyze_subject_query(result, nlp).needs_resolution
                    ):
                        # Keep a more specific reason recorded by the rewriter.
                        if getattr(mySession, "rewrite_underspecified_reason", ""):
                            mySession.rewrite_was_underspecified = True
                        else:
                            mark_rewrite_failure(
                                mySession,
                                f"the reference or fragment {original!r} remained unresolved after rewriting",
                                "failed_rewrite",
                            )
                    mySession.query = result
                    if getattr(mySession, "rewrite_was_underspecified", False):
                        mySession.last_topic_referents = previous_referents
            if not can_resolve or not previous:
                mark_rewrite_failure(mySession, reason, "missing_referent")
        rewritten = mySession.query or ""
        language = (
            self._fileUtils.get_user_text_language(
                rewritten, output="nltk", native_lang=None, stage_label="rewrite_query"
            )
            if rewritten
            else "english"
        )
        self._drain_lang_detection_confidence_events(mySession)
        mySession.history_rewrite_output_query = rewritten
        mySession.rewrite_language = language
        return language, rewritten != subject

    def _apply_post_rewrite_translation(
        self,
        mySession: Session,
        rewrite_language: str,
        translator: Any,
        backend: str,
    ) -> bool:
        """Enforce English after rewrite; return whether a translation happened."""
        if rewrite_language == "english":
            return False

        if translator is not None and mySession.query:
            FlowVisionalizer.print_label(
                mySession, "F15", f"started Lang={rewrite_language}"
            )
            translated_after, translated_flag = self._translate_query_to_english(
                mySession.query,
                rewrite_language,
                translator,
                backend,
                "Normalized rewritten query",
            )
            if translated_flag:
                mySession.query = translated_after
            return translated_flag

        self.pretty.write(
            "W",
            "QueryNorm",
            "Rewrite language is non-English but no translator is active; "
            "retrieval query may stay cross-lingual.",
        )
        return False

    def _log_query_language_drift(
        self,
        mySession: Session,
        raw_query_language: str,
        history_rewrite_input_query: str,
    ) -> None:
        """Emit standardized language-drift debug lines for retrieval stages."""
        self.pretty.write(
            "I",
            "LangDrift",
            f"raw_query_language={raw_query_language}  "
            f"history_rewrite_input_query={history_rewrite_input_query!r}",
        )
        self.pretty.write(
            "I",
            "LangDrift",
            f"rewrite_language={mySession.rewrite_language}  "
            f"history_rewrite_output_query={mySession.history_rewrite_output_query!r}",
        )
        self.pretty.write(
            "I",
            "LangDrift",
            f"final_retrieval_query={mySession.final_retrieval_query!r}",
        )

    def _set_effective_query_metadata(
        self,
        mySession: Session,
        final_query: str,
        user_query_original: str,
        was_translated: bool,
        was_rewritten: bool,
    ) -> None:
        """Persist effective-query fields and emit the FinalQuery log line."""
        if final_query != user_query_original:
            mySession.effective_query = final_query
            if was_translated and was_rewritten:
                mySession.effective_query_reason = "translated+rewritten"
            elif was_translated:
                mySession.effective_query_reason = "translated"
            elif was_rewritten:
                mySession.effective_query_reason = "rewritten"
            else:
                mySession.effective_query_reason = "changed"
            self.pretty.write(
                "I",
                "FinalQuery",
                f"Final query for retrieval: {final_query!r} "
                f"(was: {user_query_original!r})",
                color=CYAN,
            )
            return

        self.pretty.write(
            "I",
            "FinalQuery",
            f"Final query for retrieval: {final_query!r} (unchanged)",
            color=CYAN,
        )

    def normalize_query(
        self, mySession: Session, user_query_original: str
    ) -> tuple[str, list[str]]:
        """Normalize the user query and return its retrieval query variants."""
        return self._normalize_query(mySession, user_query_original)

    def _normalize_query(
        self, mySession: Session, user_query_original: str
    ) -> tuple[str, list[str]]:
        """Apply the retrieval-language contract and produce alternate queries.

        Pipeline:
          Before this method, the opt-in deterministic resolver may expand
          the original-language user query and store its decision on the session.
          1) Detect raw user language (user_language)
          2) Translate the incoming query when the selected flow requires English
          3) Run contextual rewriting only if deterministic resolution did not run
          4) Enforce retrieval language after contextual rewriting
          5) Generate eligible alternate retrieval queries

        Returns (final_query, alternate_queries).
        """
        backend, translator = self._resolve_turn_translation_backend(mySession)

        # "raw" here means input to normalization; with deterministic
        # resolution it can already be expanded. user_query_original remains
        # the untouched turn for display and effective-query metadata.
        raw_query: str = mySession.query or ""
        # Individual split needs may be short or translated by the splitter;
        # detect language from the full user input rather than each fragment.
        language_input = (
            getattr(mySession, "user_query_input", None) or user_query_original
            if getattr(mySession, "keyword_action_split", None) is not None
            else raw_query
        )
        raw_query_language: str = self._detect_raw_query_language(
            mySession,
            language_input,
        )
        if DebugHelper.check_session(mySession, 3000):
            self.pretty.write(
                "D",
                "QueryPlan",
                f"Step 1: detected query language={raw_query_language}; query={raw_query!r}",
                color=CYAN,
            )
        native_mode: bool = self._is_native_retrieval(mySession)
        if native_mode:
            # Multilingual embedder/reranker: no translation before or after rewrite.
            translator = None

        # Build the contextual rewrite input. When deterministic
        # resolution ran earlier, this form already contains its expansion.
        source_language = raw_query_language
        if getattr(mySession, "subject_reuse_eligible", False) and not native_mode:
            # An inherited subject can have a different language from the
            # current action-only request, so detect its language separately.
            source_language = self._fileUtils.get_user_text_language(
                raw_query,
                output="nltk",
                native_lang=None,
                stage_label="inherited_subject",
            )
            self._drain_lang_detection_confidence_events(mySession)
        if bool(
            translator is not None and raw_query and (source_language != "english")
        ):
            FlowVisionalizer.print_label(
                mySession, "F05", f"started Lang={source_language}"
            )
        history_rewrite_input_query, translated_orig_query = (
            self._translate_query_to_english(
                raw_query,
                source_language,
                translator,
                backend,
                "Normalized user query",
            )
        )
        was_translated: bool = translated_orig_query

        mySession.history_rewrite_input_query = history_rewrite_input_query
        mySession.query = history_rewrite_input_query

        deterministic_resolution = (
            getattr(mySession, "referent_resolution", None) is not None
        )
        # The orchestrator has already run the deterministic stage when this
        # trace exists. Do not invoke the LLM rewriter or its language retry:
        # either could silently replace or guess the resolver's decision.
        if deterministic_resolution:
            rewrite_language = raw_query_language
            was_rewritten = raw_query != user_query_original
            mySession.history_rewrite_output_query = history_rewrite_input_query
            mySession.rewrite_language = rewrite_language
        else:
            rewrite_language, was_rewritten = self._rewrite_query(
                mySession, original_subject=raw_query
            )
        if native_mode and not deterministic_resolution:
            self._retry_native_rewrite_language(mySession, rewrite_language)
            rewrite_language = mySession.rewrite_language or rewrite_language
            was_rewritten = mySession.query != history_rewrite_input_query or bool(
                getattr(mySession, "subject_reuse_eligible", False)
            )
        if DebugHelper.check_session(mySession, 3000):
            self.pretty.write(
                "D",
                "QueryPlan",
                f"Step 2: rewrite completed; language={rewrite_language}; query={mySession.query!r}",
                color=BROWN,
            )

        # Only contextual rewriting here can introduce post-rewrite language drift.
        # English flows translate it directly without resolving the subject again.
        translated_post_rewrite = (
            False
            if native_mode or deterministic_resolution
            else self._apply_post_rewrite_translation(
                mySession,
                rewrite_language,
                translator,
                backend,
            )
        )

        was_translated = translated_post_rewrite or was_translated

        final_query: str = mySession.query or ""
        mySession.final_retrieval_query = final_query

        if DebugHelper.check_session(mySession, 2900):
            self._log_query_language_drift(
                mySession,
                raw_query_language,
                history_rewrite_input_query,
            )

        self._set_effective_query_metadata(
            mySession,
            final_query,
            user_query_original,
            was_translated,
            was_rewritten,
        )

        # The splitter owns its retrieval questions. Likewise, do not let an
        # LLM-generated alternate reintroduce or change a resolved reference.
        # Standalone queries retain the existing optional multi-query behavior.
        alternate_queries: list[str] = (
            []
            if (
                getattr(mySession, "enable_keyword_action_splitter", False)
                or deterministic_resolution
                and bool((mySession.referent_resolution or {}).get("decisions"))
            )
            else self._generate_alternate_queries(final_query, mySession)
        )
        if DebugHelper.check_session(mySession, 3000):
            self.pretty.write(
                "D",
                "QueryPlan",
                f"Step 3: generated {len(alternate_queries)} alternatives after rewrite: {alternate_queries!r}",
                color=CYAN,
            )
        if alternate_queries and DebugHelper.check_session(mySession, 2900):
            query_lines = [f"{i+1}: {q!r}" for i, q in enumerate(alternate_queries)]
            self.pretty.write(
                "D",
                "MultiQuery",
                f"Alternate queries ({len(alternate_queries)})"
                + "\n"
                + "\n".join(query_lines),
                color=CYAN,
            )

        return final_query, alternate_queries
