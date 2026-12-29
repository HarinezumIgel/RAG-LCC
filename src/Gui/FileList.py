import ntpath
import os
from collections.abc import Iterable
from dataclasses import dataclass
from typing import Any, List, Optional

from InquirerPy import inquirer as _inquirer  # type: ignore[attr-defined]
from InquirerPy.base.control import Choice  # type: ignore[attr-defined]

inquirer: Any = _inquirer
from Commons.SingletonMixin import SingletonMixin
from Gui.Picker import RETURN_LABEL, PickerCancelled, pick_value


# ——— record for each file entry, now scoped by store ———
@dataclass
class FileEntry:
    store: str
    file: str  # filename only (no path)
    path: str  # full filesystem path (local files only, no http:// or https://)
    usage: str  # "File" or "DocSelect"


class FileList(SingletonMixin):
    """Tracks local file history for interactive file/path picker commands.

    Only local filesystem paths are stored. Web URLs (http://, https://) are
    automatically rejected since they cannot be used for ChromaDB collection
    filtering (file= and path= commands scope retrieval to specific local files).
    """

    def __init__(self):
        if self._initialized:
            return
        self._initialized = True

        self.entries: List[FileEntry] = []
        self.cur: Optional[FileEntry] = None
        self.current_store: Optional[str] = None
        self.usage: str = "File"

    def set_usage(self, usage: str):
        if usage not in ("File", "DocSelect"):
            raise ValueError("usage must be 'File' or 'DocSelect'")
        self.usage = usage

    def set(
        self,
        store: str,
        usage: str,
        file: str,
        path: str,
    ):
        if usage not in ("File", "DocSelect"):
            raise ValueError("usage must be 'File' or 'DocSelect'")

        # Normalize early
        file_stripped: str = file.strip()
        path_stripped: str = path.strip()

        # Reject empty/whitespace or Chat Context entries
        if not file_stripped or not path_stripped:
            return
        file = file_stripped
        path = path_stripped

        # Reject web URLs — file history is only for local files that can be
        # searched in ChromaDB collections. Web sources come from live queries.
        if path.startswith("http://") or path.startswith("https://"):
            return

        # Deduplication check
        if not any(
            e.store == store and e.file == file and e.path == path and e.usage == usage
            for e in self.entries
        ):
            entry = FileEntry(store, file, path, usage)
            self.entries.append(entry)
            self.cur = entry
            self.current_store = store

    def clear_current(self) -> None:
        """Drop the active file selection."""
        self.cur = None
        self.current_store = None

    def _listed_files(self, store: str, indexed: Iterable[str]) -> List[FileEntry]:
        """Return the files of the collection, those used in this session first.

        ``indexed`` holds the paths in the collection. Without them, as when it
        cannot be read, only the files used with this store are known.
        """
        used = [e for e in self.entries if e.store == store and e.usage == "File"]
        remaining = {os.path.normcase(os.path.normpath(path)): path for path in indexed}
        if not remaining:
            return used
        listed = [
            e
            for e in used
            if remaining.pop(os.path.normcase(os.path.normpath(e.path)), None)
        ]
        others = [
            FileEntry(store, ntpath.basename(path), path, "File")
            for path in remaining.values()
        ]
        return listed + sorted(others, key=lambda e: (e.file.lower(), e.path))

    def select_filename_inline(
        self,
        store: Optional[str] = None,
        *,
        removable: bool = False,
        indexed: Iterable[str] = (),
    ) -> Optional[FileEntry]:
        """Pick a used or indexed file; raise FilterRemoved if the filter should go."""
        store = store or self.current_store
        if not store:
            raise RuntimeError("No store specified")
        choices: list[dict[str, Any]] = [
            {"name": f"{e.file} @ {e.path}", "value": e}
            for e in self._listed_files(store, indexed)
        ]
        if not choices and not removable:
            print(
                "⚠ No files to choose from: this collection lists none, and no answer has used one yet.\n"
                "  To name one: s: NAME to summarize it, or file=NAME in the settings to pin it."
            )
            return None
        try:
            return pick_value(
                inquirer,
                message="Choose a file (files used in this session come first):",
                choices=choices,
                removable=removable,
                instruction="Use ↑/↓ to navigate, Enter to pick",
            )
        except PickerCancelled:
            return None

    def _browse_and_select(
        self, store: Optional[str] = None, start_path: Optional[str] = None
    ) -> List[FileEntry]:
        store = store or self.current_store
        if not store:
            raise RuntimeError("No store specified")
        current = os.path.abspath(start_path or ".")
        selected: List[FileEntry] = []

        while True:
            actions = [
                Choice("select", name="Select files here"),
                Choice("down", name="Go into subdirectory"),
            ]
            if os.path.dirname(current) != current:
                actions.append(Choice("up", name="Go up to parent"))
            actions.append(Choice("done", name="Finish"))
            actions.append(Choice(None, name=RETURN_LABEL))

            action = inquirer.select(
                message=f"📁 Current: {current}", choices=actions
            ).execute()
            if action is None:
                return []

            if action == "select":
                files = [
                    f
                    for f in os.listdir(current)
                    if os.path.isfile(os.path.join(current, f))
                    and not f.startswith(".")
                ]
                if not files:
                    print("  (no files here)")
                    continue
                picks = inquirer.checkbox(
                    message="Tick files to process:",
                    choices=[*files, Choice(None, name=RETURN_LABEL)],
                ).execute()
                if None in picks:
                    return []
                for fname in picks:
                    fpath = os.path.join(current, fname)
                    entry = FileEntry(store, fname, fpath, "DocSelect")
                    selected.append(entry)

            elif action == "down":
                dirs = [
                    d
                    for d in os.listdir(current)
                    if os.path.isdir(os.path.join(current, d)) and not d.startswith(".")
                ]
                if not dirs:
                    print("  (no subdirectories here)")
                    continue
                try:
                    choice = pick_value(
                        inquirer, message="Choose a subdirectory:", choices=dirs
                    )
                except PickerCancelled:
                    return []
                current = os.path.join(current, choice)

            elif action == "up":
                current = os.path.dirname(current)

            else:  # done
                break

        for entry in selected:
            if entry not in self.entries:
                self.entries.append(entry)
        return selected

    def select(
        self,
        store: Optional[str] = None,
        usage: Optional[str] = None,
        start_path: Optional[str] = None,
        *,
        removable: bool = False,
        indexed: Iterable[str] = (),
    ) -> Optional[List[FileEntry]]:
        selected_usage = usage if usage is not None else self.usage
        if selected_usage == "File":
            pick = self.select_filename_inline(
                store=store, removable=removable, indexed=indexed
            )
            if pick:
                self.current_store = store or self.current_store
                self.set_usage(selected_usage)
            return [pick] if pick else None

        if selected_usage == "DocSelect":
            picks = self._browse_and_select(store=store, start_path=start_path)
            if picks:
                self.current_store = store or self.current_store
                self.set_usage(selected_usage)
            return picks

        raise ValueError(f"Unknown usage: {selected_usage}")
