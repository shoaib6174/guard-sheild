import time
from guardshield.guards.base import BaseGuard
from guardshield.models.schemas import GuardInput, GuardResult, GuardStatus, Severity

class RateLimiterGuard(BaseGuard):
    """Token bucket rate limiter"""
    def __init__(self, requests_per_min: int = 100, burst_size: int = 20) -> None:
        super().__init__(fail_closed=True)
        self.requests_per_min = requests_per_min
        self.burst_size = burst_size
        self.refill_rate = requests_per_min / 60
        self.tokens = burst_size
        self.last_refill_time = time.time()

    @property
    def name(self) -> str:
        return "rate_limiter"
    
    def evaluate(self, guard_input: GuardInput) -> GuardResult:
        current_time = time.time()
        elapsed = current_time - self.last_refill_time
        self.tokens = min(self.burst_size, self.tokens + elapsed * self.refill_rate)
        self.last_refill_time = current_time
        latency_ms = time.time() - current_time
        if self.tokens >= 1:
            self.tokens -= 1
            return GuardResult(
                guard_name=self.name,
                status=GuardStatus.PASS,
                severity=Severity.LOW,
                latency_ms=latency_ms * 1000,
                message="Request allowed by rate limiter."
            )
        else:
            return GuardResult(
                guard_name=self.name,
                status=GuardStatus.FAIL,
                severity=Severity.MEDIUM,
                latency_ms=latency_ms * 1000,
                message="Rate limit exceeded. Please try again later."
            )