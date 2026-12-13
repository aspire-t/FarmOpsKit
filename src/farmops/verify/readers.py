from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from typing import Protocol

from farmops.config import ANCHORS_PATH, load_yaml
from farmops.perception.parser import ScreenSnapshot


@dataclass(frozen=True)
class AnchorPattern:
    name: str
    regex: str


class AnchorReader(Protocol):
    def read(self, snapshot: ScreenSnapshot) -> dict[str, str]:
        ...


class TextAnchorReader:
    """Reads numeric anchors from UI text and content descriptions."""

    def __init__(self, patterns: tuple[AnchorPattern, ...]) -> None:
        self.patterns = patterns

    @classmethod
    def from_file(cls, path: Path | str = ANCHORS_PATH) -> "TextAnchorReader":
        config = load_yaml(path)
        patterns = tuple(
            AnchorPattern(item["name"], item["regex"])
            for item in config.get("patterns", ())
        )
        return cls(patterns)

    def read(self, snapshot: ScreenSnapshot) -> dict[str, str]:
        found: dict[str, str] = {}
        for element in snapshot.elements:
            text = f"{element.text} {element.content_desc}".strip()
            if not text:
                continue
            for pattern in self.patterns:
                if pattern.name in found:
                    continue
                match = re.search(pattern.regex, text)
                if match:
                    found[pattern.name] = (
                        match.group(1) if match.groups() else match.group(0)
                    )
        return found
