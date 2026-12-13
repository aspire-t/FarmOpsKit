from datetime import datetime, timedelta
from pathlib import Path

from farmops.device.fake_adapter import FakeAdapter
from farmops.execution.executor import StaticBrowseExecutor
from farmops.governance.blacklist import Blacklist
from farmops.governance.budget import BudgetTracker
from farmops.governance.safety import HaltReason, SafetyGuard
from farmops.logging.run_logger import RunLogger
from farmops.runner import Runner
from farmops.tasks.classifier import RuleSet
from farmops.verify.readers import TextAnchorReader
from farmops.verify.verifier import Verifier

FIXTURES = Path(__file__).resolve().parents[1] / "fixtures"


def make_runner(tmp_run_dir, fixture="farm_list", *, dry_run=True, budget=None):
    adapter = FakeAdapter(FIXTURES / fixture)
    return adapter, Runner(
        adapter,
        rules=RuleSet.from_file(),
        verifier=Verifier(TextAnchorReader.from_file()),
        executor=StaticBrowseExecutor(dry_run=dry_run, sleep_fn=lambda _: None),
        budget=budget or BudgetTracker(),
        blacklist=Blacklist(fail_limit=2, module_fail_limit=3),
        safety=SafetyGuard(),
        logger=RunLogger(tmp_run_dir),
        max_rounds=2,
    )


def test_dry_run_executes_without_device_input(tmp_run_dir):
    adapter, runner = make_runner(tmp_run_dir)
    summary = runner.run()
    assert summary.halt.reason is HaltReason.NONE
    assert summary.rounds == 2
    assert all(action[0] != "tap" for action in adapter.actions)
    assert (runner.logger.dir / "report.md").exists()


def test_live_mode_does_tap_fake_device(tmp_run_dir):
    adapter, runner = make_runner(tmp_run_dir, dry_run=False)
    runner.run()
    assert any(action[0] == "tap" for action in adapter.actions)


def test_captcha_screen_halts_immediately(tmp_run_dir):
    adapter, runner = make_runner(tmp_run_dir, fixture="captcha")
    summary = runner.run()
    assert summary.halt.reason is HaltReason.CAPTCHA
    assert summary.rounds == 0
    assert all(action[0] != "tap" for action in adapter.actions)


def test_exhausted_budget_halts(tmp_run_dir):
    budget = BudgetTracker(max_tasks=1)
    start = datetime(2026, 1, 1, 10, 0)
    budget.start(start)
    budget.tasks_done = 1
    _, runner = make_runner(tmp_run_dir, budget=budget)
    summary = runner.run()
    assert summary.halt.reason is HaltReason.BUDGET
