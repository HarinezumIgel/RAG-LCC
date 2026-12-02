"""Versioned, per-turn annotations used by reference resolution."""

from __future__ import annotations

import hashlib
import json
import re
from dataclasses import asdict, dataclass, replace
from typing import Any, TypeGuard

from Chat.Query.ReferentResolver import (Mention, ReferentResolver,
                                         ReferentSource)
from Chat.Query.SubjectQuery import (analyze_subject_query,
                                     is_elliptical_selection_pronoun)


def _is_mapping(value: object) -> TypeGuard[dict[Any, Any]]:
    return isinstance(value, dict)


def _is_list(value: object) -> TypeGuard[list[Any]]:
    return isinstance(value, list)


@dataclass(frozen=True)
class ChatHistoryMetadata:
    """Annotations derived from one completed turn, not generated facts."""

    version: int
    source_digest: str
    parser_id: str
    mentions: list[Mention]
    action: str
    resumed_query: str
    resolutions: list[dict[str, Any]]
    subject_query: str
    subject_source: str
    subjects: list[Mention]
    references: list[dict[str, Any]]
    ellipsis: list[dict[str, str]]

    VERSION = 3
    MAX_BYTES = 32768

    @staticmethod
    def digest(user: str, answer: str) -> str:
        source = json.dumps([user, answer], ensure_ascii=False, separators=(",", ":"))
        return hashlib.sha256(source.encode("utf-8")).hexdigest()

    @staticmethod
    def parser_identity(nlp: Any) -> str:
        metadata = getattr(nlp, "meta", {})
        if not _is_mapping(metadata):
            raise ValueError("language parser metadata must be a mapping")
        return json.dumps(
            [metadata.get("lang"), metadata.get("name"), metadata.get("version")],
            ensure_ascii=False,
            separators=(",", ":"),
        )

    @staticmethod
    def _subject_mentions(
        resolver: ReferentResolver,
        turn: int,
        query: str,
        references: list[dict[str, Any]],
        user_tokens: list[Any],
        offset: int,
    ) -> list[Mention]:
        if not query:
            return []
        mentions = resolver.extract_mentions(
            [ReferentSource(query, "user_subject", turn)]
        )
        selected: list[Mention] = []
        for reference in references:
            name = reference["referent"]
            if not isinstance(name, str) or not name:
                continue
            isolated = resolver.extract_mentions(
                [ReferentSource(name, "user_subject", turn)]
            )
            if len(isolated) != 1 or isolated[0].text.casefold() != name.casefold():
                continue
            token = next(
                (
                    item
                    for item in user_tokens
                    if item.idx + offset == reference["start"]
                ),
                None,
            )
            prominence = (
                1.0
                if token is not None
                and token.dep_ in {"nsubj", "nsubjpass", "csubj", "sb"}
                else 0.4
            )
            for match in re.finditer(
                r"(?<!\w)" + re.escape(name) + r"(?!\w)", query, re.IGNORECASE
            ):
                if any(
                    item.start == match.start() and item.end == match.end()
                    for item in selected
                ):
                    continue
                selected.append(
                    replace(
                        isolated[0],
                        text=match.group(),
                        start=match.start(),
                        end=match.end(),
                        sentence=query,
                        prominence=prominence,
                    )
                )
        if selected:
            mentions = [
                mention
                for mention in mentions
                if not any(
                    item.start < mention.end and mention.start < item.end
                    for item in selected
                )
            ]
        return mentions + selected

    @classmethod
    def create(
        cls,
        resolver: ReferentResolver,
        turn: int,
        user: str,
        answer: str,
        action: str,
        resolution: dict[str, Any] | None,
        *,
        subject_query: str = "",
        subject_source: str = "",
        inherited_subject: bool = False,
        inherited_mentions: list[Mention] | None = None,
    ) -> ChatHistoryMetadata:
        sources = [
            ReferentSource(user, "user", turn),
            ReferentSource(answer, "assistant", turn),
        ]
        decisions = (resolution or {}).get("decisions", [])
        resolution_query = (resolution or {}).get("original_query")
        query_offset = (
            len(user) - len(resolution_query)
            if isinstance(resolution_query, str)
            and resolution_query
            and user.endswith(resolution_query)
            else None
        )
        references: list[dict[str, Any]] = [
            {
                "reference": item["pronoun"],
                "start": item["start"] + query_offset,
                "end": item["end"] + query_offset,
                "referent": item.get("selected_referent"),
                "status": (
                    "resolved"
                    if item.get("selected_referent")
                    else (
                        "resolved_by_fallback"
                        if (resolution or {}).get("status") == "resolved_by_fallback"
                        else "unresolved"
                    )
                ),
            }
            for item in decisions
            if _is_mapping(item)
            and isinstance(item.get("pronoun"), str)
            and type(item.get("start")) is int
            and type(item.get("end")) is int
            and query_offset is not None
            and isinstance(resolution_query, str)
            and 0 <= item["start"] < item["end"] <= len(resolution_query)
            and resolution_query[item["start"] : item["end"]] == item["pronoun"]
            and (
                item.get("selected_referent") is None
                or isinstance(item.get("selected_referent"), str)
            )
        ]
        selected: list[dict[str, Any]] = [
            {"reference": item["pronoun"], "referent": item["selected_referent"]}
            for item in decisions
            if _is_mapping(item)
            and isinstance(item.get("pronoun"), str)
            and isinstance(item.get("selected_referent"), str)
        ]
        clarification = (resolution or {}).get("clarification_reply")
        resumed_query = ""
        if _is_mapping(clarification):
            reference = clarification.get("original_reference")
            referent = clarification.get("selected_referent")
            resumed = clarification.get("resumed_query")
            if (
                isinstance(reference, str)
                and isinstance(referent, str)
                and isinstance(resumed, str)
            ):
                selected.append({"reference": reference, "referent": referent})
                resumed_query = resumed
        grammar_query = (
            resolution_query
            if query_offset is not None and isinstance(resolution_query, str)
            else user
        )
        tokens = list(resolver.nlp(grammar_query))
        first = next(
            (token for token in tokens if not token.is_space and not token.is_punct),
            None,
        )
        selectors = [
            token.text
            for token in tokens
            if (
                token is first
                or "Int" in token.morph.get("PronType")
                or token.tag_ in {"WP", "WP$", "WDT"}
            )
            and is_elliptical_selection_pronoun(token, tokens, nlp=resolver.nlp)
        ]
        ellipsis: list[dict[str, str]] = []
        contextual_subject_resolved = bool(
            subject_query
            and subject_source in {"resolved", "expanded"}
            and subject_query.casefold() != user.casefold()
            and not analyze_subject_query(subject_query, resolver.nlp).needs_resolution
        )
        status = "resolved" if contextual_subject_resolved else "unresolved"
        if selectors:
            ellipsis.extend(
                {"kind": "selection", "text": text, "status": status}
                for text in selectors
            )
        if inherited_subject:
            ellipsis.append(
                {"kind": "inherited_subject", "text": user, "status": "resolved"}
            )
        elif (
            not selectors
            and not references
            and first is not None
            and (
                first.pos_ in {"CCONJ", "ADV", "ADP"}
                or (
                    (
                        "Int" in first.morph.get("PronType")
                        or first.tag_ in {"WP", "WP$", "WDT", "WRB"}
                    )
                    and first.head is not first
                    and first.head.pos_ == "ADP"
                )
            )
        ):
            analysis = analyze_subject_query(grammar_query, resolver.nlp)
            if analysis.needs_resolution and analysis.has_nouns:
                ellipsis.append(
                    {"kind": "fragment", "text": grammar_query, "status": status}
                )
        # Preserve grounded candidates present in an accepted fallback without
        # claiming the fallback provided an explicit reference mapping.
        subject_references = list(references)
        if (resolution or {}).get("status") == "resolved_by_fallback":
            for item in decisions:
                if (
                    not _is_mapping(item)
                    or item.get("selected_referent") is not None
                    or type(item.get("start")) is not int
                    or type(item.get("end")) is not int
                    or not _is_list(item.get("candidate_scores"))
                ):
                    continue
                reference = next(
                    (
                        entry
                        for entry in references
                        if entry["start"] == item["start"] + (query_offset or 0)
                        and entry["end"] == item["end"] + (query_offset or 0)
                    ),
                    None,
                )
                if reference is None:
                    continue
                for candidate in item.get("candidate_scores", []):
                    if (
                        not _is_mapping(candidate)
                        or candidate.get("compatible") is not True
                    ):
                        continue
                    name = candidate.get("candidate")
                    if not isinstance(name, str) or not name:
                        continue
                    pattern = r"(?<!\w)" + re.escape(name) + r"(?!\w)"
                    if re.search(
                        pattern, subject_query, re.IGNORECASE
                    ) and not re.search(pattern, grammar_query, re.IGNORECASE):
                        subject_references.append({**reference, "referent": name})
        subjects = (
            [replace(mention, turn=turn) for mention in inherited_mentions]
            if inherited_mentions is not None
            else cls._subject_mentions(
                resolver,
                turn,
                subject_query,
                subject_references,
                tokens,
                query_offset or 0,
            )
        )
        return cls(
            cls.VERSION,
            cls.digest(user, answer),
            cls.parser_identity(resolver.nlp),
            resolver.extract_mentions(sources),
            action,
            resumed_query,
            selected,
            subject_query,
            subject_source,
            subjects,
            references,
            ellipsis,
        )

    def serialize(self) -> str:
        value = json.dumps(asdict(self), ensure_ascii=False, separators=(",", ":"))
        if len(value.encode("utf-8")) > self.MAX_BYTES:
            raise ValueError("chat history metadata exceeds the per-turn size limit")
        return value

    def validate_source(
        self,
        user: str,
        answer: str,
        nlp: Any,
        *,
        resolved_subject: str = "",
        expanded_query: str = "",
    ) -> None:
        """Reject stale annotations rather than applying offsets to new text."""
        if self.source_digest != self.digest(user, answer):
            raise ValueError("history annotations do not match the stored turn")
        if self.parser_id != self.parser_identity(nlp):
            raise ValueError("history annotations use a different language parser")
        sources = {"user": user, "assistant": answer}
        if any(
            sources[mention.role][mention.start : mention.end].casefold()
            != mention.text.casefold()
            for mention in self.mentions
        ):
            raise ValueError("history mention does not match its source text")
        source_text = {
            "": "",
            "original": user,
            "resolved": resolved_subject,
            "expanded": expanded_query,
        }[self.subject_source]
        if self.subject_query != source_text:
            raise ValueError("history subject does not match its source query")
        if any(
            self.subject_query[mention.start : mention.end].casefold()
            != mention.text.casefold()
            for mention in self.subjects
        ):
            raise ValueError("history subject mention does not match its source query")
        if any(
            item["end"] > len(user)
            or user[item["start"] : item["end"]] != item["reference"]
            for item in self.references
        ):
            raise ValueError("history reference does not match its source text")
        if any(item["text"] not in user for item in self.ellipsis):
            raise ValueError("history ellipsis does not match its source text")

    @classmethod
    def from_history(
        cls,
        encoded: Any,
        turn: int,
        user: str,
        answer: str,
        nlp: Any,
        *,
        resolved_subject: Any,
        expanded_query: Any,
    ) -> ChatHistoryMetadata:
        if not isinstance(encoded, str):
            raise ValueError("history annotations must be a JSON string")
        annotations = cls.deserialize(encoded, turn)
        annotations.validate_source(
            user,
            answer.strip(),
            nlp,
            resolved_subject=(
                resolved_subject if isinstance(resolved_subject, str) else ""
            ),
            expanded_query=expanded_query if isinstance(expanded_query, str) else "",
        )
        return annotations

    def fallback_context(self, user_query: str, subject: str) -> dict[str, Any]:
        """Separate earlier user and assistant mentions in the LLM context."""
        names = list(
            dict.fromkeys((mention.text, mention.role) for mention in self.mentions)
        )[:20]
        return {
            "entities": [{"name": name, "role": role} for name, role in names],
            "validated_subject": subject,
            "previous_user_query": user_query,
            "clarified_question": self.resumed_query,
            "previous_action": self.action,
            "resolved_references": self.resolutions,
            "subjects": (
                [mention.text for mention in self.subjects]
                if subject and subject == self.subject_query
                else []
            ),
            "references": self.references,
            "ellipsis": self.ellipsis,
        }

    @classmethod
    def deserialize(cls, value: str, turn: int) -> ChatHistoryMetadata:
        if len(value.encode("utf-8")) > cls.MAX_BYTES:
            raise ValueError("chat history metadata exceeds the per-turn size limit")
        try:
            data: Any = json.loads(value)
        except json.JSONDecodeError as exc:
            raise ValueError("invalid chat history metadata JSON") from exc
        if (
            not _is_mapping(data)
            or type(data.get("version")) is not int
            or data["version"] not in (1, 2, cls.VERSION)
        ):
            raise ValueError("unsupported chat history metadata version")
        raw_mentions = data.get("mentions")
        source_digest, parser_id = data.get("source_digest"), data.get("parser_id")
        action, resumed_query, resolutions = (
            data.get("action"),
            data.get("resumed_query"),
            data.get("resolutions"),
        )
        if (
            not _is_list(raw_mentions)
            or data["version"] == 1
            and not isinstance(data.get("resolved_subject"), str)
            or not isinstance(source_digest, str)
            or not isinstance(parser_id, str)
            or not isinstance(action, str)
            or not isinstance(resumed_query, str)
            or not _is_list(resolutions)
            or any(
                not _is_mapping(item)
                or not isinstance(item.get("reference"), str)
                or not isinstance(item.get("referent"), str)
                for item in resolutions
            )
        ):
            raise ValueError("invalid chat history metadata fields")

        def parse_mentions(items: list[Any], roles: set[str]) -> list[Mention]:
            mentions: list[Mention] = []
            for item in items:
                mentions.append(parse_mention(item, roles))
            return mentions

        def parse_mention(item: Any, roles: set[str]) -> Mention:
            if not _is_mapping(item):
                raise ValueError("invalid chat history mention")
            try:
                mention = Mention(**item)
            except TypeError as exc:
                raise ValueError("invalid chat history mention fields") from exc
            if (
                any(
                    not isinstance(getattr(mention, name), str)
                    for name in (
                        "text",
                        "head",
                        "root_pos",
                        "number",
                        "role",
                        "sentence",
                    )
                )
                or mention.role not in roles
                or type(mention.turn) is not int
                or mention.turn != turn
                or type(mention.start) is not int
                or type(mention.end) is not int
                or mention.start < 0
                or mention.end <= mention.start
                or type(mention.prominence) not in (int, float)
                or mention.prominence not in (0.4, 1.0)
            ):
                raise ValueError("invalid chat history mention values")
            return mention

        mentions = parse_mentions(raw_mentions, {"user", "assistant"})
        subject_query = data.get("subject_query", "")
        subject_source = data.get("subject_source", "")
        raw_subjects = data.get("subjects", [])
        references = data.get("references", [])
        ellipsis = data.get("ellipsis", [])
        if (
            not isinstance(subject_query, str)
            or subject_source not in ("", "original", "resolved", "expanded")
            or not _is_list(raw_subjects)
            or not _is_list(references)
            or not _is_list(ellipsis)
            or bool(subject_query) != bool(subject_source)
            or data["version"] == cls.VERSION
            and not all(
                key in data
                for key in (
                    "subject_query",
                    "subject_source",
                    "subjects",
                    "references",
                    "ellipsis",
                )
            )
        ):
            raise ValueError("invalid structured history fields")
        subjects = parse_mentions(raw_subjects, {"user_subject"})
        if any(
            not _is_mapping(item)
            or not isinstance(item.get("reference"), str)
            or type(item.get("start")) is not int
            or type(item.get("end")) is not int
            or item["start"] < 0
            or item["end"] <= item["start"]
            or item.get("status")
            not in ("resolved", "unresolved", "resolved_by_fallback")
            or (
                item.get("status") == "resolved"
                and (not isinstance(item.get("referent"), str) or not item["referent"])
            )
            or (item.get("status") != "resolved" and item.get("referent") is not None)
            for item in references
        ):
            raise ValueError("invalid history references")
        if any(
            not _is_mapping(item)
            or item.get("kind") not in ("selection", "inherited_subject", "fragment")
            or not isinstance(item.get("text"), str)
            or not item["text"]
            or item.get("status") not in ("resolved", "unresolved")
            for item in ellipsis
        ):
            raise ValueError("invalid history ellipsis")
        return cls(
            cls.VERSION,
            source_digest,
            parser_id,
            mentions,
            action,
            resumed_query,
            resolutions,
            subject_query,
            subject_source,
            subjects,
            references,
            ellipsis,
        )
