# GuardShield 🛡️

> LLM safety middleware with an ordered guard pipeline, circuit breakers, and graceful degradation.
>
> **Status:** Active development — core pipeline and ML guards are implemented; production hardening is in progress.

GuardShield sits between users and an LLM, inspecting every input (and eventually every output) before it reaches the model. It runs a series of guards in cost order — cheapest first, most expensive last — and short-circuits as soon as a guard blocks the request.

Built as a learning project to explore production-grade LLM safety patterns: guard pipelines, fail-open/fail-closed design, circuit breakers, graceful degradation, observability, and cost optimization.

---

## Architecture

```
┌─────────────┐     ┌─────────────────────────────────────────────────────┐     ┌──────────┐
│   Client    │────▶│  Rate Limiter  →  Regex  →  ML Classifiers  →  NLI  │────▶│   LLM    │
└─────────────┘     └─────────────────────────────────────────────────────┘     └──────────┘
                             │
                             ▼
                    ┌─────────────────┐
                    │ Circuit Breaker │  per-guard resilience
                    │   + Degradation │  fall back when unhealthy
                    └─────────────────┘
```

### Guard Ordering (Input Pipeline)

| # | Guard | Purpose | Why here? |
|---|-------|---------|-----------|
| 1 | **RateLimiterGuard** | Token-bucket rate limiting | Cheapest — reject abuse before any work |
| 2 | **RegexGuard** | Known attack patterns (`ignore previous instructions`, `DAN`, system prompt leaks) | Fast, no model load |
| 3 | **ToxicityGuard** | Toxic content detection (`unitary/toxic-bert`) | Specialist model, moderate cost |
| 4 | **InjectionGuard** | Prompt injection detection (`ProtectAI/deberta-v3-base-prompt-injection`) | Specialist model, safety-critical |
| 5 | **PIIGuard** | PII detection (spaCy NER + regex + allowlist) | Handles names, emails, phones, credit cards |
| 6 | **TopicGuard** | Zero-shot topic filtering (`facebook/bart-large-mnli`) | Most expensive — runs last |

### Pipeline Modes

- **Short-circuit** (input guards): stop at the first failure. Fast and cost-efficient.
- **Collect-all** (output guards): run every guard and report all failures. Useful when you want a full audit trail.

### Resilience Patterns

- **Circuit breaker** per guard: `CLOSED → OPEN → HALF_OPEN` state machine with sliding-window failure tracking and thread-safe transitions.
- **Graceful degradation** with three levels:
  - `FULL` — all guards run
  - `REGEX_ONLY` — only rate limiter + regex run; ML guards skipped
  - `ALLOW_WITH_LOG` — rate limiter only; everything else is logged but not blocked
- **Fail-open vs fail-closed** configuration per guard (safety-critical guards fail-closed).

---

## ✅ Implemented Features

### Guard Pipeline (Module 1A)
- [x] Uniform `BaseGuard` interface (`GuardInput → GuardResult`)
- [x] `RateLimiterGuard` — token bucket algorithm
- [x] `RegexGuard` — compiled pattern matching for known injection attacks
- [x] `GuardPipeline` orchestrator with short-circuit and collect-all modes
- [x] Pydantic models: `GuardInput`, `GuardResult`, `GuardResponse`, `GuardStatus`, `Severity`
- [x] YAML-based configuration skeleton
- [x] Structured logging setup (config module)

### ML-Based Guards (Module 1B)
- [x] `ModelLoader` singleton with GPU/CPU/MPS auto-detection and model caching
- [x] `ToxicityGuard` using `unitary/toxic-bert` (multi-label classification)
- [x] `InjectionGuard` using `ProtectAI/deberta-v3-base-prompt-injection`
- [x] `TopicGuard` using zero-shot NLI with `facebook/bart-large-mnli`
- [x] `PIIGuard` using spaCy NER + regex + context-aware allowlists
- [x] Adversarial test fixtures
- [x] Integration tests covering short-circuit and collect-all modes

### Production Hardening (Module 1C — partial)
- [x] `CircuitBreaker` class with full state machine
- [x] `GracefulDegradation` logic with three degradation levels
- [x] Health check stubs (`HealthManager`, `/healthz`, `/readyz`)
- [x] FastAPI app skeleton with lifespan events for model warm-up
- [x] Prometheus metrics module skeleton
- [x] Docker + docker-compose + Makefile skeletons

---

## 🚧 Upcoming Features

### Production Hardening (Module 1C — remaining)
- [ ] Complete `/healthz` and `/readyz` endpoints with component registry
- [ ] Wire FastAPI `/v1/guard` endpoint to the real pipeline + metrics
- [ ] Implement Prometheus counters/histograms/gauges and `/metrics` endpoint
- [ ] Finish Dockerfile (multi-stage build, non-root user, spaCy model download)
- [ ] Complete docker-compose with Prometheus/Grafana (optional)
- [ ] Finish Makefile targets (`install`, `test`, `lint`, `run`, `docker-build`)
- [ ] Full structlog JSON logging configuration

### Testing & Red Team (Module 1D)
- [ ] 150+ adversarial prompts across 8 categories (jailbreaks, injection, encoding tricks, etc.)
- [ ] Evaluation script: attack prevention rate + false positive rate
- [ ] Property-based tests (Hypothesis): "any random string should not crash the pipeline"
- [ ] False positive feedback loop
- [ ] GitHub Actions CI pipeline with safety gate

### Optimization & Cost Engineering (Module 1E)
- [ ] Export `toxic-bert` to ONNX
- [ ] INT8 quantization with ONNX Runtime / Optimum
- [ ] Benchmark harness (P50/P95/P99 latency, memory, accuracy)
- [ ] Cost calculator: requests/min → monthly cost
- [ ] Benchmark results table in README

### Polish
- [ ] Final GitHub README with architecture diagram
- [ ] LinkedIn post + 60-second demo video

---

## Tech Stack

- **Python 3.10+**
- **FastAPI** + **Uvicorn** — API server
- **Pydantic** — request/response schemas
- **Transformers** + **PyTorch** — ML models
- **spaCy** — NER for PII detection
- **Prometheus Client** — metrics
- **structlog** — structured logging
- **Docker** + **docker-compose** — deployment
- **pytest** + **Hypothesis** — testing

---

## Quick Start

```bash
# Clone
git clone https://github.com/shoaib6174/guard-sheild.git
cd guard-sheild

# Install with dev dependencies
pip install -e ".[dev]"

# Download spaCy model (required for PII guard)
python -m spacy download en_core_web_sm

# Run tests
pytest

# Start the API (when ready)
uvicorn guardshield.api.main:app --reload
```

---

## Project Structure

```
guard-shield/
├── guardshield/
│   ├── guards/           # Individual guard implementations
│   ├── models/           # Pydantic schemas + ModelLoader singleton
│   ├── pipeline/         # GuardPipeline orchestrator
│   ├── api/              # FastAPI app, metrics, health endpoints
│   ├── config/           # YAML config
│   ├── tests/            # Tests + adversarial fixtures
│   ├── circuit_breaker.py
│   ├── degradation.py
│   ├── health.py
│   └── logging_config.py
├── pyproject.toml
├── Dockerfile
├── docker-compose.yml
├── Makefile
└── README.md
```

---

## License

MIT

---

*Built as a hands-on learning project for production LLM safety engineering.*
