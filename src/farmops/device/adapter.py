from __future__ import annotations

from pathlib import Path
from typing import Protocol, runtime_checkable


@runtime_checkable
class DeviceAdapter(Protocol):
    """Minimal surface the rest of the project is allowed to use."""

    def dump(self) -> str:
        """Return the current UI hierarchy as uiautomator XML."""
        ...

    def screenshot(self, path: Path | str) -> None:
        """Save a screenshot of the current screen."""
        ...

    def tap(self, x: int, y: int) -> None:
        ...

    def launch(self, package: str, activity: str | None = None) -> None:
        ...

    def foreground_package(self) -> str:
        ...

    def back(self) -> None:
        ...
