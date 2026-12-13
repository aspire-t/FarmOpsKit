from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum


class TaskKind(StrEnum):
    BROWSE = "BROWSE"
    SEARCH = "SEARCH"
    STATIC = "STATIC"
    GAME = "GAME"
    THIRD_PARTY = "THIRD_PARTY"
    DONE = "DONE"
    BLOCKED = "BLOCKED"
    OTHER = "OTHER"


@dataclass(frozen=True)
class Progress:
    current: int
    total: int


@dataclass(frozen=True)
class TaskItem:
    title: str
    action_text: str
    bounds: tuple[int, int, int, int]
    progress: Progress | None = None
    source_index: int = -1


@dataclass(frozen=True)
class Classification:
    kind: TaskKind
    reason: str
    rule_id: str | None = None
