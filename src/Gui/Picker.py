from collections.abc import Callable, Generator
from contextlib import contextmanager
from contextvars import ContextVar
from typing import Any

from InquirerPy.base.control import Choice  # type: ignore[attr-defined]
from prompt_toolkit.formatted_text import ANSI, to_formatted_text

from Gui.Colors import CHOICE_CURRENT, CHOICE_DEFAULT

RETURN_LABEL = "Return - keep current setting"
REMOVE_LABEL = "Remove filter"
_REMOVE = "\0__remove__\0"

# Loads the current and default value of the setting that is being picked, as text.
_marked: ContextVar[Callable[[], tuple[str, str]] | None] = ContextVar(
    "marked", default=None
)


@contextmanager
def marked_values(load: Callable[[], tuple[str, str]]) -> Generator[None, None, None]:
    """Mark the ``(current, default)`` values in the pickers opened inside the block."""
    token = _marked.set(load)
    try:
        yield
    finally:
        _marked.reset(token)


def _choice_tags() -> Callable[[Any], str]:
    """Return a function naming a choice's role: ``current``, ``default``, both or empty."""
    load = _marked.get()
    values = load() if load is not None else ("", "")

    def tag(value: Any) -> str:
        text = "" if value is None else str(value).lower()
        return ", ".join(
            role
            for role, marked in zip(("current", "default"), values)
            if text and text == marked.lower()
        )

    return tag


def _mark_choices(control: Any) -> None:
    """Color the current and the default choice, and name them after their text."""
    tag = _choice_tags()
    normal, hover = control._get_normal_text, control._get_hover_text

    def text(
        render: Callable[[Any], list[tuple[str, str]]], choice: Any
    ) -> list[tuple[str, str]]:
        parts = render(choice)
        role = tag(choice["value"])
        if not role:
            return parts
        color = CHOICE_CURRENT if role.startswith("current") else CHOICE_DEFAULT
        style = to_formatted_text(ANSI(f"{color}x"))[0][0]
        if render is normal:
            parts[-1] = (style, parts[-1][1])
        return [*parts, (style, f"  ({role})")]

    def normal_text(choice: Any) -> list[tuple[str, str]]:
        return text(normal, choice)

    def hover_text(choice: Any) -> list[tuple[str, str]]:
        return text(hover, choice)

    control._get_normal_text = normal_text
    control._get_hover_text = hover_text


class PickerCancelled(Exception):
    """The user returned from a picker without applying a change."""


class FilterRemoved(Exception):
    """The user chose to remove the filter instead of picking a value."""


def pick_value(
    inquirer: Any, *, choices: list[Any], removable: bool = False, **kwargs: Any
) -> Any:
    extra = [Choice(_REMOVE, name=REMOVE_LABEL)] if removable else []
    prompt = inquirer.select(
        choices=[*choices, *extra, Choice(None, name=RETURN_LABEL)], **kwargs
    )
    if _marked.get() is not None:
        _mark_choices(prompt.content_control)
    value = prompt.execute()
    if value is None:
        raise PickerCancelled
    if removable and value == _REMOVE:
        raise FilterRemoved
    return value
