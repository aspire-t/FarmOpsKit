from pathlib import Path

from farmops.perception.parser import parse_dump
from farmops.tasks.models import Progress
from farmops.tasks.scanner import scan_tasks

FIXTURES = Path(__file__).resolve().parents[1] / "fixtures"


def test_scan_reads_every_task_row():
    snapshot = parse_dump((FIXTURES / "farm_list" / "screen.xml").read_text(encoding="utf-8"))
    result = scan_tasks(snapshot)
    assert result.action_count == 10
    assert len(result.items) == 10
    assert [item.action_text for item in result.items].count("去浏览") == 3


def test_scan_recovers_title_and_progress():
    snapshot = parse_dump((FIXTURES / "farm_list" / "screen.xml").read_text(encoding="utf-8"))
    items = scan_tasks(snapshot).items
    browsed = next(item for item in items if item.title.startswith("浏览商品"))
    assert browsed.title == "浏览商品得肥料 (1/5)"
    assert browsed.progress == Progress(1, 5)
    assert browsed.bounds == (820, 240, 1040, 320)


def test_scan_leaves_progress_none_when_absent():
    snapshot = parse_dump((FIXTURES / "farm_list" / "screen.xml").read_text(encoding="utf-8"))
    items = scan_tasks(snapshot).items
    signin = next(item for item in items if item.title == "每日签到领肥料")
    assert signin.progress is None
