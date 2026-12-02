"""Format-specific extraction of OCR evidence from embedded pictures."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass

OCRMetadataValue = str | int | float | bool


@dataclass(frozen=True)
class PictureOCRBlock:
    text: str
    metadata: dict[str, OCRMetadataValue]


class PictureOCRExtractor(ABC):
    @abstractmethod
    def extract(self, file_path: str) -> list[PictureOCRBlock]:
        """Return OCR text blocks with source-location metadata."""
