from __future__ import annotations

import re
from dataclasses import dataclass

from farmops.perception.parser import ScreenSnapshot, UIElement

from .models import Progress, TaskItem

_ACTION_WORDS = (
    "去浏览", "去逛逛", "逛一逛", "去完成", "去领取", "去搜索", "去查看",
    "已完成", "已领取", "去邀请", "去购买", "立即支付", "去打开", "去下载",
    "去验证",
)
_PROGRESS_RE = re.compile(r"[（(]\s*(\d+)\s*/\s*(\d+)\s*[）)]")
_IGNORED_TITLES = {"任务", "更多", "查看详情", "领奖励"}


@dataclass(frozen=True)
class ScanResult:
    items: tuple[TaskItem, ...]
    action_count: int


def _is_action(element: UIElement) -> bool:
    text = element.text.strip()
    if not text or len(text) > 12 or not text.startswith(_ACTION_WORDS):
        return False
    resource_id = element.resource_id.lower()
    return element.clickable or "action" in resource_id or "btn" in resource_id


def _parse_progress(*texts: str) -> Progress | None:
    for text in texts:
        match = _PROGRESS_RE.search(text or "")
        if match:
            return Progress(int(match.group(1)), int(match.group(2)))
    return None


def _find_title(action: UIElement, snapshot: ScreenSnapshot) -> str:
    siblings = [
        element
        for element in snapshot.elements
        if element.parent_path == action.parent_path
        and element.index != action.index
        and element.text.strip()
        and not _is_action(element)
        and element.text.strip() not in _IGNORED_TITLES
    ]
    if siblings:
        return max(siblings, key=lambda element: len(element.text.strip())).text.strip()

    ax1, ay1, ax2, ay2 = action.bounds
    nearby = [
        element
        for element in snapshot.elements
        if element.text.strip()
        and not _is_action(element)
        and element.bounds[2] <= ax1
        and element.bounds[1] < ay2
        and element.bounds[3] > ay1
    ]
    if nearby:
        return max(nearby, key=lambda element: len(element.text.strip())).text.strip()
    return ""


def scan_tasks(snapshot: ScreenSnapshot) -> ScanResult:
    """Find task rows by their action button, then recover title and (n/N) progress."""
    actions = [element for element in snapshot.elements if _is_action(element)]
    items: list[TaskItem] = []
    for action in actions:
        title = _find_title(action, snapshot)
        context = [title, action.text]
        context.extend(
            element.text
            for element in snapshot.elements
            if element.parent_path == action.parent_path and element.index != action.index
        )
        items.append(
            TaskItem(
                title=title,
                action_text=action.text.strip(),
                bounds=action.bounds,
                progress=_parse_progress(*context),
                source_index=action.index,
            )
        )
    return ScanResult(items=tuple(items), action_count=len(actions))
