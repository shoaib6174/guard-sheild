"""
FastAPI application for GuardShield.

Endpoints:
  POST /v1/guard   -> run input through guard pipeline
  GET  /healthz    -> liveness probe
  GET  /readyz     -> readiness probe
  GET  /metrics    -> Prometheus metrics

Uses lifespan events for model warm-up on startup.
"""

from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from guardshield.models.schemas import GuardInput, GuardResponse
from guardshield.pipeline.orchestrator import GuardPipeline
from guardshield.health import HealthManager
from guardshield.degradation import GracefulDegradation, SystemHealth, DegradationLevel
from guardshield.circuit_breaker import CircuitBreaker


# TODO: define a Pydantic model for the /v1/guard request body
# It should wrap a GuardInput plus optional fields like mode ("short_circuit" | "collect_all")


# TODO: define any global state variables here
# e.g. pipeline, health_manager, degradation, circuit_breakers dict


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifespan context manager.

    Startup:
      1. Load configuration
      2. Initialize and warm up models (via ModelLoader)
      3. Register health components
      4. Initialize circuit breakers for each guard

    Shutdown:
      1. Clean up resources if needed
    """
    # TODO: startup logic — load pipeline, warm models, register health checks
    yield
    # TODO: shutdown logic if any


app = FastAPI(
    title="GuardShield",
    description="LLM safety middleware with ordered guard pipeline",
    version="0.1.0",
    lifespan=lifespan,
)


@app.post("/v1/guard")
async def guard_endpoint(request: ...):  # TODO: use your request model
    """
    Run input text through the guard pipeline.

    Steps:
      1. Check degradation level
      2. Run pipeline with appropriate guards
      3. Record metrics (latency, blocks)
      4. Return GuardResponse
    """
    # TODO: implement the endpoint logic
    # Hint: get degradation level first, then decide which guards to run
    # Hint: wrap pipeline call in try/except; record circuit breaker results
    pass


@app.get("/healthz")
async def healthz():
    """Liveness probe. Lightweight — just confirms process is alive."""
    # TODO: return 200 if live, 503 if not
    pass


@app.get("/readyz")
async def readyz():
    """Readiness probe. Confirms models loaded and system functional."""
    # TODO: return 200 if ready with details, 503 if not ready
    pass
