# --- venv bootstrap: re-exec with .venv Python if not already inside it ---
# Must be the very first code — project imports below require venv packages.
import os
import sys

if sys.prefix == sys.base_prefix:
    from pathlib import Path as _Path

    _venv_py = (
        _Path(__file__).resolve().parents[2]
        / ".venv"
        / ("Scripts/python.exe" if sys.platform == "win32" else "bin/python")
    )
    if _venv_py.exists():
        os.execv(str(_venv_py), [str(_venv_py)] + sys.argv)
# -------------------------------------------------------------------------

import argparse
import logging
import traceback
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable, NoReturn, cast

import requests
import wcwidth  # type: ignore[reportMissingTypeStubs]

from Commons.Exceptions import (ArgosConsentMissingError, ArgosPermissionError,
                                BackendUnavailableError,
                                ChromaInstallCurrentEmbeddingsMismatch,
                                CollectionNotFoundError,
                                ComplianceViolationError, ConfigPathError,
                                ConfigurationError, DataProcessingError,
                                DocumentsDirError, EmbedModelMismatch,
                                ExclusionsError, HFDownloaderError,
                                InternetConnectionDisabledError,
                                InvalidCollectionName,
                                InvalidDocumentsDirError,
                                LLMComplianceCheckError, LLMResultError,
                                LocalLLMEndpointNotAvailable, ModelLoadError,
                                NLTKStopwordsMissingError, NoVirtualEnvError,
                                PersistDirError, PromptComplianceError,
                                RerankError, SpacyConsentMissingError,
                                TesseractPathError, UserNoDownLoadAccept)
from Config.AddConstantsFromConfigFile import AddConstantsFromConfigFile
from Config.Config import Config
from Gui.Banner import Banner
from Gui.Colors import (BRIGHT_BLUE, BRIGHT_MAGENTA, BRIGHT_ORANGE, CYAN,
                        MAGENTA, ORANGE, RED, VIOLET, WHITE)
from Gui.PrettyWriter import PrettyWriter
from Gui.Symbols import Symbols
from Helpers.DebugHelper import DebugHelper
from Helpers.Helpers import Helpers
from Helpers.TLS import tls_diagnostics


def suppress_argos_logging(debug_level: int = 0) -> None:
    """Suppress noisy argostranslate/stanza log messages.

    RAG-LCC enforces the Argos SPACY slot internally and patches it to use
    blingfire sentence splitting. Argos may still emit warnings from its
    utils logger. Silence them unless DEBUG_LEVEL is very high.
    """
    if debug_level < 5500:
        logging.getLogger("argostranslate.utils").setLevel(logging.ERROR)


class StartupCommons:
    @staticmethod
    def _resolve_expected_stopwords_dir(cfg: Config) -> Path | None:
        """Resolve expected stopwords directory from configured _CACHE_PATH."""
        from Helpers.FileUtils import resolve_cache_root_absolute

        return resolve_cache_root_absolute(cfg) / "nltk" / "corpora" / "stopwords"

    @staticmethod
    def _ensure_nltk_stopwords_installed(cfg: Config) -> None:
        """Fail fast when NLTK stopwords are missing.

        Applies to all apps started through ``common_start`` so behavior is
        consistent and installer-driven.
        """
        try:
            import nltk  # type: ignore[import-untyped]  # noqa: PLC0415
        except Exception as exc:
            raise NLTKStopwordsMissingError(
                "NLTK package is not installed. "
                "Run Setup.py Step 2 (pip install), then run "
                "python ./src/Scripts/NLTK_Stopwords_WordNet.py install"
            ) from exc

        expected_stopwords_dir = StartupCommons._resolve_expected_stopwords_dir(cfg)
        if expected_stopwords_dir is not None:
            if (
                not expected_stopwords_dir.exists()
                or not expected_stopwords_dir.is_dir()
            ):
                raise NLTKStopwordsMissingError(
                    "NLTK stopwords corpus is not installed in the configured path. "
                    "Run: python ./src/Scripts/NLTK_Stopwords_WordNet.py install"
                )

            try:
                has_entries = any(expected_stopwords_dir.iterdir())
            except OSError:
                has_entries = False
            if not has_entries:
                raise NLTKStopwordsMissingError(
                    "NLTK stopwords corpus directory is empty. "
                    "Run: python ./src/Scripts/NLTK_Stopwords_WordNet.py install"
                )
            return

        # Fallback if no custom directory is configured.
        try:
            nltk.data.find("corpora/stopwords")  # type: ignore[reportUnknownMemberType]
        except LookupError as exc:
            raise NLTKStopwordsMissingError(
                "NLTK stopwords corpus is not installed. "
                "Run: python ./src/Scripts/NLTK_Stopwords_WordNet.py install"
            ) from exc

    @staticmethod
    def _path_slot_is_file_like(slot_name: str, raw_path: str) -> bool:
        """Return True when slot/value should be treated as a file path."""
        normalized_slot = slot_name.upper()
        for sep in (".", "[", "]", "-", " "):
            normalized_slot = normalized_slot.replace(sep, "_")
        tokens = {token for token in normalized_slot.split("_") if token}

        value_hint = raw_path.strip().rstrip("/\\")
        _, value_ext = os.path.splitext(value_hint)
        return ("FILE" in tokens) or ("LOG" in tokens) or bool(value_ext)

    @staticmethod
    def _path_slot_present(slot_name: str, raw_path: str, resolved_path: str) -> bool:
        """Return presence state for a config path slot.

        Directory-like slots must exist as directories. File-like slots
        (for example LOG_FILE) are considered present when their parent
        directory exists.
        """
        file_like = StartupCommons._path_slot_is_file_like(slot_name, raw_path)
        if not file_like:
            return os.path.isdir(resolved_path)

        parent_dir = os.path.dirname(resolved_path) or resolved_path
        return os.path.isdir(parent_dir)

    @staticmethod
    def _collect_path_slots(cfg: Config) -> list[tuple[str, str]]:
        """Return path-like config slots as (slot_name, raw_path_candidate).

        The scan runs on effective values after top-level CLI overrides have
        been merged (for overrideable non-underscore constants).
        """
        from Commons.DriveRootGuard import (is_path_like_slot,
                                            split_path_candidates)

        collected: list[tuple[str, str]] = []
        seen: set[tuple[str, str]] = set()

        # Config.get(...) applies CLI overrides lazily. For full-slot traversal
        # we materialize an effective root dict with top-level CLI values merged.
        effective_cfg: dict[str, Any] = dict(cfg.cfg)
        for key, value in cfg.args.items():
            if value is None:
                continue
            effective_cfg[str(key)] = value

        def _walk(node: Any, prefix: str) -> None:
            if isinstance(node, dict):
                node_dict = cast(dict[str, Any], node)
                for key, value in node_dict.items():
                    child = f"{prefix}.{key}" if prefix else str(key)
                    _walk(value, child)
                return

            if isinstance(node, list):
                node_list = cast(list[Any], node)
                for idx, value in enumerate(node_list):
                    child = f"{prefix}[{idx}]" if prefix else f"[{idx}]"
                    _walk(value, child)
                return

            if isinstance(node, tuple):
                node_tuple = cast(tuple[Any, ...], node)
                for idx, value in enumerate(node_tuple):
                    child = f"{prefix}[{idx}]" if prefix else f"[{idx}]"
                    _walk(value, child)
                return

            if not prefix or not is_path_like_slot(prefix, node):
                return

            raw_value = str(node)
            for candidate in split_path_candidates(raw_value):
                path_value = candidate.strip()
                if not path_value:
                    continue
                entry = (prefix, path_value)
                if entry in seen:
                    continue
                seen.add(entry)
                collected.append(entry)

        _walk(effective_cfg, "")
        return collected

    @staticmethod
    def _validate_config_path_slots(cfg: Config) -> None:
        """Fail fast on root-path config slots and print presence for each path."""
        from Commons.DriveRootGuard import (HomeShorthandPathError,
                                            is_drive_root, resolve_guard_path)

        pretty = PrettyWriter(always_on=True)
        project_root = StartupCommons._resolve_project_root(cfg)
        path_slots = StartupCommons._collect_path_slots(cfg)
        resolved_slots: list[tuple[str, str, str]] = []
        for slot, raw in path_slots:
            try:
                resolved = resolve_guard_path(raw, base_dir=str(project_root))
            except HomeShorthandPathError as exc:
                raise ConfigurationError(
                    f"Invalid configuration path {slot}: {exc} "
                    f"Update {slot} to use an explicit path."
                ) from exc
            resolved_slots.append((slot, raw, resolved))

        def display_width(text: str) -> int:
            width = wcwidth.wcswidth(text)
            return width if width >= 0 else len(text)

        slot_width = max(
            (display_width(slot) for slot, _, _ in resolved_slots), default=0
        )
        path_width = max(
            (display_width(path) for _, _, path in resolved_slots), default=0
        )

        pretty.write(
            "I",
            "Config path",
            "Checking configured filesystem path slots (root guard + presence check).",
            color=BRIGHT_MAGENTA,
        )
        pretty.write(
            "I",
            "Config path",
            "For file-like slots, present means the containing directory exists.",
            color=BRIGHT_BLUE,
        )

        for slot_name, raw_path, resolved in resolved_slots:
            if is_drive_root(resolved):
                raise ConfigurationError(
                    "Invalid root path in configuration: "
                    f"{slot_name}={raw_path!r} resolves to {resolved!r}. "
                    "Path slots must not resolve to a drive/filesystem root."
                )

            present = (
                "YES"
                if StartupCommons._path_slot_present(slot_name, raw_path, resolved)
                else "NO"
            )
            presence_detail = (
                " (containing dir)"
                if StartupCommons._path_slot_is_file_like(slot_name, raw_path)
                else ""
            )
            pretty.write(
                "I",
                "Config path",
                f"{slot_name}{' ' * (slot_width - display_width(slot_name))} -> "
                f"{resolved}{' ' * (path_width - display_width(resolved))} "
                f"{'present' + presence_detail:<24}: {present}",
                color=(BRIGHT_BLUE if present == "YES" else WHITE),
                max_line_length=max(999, slot_width + path_width + 100),
            )

    @staticmethod
    def _environment_checks() -> dict[str, tuple[str | None, bool]]:
        """Return startup environment settings and warning policy."""
        return {
            "HF_HUB_OFFLINE": ("1", True),
            "HF_DATASETS_OFFLINE": ("1", True),
            "TRANSFORMERS_OFFLINE": ("1", True),
            "LICENSE_DOWNLOAD": ("0", True),
            "RAG_LCC_NW_TRACE": ("0", False),
            "RAG_LCC_STACK_TRACE": ("0", False),
            "ARGOS_MODEL_PROVIDER": ("OPENNMT", True),
            "HF_HUB_DISABLE_PROGRESS_BARS": (None, False),
        }

    @staticmethod
    def _resolve_project_root(cfg: Config) -> Path:
        from Commons.DriveRootGuard import (HomeShorthandPathError,
                                            require_direct_path)

        configured_root = cfg.get("_ABSOLUTE_PATH", None)
        if configured_root:
            try:
                return Path(require_direct_path(str(configured_root))).resolve()
            except HomeShorthandPathError as exc:
                raise ConfigurationError(
                    f"Invalid _ABSOLUTE_PATH: {exc} Update the configured project root."
                ) from exc
        return Path(__file__).resolve().parents[2]

    @staticmethod
    def _ensure_absolute_path_not_indirect(cfg: Config) -> None:
        """Reject indirection for `_ABSOLUTE_PATH` during startup guards."""
        configured_root = str(cfg.get("_ABSOLUTE_PATH", "") or "").strip()
        if configured_root.startswith("$"):
            pretty = PrettyWriter(always_on=True)
            pretty.write(
                "E",
                "Startup",
                "_ABSOLUTE_PATH must be a direct absolute path. "
                "Indirection ('$...') is not allowed.",
                color=RED,
            )
            StartupCommons._die()

    @staticmethod
    def _ensure_not_drive_root(project_root: Path) -> None:
        from Commons.DriveRootGuard import drive_root_message, is_drive_root

        project_root_norm = os.path.normcase(str(project_root))
        if is_drive_root(project_root_norm):
            pretty = PrettyWriter(always_on=True)
            pretty.write(
                "E",
                "Startup",
                drive_root_message(str(project_root)),
                color=RED,
            )
            StartupCommons._die()

    @staticmethod
    def _ensure_cwd_matches_project_root(project_root: Path) -> None:
        cwd = Path.cwd().resolve()
        project_root_norm = os.path.normcase(str(project_root))
        cwd_norm = os.path.normcase(str(cwd))

        if cwd_norm != project_root_norm:
            pretty = PrettyWriter(always_on=True)
            pretty.write(
                "E",
                "Startup",
                f"Start this app from project root: {project_root} (current working directory: {cwd})",
                color=RED,
            )
            StartupCommons._die()

    @staticmethod
    def _ensure_safe_startup_root(cfg: Config) -> None:
        """Ensure project root is not drive/filesystem root and cwd matches it."""
        StartupCommons._ensure_absolute_path_not_indirect(cfg)
        project_root = StartupCommons._resolve_project_root(cfg)
        StartupCommons._ensure_not_drive_root(project_root)
        StartupCommons._ensure_cwd_matches_project_root(project_root)

    @staticmethod
    def _validate_collection_config(cfg: Config) -> None:
        """
        Raise InvalidCollectionName early — right after CLI args are merged
        into config — so no subsystem ever receives a path as a collection name.
        """
        raw: str | None = cfg.get("COLLECTION")  # type: ignore[assignment]
        if raw is not None and any(ch in str(raw) for ch in ("/", "\\", ":")):
            raise InvalidCollectionName(str(raw))

    @staticmethod
    def _normalize_algos_to_process(raw: Any) -> dict[str, bool]:
        if isinstance(raw, dict):
            raw_dict: dict[str, Any] = cast(dict[str, Any], raw)
            return {str(k): bool(v) for k, v in raw_dict.items()}

        if isinstance(raw, list):
            entries: list[Any] = cast(list[Any], raw)
            if all(isinstance(x, str) for x in entries):
                return {str(name): True for name in entries}

            parsed: dict[str, bool] = {}
            for entry in entries:
                if isinstance(entry, (list, tuple)):
                    entry_values: list[Any] = list(
                        cast(list[Any] | tuple[Any, ...], entry)
                    )
                    if len(entry_values) >= 2:
                        parsed[str(entry_values[0])] = bool(entry_values[1])
            return parsed

        if isinstance(raw, tuple):
            entries = list(cast(tuple[Any, ...], raw))
            if all(isinstance(x, str) for x in entries):
                return {str(name): True for name in entries}

            parsed: dict[str, bool] = {}
            for entry in entries:
                if isinstance(entry, (list, tuple)):
                    entry_values = list(cast(list[Any] | tuple[Any, ...], entry))
                    if len(entry_values) >= 2:
                        parsed[str(entry_values[0])] = bool(entry_values[1])
            return parsed

        return {}

    @staticmethod
    def _validate_stage_check_requirements(cfg: Config, stage_name: str) -> None:
        check_type: str = cfg.get_str("_ACTIVE_DETECTION_CONFIG")
        friendly_name: str = cfg.get_str("_FRIENDLY_NAME")
        stage_slot: str = f"_BANNED_DETECT.{check_type}.{friendly_name}.{stage_name}"

        stage_check_enabled: bool = cfg.get_bool(f"{stage_slot}.Check", True)
        if not stage_check_enabled:
            return

        required_depth: int = cfg.get_int(
            f"{stage_slot}.PIPELINE.REQUIRED_ALGOS_ABOVE_THRESHOLD"
        )
        required_breadth: int = cfg.get_int(
            f"{stage_slot}.PIPELINE.REQUIRED_DIFFERENT_ALGOS_HAVE_A_SCORE"
        )

        if required_depth < 1 or required_breadth < 1:
            raise ConfigurationError(
                f"Invalid {stage_name} thresholds: "
                f"REQUIRED_ALGOS_ABOVE_THRESHOLD={required_depth}, "
                f"REQUIRED_DIFFERENT_ALGOS_HAVE_A_SCORE={required_breadth}. "
                f"When {stage_name}.Check is True, both values must be >= 1. "
                f"If you want to disable this stage, set {stage_name}.Check to False."
            )

        raw_algos: Any = cfg.get(f"{stage_slot}.PIPELINE.ALGOS_TO_PROCESS", {})
        algos_to_process: dict[str, bool] = StartupCommons._normalize_algos_to_process(
            raw_algos
        )
        enabled_algos: list[str] = [
            name for name, enabled in algos_to_process.items() if enabled
        ]
        enabled_count: int = len(enabled_algos)

        if enabled_count < required_depth or enabled_count < required_breadth:
            enabled_repr: str = ", ".join(enabled_algos) if enabled_algos else "none"
            raise ConfigurationError(
                f"Invalid {stage_name} consensus requirements: "
                f"enabled_algorithms={enabled_count} ({enabled_repr}), "
                f"REQUIRED_ALGOS_ABOVE_THRESHOLD={required_depth}, "
                f"REQUIRED_DIFFERENT_ALGOS_HAVE_A_SCORE={required_breadth}. "
                "Enable more algorithms, lower required counts, or set "
                f"{stage_name}.Check to False."
            )

    @staticmethod
    def _validate_prompt_check_requirements(cfg: Config) -> None:
        StartupCommons._validate_stage_check_requirements(cfg, "PROMPT_CHECK")

    @staticmethod
    def _validate_pipeline_check_requirements(cfg: Config) -> None:
        StartupCommons._validate_stage_check_requirements(cfg, "PIPELINE_CHECK")

    @staticmethod
    def _validate_all_stage_check_requirements(cfg: Config) -> None:
        stage_errors: list[str] = []
        for stage_name in ("PROMPT_CHECK", "PIPELINE_CHECK"):
            try:
                StartupCommons._validate_stage_check_requirements(cfg, stage_name)
            except ConfigurationError as exc:
                stage_errors.append(str(exc))

        if stage_errors:
            all_errors: str = "\n".join(f"- {error}" for error in stage_errors)
            raise ConfigurationError(
                "Invalid compliance stage configuration:\n" f"{all_errors}"
            )

    @staticmethod
    def _suppress_argos_logging(debug_level: int = 0) -> None:
        """Delegate to the module-level function."""
        suppress_argos_logging(debug_level)

    @staticmethod
    def _get_stacktrace(exc: BaseException) -> str:
        """
        Return a clean, deterministic stacktrace string for the given exception.
        """
        return "".join(traceback.format_exception(type(exc), exc, exc.__traceback__))

    @staticmethod
    def _die(code: int = 1) -> NoReturn:
        """Hard-exit the process with a trailing newline.

        Uses ``os._exit()`` instead of ``sys.exit()`` so that debugpy cannot
        intercept ``SystemExit`` and hold the session open.  stdout/stderr are
        flushed explicitly first because ``os._exit()`` bypasses normal cleanup.
        """
        print(flush=True)
        sys.stdout.flush()
        sys.stderr.flush()
        os._exit(code)

    @staticmethod
    def run_with_top_level_handlers(main_callable: Callable[[], None]) -> None:
        try:
            main_callable()
        except Exception as exc:
            StartupCommons._handle_top_level_exception(exc)
        finally:
            # Flush on normal completion so the shell prompt starts on a fresh line.
            # os._exit() in _die() bypasses finally, so error paths are unaffected.
            print(flush=True)
            sys.stdout.flush()
            sys.stderr.flush()

    @dataclass
    class StartupContext:
        args: argparse.Namespace
        cfg: Config
        banner: Banner

    @staticmethod
    def _report_environment_settings(
        pretty: PrettyWriter,
        cfg: Config,
        friendly_name: str,
    ) -> str:
        """Emit startup environment status lines and return WEB_SEARCH_MODE."""
        level = "O"
        warn_print = False
        env_checks = StartupCommons._environment_checks()
        for key, (target_value, triggers_warn_flag) in env_checks.items():
            current_value = os.environ.get(key, "")
            color = BRIGHT_BLUE
            if target_value is not None and current_value != target_value:
                color = ORANGE
                if triggers_warn_flag:
                    warn_print = True
            pretty.write(
                "I",
                "Environment variable",
                f"{key}={current_value}",
                color=color,
            )

        if friendly_name in ("RAGChat", "RAGChatService"):
            web_mode_env = str(os.environ.get("WEB_SEARCH_MODE", "0")).strip().lower()
            pretty.write(
                "I",
                "Environment variable",
                f"WEB_SEARCH_MODE={web_mode_env}",
                color=(ORANGE if web_mode_env == "1" else BRIGHT_BLUE),
            )

        if friendly_name == "RAGChat":
            local_docs_http = os.environ.get("SERVE_RAGCHAT_GROUNDED_DOCS", "0")
            if local_docs_http not in ("0", "1"):
                raise ConfigurationError(
                    'SERVE_RAGCHAT_GROUNDED_DOCS must be "0" or "1" '
                    "in Config_Internet_Env.py."
                )
            pretty.write(
                "I",
                "Environment variable",
                f"SERVE_RAGCHAT_GROUNDED_DOCS={local_docs_http}",
                color=(ORANGE if local_docs_http == "1" else BRIGHT_BLUE),
            )

        if friendly_name == "RAGChatService":
            # SERVE_OPENWEBUI_CHAT is an inbound-service flag, not outbound risk.
            owui = os.environ.get("SERVE_OPENWEBUI_CHAT", "0")
            pretty.write(
                "I",
                "Environment variable",
                f"SERVE_OPENWEBUI_CHAT={owui}",
                color=(ORANGE if owui == "1" else BRIGHT_BLUE),
            )
            docs_http = os.environ.get("SERVE_RAGCHATSERVICE_GROUNDED_DOCS", "0")
            pretty.write(
                "I",
                "Environment variable",
                f"SERVE_RAGCHATSERVICE_GROUNDED_DOCS={docs_http}",
                color=(ORANGE if docs_http == "1" else BRIGHT_BLUE),
            )

        if warn_print:
            pretty.write("N", "", "")
            pretty.write(
                level,
                "Outbound downloads",
                "One or more settings allow outbound model/data downloads "
                "Set the relevant offline flags if you want to prevent network access.",
                color=ORANGE,
            )

        if (
            friendly_name == "RAGChatService"
            and os.environ.get("SERVE_OPENWEBUI_CHAT") == "1"
        ):
            pretty.write("N", "", "")
            pretty.write(
                "I",
                "RAGChatService",
                "Accepting requests from OpenWebUI (SERVE_OPENWEBUI_CHAT=1) — inbound only, no outbound data risk.",
                color=BRIGHT_BLUE,
            )

        web_mode = str(os.environ.get("WEB_SEARCH_MODE", "0")).strip().lower()
        if web_mode not in ("0", "1"):
            raise ConfigurationError(
                f"WEB_SEARCH_MODE = {web_mode!r} is not a valid value. "
                'Allowed values: "0" | "1". '
                "Fix Config_Internet_Env.py and restart."
            )

        if friendly_name in ("RAGChat", "RAGChatService"):
            if web_mode == "1":
                pretty.write(
                    "W",
                    "Web search",
                    'Web search is ENABLED (WEB_SEARCH_MODE="1"). User queries may be sent to the internet. '
                    "Review LEGAL.md \u00a7 Web Search\nand SECURITY.md before deploying.",
                    color=ORANGE,
                )

            if (
                friendly_name == "RAGChatService"
                and web_mode != "1"
                and cfg.get_bool("_OPENWEB_UI_WEBSEARCH", False)
            ):
                pretty.write("N", "", "")
                pretty.write(
                    "W",
                    "Web search",
                    "_OPENWEB_UI_WEBSEARCH=True has no effect because WEB_SEARCH_MODE "
                    f'is {web_mode!r}, not "1". '
                    'Set WEB_SEARCH_MODE="1" in Config_Internet_Env.py to activate the default.',
                    color=VIOLET,
                )

        if friendly_name == "RAGChatService":
            docs_block: dict[str, Any] = cfg.get_dict("_SERVE_DOCS", {}, silent=True)
            docs_http_enabled = (
                os.environ.get("SERVE_RAGCHATSERVICE_GROUNDED_DOCS", "0") == "1"
            )
            pretty.write("N", "", "")
            if docs_http_enabled:
                md_host = cfg.get_str("_MODELS.ragchatservice._RAGCHATSERVICE.HOST")
                md_port = cfg.get_int("_MODELS.ragchatservice._RAGCHATSERVICE.PORT")
                md_base = (
                    str(docs_block.get("public_base_url") or "").strip().rstrip("/")
                    or f"http://{md_host}:{md_port}"
                )
                pretty.write(
                    "W",
                    "Serve docs",
                    f"In-memory document-serving service active — "
                    f"endpoint: {md_base}/marked/<document-token>?token=<session-token>  "
                    f"(TTL {docs_block.get('ttl_seconds', 1800)} s, "
                    f"max {docs_block.get('max_total_mb', 200)} MB)",
                    color=BRIGHT_ORANGE,
                )
            else:
                pretty.write(
                    "I",
                    "Serve docs",
                    "In-memory document-serving service is DISABLED "
                    '(SERVE_RAGCHATSERVICE_GROUNDED_DOCS="0" in Config_Internet_Env.py).',
                    color=BRIGHT_BLUE,
                )

        return web_mode

    @staticmethod
    def common_start(app_name: str, description: str) -> StartupContext:
        try:
            parser = AddConstantsFromConfigFile(description=description)
            args = parser.parse_args()
            cfg = Config(args)
            emoji_ok: bool = Symbols.store_emoji_preference(cfg)
            StartupCommons._ensure_safe_startup_root(cfg)
            StartupCommons._validate_collection_config(cfg)
            StartupCommons._validate_config_path_slots(cfg)
            if app_name in ("RAGChat", "RAGChatService"):
                from Helpers.ChromaDBHelper import ChromaDBHelper

                chroma = ChromaDBHelper(cfg=cfg, pretty=PrettyWriter(always_on=True))
                collection_name, directory = chroma.change_chroma_collection()
                chroma.get_chroma_client_and_collection(
                    directory,
                    collection_name,
                    create_if_missing=False,
                )
            StartupCommons._validate_all_stage_check_requirements(cfg)

            banner = Banner(cfg)
            banner.startup_banner()

            if not emoji_ok:
                PrettyWriter(always_on=True).write(
                    "W",
                    "Terminal",
                    "Emoji are not supported in this terminal. "
                    "Run inside VS Code's integrated terminal "
                    "for a richer display.",
                    color=ORANGE,
                )

            # Ensure we are running inside a virtual environment
            Helpers().is_in_venv(required=True)

            # Refuse to run from a drive/filesystem root ('C:\' or '/')
            Helpers().is_in_drive_root(required=True)

            # Load configuration and writer
            pretty = PrettyWriter(always_on=True)

            # Script-managed prerequisite for all apps.
            StartupCommons._ensure_nltk_stopwords_installed(cfg)

            # HF cache locations
            hf_home = cfg.get_str("_HF_HOME", "")
            hf_hub = cfg.get_str("_HF_HUB_CACHE", "")

            friendly_name: str = cfg.get_str("_FRIENDLY_NAME", "")
            StartupCommons._report_environment_settings(pretty, cfg, friendly_name)

            StartupCommons._suppress_argos_logging(DebugHelper.level(cfg))

            endpoint_args = Helpers().get_active_endpoint_args()
            active_endpoint = str(cfg.get_str("_ACTIVE_ENDPOINT", "ollama")).lower()

            pretty.write("N", "", "")
            pretty.write("N", "", "")
            pretty.write(
                "I",
                active_endpoint.upper(),
                "Access to "
                f"{endpoint_args.get('FRIENDLY_NAME', active_endpoint.upper())} "
                f"is enabled. {endpoint_args.get('BASE_URL', '')} "
                f"streaming: {endpoint_args.get('STREAMING_REQ', False)}",
            )
            helpers = Helpers()
            base_url = str(endpoint_args.get("BASE_URL", ""))
            api_key = str(endpoint_args.get("API_KEY", "")).strip()
            probe_headers: dict[str, str] = {"Content-Type": "application/json"}
            if api_key:
                probe_headers["Authorization"] = f"Bearer {api_key}"
            configured_base = helpers.normalize_base_url(base_url)
            if active_endpoint == "ollama":
                probe_path = "/api/tags"
                generate_path = "/api/generate"
                default_port = 11444 if endpoint_args["TLS_ENABLED"] else 11434
            elif active_endpoint == "vllm":
                path_suffix = (
                    base_url[len(configured_base) :]
                    if base_url.startswith(configured_base)
                    else "/v1/chat/completions"
                )
                probe_path = "/v1/models"
                generate_path = path_suffix
                default_port = 4001 if endpoint_args["TLS_ENABLED"] else 4000
            else:
                msg = (
                    f"Invalid _ACTIVE_ENDPOINT: {active_endpoint!r}. "
                    "Allowed values are 'ollama' and 'vllm'."
                )
                pretty.write("E", "Endpoint", msg, color=RED)
                raise LocalLLMEndpointNotAvailable(msg, provider=active_endpoint)
            try_fallback = bool(endpoint_args.get("TRY_FALLBACK_URLS", True))
            if try_fallback:
                effective_url = helpers.find_provider_url(
                    base_url=base_url,
                    probe_path=probe_path,
                    generate_path=generate_path,
                    default_port=default_port,
                    headers=probe_headers,
                    label=active_endpoint.upper(),
                    verify=endpoint_args["VERIFY_TLS"],
                )
                reachable = effective_url is not None
            else:
                probe_url = f"{configured_base}{probe_path}"
                pretty.write("I", active_endpoint.upper(), f"Probing {probe_url}")
                try:
                    with tls_diagnostics(
                        cfg, pretty, probe_url, endpoint_args["VERIFY_TLS"]
                    ):
                        response = requests.get(
                            probe_url,
                            headers=probe_headers,
                            timeout=2,
                            verify=endpoint_args["VERIFY_TLS"],
                        )
                    response.raise_for_status()
                    pretty.write(
                        "I", active_endpoint.upper(), f"Probing {probe_url} → OK"
                    )
                    reachable = True
                except requests.RequestException:
                    pretty.write(
                        "I", active_endpoint.upper(), f"Probing {probe_url} → failed"
                    )
                    reachable = False
            if not reachable:
                model_name = str(helpers.get_model_args("_ACTIVE_LLM").get("MODEL", ""))
                model_info = f" (model: {model_name})" if model_name else ""
                msg = (
                    f"Can't reach {active_endpoint.upper()} on: {configured_base}{model_info}. "
                    f"Start {active_endpoint} or update BASE_URL in Config_Models.py."
                )
                pretty.write("E", active_endpoint.upper(), msg, color=RED)
                raise LocalLLMEndpointNotAvailable(msg, provider=active_endpoint)
            if hf_home:
                os.environ["HF_HOME"] = hf_home
            if hf_hub:
                os.environ["HF_HUB_CACHE"] = hf_hub
            pretty.write("O", "HF cache", f"HF home: {hf_home} HF hub cache: {hf_hub}")
            pretty.write("N", "", "")
            pretty.write(
                "N",
                "",
                f"Running {cfg.get('_FRIENDLY_NAME')}. Good luck!\n",
                color=MAGENTA,
            )
            from Compliance.Compliance import Compliance

            Compliance().verify()

            return StartupCommons.StartupContext(args=args, cfg=cfg, banner=banner)
        except Exception as exc:
            StartupCommons._handle_top_level_exception(exc)

    @staticmethod
    def _handle_top_level_exception(exc: BaseException) -> NoReturn:
        pretty = PrettyWriter(always_on=True)

        if isinstance(exc, FileNotFoundError):
            pretty.write("W", "FILE NOT FOUND", str(exc), color=ORANGE)
            StartupCommons._die()

        if isinstance(exc, InvalidDocumentsDirError):
            pretty.write("E", "Documents directory", str(exc), color=RED)
            StartupCommons._die()

        if isinstance(
            exc,
            (
                UserNoDownLoadAccept,
                ConfigPathError,
                CollectionNotFoundError,
                RerankError,
                PersistDirError,
                DocumentsDirError,
                EmbedModelMismatch,
                ChromaInstallCurrentEmbeddingsMismatch,
            ),
        ):
            StartupCommons._die()

        if isinstance(exc, NoVirtualEnvError):
            pretty.write(
                "E",
                "Virtual environment",
                f"{exc.args[0]}",
                color=RED,
            )
            StartupCommons._die()

        if isinstance(exc, TesseractPathError):
            pretty.write(
                "E",
                "Tesseract OCR",
                f"{exc.args[0]}",
                color=RED,
            )
            StartupCommons._die()

        if isinstance(exc, ConfigurationError):
            pretty.write(
                "E",
                "Config error",
                f"{exc.args[0]}",
                color=RED,
            )
            StartupCommons._die()

        if isinstance(
            exc,
            (ComplianceViolationError, PromptComplianceError, LLMComplianceCheckError),
        ):
            if isinstance(exc, ArgosConsentMissingError):
                pretty.write(
                    "E",
                    "ARGOS LICENSE",
                    f"{exc.args[0]}",
                    color=RED,
                )
                pretty.write(
                    "I",
                    "ARGOS LICENSE",
                    'Run:  "python ./src/Scripts/ArgosTranslatePackages.py install"  '
                    "to accept the Argos Translate license and then restart.",
                    color=CYAN,
                )
                StartupCommons._die()
            if isinstance(exc, SpacyConsentMissingError):
                pretty.write(
                    "E",
                    "SPACY LICENSE",
                    f"{exc.args[0]}",
                    color=RED,
                )
                pretty.write(
                    "I",
                    "SPACY LICENSE",
                    'Run:  "python ./src/Scripts/SpacyLanguageModels.py install"  '
                    "to accept the spaCy model-package license and then restart.",
                    color=CYAN,
                )
                StartupCommons._die()
            if isinstance(exc, NLTKStopwordsMissingError):
                pretty.write(
                    "E",
                    "NLTK STOPWORDS",
                    f"{exc.args[0]}",
                    color=RED,
                )
                pretty.write(
                    "I",
                    "NLTK STOPWORDS",
                    "Run:  python ./src/Scripts/NLTK_Stopwords_WordNet.py install  "
                    "to install stopwords/WordNet resources and then restart.",
                    color=CYAN,
                )
                StartupCommons._die()
            pretty.write(
                "E",
                "COMPLIANCE VIOLATION",
                f"Execution stopped due to compliance check: {exc.args[0]}",
                color=RED,
            )
            StartupCommons._die()

        if isinstance(exc, ExclusionsError):
            pretty.write(
                "E",
                "Exclusions",
                f"Execution stopped due to: {exc.args[0]}",
                color=RED,
            )
            StartupCommons._die()

        if isinstance(exc, ArgosPermissionError):
            pretty.write(
                "E",
                "ARGOS PERMISSION",
                f"Argos Translate runtime permission error: {exc}",
                color=RED,
            )
            StartupCommons._die()

        if isinstance(exc, InternetConnectionDisabledError):
            reason: str = str(exc) if str(exc) else ""
            pretty.write(
                "E",
                "INTERNET ACCESS DISABLED",
                f"{reason} "
                f"(Probably change internet access flags in Configuration/Config_Internet_Env.py)",
                color=ORANGE,
            )
            StartupCommons._die()

        if isinstance(exc, HFDownloaderError):
            pretty.write(
                "E",
                "HF_Downloader",
                f"Execution stopped due to: {exc.args[0]}",
                color=ORANGE,
            )
            StartupCommons._die()

        if isinstance(exc, BackendUnavailableError):
            label = getattr(exc, "backend_name", "BACKEND")
            pretty.write(
                "E",
                label,
                f"Execution stopped due to: {exc.args[0]}",
                color=ORANGE,
            )
            StartupCommons._die()

        if isinstance(exc, ModelLoadError):
            model_load_msg = f"Execution stopped due to: {exc.args[0]}"
            run_marker = "Run: python "
            run_idx = model_load_msg.find(run_marker)
            if run_idx == -1:
                pretty.write(
                    "E",
                    "Model Load Error",
                    model_load_msg,
                    color=ORANGE,
                )
            else:
                details = model_load_msg[:run_idx].rstrip()
                run_hint = model_load_msg[run_idx:].strip()
                if details:
                    pretty.write(
                        "E",
                        "Model Load Error",
                        details,
                        color=ORANGE,
                    )
                pretty.write(
                    "I",
                    "Model Load Error",
                    run_hint,
                    color=CYAN,
                )
            StartupCommons._die()

        if isinstance(exc, DataProcessingError):
            pretty.write(
                "E",
                "Data Processing",
                f"Execution stopped due to: {exc.args[0]}",
                color=ORANGE,
            )
            StartupCommons._die()

        if isinstance(exc, LLMResultError):
            pretty.write(
                "E",
                "LLM Result Error",
                f"Execution stopped due to: {exc.args[0]}",
                color=ORANGE,
            )
            StartupCommons._die()

        if isinstance(exc, InvalidCollectionName):
            pretty.write(
                "E",
                "Collection name",
                f"'{exc.args[0]}' looks like a file-system path. "
                f"Please provide a plain collection name without '/', '\\\\', or ':' "
                f"(e.g. 'Test', not 'C:\\\\path\\\\to\\\\Test' or './Test').",
                color=RED,
            )
            StartupCommons._die()

        # --- Unexpected errors ---
        pretty.write(
            "E",
            "UNEXPECTED TOP-LEVEL FAILURE",
            f"error_type={type(exc).__name__}, error_message={str(exc)}",
            color=RED,
        )
        if os.environ.get("RAG_LCC_STACK_TRACE", "0") == "1":
            print(StartupCommons._get_stacktrace(exc))
        else:
            pretty.write(
                "I",
                "Stack trace",
                'Stack trace was omitted because RAG_LCC_STACK_TRACE = "0"',
            )
        StartupCommons._die()
