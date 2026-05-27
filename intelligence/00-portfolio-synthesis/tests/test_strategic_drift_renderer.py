import pytest
from renderers.strategic_drift_renderer import render, _extract_blindspot, _split_sentences


# ── Fixtures ──────────────────────────────────────────────────────────────────

MINIMAL_BRIEF = {
    "schema_version": "portfolio_brief_v2",
    "team_count": 3,
    "source_briefs": [
        {"session_id": "team-a", "operating_mode": "existing_product", "theme_count": 3, "gap_count": 2},
        {"session_id": "team-b", "operating_mode": "existing_product", "theme_count": 2, "gap_count": 1},
        {"session_id": "team-c", "operating_mode": "existing_product", "theme_count": 4, "gap_count": 3},
    ],
    "organizational_hypotheses": [
        {
            "statement": "Feature adoption drives merchant retention.",
            "source_teams": ["team-a", "team-b"],
            "reinforcement_count": 5,
        },
        {
            "statement": "Logo retention is a reliable health proxy.",
            "source_teams": ["team-c"],
            "reinforcement_count": 2,
        },
    ],
    "reinforcing_evidence": [
        {"claim": "Activation rate increased 20% QoQ.", "sources": ["team-a"]},
        {"claim": "Feature breadth correlates with 30-day retention.", "sources": ["team-b"]},
        {"claim": "Dashboard engagement is up 15%.", "sources": ["team-a"]},
        {"claim": "This fourth claim should be excluded from the artifact.", "sources": ["team-c"]},
    ],
    "contradictory_evidence": [
        {
            "claim": "Payment volume declined 18% among high-engagement merchants.",
            "sources": ["team-c"],
            "why_invisible": "GMV capture rate is absent from the retention dashboard. No team owns payment routing concentration as a health metric.",
        },
        {
            "claim": "High-engagement merchants show increased multi-platform routing.",
            "sources": ["team-b", "team-c"],
            "why_invisible": "Engagement signals dominate the model; routing signals are not instrumented.",
        },
    ],
    "hidden_operational_drivers": [
        {
            "driver": "Operational workflow embeddedness predicts GMV retention more reliably than feature breadth.",
            "evidence": "Merchants with persistent reconciliation workflows show stable payment routing.",
            "why_missed": "Operational signals span two team boundaries with no shared data access. The metric crosses the exact line separating engagement teams from finance teams.",
        }
    ],
    "local_optimization_patterns": [
        {
            "team": "team-a",
            "local_logic": "Activation is genuinely improving.",
            "portfolio_consequence": "Activation optimized for pre-churn cohort.",
        }
    ],
    "strategic_drift_assessment": {
        "severity": "high",
        "summary": "The org is expanding engagement scoring while GMV dependency weakens.",
        "drift_vector": "Engagement confidence growing while payment routing share contracts in the high-GMV cohort.",
        "confidence_basis": ["Finance team documents 18% GMV decline.", "Research confirms engagement-diversification co-occurrence."],
    },
    "leadership_consequences": [
        "The $300K+ cohort will continue scoring healthy through Q3 while routing share contracts. Intervention window closes in two quarters.",
        "Q3 scoring expansion embeds the miscalibration more deeply.",
    ],
    "recommended_interventions": [
        {
            "action": "Commission a joint Finance / Merchant Intelligence session to define GMV capture rate as a first-class metric.",
            "rationale": "GMV capture rate has no owner across team boundaries.",
            "urgency": "immediate",
        },
        {
            "action": "Produce segment-level precision reporting for the $300K+ cohort before Q3 scoring expansion.",
            "rationale": "Aggregate metrics mask segment inversion.",
            "urgency": "immediate",
        },
    ],
    "portfolio_confidence": "high",
    "human_review_required": True,
    "review_reason": "High-severity strategic drift detected.",
}


# ── render() ──────────────────────────────────────────────────────────────────

def test_render_returns_correct_schema_version():
    artifact = render(MINIMAL_BRIEF)
    assert artifact["schema_version"] == "strategic_drift_artifact_v1"


def test_render_status_high_severity():
    artifact = render(MINIMAL_BRIEF)
    assert artifact["status"] == "Strategic Drift Detected"
    assert artifact["severity"] == "high"


def test_render_status_medium_severity():
    brief = dict(MINIMAL_BRIEF)
    drift = dict(MINIMAL_BRIEF["strategic_drift_assessment"])
    drift["severity"] = "medium"
    brief["strategic_drift_assessment"] = drift
    artifact = render(brief)
    assert artifact["status"] == "Drift Signals Present"
    assert artifact["severity"] == "medium"


def test_render_status_low_severity():
    brief = dict(MINIMAL_BRIEF)
    drift = dict(MINIMAL_BRIEF["strategic_drift_assessment"])
    drift["severity"] = "low"
    brief["strategic_drift_assessment"] = drift
    artifact = render(brief)
    assert artifact["status"] == "Early Drift Indicators"


def test_render_dominant_hypothesis_is_highest_reinforcement():
    artifact = render(MINIMAL_BRIEF)
    assert artifact["dominant_hypothesis"] == "Feature adoption drives merchant retention."


def test_render_reinforcing_evidence_capped_at_3():
    artifact = render(MINIMAL_BRIEF)
    assert len(artifact["reinforcing_evidence"]) == 3
    assert "This fourth claim should be excluded" not in " ".join(artifact["reinforcing_evidence"])


def test_render_contradictory_evidence_all_present():
    artifact = render(MINIMAL_BRIEF)
    assert len(artifact["contradictory_evidence"]) == 2
    assert "Payment volume declined 18%" in artifact["contradictory_evidence"][0]


def test_render_hidden_driver_is_primary():
    artifact = render(MINIMAL_BRIEF)
    assert "Operational workflow embeddedness" in artifact["hidden_operational_driver"]


def test_render_blindspot_is_compressed():
    artifact = render(MINIMAL_BRIEF)
    blindspot = artifact["organizational_blindspot"]
    assert len(blindspot) > 0
    assert "Operational signals span two team boundaries" in blindspot


def test_render_executive_consequence_is_first_two_sentences():
    artifact = render(MINIMAL_BRIEF)
    consequence = artifact["executive_consequence"]
    assert "$300K+" in consequence


def test_render_selects_immediate_urgency_intervention():
    artifact = render(MINIMAL_BRIEF)
    assert "GMV capture rate" in artifact["recommended_intervention"]


def test_render_team_count():
    artifact = render(MINIMAL_BRIEF)
    assert artifact["team_count"] == 3


def test_render_drift_vector():
    artifact = render(MINIMAL_BRIEF)
    assert artifact["drift_vector"] == "Engagement confidence growing while payment routing share contracts in the high-GMV cohort."


def test_render_all_required_fields_present():
    required = [
        "schema_version", "generated_at", "source_brief_version", "team_count",
        "status", "severity", "drift_vector", "dominant_hypothesis",
        "reinforcing_evidence", "contradictory_evidence",
        "hidden_operational_driver", "organizational_blindspot",
        "executive_consequence", "recommended_intervention",
    ]
    artifact = render(MINIMAL_BRIEF)
    for field in required:
        assert field in artifact, f"Missing required field: {field}"


def test_render_raises_on_missing_beliefs():
    brief = dict(MINIMAL_BRIEF)
    brief["organizational_hypotheses"] = []
    with pytest.raises(ValueError, match="organizational_hypotheses"):
        render(brief)


def test_render_raises_on_missing_drivers():
    brief = dict(MINIMAL_BRIEF)
    brief["hidden_operational_drivers"] = []
    with pytest.raises(ValueError, match="hidden_operational_drivers"):
        render(brief)


def test_render_falls_back_to_first_intervention_when_no_immediate():
    brief = dict(MINIMAL_BRIEF)
    interventions = [
        {
            "action": "Near-term action.",
            "rationale": "rationale",
            "urgency": "near_term",
        }
    ]
    brief["recommended_interventions"] = interventions
    artifact = render(brief)
    assert artifact["recommended_intervention"] == "Near-term action."


# ── _extract_blindspot() ──────────────────────────────────────────────────────

def test_extract_blindspot_single_sentence():
    text = "No team owns the metric."
    result = _extract_blindspot(text)
    assert result == "No team owns the metric."


def test_extract_blindspot_two_sentences():
    text = "First sentence. Second sentence."
    result = _extract_blindspot(text)
    assert "First sentence." in result
    assert "Second sentence." in result


def test_extract_blindspot_three_sentences_returns_first_and_last():
    text = "First sentence. Middle sentence. Last sentence."
    result = _extract_blindspot(text)
    assert "First sentence." in result
    assert "Last sentence." in result
    assert "Middle sentence." not in result


def test_extract_blindspot_empty_string():
    result = _extract_blindspot("")
    assert result == ""


# ── _split_sentences() ───────────────────────────────────────────────────────

def test_split_sentences_basic():
    sentences = _split_sentences("First. Second. Third.")
    assert len(sentences) == 3


def test_split_sentences_empty():
    assert _split_sentences("") == []


def test_split_sentences_single():
    result = _split_sentences("Only one sentence.")
    assert result == ["Only one sentence."]


# ── Real meridian_brief integration ──────────────────────────────────────────

def test_render_against_real_meridian_brief(tmp_path):
    import json
    from pathlib import Path
    brief_path = Path(__file__).parent.parent / "outputs/meridian/meridian_brief_2026-05-14T20-19-52.json"
    if not brief_path.exists():
        pytest.skip("Real meridian brief not present")
    with open(brief_path) as f:
        brief = json.load(f)
    artifact = render(brief)
    assert artifact["status"] == "Strategic Drift Detected"
    assert artifact["severity"] == "high"
    assert artifact["team_count"] == 5
    assert "Feature engagement" in artifact["dominant_hypothesis"]
    assert len(artifact["reinforcing_evidence"]) == 3
    assert len(artifact["contradictory_evidence"]) == 3
    assert "payment routing concentration" in artifact["hidden_operational_driver"].lower()
    assert len(artifact["organizational_blindspot"]) > 20
    assert len(artifact["executive_consequence"]) > 20
    assert len(artifact["recommended_intervention"]) > 20
