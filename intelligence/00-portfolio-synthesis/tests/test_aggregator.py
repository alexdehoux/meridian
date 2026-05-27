import pytest
from processors.aggregator import (
    build_llm_context,
    build_meridian_context,
    cluster_themes,
    extract_brief_summary,
    find_shared_gaps,
    operating_mode_distribution,
)

BRIEF_INVOICING = {
    "session_id": "invoicing-001",
    "operating_mode": "net_new",
    "pain_themes": [
        {
            "theme": "Merchants need installment payment options",
            "frequency": "high",
            "summary": "Merchants want flexible payment schedules",
            "validation_status": "validated",
        },
        {
            "theme": "Invoice automation failures are escalating",
            "frequency": "medium",
            "summary": "Silent failures are causing merchant churn",
            "validation_status": "partial",
        },
    ],
    "roadmap_gaps": [
        {"description": "No installment billing support for invoices", "evidence_strength": "strong"},
        {"description": "No recurring invoice retry logic", "evidence_strength": "medium"},
    ],
    "contradictions": [],
}

BRIEF_CHECKOUT = {
    "session_id": "checkout-001",
    "operating_mode": "iteration",
    "pain_themes": [
        {
            "theme": "Shoppers want flexible installment payment methods",
            "frequency": "high",
            "summary": "BNPL and installment options are expected",
            "validation_status": "validated",
        },
        {
            "theme": "Checkout flow has too many steps",
            "frequency": "medium",
            "summary": "Drop-off at payment step is high",
            "validation_status": "partial",
        },
    ],
    "roadmap_gaps": [
        {"description": "No installment or BNPL support at checkout", "evidence_strength": "strong"},
        {"description": "Too many checkout steps causing abandonment", "evidence_strength": "medium"},
    ],
    "contradictions": [],
}

BRIEF_STOREFRONT = {
    "session_id": "storefront-001",
    "operating_mode": "net_new",
    "pain_themes": [
        {
            "theme": "Merchants cannot customize storefront branding",
            "frequency": "high",
            "summary": "Brand customization is a top request",
            "validation_status": "validated",
        },
    ],
    "roadmap_gaps": [
        {"description": "No storefront theme customization", "evidence_strength": "strong"},
    ],
    "contradictions": [],
}


class TestExtractBriefSummary:
    def test_extracts_session_id(self):
        s = extract_brief_summary(BRIEF_INVOICING)
        assert s["session_id"] == "invoicing-001"

    def test_extracts_operating_mode(self):
        s = extract_brief_summary(BRIEF_INVOICING)
        assert s["operating_mode"] == "net_new"

    def test_counts_themes(self):
        s = extract_brief_summary(BRIEF_INVOICING)
        assert s["theme_count"] == 2

    def test_counts_gaps(self):
        s = extract_brief_summary(BRIEF_INVOICING)
        assert s["gap_count"] == 2

    def test_includes_raw_themes(self):
        s = extract_brief_summary(BRIEF_INVOICING)
        assert len(s["themes"]) == 2

    def test_includes_raw_gaps(self):
        s = extract_brief_summary(BRIEF_INVOICING)
        assert len(s["gaps"]) == 2


class TestClusterThemes:
    def test_clusters_related_themes_across_briefs(self):
        summaries = [
            extract_brief_summary(BRIEF_INVOICING),
            extract_brief_summary(BRIEF_CHECKOUT),
        ]
        clusters = cluster_themes(summaries)
        assert len(clusters) >= 1
        # installment payment theme should appear in both
        installment_clusters = [c for c in clusters if "installment" in c["theme_cluster"].lower()]
        assert len(installment_clusters) >= 1

    def test_cluster_has_required_fields(self):
        summaries = [
            extract_brief_summary(BRIEF_INVOICING),
            extract_brief_summary(BRIEF_CHECKOUT),
        ]
        clusters = cluster_themes(summaries)
        assert len(clusters) > 0
        for c in clusters:
            assert "theme_cluster" in c
            assert "contributing_themes" in c
            assert "signal_count_total" in c
            assert "appears_in_count" in c

    def test_cluster_appears_in_count(self):
        summaries = [
            extract_brief_summary(BRIEF_INVOICING),
            extract_brief_summary(BRIEF_CHECKOUT),
        ]
        clusters = cluster_themes(summaries)
        for c in clusters:
            assert c["appears_in_count"] >= 2

    def test_no_cross_cluster_for_unrelated_themes(self):
        summaries = [
            extract_brief_summary(BRIEF_INVOICING),
            extract_brief_summary(BRIEF_STOREFRONT),
        ]
        clusters = cluster_themes(summaries)
        # storefront branding and invoice automation are unrelated — no cluster expected
        assert len(clusters) == 0

    def test_signal_count_aggregated(self):
        summaries = [
            extract_brief_summary(BRIEF_INVOICING),
            extract_brief_summary(BRIEF_CHECKOUT),
        ]
        clusters = cluster_themes(summaries)
        for c in clusters:
            assert c["signal_count_total"] >= 0


class TestFindSharedGaps:
    def test_finds_shared_installment_gap(self):
        summaries = [
            extract_brief_summary(BRIEF_INVOICING),
            extract_brief_summary(BRIEF_CHECKOUT),
        ]
        shared = find_shared_gaps(summaries)
        assert len(shared) >= 1
        assert any("installment" in g["gap_summary"].lower() for g in shared)

    def test_shared_gap_has_required_fields(self):
        summaries = [
            extract_brief_summary(BRIEF_INVOICING),
            extract_brief_summary(BRIEF_CHECKOUT),
        ]
        shared = find_shared_gaps(summaries)
        for g in shared:
            assert "gap_summary" in g
            assert "appears_in" in g
            assert "platform_opportunity" in g

    def test_platform_opportunity_true_for_multi_pm(self):
        summaries = [
            extract_brief_summary(BRIEF_INVOICING),
            extract_brief_summary(BRIEF_CHECKOUT),
        ]
        shared = find_shared_gaps(summaries)
        for g in shared:
            assert g["platform_opportunity"] is True

    def test_no_shared_gaps_for_unrelated_briefs(self):
        summaries = [
            extract_brief_summary(BRIEF_INVOICING),
            extract_brief_summary(BRIEF_STOREFRONT),
        ]
        shared = find_shared_gaps(summaries)
        assert len(shared) == 0


class TestOperatingModeDistribution:
    def test_counts_modes(self):
        summaries = [
            extract_brief_summary(BRIEF_INVOICING),
            extract_brief_summary(BRIEF_CHECKOUT),
            extract_brief_summary(BRIEF_STOREFRONT),
        ]
        dist = operating_mode_distribution(summaries)
        assert dist["net_new"] == 2
        assert dist["iteration"] == 1

    def test_single_mode(self):
        summaries = [
            extract_brief_summary(BRIEF_INVOICING),
            extract_brief_summary(BRIEF_STOREFRONT),
        ]
        dist = operating_mode_distribution(summaries)
        assert dist["net_new"] == 2


class TestBuildLlmContext:
    def test_context_includes_session_ids(self):
        summaries = [
            extract_brief_summary(BRIEF_INVOICING),
            extract_brief_summary(BRIEF_CHECKOUT),
        ]
        clusters = cluster_themes(summaries)
        shared = find_shared_gaps(summaries)
        ctx = build_llm_context(summaries, clusters, shared)
        assert "invoicing-001" in ctx
        assert "checkout-001" in ctx

    def test_context_includes_portfolio_size(self):
        summaries = [extract_brief_summary(BRIEF_INVOICING), extract_brief_summary(BRIEF_CHECKOUT)]
        ctx = build_llm_context(summaries, [], [])
        assert "2 PM areas" in ctx

    def test_context_includes_themes(self):
        summaries = [extract_brief_summary(BRIEF_INVOICING), extract_brief_summary(BRIEF_CHECKOUT)]
        ctx = build_llm_context(summaries, [], [])
        assert "installment" in ctx.lower()

    def test_context_includes_shared_gaps_section(self):
        summaries = [extract_brief_summary(BRIEF_INVOICING), extract_brief_summary(BRIEF_CHECKOUT)]
        shared = find_shared_gaps(summaries)
        ctx = build_llm_context(summaries, [], shared)
        assert "SHARED ROADMAP GAPS" in ctx


MERIDIAN_SUMMARY_A = {
    "session_id": "meridian-smb-001",
    "operating_mode": "existing_product",
    "theme_count": 2,
    "gap_count": 1,
    "themes": [
        {
            "theme": "Activation rate up but GMV concentration declining",
            "frequency": "high",
            "evidence": ["Activation +23% QoQ.", "API call volume flat for $200K+ GMV merchants."],
            "validation_status": "validated",
        }
    ],
    "gaps": [{"description": "No GMV capture rate in health model"}],
    "_brief_contradictions": [
        {
            "external_claim": "API call volume flat despite activation growth.",
            "internal_claim": "Activation is working; depth will follow.",
            "severity": "critical",
            "implication": "Depth metrics may not follow breadth activation.",
        }
    ],
}

MERIDIAN_SUMMARY_B = {
    "session_id": "meridian-midmkt-001",
    "operating_mode": "existing_product",
    "theme_count": 1,
    "gap_count": 1,
    "themes": [
        {
            "theme": "GMV capture declining while logo retention stable",
            "frequency": "high",
            "evidence": ["GMV capture down 71%→49%.", "84% logo retention."],
            "validation_status": "validated",
        }
    ],
    "gaps": [{"description": "No roadmap item for GMV capture rate monitoring"}],
    "_brief_contradictions": [],
}

MERIDIAN_BUNDLES = {
    "meridian-smb-001": {
        "source_team": "SMB Growth",
        "organizational_assumptions": ["Activation breadth predicts long-term retention."],
        "local_interpretation": "Data continues supporting the activation theory.",
        "confidence_language": ["Outperforming expectations", "No material concerns"],
        "emerging_observations": ["High feature breadth correlates with 30-day retention."],
        "operational_signals": ["Dashboard setup", "Invoice configuration"],
    },
    "meridian-midmkt-001": {
        "source_team": "Mid-Market Expansion",
        "organizational_assumptions": ["Routing variability is expected seasonal diversification."],
        "local_interpretation": "Routing decline is normal merchant behavior.",
        "confidence_language": ["Stable retention", "Continue monitoring"],
        "emerging_observations": [],
        "operational_signals": ["Active accounts", "Recurring invoices"],
    },
}


class TestBuildMeridianContext:
    def test_context_includes_team_perspectives(self):
        ctx = build_meridian_context([MERIDIAN_SUMMARY_A, MERIDIAN_SUMMARY_B], MERIDIAN_BUNDLES)
        assert "TEAM PERSPECTIVES" in ctx

    def test_context_includes_synthesis_directive(self):
        ctx = build_meridian_context([MERIDIAN_SUMMARY_A, MERIDIAN_SUMMARY_B], MERIDIAN_BUNDLES)
        assert "SYNTHESIS DIRECTIVE" in ctx

    def test_context_uses_source_team_name(self):
        ctx = build_meridian_context([MERIDIAN_SUMMARY_A, MERIDIAN_SUMMARY_B], MERIDIAN_BUNDLES)
        assert "SMB Growth" in ctx
        assert "Mid-Market Expansion" in ctx

    def test_context_falls_back_to_session_id_when_no_bundle(self):
        ctx = build_meridian_context([MERIDIAN_SUMMARY_A, MERIDIAN_SUMMARY_B], bundles=None)
        assert "meridian-smb-001" in ctx
        assert "meridian-midmkt-001" in ctx

    def test_context_includes_organizational_assumptions(self):
        ctx = build_meridian_context([MERIDIAN_SUMMARY_A], MERIDIAN_BUNDLES)
        assert "Activation breadth predicts long-term retention." in ctx

    def test_context_includes_contradictions(self):
        ctx = build_meridian_context([MERIDIAN_SUMMARY_A], MERIDIAN_BUNDLES)
        assert "API call volume flat despite activation growth." in ctx
        assert "Activation is working; depth will follow." in ctx

    def test_context_handles_empty_contradictions(self):
        ctx = build_meridian_context([MERIDIAN_SUMMARY_B], MERIDIAN_BUNDLES)
        assert "Internal evidence tensions (0)" in ctx

    def test_context_handles_none_bundles(self):
        ctx = build_meridian_context([MERIDIAN_SUMMARY_A, MERIDIAN_SUMMARY_B], bundles=None)
        assert ctx  # non-empty result, no exception raised
