"""Real-time WebSocket multi-turn session memory, bilingual EN/FR disambiguation, and Haversine geospatial routing kit."""

from .bilingual_disambiguator import BilingualDisambiguator, normalize_text
from .geospatial_router import GeospatialBranchRouter, haversine_km
from .schemas import BilingualResolution, BranchLocation, GeoCoordinate, MemoryWindowConfig, NearestBranchResult, SessionState
from .session_memory import SessionMemoryManager

__version__ = "0.1.0"
__all__ = [
    "__version__",
    "BilingualDisambiguator",
    "BilingualResolution",
    "BranchLocation",
    "GeoCoordinate",
    "GeospatialBranchRouter",
    "MemoryWindowConfig",
    "NearestBranchResult",
    "SessionMemoryManager",
    "SessionState",
    "haversine_km",
    "normalize_text",
]
