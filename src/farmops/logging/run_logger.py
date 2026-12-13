from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from farmops.device.adapter import DeviceAdapter


@dataclass
class RoundRecord:
    task: str
    kind: str
    credited: bool
    reasons: list[str] = field(default_factory=list)
    timestamp: str = field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat()
    )


class RunLogger:
    def __init__(self, runs_dir: Path | str = "runs", name: str | None = None) -> None:
        self.root = Path(runs_dir)
        self.dir = self.root / (name or datetime.now().strftime("%Y%m%d-%H%M%S"))
        self.dir.mkdir(parents=True, exist_ok=False)
        self.rounds: list[RoundRecord] = []

    def screenshot(self, adapter: DeviceAdapter, label: str) -> Path:
        path = self.dir / f"{label}.png"
        adapter.screenshot(path)
        return path

    def record_round(self, record: RoundRecord) -> None:
        self.rounds.append(record)
        with (self.dir / "rounds.jsonl").open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(asdict(record), ensure_ascii=False) + "\n")

    def finish(self, meta: dict[str, Any] | None = None) -> Path:
        (self.dir / "meta.json").write_text(
            json.dumps(meta or {}, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        lines = [
            "# Run report",
            "",
            f"Rounds: {len(self.rounds)}",
            f"Credited: {sum(1 for item in self.rounds if item.credited)}",
            "",
            "| Task | Kind | Credited | Evidence |",
            "|---|---|---|---|",
        ]
        for item in self.rounds:
            evidence = "; ".join(item.reasons) or "-"
            lines.append(
                f"| {item.task} | {item.kind} | {item.credited} | {evidence} |"
            )
        report = self.dir / "report.md"
        report.write_text("\n".join(lines) + "\n", encoding="utf-8")
        return report
