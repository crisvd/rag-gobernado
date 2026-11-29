"""Append-only JSONL audit log. Questions are PII-masked before being written."""
from __future__ import annotations

import json
import time
from pathlib import Path

from .pii import mask_pii


class AuditLog:
    def __init__(self, path: str | Path | None):
        self.path = Path(path) if path else None
        if self.path:
            self.path.parent.mkdir(parents=True, exist_ok=True)

    def write(self, **event) -> dict:
        event = {"ts": time.strftime("%Y-%m-%dT%H:%M:%S%z"), **event}
        if "question" in event:
            event["question"] = mask_pii(event["question"])
        if self.path:
            with self.path.open("a", encoding="utf-8") as fh:
                fh.write(json.dumps(event, ensure_ascii=False) + "\n")
        return event
