import shutil
from typing import Any

from InquirerPy.base.control import Choice  # type: ignore[attr-defined]
from prompt_toolkit.layout import Window

RETURN_LABEL = "Return - keep current setting"


class PickerCancelled(Exception):
    """The user returned from a picker without applying a change."""


def pick_value(
    inquirer: Any, *, choices: list[Any], multiline: bool = False, **kwargs: Any
) -> Any:
    prompt = inquirer.select(
        choices=[*choices, Choice(None, name=RETURN_LABEL)], **kwargs
    )
    if multiline:
        control = prompt.content_control
        window = next(
            item
            for item in prompt.application.layout.find_all_windows()
            if item.content is control
        )

        def scroll_to_choice_end(current: Window) -> int:
            index: int = control.selected_choice_index
            last_line = (
                sum(
                    str(choice["name"]).count("\n") + 1
                    for choice in control.choices[: index + 1]
                )
                - 1
            )
            height = (
                current.render_info.window_height
                if current.render_info is not None
                else max(1, shutil.get_terminal_size().lines - 2)
            )
            return max(0, last_line - height + 1)

        window.get_vertical_scroll = scroll_to_choice_end
    value = prompt.execute()
    if value is None:
        raise PickerCancelled
    return value
