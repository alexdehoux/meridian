# tests/test_observability.py
import json
import tempfile
from pathlib import Path
from state.observability import ObservabilityLogger

def test_append_run():
    with tempfile.NamedTemporaryFile(suffix=".json", mode="w", delete=False) as f:
        json.dump({"agent": "discovery_loop", "alert_threshold": {"eval_pass_rate_min": 0.90, "hallucination_rate_max": 0.05}, "runs": []}, f)
        tmppath = Path(f.name)

    logger = ObservabilityLogger(tmppath)
    logger.append_run(
        prompt_version="discovery_loop_v1.1",
        grounding_check_passed=True,
        unsupported_claim_count=0,
        total_claims=10,
        schema_valid=True,
        human_review_required=False
    )

    state = json.loads(tmppath.read_text())
    assert len(state["runs"]) == 1
    run = state["runs"][0]
    assert run["prompt_version"] == "discovery_loop_v1.1"
    assert run["hallucination_rate"] == 0.0
    assert run["schema_valid_rate"] == 1.0

def test_hallucination_rate_calculated_correctly():
    with tempfile.NamedTemporaryFile(suffix=".json", mode="w", delete=False) as f:
        json.dump({"agent": "discovery_loop", "alert_threshold": {"eval_pass_rate_min": 0.90, "hallucination_rate_max": 0.05}, "runs": []}, f)
        tmppath = Path(f.name)

    logger = ObservabilityLogger(tmppath)
    logger.append_run(
        prompt_version="discovery_loop_v1.1",
        grounding_check_passed=False,
        unsupported_claim_count=2,
        total_claims=20,
        schema_valid=True,
        human_review_required=True
    )

    state = json.loads(tmppath.read_text())
    assert state["runs"][0]["hallucination_rate"] == 0.1
