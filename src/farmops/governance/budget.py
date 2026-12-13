from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timedelta


@dataclass
class BudgetTracker:
    max_tasks: int = 150
    max_minutes: int = 60
    rounds_per_hour: int = 25
    started_at: datetime | None = None
    rounds: list[datetime] = field(default_factory=list)
    tasks_done: int = 0

    def start(self, now: datetime | None = None) -> None:
        self.started_at = now or datetime.now()

    def can_start(self, now: datetime | None = None) -> bool:
        now = now or datetime.now()
        if self.started_at is None:
            return True
        if self.tasks_done >= self.max_tasks:
            return False
        if now - self.started_at >= timedelta(minutes=self.max_minutes):
            return False
        recent = [
            moment for moment in self.rounds
            if now - moment < timedelta(hours=1)
        ]
        return len(recent) < self.rounds_per_hour

    def record_round(self, now: datetime | None = None) -> None:
        self.rounds.append(now or datetime.now())
        self.tasks_done += 1
