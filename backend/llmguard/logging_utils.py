"""Structured, content-redacting request logging."""
from __future__ import annotations
import json, logging, re

SENSITIVE = re.compile(r"(?i)(authorization|cookie|password|token|secret|api[_-]?key)=?[^\s,;]+")

def redact(value: object) -> str:
    return SENSITIVE.sub(lambda match: match.group(1) + "=<redacted>", str(value))

class JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        return json.dumps({"timestamp": self.formatTime(record, "%Y-%m-%dT%H:%M:%S%z"), "severity": record.levelname, "component": record.name, "message": redact(record.getMessage())}, separators=(",", ":"))

def configure_logging() -> None:
    handler = logging.StreamHandler(); handler.setFormatter(JsonFormatter())
    root = logging.getLogger("llmguard")
    if not root.handlers: root.addHandler(handler)
    root.setLevel(logging.INFO)
