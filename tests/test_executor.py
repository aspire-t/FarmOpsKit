from farmops.device.fake_adapter import FakeAdapter
from farmops.execution.executor import StaticBrowseExecutor
from farmops.perception.parser import parse_dump
from farmops.tasks.scanner import scan_tasks
from pathlib import Path

FIXTURE = Path(__file__).resolve().parents[1] / "fixtures" / "farm_list" / "screen.xml"


def first_task():
    return scan_tasks(parse_dump(FIXTURE.read_text(encoding="utf-8"))).items[0]


def test_dry_run_does_not_touch_device():
    adapter = FakeAdapter(FIXTURE.parent)
    sleeps = []
    executor = StaticBrowseExecutor(dry_run=True, sleep_fn=sleeps.append)
    result = executor.execute(first_task(), adapter)
    assert result.dry_run is True
    assert adapter.actions == []
    assert sleeps == []


def test_live_execution_taps_waits_and_goes_back():
    adapter = FakeAdapter(FIXTURE.parent)
    sleeps = []
    executor = StaticBrowseExecutor(seconds=15, dry_run=False, sleep_fn=sleeps.append)
    result = executor.execute(first_task(), adapter)
    assert result.dry_run is False
    assert result.seconds == 15.0
    assert adapter.actions == [("tap", 930, 280), ("back",)]
    assert sleeps == [15]
