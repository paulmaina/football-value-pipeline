"""Structured logging utilities with credential and token redaction."""

from __future__ import annotations

import json
import logging
import re
from datetime import datetime, timezone
from typing import Any

_SECRET_PATTERNS = [
    (re.compile(r"(?i)(authorization\s*[:=]\s*bearer\s+)[^\s,;\"']+"), r"\1[REDACTED]"),
    (re.compile(r"(?i)(cookie\s*[:=]\s*)[^\n;]+"), r"\1[REDACTED]"),
    (re.compile(r"(?i)(password|passwd|secret|api_key|token)\s*[:=]\s*[^\s,;\"']+"), r"\1=[REDACTED]"),
]


def redact_text(value: str) -> str:
    """Redact sensitive tokens, cookies, and passwords from a log message."""
    result = value
    for pattern, repl in _SECRET_PATTERNS:
        result = pattern.sub(repl, result)
    return result


class SecretRedactingFilter(logging.Filter):
    """Logging filter that strips sensitive values from log records."""

    def filter(self, record: logging.LogRecord) -> bool:
        rendered = record.getMessage()
        record.msg = redact_text(rendered)
        record.args = None
        return True


class JsonLogFormatter(logging.Formatter):
    """Formats log records as single-line JSON objects."""

    def format(self, record: logging.LogRecord) -> str:
        payload: dict[str, Any] = {
            "timestamp_utc": datetime.now(timezone.utc)
            .replace(microsecond=0)
            .isoformat()
            .replace("+00:00", "Z"),
            "level": record.levelname,
            "logger": record.name,
            "message": redact_text(record.getMessage()),
        }
        extra = getattr(record, "extra_fields", None)
        if isinstance(extra, dict):
            for k, v in extra.items():
                payload[k] = redact_text(str(v)) if isinstance(v, str) else v
        if record.exc_info:
            payload["exception"] = redact_text(self.formatException(record.exc_info))
        return json.dumps(payload, ensure_ascii=False)


def configure_logging(level: str = "INFO", json_logs: bool = False) -> logging.Logger:
    """Configure root logger for the football research collector."""
    logger = logging.getLogger("football_research")
    logger.setLevel(getattr(logging, level.upper(), logging.INFO))
    logger.handlers.clear()

    handler = logging.StreamHandler()
    handler.addFilter(SecretRedactingFilter())
    if json_logs:
        handler.setFormatter(JsonLogFormatter())
    else:
        handler.setFormatter(
            logging.Formatter("%(asctime)s [%(levelname)s] %(name)s: %(message)s")
        )
    logger.addHandler(handler)
    logger.propagate = False
    return logger
