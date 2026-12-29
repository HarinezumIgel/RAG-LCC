from pathlib import Path
from typing import Any
from unittest.mock import MagicMock

import pytest
from InquirerPy import inquirer  # type: ignore[attr-defined]
from InquirerPy.base.control import Choice  # type: ignore[attr-defined]
from prompt_toolkit.application import create_app_session
from prompt_toolkit.input import create_pipe_input
from prompt_toolkit.output import DummyOutput

from Gui.FileList import FileEntry, FileList
from Gui.MetadataPicker import MetadataPicker
from Gui.Picker import PickerCancelled, RETURN_LABEL, marked_values, pick_value


@pytest.mark.parametrize("value", [False, 0, True, 30, "path"])
def test_picker_keeps_falsy_values_selectable(value: object) -> None:
    prompt = MagicMock()
    prompt.select.return_value.execute.return_value = value
    assert pick_value(prompt, choices=[value], message="Choose") == value
    choice = prompt.select.call_args.kwargs["choices"][-1]
    assert choice.name == RETURN_LABEL
    assert choice.value is None


def test_picker_return_is_distinct_from_false_and_zero() -> None:
    prompt = MagicMock()
    prompt.select.return_value.execute.return_value = None
    with pytest.raises(PickerCancelled):
        pick_value(prompt, choices=[False, 0], message="Choose")


def test_real_picker_return_with_keyboard_input() -> None:
    with create_pipe_input() as keyboard:
        with create_app_session(input=keyboard, output=DummyOutput()):
            keyboard.send_text("\x1b[B\r")
            with pytest.raises(PickerCancelled):
                pick_value(inquirer, choices=[True], message="Choose", default=True)


def test_real_picker_marks_current_and_default_choices() -> None:
    prompts = []
    real_inquirer: Any = inquirer

    class TrackingInquirer:
        def select(self, **kwargs):
            prompts.append(real_inquirer.select(**kwargs))
            return prompts[-1]

    def shown(current: str, default: str, **kwargs) -> list[tuple[str, str]]:
        keyboard.send_text("\r")
        with marked_values(lambda: (current, default)):
            pick_value(
                TrackingInquirer(),
                choices=["a", "b", False],
                message="Choose",
                default="a",
                **kwargs
            )
        return prompts[-1].content_control._get_formatted_choices()

    with create_pipe_input() as keyboard, create_app_session(
        input=keyboard, output=DummyOutput()
    ):
        parts = shown("b", "false")
        assert ("#ffa500", "b") in parts and ("#ffa500", "  (current)") in parts
        assert ("#40e0d0", "False") in parts and ("#40e0d0", "  (default)") in parts
        parts = shown("a", "a")
        assert ("class:pointer", "a") in parts and (
            "#ffa500",
            "  (current, default)",
        ) in parts
        keyboard.send_text("\r")
        pick_value(
            TrackingInquirer(), choices=["a", "b"], message="Choose", default="a"
        )
        assert not any(
            "#" in style
            for style, _ in prompts[-1].content_control._get_formatted_choices()
        )


def test_file_history_return_preserves_current_selection(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    import Gui.FileList as module

    files = object.__new__(FileList)
    current = FileEntry("old", "old.pdf", r"D:\old.pdf", "File")
    files.entries = [current, FileEntry("new", "new.pdf", r"D:\new.pdf", "File")]
    files.cur = current
    files.current_store = "old"
    files.usage = "File"
    prompt = MagicMock()
    prompt.select.return_value.execute.return_value = None
    monkeypatch.setattr(module, "inquirer", prompt)

    assert files.select("new", "File") is None

    assert files.cur is current
    assert files.current_store == "old"
    assert files.usage == "File"
    choice = prompt.select.call_args.kwargs["choices"][-1]
    assert choice.name == RETURN_LABEL


def test_file_list_holds_only_files_of_the_collection_used_ones_first() -> None:
    files = object.__new__(FileList)
    used = FileEntry("docs", "c.pdf", "D:/docs/c.pdf", "File")
    files.entries = [
        FileEntry(
            "docs", "c.pdf", "D:/RAG-LCC/c.pdf", "File"
        ),  # guessed from file=c.pdf
        FileEntry("docs", "Chat Context", "Chat Context", "File"),
        FileEntry("other", "x.pdf", "D:/docs/x.pdf", "File"),
        used,
        FileEntry("docs", "c.pdf", "D:/docs/./c.pdf", "File"),
    ]
    listed = files._listed_files(
        "docs", ["D:/docs/c.pdf", "D:/docs/B.pdf", "D:/docs/a.pdf"]
    )
    assert listed[0] is used
    assert [entry.path for entry in listed[1:]] == ["D:/docs/a.pdf", "D:/docs/B.pdf"]
    assert len(files._listed_files("docs", [])) == 4


DOWN, ENTER = "\x1b[B", "\r"


@pytest.mark.parametrize(
    "current, keys, expected",
    [
        ({}, [ENTER, ENTER], {"Author": "A"}),
        ({}, [DOWN + ENTER, DOWN + ENTER], {"Language": "en"}),
        ({"Author": "A"}, [DOWN + ENTER, ENTER], {"Author": "A", "Language": "de"}),
        ({"Author": "B"}, [ENTER, DOWN + ENTER], {}),  # remove this filter
        ({"Author": "A", "Pages": "2"}, [DOWN * 3 + ENTER], {}),  # remove all filters
        (
            {"Author": "A"},
            [DOWN * 4 + ENTER],
            {"Author": "A"},
        ),  # return from the fields
        ({}, [DOWN * 2 + ENTER, DOWN + ENTER, DOWN + ENTER], {"Pages": ">=10"}),
        ({}, [DOWN * 2 + ENTER, DOWN * 2 + ENTER, ENTER], {"Pages": "<=2"}),
        ({}, [DOWN * 2 + ENTER, ENTER, ENTER], {"Pages": "2"}),
        (
            {"Pages": ">=2"},
            [ENTER, DOWN + ENTER, ENTER],
            {"Pages": "<=2"},
        ),  # starts at >= and 2
        ({"Pages": ">=2"}, [ENTER, DOWN * 4 + ENTER], {}),  # remove at the conditions
        (
            {"Author": "A"},
            [ENTER, DOWN * 3 + ENTER, DOWN * 4 + ENTER],
            {"Author": "A"},
        ),  # return twice
    ],
)
def test_metadata_picker_selects_with_enter_alone(
    monkeypatch: pytest.MonkeyPatch,
    current: dict[str, str],
    keys: list[str],
    expected: dict[str, str],
) -> None:
    picker = object.__new__(MetadataPicker)
    monkeypatch.setattr(
        MetadataPicker,
        "_collect_fields",
        lambda self, collection: {
            "Author": {"A", "B"},
            "Language": {"en", "de"},
            "Pages": {"10", "2"},
        },
    )
    before, remaining = dict(current), iter(keys)

    def answer(*args: Any, **kwargs: Any) -> Any:
        """Answer one list with its own keys."""
        pipe.send_text(next(remaining))
        return pick_value(*args, **kwargs)

    monkeypatch.setattr("Gui.MetadataPicker.pick_value", answer)
    with create_pipe_input() as pipe, create_app_session(
        input=pipe, output=DummyOutput()
    ):
        assert picker.pick("docs", current) == expected
    assert not list(remaining)
    assert current == before


@pytest.mark.parametrize(
    "condition, typed, expected",
    [
        (">=", "500", ">=500"),
        ("=", "500", "500"),
        ("<", ">=100 <=500", ">=100 <=500"),
        (">=", "", None),
        (">", "many", None),
    ],
)
def test_metadata_picker_combines_condition_and_typed_value(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    condition: str,
    typed: str,
    expected: str | None,
) -> None:
    import Gui.MetadataPicker as module

    picker = object.__new__(MetadataPicker)
    monkeypatch.setattr(
        MetadataPicker,
        "_collect_fields",
        lambda self, collection: {"WordCount": {"12", "900"}},
    )
    prompt = MagicMock()
    prompt.select.return_value.execute.side_effect = [
        "WordCount",
        condition,
        module._CUSTOM,
        None,
    ]
    prompt.text.return_value.execute.return_value = typed
    monkeypatch.setattr(module, "inquirer", prompt)
    assert picker.pick("docs", {}) == ({"WordCount": expected} if expected else {})
    assert ("number or a date" in capsys.readouterr().out) == (typed == "many")


def test_metadata_picker_shows_the_values_of_each_field(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    import Gui.MetadataPicker as module

    picker = object.__new__(MetadataPicker)
    monkeypatch.setattr(
        MetadataPicker,
        "_collect_fields",
        lambda self, collection: {
            "Author": {"B", "A"},
            "Language": {"en", "de"},
            "Pages": {str(n) for n in range(1, 40)},
        },
    )
    prompt = MagicMock()
    prompt.select.return_value.execute.return_value = None
    monkeypatch.setattr(module, "inquirer", prompt)
    picker.pick("docs", {"Language": "en"})
    author, language, pages = [
        c.name for c in prompt.select.call_args.kwargs["choices"][:3]
    ]
    assert author.split("  ", 1)[1].strip() == "A, B"
    assert language.endswith("= en")
    assert "1, 2, 3" in pages and pages.endswith("(39 values)")


@pytest.mark.parametrize("return_stage", ["action", "files", "directory"])
def test_browser_return_does_not_commit_pending_files(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    return_stage: str,
) -> None:
    import Gui.FileList as module

    (tmp_path / "source.txt").write_text("source", encoding="ascii")
    (tmp_path / "child").mkdir()
    files = object.__new__(FileList)
    files.entries = []
    files.cur = None
    files.current_store = "old"
    files.usage = "File"
    prompt = MagicMock()
    prompt.select.return_value.execute.side_effect = {
        "action": ["select", None],
        "files": ["select"],
        "directory": ["select", "down", None],
    }[return_stage]
    prompt.checkbox.return_value.execute.return_value = (
        ["source.txt", None] if return_stage == "files" else ["source.txt"]
    )
    monkeypatch.setattr(module, "inquirer", prompt)

    assert files.select("new", "DocSelect", str(tmp_path)) == []

    assert files.entries == []
    assert files.current_store == "old"
    assert files.usage == "File"


def test_browser_finish_commits_selected_files(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    import Gui.FileList as module

    (tmp_path / "source.txt").write_text("source", encoding="ascii")
    files = object.__new__(FileList)
    files.entries = []
    files.cur = None
    files.current_store = "old"
    files.usage = "File"
    prompt = MagicMock()
    prompt.select.return_value.execute.side_effect = ["select", "done"]
    prompt.checkbox.return_value.execute.return_value = ["source.txt"]
    monkeypatch.setattr(module, "inquirer", prompt)

    selected = files.select("new", "DocSelect", str(tmp_path))

    assert selected == [
        FileEntry("new", "source.txt", str(tmp_path / "source.txt"), "DocSelect")
    ]
    assert files.entries == selected
    assert files.current_store == "new"
    assert files.usage == "DocSelect"
    actions = prompt.select.call_args_list[0].kwargs["choices"]
    assert actions[0].value == "select"
    assert actions[0].name == "Select files here"
