"""Small, deterministic feature-flag service for DevFlow demos."""

from __future__ import annotations

import hashlib
import json
import os
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path


EVENT_LOG = Path(os.getenv("FEATURE_EVENT_LOG", "data/feature-events.jsonl"))


@dataclass(frozen=True)
class Flag:
    name: str
    default: bool = False
    enabled_users: frozenset[str] = frozenset()


FLAGS = {
    "new-dashboard": Flag("new-dashboard"),
    "faster-metrics": Flag("faster-metrics"),
    "export-report": Flag("export-report"),
}


def _env_override(name: str) -> bool | None:
    value = os.getenv(f"FEATURE_{name.upper().replace('-', '_')}")
    if value is None:
        return None
    return value.lower() in {"1", "true", "yes", "on"}


def is_enabled(name: str, user_id: str | None = None) -> bool:
    """Return a flag value using environment, user targeting, then default."""
    flag = FLAGS[name]
    override = _env_override(name)
    enabled = override if override is not None else bool(user_id and user_id in flag.enabled_users) or flag.default
    _record("flag_evaluated", name, user_id, {"enabled": enabled})
    return enabled


def variant(name: str, user_id: str) -> str:
    """Assign users deterministically to A/B variants."""
    if name != "dashboard-copy":
        raise KeyError(f"Unknown experiment: {name}")
    digest = hashlib.sha256(f"{name}:{user_id}".encode()).digest()[0]
    result = "A" if digest < 128 else "B"
    _record("experiment_assigned", name, user_id, {"variant": result})
    return result


def _record(event: str, name: str, user_id: str | None, details: dict) -> None:
    EVENT_LOG.parent.mkdir(parents=True, exist_ok=True)
    row = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "event": event,
        "flag": name,
        "user_id": user_id,
        **details,
    }
    with EVENT_LOG.open("a", encoding="utf-8") as stream:
        stream.write(json.dumps(row, ensure_ascii=False) + "\n")
