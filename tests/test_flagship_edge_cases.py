import json
import pytest

from realtime_voice_geospatial_kit.audit import SessionRoutingAuditLogger
from realtime_voice_geospatial_kit.bilingual_disambiguator import BilingualDisambiguator, normalize_text
from realtime_voice_geospatial_kit.cli import main as cli_main, run_bilingual_demo
from realtime_voice_geospatial_kit.geospatial_router import GeospatialBranchRouter, haversine_km
from realtime_voice_geospatial_kit.schemas import BranchLocation, GeoCoordinate, MemoryWindowConfig
from realtime_voice_geospatial_kit.session_memory import SessionMemoryManager, estimate_tokens


def test_haversine_zero_for_identical_points():
    p = GeoCoordinate(44.6488, -63.5752)
    assert haversine_km(p, p) == pytest.approx(0.0, abs=1e-6)


def test_haversine_symmetry():
    a = GeoCoordinate(44.6488, -63.5752)
    b = GeoCoordinate(45.5017, -73.5673)
    assert haversine_km(a, b) == pytest.approx(haversine_km(b, a), abs=1e-6)
    assert 700.0 < haversine_km(a, b) < 900.0


def test_geospatial_router_filters_closed_branches_and_capabilities():
    branches = [
        BranchLocation("b1", "Closed Near", "Halifax", GeoCoordinate(44.65, -63.58), is_open=False, capabilities=("ev",)),
        BranchLocation("b2", "Open NoEV", "Halifax", GeoCoordinate(44.66, -63.59), is_open=True, capabilities=("gas",)),
        BranchLocation("b3", "Open EV", "Dartmouth", GeoCoordinate(44.67, -63.56), is_open=True, capabilities=("ev", "tire")),
    ]
    router = GeospatialBranchRouter(branches)
    res = router.find_nearest(GeoCoordinate(44.65, -63.58), only_open=True, required_capabilities=("ev",), top_k=2)
    assert len(res) == 1
    assert res[0].branch.branch_id == "b3"


def test_geospatial_router_returns_empty_when_no_match():
    branches = [BranchLocation("b1", "Only", "Halifax", GeoCoordinate(44.65, -63.58), is_open=False, capabilities=())]
    router = GeospatialBranchRouter(branches)
    assert router.find_nearest(GeoCoordinate(44.65, -63.58), only_open=True) == []


def test_normalize_text_handles_accents_and_case():
    norm = normalize_text("Rendez-Vous à Montréal!")
    assert "montreal" in norm.lower() or "rendez" in norm.lower()


def test_bilingual_disambiguator_detects_french_and_english():
    dis = BilingualDisambiguator()
    fr = dis.resolve("Bonjour, je voudrais prendre un rendez-vous demain")
    en = dis.resolve("Hello, I need to book an appointment tomorrow")
    assert fr.detected_language == "fr"
    assert en.detected_language == "en"


def test_estimate_tokens_positive_for_non_empty():
    assert estimate_tokens("hello world from voice router") >= 4
    assert estimate_tokens("") >= 0


def test_session_memory_trims_to_max_turns_preserving_pinned():
    mgr = SessionMemoryManager(MemoryWindowConfig(max_turns=3, max_tokens=1000, idle_ttl_seconds=300))
    mgr.append_turn("s1", "system", "Pinned policy context", pinned=True)
    for i in range(6):
        mgr.append_turn("s1", "user", f"Turn {i} message")
    state = mgr.get_or_create("s1")
    assert len(state.turns) <= 3
    assert any(t.pinned for t in state.turns)


def test_session_memory_snapshot_json_valid():
    mgr = SessionMemoryManager()
    mgr.append_turn("s2", "user", "Check nearest branch", entities={"city": "Halifax"})
    snap = json.loads(mgr.snapshot_json("s2"))
    assert snap["session_id"] == "s2"


def test_audit_logger_exports_ndjson():
    logger = SessionRoutingAuditLogger()
    logger.log_turn(session_id="s1", turn_index=1, detected_language="en", canonical_intent="book", selected_branch_id="b1", distance_km=4.2)
    ndjson = logger.export_ndjson()
    assert len(logger.records) == 1
    assert json.loads(ndjson.strip())["selected_branch_id"] == "b1"


def test_run_bilingual_demo_returns_dict():
    rep = run_bilingual_demo()
    assert isinstance(rep, dict) and len(rep) > 0


def test_cli_main_runs_cleanly(capsys):
    rc = cli_main([])
    assert rc == 0
    assert len(capsys.readouterr().out.strip()) > 0
