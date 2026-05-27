import pytest
from validators.output_validator import validate

VALID_BRIEF = {
    "schema_version": "portfolio_brief_v1",
    "generated_at": "2026-05-11T12:00:00+00:00",
    "source_briefs": [
        {"session_id": "invoicing-001", "operating_mode": "net_new", "theme_count": 3, "gap_count": 2},
        {"session_id": "checkout-001", "operating_mode": "iteration", "theme_count": 2, "gap_count": 1},
    ],
    "pm_count": 2,
    "operating_mode_distribution": {"net_new": 1, "iteration": 1},
    "portfolio_themes": [
        {
            "theme_cluster": "Installment Payment Flexibility",
            "contributing_themes": [
                {"session_id": "invoicing-001", "theme_name": "Installment billing"},
                {"session_id": "checkout-001", "theme_name": "Flexible payment methods"},
            ],
            "signal_count_total": 12,
            "appears_in_count": 2,
        }
    ],
    "shared_roadmap_gaps": [
        {
            "gap_summary": "No installment payment support",
            "appears_in": ["invoicing-001", "checkout-001"],
            "platform_opportunity": True,
        }
    ],
    "strategic_patterns": [
        {
            "pattern": "Installment demand surfaces across two PM areas",
            "implication": "This is a platform-level capability, not a feature for one PM",
            "affected_areas": ["invoicing", "checkout"],
        },
        {
            "pattern": "Net-new capabilities dominate the portfolio",
            "implication": "Resource allocation should favor platform buildout over iteration",
            "affected_areas": ["invoicing", "storefront"],
        },
    ],
    "cross_pm_contradictions": [],
    "portfolio_recommendation": "Prioritize installment billing as a platform capability shared across invoicing and checkout.",
    "portfolio_confidence": "high",
    "human_review_required": False,
    "review_reason": None,
}


class TestSchemaValidation:
    def test_valid_brief_passes(self):
        assert validate(VALID_BRIEF) == []

    def test_missing_schema_version(self):
        bad = {k: v for k, v in VALID_BRIEF.items() if k != "schema_version"}
        errors = validate(bad)
        assert any("Schema validation failed" in e for e in errors)

    def test_wrong_schema_version_const(self):
        bad = {**VALID_BRIEF, "schema_version": "v2"}
        errors = validate(bad)
        assert any("Schema validation failed" in e for e in errors)

    def test_too_few_source_briefs(self):
        bad = {**VALID_BRIEF, "source_briefs": [VALID_BRIEF["source_briefs"][0]], "pm_count": 1}
        errors = validate(bad)
        assert any("Schema validation failed" in e for e in errors)

    def test_invalid_portfolio_confidence(self):
        bad = {**VALID_BRIEF, "portfolio_confidence": "maybe"}
        errors = validate(bad)
        assert any("Schema validation failed" in e for e in errors)

    def test_missing_portfolio_recommendation(self):
        bad = {k: v for k, v in VALID_BRIEF.items() if k != "portfolio_recommendation"}
        errors = validate(bad)
        assert any("Schema validation failed" in e for e in errors)

    def test_strategic_pattern_missing_implication(self):
        bad_pattern = {"pattern": "Something", "affected_areas": ["invoicing"]}
        bad = {**VALID_BRIEF, "strategic_patterns": [bad_pattern]}
        errors = validate(bad)
        assert any("Schema validation failed" in e for e in errors)

    def test_contradiction_missing_resolution_needed(self):
        bad_c = {
            "topic": "BNPL demand",
            "brief_a_session": "invoicing-001",
            "brief_b_session": "checkout-001",
            "brief_a_signal": "High demand",
            "brief_b_signal": "Low demand",
        }
        bad = {**VALID_BRIEF, "cross_pm_contradictions": [bad_c]}
        errors = validate(bad)
        assert any("Schema validation failed" in e for e in errors)


class TestWarnings:
    def test_unresolved_contradiction_warning(self):
        contradiction = {
            "topic": "BNPL demand",
            "brief_a_session": "invoicing-001",
            "brief_b_session": "checkout-001",
            "brief_a_signal": "High demand for BNPL",
            "brief_b_signal": "Low demand for BNPL",
            "resolution_needed": True,
        }
        brief = {**VALID_BRIEF, "cross_pm_contradictions": [contradiction]}
        warnings = validate(brief)
        assert any("Unresolved" in w for w in warnings)

    def test_resolved_contradiction_no_warning(self):
        contradiction = {
            "topic": "BNPL demand",
            "brief_a_session": "invoicing-001",
            "brief_b_session": "checkout-001",
            "brief_a_signal": "High demand",
            "brief_b_signal": "Low demand",
            "resolution_needed": False,
        }
        brief = {**VALID_BRIEF, "cross_pm_contradictions": [contradiction]}
        warnings = validate(brief)
        assert not any("Unresolved" in w for w in warnings)

    def test_thin_patterns_warning(self):
        brief = {**VALID_BRIEF, "strategic_patterns": [VALID_BRIEF["strategic_patterns"][0]]}
        warnings = validate(brief)
        assert any("Fewer than 2" in w for w in warnings)

    def test_low_confidence_warning(self):
        brief = {**VALID_BRIEF, "portfolio_confidence": "low"}
        warnings = validate(brief)
        assert any("Low portfolio confidence" in w for w in warnings)

    def test_clean_brief_no_warnings(self):
        assert validate(VALID_BRIEF) == []


VALID_V2_BRIEF = {
    "schema_version": "portfolio_brief_v2",
    "generated_at": "2026-05-14T10:00:00Z",
    "source_briefs": [
        {"session_id": "a", "operating_mode": "existing_product", "theme_count": 3, "gap_count": 2},
        {"session_id": "b", "operating_mode": "existing_product", "theme_count": 4, "gap_count": 3},
    ],
    "team_count": 2,
    "human_review_required": True,
    "review_reason": "High-severity strategic drift detected.",
    "organizational_hypotheses": [
        {"statement": "Feature activation predicts retention.", "source_teams": ["SMB Growth"], "reinforcement_count": 3}
    ],
    "reinforcing_evidence": [
        {"claim": "Activation rate up 23%.", "sources": ["a"]}
    ],
    "contradictory_evidence": [
        {"claim": "GMV capture declining.", "sources": ["b"], "why_invisible": "Metric owned by Finance, not Product."}
    ],
    "hidden_operational_drivers": [
        {
            "driver": "Operational workflow dependency.",
            "evidence": "Reconciliation workflows predict retained GMV.",
            "why_missed": "Signal lives in Platform Engineering logs outside product analytics.",
        }
    ],
    "local_optimization_patterns": [
        {
            "team": "SMB Growth",
            "local_logic": "Activation metrics are green.",
            "portfolio_consequence": "Optimizing for pre-churn behavior.",
        }
    ],
    "strategic_drift_assessment": {
        "severity": "high",
        "summary": "The org is scaling activation while GMV dependency weakens.",
        "drift_vector": "Confidence growing while economic dependency weakens.",
        "confidence_basis": ["Finance shows 22% GMV volume decline.", "Research shows engagement may signal evaluation."],
    },
    "leadership_consequences": ["$300K+ cohort will show revenue decline in 2-3 quarters."],
    "recommended_interventions": [
        {
            "action": "Add GMV capture rate to merchant health model.",
            "rationale": "Current model misses economic dependency.",
            "urgency": "immediate",
        }
    ],
    "portfolio_confidence": "high",
}


class TestMeridianV2Schema:
    def test_valid_v2_brief_passes(self):
        assert validate(VALID_V2_BRIEF) == []

    def test_v2_high_drift_triggers_warning(self):
        brief = {**VALID_V2_BRIEF, "human_review_required": False, "review_reason": None}
        warnings = validate(brief)
        assert any("High-severity strategic drift" in w for w in warnings)

    def test_v2_empty_beliefs_triggers_warning(self):
        brief = {**VALID_V2_BRIEF, "organizational_hypotheses": []}
        warnings = validate(brief)
        assert any("organizational beliefs" in w for w in warnings)

    def test_v2_empty_contradictions_triggers_warning(self):
        brief = {**VALID_V2_BRIEF, "contradictory_evidence": []}
        warnings = validate(brief)
        assert any("contradictory evidence" in w.lower() for w in warnings)

    def test_v2_missing_required_field_fails(self):
        bad = {k: v for k, v in VALID_V2_BRIEF.items() if k != "leadership_consequences"}
        errors = validate(bad)
        assert any("Schema validation failed" in e for e in errors)

    def test_v2_invalid_severity_fails(self):
        bad_drift = {**VALID_V2_BRIEF["strategic_drift_assessment"], "severity": "critical"}
        bad = {**VALID_V2_BRIEF, "strategic_drift_assessment": bad_drift}
        errors = validate(bad)
        assert any("Schema validation failed" in e for e in errors)

    def test_unknown_schema_version_fails(self):
        bad = {**VALID_V2_BRIEF, "schema_version": "portfolio_brief_v99"}
        errors = validate(bad)
        assert any("Schema validation failed" in e for e in errors)
