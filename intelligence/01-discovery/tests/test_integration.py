# tests/test_integration.py
"""
Integration test using mocked Anthropic client.
Tests the full orchestration without real LLM calls.
"""
import json
import tempfile
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from discovery_loop import run


def _make_tool_use_response(tool_name: str, input_data: dict):
    block = MagicMock()
    block.type = "tool_use"
    block.input = input_data
    response = MagicMock()
    response.content = [block]
    return response


MOCK_THEMES = {
    "themes": [
        {
            "theme": "DNS setup is too complex for non-technical merchants",
            "evidence": ["domain verification failed. tried 4 times. gave up."],
            "confidence_score": 0.9,
            "signal_class_present": "behavioral"
        }
    ]
}

MOCK_CROSS_REF = {
    "pain_themes": [
        {
            "theme": "DNS setup is too complex for non-technical merchants",
            "frequency": "high",
            "evidence": ["domain verification failed. tried 4 times. gave up."],
            "confidence_score": 0.9,
            "signal_class_present": "behavioral"
        }
    ],
    "contradictions": [
        {
            "external_claim": "Merchants cannot complete domain setup",
            "external_evidence": "domain verification failed. tried 4 times. gave up.",
            "internal_claim": "STOR-12 is marked shipped on roadmap",
            "internal_evidence": "Product review 2026-04-01: STOR-12 (custom domain) marked shipped.",
            "severity": "critical",
            "implication": "Feature is shipped but broken for target segment."
        }
    ],
    "roadmap_gaps": [],
    "fast_follows": [
        {
            "roadmap_item_id": "STOR-12",
            "finding": "Domain setup has 34% error rate",
            "recommended_action": "Add guided DNS setup or subdomain fallback",
            "effort_signal": "M",
            "evidence": ["domain verification failed. tried 4 times. gave up."]
        }
    ],
    "low_hanging_fruit": [],
    "items_to_reconsider": [],
    "confidence_level": "high",
    "confidence_rationale": "12 external signals with behavioral + attitudinal mix.",
    "assumptions": []
}

MOCK_GROUNDING = {
    "overall_passed": True,
    "unsupported_count": 0,
    "results": [
        {"field_path": "pain_themes[0].evidence[0]", "claim": "domain verification failed. tried 4 times. gave up.", "verdict": "supported"},
        {"field_path": "contradictions[0].external_evidence", "claim": "domain verification failed. tried 4 times. gave up.", "verdict": "supported"},
        {"field_path": "contradictions[0].internal_evidence", "claim": "Product review 2026-04-01: STOR-12 (custom domain) marked shipped.", "verdict": "supported"},
    ]
}


def test_full_run_produces_valid_brief():
    call_count = {"n": 0}

    def mock_create(**kwargs):
        n = call_count["n"]
        call_count["n"] += 1
        if n < 5:  # first N calls are theme extraction (one per source type)
            return _make_tool_use_response("submit_themes", MOCK_THEMES)
        elif n == 5:
            return _make_tool_use_response("submit_cross_reference", MOCK_CROSS_REF)
        else:
            return _make_tool_use_response("submit_grounding_check", MOCK_GROUNDING)

    with tempfile.TemporaryDirectory() as tmpdir:
        with patch("discovery_loop.anthropic.Anthropic") as MockAnthropic:
            mock_client = MagicMock()
            mock_client.messages.create.side_effect = mock_create
            MockAnthropic.return_value = mock_client

            brief = run("inputs/sample_signal_bundle.json", output_dir=tmpdir)

    assert brief["schema_version"] == "discovery_brief_v2"
    assert brief["prompt_version"] == "discovery_loop_v1.2"
    assert brief["operating_mode"] == "existing_product"
    assert isinstance(brief["prior_context_applied"], list)
    assert brief["confidence_level"] == "high"
    assert len(brief["contradictions"]) == 1
    assert brief["contradictions"][0]["severity"] == "critical"
    assert brief["human_review_required"] is True
    assert brief["grounding_check_passed"] is True
    assert len(brief["pain_themes"]) >= 1
    assert brief["pain_themes"][0]["validation_status"] == "validated"
    assert isinstance(brief["assumptions"], list)


def test_sparse_signal_run_blocks_sections():
    def mock_create(**kwargs):
        tool_name = kwargs["tools"][0]["name"]
        if tool_name == "submit_themes":
            return _make_tool_use_response("submit_themes", {"themes": []})
        elif tool_name == "submit_cross_reference":
            return _make_tool_use_response("submit_cross_reference", {
                "pain_themes": [{"theme": "Domain setup is confusing", "frequency": "unknown", "evidence": ["domain verification failed. tried 4 times. gave up."], "confidence_score": 0.29, "signal_class_present": "behavioral"}],
                "contradictions": [], "roadmap_gaps": [], "fast_follows": [], "low_hanging_fruit": [], "items_to_reconsider": [],
                "confidence_level": "low", "confidence_rationale": "Insufficient signal count."
            })
        else:
            return _make_tool_use_response("submit_grounding_check", {"overall_passed": True, "unsupported_count": 0, "results": []})

    with tempfile.TemporaryDirectory() as tmpdir:
        with patch("discovery_loop.anthropic.Anthropic") as MockAnthropic:
            mock_client = MagicMock()
            mock_client.messages.create.side_effect = mock_create
            MockAnthropic.return_value = mock_client

            brief = run("eval_datasets/tc_003_sparse_signal.json", output_dir=tmpdir)

    # tc_003 has only 3 external signals → validation blocks fast_follows + items_to_reconsider
    assert "fast_follows" in brief["blocked_sections"]
    assert "items_to_reconsider" in brief["blocked_sections"]
    assert brief["fast_follows"] == []
    assert brief["items_to_reconsider"] == []
    assert brief["human_review_required"] is True
