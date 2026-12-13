from pathlib import Path

from farmops.perception.parser import parse_dump

FIXTURES = Path(__file__).resolve().parents[1] / "fixtures"


def farm_snapshot():
    return parse_dump((FIXTURES / "farm_list" / "screen.xml").read_text(encoding="utf-8"))


def test_parse_dump_flattens_all_nodes():
    snapshot = farm_snapshot()
    assert snapshot.source == "device"
    assert len(snapshot.elements) == 31
    assert snapshot.elements[0].resource_id == "com.taobao.taobao:id/task_list"
    assert snapshot.elements[-1].text == "去浏览"


def test_parse_dump_extracts_bounds_and_flags():
    snapshot = farm_snapshot()
    action = next(element for element in snapshot.elements if element.text == "去邀请")
    assert action.bounds == (820, 540, 1040, 620)
    assert action.clickable is True
    assert action.parent_path == "/0/3"


def test_texts_ignores_empty_nodes():
    snapshot = farm_snapshot()
    assert "" not in snapshot.texts()
    assert "浏览商品得肥料 (1/5)" in snapshot.texts()
