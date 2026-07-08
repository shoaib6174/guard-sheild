"""
Circuit breaker implementation for guard resilience.

States:
  CLOSED   -> normal operation, requests flow through
  OPEN     -> guard bypassed after failure threshold hit
  HALF_OPEN -> one test request allowed to check recovery

Transitions:
  CLOSED -> OPEN:   failure_count >= threshold within time_window
  OPEN -> HALF_OPEN: cooldown timer expires
  HALF_OPEN -> CLOSED: test request succeeds
  HALF_OPEN -> OPEN:   test request fails
"""

import time
import threading
from enum import Enum


class CircuitState(str, Enum):
    CLOSED = "closed"
    OPEN = "open"
    HALF_OPEN = "half_open"


class CircuitBreaker:
    """
    Thread-safe circuit breaker for a single guard.

    Parameters:
      name: guard identifier (e.g. "toxicity")
      failure_threshold: how many failures before opening
      recovery_timeout: seconds before attempting half-open
      time_window: seconds to count failures within (sliding window)
      fail_closed: if True, when OPEN, block traffic (reject).
                   if False, when OPEN, allow traffic (skip guard).
    """

    def __init__(
        self,
        name: str,
        failure_threshold: int = 5,
        recovery_timeout: float = 30.0,
        time_window: float = 60.0,
        fail_closed: bool = False,
    ) -> None:
        self.name = name
        self.failure_threshold = failure_threshold
        self.recovery_timeout = recovery_timeout
        self.time_window = time_window
        self.fail_closed = fail_closed

        # TODO: initialize state, locks, failure timestamps list, last_failure_time
        # Hint: use a threading.Lock for thread safety
        # Hint: track failure timestamps in a list, removing old ones > time_window
        self._state = CircuitState.CLOSED
        self._failure_timestamps = []
        self._last_failure_time = 0.0
        self._test_in_progress = False
        self._lock = threading.Lock()

    @property
    def state(self) -> CircuitState:
        """Return current state, handling OPEN -> HALF_OPEN transition if cooldown passed."""
        # TODO: check if OPEN and cooldown expired -> transition to HALF_OPEN
        if self._state == CircuitState.OPEN:
            with self._lock:
                if time.time() - self._last_failure_time >= self.recovery_timeout:
                    self._state = CircuitState.HALF_OPEN
                    self._test_in_progress = False  # reset test flag
        return self._state
        

    def record_success(self) -> None:
        """Call when the guard succeeds. Resets failure count if HALF_OPEN."""
        # if HALF_OPEN -> CLOSED, clear failures
        # if CLOSED, optionally trim old failure timestamps
        with self._lock:
            if self._state == CircuitState.HALF_OPEN:
                self._state = CircuitState.CLOSED
                self._failure_timestamps.clear()
                self._test_in_progress = False
            elif self._state == CircuitState.CLOSED:
                now = time.time()
                # Remove old failure timestamps outside the time window
                self._failure_timestamps = [ts for ts in self._failure_timestamps if now - ts <= self.time_window]
        

    def record_failure(self) -> None:
        """Call when the guard fails. May transition CLOSED -> OPEN."""
        # TODO: append timestamp, trim old ones, check if threshold crossed
        # TODO: if threshold crossed -> OPEN, record last_failure_time
        with self._lock:
            now = time.time()
            self._failure_timestamps.append(now)

            self._failure_timestamps = [ts for ts in self._failure_timestamps if now - ts <= self.time_window]
            self._last_failure_time = now

            if len(self._failure_timestamps) >= self.failure_threshold:
                if self._state == CircuitState.CLOSED or self._state == CircuitState.HALF_OPEN:
                    self._state = CircuitState.OPEN
                    self._test_in_progress = False  # reset test flag
        

    def allow_request(self) -> bool:
        """
        Return True if the request should be allowed to try the guard.
        In OPEN state, returns False (guard is skipped).
        In HALF_OPEN, only the FIRST caller should be allowed through.
        """
        # TODO: if HALF_OPEN, use a flag/test_in_progress so only one request tests
        # TODO: return True for CLOSED, False for OPEN
        with self._lock:
            if self._state == CircuitState.CLOSED:
                return True
            elif self._state == CircuitState.OPEN:
                return False
            elif self._state == CircuitState.HALF_OPEN:
                if not self._test_in_progress:
                    self._test_in_progress = True
                    return True  # allow one test request
                else:
                    return False  # block other requests during test
            
        return False  # default to blocking if state is somehow invalid
                

    def get_metrics(self) -> dict:
        """Return current state and stats for health checks."""
        # TODO: return dict with name, state, failure_count, etc.

        with self._lock:
            return {
                "name": self.name,
                "state": self._state.value,
                "failure_count": len(self._failure_timestamps),
                "failure_threshold": self.failure_threshold,
                "last_failure_time": self._last_failure_time,
            }
        return {}
