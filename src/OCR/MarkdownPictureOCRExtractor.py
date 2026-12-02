"""Extract OCR text from local raster images referenced by Markdown files."""

from __future__ import annotations

import logging
import re
from pathlib import Path
from urllib.parse import unquote, urlsplit

import pytesseract  # type: ignore[import-not-found]
from markdown_it import MarkdownIt
from PIL import Image

from Config.Config import Config
from Gui.Colors import ORANGE
from Gui.PrettyWriter import PrettyWriter
from Helpers.DebugHelper import DebugHelper
from OCR.OCR import OCR
from OCR.PictureOCRExtractor import (OCRMetadataValue, PictureOCRBlock,
                                     PictureOCRExtractor)

logger = logging.getLogger(__name__)
_WINDOWS_ABSOLUTE_PATH = re.compile(r"^[A-Za-z]:[\\/]")
_MARKABLE_IMAGE_SUFFIXES = {
    ".png",
    ".jpg",
    ".jpeg",
    ".bmp",
    ".webp",
    ".tif",
    ".tiff",
}


class MarkdownPictureOCRExtractor(PictureOCRExtractor):
    def __init__(
        self,
        ocr: OCR | None = None,
        *,
        allowed_root: Path | str,
        cfg: Config | None = None,
        pretty: PrettyWriter | None = None,
    ) -> None:
        self.ocr = ocr or OCR()
        self.allowed_root = Path(allowed_root).resolve()
        self.cfg = cfg or Config()
        self.pretty = pretty or PrettyWriter(cfg=self.cfg)

    def extract(self, file_path: str) -> list[PictureOCRBlock]:
        markdown_path = Path(file_path).resolve()
        source = markdown_path.read_text(encoding="utf-8", errors="replace")
        tokens = MarkdownIt("commonmark").parse(source)
        blocks: list[PictureOCRBlock] = []
        seen_images: set[Path] = set()
        headings: dict[int, str] = {}

        for index, token in enumerate(tokens):
            if token.type == "heading_open":
                level = int(token.tag[1:])
                heading_token = tokens[index + 1] if index + 1 < len(tokens) else None
                heading = heading_token.content.strip() if heading_token else ""
                headings = {
                    depth: text for depth, text in headings.items() if depth < level
                }
                if heading:
                    headings[level] = heading

            if token.type != "inline" or not token.children or not token.map:
                continue
            image_line = token.map[0] + 1
            heading_path = " > ".join(headings[level] for level in sorted(headings))
            for child in token.children:
                if child.type != "image":
                    continue
                image_source = child.attrGet("src")
                if not isinstance(image_source, str) or not image_source:
                    continue
                image_path = self._resolve_local_image(markdown_path, image_source)
                if image_path is None or image_path in seen_images:
                    continue
                if image_path.suffix.lower() not in _MARKABLE_IMAGE_SUFFIXES:
                    logger.warning(
                        "Unsupported Markdown image format %s referenced by %s",
                        image_path.suffix,
                        markdown_path,
                    )
                    continue
                seen_images.add(image_path)
                try:
                    with Image.open(image_path) as image:
                        text = self.ocr.extract_text(image).strip()
                except (OSError, ValueError) as error:
                    logger.warning(
                        "Could not read Markdown image %s referenced by %s: %s",
                        image_source,
                        markdown_path,
                        error,
                    )
                    continue
                except (
                    pytesseract.TesseractNotFoundError,
                    pytesseract.TesseractError,
                ) as error:
                    logger.warning(
                        "OCR failed for Markdown images referenced by %s: %s",
                        markdown_path,
                        error,
                    )
                    return blocks
                if not text:
                    continue

                metadata: dict[str, OCRMetadataValue] = {
                    "ImageOCR": True,
                    "ImageFilePath": str(image_path),
                    "ImageSource": image_source,
                    "ImageLine": image_line,
                }
                if heading_path:
                    metadata["HeadingPath"] = heading_path
                blocks.append(PictureOCRBlock(text=text, metadata=metadata))
                if DebugHelper.check(self.cfg, 3000):
                    self.pretty.write(
                        "D",
                        "Markdown picture OCR",
                        f"Extracted image at line {image_line} "
                        f"({image_path.name}); {len(text)} OCR character(s)"
                        + (f"; heading={heading_path}" if heading_path else ""),
                    )
        return blocks

    def _resolve_local_image(
        self, markdown_path: Path, image_source: str
    ) -> Path | None:
        if _WINDOWS_ABSOLUTE_PATH.match(image_source):
            raw_path = Path(image_source)
        else:
            parts = urlsplit(image_source)
            if parts.scheme or parts.netloc:
                self._warn_outside_project(image_source, "non-local URL")
                return None
            raw_path = Path(unquote(parts.path))
            if not raw_path.is_absolute():
                raw_path = markdown_path.parent / raw_path

        try:
            resolved = raw_path.resolve()
            resolved.relative_to(self.allowed_root)
        except (OSError, ValueError):
            self._warn_outside_project(image_source, str(raw_path))
            logger.warning(
                "Ignoring Markdown image reference outside %s: %s",
                self.allowed_root,
                image_source,
            )
            return None
        if not resolved.is_file():
            logger.warning("Markdown image reference does not exist: %s", resolved)
            return None
        return resolved

    def _warn_outside_project(self, image_source: str, reason: str) -> None:
        self.pretty.write(
            "W",
            "Markdown picture OCR",
            f"Ignoring image reference outside project root (_ABSOLUTE_PATH): {image_source}",
            color=ORANGE,
        )
        if DebugHelper.check(self.cfg, 3000):
            self.pretty.write(
                "D",
                "Markdown picture OCR",
                f"Rejected image reference {image_source} ({reason}; "
                f"_ABSOLUTE_PATH={self.allowed_root})",
            )
