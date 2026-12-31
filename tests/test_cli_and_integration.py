import json

from realtime_voice_geospatial_kit.audit import SessionRoutingAuditLogger
from realtime_voice_geospatial_kit.cli import main, run_bilingual_demo


def test_cli_bilingual_session_simulation_outputs_valid_json(capsys):
    code = main(["--simulate-session"])
    out = capsys.readouterr().out
    data = json.loads(out)
    assert code == 0
    assert data["session_id"] == "ws-demo-01"
    assert data["carried_slots"]["required_capability"] == "french_support"
    assert len(data["steps"]) == 2
    assert data["steps"][0]["nearest_branch"]["branch_id"] == "BR-HFX-01"


def test_audit_logger_exports_valid_ndjson():
    logger = SessionRoutingAuditLogger()
    logger.log_turn("ws-9", 1, "fr", "find_nearest_branch", "BR-HFX-01", 0.45)
    logger.log_turn("ws-9", 2, "en", "book_appointment", "BR-HFX-01", 0.45)
    lines = [json.loads(x) for x in logger.export_ndjson().splitlines()]
    assert len(lines) == 2
    assert lines[0]["detected_language"] == "fr"
    assert lines[1]["canonical_intent"] == "book_appointment"
