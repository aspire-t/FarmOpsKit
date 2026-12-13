from __future__ import annotations

from pathlib import Path
from typing import Callable

from farmops.perception.parser import ScreenSnapshot

from .readers import AnchorPattern, AnchorReader, TextAnchorReader, load_patterns, match_patterns


def _default_recognize(image_path: Path | str) -> str:
    try:
        import pytesseract
        from PIL import Image
    except ImportError as exc:
        raise RuntimeError(
            "OCR dependencies are not installed; run: pip install -e '.[ocr]'"
        ) from exc
    return pytesseract.image_to_string(Image.open(image_path), lang="chi_sim+eng")


class OCRAnchorReader:
    """Fallback reader for screens whose numbers are rendered as images."""

    def __init__(
        self,
        patterns: tuple[AnchorPattern, ...] | None = None,
        recognize: Callable[[Path | str], str] | None = None,
    ) -> None:
        self.patterns = patterns or load_patterns()
        self._recognize = recognize or _default_recognize

    def recognize(self, image_path: Path | str) -> str:
        return self._recognize(image_path)

    def read(self, snapshot: ScreenSnapshot) -> dict[str, str]:
        if not snapshot.image_path:
            return {}
        return match_patterns(self.recognize(snapshot.image_path), self.patterns)


class HybridAnchorReader:
    """Prefer UI text; fall back to OCR only for anchors still missing."""

    def __init__(
        self,
        text_reader: TextAnchorReader | None = None,
        ocr_reader: OCRAnchorReader | None = None,
    ) -> None:
        self.text_reader = text_reader or TextAnchorReader.from_file()
        self.ocr_reader = ocr_reader or OCRAnchorReader()

    def read(self, snapshot: ScreenSnapshot) -> dict[str, str]:
        found = self.text_reader.read(snapshot)
        from_ocr = self.ocr_reader.read(snapshot)
        for name, value in from_ocr.items():
            found.setdefault(name, value)
        return found
