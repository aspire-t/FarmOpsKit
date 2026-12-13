from pathlib import Path

from farmops.perception.parser import parse_dump
from farmops.tasks.classifier import RuleSet, classify
from farmops.tasks.models import TaskKind
from farmops.tasks.scanner import scan_tasks

FIXTURES = Path(__file__).resolve().parents[1] / "fixtures"
RULES = RuleSet.from_file()


def test_classification_matrix():
    snapshot = parse_dump((FIXTURES / "farm_list" / "screen.xml").read_text(encoding="utf-8"))
    expected = {
        "浏览商品得肥料 (1/5)": TaskKind.BROWSE,
        "每日签到领肥料": TaskKind.BROWSE,
        "看小说赚钱 30 秒": TaskKind.OTHER,
        "邀请好友助力": TaskKind.OTHER,
        "逛店领肥料 (2/3)": TaskKind.BROWSE,
        "已领取奖励": TaskKind.DONE,
        "刮刮乐抽奖": TaskKind.GAME,
        "打开支付宝领红包": TaskKind.THIRD_PARTY,
        "搜索指定商品": TaskKind.SEARCH,
        "沉浸看商品 15 秒": TaskKind.STATIC,
    }
    items = scan_tasks(snapshot).items
    assert {item.title for item in items} == set(expected)
    for item in items:
        assert classify(item, RULES).kind == expected[item.title]


def test_captcha_is_blocked():
    snapshot = parse_dump((FIXTURES / "captcha" / "screen.xml").read_text(encoding="utf-8"))
    item = scan_tasks(snapshot).items[0]
    result = classify(item, RULES)
    assert result.kind == TaskKind.BLOCKED
    assert result.rule_id == "captcha"


def test_unmatched_task_defaults_to_skip():
    snapshot = parse_dump((FIXTURES / "captcha" / "screen.xml").read_text(encoding="utf-8"))
    item = scan_tasks(snapshot).items[0]
    rules = RuleSet(rules=(), default={"kind": "OTHER", "reason": "fallback"})
    assert classify(item, rules).kind == TaskKind.OTHER
