# pyright: reportUnknownParameterType=false, reportMissingParameterType=false, reportUnknownVariableType=false, reportUnknownMemberType=false
"""Tests for metadata-based retrieval filtering and the answer metadata block."""

import os
import sys
from typing import TYPE_CHECKING

import pytest

if TYPE_CHECKING:
    from Helpers.Helpers import Helpers

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SOURCE = os.path.join(ROOT, "src")
if SOURCE not in sys.path:
    sys.path.insert(0, SOURCE)


def _make_doc(meta):
    class _Doc:
        def __init__(self, m):
            self.metadata = m
            self.page_content = "x"

    return _Doc(meta)


# ---------------------------------------------------------------------------
# RAGChatImpl._chroma_where — flat filter → ChromaDB $and normalization
# ---------------------------------------------------------------------------


class TestChromaWhere:
    def _fn(self):
        from Chat.RAGChatImpl import RAGChatImpl

        return RAGChatImpl._chroma_where

    def test_none_passthrough(self):
        assert self._fn()(None) is None

    def test_empty_passthrough(self):
        assert self._fn()({}) == {}

    def test_single_field_unchanged(self):
        flt = {"Author": {"$eq": "x"}}
        assert self._fn()(flt) == flt

    def test_multi_field_wrapped_in_and(self):
        flt = {"Author": {"$eq": "x"}, "DocTitle": {"$eq": "y"}}
        assert self._fn()(flt) == {
            "$and": [{"Author": {"$eq": "x"}}, {"DocTitle": {"$eq": "y"}}]
        }


# ---------------------------------------------------------------------------
# Helpers.build_document_metadata_md — answer metadata section
# ---------------------------------------------------------------------------


@pytest.fixture(scope="module")
def helpers():
    from Helpers.Helpers import Helpers

    return Helpers()


class TestMetadataBlock:
    def test_shows_fields_and_pages(self, helpers):
        docs = [
            _make_doc(
                {
                    "FileName": "a.pdf",
                    "FilePath": "/docs/a.pdf",
                    "Author": "Jane",
                    "PageNumber": 1,
                    "PageLabel": "i",
                }
            )
        ]
        md = helpers.build_document_metadata_md(docs)
        assert "### Grounded docs, sources and metadata" in md
        assert "| File/Path | Metadata |" in md
        assert "| Source: [/docs/a.pdf](file:" in md
        assert "Author: Jane; Pages: i" in md
        assert "a.pdf" in md
        assert "Author: Jane" in md
        assert "Pages: i" in md  # printed label preferred over physical number

    def test_sorts_roman_and_arabic_page_labels(self, helpers):
        labels = [
            "4",
            "8",
            "74",
            "60",
            "72",
            "52",
            "58",
            "10",
            "24",
            "56",
            "107",
            "iv",
            "70",
            "76",
            "80",
            "18",
            "22",
            "66",
            "1",
            "78",
            "ii",
            "6",
            "105",
            "38",
            "20",
            "40",
            "108",
            "110",
            "99",
            "102",
            "100",
            "62",
            "28",
            "57",
            "109",
            "61",
            "59",
            "14",
            "63",
            "23",
            "86",
            "i",
            "77",
            "13",
            "101",
            "103",
        ]
        docs = [
            _make_doc(
                {
                    "FileName": "a.pdf",
                    "PageNumber": index,
                    "PageLabel": label,
                }
            )
            for index, label in enumerate(labels, start=1)
        ]

        md = helpers.build_document_metadata_md(docs)

        assert (
            "Pages: i, ii, iv, 1, 4, 6, 8, 10, 13, 14, 18, 20, 22, 23, 24, "
            "28, 38, 40, 52, 56, 57, 58, 59, 60, 61, 62, 63, 66, 70, 72, "
            "74, 76, 77, 78, 80, 86, 99, 100, 101, 102, 103, 105, 107, "
            "108, 109, 110"
        ) in md

    def test_empty_attributes_skipped(self, helpers):
        docs = [
            _make_doc(
                {
                    "FileName": "a.pdf",
                    "FilePath": "/docs/a.pdf",
                    "Author": "",
                    "DocTitle": "Title",
                }
            )
        ]
        md = helpers.build_document_metadata_md(docs)
        assert "Author" not in md
        assert "DocTitle: Title" in md

    def test_all_files_listed_even_without_metadata(self, helpers):
        docs = [_make_doc({"FileName": "bare.txt", "FilePath": "/docs/bare.txt"})]
        md = helpers.build_document_metadata_md(docs)
        assert "| Source: [/docs/bare.txt](file:" in md

    def test_missing_path_uses_filename(self, helpers: "Helpers"):
        from Chat.FileSelector import ServiceFileSelector

        md: str = helpers.build_document_metadata_md(
            [_make_doc({"FileName": "bare.txt"})]
        )
        assert "| Source: bare.txt |  |" in md
        assert ServiceFileSelector.extract_document_references(md) == ["bare.txt"]

    @pytest.mark.parametrize(
        "heading",
        [
            "Grounded docs, sources and metadata",
            "Sources and metadata",
            "Document metadata",
        ],
    )
    def test_service_recovers_paths_from_current_and_older_table_headings(
        self,
        helpers: "Helpers",
        heading: str,
    ) -> None:
        from Chat.FileSelector import ServiceFileSelector

        path = r"D:\docs\grounded.pdf"
        md = helpers.build_document_metadata_md(
            [
                _make_doc(
                    {
                        "FileName": "grounded.pdf",
                        "FilePath": path,
                    }
                )
            ]
        )
        md = md.replace("Grounded docs, sources and metadata", heading)
        assert ServiceFileSelector.extract_document_references(md) == [path]

    def test_web_sources_are_clickable_table_rows(self, helpers):
        docs = [
            _make_doc(
                {
                    "FileName": "site",
                    "FilePath": "https://example.test/a?b=c",
                    "Source": "web",
                    "Title": "A useful page",
                }
            )
        ]
        md = helpers.build_document_metadata_md(docs)
        assert "Source: [https://example.test](https://example.test/a?b=c)" in md
        assert "Title: A useful page" in md
        from Chat.FileSelector import ServiceFileSelector

        assert ServiceFileSelector.extract_document_references(md) == [
            "https://example.test/a?b=c",
        ]

    def test_long_web_url_keeps_metadata_visible_in_compact_source_label(self, helpers):
        url = "https://example.test/" + "a" * 250
        md = helpers.build_document_metadata_md(
            [
                _make_doc({"Source": "Web", "FilePath": url, "Title": "Useful page"}),
            ]
        )

        assert f"Source: [https://example.test]({url})" in md
        assert "Title: Useful page" in md

    @pytest.mark.parametrize(
        "url", ["/go/v1/opaque", "https://[bad", "https://example.test:bad"]
    )
    def test_invalid_web_source_displays_unavailable_instead_of_a_broken_path(
        self, helpers, url
    ):
        md = helpers.build_document_metadata_md(
            [
                _make_doc({"Source": "Web", "FilePath": url, "Title": "Useful page"}),
            ]
        )

        assert "Source: Web source URL unavailable" in md
        assert "Title: Useful page" in md
        assert url not in md

    def test_empty_chosen_returns_empty(self, helpers):
        assert helpers.build_document_metadata_md([]) == ""

    def test_table_escapes_cells_and_service_recovers_paths(self, helpers):
        from Chat.FileSelector import ServiceFileSelector
        from markdown_it import MarkdownIt

        path = r"D:\docs\hedge|[one].pdf"
        docs = [
            _make_doc(
                {
                    "FileName": "hedge|[one].pdf",
                    "FilePath": path,
                    "DocTitle": "A | B <script>\nsecond line",
                    "PageLabel": "ii",
                }
            ),
            _make_doc(
                {
                    "FileName": "hedge|[one].pdf",
                    "FilePath": path,
                    "PageLabel": "1",
                }
            ),
            _make_doc({"FileName": "other.txt", "FilePath": r"D:\docs\other.txt"}),
        ]
        md = helpers.build_document_metadata_md(docs)
        tokens = MarkdownIt("commonmark", {"html": False}).enable("table").parse(md)
        inline = [item.content for token in tokens for item in (token.children or [])]
        assert "(file:///D:/docs/hedge%7C%5Bone%5D.pdf)" in md
        assert "DocTitle: A | B <script> second line; Pages: ii, 1" in inline
        assert sum(token.type == "tr_open" for token in tokens) == 3
        assert ServiceFileSelector.extract_document_references(md) == [
            path,
            r"D:\docs\other.txt",
        ]

    def test_windows_network_source_uses_network_file_uri(self, helpers):
        path = r"\\server\share\report file.pdf"
        md = helpers.build_document_metadata_md(
            [
                _make_doc({"FileName": "report file.pdf", "FilePath": path}),
            ]
        )
        assert "(file://server/share/report%20file.pdf)" in md

    def test_grounded_sources_are_linked_and_sorted_first(self, helpers):
        from types import SimpleNamespace

        grounded_path = r"D:\docs\grounded.pdf"
        other_path = r"D:\docs\other.pdf"
        docs = [
            _make_doc(
                {
                    "FileName": "other.pdf",
                    "FilePath": other_path,
                }
            ),
            _make_doc(
                {
                    "FileName": "grounded.pdf",
                    "FilePath": grounded_path,
                }
            ),
        ]
        session = SimpleNamespace(
            marked_docs_url_map={
                grounded_path: "https://host.test/marked/grounded.pdf",
            },
            marked_documents=[(grounded_path, b"pdf")],
        )

        md = helpers.build_document_metadata_md(
            docs, session=session, allow_local_file_uri=False
        )

        assert (
            "🟢 Grounded: [D:\\docs\\grounded.pdf](https://host.test/marked/grounded.pdf)"
            in md
        )
        assert "(https://host.test/marked/grounded.pdf)<br>Source:" in md
        assert md.index("Grounded:") < md.index("Source: D:\\\\docs\\\\other.pdf")
        assert "file://" not in md
        from Chat.FileSelector import ServiceFileSelector

        assert ServiceFileSelector.extract_document_references(md) == [
            grounded_path,
            other_path,
        ]

    def test_grounded_and_source_links_render_on_separate_lines(self, helpers):
        import io
        from types import SimpleNamespace

        from rich.console import Console
        from Gui.RichAnswerRenderer import RichAnswerRenderer

        path = r"D:\docs\grounded.pdf"
        session = SimpleNamespace(marked_documents=[(path, b"pdf")])
        md = helpers.build_document_metadata_md(
            [_make_doc({"FileName": "grounded.pdf", "FilePath": path})],
            session=session,
            marked_docs_url_map={path: "https://example.test/marked"},
        )
        output = io.StringIO()
        RichAnswerRenderer(Console(file=output, width=160)).render(md, 160)
        lines = output.getvalue().splitlines()
        grounded = next(i for i, line in enumerate(lines) if "Grounded:" in line)
        source = next(i for i, line in enumerate(lines) if "Source:" in line)
        assert source == grounded + 1
        assert "<br>" not in output.getvalue()
        terminal = io.StringIO()
        RichAnswerRenderer(
            Console(
                file=terminal,
                width=160,
                force_terminal=True,
                color_system="standard",
                legacy_windows=False,
            )
        ).render(md, 160)
        assert "https://example.test/marked" in terminal.getvalue()
        assert "file:///D:/docs/grounded.pdf" in terminal.getvalue()
        assert terminal.getvalue().count("\033]8;") >= 2

    def test_grounded_filename_match_does_not_confuse_same_named_files(self, helpers):
        from types import SimpleNamespace

        one = r"D:\one\doc.pdf"
        two = r"D:\two\doc.pdf"
        session = SimpleNamespace(marked_documents=[(one, b"one")])
        urls = {one: "https://host.test/one"}
        docs = [
            _make_doc({"FileName": "doc.pdf", "FilePath": one}),
            _make_doc({"FileName": "doc.pdf", "FilePath": two}),
        ]
        md = helpers.build_document_metadata_md(
            docs, session=session, marked_docs_url_map=urls
        )
        assert md.count("🟢 Grounded:") == 1
        assert md.count("Source:") == 2
        assert "https://host.test/one" in md

        filename_only = [_make_doc({"FileName": "doc.pdf"})]
        md = helpers.build_document_metadata_md(
            filename_only, session=session, marked_docs_url_map=urls
        )
        assert "🟢 Grounded: [doc.pdf](https://host.test/one)" in md

        different_path = [_make_doc({"FileName": "doc.pdf", "FilePath": two})]
        md = helpers.build_document_metadata_md(
            different_path, session=session, marked_docs_url_map=urls
        )
        assert "Grounded:" not in md

        session.marked_documents.append((two, b"two"))
        urls[two] = "https://host.test/two"
        md = helpers.build_document_metadata_md(
            filename_only, session=session, marked_docs_url_map=urls
        )
        assert "Grounded:" not in md

    @pytest.mark.parametrize("width", [80, 160])
    def test_terminal_table_preserves_long_paths(self, helpers, width):
        import io

        from rich.console import Console
        from Gui.RichAnswerRenderer import RichAnswerRenderer

        path = "D:/RAG-LCC/TestDocs/a-very-long-document-filename.pdf"
        title = "A-very-long-metadata-value-that-must-not-be-truncated"
        md = helpers.build_document_metadata_md(
            [
                _make_doc(
                    {"FileName": "long.pdf", "FilePath": path, "DocTitle": title}
                ),
            ]
        )
        output = io.StringIO()
        RichAnswerRenderer(Console(file=output, width=width)).render(md, width)

        lines = output.getvalue().splitlines()
        header_index = next(i for i, line in enumerate(lines) if "File/Path" in line)
        path_start = lines[header_index].index("File/Path")
        path_end = lines[header_index].index("Metadata")
        rendered_path = "".join(
            line[path_start:path_end].strip() for line in lines[header_index + 2 :]
        )
        rendered_metadata = "".join(
            line[path_end:].strip() for line in lines[header_index + 2 :]
        ).replace(" ", "")
        assert rendered_path.startswith("Source:")
        assert path in rendered_path
        assert "](" not in rendered_path
        assert rendered_metadata == "DocTitle:" + title
        assert "…" not in output.getvalue()


# ---------------------------------------------------------------------------
# MetadataPicker._collect_fields — aggregate fields, exclude internal keys
# ---------------------------------------------------------------------------


class _FakeCollection:
    def __init__(self, metadatas):
        self._metadatas = metadatas

    def get(self, include=None, limit=None):
        return {"metadatas": self._metadatas}


class TestMetadataPickerCollect:
    def test_aggregates_and_excludes_internal(self, monkeypatch):
        from Gui.MetadataPicker import MetadataPicker

        MetadataPicker._reset()
        picker = MetadataPicker()
        try:
            fake = _FakeCollection(
                [
                    {"Author": "A", "FileHash": "h", "MyChunk": 0, "PageLabel": "i"},
                    {"Author": "B", "chunk_id": "c", "PageLabel": "ii", "Empty": ""},
                ]
            )
            # ROOT is a real dir so the isdir() guard passes without patching os.
            monkeypatch.setattr(
                picker.chromaDBHelper,
                "change_chroma_collection",
                lambda name: ("Test", ROOT),
            )
            monkeypatch.setattr(
                picker.chromaDBHelper,
                "get_chroma_client_and_collection",
                lambda d, n: (None, fake),
            )
            fields = picker._collect_fields("Test")
            assert fields["Author"] == {"A", "B"}
            assert fields["PageLabel"] == {"i", "ii"}
            # Internal / empty-value keys excluded.
            for excluded in ("FileHash", "MyChunk", "chunk_id", "Empty"):
                assert excluded not in fields
        finally:
            MetadataPicker._reset()


# ---------------------------------------------------------------------------
# BM25 + Graph apply the same flat metadata filter (parity with vector path)
# ---------------------------------------------------------------------------


class TestRetrieverMatchers:
    """The combined file+metadata filter is a flat multi-key dict that both
    BM25 and Graph AND via their identical _matches_filter predicate."""

    def _matchers(self):
        from Retrievers.BM25Retriever import BM25Retriever
        from Retrievers.GraphRetriever import GraphRetriever

        return BM25Retriever._matches_filter, GraphRetriever._matches_filter

    def test_metadata_key_matches(self):
        for match in self._matchers():
            assert match({"Author": "Jane"}, {"Author": {"$eq": "Jane"}}) is True
            assert match({"Author": "Bob"}, {"Author": {"$eq": "Jane"}}) is False

    def test_missing_metadata_key_rejected(self):
        for match in self._matchers():
            assert match({"FileName": "a.pdf"}, {"Author": {"$eq": "Jane"}}) is False

    def test_combined_file_and_metadata_anded(self):
        flt = {"FileName": {"$eq": "a.pdf"}, "Author": {"$eq": "Jane"}}
        meta_ok = {"FileName": "a.pdf", "Author": "Jane"}
        meta_wrong_author = {"FileName": "a.pdf", "Author": "Bob"}
        meta_wrong_file = {"FileName": "b.pdf", "Author": "Jane"}
        for match in self._matchers():
            assert match(meta_ok, flt) is True
            assert match(meta_wrong_author, flt) is False
            assert match(meta_wrong_file, flt) is False

    def test_bm25_and_graph_parity(self):
        bm25_match, graph_match = self._matchers()
        cases = [
            ({"Author": "X", "DocCreated": "2020"}, {"Author": {"$eq": "X"}}),
            ({"Author": "X"}, {"Author": {"$eq": "X"}, "DocCreated": {"$eq": "2020"}}),
            ({"PageLabel": "iii"}, {"PageLabel": {"$eq": "iii"}}),
        ]
        for meta, flt in cases:
            assert bm25_match(meta, flt) == graph_match(meta, flt)
