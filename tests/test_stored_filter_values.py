# pyright: reportPrivateUsage=false, reportArgumentType=false
"""Typed file and metadata filters must match the values stored in the collection."""

from types import SimpleNamespace
from typing import Any
from unittest.mock import MagicMock

import chromadb
import pytest

from Chat.LocalRetrieverExecutor import LocalRetrieverExecutor
from Chat.RAGChatImpl import RAGChatImpl
from Helpers.FilterConditions import parse_filter
from Retrievers.BM25Retriever import BM25Retriever
from Retrievers.GraphRetriever import GraphRetriever
from Retrievers.RegexRetriever import RegexRetriever

STORED: list[dict[str, Any]] = [
    {
        "FileName": "Cats.md",
        "FilePath": "D:/docs/Cats.md",
        "Language": "en",
        "WordCount": 1048,
        "FileSizeBytes": "1627",
        "ImageOCR": True,
        "DocCreated": "2026-04-15 12:24:52+02:00",
        "CreationDate": "Thu Dec  3 09:29:44 2026",
    },
    {
        "FileName": "Cats.md",
        "FilePath": "D:/other/Cats.md",
        "Language": "de",
        "WordCount": 12,
        "FileSizeBytes": "99",
        "ImageOCR": False,
        "DocCreated": "2013-01-27 09:14:16",
        "CreationDate": "Tue Jun 23 14:17:15 2026",
    },
]


@pytest.fixture
def collection():
    client = chromadb.EphemeralClient()
    stored = client.get_or_create_collection("stored-filter-values")
    stored.add(
        ids=["0", "1"],
        documents=["a", "b"],
        metadatas=STORED,
        embeddings=[[1.0, 0.0]] * 2,
    )
    yield stored
    client.delete_collection("stored-filter-values")


def _search(collection: Any, **typed: Any) -> tuple[list[str], MagicMock]:
    """Return the chunks found through the retrieval entry point, checked in every index."""
    host = SimpleNamespace(
        _set_vector_store=lambda session: True,
        collection=collection,
        pretty=MagicMock(),
    )
    session = SimpleNamespace(
        base_kwargs={
            "k": 5,
            "filter": {name: {"$eq": value} for name, value in typed.items()},
        }
    )
    assert RAGChatImpl.set_vector_store_for_retrieval(host, session)
    assert session.base_kwargs["k"] == 5
    active = session.base_kwargs["filter"]
    found = collection.get(where=LocalRetrieverExecutor._chroma_where(active))["ids"]
    for retriever in (BM25Retriever, GraphRetriever, RegexRetriever):
        matches = [
            str(i)
            for i, meta in enumerate(STORED)
            if retriever._matches_filter(meta, active)
        ]
        assert matches == found
    return found, host.pretty


@pytest.mark.parametrize(
    "typed, expected",
    [
        ({"FilePath": r"D:\docs\Cats.md"}, ["0"]),
        (
            {"FilePath": r"d:\docs\cats.md"},
            [],
        ),  # the file name itself is case-sensitive
        ({"FilePath": r"d:\docs\Cats.md"}, ["0"]),
        ({"FilePath": "D:/other/Cats.md"}, ["1"]),
        ({"FileName": "Cats.md"}, ["0", "1"]),
        ({"WordCount": "1048"}, ["0"]),
        ({"FileSizeBytes": "1627"}, ["0"]),
        ({"ImageOCR": "True"}, ["0"]),
        ({"WordCount": ">500"}, ["0"]),
        ({"WordCount": ">=1048"}, ["0"]),
        ({"WordCount": ">1048"}, []),
        ({"WordCount": "<=1048"}, ["0", "1"]),
        ({"WordCount": ">5 <500"}, ["1"]),
        ({"FileSizeBytes": "<1000"}, ["1"]),  # stored as text; "99" > "1627" as text
        ({"DocCreated": ">=2026-04-15"}, ["0"]),
        ({"DocCreated": ">2026-04-15"}, []),  # the whole day
        ({"DocCreated": "<=2026-04"}, ["0", "1"]),
        ({"DocCreated": ">2026-04-15 12:00"}, ["0"]),
        ({"DocCreated": "2026-04-15"}, ["0"]),
        ({"DocCreated": "2013"}, ["1"]),
        ({"CreationDate": "<2026-07"}, ["1"]),
        ({"WordCount": ">5", "Language": "de"}, ["1"]),
        ({"FilePath": r"D:\docs\Cats.md", "Language": "en"}, ["0"]),
        ({"FilePath": r"D:\docs\Cats.md", "Language": "de"}, []),
    ],
)
def test_typed_filter_finds_the_stored_chunks(collection, typed, expected):
    assert _search(collection, **typed)[0] == expected


@pytest.mark.parametrize(
    "name, value",
    [
        ("Language", "EN"),
        ("FilePath", r"D:\missing\Cats.md"),
        ("WordCount", "9" * 30),
        ("WordCount", "nan"),
    ],
)
def test_filter_without_a_match_is_explained_and_finds_nothing(collection, name, value):
    found, pretty = _search(collection, **{name: value})
    assert found == []
    assert f"{name}={value}" in pretty.write.call_args.args[2]


@pytest.mark.parametrize(
    "text, expected",
    [
        ("Language:en", ("Language", "en")),
        ("Author = 'Jane Doe'", ("Author", "Jane Doe")),
        ("DocTitle:Cats: a guide", ("DocTitle", "Cats: a guide")),
        ("WordCount>500", ("WordCount", ">500")),
        ("WordCount:>= 100 < 500", ("WordCount", ">=100 <500")),
        ("DocCreated>=2026-01-31 10:30", ("DocCreated", ">=2026-01-31 10:30")),
    ],
)
def test_filter_text_is_split_into_field_and_value(text, expected):
    assert parse_filter(text) == expected


@pytest.mark.parametrize(
    "text",
    ["Language", "Language:", ":en", "Author>Smith", "WordCount>", "WordCount>5 <"],
)
def test_invalid_filter_text_is_rejected(text):
    with pytest.raises(ValueError, match="metadata expects|number or a date"):
        parse_filter(text)


def test_unfiltered_search_and_chat_context_stay_unchanged():
    collection = MagicMock()
    for base_kwargs in (
        None,
        {"k": 5},
        {"filter": {"FilePath": {"$eq": "Chat Context"}}},
    ):
        session = SimpleNamespace(base_kwargs=base_kwargs)
        LocalRetrieverExecutor.use_stored_filter_values(
            session, collection, MagicMock()
        )
        assert session.base_kwargs == base_kwargs
    collection.get.assert_not_called()
