# Local module imports
import io
import os
# Standard library imports
import re
import shutil
import sys
from contextlib import AbstractContextManager, redirect_stdout
from copy import copy
from typing import Any, Callable, List

from InquirerPy import inquirer as _inquirer  # type: ignore[attr-defined]

inquirer: Any = _inquirer
from InquirerPy.base.control import Choice  # type: ignore[attr-defined]

from AI.TokenBudget import TokenBudget
from Chat.ContextSummarizer import ContextSummarizer
from Chat.Query.QueryCommandMetadata import COMMAND_SPECS as _COMMAND_SPECS
from Chat.Query.QueryCommandMetadata import (FLOW_SWITCH_PROMPTS,
                                             STRATEGY_DEFAULT_TOKENS)
from Chat.Query.QueryRewriteMode import REWRITE_MODES
from Chat.QuerySettingsPresenter import (SETTINGS_LINE_WIDTH,
                                         QuerySettingsPresenter)
from Chat.RAGChatImpl import RAGChatImpl
from Chat.SessionSettingsApplier import SessionSettingsApplier
from Commons.SingletonMixin import SingletonMixin
from Config.Config import Config
from Configuration.Config_QueryCommand import QUERY_COMMAND_CONFIG
from Globals.Session import Session
from Gui.CollectionPicker import CollectionPicker
from Gui.Colors import GREEN, RESET
from Gui.FileList import FileList
from Gui.FlowEditor import FlowEditor
from Gui.HistoryManager import HistoryManager
from Gui.MetadataPicker import MetadataPicker
from Gui.Picker import (FilterRemoved, PickerCancelled, marked_values,
                        pick_value)
from Gui.PrettyWriter import PrettyWriter
from Gui.SettingsEditor import SettingsListEditor
from Helpers.FilterConditions import describe
from Helpers.Helpers import Helpers
from Helpers.LanguageConfig import (get_active_language_codes,
                                    get_lang_code_to_name)
from Helpers.QualityDimensionEvaluator import QualityDimensionEvaluator
from Orchestrator import FlowConfig
from Orchestrator.FlowVisionalizer import FlowRow, FlowVisionalizer

# Settings chosen from stored data; they have no default value.
_LIST_PICKERS = frozenset({"collection", "chat_name", "file", "path", "metadata"})


# ——— Command & Cmd types ———
class Cmd:
    def __init__(self, token: str, op: str, payload: Any = None) -> None:
        self.token: str = token
        self.op: str = op
        self.payload: Any = payload


class QuerySettingsPicker:
    """Pickers for settings that are chosen from stored data."""

    def _pick_file(
        self: Any, session: Session, mode: str, *, removable: bool = False
    ) -> bool:
        store = f"{session.collection_name}_{session.chat_name}"
        try:
            indexed = self.ragChatImpl.indexed_file_paths(session)
        except Exception as exc:
            print(f"⚠ Could not list the files of this collection: {exc}")
            indexed = []
        entries = self.fileList.select(
            store, "File", removable=removable, indexed=indexed
        )
        if not entries:
            return False
        entry = entries[0]
        self.fileList.set(store, "File", entry.file, entry.path)
        session.file_name = entry.file if mode == "file" else None
        session.file_path = entry.path if mode == "path" else None
        session.file_path_select = mode
        return True

    def _pick_listed(self: Any, tok: str) -> None:
        s = self.session

        if tok == "metadata":
            s.metadata_filters = self.metadataPicker.pick(
                s.collection_name, dict(s.metadata_filters or {})
            )
            self._print_metadata_filters()
            return

        if tok in ("file", "path"):
            self._pick_file(s, tok, removable=bool(s.file_name or s.file_path))
            return

        if tok == "collection":
            collection = self.collectionPicker.pick_collection(s.collection_name)
            if collection is not None:
                self._switch_collection(collection)
            return

        if tok == "chat_name":
            existing = self._list_chat_names(s.collection_name or "")
            if existing:
                choices: list[Any] = [Choice(name=n, value=n) for n in existing]
                choices.append(Choice(name="<new chat name>", value="__new__"))
                picked = pick_value(
                    inquirer,
                    message="Pick a chat name (or choose <new chat name>):",
                    choices=choices,
                    default=s.chat_name if s.chat_name in existing else None,
                )
            else:
                picked = "__new__"
            if picked == "__new__":
                picked = (
                    inquirer.text(
                        message="Enter new chat name> ",
                    )
                    .execute()
                    .strip()
                )
                if not picked:
                    return
            self._read_and_apply_value(tok, picked, from_interactive=True)
            return


class QueryParts(
    QuerySettingsPresenter, QuerySettingsPicker, SessionSettingsApplier, SingletonMixin
):

    COMMAND_SPECS = _COMMAND_SPECS
    _FLOW_SWITCH_TO_SESSION_ATTR = QUERY_COMMAND_CONFIG.flow_switch_to_session_attr
    _FRIENDLY_TOKEN_MAP = QUERY_COMMAND_CONFIG.friendly_token_map
    _SET_DIRECT_VALUE_TOKENS = QUERY_COMMAND_CONFIG.set_direct_value_tokens
    _SETTINGS_LAYOUT = QUERY_COMMAND_CONFIG.settings_layout

    def __new__(cls, *args: Any, **kwargs: Any) -> "QueryParts":
        return SingletonMixin.__new__(cls)

    def __init__(
        self,
        *,
        cfg: "Config | None" = None,
        pretty: "PrettyWriter | None" = None,
        helpers: "Helpers | None" = None,
    ) -> None:
        if self._initialized:
            return

        self._initialized = True

        # Build token list for regexes
        tokens: list[str] = (
            list(self.COMMAND_SPECS.keys())
            + list(self._FRIENDLY_TOKEN_MAP.keys())
            + ["enable_[a-z_]+"]
        )
        token_alt: str = "|".join(tokens)

        # A name counts only at the start of a word, so that values such as
        # "path=D:/chat-file-notes.pdf" stay intact.
        self.split_regex: re.Pattern[str] = re.compile(
            rf"(?=(?<!\S)(?:{token_alt})\s*=)", re.IGNORECASE
        )
        self.assign_regex: re.Pattern[str] = re.compile(
            rf"({token_alt})\s*=\s*(.*)", re.IGNORECASE
        )
        # Endings of earlier versions, such as "flow!" and "strategy?", are ignored.
        self.name_regex: re.Pattern[str] = re.compile(
            rf"({token_alt}|flow|chat)\s*[?!:]?|([cfh]):", re.IGNORECASE
        )
        self.removed_regex: re.Pattern[str] = re.compile(
            rf"(?:({token_alt})\s*([*-])|(f\d{{2}})(?!\w)).*", re.IGNORECASE
        )

        self.hist: HistoryManager = HistoryManager()
        self.collectionPicker: CollectionPicker = CollectionPicker()
        self.session: Session = Session()
        self.ragChatImpl: RAGChatImpl = RAGChatImpl()
        self.fileList: FileList = FileList()
        self.metadataPicker: MetadataPicker = MetadataPicker()
        self.cfg: Config = cfg or Config()
        self.helpers: Helpers = helpers or Helpers()
        self.pretty: PrettyWriter = pretty or PrettyWriter()
        self.tokenBudget: TokenBudget = TokenBudget()

        # load allowed strategies
        self.allowed_strategies: list[Any] = self.cfg.get_list("_ALLOWED_STRATEGIES")
        # Fail fast on misspelled flow keys, invalid values or unknown flow names.
        FlowConfig.validate_flow_config(self.cfg)
        self.allowed_orchestration_flows: list[str] = FlowConfig.allowed_flow_names(
            self.cfg
        )
        self.allowed_debug_levels: dict[str, Any] = self.cfg.get_dict(
            "_ALLOWED_DEBUG_LEVELS"
        )

        # derive prompt_map from COMMAND_SPECS for help/printing
        self.prompt_map: dict[str, dict[str, str]] = {
            name: {"prompt": spec["prompt"], "section": spec["section"]}
            for name, spec in self.COMMAND_SPECS.items()
            if "prompt" in spec and "section" in spec
        }

        # initial defaults
        self._load_startup_strategy()
        self.applyOrchestrationFlowDefaults(
            self._default_orchestration_flow(),
            session=self.session,
        )
        # Later changes overwrite the configured level, so keep it as the default.
        self._startup_debug: dict[str, str] = {
            "debug_level": str(self.session.debug_level or 0),
            "debug_mode": self.session.debug_mode or "le",
        }
        self._startup_line_size: Any = self.cfg.get("TERMINAL_LINE_SIZE")

    def _load_startup_strategy(self) -> None:
        """Load the configured strategy, including its collection."""
        strategy = (
            str(self.cfg.get_str("_ACTIVE_CHUNK_SELECT_STRATEGY") or "").strip().upper()
        )
        if strategy not in self.allowed_strategies:
            print(
                f"⚠ Invalid _ACTIVE_CHUNK_SELECT_STRATEGY {strategy!r}. "
                f"Allowed: {self.allowed_strategies}"
            )
            return
        self.session.collection_name = self._base_defaults(strategy)
        self._warn_strategy_context()
        self.reset_things()

    def _default_orchestration_flow(self) -> str:
        return FlowConfig.default_flow_name(
            self.cfg, list(self.allowed_orchestration_flows) or None
        )

    def _response_languages(self) -> list[str]:
        # Build the language list from ACTIVE_LANGUAGES so all language-aware
        # modules share the same activation source of truth.
        lang_map: dict[str, str] = get_lang_code_to_name(self.cfg)
        iso_codes: set[str] = set(get_active_language_codes(self.cfg))
        names: list[str] = sorted(
            {lang_map.get(code, code).lower() for code in iso_codes}
        )
        if "english" not in names:
            names.insert(0, "english")
        return names

    # ——— Utility: type casting ———

    # ——— Printing current values ———

    def print_values(self, session: Session | None = None) -> None:
        """Print all settings, for service logs without a flow editor."""
        print(self._format_settings(self.session_values(session)))
        print()

    def show_settings(self) -> None:
        """Print the settings that the flow does not show, as listed by ``chat``."""
        print(
            self._format_settings(
                self.session_values(),
                flow_settings=False,
                line_width=self._line_width(),
            )
        )
        print()

    @staticmethod
    def _line_width() -> int:
        columns = shutil.get_terminal_size((SETTINGS_LINE_WIDTH + 1, 24)).columns - 1
        return min(SETTINGS_LINE_WIDTH, columns)

    def format_session_snapshot(self, session: Session | None = None) -> str:
        """Format user-facing settings only, using the same layout as the CLI."""
        text = self._format_settings(self.session_values(session))
        plain = re.sub(r"\x1b\[[0-9;]*m", "", text).strip()
        return (
            "\n\n---\n**Session settings (invalid request was not applied):**\n"
            f"```text\n{plain}\n```"
        )

    # ——— Asking for values interactively ———

    def _marks(self, tok: str) -> AbstractContextManager[None]:
        """Mark the setting's current and default value in the pickers opened inside."""
        return marked_values(lambda: (self._value_text(tok), self._default_text(tok)))

    def _flow_name(self, tok: str) -> str:
        """Return the name under which the flow shows a setting, or an empty string."""
        names = [
            alias for alias, name in self._FRIENDLY_TOKEN_MAP.items() if name == tok
        ]
        return next(
            (name for name in (tok, *names) if FlowVisionalizer.setting_steps(name)), ""
        )

    def _value_text(self, tok: str) -> str:
        """Return the effective value of a setting as the editors show it."""
        tok = self._normalize_token(tok)
        if name := self._flow_name(tok):
            return FlowVisionalizer.setting_text(name, *self._effective_flow())
        value = self.session_values().get(tok)
        return (
            ""
            if value is None
            else str(value).lower() if isinstance(value, bool) else str(value)
        )

    def _default_text(self, tok: str) -> str:
        """Return the value that a setting has without session changes, if it has one."""
        tok = self._normalize_token(tok)
        if tok in self._startup_debug:
            return self._startup_debug[tok]
        if tok == "strategy":
            return str(self.cfg.get_str("_ACTIVE_CHUNK_SELECT_STRATEGY") or "").upper()
        if tok == "terminal_line_size":
            return str(self._resolve_terminal_line_size(raw=self._startup_line_size))
        if tok in _LIST_PICKERS:
            return ""
        session = self.session
        self.session = copy(session)
        try:
            with redirect_stdout(io.StringIO()):
                if tok in STRATEGY_DEFAULT_TOKENS:
                    self._restore_strategy_default(tok)
                else:
                    self._clear(tok)
                return self._value_text(tok)
        finally:
            self.session = session

    def _open(self, tok: str) -> None:
        """Open one setting: a list has its own picker, others are changed in an editor."""
        if tok in _LIST_PICKERS:
            try:
                with self._marks(tok):
                    self._pick_listed(tok)
            except PickerCancelled:
                return
            except FilterRemoved:
                self._clear(tok)
        elif tok == "orchestrator_flow":
            self.edit_flow(tok)
        elif tok != "web_search" and (name := self._flow_name(tok)):
            self.edit_flow(name)
        elif tok in self.COMMAND_SPECS:
            self.edit_settings(tok)
        else:
            print(f"⚠ Unknown setting: {tok}")

    def pick_path(self, session: Session) -> bool:
        """Open the path picker for a summary, applying only a selection."""
        return self._pick_file(session, "path")

    # ——— Chat name discovery ———

    def _list_chat_names(self, collection_name: str) -> list[str]:
        """Return sorted unique chat names found in the history directory for the given collection.

        History is shared across embedders, so files are matched by the base
        collection name (Test_snowflake -> Test_<chat>_Query.txt).
        """
        history_dir = self.hist.path
        if not collection_name or not os.path.isdir(history_dir):
            return []
        prefix = HistoryManager.key(collection_name, "")
        suffixes = ("_Query.txt", "_Settings.txt")
        names: set[str] = set()
        for fname in os.listdir(history_dir):
            if not fname.startswith(prefix):
                continue
            for sfx in suffixes:
                if fname.endswith(sfx):
                    chat = fname[len(prefix) : -len(sfx)]
                    if chat:
                        names.add(chat)
                    break
        return sorted(names)

    def _normalize_token(self, token: str) -> str:
        """Map friendly aliases to canonical command tokens."""
        key = str(token or "").strip().lower()
        return self._FRIENDLY_TOKEN_MAP.get(key, key)

    # ——— Parsing and applying commands ———

    def handle(self, raw: str) -> List[Cmd]:
        """Parse ``name``, alone on the line, or one or more ``name=value``."""
        line = raw.strip()
        if match := self.name_regex.fullmatch(line):
            name = self._normalize_token(match.group(1) or match.group(2))
            return [Cmd({"c": "chat", "f": "flow", "h": "help"}.get(name, name), "!")]
        out: List[Cmd] = []
        for part in self.split_regex.split(line):
            if match := self.assign_regex.fullmatch(part.strip()):
                value = match.group(2).strip().strip("'\"")
                out.append(Cmd(self._normalize_token(match.group(1)), "=", value))
        return out

    def hint(self, raw: str) -> str:
        """Say what to enter instead of a line that handle() does not accept."""
        match = self.removed_regex.fullmatch(raw.strip())
        if match is None:
            return "Enter chat, flow, the name of a setting, name=value or help. For a question, press ↵ first."
        name, operator, _ = match.groups()
        if name is None:
            return "Flow steps are changed in flow."
        if operator == "*":
            return f"Enter {name} to choose a value, or {name}=VALUE."
        return f"Enter {name} to restore its default or remove its filter."

    def apply(self, cmd: Cmd) -> None:
        """Apply a parsed command: set (=), restore (-) or open (!) a setting."""
        tok = self._normalize_token(cmd.token)
        if cmd.op == "=":
            self._set(tok, cmd.payload)
        elif cmd.op == "-":
            self._clear(tok)
        elif tok == "flow":
            self.edit_flow()
        elif tok == "chat":
            self.edit_settings()
        elif tok == "help":
            self.help()
        else:
            self._open(tok)

    # ——— Editors for the flow and the chat settings ———

    def show_flow(self) -> None:
        """Print the flow chart with the current settings, without running a query."""
        profile, preview = self._effective_flow()
        FlowVisionalizer(self.pretty, include_answer=True).chart(profile, preview)

    def edit_flow(self, setting: str = "") -> None:
        """Open the flow in an editor, at one of its settings if given."""
        if not self._can_edit():
            self.show_flow()
            return

        def flow() -> str:
            with redirect_stdout(io.StringIO()):
                return str(self._effective_flow()[0].name)

        editor = FlowEditor(
            flow=flow,
            rows=self._quietly(self.flow_rows),
            renderer=lambda width: FlowVisionalizer(
                self.pretty, include_answer=True, width=width
            ),
            **self._editor_actions(),
        )
        if setting:
            editor.open_at(setting)
        editor.run()
        if editor.keep:
            self.show_flow()

    def edit_settings(self, setting: str = "") -> None:
        """Open the chat settings in an editor, at one of them if given."""
        if not self._can_edit():
            self.show_settings()
            return
        editor = SettingsListEditor(
            rows=self._quietly(self.settings_rows),
            pickers=_LIST_PICKERS,
            **self._editor_actions(),
        )
        if setting:
            editor.open_at(setting)
        while name := editor.run():
            self.apply(Cmd(name, "!"))
            editor.refresh()
        if editor.keep:
            self.show_settings()

    @staticmethod
    def _can_edit() -> bool:
        if sys.stdin.isatty() and sys.stdout.isatty():
            return True
        print(
            "⚠ Changing settings here needs an interactive terminal; showing the values instead."
        )
        return False

    @staticmethod
    def _quietly(load: Callable[[], list[Any]]) -> Callable[[], list[Any]]:
        """Drop console output, which would corrupt the full-screen display."""

        def loaded() -> list[Any]:
            with redirect_stdout(io.StringIO()):
                return load()

        return loaded

    def _editor_actions(self) -> dict[str, Any]:
        """Return the actions shared by the settings and flow editors."""
        query_sources = tuple(FlowConfig.allowed_query_sources(self.cfg))
        options: dict[str, tuple[str, ...]] = {
            "main_retrieval_query_source": query_sources,
            "secondary_guardrail_query_source": query_sources,
            "reranking_query_source": query_sources,
            "fetch_page_content": ("snippets only", "fetch pages"),
            "orchestrator_flow": tuple(self.allowed_orchestration_flows),
            "strategy": tuple(self.allowed_strategies),
            "query_rewrite": REWRITE_MODES,
            "retrieval_language": tuple(
                mode.lower() for mode in FlowConfig.RETRIEVAL_LANGUAGE_MODES
            ),
            "preferred_response_language": tuple(self._response_languages()),
            "confidence_evaluation": QualityDimensionEvaluator.MODES,
            "web_search": ("local_only", "local_and_web", "web_only"),
            "summary_length": tuple(ContextSummarizer.LENGTH_INSTRUCTIONS),
            "debug_level": tuple(
                str(level) for level in self.allowed_debug_levels.values()
            ),
            "debug_mode": ("le", "ge", "is"),
        }
        descriptions: dict[tuple[str, str], str] = {
            ("debug_mode", "le"): "Show messages at or below the selected level.",
            ("debug_mode", "ge"): "Show messages at or above the selected level.",
            ("debug_mode", "is"): "Show messages at the selected level only.",
            ("web_search", "local_only"): "Search only your documents.",
            (
                "web_search",
                "local_and_web",
            ): "Search your documents and the web (DuckDuckGo). Your question is sent to the internet.",
            (
                "web_search",
                "web_only",
            ): "Search only the web (DuckDuckGo). Your question is sent to the internet.",
            (
                "query_rewrite",
                "salient",
            ): "Resolve references such as 'it' from the chat.",
            (
                "query_rewrite",
                "salient_fallback",
            ): "Resolve references from the chat; if that fails, try the latest answer.",
            (
                "query_rewrite",
                "last_answer",
            ): "Complete the question from the latest answer only.",
            ("query_rewrite", "off"): "Search with the question as entered.",
            (
                "retrieval_language",
                "english",
            ): "Translate the question to English before searching.",
            (
                "retrieval_language",
                "native",
            ): "Keep the language of the question. Needs a multilingual embedder and reranker.",
            ("confidence_evaluation", "off"): "No additional checks.",
            (
                "confidence_evaluation",
                "heuristic",
            ): "Show measurements of the search results; no model call.",
            (
                "confidence_evaluation",
                "llm",
            ): "Let a model rate the text of the answer.",
            (
                "confidence_evaluation",
                "both",
            ): "Show the measurements and the rating by a model.",
            (
                "fetch_page_content",
                "snippets only",
            ): "Use only the snippets of the search results; fast.",
            (
                "fetch_page_content",
                "fetch pages",
            ): "Fetch the full pages found; slower, but more content.",
            (
                "flow",
                "",
            ): "Retrieval, reranking and answer settings are shown at the flow step they affect.",
        }
        for label, level in self.allowed_debug_levels.items():
            descriptions["debug_level", str(level)] = str(label)
        for name in self.allowed_strategies:
            preset = self.cfg.get_dict(f"_STRATEGIES.{name}", {})
            descriptions["strategy", str(name)] = (
                f"Sets context_chunks={preset.get('final_chunks_to_llm')}, "
                f"fetch_k={preset.get('retriever_k')}, threshold={preset.get('threshold')}, "
                f"file_cap={preset.get('filelim')}, the weights, sampling and history values."
            )
        texts = self._explanations()
        for name, profile in FlowConfig.load_flow_map(self.cfg).items():
            descriptions["orchestrator_flow", name] = str(
                profile.get("explanation", "")
            ).strip()

        def apply(name: str, operator: str, value: str) -> str:
            if name == "debug_level" and operator == "=":
                # A bare level would reset the comparison mode.
                value = f"{self.session.debug_mode or 'le'} {value}"
            printed = io.StringIO()
            with redirect_stdout(printed):
                self.apply(Cmd(name, operator, value))
            text = re.sub(r"\x1b\[[0-9;]*m", "", printed.getvalue()).strip()
            return text.split("\n", 1)[0]

        def choices(name: str) -> tuple[str, ...]:
            return options.get(name, ())

        def explain(name: str, value: str) -> str:
            return descriptions.get((name, value)) or texts.get(name, "")

        return {
            "apply": apply,
            "choices": choices,
            "explain": explain,
            "default": self._default_text,
        }

    def flow_rows(self) -> list[FlowRow]:
        """Return the current flow rows, for comparison with show_flow_changes()."""
        return FlowVisionalizer(self.pretty, include_answer=True).rows(
            *self._effective_flow()
        )

    def show_flow_changes(self, before: list[FlowRow]) -> None:
        """Print the flow rows that changed since ``before``, unless the overview is off."""
        if self.session.flow_visualizer:
            FlowVisionalizer(self.pretty, include_answer=True).show_changes(
                before, self.flow_rows()
            )

    def _effective_flow(self) -> tuple[Any, Session]:
        """Resolve the flow as the next turn would, without changing the session."""
        preview = copy(self.session)
        overrides = self.ragChatImpl.orchestrator.orchestratorOverrides
        profile = overrides.resolve_effective_flow_profile_for_session(
            preview, overrides.resolve_orchestration_flow_profile(preview)
        )
        return profile, preview

    # ——— Resetting on collection change ———

    def _print_metadata_filters(self) -> None:
        mf = self.session.metadata_filters or {}
        if not mf:
            print("[metadata] (none)")
        else:
            pairs = "  ".join(describe(k, v) for k, v in mf.items())
            print(f"[metadata] {pairs}")

    def reset_things(self):
        if self.session.file_name or self.session.file_path:
            print("⚠ File / path filter cleared")
            self.session.file_name, self.session.file_path = None, None
            self.session.file_path_select = None
        # Drop the FileList pointer too, otherwise `file`/`path` would still
        # report the previous collection's selection after a switch.
        self.fileList.clear_current()
        if self.session.metadata_filters:
            print("⚠ Metadata filters cleared")
            self.session.metadata_filters = {}
        self.hist.load(
            HistoryManager.key(self.session.collection_name, self.session.chat_name),
            "Query",
        )
        self.hist.load(
            HistoryManager.key(self.session.collection_name, self.session.chat_name),
            "Settings",
        )

    # ——— Help ———

    def _explanations(self) -> dict[str, str]:
        """Return the explanation of every setting, for the editors and ``help``."""
        return {
            **FLOW_SWITCH_PROMPTS,
            **{
                key: meta["prompt"]
                for key, meta in self.prompt_map.items()
                if key != "help"
            },
        }

    def help(self) -> None:
        """Explain all settings and commands; the commands come last to stay visible."""
        print(self._format_help(self._explanations(), self._line_width()))
        print(
            f"\n  ▶ {GREEN}Settings commands{RESET}\n"
            "      chat or c:     show and change the settings in chat\n"
            "      flow or f:     show and change the settings in flow; [F23] marks a step\n"
            "      name           open one setting, e.g. strategy\n"
            "      name=value     set it directly, e.g. top_k=20 temperature=0.2\n"
            "      ↵              back to entering questions\n"
            f"\n  ▶ {GREEN}Keys in chat and flow{RESET}\n"
            "      Enter change   Del default or remove   k keep in terminal   Esc close\n"
            f"\n  ▶ {GREEN}Commands instead of a question{RESET}\n"
            "      new: question                  start a new topic\n"
            "      summarize: or s: [file]        summarize a file; summary: is the same\n"
            "      chat: or c:   flow: or f:      change settings\n"
            "      back: or b:                    back to the settings commands\n"
            "      clear: or cl:                  clear the terminal\n"
            "      help: or h:                    show this help\n"
        )

    # ——— Bool helpers ———
