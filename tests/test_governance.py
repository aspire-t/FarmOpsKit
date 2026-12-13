from datetime import datetime, timedelta

from farmops.governance.blacklist import Blacklist
from farmops.governance.budget import BudgetTracker
from farmops.governance.safety import HaltReason, SafetyGuard
from farmops.perception.parser import parse_dump
from farmops.tasks.classifier import RuleSet, classify
from farmops.tasks.scanner import scan_tasks
from pathlib import Path

FIXTURES = Path(__file__).resolve().parents[1] / "fixtures"


def test_budget_stops_on_task_minute_and_hour_limits():
    start = datetime(2026, 1, 1, 10, 0)
    budget = BudgetTracker(max_tasks=3, max_minutes=60, rounds_per_hour=2)
    budget.start(start)
    assert budget.can_start(start) is True
    budget.record_round(start)
    budget.record_round(start)
    assert budget.can_start(start) is False

    budget = BudgetTracker(max_tasks=3, max_minutes=60, rounds_per_hour=25)
    budget.start(start)
    budget.tasks_done = 3
    assert budget.can_start(start) is False

    budget = BudgetTracker(max_tasks=10, max_minutes=30, rounds_per_hour=25)
    budget.start(start)
    assert budget.can_start(start + timedelta(minutes=31)) is False


def test_blacklist_blocks_after_two_failures():
    blacklist = Blacklist(fail_limit=2, module_fail_limit=3)
    assert blacklist.record_failure("task-a", "farm") is False
    assert blacklist.is_blocked("task-a") is False
    assert blacklist.record_failure("task-a", "farm") is False
    assert blacklist.is_blocked("task-a") is True
    blacklist.record_success("task-b", "farm")
    assert blacklist.module_consecutive["farm"] == 0


def test_blacklist_halts_module_after_three_consecutive_failures():
    blacklist = Blacklist(fail_limit=5, module_fail_limit=3)
    assert blacklist.record_failure("a", "farm") is False
    assert blacklist.record_failure("b", "farm") is False
    assert blacklist.record_failure("c", "farm") is True


def test_safety_guard_halts_on_captcha():
    snapshot = parse_dump((FIXTURES / "captcha" / "screen.xml").read_text(encoding="utf-8"))
    item = scan_tasks(snapshot).items[0]
    decision = SafetyGuard().inspect(snapshot, classify(item, RuleSet.from_file()))
    assert decision.reason is HaltReason.CAPTCHA


def test_safety_guard_allows_normal_screen():
    snapshot = parse_dump((FIXTURES / "farm_list" / "screen.xml").read_text(encoding="utf-8"))
    item = scan_tasks(snapshot).items[0]
    decision = SafetyGuard().inspect(snapshot, classify(item, RuleSet.from_file()))
    assert decision.reason is HaltReason.NONE
