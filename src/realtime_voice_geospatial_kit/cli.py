"""CLI simulator for multi-turn bilingual WebSocket sessions and Haversine branch routing."""

from __future__ import annotations

import argparse
import json
import sys

from .audit import SessionRoutingAuditLogger
from .bilingual_disambiguator import BilingualDisambiguator
from .geospatial_router import GeospatialBranchRouter
from .schemas import BranchLocation, GeoCoordinate
from .session_memory import SessionMemoryManager


DEFAULT_BRANCHES = [
    BranchLocation("BR-HFX-01", "Halifax Waterfront Hub", "Halifax", GeoCoordinate(44.6488, -63.5752), True, ("french_support", "ev_service")),
    BranchLocation("BR-DRT-02", "Dartmouth Crossing", "Dartmouth", GeoCoordinate(44.7032, -63.5535), True, ("ev_service",)),
    BranchLocation("BR-MTL-03", "Montréal Centre-Ville", "Montreal", GeoCoordinate(45.5017, -73.5673), True, ("french_support", "ev_service")),
]


def run_bilingual_demo() -> dict[str, object]:
    mgr = SessionMemoryManager()
    disamb = BilingualDisambiguator()
    router = GeospatialBranchRouter(DEFAULT_BRANCHES)
    audit = SessionRoutingAuditLogger()

    utterances = [
        ("Bonjour, je cherche la succursale la plus proche en français", GeoCoordinate(44.6510, -63.5800)),
        ("Great, I also want to book a service appointment tomorrow", GeoCoordinate(44.6510, -63.5800)),
    ]

    steps = []
    for text, coord in utterances:
        resolution = disamb.resolve(text)
        state = mgr.append_turn("ws-demo-01", "user", text, resolution.detected_language, resolution.extracted_entities)
        req_caps = (state.slots["required_capability"],) if "required_capability" in state.slots else ()
        nearest = router.find_nearest(coord, only_open=True, required_capabilities=req_caps, top_k=1)
        top_branch = nearest[0] if nearest else None
        audit.log_turn(
            "ws-demo-01",
            state.turns[-1].turn_index,
            resolution.detected_language,
            resolution.canonical_intent,
            top_branch.branch.branch_id if top_branch else None,
            top_branch.distance_km if top_branch else None,
        )
        steps.append(
            {
                "turn": state.turns[-1].turn_index,
                "resolution": resolution.to_dict(),
                "nearest_branch": top_branch.to_dict() if top_branch else None,
            }
        )

    return {
        "session_id": "ws-demo-01",
        "carried_slots": mgr.get_or_create("ws-demo-01").slots,
        "steps": steps,
        "audit_lines": len(audit.records),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Real-time bilingual WebSocket session & Haversine routing demo CLI.")
    parser.add_argument("--simulate-session", action="store_true", help="Run multi-turn EN/FR session simulation")
    args = parser.parse_args(argv)
    _ = args.simulate_session
    print(json.dumps(run_bilingual_demo(), indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
