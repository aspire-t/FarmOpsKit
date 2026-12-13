from __future__ import annotations

import time
from dataclasses import dataclass
from typing import Callable

from farmops.device.adapter import DeviceAdapter
from farmops.tasks.models import TaskItem


@dataclass(frozen=True)
class ExecutionResult:
    task: TaskItem
    strategy: str
    seconds: float
    dry_run: bool


class StaticBrowseExecutor:
    """One safe task type: land on the page, wait, then go back."""

    def __init__(
        self,
        seconds: int = 15,
        *,
        dry_run: bool = True,
        sleep_fn: Callable[[float], None] = time.sleep,
    ) -> None:
        self.seconds = seconds
        self.dry_run = dry_run
        self._sleep = sleep_fn

    def execute(self, task: TaskItem, adapter: DeviceAdapter) -> ExecutionResult:
        if self.dry_run:
            return ExecutionResult(task, "static", 0.0, True)

        x1, y1, x2, y2 = task.bounds
        adapter.tap((x1 + x2) // 2, (y1 + y2) // 2)
        self._sleep(self.seconds)
        adapter.back()
        return ExecutionResult(task, "static", float(self.seconds), False)
