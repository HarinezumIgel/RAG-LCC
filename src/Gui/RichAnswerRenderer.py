"""Rich-based rendering for CLI Markdown answers."""

from __future__ import annotations

import re
import sys
from collections.abc import Iterator
from typing import Self

from markdown_it import MarkdownIt
from markdown_it.token import Token
from rich import box
from rich.align import Align
from rich.ansi import AnsiDecoder
from rich.color import Color
from rich.console import (Console, ConsoleOptions, JustifyMethod,
                          RenderableType, RenderResult)
from rich.markdown import (CodeBlock, Heading, Markdown, MarkdownContext,
                           MarkdownElement, Paragraph, TableDataElement,
                           TableElement)
from rich.padding import Padding
from rich.segment import Segment
from rich.style import Style
from rich.table import Table
from rich.text import Text
from rich.theme import Theme

from Gui.Colors import BOLD, BRIGHT_CYAN, LIGHT_GRAY, RESET, TURQUOISE, YELLOW
from Gui.Symbols import Symbols

_SGR_RE = re.compile(r"\033\[([0-9;]*)m")


def format_compliance_checks(query: str, answer: str) -> str:
    """Place two passing, compact ensemble summaries in one Markdown table."""

    def summary(value: str, label: str) -> tuple[list[str], list[str], str, str] | None:
        lines = value.strip().splitlines()
        if not lines or lines[0].strip() != f"**{label}**":
            return None
        rows = [line.strip() for line in lines[1:] if line.strip()]
        indices = [index for index, row in enumerate(rows) if row == "| | | |"]
        if len(indices) != 1:
            return None
        index = indices[0]
        if len(rows) < index + 4 or rows[index + 1] != "|---|---|---|":
            return None
        if "**Depth**" not in rows[index + 2] or "**Breadth**" not in rows[index + 3]:
            return None
        depth = [cell.strip() for cell in rows[index + 2].strip("|").split("|")]
        breadth = [cell.strip() for cell in rows[index + 3].strip("|").split("|")]
        if len(depth) != 3 or len(breadth) != 3:
            return None
        return depth, breadth, "\n".join(rows[:index]), "\n".join(rows[index + 4 :])

    q = summary(query, "Query compliance check")
    a = summary(answer, "Answer compliance check")
    if (
        q is None
        or a is None
        or not all(
            cell.startswith("✅") for cell in (q[0][0], q[1][0], a[0][0], a[1][0])
        )
    ):

        def stacked(
            value: str,
            parsed: tuple[list[str], list[str], str, str] | None,
            label: str,
        ) -> str:
            if parsed is None:
                return value
            lines = [
                f"| **{label}** | | |",
                "| --- | --- | --- |",
                "| " + " | ".join(parsed[0]) + " |",
                "| " + " | ".join(parsed[1]) + " |",
            ]
            before = f"**{label}**\n\n{parsed[2]}\n\n" if parsed[2] else ""
            return before + "\n".join(lines) + ("\n\n" + parsed[3] if parsed[3] else "")

        return "\n\n".join(
            part
            for part in (
                stacked(query, q, "Query compliance check"),
                stacked(answer, a, "Answer compliance check"),
            )
            if part
        )
    lines = [
        "| **Query compliance check** | | | **Answer compliance check** | | |",
        "| --- | --- | --- | --- | --- | --- |",
        "| " + " | ".join(q[0] + a[0]) + " |",
        "| " + " | ".join(q[1] + a[1]) + " |",
    ]
    prefixes = [
        f"**{label}**\n\n{prefix}"
        for label, prefix in (
            ("Query compliance check", q[2]),
            ("Answer compliance check", a[2]),
        )
        if prefix
    ]
    return "\n\n".join(
        prefixes + ["\n".join(lines)] + [extra for extra in (q[3], a[3]) if extra]
    )


# Invisible Markdown marker separating the answer body from the trailing
# metadata (confidence notice, diagnostics). The body is rendered with its own
# background so the actual answer stands out.
ANSWER_META_SEPARATOR = "\n\n[//]: # (answer-meta)\n\n"


class _AnsiCodeBlock(CodeBlock):
    def __rich_console__(
        self, console: Console, options: ConsoleOptions
    ) -> RenderResult:
        code = str(self.text).rstrip()
        if _SGR_RE.search(code):
            # Decode before wrapping/padding so escape codes occupy no cells.
            yield Padding(Text.from_ansi(code, tab_size=4), 1)
        else:
            yield from super().__rich_console__(console, options)


class _AnsiElement(MarkdownElement):
    ansi_decoder: AnsiDecoder

    @classmethod
    def _with_decoder(cls, element: MarkdownElement, markdown: Markdown) -> Self:
        assert isinstance(element, cls)
        assert isinstance(markdown, _AnswerMarkdown)
        element.ansi_decoder = markdown.ansi_decoder
        return element

    def on_text(self, context: MarkdownContext, text: str | Text) -> None:
        if isinstance(text, str):
            decoded = self.ansi_decoder.decode_line(text)
            decoded.stylize_before(context.current_style)
            text = decoded
        super().on_text(context, text)


class _AnsiParagraph(_AnsiElement, Paragraph):
    @classmethod
    def create(cls, markdown: Markdown, token: Token) -> _AnsiParagraph:
        return cls._with_decoder(super().create(markdown, token), markdown)


class _AnsiHeading(_AnsiElement, Heading):
    @classmethod
    def create(cls, markdown: Markdown, token: Token) -> _AnsiHeading:
        return cls._with_decoder(super().create(markdown, token), markdown)


class _AnsiTableData(_AnsiElement, TableDataElement):
    @classmethod
    def create(cls, markdown: Markdown, token: Token) -> _AnsiTableData:
        return cls._with_decoder(super().create(markdown, token), markdown)


class _AnswerTable(TableElement):
    def __rich_console__(
        self, console: Console, options: ConsoleOptions
    ) -> RenderResult:
        header = self.header.row if self.header is not None else None
        headings = (
            [cell.content.plain.replace("\n", "") for cell in header.cells]
            if header is not None
            else []
        )
        is_digest = headings == [
            "Retriever →",
            "Lang",
            "Hits",
            "Best",
            "Fusion →",
            "Result",
            "Reranker →",
            "Result",
            "Heuristic",
            "Value",
            "Meaning",
        ]
        is_quality_table = (
            len(headings) == 6
            and headings[:3]
            == [
                "Heuristic metric(no answer quality verification)",
                "Value",
                "Meaning",
            ]
            and headings[3].startswith("Judge: ")
            and headings[4:] == ["Value", "Meaning"]
        )
        is_confidence_metric_table = (
            len(headings) == 3
            and headings[1:] == ["Value", "Meaning"]
            and (
                headings[0] == "Heuristic metric(no answer quality verification)"
                or headings[0].startswith("Judge: ")
                or (
                    headings[0] == "Metric"
                    and self.body is not None
                    and bool(self.body.rows)
                    and self.body.rows[0].cells[0].content.plain == "C_heuristic"
                )
            )
        )
        is_compliance_table = headings == [
            "Query compliance check",
            "",
            "",
            "Answer compliance check",
            "",
            "",
        ]
        if is_compliance_table and header is not None and self.body is not None:
            table = Table(
                box=box.SIMPLE,
                pad_edge=False,
                show_edge=False,
                collapse_padding=True,
                expand=True,
            )
            for index in (0, 3):
                title = header.cells[index].content.copy()
                title.stylize("markdown.table.header")
                table.add_column(title, ratio=1, overflow="fold")
            groups: list[Table] = []
            for start in (0, 3):
                group = Table.grid(padding=(0, 1))
                for _ in range(3):
                    group.add_column(overflow="fold")
                for row in self.body.rows:
                    group.add_row(
                        *(cell.content for cell in row.cells[start : start + 3])
                    )
                groups.append(group)
            table.add_row(*groups)
            yield table
            return
        if header is not None and (is_quality_table or is_confidence_metric_table):
            for cell in header.cells:
                plain = cell.content.plain
                suffix = (
                    "(no answer quality verification)"
                    if plain.replace("\n", "").startswith("Heuristic metric")
                    else "(answer text only)"
                )
                if "\n" not in plain and plain.endswith(suffix):
                    split = len(plain) - len(suffix)
                    cell.content = Text.assemble(
                        cell.content[:split], "\n", cell.content[split:]
                    )
        if (
            (is_digest or is_quality_table)
            and header is not None
            and options.max_width < 150
        ):
            ranges = ((0, 6), (6, 11)) if is_digest else ((0, 3), (3, 6))
            for start, end in ranges:
                table = Table(
                    box=box.SIMPLE,
                    pad_edge=False,
                    style="markdown.table.border",
                    show_edge=not is_digest,
                    collapse_padding=True,
                )
                for index, cell in enumerate(header.cells[start:end], start):
                    heading = cell.content.copy()
                    heading.stylize("markdown.table.header")
                    table.add_column(
                        heading,
                        overflow="fold",
                        max_width=4 if is_digest and index == 1 else None,
                    )
                if is_quality_table and start == 0 and options.max_width >= 80:
                    table.columns[0].min_width = len("(no answer quality verification)")
                if self.body is not None:
                    for row in self.body.rows:
                        cells = row.cells[start:end]
                        if any(cell.content.plain.strip() for cell in cells):
                            table.add_row(*(cell.content for cell in cells))
                yield table
            return
        fold_columns = (
            headings
            in (
                ["File/Path", "Metadata"],
                ["Retriever", "Best", "Metric", "Value", "Meaning"],
                ["Query compliance check", "", "", "Answer compliance check", "", ""],
            )
            or is_digest
            or is_quality_table
            or is_confidence_metric_table
        )
        for renderable in super().__rich_console__(console, options):
            if fold_columns and isinstance(renderable, Table):
                for column in renderable.columns:
                    column.overflow = "fold"
                if (
                    headings == ["File/Path", "Metadata"]
                    or is_digest
                    or is_confidence_metric_table
                ):
                    renderable.show_edge = False
                if is_digest:
                    renderable.columns[1].max_width = 4
                if is_confidence_metric_table:
                    if (
                        headings[0].startswith("Heuristic metric")
                        and options.max_width >= 80
                    ):
                        renderable.columns[0].min_width = len(
                            "(no answer quality verification)"
                        )
                    elif options.max_width >= 65:
                        renderable.columns[0].min_width = 30
                    renderable.columns[1].min_width = 14
            elif isinstance(renderable, Table) and headings in (
                ["Query compliance check", "", ""],
                ["Answer compliance check", "", ""],
            ):
                renderable.show_edge = False
            yield renderable


class _AnswerMarkdown(Markdown):
    ansi_decoder: AnsiDecoder

    elements = {
        **Markdown.elements,
        "fence": _AnsiCodeBlock,
        "code_block": _AnsiCodeBlock,
        "paragraph_open": _AnsiParagraph,
        "heading_open": _AnsiHeading,
        "table_open": _AnswerTable,
        "td_open": _AnsiTableData,
        "th_open": _AnsiTableData,
    }

    def __init__(
        self,
        markup: str,
        code_theme: str = "monokai",
        justify: JustifyMethod | None = None,
        style: str | Style = "none",
        hyperlinks: bool = True,
        inline_code_lexer: str | None = None,
        inline_code_theme: str | None = None,
    ) -> None:
        super().__init__(
            markup,
            code_theme,
            justify,
            style,
            hyperlinks,
            inline_code_lexer,
            inline_code_theme,
        )
        parser = MarkdownIt().enable("strikethrough").enable("table")
        validate_link = parser.validateLink
        parser.validateLink = lambda url: (
            url[:5].casefold() == "file:" or validate_link(url)
        )
        self.parsed = parser.parse(markup)
        for token in self.parsed:
            for child in token.children or []:
                if child.type == "html_inline" and child.content.lower() in {
                    "<br>",
                    "<br/>",
                    "<br />",
                }:
                    child.type = "hardbreak"
                    child.tag = "br"
                    child.content = ""

    def __rich_console__(
        self, console: Console, options: ConsoleOptions
    ) -> RenderResult:
        # ANSI color spans can cross Markdown tokens and paragraph boundaries.
        self.ansi_decoder = AnsiDecoder()
        # Rich's default inline-code background hides the answer background.
        with console.use_theme(
            Theme({"markdown.code": Style(bold=True, color="cyan")})
        ):
            yield from super().__rich_console__(console, options)


class _AnswerOutput:
    def __init__(self, renderable: RenderableType) -> None:
        self.renderable = renderable

    def __rich_console__(
        self, console: Console, options: ConsoleOptions
    ) -> RenderResult:
        # Rich shares Style objects whose cached ANSI codes are not keyed by
        # console colour capability. Isolate styles after all layout is done.
        styles: dict[Style, Style] = {}

        def without_trailing_blank_lines() -> Iterator[Segment]:
            pending: list[Segment] = []
            for line in Segment.split_lines(console.render(self.renderable, options)):
                if all(
                    not segment.text.strip() and segment.control is None
                    for segment in line
                ):
                    pending.extend(line)
                    pending.append(Segment.line())
                    continue
                yield from pending
                pending.clear()
                yield from line
                yield Segment.line()

        for segment in without_trailing_blank_lines():
            style = segment.style
            if style is None:
                yield segment
                continue
            if style not in styles:
                styles[style] = Style(
                    color=style.color,
                    bgcolor=style.bgcolor,
                    bold=style.bold,
                    dim=style.dim,
                    italic=style.italic,
                    underline=style.underline,
                    blink=style.blink,
                    blink2=style.blink2,
                    reverse=style.reverse,
                    conceal=style.conceal,
                    strike=style.strike,
                    underline2=style.underline2,
                    frame=style.frame,
                    encircle=style.encircle,
                    overline=style.overline,
                    link=style.link,
                    meta=style.meta,
                )
            yield Segment(segment.text, styles[style], segment.control)


class RichAnswerRenderer:
    """Render an answer as terminal Markdown without changing its source text."""

    def __init__(self, console: Console | None = None) -> None:
        self.console = console

    def render(
        self,
        answer: str,
        terminal_width: int,
        *,
        prefix: str = "",
        original_query: str | None = None,
        color: str = "",
        background: str = "",
        foreground: str = "",
        body_background: str = "",
        section_separator: bool = False,
    ) -> None:
        """Print Markdown with Rich; Mermaid fences remain readable source blocks."""
        console = self.console or Console(file=sys.stdout)
        background_width = console.width
        style = self._style(color)
        style += self._style(background, foreground_only=False)
        style += self._style(foreground, foreground_only=True)
        body_style = style
        body_ansi_bg = background
        if body_background:
            body_style = style + self._style(body_background, foreground_only=False)
            body_ansi_bg = body_background

        if original_query is not None:
            # Plain print with explicit ANSI: the yellow query line must not
            # depend on Rich terminal detection (e.g. under piped output).
            print(f"{YELLOW}Original query: {original_query}{RESET}")
        if section_separator:
            console.print()
        elif original_query is not None:
            console.print()
        if prefix:
            console.print(Text(prefix.rstrip()))

        body, separator, meta = answer.partition(ANSWER_META_SEPARATOR)
        self._print_markdown(
            console,
            body,
            terminal_width,
            background_width,
            body_style,
            body_ansi_bg,
            foreground,
        )
        if separator:
            if style:
                console.print(Text(" " * background_width, style=style), no_wrap=True)
            else:
                console.print()
            self._print_markdown(
                console,
                meta,
                terminal_width,
                background_width,
                style,
                background,
                foreground,
            )

    @staticmethod
    def _style_query_notices(text: str) -> str:
        """Color notice rows only in the terminal rendering copy."""
        search_icon = Symbols.sym_icon("SEARCH")
        action_icon = Symbols.sym_icon("ACTION")
        color = ""
        lines: list[str] = []
        for line in text.splitlines(keepends=True):
            if line.startswith(
                (
                    f'{Symbols.sym_icon("DOC")}*Original query:',
                    f"{search_icon}*Query:",
                )
            ):
                color = BOLD + TURQUOISE
            elif line.startswith(
                f'{Symbols.sym_icon("INSTRUCTION")}*Self-contained answer instruction:'
            ):
                color = ""
            elif line.strip() == "---":
                color = ""
            elif color and line.startswith(
                f'{Symbols.sym_icon("RETRIEVAL")}*Expanded / alternate'
            ):
                color = LIGHT_GRAY
            elif color and line.startswith(f"{action_icon}*Action:"):
                color = BRIGHT_CYAN
            content = line.rstrip()
            # Keep Markdown's two-space hard breaks after the ANSI reset.
            lines.append(
                color + content + RESET + line[len(content) :]
                if color and content
                else line
            )
        return "".join(lines)

    @staticmethod
    def _print_markdown(
        console: Console,
        text: str,
        terminal_width: int,
        background_width: int,
        style: Style,
        ansi_background: str,
        ansi_foreground: str,
    ) -> None:
        """Render one Markdown section, keeping the block background intact."""
        text = RichAnswerRenderer._style_query_notices(text)
        if style:
            # Grounder marks end with an ANSI reset which would punch a hole
            # in the block background for the rest of that segment (ragged
            # right edges). Re-apply the block colors after every reset.
            repair = ansi_background + ansi_foreground
            if repair:
                text = text.replace("\033[0m", "\033[0m" + repair)
            # "ansi_dark" draws code blocks without their own background, so
            # fenced blocks (e.g. Mermaid) inherit the block background, and
            # Padding(expand=True) paints the background across full terminal
            # lines, including blank lines between blocks.
            markdown = _AnswerMarkdown(text, code_theme="ansi_dark", hyperlinks=True)
            console.print(
                _AnswerOutput(
                    Padding(
                        Align(markdown, align="left", width=terminal_width),
                        (0, 1),
                        style=style,
                        expand=True,
                    )
                ),
                width=background_width,
            )
        else:
            # Grounder ANSI spans are intentionally retained through parsing.
            markdown = _AnswerMarkdown(text, code_theme="monokai", hyperlinks=True)
            console.print(_AnswerOutput(markdown), width=terminal_width)

    @staticmethod
    def _style(ansi: str, *, foreground_only: bool = True) -> Style:
        if not ansi:
            return Style()

        foreground: Color | None = None
        background: Color | None = None
        for match in _SGR_RE.finditer(ansi):
            codes = [int(code or "0") for code in match.group(1).split(";")]
            index = 0
            while index < len(codes):
                code = codes[index]
                if code == 0:
                    foreground = None
                    background = None
                elif code in (38, 48) and index + 1 < len(codes):
                    target = "foreground" if code == 38 else "background"
                    mode = codes[index + 1]
                    if mode == 5 and index + 2 < len(codes):
                        value = Color.from_ansi(codes[index + 2])
                        index += 2
                    elif mode == 2 and index + 4 < len(codes):
                        value = Color.from_rgb(
                            codes[index + 2], codes[index + 3], codes[index + 4]
                        )
                        index += 4
                    else:
                        index += 1
                        continue
                    if target == "foreground":
                        foreground = value
                    else:
                        background = value
                elif 30 <= code <= 37 or 90 <= code <= 97:
                    foreground = Color.from_ansi(code - 30 if code < 90 else code - 82)
                elif 40 <= code <= 47 or 100 <= code <= 107:
                    background = Color.from_ansi(code - 40 if code < 100 else code - 92)
                index += 1

        if foreground_only:
            return Style(color=foreground)
        return Style(bgcolor=background)
