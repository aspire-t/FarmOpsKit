from __future__ import annotations

import argparse

from farmops.config import load_settings
from farmops.device.fake_adapter import FakeAdapter
from farmops.device.u2_adapter import U2Adapter
from farmops.execution.executor import StaticBrowseExecutor
from farmops.governance.blacklist import Blacklist
from farmops.governance.budget import BudgetTracker
from farmops.governance.safety import SafetyGuard
from farmops.logging.run_logger import RunLogger
from farmops.runner import Runner
from farmops.tasks.classifier import RuleSet
from farmops.verify.readers import TextAnchorReader
from farmops.verify.verifier import Verifier


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="FarmOpsKit read-first automation runner")
    parser.add_argument("--fixture", help="replay a recorded fixture instead of a device")
    parser.add_argument("--serial", help="device serial for uiautomator2")
    parser.add_argument("--live", action="store_true", help="allow real taps; default is dry run")
    parser.add_argument("--rounds", type=int, default=3, help="maximum rounds")
    parser.add_argument("--runs-dir", default="runs", help="output directory")
    return parser


def main() -> None:
    args = build_parser().parse_args()
    settings = load_settings()
    adapter = FakeAdapter(args.fixture) if args.fixture else U2Adapter(args.serial)
    limits = settings["limits"]
    runner = Runner(
        adapter,
        rules=RuleSet.from_file(),
        verifier=Verifier(TextAnchorReader.from_file()),
        executor=StaticBrowseExecutor(
            seconds=15, dry_run=not args.live
        ),
        budget=BudgetTracker(
            max_tasks=limits["max_tasks"],
            max_minutes=limits["max_minutes"],
            rounds_per_hour=limits["browse_rounds_per_hour"],
        ),
        blacklist=Blacklist(
            fail_limit=limits["fail_limit_per_task"],
            module_fail_limit=limits["consecutive_fail_limit_per_module"],
        ),
        safety=SafetyGuard(settings["safety"]["halt_on_captcha"]),
        logger=RunLogger(args.runs_dir),
        max_rounds=args.rounds,
    )
    summary = runner.run()
    print(
        f"rounds={summary.rounds} credited={summary.credited} "
        f"skipped={summary.skipped} halt={summary.halt.reason.value}"
    )
    print(f"report: {runner.logger.dir / 'report.md'}")


if __name__ == "__main__":
    main()
