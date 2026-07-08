"""
Prometheus metrics definitions and exposition for GuardShield.

Metric types:
  Counter: only increases, resets on restart. Use for total requests, total blocks.
  Histogram: distribution into buckets. Use for latency (gives P50/P95/P99).
  Gauge: goes up and down. Use for memory, active requests, model loaded status.

All metrics should have labels where useful:
  - guard_name: which guard produced the result
  - status: "pass", "fail", "error", "skipped"
  - degradation_level: "full", "regex_only", "allow_with_log"
"""

from prometheus_client import Counter, Histogram, Gauge, generate_latest, CONTENT_TYPE_LATEST


# TODO: Define your metrics here.
#
# Suggested metrics:
#   1. guard_requests_total    (Counter, labeled by guard_name)
#   2. guard_blocks_total      (Counter, labeled by guard_name)
#   3. guard_latency_seconds   (Histogram, labeled by guard_name)
#   4. guard_errors_total      (Counter, labeled by guard_name)
#   5. active_degradation_level (Gauge)
#   6. circuit_breaker_state   (Gauge, labeled by guard_name, state)
#   7. model_memory_mb         (Gauge, labeled by model_name)


# TODO: implement record_request(guard_name, status, latency_seconds)
# This should increment the appropriate counters and observe the histogram.


# TODO: implement record_block(guard_name)


# TODO: implement record_error(guard_name)


# TODO: implement get_metrics() -> bytes
# Should return generate_latest() output for the /metrics endpoint.
