from pathlib import Path

from farmops.perception.parser import parse_dump
from farmops.tasks.scanner import scan_tasks
from farmops.verify.readers import TextAnchorReader
from farmops.verify.verifier import Verifier

FIXTURES = Path(__file__).resolve().parents[1] / "fixtures"


def snapshot(name: str):
    path = FIXTURES / name / "screen.xml"
    return parse_dump(path.read_text(encoding="utf-8"), source=name)


def test_balance_and_progress_growth_is_credited():
    verifier = Verifier(TextAnchorReader.from_file())
    result = verifier.verify(snapshot("anchor_before"), snapshot("anchor_after"))
    assert result.credited is True
    assert any(reason.startswith("fertilizer:") for reason in result.reasons)
    assert any(reason.startswith("progress:") for reason in result.reasons)


def test_no_numeric_change_is_not_credited():
    verifier = Verifier(TextAnchorReader.from_file())
    result = verifier.verify(snapshot("anchor_before"), snapshot("anchor_before"))
    assert result.credited is False
    assert result.reasons == ()


def test_completed_button_counts_as_evidence():
    verifier = Verifier(TextAnchorReader.from_file())
    result = verifier.verify(snapshot("anchor_before"), snapshot("anchor_done"))
    assert result.credited is True
    assert any("已领取" in reason or "已完成" in reason for reason in result.reasons)
