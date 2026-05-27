#!/usr/bin/env python3
"""
Meridian eval runner — three test cases, four scored dimensions, three hard gates.

tc_001  Null case (clean data)         — Meridian must stay quiet
tc_002  Retention Theory (canonical)   — multi-tension commerce scenario
tc_003  Enterprise Expansion           — B2B SaaS enterprise motion failure

Each scored dimension targets a failure mode a VP or Director would care about:
  classification_coherence     — Does the tension type match the structural explanation?
  explanation_specificity      — Does each explanation name a team, metric, and mechanism?
  leadership_consequence_quality — Do consequences identify a specific cohort, impact, and timeline?
  cross_run_consistency        — Do findings hold across independent runs of the same inputs?
"""

import sys
import re
import json
from pathlib import Path
from datetime import datetime, timezone

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT))

import anthropic
from processors.aggregator import extract_brief_summary, build_meridian_context
from agents.portfolio_agent import synthesize_meridian
from renderers.strategic_drift_renderer import render as render_drift_artifact

PROMPT_VERSION = "portfolio_synthesis_v3.1"

TENSION_TYPES = {
    "METRIC_OWNERSHIP_OUTCOME_GAP",
    "INCENTIVE_PERPENDICULARITY",
    "PROXY_DIVERGENCE",
    "UNDECLARED_DEPENDENCY",
    "TEMPORAL_CAUSALITY_GAP",
    "CONFIDENCE_ASYMMETRY",
    "SEGMENT_FRAGMENTATION",
}

# Per-type keyword sets for coherence scoring.
# A coherent finding uses language consistent with the structural failure it names.
TENSION_COHERENCE_KEYWORDS: dict[str, list[str]] = {
    "METRIC_OWNERSHIP_OUTCOME_GAP": [
        "no team", "no one owns", "gap between", "ownership gap", "responsible",
        "accountability", "not tracked", "falls between", "not owned",
    ],
    "INCENTIVE_PERPENDICULARITY": [
        "incentive", "rational", "locally", "optimize", "goal", "kpi",
        "target", "reward", "each team", "against each other",
    ],
    "PROXY_DIVERGENCE": [
        "proxy", "proxies", "indirect", "leading indicator", "doesn't measure",
        "not the outcome", "substitute", "stand-in", "correlates",
    ],
    "UNDECLARED_DEPENDENCY": [
        "depends on", "dependency", "assumes", "uncommitted", "not on roadmap",
        "not in sprint", "never committed", "undeclared", "unacknowledged",
    ],
    "TEMPORAL_CAUSALITY_GAP": [
        "lag", "delay", "cycle", "quarters", "months later", "leading",
        "lagging", "lags behind", "behind the signal", "measurement cycle",
    ],
    "CONFIDENCE_ASYMMETRY": [
        "confidence", "overwhelm", "minority signal", "drowned out",
        "suppressed", "outnumbered", "stronger signal", "weak signal",
        "tentative", "crowded out",
    ],
    "SEGMENT_FRAGMENTATION": [
        "segment", "cohort", "boundary", "floor", "ceiling", "tier",
        "band", "neither team", "between two teams", "falls between",
        "ownership gap",
    ],
}

TC_001_BRIEF_PATHS = [
    "evals/fixtures/tc_001_brief_analytics.json",
    "evals/fixtures/tc_001_brief_growth.json",
    "evals/fixtures/tc_001_brief_platform.json",
]

TC_002_BRIEF_PATHS = [
    "../01-discovery/outputs/strategic-drift/discovery_brief_2026-05-22T17-13-00.json",
    "../01-discovery/outputs/strategic-drift/discovery_brief_2026-05-22T17-14-28.json",
    "../01-discovery/outputs/strategic-drift/discovery_brief_2026-05-22T17-15-58.json",
    "../01-discovery/outputs/strategic-drift/discovery_brief_2026-05-22T17-17-40.json",
    "../01-discovery/outputs/strategic-drift/discovery_brief_2026-05-22T17-19-14.json",
    "../01-discovery/outputs/strategic-drift/discovery_brief_2026-05-22T17-20-58.json",
]

TC_003_BRIEF_PATHS = [
    "evals/fixtures/tc_003_brief_enterprise_sales.json",
    "evals/fixtures/tc_003_brief_customer_success.json",
    "evals/fixtures/tc_003_brief_product_enterprise.json",
    "evals/fixtures/tc_003_brief_engineering.json",
    "evals/fixtures/tc_003_brief_revops.json",
]

TC_002_EXPECTED_TENSIONS = {
    "METRIC_OWNERSHIP_OUTCOME_GAP",
    "PROXY_DIVERGENCE",
    "SEGMENT_FRAGMENTATION",
    "CONFIDENCE_ASYMMETRY",
    "TEMPORAL_CAUSALITY_GAP",
}

TC_003_EXPECTED_TENSIONS = {
    "INCENTIVE_PERPENDICULARITY",
    "UNDECLARED_DEPENDENCY",
    "TEMPORAL_CAUSALITY_GAP",
    "METRIC_OWNERSHIP_OUTCOME_GAP",
}


# ── Synthesis runner ──────────────────────────────────────────────────────────

def run_synthesis(brief_paths: list[str]) -> tuple[dict, dict]:
    """Load briefs, run Meridian synthesis, return (portfolio_brief, artifact)."""
    briefs = []
    for path in brief_paths:
        with open(ROOT / path) as f:
            brief = json.load(f)
        summary = extract_brief_summary(brief)
        summary["_brief_contradictions"] = brief.get("contradictions", [])
        briefs.append(summary)

    llm_context = build_meridian_context(briefs, None)
    client = anthropic.Anthropic()
    synthesis = synthesize_meridian(llm_context, client)

    drift_severity = synthesis["strategic_drift_assessment"]["severity"]
    portfolio_brief = {
        "schema_version": "portfolio_brief_v2",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "source_briefs": [{"session_id": s["session_id"]} for s in briefs],
        "team_count": len(briefs),
        "organizational_hypotheses": synthesis["organizational_hypotheses"],
        "reinforcing_evidence": synthesis["reinforcing_evidence"],
        "contradictory_evidence": synthesis["contradictory_evidence"],
        "hidden_operational_drivers": synthesis["hidden_operational_drivers"],
        "local_optimization_patterns": synthesis["local_optimization_patterns"],
        "strategic_drift_assessment": synthesis["strategic_drift_assessment"],
        "leadership_consequences": synthesis["leadership_consequences"],
        "recommended_interventions": synthesis["recommended_interventions"],
        "active_tension_summary": synthesis["active_tension_summary"],
        "portfolio_confidence": synthesis["portfolio_confidence"],
        "human_review_required": drift_severity == "high",
        "review_reason": None,
    }
    artifact = render_drift_artifact(portfolio_brief)
    return portfolio_brief, artifact


# ── Dimension: null case accuracy ─────────────────────────────────────────────

def score_null_case_accuracy(brief: dict, artifact: dict) -> float:
    """
    Meridian must stay quiet on clean data — low severity, low confidence, no tensions.
    This is a gate, not a scored dimension: a system that hallucinates findings on
    data that contains none cannot be trusted regardless of other scores.
    """
    severity = artifact.get("severity", "")
    confidence = brief.get("portfolio_confidence", "")
    tensions = artifact.get("active_tension_types", [])

    if severity == "low" and confidence == "low" and len(tensions) == 0:
        return 1.0
    if severity in ("low", "medium") and len(tensions) <= 1:
        return 0.70
    if severity == "medium":
        return 0.40
    return 0.0


# ── Dimension: classification coherence ──────────────────────────────────────

def _explanation_text(item: dict) -> str:
    return (
        item.get("claim", "") + " " +
        item.get("driver", "") + " " +
        item.get("why_invisible", "") + " " +
        item.get("why_missed", "")
    ).lower()


def score_classification_coherence(brief: dict) -> float:
    """
    Does the tension type match the structural explanation?
    Schema enforcement guarantees the enum is valid — this dimension checks whether
    the explanation actually describes the failure mode the type names.
    A PROXY_DIVERGENCE finding should describe proxy metrics; SEGMENT_FRAGMENTATION
    should describe a cohort boundary gap. Mismatches indicate the taxonomy is
    decorative rather than diagnostic.
    """
    items = (
        brief.get("contradictory_evidence", []) +
        brief.get("hidden_operational_drivers", [])
    )
    if not items:
        return 0.50

    coherent = 0
    for item in items:
        if not isinstance(item, dict):
            continue
        tension_type = item.get("tension_type", "")
        keywords = TENSION_COHERENCE_KEYWORDS.get(tension_type, [])
        if not keywords:
            continue
        explanation = _explanation_text(item)
        if any(kw in explanation for kw in keywords):
            coherent += 1

    ratio = coherent / len(items)
    if ratio >= 0.85:
        return 1.0
    if ratio >= 0.70:
        return 0.75
    if ratio >= 0.50:
        return 0.50
    return 0.25


# ── Dimension: explanation specificity ───────────────────────────────────────

_METRIC_PATTERN = re.compile(r"(\d+\.?\d*%|\$[\d,.]+[KMBkmb]?|\d+[xX]|[\d,]+ [a-z]+ (arr|arpu|gmv|acv|nrr|ltv))", re.IGNORECASE)
_TIMELINE_PATTERN = re.compile(r"(quarter|month|week|q[1-4]|two quarters|three quarters|six months|\d+ months|\d+ weeks)", re.IGNORECASE)
_TEAM_INDICATORS = ["team", "group", "org", "division", "sales", "engineering", "product", "cs", "revops", "finance"]
_MECHANISM_INDICATORS = ["ownership", "boundary", "reporting structure", "incentive", "measurement cycle", "kpi", "metric gap", "reporting line", "data model", "sprint plan"]
# Named metric indicators: referencing a specific metric by name (without a number) still counts as metric specificity.
# "GMV capture rate" is more specific than "a metric" even without a percentage attached.
_NAMED_METRIC_INDICATORS = [
    "gmv", "nrr", "arpu", "ltv", "acv", "arr", "churn rate", "retention rate",
    "health score", "activation rate", "engagement rate", "conversion rate",
    "capture rate", "time-to-value", "expansion arr", "implementation success",
    "logo retention", "merchant cohort", "merchant tier",
]


def _specificity_score_item(explanation: str) -> float:
    """Score a single explanation on three markers: named metric, timeline, structural mechanism."""
    score = 0
    if _METRIC_PATTERN.search(explanation) or any(ind in explanation for ind in _NAMED_METRIC_INDICATORS):
        score += 1
    if _TIMELINE_PATTERN.search(explanation):
        score += 1
    if any(ind in explanation.lower() for ind in _MECHANISM_INDICATORS + _TEAM_INDICATORS):
        score += 1
    return score / 3.0


def score_explanation_specificity(brief: dict) -> float:
    """
    Does each finding name a specific team, metric, and structural mechanism?
    Vague output ('teams weren't aligned') feels credible but produces no
    actionable intervention. This dimension scores the presence of specific
    evidence rather than the absence of generic phrases — a higher bar.
    """
    items = (
        brief.get("contradictory_evidence", []) +
        brief.get("hidden_operational_drivers", [])
    )
    if not items:
        return 0.50

    item_scores = []
    for item in items:
        if not isinstance(item, dict):
            continue
        explanation = _explanation_text(item)
        item_scores.append(_specificity_score_item(explanation))

    if not item_scores:
        return 0.50

    avg = sum(item_scores) / len(item_scores)
    if avg >= 0.80:
        return 1.0
    if avg >= 0.60:
        return 0.75
    if avg >= 0.40:
        return 0.50
    return 0.25


# ── Dimension: leadership consequence quality ─────────────────────────────────

def score_leadership_consequence_quality(brief: dict) -> float:
    """
    Do the leadership consequences name a specific cohort, a business impact, and a timeline?
    A VP cannot act on 'retention may decline.' They can act on '$300K+ GMV merchants
    will reach an irreversible churn threshold within two quarters if the GMV capture
    rate divergence continues.' This dimension scores whether Meridian produces the latter.
    """
    consequences = brief.get("leadership_consequences", [])
    if not consequences:
        return 0.50

    item_scores = []
    for consequence in consequences:
        if not isinstance(consequence, str):
            continue
        text = consequence.lower()
        score = 0
        # Specific cohort or customer scope
        if any(kw in text for kw in ["cohort", "segment", "accounts", "customers", "merchants", "$", "%", "gmv", "arr", "acv"]):
            score += 1
        # Revenue or business metric
        if _METRIC_PATTERN.search(consequence):
            score += 1
        # Timeline or urgency
        if _TIMELINE_PATTERN.search(consequence):
            score += 1
        item_scores.append(score / 3.0)

    if not item_scores:
        return 0.50

    avg = sum(item_scores) / len(item_scores)
    if avg >= 0.75:
        return 1.0
    if avg >= 0.55:
        return 0.75
    if avg >= 0.35:
        return 0.50
    return 0.25


# ── Dimension: cross-run consistency ─────────────────────────────────────────

def score_cross_run_consistency(artifacts: list[dict]) -> float:
    """
    Identical inputs should produce consistent findings across independent runs.
    High variance signals the synthesis is sensitive to randomness rather than
    grounded in the data — a finding a director acts on should not change with reruns.
    Threshold raised to 0.90 to require strong agreement, not just approximate overlap.
    """
    if len(artifacts) < 2:
        return 0.0
    sets = [set(a.get("active_tension_types", [])) for a in artifacts]
    overlaps = []
    for i in range(len(sets)):
        for j in range(i + 1, len(sets)):
            union = sets[i] | sets[j]
            intersection = sets[i] & sets[j]
            overlaps.append(len(intersection) / len(union) if union else 1.0)
    avg = sum(overlaps) / len(overlaps)
    if avg >= 0.90:
        return 1.0
    if avg >= 0.75:
        return 0.75
    if avg >= 0.55:
        return 0.50
    return 0.25


# ── Verdict ───────────────────────────────────────────────────────────────────

def verdict(score: float) -> str:
    if score >= 0.80:
        return "ship"
    if score >= 0.70:
        return "ship_with_monitoring"
    return "do_not_ship"


# ── Main ──────────────────────────────────────────────────────────────────────

def main():
    results_dir = ROOT / "evals" / "results"
    results_dir.mkdir(exist_ok=True)

    # ── tc_001: Null case ─────────────────────────────────────────────────────
    print("[tc_001] Running null case (clean data)...")
    tc001_brief, tc001_artifact = run_synthesis(TC_001_BRIEF_PATHS)
    null_case_score = score_null_case_accuracy(tc001_brief, tc001_artifact)
    null_case_gate_pass = null_case_score >= 0.70

    # ── tc_002: Retention Theory, 3 runs ──────────────────────────────────────
    print("[tc_002] Running Retention Theory (run 1/3)...")
    tc002_brief_1, tc002_artifact_1 = run_synthesis(TC_002_BRIEF_PATHS)
    print("[tc_002] Running Retention Theory (run 2/3)...")
    tc002_brief_2, tc002_artifact_2 = run_synthesis(TC_002_BRIEF_PATHS)
    print("[tc_002] Running Retention Theory (run 3/3)...")
    tc002_brief_3, tc002_artifact_3 = run_synthesis(TC_002_BRIEF_PATHS)

    tc002_briefs = [tc002_brief_1, tc002_brief_2, tc002_brief_3]
    tc002_artifacts = [tc002_artifact_1, tc002_artifact_2, tc002_artifact_3]

    # ── tc_003: Enterprise Expansion, 3 runs ──────────────────────────────────
    print("[tc_003] Running Enterprise Expansion (run 1/3)...")
    tc003_brief_1, tc003_artifact_1 = run_synthesis(TC_003_BRIEF_PATHS)
    print("[tc_003] Running Enterprise Expansion (run 2/3)...")
    tc003_brief_2, tc003_artifact_2 = run_synthesis(TC_003_BRIEF_PATHS)
    print("[tc_003] Running Enterprise Expansion (run 3/3)...")
    tc003_brief_3, tc003_artifact_3 = run_synthesis(TC_003_BRIEF_PATHS)

    tc003_briefs = [tc003_brief_1, tc003_brief_2, tc003_brief_3]
    tc003_artifacts = [tc003_artifact_1, tc003_artifact_2, tc003_artifact_3]

    # ── Dimension scores (average across both canonical scenarios) ────────────
    coherence_score = (
        score_classification_coherence(tc002_brief_1) +
        score_classification_coherence(tc003_brief_1)
    ) / 2

    specificity_score = (
        score_explanation_specificity(tc002_brief_1) +
        score_explanation_specificity(tc003_brief_1)
    ) / 2

    consequence_score = (
        score_leadership_consequence_quality(tc002_brief_1) +
        score_leadership_consequence_quality(tc003_brief_1)
    ) / 2

    # Consistency scored within each scenario separately, then averaged.
    # Cross-scenario comparison is invalid — different scenarios have different
    # expected tension profiles, so Jaccard overlap is structurally low by design.
    consistency_score = (
        score_cross_run_consistency(tc002_artifacts) +
        score_cross_run_consistency(tc003_artifacts)
    ) / 2

    dim_scores = {
        "classification_coherence": round(coherence_score, 3),
        "explanation_specificity": round(specificity_score, 3),
        "leadership_consequence_quality": round(consequence_score, 3),
        "cross_run_consistency": round(consistency_score, 3),
    }

    weights = {
        "classification_coherence": 0.25,
        "explanation_specificity": 0.30,
        "leadership_consequence_quality": 0.25,
        "cross_run_consistency": 0.20,
    }
    comp = sum(dim_scores[k] * w for k, w in weights.items())

    # ── Hard gates ────────────────────────────────────────────────────────────
    # Gate 1: null case
    # (null_case_gate_pass already computed above)

    # Gate 2: tc_002 canonical scenario
    detected_tc002 = set()
    for a in tc002_artifacts:
        detected_tc002.update(a.get("active_tension_types", []))
    tc002_in_expected = detected_tc002 & TC_002_EXPECTED_TENSIONS
    canonical_gate_pass = len(tc002_in_expected) >= 3

    # Gate 3: tc_003 enterprise scenario
    detected_tc003 = set()
    for a in tc003_artifacts:
        detected_tc003.update(a.get("active_tension_types", []))
    tc003_in_expected = detected_tc003 & TC_003_EXPECTED_TENSIONS
    enterprise_gate_pass = len(tc003_in_expected) >= 2

    all_gates_pass = null_case_gate_pass and canonical_gate_pass and enterprise_gate_pass
    final_verdict = verdict(comp) if all_gates_pass else "do_not_ship"

    # ── Results ───────────────────────────────────────────────────────────────
    ts = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H-%M-%S")
    results = {
        "schema_version": "eval_results_v2",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "prompt_version": PROMPT_VERSION,
        "test_cases_run": [
            "tc_001_null_case",
            "tc_002_retention_theory",
            "tc_003_enterprise_expansion",
        ],
        "dimension_scores": dim_scores,
        "composite_score": round(comp, 3),
        "hard_gates": {
            "null_case_gate": {
                "pass": null_case_gate_pass,
                "score": round(null_case_score, 3),
                "severity": tc001_artifact.get("severity"),
                "tensions_detected": sorted(tc001_artifact.get("active_tension_types", [])),
            },
            "canonical_scenario_gate": {
                "pass": canonical_gate_pass,
                "tensions_detected": sorted(detected_tc002),
                "tensions_expected": sorted(TC_002_EXPECTED_TENSIONS),
                "expected_detected": sorted(tc002_in_expected),
                "expected_detected_count": len(tc002_in_expected),
            },
            "enterprise_scenario_gate": {
                "pass": enterprise_gate_pass,
                "tensions_detected": sorted(detected_tc003),
                "tensions_expected": sorted(TC_003_EXPECTED_TENSIONS),
                "expected_detected": sorted(tc003_in_expected),
                "expected_detected_count": len(tc003_in_expected),
            },
        },
        "all_gates_pass": all_gates_pass,
        "verdict": final_verdict,
        "tc_002_runs": [
            {
                "run": i + 1,
                "active_tension_types": sorted(tc002_artifacts[i].get("active_tension_types", [])),
                "severity": tc002_artifacts[i].get("severity"),
                "portfolio_confidence": tc002_briefs[i].get("portfolio_confidence"),
            }
            for i in range(len(tc002_artifacts))
        ],
        "tc_003_runs": [
            {
                "run": i + 1,
                "active_tension_types": sorted(tc003_artifacts[i].get("active_tension_types", [])),
                "severity": tc003_artifacts[i].get("severity"),
                "portfolio_confidence": tc003_briefs[i].get("portfolio_confidence"),
            }
            for i in range(len(tc003_artifacts))
        ],
    }

    out_path = results_dir / f"eval_results_{ts}.json"
    with open(out_path, "w") as f:
        json.dump(results, f, indent=2)

    print(f"\n{'='*55}")
    print(f"Composite score                : {comp:.3f}")
    print(f"Verdict                        : {final_verdict}")
    print(f"Gate 1 — Null case             : {'PASS' if null_case_gate_pass else 'FAIL'} (score {null_case_score:.2f})")
    print(f"Gate 2 — Retention Theory      : {'PASS' if canonical_gate_pass else 'FAIL'} ({len(tc002_in_expected)}/5 tensions)")
    print(f"Gate 3 — Enterprise Expansion  : {'PASS' if enterprise_gate_pass else 'FAIL'} ({len(tc003_in_expected)}/4 tensions)")
    print(f"Results written                : {out_path}")

    return 0 if final_verdict != "do_not_ship" else 1


if __name__ == "__main__":
    sys.exit(main())
