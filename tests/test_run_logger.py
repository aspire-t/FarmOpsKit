import json
from pathlib import Path

from farmops.device.fake_adapter import FakeAdapter
from farmops.logging.run_logger import RoundRecord, RunLogger

FIXTURE = Path(__file__).resolve().parents[1] / "fixtures" / "farm_list" / "screen.xml"


def test_run_logger_writes_report_and_jsonl(tmp_run_dir):
    logger = RunLogger(tmp_run_dir, name="run-1")
    adapter = FakeAdapter(FIXTURE.parent)
    assert logger.screenshot(adapter, "before").exists()
    logger.record_round(
        RoundRecord(task="浏览商品", kind="BROWSE", credited=True, reasons=["fertilizer: 1 -> 2"])
    )
    logger.record_round(
        RoundRecord(task="看小说", kind="OTHER", credited=False, reasons=[])
    )
    report = logger.finish({"device": "fake"})

    assert json.loads((logger.dir / "meta.json").read_text(encoding="utf-8")) == {"device": "fake"}
    lines = (logger.dir / "rounds.jsonl").read_text(encoding="utf-8").strip().splitlines()
    assert len(lines) == 2
    text = report.read_text(encoding="utf-8")
    assert "Rounds: 2" in text
    assert "浏览商品" in text
