from __future__ import annotations

from dataclasses import dataclass, field

from farmops.device.adapter import DeviceAdapter
from farmops.execution.executor import ExecutionResult, StaticBrowseExecutor
from farmops.governance.blacklist import Blacklist
from farmops.governance.budget import BudgetTracker
from farmops.governance.safety import HaltDecision, HaltReason, SafetyGuard
from farmops.logging.run_logger import RoundRecord, RunLogger
from farmops.perception.parser import parse_dump
from farmops.tasks.classifier import RuleSet, classify
from farmops.tasks.models import TaskKind
from farmops.tasks.scanner import scan_tasks
from farmops.verify.verifier import Verifier

_EXECUTABLE = {TaskKind.BROWSE, TaskKind.STATIC}


@dataclass
class RunSummary:
    rounds: int = 0
    credited: int = 0
    skipped: int = 0
    halt: HaltDecision = field(default_factory=lambda: HaltDecision(HaltReason.NONE))


class Runner:
    def __init__(
        self,
        adapter: DeviceAdapter,
        *,
        rules: RuleSet,
        verifier: Verifier,
        executor: StaticBrowseExecutor,
        budget: BudgetTracker,
        blacklist: Blacklist,
        safety: SafetyGuard,
        logger: RunLogger,
        max_rounds: int = 3,
    ) -> None:
        self.adapter = adapter
        self.rules = rules
        self.verifier = verifier
        self.executor = executor
        self.budget = budget
        self.blacklist = blacklist
        self.safety = safety
        self.logger = logger
        self.max_rounds = max_rounds

    def run(self) -> RunSummary:
        summary = RunSummary()
        self.budget.start()

        for _ in range(self.max_rounds):
            if not self.budget.can_start():
                summary.halt = HaltDecision(HaltReason.BUDGET, "预算已用尽")
                break

            before = parse_dump(self.adapter.dump())
            scan = scan_tasks(before)
            if not scan.items:
                break

            for item in scan.items:
                classification = classify(item, self.rules)
                halt = self.safety.inspect(before, classification)
                if halt.reason is not HaltReason.NONE:
                    summary.halt = halt
                    return summary

                if classification.kind not in _EXECUTABLE:
                    summary.skipped += 1
                    continue
                if self.blacklist.is_blocked(item.title):
                    summary.skipped += 1
                    continue

                execution: ExecutionResult = self.executor.execute(item, self.adapter)
                after = parse_dump(self.adapter.dump())
                verification = self.verifier.verify(before, after, item)

                if verification.credited:
                    self.blacklist.record_success(item.title)
                    summary.credited += 1
                else:
                    module_halted = self.blacklist.record_failure(item.title)
                    if module_halted:
                        summary.halt = HaltDecision(
                            HaltReason.MODULE_FAILURE, "模块连续失败"
                        )
                        self.logger.finish({"halt": summary.halt.reason.value})
                        return summary

                self.logger.record_round(
                    RoundRecord(
                        task=item.title,
                        kind=classification.kind.value,
                        credited=verification.credited,
                        reasons=list(verification.reasons) or ["无数字锚点变化"],
                    )
                )
                self.logger.screenshot(self.adapter, f"round-{summary.rounds}")
                summary.rounds += 1
                self.budget.record_round()
                break

        self.logger.finish({"halt": summary.halt.reason.value})
        return summary
