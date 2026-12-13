from __future__ import annotations

from pathlib import Path


class U2Adapter:
    """Thin wrapper around uiautomator2; imported lazily so tests need no device libs."""

    def __init__(self, serial: str | None = None) -> None:
        try:
            import uiautomator2 as u2
        except ImportError as exc:
            raise RuntimeError(
                "uiautomator2 is not installed; run: pip install -e '.[device]'"
            ) from exc
        self._device = u2.connect(serial) if serial else u2.connect()

    def dump(self) -> str:
        return self._device.dump()

    def screenshot(self, path: Path | str) -> None:
        self._device.screenshot(str(path))

    def tap(self, x: int, y: int) -> None:
        self._device.click(x, y)

    def launch(self, package: str, activity: str | None = None) -> None:
        if activity:
            self._device.app_start(package, activity)
        else:
            self._device.app_start(package)

    def foreground_package(self) -> str:
        return self._device.app_current().get("package", "")

    def back(self) -> None:
        self._device.press("back")
