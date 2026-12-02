# Local module imports
import os
from typing import Any, Tuple

from chromadb.api import ClientAPI
from chromadb.config import Settings
from chromadb.errors import NotFoundError

from chromadb import Collection, PersistentClient
from Commons.Exceptions import (ChromaInstallCurrentEmbeddingsMismatch,
                                CollectionNotFoundError, EmbedModelMismatch,
                                InvalidCollectionName)
from Config.Config import Config
from Gui.Colors import GREEN, RED
from Gui.PrettyWriter import PrettyWriter
from Helpers.FileUtils import FileUtils
from Helpers.Helpers import Helpers


class ChromaDBHelper:
    def __init__(
        self,
        *,
        cfg: Config | None = None,
        pretty: PrettyWriter | None = None,
    ) -> None:
        # Initialize helper instances
        self.pretty: PrettyWriter = pretty or PrettyWriter()
        self.cfg: Config = cfg or Config()
        self.helpers: Helpers = Helpers(cfg=self.cfg, pretty=self.pretty)
        self.fileUtils: FileUtils = FileUtils()
        self.persist_dir: str = self.cfg.get_str("_CHROMA_DB_DIR")
        self.collection_name: str = ""

    def _disable_chroma_db_telemetry(self) -> Settings:
        return Settings(anonymized_telemetry=False)

    def _persistent_chroma_client(self, persist_dir: str) -> ClientAPI:
        settings: Settings = self._disable_chroma_db_telemetry()
        return PersistentClient(path=persist_dir, settings=settings)

    def get_or_create_collection(
        self, client: ClientAPI, collection_name: str
    ) -> Collection:
        """
        Get or create a Chroma collection with HNSW index settings optimized for cosine similarity.
        """
        return client.get_or_create_collection(
            name=collection_name,
            metadata={
                "hnsw:space": "cosine",
                # More neighbors explored during index construction (balance accuracy vs speed)
                "hnsw:construction_ef": self.cfg.get_int(
                    f"{self.helpers.get_chroma_config_slot()}.NEIGHBORS_ON_LOAD"
                ),
                # Maximum links per node in HNSW graph (32 is typical)
                "hnsw:M": 32,
                # More neighbors explored during search for better recall
                "hnsw:search_ef": self.cfg.get_int(
                    f"{self.helpers.get_chroma_config_slot()}.NEIGHBORS_RETRIEVE"
                ),
            },
        )

    def chroma_coll_name_and_mkdir_or_del(
        self, mode: str, collection_name: str | None = None
    ) -> Tuple[str, str]:
        """Returns the ChromaDB collection name based on the given chunk selection strategy.
        Depending on the mode, it either creates the directory, deletes it, or does nothing.
        """
        self.collection_name, theDirectory = self.change_chroma_collection(
            collection_name
        )

        theDirectory: str = os.path.join(
            self.cfg.get_str("_CHROMA_DB_DIR"), self.collection_name
        )

        if mode == "delete":
            if os.path.exists(theDirectory):
                if self.fileUtils.delete_file_or_dir(theDirectory):
                    self.pretty.write(
                        "I", "Info", f"Deleted Chroma DB directory {theDirectory}."
                    )
        elif mode == "create":
            if os.makedirs(theDirectory, exist_ok=True):
                self.pretty.write(
                    "I", "Info", f"Created Chroma DB directory {theDirectory}."
                )
        else:
            self.pretty.write(
                "E",
                "Error",
                f"No or wrong {str(mode)} for chroma collection {self.collection_name} given",
            )
        return self.collection_name, theDirectory

    def _validate_collection_name(self, name: str) -> None:
        """
        Raise InvalidCollectionName if *name* looks like a file-system path
        (contains '/', '\\', or ':').
        """
        if any(ch in name for ch in ("/", "\\", ":")):
            self.pretty.write(
                "E",
                "Collection name",
                f"'{name}' looks like a file-system path. "
                f"Please provide a plain collection name without path separators "
                f"(e.g. 'Test', not 'C:\\\\path\\\\to\\\\Test' or './Test').",
                color=RED,
            )
            raise InvalidCollectionName(name)

    def change_chroma_collection(
        self, collection_name: str | None = None, print: bool = False
    ) -> Tuple[str, str]:
        """
        Determine the active Chroma collection name and directory.
        Preference order: session parameter > config COLLECTION > error.
        The config COLLECTION (also set by --collection) is a base name; the
        active embedder is appended (Test -> Test_snowflake), see
        Helpers.embedder_collection_name. Session names are used as given.
        """
        if collection_name is not None:
            # Use session-provided collection name
            self._validate_collection_name(collection_name)
            self.collection_name = collection_name
        elif (
            self.cfg.get("COLLECTION") is not None
            and self.cfg.get_str("COLLECTION") != ""
        ):
            # Fall back to configured default
            raw = self.helpers.embedder_collection_name()
            self._validate_collection_name(raw)
            self.collection_name = raw
            self.pretty.write(
                "I",
                "Chroma Collection",
                f"Using collection: {self.collection_name}",
            )
        else:
            # No collection specified
            self.pretty.write(
                "E",
                "Chroma Collection",
                "No chroma collection given as default or argument. Pass by argument --collection or define  ./Configuration/Config_Global.py. Key: COLLECTION",
                color=RED,
            )

        if print:
            self.pretty.write(
                "O",
                "Chroma Collection",
                f"Using Chroma DB collection {self.collection_name}",
                color=GREEN,
            )

        theDirectory: str = os.path.join(
            self.cfg.get_str("_CHROMA_DB_DIR"), self.collection_name
        )
        return self.collection_name, theDirectory

    def clean_metadata(self, meta: Any) -> dict[str, str | int | float | bool]:
        """
        Filter and convert metadata for Chroma compatibility.
        Removes None values and converts unsupported types to strings.
        """
        if not isinstance(meta, dict):
            return {}

        meta_dict: dict[str, Any] = dict(meta)  # type: ignore[reportUnknownArgumentType]
        cleaned: dict[str, str | int | float | bool] = {}
        for k, v in meta_dict.items():
            if v is None:
                continue
            # Keep supported types as-is
            if isinstance(v, (bool, int, float, str)):
                cleaned[k] = v
            else:
                # Convert complex types to string representation
                cleaned[k] = str(v)
        return cleaned

    def get_chroma_client_and_collection(
        self,
        persist_directory: str,
        collection_name: str,
        stamp: bool = False,
        *,
        create_if_missing: bool = True,
    ) -> Tuple[ClientAPI, Collection]:
        """
        Initialize Chroma client and get or create a collection with cosine similarity.

        Match ``embed_alias`` against ``_ACTIVE_EMBED`` and check ``embed_bits``.
        The effective ``embed_model`` may differ between local and remote backends.
        Nonempty collections must have both alias and bits metadata.
        Missing identity or mismatches raise ``EmbedModelMismatch``.

        When ``stamp=True`` (RAGLoad write path), store the effective model name,
        stable alias and bits after a successful compatibility check.
        With ``create_if_missing=False``, require an existing, case-sensitive
        collection name; RAGChat must not create document collections.
        """
        client: ClientAPI
        collection: Collection
        if create_if_missing:
            client = self._persistent_chroma_client(persist_directory)
            collection = self.get_or_create_collection(client, collection_name)
        else:
            try:
                database_path = os.path.join(persist_directory, "chroma.sqlite3")
                if not os.path.isfile(database_path):
                    raise FileNotFoundError(database_path)
                client = self._persistent_chroma_client(persist_directory)
                collection = client.get_collection(name=collection_name)
            except (FileNotFoundError, NotFoundError) as exc:
                msg = (
                    f"Collection '{collection_name}' not found at {persist_directory}. "
                    "Create a new collection running RAGLoad.py --collection MyCollection "
                    "or provide an existing collection running "
                    "RAGChat.py --collection existingCollection. "
                    "Collection names are case-sensitive."
                )
                self.pretty.write("E", "Collection", msg, color=RED)
                raise CollectionNotFoundError(msg) from exc

        # --- embedding compatibility check -----------------------------------
        stored_meta: dict[str, Any] = dict(collection.metadata or {})
        stored_model: str | None = stored_meta.get("embed_model")
        stored_alias: str | None = stored_meta.get("embed_alias")
        stored_bits: str | None = stored_meta.get("embed_bits")

        current_model: str = self.helpers.get_model_args("_ACTIVE_EMBED")["MODEL"]
        current_alias: str = self.cfg.get_str("_ACTIVE_EMBED")
        current_bits: str = str(self.cfg.get_int("EMBEDDER_BITS", 32))

        missing_identity = stored_alias is None or stored_bits is None
        mismatch: bool = (
            (stored_alias is not None and stored_alias != current_alias)
            or (stored_bits is not None and stored_bits != current_bits)
            or (missing_identity and collection.count() > 0)
        )

        if mismatch:
            self.pretty.write(
                "E",
                "Chroma embedding",
                f"The collection '{collection_name}' was created with "
                f"({stored_model}, alias={stored_alias}, {stored_bits} bits). "
                f"Actual config is ({current_model}, alias={current_alias}, {current_bits} bits).",
                color=RED,
            )
            raise EmbedModelMismatch(
                f"Collection '{collection_name}': stored embed=({stored_model} / alias={stored_alias} / "
                f"{stored_bits} bits), current config=({current_model} / "
                f"alias={current_alias} / {current_bits} bits)"
            )

        # Only pass custom keys — never HNSW keys, which ChromaDB
        # refuses to modify after collection creation.
        if stamp:
            metadata = {
                key: value
                for key, value in stored_meta.items()
                if not key.startswith("hnsw:")
            }
            metadata.update(
                embed_model=current_model,
                embed_alias=current_alias,
                embed_bits=current_bits,
            )
            try:
                collection.modify(metadata=metadata)
            except ValueError as exc:
                self.pretty.write(
                    "E",
                    "Chroma embedding",
                    f"Could not stamp embedding info onto collection '{collection_name}': {exc}. "
                    f"Delete the collection directory and re-run RAGLoad to rebuild it.",
                    color=RED,
                )
                raise ChromaInstallCurrentEmbeddingsMismatch(
                    f"Collection '{collection_name}' metadata update rejected by ChromaDB: {exc}"
                ) from exc

        return client, collection
