"""Query rewrite module for topic-change detection in multi-turn chat."""

import json
import re
import time
from typing import Any, cast

from AI.LLMCaller import LLMCaller
from AI.LLMOptions import build_sampling_options
from AI.TokenBudget import TokenBudget
from Chat.ChatContext import ChatContext, fetch_rewrite_history
from Chat.Query.QueryRewriteMode import (clear_rewrite_failure,
                                         mark_rewrite_failure, rewrite_enabled,
                                         validate_rewrite_mode)
from Chat.Query.RewriteGrounding import (CONTENT_POS, contains_word,
                                         lemma_terms, surface_forms,
                                         unsupported_terms)
from Chat.Query.RewritePrompt import (RewriteFields, RewritePrompt,
                                      parse_rewrite_fields)
from Chat.Query.SubjectQuery import (is_contextual_plural_pronoun,
                                     is_elliptical_selection_pronoun,
                                     is_unbound_third_person_reference,
                                     technical_identifiers)
from Commons.SingletonMixin import SingletonMixin
from Config.Config import Config
from Globals.Session import Session
from Gui.Colors import BRIGHT_BROWN, BROWN
from Gui.PrettyWriter import PrettyWriter
from Helpers.DebugHelper import DebugHelper
from Helpers.Helpers import Helpers
from Helpers.PerfLogger import PerfLogger


class PromptRewrite(SingletonMixin, RewritePrompt):

    def __init__(
        self,
        *,
        cfg: "Config | None" = None,
        pretty: "PrettyWriter | None" = None,
        helpers: "Helpers | None" = None,
        nlp: Any = None,  # injectable spaCy model for tests
    ) -> None:
        """Initialize query-rewrite configuration, history, and model helpers."""
        if self._initialized:
            return
        self._initialized = True

        self.cfg: Config = cfg or Config()
        self.pretty: PrettyWriter = pretty or PrettyWriter()
        self.helpers: Helpers = helpers or Helpers()
        self.llmCaller: LLMCaller = LLMCaller()
        self.tokenBudget: TokenBudget = TokenBudget()
        self.chatContext: ChatContext = ChatContext()
        self.perf_logger: PerfLogger = PerfLogger()

        # Read model and prompt config from dedicated _LLM_REWRITE_PROMPT role
        llm_args: dict[str, Any] = self.helpers.get_model_args(
            "_ACTIVE_LLM_REWRITE_PROMPT"
        )
        self.llm_model: str = llm_args["MODEL"]
        rewrite_prompt_var: str = llm_args["PROMPT_TOPIC_DETECT"]
        self.prompt_template: str
        self.prompt_name: str | None
        self.prompt_template, self.prompt_name = self.cfg.indirect_get(
            rewrite_prompt_var
        )
        subject_prompt_var: str = llm_args.get(
            "PROMPT_SUBJECT_QUERY_RESOLUTION", "_PROMPT_SUBJECT_QUERY_RESOLUTION"
        )
        self.subject_prompt_template: str
        self.subject_prompt_name: str | None
        self.subject_prompt_template, self.subject_prompt_name = self.cfg.indirect_get(
            subject_prompt_var
        )

        # Read dedicated LLM params
        self.enabled: bool = (
            validate_rewrite_mode(
                self.cfg.get_str("_QUERY_REWRITE.mode", "salient_fallback")
            )
            != "off"
        )
        self.temperature: float = self.cfg.get_float(
            "_QUERY_REWRITE.LLM_PARAM.temperature"
        )
        self.top_k: int = self.cfg.get_int("_QUERY_REWRITE.LLM_PARAM.top_k")
        self.top_p: float = self.cfg.get_float("_QUERY_REWRITE.LLM_PARAM.top_p")
        self.num_predict: int = self.cfg.get_int("_QUERY_REWRITE.LLM_PARAM.num_predict")
        self.ollama_uses_gpu: bool = bool(
            self.helpers.get_active_endpoint_args().get("OLLAMA_USES_GPU", True)
        )
        self.topic_confidence_threshold: float = self.cfg.get_float(
            "_QUERY_REWRITE.topic_confidence_threshold"
        )
        # Load spaCy for pronoun POS detection in rewrite-context validation.
        # Shares the same model name as GraphRetriever / RetrievalGate;
        # spaCy caches loaded models per process so there is no duplicate cost.
        if nlp is not None:
            self._nlp: Any = nlp
            self._nlp_injected: bool = True
        else:
            self._nlp_injected = False
            spacy_model_value, _ = self.cfg.indirect_get(
                "_GRAPH_INDEX.spacy_model",
                "en_core_web_sm",
            )
            spacy_model: str = str(spacy_model_value or "en_core_web_sm").strip()
            try:
                import spacy  # type: ignore[import-untyped]

                self._nlp = spacy.load(spacy_model)
            except OSError as exc:
                raise RuntimeError(
                    f"spaCy model '{spacy_model}' not found. "
                    "Run: python ./src/Scripts/SpacyLanguageModels.py install "
                    f"(or python -m spacy download {spacy_model})"
                ) from exc
        self._nlp_by_model: dict[str, Any] = {}

    def _nlp_for_session(self, session: Session, *, language: str | None = None) -> Any:
        """Return the spaCy pipeline matching the session retrieval language.

        Falls back to the default model when the language has no configured
        or installed spaCy package.
        """
        if getattr(self, "_nlp_injected", True):
            return self._nlp
        language = (
            str(language or getattr(session, "retrieval_language", "") or "")
            .strip()
            .lower()
        )
        if not language or language in {"english", "en"}:
            return self._nlp
        try:
            from Helpers.LanguageConfig import get_lang_name_to_code

            code = get_lang_name_to_code(self.cfg).get(language, language)
            models: dict[str, Any] = self.cfg.get_dict(
                "_SPACY_MODELS_BY_ACTIVE_LANGUAGE", {}
            )
            model_name = str(models.get(code, "") or "").strip()
        except Exception:
            return self._nlp
        if not model_name:
            return self._nlp
        cache: dict[str, Any] = getattr(self, "_nlp_by_model", None) or {}
        self._nlp_by_model = cache
        cached = cache.get(model_name)
        if cached is not None:
            return cached
        try:
            import spacy  # type: ignore[import-untyped]

            loaded = spacy.load(model_name)
        except OSError:
            self.pretty.write(
                "W",
                "QueryRewrite",
                f"spaCy model '{model_name}' for '{language}' not installed - "
                "using default model for pronoun detection.",
                color=BRIGHT_BROWN,
            )
            loaded = self._nlp
        self._nlp_by_model[model_name] = loaded
        return loaded

    def log_query_grammar(self, session: Session, query: str, *, language: str) -> None:
        """Log spaCy tokens and identifier recognition in the detected language."""
        nlp = self._nlp_for_session(session, language=language)
        tokens = [token for token in nlp(query) if not token.is_space]
        token_width = max((len(repr(token.text)) + 1 for token in tokens), default=0)
        pos_width = max((len(token.pos_) for token in tokens), default=0)
        tag_width = max((len(token.tag_) for token in tokens), default=0)
        dep_width = max((len(token.dep_) for token in tokens), default=0)
        rows = [
            f"{repr(token.text) + ':':<{token_width}} "
            f"POS={token.pos_:<{pos_width}} TAG={token.tag_:<{tag_width}} "
            f"DEP={token.dep_:<{dep_width}} MORPH={token.morph}"
            for token in tokens
        ]
        self.pretty.write(
            "D",
            "QueryRewrite",
            f"Original query: {query!r}\n"
            f"spaCy analysis ({language}):\n" + "\n".join(rows),
            color=BROWN,
        )
        identifiers = [match.group() for match in technical_identifiers(query)]
        self.pretty.write(
            "D",
            "QueryRewrite",
            f"Technical identifier detection: identified={bool(identifiers)}; "
            f"matches={identifiers!r}; query={query!r}",
            color=BROWN,
        )

    def _log_no_history_skip(self) -> None:
        """Report that history-dependent rewriting was skipped without context."""
        self.pretty.write(
            "I",
            "QueryRewrite",
            "No conversation history - skipping rewrite",
            color=BROWN,
        )

    @staticmethod
    def _extract_previous_user_utterance(last_doc_content: str) -> str:
        """Return the last user utterance recorded in a history document."""
        previous_user_utterance = ""
        for line in last_doc_content.splitlines():
            if line.startswith("USER:"):
                previous_user_utterance = line[len("USER:") :].strip()
        return previous_user_utterance

    def _build_rolling_topic_summary(
        self,
        session: Session,
        last_doc_content: str,
    ) -> str:
        """Build rewrite context when keyword/action splitting is disabled.

        Saved referents take precedence over the latest assistant response.
        """
        stored_referents: list[str] | None = getattr(
            session,
            "last_topic_referents",
            None,
        )
        if stored_referents:
            return "Key entities from previous turn: " + ", ".join(stored_referents)

        last_lines = last_doc_content.splitlines()
        asst_idx = next(
            (i for i, ln in enumerate(last_lines) if ln.startswith("ASSISTANT:")),
            -1,
        )
        if asst_idx >= 0:
            return "\n".join(last_lines[asst_idx:]).strip() or "(none)"
        return "(none)"

    @staticmethod
    def _strip_context_tag(text: str) -> str:
        """Remove a leading file or no-file marker from a history snippet."""
        stripped = text.strip()
        if stripped.startswith("[File:") or stripped.startswith("[No file"):
            idx = stripped.find("]")
            if idx != -1:
                stripped = stripped[idx + 1 :].strip()
        return stripped

    def _build_rewrite_options(self, session: Session) -> dict[str, Any]:
        """Build sampling options within the model's available context budget."""
        return build_sampling_options(
            temperature=self.temperature,
            top_k=self.top_k,
            top_p=self.top_p,
            num_predict=self.num_predict,
            num_ctx=self.tokenBudget.get_effective_context_limit(
                self.llm_model, session
            ),
            uses_gpu=self.ollama_uses_gpu,
        )

    def _reject_rewrite(
        self,
        session: Session,
        query: str,
        reason: str,
        *,
        failure_kind: str = "failed_rewrite",
    ) -> str:
        """Record a rejected rewrite and retain the original query."""
        mark_rewrite_failure(session, reason, failure_kind)
        if DebugHelper.check_session(session, 2900):
            self.pretty.write(
                "D",
                "QueryRewrite",
                f"Rewrite grounding: not evaluated (rewrite rejected earlier: {reason})",
                color=BROWN,
            )
        self.pretty.write(
            "W", "QueryRewrite", f"Rewrite blocked: {reason}", color=BRIGHT_BROWN
        )
        return query

    def _resolve_history_context(
        self,
        session: Session,
        *,
        original_query: str,
        previous_answer: str | None,
        previous_topic: str | None,
    ) -> tuple[list[Any], str, str] | str:
        """Resolve the history inputs for one rewrite attempt.

        A string return is the original-query fallback; otherwise the tuple
        contains compatible history documents, the previous utterance, and the
        rolling topic summary.
        """
        if previous_answer is not None:
            return [], "(not supplied)", previous_answer
        if previous_topic is not None:
            return [], previous_topic, previous_topic

        history_docs = fetch_rewrite_history(self.chatContext, session)
        if not history_docs:
            self._log_no_history_skip()
            return original_query
        last_doc_content = history_docs[-1].page_content
        return (
            history_docs,
            self._extract_previous_user_utterance(last_doc_content),
            self._build_rolling_topic_summary(session, last_doc_content),
        )

    def _parse_rewrite_response(
        self,
        session: Session,
        original_query: str,
        raw_result: dict[str, str],
        *,
        previous_answer: str | None,
        previous_topic: str | None,
    ) -> dict[str, Any] | str:
        """Parse and strip the LLM JSON payload, or return a grounded fallback.

        A string result is the caller-facing fallback query; a dictionary means
        the payload parsed successfully and the caller should continue.
        """
        raw = self._strip_context_tag(raw_result.get("content", ""))
        if not raw:
            self.pretty.write(
                "I",
                "QueryRewrite",
                "Empty response - using original query",
                color=BRIGHT_BROWN,
            )
            if previous_answer is not None or previous_topic is not None:
                return self._reject_rewrite(
                    session,
                    original_query,
                    "the reference rewrite failed because the model returned no content",
                )
            return original_query
        try:
            parsed: object = json.loads(raw)
            if not isinstance(parsed, dict):
                raise ValueError("rewrite response must be a JSON object")
            return cast(dict[str, Any], parsed)
        except (ValueError, TypeError):
            self.pretty.write(
                "I",
                "QueryRewrite",
                f"JSON parse failed - using original query. Raw: {raw[:120]}",
                color=BRIGHT_BROWN,
            )
            if previous_answer is not None or previous_topic is not None:
                return self._reject_rewrite(
                    session,
                    original_query,
                    "the reference rewrite failed because the model returned invalid JSON",
                )
            return original_query

    def rewrite(
        self,
        session: Session,
        *,
        strict_english: bool = False,
        strict_language: str | None = None,
        previous_topic: str | None = None,
        previous_answer: str | None = None,
    ) -> str:
        """Detect topic continuity and rewrite the user query for retrieval.

        Returns contextual_rewrite when the LLM determines the current
        utterance depends on the previous turn with sufficient confidence,
        standalone_rewrite otherwise. Falls back to the original query on
        parse failure or LLM error. When ``strict_english`` is True, appends
        an additional enforcement block to force English retrieval output;
        ``strict_language`` does the same for a native retrieval language.
        """
        # Performance logging
        self.perf_logger.log(
            "PromptRewrite.rewrite",
            "chat",
            f"start query rewrite original_len={len(session.query or '')}",
        )
        _t0 = time.perf_counter()

        # EXAMPLE: session.query = "does it have spines"
        original_query: str = session.query or ""
        # EXAMPLE: original_query = "does it have spines"

        session_rewrite_setting = getattr(session, "enable_query_rewrite", None)
        session_pronoun_setting = getattr(
            session,
            "enable_pronoun_substitution",
            None,
        )
        pronoun_substitution_enabled: bool = bool(
            True if session_pronoun_setting is None else session_pronoun_setting
        )

        # Reset one-shot underspecified flag from the previous turn.
        clear_rewrite_failure(session)

        if not rewrite_enabled(session, default_enabled=self.enabled):
            if session_rewrite_setting is not None:
                self.pretty.write(
                    "I",
                    "QueryRewrite",
                    "Query rewrite disabled for this turn.",
                    color=BROWN,
                )
            return original_query

        if session.force_skip_rewrite:
            self.pretty.write(
                "I",
                "QueryRewrite",
                "Topic switch flagged - skipping rewrite for this turn.",
                color=BROWN,
            )
            session.last_topic_referents = (
                None  # stale referents invalid after topic switch
            )
            return original_query

        if (
            previous_answer is None
            and previous_topic is None
            and getattr(session, "enable_keyword_action_splitter", False)
        ):
            previous_answer = self.chatContext.fetch_previous_answer(session)

        history_context = self._resolve_history_context(
            session,
            original_query=original_query,
            previous_answer=previous_answer,
            previous_topic=previous_topic,
        )
        if isinstance(history_context, str):
            return original_query
        history_docs, previous_user_utterance, rolling_topic_summary = history_context
        if DebugHelper.check_session(session, 2900):
            self.pretty.write(
                "D",
                "QueryRewrite",
                "History considered for query rewrite:\n"
                f"Previous user utterance: {previous_user_utterance}\n"
                f"Rolling topic summary / previous answer: {rolling_topic_summary}",
                color=BROWN,
            )
        formatted = self._build_topic_detect_prompt(
            session,
            original_query,
            previous_user_utterance,
            rolling_topic_summary,
            strict_english=strict_english,
            strict_language=strict_language,
            subject_context=previous_topic is not None,
        )
        ollama_options = self._build_rewrite_options(session)

        history_description = (
            "the latest compatible answer (1 turn)"
            if previous_answer is not None
            else (
                "the previous subject"
                if previous_topic is not None
                else f"{len(history_docs)} history turns"
            )
        )
        self.pretty.write(
            "I",
            "QueryRewrite",
            f"Topic detection using {history_description}",
            color=BROWN,
        )
        if strict_english:
            rewrite_mode = "strict English retry"
        elif strict_language:
            rewrite_mode = f"strict {strict_language} retry"
        else:
            rewrite_mode = "standard"
        self.pretty.write(
            "I",
            "LLM Plan",
            "Query rewrite: resolve pronoun/noun references from chat history "
            f"and output a standalone retrieval query ({rewrite_mode}).",
            color=BROWN,
        )

        try:
            result: dict[str, str] = self.llmCaller.call_llm(
                model=self.llm_model,
                prompt=formatted,
                options=ollama_options,
                answer_is_json=True,
                template_name=(
                    self.subject_prompt_name or "_PROMPT_SUBJECT_QUERY_RESOLUTION"
                    if previous_topic is not None
                    else self.prompt_name
                ),
                stage="Topic detect / query rewrite",
                purpose="Query rewrite",
                model_role="_ACTIVE_LLM_REWRITE_PROMPT",
            )
        except Exception as exc:
            self.pretty.write(
                "E",
                "QueryRewrite",
                f"LLM call failed - using original query: {exc}",
                color=BRIGHT_BROWN,
            )
            if previous_answer is not None or previous_topic is not None:
                return self._reject_rewrite(
                    session,
                    original_query,
                    "the reference rewrite failed because the model call failed",
                )
            return original_query

        parsed = self._parse_rewrite_response(
            session,
            original_query,
            result,
            previous_answer=previous_answer,
            previous_topic=previous_topic,
        )
        if isinstance(parsed, str):
            return parsed
        data = parsed

        try:
            failure_reason, failure_kind = self._reference_failure(
                data,
                original_query,
                rolling_topic_summary,
                self._nlp_for_session(session),
            )
        except ValueError as exc:
            failure_reason = f"the reference-resolution result was invalid: {exc}"
            failure_kind = "failed_rewrite"
        if failure_reason:
            if DebugHelper.check_session(session, 2900):
                self.pretty.write(
                    "D",
                    "QueryRewrite",
                    f"Model rewrite proposal rejected before grounding: {failure_reason}\n"
                    f"Reference decision: {data.get('reference_resolution')!r}\n"
                    f"Contextual rewrite: {data.get('contextual_rewrite')!r}\n"
                    f"Standalone rewrite: {data.get('standalone_rewrite')!r}",
                    color=BRIGHT_BROWN,
                )
            return self._reject_rewrite(
                session, original_query, failure_reason, failure_kind=failure_kind
            )

        # EXAMPLE (happy path) — LLM correctly identifies the pronoun dependency:
        #   {"depends_on_previous_turn": true, "confidence": 0.95,
        #    "reasoning": "'it' refers to 'blazingfast' from the previous turn",
        #    "contextual_rewrite": "does blazingfast have spines",
        #    "standalone_rewrite": "does blazingfast have spines",
        #    "salient_referents": ["blazingfast"]}
        #
        # EXAMPLE (failure path) — LLM incorrectly claims no dependency:
        #   {"depends_on_previous_turn": false, "confidence": 0.3,
        #    "reasoning": "query seems standalone",
        #    "contextual_rewrite": null,
        #    "standalone_rewrite": "does blazingfast have spines",
        #    "salient_referents": []}
        try:
            fields: RewriteFields = parse_rewrite_fields(data, original_query)
        except ValueError as exc:
            if previous_answer is not None or previous_topic is not None:
                return self._reject_rewrite(
                    session,
                    original_query,
                    f"the model returned invalid rewrite fields: {exc}",
                )
            self.pretty.write(
                "W",
                "QueryRewrite",
                f"Invalid rewrite fields - using original query: {exc}",
                color=BRIGHT_BROWN,
            )
            return original_query
        depends: bool = fields.depends
        confidence: float = fields.confidence
        reasoning: str = fields.reasoning
        contextual: str | None = fields.contextual
        standalone: str = self._strip_context_tag(fields.standalone)
        referents: list[str] = fields.referents
        # EXAMPLE (happy path): depends=True, confidence=0.95, referents=["blazingfast"]
        #   contextual="does blazingfast have spines"
        # EXAMPLE (failure path): depends=False, confidence=0.3, referents=[]
        #   contextual=None, standalone="does blazingfast have spines"

        # Persist referents for the next turn - they replace full ASSISTANT prose
        # as the rolling_topic_summary, keeping context compact and entity-focused.
        # Exception: if this turn turns out to be gate-blocked (underspecified), we
        # preserve the referents from the *previous* turn so the next real turn still
        # sees the correct entity anchor rather than a clarification message as context.
        previous_referents: list[str] | None = session.last_topic_referents
        session.last_topic_referents = referents if referents else None

        # spaCy yields Token objects, not dictionaries. For "Do they eat plants?",
        # the "they" token can have text="they", idx=3, pos_="PRON",
        # morph.get("Person")=["3"], and morph.get("Number")=["Plur"].
        nlp = self._nlp_for_session(session)
        resolution = data.get("reference_resolution")
        if pronoun_substitution_enabled and isinstance(resolution, dict):
            resolution_fields = cast(dict[str, object], resolution)
            if resolution_fields.get("status") == "resolved":
                # _reference_failure validated these names against the context.
                candidates = cast(list[str], resolution_fields["candidates"])
                original_doc = nlp(original_query)
                for token in original_doc:
                    # Only replace the token the model identified as the reference.
                    if (
                        token.text.casefold()
                        != str(resolution_fields["reference"]).casefold()
                    ):
                        continue
                    selection = is_elliptical_selection_pronoun(
                        token, original_doc, nlp=nlp
                    )
                    if candidates and (
                        selection or is_contextual_plural_pronoun(token, original_doc)
                    ):
                        # "Which eat plants?" -> "Which of cats and dogs eat plants?"
                        # "Do they eat plants?" -> "Do cats and dogs eat plants?"
                        # Other languages receive the names without English "of"/"and".
                        english = getattr(token, "lang_", "en") == "en"
                        members = (
                            ", ".join(candidates[:-1]) + " and " + candidates[-1]
                            if english and len(candidates) > 1
                            else ", ".join(candidates)
                        )
                        expanded = (
                            original_query[: token.idx]
                            + (token.text + " of " if selection and english else "")
                            + members
                            + original_query[token.idx + len(token.text) :]
                        )

                        def explicit_group_rewrite(rewrite: str | None) -> str:
                            """Keep a rewrite only if it preserves every group member."""
                            # Keep the model's rewrite only if it names every candidate;
                            # otherwise use the original query with the group inserted.
                            if rewrite and all(
                                contains_word(rewrite, name) for name in candidates
                            ):
                                return rewrite
                            return expanded

                        contextual = explicit_group_rewrite(contextual)
                        standalone = explicit_group_rewrite(standalone)
                        break
        pronoun_rewrite_locked_to_original = False
        if not pronoun_substitution_enabled:
            orig_doc_for_toggle = nlp(original_query)
            has_third_person_pronouns = any(
                is_unbound_third_person_reference(tok, orig_doc_for_toggle, nlp=nlp)
                for tok in orig_doc_for_toggle
            )
            if has_third_person_pronouns:
                depends = False
                contextual = None
                referents = []
                standalone = original_query
                pronoun_rewrite_locked_to_original = True
                self.pretty.write(
                    "I",
                    "QueryRewrite",
                    "Pronoun substitution disabled - keeping original pronoun form.",
                    color=BROWN,
                )

        # ----- Post-hoc rewrite-context validation (not answer grounding) -----
        # When depends=False and referents=[], check whether added content words
        # are supported by the query or conversation context. Unsupported words
        # cause a fallback to the original query with pronouns stripped.
        #
        # EXAMPLE (happy path): depends=True => condition is False => block skipped entirely.
        #   Execution jumps straight to the decision logic below.
        #
        # EXAMPLE (failure path): depends=False, referents=[] => condition is True => enter block.
        standalone_grounding = "not evaluated (standalone check not applicable)"
        if not depends and not referents and not pronoun_rewrite_locked_to_original:
            orig_doc = nlp(original_query)
            # Include elliptical selection ("which eat plants?"), not ordinary
            # interrogatives such as "what do hedgehogs eat?" or possessives
            # bound in the query ("do hedgehogs clean their spines?").
            orig_pronouns = {
                tok.text.lower()
                for tok in orig_doc
                if is_unbound_third_person_reference(tok, orig_doc, nlp=nlp)
            }
            # EXAMPLE: orig_pronouns = {"it"}  — spaCy tags "it" as PRON / Person=3
            if orig_pronouns:
                orig_words = lemma_terms(orig_doc, CONTENT_POS, min_length=3)
                # EXAMPLE: orig_words = {"have", "spines"}  ("it" is PRON, "does" < 3 chars)
                sa_words = lemma_terms(nlp(standalone), CONTENT_POS, min_length=3)
                # EXAMPLE: sa_words = {"blazingfast", "have", "spines"}
                invented = sa_words - orig_words
                # EXAMPLE: invented = {"blazingfast"}  — entity name not present in original query
                if invented:
                    # Distinguish genuine hallucinations from legitimate history resolutions.
                    # e.g. "can they fly?" after "do bees have stings?" → standalone="can bees fly?"
                    # "bee" is not in the original but IS in the chat history — not a hallucination.
                    history_words = lemma_terms(
                        nlp(rolling_topic_summary), CONTENT_POS, min_length=3
                    )
                    true_hallucinations = invented - history_words
                    if not true_hallucinations:
                        # All "invented" words are resolutions from context — accept the rewrite.
                        standalone_grounding = (
                            f"accepted {standalone!r}; added words supported by history: "
                            f"{sorted(invented)}"
                        )
                        self.pretty.write(
                            "I",
                            "QueryRewrite",
                            f"Standalone rewrite supported by history: resolved={sorted(invented)} — accepting rewrite",
                            color=BROWN,
                        )
                    else:
                        standalone_grounding = (
                            f"rejected {standalone!r}; unsupported words: "
                            f"{sorted(true_hallucinations)}"
                        )
                        rewrite_context_score = 1.0 - len(true_hallucinations) / max(
                            len(sa_words), 1
                        )
                        self.pretty.write(
                            "W",
                            "QueryRewrite",
                            f"Standalone rejected: rewrite_context_score={rewrite_context_score:.2f}"
                            f"  invented={sorted(true_hallucinations)} - falling back to sanitized original",
                            color=BRIGHT_BROWN,
                        )
                        # Pronoun is unresolvable — mark underspecified and fall back.
                        mark_rewrite_failure(
                            session,
                            f"the rewrite introduced unsupported words: "
                            f"{', '.join(sorted(true_hallucinations))}; "
                            f'proposed rewrite: "{standalone}"',
                            "ungrounded_rewrite",
                        )
                        # Restore previous referents so the NEXT real turn still sees
                        # the correct entity anchor rather than a clarification message.
                        session.last_topic_referents = previous_referents
                        # Sanitize: strip detected pronouns from original, collapse spaces
                        pronoun_re = re.compile(
                            rf"\b(?:{'|'.join(re.escape(p) for p in orig_pronouns)})\b",
                            re.IGNORECASE,
                        )
                        sanitized = pronoun_re.sub("", original_query)
                        # EXAMPLE: "does it have spines" -> "does  have spines" ("it" stripped)
                        sanitized = re.sub(r"\s{2,}", " ", sanitized).strip(" ,.")
                        # EXAMPLE: sanitized = "does have spines"  (double-space collapsed)
                        standalone = sanitized if sanitized else original_query
                        # EXAMPLE: standalone = "does have spines"  — safe fallback
                else:
                    standalone_grounding = (
                        f"not evaluated for added words; {standalone!r} "
                        "did not resolve the reference"
                    )
                    # Pronoun present, standalone rewrite introduced no new words at all
                    # (i.e. the pronoun was simply dropped). Without a resolved referent
                    # the query is underspecified.
                    mark_rewrite_failure(
                        session,
                        f"the rewrite did not identify a referent for "
                        f"{', '.join(sorted(orig_pronouns))}",
                        "missing_referent",
                    )
                    session.last_topic_referents = previous_referents
            else:
                # No context-bound pronouns — the query is already self-contained.
                # Discard the LLM's standalone_rewrite; when depends=False there is
                # no pronoun to resolve, so any entity the model adds is hallucinated
                # (e.g. "Do camels exist in Igel?" for "Do you have any information
                # about camels?" after a previous turn that mentioned Igel).
                standalone = original_query
                standalone_grounding = (
                    "not evaluated (self-contained query; original retained)"
                )

        if DebugHelper.check_session(session, 2900):
            self.pretty.write(
                "D",
                "QueryRewrite",
                f"Rewrite grounding (standalone): {standalone_grounding}",
                color=BROWN,
            )

        # Always log the JSON decision fields
        self.pretty.write(
            "I",
            "QueryRewrite",
            f"depends={depends}  confidence={confidence:.2f}  referents={referents}",
            color=BROWN,
        )
        self.pretty.write(
            "I",
            "QueryRewrite",
            f"reasoning: {reasoning!r}",
            color=BROWN,
        )

        threshold: float = self.topic_confidence_threshold

        # Decision logic
        # EXAMPLE (happy path): depends=True, confidence=0.95 >= threshold, contextual set
        #   => chosen = "does blazingfast have spines"  (pronoun resolved from history)
        # EXAMPLE (failure path after rewrite validation): standalone = "does have spines" (safe fallback)
        #   depends=False => falls to else branch => chosen = "does have spines"
        if depends and confidence >= threshold and contextual:
            chosen = self._strip_context_tag(contextual)
            label = ""
        elif depends and confidence >= threshold:
            # depends=True, confidence sufficient, but contextual_rewrite was null
            chosen = standalone
            label = " (standalone - contextual_rewrite was null)"
        else:
            chosen = standalone
            label = " (standalone - no prior context needed)"

        rewrite_context = (
            previous_answer if previous_answer is not None else previous_topic
        )
        if rewrite_context is not None:
            # Validate subject rewrites against the query and supplied context.
            allowed = surface_forms(nlp(original_query), nlp(rewrite_context))
            invented = unsupported_terms(
                nlp(chosen), allowed, CONTENT_POS, min_length=3
            )
            if invented:
                if DebugHelper.check_session(session, 2900):
                    self.pretty.write(
                        "D",
                        "QueryRewrite",
                        f"Rewrite grounding (subject): rejected {chosen!r}; "
                        f"unsupported words: {sorted(invented)}",
                        color=BROWN,
                    )
                self.pretty.write(
                    "W",
                    "QueryRewrite",
                    f"Subject rewrite rejected: content absent from query and rewrite context {sorted(invented)}",
                    color=BRIGHT_BROWN,
                )
                session.last_topic_referents = previous_referents
                mark_rewrite_failure(
                    session,
                    f"the rewrite introduced unsupported words: {', '.join(sorted(invented))}; "
                    f'proposed rewrite: "{chosen}"',
                    "ungrounded_rewrite",
                )
                chosen = original_query
            elif DebugHelper.check_session(session, 2900):
                self.pretty.write(
                    "D",
                    "QueryRewrite",
                    f"Rewrite grounding (subject): accepted {chosen!r}; "
                    "content supported by query and supplied context",
                    color=BROWN,
                )
        elif DebugHelper.check_session(session, 2900):
            self.pretty.write(
                "D",
                "QueryRewrite",
                "Rewrite grounding (subject): not evaluated (no supplied subject context)",
                color=BROWN,
            )

        if chosen.lower() == original_query.lower():
            self.pretty.write(
                "I",
                "QueryRewrite",
                f"Query unchanged{label}",
                color=BRIGHT_BROWN,
            )
        else:
            self.pretty.write(
                "I",
                "QueryRewrite",
                f"'{original_query}' -> '{chosen}'{label}",
                color=BRIGHT_BROWN,
            )
            self.pretty.write(
                "I",
                "QueryRewrite",
                f"Final query: {chosen}",
                color=BRIGHT_BROWN,
            )
            if not label and rewrite_context is None:  # history-based rewrite
                self.pretty.write(
                    "I",
                    "QueryRewrite",
                    "If the answer does not match your intent, set rewrite_context=1 or use_chat_context=false.",
                    color=BROWN,
                )

        if DebugHelper.check_session(session, 6000):
            self.pretty.write(
                "D",
                "QueryRewrite",
                f"Topic-detect prompt:\n{formatted}",
                color=BROWN,
            )

        # Performance logging stop
        elapsed = time.perf_counter() - _t0
        self.perf_logger.log(
            "PromptRewrite.rewrite",
            "chat",
            f"stop  query rewrite chosen={chosen[:50]!r} elapsed={elapsed:.3f}s",
        )

        return chosen
