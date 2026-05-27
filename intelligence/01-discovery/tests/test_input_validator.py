import json
from datetime import date, timedelta
from pathlib import Path

import pytest
from validators.input_validator import validate_input, ValidationResult

BASE = Path(__file__).parent.parent

def load_json(rel_path):
    return json.loads((BASE / rel_path).read_text())

def test_valid_bundle_passes():
    bundle = load_json("inputs/sample_signal_bundle.json")
    result = validate_input(bundle)
    assert result.valid is True
    assert result.error is None

def test_missing_required_field_fails():
    bundle = load_json("inputs/sample_signal_bundle.json")
    del bundle["session_id"]
    result = validate_input(bundle)
    assert result.valid is False
    assert "session_id" in result.error

def test_wrong_schema_version_fails():
    bundle = load_json("inputs/sample_signal_bundle.json")
    bundle["schema_version"] = "signal_bundle_v99"
    result = validate_input(bundle)
    assert result.valid is False

def test_sparse_signals_sets_review_flag():
    bundle = load_json("eval_datasets/tc_003_sparse_signal.json")["input"]
    result = validate_input(bundle)
    assert result.valid is True
    assert result.human_review_required is True
    assert result.external_signal_count == 3
    assert "fast_follows" in result.blocked_sections
    assert "items_to_reconsider" in result.blocked_sections

def test_insufficient_internal_signals_disables_contradiction_detection():
    bundle = load_json("eval_datasets/tc_003_sparse_signal.json")["input"]
    result = validate_input(bundle)
    assert result.contradiction_detection_enabled is False

def test_stale_roadmap_sets_warning():
    bundle = load_json("inputs/sample_signal_bundle.json")
    stale_date = (date.today() - timedelta(days=30)).isoformat()
    for item in bundle["roadmap_snapshot"]:
        item["snapshot_date"] = stale_date
    result = validate_input(bundle)
    assert result.stale_context_warning is True

def test_null_content_field_fails():
    bundle = load_json("inputs/sample_signal_bundle.json")
    bundle["external_signals"][0]["content"] = None
    result = validate_input(bundle)
    assert result.valid is False
