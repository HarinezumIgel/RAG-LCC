"""Draw a border around a whole raster image."""

from __future__ import annotations

import hashlib
from io import BytesIO
from pathlib import Path
from typing import Sequence

from PIL import Image, ImageColor, ImageDraw, ImageOps

from VisualMarkers.VisualMarker import ChunkSnippet, VisualMarker


def marked_image_filename(source_path: Path | str) -> str:
    path = Path(source_path).resolve()
    identity = str(path).casefold().encode("utf-8")
    suffix = hashlib.sha256(identity).hexdigest()[:8]
    return f"{path.stem}_{suffix}_marked{path.suffix}"


class ImageVisualMarker(VisualMarker):
    def mark_to_bytes(
        self,
        source_path: Path,
        snippets: Sequence[ChunkSnippet],
        *,
        highlight_color: str = "yellow",
    ) -> bytes:
        if not snippets:
            return source_path.read_bytes()

        with Image.open(source_path) as source:
            image = ImageOps.exif_transpose(source)
            image_format = source.format or source_path.suffix.lstrip(".").upper()
            color = snippets[0].color or highlight_color
            outline = ImageColor.getrgb(color)
            image = image.convert("RGBA" if "A" in image.getbands() else "RGB")
            draw = ImageDraw.Draw(image)
            width, height = image.size
            line_width = max(2, round(min(width, height) * 0.012))
            inset = line_width // 2
            draw.rectangle(
                (inset, inset, width - 1 - inset, height - 1 - inset),
                outline=outline,
                width=line_width,
            )

            output = BytesIO()
            save_options: dict[str, int] = {}
            if image_format.upper() in {"JPEG", "JPG"}:
                image = image.convert("RGB")
                save_options["quality"] = 95
            image.save(output, format=image_format, **save_options)
        return output.getvalue()
