"""Query rewrite mode, gating and per-turn failure state shared by the CLI and orchestration."""

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any, Literal, cast

RewriteMode = Literal["salient", "salient_fallback", "last_answer", "off"]
# A bool, or a callable that reads the configured default only when it is needed.
DefaultEnabled = bool | Callable[[], bool]
REWRITE_MODES: tuple[RewriteMode, ...] = (
    "salient",
    "salient_fallback",
    "last_answer",
    "off",
)


def validate_rewrite_mode(value: Any) -> RewriteMode:
    """Validate and normalize a configured query-rewrite mode."""
    if not isinstance(value, str) or value.strip().lower() not in REWRITE_MODES:
        raise ValueError(f"query_rewrite must be one of: {', '.join(REWRITE_MODES)}")
    return cast(RewriteMode, value.strip().lower())


def resolve_rewrite_mode(cfg: Any, session: Any) -> RewriteMode:
    """Resolve the active rewrite mode from session overrides and configuration."""
    if getattr(session, "enable_query_rewrite", None) is False:
        return "off"
    override = getattr(session, "query_rewrite_mode", None)
    if override is not None:
        return validate_rewrite_mode(override)
    config: dict[str, Any] = (
        cfg.get_dict("_QUERY_REWRITE", {}) if cfg is not None else {}
    )
    return validate_rewrite_mode(config.get("mode", "salient_fallback"))


def rewrite_enabled(session: Any, *, default_enabled: DefaultEnabled) -> bool:
    """Return whether query rewriting is enabled for this turn.

    An explicit session switch wins; ``default_enabled`` (the configured mode)
    is consulted only when neither the switch nor an active mode is set.
    """
    mode = getattr(session, "active_query_rewrite_mode", None)
    if mode == "off":
        return False
    setting = getattr(session, "enable_query_rewrite", None)
    if setting is not None:
        return bool(setting)
    if mode is not None:
        return True
    return bool(default_enabled() if callable(default_enabled) else default_enabled)


def can_use_rewrite_history(session: Any, *, default_enabled: DefaultEnabled) -> bool:
    """Return whether conversation history may resolve references this turn."""
    return (
        bool(getattr(session, "use_chat_context", False))
        and not getattr(session, "force_skip_rewrite", False)
        and getattr(session, "enable_pronoun_substitution", None) is not False
        and rewrite_enabled(session, default_enabled=default_enabled)
    )


def clear_rewrite_failure(session: Any) -> None:
    """Reset the one-shot rewrite failure flags."""
    session.rewrite_was_underspecified = False
    session.rewrite_underspecified_reason = ""
    session.rewrite_failure_kind = ""


def mark_rewrite_failure(session: Any, reason: str, kind: str) -> None:
    """Mark the turn as underspecified with a user-facing reason and kind."""
    session.rewrite_was_underspecified = True
    session.rewrite_underspecified_reason = reason
    session.rewrite_failure_kind = kind


@dataclass(frozen=True, slots=True)
class RewriteFailureState:
    """Snapshot of the rewrite failure flags, restorable after a retry."""

    underspecified: bool
    reason: str
    kind: str

    @classmethod
    def capture(cls, session: Any) -> "RewriteFailureState":
        """Snapshot the session's current rewrite-failure fields."""
        return cls(
            bool(getattr(session, "rewrite_was_underspecified", False)),
            str(getattr(session, "rewrite_underspecified_reason", "") or ""),
            str(getattr(session, "rewrite_failure_kind", "") or ""),
        )

    def restore(self, session: Any) -> None:
        """Restore the rewrite-failure fields from this snapshot."""
        session.rewrite_was_underspecified = self.underspecified
        session.rewrite_underspecified_reason = self.reason
        session.rewrite_failure_kind = self.kind
