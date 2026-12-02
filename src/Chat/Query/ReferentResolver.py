"""Deterministic, inspectable reference resolution for retrieval queries."""

from __future__ import annotations

import math
import re
from dataclasses import asdict, dataclass
from typing import Any, cast

from Chat.Query.SubjectQuery import (has_explicit_reflexive_subject,
                                     technical_identifiers)
from Config.Config import Config
from Globals.Session import Session


@dataclass(frozen=True)
class ReferentSource:
    """One history message or supplied chunk, with its source-local turn index."""

    text: str
    role: str
    turn: int


@dataclass(frozen=True)
class Reference:
    """A query span to replace; ``head`` and ``ordinal`` constrain candidates."""

    text: str
    start: int
    end: int
    number: str
    head: str = ""
    ordinal: str = ""
    possessive: bool = False


@dataclass(frozen=True)
class Mention:
    """An extracted noun phrase and the provenance needed to explain its score."""

    text: str
    head: str
    root_pos: str
    number: str
    role: str
    turn: int
    start: int
    end: int
    sentence: str
    prominence: float


@dataclass(frozen=True)
class CandidateScore:
    """One candidate's weighted score, individual features, and supporting mentions."""

    candidate: str
    score: float
    features: dict[str, float]
    compatible: bool
    mentions: list[Mention]


def close_candidates(
    scores: list[CandidateScore], margin: float
) -> list[CandidateScore]:
    """Return compatible candidates within the configured margin of the leader."""
    eligible = [score for score in scores if score.compatible]
    if len(eligible) < 2:
        return []
    highest = max(score.score for score in eligible)
    return [score for score in eligible if highest - score.score < margin]


@dataclass(frozen=True)
class ReferentDecision:
    """Decision for one query span, including rejected candidates and the reason."""

    pronoun: str
    start: int
    end: int
    selected_referent: str | None
    confidence: float
    candidate_scores: list[CandidateScore]
    reason: str


@dataclass(frozen=True)
class ReferentResolution:
    """Complete, serializable record of a resolution attempt, including inputs."""

    original_query: str
    expanded_query: str
    sources: list[ReferentSource]
    references: list[Reference]
    weights: dict[str, float]
    confidence_threshold: float
    ambiguity_margin: float
    decisions: list[ReferentDecision]

    def trace(self) -> dict[str, Any]:
        return asdict(self)


class ReferentResolver:
    """Extract and score referents without delegating the decision to an LLM."""

    FEATURE_NAMES = (
        "topic_continuity",
        "recency",
        "grammar",
        "semantic_compatibility",
        "frequency",
    )

    def __init__(self, *, nlp: Any, session: Session | None = None) -> None:
        self.nlp = nlp
        # Read through the shared configuration loader rather than accepting a
        # copied settings dictionary from the caller. Each resolver instance
        # validates and snapshots the settings it will include in its trace.
        config = dict(Config().get_dict("_REFERENT_RESOLUTION"))
        if session is not None:
            for name in ("confidence_threshold", "ambiguity_margin"):
                override = getattr(session, f"referent_{name}", None)
                if override is not None:
                    config[name] = override
        self.threshold = self._number(config, "confidence_threshold")
        self.margin = self._number(config, "ambiguity_margin")
        raw_weights = config.get("weights")
        if not isinstance(raw_weights, dict):
            raise ValueError("_REFERENT_RESOLUTION.weights must be a mapping")
        weights = cast(dict[str, Any], raw_weights)
        self.weights = {
            name: self._number(weights, name) for name in self.FEATURE_NAMES
        }
        # A normalized weighted sum keeps candidate scores in [0, 1]; it does
        # not make them calibrated probabilities of a correct resolution.
        if not math.isclose(sum(self.weights.values()), 1.0, abs_tol=1e-9):
            raise ValueError("_REFERENT_RESOLUTION.weights must sum to 1")

    @staticmethod
    def _number(values: dict[str, Any], key: str) -> float:
        value = values.get(key)
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError(f"_REFERENT_RESOLUTION.{key} must be a number in [0, 1]")
        number = float(value)
        if not math.isfinite(number) or not 0 <= number <= 1:
            raise ValueError(f"_REFERENT_RESOLUTION.{key} must be a number in [0, 1]")
        return number

    @classmethod
    def validate_setting(cls, name: str, value: str) -> float:
        if name not in ("confidence_threshold", "ambiguity_margin"):
            raise ValueError(f"Unknown referent-resolution setting: {name}")
        try:
            number = float(value)
        except ValueError as exc:
            raise ValueError(f"{name} must be a number in [0, 1]") from exc
        return cls._number({name: number}, name)

    @staticmethod
    def _number_of(token: Any) -> str:
        # Missing or conflicting morphology is unknown, not singular by default.
        numbers = token.morph.get("Number")
        return numbers[0] if len(numbers) == 1 else ""

    def _references(self, query: str, doc: Any) -> list[Reference]:
        """Find context-dependent spans while leaving clear local subjects alone."""
        tokens = list(doc)
        references: list[Reference] = []
        for token in tokens:
            # Interrogatives, first/second person and reflexives cannot safely
            # be treated as ordinary third-person referents.
            if token.pos_ != "PRON":
                continue
            if token.text.casefold() in {"which", "who", "whom", "what"}:
                continue
            if "Int" in token.morph.get("PronType") or token.tag_ in {
                "WP",
                "WP$",
                "WDT",
            }:
                continue
            if any(person in {"1", "2"} for person in token.morph.get("Person")):
                continue
            if "Yes" in token.morph.get("Reflex"):
                continue
            possessive = "Yes" in token.morph.get("Poss")
            if possessive and any(
                previous.i < token.i
                and previous.pos_ in {"NOUN", "PROPN"}
                and self._number_of(previous) == self._number_of(token)
                and self._number_of(token)
                for previous in tokens
            ):
                continue
            if has_explicit_reflexive_subject(token, tokens):
                continue
            # A matching earlier subject in another clause can supply the
            # antecedent locally, e.g. "bees fly and they collect pollen".
            # An earlier noun in the same clause is not enough to assume this.
            # nsubj: nominal subject ("cats" in "cats eat fish").
            # nsubjpass: passive nominal subject ("fish" in "fish are eaten").
            if token.dep_ in {"nsubj", "nsubjpass"} and any(
                t.i < token.i
                and t.pos_ in {"NOUN", "PROPN"}
                and t.dep_ in {"nsubj", "nsubjpass"}
                and t.head != token.head
                and self._number_of(t) == self._number_of(token)
                and self._number_of(token)
                for t in tokens
            ):
                continue
            references.append(
                Reference(
                    token.text,
                    token.idx,
                    token.idx + len(token.text),
                    self._number_of(token),
                    possessive=possessive,
                )
            )
        if getattr(doc, "lang_", "") == "en":
            # English ordinals are spans rather than pronoun tokens. Resolve
            # them only if scoring can identify a reliable ordered pair.
            for match in re.finditer(
                r"\bthe\s+(former|latter)\b", query, re.IGNORECASE
            ):
                references.append(
                    Reference(
                        match.group(),
                        match.start(),
                        match.end(),
                        "Sing",
                        ordinal=match.group(1).casefold(),
                    )
                )
            for chunk in doc.noun_chunks:
                # Definite and demonstrative noun phrases can refer back to a
                # more specific earlier phrase, such as "the card" to "graphics card".
                # A proper-name head already identifies its subject.
                # Do not add a second reference for an overlapping ordinal.
                has_local_of_complement = any(
                    child.dep_ == "prep"
                    and child.lemma_.casefold() == "of"
                    and any(
                        descendant.pos_ in {"NOUN", "PROPN"}
                        for descendant in child.subtree
                    )
                    for child in chunk.root.children
                )
                if (
                    chunk.root.pos_ == "NOUN"
                    and chunk[0].text.casefold()
                    in {"the", "this", "that", "these", "those"}
                    and not has_local_of_complement
                    and not any(
                        ref.start < chunk.end_char and chunk.start_char < ref.end
                        for ref in references
                    )
                ):
                    references.append(
                        Reference(
                            chunk.text,
                            chunk.start_char,
                            chunk.end_char,
                            self._number_of(chunk.root),
                            head=chunk.root.lemma_.casefold(),
                        )
                    )
        return sorted(references, key=lambda ref: (ref.start, ref.end))

    def extract_mentions(self, sources: list[ReferentSource]) -> list[Mention]:
        """Extract noun phrases while retaining source offsets and grammatical role."""
        mentions: list[Mention] = []
        for source in sources:
            doc = self.nlp(source.text)
            identifiers = technical_identifiers(source.text)
            source_mentions: list[Mention] = []
            for chunk in doc.noun_chunks:
                root = chunk.root
                if root.pos_ not in {"NOUN", "PROPN"}:
                    continue
                if any(
                    match.start() <= root.idx < match.end() for match in identifiers
                ):
                    continue
                start = chunk.start
                # Drop leading determiners so "a card" and "the card" can
                # contribute to the same candidate; preserve descriptive words.
                while start < chunk.end and doc[start].pos_ == "DET":
                    start += 1
                if start >= chunk.end:
                    continue
                text = doc[start : chunk.end].text.strip()
                if not text:
                    continue
                first_word = doc[start]
                # Sentence-initial capitalization of common nouns should not
                # force a capital into the middle of an expanded question.
                if (
                    first_word.is_sent_start
                    and first_word.pos_ == "NOUN"
                    and first_word.text.istitle()
                ):
                    text = text[0].lower() + text[1:]
                # csubj is a clausal subject; sb is the German subject label.
                subject_dependencies = {"nsubj", "nsubjpass", "csubj", "sb"}
                # A coordinated subject has the same prominence as the head
                # subject; otherwise a list's first member would win by position.
                prominence = (
                    1.0
                    if root.dep_ in subject_dependencies
                    or (root.dep_ == "conj" and root.head.dep_ in subject_dependencies)
                    else 0.4
                )
                source_mentions.append(
                    Mention(
                        text=text,
                        head=root.lemma_.casefold(),
                        root_pos=root.pos_,
                        number=self._number_of(root),
                        role=source.role,
                        turn=source.turn,
                        start=doc[start].idx,
                        end=chunk.end_char,
                        sentence=root.sent.text,
                        prominence=prominence,
                    )
                )
            for match in identifiers:
                if any(
                    mention.start <= match.start() and match.end() <= mention.end
                    for mention in source_mentions
                ):
                    continue
                first_token = next(
                    token
                    for token in doc
                    if token.idx <= match.start() < token.idx + len(token.text)
                )
                source_mentions.append(
                    Mention(
                        text=match.group(),
                        head=match.group().casefold(),
                        root_pos="PROPN",
                        number="Sing",
                        role=source.role,
                        turn=source.turn,
                        start=match.start(),
                        end=match.end(),
                        sentence=first_token.sent.text,
                        prominence=0.4,
                    )
                )
            mentions.extend(sorted(source_mentions, key=lambda mention: mention.start))
        return mentions

    def resolve(
        self,
        query: str,
        history: list[ReferentSource],
        retrieved_context: list[ReferentSource] | None = None,
        *,
        cached_mentions: dict[tuple[str, int], list[Mention]] | None = None,
    ) -> ReferentResolution:
        """Score every candidate for every reference and return the full trace.

        ``retrieved_context`` is optional and supplied by the caller; this
        component never performs a preliminary retrieval or calls an LLM.
        Scores are deterministic for the supplied texts, parser and settings.
        """
        query_doc = self.nlp(query)
        detected_references = self._references(query, query_doc)
        sources = [*history, *(retrieved_context or [])]
        mentions = self._collect_mentions(sources, cached_mentions)
        # Aggregate exact case-insensitive phrase matches, retaining every
        # occurrence for frequency, grammatical prominence and provenance.
        groups: dict[str, list[Mention]] = {}
        for mention in mentions:
            groups.setdefault(mention.text.casefold(), []).append(mention)
        latest = max((mention.turn for mention in mentions), default=0)
        oldest = min((mention.turn for mention in mentions), default=0)
        latest_user = max(
            (
                mention.turn
                for mention in mentions
                if mention.role in {"user", "user_subject"}
            ),
            default=-1,
        )
        max_frequency = max((len(group) for group in groups.values()), default=1)
        references: list[Reference] = []
        decisions: list[ReferentDecision] = []
        for ref in detected_references:
            ordinal_key = self._ordinal_candidate(ref, mentions)
            query_words = self._content_words(query_doc, excluded_ref=ref)
            description_words = {
                token.lemma_.casefold()
                for token in query_doc
                if ref.head
                and ref.start <= token.idx < ref.end
                and token.pos_ in {"NOUN", "PROPN", "ADJ", "VERB", "NUM"}
            }
            scores: list[CandidateScore] = []
            for group in groups.values():
                scores.append(
                    self._score_candidate(
                        ref,
                        ordinal_key,
                        group,
                        query_words,
                        description_words,
                        latest,
                        oldest,
                        latest_user,
                        max_frequency,
                    )
                )
            # "The card" can name a new topic; unlike "this card", it does
            # not require an antecedent when no compatible description exists.
            if (
                ref.head
                and ref.text.split()[0].casefold() == "the"
                and not any(score.compatible for score in scores)
            ):
                continue
            references.append(ref)
            decisions.append(self._decide_reference(ref, scores, ordinal_key))
        expanded = self._expand_resolved_query(query, references, decisions)
        return ReferentResolution(
            query,
            expanded,
            sources,
            references,
            dict(self.weights),
            self.threshold,
            self.margin,
            decisions,
        )

    def _collect_mentions(
        self,
        sources: list[ReferentSource],
        cached_mentions: dict[tuple[str, int], list[Mention]] | None,
    ) -> list[Mention]:
        """Reuse validated mention caches or extract mentions for uncached sources."""
        mentions: list[Mention] = []
        for source in sources:
            key = (source.role, source.turn)
            if cached_mentions is not None and key in cached_mentions:
                mentions.extend(cached_mentions[key])
            else:
                mentions.extend(self.extract_mentions([source]))
        return mentions

    def _ordinal_candidate(
        self,
        ref: Reference,
        mentions: list[Mention],
    ) -> str | None:
        """Resolve former/latter only from a distinct ordered pair in one sentence."""
        if not ref.ordinal or not mentions:
            return None
        newest_turn = max(mention.turn for mention in mentions)
        latest_mentions = [m for m in mentions if m.turn == newest_turn]
        last = latest_mentions[-1]
        pair = [
            mention
            for mention in latest_mentions
            if mention.role == last.role and mention.sentence == last.sentence
        ]
        if (
            len(pair) == 2
            and pair[0].text.casefold() != pair[1].text.casefold()
            and re.search(
                rf"\b{re.escape(pair[0].text)}\s+(?:and|or)\s+"
                rf"(?:(?:the|a|an)\s+)?{re.escape(pair[1].text)}\b",
                last.sentence,
                re.IGNORECASE,
            )
        ):
            return pair[0 if ref.ordinal == "former" else 1].text.casefold()
        return None

    def _content_words(
        self,
        doc: Any,
        *,
        excluded_ref: Reference | None = None,
    ) -> set[str]:
        """Return normalized content words outside the reference span."""
        return {
            token.lemma_.casefold()
            for token in doc
            if token.pos_ in {"NOUN", "PROPN", "VERB", "ADJ"}
            and not (
                excluded_ref is not None
                and excluded_ref.start <= token.idx < excluded_ref.end
            )
        }

    def _score_candidate(
        self,
        ref: Reference,
        ordinal_key: str | None,
        group: list[Mention],
        query_words: set[str],
        description_words: set[str],
        latest: int,
        oldest: int,
        latest_user: int,
        max_frequency: int,
    ) -> CandidateScore:
        """Build one candidate's explicit heuristic features and weighted score."""
        best = max(group, key=lambda m: (m.turn, m.prominence, -m.start))
        compatible = not (
            not ref.ordinal
            and ref.number
            and best.number
            and ref.number != best.number
            or ref.head
            and ref.head != best.head
            or ref.head
            and not description_words.issubset(
                {
                    token.lemma_.casefold()
                    for token in self.nlp(best.text)
                    if token.pos_ in {"NOUN", "PROPN", "ADJ", "VERB", "NUM"}
                }
            )
            or ref.ordinal
            and best.text.casefold() != ordinal_key
        )
        sentence_words = self._content_words(self.nlp(best.sentence))
        overlap = len(query_words & sentence_words) / max(1, len(query_words))
        features = {
            "topic_continuity": (
                1.0
                if (ref.ordinal or ref.head)
                and compatible
                or any(
                    m.role in {"user", "user_subject"} and m.turn == latest_user
                    for m in group
                )
                else overlap
            ),
            "recency": (best.turn - oldest + 1) / (latest - oldest + 1),
            "grammar": max(m.prominence for m in group),
            "semantic_compatibility": (
                0.0
                if not compatible
                else 1.0 if ref.ordinal or ref.number and best.number else 0.5
            ),
            "frequency": len(group) / max_frequency,
        }
        score = sum(self.weights[name] * features[name] for name in self.FEATURE_NAMES)
        return CandidateScore(best.text, score, features, compatible, group)

    def _decide_reference(
        self,
        ref: Reference,
        scores: list[CandidateScore],
        ordinal_key: str | None,
    ) -> ReferentDecision:
        """Sort candidates and apply threshold and ambiguity abstention rules."""
        # Stable lexical tie ordering makes traces reproducible.
        scores.sort(
            key=lambda item: (-item.score, item.candidate.casefold(), item.candidate)
        )
        eligible = [score for score in scores if score.compatible]
        selected: CandidateScore | None = None
        reason = "no compatible candidates"
        if ref.ordinal and not ordinal_key:
            reason = "ordinal reference requires an unambiguous ordered pair"
        elif eligible:
            winner = eligible[0]
            if winner.score <= self.threshold:
                reason = "does not exceed confidence threshold"
            elif len(close_candidates(scores, self.margin)) > 1:
                reason = "candidate scores are too close"
            else:
                selected = winner
                reason = "accepted"
        return ReferentDecision(
            ref.text,
            ref.start,
            ref.end,
            selected.candidate if selected else None,
            selected.score if selected else (eligible[0].score if eligible else 0.0),
            scores,
            reason,
        )

    def _expand_resolved_query(
        self,
        query: str,
        references: list[Reference],
        decisions: list[ReferentDecision],
    ) -> str:
        """Expand atomically; reverse spans preserve original character offsets."""
        if not all(decision.selected_referent for decision in decisions):
            return query
        expanded = query
        for ref, decision in reversed(list(zip(references, decisions))):
            replacement = decision.selected_referent or ""
            candidate = next(
                item
                for item in decision.candidate_scores
                if item.candidate == decision.selected_referent
            )
            mention = max(
                candidate.mentions,
                key=lambda m: (m.turn, m.prominence, -m.start),
            )
            if ref.possessive:
                replacement = (
                    f"{replacement}'"
                    if mention.number == "Plur" and replacement.casefold().endswith("s")
                    else f"{replacement}'s"
                )
            elif ref.head or (
                (ref.number == "Sing" or ref.ordinal)
                and mention.root_pos == "NOUN"
                and mention.number == "Sing"
            ):
                replacement = f"the {replacement}"
            if ref.start == 0 and ref.text[:1].isupper():
                replacement = replacement[:1].upper() + replacement[1:]
            expanded = (
                expanded[: decision.start] + replacement + expanded[decision.end :]
            )
        return expanded
