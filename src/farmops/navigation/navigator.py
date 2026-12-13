from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path

from farmops.config import ROOT, load_yaml
from farmops.device.adapter import DeviceAdapter
from farmops.perception.parser import parse_dump

ENTRIES_PATH = ROOT / "config" / "entries.yaml"


class Module(StrEnum):
    TAOBAO_FARM = "taobao_farm"
    ALIPAY_FARM = "alipay_farm"


@dataclass(frozen=True)
class Entry:
    package: str
    activity: str | None
    markers: tuple[str, ...]


class Navigator:
    def __init__(self, entries: dict[Module, Entry]) -> None:
        self.entries = entries

    @classmethod
    def from_file(cls, path: Path | str = ENTRIES_PATH) -> "Navigator":
        config = load_yaml(path)
        entries = {
            Module(name): Entry(
                package=item["package"],
                activity=item.get("activity"),
                markers=tuple(item.get("markers", ())),
            )
            for name, item in config.items()
        }
        return cls(entries)

    def enter(self, module: Module, adapter: DeviceAdapter, *, dry_run: bool = True) -> bool:
        """Return True when the expected module page is on screen."""
        entry = self.entries[module]
        if not dry_run:
            adapter.launch(entry.package, entry.activity)
        snapshot = parse_dump(adapter.dump(), source=module.value)
        texts = snapshot.texts()
        return any(marker in text for marker in entry.markers for text in texts)
