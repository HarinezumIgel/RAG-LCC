"""Shared OCR engine wrapper."""

from __future__ import annotations

import pytesseract  # type: ignore[import-not-found]
from PIL import Image


class OCR:
    def extract_text(self, image: Image.Image) -> str:
        return str(pytesseract.image_to_string(image))
