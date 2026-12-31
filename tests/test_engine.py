from realtime_voice_geospatial_kit.bilingual_disambiguator import BilingualDisambiguator, normalize_text
from realtime_voice_geospatial_kit.geospatial_router import GeospatialBranchRouter, haversine_km
from realtime_voice_geospatial_kit.schemas import BranchLocation, GeoCoordinate, MemoryWindowConfig
from realtime_voice_geospatial_kit.session_memory import SessionMemoryManager


def test_session_memory_preserves_pinned_turns_and_carries_slots():
    now = [1000.0]
    mgr = SessionMemoryManager(MemoryWindowConfig(max_turns=3, max_tokens=500, idle_ttl_seconds=60.0), clock=lambda: now[0])

    mgr.append_turn("s-1", "system", "Customer verified", language="fr", pinned=True)
    mgr.append_turn("s-1", "user", "Bonjour, je cherche une succursale", language="fr", entities={"city": "Montreal"})
    mgr.append_turn("s-1", "assistant", "Bien sur!", language="fr")
    mgr.append_turn("s-1", "user", "Pres du centre-ville svp", language="fr", entities={"required_capability": "french_support"})

    state = mgr.get_or_create("s-1")
    assert len(state.turns) == 3
    assert state.turns[0].pinned is True
    assert state.slots["city"] == "Montreal"
    assert state.slots["required_capability"] == "french_support"

    # TTL expiry resets session cleanly
    now[0] += 120.0
    expired_state = mgr.get_or_create("s-1")
    assert len(expired_state.turns) == 0


def test_bilingual_disambiguator_handles_french_accents_and_code_switching():
    disamb = BilingualDisambiguator()
    assert normalize_text("Montréal — rendez-vous!") == "montreal rendez vous"

    fr_res = disamb.resolve("Bonjour, où est la succursale la plus proche à Montréal en français?")
    assert fr_res.detected_language == "fr"
    assert fr_res.canonical_intent == "find_nearest_branch"
    assert fr_res.extracted_entities["city"] == "Montreal"
    assert fr_res.extracted_entities["required_capability"] == "french_support"
    assert fr_res.needs_clarification is False

    mixed = disamb.resolve("Bonjour, I need to book a service appointment in Halifax")
    assert mixed.is_code_switched is True
    assert mixed.canonical_intent == "book_appointment"
    assert mixed.extracted_entities["city"] == "Halifax"


def test_bilingual_disambiguator_requests_clarification_on_ambiguous_input():
    disamb = BilingualDisambiguator()
    res = disamb.resolve("Merci beaucoup")
    assert res.detected_language == "fr"
    assert res.needs_clarification is True
    assert res.clarification_prompt is not None


def test_haversine_and_nearest_branch_capability_filtering():
    halifax = GeoCoordinate(44.6488, -63.5752)
    dartmouth = GeoCoordinate(44.6713, -63.5772)
    montreal = GeoCoordinate(45.5017, -73.5673)

    assert haversine_km(halifax, halifax) == 0.0
    d_hfx_dart = haversine_km(halifax, dartmouth)
    assert 2.0 < d_hfx_dart < 3.5

    branches = [
        BranchLocation("BR-01", "Halifax Closed", "Halifax", halifax, is_open=False, capabilities=("french_support",)),
        BranchLocation("BR-02", "Dartmouth Crossing", "Dartmouth", dartmouth, is_open=True, capabilities=("ev_service",)),
        BranchLocation("BR-03", "Montreal Centre", "Montreal", montreal, is_open=True, capabilities=("french_support", "ev_service")),
    ]
    router = GeospatialBranchRouter(branches)

    nearest_any = router.find_nearest(halifax, only_open=True)
    assert nearest_any[0].branch.branch_id == "BR-02"

    nearest_fr = router.find_nearest(halifax, only_open=True, required_capabilities=("french_support",))
    assert len(nearest_fr) == 1
    assert nearest_fr[0].branch.branch_id == "BR-03"
