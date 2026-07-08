"""
Structured JSON logging configuration using structlog.

Goals:
  - Every log line is JSON (easy to parse by log aggregators like ELK, Datadog)
  - Includes timestamp, level, logger name, message, and structured fields
  - Separate access logs (FastAPI/uvicorn) from application logs

Configure structlog to:
  1. Use JSON renderer in production
  2. Use colored console renderer in development
  3. Add timestamps in ISO format
  4. Include request_id if available in context
"""

import structlog
import logging
import sys


def configure_logging(json_format: bool = False, log_level: str = "INFO") -> None:
    """
    Configure structlog and stdlib logging.

    Parameters:
      json_format: if True, output JSON. If False, colored console output.
      log_level: "DEBUG", "INFO", "WARNING", "ERROR"
    """
    # TODO: configure structlog processors chain
    # Hint: typical chain is:
    #   structlog.contextvars.merge_contextvars,
    #   structlog.processors.TimeStamper(fmt="iso"),
    #   structlog.stdlib.add_logger_name,
    #   structlog.stdlib.add_log_level,
    #   structlog.processors.StackInfoRenderer,
    #   structlog.processors.format_exc_info,
    #   structlog.processors.UnicodeDecoder(),
    #   renderer
    #
    # If json_format: structlog.processors.JSONRenderer()
    # Else: structlog.dev.ConsoleRenderer(colors=True)

    # TODO: also configure stdlib logging to route through structlog
    pass


def get_logger(name: str):
    """Get a structlog logger instance."""
    # TODO: return structlog.get_logger(name)
    pass
