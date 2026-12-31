"""Typed schemas for real-time WebSocket session memory, bilingual EN/FR disambiguation, and geospatial routing."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class GeoCoordinate:
    latitude: float
    longitude: float

    def __post_init__(self) -> None:
        if not (-90.0 <= self.latitude <= 90.0):
            raise ValueError(f"Invalid latitude: {self.latitude}")
        if not (-180.0 <= self.longitude <= 180.0):
            raise ValueError(f"Invalid longitude: {self.longitude}")


@dataclass(frozen=True)
class BranchLocation:
    branch_id: str
    name: str
    city: str
    coordinate: GeoCoordinate
    is_open: bool = True
    capabilities: tuple[str, ...] = ()


@dataclass(frozen=True)
class NearestBranchResult:
    branch: BranchLocation
    distance_km: float
    distance_miles: float
    estimated_drive_minutes: float

    def to_dict(self) -> dict[str, Any]:
        return {
            "branch_id": self.branch.branch_id,
            "name": self.branch.name,
            "city": self.branch.city,
            "distance_km": self.distance_km,
            "distance_miles": self.distance_miles,
            "estimated_drive_minutes": self.estimated_drive_minutes,
            "capabilities": list(self.branch.capabilities),
        }


@dataclass(frozen=True)
class TurnMessage:
    turn_index: int
    role: str
    text: str
    language: str
    token_estimate: int
    timestamp_epoch: float
    pinned: bool = False


@dataclass(frozen=True)
class MemoryWindowConfig:
    max_turns: int = 8
    max_tokens: int = 1200
    idle_ttl_seconds: float = 900.0


@dataclass(frozen=True)
class BilingualResolution:
    detected_language: str
    is_code_switched: bool
    canonical_intent: str
    extracted_entities: dict[str, str]
    confidence: float
    needs_clarification: bool
    clarification_prompt: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "detected_language": self.detected_language,
            "is_code_switched": self.is_code_switched,
            "canonical_intent": self.canonical_intent,
            "extracted_entities": dict(self.extracted_entities),
            "confidence": self.confidence,
            "needs_clarification": self.needs_clarification,
            "clarification_prompt": self.clarification_prompt,
        }


@dataclass
class SessionState:
    session_id: str
    channel: str = "websocket_voice"
    preferred_language: str = "en"
    turns: list[TurnMessage] = field(default_factory=list)
    slots: dict[str, str] = field(default_factory=dict)
    last_activity_epoch: float = 0.0
