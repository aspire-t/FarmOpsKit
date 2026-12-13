from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class Blacklist:
    fail_limit: int = 2
    module_fail_limit: int = 3
    failures: dict[str, int] = field(default_factory=dict)
    module_consecutive: dict[str, int] = field(default_factory=dict)
    blocked: set[str] = field(default_factory=set)

    def is_blocked(self, name: str) -> bool:
        return name in self.blocked

    def record_failure(self, name: str, module: str = "default") -> bool:
        """Return True when the module has failed consecutively too many times."""
        if name in self.blocked:
            return self._module_over_limit(module)

        count = self.failures.get(name, 0) + 1
        self.failures[name] = count
        if count >= self.fail_limit:
            self.blocked.add(name)

        consecutive = self.module_consecutive.get(module, 0) + 1
        self.module_consecutive[module] = consecutive
        return self._module_over_limit(module)

    def record_success(self, name: str, module: str = "default") -> None:
        self.failures.pop(name, None)
        self.module_consecutive[module] = 0

    def _module_over_limit(self, module: str) -> bool:
        return self.module_consecutive.get(module, 0) >= self.module_fail_limit
