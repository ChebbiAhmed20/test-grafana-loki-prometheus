"""Structured JSON logging configuration for Loki ingestion."""

import json
import logging
import sys
from datetime import datetime, timezone
from typing import Any

from app.config import settings


class StructuredJsonFormatter(logging.Formatter):
    """Formats log records as single-line JSON objects."""

    def format(self, record: logging.LogRecord) -> str:
        payload: dict[str, Any] = {
            "timestamp": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "level": record.levelname,
            "service": settings.service_name,
            "logger": record.name,
            "event": getattr(record, "event", record.getMessage()),
            "message": record.getMessage(),
        }

        for key in ("machine_id", "job_id", "product_code", "mode", "error", "latency_ms", "status"):
            val = getattr(record, key, None)
            if val is not None:
                payload[key] = val

        if record.exc_info:
            payload["exception"] = self.formatException(record.exc_info)

        return json.dumps(payload, default=str)


def configure_logging() -> logging.Logger:
    """Configure root and application loggers to emit structured JSON to stdout."""
    root = logging.getLogger()
    root.setLevel(getattr(logging, settings.log_level.upper(), logging.INFO))

    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(StructuredJsonFormatter())

    root.handlers.clear()
    root.addHandler(handler)

    # Reduce noise from uvicorn access logs if desired, keep uvicorn.error structured
    for uvicorn_logger_name in ("uvicorn", "uvicorn.error", "uvicorn.access"):
        uv_logger = logging.getLogger(uvicorn_logger_name)
        uv_logger.handlers.clear()
        uv_logger.propagate = True

    return logging.getLogger("factory_api")


logger = configure_logging()


def log_event(level: int, event: str, message: str, **fields: Any) -> None:
    """Emit a structured log event with optional domain context fields."""
    logger.log(level, message, extra={"event": event, **fields})
