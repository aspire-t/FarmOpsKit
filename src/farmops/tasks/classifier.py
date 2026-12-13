from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Mapping

from farmops.config import RULES_PATH, load_rules_config

from .models import Classification, TaskItem, TaskKind

Predicate = Mapping[str, Any]


def _matches(predicate: Predicate, title: str, action: str) -> bool:
    """Predicates in one group are ANDed; any_of groups are ORed."""
    for key, values in predicate.items():
        if key == "any_of":
            if not any(_matches(group, title, action) for group in values):
                return False
            continue
        if key == "title_any":
            matched = any(title.strip() == value for value in values)
        elif key == "title_contains_any":
            matched = any(value in title for value in values)
        elif key == "action_any":
            matched = any(action.strip() == value for value in values)
        elif key == "action_contains_any":
            matched = any(value in action for value in values)
        elif key == "title_regex":
            matched = any(re.search(value, title) for value in values)
        elif key == "action_regex":
            matched = any(re.search(value, action) for value in values)
        else:
            raise ValueError(f"unknown predicate: {key}")
        if not matched:
            return False
    return True


@dataclass(frozen=True)
class RuleSet:
    rules: tuple[dict[str, Any], ...]
    default: dict[str, Any]

    @classmethod
    def from_file(cls, path: Path | str = RULES_PATH) -> "RuleSet":
        config = load_rules_config(path)
        return cls(tuple(config.get("rules", ())), config.get("default", {}))


def classify(item: TaskItem, rules: RuleSet) -> Classification:
    for rule in rules.rules:
        if _matches(rule.get("when", {}), item.title, item.action_text):
            return Classification(
                kind=TaskKind(rule["kind"]),
                reason=rule.get("reason", ""),
                rule_id=rule.get("id"),
            )
    return Classification(
        kind=TaskKind(rules.default.get("kind", "OTHER")),
        reason=rules.default.get("reason", ""),
        rule_id=None,
    )
