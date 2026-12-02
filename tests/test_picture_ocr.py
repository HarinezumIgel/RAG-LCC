from __future__ import annotations

from importlib import import_module
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest
from PIL import Image

from Gui.Colors import ORANGE
from Gui.Symbols import Symbols
from OCR import (
    MarkdownPictureOCRExtractor,
    OCR,
    PdfPictureOCRExtractor,
    PictureOCRBlock,
    PictureOCRExtractor,
)


class _FakeImage:
    def __init__(self) -> None:
        self.closed = False

    def close(self) -> None:
        self.closed = True


class _FakeCrop:
    def __init__(self, image: _FakeImage) -> None:
        self.image = image
        self.resolution: int | None = None

    def to_image(self, *, resolution: int) -> SimpleNamespace:
        self.resolution = resolution
        return SimpleNamespace(original=self.image)


class _FakePage:
    def __init__(self) -> None:
        self.bbox = (0.0, 0.0, 300.0, 200.0)
        self.images = [
            {"x0": 10, "top": 20, "x1": 110, "bottom": 80},
            {"x0": 10, "top": 20, "x1": 110, "bottom": 80},
            {"x0": 40, "top": 30, "x1": 40, "bottom": 90},
        ]
        self.crops: list[_FakeCrop] = []
        self.crop_bounds: list[tuple[float, float, float, float]] = []

    def crop(self, bounds: tuple[float, float, float, float]) -> _FakeCrop:
        self.crop_bounds.append(bounds)
        crop = _FakeCrop(_FakeImage())
        self.crops.append(crop)
        return crop


class _FakePDF:
    def __init__(self, page: _FakePage) -> None:
        self.pages = [page]

    def __enter__(self) -> _FakePDF:
        return self

    def __exit__(self, *_args: object) -> None:
        return None


class _FakeOCR(OCR):
    def __init__(self, text: str) -> None:
        self.text = text
        self.calls = 0

    def extract_text(self, image: Image.Image) -> str:
        self.calls += 1
        return self.text


def test_ocr_wrapper_uses_tesseract(monkeypatch):
    ocr_module = import_module("OCR.OCR")

    monkeypatch.setattr(ocr_module.pytesseract, "image_to_string", lambda _image: "raw")
    image = Image.new("RGB", (1, 1))
    try:
        assert OCR().extract_text(image) == "raw"
    finally:
        image.close()


def test_picture_extractor_returns_deduplicated_text_with_pdf_location(monkeypatch):
    import pdfplumber

    page = _FakePage()
    pdf = _FakePDF(page)
    monkeypatch.setattr(pdfplumber, "open", lambda _path: pdf)
    ocr = _FakeOCR("  serial number ZX-24  ")
    extractor = PdfPictureOCRExtractor(ocr, resolution=240)

    assert isinstance(extractor, PictureOCRExtractor)
    blocks = extractor.extract("sample.pdf")

    assert blocks == [
        PictureOCRBlock(
            text="serial number ZX-24",
            metadata={
                "PageNumber": 1,
                "ImageOCR": True,
                "ImageX0": 10.0,
                "ImageTop": 20.0,
                "ImageX1": 110.0,
                "ImageBottom": 80.0,
            },
        )
    ]
    assert ocr.calls == 1
    assert page.crop_bounds == [(10.0, 20.0, 110.0, 80.0)]
    assert page.crops[0].resolution == 240
    assert page.crops[0].image.closed


def test_picture_ocr_progress_shows_completed_pages_and_active_picture(
    monkeypatch, capsys
):
    import pdfplumber

    first_page = _FakePage()
    second_page = _FakePage()
    second_page.images = []
    pdf = _FakePDF(first_page)
    pdf.pages.append(second_page)
    monkeypatch.setattr(pdfplumber, "open", lambda _path: pdf)

    class _ProgressOCR(OCR):
        def extract_text(self, image: Image.Image) -> str:
            output = capsys.readouterr().err
            assert "PDF picture OCR" in output
            assert "page=1 picture=1/3" in output
            return "visible"

    blocks = PdfPictureOCRExtractor(_ProgressOCR()).extract("sample.pdf")

    assert len(blocks) == 1
    output = capsys.readouterr().err
    assert "PDF picture OCR: 2 page(s) [" in output
    assert "page=2" in output
    assert first_page.crops[0].image.closed


@pytest.mark.parametrize(
    ("matrix", "expected_bounds"),
    [
        ("200 0 0 80 50 50", (50.0, 70.0, 250.0, 150.0)),
        ("200 0 0 80 -5 150", (0.0, 0.0, 195.0, 50.0)),
        ("200 0 0 80 300 50", None),
        ("200 0 0 80 -400 50", None),
    ],
)
def test_picture_extractor_crops_a_real_embedded_pdf_image(
    tmp_path, caplog, matrix, expected_bounds
):
    from pypdf import PdfWriter
    from pypdf.generic import (
        DecodedStreamObject,
        DictionaryObject,
        NameObject,
        NumberObject,
    )

    image = Image.new("RGB", (40, 20), "white")
    writer = PdfWriter()
    page = writer.add_blank_page(width=300, height=200)
    image_xobject = DecodedStreamObject()
    image_xobject.set_data(image.tobytes())
    image_xobject.update(
        {
            NameObject("/Type"): NameObject("/XObject"),
            NameObject("/Subtype"): NameObject("/Image"),
            NameObject("/Width"): NumberObject(40),
            NameObject("/Height"): NumberObject(20),
            NameObject("/ColorSpace"): NameObject("/DeviceRGB"),
            NameObject("/BitsPerComponent"): NumberObject(8),
        }
    )
    image_ref = writer._add_object(image_xobject)
    page[NameObject("/Resources")] = DictionaryObject(
        {NameObject("/XObject"): DictionaryObject({NameObject("/Im0"): image_ref})}
    )
    content = DecodedStreamObject()
    content.set_data(f"q {matrix} cm /Im0 Do Q".encode("ascii"))
    page[NameObject("/Contents")] = writer._add_object(content)
    pdf_path = tmp_path / "embedded-picture.pdf"
    writer.write(pdf_path)
    image.close()

    ocr = _FakeOCR("Part number ZX-24")
    blocks = PdfPictureOCRExtractor(ocr).extract(str(pdf_path))

    assert "Could not render embedded PDF picture" not in caplog.text
    if expected_bounds is None:
        assert blocks == []
        assert ocr.calls == 0
        return

    assert len(blocks) == 1
    assert blocks[0].text == "Part number ZX-24"
    assert blocks[0].metadata == {
        "PageNumber": 1,
        "ImageOCR": True,
        "ImageX0": expected_bounds[0],
        "ImageTop": expected_bounds[1],
        "ImageX1": expected_bounds[2],
        "ImageBottom": expected_bounds[3],
    }
    assert ocr.calls == 1


def test_picture_extractor_clips_to_page_bbox_and_deduplicates(monkeypatch):
    import pdfplumber

    page = _FakePage()
    page.bbox = (10.0, 20.0, 110.0, 120.0)
    page.images = [
        {"x0": 0, "top": 0, "x1": 120, "bottom": 130},
        {"x0": 5, "top": 10, "x1": 115, "bottom": 125},
        {"x0": 110, "top": 30, "x1": 130, "bottom": 50},
    ]
    monkeypatch.setattr(pdfplumber, "open", lambda _path: _FakePDF(page))
    ocr = _FakeOCR("visible")

    blocks = PdfPictureOCRExtractor(ocr).extract("sample.pdf")

    assert page.crop_bounds == [(10.0, 20.0, 110.0, 120.0)]
    assert ocr.calls == 1
    assert blocks[0].metadata == {
        "PageNumber": 1,
        "ImageOCR": True,
        "ImageX0": 10.0,
        "ImageTop": 20.0,
        "ImageX1": 110.0,
        "ImageBottom": 120.0,
    }


@pytest.mark.parametrize("emoji", [True, False])
def test_picture_extractor_logs_rendering_failure(monkeypatch, caplog, capsys, emoji):
    import logging
    import pdfplumber

    page = _FakePage()

    def fail_crop(_bounds):
        raise ValueError("render failed")

    monkeypatch.setattr(page, "crop", fail_crop)
    monkeypatch.setattr(pdfplumber, "open", lambda _path: _FakePDF(page))
    monkeypatch.setattr(Symbols, "_use_emoji", lambda: emoji)
    ocr = _FakeOCR("not called")

    with caplog.at_level(logging.WARNING):
        blocks = PdfPictureOCRExtractor(ocr).extract("sample.pdf")

    assert blocks == []
    assert ocr.calls == 0
    assert "Could not render embedded PDF picture" in caplog.text
    assert "render failed" in caplog.text
    output = capsys.readouterr().out
    assert ("🟠 " if emoji else f"{ORANGE}●{ORANGE}  ") in output
    assert "Image extraction" in output
    assert "render failed" in output


def test_picture_extractor_logs_tesseract_failure_without_aborting(
    monkeypatch, caplog, capsys
):
    import logging
    import pdfplumber
    import pytesseract

    page = _FakePage()
    pdf = _FakePDF(page)
    monkeypatch.setattr(pdfplumber, "open", lambda _path: pdf)
    monkeypatch.setattr(Symbols, "_use_emoji", lambda: True)

    class _FailingOCR(OCR):
        def extract_text(self, image: Image.Image) -> str:
            raise pytesseract.TesseractNotFoundError()

    with caplog.at_level(logging.WARNING):
        blocks = PdfPictureOCRExtractor(_FailingOCR()).extract("sample.pdf")

    assert blocks == []
    assert "OCR failed for embedded PDF pictures" in caplog.text
    assert "🟠 Image extraction" in capsys.readouterr().out
    assert page.crops[0].image.closed


def test_markdown_extractor_reads_local_images_with_heading_and_line_metadata(
    tmp_path,
):
    doc_dir = tmp_path / "docs"
    doc_dir.mkdir()
    ref_dir = tmp_path / "TestDocsRefPics"
    ref_dir.mkdir()
    image_path = ref_dir / "diagram.png"
    Image.new("RGB", (4, 3), "white").save(image_path)
    markdown_path = doc_dir / "manual.md"
    markdown_path.write_text(
        "# Technical details\n\n![diagram](../TestDocsRefPics/diagram.png)\n\n"
        "![remote](https://example.invalid/remote.png)\n",
        encoding="utf-8",
    )
    ocr = _FakeOCR("Serial ZX-24")
    cfg = MagicMock()
    cfg.get_str.return_value = "ge 3000"
    pretty = MagicMock()

    blocks = MarkdownPictureOCRExtractor(
        ocr,
        allowed_root=tmp_path,
        cfg=cfg,
        pretty=pretty,
    ).extract(str(markdown_path))

    assert blocks == [
        PictureOCRBlock(
            text="Serial ZX-24",
            metadata={
                "ImageOCR": True,
                "ImageFilePath": str(image_path.resolve()),
                "ImageSource": "../TestDocsRefPics/diagram.png",
                "ImageLine": 3,
                "HeadingPath": "Technical details",
            },
        )
    ]
    assert ocr.calls == 1
    pretty.write.assert_any_call(
        "D",
        "Markdown picture OCR",
        "Extracted image at line 3 (diagram.png); 12 OCR character(s); "
        "heading=Technical details",
    )
    pretty.write.assert_any_call(
        "W",
        "Markdown picture OCR",
        "Ignoring image reference outside project root (_ABSOLUTE_PATH): "
        "https://example.invalid/remote.png",
        color=ORANGE,
    )
    pretty.write.assert_any_call(
        "D",
        "Markdown picture OCR",
        "Rejected image reference https://example.invalid/remote.png "
        "(non-local URL; _ABSOLUTE_PATH=" + str(tmp_path.resolve()) + ")",
    )


def test_markdown_extractor_warns_and_skips_images_outside_project_root(tmp_path):
    project_root = tmp_path / "project"
    doc_dir = project_root / "docs"
    doc_dir.mkdir(parents=True)
    outside_image = tmp_path / "outside.png"
    Image.new("RGB", (4, 3), "white").save(outside_image)
    markdown_path = doc_dir / "manual.md"
    markdown_path.write_text("![outside](../../outside.png)\n", encoding="utf-8")
    pretty = MagicMock()
    cfg = MagicMock()
    cfg.get_str.return_value = "none"

    blocks = MarkdownPictureOCRExtractor(
        _FakeOCR("should not be called"),
        allowed_root=project_root,
        cfg=cfg,
        pretty=pretty,
    ).extract(str(markdown_path))

    assert blocks == []
    pretty.write.assert_any_call(
        "W",
        "Markdown picture OCR",
        "Ignoring image reference outside project root (_ABSOLUTE_PATH): ../../outside.png",
        color=ORANGE,
    )
