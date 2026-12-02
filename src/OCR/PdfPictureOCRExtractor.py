"""Extract OCR text and page bounds for embedded raster pictures in PDFs."""

from __future__ import annotations

import logging

import pytesseract  # type: ignore[import-not-found]
from tqdm import tqdm

from Gui.Colors import ORANGE
from Gui.PrettyWriter import PrettyWriter
from OCR.OCR import OCR
from OCR.PictureOCRExtractor import PictureOCRBlock, PictureOCRExtractor

logger = logging.getLogger(__name__)


class PdfPictureOCRExtractor(PictureOCRExtractor):
    def __init__(
        self,
        ocr: OCR | None = None,
        *,
        resolution: int = 300,
        pretty: PrettyWriter | None = None,
    ) -> None:
        self.ocr = ocr or OCR()
        self.resolution = resolution
        self.pretty = pretty or PrettyWriter(logger=logger)

    def extract(self, file_path: str) -> list[PictureOCRBlock]:
        import pdfplumber

        blocks: list[PictureOCRBlock] = []
        with pdfplumber.open(file_path) as pdf, tqdm(
            pdf.pages,
            desc=PrettyWriter.progress_description("PDF picture OCR"),
            unit="page(s)",
            dynamic_ncols=True,
            bar_format="{desc}: {n_fmt} {unit} [{elapsed}, {rate_fmt}] {postfix}",
        ) as progress:
            for page_number, page in enumerate(progress, start=1):
                progress.set_postfix_str(f"page={page_number}", refresh=True)
                seen_bounds: set[tuple[float, float, float, float]] = set()
                images = page.images
                for image_number, image in enumerate(images, start=1):
                    page_x0, page_top, page_x1, page_bottom = page.bbox
                    bounds = (
                        max(float(image["x0"]), page_x0),
                        max(float(image["top"]), page_top),
                        min(float(image["x1"]), page_x1),
                        min(float(image["bottom"]), page_bottom),
                    )
                    if bounds[2] <= bounds[0] or bounds[3] <= bounds[1]:
                        continue
                    normalized_bounds = (
                        round(bounds[0], 3),
                        round(bounds[1], 3),
                        round(bounds[2], 3),
                        round(bounds[3], 3),
                    )
                    if normalized_bounds in seen_bounds:
                        continue
                    seen_bounds.add(normalized_bounds)

                    progress.set_postfix_str(
                        f"page={page_number} picture={image_number}/{len(images)}",
                        refresh=True,
                    )
                    try:
                        cropped = (
                            page.crop(bounds)
                            .to_image(resolution=self.resolution)
                            .original
                        )
                    except (OSError, TypeError, ValueError) as error:
                        self.pretty.write(
                            "W",
                            "Image extraction",
                            f"Could not render embedded PDF picture on page {page_number} of {file_path}: {error}",
                            color=ORANGE,
                            icon_severity="WARNING_ORANGE",
                        )
                        continue
                    try:
                        text = self.ocr.extract_text(cropped).strip()
                    except (
                        pytesseract.TesseractNotFoundError,
                        pytesseract.TesseractError,
                    ) as error:
                        self.pretty.write(
                            "W",
                            "Image extraction",
                            f"OCR failed for embedded PDF pictures in {file_path}: {error}",
                            color=ORANGE,
                            icon_severity="WARNING_ORANGE",
                        )
                        return blocks
                    finally:
                        cropped.close()
                    if text:
                        x0, top, x1, bottom = bounds
                        blocks.append(
                            PictureOCRBlock(
                                text=text,
                                metadata={
                                    "PageNumber": page_number,
                                    "ImageOCR": True,
                                    "ImageX0": x0,
                                    "ImageTop": top,
                                    "ImageX1": x1,
                                    "ImageBottom": bottom,
                                },
                            )
                        )
        return blocks
