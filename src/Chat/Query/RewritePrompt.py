"""Build rewrite prompts and validate model reference resolutions."""

import json
import math
import re
from dataclasses import dataclass
from typing import Any, Protocol, cast

from Chat.Query.RewriteGrounding import contains_word, word_pattern
from Chat.Query.SubjectQuery import (SubjectQueryVocabulary,
                                     is_contextual_plural_pronoun,
                                     is_elliptical_selection_pronoun)
from Config.Config import Config
from Globals.Session import Session


@dataclass(frozen=True, slots=True)
class RewriteFields:
    """Validated decision fields of a rewrite response."""

    depends: bool
    confidence: float
    reasoning: str
    contextual: str | None
    standalone: str
    referents: list[str]


def parse_rewrite_fields(data: dict[str, Any], original_query: str) -> RewriteFields:
    """Validate rewrite decision fields against the prompt's response schema.

    Omitted fields keep their defaults. Only ``contextual_rewrite`` may be
    JSON null; an explicit null elsewhere, a wrong type or a blank
    ``standalone_rewrite`` raises ValueError naming the field.
    """

    def field(name: str, default: Any) -> Any:
        if name not in data:
            return default
        value = data[name]
        if value is None:
            raise ValueError(f"{name} must not be null")
        return value

    depends = field("depends_on_previous_turn", False)
    if not isinstance(depends, bool):
        raise ValueError("depends_on_previous_turn must be a boolean")
    confidence = field("confidence", 0.0)
    if (
        isinstance(confidence, bool)
        or not isinstance(confidence, (int, float))
        or not math.isfinite(confidence)
        or not 0.0 <= confidence <= 1.0
    ):
        raise ValueError("confidence must be a number between 0.0 and 1.0")
    reasoning = field("reasoning", "")
    if not isinstance(reasoning, str):
        raise ValueError("reasoning must be a string")
    contextual = data.get("contextual_rewrite")
    if contextual is not None and not isinstance(contextual, str):
        raise ValueError("contextual_rewrite must be a string or null")
    standalone = field("standalone_rewrite", original_query)
    if not isinstance(standalone, str):
        raise ValueError("standalone_rewrite must be a string")
    if not standalone.strip():
        raise ValueError("standalone_rewrite must not be blank")
    referents = field("salient_referents", [])
    if not isinstance(referents, list) or not all(
        isinstance(item, str) for item in cast(list[object], referents)
    ):
        raise ValueError("salient_referents must be a list of strings")
    return RewriteFields(
        depends=depends,
        confidence=float(confidence),
        reasoning=reasoning,
        contextual=contextual or None,
        standalone=standalone,
        referents=list(cast(list[str], referents)),
    )


class RewritePrompt(Protocol):
    cfg: Config
    prompt_template: str
    subject_prompt_template: str

    def _nlp_for_session(
        self, session: Session, *, language: str | None = None
    ) -> Any: ...

    def _build_topic_detect_prompt(
        self,
        session: Session,
        original_query: str,
        previous_user_utterance: str,
        rolling_topic_summary: str,
        *,
        strict_english: bool,
        strict_language: str | None = None,
        subject_context: bool = False,
    ) -> str:
        # NOTE: We intentionally omit the actual file path from current_user_utterance.
        # The chat history is already scoped to the same file_tag by ChromaDB's where-filter
        # (see ChatContext._fetch_context_docs), so the LLM does not need the path to detect
        # topic continuity. Injecting a real path caused the LLM to embed it into rewrites.
        file_tag = session.file_name or session.file_path or ""
        current_ctx = "[File filter active]" if file_tag else "[No file filter]"
        current_user_utterance = (
            original_query if subject_context else f"{current_ctx} {original_query}"
        )
        retrieval_language: str = (
            getattr(session, "retrieval_language", None) or "english"
        )
        template = (
            self.subject_prompt_template if subject_context else self.prompt_template
        )
        formatted = template.format(
            previous_user_utterance=previous_user_utterance,
            rolling_topic_summary=rolling_topic_summary,
            current_user_utterance=current_user_utterance,
            output_language=retrieval_language,
            strict_rewrite_mode=(
                "strict" if (strict_english or strict_language) else "standard"
            ),
        )
        if (
            getattr(session, "keyword_action_split", None) is not None
            and not subject_context
        ):
            formatted += self.cfg.get_str("_PROMPT_TOPIC_DETECT_SPLIT_QUESTION")
        if strict_language and not strict_english:
            formatted += self.cfg.get_str(
                "_PROMPT_TOPIC_DETECT_STRICT_LANGUAGE"
            ).format(language=strict_language)
        if strict_english:
            formatted += self.cfg.get_str("_PROMPT_TOPIC_DETECT_STRICT_ENGLISH")
        if subject_context:
            return formatted
        formatted += self.cfg.get_str("_PROMPT_TOPIC_DETECT_REFERENCE_CHECK")
        nlp = self._nlp_for_session(session)
        query_doc = nlp(original_query)
        selection = next(
            (
                token
                for token in query_doc
                if is_elliptical_selection_pronoun(token, query_doc, nlp=nlp)
                or is_contextual_plural_pronoun(token, query_doc)
            ),
            None,
        )
        if selection is not None:
            formatted += self.cfg.get_str(
                "_PROMPT_TOPIC_DETECT_GROUP_REFERENCE"
            ).format(reference=json.dumps(selection.text))
        return formatted

    @staticmethod
    def _reference_failure(
        data: dict[str, Any], query: str, context: str, nlp: Any
    ) -> tuple[str, str]:
        resolution: object = data.get("reference_resolution")
        if resolution is None:
            return "", ""
        if not isinstance(resolution, dict):
            raise ValueError("reference_resolution must be an object")
        fields = cast(dict[str, object], resolution)
        status = fields.get("status")
        reference = fields.get("reference")
        candidates = fields.get("candidates")
        if (
            status not in ("none", "resolved", "missing", "ambiguous")
            or not isinstance(reference, str)
            or not isinstance(candidates, list)
        ):
            raise ValueError("invalid reference_resolution fields")
        names: list[str] = []
        for candidate in cast(list[object], candidates):
            if not isinstance(candidate, str) or not candidate.strip():
                raise ValueError("reference candidates must be nonempty strings")
            name = candidate.strip()
            if not contains_word(context, name):
                raise ValueError(
                    "reference candidate is not present in the supplied context"
                )
            if name.casefold() not in {item.casefold() for item in names}:
                names.append(name)
        reference = reference.strip()
        if reference and not contains_word(query, reference):
            raise ValueError("reference is not present in the current query")
        reference_spans = (
            list(re.finditer(word_pattern(reference), query, re.IGNORECASE))
            if reference
            else []
        )
        # Isolated references can receive a different number than in their clause.
        singular = any(
            "Sing" in token.morph.get("Number")
            and not SubjectQueryVocabulary().is_plural_selector(token, nlp)
            for token in nlp(query)
            if any(
                match.start() <= token.idx < match.end() for match in reference_spans
            )
        )
        if singular and len(names) > 1:
            status = "ambiguous"
        elif reference.strip() and not names:
            status = "missing"
        if status in ("none", "resolved"):
            return "", ""
        if not reference:
            raise ValueError(
                "an unresolved reference must identify text from the current query"
            )
        if status == "ambiguous":
            if len(names) < 2:
                raise ValueError(
                    "ambiguous references require at least two distinct candidates"
                )
            choices = ", ".join(f'"{name}"' for name in names)
            return (
                f'the reference "{reference}" has multiple possible referents: {choices}; '
                "please name the intended subject",
                "ambiguous_reference",
            )
        return (
            f'no referent for "{reference}" was found in the supplied context',
            "missing_referent",
        )
