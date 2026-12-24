# pyright: reportUnknownParameterType=false, reportMissingParameterType=false, reportUnknownVariableType=false, reportUnknownMemberType=false
# pyright: reportPrivateUsage=false
"""Tests for the VisualMarkers package."""

import importlib
import io
import os
import sys
import zipfile
from pathlib import Path
from types import MethodType
from typing import Any
from unittest.mock import MagicMock, patch

import pytest
from PIL import Image

from Gui.Colors import ORANGE

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SOURCE = os.path.join(ROOT, "src")
if SOURCE not in sys.path:
    sys.path.insert(0, SOURCE)

from VisualMarkers import ChunkSnippet, VisualMarkerFactory
from VisualMarkers.DocxVisualMarker import DocxVisualMarker
from VisualMarkers.ImageVisualMarker import ImageVisualMarker, marked_image_filename
from VisualMarkers.PdfVisualMarker import PdfVisualMarker
from VisualMarkers.PlainTextVisualMarker import PlainTextVisualMarker
from VisualMarkers.PptxVisualMarker import PptxVisualMarker
from VisualMarkers.VisualMarker import VisualMarker
from Chat.DocumentMarkingService import DocumentMarkingService

_HEDGEHOGS_PDF = Path(ROOT) / "TestDocs" / "Hedgehogs.pdf"
_APES_DOCX = Path(ROOT) / "TestDocs" / "Apes.docx"
_LIONS_PPTX = Path(ROOT) / "TestDocs" / "Lions.pptx"
_FISH_TXT = Path(ROOT) / "TestDocs" / "Fish.txt"
_CATS_MD = Path(ROOT) / "TestDocs" / "Cats.md"


# ---------------------------------------------------------------------------
# Factory
# ---------------------------------------------------------------------------


def test_factory_returns_pdf_marker_for_pdf():
    marker = VisualMarkerFactory.for_path("foo.pdf")
    assert isinstance(marker, PdfVisualMarker)


def test_factory_returns_pdf_marker_case_insensitive():
    marker = VisualMarkerFactory.for_path(Path("FOO.PDF"))
    assert isinstance(marker, PdfVisualMarker)


def test_factory_returns_docx_marker_for_docx():
    marker = VisualMarkerFactory.for_path("foo.docx")
    assert isinstance(marker, DocxVisualMarker)


def test_factory_returns_pptx_marker_for_pptx():
    marker = VisualMarkerFactory.for_path("foo.pptx")
    assert isinstance(marker, PptxVisualMarker)


def test_factory_returns_pptx_marker_for_ppt():
    marker = VisualMarkerFactory.for_path(Path("FOO.PPT"))
    assert isinstance(marker, PptxVisualMarker)


def test_factory_returns_plaintext_marker_for_txt():
    marker = VisualMarkerFactory.for_path("foo.txt")
    assert isinstance(marker, PlainTextVisualMarker)


def test_factory_returns_plaintext_marker_for_md():
    marker = VisualMarkerFactory.for_path(Path("FOO.MD"))
    assert isinstance(marker, PlainTextVisualMarker)


def test_factory_returns_image_marker_for_png():
    assert isinstance(VisualMarkerFactory.for_path("foo.png"), ImageVisualMarker)


@pytest.mark.parametrize("name", ["foo.html", "foo"])
def test_factory_returns_none_for_unsupported(name: str):
    assert VisualMarkerFactory.for_path(name) is None


# ---------------------------------------------------------------------------
# PdfVisualMarker
# ---------------------------------------------------------------------------


def _has_pdfplumber() -> bool:
    try:
        import pdfplumber  # type: ignore[import-not-found]  # noqa: F401

        return True
    except ImportError:
        return False


def _has_pypdf() -> bool:
    try:
        from pypdf import PdfReader  # type: ignore[import-not-found]  # noqa: F401

        return True
    except ImportError:
        return False


pdf_backends_required = pytest.mark.skipif(
    not (_has_pdfplumber() and _has_pypdf()),
    reason="pdfplumber and pypdf not installed",
)
hedgehogs_required = pytest.mark.skipif(
    not _HEDGEHOGS_PDF.is_file(), reason="Hedgehogs.pdf test fixture missing"
)
apes_docx_required = pytest.mark.skipif(
    not _APES_DOCX.is_file(), reason="Apes.docx test fixture missing"
)
lions_pptx_required = pytest.mark.skipif(
    not _LIONS_PPTX.is_file(), reason="Lions.pptx test fixture missing"
)


def _has_python_docx() -> bool:
    try:
        importlib.import_module("docx")

        return True
    except ImportError:
        return False


def _has_python_pptx() -> bool:
    try:
        importlib.import_module("pptx")

        return True
    except ImportError:
        return False


docx_required = pytest.mark.skipif(
    not _has_python_docx(), reason="python-docx not installed"
)
pptx_required = pytest.mark.skipif(
    not _has_python_pptx(), reason="python-pptx not installed"
)


@pdf_backends_required
@hedgehogs_required
def test_mark_to_bytes_returns_valid_pdf_bytes():
    """Highlighting a known page snippet returns parseable PDF bytes."""
    import pdfplumber  # type: ignore[import-not-found]

    with pdfplumber.open(str(_HEDGEHOGS_PDF)) as doc:
        page_text = doc.pages[0].extract_text() or ""
    snippet_text = page_text.strip().splitlines()[0].strip()
    assert len(snippet_text) >= 5  # sanity check on the fixture

    marker = PdfVisualMarker()
    out = marker.mark_to_bytes(
        _HEDGEHOGS_PDF,
        [ChunkSnippet(text=snippet_text, page_number=1)],
    )

    assert isinstance(out, (bytes, bytearray))
    assert out[:4] == b"%PDF"
    assert len(out) > 1000  # non-trivial document
    # Highlight annotations are stored as /Subtype/Highlight in the PDF.
    assert b"/Highlight" in bytes(out)


@pdf_backends_required
@hedgehogs_required
def test_mark_to_bytes_strips_page_prefix():
    """``Page N`` prefix added by PdfPageChunker must be stripped before search."""
    import pdfplumber  # type: ignore[import-not-found]

    with pdfplumber.open(str(_HEDGEHOGS_PDF)) as doc:
        page_text = doc.pages[0].extract_text() or ""
    real_line = page_text.strip().splitlines()[0].strip()
    chunk_text = f"Page iii\n\n{real_line}"

    out = PdfVisualMarker().mark_to_bytes(
        _HEDGEHOGS_PDF,
        [ChunkSnippet(text=chunk_text, page_number=1)],
    )

    assert b"/Highlight" in bytes(out)


@pdf_backends_required
@hedgehogs_required
def test_mark_to_bytes_no_match_still_returns_valid_pdf():
    """Snippet with no match must not crash; output is still valid PDF."""
    out = PdfVisualMarker().mark_to_bytes(
        _HEDGEHOGS_PDF,
        [
            ChunkSnippet(
                text="this string does not appear anywhere zzz123", page_number=1
            )
        ],
    )
    assert out[:4] == b"%PDF"


@pdf_backends_required
@hedgehogs_required
def test_mark_to_bytes_empty_snippets_returns_valid_pdf():
    out = PdfVisualMarker().mark_to_bytes(_HEDGEHOGS_PDF, [])
    assert out[:4] == b"%PDF"


@pdf_backends_required
@hedgehogs_required
def test_mark_to_bytes_falls_back_when_page_number_missing():
    """When PageNumber is None, all pages are scanned and the snippet found."""
    import pdfplumber  # type: ignore[import-not-found]

    with pdfplumber.open(str(_HEDGEHOGS_PDF)) as doc:
        page_text = doc.pages[0].extract_text() or ""
    snippet_text = page_text.strip().splitlines()[0].strip()

    out = PdfVisualMarker().mark_to_bytes(
        _HEDGEHOGS_PDF,
        [ChunkSnippet(text=snippet_text, page_number=None)],
    )

    assert b"/Highlight" in bytes(out)


@pdf_backends_required
@hedgehogs_required
def test_mark_to_bytes_does_not_modify_source(tmp_path: Path):
    """The source PDF on disk must be byte-identical after marking."""
    work = tmp_path / "Hedgehogs.pdf"
    work.write_bytes(_HEDGEHOGS_PDF.read_bytes())
    before = work.read_bytes()

    PdfVisualMarker().mark_to_bytes(
        work,
        [ChunkSnippet(text="Hedgehog", page_number=1)],
    )

    assert work.read_bytes() == before


# ---------------------------------------------------------------------------
# Abstract base
# ---------------------------------------------------------------------------


def test_visual_marker_base_raises_not_implemented():
    with pytest.raises(NotImplementedError):
        VisualMarker().mark_to_bytes(Path("x.pdf"), [])


def test_grounder_reads_config_grounder_values():
    from Grounding.Grounder import Grounder

    values = {
        "min_sentence_tokens": 3,
        "min_fragment_len": 7,
        "min_overlap_window": 4,
        "relaxed_min_sentence_tokens": 4,
        "relaxed_min_shared_tokens": 3,
        "relaxed_min_token_len": 3,
        "relaxed_substantive_token_len": 5,
        "relaxed_min_containment": 0.6,
        "index_cache_max_tokens": 1000,
    }

    class FakeConfig:
        def get_int(self, key: str, *args: Any, **kwargs: Any) -> int:
            prefix, name = key.split(".", 1)
            assert prefix == "_GROUNDING"
            return int(values[name])

        def get_float(self, key: str, *args: Any, **kwargs: Any) -> float:
            return float(values[key.split(".", 1)[1]])

    Grounder._reset()
    try:
        grounder = Grounder(cfg=FakeConfig())  # type: ignore[arg-type]
        highlighted = grounder.ground_answer_cli(
            "Hedgehogs eat beetles", ["Hedgehogs eat beetles at night"], ansi_codes="1"
        )
        assert highlighted == "\033[1mHedgehogs eat beetles\033[0m"
        assert (
            grounder.ground_answer_cli("A short answer", ["A matching chunk"])
            == "A short answer"
        )
    finally:
        Grounder._reset()


def test_ground_answer_cli_highlights_original_sentence_via_translated_proxy():
    from Grounding.Grounder import Grounder

    grounder = Grounder()
    chunk = "In wilderness areas, hedgehogs feed mainly on insects such as beetles and caterpillars."
    german = (
        "In Wildnisgebieten fressen Igel hauptsächlich Insekten wie Käfer und Raupen."
    )
    other = "Das ist ein anderer Satz ohne Bezug zum Dokument hier."
    answer = f"{german} {other}"
    proxy = {
        german: "In wilderness areas, hedgehogs feed mainly on insects such as beetles."
    }

    assert grounder.ground_answer_cli(answer, [chunk], ansi_codes="7") == answer
    marked = grounder.ground_answer_cli(
        answer, [chunk], ansi_codes="7", sentence_translations=proxy
    )
    assert marked == f"\033[7m{german}\033[0m {other}"


# ---------------------------------------------------------------------------
# ImportError path for pdfplumber / pypdf
# ---------------------------------------------------------------------------


def test_pdf_marker_raises_runtime_error_when_pdfplumber_missing(monkeypatch):
    """If ``import pdfplumber`` fails, mark_to_bytes raises a clear RuntimeError."""
    import builtins

    real_import = builtins.__import__

    def fake_import(
        name: str,
        globals: dict[str, Any] | None = None,
        locals: dict[str, Any] | None = None,
        fromlist: tuple[str, ...] = (),
        level: int = 0,
    ):
        if name == "pdfplumber":
            raise ImportError("simulated missing pdfplumber")
        return real_import(name, globals, locals, fromlist, level)

    monkeypatch.setattr(builtins, "__import__", fake_import)

    with pytest.raises(RuntimeError, match="pdfplumber"):
        PdfVisualMarker().mark_to_bytes(Path("anything.pdf"), [])


# ---------------------------------------------------------------------------
# RAGChatImpl._mark_sources — exercised without instantiating the singleton.
# ---------------------------------------------------------------------------


class _FakeDoc:
    def __init__(self, page_content: str, metadata: dict[str, Any]):
        self.page_content = page_content
        self.metadata = metadata


class _FakeSession:
    def __init__(self):
        self.marked_documents: list[tuple[str, bytes]] = []


class _SilentPretty:
    def write(self, *args, **kwargs):
        pass


class _StubCfg:
    def __init__(self, summary_support_only=True):
        self.summary_support_only = summary_support_only

    def get(self, key, default=None):
        return None

    def get_str(self, key, default="") -> str:
        return default

    def get_bool(self, key, default=False):
        if key == "_GROUNDING_MARKING.summary_support_only":
            return self.summary_support_only
        return default

    def get_int(self, key, default=0):
        return default

    def indirect_get(self, key, default=None, max_depth=5):
        return (default, key)


def _call_mark_sources(chosen, *, summary=False, summary_support_only=True):
    """Invoke RAGChatImpl._mark_sources unbound, with a stub *self*."""
    from Chat.RAGChatImpl import RAGChatImpl

    stub = MagicMock(spec=RAGChatImpl)
    stub.pretty = _SilentPretty()
    stub.cfg = _StubCfg(summary_support_only)
    stub._group_chunks_by_file = MethodType(RAGChatImpl._group_chunks_by_file, stub)
    stub._resolve_mark_colors = MethodType(RAGChatImpl._resolve_mark_colors, stub)
    stub._mark_pdfs_in_parallel = MethodType(RAGChatImpl._mark_pdfs_in_parallel, stub)
    stub._produce_marked_bytes = MethodType(RAGChatImpl._produce_marked_bytes, stub)
    session = _FakeSession()
    RAGChatImpl._mark_sources(stub, session, chosen, summary=summary)  # type: ignore[arg-type]
    return session


@pdf_backends_required
@hedgehogs_required
@pytest.mark.parametrize(
    "summary,support_only,has_support,expected_colors",
    [
        (True, True, True, {(1.0, 0.65098039, 0.0)}),
        (True, True, False, set[tuple[float, float, float]]()),
        (True, False, True, {(1.0, 1.0, 0.0), (1.0, 0.65098039, 0.0)}),
        (True, False, False, {(1.0, 1.0, 0.0)}),
        (False, True, True, {(1.0, 1.0, 0.0), (1.0, 0.65098039, 0.0)}),
        (False, True, False, {(1.0, 1.0, 0.0)}),
    ],
)
def test_summary_highlight_policy(
    monkeypatch: pytest.MonkeyPatch,
    summary: bool,
    support_only: bool,
    has_support: bool,
    expected_colors: set[tuple[float, float, float]],
):
    from Grounding.Grounder import Grounder
    from pypdf import PdfReader

    path = str(_HEDGEHOGS_PDF)
    support = {path: [ChunkSnippet(text="Hedgehog", page_number=1, color="orange")]}

    def build_snippets(*_args: Any) -> dict[str, list[ChunkSnippet]]:
        return support if has_support else {}

    monkeypatch.setattr(
        Grounder,
        "build_grounded_snippets",
        build_snippets,
    )
    session = _call_mark_sources(
        [_FakeDoc("Hedgehog", {"FilePath": path, "PageNumber": 1})],
        summary=summary,
        summary_support_only=support_only,
    )
    if not expected_colors:
        assert session.marked_documents == []
        return
    assert len(session.marked_documents) == 1
    reader = PdfReader(io.BytesIO(session.marked_documents[0][1]))
    colors = {
        tuple(annotation.get_object()["/C"])
        for page in reader.pages
        for annotation in page.get("/Annots", [])
        if annotation.get_object().get("/Subtype") == "/Highlight"
    }
    assert colors == expected_colors


@pdf_backends_required
@hedgehogs_required
def test_mark_sources_groups_by_source_and_stores_bytes():
    chosen = [
        _FakeDoc("Hedgehog", {"FilePath": str(_HEDGEHOGS_PDF), "PageNumber": 1}),
        _FakeDoc("nocturnal", {"FilePath": str(_HEDGEHOGS_PDF), "PageNumber": 1}),
    ]
    session = _call_mark_sources(chosen)
    assert len(session.marked_documents) == 1
    src, data = session.marked_documents[0]
    assert src == str(_HEDGEHOGS_PDF)
    assert isinstance(data, (bytes, bytearray))
    assert data[:4] == b"%PDF"


def test_mark_sources_skips_web_results():
    chosen = [
        _FakeDoc("anything", {"FilePath": "https://example.com/x", "Source": "Web"}),
    ]
    session = _call_mark_sources(chosen)
    assert session.marked_documents == []


def test_mark_sources_skips_missing_files():
    chosen = [
        _FakeDoc("anything", {"FilePath": "Z:/does/not/exist.pdf", "PageNumber": 1}),
    ]
    session = _call_mark_sources(chosen)
    assert session.marked_documents == []


@hedgehogs_required
def test_mark_sources_skips_unsupported_file_types(tmp_path: Path):
    html = tmp_path / "notes.html"
    html.write_text("<p>hello</p>")
    chosen = [_FakeDoc("hello", {"FilePath": str(html)})]
    session = _call_mark_sources(chosen)
    assert session.marked_documents == []


@pdf_backends_required
@hedgehogs_required
def test_mark_sources_handles_invalid_page_number():
    """Non-integer ``PageNumber`` must not crash; falls back to all-page scan."""
    chosen = [
        _FakeDoc(
            "Hedgehog",
            {"FilePath": str(_HEDGEHOGS_PDF), "PageNumber": "not-a-number"},
        ),
    ]
    session = _call_mark_sources(chosen)
    assert len(session.marked_documents) == 1
    assert session.marked_documents[0][1][:4] == b"%PDF"


# ---------------------------------------------------------------------------
# DocxVisualMarker
# ---------------------------------------------------------------------------


@docx_required
@apes_docx_required
def test_docx_marker_returns_valid_docx_bytes():
    """Highlighting a known paragraph returns valid DOCX bytes with w:highlight."""
    from docx import Document

    doc = Document(str(_APES_DOCX))
    snippet_text = next(p.text for p in doc.paragraphs if len(p.text.strip()) > 30)

    out = DocxVisualMarker().mark_to_bytes(
        _APES_DOCX,
        [ChunkSnippet(text=snippet_text)],
    )

    assert isinstance(out, (bytes, bytearray))
    # DOCX is a ZIP; verify it opens correctly.
    with zipfile.ZipFile(io.BytesIO(out)) as zf:
        xml = zf.read("word/document.xml")
    assert b"w:highlight" in xml


@docx_required
@apes_docx_required
def test_docx_marker_no_match_still_returns_valid_docx():
    """Snippet with no match must not crash; output is a valid DOCX."""
    out = DocxVisualMarker().mark_to_bytes(
        _APES_DOCX,
        [ChunkSnippet(text="this phrase does not appear anywhere zzz123")],
    )
    # Must still be a valid ZIP/DOCX.
    with zipfile.ZipFile(io.BytesIO(out)):
        pass


@docx_required
@apes_docx_required
def test_docx_marker_empty_snippets_returns_valid_docx():
    out = DocxVisualMarker().mark_to_bytes(_APES_DOCX, [])
    with zipfile.ZipFile(io.BytesIO(out)):
        pass


@docx_required
@apes_docx_required
def test_docx_marker_does_not_modify_source(tmp_path: Path):
    """The source DOCX on disk must be byte-identical after marking."""
    work = tmp_path / "Apes.docx"
    work.write_bytes(_APES_DOCX.read_bytes())
    before = work.read_bytes()

    DocxVisualMarker().mark_to_bytes(
        work,
        [ChunkSnippet(text="Gorillas")],
    )

    assert work.read_bytes() == before


# ---------------------------------------------------------------------------
# PptxVisualMarker
# ---------------------------------------------------------------------------


@pptx_required
@lions_pptx_required
def test_pptx_marker_returns_valid_pptx_bytes():
    """Highlighting a known slide paragraph returns valid PPTX bytes with a:highlight."""
    from pptx import Presentation
    from pptx.shapes.autoshape import Shape

    prs = Presentation(str(_LIONS_PPTX))
    slide = list(prs.slides)[0]
    snippet_text = next(
        "".join(r.text for r in para.runs)
        for shape in slide.shapes
        if isinstance(shape, Shape) and shape.has_text_frame
        for para in shape.text_frame.paragraphs
        if len("".join(r.text for r in para.runs).strip()) > 20
    )

    out = PptxVisualMarker().mark_to_bytes(
        _LIONS_PPTX,
        [ChunkSnippet(text=snippet_text, page_number=1)],
    )

    assert isinstance(out, (bytes, bytearray))
    # PPTX is a ZIP; verify slide XML contains the highlight element.
    with zipfile.ZipFile(io.BytesIO(out)) as zf:
        slide_names = sorted(
            n
            for n in zf.namelist()
            if n.startswith("ppt/slides/slide") and n.endswith(".xml")
        )
        slide_xml = zf.read(slide_names[0])
    assert b"a:highlight" in slide_xml


@pptx_required
@lions_pptx_required
def test_pptx_marker_no_match_still_returns_valid_pptx():
    """Snippet with no match must not crash; output is a valid PPTX."""
    out = PptxVisualMarker().mark_to_bytes(
        _LIONS_PPTX,
        [ChunkSnippet(text="this phrase does not appear anywhere zzz123")],
    )
    with zipfile.ZipFile(io.BytesIO(out)):
        pass


@pptx_required
@lions_pptx_required
def test_pptx_marker_empty_snippets_returns_valid_pptx():
    out = PptxVisualMarker().mark_to_bytes(_LIONS_PPTX, [])
    with zipfile.ZipFile(io.BytesIO(out)):
        pass


@pptx_required
@lions_pptx_required
def test_pptx_marker_does_not_modify_source(tmp_path: Path):
    """The source PPTX on disk must be byte-identical after marking."""
    work = tmp_path / "Lions.pptx"
    work.write_bytes(_LIONS_PPTX.read_bytes())
    before = work.read_bytes()

    PptxVisualMarker().mark_to_bytes(
        work,
        [ChunkSnippet(text="Lions", page_number=1)],
    )

    assert work.read_bytes() == before


# ---------------------------------------------------------------------------
# PlainTextVisualMarker
# ---------------------------------------------------------------------------


fish_txt_required = pytest.mark.skipif(
    not _FISH_TXT.is_file(), reason="Fish.txt test fixture missing"
)
cats_md_required = pytest.mark.skipif(
    not _CATS_MD.is_file(), reason="Cats.md test fixture missing"
)


@fish_txt_required
def test_txt_marker_wraps_matching_line():
    """A matching line is wrapped with <mark> HTML tags."""
    first_content_line = next(
        l.strip()
        for l in _FISH_TXT.read_text(encoding="utf-8").splitlines()
        if l.strip()
    )
    out = (
        PlainTextVisualMarker()
        .mark_to_bytes(
            _FISH_TXT,
            [ChunkSnippet(text=first_content_line)],
        )
        .decode("utf-8")
    )
    assert f"<mark>{first_content_line}</mark>" in out


@fish_txt_required
def test_txt_marker_no_match_returns_unchanged():
    original = _FISH_TXT.read_text(encoding="utf-8")
    out = (
        PlainTextVisualMarker()
        .mark_to_bytes(
            _FISH_TXT,
            [ChunkSnippet(text="this phrase does not appear anywhere zzz123")],
        )
        .decode("utf-8")
    )
    assert out == original


@fish_txt_required
def test_txt_marker_empty_snippets_returns_unchanged():
    original = _FISH_TXT.read_text(encoding="utf-8")
    out = PlainTextVisualMarker().mark_to_bytes(_FISH_TXT, []).decode("utf-8")
    assert out == original


@pytest.mark.parametrize(
    ("line", "snippet", "matched"),
    [
        ("a b c", "x a b c y", False),
        ("a b c d", "x a b c d y", True),
        ("prefix abcdefghijk suffix", "abcdefghijk", False),
        ("prefix abcdefghijkl suffix", "abcdefghijkl", True),
        ("élève jump CAFÉ_2 end", "ÉLÈVE—JUMP! café_2 END", True),
        ("a b c d", "a b x c d", False),
    ],
)
def test_txt_marker_matching_boundaries(
    tmp_path: Path, line: str, snippet: str, matched: bool
):
    source = tmp_path / "source.txt"
    source.write_text(line, encoding="utf-8")

    result = (
        PlainTextVisualMarker()
        .mark_to_bytes(source, [ChunkSnippet(text=snippet)])
        .decode("utf-8")
    )

    assert result == (f"<mark>{line}</mark>" if matched else line)


@fish_txt_required
def test_txt_marker_does_not_modify_source(tmp_path: Path):
    work = tmp_path / "Fish.txt"
    work.write_bytes(_FISH_TXT.read_bytes())
    before = work.read_bytes()
    PlainTextVisualMarker().mark_to_bytes(work, [ChunkSnippet(text="fish")])
    assert work.read_bytes() == before


@cats_md_required
def test_md_marker_wraps_matching_line_with_mark_tag():
    """A matching Markdown paragraph line gets <mark>…</mark> wrapping."""
    body_line = next(
        l.strip()
        for l in _CATS_MD.read_text(encoding="utf-8").splitlines()
        if l.strip() and not l.startswith("#")
    )
    out = (
        PlainTextVisualMarker()
        .mark_to_bytes(
            _CATS_MD,
            [ChunkSnippet(text=body_line)],
        )
        .decode("utf-8")
    )
    assert f"<mark>{body_line}</mark>" in out


@cats_md_required
def test_md_marker_preserves_heading_prefix():
    """Heading lines keep their ``#`` prefix outside the mark tag."""
    heading_line = next(
        l.rstrip()
        for l in _CATS_MD.read_text(encoding="utf-8").splitlines()
        if l.startswith("## ")
    )
    heading_text = heading_line.lstrip("# ").strip()
    out = (
        PlainTextVisualMarker()
        .mark_to_bytes(
            _CATS_MD,
            [ChunkSnippet(text=heading_text)],
        )
        .decode("utf-8")
    )
    # The ## prefix must remain outside the mark tag.
    assert f"## <mark>{heading_text}</mark>" in out


@cats_md_required
def test_md_marker_does_not_modify_source(tmp_path: Path):
    work = tmp_path / "Cats.md"
    work.write_bytes(_CATS_MD.read_bytes())
    before = work.read_bytes()
    PlainTextVisualMarker().mark_to_bytes(work, [ChunkSnippet(text="cats")])
    assert work.read_bytes() == before


def test_md_marker_highlights_picture_reference_and_links_marked_asset(tmp_path: Path):
    source = tmp_path / "guide.md"
    image = tmp_path / "diagram.png"
    source.write_text("# Guide\n![diagram](diagram.png)\n", encoding="utf-8")
    image.write_bytes(b"image")

    output = (
        PlainTextVisualMarker()
        .mark_to_bytes(
            source,
            [
                ChunkSnippet(
                    text="Serial ZX-24",
                    color="orange",
                    image_asset_path=str(image),
                    image_line=2,
                )
            ],
        )
        .decode("utf-8")
    )

    assert "<mark><strong>![diagram](diagram.png)</strong></mark>" in output
    assert f"[Open marked image]({marked_image_filename(image)})" in output


def test_image_marker_draws_border_without_modifying_source(tmp_path: Path):
    source = tmp_path / "diagram.png"
    Image.new("RGB", (40, 30), "white").save(source)
    original = source.read_bytes()

    output = ImageVisualMarker().mark_to_bytes(
        source,
        [ChunkSnippet(text="OCR evidence", color="#FF8000")],
    )

    assert source.read_bytes() == original
    with Image.open(io.BytesIO(output)) as marked:
        assert marked.getpixel((1, 1)) == (255, 128, 0)
        assert marked.getpixel((20, 15)) == (255, 255, 255)


def test_marked_markdown_includes_marked_local_image_asset(tmp_path: Path):
    doc_dir = tmp_path / "docs"
    doc_dir.mkdir()
    source = doc_dir / "guide.md"
    ref_dir = tmp_path / "TestDocsRefPics"
    ref_dir.mkdir()
    image = ref_dir / "diagram.png"
    source.write_text("![diagram](../TestDocsRefPics/diagram.png)\n", encoding="utf-8")
    Image.new("RGB", (40, 30), "white").save(image)
    cfg = MagicMock()
    cfg.get_str.side_effect = lambda key, *_args, **_kwargs: (
        {
            "DEBUG_LEVEL": "none",
            "_ABSOLUTE_PATH": str(tmp_path),
            "DOC_DIR": str(doc_dir),
        }[key]
    )
    service = object.__new__(DocumentMarkingService)
    service.cfg = cfg
    service.pretty = MagicMock()
    snippet = ChunkSnippet(
        text="Serial ZX-24",
        color="orange",
        image_asset_path=str(image),
        image_line=1,
    )

    with patch.object(
        DocumentMarkingService, "_mark_pdfs_in_parallel", return_value={}
    ):
        produced = service._produce_marked_bytes({str(source): [snippet]}, {}, "yellow")

    assert [path for path, _data in produced] == [str(source), str(image)]
    marked_markdown = produced[0][1].decode("utf-8")
    assert (
        "<mark><strong>![diagram](../TestDocsRefPics/diagram.png)</strong></mark>"
        in marked_markdown
    )
    assert f"[Open marked image]({marked_image_filename(image)})" in marked_markdown
    with Image.open(io.BytesIO(produced[1][1])) as marked_image:
        assert marked_image.getpixel((1, 1)) == (255, 165, 0)


def test_marking_rejects_grounded_image_outside_project_root(tmp_path: Path):
    project_root = tmp_path / "project"
    doc_dir = project_root / "docs"
    doc_dir.mkdir(parents=True)
    source = doc_dir / "guide.md"
    source.write_text("![diagram](../../outside.png)\n", encoding="utf-8")
    outside_image = tmp_path / "outside.png"
    Image.new("RGB", (40, 30), "white").save(outside_image)
    cfg = MagicMock()
    cfg.get_str.side_effect = lambda key, *_args, **_kwargs: (
        {
            "DEBUG_LEVEL": "ge 3000",
            "_ABSOLUTE_PATH": str(project_root),
            "DOC_DIR": str(doc_dir),
        }[key]
    )
    service = object.__new__(DocumentMarkingService)
    service.cfg = cfg
    service.pretty = MagicMock()
    snippet = ChunkSnippet(
        text="Serial ZX-24",
        color="orange",
        image_asset_path=str(outside_image),
        image_line=1,
    )

    with patch.object(
        DocumentMarkingService, "_mark_pdfs_in_parallel", return_value={}
    ):
        produced = service._produce_marked_bytes({str(source): [snippet]}, {}, "yellow")

    assert len(produced) == 1
    assert "[Open marked image]" not in produced[0][1].decode("utf-8")
    assert any(
        call.args[0] == "W" and call.kwargs.get("color") == ORANGE
        for call in service.pretty.write.call_args_list
    )


# ---------------------------------------------------------------------------
# PdfVisualMarker._find_rects — token-window fallback for tables/blocks
# ---------------------------------------------------------------------------


def _word(text: str, x0: float) -> dict[str, Any]:
    """Synthetic pdfplumber word box on a single line."""
    return {"text": text, "x0": x0, "x1": x0 + 10.0, "top": 0.0, "bottom": 5.0}


def test_find_rects_token_window_fallback_for_tablelike_text():
    """A block with no newlines/sentence punctuation whose full token order is
    broken on the page still yields rects via the fixed-size window fallback."""
    from VisualMarkers.PdfVisualMarker import _find_rects

    # "zulu" splits the target's tokens so the full sequence never matches, but
    # each contiguous 4-token window does.
    page_words = [
        _word("alpha", 0),
        _word("bravo", 10),
        _word("charlie", 20),
        _word("delta", 30),
        _word("zulu", 40),
        _word("echo", 50),
        _word("foxtrot", 60),
        _word("golf", 70),
        _word("hotel", 80),
    ]
    target = "alpha bravo charlie delta echo foxtrot golf hotel"
    rects = _find_rects(page_words, page_height=100.0, text=target)
    assert len(rects) == 2


def test_find_rects_prefers_full_match_over_windows():
    """When the full sequence matches, a single merged rect is returned."""
    from VisualMarkers.PdfVisualMarker import _find_rects

    page_words = [
        _word(t, i * 10) for i, t in enumerate(["one", "two", "three", "four"])
    ]
    rects = _find_rects(page_words, page_height=100.0, text="one two three four")
    assert len(rects) == 1


def test_find_rects_fragment_fallback_preserves_order_and_deduplicates():
    from VisualMarkers.PdfVisualMarker import _find_rects

    page_words = [
        _word(word, i * 10)
        for i, word in enumerate(
            ["alpha", "bravo", "charlie", "zulu", "delta", "echo", "foxtrot"]
        )
    ]
    text = "Alpha bravo charlie.\nAlpha bravo charlie.\nDelta echo foxtrot."

    assert _find_rects(page_words, page_height=100.0, text=text) == [
        (0, 95.0, 30, 100.0),
        (40, 95.0, 70, 100.0),
    ]
