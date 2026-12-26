import os
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest

import Compliance.Exclusions as exclusions_module
from Compliance.Exclusions import Exclusions
from Commons.Exceptions import ExclusionsError


class _Config:
    def __init__(self, exclusions_dir: Path) -> None:
        self.values = {
            "_FRIENDLY_NAME": "test",
            "DOC_DIR": str(exclusions_dir.parent / "docs"),
            "_EXCLUSIONS_DIR": str(exclusions_dir),
        }

    def get_str(self, key: str) -> str:
        return self.values.get(key, "")


class _Helpers:
    def __init__(self, project_root: Path, *, reject_temp: bool = False) -> None:
        self.project_root = project_root.resolve()
        self.reject_temp = reject_temp
        self.reject_temp_cleanup = False
        self.temp_checks = 0

    def embedder_collection_name(self) -> str:
        return "test_collection"

    def short_hash(self, _value: str, *, length: int) -> str:
        return "a" * length

    def is_safe_path(self, path: str) -> bool:
        candidate = Path(path).resolve()
        if candidate.suffix == ".tmp":
            self.temp_checks += 1
            if self.reject_temp:
                return False
            if self.reject_temp_cleanup:
                return self.temp_checks == 1
        try:
            return os.path.commonpath((str(self.project_root), str(candidate))) == str(
                self.project_root
            )
        except ValueError:
            return False


class _Pretty:
    def write(self, *_args: Any, **_kwargs: Any) -> None:
        pass


class _Globals:
    def get_date(self) -> str:
        return "20261224"


@pytest.fixture(autouse=True)  # pyright: ignore[reportUnknownMemberType]
def reset_exclusions_singleton() -> Iterator[None]:
    Exclusions._reset()  # pyright: ignore[reportPrivateUsage]
    yield
    Exclusions._reset()  # pyright: ignore[reportPrivateUsage]


def _create_exclusions(
    project_root: Path, exclusions_dir: Path, *, reject_temp: bool = False
) -> Exclusions:
    return Exclusions(
        cfg=_Config(exclusions_dir),  # type: ignore[arg-type]
        pretty=_Pretty(),  # type: ignore[arg-type]
        helpers=_Helpers(project_root, reject_temp=reject_temp),  # type: ignore[arg-type]
    )


def test_rejects_exclusions_directory_outside_project_before_creating_it(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(exclusions_module, "Globals", _Globals)
    project_root = tmp_path / "project"
    project_root.mkdir()
    outside_dir = tmp_path / "outside" / "exclusions"

    with pytest.raises(ExclusionsError, match="Refusing unsafe Exclusions path"):
        _create_exclusions(project_root, outside_dir)

    assert not outside_dir.exists()


def test_rejects_unsafe_temporary_file_before_writing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(exclusions_module, "Globals", _Globals)
    project_root = tmp_path / "project"
    project_root.mkdir()
    exclusions_dir = project_root / "Exclusions"

    with pytest.raises(ExclusionsError, match="Refusing unsafe Exclusions path"):
        _create_exclusions(project_root, exclusions_dir, reject_temp=True)

    assert list(exclusions_dir.iterdir()) == []


def test_does_not_remove_temporary_file_after_it_fails_the_path_guard(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(exclusions_module, "Globals", _Globals)
    project_root = tmp_path / "project"
    project_root.mkdir()
    exclusions_dir = project_root / "Exclusions"
    helpers = _Helpers(project_root)
    exclusions = Exclusions(
        cfg=_Config(exclusions_dir),  # type: ignore[arg-type]
        pretty=_Pretty(),  # type: ignore[arg-type]
        helpers=helpers,  # type: ignore[arg-type]
    )
    helpers.reject_temp_cleanup = True
    helpers.temp_checks = 0

    def fail_replace(_source: str, _destination: str) -> None:
        raise OSError("replace failed")

    monkeypatch.setattr(exclusions_module.os, "replace", fail_replace)
    with pytest.raises(OSError, match="replace failed"):
        exclusions.add("docs/excluded.pdf")

    assert helpers.temp_checks == 2
    assert Path(exclusions.filepath + ".tmp").exists()
