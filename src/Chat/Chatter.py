import logging
import os
import re
from copy import copy
from datetime import datetime
from html import escape
from typing import TYPE_CHECKING, Any, Callable, Dict

from langchain_core.prompts import PromptTemplate

from AI.AIHelpers import AIHelpers
from AI.LLMCaller import LLMCaller
from AI.ModelOutputAdapter import ModelOutput, ModelOutputAdapter
from AI.ModelsCache import ModelsCache
from AI.TensorHelpers import TensorHelpers
from AI.TokenBudget import TokenBudget
from Algos.Masker import Masker
from Chat.ChatContext import ChatContext
from Chat.CommandProcessor import CommandProcessor
from Chat.ConfidenceEvaluator import AnswerConfidenceResult
from Chat.ContextSummarizer import ContextSummarizer
from Chat.FileSelector import FileSelector
from Chat.Query.ChatHistoryMetadata import ChatHistoryMetadata
from Chat.Query.PendingClarification import PendingClarificationStore
from Chat.Query.PromptRewrite import PromptRewrite
from Chat.Query.ReferentResolver import Mention, ReferentResolver
from Chat.QueryParts import QueryParts
from Chat.RAGChatImpl import RAGChatImpl
from Commons.Exceptions import (CollectionNotFoundError, LLMResultError,
                                QueryTranslationError)
from Compliance.BannedPhraseCollector import BannedPhraseCollector
from Config.Config import Config
from Globals.Globals import Globals
from Globals.Session import Session
from Grounding.Grounder import Grounder, LanguageDetector
from Gui.Colors import BRIGHT_CYAN, CYAN, ORANGE, RED, RESET, YELLOW
from Gui.GroundedAnswerHtmlRenderer import GroundedAnswerHtmlRenderer
from Gui.PrettyWriter import PrettyWriter
from Gui.RichAnswerRenderer import (ANSWER_META_SEPARATOR, RichAnswerRenderer,
                                    format_compliance_checks)
from Gui.ScoreDigest import ScoreDigest
from Gui.Symbols import Symbols
from Helpers.ConfidenceLogger import ConfidenceLogger
from Helpers.CSVWriter import CSVWriter
from Helpers.DebugHelper import DebugHelper
from Helpers.FileUtils import FileUtils
from Helpers.Helpers import Helpers
from Helpers.QualityDimensionEvaluator import QualityDimensionEvaluator
from Helpers.SourcePathLinkifier import SourcePathLinkifier
from Orchestrator.FlowVisionalizer import FlowVisionalizer

if TYPE_CHECKING:
    from Chat.LocalDocsServer import LocalDocsServer


_LIST_OR_TABLE_REQUEST = re.compile(
    r"\b(?:use|create|make|give|provide|show|return|format|output|generate|write)"
    r"\s+(?:(?:me|it|them|the results|a|an|the|markdown|numbered|bulleted|comparison)\s+){0,4}"
    r"(?:list|table|bullets)\b"
    r"|\b(?:as|in)\s+(?:a\s+)?(?:(?:markdown|numbered|bulleted|comparison)\s+)?"
    r"(?:list|table|bullets)\b"
    r"|\b(?:bullet points|(?:bulleted|numbered|markdown) list|markdown table)\b"
    r"|(?:^|[.!?;]\s*)\s*(?:please\s+)?list\s+\w"
    r"|\b(?:and|then|please)\s+list\s+\w",
    re.IGNORECASE,
)
_EVIDENCE_REQUEST = re.compile(
    r"\bevidence phrases?\b|\bwith\s+(?:supporting\s+)?evidence\b"
    r"|\b(?:add|include|give|provide|show|quote)"
    r"\s+(?:\w+\s+){0,3}(?:evidence|quotes?|excerpts?)\b",
    re.IGNORECASE,
)


def _inherited_subject_mentions(
    session: Session,
    context: ChatContext,
    nlp: Any,
    subject: str,
) -> list[Mention] | None:
    docs = context.fetch_context_docs(session)
    if not docs:
        return None
    latest = docs[-1]
    meta = latest.metadata
    if (
        not isinstance(meta.get("subject_web_search"), bool)
        or not isinstance(meta.get("subject_fetch_page_content"), bool)
        or meta.get("subject_web_search") != bool(session.web_search)
        or meta.get("subject_fetch_page_content") != bool(session.fetch_page_content)
    ):
        return None
    original = meta.get("query_user_original")
    turn_content = context.split_history_turn(latest.page_content, original)
    encoded = meta.get("conversation_metadata")
    turn = meta.get("turn_index")
    if turn_content is None or not isinstance(original, str) or encoded is None:
        return None
    try:
        if type(turn) is not int:
            raise ValueError("invalid inherited history turn")
        annotations = ChatHistoryMetadata.from_history(
            encoded,
            turn,
            original,
            turn_content[2],
            nlp,
            resolved_subject=meta.get("resolved_subject_query"),
            expanded_query=meta.get("referent_expanded_query"),
        )
    except ValueError as exc:
        context.pretty.write(
            "W", "ChatContext", f"Cannot reuse inherited subject annotations: {exc}"
        )
        return None
    return annotations.subjects if annotations.subject_query == subject else None


def _build_history_metadata(
    session: Session,
    context: ChatContext,
    rewriter: PromptRewrite,
    query: str,
    answer: str,
) -> str | None:
    """Prepare annotations before storing a completed turn."""
    nlp = rewriter._nlp_for_session(  # pyright: ignore[reportPrivateUsage]
        session, language=session.user_language
    )
    split = session.keyword_action_split
    resolved_subject = str(session.resolved_subject_query or "").strip()
    resolution = session.referent_resolution
    expanded = resolution.get("expanded_query") if resolution else None
    expanded_query = str(
        expanded if isinstance(expanded, str) else session.referent_expanded_query or ""
    ).strip()
    if resolved_subject:
        subject_query, subject_source = resolved_subject, "resolved"
    elif (
        expanded_query
        and resolution
        and resolution.get("status")
        in ("resolved", "resolved_by_fallback", "not_needed")
    ):
        subject_query, subject_source = expanded_query, "expanded"
    else:
        subject_query, subject_source = (query, "original") if query else ("", "")
    inherited_mentions = (
        _inherited_subject_mentions(session, context, nlp, subject_query)
        if session.subject_reuse_eligible and subject_query
        else None
    )
    annotations = ChatHistoryMetadata.create(
        ReferentResolver(nlp=nlp, session=session),
        context.turn_index + 1,
        query,
        context._clean_assistant_response(
            answer
        ).strip(),  # pyright: ignore[reportPrivateUsage]
        (split.action_part or "") if split is not None else "",
        resolution,
        subject_query=subject_query,
        subject_source=subject_source,
        inherited_subject=session.subject_reuse_eligible,
        inherited_mentions=inherited_mentions,
    )
    try:
        return annotations.serialize()
    except ValueError as exc:
        # A long answer remains available through the normal raw-history path.
        context.pretty.write(
            "W", "ChatContext", f"History annotations not stored: {exc}"
        )
        return None


def _store_chat_turn(
    chatter: "Chatter", session: Session, query: str, answer: str
) -> None:
    if not session.use_chat_context:
        return
    metadata = _build_history_metadata(
        session, chatter.chatContext, chatter.rag.promptRewrite, query, answer
    )
    chatter.chatContext.add_chat_turn(session, query, answer, metadata_json=metadata)


class AnswerMarkdownBox:
    """Render answer Markdown in a blockquote, leaving source metadata outside."""

    def __init__(self) -> None:
        self.started = False
        self.pending = ""
        self.probing = True
        self.in_sources = False
        self.fence_char = ""
        self.fence_length = 0
        self.first_content_line = True
        self.box_line_start = True

    def append(self, text: str) -> str:
        if not text:
            return ""
        output = [] if self.started else ["**Answer:**\n\n"]
        self.started = True
        for char in text:
            if self.in_sources:
                output.append(char)
            elif self.probing:
                self.pending += char
                if char == "\n":
                    output.append(self._finish_line())
                elif not self._could_be_special_line(self.pending):
                    output.append(self._quote(self.pending))
                    if self.pending.strip():
                        self.first_content_line = False
                    self.pending = ""
                    self.probing = False
            else:
                output.append(self._quote(char))
                if char == "\n":
                    self.probing = True
        return "".join(output)

    def finish(self) -> str:
        result = self._finish_line() if self.pending else ""
        if self.started and not self.in_sources:
            result += "\n" if self.box_line_start else "\n\n"
            self.in_sources = True
        return result

    def _quote(self, text: str) -> str:
        output: list[str] = []
        for char in text:
            if self.box_line_start:
                output.append("> ")
                self.box_line_start = False
            output.append(char)
            if char == "\n":
                self.box_line_start = True
        return "".join(output)

    @staticmethod
    def _could_be_special_line(text: str) -> bool:
        stripped = text.lstrip(" \t")
        if not stripped:
            return len(text) <= 3
        if stripped[0] in "#`~":
            return True
        prefix = stripped.lower()
        return "metadata used:".startswith(prefix) or (
            prefix.startswith("metadata used:")
            and not prefix[len("metadata used:") :].strip()
        )

    def _finish_line(self) -> str:
        line = self.pending
        self.pending = ""
        stripped = line.rstrip("\r\n")
        if self.first_content_line and re.fullmatch(
            r"[ \t]*#{1,6}[ \t]+answer[ \t]*:?[ \t]*", stripped, re.IGNORECASE
        ):
            self.first_content_line = False
            return ""
        if stripped.strip():
            self.first_content_line = False
        fence = re.match(r"^ {0,3}(`{3,}|~{3,})(.*)$", stripped)
        if fence:
            marker, suffix = fence.groups()
            if not self.fence_char:
                self.fence_char, self.fence_length = marker[0], len(marker)
            elif (
                marker[0] == self.fence_char
                and len(marker) >= self.fence_length
                and not suffix.strip()
            ):
                self.fence_char = ""
        if (
            not self.fence_char
            and stripped.strip()
            and Grounder.extract_answer_section("body\n" + stripped) == "body"
        ):
            self.in_sources = True
            return ("\n" if self.box_line_start else "\n\n") + line
        return self._quote(line)


class Chatter:
    def __init__(self) -> None:
        self.local_docs_server: LocalDocsServer | None = None
        # your core components
        self.globalsInstance: Globals = Globals()
        self.helpers: Helpers = Helpers()
        self.cfg: Config = Config()
        self.fileUtils: FileUtils = FileUtils()
        self.tensorHelpers: TensorHelpers = TensorHelpers()
        self.aiHelpers: AIHelpers = AIHelpers()
        self.models_cache: ModelsCache = ModelsCache()
        logger_name = self.cfg.get_str("_FRIENDLY_NAME", "RAGChat", silent=True)
        self.logger: logging.Logger = self.helpers.setup_logger(logger_name)
        self.globalsInstance.set_logger(self.logger)
        self.pretty: PrettyWriter = PrettyWriter()
        self.pretty_always: PrettyWriter = PrettyWriter(always_on=True)
        self.queryParts: QueryParts = QueryParts()
        self.csvWriter: CSVWriter = CSVWriter()
        self.confidence_logger: ConfidenceLogger = ConfidenceLogger()
        self.bannedPhraseCollector: BannedPhraseCollector = BannedPhraseCollector()
        self.llm_model: str = self.helpers.get_model_args("_ACTIVE_LLM")["MODEL"]
        endpoint_args = self.helpers.get_active_endpoint_args()
        self.is_streaming: bool = endpoint_args.get("STREAMING_REQ", False)
        self.ollama_uses_gpu: bool = endpoint_args.get("OLLAMA_USES_GPU", True)
        self.prompt: str
        self.prompt_name: str | None
        # Indirect call
        prompt_var: str = self.helpers.get_model_args("_ACTIVE_LLM")["PROMPT_CHAT"]
        self.prompt, self.prompt_name = self.cfg.indirect_get(prompt_var)

        self.cp: CommandProcessor = CommandProcessor()
        self.rag: RAGChatImpl = RAGChatImpl()
        self.chatContext: ChatContext = ChatContext()
        self.llmCaller: LLMCaller = LLMCaller()
        self.modelOutputAdapter: ModelOutputAdapter = ModelOutputAdapter()
        self.masker: Masker = Masker()
        self.answer_renderer: RichAnswerRenderer = RichAnswerRenderer()
        self.tokenBudget: TokenBudget = TokenBudget()
        self.grounder: Grounder = Grounder()

    def run(
        self,
        session: Session,
        *,
        apiChunkHandler: Callable[[str], None] | None = None,
        is_streaming: bool | None = None,
        original_query: str | None = None,
    ) -> tuple[bool, str | None]:
        command, argument = self.rag.parse_chat_command(session.query or "")
        if command == "flow":
            as_text = apiChunkHandler is not None or session.is_service
            if argument:
                message = "flow: does not accept arguments."
                if not as_text:
                    self.pretty.write("W", "Flow", message)
            else:
                message = self.show_flow(session, as_text=as_text)
            if apiChunkHandler is not None and message:
                apiChunkHandler(message)
            return True, message or None
        with FlowVisionalizer.scope(session, self.pretty, include_answer=True):
            return Chatter._run_flow(
                self,
                session,
                apiChunkHandler=apiChunkHandler,
                is_streaming=is_streaming,
                original_query=original_query,
            )

    def show_flow(self, session: Session, *, as_text: bool = False) -> str:
        """Show the current effective flow without executing a retrieval turn."""
        preview_session = copy(session)
        overrides = self.rag.orchestrator.orchestratorOverrides
        profile = overrides.resolve_orchestration_flow_profile(preview_session)
        profile = overrides.resolve_effective_flow_profile_for_session(
            preview_session, profile
        )
        lines: list[str] = []
        visualizer = FlowVisionalizer(
            self.pretty,
            include_answer=True,
            line_sink=lines.append if as_text else None,
        )
        visualizer.chart(profile, preview_session)
        return "```text\n" + "\n".join(lines) + "\n```" if as_text else ""

    def _run_flow(
        self,
        session: Session,
        *,
        apiChunkHandler: Callable[[str], None] | None = None,
        is_streaming: bool | None = None,
        original_query: str | None = None,
    ) -> tuple[bool, str | None]:
        """Run the RAG pipeline for *session* and return ``(success, answer)``.

        Parameters
        ----------
        session:
            Per-request state (collection, query, strategy, …).
        apiChunkHandler:
            Optional callback that receives streamed content tokens.
        is_streaming:
            Override the config default for ``_MODELS.ollama._OLLAMA.STREAMING_REQ``.
            When *None* the config value is used.
        original_query:
            Original CLI input, before any document selection changes the command.
        """
        session.answer_grounding_verified = False
        session.final_answer_check_md = ""
        session.browser_answer_content = ""
        session.last_answer_content = None
        streaming = self.is_streaming if is_streaming is None else is_streaming
        display_query = original_query if original_query is not None else session.query
        if apiChunkHandler is not None or getattr(session, "is_service", False):
            display_query = None

        cli_web_notice = (
            Helpers.web_search_notice(session)
            if self.cfg.get_str("_FRIENDLY_NAME") == "RAGChat"
            else ""
        )
        command, argument = self.rag.parse_chat_command(session.query or "")
        session.summarize = command == "summarize"
        if command == "summarize":
            return self._run_document_summary(
                session, argument, apiChunkHandler, display_query, cli_web_notice
            )

        missing = [
            name
            for name, val in (
                ("fetch_k", session.retriever_k),
                ("max_output_tokens", session.max_output_tokens),
                ("temperature", session.temperature),
                ("top_k", session.top_k),
                ("top_p", session.top_p),
                ("query", session.query),
            )
            if val is None
        ]
        if missing:
            raise ValueError(f"Session fields not set: {', '.join(missing)}")

        # Pyright can't narrow through the dynamic loop above — bind non-None locals.
        temperature: float = session.temperature  # type: ignore[reportAssignmentType]
        top_k: float = session.top_k  # type: ignore[reportAssignmentType]
        top_p: float = session.top_p  # type: ignore[reportAssignmentType]
        query: str = argument if command == "new" else session.query  # type: ignore[reportAssignmentType]

        prompt = PromptTemplate.from_template(self.prompt)
        try:
            context, length = self.rag.retrieve(session)
        except CollectionNotFoundError as exc:
            FlowVisionalizer.finish_session(session)
            self.pretty.write("I", "", f"Chatter RAG Query LMM: {self.llm_model}")
            detail = str(exc)
            self.pretty.write("W", "Collection", detail, color=RED)
            message = (
                "Collection unavailable. Select an existing collection and retry."
                if apiChunkHandler is not None or session.is_service
                else detail
            )
            session.indexed_query_error = message
            if apiChunkHandler is not None:
                apiChunkHandler(message)
            self.confidence_logger.flush_turn_csv(
                session,
                outcome="collection_unavailable",
                answer_text=message,
            )
            return False, message
        except QueryTranslationError as exc:
            FlowVisionalizer.finish_session(session)
            self.pretty.write("I", "", f"Chatter RAG Query LMM: {self.llm_model}")
            message = f"Retrieval stopped: {exc}"
            session.indexed_query_error = message
            self.pretty.write("E", "QueryPlan", message)
            if apiChunkHandler is not None:
                apiChunkHandler(message)
            self.confidence_logger.flush_turn_csv(
                session,
                outcome="translation_error",
                answer_text=message,
            )
            return False, message
        query_notice: str = self._build_query_notice(session, query)
        if query_notice:
            display_query = None

        if length == 0:
            FlowVisionalizer.finish_session(session)
            self.pretty.write("I", "", f"Chatter RAG Query LMM: {self.llm_model}")
            if (
                getattr(session, "rewrite_was_underspecified", False)
                and not getattr(session, "final_query_compliance_blocked", False)
                and session.clarification_response
            ):
                choices = PendingClarificationStore(self.chatContext).save(session)
                if choices:
                    session.clarification_response += (
                        "\nPlease choose one: " + ", ".join(choices) + "."
                    )
                    self.confidence_logger.log_step(
                        session,
                        step_name="pending clarification",
                        status="saved",
                        confidence_level="N/A",
                        detail=f"choices: {choices!r}",
                        source="referent_resolution",
                    )
            success, response_text = self._handle_no_results(
                session,
                query,
                query_notice,
                apiChunkHandler,
                display_query,
                cli_web_notice,
            )
            self.confidence_logger.flush_turn_csv(
                session,
                outcome="no_results",
                answer_text=response_text or "",
            )
            return success, response_text

        # Resolve the prompt with actual values. Retrieval runs in English,
        # but response language follows user preference / detected user language.
        response_language: str = (
            session.preferred_response_language
            or getattr(session, "user_language", None)
            or "english"
        )
        split = getattr(session, "keyword_action_split", None)
        mark_text_enabled = bool(getattr(session, "mark_text", False))
        flow_grounding_enabled = bool(getattr(session, "enable_grounding", True))
        grounding_enabled = mark_text_enabled and flow_grounding_enabled
        answer_query = session.query or query
        if split is not None:
            action_instruction = ""
            if split.action_part is not None:
                action_instruction = self.cfg.get_str(
                    "_PROMPT_KEYWORD_ACTION_OPERATION"
                ).format(action_part=split.action_part)
            answer_query = self.cfg.get_str("_PROMPT_KEYWORD_ACTION_ANSWER").format(
                user_query=query,
                answer_instruction=split.answer_instruction,
                action_instruction=action_instruction,
            )
            resolved_subject = getattr(session, "resolved_subject_query", None)
            if resolved_subject:
                answer_query += "\n\nResolved information subject:\n" + resolved_subject
        if grounding_enabled:
            request = "\n".join(
                filter(
                    None,
                    (
                        query,
                        (
                            getattr(session, "final_retrieval_query", None)
                            if split is not None
                            else getattr(session, "history_rewrite_input_query", None)
                        ),
                        split.action_part if split is not None else None,
                    ),
                )
            )
            if _LIST_OR_TABLE_REQUEST.search(request) and not (
                _EVIDENCE_REQUEST.search(request)
                or _EVIDENCE_REQUEST.search(answer_query)
            ):
                answer_query += "\n\nAdd evidence phrases."
        formatted = prompt.format(
            context=context,
            input=answer_query,
            response_language=response_language,
        )
        query_notice = self._build_query_notice(
            session, query, rendered_query=answer_query
        )
        if query_notice:
            display_query = None
        effective_ctx, resolved_output = self._resolve_token_params(session, formatted)
        session.max_output_tokens = resolved_output

        self.pretty.write(
            "I",
            "Resolved token params",
            f"max_output_tokens(api: max_tokens)={resolved_output}  "
            f"num_ctx={effective_ctx}  "
            f"(override: max_tokens={session.max_output_tokens_override}  "
            f"num_ctx={session.context_size_override})",
        )

        # Build the unified Ollama options dict: session params + any extra options from API
        ollama_options: dict[str, Any] = {
            "temperature": temperature,
            "top_k": top_k,
            "top_p": top_p,
            "num_predict": session.max_output_tokens,
            "num_ctx": effective_ctx,
        }
        if not self.ollama_uses_gpu:
            ollama_options["num_gpu"] = 0
        if session.extraOllamaOptions:
            ollama_options.update(session.extraOllamaOptions)

        will_apply_grounding = apiChunkHandler is not None and grounding_enabled

        # Build chunk handler — wraps real-time streaming to API client when grounding is off
        handler = self.llmCaller.make_on_chunk(ollama_options)
        answer_box = AnswerMarkdownBox()
        if apiChunkHandler is not None and streaming and not will_apply_grounding:
            base_handler: Callable[[Dict[str, str]], None] = handler
            api_fn: Callable[[str], None] = apiChunkHandler

            def wrapped(
                chunk: Dict[str, str],
                bh: Callable[[Dict[str, str]], None] = base_handler,
                af: Callable[[str], None] = api_fn,
            ) -> None:
                bh(chunk)
                af(answer_box.append(chunk.get("content", "")))

            handler = wrapped

        # Emit pre-stream notices to API client
        web_warning: str = ""
        web_mode: str = str(os.environ.get("WEB_SEARCH_MODE", "0")).strip().lower()
        if getattr(session, "web_search", False) and web_mode == "1":
            web_warning = (
                "\u26a0\ufe0f **Internet access is enabled** "
                "\u2014 this answer may include live web search results.\n\n---\n\n"
            )
            if apiChunkHandler is not None:
                apiChunkHandler(web_warning)
        if (
            query_notice
            and apiChunkHandler is not None
            and streaming
            and not will_apply_grounding
        ):
            apiChunkHandler(query_notice)

        if mark_text_enabled and not flow_grounding_enabled:
            session.marked_documents = []

        if will_apply_grounding and not streaming:
            self.pretty.write(
                "I",
                "Call LLM streaming:",
                "False \u2014 document grounding active (mark_text=True, streaming downgraded)",
                color=ORANGE,
            )

        llm_plan_detail = (
            "Answer generation: producing the final grounded response from retrieved context chunks."
            if grounding_enabled
            else "Answer generation: producing the final response from retrieved context chunks."
        )
        self.pretty.write(
            "I",
            "LLM Plan",
            llm_plan_detail,
        )

        FlowVisionalizer.print_label(session, "F50", "started")
        llm_result = self.llmCaller.call_llm(
            self.llm_model,
            formatted,
            ollama_options,
            answer_is_json=True,
            template_name=self.prompt_name,
            on_chunk=handler,
            streaming=streaming,
            stage="Run user prompt",
            purpose="Inference",
            top_level_params=session.ollamaTopLevelParams,
        )
        if apiChunkHandler is not None and streaming and not will_apply_grounding:
            apiChunkHandler(answer_box.finish())

        if isinstance(llm_result, dict) and "error" in llm_result:  # type: ignore[reportUnnecessaryIsInstance]
            FlowVisionalizer.print_label(
                session, "F50", "failed: model returned an error"
            )
            FlowVisionalizer.finish_session(session)
            msg = f"LLM error: {llm_result['error']}"
            self.pretty.write("E", "LLM", msg, color=RED)
            raise LLMResultError(msg)

        answer: ModelOutput = self.modelOutputAdapter.interpret(
            llm_result,
            self.llm_model,
            is_compliance=False,
            is_streaming=streaming,
        )
        content: str = answer.content or ""

        FlowVisionalizer.print_label(session, "F51", "started")
        answer_blocked = self._check_answer_compliance(session, answer, content)
        if answer_blocked:
            FlowVisionalizer.abort(session, "answer blocked by compliance filter")
            FlowVisionalizer.finish_session(session)
            self.pretty.write("I", "", f"Chatter RAG Query LMM: {self.llm_model}")
            if apiChunkHandler is None:
                if query_notice:
                    self.print_llm_answer(
                        query_notice.replace("\n\n---\n\n", "\n\n").removesuffix(
                            "\n---\n\n"
                        ),
                        self.terminal_line_size,
                    )
                query_check = getattr(session, "final_prompt_check_md", "")
                answer_check = getattr(session, "final_answer_check_md", "")
                if query_check or answer_check:
                    self.print_llm_answer(
                        "\n\n---\n### Filter chain algo results\n\n"
                        + format_compliance_checks(query_check, answer_check),
                        self.terminal_line_size,
                        section_separator=bool(query_notice),
                    )
            self.confidence_logger.flush_turn_csv(
                session,
                outcome="blocked_compliance",
                answer_text="",
            )
            return False, None

        if apiChunkHandler is None:
            session.browser_answer_content = self.masker.mask(content)

        grounding_notice: str = ""
        skip_grounding_for_short_answer: bool = False
        unverified_output: bool = False
        partially_grounded: bool = False
        session.grounding_proxy_text = ""
        session.grounding_proxy_sentences = {}
        if grounding_enabled:
            if DebugHelper.check_session(session, 3000):
                self.pretty.write(
                    "D",
                    "Grounding",
                    f"Inference answer before grounding validation:\n{content}",
                    color=CYAN,
                )
            chunk_texts_for_grounding: list[str] = list(
                getattr(session, "chunk_texts_for_grounding", []) or []
            )
            grounded = True
            if self.grounder.is_answer_too_short(content):
                self.pretty.write(
                    "I",
                    "Grounding",
                    "Answer too short for reliable sentence-level grounding; "
                    "returning ungrounded answer.",
                    color=ORANGE,
                )
                grounding_notice = self.grounder.short_answer_notice()
                skip_grounding_for_short_answer = True
                # Ensure no stale highlighted docs are shown from a previous query.
                session.marked_documents = []
            else:
                FlowVisionalizer.print_label(session, "F52", "started")
                grounded = self.grounder.has_grounded_evidence(
                    session,
                    content,
                    chunk_texts_for_grounding,
                    response_language,
                    self._grounding_language_detector(session),
                )
            if not skip_grounding_for_short_answer and not grounded:
                web_leg_enabled = bool(getattr(session, "web_search", False)) or (
                    str(getattr(session, "retrieve_mode", "") or "").upper() == "WEB"
                )
                unverified_output = True
                partially_grounded = self.grounder.has_grounded_parts(
                    session,
                    content,
                    chunk_texts_for_grounding
                    + self.grounder.collect_web_texts(session),
                )
                grounding_notice = self.grounder.unverified_answer_notice(
                    partial=partially_grounded
                )
                disposition = "generated answer shown unverified"
                self.pretty.write(
                    "W",
                    "Grounding",
                    f"Grounding requirements were not satisfied by retrieved context; {disposition}.",
                    color=ORANGE,
                )
                if not web_leg_enabled and not partially_grounded:
                    self.rag.confidenceEvaluator.store_answer_confidence(
                        session,
                        list(session.last_chosen_chunks),
                        note=(
                            f"grounding failed; {disposition}. "
                            "Retrieval metrics describe selected chunks, not verified answer support"
                        ),
                        emit=False,
                        grounding_failed=True,
                    )
                confidence = session.answer_confidence_result
                if confidence is None:
                    raise ValueError("Retrieval did not populate answer confidence")
                self.confidence_logger.log_step(
                    session,
                    step_name="grounding evidence check",
                    status="partially_verified" if partially_grounded else "unverified",
                    confidence_level=confidence.level if partially_grounded else "LOW",
                    confidence_score=confidence.score if partially_grounded else 0.0,
                    detail=(
                        "answer partially grounded; calculated confidence retained; "
                        if partially_grounded
                        else "answer did not satisfy grounding requirements; "
                    )
                    + disposition,
                    source="grounding",
                )
            elif not skip_grounding_for_short_answer:
                session.answer_grounding_verified = True

        _store_chat_turn(self, session, query, content)

        # Post-process answer content
        masked_content = self.masker.mask(content)
        cli_answer = masked_content
        answer.content = masked_content
        if grounding_notice:
            answer.content = grounding_notice + answer.content
            cli_answer = grounding_notice + cli_answer
        if apiChunkHandler is not None:
            box = AnswerMarkdownBox()
            answer.content = box.append(answer.content) + box.finish()
        if query_notice:
            answer.content = query_notice + answer.content
            cli_answer = query_notice + cli_answer
        if web_warning and apiChunkHandler is not None:
            answer.content = web_warning + answer.content
            cli_answer = web_warning + cli_answer
        if apiChunkHandler is None:
            answer.content = SourcePathLinkifier.linkify_source_paths_md(
                answer.content, allow_local_file_uri=True
            )
            cli_answer = answer.content

        confidence = session.answer_confidence_result
        if confidence is None:
            raise ValueError("Retrieval did not populate answer confidence")
        self._evaluate_answer_quality(session, confidence, cli_answer)
        unboxed_answer = cli_answer

        # Ground the original answer text, then mask only its CLI rendering.
        if grounding_enabled and not skip_grounding_for_short_answer:
            local_chunk_texts: list[str] = list(
                getattr(session, "chunk_texts_for_grounding", []) or []
            )
            web_chunk_texts = self.grounder.collect_web_texts(session)
            evidence_texts: list[str] = local_chunk_texts + web_chunk_texts
            if evidence_texts:
                FlowVisionalizer.print_label(session, "F54", "started")
                grounded_cli = self.grounder.mark_answer_cli(
                    session,
                    content,
                    evidence_texts,
                    sentence_translations=session.grounding_proxy_sentences,
                    text_transform=self.masker.mask,
                )
                cli_prefix = ""
                if web_warning and apiChunkHandler is not None:
                    cli_prefix += web_warning
                cli_prefix += query_notice + grounding_notice
                cli_answer = cli_prefix + grounded_cli
                if apiChunkHandler is None:
                    cli_answer = SourcePathLinkifier.linkify_source_paths_md(
                        cli_answer, allow_local_file_uri=True
                    )
                if grounded_cli == masked_content and DebugHelper.check_session(
                    session, 3000
                ):
                    self.pretty.write(
                        "D",
                        "Grounding",
                        "Grounding active but no sentence-level overlap met thresholds "
                        "for CLI marking",
                        color=CYAN,
                    )
            elif DebugHelper.check_session(session, 3000):
                self.pretty.write(
                    "D",
                    "Grounding",
                    "No eligible evidence text for CLI grounding marks "
                    "(local chunks=0, web snippets/pages=0)",
                    color=CYAN,
                )

        confidence_notice = self._build_answer_confidence_notice(confidence)
        if confidence_notice:
            cli_confidence_notice = self._build_answer_confidence_notice_cli(confidence)
            answer.content = answer.content + confidence_notice
            unboxed_answer += confidence_notice
            # The separator renders the confidence block with the standard
            # background so the answer body keeps its distinct one.
            cli_answer = (
                cli_answer
                + ANSWER_META_SEPARATOR
                + (cli_confidence_notice or confidence_notice)
            )
            self.confidence_logger.log_step(
                session,
                step_name="final answer confidence",
                status="executed",
                confidence_level=confidence.level,
                confidence_score=confidence.score,
                detail=confidence.summary,
                source="answer",
            )

        # Deliver answer: send buffered content to API client; always print CLI
        if apiChunkHandler is not None and (will_apply_grounding or not streaming):
            apiChunkHandler(
                answer.content.removesuffix(confidence_notice)
                if confidence_notice
                else answer.content
            )

        # Mark source documents with grounding highlights and show to user
        session.last_answer_content = unboxed_answer
        session.marked_documents = []
        if grounding_enabled and not skip_grounding_for_short_answer:
            chosen = getattr(session, "last_chosen_chunks", [])
            if chosen and self.grounder.has_local_spans(session):
                try:
                    FlowVisionalizer.print_label(session, "F56", "started")
                    self.rag._mark_sources(  # pyright: ignore[reportPrivateUsage]
                        session, chosen
                    )
                except Exception as exc:
                    FlowVisionalizer.print_label(
                        session, "F56", "failed: source marking"
                    )
                    self.pretty.write(
                        "W", "VisualMarker", f"Visual marking failed: {exc}"
                    )

        if unverified_output:
            cli_answer = cli_answer.replace(
                grounding_notice,
                self.grounder.unverified_answer_notice(
                    cli=True, partial=partially_grounded
                ),
                1,
            )
        if cli_web_notice:
            answer.content = cli_web_notice + answer.content
        cli_body, _, cli_meta = cli_answer.partition(ANSWER_META_SEPARATOR)
        FlowVisionalizer.finish_session(session)
        self.pretty.write("I", "", f"Chatter RAG Query LMM: {self.llm_model}")
        if query_notice and cli_body.startswith(query_notice):
            self.print_llm_answer(
                query_notice.replace("\n\n---\n\n", "\n\n").removesuffix("\n---\n\n"),
                self.terminal_line_size,
            )
            cli_body = cli_body[len(query_notice) :]
        self.print_llm_answer(
            "**Answer:**\n\n" + cli_web_notice + cli_body,
            self.terminal_line_size,
            color=BRIGHT_CYAN,
            original_query=display_query,
            section_separator=bool(
                query_notice and cli_answer.startswith(query_notice)
            ),
        )

        if apiChunkHandler is None:
            grounded_page = self._grounded_answer_browser_document(
                session,
                mark_supported=grounding_enabled
                and not skip_grounding_for_short_answer,
            )
            if grounded_page is not None:
                self._open_grounded_answer_page(grounded_page)
            chosen = getattr(session, "last_chosen_chunks", [])
            meta_md = self.helpers.build_document_metadata_md(chosen, session=session)
            marked = list(getattr(session, "marked_documents", []) or [])
            marked_urls: dict[str, str] = {}
            if marked:
                if meta_md:
                    marked_urls = self._open_marked_documents(marked, table_mode=True)
                    if marked_urls:
                        meta_md = self.helpers.build_document_metadata_md(
                            chosen, session=session, marked_docs_url_map=marked_urls
                        )
                else:
                    self._open_marked_documents(marked)
            if meta_md:
                self.print_llm_answer(
                    meta_md, self.terminal_line_size, section_separator=True
                )
                if marked_urls:
                    from Chat.MarkedDocsViewer import \
                        open_prepared_marked_documents

                    open_prepared_marked_documents(marked_urls, self.pretty)
            elif grounding_enabled:
                marked = list(getattr(session, "marked_documents", []) or [])
                if not marked and chosen:
                    self._show_original_sources(chosen)
                elif chosen:
                    self._show_web_sources(chosen)
            elif chosen:
                self._show_original_sources(chosen)
            query_check = getattr(session, "final_prompt_check_md", "")
            answer_check = getattr(session, "final_answer_check_md", "")
            if query_check or answer_check:
                self.print_llm_answer(
                    "\n\n---\n### Filter chain algo results\n\n"
                    + format_compliance_checks(query_check, answer_check),
                    self.terminal_line_size,
                    section_separator=True,
                )
            if cli_meta:
                self.print_llm_answer(
                    cli_meta, self.terminal_line_size, section_separator=True
                )

        self.confidence_logger.flush_turn_csv(
            session,
            outcome="grounding_unverified" if unverified_output else "ok",
            answer_text=answer.content or "",
        )

        return True, answer.content

    # ------------------------------------------------------------------
    # Private helpers extracted from run()
    # ------------------------------------------------------------------

    def _run_document_summary(
        self,
        session: Session,
        target: str,
        api_chunk_handler: Callable[[str], None] | None,
        display_query: str | None,
        cli_web_notice: str = "",
    ) -> tuple[bool, str]:
        session.reset_turn_state()
        session.summarize = True
        session.summary_grounding = True
        session.answer_grounding_verified = False
        session.summary_statements = []
        session.last_chosen_chunks = []
        session.marked_documents = []
        session.chunk_texts_for_grounding = []
        session.last_answer_content = None
        session.grounding_proxy_text = ""
        session.grounding_proxy_sentences = {}
        self.confidence_logger.reset_turn(session)
        self.fileUtils.reset_lang_detection_events()
        try:
            documents = self.rag.retrieve_summary_documents(session, target)
            self.pretty_always.write(
                "I", "Summarize", f"Summarizing all {len(documents)} indexed chunks."
            )
            summarizer = ContextSummarizer(
                cfg=self.cfg, llm_caller=self.llmCaller, token_budget=self.tokenBudget
            )
            summary = summarizer.summarize_documents(documents, session=session)
        except (ValueError, CollectionNotFoundError) as exc:
            FlowVisionalizer.finish_session(session)
            message = str(exc)
            session.indexed_query_error = message
            for line in message.splitlines():
                self.pretty.write("W", "", line, color=YELLOW)
            if api_chunk_handler is not None:
                api_chunk_handler(message)
            return False, message
        except LLMResultError as exc:
            FlowVisionalizer.finish_session(session)
            message = f"Summarize: {exc}"
            session.indexed_query_error = message
            self.pretty.write("E", "Summarize", message, color=RED)
            if api_chunk_handler is not None:
                api_chunk_handler(message)
            return False, message

        title = str(documents[0].metadata.get("FileName", target))
        answer = f"## Summary of {title}\n\n{summary}"
        if self._check_answer_compliance(session, ModelOutput(content=answer), answer):
            message = "Summarize: answer compliance check failed."
            if api_chunk_handler is not None:
                api_chunk_handler(message)
            return False, message
        raw_answer = answer
        selected_file = str(documents[0].metadata.get("FilePath") or title)
        confirmation = FileSelector.confirmation(selected_file)
        history_query = session.query or "summarize:"
        if not target:
            history_query = f"summarize: {selected_file}"
        session.user_query_original = history_query
        session.last_chosen_chunks = documents
        session.chunk_texts_for_grounding = [
            document.page_content for document in documents
        ]
        response_language = session.preferred_response_language or "english"
        skip_grounding = self.grounder.is_answer_too_short(summary)
        supported = False
        grounding_notice = ""
        if not skip_grounding:
            supported = self.grounder.has_grounded_evidence(
                session,
                summary,
                session.chunk_texts_for_grounding,
                response_language,
                self._grounding_language_detector(session),
            )
            if not supported:
                grounding_notice = self.grounder.unverified_answer_notice()
                session.last_chosen_chunks = []
                session.chunk_texts_for_grounding = []
                self.pretty.write(
                    "W",
                    "Grounding",
                    "No supporting evidence found for the summary; showing it unverified.",
                    color=ORANGE,
                )

        session.answer_grounding_verified = supported
        answer = grounding_notice + self.masker.mask(raw_answer)
        if skip_grounding:
            answer = self.grounder.short_answer_notice() + answer
        if api_chunk_handler is None:
            session.browser_answer_content = answer

        _store_chat_turn(self, session, history_query, answer)

        confidence = self.rag.confidenceEvaluator.store_answer_confidence(
            session,
            session.last_chosen_chunks if supported else [],
            note=(
                "Document summary: all indexed file chunks were used; no relevance "
                "ranking was performed, so retrieval relevance scores are unavailable. "
                "This heuristic score is not a factual-accuracy probability."
                if supported
                else (
                    "Summary too short for reliable grounding."
                    if skip_grounding
                    else "No grounded evidence for the summary."
                )
            ),
            emit=False,
        )
        self._evaluate_answer_quality(session, confidence, answer)
        output = ModelOutput(content=answer)
        cli_answer = answer
        if grounding_notice:
            cli_answer = cli_answer.replace(
                grounding_notice, self.grounder.unverified_answer_notice(cli=True), 1
            )
        if supported and session.mark_text:
            cli_answer = self.grounder.mark_answer_cli(
                session,
                raw_answer,
                session.chunk_texts_for_grounding,
                sentence_translations=session.grounding_proxy_sentences,
                text_transform=self.masker.mask,
            )
        answer += self._build_answer_confidence_notice(confidence)
        cli_confidence_notice = self._build_answer_confidence_notice_cli(confidence)
        if cli_confidence_notice:
            cli_answer += ANSWER_META_SEPARATOR + cli_confidence_notice
        answer = confirmation + answer
        cli_answer = confirmation + cli_answer
        browser_answer = answer
        if cli_web_notice:
            answer = cli_web_notice + answer
            cli_answer = cli_web_notice + cli_answer
        if api_chunk_handler is not None:
            confidence_notice = self._build_answer_confidence_notice(confidence)
            answer_body = (
                answer.removesuffix(confidence_notice) if confidence_notice else answer
            )
            box = AnswerMarkdownBox()
            answer = box.append(answer_body) + box.finish() + confidence_notice
        self.confidence_logger.log_step(
            session,
            step_name="summary grounding",
            status="executed",
            confidence_level=confidence.level,
            confidence_score=confidence.score,
            detail=confidence.note,
            source="grounding",
        )
        session.last_answer_content = browser_answer
        if supported and session.mark_text:
            try:
                self.rag._mark_sources(
                    session, documents, summary=True
                )  # pyright: ignore[reportPrivateUsage]
            except Exception as exc:
                self.pretty.write("W", "VisualMarker", f"Visual marking failed: {exc}")
        FlowVisionalizer.finish_session(session)
        self.print_llm_answer(
            "**Answer:**\n\n" + cli_answer.partition(ANSWER_META_SEPARATOR)[0],
            self.terminal_line_size,
            color=BRIGHT_CYAN,
            original_query=display_query,
        )
        if api_chunk_handler is None and not getattr(session, "is_service", False):
            marked = list(session.marked_documents or [])
            if not getattr(session, "summarize", False):
                grounded_page = self._grounded_answer_browser_document(
                    session,
                    mark_supported=supported and session.mark_text,
                )
                if grounded_page is not None:
                    self._open_grounded_answer_page(grounded_page)
            metadata = self.helpers.build_document_metadata_md(
                documents, session=session
            )
            marked_urls: dict[str, str] = {}
            if marked:
                if metadata:
                    marked_urls = self._open_marked_documents(marked, table_mode=True)
                    if marked_urls:
                        metadata = self.helpers.build_document_metadata_md(
                            documents, session=session, marked_docs_url_map=marked_urls
                        )
                else:
                    self._open_marked_documents(marked)
            if metadata:
                self.print_llm_answer(
                    metadata, self.terminal_line_size, section_separator=True
                )
                if marked_urls:
                    from Chat.MarkedDocsViewer import \
                        open_prepared_marked_documents

                    open_prepared_marked_documents(marked_urls, self.pretty)
            answer_check = getattr(session, "final_answer_check_md", "")
            if answer_check:
                self.print_llm_answer(
                    "\n\n---\n### Filter chain algo results\n\n"
                    "**Query compliance check:** skipped for summary commands.\n\n"
                    + answer_check,
                    self.terminal_line_size,
                    section_separator=True,
                )
            if cli_confidence_notice:
                self.print_llm_answer(
                    cli_confidence_notice,
                    self.terminal_line_size,
                    section_separator=True,
                )
        if api_chunk_handler is not None:
            notice = self._build_answer_confidence_notice(confidence)
            api_chunk_handler(answer.removesuffix(notice) if notice else answer)
        self.confidence_logger.flush_turn_csv(
            session, outcome="summary", answer_text=answer
        )
        return True, answer

    def _evaluate_answer_quality(
        self, session: Session, confidence: AnswerConfidenceResult, answer: str
    ) -> None:
        QualityDimensionEvaluator(self.cfg).evaluate_answer(
            session,
            confidence,
            answer,
            llm_caller=self.llmCaller,
            model=self.helpers.get_model_args("_ACTIVE_LLM_JUDGE")["MODEL"],
            token_budget=self.tokenBudget,
            confidence_evaluator=self.rag.confidenceEvaluator,
        )

    def _drain_lang_detection_confidence_events(self, session: Session) -> None:
        """Move buffered language-detection events into session confidence signals."""
        events = self.fileUtils.pop_lang_detection_events()
        for event in events:
            self.confidence_logger.log_language_detection(session, event)

    def _grounding_language_detector(self, session: Session) -> LanguageDetector:
        """Return the language detector used by grounding; events feed session confidence."""

        def _detect(text: str, native_lang: str, stage_label: str) -> str:
            language = self.fileUtils.get_user_text_language(
                text,
                output="nltk",
                native_lang=native_lang,
                stage_label=stage_label,
            )
            self._drain_lang_detection_confidence_events(session)
            return str(language or "")

        return _detect

    def _build_query_notice(
        self, session: Session, query: str, *, rendered_query: str | None = None
    ) -> str:
        """Show query/action details and retrieval coverage."""
        rendered_notice = ""
        split = getattr(session, "keyword_action_split", None)
        if rendered_query is not None and split is not None:
            fields = (
                (
                    "INSTRUCTION",
                    "Self-contained answer instruction",
                    split.answer_instruction,
                ),
                (
                    "OPERATION",
                    "Requested operation to execute on the retrieved evidence",
                    split.action_part,
                ),
                (
                    "SUBJECT",
                    "Resolved information subject",
                    getattr(session, "resolved_subject_query", None),
                ),
            )
            for icon, label, value in fields:
                if value:
                    text = escape(" ".join(value.split()), quote=False)
                    text = re.sub(r"([\\`*_\[\]~])", r"\\\1", text)
                    rendered_notice += f"{Symbols.sym_icon(icon)}*{label}:* {text}  \n"
        notices = getattr(session, "indexed_query_notices", [])
        coverage_notice = (
            "Retrieval coverage notice:\n"
            + "\n".join(f"- {notice}" for notice in notices)
            + "\n\n---\n\n"
            if notices
            else ""
        )
        user_query_input = getattr(session, "user_query_input", None)
        starts_new_topic = False
        if user_query_input:
            command, argument = self.rag.parse_chat_command(user_query_input)
            if command == "new":
                query = argument
                starts_new_topic = True
        effective_q: str | None = getattr(session, "effective_query", None)
        rewritten_query = (
            getattr(session, "history_rewrite_output_query", None)
            or effective_q
            or (split.subject_query if split is not None else "")
            or query
        )
        retrieval_query = (
            getattr(session, "final_retrieval_query", None)
            or effective_q
            or rewritten_query
        )
        translated_query = getattr(session, "history_rewrite_input_query", None) or ""
        known_queries = {
            text.strip()
            for text in (query, rewritten_query, retrieval_query, translated_query)
            if text.strip()
        }
        expanded_queries: list[str] = []
        for text in getattr(session, "retrieval_queries_used", []):
            if text.strip() and text.strip() not in known_queries:
                expanded_queries.append(text.strip())
                known_queries.add(text.strip())
        action = split.action_part if split is not None else None
        query_changed = any(
            text.strip() and text.strip() != query.strip()
            for text in (rewritten_query, retrieval_query, translated_query)
        )
        action_changed = bool(action and action.strip() != query.strip())
        if not query or (
            rendered_query is None
            and not (query_changed or action_changed or expanded_queries)
        ):
            if starts_new_topic:
                return (
                    coverage_notice
                    + f'{Symbols.sym_icon("SEARCH")}*Query: "{query}"*\n'
                    + rendered_notice
                    + "\n---\n\n"
                )
            return coverage_notice + (
                rendered_notice + "\n---\n\n" if rendered_notice else ""
            )
        reason = getattr(session, "effective_query_reason", None) or "changed"
        notice_labels: dict[str, str] = {
            "translated": "Translated query",
            "rewritten": "Rewritten query",
            "translated+rewritten": "Translated & rewritten query",
        }
        label = notice_labels.get(reason, "Query (changed)")
        if (
            rendered_query is not None
            or split is not None
            or getattr(session, "history_rewrite_output_query", None)
            or expanded_queries
        ):
            label = "Rewritten query"
        translated_notice = (
            f'*Translated query: "{translated_query}"*  \n'
            if translated_query.strip()
            and translated_query.strip()
            not in {query.strip(), rewritten_query.strip(), retrieval_query.strip()}
            else ""
        )
        retrieval_notice = (
            f'*Retrieval query: "{retrieval_query}"*  \n'
            if retrieval_query.strip() != rewritten_query.strip()
            else ""
        )
        expanded_notice = (
            f'\n{Symbols.sym_icon("RETRIEVAL")}*Expanded / alternate retrieval queries (executed):*  \n'
            + "".join(f'\u2022 "{text}"  \n' for text in expanded_queries)
            if expanded_queries
            else ""
        )
        action_notice = (
            f'\n{Symbols.sym_icon("ACTION")}*Action: "{action or "(none)"}"*  \n'
            if split is not None
            else ""
        )
        return (
            coverage_notice
            + f'{Symbols.sym_icon("DOC")}*Original query: "{query}"*  \n'
            + translated_notice
            + f'{Symbols.sym_icon("SEARCH")}*{label}: "{rewritten_query}"*  \n'
            + retrieval_notice
            + expanded_notice
            + action_notice
            + rendered_notice
            + "\n---\n\n"
        )

    @staticmethod
    def _resolve_answer_confidence_payload(
        confidence: AnswerConfidenceResult | None,
    ) -> tuple[str, str]:
        """Return (level, payload) for answer confidence notices."""
        return ScoreDigest.resolve_confidence_payload(confidence)

    @staticmethod
    def _build_answer_confidence_notice(
        confidence: AnswerConfidenceResult | None,
    ) -> str:
        """Return a Markdown block with the final answer confidence level."""
        return ScoreDigest.build_confidence_notice(confidence)

    @staticmethod
    def _build_answer_confidence_notice_cli(
        confidence: AnswerConfidenceResult | None,
    ) -> str:
        """Return a colorized confidence notice for terminal output only."""
        return ScoreDigest.build_confidence_notice_cli(confidence)

    def _handle_no_results(
        self,
        session: Session,
        query: str,
        query_notice: str,
        apiChunkHandler: Callable[[str], None] | None,
        display_query: str | None,
        cli_web_notice: str = "",
    ) -> tuple[bool, str | None]:
        """Handle the case where retrieval returned no chunks."""
        FlowVisionalizer.finish_session(session)
        if session.clarification_response:
            clarification = "\u2754  " + session.clarification_response
            session.clarification_response = None
            if query_notice and apiChunkHandler is not None:
                apiChunkHandler(query_notice)
            if apiChunkHandler is not None:
                apiChunkHandler(clarification)
            msg = cli_web_notice + query_notice + clarification
            if query_notice:
                self.print_llm_answer(
                    query_notice.replace("\n\n---\n\n", "\n\n").removesuffix(
                        "\n---\n\n"
                    ),
                    self.terminal_line_size,
                    original_query=display_query,
                )
            self.print_llm_answer(
                (
                    ("**Answer:**\n\n" + cli_web_notice + clarification)
                    if cli_web_notice or query_notice
                    else clarification
                ),
                self.terminal_line_size,
                color=CYAN,
                original_query=None if query_notice else display_query,
                section_separator=bool(query_notice),
            )
            query_check = getattr(session, "final_prompt_check_md", "")
            is_reference_clarification = getattr(
                session, "rewrite_was_underspecified", False
            ) and not getattr(session, "final_query_compliance_blocked", False)
            if (
                apiChunkHandler is None
                and query_check
                and not is_reference_clarification
            ):
                self.print_llm_answer(
                    "\n\n---\n### Filter chain algo results\n\n" + query_check,
                    self.terminal_line_size,
                    section_separator=True,
                )
            return True, msg

        friendly_name = self.cfg.get_str("_FRIENDLY_NAME")
        web_mode: str = str(os.environ.get("WEB_SEARCH_MODE", "0")).strip().lower()
        show_web_hint: bool = web_mode == "1"
        web_only: bool = (
            str(getattr(session, "retrieve_mode", "") or "").upper() == "WEB"
        )

        no_results_msg = (
            "I couldn't find relevant information to answer your query in the provided context.\n\n"
            "Metadata used: None (context is empty)"
        )
        if web_only:
            web_warning = (
                "\u26a0\ufe0f **Web-only search returned no usable results.** "
                "Check the web-search log for provider errors or filtering."
            )
            self.pretty.write("W", "Web", web_warning, color=ORANGE)
            no_results_msg = f"{web_warning}\n\n---\n\n{no_results_msg}"
        if friendly_name == "RAGChatService":
            no_results_msg += (
                "\n\n**Things to try:**\n"
                "- Start a new topic by prefixing your question with `new:`.\n"
                "- Switch to a collection that contains the information you need.\n"
                "- Review your session parameters in the OpenWebUI **Controls** menu."
            )
            if show_web_hint and not web_only:
                no_results_msg += (
                    "\n- Open **Controls** (sliders on top right corner) and look for **+ Add Custom Parameter** at the right bottom"
                    "Overwrite **custom_pram_name** with **web_search** and **custom_param_value** with True "
                    "to search the internet for an answer."
                )
        elif friendly_name == "RAGChat":
            no_results_msg += (
                "\n\nHints:\n"
                "- Start a new topic by prefixing your question with `new:`.\n"
                "- Switch to a collection that contains the information you need.\n"
                "- Review your session parameters in settings (`b:`); "
                "type `help?` to see the available options."
            )
            if show_web_hint and not web_only:
                no_results_msg += "\n- Use   web_search=local_and_web to enable web search (provided your admin allows it)."

        if not query_notice and query:
            query_notice = f'\U0001f50d *Query: "{query}"*\n\n---\n\n'
        if query_notice and apiChunkHandler is not None:
            apiChunkHandler(query_notice)
        if apiChunkHandler is not None:
            apiChunkHandler(no_results_msg)
        full_no_results = cli_web_notice + query_notice + no_results_msg
        if query_notice:
            self.print_llm_answer(
                query_notice.replace("\n\n---\n\n", "\n\n").removesuffix("\n---\n\n"),
                self.terminal_line_size,
                original_query=display_query,
            )
        self.print_llm_answer(
            "**Answer:**\n\n" + cli_web_notice + no_results_msg,
            self.terminal_line_size,
            original_query=None if query_notice else display_query,
            section_separator=bool(query_notice),
        )
        return True, full_no_results

    def _check_answer_compliance(
        self,
        session: Session,
        answer: ModelOutput,
        content: str,
    ) -> bool:
        """Run compliance checks on the LLM answer. Returns True if the answer should be rejected."""
        language: str = self.fileUtils.get_text_language(
            content,
            "ntlk",
            stage_label="answer_compliance_language",
        )
        self._drain_lang_detection_confidence_events(session)
        embedder: Any = self.models_cache.get_hf_embeddings()
        embeddings: list[Any] = embedder.embed_documents([answer.content])
        stage: str = "PIPELINE_CHECK"
        emb_tensor: Any = self.tensorHelpers.to_tensor(embeddings[0])
        self.aiHelpers.accumulator.last_ensemble_data = {}
        self.aiHelpers.accumulator.last_phrase_table_for_md = []
        human_review, _, phrase_table = self.aiHelpers.run_ensemble_checks(
            content,
            language,
            stage=stage,
            accumulate=False,
            require_keybert=False,
            embedding=emb_tensor,
        )
        slot = self.helpers.get_compliance_config_slot(stage)
        if self.cfg.get_bool(f"{slot}.Check", True) and (
            self.cfg.get_bool("SHOW_CLI_LIKE_ALGO_RESULTS", False)
            or not getattr(session, "is_service", False)
        ):
            session.final_answer_check_md = (
                self.aiHelpers.accumulator.format_results_as_md(
                    "Answer compliance check"
                )
            )
        status = "NOT_OK" if human_review is True else "OK"
        doc: Dict[str, Dict[str, Any]] = {
            "meta": {
                "Stage": stage,
                "Time": datetime.now(),
                "Status": status,
            }
        }
        rows = self.bannedPhraseCollector.prepare_for_csv_print(
            phrase_table,
            doc["meta"],
        )
        if not rows:
            rows = self.bannedPhraseCollector.prepare_print_for_chat(doc["meta"])
        self.csvWriter.write_json2csv(
            rows,
            "HUMAN_REVIEW",
        )
        if human_review:
            self.pretty.write(
                "E", "Answer check", "\u26a0\ufe0f    Answer compliance check failed."
            )
        return bool(human_review)

    def _resolve_token_params(
        self, session: Session, formatted: str
    ) -> tuple[int, int]:
        """Resolve effective context window and output-token budget, applying user overrides.

        Returns:
            (effective_ctx, resolved_max_output_tokens) — both guaranteed to be safe values.
        """
        # --- context window ---
        auto_ctx: int = self.tokenBudget.get_context_limit(self.llm_model)
        ctx_override: int | None = session.context_size_override
        if ctx_override is not None:
            if ctx_override > auto_ctx:
                self.pretty.write(
                    "W",
                    "TokenBudget",
                    f"User override context_size={ctx_override} exceeds hardware cap={auto_ctx}; "
                    f"using capped value to protect hardware",
                    color=ORANGE,
                )
                effective_ctx = auto_ctx
            else:
                effective_ctx = ctx_override
        else:
            effective_ctx = auto_ctx

        # --- output-token budget ---
        dynamic_budget: int = self.tokenBudget.compute_dynamic_max_tokens(formatted)
        override: int | None = session.max_output_tokens_override
        if override is not None:
            if override > dynamic_budget:
                self.pretty.write(
                    "W",
                    "TokenBudget",
                    f"User override max_output_tokens={override} exceeds computed budget={dynamic_budget}; "
                    f"using dynamic budget to avoid context overflow",
                    color=ORANGE,
                )
                return effective_ctx, dynamic_budget
            return effective_ctx, override
        return effective_ctx, dynamic_budget

    @property
    def terminal_line_size(self) -> int:
        """Read TERMINAL_LINE_SIZE live from config so runtime changes take effect immediately."""
        from Helpers.DebugHelper import DebugHelper as _DH

        raw: Any = self.cfg.get("TERMINAL_LINE_SIZE")
        if isinstance(raw, dict):
            d: dict[str, Any] = raw  # type: ignore[reportUnknownVariableType]
            key = "debug" if _DH.level(self.cfg) > 0 else "no_debug"
            return int(d.get(key, d.get("debug", 160)))
        return int(str(raw)) if raw is not None else 160

    def _open_marked_documents(
        self,
        marked: list[tuple[str, bytes]],
        *,
        table_mode: bool = False,
    ) -> dict[str, str]:
        from Chat.MarkedDocsViewer import open_marked_documents

        return open_marked_documents(
            marked,
            self.pretty,
            cyan=CYAN,
            project_root=self.cfg.get_str("_ABSOLUTE_PATH") or None,
            _file_utils=self.fileUtils,
            local_server=getattr(self, "local_docs_server", None),
            table_mode=table_mode,
        )

    def _grounded_answer_browser_document(
        self, session: Session, *, mark_supported: bool = True
    ) -> tuple[str, bytes, dict[str, str]] | None:
        """Build an answer preview, explicitly labelled when not verified."""
        verified = bool(getattr(session, "answer_grounding_verified", False))
        browser_answer = getattr(session, "browser_answer_content", "")
        answer = str(
            browser_answer or getattr(session, "last_answer_content", "") or ""
        )
        evidence = list(getattr(session, "chunk_texts_for_grounding", []) or [])
        evidence.extend(self.grounder.collect_web_texts(session))
        if not answer.strip():
            return None
        if browser_answer:
            answer += self._build_answer_confidence_notice(
                session.answer_confidence_result
            )
        page, csp = GroundedAnswerHtmlRenderer().render(
            answer,
            self.grounder,
            session,
            evidence,
            sentence_translations=session.grounding_proxy_sentences,
            verified=verified,
            mark_supported=mark_supported,
        )
        return (
            "GroundedAnswer.html" if verified else "AnswerPreview.html",
            page.encode("utf-8"),
            {
                "Content-Security-Policy": csp,
                "Referrer-Policy": "no-referrer",
                "X-Frame-Options": "DENY",
            },
        )

    def _open_grounded_answer_page(
        self, document: tuple[str, bytes, dict[str, str]]
    ) -> None:
        """Offer the grounded answer as a link that opens only on user request."""
        from Chat.MarkedDocsViewer import open_grounded_answer_html

        open_grounded_answer_html(
            document[0],
            document[1],
            self.pretty,
            cyan=CYAN,
            local_server=getattr(self, "local_docs_server", None),
            response_headers=document[2],
        )

    def _show_web_sources(self, chosen: list[Any]) -> None:
        """Display web source URLs from chosen chunks as clickable terminal links."""
        web_urls: list[str] = []
        seen: set[str] = set()
        for doc in chosen:
            meta = getattr(doc, "metadata", {}) or {}
            if str(meta.get("Source", "")).lower() != "web":
                continue
            url = str(meta.get("FilePath", "")).strip()
            if url and url not in seen:
                seen.add(url)
                web_urls.append(url)

        if not web_urls:
            return

        self.pretty.write(
            "I",
            "Web sources",
            f"{len(web_urls)} web source(s):",
            color=CYAN,
        )
        for url in web_urls:
            print(f"{CYAN}   {Symbols.sym_icon('WEB')}{url}{RESET}")

    def _show_original_sources(self, chosen: list[Any]) -> None:
        """Display original source file paths when mark_text=False."""
        import os
        from pathlib import Path

        # Collect unique source paths from chunks
        source_paths: set[str] = set()
        for doc in chosen:
            meta = getattr(doc, "metadata", {}) or {}
            if str(meta.get("Source", "")).lower() == "web":
                continue
            file_path = str(meta.get("FilePath", "")).strip()
            if file_path and os.path.isfile(file_path):
                source_paths.add(file_path)

        if source_paths:
            sorted_paths = sorted(source_paths)
            self.pretty.write(
                "I",
                "Sources",
                f"{len(sorted_paths)} document(s), click to open:",
                color=CYAN,
            )
            link_green: str = CYAN
            reset: str = "\033[0m"
            for path in sorted_paths:
                abs_path = Path(path).resolve()
                print(
                    f"{link_green}   {Symbols.sym_icon('DOC')}{abs_path.name}: "
                    f"{abs_path.as_uri()}{reset}"
                )

        self._show_web_sources(chosen)

    def print_llm_answer(
        self,
        answer: str,
        terminal_width: int,
        prefix: str | None = None,
        color: str = "",
        original_query: str | None = None,
        section_separator: bool = False,
    ) -> None:
        """Render the CLI answer as Markdown with Rich."""
        from typing import cast as _cast

        import Gui.Colors as _colors

        if prefix is None:
            prefix = "" if section_separator else f"{Symbols.sym_icon('CHAT')}>  "

        for heading in (
            "### Grounded docs, sources and metadata",
            "### Sources and metadata",
            "### Filter chain algo results",
            "**Answer confidence:**",
        ):
            for rule in ("\n\n---\n\n", "\n\n---\n"):
                if answer.startswith(rule + heading):
                    answer = answer[len(rule) :]
                    break
        for notice in (
            "\U0001f4da **Local-only search**",
            "\U0001f6ab **Web search unavailable**",
        ):
            if answer.startswith("**Answer:**\n\n" + notice):
                notice_line, separator, body = answer.partition("\n\n---\n\n")
                if separator:
                    answer = (
                        notice_line.replace("**Answer:**\n\n", "**Answer:** ", 1)
                        + "\n\n"
                        + body
                    )
                break

        background = ""
        foreground = ""
        body_background = ""
        if not color or color == BRIGHT_CYAN:
            display_raw: Any = self.cfg.get("ANSWER_DISPLAY")
            display_cfg: dict[str, Any] = (
                _cast(dict[str, Any], display_raw)
                if isinstance(display_raw, dict)
                else {}
            )
            bg_name: str = str(display_cfg.get("bg") or "")
            fg_name: str = str(display_cfg.get("fg") or "")
            body_bg_name: str = str(display_cfg.get("body_bg") or "")
            background = str(getattr(_colors, bg_name, "")) if bg_name else ""
            foreground = color or (
                str(getattr(_colors, fg_name, "")) if fg_name else ""
            )
            body_background = (
                str(getattr(_colors, body_bg_name, "")) if body_bg_name else ""
            )

        renderer = getattr(self, "answer_renderer", None) or RichAnswerRenderer()
        renderer.render(
            answer,
            terminal_width,
            prefix=prefix,
            original_query=original_query,
            color=color,
            background=background,
            foreground=foreground,
            body_background=body_background,
            section_separator=section_separator,
        )
