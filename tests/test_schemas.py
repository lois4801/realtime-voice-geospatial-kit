import pytest

from realtime_voice_geospatial_kit.schemas import BranchLocation, GeoCoordinate, MemoryWindowConfig, SessionState


def test_geocoordinate_validates_bounds():
    coord = GeoCoordinate(44.6488, -63.5752)
    assert coord.latitude == 44.6488

    with pytest.raises(ValueError):
        GeoCoordinate(95.0, -63.5)
    with pytest.raises(ValueError):
        GeoCoordinate(44.6, -200.0)


def test_session_state_defaults():
    s = SessionState(session_id="ws-001")
    cfg = MemoryWindowConfig()
    assert s.channel == "websocket_voice"
    assert cfg.max_turns == 8
    assert cfg.max_tokens == 1200


def test_branch_location_stores_capabilities():
    b = BranchLocation("BR-HFX", "Halifax Harbour", "Halifax", GeoCoordinate(44.6488, -63.5752), True, ("french_support", "ev_service"))
    assert "french_support" in b.capabilities
