from __future__ import annotations

from dataclasses import dataclass

from farmops.perception.parser import ScreenSnapshot
from farmops.tasks.models import TaskItem

from .readers import AnchorReader

_DONE_WORDS = ("已完成", "已领取", "已获得")


@dataclass(frozen=True)
class VerificationResult:
    credited: bool
    reasons: tuple[str, ...]
    before: dict[str, str]
    after: dict[str, str]


def _number(value: str) -> int | None:
    head = value.split("/")[0].strip()
    return int(head) if head.isdigit() else None


class Verifier:
    """Only numeric progress, balance growth or a completed button counts."""

    def __init__(self, reader: AnchorReader) -> None:
        self.reader = reader

    def verify(
        self,
        before: ScreenSnapshot,
        after: ScreenSnapshot,
        task: TaskItem | None = None,
    ) -> VerificationResult:
        before_anchors = self.reader.read(before)
        after_anchors = self.reader.read(after)
        reasons: list[str] = []

        for name in sorted(set(before_anchors) & set(after_anchors)):
            old_value = before_anchors[name]
            new_value = after_anchors[name]
            old_number = _number(old_value)
            new_number = _number(new_value)
            if old_number is not None and new_number is not None and new_number > old_number:
                reasons.append(f"{name}: {old_value} -> {new_value}")

        before_done = any(
            word in text for text in before.texts() for word in _DONE_WORDS
        )
        after_done = any(
            word in text for text in after.texts() for word in _DONE_WORDS
        )
        if after_done and not before_done:
            reasons.append("按钮转为已领取/已完成")

        if task and task.title and task.title not in after.texts() and after_done:
            reasons.append("任务行消失且已完结")

        return VerificationResult(
            credited=bool(reasons),
            reasons=tuple(reasons),
            before=before_anchors,
            after=after_anchors,
        )
