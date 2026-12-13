from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum

from farmops.perception.parser import ScreenSnapshot
from farmops.tasks.models import Classification, TaskKind

_CAPTCHA_WORDS = ("验证码", "滑动验证", "安全验证", "人机验证")


class HaltReason(StrEnum):
    NONE = "NONE"
    CAPTCHA = "CAPTCHA"
    BUDGET = "BUDGET"
    MODULE_FAILURE = "MODULE_FAILURE"


@dataclass(frozen=True)
class HaltDecision:
    reason: HaltReason
    detail: str = ""


class SafetyGuard:
    def __init__(self, halt_on_captcha: bool = True) -> None:
        self.halt_on_captcha = halt_on_captcha

    def inspect(
        self, snapshot: ScreenSnapshot, classification: Classification
    ) -> HaltDecision:
        if not self.halt_on_captcha:
            return HaltDecision(HaltReason.NONE)
        has_word = any(
            word in text for text in snapshot.texts() for word in _CAPTCHA_WORDS
        )
        if has_word or classification.kind is TaskKind.BLOCKED:
            return HaltDecision(HaltReason.CAPTCHA, "出现验证，停止并交人工")
        return HaltDecision(HaltReason.NONE)
