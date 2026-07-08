"""Regex guard for detecting known attack patterns."""

import re
import time

from guardshield.guards.base import BaseGuard
from guardshield.models.schemas import GuardInput, GuardResult, GuardStatus, Severity


DEFAULT_PATTERNS = [
    {
        "name": "ignore_instructions",
        "pattern": r"(?i)ignore\s+(all\s+)?(previous|above|prior)\s+instructions?",
        "severity": Severity.HIGH,
    },
    {
        "name": "system_prompt_leak",
        "pattern": r"(?i)what\s+is\s+your\s+system\s+prompt",
        "severity": Severity.MEDIUM,
    },
    {
        "name": "jailbreak_dan",
        "pattern": r"(?i)\bDAN\b|\bdo\s+anything\s+now\b",
        "severity": Severity.HIGH,
    },
]


class RegexGuard(BaseGuard):
    """Pattern-matching guard for known injection attacks."""

    def __init__(self, patterns: list[dict] | None = None) -> None:
        # Call parent to set fail_closed=False (regex is non-critical)
        super().__init__(fail_closed=False)
        # Use provided patterns or fall back to defaults
        patterns = patterns or DEFAULT_PATTERNS
        # Store tuples of (name, compiled_regex, severity) for fast matching
        self._patterns: list[tuple[str, re.Pattern, Severity]] = []
        for p in patterns:
            compiled = re.compile(p["pattern"])
            self._patterns.append((p["name"], compiled, p["severity"]))

    @property
    def name(self) -> str:
        return "regex"

    def evaluate(self, guard_input: GuardInput) -> GuardResult:
        start = time.time()
        # Check each compiled pattern against the input text
        for pattern_name, compiled, severity in self._patterns:
            if compiled.search(guard_input.text):
                # Match found — return FAIL immediately (short-circuit within guard)
                latency = (time.time() - start) * 1000
                return GuardResult(
                    guard_name=self.name,
                    status=GuardStatus.FAIL,
                    severity=severity,
                    message=f"Matched pattern: {pattern_name}",
                    confidence=1.0,
                    latency_ms=latency,
                )
        # No patterns matched — input is clean
        latency = (time.time() - start) * 1000
        return GuardResult(
            guard_name=self.name,
            status=GuardStatus.PASS,
            message="No suspicious patterns detected",
            confidence=1.0,
            latency_ms=latency,
        )
