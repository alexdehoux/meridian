#!/usr/bin/env python3
import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import anthropic

from processors.aggregator import (
    extract_brief_summary,
    cluster_themes,
    find_shared_gaps,
    operating_mode_distribution,
    build_llm_context,
    build_meridian_context,
)
from agents.portfolio_agent import (
    MODEL, PROMPT_VERSION, synthesize,
    MERIDIAN_PROMPT_VERSION, synthesize_meridian,
)
from validators.output_validator import validate
from renderers.strategic_drift_renderer import render as render_drift_artifact


def run(brief_paths: list[str], output_dir: str) -> dict:
    if len(brief_paths) < 2:
        raise ValueError("Portfolio synthesis requires at least 2 discovery briefs.")

    briefs = []
    for path in brief_paths:
        with open(path) as f:
            brief = json.load(f)
        summary = extract_brief_summary(brief)
        summary["_brief_contradictions"] = brief.get("contradictions", [])
        briefs.append(summary)

    portfolio_themes = cluster_themes(briefs)
    shared_gaps = find_shared_gaps(briefs)
    mode_dist = operating_mode_distribution(briefs)
    llm_context = build_llm_context(briefs, portfolio_themes, shared_gaps)

    client = anthropic.Anthropic()
    synthesis = synthesize(llm_context, client)

    review_needed = any(c.get("resolution_needed") for c in synthesis["cross_pm_contradictions"])

    portfolio_brief = {
        "schema_version": "portfolio_brief_v1",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "source_briefs": [
            {
                "session_id": s["session_id"],
                "operating_mode": s["operating_mode"],
                "theme_count": s["theme_count"],
                "gap_count": s["gap_count"],
            }
            for s in briefs
        ],
        "pm_count": len(briefs),
        "operating_mode_distribution": mode_dist,
        "portfolio_themes": portfolio_themes,
        "shared_roadmap_gaps": shared_gaps,
        "strategic_patterns": synthesis["strategic_patterns"],
        "cross_pm_contradictions": synthesis["cross_pm_contradictions"],
        "portfolio_recommendation": synthesis["portfolio_recommendation"],
        "portfolio_confidence": synthesis["portfolio_confidence"],
        "human_review_required": review_needed,
        "review_reason": "Unresolved cross-PM contradictions require director alignment." if review_needed else None,
    }

    warnings = validate(portfolio_brief)
    for w in warnings:
        print(f"[WARN] {w}", file=sys.stderr)

    out_dir = Path(output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    ts = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H-%M-%S")
    out_path = out_dir / f"portfolio_brief_{ts}.json"
    with open(out_path, "w") as f:
        json.dump(portfolio_brief, f, indent=2)

    print(f"[OK] portfolio_brief written → {out_path}")
    print(f"     pm_count: {portfolio_brief['pm_count']}")
    print(f"     portfolio_themes: {len(portfolio_themes)}  shared_gaps: {len(shared_gaps)}")
    print(f"     strategic_patterns: {len(synthesis['strategic_patterns'])}  contradictions: {len(synthesis['cross_pm_contradictions'])}")
    print(f"     confidence: {synthesis['portfolio_confidence']}")
    return portfolio_brief


def run_meridian(brief_paths: list[str], output_dir: str, bundle_paths: list[str] | None = None) -> dict:
    if len(brief_paths) < 2:
        raise ValueError("Meridian synthesis requires at least 2 discovery briefs.")

    briefs = []
    for path in brief_paths:
        with open(path) as f:
            brief = json.load(f)
        summary = extract_brief_summary(brief)
        summary["_brief_contradictions"] = brief.get("contradictions", [])
        briefs.append(summary)

    bundles_by_session = None
    if bundle_paths:
        bundles_by_session = {}
        for path in bundle_paths:
            with open(path) as f:
                bundle = json.load(f)
            bundles_by_session[bundle["session_id"]] = bundle

    llm_context = build_meridian_context(briefs, bundles_by_session)

    client = anthropic.Anthropic()
    synthesis = synthesize_meridian(llm_context, client)

    drift_severity = synthesis["strategic_drift_assessment"]["severity"]

    portfolio_brief = {
        "schema_version": "portfolio_brief_v2",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "source_briefs": [
            {
                "session_id": s["session_id"],
                "operating_mode": s["operating_mode"],
                "theme_count": s["theme_count"],
                "gap_count": s["gap_count"],
            }
            for s in briefs
        ],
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
        "cross_team_owners": synthesis["cross_team_owners"],
        "human_review_required": drift_severity == "high",
        "review_reason": "High-severity strategic drift detected." if drift_severity == "high" else None,
    }

    warnings = validate(portfolio_brief)
    for w in warnings:
        print(f"[WARN] {w}", file=sys.stderr)

    out_dir = Path(output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    ts = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H-%M-%S")
    out_path = out_dir / f"meridian_brief_{ts}.json"
    with open(out_path, "w") as f:
        json.dump(portfolio_brief, f, indent=2)

    artifact = render_drift_artifact(portfolio_brief)
    artifact_path = out_dir / f"strategic_drift_artifact_{ts}.json"
    with open(artifact_path, "w") as f:
        json.dump(artifact, f, indent=2)

    print(f"[OK] meridian_brief written → {out_path}")
    print(f"[OK] strategic_drift_artifact written → {artifact_path}")
    print(f"     team_count: {portfolio_brief['team_count']}")
    print(f"     organizational_hypotheses: {len(synthesis['organizational_hypotheses'])}  contradictory_evidence: {len(synthesis['contradictory_evidence'])}")
    print(f"     strategic_drift_severity: {drift_severity}  status: {artifact['status']}")
    print(f"     portfolio_confidence: {synthesis['portfolio_confidence']}")
    return portfolio_brief


def run_render_drift(meridian_brief_path: str, output_dir: str) -> dict:
    """Re-render a strategic_drift_artifact from an existing meridian_brief without LLM calls."""
    with open(meridian_brief_path) as f:
        meridian_brief = json.load(f)

    artifact = render_drift_artifact(meridian_brief)

    out_dir = Path(output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    ts = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H-%M-%S")
    out_path = out_dir / f"strategic_drift_artifact_{ts}.json"
    with open(out_path, "w") as f:
        json.dump(artifact, f, indent=2)

    print(f"[OK] strategic_drift_artifact written → {out_path}")
    print(f"     status: {artifact['status']}  severity: {artifact['severity']}")
    print(f"     team_count: {artifact['team_count']}")
    return artifact


def main():
    parser = argparse.ArgumentParser(description="Meridian — Portfolio Synthesis")
    parser.add_argument("--briefs", nargs="+", help="Paths to 2+ discovery brief JSON files")
    parser.add_argument("--meridian-brief", help="Path to existing meridian_brief JSON (render-drift mode only)")
    parser.add_argument("--output-dir", required=True)
    parser.add_argument("--mode", choices=["standard", "meridian", "render-drift"], default="standard",
                        help="standard: cross-PM synthesis | meridian: organizational belief synthesis | render-drift: re-render artifact from existing brief")
    parser.add_argument("--bundles", nargs="*", default=None,
                        help="Optional: paths to original SignalBundle JSONs for Meridian mode context enrichment")
    args = parser.parse_args()

    if args.mode == "render-drift":
        if not args.meridian_brief:
            parser.error("--mode render-drift requires --meridian-brief <path>")
        run_render_drift(meridian_brief_path=args.meridian_brief, output_dir=args.output_dir)
    elif args.mode == "meridian":
        if not args.briefs:
            parser.error("--mode meridian requires --briefs")
        run_meridian(brief_paths=args.briefs, output_dir=args.output_dir, bundle_paths=args.bundles)
    else:
        if not args.briefs:
            parser.error("--mode standard requires --briefs")
        run(brief_paths=args.briefs, output_dir=args.output_dir)


if __name__ == "__main__":
    main()
