#!/usr/bin/env python3
"""
Packages are installed from official package managers; licensing obligations remain with the original distributors and user environment.

PostContainerSetup.py – interactive one-shot setup wrapper run after container creation.

This script prepares the RAG-LCC environment inside the project virtual
environment.

Execution order:

  Preamble – Verify cache directory ownership
             Check that /home/vscode/.cache/ is owned by vscode user.
             Ask for permission and fix recursively if needed.

  Preamble – Install cryptography module (required for signature verification)

  Preamble – Verify file signatures
             Confirm shipped files have not been tampered with.

  Preamble – Display bundled third-party license information from
             3rdPartyLicenses/ before dependency installation.

  1. Install system packages
             Present bundled license texts for required system packages
             such as tesseract-ocr, collect user acceptance,
             record consent metadata, and install the packages with apt-get.

  2. Install Python dependencies
             Install Python runtime packages from
             requirements/requirements_final.txt into the active project
             virtual environment.

             Python dependency license evidence is generated separately with
             pip-licenses from the exact pinned package versions. The release
             manifest maps each pinned dependency version to its recorded
             license metadata and signed evidence files.

  3. Review configuration files
             Review and optionally edit the installed files directly in
             src/Configuration/ before applying runtime settings.

  4. Download NLTK stopwords and WordNet
             Fetch NLTK and WordNet licenses for the installed versions,
             record consent, and download the stopwords and wordnet corpora.

  5. Install Argos Translate language packages
             Present the Argos Translate license/consent flow and download
             the language packages listed in ARGOS_LANGUAGES.

    6. Install spaCy language model packages
                         Present the spaCy model-package license/consent flow and install
                         the model packages configured for graph and regex retrieval.

  Config setup –
             Ask for endpoint, internet-mode, and service settings
             (API keys are masked in output).  Write the answers into
             the configuration files via UpdateConfigValues.py.

    7. Recalculate configuration hashes
             Compute fresh SHA-256 hashes for Config_Models.py,
             Config_Banned_Detection.py, Config_Banned_Content.py,
             Config_Banned_Prompts.py, Config_Load_Retrievers.py,
             Config_Load_Chunkers.py, Config_WebSearch.py, and
             Config_Internet_Env.py, then write them into
             the corresponding _CRITICAL_CONFIG_HASHES entries in
             Config_Global.py.

Run from the project root with the project virtual environment activated:

    source .venv/bin/activate
    python src/Scripts/PostContainerSetup.py

Integrity note:
    Signed release files allow users to verify that delivered requirements,
    license reports, manifests, setup scripts, and related deployment files
    have not changed since signing. Signature verification itself is expected
    to be performed by the release verification tooling.

Logging note:
    The full console transcript (all output and interactive answers) is
    written to logs/Installation/Setup_YYYYMMDD_HHMM.log. Secrets entered
    by the user are never written to the log; secret-like values are
    redacted. The log file location is printed when the script ends.

Compliance note:
    This script records technical consent and setup metadata for auditability.
    It does not provide legal advice and does not replace legal review of
    third-party licenses where required.
"""

from __future__ import annotations

import atexit
import builtins
import getpass
import hashlib
import json
import os
import re

# NOTE: Do not import readline on Windows. pyreadline3 (if installed) hijacks
# input() in the interactive console and fails to render truecolor ANSI
# prompts and mishandles the cursor. On POSIX, readline gives line editing.
if os.name != "nt":
    try:
        import readline  # type: ignore  # noqa: F401  # Side-effect import: enables line editing in input()
    except ImportError:
        pass
import runpy
import shutil
import socket
import stat
import subprocess
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Literal, TextIO, TypedDict, cast
from urllib.parse import urlsplit, urlunsplit


def _enable_windows_ansi() -> None:
    """Enable ANSI/VT processing on the Windows console.

    Without this, 24-bit truecolor escapes (used for the orange prompts) are
    not interpreted and cursor movement misbehaves. colorama is avoided here
    because it strips truecolor and is not installed during the early steps.
    """
    if os.name != "nt":
        return
    try:
        import ctypes

        kernel32 = ctypes.windll.kernel32  # type: ignore[attr-defined]
        ENABLE_VIRTUAL_TERMINAL_PROCESSING = 0x0004
        for handle_id in (-11, -12):  # STDOUT, STDERR
            handle = kernel32.GetStdHandle(handle_id)
            mode = ctypes.c_uint32()
            if kernel32.GetConsoleMode(handle, ctypes.byref(mode)):
                kernel32.SetConsoleMode(
                    handle, mode.value | ENABLE_VIRTUAL_TERMINAL_PROCESSING
                )
    except Exception:
        pass  # Best-effort; on unsupported consoles colors may be absent.


_enable_windows_ansi()


# ---------------------------------------------------------------------------
# Ensure src/ is on sys.path so child scripts can import project modules.
# ---------------------------------------------------------------------------

_SRC_DIR = Path(__file__).resolve().parent.parent
if str(_SRC_DIR) not in sys.path:
    sys.path.insert(0, str(_SRC_DIR))

import Configuration.Config_Global as _ConfigGlobal  # noqa: E402
# Resolve and validate project root before any setup actions.
from Commons.DriveRootGuard import assert_script_project_root  # noqa: E402
from Helpers.SensitiveData import mask_sensitive_data  # noqa: E402

_PROJECT_ROOT = Path(
    assert_script_project_root(
        __file__,
        configured_project_root=getattr(_ConfigGlobal, "_ABSOLUTE_PATH", None),
        require_cwd_match=True,
    )
)

_SCRIPTS_DIR = Path(__file__).resolve().parent
_LICENSE_DIR = _PROJECT_ROOT / "3rdPartyLicenses"
_REQUIREMENTS = _PROJECT_ROOT / "requirements" / "requirements_final.txt"
_INSTALL_LOG_DIR = _PROJECT_ROOT / "logs" / "Installation"
_setup_log_path: Path | None = None
_CFG_DIR = _SRC_DIR / "Configuration"
_CONSENTS_DIR = _PROJECT_ROOT / "ModelGovernance" / "consents"
_PIP_INSTALL_META_PATH = _CONSENTS_DIR / "pip_install_meta.json"
_PY_REQ_CONSENT_PATH = _CONSENTS_DIR / "python_requirements_consent.json"

_devcontainer_modified: bool = False  # Track if devcontainer.json was changed


# ---------------------------------------------------------------------------
# ANSI colour helpers
# ---------------------------------------------------------------------------

_BOLD = "\033[1m"
_RESET = "\033[0m"
_CYAN = "\033[96m"
_GREEN = "\033[92m"
_YELLOW = "\033[93m"
_RED = "\033[91m"
_DIM = "\033[2m"
_WHITE = "\033[97m"
_PALE_WHITE = "\033[37m"
_ORANGE = "\033[38;2;255;165;0m"
_TURQUOISE = "\033[38;2;0;255;220m"

_TOTAL_STEPS = 7
_SECRET_FIELD_RE = re.compile(
    r"(secret|token|password|passwd|api[_-]?key|bearer|auth)",
    re.IGNORECASE,
)


class _AptPackageInfo(TypedDict):
    apt_name: str
    winget_id: str
    license_url_template: str
    license_dir: Path
    consent_dir: Path


# ---------------------------------------------------------------------------
# System packages
# ---------------------------------------------------------------------------

_APT_PACKAGES: dict[str, _AptPackageInfo] = {
    "tesseract_ocr": {
        "apt_name": "tesseract-ocr",
        "winget_id": "UB-Mannheim.TesseractOCR",
        # License fetched from GitHub at the candidate version tag.
        "license_url_template": "https://raw.githubusercontent.com/tesseract-ocr/tesseract/{version}/LICENSE",
        "license_dir": _PROJECT_ROOT / "ModelGovernance" / "licenses" / "tesseract_ocr",
        "consent_dir": _PROJECT_ROOT / "ModelGovernance" / "consents" / "tesseract_ocr",
    },
}

_identity_cache: dict[str, Any] | None = None
_python_requirements_consent: dict[str, Any] | None = None
_RuntimeNetworkContext = Literal["docker", "windows", "host"]


# ---------------------------------------------------------------------------
# General helpers
# ---------------------------------------------------------------------------


def _make_scripts_executable(scripts_dir: Path) -> None:
    """Set executable permissions on Python scripts in the given directory.

    On Unix-like systems, sets the executable bit with chmod.
    On Windows, scripts can still be run with 'python script.py'.
    """
    if not scripts_dir.exists():
        return

    scripts = list(scripts_dir.glob("*.py"))
    if not scripts:
        return

    # On Unix-like systems, set executable permissions
    if os.name != "nt":
        for script in scripts:
            try:
                current_permissions = script.stat().st_mode
                script.chmod(
                    current_permissions | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH
                )
            except Exception:
                # If chmod fails, continue anyway - scripts can still run with 'python script.py'
                pass


def _utc_now() -> str:
    """Return current UTC timestamp in ISO-8601 Z format."""
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def _banner() -> None:
    """Print the introductory banner shown once at startup."""
    w = 70
    print()
    print(f"{_CYAN}{_BOLD}{'=' * w}{_RESET}")
    print(f"{_CYAN}{_BOLD}{'  RAG-LCC  —  Initial Setup':^{w}}{_RESET}")
    print(f"{_CYAN}{_BOLD}{'=' * w}{_RESET}")
    print(f"{_DIM}  This wrapper runs {_TOTAL_STEPS} setup steps in sequence.{_RESET}")
    print(f"{_DIM}  Each step may ask questions — answer them as they appear.{_RESET}")
    print(f"{_CYAN}{_BOLD}{'=' * w}{_RESET}")


def _print_execution_plan() -> None:
    """Show exactly what the setup will do before execution starts."""
    w = 70
    print()
    print(f"{_CYAN}{'-' * w}{_RESET}")
    print(f"{_BOLD}{_WHITE}  What Will Happen In Each Step{_RESET}")
    print(f"{_CYAN}{'-' * w}{_RESET}")
    print(
        f"{_DIM}  Preamble:{_RESET} Check pip availability, then install cryptography module (required for signature verification)."
    )
    print(
        f"{_DIM}  Preamble:{_RESET} Verify file signatures to confirm shipped files have not been tampered with."
    )
    print(
        f"{_DIM}  Step 1:{_RESET} Install system OCR package (tesseract-ocr), show license text, require explicit consent, then install."
    )
    print(
        f"{_DIM}  Preamble:{_RESET} Show bundled Python dependency licenses from 3rdPartyLicenses/Licenses.txt and require explicit consent before pip install."
    )
    print(
        f"{_DIM}  Step 2:{_RESET} Install Python requirements from requirements/requirements_final.txt into the active virtual environment."
    )
    print(
        f"{_DIM}  Step 3:{_RESET} Review and optionally edit the installed files in src/Configuration/."
    )
    print(
        f"{_DIM}  Step 4:{_RESET} Download NLTK stopwords + WordNet resources with consent flow for installed versions."
    )
    print(
        f"{_DIM}  Step 5:{_RESET} Optionally install Argos Translate language packages after explicit user confirmation."
    )
    print(
        f"{_DIM}  Step 6:{_RESET} Optionally install spaCy model packages after explicit user confirmation."
    )
    print(
        f"{_DIM}  Runtime questions:{_RESET} After all downloads, ask for endpoint/internet/service settings (API keys masked), then write values to config files."
    )
    print(
        f"{_DIM}  Step 7:{_RESET} Recalculate and write critical config hashes in Config_Global.py."
    )
    print(f"{_CYAN}{'-' * w}{_RESET}")


def _ensure_project_root() -> None:
    """Abort unless the script appears to be running from the expected project."""
    if not _PROJECT_ROOT.exists():
        print(f"{_RED}  ✖  Project root not found: {_PROJECT_ROOT}{_RESET}")
        sys.exit(1)

    if not _SRC_DIR.exists():
        print(f"{_RED}  ✖  src directory not found: {_SRC_DIR}{_RESET}")
        sys.exit(1)


def _venv_python_path(venv_dir: Path) -> Path:
    """Return the Python executable path inside the project virtual environment."""
    if _is_windows():
        return venv_dir / "Scripts" / "python.exe"
    return venv_dir / "bin" / "python"


def _print_venv_activation_hint(venv_dir: Path) -> None:
    """Print shell-specific virtual environment activation hints."""
    print(f"{_YELLOW}     Activate it first, for example:{_RESET}")
    if _is_windows():
        print(f"{_WHITE}     PowerShell: .\\.venv\\Scripts\\Activate.ps1{_RESET}")
        print(f"{_WHITE}     cmd.exe   : .venv\\Scripts\\activate.bat{_RESET}")
    else:
        print(f"{_WHITE}     source {venv_dir}/bin/activate{_RESET}")


def _relaunch_setup_with_venv(venv_python: Path) -> None:
    """Run Setup.py using the venv interpreter and mirror its exit code."""
    relaunch_depth_raw = os.environ.get("RAG_LCC_SETUP_RELAUNCH_DEPTH", "0")
    try:
        relaunch_depth = int(relaunch_depth_raw)
    except ValueError:
        relaunch_depth = 0

    if relaunch_depth >= 2:
        print(
            f"{_RED}  ✖  Setup relaunch loop detected while switching to virtual environment.{_RESET}"
        )
        print(
            f"{_YELLOW}     Run this interpreter manually: {venv_python} src/Scripts/Setup.py{_RESET}"
        )
        sys.exit(1)

    env = os.environ.copy()
    env["RAG_LCC_SETUP_RELAUNCH_DEPTH"] = str(relaunch_depth + 1)

    print(f"{_DIM}  Launching setup with venv Python: {venv_python}{_RESET}")
    sys.stdout.flush()
    sys.stderr.flush()

    try:
        result = subprocess.run([str(venv_python)] + sys.argv, env=env)
    except OSError as exc:
        print(
            f"{_RED}  ✖  Failed to launch setup with virtual environment Python: {exc}{_RESET}"
        )
        sys.exit(1)

    # The relaunched child prints the log location itself; avoid a duplicate.
    global _suppress_log_notice
    _suppress_log_notice = True
    sys.exit(result.returncode)


def _ensure_venv() -> None:
    """Ensure a project virtual environment exists and run setup from it."""
    venv_dir = _PROJECT_ROOT / ".venv"

    if not venv_dir.exists():
        print()
        print(f"{_YELLOW}  ⚠  No .venv found at {venv_dir}{_RESET}")
        print(
            f"{_DIM}     This is expected on a fresh container where the workspace{_RESET}"
        )
        print(
            f"{_DIM}     comes from the Docker image and .venv is not part of the repo.{_RESET}"
        )
        print()
        print(f"{_DIM}  Creating virtual environment at {venv_dir} ...{_RESET}")
        # On Windows, use CREATE_NO_WINDOW to prevent console window flashing.
        # Use explicit PIPE instead of capture_output to avoid buffering hangs.
        creation_flags = 0
        if _is_windows() and hasattr(subprocess, "CREATE_NO_WINDOW"):
            creation_flags = subprocess.CREATE_NO_WINDOW
        result = subprocess.run(
            [sys.executable, "-m", "venv", str(venv_dir)],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            creationflags=creation_flags,
        )
        if result.returncode != 0 and "Permission denied" in result.stderr:
            print(
                f"{_YELLOW}  ⚠  Permission denied — workspace directory not writable by vscode.{_RESET}"
            )
            print(f"{_DIM}  Fixing ownership of {venv_dir.parent} with sudo...{_RESET}")
            fix = subprocess.run(
                ["sudo", "chown", "-R", "vscode:vscode", str(venv_dir.parent)],
                capture_output=True,
                text=True,
            )
            if fix.returncode != 0:
                print(f"{_RED}  ✖  sudo chown failed: {fix.stderr.strip()}{_RESET}")
                print(
                    f"{_YELLOW}  Run manually: sudo chown -R vscode:vscode {venv_dir.parent}{_RESET}"
                )
                sys.exit(1)
            print(f"{_GREEN}  ✔  Ownership fixed. Retrying venv creation...{_RESET}")
            creation_flags = 0
            if _is_windows() and hasattr(subprocess, "CREATE_NO_WINDOW"):
                creation_flags = subprocess.CREATE_NO_WINDOW
            result = subprocess.run(
                [sys.executable, "-m", "venv", str(venv_dir)],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                creationflags=creation_flags,
            )
        if result.returncode != 0:
            print(f"{_RED}  ✖  Failed to create virtual environment:{_RESET}")
            print(f"{_RED}     {result.stderr.strip()}{_RESET}")
            sys.exit(1)
        print(f"{_GREEN}  ✔  Virtual environment created: {venv_dir}{_RESET}")

        venv_python = _venv_python_path(venv_dir)
        if not venv_python.exists():
            print()
            print(
                f"{_RED}  ✖  venv created but Python executable not found at: {venv_python}{_RESET}"
            )
            _print_venv_activation_hint(venv_dir)
            print(f"{_WHITE}     python src/Scripts/Setup.py{_RESET}")
            print()
            sys.exit(1)

        print(
            f"{_DIM}  Continuing setup inside the newly created virtual environment...{_RESET}"
        )
        _relaunch_setup_with_venv(venv_python)

    if sys.prefix == sys.base_prefix:
        # Not inside a venv — launch setup with the venv Python so the user
        # doesn't have to activate manually.
        venv_python = _venv_python_path(venv_dir)

        if venv_python.exists():
            print(f"{_DIM}  Not inside venv — switching to {venv_python}{_RESET}")
            _relaunch_setup_with_venv(venv_python)

        print()
        print(
            f"{_RED}  ✖  Setup must run inside the project virtual environment.{_RESET}"
        )
        _print_venv_activation_hint(venv_dir)
        print()
        sys.exit(1)

    venv_path = Path(sys.prefix)
    print(f"{_DIM}  Active Python environment: {venv_path}{_RESET}")


def _warn_if_not_python_314() -> None:
    """Warn when setup is run outside the recommended Python 3.14 baseline."""
    major = sys.version_info.major
    minor = sys.version_info.minor
    micro = sys.version_info.micro

    if (major, minor) == (3, 14):
        return

    w = 70
    print()
    print(f"{_YELLOW}{'-' * w}{_RESET}")
    print(f"{_BOLD}{_YELLOW}  Python Version Advisory{_RESET}")
    print(f"{_YELLOW}{'-' * w}{_RESET}")
    print(
        f"{_YELLOW}  ⚠  Detected Python {major}.{minor}.{micro} at {sys.executable}.{_RESET}"
    )
    print(
        f"{_YELLOW}     Recommended version for this setup flow is Python 3.14.x.{_RESET}"
    )
    print(
        f"{_YELLOW}     Setup will continue, but dependency resolution may differ from the tested baseline.{_RESET}"
    )
    print()


def _ensure_cache_ownership() -> None:
    """Ensure /home/vscode/.cache/ is owned by vscode user."""
    cache_dir = Path("/home/vscode/.cache")

    # Skip if directory doesn't exist
    if not cache_dir.exists():
        return

    # Skip on Windows (no pwd module)
    if _is_windows():
        return

    # Check ownership
    try:
        import pwd

        stat_info = cache_dir.stat()
        owner = cast(str, pwd.getpwuid(stat_info.st_uid).pw_name)  # type: ignore[attr-defined]

        if owner == "vscode":
            return

        w = 70
        print()
        print(f"{_CYAN}{'-' * w}{_RESET}")
        print(f"{_BOLD}{_YELLOW}  Cache Directory Ownership Issue Detected{_RESET}")
        print(f"{_CYAN}{'-' * w}{_RESET}")
        print()
        print(f"{_WHITE}  Directory: {cache_dir}{_RESET}")
        print(f"{_WHITE}  Current owner: {owner}{_RESET}")
        print(f"{_WHITE}  Expected owner: vscode{_RESET}")
        print()
        print(
            f"{_DIM}  This directory is used for pip, Hugging Face, and other caches.{_RESET}"
        )
        print(f"{_DIM}  Running as the wrong user can cause permission errors.{_RESET}")
        print()

        if not _confirm(
            "Fix ownership by running 'sudo chown -R vscode:vscode /home/vscode/.cache'"
        ):
            print(
                f"{_YELLOW}  Skipping ownership fix. You may encounter permission errors.{_RESET}"
            )
            _write_setup_log(
                "cache_ownership_fix_declined",
                directory=str(cache_dir),
                current_owner=owner,
            )
            return

        print(f"{_DIM}  Running: sudo chown -R vscode:vscode {cache_dir}{_RESET}")
        result = subprocess.run(
            ["sudo", "chown", "-R", "vscode:vscode", str(cache_dir)],
            capture_output=True,
            text=True,
        )

        if result.returncode != 0:
            print(f"{_RED}  ✖  Failed to change ownership: {result.stderr}{_RESET}")
            print(
                f"{_YELLOW}  Continuing anyway. You may encounter permission errors.{_RESET}"
            )
            _write_setup_log(
                "cache_ownership_fix_failed",
                directory=str(cache_dir),
                exit_code=result.returncode,
                stderr=result.stderr,
            )
        else:
            print(f"{_GREEN}  ✔  Cache directory ownership fixed.{_RESET}")
            _write_setup_log(
                "cache_ownership_fixed",
                directory=str(cache_dir),
                previous_owner=owner,
            )
    except ImportError:
        # pwd module not available (shouldn't happen on Linux/Unix)
        return
    except Exception as exc:
        print(f"{_YELLOW}  ⚠  Could not check cache directory ownership: {exc}{_RESET}")
        _write_setup_log(
            "cache_ownership_check_error",
            directory=str(cache_dir),
            error=str(exc),
        )
        return


def _compute_hash(text: str) -> str:
    """SHA-256 of canonicalised text."""
    return hashlib.sha256(
        text.replace("\r\n", "\n").strip().encode("utf-8")
    ).hexdigest()


def _file_sha256(path: Path) -> str:
    """Return SHA-256 for a file's exact bytes."""
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def _confirm(prompt: str) -> bool:
    """Ask the user a y/n question. Returns True for yes."""
    while True:
        try:
            answer = input(f"{_ORANGE}  {prompt} [y/n]: {_RESET}").strip().lower()
            if answer in ("y", "yes"):
                return True
            if answer in ("n", "no"):
                return False
            print("  Please answer y or n.")
        except KeyboardInterrupt:
            print()
            print(f"{_YELLOW}  Setup cancelled by user.{_RESET}")
            sys.exit(130)  # Standard exit code for Ctrl+C


def _detect_runtime_network_context() -> _RuntimeNetworkContext:
    """Detect whether setup runs in Docker/container, Windows host, or other host."""
    if os.environ.get("REMOTE_CONTAINERS") or os.environ.get(
        "VSCODE_REMOTE_CONTAINERS_SESSION"
    ):
        return "docker"

    if Path("/.dockerenv").exists() or Path("/run/.containerenv").exists():
        return "docker"

    for cgroup_path in (Path("/proc/1/cgroup"), Path("/proc/self/cgroup")):
        try:
            cgroup_text = cgroup_path.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        cgroup_lower = cgroup_text.lower()
        if any(
            marker in cgroup_lower
            for marker in ("docker", "containerd", "kubepods", "podman")
        ):
            return "docker"

    if os.name == "nt":
        return "windows"

    return "host"


def _print_endpoint_connectivity_examples(
    endpoint: str,
    runtime_context: _RuntimeNetworkContext,
) -> None:
    """Print curl probe command examples for the specified endpoint/context."""
    if endpoint == "ollama":
        port = "11434"
        test_path = "/api/tags"
    elif endpoint == "vllm":
        port = "4000"
        test_path = "/v1/models"
    else:  # openwebui
        port = "8080"
        test_path = "/"

    auth_header = (
        ' -H "Authorization: Bearer <API_KEY>"'
        if endpoint in ("ollama", "vllm")
        else ""
    )

    if runtime_context == "docker":
        examples = [
            (
                "Docker Desktop host (Windows/macOS)",
                f"http://host.docker.internal:{port}{test_path}",
            ),
            (
                "Linux Docker host gateway",
                f"http://172.17.0.1:{port}{test_path}",
            ),
            (
                "Another host on the network",
                f"http://<other host>:{port}{test_path}",
            ),
        ]
        source_label = "from this container"
    elif runtime_context == "windows":
        examples = [
            (
                "This Windows machine (localhost)",
                f"http://localhost:{port}{test_path}",
            ),
            (
                "This Windows machine (127.0.0.1)",
                f"http://127.0.0.1:{port}{test_path}",
            ),
            (
                "Another host on the network",
                f"http://<other host>:{port}{test_path}",
            ),
        ]
        source_label = "from this Windows host"
    else:
        examples = [
            (
                "This machine (localhost)",
                f"http://localhost:{port}{test_path}",
            ),
            (
                "This machine (127.0.0.1)",
                f"http://127.0.0.1:{port}{test_path}",
            ),
            (
                "Another host on the network",
                f"http://<other host>:{port}{test_path}",
            ),
        ]
        source_label = "from this host"

    print(f"{_CYAN}  Test connectivity {source_label} before continuing:{_RESET}")
    for label, url in examples:
        print(f"{_DIM}    # {label}:{_RESET}")
        print(f"{_DIM}    {mask_sensitive_data(f'curl -v {url}{auth_header}')}{_RESET}")
        print()


def _print_vllm_orchestration_hint(endpoint: str) -> None:
    if endpoint == "vllm":
        print(
            f"{_DIM}  For configuration-driven orchestration of models, LLMs, "
            f"embedders, and rerankers, see the companion project:{_RESET}"
        )
        print(
            f"{_DIM}  https://github.com/HarinezumIgel/harinezumigel-llm-stack{_RESET}"
        )


def _print_ragchatservice_listener_guidance(
    runtime_context: _RuntimeNetworkContext,
) -> None:
    """Print host/port guidance for RAGChatService listener setup."""
    print()
    print(
        f"{_CYAN}  RAGChatService listens for OpenWebUI connections on port 11435.{_RESET}"
    )

    if runtime_context == "docker":
        print(f"{_GREEN}    Container mode detected (Dev Container / Docker).{_RESET}")
        print(
            f"{_PALE_WHITE}    Safest (container-local only): {_TURQUOISE}127.0.0.1{_PALE_WHITE} (default).{_RESET}"
        )
        print(
            f"{_PALE_WHITE}    Wider bind: a specific container IP (may change); widest: {_TURQUOISE}0.0.0.0{_PALE_WHITE} (all container interfaces).{_RESET}"
        )
        print(
            f"{_PALE_WHITE}    Docker published ports need a non-loopback container bind, commonly {_TURQUOISE}0.0.0.0{_PALE_WHITE}.{_RESET}"
        )
        print(
            f"{_PALE_WHITE}    Restrict host exposure separately: docker run -p {_TURQUOISE}127.0.0.1:11435:11435{_PALE_WHITE} ...{_RESET}"
        )
        print(
            f"{_PALE_WHITE}    This limits the published host port, not access from other containers on the same network.{_RESET}"
        )
        print(
            f"{_PALE_WHITE}    VS Code port forwarding can reach a container-loopback listener; keep forwarding local/private.{_RESET}"
        )
    elif runtime_context == "windows":
        print(f"{_GREEN}    Windows host mode detected.{_RESET}")
        print(
            f"{_PALE_WHITE}    Safest (local-only): {_TURQUOISE}localhost{_PALE_WHITE} or {_TURQUOISE}127.0.0.1{_RESET}"
        )
        print(
            f"{_PALE_WHITE}    Less safe (LAN exposure): specific NIC IP (for example {_TURQUOISE}192.168.x.x{_PALE_WHITE}){_RESET}"
        )
        print(
            f"{_PALE_WHITE}    Least restrictive / less safe: {_TURQUOISE}0.0.0.0{_PALE_WHITE} (all interfaces).{_RESET}"
        )
        print(
            f"{_PALE_WHITE}    If using NIC IP or {_TURQUOISE}0.0.0.0{_PALE_WHITE}, ensure Windows firewall allows only trusted networks.{_RESET}"
        )
    else:
        print(f"{_PALE_WHITE}    Host mode detected (non-container).{_RESET}")
        print(
            f"{_PALE_WHITE}    Safest (local-only): {_TURQUOISE}localhost{_PALE_WHITE} or {_TURQUOISE}127.0.0.1{_RESET}"
        )
        print(
            f"{_PALE_WHITE}    Less safe (LAN exposure): specific NIC IP (single interface only).{_RESET}"
        )
        print(
            f"{_PALE_WHITE}    Least restrictive / less safe: {_TURQUOISE}0.0.0.0{_PALE_WHITE} (all interfaces).{_RESET}"
        )

    print()
    print(
        f"{_PALE_WHITE}    Document links share this listener. Loopback-only listeners are reachable only from the{_RESET}"
    )
    print(
        f"{_PALE_WHITE}    same host (or through port forwarding/tunneling). For remote browsers, use a reachable{_RESET}"
    )
    print(
        f"{_PALE_WHITE}    host and an HTTPS reverse proxy; set _SERVE_DOCS.public_base_url to the browser-reachable{_RESET}"
    )
    print(f"{_PALE_WHITE}    URL and restrict firewall access.{_RESET}")
    print()


def _print_port_forwarding_guidance(
    runtime_context: _RuntimeNetworkContext,
    default_port: int,
) -> None:
    """Print Docker-specific port forwarding guidance for a listener."""
    if runtime_context != "docker":
        return

    print()
    print(f"{_CYAN}  Port forwarding — default port {default_port}:{_RESET}")
    print(
        f"{_PALE_WHITE}    .devcontainer/devcontainer.json declares forwardPorts: [{_TURQUOISE}11435{_PALE_WHITE}, {_TURQUOISE}11436{_PALE_WHITE}].{_RESET}"
    )
    print(
        f"{_PALE_WHITE}    VS Code may still require manual forwarding in the Ports panel; use the same local port.{_RESET}"
    )
    print(
        f'{_PALE_WHITE}    If you change the port from {_TURQUOISE}{default_port}{_PALE_WHITE}, update .devcontainer/devcontainer.json -> "forwardPorts" and "portsAttributes", recreate/rebuild the container, and start Setup.py again.{_RESET}'
    )
    print()


def _print_endpoint_access_info(
    endpoint: str,
    runtime_context: _RuntimeNetworkContext,
) -> None:
    """Print where the given endpoint can run, using a turquoise bullet list."""
    if endpoint == "ollama":
        title = "OLLAMA can run on"
        local = "http://localhost:11434/api/generate"
        local_ip = "http://127.0.0.1:11434/api/generate"
        docker_host = "http://host.docker.internal:11434/api/generate"
        docker_bridge = "http://172.17.0.1:11434/api/generate"
        remote = "http://<ollama host>:11434/api/generate"
    elif endpoint == "vllm":
        title = "vLLM can run on"
        local = "http://localhost:4000/v1/chat/completions"
        local_ip = "http://127.0.0.1:4000/v1/chat/completions"
        docker_host = "http://host.docker.internal:4000/v1/chat/completions"
        docker_bridge = "http://172.17.0.1:4000/v1/chat/completions"
        remote = "http://<vllm host>:4000/v1/chat/completions"
    else:  # openwebui
        title = "OpenWebUI GUI can run on"
        local = "http://localhost:8080"
        local_ip = "http://127.0.0.1:8080"
        docker_host = "http://host.docker.internal:8080"
        docker_bridge = "http://172.17.0.1:8080"
        remote = "http://<openwebui host>:8080"

    if runtime_context == "docker":
        bullets = [
            ("Docker Desktop host (Windows/macOS)", docker_host),
            ("Linux Docker host gateway", docker_bridge),
            ("Another host on your network", remote),
        ]
    elif runtime_context == "windows":
        bullets = [
            ("This Windows machine (localhost)", local),
            ("This Windows machine (127.0.0.1)", local_ip),
            ("Another host on your network", remote),
        ]
    else:
        bullets = [
            ("This machine (localhost)", local),
            ("This machine (127.0.0.1)", local_ip),
            ("Another machine on your network", remote),
        ]

    print()
    print(f"{_TURQUOISE}  {title}:{_RESET}")
    for label, url in bullets:
        print(f"{_TURQUOISE}    \u2022 {label:<40} {url}{_RESET}")
    print()


def _run_required_command(command: list[str], label: str) -> None:
    """Run a command and abort setup if it fails."""
    print(f"{_DIM}  Running: {mask_sensitive_data(' '.join(command))}{_RESET}")
    result = subprocess.run(command)

    if result.returncode != 0:
        print()
        print(f"{_RED}  ✖  {label} failed with exit code {result.returncode}.{_RESET}")
        print(
            f"{_RED}     Aborting setup to avoid a partially configured environment.{_RESET}"
        )
        sys.exit(result.returncode)


# ---------------------------------------------------------------------------
# Setup transcript logging
#
# Everything printed by this script (including the in-process runpy steps)
# and every interactive answer is mirrored into
# logs/Installation/Setup_YYYYMMDD_HHMM.log with ANSI colour codes stripped.
# Secrets are never written to the log: masked secret entry only ever emits
# '*' characters, and answers to secret-looking prompts are redacted.
# ---------------------------------------------------------------------------

_ANSI_ESCAPE_RE = re.compile(r"\x1b\[[0-9;]*[A-Za-z]")
# Broader than _SECRET_FIELD_RE: also matches "API key" / "api key" in prose.
_SECRET_PROMPT_RE = re.compile(
    r"(secret|token|password|passwd|api[\s_-]?key|bearer|credential|auth)",
    re.IGNORECASE,
)
_transcript_file: TextIO | None = None
_suppress_log_notice: bool = False
_real_input = builtins.input


def _log_transcript(text: str) -> None:
    """Append plain text (ANSI codes and backspaces stripped) to the log."""
    if _transcript_file is None:
        return
    try:
        cleaned = _ANSI_ESCAPE_RE.sub("", text).replace("\b \b", "").replace("\b", "")
        _transcript_file.write(cleaned)
        _transcript_file.flush()
    except Exception:
        pass  # Logging must never break the setup flow.


class _TeeStream:
    """Mirror writes to the real console stream and the setup log file."""

    def __init__(self, stream: Any) -> None:
        self._stream = stream

    def write(self, text: str) -> int:
        result = self._stream.write(text)
        _log_transcript(text)
        return result

    def flush(self) -> None:
        self._stream.flush()

    def __getattr__(self, name: str) -> Any:
        return getattr(self._stream, name)


def _logging_input(prompt: object = "") -> str:
    """input() replacement that records prompts and answers in the log.

    Answers to prompts that look secret-related are redacted as a safety
    net; actual secret entry goes through _prompt_secret_masked and never
    reaches this function.
    """
    text = str(prompt)
    # On an interactive console input() prints the prompt directly to the
    # terminal, bypassing the teed sys.stdout, so it must be logged here.
    # With piped stdin/stdout the prompt goes through sys.stdout and is
    # captured by the tee already.
    try:
        interactive = sys.stdin.isatty() and sys.stdout.isatty()
    except Exception:
        interactive = False
    if interactive:
        _log_transcript(text)
    try:
        answer = _real_input(prompt)
    except (EOFError, KeyboardInterrupt):
        _log_transcript("\n[input interrupted]\n")
        raise
    if _SECRET_PROMPT_RE.search(text):
        _log_transcript("<redacted>\n")
    else:
        _log_transcript(f"{answer}\n")
    return answer


def _write_setup_log(event: str, **fields: object) -> None:
    """Append a structured event line to the setup log file (not the console)."""
    if _transcript_file is None:
        return
    parts = [
        f"[{datetime.now().isoformat(timespec='seconds')}]",
        f"EVENT {event}",
    ]
    for key, value in fields.items():
        shown: object = "<redacted>" if _SECRET_FIELD_RE.search(key) else value
        parts.append(f"{key}={shown}")
    _log_transcript("  ".join(parts) + "\n")


def _close_setup_log() -> None:
    global _transcript_file
    if _transcript_file is None:
        return
    _log_transcript(
        f"===== Setup transcript ended {datetime.now().isoformat(timespec='seconds')} =====\n"
    )
    try:
        _transcript_file.close()
    except Exception:
        pass
    _transcript_file = None


def _init_setup_log() -> None:
    """Start transcript logging into logs/Installation/Setup_YYYYMMDD_HHMM.log."""
    global _setup_log_path, _transcript_file
    if _transcript_file is not None:
        return
    try:
        _INSTALL_LOG_DIR.mkdir(parents=True, exist_ok=True)
        stamp = datetime.now().strftime("%Y%m%d_%H%M")
        _setup_log_path = _INSTALL_LOG_DIR / f"Setup_{stamp}.log"
        # Append mode: the pre-venv relaunch and the venv run share one file.
        _transcript_file = open(
            _setup_log_path, "a", encoding="utf-8", errors="replace"
        )
    except OSError as exc:
        print(f"{_YELLOW}  ⚠  Could not create setup log file: {exc}{_RESET}")
        _setup_log_path = None
        _transcript_file = None
        return
    _log_transcript(
        f"===== Setup transcript started {datetime.now().isoformat(timespec='seconds')} "
        f"(pid {os.getpid()}, python {sys.version.split()[0]}) =====\n"
    )
    sys.stdout = _TeeStream(sys.stdout)
    sys.stderr = _TeeStream(sys.stderr)
    builtins.input = _logging_input
    atexit.register(_close_setup_log)


def _print_log_location() -> None:
    """Tell the user where the setup log file was written."""
    if _setup_log_path is None or _suppress_log_notice:
        return
    print()
    print(f"{_CYAN}  Setup log written to: {_BOLD}{_setup_log_path}{_RESET}")


def _print_correction_hint(label: str, display_value: str) -> None:
    """Print current value and keep/replace instructions in correction mode."""
    print()
    print(f"  {_CYAN}◈  {label}{_RESET}")
    print(
        f"  {_DIM}   Current value:  {_CYAN}{_BOLD}{mask_sensitive_data(display_value)}{_RESET}"
    )
    print(
        f"  {_DIM}   Press Enter to keep it, or type a new value to replace it.{_RESET}"
    )
    print()


def _prompt_choice(
    prompt: str,
    choices: list[str],
    default: str,
    *,
    confirm_default: bool = True,
    correction_value: str | None = None,
) -> str:
    if correction_value is not None:
        _print_correction_hint(prompt, correction_value)
        default = correction_value
        confirm_default = False
    allowed = {c.lower(): c for c in choices}
    default_norm = default.lower()
    if default_norm not in allowed:
        raise ValueError(f"Default {default!r} is not in choices")

    while True:
        _label = "current" if correction_value is not None else "default"
        answer = input(
            f"{_ORANGE}  {prompt} [{'/'.join(choices)}] ({_label}: {default}): {_RESET}"
        ).strip()
        if not answer:
            if confirm_default:
                confirm = (
                    input(f"{_ORANGE}  Accept the default ({default})? [y/n]: {_RESET}")
                    .strip()
                    .lower()
                )
                if confirm in ("y", "yes"):
                    return allowed[default_norm]
                continue
            return allowed[default_norm]
        key = answer.lower()
        if key in allowed:
            return allowed[key]
        print(f"  Please choose one of: {', '.join(choices)}")


def _print_setting_context(
    config_name: str,
    config_rel_path: str,
    description: str,
    *,
    description_color: str = _DIM,
) -> None:
    """Print a short description and exact config target for a prompt."""
    print()
    indented_description = description.replace("\n", "\n             ")
    print(f"{description_color}    >> What: {indented_description}{_RESET}")
    print(f"{_DIM}    Config: {config_name} ({config_rel_path}){_RESET}")


def _print_next_action_block(title: str, lines: list[tuple[str, str]]) -> None:
    """Print a framed next-action block in a consistent layout."""
    rule = "-" * 70
    print(rule)
    print(f"  {title}")
    for label, value in lines:
        print(f"  {label:<11}: {value}")
    print(rule)


def _prompt_bool(
    prompt: str,
    default: bool,
    *,
    confirm_default: bool = True,
    correction_value: bool | None = None,
) -> bool:
    if correction_value is not None:
        _print_correction_hint(prompt, "yes" if correction_value else "no")
        default = correction_value
        confirm_default = False
    opts = "Y/n" if default else "y/N"
    default_label = "Y=1" if default else "N=0"
    while True:
        answer = input(f"{_ORANGE}  {prompt} [{opts}]: {_RESET}").strip().lower()
        if not answer:
            if confirm_default:
                confirm = (
                    input(
                        f"{_ORANGE}  Accept the default ({default_label})? [y/n]: {_RESET}"
                    )
                    .strip()
                    .lower()
                )
                if confirm in ("y", "yes"):
                    return default
                continue
            return default
        if answer == "y":
            return True
        if answer == "n":
            return False
        print("  Please answer y or n.")


def _prompt_text(
    prompt: str,
    default: str = "",
    *,
    secret: bool = False,
    confirm_default: bool = True,
    correction_value: str | None = None,
    no_yn: bool = False,
) -> str:
    _in_correction = correction_value is not None
    if _in_correction:
        display = (
            ("<set>" if correction_value else "<empty>") if secret else correction_value
        )
        _print_correction_hint(prompt, display)
        default = correction_value
        confirm_default = False
    if secret:
        while True:
            answer = _prompt_secret_masked(
                prompt, default, in_correction_mode=_in_correction
            )
            result = answer if answer else default
            if no_yn and result.lower() in ("y", "yes", "n", "no"):
                print(
                    f"  {_RED}✖  This field requires a specific value — "
                    f"'y' and 'n' are not valid here. Please enter again.{_RESET}"
                )
                continue
            return result

    while True:
        if _in_correction or default:
            label = "current" if _in_correction else "default"
            answer = input(
                f"{_ORANGE}  {prompt} ({label}: {default}): {_RESET}"
            ).strip()
        else:
            answer = input(f"{_ORANGE}  {prompt}: {_RESET}").strip()
        if answer:
            if no_yn and answer.lower() in ("y", "yes", "n", "no"):
                print(
                    f"  {_RED}✖  This field requires a specific value — "
                    f"'y' and 'n' are not valid here. Please enter a URL, address, path, or key.{_RESET}"
                )
                continue
            return answer
        if confirm_default and default:
            confirm = (
                input(f"{_ORANGE}  Accept the default ({default})? [y/n]: {_RESET}")
                .strip()
                .lower()
            )
            if confirm in ("y", "yes"):
                return default
            continue
        return default


def _prompt_secret_masked(
    prompt: str, default: str, *, in_correction_mode: bool = False
) -> str:
    """Read secret input and print '*' for each entered character."""
    hint = (
        "press Enter to keep the answer from this run"
        if default or in_correction_mode
        else "press Enter without a value to use no key"
    )
    if os.name == "nt":
        import msvcrt

        sys.stdout.write(f"{_ORANGE}  {prompt} ({hint}): {_RESET}")
        sys.stdout.flush()
        chars: list[str] = []
        while True:
            ch = msvcrt.getwch()
            if ch in ("\r", "\n"):
                sys.stdout.write("\r\n")  # CR+LF so cursor returns to column 0
                break
            if ch == "\003":
                raise KeyboardInterrupt
            if ch == "\b":
                if chars:
                    chars.pop()
                    sys.stdout.write("\b \b")
                    sys.stdout.flush()
                continue
            if ch in ("\x00", "\xe0"):
                # Consume second char for special keys.
                _ = msvcrt.getwch()
                continue
            chars.append(ch)
            sys.stdout.write("*")
            sys.stdout.flush()
        answer = "".join(chars).strip()
        return answer if answer else default

    # POSIX fallback
    import termios
    import tty

    fd = sys.stdin.fileno()
    old = termios.tcgetattr(fd)
    sys.stdout.write(f"{_ORANGE}  {prompt} ({hint}): {_RESET}")
    sys.stdout.flush()
    chars: list[str] = []
    try:
        tty.setraw(fd)
        while True:
            ch = sys.stdin.read(1)
            if ch in ("\r", "\n"):
                sys.stdout.write("\n")
                break
            if ch == "\x03":
                raise KeyboardInterrupt
            if ch in ("\x7f", "\b"):
                if chars:
                    chars.pop()
                    sys.stdout.write("\b \b")
                    sys.stdout.flush()
                continue
            # Ignore ANSI escape sequences (arrow keys, etc.)
            if ch == "\x1b":  # ESC character
                # Read and discard the rest of the escape sequence
                next_ch = sys.stdin.read(1)
                if next_ch == "[":
                    # CSI sequence - read until we get a letter
                    while True:
                        seq_ch = sys.stdin.read(1)
                        if seq_ch.isalpha():
                            break
                continue
            # Ignore other control characters except printable ones
            if ord(ch) < 32:
                continue
            chars.append(ch)
            sys.stdout.write("*")
            sys.stdout.flush()
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, old)

    answer = "".join(chars).strip()
    return answer if answer else default


def _as_py_string(value: str) -> str:
    return json.dumps(value)


def _https_url_for_port(http_url: str, port: str) -> str:
    parsed = urlsplit(http_url)
    if parsed.scheme.lower() != "http" or not parsed.hostname:
        raise ValueError("Enter a full HTTP URL, including its hostname.")
    try:
        port_number = int(port)
        _ = parsed.port
    except ValueError as exc:
        raise ValueError("The HTTP URL or TLS port is invalid.") from exc
    if not 1 <= port_number <= 65535:
        raise ValueError("TLS port must be between 1 and 65535.")
    hostname = parsed.hostname
    if ":" in hostname:
        hostname = f"[{hostname}]"
    userinfo = parsed.netloc.rpartition("@")[0]
    netloc = f"{userinfo}@{hostname}" if userinfo else hostname
    return urlunsplit(
        ("https", f"{netloc}:{port_number}", parsed.path, parsed.query, "")
    )


def _apply_config_updates(updates: list[dict[str, str]]) -> None:
    applicable_updates: list[dict[str, str]] = []
    for update in updates:
        conf = (update.get("conf") or "").strip()
        slot_name = (update.get("slot_name") or "").strip()
        if not conf:
            print(
                f"{_ORANGE}  WARN   Skipping config update without 'conf' field.{_RESET}"
            )
            continue

        config_path = _CFG_DIR / conf
        if not config_path.exists() or not config_path.is_file():
            print(
                f"{_ORANGE}  WARN   {conf} not updated because file is not present in {_CFG_DIR}.{_RESET}"
            )
            continue

        # No self-heal in setup: required config slots must exist already.
        if conf == "Config_Models.py" and slot_name == "_HF_API_KEY":
            try:
                content = config_path.read_text(encoding="utf-8")
            except OSError as exc:
                raise RuntimeError(
                    f"Could not read {config_path} while validating _HF_API_KEY slot: {exc}"
                ) from exc
            if not re.search(r"(?m)^\s*_HF_API_KEY\s*=", content):
                raise RuntimeError(
                    "Config_Models.py is missing _HF_API_KEY. "
                    "Add '_HF_API_KEY = \"\"' manually in src/Configuration/Config_Models.py "
                    "and run setup again."
                )

        applicable_updates.append(update)

    if not applicable_updates:
        print(
            f"{_ORANGE}  WARN   No runtime config updates were applied because no target config files were present.{_RESET}"
        )
        return

    updater = _SRC_DIR / "Scripts" / "UpdateConfigValues.py"
    cmd = [
        sys.executable,
        str(updater),
        "--config-root",
        str(_CFG_DIR),
        "--updates-json",
        json.dumps(applicable_updates),
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        print(result.stdout)
        print(result.stderr)
        raise RuntimeError("UpdateConfigValues.py failed during setup questions")


def _run_setup_questions() -> None:
    """Ask interactive runtime questions and update config files."""
    w = 70
    print()
    print(f"{_CYAN}{'-' * w}{_RESET}")
    print(f"{_BOLD}{_WHITE}  Runtime configuration questions{_RESET}")
    print(f"{_CYAN}{'-' * w}{_RESET}")
    print()
    print(f"{_BOLD}{_YELLOW}  ⚠️  Default settings implications:{_RESET}")
    print(
        f"{_DIM}  The suggested defaults configure RAG-LCC for offline/air-gapped operation:{_RESET}"
    )
    print()
    print(
        f"{_DIM}    • Internet access DISABLED (HF_HUB_OFFLINE=1, LICENSE_DOWNLOAD=0){_RESET}"
    )
    print(f"{_DIM}    • OpenWebUI connection DISABLED (SERVE_OPENWEBUI_CHAT=0){_RESET}")
    print(f"{_DIM}    • Marked document serving DISABLED{_RESET}")
    print(f"{_DIM}    • Hugging Face models must be pre-installed locally{_RESET}")
    print(f"{_DIM}    • Model license consent asked on-demand at first use{_RESET}")
    print(
        f"{_DIM}    • Default Argos languages installed by this script; new languages{_RESET}"
    )
    print(f"{_DIM}      will NOT be auto-installed on-the-fly{_RESET}")
    print(
        f"{_DIM}    • Argos and spaCy consent/install are script-managed steps{_RESET}"
    )
    print(f"{_DIM}    • NLTK/WordNet corpora must be pre-downloaded{_RESET}")
    print(
        f"{_DIM}    • Web search features available only if enabled via WEB_SEARCH_MODE{_RESET}"
    )
    print()
    print(
        f"{_DIM}  To enable internet-connected features, answer accordingly below.{_RESET}"
    )
    print()
    print(
        f"{_DIM}  Hint: If HF_HUB_OFFLINE=1, required Hugging Face models must be installed locally.{_RESET}"
    )
    print(
        f"{_DIM}  Otherwise model downloads from the Hugging Face Hub are blocked at runtime.{_RESET}"
    )
    print()
    print(
        f"{_DIM}  Tip: To avoid re-downloading Hugging Face models on every container restart,{_RESET}"
    )
    print(
        f"{_DIM}  mount the host cache directory into the container as a bind volume:{_RESET}"
    )
    print(
        f'{_DIM}    Linux/macOS: -v "$HOME/.cache/huggingface:/home/vscode/.cache/huggingface"{_RESET}'
    )
    print(
        f'{_DIM}    Windows:     -v "%USERPROFILE%\\.cache\\huggingface:/home/vscode/.cache/huggingface"{_RESET}'
    )
    print(
        f"{_DIM}  Or set HF_HOME to a custom path if your cache is stored elsewhere.{_RESET}"
    )
    print(
        f"{_DIM}  See INSTALL.md (Docker section) for the devcontainer.json mount snippet.{_RESET}"
    )

    print()
    print(f"{_CYAN}{'-' * w}{_RESET}")
    input(
        f"{_BOLD}{_ORANGE}  Press Enter to start the interactive configuration...{_RESET}"
    )
    print()

    correction_mode = False

    # Initialize all variables for correction mode
    endpoint = "ollama"
    endpoint_url = ""
    use_tls = True
    tls_port = ""
    cert_check = True
    ca_bundle_path = "certs/caddy-root.crt"
    ca_bundle_path_entered = False
    https_endpoint_url = ""
    endpoint_api_key = ""
    rag_chat_service_listener = ""
    rag_chat_service_listener_port = ""
    openwebui_base_url = ""
    openwebui_api_key = ""
    hf_hub_offline = True
    hf_api_key = ""
    license_download = False
    web_search_mode = "0"
    openweb_ui_websearch = False
    serve_openwebui_chat = False
    serve_in_memory_docs = False
    serve_ragchat_docs = False
    ragchat_docs_port = "11436"
    network_tracer = False
    runtime_context = _detect_runtime_network_context()

    if runtime_context == "docker":
        print(
            f"{_CYAN}  Environment detected: Docker/Dev Container. Showing container-specific networking hints.{_RESET}"
        )
    elif runtime_context == "windows":
        print(
            f"{_CYAN}  Environment detected: Windows host. Showing Windows networking hints.{_RESET}"
        )
    else:
        print(
            f"{_CYAN}  Environment detected: host OS (non-container). Showing host networking hints.{_RESET}"
        )

    while True:
        # --------------------------------------------------------------
        # Group 1: Model endpoint configuration
        # --------------------------------------------------------------
        _print_setting_context(
            "Config_Models.py",
            "src/Configuration/Config_Models.py",
            "Select which model endpoint backend is active for runtime requests.",
        )
        endpoint = _prompt_choice(
            "Select _ACTIVE_ENDPOINT",
            ["ollama", "vllm"],
            "ollama",
            correction_value=endpoint if correction_mode else None,
        )
        default_tls_port = "4443"

        _print_vllm_orchestration_hint(endpoint)
        _print_endpoint_connectivity_examples(endpoint, runtime_context)
        print()
        print(f"{_RED}{'='*70}{_RESET}")
        print(
            f"{_RED}  ⚠️  IMPORTANT: Specify where {endpoint.upper()} is running{_RESET}"
        )
        print(f"{_RED}{'='*70}{_RESET}")
        _print_endpoint_access_info(endpoint, runtime_context)
        print(
            f"{_ORANGE}  Enter the reachable hostname/IP where {endpoint.upper()} is listening.{_RESET}"
        )
        if runtime_context in ("windows", "host"):
            print(
                f"{_ORANGE}  localhost and 127.0.0.1 are valid when {endpoint.upper()} runs on this machine.{_RESET}"
            )
            print(
                f"{_ORANGE}  Use another host/IP only when it runs elsewhere.{_RESET}"
            )
        else:
            print(
                f"{_ORANGE}  In container mode, localhost usually points to the container itself.{_RESET}"
            )
            print(
                f"{_ORANGE}  Use host.docker.internal, 172.17.0.1, or a reachable network host/IP.{_RESET}"
            )
        print(f"{_RED}{'='*70}{_RESET}")
        print()
        _print_setting_context(
            "Config_Models.py",
            "src/Configuration/Config_Models.py",
            "Base URL used to call the selected endpoint provider.",
        )
        while True:
            endpoint_url = _prompt_text(
                f"Set {endpoint.upper()} BASE_URL",
                "",
                no_yn=True,
                confirm_default=False,
                correction_value=endpoint_url if correction_mode else None,
            ).strip()
            try:
                _https_url_for_port(endpoint_url, default_tls_port)
                break
            except ValueError:
                print(
                    f"{_RED}  ✖  Enter a full HTTP URL for {endpoint.upper()} "
                    "(for example http://localhost:4000/v1/chat/completions)."
                    f"{_RESET}"
                )

        print(
            f"{_PALE_WHITE}  TLS is recommended when the selected endpoint is behind a TLS-terminating reverse proxy.{_RESET}"
        )
        print(
            f"{_PALE_WHITE}  You can disable TLS for plain HTTP endpoints. Certificate checking can be disabled only when TLS is enabled.{_RESET}"
        )
        use_tls = _prompt_bool(
            f"Use TLS for {endpoint.upper()} model calls?",
            default=True,
            correction_value=use_tls if correction_mode else None,
        )
        if use_tls:
            while True:
                tls_port = _prompt_text(
                    f"Set {endpoint.upper()} TLS port (suggested: {default_tls_port})",
                    default_tls_port,
                    no_yn=True,
                    correction_value=tls_port if correction_mode and tls_port else None,
                ).strip()
                try:
                    port_value = int(tls_port)
                    if 1 <= port_value <= 65535:
                        tls_port = str(port_value)
                        break
                except ValueError:
                    pass
                print(f"{_RED}  Enter a port number between 1 and 65535.{_RESET}")
            https_endpoint_url = _https_url_for_port(endpoint_url, tls_port)
            print(
                f"{_PALE_WHITE}  HTTPS model URL: {mask_sensitive_data(https_endpoint_url)}{_RESET}"
            )
            print(
                f"{_PALE_WHITE}  Certificate verification is recommended; disabling it permits impersonation.{_RESET}"
            )
            cert_check = _prompt_bool(
                "Verify the server's TLS certificate?",
                default=True,
                correction_value=cert_check if correction_mode else None,
            )
            if cert_check:
                _print_setting_context(
                    "Config_Models.py",
                    "src/Configuration/Config_Models.py",
                    "Path to a trusted PEM root CA certificate or CA bundle that verifies\n"
                    "the HTTPS server or reverse proxy certificate. Obtain and verify it through\n"
                    "a trusted channel. The resolved path must stay within the project root.\n"
                    "Example: certs/caddy-root.crt.",
                    description_color=_PALE_WHITE,
                )
                while True:
                    ca_bundle_path = _prompt_text(
                        f"Set {endpoint.upper()} HTTPS CA_BUNDLE_PATH",
                        no_yn=True,
                        confirm_default=False,
                        correction_value=(
                            ca_bundle_path
                            if correction_mode and ca_bundle_path_entered
                            else None
                        ),
                    ).strip()
                    if ca_bundle_path:
                        ca_bundle_path_entered = True
                        break
                    print(f"{_RED}  Enter the CA certificate or bundle path.{_RESET}")
        else:
            cert_check = True
        _print_setting_context(
            "Config_Models.py",
            "src/Configuration/Config_Models.py",
            "API key for the selected endpoint (if required by that endpoint).",
        )
        endpoint_api_key = _prompt_text(
            f"Set {endpoint.upper()} API key",
            "",
            secret=True,
            no_yn=True,
            correction_value=endpoint_api_key if correction_mode else None,
        )

        # RAGChatService host configuration
        _print_setting_context(
            "Config_Models.py",
            "src/Configuration/Config_Models.py",
            "Specify where RAGChatService HTTP listener should bind (_MODELS.ragchatservice._RAGCHATSERVICE.HOST).",
        )

        _print_ragchatservice_listener_guidance(runtime_context)

        while True:
            rag_chat_service_listener = _prompt_text(
                "Set _MODELS.ragchatservice._RAGCHATSERVICE.HOST",
                "127.0.0.1",
                no_yn=True,
                correction_value=(
                    rag_chat_service_listener if correction_mode else None
                ),
            ).strip()
            if rag_chat_service_listener:
                break
            print(
                f"{_RED}  ✖  This value is required. Enter localhost, 127.0.0.1, 0.0.0.0, or a specific host/IP.{_RESET}"
            )

        _print_setting_context(
            "Config_Models.py",
            "src/Configuration/Config_Models.py",
            "Port where RAGChatService HTTP listener should bind (_MODELS.ragchatservice._RAGCHATSERVICE.PORT).",
        )
        _print_port_forwarding_guidance(runtime_context, 11435)
        rag_chat_service_listener_port = _prompt_text(
            "Set _MODELS.ragchatservice._RAGCHATSERVICE.PORT",
            "11435",
            no_yn=True,
            correction_value=(
                rag_chat_service_listener_port if correction_mode else None
            ),
        )

        _print_setting_context(
            "Config_Models.py",
            "src/Configuration/Config_Models.py",
            "Base URL where OpenWebUI is running (used by Informer to verify OpenWebUI is reachable).",
        )

        _print_endpoint_access_info("openwebui", runtime_context)

        while True:
            openwebui_base_url = _prompt_text(
                "Set OpenWebUI BASE_URL",
                "",
                no_yn=True,
                confirm_default=False,
                correction_value=openwebui_base_url if correction_mode else None,
            ).strip()
            if openwebui_base_url:
                break
            print(
                f"{_RED}  ✖  This value is required. Enter a full URL for OpenWebUI (for example http://localhost:8080).{_RESET}"
            )

        _print_setting_context(
            "Config_Models.py",
            "src/Configuration/Config_Models.py",
            "Bearer API key expected by RAGChatService for incoming OpenWebUI requests (_MODELS.ragchatservice._RAGCHATSERVICE.API_KEY).",
        )
        openwebui_api_key = _prompt_text(
            "Set _MODELS.ragchatservice._RAGCHATSERVICE.API_KEY",
            "",
            secret=True,
            no_yn=True,
            correction_value=openwebui_api_key if correction_mode else None,
        )

        # --------------------------------------------------------------
        # Group 2: Hugging Face model hub configuration
        # --------------------------------------------------------------
        _print_setting_context(
            "Config_Internet_Env.py",
            "src/Configuration/Config_Internet_Env.py",
            "Hugging Face hub access gate: offline=1, online=0.",
        )
        hf_hub_offline = _prompt_bool(
            "Enable HF_HUB_OFFLINE",
            default=True,
            correction_value=hf_hub_offline if correction_mode else None,
        )

        _print_setting_context(
            "Config_Models.py",
            "src/Configuration/Config_Models.py",
            "Optional global Hugging Face API key used for model downloads when set.",
        )
        print(
            f"{_DIM}    Note: model-specific HF_API_KEY values can be set directly in Config_Models.py.{_RESET}"
        )
        hf_api_key = _prompt_text(
            "Set global _HF_API_KEY",
            "",
            secret=True,
            no_yn=True,
            correction_value=hf_api_key if correction_mode else None,
        )

        # --------------------------------------------------------------
        # Group 3: Network and compliance settings
        # --------------------------------------------------------------
        print()
        print(
            f"{_ORANGE}⚠️  WARNING: Enabling LICENSE_DOWNLOAD will fetch license files at every app run.{_RESET}"
        )
        print(
            f"{_ORANGE}   Recommendation: Keep the default 'N' unless you need fresh license checks each time.{_RESET}"
        )
        _print_setting_context(
            "Config_Internet_Env.py",
            "src/Configuration/Config_Internet_Env.py",
            "Check licenses online on every run.",
        )
        license_download = _prompt_bool(
            "Enable LICENSE_DOWNLOAD",
            default=False,
            correction_value=license_download if correction_mode else None,
        )

        _print_setting_context(
            "Config_Internet_Env.py",
            "src/Configuration/Config_Internet_Env.py",
            "Master switch for web search: 0 (off) or 1 (on).",
        )
        _web_search_enabled = _prompt_bool(
            "Enable WEB_SEARCH_MODE",
            default=False,
            correction_value=(web_search_mode == "1") if correction_mode else None,
        )
        web_search_mode = "1" if _web_search_enabled else "0"

        if web_search_mode == "1":
            _print_setting_context(
                "Config_WebSearch.py",
                "src/Configuration/Config_WebSearch.py",
                "Default web-search state for new OpenWebUI sessions.",
            )
            openweb_ui_websearch = _prompt_bool(
                "Enable _OPENWEB_UI_WEBSEARCH",
                default=False,
                correction_value=openweb_ui_websearch if correction_mode else None,
            )
        else:
            openweb_ui_websearch = False
            print(
                f"{_YELLOW}  WEB_SEARCH_MODE is 0, so _OPENWEB_UI_WEBSEARCH is forced to False.{_RESET}"
            )

        # --------------------------------------------------------------
        # Group 4: Service endpoints
        # --------------------------------------------------------------
        _print_setting_context(
            "Config_Internet_Env.py",
            "src/Configuration/Config_Internet_Env.py",
            "Enable OpenWebUI-compatible chat service (RAGChatService HTTP API).",
        )
        serve_openwebui_chat = _prompt_bool(
            "Enable SERVE_OPENWEBUI_CHAT",
            default=False,
            correction_value=serve_openwebui_chat if correction_mode else None,
        )
        if not serve_openwebui_chat:
            serve_in_memory_docs = False
            print(
                f"{_YELLOW}  SERVE_OPENWEBUI_CHAT is disabled, so SERVE_RAGCHATSERVICE_GROUNDED_DOCS is forced to 0.{_RESET}"
            )
        else:
            _print_setting_context(
                "Config_Internet_Env.py",
                "src/Configuration/Config_Internet_Env.py",
                "Enable in-memory docs HTTP token server for /marked (grounded documents) links.",
            )
            serve_in_memory_docs = _prompt_bool(
                "Enable SERVE_RAGCHATSERVICE_GROUNDED_DOCS",
                default=False,
                correction_value=serve_in_memory_docs if correction_mode else None,
            )

        _print_setting_context(
            "Config_Internet_Env.py",
            "src/Configuration/Config_Internet_Env.py",
            "RAGChat CLI: serve expiring HTML links on 127.0.0.1 using a configurable\n"
            "port (default 11436). Clicking opens the browser; nothing opens\n"
            "automatically. Other document formats keep file links. Independent of the\n"
            "OpenWebUI service.",
        )
        serve_ragchat_docs = _prompt_bool(
            "Enable SERVE_RAGCHAT_GROUNDED_DOCS",
            default=False,
            correction_value=serve_ragchat_docs if correction_mode else None,
        )

        _print_setting_context(
            "Config_RAGChat.py",
            "src/Configuration/Config_RAGChat.py",
            "Port for RAGChat CLI grounded-document links (_LOCAL_SERVE_DOCS.port). "
            "The listener always binds to 127.0.0.1, independently of RAGChatService.",
        )
        _print_port_forwarding_guidance(runtime_context, 11436)
        while True:
            ragchat_docs_port = _prompt_text(
                "Set _LOCAL_SERVE_DOCS.port",
                "11436",
                no_yn=True,
                correction_value=ragchat_docs_port if correction_mode else None,
            ).strip()
            if (
                ragchat_docs_port.isascii()
                and ragchat_docs_port.isdecimal()
                and 1 <= int(ragchat_docs_port) <= 65535
            ):
                ragchat_docs_port = str(int(ragchat_docs_port))
                break
            print(f"{_RED}  Enter a port number between 1 and 65535.{_RESET}")

        # --------------------------------------------------------------
        # Group 5: Debug and tracing
        # --------------------------------------------------------------
        print()
        print(
            f"{_ORANGE}⚠️  WARNING: Enabling RAG_LCC_NW_TRACE will produce a lot of noise.{_RESET}"
        )
        print(
            f"{_ORANGE}   Recommendation: Keep the default 'N' unless you want to trace network connections.{_RESET}"
        )
        _print_setting_context(
            "Config_Internet_Env.py",
            "src/Configuration/Config_Internet_Env.py",
            "Enable network-level socket tracing for debugging.",
        )
        network_tracer = _prompt_bool(
            "Enable RAG_LCC_NW_TRACE",
            default=False,
            correction_value=network_tracer if correction_mode else None,
        )

        print()
        print(f"{_CYAN}{'-' * w}{_RESET}")
        print(f"{_BOLD}{_TURQUOISE}  Review your selected runtime settings{_RESET}")
        print(f"{_CYAN}{'-' * w}{_RESET}")
        print(f"{_WHITE}  _ACTIVE_ENDPOINT:{_RESET} {endpoint}")
        print(
            f"{_WHITE}  {endpoint.upper()} HTTP BASE_URL:{_RESET} {mask_sensitive_data(endpoint_url)}"
        )
        print(
            f"{_WHITE}  {endpoint.upper()} TLS:{_RESET} {'enabled' if use_tls else 'disabled'}"
        )
        if use_tls:
            print(
                f"{_WHITE}  {endpoint.upper()} HTTPS BASE_URL:{_RESET} {mask_sensitive_data(https_endpoint_url)}"
            )
        print(
            f"{_WHITE}  {endpoint.upper()} certificate check:{_RESET} {'enabled' if cert_check else 'disabled'}"
        )
        print(
            f"{_WHITE}  {endpoint.upper()} API key:{_RESET} {'<set>' if endpoint_api_key else '<empty>'}"
        )
        print(f"{_WHITE}  HF_HUB_OFFLINE:{_RESET} {'1' if hf_hub_offline else '0'}")
        print(f"{_WHITE}  _HF_API_KEY:{_RESET} {'<set>' if hf_api_key else '<empty>'}")
        print(f"{_WHITE}  LICENSE_DOWNLOAD:{_RESET} {'1' if license_download else '0'}")
        print(f"{_WHITE}  WEB_SEARCH_MODE:{_RESET} {web_search_mode}")
        print(
            f"{_WHITE}  _OPENWEB_UI_WEBSEARCH:{_RESET} {'1' if openweb_ui_websearch else '0'}"
        )
        print(
            f"{_WHITE}  SERVE_OPENWEBUI_CHAT:{_RESET} {'1' if serve_openwebui_chat else '0'}"
        )
        print(
            f"{_WHITE}  SERVE_RAGCHATSERVICE_GROUNDED_DOCS:{_RESET} {'1' if serve_in_memory_docs else '0'}"
        )
        print(
            f"{_WHITE}  SERVE_RAGCHAT_GROUNDED_DOCS:{_RESET} {'1' if serve_ragchat_docs else '0'}"
        )
        print(f"{_WHITE}  _LOCAL_SERVE_DOCS.port:{_RESET} {ragchat_docs_port}")
        print(
            f"{_WHITE}  _MODELS.ragchatservice._RAGCHATSERVICE.HOST:{_RESET} {rag_chat_service_listener}"
        )
        print(
            f"{_WHITE}  _MODELS.ragchatservice._RAGCHATSERVICE.PORT:{_RESET} {rag_chat_service_listener_port}"
        )
        print(
            f"{_WHITE}  OpenWebUI BASE_URL:{_RESET} {mask_sensitive_data(openwebui_base_url)}"
        )
        print(
            f"{_WHITE}  _MODELS.ragchatservice._RAGCHATSERVICE.API_KEY:{_RESET} {'<set>' if openwebui_api_key else '<empty>'}"
        )
        print(f"{_WHITE}  RAG_LCC_NW_TRACE:{_RESET} {'1' if network_tracer else '0'}")
        print(f"{_CYAN}{'-' * w}{_RESET}")

        next_action = _prompt_choice(
            "Choose: 1=Continue, 2=Correct a value, 3=Start again",
            ["1", "2", "3"],
            "1",
            confirm_default=False,
        )
        if next_action == "1":
            break

        correction_mode = next_action == "2"
        if correction_mode:
            print(
                f"{_YELLOW}  Re-running — your previously entered values are shown for each setting.{_RESET}"
            )
        else:
            ca_bundle_path_entered = False
            print(
                f"{_YELLOW}  Re-running runtime configuration questions from scratch...{_RESET}"
            )

    connection_path = f"_MODELS.{endpoint}._{endpoint.upper()}.CONNECTION"
    updates = [
        {
            "conf": "Config_Models.py",
            "slot_name": "_ACTIVE_ENDPOINT",
            "value": _as_py_string(endpoint),
        },
        {
            "conf": "Config_Models.py",
            "slot_name": f"{connection_path}.USE_TLS",
            "value": str(use_tls),
        },
        {
            "conf": "Config_Models.py",
            "slot_name": f"{connection_path}.HTTP.BASE_URL",
            "value": _as_py_string(endpoint_url),
        },
        {
            "conf": "Config_Models.py",
            "slot_name": f"{connection_path}.HTTPS.CERT_CHECK",
            "value": str(cert_check),
        },
        {
            "conf": "Config_Models.py",
            "slot_name": f"{connection_path}.HTTPS.CA_BUNDLE_PATH",
            "value": _as_py_string(ca_bundle_path),
        },
        {
            "conf": "Config_Models.py",
            "slot_name": f"_MODELS.{endpoint}.{('_OLLAMA' if endpoint == 'ollama' else '_VLLM')}.API_KEY",
            "value": _as_py_string(endpoint_api_key),
        },
        {
            "conf": "Config_Internet_Env.py",
            "slot_name": 'os.environ["HF_HUB_OFFLINE"]',
            "value": _as_py_string("1" if hf_hub_offline else "0"),
        },
        {
            "conf": "Config_Models.py",
            "slot_name": "_HF_API_KEY",
            "value": _as_py_string(hf_api_key),
        },
        {
            "conf": "Config_Internet_Env.py",
            "slot_name": 'os.environ["LICENSE_DOWNLOAD"]',
            "value": _as_py_string("1" if license_download else "0"),
        },
        {
            "conf": "Config_Internet_Env.py",
            "slot_name": 'os.environ["WEB_SEARCH_MODE"]',
            "value": _as_py_string(web_search_mode),
        },
        {
            "conf": "Config_WebSearch.py",
            "slot_name": "_OPENWEB_UI_WEBSEARCH",
            "value": str(openweb_ui_websearch),
        },
        {
            "conf": "Config_Internet_Env.py",
            "slot_name": 'os.environ["SERVE_OPENWEBUI_CHAT"]',
            "value": _as_py_string("1" if serve_openwebui_chat else "0"),
        },
        {
            "conf": "Config_Internet_Env.py",
            "slot_name": 'os.environ["SERVE_RAGCHATSERVICE_GROUNDED_DOCS"]',
            "value": _as_py_string("1" if serve_in_memory_docs else "0"),
        },
        {
            "conf": "Config_Internet_Env.py",
            "slot_name": 'os.environ["SERVE_RAGCHAT_GROUNDED_DOCS"]',
            "value": _as_py_string("1" if serve_ragchat_docs else "0"),
        },
        {
            "conf": "Config_RAGChat.py",
            "slot_name": "_LOCAL_SERVE_DOCS.port",
            "value": ragchat_docs_port,
        },
        {
            "conf": "Config_Internet_Env.py",
            "slot_name": 'os.environ["RAG_LCC_NW_TRACE"]',
            "value": _as_py_string("1" if network_tracer else "0"),
        },
        {
            "conf": "Config_Models.py",
            "slot_name": "_MODELS.ragchatservice._RAGCHATSERVICE.HOST",
            "value": _as_py_string(rag_chat_service_listener),
        },
        {
            "conf": "Config_Models.py",
            "slot_name": "_MODELS.ragchatservice._RAGCHATSERVICE.PORT",
            "value": rag_chat_service_listener_port,
        },
        {
            "conf": "Config_Models.py",
            "slot_name": "_MODELS.openwebui._OPENWEBUI.BASE_URL",
            "value": _as_py_string(openwebui_base_url),
        },
        {
            "conf": "Config_Models.py",
            "slot_name": "_MODELS.ragchatservice._RAGCHATSERVICE.API_KEY",
            "value": _as_py_string(openwebui_api_key),
        },
    ]
    if use_tls:
        updates.insert(
            3,
            {
                "conf": "Config_Models.py",
                "slot_name": f"{connection_path}.HTTPS.BASE_URL",
                "value": _as_py_string(https_endpoint_url),
            },
        )

    _apply_config_updates(updates)

    if rag_chat_service_listener_port != "11435":
        print()
        print(
            f"{_BOLD}{_ORANGE}  ⚠️  Non-default listener port configured: {rag_chat_service_listener_port}{_RESET}"
        )
        if runtime_context == "docker":
            print(
                f"{_ORANGE}  Container mode: check forwarding for port {rag_chat_service_listener_port}; default forwardPorts are [11435, 11436].{_RESET}"
            )
            print(f"{_DIM}  Required actions in Docker/Dev Container mode:{_RESET}")
            print(
                f"{_DIM}    • Immediate use: forward port {rag_chat_service_listener_port} manually in the VS Code Ports panel.{_RESET}"
            )
            print(
                f'{_DIM}    • Persistent setup: add {rag_chat_service_listener_port} to .devcontainer/devcontainer.json -> "forwardPorts".{_RESET}'
            )
            print(
                f"{_DIM}    • Apply the devcontainer change by recreating/rebuilding the container (plain restart is usually not enough).{_RESET}"
            )
        else:
            print(
                f"{_ORANGE}  Host mode: update OpenWebUI and client URLs to use port {rag_chat_service_listener_port}.{_RESET}"
            )
        print()

    if (
        runtime_context == "docker"
        and serve_ragchat_docs
        and ragchat_docs_port != "11436"
    ):
        print(
            f"{_ORANGE}  RAGChat CLI documents use port {_TURQUOISE}{ragchat_docs_port}{_ORANGE}. "
            "Update forwardPorts and portsAttributes in .devcontainer/devcontainer.json "
            f"and rebuild the container, or forward the same local port in the VS Code Ports panel.{_RESET}"
        )

    print()
    print(f"{_CYAN}{'-' * w}{_RESET}")
    print(f"{_BOLD}{_WHITE}  Values written to config{_RESET}")
    print(f"{_CYAN}{'-' * w}{_RESET}")
    for _u in updates:
        _conf = _u.get("conf", "")
        _key = _u.get("slot_name", "")
        _val = _u.get("value", "")
        _display = (
            "<redacted>" if _SECRET_FIELD_RE.search(_key) else mask_sensitive_data(_val)
        )
        print(f"{_DIM}    {_conf:<30}  {_key:<45}  = {_display}{_RESET}")
    print(f"{_CYAN}{'-' * w}{_RESET}")
    _write_setup_log(
        "runtime_questions_applied",
        active_endpoint=endpoint,
        endpoint_base_url=mask_sensitive_data(endpoint_url),
        endpoint_api_key_set=bool(endpoint_api_key),
        hf_api_key_set=bool(hf_api_key),
        hf_hub_offline=hf_hub_offline,
        license_download=license_download,
        web_search_mode=web_search_mode,
        openweb_ui_websearch=openweb_ui_websearch,
        serve_openwebui_chat=serve_openwebui_chat,
        serve_in_memory_docs_http=serve_in_memory_docs,
        serve_ragchat_docs_http=serve_ragchat_docs,
        ragchat_docs_port=ragchat_docs_port,
        rag_lcc_nw_trace=network_tracer,
        openwebui_api_host=rag_chat_service_listener,
        openwebui_api_port=rag_chat_service_listener_port,
        openwebui_base_url=openwebui_base_url,
        openwebui_api_key_set=bool(openwebui_api_key),
    )
    print(f"{_GREEN}  ✔  Runtime settings updated from setup answers.{_RESET}")


# ---------------------------------------------------------------------------
# Identity and consent recording
# ---------------------------------------------------------------------------


def _capture_identity(require_confirmation: bool = False) -> dict[str, Any]:
    """Capture accepting identity, optionally requiring explicit re-confirmation."""
    global _identity_cache

    if _identity_cache is not None and not require_confirmation:
        return _identity_cache

    if _identity_cache is not None and require_confirmation:
        cached = _identity_cache
        accepted_by = (
            str(cached.get("accepted_by", "unknown-user")).strip() or "unknown-user"
        )
        source = str(cached.get("accepted_by_source", "os")).strip() or "os"
        print(f"  Detected identity: {accepted_by}  (source: {source})")
        override = input(
            f"{_ORANGE}  Press Enter to approve this identity, or type your email/ID to override: {_RESET}"
        ).strip()

        if override:
            accepted_by = override
            source = "interactive"

        host = (socket.gethostname() or "").strip() or "unknown-host"
        _identity_cache = {
            "accepted_by": accepted_by,
            "accepted_by_source": source,
            "accepted_by_verified": False,
            "host": host,
            "pid": os.getpid(),
        }
        return _identity_cache

    git_user: str | None = None

    try:
        git_user = (
            subprocess.check_output(
                ["git", "config", "user.email"],
                stderr=subprocess.DEVNULL,
            )
            .decode()
            .strip()
        ) or None
    except Exception:
        pass

    try:
        os_user = getpass.getuser()
    except Exception:
        os_user = os.getenv("USER") or os.getenv("USERNAME") or "unknown-user"

    accepted_by = (git_user or os_user or "").strip()
    source = "git" if git_user else "os"

    if not accepted_by:
        accepted_by = "unknown-user"
        source = "os"

    print(f"  Detected identity: {accepted_by}  (source: {source})")
    override = input(
        f"{_ORANGE}  Press Enter to accept as-is, or type your email/ID to override: {_RESET}"
    ).strip()

    if override:
        accepted_by = override
        source = "interactive"

    accepted_by = (accepted_by or "").strip() or "unknown-user"
    source = (source or "").strip() or "os"
    host = (socket.gethostname() or "").strip() or "unknown-host"

    _identity_cache = {
        "accepted_by": accepted_by,
        "accepted_by_source": source,
        "accepted_by_verified": False,
        "host": host,
        "pid": os.getpid(),
    }

    return _identity_cache


def _record_apt_consent(
    pkg_key: str,
    info: _AptPackageInfo,
    text: str,
    license_url: str,
    version: str,
    identity: dict[str, Any],
    now: str,
    install_exit_code: int,
    installer: str = "apt-get",
) -> None:
    """Write license copy, license_meta.json and install_meta.json."""
    lic_dir: Path = info["license_dir"]
    consent_dir: Path = info["consent_dir"]
    apt_name: str = info["apt_name"]

    lic_path = lic_dir / "LICENSE.txt"
    lic_meta_path = lic_dir / "license_meta.json"
    consent_path = consent_dir / "install_meta.json"

    lic_hash = _compute_hash(text)

    lic_dir.mkdir(parents=True, exist_ok=True)
    lic_path.write_text(text, encoding="utf-8")

    lic_meta: dict[str, Any] = {
        "component": apt_name,
        "component_key": pkg_key,
        "version": version,
        "license_url": license_url,
        "license_hash_text_canonical_sha256": lic_hash,
        **identity,
        "accepted_at": now,
        "consent": True,
    }

    with lic_meta_path.open("w", encoding="utf-8") as fh:
        json.dump(lic_meta, fh, indent=2, ensure_ascii=False)

    consent_dir.mkdir(parents=True, exist_ok=True)

    install_meta: dict[str, Any] = {
        "component": apt_name,
        "component_key": pkg_key,
        "version": version,
        "installer": installer,
        "installer_exit_code": install_exit_code,
        "installed": install_exit_code == 0,
        **identity,
        "accepted_at": now,
        "consent": True,
    }

    with consent_path.open("w", encoding="utf-8") as fh:
        json.dump(install_meta, fh, indent=2, ensure_ascii=False)

    print(
        f"{_GREEN}  ✔  Consent recorded: {consent_path.relative_to(_PROJECT_ROOT)}{_RESET}"
    )


def _record_python_requirements_consent(identity: dict[str, Any]) -> None:
    """Persist explicit consent for Python requirements/license review."""
    global _python_requirements_consent

    accepted_at = _utc_now()
    requirements_rel = str(_REQUIREMENTS.relative_to(_PROJECT_ROOT))
    requirements_sha256 = (
        _file_sha256(_REQUIREMENTS) if _REQUIREMENTS.exists() else "missing"
    )

    payload: dict[str, Any] = {
        "step": "python_requirements_license_consent",
        "requirements_file": requirements_rel,
        "requirements_file_sha256": requirements_sha256,
        "consent": True,
        "accepted_at": accepted_at,
        **identity,
    }

    _CONSENTS_DIR.mkdir(parents=True, exist_ok=True)
    with _PY_REQ_CONSENT_PATH.open("w", encoding="utf-8") as fh:
        json.dump(payload, fh, indent=2, ensure_ascii=False)

    _python_requirements_consent = payload
    print(
        f"{_GREEN}  ✔  Consent recorded: {_PY_REQ_CONSENT_PATH.relative_to(_PROJECT_ROOT)}{_RESET}"
    )
    _write_setup_log(
        "python_requirements_consent_recorded",
        consent_path=str(_PY_REQ_CONSENT_PATH),
        accepted_by=identity.get("accepted_by", "unknown-user"),
    )


def _enrich_pip_install_meta_with_consent() -> None:
    """Merge recorded consent/identity into pip_install_meta.json when available."""
    if _python_requirements_consent is None:
        return
    if not _PIP_INSTALL_META_PATH.exists():
        return

    try:
        with _PIP_INSTALL_META_PATH.open("r", encoding="utf-8") as fh:
            data = json.load(fh)
    except (OSError, json.JSONDecodeError):
        return

    if not isinstance(data, dict):
        return

    data_dict = cast(dict[str, Any], data)

    data_dict["consent"] = True
    data_dict["accepted_at"] = _python_requirements_consent.get(
        "accepted_at", _utc_now()
    )
    data_dict["accepted_by"] = _python_requirements_consent.get(
        "accepted_by", "unknown-user"
    )
    data_dict["accepted_by_source"] = _python_requirements_consent.get(
        "accepted_by_source", "os"
    )
    data_dict["accepted_by_verified"] = _python_requirements_consent.get(
        "accepted_by_verified", False
    )
    data_dict["host"] = _python_requirements_consent.get(
        "host", socket.gethostname() or "unknown-host"
    )
    data_dict["requirements_consent_source"] = "Setup.py"

    try:
        with _PIP_INSTALL_META_PATH.open("w", encoding="utf-8") as fh:
            json.dump(data_dict, fh, indent=2, ensure_ascii=False)
        _write_setup_log(
            "pip_install_meta_enriched",
            meta_path=str(_PIP_INSTALL_META_PATH),
        )
    except OSError:
        return


# ---------------------------------------------------------------------------
# License viewer
# ---------------------------------------------------------------------------


def _collect_license_text() -> str:
    """Return the contents of 3rdPartyLicenses/Licenses.txt."""
    licenses_file = _LICENSE_DIR / "Licenses.txt"

    if not licenses_file.exists():
        return "(3rdPartyLicenses/Licenses.txt not found.)"

    try:
        return licenses_file.read_text(encoding="utf-8", errors="replace")
    except OSError as exc:
        return f"(Could not read Licenses.txt: {exc})"


_END_OF_LICENSE = (
    "\n\n" + "-" * 70 + "\n" "  >>>>>  End of license  <<<<<\n" + "-" * 70 + "\n"
)


def _page_text(text: str, *, end_marker: bool = False) -> None:
    """Display text using more (Windows), less (Unix), or a fallback terminal pager."""
    if end_marker:
        text = text + _END_OF_LICENSE

    if os.name == "nt":
        # `more` is a built-in cmd console pager — handles paging natively on Windows.
        # Set code page to UTF-8 (65001) before piping to `more` to avoid garbled output.
        try:
            subprocess.run(
                "chcp 65001 >nul & more",
                input=text,
                text=True,
                shell=True,
                encoding="utf-8",
            )
            # Drain any keystroke `more` left in the input buffer.
            try:
                import msvcrt  # type: ignore[import]

                while msvcrt.kbhit():
                    msvcrt.getch()
            except Exception:
                pass
            return
        except Exception:
            pass  # Fall through to terminal pager.

    if shutil.which("less"):
        env = {**os.environ, "LESS": "FRX"}
        try:
            subprocess.run(["less", "-"], input=text, text=True, env=env)
            return
        except OSError:
            pass

    try:
        rows = max(5, min(shutil.get_terminal_size().lines - 2, 40))
    except Exception:
        rows = 20

    lines = text.splitlines()
    idx = 0

    while idx < len(lines):
        print("\n".join(lines[idx : idx + rows]))
        idx += rows

        if idx < len(lines):
            sys.stdout.write("\r\n")  # ensure column 0 if last line wrapped
            sys.stdout.flush()
            try:
                key = (
                    input(f"{_ORANGE}[Enter] next page  [q] quit view: {_RESET}")
                    .strip()
                    .lower()
                )
            except EOFError:
                break
            if key == "q":
                break


def _get_editor_command() -> list[str]:
    """Return platform-appropriate editor command for opening files."""
    if _is_windows():
        # On Windows, try notepad.exe
        return ["notepad.exe"]
    else:
        # On Unix, prefer VISUAL, then EDITOR, then fallback to nano/vi
        editor = os.environ.get("VISUAL") or os.environ.get("EDITOR")
        if editor:
            return [editor]
        # Try common editors in order of preference
        for candidate in ("nano", "vi", "vim"):
            if shutil.which(candidate):
                return [candidate]
        return ["vi"]  # Last resort fallback


def _open_file_in_editor(file_path: Path) -> None:
    """Open a file in the platform-appropriate editor."""
    editor_cmd = _get_editor_command()
    try:
        subprocess.run(editor_cmd + [str(file_path)])
    except Exception as exc:
        print(f"{_RED}  ✖  Could not open editor: {exc}{_RESET}")
        print(f"{_YELLOW}  Showing file content instead:{_RESET}")
        try:
            content = file_path.read_text(encoding="utf-8", errors="replace")
            _page_text(content)
        except OSError as read_exc:
            print(f"{_RED}  ✖  Could not read file: {read_exc}{_RESET}")


def _collect_config_files() -> list[tuple[str, str, Path]]:
    """Return the configuration files previously offered for review.

    Criticality is either 'critical' or empty string.
    """
    config_dir = _PROJECT_ROOT / "src" / "Configuration"
    critical_configs = {
        "Config_Models.py",
        "Config_Banned_Detection.py",
        "Config_Banned_Content.py",
        "Config_Banned_Prompts.py",
        "Config_Load_Retrievers.py",
        "Config_Load_Chunkers.py",
        "Config_WebSearch.py",
        "Config_Internet_Env.py",
    }
    files = [config_dir / name for name in sorted(critical_configs)]
    missing = [str(path) for path in files if not path.is_file()]
    if missing:
        raise FileNotFoundError(
            "Required configuration files not found: " + ", ".join(missing)
        )
    return [(path.name, "critical", path) for path in files]


def _display_config_files_table(files: list[tuple[str, str, Path]]) -> None:
    """Display installed configuration files in a styled table format."""
    w = 70

    print()
    print(f"{_CYAN}{'-' * w}{_RESET}")
    print(f"{_BOLD}{_WHITE}  Configuration Files Review{_RESET}")
    print(f"{_CYAN}{'-' * w}{_RESET}")
    print()
    print(f"{_DIM}  Review the following installed configuration files:{_RESET}")
    print()

    # Display table header
    print(f"  {'#':<5}{'Filename':<35}{'Status':<15}")
    print(f"  {'-'*5}{'-'*35}{'-'*15}")

    # Display files
    for idx, (filename, criticality, _) in enumerate(files, start=1):
        status_display = f"({criticality})" if criticality else ""
        print(f"  [{idx}] {filename:<33}{status_display:<15}")

    print()
    print(f"{_CYAN}{'-' * w}{_RESET}")


def _review_config_files_interactive(files: list[tuple[str, str, Path]]) -> bool:
    """Interactive review of installed configs with pager/editor options.

    Returns True if the user approves continuing setup.
    """
    w = 70

    _display_config_files_table(files)

    print()
    print(f"{_WHITE}  Review files now?{_RESET}")
    print()
    print(f"{_DIM}    y = open in pager (less){_RESET}")
    print(f"{_DIM}    e = open in editor{_RESET}")
    print(f"{_DIM}    a = show all sequentially{_RESET}")
    print(f"{_DIM}    s = skip review{_RESET}")
    print()

    while True:
        choice = input(f"{_ORANGE}  Your choice [y/e/a/s]: {_RESET}").strip().lower()

        if choice == "s":
            print(f"{_DIM}  Skipping file review.{_RESET}")
            break
        elif choice == "y":
            # Open in pager
            print(f"{_DIM}  Opening files in pager...{_RESET}")
            for filename, _, path in files:
                print(f"\n{_CYAN}{'-' * w}{_RESET}")
                print(f"{_BOLD}{_WHITE}  File: {filename}{_RESET}")
                print(f"{_CYAN}{'-' * w}{_RESET}")
                try:
                    content = path.read_text(encoding="utf-8", errors="replace")
                    _page_text(content)
                except OSError as exc:
                    print(f"{_RED}  ✖  Could not read {filename}: {exc}{_RESET}")
            break
        elif choice == "e":
            # Open in editor
            print(f"{_DIM}  Opening files in editor...{_RESET}")
            for filename, _, path in files:
                print(f"\n{_WHITE}  Opening: {filename}{_RESET}")
                _open_file_in_editor(path)
            break
        elif choice == "a":
            # Show all sequentially without pager
            for filename, _, path in files:
                print(f"\n{_CYAN}{'-' * w}{_RESET}")
                print(f"{_BOLD}{_WHITE}  File: {filename}{_RESET}")
                print(f"{_CYAN}{'-' * w}{_RESET}")
                try:
                    content = path.read_text(encoding="utf-8", errors="replace")
                    print(content)
                except OSError as exc:
                    print(f"{_RED}  ✖  Could not read {filename}: {exc}{_RESET}")

                print()
                cont = (
                    input(
                        f"{_ORANGE}  Press Enter to continue to next file, or 'q' to stop: {_RESET}"
                    )
                    .strip()
                    .lower()
                )
                if cont == "q":
                    break
            break
        else:
            print(f"{_YELLOW}  Please choose y, e, a, or s.{_RESET}")

    # Final confirmation
    print()
    print(f"{_CYAN}{'-' * w}{_RESET}")
    print(f"{_BOLD}{_WHITE}  Configuration Files Review Complete{_RESET}")
    print(f"{_CYAN}{'-' * w}{_RESET}")
    print()

    return _confirm("I have reviewed the configuration files and wish to continue")


def _show_licenses_pager() -> bool:
    """Display bundled Python third-party license summary before pip install."""
    w = 70

    print()
    _print_next_action_block(
        "Next action",
        [
            ("Step", "Review bundled Python dependency license information"),
            ("Then", "Explicit consent is required before pip install"),
        ],
    )
    print()
    print(f"{_CYAN}{_BOLD}{'-' * w}{_RESET}")
    print(f"{_BOLD}{_WHITE}  Third-party Python dependency licenses{_RESET}")
    print(f"{_DIM}  File: 3rdPartyLicenses/Licenses.txt{_RESET}")
    print(f"{_CYAN}{'-' * w}{_RESET}")
    print(
        f"{_DIM}  Please review the bundled license information before proceeding.{_RESET}"
    )
    print(f"{_DIM}  Press q to close the viewer and continue.{_RESET}")
    print()
    input(f"{_ORANGE}  Press Enter to open the license viewer...{_RESET}")

    text = _collect_license_text()
    _page_text(text, end_marker=True)

    req_path = _REQUIREMENTS.resolve()

    print()
    print(f"{_DIM}  The Python dependencies will be installed from:{_RESET}")
    print(f"{_WHITE}  {req_path}{_RESET}")
    print()
    print(
        f"{_DIM}  The included license evidence should correspond to the pinned versions{_RESET}"
    )
    print(f"{_DIM}  in that requirements file and the signed release manifest.{_RESET}")
    print()

    if _confirm(
        "I have read the license information and agree to continue with installation"
    ):
        identity = _capture_identity(require_confirmation=True)
        _record_python_requirements_consent(identity)
        return True

    print(
        f"{_YELLOW}  Installation declined — setup aborted by user consent decision.{_RESET}"
    )
    return False


# ---------------------------------------------------------------------------
# apt-get version and license-fetch helpers
# ---------------------------------------------------------------------------


def _apt_candidate_version(apt_name: str) -> str | None:
    """Return the apt candidate version via apt-cache policy, or None."""
    try:
        result = subprocess.run(
            ["apt-cache", "policy", apt_name],
            capture_output=True,
            text=True,
        )
        for line in result.stdout.splitlines():
            stripped = line.strip()
            if stripped.startswith("Candidate:"):
                ver = stripped.split(":", 1)[1].strip()
                return ver if ver and ver != "(none)" else None
    except Exception:
        pass
    return None


def _apt_base_version(apt_version: str) -> str:
    """Extract MAJOR.MINOR.PATCH from any version string.

    Handles Debian-style suffixes ('5.5.0-1+b1' → '5.5.0') and
    Windows/winget date suffixes ('5.4.0.20240606' → '5.4.0').
    """
    m = re.match(r"^(\d+\.\d+(?:\.\d+)?)", apt_version)
    return m.group(1) if m else apt_version


def _fetch_url(url: str) -> str | None:
    """Fetch URL text via urllib.  Returns None and prints an error on failure."""
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "RAG-LCC/setup"})
        with urllib.request.urlopen(req, timeout=30) as resp:
            return resp.read().decode("utf-8", errors="replace")
    except Exception as exc:
        print(f"{_RED}  ✖  Could not fetch {url}: {exc}{_RESET}")
        return None


def _check_tesseract_accessible() -> None:
    """Warn (without aborting) when tesseract is not yet reachable after installation."""
    found: str | None = os.environ.get("TESSERACT_PATH") or shutil.which("tesseract")
    if not found and _is_windows():
        for candidate in (
            Path(os.environ.get("ProgramFiles", r"C:\Program Files"))
            / "Tesseract-OCR"
            / "tesseract.exe",
            Path(os.environ.get("LOCALAPPDATA", ""))
            / "Programs"
            / "Tesseract-OCR"
            / "tesseract.exe",
        ):
            if candidate.is_file():
                found = str(candidate)
                break

    if found:
        print(f"{_GREEN}  ✔  Tesseract is accessible: {found}{_RESET}")
        return

    print()
    print(
        f"{_YELLOW}  ⚠  Tesseract is not yet reachable in this shell session.{_RESET}"
    )
    if _is_windows():
        print(
            f"{_YELLOW}     Tesseract OCR is not installed or not found on PATH.{_RESET}"
        )
        print(
            f"{_YELLOW}     Install it from: https://github.com/UB-Mannheim/tesseract/wiki{_RESET}"
        )
        print(f"{_YELLOW}     After installation, either:{_RESET}")
        print(
            f"{_YELLOW}       - Add the Tesseract install folder to your PATH, or{_RESET}"
        )
        print(
            f"{_YELLOW}       - Set TESSERACT_PATH in Configuration/Config_Internet_Env.py{_RESET}"
        )
        print(f"{_YELLOW}         to the full path of tesseract.exe{_RESET}")
    else:
        print(f"{_YELLOW}     Tesseract executable path is not configured.{_RESET}")
        print(
            f"{_YELLOW}     Set TESSERACT_PATH in Configuration/Config_Internet_Env.py{_RESET}"
        )
        print(
            f"{_YELLOW}     to the full path of the tesseract binary or make sure the PATH resolves it.{_RESET}"
        )
    print(
        f"{_YELLOW}     Setup will continue — OCR features will fail at runtime until this is resolved.{_RESET}"
    )
    print()


def _is_windows() -> bool:
    return sys.platform == "win32"


def _tesseract_installed_version() -> str | None:
    """Return the installed Tesseract version string via `tesseract --version`, or None."""
    try:
        result = subprocess.run(
            ["tesseract", "--version"],
            capture_output=True,
            text=True,
        )
        if result.returncode == 0:
            m = re.search(
                r"tesseract\s+(\d+\.\d+(?:\.\d+)*)",
                result.stdout + result.stderr,
                re.IGNORECASE,
            )
            if m:
                return m.group(1)
    except Exception:
        pass
    return None


def _winget_candidate_version(winget_id: str) -> str | None:
    """Return the winget candidate version for a package ID, or None."""
    try:
        result = subprocess.run(
            ["winget", "show", "--id", winget_id, "--exact"],
            capture_output=True,
            text=True,
        )
        for line in result.stdout.splitlines():
            stripped = line.strip()
            if stripped.lower().startswith("version:"):
                ver = stripped.split(":", 1)[1].strip()
                return ver if ver else None
    except Exception:
        pass
    return None


# ---------------------------------------------------------------------------
# Step 1: apt packages
# ---------------------------------------------------------------------------


def _install_apt_packages() -> None:
    """Step 1: fetch per-package licenses by version, get consent, run apt-get."""
    step = 1
    w = 70

    print()
    print(f"{_CYAN}{'-' * w}{_RESET}")
    print(
        f"{_BOLD}{_WHITE}  Step {step}/{_TOTAL_STEPS}  ·  Install system packages{_RESET}"
    )

    apt_names = [info["apt_name"] for info in _APT_PACKAGES.values()]

    print(f"{_DIM}  Packages: {', '.join(apt_names)}{_RESET}")
    _installer_label = "winget" if _is_windows() else "apt-get"
    print(
        f"{_DIM}  Purpose : Install OCR engine via {_installer_label}; license fetched for the candidate version.{_RESET}"
    )
    print(f"{_CYAN}{'-' * w}{_RESET}")
    print()
    print(f"{_DIM}  Compliance note:{_RESET}")
    print(
        f"{_DIM}  The Python package 'pytesseract' is a wrapper for the Tesseract OCR engine.{_RESET}"
    )
    print(
        f"{_DIM}  If installed from requirements_final.txt, it is part of the pinned Python{_RESET}"
    )
    print(
        f"{_DIM}  dependency set and covered by the signed pip-licenses evidence.{_RESET}"
    )
    print()
    print(
        f"{_DIM}  The native 'tesseract-ocr' engine is an external system package. RAG-LCC{_RESET}"
    )
    print(
        f"{_DIM}  does not bundle it in the signed release manifest when installed via a{_RESET}"
    )
    print(
        f"{_DIM}  system package manager. Setup displays the license, asks for consent, and{_RESET}"
    )
    print(
        f"{_DIM}  records the installed package version and metadata in the runtime install log.{_RESET}"
    )
    print()
    print(f"{_DIM}  Determining package versions...{_RESET}")

    pkg_versions: dict[str, str] = {}
    pkg_urls: dict[str, str] = {}
    pkg_already_installed: dict[str, bool] = {}

    for pkg_key, info in _APT_PACKAGES.items():
        apt_name = info["apt_name"]

        if _is_windows():
            apt_ver = _tesseract_installed_version()
            if apt_ver is not None:
                pkg_already_installed[pkg_key] = True
            else:
                winget_id = info.get("winget_id", "")
                apt_ver = _winget_candidate_version(winget_id) if winget_id else None
                pkg_already_installed[pkg_key] = False

            if apt_ver is None:
                print(
                    f"{_RED}  ✖  Could not determine version for '{apt_name}'.{_RESET}"
                )
                print(
                    f"{_YELLOW}     Tesseract is not installed and winget returned no version.{_RESET}"
                )
                print(
                    f"{_YELLOW}     Install Tesseract manually, then re-run setup:{_RESET}"
                )
                print(
                    f"{_WHITE}     https://github.com/UB-Mannheim/tesseract/wiki{_RESET}"
                )
                sys.exit(1)
        else:
            apt_ver = _apt_candidate_version(apt_name)
            pkg_already_installed[pkg_key] = False

            if apt_ver is None:
                print(
                    f"{_RED}  ✖  Could not determine candidate version for '{apt_name}'.{_RESET}"
                )
                print(
                    f"{_RED}     Run 'apt-get update' and retry, or check your apt sources.{_RESET}"
                )
                sys.exit(1)

        base_ver = _apt_base_version(apt_ver)
        pkg_versions[pkg_key] = apt_ver
        pkg_urls[pkg_key] = info["license_url_template"].format(version=base_ver)

        print(f"  {apt_name}: {apt_ver}  →  {pkg_urls[pkg_key]}")

    print()

    # -- fetch all licenses before showing any consent prompts -------------
    print(f"{_DIM}  Fetching license files...{_RESET}")

    fetched: dict[str, str] = {}

    for pkg_key, url in pkg_urls.items():
        apt_name = _APT_PACKAGES[pkg_key]["apt_name"]
        text = _fetch_url(url)

        if text is None:
            print(
                f"{_RED}  Cannot continue without the license for '{apt_name}'"
                f" — aborting setup.{_RESET}"
            )
            sys.exit(1)

        fetched[pkg_key] = text
        print(
            f"{_GREEN}  ✔  License fetched for {apt_name} ({len(text)} chars).{_RESET}"
        )

    print()

    # -- show each license and collect acceptance --------------------------
    print(f"{_DIM}  Please review each package license before installation.{_RESET}")
    print()

    accepted: dict[str, str] = {}

    for pkg_key, info in _APT_PACKAGES.items():
        apt_name = info["apt_name"]
        apt_ver = pkg_versions[pkg_key]
        url = pkg_urls[pkg_key]
        text = fetched[pkg_key]

        print(f"{_BOLD}{_WHITE}  License: {apt_name}  {apt_ver}{_RESET}")
        print(f"{_DIM}  URL    : {url}{_RESET}")
        _print_next_action_block(
            "Next action",
            [
                ("Package", f"{apt_name} {apt_ver}"),
                ("Step", "Open license viewer"),
                ("Then", "Explicit consent required before installation continues"),
            ],
        )
        print()
        input(
            f"{_ORANGE}  Press Enter to open the license viewer for '{apt_name}'...{_RESET}"
        )

        _page_text(text, end_marker=True)

        print()

        if not _confirm(
            f"I have read the {apt_name} {apt_ver} license and agree to continue with installation"
        ):
            print(
                f"{_YELLOW}  Installation for '{apt_name}' declined — setup aborted by user consent decision.{_RESET}"
            )
            sys.exit(1)

        accepted[pkg_key] = text
        print()

    identity = _capture_identity()
    print()

    now = _utc_now()

    if _is_windows():
        # -- Windows: use winget, or record pre-installed -----------------
        for pkg_key, info in _APT_PACKAGES.items():
            apt_name = info["apt_name"]
            winget_id = info.get("winget_id", "")

            if pkg_already_installed[pkg_key]:
                print(
                    f"{_DIM}  {apt_name} is already installed; skipping package install.{_RESET}"
                )
                install_exit_code = 0
                installer = "pre-installed"
            elif winget_id and shutil.which("winget"):
                print(f"{_DIM}  Installing {apt_name} via winget...{_RESET}")
                install_cmd = [
                    "winget",
                    "install",
                    "--id",
                    winget_id,
                    "--exact",
                    "--silent",
                    "--accept-package-agreements",
                    "--accept-source-agreements",
                ]
                _run_result = subprocess.run(install_cmd)
                # Normalize to unsigned 32-bit so HRESULT codes match regardless of
                # how Python/Windows represents the sign.
                # 0x8A150011 = APPINSTALLER_CLI_ERROR_PACKAGE_ALREADY_INSTALLED
                # 0x8A15002B = APPINSTALLER_CLI_ERROR_UPDATE_NOT_APPLICABLE
                _rc_u32 = _run_result.returncode & 0xFFFFFFFF
                install_exit_code = (
                    0
                    if _rc_u32 in (0x00000000, 0x8A150011, 0x8A15002B)
                    else _run_result.returncode
                )
                installer = "winget"
                if install_exit_code != 0:
                    print()
                    print(
                        f"{_RED}  ✖  winget install failed with exit code {_run_result.returncode}.{_RESET}"
                    )
                    print(
                        f"{_RED}     Aborting setup to avoid a partially configured environment.{_RESET}"
                    )
                    sys.exit(_run_result.returncode)
            else:
                print(
                    f"{_RED}  ✖  winget is not available and '{apt_name}' is not installed.{_RESET}"
                )
                print(
                    f"{_YELLOW}     Install Tesseract manually, then re-run setup:{_RESET}"
                )
                print(
                    f"{_WHITE}     https://github.com/UB-Mannheim/tesseract/wiki{_RESET}"
                )
                sys.exit(1)

            _record_apt_consent(
                pkg_key=pkg_key,
                info=info,
                text=accepted[pkg_key],
                license_url=pkg_urls[pkg_key],
                version=pkg_versions[pkg_key],
                identity=identity,
                now=now,
                install_exit_code=install_exit_code,
                installer=installer,
            )
    else:
        # -- Linux: use apt-get -------------------------------------------
        print(f"{_DIM}  Updating apt package index...{_RESET}")
        _run_required_command(["sudo", "apt-get", "update"], "apt-get update")

        pinned = [
            f"{info['apt_name']}={pkg_versions[k]}" for k, info in _APT_PACKAGES.items()
        ]
        print(f"{_DIM}  Installing system packages (pinned versions)...{_RESET}")
        install_cmd = [
            "sudo",
            "apt-get",
            "install",
            "-y",
            "--no-install-recommends",
        ] + pinned
        result = subprocess.run(install_cmd)

        if result.returncode != 0:
            print()
            print(
                f"{_RED}  ✖  apt-get install failed with exit code {result.returncode}.{_RESET}"
            )
            print(
                f"{_RED}     Aborting setup to avoid a partially configured environment.{_RESET}"
            )
            sys.exit(result.returncode)

        for pkg_key, info in _APT_PACKAGES.items():
            _record_apt_consent(
                pkg_key=pkg_key,
                info=info,
                text=accepted[pkg_key],
                license_url=pkg_urls[pkg_key],
                version=pkg_versions[pkg_key],
                identity=identity,
                now=now,
                install_exit_code=result.returncode,
            )

    print(f"\n{_GREEN}  ✔  Step {step} completed successfully.{_RESET}")
    _check_tesseract_accessible()


# ---------------------------------------------------------------------------
# Script runner for existing helper scripts
# ---------------------------------------------------------------------------


def _step_header(step: int, label: str, script: str, description: str) -> None:
    w = 70

    print()
    print(f"{_CYAN}{'-' * w}{_RESET}")
    print(f"{_BOLD}{_WHITE}  Step {step}/{_TOTAL_STEPS}  ·  {label}{_RESET}")
    print(f"{_DIM}  Script : src/Scripts/{script}{_RESET}")
    print(f"{_DIM}  Purpose: {description}{_RESET}")
    print(f"{_CYAN}{'-' * w}{_RESET}")
    print()


def _step_ok(step: int) -> None:
    print(f"\n{_GREEN}  ✔  Step {step} completed successfully.{_RESET}")


def _run_step(
    step: int,
    label: str,
    script: str,
    description: str,
    extra_argv: list[str] | None = None,
    required: bool = True,
) -> None:
    """Execute script relative to src/Scripts using runpy."""
    script_file = _SCRIPTS_DIR / script

    if not script_file.exists():
        print(f"{_RED}  ✖  Required script not found: {script_file}{_RESET}")
        if required:
            sys.exit(1)
        return

    script_path = str(script_file)
    argv_backup = sys.argv[:]
    sys.argv = [script_path] + (extra_argv or [])
    _write_setup_log(
        "step_started",
        step=step,
        label=label,
        script=script,
        required=required,
        extra_argv=extra_argv or [],
    )

    _step_header(step, label, script, description)

    try:
        runpy.run_path(script_path, run_name="__main__")
        _step_ok(step)
        _write_setup_log(
            "step_completed",
            step=step,
            label=label,
            script=script,
            exit_code=0,
        )

    except SystemExit as exc:
        code = exc.code if exc.code is not None else 0

        if code == 0:
            _step_ok(step)
            _write_setup_log(
                "step_completed",
                step=step,
                label=label,
                script=script,
                exit_code=0,
            )
        else:
            if required:
                _write_setup_log(
                    "step_failed",
                    step=step,
                    label=label,
                    script=script,
                    exit_code=code,
                    required=True,
                )
                print()
                print(f"{_RED}  ✖  Step {step} failed with exit code {code}.{_RESET}")
                print(f"{_RED}     Aborting setup.{_RESET}")
                sys.exit(code)

            _write_setup_log(
                "step_failed",
                step=step,
                label=label,
                script=script,
                exit_code=code,
                required=False,
            )
            print()
            print(
                f"{_YELLOW}  ⚠  Step {step} finished with exit code {code} — moving on.{_RESET}"
            )

    finally:
        sys.argv = argv_backup


# ---------------------------------------------------------------------------
# Post-setup notices
# ---------------------------------------------------------------------------


def _print_gpu_notice(w: int = 70) -> None:
    """Print a hardware-specific GPU support reminder after all steps complete."""
    print(f"{_CYAN}{'-' * w}{_RESET}")
    print(
        f"{_BOLD}{_WHITE}  GPU / hardware acceleration — manual step required{_RESET}"
    )
    print(
        f"{_DIM}  The requirements file installs the CPU-only build of PyTorch by default.{_RESET}"
    )
    print(
        f"{_DIM}  To enable GPU acceleration, reinstall PyTorch for your hardware after setup:{_RESET}"
    )
    print()
    print(f"{_CYAN}{'-' * w}{_RESET}")
    print()


def _print_setup_notice(w: int = 70) -> None:
    """Print endpoint/model configuration reminders after setup."""
    print(f"{_TURQUOISE}{'-' * w}{_RESET}")
    print(
        f"{_WHITE}    3) Make sure required models are installed and available on that endpoint:{_RESET}"
    )
    print(f"{_WHITE}       - Inference (_ACTIVE_LLM): mistral or llama{_RESET}")
    print(
        f"{_WHITE}       - Prompt compliance (_ACTIVE_LLM_CHK): llama_guard or mistral{_RESET}"
    )
    print()
    print(f"{_BOLD}{_WHITE}  Important{_RESET}")
    print(
        f"{_WHITE}    Before normal use, complete the one-time model license acceptance flow.{_RESET}"
    )
    print(
        f"{_WHITE}    If you changed config files, rehash before running the app:{_RESET}"
    )
    print(f"{_BOLD}{_WHITE}    python ./src/Scripts/RecalcConfigHashes.py{_RESET}")
    print()
    print(f"{_BOLD}{_WHITE}  Start sequence{_RESET}")
    print(f"{_WHITE}    Then start apps in this order:{_RESET}")
    print(
        f"{_BOLD}{_WHITE}    python ./src/Apps/RAGLoad.py (will load the TestDocs/* documents){_RESET}"
    )
    print(f"{_WHITE}    followed by either:{_RESET}")
    print(f"{_BOLD}{_WHITE}    python ./src/Apps/RAGChat.py{_RESET}")
    print(
        f"{_BOLD}{_WHITE}    python ./src/Apps/RAGChatService.py (for Open WebUI){_RESET}"
    )
    print(f"{_WHITE}    or{_RESET}")
    print(f"{_BOLD}{_WHITE}    python ./src/Apps/DocClassify.py{_RESET}")
    print()
    print(f"{_TURQUOISE}{'-' * w}{_RESET}")


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------


def main() -> None:
    import argparse

    parser = argparse.ArgumentParser(
        description="RAG-LCC one-shot setup wrapper.",
        formatter_class=argparse.RawTextHelpFormatter,
    )
    parser.add_argument(
        "--no-config-review",
        "--no-examples-copy",
        dest="no_config_review",
        action="store_true",
        help="Skip Step 3 configuration review (--no-examples-copy is a legacy alias).",
    )
    parser.add_argument(
        "--no-config-rehash",
        action="store_true",
        help="Skip Step 7 — do not recalculate SHA-256 config hashes.",
    )
    parser.add_argument(
        "--set-config-values-only",
        action="store_true",
        help=(
            "Ask only runtime configuration questions, apply the values, "
            "optionally rehash configs, and exit."
        ),
    )
    parser.add_argument(
        "--set-config",
        action="store_true",
        help=(
            "Short alias for --set-config-values-only. "
            "Skip all installation steps and go directly to runtime configuration."
        ),
    )
    parser.add_argument(
        "--skip-signature-verification",
        action="store_true",
        help="Skip the signature verification step.",
    )
    args = parser.parse_args()

    # Handle --set-config as an alias for --set-config-values-only
    if args.set_config:
        args.set_config_values_only = True

    _init_setup_log()
    _banner()
    _print_execution_plan()
    _ensure_project_root()
    _ensure_venv()
    _warn_if_not_python_314()
    _ensure_cache_ownership()
    _write_setup_log(
        "setup_started",
        no_config_review=args.no_config_review,
        no_config_rehash=args.no_config_rehash,
        set_config_values_only=args.set_config_values_only,
        skip_signature_verification=args.skip_signature_verification,
    )

    if args.set_config_values_only:
        print(f"{_CYAN}  Config-values-only mode enabled.{_RESET}")
        _write_setup_log("config_values_only_mode", enabled=True)

        _run_setup_questions()

        if args.no_config_rehash:
            print(f"{_YELLOW}  ⏭  Step 7 skipped (--no-config-rehash).{_RESET}")
            _write_setup_log(
                "step_skipped",
                step=7,
                reason="--no-config-rehash",
            )
        else:
            _run_step(
                step=7,
                label="Recalculate SHA-256 config hashes",
                script="RecalcConfigHashes.py",
                description=(
                    "Recomputes hashes for Config_Models.py, "
                    "Config_Banned_Detection.py, Config_Banned_Content.py, "
                    "Config_Banned_Prompts.py, Config_Load_Retrievers.py, "
                    "Config_Load_Chunkers.py, Config_WebSearch.py, and "
                    "Config_Internet_Env.py and writes them into "
                    "Config_Global.py."
                ),
                required=True,
            )

        _write_setup_log("setup_completed", mode="set-config-values-only")
        return

    # ------------------------------------------------------------------
    # Preamble – Install cryptography module for signature verification.
    # ------------------------------------------------------------------
    w = 70
    print()
    print(f"{_CYAN}{'-' * w}{_RESET}")
    print(f"{_BOLD}{_WHITE}  Preamble  ·  Install cryptography module{_RESET}")
    print(f"{_DIM}  Purpose: Required for signature verification{_RESET}")
    print(f"{_CYAN}{'-' * w}{_RESET}")
    print()

    # Ensure pip is available before trying to use it.
    pip_check = subprocess.run(
        [sys.executable, "-m", "pip", "--version"], capture_output=True, text=True
    )
    if pip_check.returncode != 0:
        print()
        print(f"{_RED}  ✖  pip is not available in the current environment.{_RESET}")
        print()
        print(f"{_YELLOW}  Solution options:{_RESET}")
        print(f"{_WHITE}     1. Install pip in your Python installation{_RESET}")
        print(f"{_WHITE}     2. Create a new venv with pip included:{_RESET}")
        print(f"{_DIM}        python -m venv .venv{_RESET}")
        print(
            f"{_WHITE}     3. If you need system packages, use --system-site-packages:{_RESET}"
        )
        print(f"{_DIM}        python -m venv --system-site-packages .venv{_RESET}")
        print()
        sys.exit(1)

    print(f"{_DIM}  Installing cryptography module...{_RESET}")
    pip_cmd = [sys.executable, "-m", "pip", "install", "cryptography"]
    result = subprocess.run(pip_cmd, capture_output=True, text=True)

    if result.returncode != 0:
        print()
        print(f"{_RED}  ✖  Failed to install cryptography module.{_RESET}")
        print(f"{_RED}     Error: {result.stderr.strip()}{_RESET}")
        print(
            f"{_RED}     Signature verification requires the cryptography module.{_RESET}"
        )
        print(
            f"{_YELLOW}     You can bypass verification with --skip-signature-verification{_RESET}"
        )
        print()
        sys.exit(result.returncode)

    print(f"{_GREEN}  ✔  cryptography module installed successfully.{_RESET}")
    _write_setup_log(
        "cryptography_installed",
        exit_code=result.returncode,
    )

    # ------------------------------------------------------------------
    # Preamble – Verify file signatures.
    # ------------------------------------------------------------------
    if args.skip_signature_verification:
        print(
            f"{_YELLOW}  ⏭  Signature verification skipped (--skip-signature-verification).{_RESET}"
        )
        _write_setup_log(
            "step_skipped",
            step="signature_verification",
            reason="--skip-signature-verification",
        )
    else:
        w = 70
        print()
        print(f"{_CYAN}{'-' * w}{_RESET}")
        print(f"{_BOLD}{_WHITE}  Preamble  ·  Verify file signatures{_RESET}")
        print(f"{_DIM}  Script : src/Scripts/VerifySignatures.py{_RESET}")
        print(
            f"{_DIM}  Purpose: Confirm shipped files have not been tampered with.{_RESET}"
        )
        print(f"{_CYAN}{'-' * w}{_RESET}")
        print()

        verify_script = _SCRIPTS_DIR / "VerifySignatures.py"
        if not verify_script.exists():
            print(
                f"{_YELLOW}  ⚠  Signature verification script not found: {verify_script}{_RESET}"
            )
            print(f"{_YELLOW}     Skipping signature verification.{_RESET}")
            _write_setup_log(
                "step_skipped",
                step="signature_verification",
                reason="script not found",
            )
        else:
            argv_backup = sys.argv[:]
            # Exclude .venv directory to avoid scanning thousands of Python package files
            sys.argv = [
                str(verify_script),
                "--input-dir",
                str(_PROJECT_ROOT),
                "--exclude-dirs",
                ".venv",
            ]
            _write_setup_log(
                "step_started",
                step="signature_verification",
                label="Verify file signatures",
                script="VerifySignatures.py",
            )

            try:
                runpy.run_path(str(verify_script), run_name="__main__")
                print(
                    f"\n{_GREEN}  ✔  Signature verification completed successfully.{_RESET}"
                )
                _write_setup_log(
                    "step_completed",
                    step="signature_verification",
                    label="Verify file signatures",
                    script="VerifySignatures.py",
                    exit_code=0,
                )
            except SystemExit as exc:
                code = exc.code if exc.code is not None else 0
                if code == 0:
                    print(
                        f"\n{_GREEN}  ✔  Signature verification completed successfully.{_RESET}"
                    )
                    _write_setup_log(
                        "step_completed",
                        step="signature_verification",
                        label="Verify file signatures",
                        script="VerifySignatures.py",
                        exit_code=0,
                    )
                else:
                    _write_setup_log(
                        "step_failed",
                        step="signature_verification",
                        label="Verify file signatures",
                        script="VerifySignatures.py",
                        exit_code=code,
                    )
                    print()
                    print(
                        f"{_RED}  ✖  Signature verification failed with exit code {code}.{_RESET}"
                    )
                    print(f"{_RED}     This may indicate file tampering.{_RESET}")
                    print(
                        f"{_YELLOW}     You can bypass this check with --skip-signature-verification{_RESET}"
                    )
                    print(
                        f"{_YELLOW}     if you are certain the files are safe.{_RESET}"
                    )
                    sys.exit(code)
            except Exception as exc:
                _write_setup_log(
                    "step_failed",
                    step="signature_verification",
                    label="Verify file signatures",
                    script="VerifySignatures.py",
                    error=str(exc),
                )
                print()
                print(
                    f"{_RED}  ✖  Signature verification raised an exception: {exc}{_RESET}"
                )
                print(
                    f"{_YELLOW}     You can bypass this check with --skip-signature-verification{_RESET}"
                )
                sys.exit(1)
            finally:
                sys.argv = argv_backup

    # ------------------------------------------------------------------
    # Step 1 – Install system packages via apt-get.
    # ------------------------------------------------------------------
    _install_apt_packages()

    # ------------------------------------------------------------------
    # Preamble – show Python dependency licenses before pip install.
    # ------------------------------------------------------------------
    if not _show_licenses_pager():
        return

    # ------------------------------------------------------------------
    # Step 2 – Install Python dependencies.
    # ------------------------------------------------------------------
    _run_step(
        step=2,
        label="Install Python dependencies",
        script="PipInstall.py",
        description=(
            "Installs all runtime packages from requirements/requirements_final.txt "
            "into the active project venv and records the pip install report."
        ),
        required=True,
    )
    _enrich_pip_install_meta_with_consent()

    # ------------------------------------------------------------------
    # Step 3 – Review installed configs directly in Configuration/.
    # ------------------------------------------------------------------
    if args.no_config_review:
        print(f"{_YELLOW}  ⏭  Step 3 skipped (--no-config-review).{_RESET}")
        _write_setup_log(
            "step_skipped",
            step=3,
            reason="--no-config-review",
        )
    else:
        config_dir = _PROJECT_ROOT / "src" / "Configuration"
        print()
        print(f"{_DIM}  Please review the installed configuration files in:{_RESET}")
        print(f"{_WHITE}  {config_dir}{_RESET}")
        print(
            f"{_DIM}  Any editor changes apply directly to these configuration files.{_RESET}"
        )
        print(
            f"{_DIM}  In particular, review Config_Models.py before enabling internet access{_RESET}"
        )
        print(f"{_DIM}  or accepting model licenses.{_RESET}")
        _print_next_action_block(
            "Next action",
            [
                ("Step", "Review installed configuration files"),
                ("If approved", "Continue setup using src/Configuration/"),
            ],
        )
        print()

        config_files = _collect_config_files()
        if not _review_config_files_interactive(config_files):
            _write_setup_log(
                "step_cancelled",
                step=3,
                reason="user declined configuration review",
            )
            return
        _write_setup_log("step_completed", step=3, label="Review configuration files")

    # ------------------------------------------------------------------
    # Step 4 – Download NLTK corpora (stopwords + WordNet).
    # Must run after Step 2 (pip install) so NLTK is available.
    # ------------------------------------------------------------------
    _run_step(
        step=4,
        label="Download NLTK stopwords and WordNet",
        script="NLTK_Stopwords_WordNet.py",
        description=(
            "Fetches NLTK and WordNet licenses for the installed versions, "
            "records consent, and downloads the stopwords and wordnet corpora."
        ),
        extra_argv=["install"],
        required=True,
    )

    # ------------------------------------------------------------------
    # Step 5 – Install Argos Translate language packages.
    # ------------------------------------------------------------------
    _print_next_action_block(
        "Next action",
        [
            ("If approved", "Run Argos installer"),
            ("Step", "Show license and collect consent"),
            ("Then", "Download language pairs from ARGOS_LANGUAGES"),
        ],
    )
    if not _confirm("Ok to install Argos Translate language packages?"):
        print(f"{_YELLOW}  Skipping Argos Translate install.{_RESET}")
        _write_setup_log(
            "step_skipped",
            step=5,
            reason="user declined Argos install",
        )
    else:
        _run_step(
            step=5,
            label="Install Argos Translate language packages",
            script="ArgosTranslatePackages.py",
            description=(
                "Presents the Argos Translate license, records consent, and "
                "downloads the language pairs defined in ARGOS_LANGUAGES."
            ),
            extra_argv=["install"],
            required=True,
        )

    # ------------------------------------------------------------------
    # Step 6 – Install spaCy model packages.
    # ------------------------------------------------------------------
    _print_next_action_block(
        "Next action",
        [
            ("If approved", "Run spaCy model installer"),
            ("Step", "Show license and collect consent"),
            (
                "Then",
                "Install configured models from _BM25_INDEX.spacy_model / _BM25_INDEX.spacy_models_by_language, _GRAPH_INDEX.spacy_model / _GRAPH_INDEX.spacy_models_by_language, and _REGEX_INDEX.spacy_model / _REGEX_INDEX.spacy_models_by_language",
            ),
        ],
    )
    if not _confirm("Ok to install configured spaCy model packages?"):
        print(f"{_YELLOW}  Skipping spaCy model install.{_RESET}")
        _write_setup_log(
            "step_skipped",
            step=6,
            reason="user declined spaCy model install",
        )
    else:
        _run_step(
            step=6,
            label="Install spaCy model packages",
            script="SpacyLanguageModels.py",
            description=(
                "Presents the spaCy models license, records consent, and "
                "installs configured model packages used by BM25, graph, and regex retrieval."
            ),
            extra_argv=["install"],
            required=True,
        )

    # ------------------------------------------------------------------
    # Runtime configuration questions.
    # Runs after all download/install steps by design.
    # ------------------------------------------------------------------
    _run_setup_questions()

    # ------------------------------------------------------------------
    # Step 7 – Recalculate config hashes.
    # Must run after runtime question updates.
    # ------------------------------------------------------------------
    if args.no_config_rehash:
        print(f"{_YELLOW}  ⏭  Step 7 skipped (--no-config-rehash).{_RESET}")
        _write_setup_log(
            "step_skipped",
            step=7,
            reason="--no-config-rehash",
        )
    else:
        _run_step(
            step=7,
            label="Recalculate SHA-256 config hashes",
            script="RecalcConfigHashes.py",
            description=(
                "Recomputes hashes for Config_Models.py, "
                "Config_Banned_Detection.py, Config_Banned_Content.py, "
                "Config_Banned_Prompts.py, Config_Load_Retrievers.py, "
                "Config_Load_Chunkers.py, Config_WebSearch.py, and "
                "Config_Internet_Env.py and writes them into Config_Global.py."
            ),
            required=True,
        )

    # Make application scripts executable on Unix systems
    print(f"{_DIM}  Setting executable permissions on application scripts...{_RESET}")
    _make_scripts_executable(_SRC_DIR / "Apps")
    _make_scripts_executable(_SCRIPTS_DIR)

    w = 70
    print()
    print(f"{_GREEN}{_BOLD}{'=' * w}{_RESET}")
    print(f"{_GREEN}{_BOLD}{'  All setup steps finished.':^{w}}{_RESET}")
    print(f"{_GREEN}{_BOLD}{'=' * w}{_RESET}")
    print()

    # If devcontainer.json was modified, prompt user to reopen container
    if _devcontainer_modified:
        print(f"{_YELLOW}{_BOLD}{'═' * w}{_RESET}")
        print(
            f"{_BOLD}{_YELLOW}{'  ⚠️  ACTION REQUIRED: Container Restart Needed':^{w}}{_RESET}"
        )
        print(f"{_YELLOW}{_BOLD}{'═' * w}{_RESET}")
        print()
        print(
            f"{_BOLD}{_WHITE}  Port forwarding configuration was updated in .devcontainer/devcontainer.json{_RESET}"
        )
        print(
            f"{_BOLD}{_WHITE}  The changes will NOT take effect until you reopen the container.{_RESET}"
        )
        print()
        print(f"{_BOLD}{_CYAN}  To apply the changes NOW:{_RESET}")
        print()
        print(
            f"{_BOLD}  1.{_RESET} Press {_BOLD}{_GREEN}F1{_RESET} or {_BOLD}{_GREEN}Ctrl+Shift+P{_RESET} (Command Palette)"
        )
        print(
            f"{_BOLD}  2.{_RESET} Type: {_BOLD}{_GREEN}Dev Containers: Rebuild and Reopen in Container{_RESET}"
        )
        print(f"{_BOLD}  3.{_RESET} Press {_BOLD}{_GREEN}Enter{_RESET}")
        print()
        print(
            f"{_DIM}  Alternative: Use 'Reopen in Container' (faster, no rebuild){_RESET}"
        )
        print(
            f"{_DIM}  VS Code may show a popup - click 'Rebuild' or 'Reopen' there.{_RESET}"
        )
        print()
        print(f"{_YELLOW}{_BOLD}{'═' * w}{_RESET}")
        print()

    _print_gpu_notice(w)
    _print_setup_notice(w)
    _write_setup_log("setup_completed")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print()
        print(f"{_YELLOW}  Setup cancelled by user.{_RESET}")
        sys.exit(130)  # Standard exit code for Ctrl+C
    finally:
        # Runs on normal completion, sys.exit() and cancellation alike.
        _print_log_location()
