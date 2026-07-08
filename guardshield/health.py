"""
Health check manager for GuardShield.

Provides:
  - Liveness probe (/healthz): "is the process alive?"
  - Readiness probe (/readyz): "is the system ready to serve traffic?"

Liveness should be lightweight (just return 200).
Readiness should check: models loaded, pipeline functional, not too degraded.
"""

from dataclasses import dataclass, field
from typing import Any


@dataclass
class HealthStatus:
    """Structured health status response."""
    status: str  # "healthy" or "unhealthy"
    checks: dict[str, Any] = field(default_factory=dict)
    message: str = ""


class HealthManager:
    """
    Tracks and reports system health.

    Registers components (e.g. "model_loader", "pipeline", "circuit_breakers")
    and aggregates their status into readiness decisions.
    """

    def __init__(self) -> None:
        # TODO: store component statuses in a dict
        pass

    def register_component(self, name: str, status: dict[str, Any]) -> None:
        """Register or update a component's health status."""
        # TODO: store in internal dict
        pass

    def is_live(self) -> bool:
        """Liveness: is the process running? Always True unless explicitly dead."""
        # TODO: return True by default; could be False if shutdown in progress
        pass

    def is_ready(self) -> bool:
        """
        Readiness: are we ready to serve?

        Criteria:
          - model loader reports models loaded
          - no more than X circuit breakers are open
          - degradation level is not ALLOW_WITH_LOG
        """
        # TODO: check all registered components and aggregate
        pass

    def get_liveness(self) -> HealthStatus:
        """Return liveness status."""
        # TODO: build and return HealthStatus
        pass

    def get_readiness(self) -> HealthStatus:
        """Return readiness status with detailed checks."""
        # TODO: build and return HealthStatus with per-component details
        pass
