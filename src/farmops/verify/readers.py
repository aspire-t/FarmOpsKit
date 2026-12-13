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


def match_patterns(text: str, patterns: tuple[AnchorPattern, ...]) -> dict[str, str]:
    found: dict[str, str] = {}
    for pattern in patterns:
        match = re.search(pattern.regex, text)
        if match:
            found[pattern.name] = match.group(1) if match.groups() else match.group(0)
    return found


def load_patterns(path: Path | str = ANCHORS_PATH) -> tuple[AnchorPattern, ...]:
    config = load_yaml(path)
    return tuple(
        AnchorPattern(item["name"], item["regex"])
        for item in config.get("patterns", ())
    )


class TextAnchorReader:
    """Reads numeric anchors from UI text and content descriptions."""

    def __init__(self, patterns: tuple[AnchorPattern, ...]) -> None:
        self.patterns = patterns

    @classmethod
    def from_file(cls, path: Path | str = ANCHORS_PATH) -> "TextAnchorReader":
        return cls(load_patterns(path))

    def read(self, snapshot: ScreenSnapshot) -> dict[str, str]:
        found: dict[str, str] = {}
        for element in snapshot.elements:
            text = f"{element.text} {element.content_desc}".strip()
            if not text:
                continue
            for name, value in match_patterns(text, self.patterns).items():
                found.setdefault(name, value)
        return found
