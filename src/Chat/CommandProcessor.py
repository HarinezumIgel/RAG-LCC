# Local module imports
import os
import re
from typing import Any

from Chat.QueryParts import Cmd, QueryParts
from Chat.RAGChatImpl import RAGChatImpl
from Config.Config import Config
from Globals.Session import Session
from Gui.Colors import (BOLD, CHAT_COMMAND, FLOW_COMMAND, MAGENTA,
                        MUTED_ORANGE, ORANGE, RED, RESET, TURQUOISE, YELLOW)
from Gui.HistoryManager import HistoryManager
from Helpers.ChromaDBHelper import ChromaDBHelper
from Helpers.FilterConditions import describe


# ——— your processor, now no longer requires constructor args ———
class CommandProcessor:
    def __init__(self) -> None:
        # now initialize your own helpers
        self.ragChatImpl: RAGChatImpl = RAGChatImpl()
        self.chromaDBHelper: ChromaDBHelper = ChromaDBHelper()
        self.queryParts: QueryParts = QueryParts()
        self.cfg: Config = Config()
        self.session: Session = self.queryParts.session

        # load allowed strategies
        self.allowed_strategies: list[Any] = self.cfg.get_list("_ALLOWED_STRATEGIES")
        self.hist: HistoryManager = HistoryManager()
        _raw_size: Any = self.cfg.get("TERMINAL_LINE_SIZE")
        if isinstance(_raw_size, dict):
            from typing import cast as _cast

            from Helpers.DebugHelper import DebugHelper as _DH

            _size_dict: dict[str, Any] = _cast(dict[str, Any], _raw_size)
            _key = "debug" if _DH.level(self.cfg) > 0 else "no_debug"
            self.terminal_line_size: int = int(
                _size_dict.get(_key, _size_dict.get("debug", 160))
            )
        else:
            self.terminal_line_size: int = (
                int(_raw_size) if _raw_size is not None else 160
            )

    def configure_and_query(self) -> Session:
        """Run settings commands until the user leaves them with a question to answer."""
        while True:
            self._configure()
            if self._ask_question():
                return self.session

    def _configure(self) -> None:
        """Read and apply settings commands until an empty line."""
        print(
            f"{MAGENTA}{BOLD}Settings commands{RESET}{MAGENTA}  (they change how your questions are answered)\n"
            f"  {CHAT_COMMAND}chat  or c:{MAGENTA}   collection, pinned file, metadata filter, web search, history, summary, display, debug\n"
            f"  {FLOW_COMMAND}flow  or f:{MAGENTA}   retrieval, reranking and answer settings\n"
            f"  name          open one setting, e.g. strategy\n"
            f"  name=value    set it directly, e.g. strategy=narrow\n"
            f"  help  or h:   explain all settings\n"
            f"  ↵             back to entering questions{RESET}"
        )
        self._load_history("Settings")
        while True:
            raw = self.hist.prompt(" 🛠️  Settings>").strip()
            if not raw:
                return
            cmds = self.queryParts.handle(raw)
            if cmds:
                self._apply(cmds)
            else:
                print(
                    f"{ORANGE}    Not a settings command. {self.queryParts.hint(raw)}\n{RESET}"
                )
            self._save_history("Settings")

    def _apply(self, cmds: list[Cmd]) -> None:
        """Apply settings commands and show the flow steps they changed."""
        flow_before = self.queryParts.flow_rows()
        for cmd in cmds:
            self.queryParts.apply(cmd)
        self.queryParts.show_flow_changes(flow_before)

    def _load_history(self, usage: str) -> None:
        self.hist.load(
            HistoryManager.key(self.session.collection_name, self.session.chat_name),
            usage,
        )

    def _save_history(self, usage: str) -> None:
        self.hist.save(
            HistoryManager.key(self.session.collection_name, self.session.chat_name),
            usage,
        )

    @staticmethod
    def _question_command(text: str) -> tuple[str, str]:
        """Return the command and argument of a line typed instead of a question.

        Short forms need the colon, and ``s:`` a space before its argument, so
        that questions and Windows paths are not mistaken for commands.
        """
        names = {
            "c": "chat",
            "f": "flow",
            "s": "summarize",
            "summary": "summarize",
            "cl": "clear",
            "b": "back",
            "h": "help",
        }
        line = text.strip()
        if match := re.fullmatch(
            r"(c|f|s|cl|b|h|chat|flow|summarize|summary|clear|back|help):"
            r"|(b|chat|flow|summarize|summary|clear|back|help)[?!]?",
            line,
            re.IGNORECASE,
        ):
            name = (match.group(1) or match.group(2)).lower()
            return names.get(name, name), ""
        if match := re.fullmatch(
            r"(?:s:\s|summar(?:ize|y):)\s*(.+)", line, re.IGNORECASE
        ):
            return "summarize", match.group(1)
        return "", line

    def _ask_question(self) -> bool:
        """Read a question into the session; return False to go back to the settings."""
        rewrite_hint = (
            "  new: your question                 start a new topic\n"
            if self.session.use_chat_context
            else ""
        )
        print(
            f"{MUTED_ORANGE}{BOLD}Enter your question{RESET}{MUTED_ORANGE}, or one of these commands:\n"
            f"{rewrite_hint}"
            f"  summarize: or s: [file or path]    summarize a file; without one, the pinned file or one from a list\n"
            f"  {CHAT_COMMAND}chat: or c:{MUTED_ORANGE}   {FLOW_COMMAND}flow: or f:{MUTED_ORANGE}          change settings, then return here\n"
            f"  back: or b:                        back to the settings commands\n"
            f"  clear: or cl:                      clear the terminal\n"
            f"  help: or h:                        explain all commands and settings\n"
            f"  ↵ without a question               quit RAGChat{RESET}"
        )
        while True:
            self._load_history("Query")
            query = self.hist.prompt(
                f"{self._notices()}{YELLOW}{BOLD}💬 Your question>{RESET}  "
            ).strip()
            print()
            self._save_history("Query")
            command, argument = self._question_command(query)
            if command == "back":
                return False
            if command in ("chat", "flow", "help"):
                self._apply([Cmd(command, "!")])
                continue
            if command == "summarize":
                query = f"summarize: {argument}".strip()
            elif command == "clear":
                query = "clear:"
            self.session.query = query
            return True

    def _notices(self) -> str:
        """Describe active web search, pins and filters on a line of their own."""
        web_mode = str(os.environ.get("WEB_SEARCH_MODE", "0")).strip().lower()
        web_active = self.session.web_search and web_mode == "1"
        web_only = web_active and getattr(self.session, "retrieve_mode", None) == "WEB"
        web_prefix = (
            f"{RED}{BOLD}🌐 Internet search is ON — web only, local indexes skipped.{RESET}  "
            if web_only
            else (
                f"{RED}{BOLD}🌐 Internet search is ON — web + local indexes.{RESET}  "
                if web_active
                else ""
            )
        )
        # File/path filter and metadata filter are independent notices.
        file_prefix = ""
        if self.session.file_name or self.session.file_path:
            pinned = self.session.file_path or self.session.file_name
            file_prefix = (
                f"{TURQUOISE}{BOLD}🔍 Pinned document (chat and summarize): "
                f"{pinned}{RESET}  "
            )
        meta_prefix = ""
        if self.session.metadata_filters:
            pairs = "  ".join(
                describe(k, v) for k, v in self.session.metadata_filters.items()
            )
            meta_prefix = f"{TURQUOISE}{BOLD}🔍 Metadata filter ON: {pairs}{RESET}  "
        # Notices (web / file / metadata) share one line; query prompt goes below.
        notices = f"{web_prefix}{file_prefix}{meta_prefix}".rstrip()
        return f"{notices}\n" if notices else ""

    def help(self) -> None:
        self.queryParts.help()
