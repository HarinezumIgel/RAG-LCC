"""Full-screen editors that change session settings in place (``chat``, ``flow``)."""

import re
import textwrap
from collections.abc import Callable, Iterable
from dataclasses import dataclass
from typing import Any

from prompt_toolkit.application import Application, get_app
from prompt_toolkit.data_structures import Point
from prompt_toolkit.formatted_text import ANSI
from prompt_toolkit.key_binding import KeyBindings, KeyPressEvent
from prompt_toolkit.layout import HSplit, Layout, ScrollOffsets, Window
from prompt_toolkit.layout.controls import FormattedTextControl
from prompt_toolkit.layout.dimension import Dimension
from prompt_toolkit.output import ColorDepth

from Gui.Colors import (BOLD, CHOICE_CURRENT, CHOICE_DEFAULT, CYAN,
                        FLOW_SELECTION, GREEN, ORANGE, PASTEL_YELLOW, RESET)

CURSOR = f"{BOLD}{ORANGE}━▶{RESET} "
GUTTER = "   "  # as wide as the cursor
_PAGE = 10
_WEIGHT_STEP = 0.1
_RESTORE = "↺ default"  # last choice of a setting that has a default
_KEYS = (
    "up",
    "down",
    "left",
    "right",
    "tab",
    "s-tab",
    "pageup",
    "pagedown",
    "home",
    "end",
    "enter",
    "delete",
    "backspace",
    "escape",
    "c-c",
)
# Applying the current value again would discard the settings changed since.
_PROFILES = {"orchestrator_flow", "strategy"}


@dataclass(frozen=True)
class Cell:
    """A selectable entry of a row: a setting, or a reference to another place."""

    text: str
    name: str = ""
    value: str = ""
    reference: str = ""


def highlight(text: str) -> str:
    """Mark the selection, by inverting it where colors are off (NO_COLOR)."""
    if get_app().color_depth == ColorDepth.DEPTH_1_BIT:
        return f"\033[7m{text}\033[27m"
    return f"{FLOW_SELECTION}{text}\033[39;49m"


def fill_lines(entries: Iterable[str], width: int) -> list[str]:
    """Fill each line with whole entries; an entry is never split."""
    lines = [""]
    for entry in entries:
        if lines[-1] and len(lines[-1]) + 2 + len(entry) > width:
            lines.append("")
        lines[-1] += f"  {entry}" if lines[-1] else entry
    return lines


class SettingsEditor:
    """Navigate rows of settings and change them; subclasses define the rows.

    ``apply(name, operator, value)`` runs a settings command and returns what it
    printed, so the editor shares its validation and side effects.
    ``explain(name, value)`` describes a setting or one of its choices, and
    ``default(name)`` returns the value that Del restores. Settings in
    ``pickers`` need a separate prompt: the editor closes and ``run`` returns the name.
    ``keep`` tells whether the user closed the editor to keep a copy in the terminal.
    """

    first_row = 0
    browse_help = ""

    def __init__(
        self,
        *,
        rows: Callable[[], list[Any]],
        apply: Callable[[str, str, str], str],
        choices: Callable[[str], tuple[str, ...]],
        explain: Callable[[str, str], str],
        default: Callable[[str], str],
        pickers: frozenset[str] = frozenset(),
    ) -> None:
        self._load_rows = rows
        self._apply = apply
        self._choices = choices
        self._explain = explain
        self._default = default
        self._pickers = pickers
        self.rows = rows()
        self.row = self.first_row
        self.cell = 0
        self.mode = "browse"
        self.options: tuple[str, ...] = ()
        self.option = 0
        self.default = ""
        self.keep = False
        self.buffer = ""
        self.message = ""
        self.picker = ""
        self._cursor_line = 0

    # ——— Defined by subclasses ———

    def _selectable(self) -> list[Cell]:
        raise NotImplementedError

    def _follow(self, reference: str) -> None:
        raise NotImplementedError

    def _info(self, cell: Cell | None) -> tuple[str, str]:
        """Return the footer line for the selection, and a detail below it."""
        raise NotImplementedError

    def _header(self) -> ANSI:
        raise NotImplementedError

    def _body(self) -> ANSI:
        raise NotImplementedError

    def _reload(self) -> tuple[bool, str]:
        """Load the current values; return whether any changed, and a note."""
        before, self.rows = self.rows, self._load_rows()
        return self.rows != before, ""

    # ——— State ———

    def current(self) -> Cell | None:
        cells = self._selectable()
        return cells[min(self.cell, len(cells) - 1)] if cells else None

    def open_at(self, name: str) -> None:
        """Select a setting and offer its values; a switch is only selected."""
        for row in range(self.first_row, len(self.rows)):
            self.row = row
            names = [cell.name for cell in self._selectable()]
            if name in names:
                self.cell = names.index(name)
                break
        else:
            raise ValueError(f"The editor does not list {name}")
        cell = self.current()
        if cell is not None and cell.value not in ("true", "false"):
            self._start_change(cell)

    def handle(self, key: str) -> bool:
        """Process one key; return False when the editor should close."""
        if key == "c-c":
            return False
        if self.mode != "browse":
            self._handle_input(key)
            return True
        if key in ("escape", "q", "k"):
            self.keep = key == "k"
            return False
        self.message = ""
        moves = {
            "up": -1,
            "down": 1,
            "pageup": -_PAGE,
            "pagedown": _PAGE,
            "home": -len(self.rows) - 1,
            "end": len(self.rows),
        }
        if key in moves:
            self.row = max(
                self.first_row, min(len(self.rows) - 1, self.row + moves[key])
            )
            self.cell = 0
            return True
        cell = self.current()
        if cell is None:
            return True
        if key in ("left", "right", "tab", "s-tab"):
            step = 1 if key in ("right", "tab") else -1
            self.cell = (self.cell + step) % len(self._selectable())
        elif cell.reference:
            if key in ("enter", " "):
                self._follow(cell.reference)
        elif key in ("enter", " "):
            self._start_change(cell)
        elif key == "delete":
            self._run(cell, "-")
        elif (
            key in ("+", "-") and cell.name.endswith("_weight") and cell.value != "none"
        ):
            weight = float(cell.value) + (_WEIGHT_STEP if key == "+" else -_WEIGHT_STEP)
            self._run(cell, "=", str(max(0.0, round(weight, 3))))
        elif re.fullmatch(r"[0-9.]", key) and self._is_number(cell):
            self._start_change(cell)
            self.buffer = key
        return not self.picker

    def _is_number(self, cell: Cell) -> bool:
        return (
            cell.value not in ("true", "false")
            and cell.name not in self._pickers
            and not self._choices(cell.name)
        )

    def _start_change(self, cell: Cell) -> None:
        if cell.name in self._pickers:
            self.picker = cell.name
        elif cell.value in ("true", "false"):
            self._run(cell, "=", "false" if cell.value == "true" else "true")
        else:
            self.default = self._default(cell.name)
            self.options = self._choices(cell.name)
            if self.options:
                self.mode = "choose"
                self.option = (
                    self.options.index(cell.value) if cell.value in self.options else 0
                )
                if self.default:
                    self.options += (_RESTORE,)
            else:
                self.mode, self.buffer = "type", ""

    def _handle_input(self, key: str) -> None:
        cell = self.current()
        assert cell is not None
        self.message = ""
        if key == "escape":
            self.mode = "browse"
        elif key == "delete":
            self.mode = "browse"
            self._run(cell, "-")
        elif self.mode == "choose":
            options = self.options
            if key in ("left", "up", "s-tab"):
                self.option = (self.option - 1) % len(options)
            elif key in ("right", "down", "tab", " "):
                self.option = (self.option + 1) % len(options)
            elif key == "enter":
                self.mode = "browse"
                if options[self.option] == _RESTORE:
                    self._run(cell, "-")
                elif cell.name in _PROFILES and options[self.option] == cell.value:
                    self.message = "No change"
                else:
                    self._run(cell, "=", options[self.option])
        elif key == "backspace":
            self.buffer = self.buffer[:-1]
        elif re.fullmatch(r"[0-9.]", key):
            self.buffer += key
        elif key == "enter":
            # A rejected number stays open for correction.
            if not self.buffer or self._run(cell, "=", self.buffer):
                self.mode = "browse"

    def _run(self, cell: Cell, operator: str, value: str = "") -> bool:
        """Apply one change and report it; return False if it was rejected."""
        output = self._apply(cell.name, operator, value)
        changed, note = self._reload()
        parts = [output or (f"{cell.name}={value}" if changed else "No change")]
        if note:
            parts.append(note)
        self.message = " · ".join(parts)
        return changed or not output.startswith("⚠")

    def _default_note(self, cell: Cell) -> str:
        """Name the default of a setting that currently has another value."""
        default = self._default(cell.name) if cell.name else ""
        return f" · default {default}" if default and default != cell.value else ""

    def refresh(self) -> None:
        """Load and report the value set by a separate prompt."""
        changed, _ = self._reload()
        cell = self.current()
        self.message = cell.text if changed and cell is not None else "No change"

    # ——— Display ———

    def _width(self) -> int:
        return get_app().output.get_size().columns - len(GUTTER) - 1

    def _mark(self, lines: Iterable[tuple[object, str]]) -> ANSI:
        """Add the cursor and highlight the selected entry in ``(row, text)`` lines."""
        selected = self.rows[self.row] if self.row >= 0 else None
        cell = self.current()
        self._cursor_line = 0
        shown: list[str] = []
        found = False
        previous: object = None
        for index, (row, text) in enumerate(lines):
            gutter = GUTTER
            if selected is not None and row is selected:
                if previous is not row:
                    gutter, self._cursor_line = CURSOR, index
                if cell is not None and not found:
                    text, count = re.subn(
                        rf"(?<!\S){re.escape(cell.text)}(?!\S)",
                        lambda match: highlight(match.group()),
                        text,
                        count=1,
                    )
                    if count:
                        found, self._cursor_line = True, index
            previous = row
            shown.append(gutter + text)
        return ANSI("\n".join(shown))

    def _option_lines(self, cell: Cell) -> str:
        """Lay out the choices, breaking only between them, above the marked values."""
        lines, used = [f"{cell.name}: "], len(cell.name) + 2
        for index, option in enumerate(self.options):
            entry = f" {option} "
            if used + len(entry) > self._width():
                lines.append("  ")
                used = 2
            used += len(entry) + 1
            if index == self.option:
                entry = highlight(entry)
            elif option == cell.value:
                entry = f"{CHOICE_CURRENT}{entry}{RESET}"
            elif option == self.default:
                entry = f"{CHOICE_DEFAULT}{entry}{RESET}"
            lines[-1] += f"{entry} "
        marked = f"{CHOICE_CURRENT}current: {cell.value}{RESET}"
        if self.default:
            marked += f" · {CHOICE_DEFAULT}default: {self.default}{RESET}"
        return "\n".join([*lines, marked])

    def _footer(self) -> ANSI:
        cell = self.current()
        keys = {
            "browse": self.browse_help,
            "choose": "←→ select  Enter apply  Del default  Esc cancel",
            "type": "type a number  Enter apply  Del default  Esc cancel",
        }[self.mode]
        if cell is not None and self.mode == "choose":
            option = self.options[self.option]
            info = self._option_lines(cell)
            detail = (
                f"Restore {self.default}."
                if option == _RESTORE
                else self._explain(cell.name, option)
            )
        elif cell is not None and self.mode == "type":
            default = f", default {self.default}" if self.default else ""
            info = f"{cell.name} (now {cell.value}{default}): {self.buffer}{highlight(' ')}"
            detail = self._explain(cell.name, "")
        else:
            info, detail = self._info(cell)
        notes = [self.message] if self.message else []
        if detail:
            notes.append(
                f"{PASTEL_YELLOW}{textwrap.fill(detail, self._width())}{RESET}"
            )
        return ANSI(
            "\n".join([info, *notes, *fill_lines(keys.split("  "), self._width())])
        )

    # ——— Application ———

    def run(self) -> str:
        """Edit until closed; return the setting that needs a separate prompt, if any."""
        self.picker, self.keep = "", False
        bindings = KeyBindings()

        def on_key(event: KeyPressEvent, key: str) -> None:
            if not self.handle(key):
                event.app.exit()

        def bind(key: str) -> None:
            @bindings.add(key, eager=True)
            def _(event: KeyPressEvent) -> None:
                on_key(event, key)

        for name in _KEYS:
            bind(name)

        @bindings.add("<any>")
        def _(event: KeyPressEvent) -> None:
            on_key(event, event.data)

        body = FormattedTextControl(
            self._body,
            focusable=True,
            show_cursor=False,
            get_cursor_position=lambda: Point(0, self._cursor_line),
        )
        application: Application[None] = Application(
            layout=Layout(
                HSplit(
                    [
                        Window(
                            FormattedTextControl(self._header), dont_extend_height=True
                        ),
                        Window(body, scroll_offsets=ScrollOffsets(top=2, bottom=2)),
                        Window(height=1, char="─"),
                        Window(
                            FormattedTextControl(self._footer),
                            height=Dimension(min=6, max=12),
                            dont_extend_height=True,
                            wrap_lines=True,
                        ),
                    ]
                )
            ),
            key_bindings=bindings,
            full_screen=True,
        )
        # A lone Esc should close promptly instead of waiting for a key sequence.
        application.ttimeoutlen = 0.05
        application.run()
        return self.picker


@dataclass(frozen=True)
class SettingsRow:
    """One group of the settings list, with its selectable entries."""

    section: str
    group: str
    cells: tuple[Cell, ...]


class SettingsListEditor(SettingsEditor):
    """Edit the settings that the flow does not show (``chat``)."""

    rows: list[SettingsRow]
    browse_help = (
        "↑↓ group  ←→ setting  Enter/Space change  0-9 type a number  "
        "Del default/remove  k keep in terminal  Esc close"
    )

    def _selectable(self) -> list[Cell]:
        return list(self.rows[self.row].cells)

    def _follow(self, reference: str) -> None:
        self.picker = reference

    def _info(self, cell: Cell | None) -> tuple[str, str]:
        if cell is None:
            return "", ""
        return cell.text + self._default_note(cell), self._explain(
            cell.name or cell.reference, ""
        )

    def _header(self) -> ANSI:
        return ANSI(f"{GUTTER}Chat settings · changes apply to this session")

    def _body(self) -> ANSI:
        width = max(len(row.group) for row in self.rows)
        lines: list[tuple[object, str]] = []
        section = ""
        for row in self.rows:
            if row.section != section:
                section = row.section
                lines += [(None, ""), (None, f"{GREEN}{section}{RESET}")]
            prefix = f"  {CYAN}{row.group:<{width}}{RESET}: "
            for text in fill_lines(
                (cell.text for cell in row.cells), self._width() - width - 4
            ):
                lines.append((row, prefix + text))
                prefix = " " * (width + 4)
        return self._mark(lines)
