"""Split local information needs from the complete answer-generation instruction."""

from __future__ import annotations

import json
import re
import time
from dataclasses import dataclass
from typing import Any, cast

from AI.LLMCaller import LLMCaller
from AI.TokenBudget import TokenBudget
from Chat.Query.SubjectQuery import (analyze_subject_query,
                                     is_contextual_plural_pronoun,
                                     is_elliptical_selection_pronoun)
from Commons.Exceptions import BackendUnavailableError, LLMResultError
from Config.Config import Config
from Globals.Session import Session
from Gui.Colors import BROWN
from Gui.PrettyWriter import PrettyWriter
from Helpers.DebugHelper import DebugHelper
from Helpers.FileUtils import FileUtils
from Helpers.Helpers import Helpers
from Helpers.PerfLogger import PerfLogger


@dataclass(frozen=True)
class KeywordActionSplit:
    retrieval_queries: list[str]
    action_part: str | None
    answer_instruction: str
    entities: list[str]
    key_words: list[str]
    subject_query: str = ""
    requires_previous_context: bool = False


class KeywordActionSplitter:
    def __init__(
        self,
        *,
        cfg: Config | None = None,
        pretty: PrettyWriter | None = None,
        helpers: Helpers | None = None,
        llm_caller: LLMCaller | None = None,
    ) -> None:
        """Initialize the model and helpers used to split queries into needs."""
        self.cfg = cfg or Config()
        self.pretty = pretty or PrettyWriter()
        self.helpers = helpers or Helpers()
        self.llm_caller = llm_caller or LLMCaller()
        self.file_utils = FileUtils(cfg=self.cfg, pretty=self.pretty)
        self.token_budget = TokenBudget()
        self.perf_logger = PerfLogger()

    def _string_list(self, data: dict[str, Any], key: str) -> list[str]:
        """Validate a JSON field as a list of unique, nonempty strings."""
        value: object = data[key]
        if not isinstance(value, list):
            raise ValueError(f"{key} must be an array of strings")
        result: list[str] = []
        for item in cast(list[object], value):
            if not isinstance(item, str) or not item.strip():
                raise ValueError(f"{key} must contain nonempty strings")
            if item.strip().casefold() not in {text.casefold() for text in result}:
                result.append(item.strip())
        return result

    @staticmethod
    def _plain_question_fallback(
        request: str, tokens: list[Any], nlp: Any
    ) -> KeywordActionSplit | None:
        """Retain a single, explicit-subject question without trusting the failed split."""
        if not tokens or nlp is None:
            return None
        if sum(bool(token.is_sent_start) for token in tokens) != 1:
            return None
        roots = [token for token in tokens if token.dep_ == "ROOT"]
        if len(roots) != 1 or roots[0].pos_ not in {"VERB", "AUX"}:
            return None
        root = roots[0]
        subjects = [
            token
            for token in tokens
            if token.head == root
            and token.dep_ in {"nsubj", "nsubjpass", "sb"}
            and token.pos_ in {"NOUN", "PROPN"}
        ]
        if len(subjects) != 1:
            return None
        subject_tokens = set(subjects[0].subtree)
        if any(
            token.pos_ in {"NOUN", "PROPN"} and token not in subject_tokens
            for token in tokens
        ):
            return None
        if any(
            token.i > root.i
            and not token.is_punct
            or token.is_punct
            and token.text != "?"
            for token in tokens
        ):
            return None
        if sum(token.pos_ == "VERB" for token in tokens) > 1 or any(
            token.dep_ in {"ccomp", "xcomp", "advcl", "parataxis"}
            or token.text in {";", ":"}
            for token in tokens
        ):
            return None
        if not (
            any(
                "Int" in token.morph.get("PronType")
                or token.tag_ in {"WP", "WP$", "WDT", "WRB"}
                for token in tokens
            )
            or tokens[0].pos_ == "AUX"
        ):
            return None
        if analyze_subject_query(request, nlp).needs_resolution:
            return None
        return KeywordActionSplit(
            retrieval_queries=[request],
            action_part=None,
            answer_instruction="Using only the retrieved context, answer the user's question.",
            entities=[],
            key_words=[],
            subject_query=request,
            requires_previous_context=False,
        )

    def parse(self, text: str) -> KeywordActionSplit:
        """Reuse the shared JSON parser, then enforce the splitter schema."""
        stripped = text.strip()
        if stripped.startswith("```") and stripped.endswith("```"):
            stripped = "\n".join(stripped.splitlines()[1:-1]).strip()
        ok, parsed = self.file_utils.try_parse_json(stripped)
        if not ok or not isinstance(parsed, dict):
            raise ValueError("Splitter response must be a JSON object")
        data = cast(dict[str, Any], parsed)
        required = {
            "retrieval_queries",
            "action_part",
            "answer_instruction",
            "entities",
            "key_words",
            "subject_query",
            "requires_previous_context",
        }
        if set(data) != required:
            raise ValueError(f"Splitter fields must be exactly {sorted(required)}")
        requires_context: object = data["requires_previous_context"]
        if not isinstance(requires_context, bool):
            raise ValueError("requires_previous_context must be a boolean")
        queries = self._string_list(data, "retrieval_queries")
        keywords = self._string_list(data, "key_words")
        entities = self._string_list(data, "entities")
        generic_verbs = {
            "create",
            "summarize",
            "compare",
            "list",
            "explain",
            "generate",
        }
        invalid_keywords = [
            keyword for keyword in keywords if keyword.casefold() in generic_verbs
        ]
        keywords = [
            keyword for keyword in keywords if keyword.casefold() not in generic_verbs
        ]
        max_queries = self.cfg.get_int(
            "_KEYWORD_ACTION_SPLITTER.max_retrieval_queries", 8
        )
        max_keywords = self.cfg.get_int("_KEYWORD_ACTION_SPLITTER.max_keywords", 8)
        if len(queries) > max_queries:
            raise ValueError(f"More than {max_queries} retrieval queries returned")
        if len(keywords) > max_keywords:
            raise ValueError(f"More than {max_keywords} retrieval keywords returned")
        action: object = data["action_part"]
        if action is not None and (not isinstance(action, str) or not action.strip()):
            raise ValueError("action_part must be a nonempty string or null")
        instruction: object = data["answer_instruction"]
        if not isinstance(instruction, str) or not instruction.strip():
            raise ValueError("answer_instruction must be a nonempty string")
        if not instruction.strip().startswith("Using only the retrieved context,"):
            raise ValueError(
                "answer_instruction must be a context-only task, not an answer"
            )
        subject: object = data["subject_query"]
        if not isinstance(subject, str) or (
            (queries or keywords) and not subject.strip()
        ):
            raise ValueError(
                "subject_query must be a nonempty string when retrieval is needed"
            )
        if not queries and keywords:
            self.pretty.write(
                "W",
                "KeywordActionSplitter",
                "Retrieval queries missing despite keywords; using the extracted subject "
                "and discarding the unpaired keywords.",
            )
            queries = [subject.strip()]
            keywords = []
        if invalid_keywords:
            self.pretty.write(
                "W",
                "KeywordActionSplitter",
                f"Removed generic action keywords from decomposition: {invalid_keywords}",
            )
        return KeywordActionSplit(
            queries,
            action.strip() if isinstance(action, str) else None,
            instruction.strip(),
            entities,
            keywords,
            subject.strip(),
            requires_context,
        )

    def split(
        self,
        session: Session,
        *,
        request: str | None = None,
        accepted_rewrite: str = "",
        nlp: Any = None,
    ) -> KeywordActionSplit | None:
        """Return validated decomposition, or warn when it cannot be produced."""
        model_args = self.helpers.get_model_args("_ACTIVE_LLM_REWRITE_PROMPT")
        model: str = model_args["MODEL"]
        template, prompt_name = self.cfg.indirect_get("_PROMPT_KEYWORD_ACTION_SPLITTER")
        language = session.retrieval_language or "english"
        inputs = {
            "original_request": (
                request
                if request is not None
                else (session.user_query_original or session.query or "")
            ),
            "translated_request": (
                (session.history_rewrite_input_query or "") if accepted_rewrite else ""
            ),
            "accepted_rewrite": accepted_rewrite,
        }
        formatted = template.format(
            input_json=json.dumps(inputs, ensure_ascii=False),
            retrieval_language=language,
            pronoun_substitution=session.enable_pronoun_substitution is not False,
            max_retrieval_queries=self.cfg.get_int(
                "_KEYWORD_ACTION_SPLITTER.max_retrieval_queries", 8
            ),
            min_keywords=self.cfg.get_int("_KEYWORD_ACTION_SPLITTER.min_keywords", 3),
            max_keywords=self.cfg.get_int("_KEYWORD_ACTION_SPLITTER.max_keywords", 8),
        )
        options: dict[str, Any] = dict(
            self.cfg.get_dict("_KEYWORD_ACTION_SPLITTER.LLM_PARAM")
        )
        ollama_uses_gpu = bool(
            self.helpers.get_active_endpoint_args().get("OLLAMA_USES_GPU", True)
        )
        if not ollama_uses_gpu:
            options["num_gpu"] = 0
        options["num_ctx"] = self.token_budget.get_effective_context_limit(
            model, session
        )
        started = time.perf_counter()
        try:
            supplied_text = " ".join(" ".join(inputs.values()).casefold().split())
            request_doc = (
                list(nlp(inputs["original_request"])) if nlp is not None else []
            )
            required_references = (
                [
                    token.text
                    for token in request_doc
                    if is_contextual_plural_pronoun(token, request_doc)
                    or is_elliptical_selection_pronoun(token, request_doc, nlp=nlp)
                ]
                if not accepted_rewrite
                else []
            )
            for attempt in range(2):
                result = self.llm_caller.call_llm(
                    model=model,
                    prompt=formatted,
                    options=options,
                    answer_is_json=True,
                    template_name=prompt_name,
                    streaming=False,
                    stage="Keyword/action splitting",
                    purpose="Local retrieval decomposition",
                    model_role="_ACTIVE_LLM_REWRITE_PROMPT",
                )
                if result.get("error"):
                    raise LLMResultError(result["error"])
                split = self.parse(result.get("content", ""))
                unsupported_entities = [
                    entity
                    for entity in split.entities
                    if " ".join(entity.casefold().split()) not in supplied_text
                ]
                retrieval_text = " ".join(split.retrieval_queries)
                lost_references = [
                    reference
                    for reference in required_references
                    if not re.search(
                        rf"(?<!\w){re.escape(reference)}(?!\w)",
                        retrieval_text,
                        re.IGNORECASE,
                    )
                ]
                reasons: list[str] = []
                if unsupported_entities:
                    reasons.append(
                        f"Entities not grounded in the supplied request: {unsupported_entities}"
                    )
                if lost_references:
                    reasons.append(
                        f"Unresolved references were dropped: {lost_references}"
                    )
                if not reasons:
                    break
                reason = "; ".join(reasons)
                if attempt:
                    fallback = (
                        self._plain_question_fallback(
                            inputs["original_request"], request_doc, nlp
                        )
                        if unsupported_entities
                        and not lost_references
                        and split.action_part is None
                        and not split.requires_previous_context
                        else None
                    )
                    if fallback is not None:
                        self.pretty.write(
                            "W",
                            "KeywordActionSplitter",
                            f"{reason}; discarding the decomposition and using the "
                            "original standalone question for retrieval.",
                        )
                        split = fallback
                        break
                    raise ValueError(reason)
                self.pretty.write(
                    "W",
                    "KeywordActionSplitter",
                    f"{reason}; retrying decomposition without guessed referents.",
                )
                formatted += (
                    "\n\nValidation correction: the previous decomposition invented "
                    "entities or dropped unresolved references. Return a corrected JSON object. "
                    "Preserve group references such as 'they' in 'do they eat meat', "
                    "and selection questions such as 'which eat plants', "
                    "verbatim in subject_query and retrieval_queries. "
                    "Do not replace these references with a guessed subject such as 'animals'. "
                    "Keep only literal input entities and preserve all requested actions."
                )
            else:
                raise ValueError("No validated decomposition was produced")
        except (ValueError, LLMResultError, BackendUnavailableError) as exc:
            self.pretty.write(
                "W",
                "KeywordActionSplitter",
                f"Decomposition failed; unable to safely identify the retrieval subject: {exc}",
            )
            return None
        finally:
            elapsed = time.perf_counter() - started
            self.perf_logger.log(
                "KeywordActionSplitter.split", "chat", f"elapsed={elapsed:.3f}s"
            )
        if DebugHelper.check_session(session, 3000):
            details = [f"Query: {query}" for query in split.retrieval_queries]
            if not details:
                details.append("Query: (none)")
            details.append(f"Action: {split.action_part or '(none)'}")
            self.pretty.write(
                "I", "KeywordActionSplitter", "\n".join(details), color=BROWN
            )
        return split
