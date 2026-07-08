"""
Graceful degradation logic.

Detects system health and selects a degradation level.

Levels:
  FULL          -> all guards run
  REGEX_ONLY    -> only rate_limiter + regex guards run; ML guards skipped
  ALLOW_WITH_LOG -> no blocking; log everything; rate limiter still runs
"""

from enum import Enum
from dataclasses import dataclass


class DegradationLevel(int, Enum):
    FULL = 3
    REGEX_ONLY = 2
    ALLOW_WITH_LOG = 1


@dataclass
class SystemHealth:
    """Snapshot of system health signals."""
    memory_percent: float = 0.0
    model_load_errors: int = 0
    avg_latency_ms: float = 0.0
    circuit_breakers_open: int = 0
    cpu_percent: float = 0.0


class GracefulDegradation:
    """
    Decides which degradation level to use based on health signals.

    Thresholds (configurable):
      memory_threshold: e.g. 85.0 -> if memory_percent > 85, consider REGEX_ONLY
      latency_threshold_ms: e.g. 500.0 -> if avg_latency > 500ms, degrade
      max_open_breakers: e.g. 2 -> if >2 breakers open, degrade
    """

    def __init__(
        self,
        memory_threshold: float = 85.0,
        latency_threshold_ms: float = 500.0,
        max_open_breakers: int = 2,
    ) -> None:
        self.memory_threshold = memory_threshold
        self.latency_threshold_ms = latency_threshold_ms
        self.max_open_breakers = max_open_breakers

    def get_level(self, health: SystemHealth) -> DegradationLevel:
        """
        Given current health, return the appropriate degradation level.

        Logic:
          ALLOW_WITH_LOG: memory > 95 OR all models failed OR > max_open_breakers open
          REGEX_ONLY:     memory > threshold OR latency > threshold OR some breakers open
          FULL:           everything healthy
        """
        
        if (
            health.memory_percent > 95.0
            or health.model_load_errors > 0
            or health.circuit_breakers_open > self.max_open_breakers
        ):
            return DegradationLevel.ALLOW_WITH_LOG
        elif (
            health.memory_percent > self.memory_threshold
            or health.avg_latency_ms > self.latency_threshold_ms
            or health.circuit_breakers_open > 0
        ):
            return DegradationLevel.REGEX_ONLY
        else:
            return DegradationLevel.FULL
        

    def should_run_guard(self, level: DegradationLevel, guard_name: str, is_regex: bool = False) -> bool:
        """
        Return True if a specific guard should run at the given degradation level.

        Rules:
          FULL: all guards run
          REGEX_ONLY: only regex + rate_limiter guards run
          ALLOW_WITH_LOG: only rate_limiter runs (everything else logged but not blocked)
        """
        if level == DegradationLevel.FULL:
            return True
        elif level == DegradationLevel.REGEX_ONLY:
            return is_regex or guard_name == "rate_limiter"
        elif level == DegradationLevel.ALLOW_WITH_LOG:
            return guard_name == "rate_limiter"
