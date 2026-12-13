from __future__ import annotations

import base64
from pathlib import Path

# 1x1 transparent PNG, so replayed runs still produce a screenshot file.
_TINY_PNG = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8DwHwAFAAH/q842iQAAAABJRU5ErkJggg=="
)


class FakeAdapter:
    """Replays a recorded fixture. Records actions instead of performing them."""

    def __init__(self, fixture_dir: Path | str, xml_name: str = "screen.xml") -> None:
        self._xml = (Path(fixture_dir) / xml_name).read_text(encoding="utf-8")
        self.actions: list[tuple] = []

    def dump(self) -> str:
        return self._xml

    def screenshot(self, path: Path | str) -> None:
        Path(path).write_bytes(_TINY_PNG)
        self.actions.append(("screenshot", str(path)))

    def tap(self, x: int, y: int) -> None:
        self.actions.append(("tap", x, y))

    def launch(self, package: str, activity: str | None = None) -> None:
        self.actions.append(("launch", package, activity))

    def foreground_package(self) -> str:
        return "fake.adapter"

    def back(self) -> None:
        self.actions.append(("back",))
