from pathlib import Path

from farmops.perception.parser import parse_dump
from farmops.verify.ocr_reader import HybridAnchorReader, OCRAnchorReader

FIXTURE = Path(__file__).resolve().parents[1] / "fixtures" / "alipay_farm" / "screen.xml"


def test_ocr_fills_anchor_missing_from_ui_text():
    snapshot = parse_dump(
        FIXTURE.read_text(encoding="utf-8"), image_path="fake.png"
    )
    ocr = OCRAnchorReader(recognize=lambda _: "肥料 260 集肥料 (3/5)")
    reader = HybridAnchorReader(ocr_reader=ocr)
    anchors = reader.read(snapshot)
    assert anchors["fertilizer"] == "260"
    assert anchors["progress"] == "3"


def test_ocr_is_not_called_without_screenshot():
    calls = []

    def recognize(path):
        calls.append(path)
        return "肥料 999"

    snapshot = parse_dump(FIXTURE.read_text(encoding="utf-8"))
    reader = HybridAnchorReader(ocr_reader=OCRAnchorReader(recognize=recognize))
    assert reader.read(snapshot).get("fertilizer") is None
    assert calls == []
