import logging
import re
import textwrap
import time
from collections.abc import Callable, Generator
from contextlib import contextmanager
from contextvars import ContextVar
from typing import Any

from Globals.Globals import Globals
from Gui.Colors import *
from Gui.Symbols import Symbols
from Helpers.SensitiveData import mask_sensitive_data

_ANSI_RE = re.compile(r"\033\[[0-9;]*m")
_SUPPRESS_INFO: ContextVar[bool] = ContextVar(
    "pretty_writer_suppress_info", default=False
)


def _fallback_wcswidth(s: Any) -> int:
    return len(s)


try:
    from wcwidth import wcswidth as _wcswidth  # type: ignore[assignment]

    wcswidth: Any = _wcswidth  # type: ignore[reportUnknownVariableType]
except Exception:
    wcswidth: Any = _fallback_wcswidth  # type: ignore[no-redef]


def _strip_ansi(text: str) -> str:
    """Remove ANSI escape sequences so wcswidth counts display chars only."""
    return _ANSI_RE.sub("", text)


class PrettyWriter:
    """
    Utility class for pretty terminal and log output with icons, colors, and wrapping.
    """

    @staticmethod
    @contextmanager
    def suppress_info() -> Generator[None, None, None]:
        """Quiet informational output in this execution context, not other requests."""
        token = _SUPPRESS_INFO.set(True)
        try:
            yield
        finally:
            _SUPPRESS_INFO.reset(token)

    def __init__(
        self,
        logger: logging.Logger | None = None,
        *,
        cfg: Any = None,
        always_on: bool = False,
    ) -> None:
        """
        :param logger:    an optional Python Logger; if provided,
                         calls to write() will also emit log entries.
        :param cfg:       optional Config instance (injected for testing).
        :param always_on: when True, write() ignores the DEBUG_LEVEL == 0 guard
                         and always prints (used for startup / informer output).
        """
        from Config.Config import Config

        self.cfg: Config = cfg if isinstance(cfg, Config) else Config()
        self.logger: logging.Logger | None = logger
        self.globalsInstance: Globals = Globals()
        self.always_on: bool = always_on

    @property
    def terminal_line_size(self) -> int:
        """Read TERMINAL_LINE_SIZE live from config so runtime changes take effect immediately."""
        from Helpers.DebugHelper import \
            DebugHelper  # lazy — avoids circular import

        raw: Any = self.cfg.get("TERMINAL_LINE_SIZE")
        if isinstance(raw, dict):
            key = "debug" if DebugHelper.level(self.cfg) > 0 else "no_debug"
            return int(raw.get(key, raw.get("debug", 160)))  # type: ignore[reportUnknownArgumentType]
        return int(str(raw)) if raw is not None else 160

    def _get_icon(self, severity: str, restore_colour: str = RESET) -> str:
        """
        Map severity string to a terminal-safe icon.
        Delegates to Gui.Symbols which auto-detects emoji support.
        """
        return Symbols.severity_icon(severity, restore_colour)

    @staticmethod
    def progress_description(message: str) -> str:
        """Prefix a live progress description like an informational message."""
        return f"{Symbols.severity_icon('I')}{'Progress':<30} {message}"

    def write(
        self,
        severity: str,
        label: str,
        message: str,
        indent_level: int = 1,
        label_width: int = 30,
        max_line_length: int | None = None,
        sleep_time: int = 0,
        color: str | None = None,
        icon_severity: str | None = None,
        force: bool = False,
        display_formatter: Callable[[str], str] | None = None,
        wrap: bool = True,
    ) -> str:
        """
        Print a formatted message to terminal and optionally to logger.
        Handles icons, colors, wrapping, and severity mapping. ``force``
        bypasses the global debug-level guard for an already-approved message.
        ``display_formatter`` styles the wrapped terminal output, not the log.
        ``wrap=False`` leaves line wrapping to the terminal.
        """
        if severity in ("D", "DEBUG"):
            indent_level = 3

        sev_upper = severity.strip().upper()
        is_error_or_warning = sev_upper in {"E", "ERROR", "W", "WARNING"}
        if _SUPPRESS_INFO.get() and not is_error_or_warning:
            return ""
        if not (self.always_on or force) and not is_error_or_warning:
            from Helpers.DebugHelper import \
                DebugHelper  # lazy — avoids circular import

            if DebugHelper.level(self.cfg) == 0:
                return ""

        if max_line_length is None:
            max_line_length = self.terminal_line_size

        indent: str = "" if indent_level == 1 else " " * indent_level
        message = mask_sensitive_data(message)

        # Determine the colour to restore after the icon
        restore = color if color else RESET
        icon: str = self._get_icon(icon_severity or severity, restore_colour=restore)

        # Build the initial prefix (with a trailing space before the message)
        prefix: str = f"{indent}{icon}{label:<{label_width}} "

        # Continuation marker to show on wrapped lines instead of the icon
        continuation: str = Symbols.sym_continuation()

        # Strip ANSI escapes for accurate display-width measurement
        prefix_display_width: int = wcswidth(_strip_ansi(prefix))
        indent_display_width: int = wcswidth(indent)
        continuation_display_width: int = wcswidth(continuation)

        # Number of spaces to add after indent+continuation so the total display width
        # equals the prefix display width (so wrapped text lines up under the message)
        pad_spaces: int = prefix_display_width - (
            indent_display_width + continuation_display_width
        )
        if pad_spaces < 0:
            # fallback: ensure at least one space after continuation
            pad_spaces = 1

        subsequent_indent: str = indent + continuation + (" " * pad_spaces)

        # Strip ANSI escapes from the message so textwrap counts only
        # visible characters; this prevents premature wrapping when the
        # message contains inline ANSI-coloured tokens (e.g. sym_ok).
        stripped_message: str = _strip_ansi(message)
        available: int = max(1, max_line_length - prefix_display_width)

        # Honour explicit \n in the message by wrapping each segment separately.
        wrapped: list[str] = []
        if wrap:
            for segment in stripped_message.split("\n"):
                seg_lines = textwrap.wrap(
                    segment,
                    width=available,
                    break_long_words=False,
                    break_on_hyphens=False,
                )
                wrapped.extend(seg_lines if seg_lines else [""])
        else:
            wrapped.append(stripped_message)

        if len(wrapped) <= 1:
            # No wrapping needed — keep original message with ANSI codes
            formatted = prefix + message
        else:
            # Wrapping needed — use ANSI-stripped lines for correct layout
            parts: list[str] = [prefix + wrapped[0]]
            for wl in wrapped[1:]:
                parts.append(subsequent_indent + wl)
            formatted = "\n".join(parts)

        if display_formatter is not None:
            formatted = display_formatter(formatted)
        if sleep_time:
            time.sleep(sleep_time)
        if color is None:
            print(formatted)
        else:
            print(f"{color}{formatted}{RESET}")

        self._log(severity, label, message)
        return formatted

    def write_plain(
        self,
        severity: str,
        label: str,
        message: str,
        *,
        display_formatter: Callable[[str], str] | None = None,
    ) -> str:
        """
        Print a message without icon, label or wrapping, for output that needs
        the full line width. It is always shown, like ``write(force=True)``;
        ``severity`` and ``label`` are used only for the log entry.
        """
        if _SUPPRESS_INFO.get() and severity.strip().upper() not in {
            "E",
            "ERROR",
            "W",
            "WARNING",
        }:
            return ""
        message = mask_sensitive_data(message)
        print(display_formatter(message) if display_formatter is not None else message)
        self._log(severity, label, message)
        return message

    def _log(self, severity: str, label: str, message: str) -> None:
        """Emit to the runlog if a logger is available."""
        if self.logger is None:
            self.logger = self.globalsInstance.get_logger()
        if self.logger:
            lvl: str = severity.strip().upper()
            # map severity to Python log levels
            level_map: dict[str, int] = {
                "OK": logging.INFO,
                "O": logging.INFO,
                "INFO": logging.INFO,
                "I": logging.INFO,
                "WARNING": logging.WARNING,
                "W": logging.WARNING,
                "ERROR": logging.ERROR,
                "E": logging.ERROR,
                "ATTENTION": logging.WARNING,
                "A": logging.WARNING,
                "DEBUG": logging.DEBUG,
                "D": logging.DEBUG,
                "NEUTRAL": logging.INFO,
                "N": logging.INFO,
            }
            log_level: int = level_map.get(lvl, logging.INFO)
            # log just the label + message (icons aren’t needed in file)
            self.logger.log(log_level, f"{label}: {message}")
