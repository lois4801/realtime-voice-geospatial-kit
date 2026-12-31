"""NDJSON telemetry audit logger for real-time voice/chat sessions and geospatial routing."""

from __future__ import annotations

from datetime import datetime, timezone
import json
from typing import Any


class SessionRoutingAuditLogger:
    def __init__(self) -> None:
        self._records: list[dict[str, Any]] = []

    @property
    def records(self) -> list[dict[str, Any]]:
        return list(self._records)

    def log_turn(
        self,
        session_id: str,
        turn_index: int,
        detected_language: str,
        canonical_intent: str,
        selected_branch_id: str | None = None,
        distance_km: float | None = None,
    ) -> dict[str, Any]:
        rec = {
            "timestamp_utc": datetime.now(timezone.utc).isoformat(),
            "session_id": session_id,
            "turn_index": turn_index,
            "detected_language": detected_language,
            "canonical_intent": canonical_intent,
            "selected_branch_id": selected_branch_id,
            "distance_km": distance_km,
        }
        self._records.append(rec)
        return rec

    def export_ndjson(self) -> str:
        return "\n".join(json.dumps(r, sort_keys=True) for r in self._records)
