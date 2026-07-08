# GuardShield Dockerfile
#
# Multi-stage build to keep final image small.
# Stage 1: builder — install dependencies
# Stage 2: runtime — copy only what we need
#
# Base image should have Python 3.10+.
# Consider using python:3.11-slim or a torch-specific image if models are large.

# TODO: Stage 1 — Builder
#   - Use a slim Python image
#   - Install build dependencies (gcc, etc. if needed for compiled packages)
#   - Copy pyproject.toml and install dependencies into a virtualenv
#   - Download spaCy model (en_core_web_sm) if needed

# TODO: Stage 2 — Runtime
#   - Copy virtualenv from builder
#   - Copy application code
#   - Create non-root user for security
#   - Expose port 8000
#   - Set CMD to run uvicorn with the FastAPI app
#
# Hints:
#   - Use --no-cache-dir with pip
#   - Run as non-root (create user with UID 1000)
#   - Use HEALTHCHECK if desired
#   - Set PYTHONUNBUFFERED=1
