from pathlib import Path
from types import SimpleNamespace
from typing import Any, NoReturn
from unittest.mock import MagicMock, patch

import pytest
from chromadb import Collection

from Commons.Exceptions import (
    ChromaInstallCurrentEmbeddingsMismatch,
    CollectionNotFoundError,
    EmbedModelMismatch,
)
from Configuration import Config_Models
from Helpers.ChromaDBHelper import ChromaDBHelper
from Helpers.Helpers import Helpers

HF_MODEL = "snowflake/snowflake-arctic-embed-l-v2.0"
REMOTE_MODEL = "snowflake-embedder"


def _helper(endpoint: str = "ollama", bits: int = 32) -> ChromaDBHelper:
    cfg = MagicMock()
    cfg.get_str.side_effect = lambda key, default="", **kw: {
        "_ACTIVE_EMBED": "snowflake",
        "_ACTIVE_ENDPOINT": endpoint,
    }.get(key, default)
    cfg.get_int.side_effect = lambda key, default=0: (
        bits if key == "EMBEDDER_BITS" else 32
    )
    cfg.get_dict.return_value = Config_Models._MODELS
    helper = object.__new__(ChromaDBHelper)
    helper.cfg = cfg
    helper.pretty = MagicMock()
    helper.helpers = Helpers(cfg=cfg, pretty=helper.pretty)
    return helper


def _collection(
    monkeypatch: pytest.MonkeyPatch,
    helper: ChromaDBHelper,
    metadata: dict[str, Any],
) -> MagicMock:
    collection = MagicMock(spec=Collection)
    collection.metadata = metadata
    collection.count.return_value = 0
    monkeypatch.setattr(helper, "_persistent_chroma_client", MagicMock())
    monkeypatch.setattr(
        helper, "get_or_create_collection", MagicMock(return_value=collection)
    )
    return collection


@pytest.mark.parametrize("endpoint", ["ollama", "vllm"])
@pytest.mark.parametrize("stored_model", [HF_MODEL, REMOTE_MODEL, "old-served-name"])
@pytest.mark.parametrize("bits", [16, 32])
def test_alias_and_bits_accept_different_effective_models(
    monkeypatch: pytest.MonkeyPatch, endpoint: str, stored_model: str, bits: int
) -> None:
    helper = _helper(endpoint, bits)
    collection = _collection(
        monkeypatch,
        helper,
        {
            "embed_model": stored_model,
            "embed_alias": "snowflake",
            "embed_bits": str(bits),
        },
    )

    _, actual = helper.get_chroma_client_and_collection("unused", "test")

    assert actual is collection
    collection.modify.assert_not_called()


@pytest.mark.parametrize(
    "metadata",
    [
        {"embed_alias": "bge_m3", "embed_model": HF_MODEL, "embed_bits": "32"},
        {"embed_alias": "snowflake", "embed_model": HF_MODEL, "embed_bits": "16"},
        {"embed_alias": "snowflake", "embed_model": HF_MODEL, "embed_bits": 32},
        {"embed_model": HF_MODEL, "embed_bits": "16"},
    ],
)
@pytest.mark.parametrize("stamp", [False, True])
def test_mismatches_are_logged_and_never_stamped(
    monkeypatch: pytest.MonkeyPatch, metadata: dict[str, Any], stamp: bool
) -> None:
    helper = _helper()
    collection = _collection(monkeypatch, helper, metadata)

    with pytest.raises(EmbedModelMismatch, match="alias="):
        helper.get_chroma_client_and_collection("unused", "test", stamp=stamp)

    assert isinstance(helper.pretty, MagicMock)
    helper.pretty.write.assert_called_once()
    collection.modify.assert_not_called()


@pytest.mark.parametrize(
    "metadata",
    [
        {},
        {"embed_model": HF_MODEL, "embed_bits": "32"},
        {"embed_alias": "snowflake"},
    ],
)
@pytest.mark.parametrize("stamp", [False, True])
def test_nonempty_collections_without_identity_are_rejected(
    monkeypatch: pytest.MonkeyPatch, metadata: dict[str, Any], stamp: bool
) -> None:
    helper = _helper()
    collection = _collection(monkeypatch, helper, metadata)
    collection.count.return_value = 1
    with pytest.raises(EmbedModelMismatch):
        helper.get_chroma_client_and_collection("unused", "test", stamp=stamp)
    collection.modify.assert_not_called()
    assert isinstance(helper.pretty, MagicMock)
    helper.pretty.write.assert_called_once()


def test_stamp_adds_alias_and_preserves_custom_metadata(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    helper = _helper("vllm")
    collection = _collection(
        monkeypatch,
        helper,
        {
            "embed_model": HF_MODEL,
            "embed_alias": "snowflake",
            "embed_bits": "32",
            "hnsw:space": "cosine",
            "hnsw:M": 32,
            "owner": "test",
        },
    )

    helper.get_chroma_client_and_collection("unused", "test", stamp=True)

    collection.modify.assert_called_once_with(
        metadata={
            "embed_model": REMOTE_MODEL,
            "embed_alias": "snowflake",
            "embed_bits": "32",
            "owner": "test",
        }
    )


def test_stamp_failure_is_logged_and_propagated(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    helper = _helper()
    collection = _collection(monkeypatch, helper, {})
    collection.modify.side_effect = ValueError("metadata rejected")

    with pytest.raises(
        ChromaInstallCurrentEmbeddingsMismatch, match="metadata rejected"
    ):
        helper.get_chroma_client_and_collection("unused", "test", stamp=True)

    assert isinstance(helper.pretty, MagicMock)
    helper.pretty.write.assert_called_once()


@pytest.mark.parametrize(
    "writer_endpoint,reader_endpoint",
    [
        ("ollama", "vllm"),
        ("vllm", "ollama"),
    ],
)
def test_real_chroma_persists_identity_and_reopens_across_backends(
    tmp_path: Path, writer_endpoint: str, reader_endpoint: str
) -> None:
    writer = _helper(writer_endpoint)
    directory = str(tmp_path)
    _, collection = writer.get_chroma_client_and_collection(
        directory, "portable", stamp=True
    )
    collection.add(ids=["chunk-1"], embeddings=[[1.0, 0.0]], documents=["test chunk"])

    reader = _helper(reader_endpoint)
    _, reopened = reader.get_chroma_client_and_collection(
        directory,
        "portable",
        create_if_missing=False,
    )

    assert dict(reopened.metadata or {}) == {
        "embed_model": HF_MODEL if writer_endpoint == "ollama" else REMOTE_MODEL,
        "embed_alias": "snowflake",
        "embed_bits": "32",
    }
    assert reopened.query(query_embeddings=[[1.0, 0.0]], n_results=1)["ids"] == [
        ["chunk-1"]
    ]

    with patch.object(reader.cfg, "get_int", return_value=16), pytest.raises(
        EmbedModelMismatch
    ):
        reader.get_chroma_client_and_collection(
            directory,
            "portable",
            create_if_missing=False,
        )


@pytest.mark.parametrize(
    "requested_name", ["docstoloadorclassify", "missing-collection"]
)
def test_ragchat_rejects_missing_collection_without_creating_it(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    requested_name: str,
) -> None:
    from Chat.RAGChatImpl import RAGChatImpl
    from Globals.Session import Session

    helper = _helper()
    directory = str(tmp_path)
    client, collection = helper.get_chroma_client_and_collection(
        directory,
        "DocsToLoadOrClassify",
        stamp=True,
    )
    collection.add(ids=["chunk-1"], embeddings=[[1.0, 0.0]], documents=["test chunk"])
    monkeypatch.setattr(
        helper,
        "change_chroma_collection",
        MagicMock(return_value=(requested_name, directory)),
    )
    index_filename = "index.test"
    (tmp_path / index_filename).touch()
    rag = object.__new__(RAGChatImpl)
    rag.chromaDBHelper = helper
    rag.pretty = helper.pretty
    rag.collection = collection  # loaded before
    rag.bm25_retriever = MagicMock(INDEX_FILENAME=index_filename)
    rag.graph_retriever = MagicMock(INDEX_FILENAME=index_filename)
    rag.regex_retriever = MagicMock(INDEX_FILENAME=index_filename)
    rag.bm25_retriever.get_bm25_dir.return_value = directory
    rag.graph_retriever.get_graph_dir.return_value = directory
    rag.regex_retriever.get_regex_dir.return_value = directory

    with patch.object(helper, "get_or_create_collection") as create:
        with pytest.raises(CollectionNotFoundError, match="case-sensitive"):
            rag._set_vector_store(Session())
        create.assert_not_called()

    assert rag.collection is None
    assert [item.name for item in client.list_collections()] == ["DocsToLoadOrClassify"]
    assert client.get_collection("DocsToLoadOrClassify").count() == 1
    assert isinstance(helper.pretty, MagicMock)
    assert any(
        call.args[:2] == ("E", "Collection") and requested_name in call.args[2]
        for call in helper.pretty.write.call_args_list
    )


@pytest.mark.parametrize("missing", [None, "Graph"])
def test_ragchat_validates_index_directories_using_real_retrievers(
    tmp_path: Path,
    missing: str | None,
) -> None:
    from Chat.RAGChatImpl import RAGChatImpl
    from Globals.Session import Session
    from Retrievers.BM25Retriever import BM25Retriever
    from Retrievers.GraphRetriever import GraphRetriever
    from Retrievers.RegexRetriever import RegexRetriever

    roots = {label: tmp_path / label for label in ("BM25", "Graph", "Regex")}
    cfg = MagicMock()
    cfg.get_str.side_effect = lambda key: {
        "_BM25_INDEX.BM25_INDEX_DIR": str(roots["BM25"]),
        "_GRAPH_INDEX.GRAPH_INDEX_DIR": str(roots["Graph"]),
    }[key]
    bm25 = object.__new__(BM25Retriever)
    graph = object.__new__(GraphRetriever)
    regex = object.__new__(RegexRetriever)
    bm25.cfg = cfg
    graph.cfg = cfg
    regex._regex_index_dir = str(roots["Regex"])
    for label, retriever in (("BM25", bm25), ("Graph", graph), ("Regex", regex)):
        index_dir = roots[label] / "collection"
        index_dir.mkdir(parents=True)
        if label != missing:
            (index_dir / retriever.INDEX_FILENAME).touch()

    helper = MagicMock()
    helper.change_chroma_collection.return_value = ("collection", str(tmp_path))
    helper.get_chroma_client_and_collection.return_value = (MagicMock(), MagicMock())
    rag = object.__new__(RAGChatImpl)
    rag.chromaDBHelper = helper
    rag.pretty = MagicMock()
    rag.bm25_retriever = bm25
    rag.graph_retriever = graph
    rag.regex_retriever = regex
    rag.embedder = MagicMock()

    with patch("Chat.RAGChatImpl.Chroma"):
        if missing:
            with pytest.raises(CollectionNotFoundError, match="Graph index"):
                rag._set_vector_store(Session())
            helper.get_chroma_client_and_collection.assert_not_called()
        else:
            assert rag._set_vector_store(Session()) is True
            helper.get_chroma_client_and_collection.assert_called_once_with(
                str(tmp_path), "collection", create_if_missing=False
            )


@pytest.mark.parametrize("app_name", ["RAGChat", "RAGChatService", "RAGLoad"])
@pytest.mark.parametrize(
    "state", ["missing-directory", "empty-directory", "wrong-case", "existing"]
)
def test_startup_requires_existing_document_collections_only_for_chat_apps(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    app_name: str,
    state: str,
) -> None:
    import Commons.StartupCommons as startup_module
    from Commons.StartupCommons import StartupCommons

    class StartupContinued(Exception):
        pass

    helper = _helper()
    assert isinstance(helper.cfg, MagicMock)
    base_name = "DocsToLoadOrClassify"
    existing_name = f"{base_name}_embedder_snowflake"
    directory = tmp_path / existing_name
    client = None
    if state in ("wrong-case", "existing"):
        client, _ = helper.get_chroma_client_and_collection(
            str(directory),
            existing_name,
            stamp=True,
        )
    elif state == "empty-directory":
        directory.mkdir()
    requested_base = base_name.lower() if state == "wrong-case" else base_name
    helper.cfg.get.return_value = requested_base
    helper.cfg.get_str.side_effect = lambda key, default="", **kwargs: {
        "COLLECTION": requested_base,
        "_CHROMA_DB_DIR": str(tmp_path),
        "_ACTIVE_EMBED": "snowflake",
        "_ACTIVE_ENDPOINT": "ollama",
    }.get(key, default)
    parser = MagicMock()
    parser.parse_args.return_value = SimpleNamespace(COLLECTION=requested_base)
    monkeypatch.setattr(
        startup_module, "AddConstantsFromConfigFile", lambda **kwargs: parser
    )
    monkeypatch.setattr(startup_module, "Config", lambda args: helper.cfg)
    monkeypatch.setattr(
        startup_module.Symbols, "store_emoji_preference", lambda cfg: True
    )
    monkeypatch.setattr(StartupCommons, "_ensure_safe_startup_root", lambda cfg: None)
    monkeypatch.setattr(StartupCommons, "_validate_config_path_slots", lambda cfg: None)
    monkeypatch.setattr(
        "Helpers.ChromaDBHelper.ChromaDBHelper",
        lambda **kwargs: helper,
    )
    later_startup = MagicMock(side_effect=StartupContinued())
    monkeypatch.setattr(
        StartupCommons, "_validate_all_stage_check_requirements", later_startup
    )
    original_handler = StartupCommons._handle_top_level_exception

    def handle(exc: BaseException) -> NoReturn:
        if isinstance(exc, StartupContinued):
            raise exc
        original_handler(exc)

    def die(code: int = 1) -> NoReturn:
        raise SystemExit(code)

    monkeypatch.setattr(StartupCommons, "_handle_top_level_exception", handle)
    monkeypatch.setattr(StartupCommons, "_die", die)

    should_abort = app_name != "RAGLoad" and state != "existing"
    if should_abort:
        with pytest.raises(SystemExit) as exc:
            StartupCommons.common_start(app_name, "startup test")
        assert exc.value.code == 1
        later_startup.assert_not_called()
        assert isinstance(helper.pretty, MagicMock)
        assert any(
            call.args[:2] == ("E", "Collection")
            for call in helper.pretty.write.call_args_list
        )
    else:
        with pytest.raises(StartupContinued):
            StartupCommons.common_start(app_name, "startup test")
        later_startup.assert_called_once()

    if state == "missing-directory":
        assert not directory.exists()
    elif state == "empty-directory":
        assert list(directory.iterdir()) == []
    else:
        assert client is not None
        assert [item.name for item in client.list_collections()] == [existing_name]


@pytest.mark.parametrize("stamp", [False, True])
def test_real_chroma_rejects_untagged_data_without_migrating(
    tmp_path: Path, stamp: bool
) -> None:
    helper = _helper()
    directory = str(tmp_path)
    client = helper._persistent_chroma_client(directory)
    collection = helper.get_or_create_collection(client, "untagged")
    collection.add(ids=["chunk-1"], embeddings=[[1.0, 0.0]])
    original_metadata = dict(collection.metadata or {})

    with pytest.raises(EmbedModelMismatch):
        helper.get_chroma_client_and_collection(directory, "untagged", stamp=stamp)

    assert dict(client.get_collection("untagged").metadata or {}) == original_metadata
    assert collection.count() == 1
