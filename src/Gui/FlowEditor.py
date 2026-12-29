"""Full-screen editor for the settings shown in the flow overview (``flow``)."""

from collections.abc import Callable
from typing import Any

from prompt_toolkit.formatted_text import ANSI

from Gui.SettingsEditor import CURSOR, GUTTER, Cell, SettingsEditor, highlight
from Orchestrator.FlowVisionalizer import (FlowRow, FlowVisionalizer,
                                           compact_markers)

_FLOW = -1  # row index of the title, which selects the flow itself
_FLOW_SETTING = "orchestrator_flow"


def _cells(row: FlowRow) -> list[Cell]:
    cells: list[Cell] = []
    for entry in row.settings:
        if entry.startswith("= "):
            text = entry.removesuffix(" +")
            cells.append(Cell(text, reference=text.removeprefix("= ")))
        elif ": " not in entry:  # config: and env: entries are fixed
            name, _, value = entry.partition("=")
            cells.append(Cell(entry, name, value))
    return cells


def _updated_steps(before: list[FlowRow], after: list[FlowRow]) -> list[str]:
    """Return the steps whose rows changed, including rows that reuse changed settings."""
    pairs = list(zip(before, after, strict=True))
    changed = {
        row.reference for previous, row in pairs if row.settings != previous.settings
    }
    return [
        row.step.marker
        for previous, row in pairs
        if row != previous or any(cell.reference in changed for cell in _cells(row))
    ]


class FlowEditor(SettingsEditor):
    """Navigate flow rows, change their settings in place, or switch the flow."""

    rows: list[FlowRow]
    first_row = _FLOW
    browse_help = (
        "↑↓ step  ←→ setting  Enter/Space change  0-9 type a number  "
        "+/- weight by 0.1  Del default  f flow  k keep in terminal  Esc close"
    )

    def __init__(
        self,
        *,
        flow: Callable[[], str],
        renderer: Callable[[int], FlowVisionalizer],
        **kwargs: Any,
    ) -> None:
        super().__init__(**kwargs)
        self._load_flow = flow
        self._renderer = renderer
        self.flow = flow()

    def _selectable(self) -> list[Cell]:
        if self.row == _FLOW:
            return [Cell(self.flow, _FLOW_SETTING, self.flow)]
        return _cells(self.rows[self.row])

    def handle(self, key: str) -> bool:
        if key == "f" and self.mode == "browse":
            self.row, self.cell = _FLOW, 0
            key = "enter"
        return super().handle(key)

    def _follow(self, reference: str) -> None:
        self.row = next(
            index for index, row in enumerate(self.rows) if row.reference == reference
        )
        self.cell = 0

    def _reload(self) -> tuple[bool, str]:
        before, self.rows = self.rows, self._load_rows()
        previous_flow, self.flow = self.flow, self._load_flow()
        updated = _updated_steps(before, self.rows)
        note = f"updated {compact_markers(updated)}" if updated else ""
        return bool(updated) or self.flow != previous_flow, note

    def _info(self, cell: Cell | None) -> tuple[str, str]:
        if cell is None:
            marker = self.rows[self.row].step.marker
            fixed = FlowVisionalizer.step_fixed_controls(marker)
            return (
                f"{marker} is fixed by {fixed}" if fixed else f"{marker} has no setting"
            ), ""
        if cell.reference:
            return f"Settings are shown at {cell.reference}; Enter goes there", ""
        if cell.name == _FLOW_SETTING:
            return (
                f"{_FLOW_SETTING}={cell.value}{self._default_note(cell)} ",
                self._explain(_FLOW_SETTING, cell.value),
            )
        steps = compact_markers(FlowVisionalizer.setting_steps(cell.name))
        info = f"{cell.text}{self._default_note(cell)} · controls {steps}"
        affected = FlowVisionalizer.affected_steps(cell.name)
        if affected:
            info += f" · can also affect {compact_markers(affected)}"
        if cell.name == "strategy":
            info += " · another strategy loads its own values"
        return info, self._explain(cell.name, cell.value)

    def _header(self) -> ANSI:
        columns = self._renderer(self._width()).header(self.rows)
        selected = self.row == _FLOW
        name = highlight(self.flow) if selected else self.flow
        title = f"{CURSOR if selected else GUTTER}Flow {name} · changes apply to this session"
        return ANSI(f"{title}\n{GUTTER}{columns}" if columns else title)

    def _body(self) -> ANSI:
        renderer = self._renderer(self._width())
        return self._mark(
            (line.row, renderer.style(line)) for line in renderer.lines(self.rows)
        )
