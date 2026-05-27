# tests/test_output_validator.py
import json
import pytest
from validators.output_validator import validate_output, apply_grounding_results, OutputValidationResult

MINIMAL_VALID_BRIEF = {
    "schema_version": "discovery_brief_v2",
    "prompt_version": "discovery_loop_v1.2",
    "session_id": "test-001",
    "generated_at": "2026-05-07T10:00:00Z",
    "operating_mode": "existing_product",
    "prior_context_applied": [],
    "stale_context_warning": False,
    "confidence_level": "high",
    "confidence_rationale": "12 signals, behavioral + attitudinal mix.",
    "signal_counts": {"external": 12, "internal": 4, "attitudinal": 6, "behavioral": 6},
    "pain_themes": [
        {
            "theme": "DNS setup is too complex",
            "frequency": "high",
            "evidence": ["domain verification failed. tried 4 times. gave up."],
            "confidence_score": 0.9,
            "signal_class_present": "both",
            "validation_status": "validated"
        }
    ],
    "contradictions": [],
    "roadmap_gaps": [],
    "fast_follows": [],
    "low_hanging_fruit": [],
    "items_to_reconsider": [],
    "assumptions": [],
    "blocked_sections": [],
    "blocking_reason": None,
    "human_review_required": False,
    "review_reason": None,
    "grounding_check_passed": True,
    "eval_passed": True
}

def test_valid_brief_passes():
    result = validate_output(MINIMAL_VALID_BRIEF)
    assert result.valid is True

def test_missing_required_field_fails():
    brief = dict(MINIMAL_VALID_BRIEF)
    del brief["confidence_level"]
    result = validate_output(brief)
    assert result.valid is False
    assert "confidence_level" in result.error

def test_critical_contradiction_sets_human_review():
    brief = dict(MINIMAL_VALID_BRIEF)
    brief["contradictions"] = [{
        "id": "c-001",
        "external_claim": "Users cannot complete DNS setup",
        "external_evidence": "domain verification failed. tried 4 times. gave up.",
        "internal_claim": "STOR-12 is marked shipped",
        "internal_evidence": "roadmap_snapshot: STOR-12 status: shipped",
        "severity": "critical",
        "implication": "Feature is broken for target segment.",
        "resolved": False
    }]
    result = validate_output(brief)
    assert result.human_review_required is True

def test_missing_operating_mode_fails():
    brief = dict(MINIMAL_VALID_BRIEF)
    del brief["operating_mode"]
    result = validate_output(brief)
    assert result.valid is False
    assert "operating_mode" in result.error

def test_missing_prior_context_applied_fails():
    brief = dict(MINIMAL_VALID_BRIEF)
    del brief["prior_context_applied"]
    result = validate_output(brief)
    assert result.valid is False
    assert "prior_context_applied" in result.error

def test_missing_validation_status_on_theme_fails():
    brief = dict(MINIMAL_VALID_BRIEF)
    brief["pain_themes"] = [
        {
            "theme": "DNS setup is too complex",
            "frequency": "high",
            "evidence": ["domain verification failed."],
            "confidence_score": 0.9,
            "signal_class_present": "both"
            # validation_status missing
        }
    ]
    result = validate_output(brief)
    assert result.valid is False

def test_invalid_validation_status_fails():
    brief = dict(MINIMAL_VALID_BRIEF)
    brief["pain_themes"] = [
        {
            "theme": "DNS setup is too complex",
            "frequency": "high",
            "evidence": ["domain verification failed."],
            "confidence_score": 0.9,
            "signal_class_present": "both",
            "validation_status": "confirmed"  # not a valid enum value
        }
    ]
    result = validate_output(brief)
    assert result.valid is False

def test_net_new_mode_with_assumptions_passes():
    brief = dict(MINIMAL_VALID_BRIEF)
    brief["operating_mode"] = "net_new"
    brief["assumptions"] = ["Users have no existing merchant identity", "Target market is SMBs < 10 employees"]
    result = validate_output(brief)
    assert result.valid is True

def test_grounding_failure_removes_unsupported_claims():
    brief = dict(MINIMAL_VALID_BRIEF)
    brief["pain_themes"] = [
        {
            "theme": "Theme A",
            "frequency": "high",
            "evidence": ["This text is in the original signals.", "This text was fabricated."],
            "confidence_score": 0.8,
            "signal_class_present": "attitudinal"
        }
    ]
    grounding_results = {
        "overall_passed": False,
        "unsupported_count": 1,
        "results": [
            {"field_path": "pain_themes[0].evidence[0]", "claim": "This text is in the original signals.", "verdict": "supported"},
            {"field_path": "pain_themes[0].evidence[1]", "claim": "This text was fabricated.", "verdict": "unsupported"}
        ]
    }
    updated_brief = apply_grounding_results(brief, grounding_results)
    assert "This text was fabricated." not in updated_brief["pain_themes"][0]["evidence"]
    assert "This text is in the original signals." in updated_brief["pain_themes"][0]["evidence"]
    assert updated_brief["grounding_check_passed"] is False
