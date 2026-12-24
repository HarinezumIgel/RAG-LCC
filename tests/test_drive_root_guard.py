# pyright: reportUnknownParameterType=false, reportMissingParameterType=false, reportUnknownVariableType=false, reportUnknownMemberType=false, reportArgumentType=false, reportUnknownArgumentType=false, reportPrivateUsage=false, reportAttributeAccessIssue=false, reportReturnType=false
"""
Tests for the drive/filesystem-root guards that refuse to run when the project
root collapses to a drive root (e.g. 'C:\\' or '/'), where the deletion
path-guards would be disabled.

Covered (real implementations — no reimplemented copies):
  * Commons.DriveRootGuard.is_drive_root / assert_not_drive_root / drive_root_message
  * Helpers.Helpers.is_in_drive_root
  * Commons.StartupCommons._ensure_safe_startup_root

Everything runs in-process (fast). The drive/filesystem root is derived from
this file's own drive, so the suite is identical on Windows and POSIX.
"""

import os
import subprocess
import sys
from pathlib import Path

import pytest

from Commons.DriveRootGuard import (
    assert_app_project_root,
    assert_not_drive_root,
    assert_script_project_root,
    drive_root_message,
    is_path_like_slot,
    is_drive_root,
    resolve_guard_path,
)
from Commons.Exceptions import ConfigurationError, DriveRootExecutionError

# Platform-appropriate drive/filesystem root ('C:\' / 'D:\' … or '/').
_DRIVE, _ = os.path.splitdrive(os.path.abspath(__file__))
_FS_ROOT = (_DRIVE + os.sep) if _DRIVE else os.sep


# ---------------------------------------------------------------------------
# Lightweight stubs — avoid the heavy Helpers.__init__ (NLTK, torch, …).
# ---------------------------------------------------------------------------
class StubPrettyWriter:
    def __init__(self):
        self.messages: list[tuple[object, ...]] = []

    def write(self, *a, **kw):
        self.messages.append((*a, kw))


class StubConfig:
    def __init__(self, root: str):
        self._root = root

    def get_str(self, key: str, default: str = "", **_kw) -> str:
        return self._root if key == "_ABSOLUTE_PATH" else default

    def get(self, key, default=None):
        return self._root if key == "_ABSOLUTE_PATH" else default


class StubIndirectRootConfig:
    def get_str(self, key: str, default: str = "", **_kw) -> str:
        if key == "_ABSOLUTE_PATH":
            return "$_ROOT_ALIAS"
        return default

    def get(self, key, default=None):
        if key == "_ABSOLUTE_PATH":
            return "$_ROOT_ALIAS"
        return default, key


def _raise_system_exit(code: int = 1) -> None:
    raise SystemExit(code)


def _make_helpers(root: str):
    """Construct a Helpers instance with injected stubs, bypassing __init__."""
    from Helpers.Helpers import Helpers

    h = object.__new__(Helpers)
    h.cfg = StubConfig(root)
    h.pretty = StubPrettyWriter()
    return h


# ---------------------------------------------------------------------------
# Commons.DriveRootGuard.is_drive_root
# ---------------------------------------------------------------------------
class TestIsDriveRoot:
    def test_empty_is_drive_root(self):
        assert is_drive_root("") is True

    def test_filesystem_root_is_drive_root(self):
        assert is_drive_root(_FS_ROOT) is True

    def test_project_dir_is_not_drive_root(self, tmp_path):
        assert is_drive_root(str(tmp_path)) is False

    @pytest.mark.parametrize(
        "candidate",
        ["C:/", "C:\\", "c:/", "c:", "c::/", "C::\\"],
    )
    def test_windows_root_like_paths_are_rejected_cross_platform(self, candidate):
        assert is_drive_root(candidate) is True

    @pytest.mark.parametrize("candidate", ["C:/RAG-LCC", "C:\\RAG-LCC", "c::/RAG-LCC"])
    def test_windows_named_paths_are_not_drive_roots(self, candidate):
        assert is_drive_root(candidate) is False

    def test_resolve_guard_path_preserves_windows_drive_inputs(self, tmp_path):
        resolved = resolve_guard_path("c::/", base_dir=str(tmp_path))
        assert is_drive_root(resolved) is True

    @pytest.mark.parametrize("value", ["~", "~/child", "~other/child", "  ~/child"])
    def test_resolve_guard_path_refuses_home_shorthand(self, tmp_path, value):
        with pytest.raises(ValueError, match="Home shorthand"):
            resolve_guard_path(value, base_dir=str(tmp_path))

    def test_resolve_guard_path_refuses_home_shorthand_base(self):
        with pytest.raises(ValueError, match="Home shorthand"):
            resolve_guard_path("child", base_dir="~/project")

    def test_traversal_that_collapses_to_root_is_blocked(self):
        assert is_drive_root("..", base_dir=_FS_ROOT) is True
        assert is_drive_root("../../..", base_dir=_FS_ROOT) is True

    def test_can_skip_traversal_resolution(self):
        assert is_drive_root("../../..", resolve_traversal=False) is False

    def test_traversal_that_stays_non_root_remains_allowed(self, tmp_path):
        assert is_drive_root("..", base_dir=str(tmp_path)) is False


class TestPathSlotHeuristics:
    def test_bare_dotdot_is_treated_as_path_for_path_hinted_slot(self):
        assert is_path_like_slot("LOG_FILE", "..") is True

    def test_bare_windows_drive_designator_is_path_for_path_hinted_slot(self):
        assert is_path_like_slot("LOG_FILE", "c:") is True

    def test_bare_dot_is_treated_as_path_for_path_hinted_slot(self):
        assert is_path_like_slot("DOC_DIR", ".") is True

    def test_bare_dotdot_stays_non_path_for_non_path_slot(self):
        assert is_path_like_slot("MODEL", "..") is False


def test_startup_path_columns_align_and_preserve_presence(
    tmp_path, monkeypatch, capsys
):
    import re
    import wcwidth
    from Commons.StartupCommons import StartupCommons

    directory = tmp_path / "表"
    directory.mkdir()
    slots = [
        ("DOC_DIR", str(directory)),
        ("LONG_LOG_FILE", str(directory / "output.log")),
        ("MISSING_DIR", str(tmp_path / "missing")),
        ("MISSING_LOG_FILE", str(tmp_path / "missing" / "output.log")),
    ]
    monkeypatch.setattr(StartupCommons, "_collect_path_slots", lambda _cfg: slots)
    monkeypatch.setattr(StartupCommons, "_resolve_project_root", lambda _cfg: tmp_path)
    StartupCommons._validate_config_path_slots(StubConfig(str(tmp_path)))

    lines = [
        re.sub(r"\033\[[0-9;]*m", "", line)
        for line in capsys.readouterr().out.splitlines()
        if any(name in line for name, _ in slots)
    ]
    assert len(lines) == len(slots)
    positions = [
        tuple(
            wcwidth.wcswidth(line[: line.index(marker)])
            for marker in (" -> ", "present", ": ")
        )
        for line in lines
    ]
    assert len(set(positions)) == 1
    assert lines[0].endswith(": YES")
    assert "present (containing dir)" in lines[1] and lines[1].endswith(": YES")
    assert lines[2].endswith(": NO")
    assert "present (containing dir)" in lines[3] and lines[3].endswith(": NO")


def test_startup_path_guard_still_rejects_filesystem_root(tmp_path, monkeypatch):
    from Commons.Exceptions import ConfigurationError
    from Commons.StartupCommons import StartupCommons

    monkeypatch.setattr(
        StartupCommons, "_collect_path_slots", lambda _cfg: [("DOC_DIR", _FS_ROOT)]
    )
    monkeypatch.setattr(StartupCommons, "_resolve_project_root", lambda _cfg: tmp_path)
    with pytest.raises(ConfigurationError, match="DOC_DIR"):
        StartupCommons._validate_config_path_slots(StubConfig(str(tmp_path)))


def test_startup_rejects_home_shorthand_in_config_path(tmp_path, monkeypatch):
    from Commons.StartupCommons import StartupCommons

    monkeypatch.setattr(
        StartupCommons, "_collect_path_slots", lambda _cfg: [("DOC_DIR", "~/docs")]
    )
    monkeypatch.setattr(StartupCommons, "_resolve_project_root", lambda _cfg: tmp_path)
    with pytest.raises(ConfigurationError, match="Home shorthand") as caught:
        StartupCommons._validate_config_path_slots(StubConfig(str(tmp_path)))
    assert "DOC_DIR" in str(caught.value)
    assert "~/docs" in str(caught.value)
    assert "explicit path" in str(caught.value)
    assert isinstance(caught.value.__cause__, ValueError)


def test_stopwords_startup_path_uses_project_cache_and_rejects_home_shorthand(tmp_path):
    from Commons.StartupCommons import StartupCommons

    class CacheConfig:
        def __init__(self, cache_path):
            self.cache_path = cache_path

        def get_str(self, key, default="", *, silent=False):
            return {
                "_ABSOLUTE_PATH": str(tmp_path),
                "_CACHE_PATH": self.cache_path,
            }.get(key, default)

    expected = tmp_path / ".caches" / "nltk" / "corpora" / "stopwords"
    assert (
        StartupCommons._resolve_expected_stopwords_dir(CacheConfig(".caches"))
        == expected
    )
    with pytest.raises(ConfigurationError, match="Home shorthand") as caught:
        StartupCommons._resolve_expected_stopwords_dir(CacheConfig("~/cache"))
    assert "_CACHE_PATH" in str(caught.value)
    assert "~/cache" in str(caught.value)
    assert "Config_Global.py" in str(caught.value)
    assert isinstance(caught.value.__cause__, ValueError)


@pytest.mark.parametrize("cache_path", ["../outside", "absolute"])
def test_stopwords_startup_rejects_cache_outside_project(tmp_path, cache_path):
    from Commons.StartupCommons import StartupCommons

    project = tmp_path / "project"
    project.mkdir()
    if cache_path == "absolute":
        cache_path = str(tmp_path / "outside")

    class CacheConfig:
        def get_str(self, key, default="", *, silent=False):
            return {"_ABSOLUTE_PATH": str(project), "_CACHE_PATH": cache_path}.get(
                key, default
            )

    with pytest.raises(ConfigurationError, match="_CACHE_PATH.*project root"):
        StartupCommons._resolve_expected_stopwords_dir(CacheConfig())
    with pytest.raises(ConfigurationError, match="_CACHE_PATH.*project root"):
        StartupCommons._ensure_nltk_stopwords_installed(CacheConfig())


def test_stopwords_startup_uses_configured_default_cache(tmp_path, monkeypatch):
    from Commons.StartupCommons import StartupCommons
    from Configuration import Config_Global

    monkeypatch.setattr(Config_Global, "_CACHE_PATH", "custom-cache")

    class CacheConfig:
        def get_str(self, key, default="", *, silent=False):
            return {"_ABSOLUTE_PATH": str(tmp_path), "_CACHE_PATH": ""}.get(
                key, default
            )

    assert StartupCommons._resolve_expected_stopwords_dir(CacheConfig()) == (
        tmp_path / "custom-cache" / "nltk" / "corpora" / "stopwords"
    )


def test_stopwords_startup_keeps_lexical_symlink_path(tmp_path):
    from Commons.StartupCommons import StartupCommons

    project = tmp_path / "project"
    outside = tmp_path / "outside"
    project.mkdir()
    outside.mkdir()
    link = project / "cache-link"
    try:
        link.symlink_to(outside, target_is_directory=True)
    except OSError as exc:
        pytest.skip(f"Creating symlinks is unavailable: {exc}")

    class CacheConfig:
        def get_str(self, key, default="", *, silent=False):
            return {"_ABSOLUTE_PATH": str(project), "_CACHE_PATH": "cache-link"}.get(
                key, default
            )

    assert StartupCommons._resolve_expected_stopwords_dir(CacheConfig()) == (
        link / "nltk" / "corpora" / "stopwords"
    )


def test_startup_project_root_rejection_is_actionable():
    from Commons.StartupCommons import StartupCommons

    with pytest.raises(ConfigurationError) as caught:
        StartupCommons._resolve_project_root(StubConfig("~/project"))
    assert "_ABSOLUTE_PATH" in str(caught.value)
    assert "~/project" in str(caught.value) and "explicit path" in str(caught.value)
    assert isinstance(caught.value.__cause__, ValueError)


def test_stopwords_project_root_rejection_is_actionable():
    from Commons.StartupCommons import StartupCommons

    class ConfigStub:
        def get_str(self, key, default="", *, silent=False):
            return {"_ABSOLUTE_PATH": "~/project", "_CACHE_PATH": ".caches"}.get(
                key, default
            )

    with pytest.raises(ConfigurationError) as caught:
        StartupCommons._resolve_expected_stopwords_dir(ConfigStub())
    assert "_ABSOLUTE_PATH" in str(caught.value)
    assert "~/project" in str(caught.value) and "explicit path" in str(caught.value)
    assert isinstance(caught.value.__cause__, ValueError)


def test_startup_reports_invalid_config_path_to_user(tmp_path, monkeypatch, capsys):
    from Commons.StartupCommons import StartupCommons

    monkeypatch.setattr(
        StartupCommons, "_collect_path_slots", lambda _cfg: [("DOC_DIR", "~/docs")]
    )
    monkeypatch.setattr(StartupCommons, "_resolve_project_root", lambda _cfg: tmp_path)
    monkeypatch.setattr(StartupCommons, "_die", _raise_system_exit)
    with pytest.raises(ConfigurationError) as caught:
        StartupCommons._validate_config_path_slots(StubConfig(str(tmp_path)))
    with pytest.raises(SystemExit):
        StartupCommons._handle_top_level_exception(caught.value)
    output = capsys.readouterr().out
    assert "DOC_DIR" in output and "~/docs" in output and "explicit path" in output


def test_nltk_path_normalization_rejects_home_shorthand(tmp_path):
    from Scripts.NLTK_Stopwords_WordNet import _normalize_abs_path

    assert _normalize_abs_path(tmp_path / "corpora") == tmp_path / "corpora"
    with pytest.raises(ValueError, match="Home shorthand"):
        _normalize_abs_path("~/corpora")


@pytest.mark.parametrize(
    "script", ["check_path_guard.py", "check_path_guard_driveroot.py"]
)
def test_guard_script_rejects_home_shorthand_override(script, tmp_path):
    root = Path(__file__).resolve().parents[1]
    script_path = root / "src" / "Scripts" / script
    if (
        not script_path.is_file()
        and not (root / "deploy" / "scripts" / "deploy.py").is_file()
    ):
        pytest.skip("Development guard script is excluded from deployments")
    result = subprocess.run(
        [sys.executable, str(script_path), "~/project"],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        timeout=30,
    )
    assert result.returncode != 0
    assert "Home shorthand" in result.stderr
    assert not (tmp_path / "~").exists()


# ---------------------------------------------------------------------------
# Commons.DriveRootGuard.assert_not_drive_root
#   Resolves the project root as two levels above the given script_file
#   (the src/Scripts/X.py convention).
# ---------------------------------------------------------------------------
class TestAssertNotDriveRoot:
    def test_aborts_when_two_levels_up_is_drive_root(self):
        script = os.path.join(_FS_ROOT, "src", "Scripts", "probe.py")
        with pytest.raises(SystemExit) as exc:
            assert_not_drive_root(script)
        assert exc.value.code == 1

    def test_allows_when_two_levels_up_is_a_named_dir(self, tmp_path):
        script = tmp_path / "src" / "Scripts" / "probe.py"
        assert assert_not_drive_root(str(script)) is None


class TestAssertScriptProjectRoot:
    def test_returns_script_derived_root_when_config_matches(self, tmp_path):
        script = tmp_path / "src" / "Scripts" / "probe.py"
        derived = assert_script_project_root(
            str(script),
            configured_project_root=str(tmp_path),
        )
        assert derived == str(tmp_path)

    def test_rejects_when_script_not_under_src_scripts(self, tmp_path):
        script = tmp_path / "Scripts" / "probe.py"
        with pytest.raises(SystemExit) as exc:
            assert_script_project_root(
                str(script), configured_project_root=str(tmp_path)
            )
        assert exc.value.code == 1

    def test_rejects_when_config_root_is_drive_root(self, tmp_path):
        script = tmp_path / "src" / "Scripts" / "probe.py"
        with pytest.raises(SystemExit) as exc:
            assert_script_project_root(str(script), configured_project_root=_FS_ROOT)
        assert exc.value.code == 1

    def test_rejects_when_config_root_is_backslash_root_like(self, tmp_path):
        script = tmp_path / "src" / "Scripts" / "probe.py"
        with pytest.raises(SystemExit) as exc:
            assert_script_project_root(str(script), configured_project_root="\\")
        assert exc.value.code == 1

    def test_rejects_when_config_root_is_unrelated(self, tmp_path):
        script_root = tmp_path / "repo_a"
        script = script_root / "src" / "Scripts" / "probe.py"
        unrelated = tmp_path / "repo_b"
        with pytest.raises(SystemExit) as exc:
            assert_script_project_root(
                str(script),
                configured_project_root=str(unrelated),
            )
        assert exc.value.code == 1

    def test_allows_when_derived_root_is_nested_under_config_root(self, tmp_path):
        script_root = tmp_path / "repo_a"
        script = script_root / "src" / "Scripts" / "probe.py"
        derived = assert_script_project_root(
            str(script),
            configured_project_root=str(tmp_path),
        )
        assert derived == str(script_root)

    def test_rejects_when_cwd_mismatch_required(self, tmp_path, monkeypatch):
        script_root = tmp_path / "repo_a"
        script = script_root / "src" / "Scripts" / "probe.py"
        other_cwd = tmp_path / "other"
        other_cwd.mkdir()
        monkeypatch.chdir(other_cwd)

        with pytest.raises(SystemExit) as exc:
            assert_script_project_root(
                str(script),
                configured_project_root=str(tmp_path),
                require_cwd_match=True,
            )

        assert exc.value.code == 1

    def test_allows_when_cwd_matches_configured_root(self, tmp_path, monkeypatch):
        script_root = tmp_path / "repo_a"
        script = script_root / "src" / "Scripts" / "probe.py"
        monkeypatch.chdir(tmp_path)

        derived = assert_script_project_root(
            str(script),
            configured_project_root=str(tmp_path),
            require_cwd_match=True,
        )
        assert derived == str(script_root)


class TestAssertAppProjectRoot:
    def test_returns_app_derived_root_when_config_matches(self, tmp_path):
        app = tmp_path / "src" / "Apps" / "probe.py"
        derived = assert_app_project_root(
            str(app),
            configured_project_root=str(tmp_path),
        )
        assert derived == str(tmp_path)

    def test_rejects_when_app_not_under_src_apps(self, tmp_path):
        app = tmp_path / "Apps" / "probe.py"
        with pytest.raises(SystemExit) as exc:
            assert_app_project_root(str(app), configured_project_root=str(tmp_path))
        assert exc.value.code == 1

    def test_rejects_when_config_root_is_drive_root(self, tmp_path):
        app = tmp_path / "src" / "Apps" / "probe.py"
        with pytest.raises(SystemExit) as exc:
            assert_app_project_root(str(app), configured_project_root=_FS_ROOT)
        assert exc.value.code == 1

    def test_rejects_when_config_root_is_backslash_root_like(self, tmp_path):
        app = tmp_path / "src" / "Apps" / "probe.py"
        with pytest.raises(SystemExit) as exc:
            assert_app_project_root(str(app), configured_project_root="\\")
        assert exc.value.code == 1

    def test_rejects_when_config_root_is_unrelated(self, tmp_path):
        app_root = tmp_path / "repo_a"
        app = app_root / "src" / "Apps" / "probe.py"
        unrelated = tmp_path / "repo_b"
        with pytest.raises(SystemExit) as exc:
            assert_app_project_root(
                str(app),
                configured_project_root=str(unrelated),
            )
        assert exc.value.code == 1

    def test_allows_when_derived_root_is_nested_under_config_root(self, tmp_path):
        app_root = tmp_path / "repo_a"
        app = app_root / "src" / "Apps" / "probe.py"
        derived = assert_app_project_root(
            str(app),
            configured_project_root=str(tmp_path),
        )
        assert derived == str(app_root)


class TestDriveRootMessage:
    def test_message_mentions_path_and_is_a_refusal(self):
        msg = drive_root_message(_FS_ROOT)
        assert "EXECUTION BLOCKED" in msg
        assert _FS_ROOT in msg

    def test_message_handles_unresolved_root(self):
        assert "<UNRESOLVED>" in drive_root_message("")


# ---------------------------------------------------------------------------
# Helpers.Helpers.is_in_drive_root
# ---------------------------------------------------------------------------
class TestHelpersIsInDriveRoot:
    def test_raises_when_required_and_root_is_drive_root(self):
        with pytest.raises(DriveRootExecutionError):
            _make_helpers(_FS_ROOT).is_in_drive_root(required=True)

    def test_returns_true_without_raising_when_not_required(self):
        assert _make_helpers(_FS_ROOT).is_in_drive_root(required=False) is True

    def test_returns_false_for_named_project_dir(self, tmp_path):
        assert _make_helpers(str(tmp_path)).is_in_drive_root(required=True) is False

    def test_unresolved_root_counts_as_drive_root(self):
        assert _make_helpers("").is_in_drive_root(required=False) is True


# ---------------------------------------------------------------------------
# Commons.StartupCommons startup path guards
#   _ensure_safe_startup_root rejects drive roots and mismatched cwd.
# ---------------------------------------------------------------------------
class TestEnsureSafeStartupRoot:
    def test_passes_when_cwd_equals_configured_root(self, tmp_path, monkeypatch):
        from Commons.StartupCommons import StartupCommons

        monkeypatch.chdir(tmp_path)
        cfg = StubConfig(str(tmp_path))
        assert StartupCommons._ensure_safe_startup_root(cfg) is None

    def test_aborts_when_cwd_differs_from_configured_root(self, tmp_path, monkeypatch):
        from Commons.StartupCommons import StartupCommons

        # _die() normally calls os._exit(); swap it for a catchable SystemExit.
        monkeypatch.setattr(
            StartupCommons,
            "_die",
            staticmethod(_raise_system_exit),
        )
        monkeypatch.chdir(tmp_path)
        cfg = StubConfig(str(tmp_path / "elsewhere"))
        with pytest.raises(SystemExit):
            StartupCommons._ensure_safe_startup_root(cfg)

    def test_aborts_when_configured_root_is_drive_root(self, tmp_path, monkeypatch):
        from Commons.StartupCommons import StartupCommons

        monkeypatch.setattr(
            StartupCommons,
            "_die",
            staticmethod(_raise_system_exit),
        )
        monkeypatch.chdir(tmp_path)
        cfg = StubConfig(_FS_ROOT)
        with pytest.raises(SystemExit):
            StartupCommons._ensure_safe_startup_root(cfg)

    def test_aborts_when_configured_root_uses_indirection(self, tmp_path, monkeypatch):
        from Commons.StartupCommons import StartupCommons

        monkeypatch.setattr(
            StartupCommons,
            "_die",
            staticmethod(_raise_system_exit),
        )
        monkeypatch.chdir(tmp_path)
        cfg = StubIndirectRootConfig()
        with pytest.raises(SystemExit):
            StartupCommons._ensure_safe_startup_root(cfg)
