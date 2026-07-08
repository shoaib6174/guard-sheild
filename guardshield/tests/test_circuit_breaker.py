"""
Tests for CircuitBreaker state machine.

Scenarios to verify:
  1. Starts in CLOSED state, allows requests
  2. After N failures, transitions to OPEN, blocks requests
  3. After cooldown, transitions to HALF_OPEN, allows ONE test request
  4. Test success in HALF_OPEN -> CLOSED
  5. Test failure in HALF_OPEN -> OPEN (cooldown resets)
  6. Success in CLOSED trims old failure timestamps
"""

import time
import pytest
from guardshield.circuit_breaker import CircuitBreaker, CircuitState


# TODO: Write your tests below.
# Use short timeouts so tests run fast (e.g., recovery_timeout=0.1, time_window=0.5)


def test_starts_closed_and_allows_requests():
    """Fresh circuit breaker should be CLOSED and allow requests."""
    # TODO: create CircuitBreaker, assert state == CLOSED, assert allow_request() is True
    cb = CircuitBreaker(name="test_guard", failure_threshold=3, recovery_timeout=0.1, time_window=0.5)
    assert cb.state == CircuitState.CLOSED
    assert cb.allow_request() is True
    


def test_opens_after_failure_threshold():
    """After N failures, circuit should OPEN."""
    # TODO: create breaker with failure_threshold=3
    # TODO: record 3 failures
    # TODO: assert state == OPEN, assert allow_request() is False
    cb = CircuitBreaker(name="test_guard", failure_threshold=3, recovery_timeout=0.1, time_window=1.5)
    cb.record_failure()
    cb.record_failure()
    cb.record_failure()
    assert cb.state == CircuitState.OPEN
    assert cb.allow_request() is False
    


def test_half_open_after_cooldown():
    """After cooldown, OPEN should become HALF_OPEN."""
    # TODO: create breaker with recovery_timeout=0.1
    # TODO: record failures to trip to OPEN
    # TODO: time.sleep(0.15) to let cooldown pass
    # TODO: access breaker.state (triggers transition)
    # TODO: assert state == HALF_OPEN
    cb = CircuitBreaker(name="test_guard", failure_threshold=3, recovery_timeout=0.1, time_window=1.5)
    cb.record_failure()
    cb.record_failure()
    cb.record_failure()
    assert cb.state == CircuitState.OPEN
    time.sleep(0.15)
    assert cb.state == CircuitState.HALF_OPEN       


def test_half_open_success_closes_circuit():
    """Successful test in HALF_OPEN -> CLOSED."""
    # TODO: get breaker into HALF_OPEN state
    # TODO: allow_request() should return True (first caller)
    # TODO: record_success()
    # TODO: assert state == CLOSED, allow_request() is True
    cb = CircuitBreaker(name="test_guard", failure_threshold=3, recovery_timeout=0.1, time_window=1.5)
    cb.record_failure()
    cb.record_failure()
    cb.record_failure()
    assert cb.state == CircuitState.OPEN
    time.sleep(0.15)
    assert cb.state == CircuitState.HALF_OPEN
    assert cb.allow_request() is True
    cb.record_success()
    assert cb.state == CircuitState.CLOSED
    assert cb.allow_request() is True   


def test_half_open_failure_reopens_circuit():
    """Failed test in HALF_OPEN -> OPEN again."""
    # TODO: get breaker into HALF_OPEN state
    # TODO: allow_request() should return True
    # TODO: record_failure()
    # TODO: assert state == OPEN
    cb = CircuitBreaker(name="test_guard", failure_threshold=3, recovery_timeout=0.1, time_window=1.5)
    cb.record_failure()
    cb.record_failure()
    cb.record_failure()
    assert cb.state == CircuitState.OPEN
    time.sleep(0.15)
    assert cb.state == CircuitState.HALF_OPEN
    assert cb.allow_request() is True
    cb.record_failure()
    assert cb.state == CircuitState.OPEN    


def test_half_open_only_allows_one_test_request():
    """In HALF_OPEN, only the first caller should be allowed."""
    # TODO: get breaker into HALF_OPEN state
    # TODO: first allow_request() -> True
    # TODO: second allow_request() -> False (test already in progress)
    cb = CircuitBreaker(name="test_guard", failure_threshold=3, recovery_timeout=0.1, time_window=1.5)
    cb.record_failure()
    cb.record_failure()
    cb.record_failure()
    assert cb.state == CircuitState.OPEN
    time.sleep(0.15)
    assert cb.state == CircuitState.HALF_OPEN
    assert cb.allow_request() is True  # first test request allowed
    assert cb.allow_request() is False  # second request blocked during test    


def test_success_in_closed_trims_old_failures():
    """Old failures outside the time window should be trimmed."""
    # TODO: create breaker with time_window=0.1
    # TODO: record a failure
    # TODO: time.sleep(0.15) to let failure expire
    # TODO: record_success() (trims old failures)
    # TODO: assert failure_count in metrics == 0
    cb = CircuitBreaker(name="test_guard", failure_threshold=3, recovery_timeout=0.1, time_window=0.1)
    cb.record_failure()
    time.sleep(0.15)
    cb.record_success()  # should trim old failure
    metrics = cb.get_metrics()
    assert metrics["failure_count"] == 0    
