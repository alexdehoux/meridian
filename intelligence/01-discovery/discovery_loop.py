# discovery_loop.py
"""
Discovery Loop Agent v1.2

Usage:
    python discovery_loop.py --input inputs/sample_signal_bundle.json
    python discovery_loop.py --input inputs/sample_signal_bundle.json --output-dir outputs/
"""
import argparse
import json
import sys
import uuid
from datetime import datetime, timezone
from pathlib import Path

import anthropic

from agents.cross_referencer import cross_reference
from agents.grounding_checker import run_grounding_check
from agents.theme_extractor import extract_all_themes
from state.memory_manager import MemoryManager
from state.observability import ObservabilityLogger
from validators.input_validator import validate_input
from validators.output_validator import apply_grounding_results, validate_output

PROMPT_VERSION = "discovery_loop_v1.2"
MEMORY_PATH = Path(__file__).parent / "memory" / "system_memory.json"
OBSERVABILITY_PATH = Path(__file__).parent / "observability" / "eval_trends.json"


def _derive_operating_mode(bundle: dict) -> str:
    return "existing_product" if bundle.get("roadmap_snapshot") else "net_new"


def _derive_validation_status(confidence_score: float) -> str:
    if confidence_score >= 0.7:
        return "validated"
    elif confidence_score >= 0.4:
        return "directional"
    return "hypothesis"


def _build_prior_context_applied(prior_context: dict) -> list[str]:
    applied = []
    for c in prior_context.get("persistent_contradictions", []):
        desc = c.get("description", str(c))
        applied.append(f"persistent_contradiction: {desc}")
    for g in prior_context.get("unresolved_roadmap_gaps", []):
        desc = g.get("description", str(g))
        applied.append(f"unresolved_gap: {desc}")
    for d in prior_context.get("prior_decisions", []):
        desc = d.get("description", str(d))
        applied.append(f"prior_decision: {desc}")
    return applied


def run(input_path: str, output_dir: str = "outputs") -> dict:
    client = anthropic.Anthropic()
    output_path = Path(output_dir)
    output_path.mkdir(exist_ok=True)

    # 1. Load + validate input
    raw = json.loads(Path(input_path).read_text())
    bundle = raw.get("input", raw)  # handle both raw bundles and eval dataset wrappers
    validation = validate_input(bundle)
    if not validation.valid:
        print(f"ERROR: Invalid input: {validation.error}", file=sys.stderr)
        sys.exit(1)

    if validation.stale_context_warning:
        print("WARNING: Roadmap snapshot is older than 14 days. Findings will be labeled stale.")

    if not validation.contradiction_detection_enabled:
        print("WARNING: Contradiction detection disabled — insufficient internal signals.")

    # 2. Step 0: memory query — inject prior context into synthesis
    print("Step 0: Querying memory for prior context...")
    memory = MemoryManager(MEMORY_PATH)
    prior_context = memory.query_prior_context()
    prior_context_applied = _build_prior_context_applied(prior_context)
    if prior_context_applied:
        print(f"  Injecting {len(prior_context_applied)} prior context item(s) into synthesis.")

    # 3. Derive operating mode
    operating_mode = _derive_operating_mode(bundle)

    # 4. Step 1: theme extraction
    print("Step 1: Extracting themes per source type...")
    step1_outputs = extract_all_themes(bundle, client)

    # 5. Step 2: cross-reference
    print("Step 2: Cross-referencing signals + detecting contradictions...")
    cross_ref = cross_reference(
        bundle, step1_outputs, validation.blocked_sections, client,
        prior_context=prior_context, operating_mode=operating_mode
    )

    # 6. Attach validation_status to each pain theme (deterministic)
    pain_themes = cross_ref["pain_themes"]
    for theme in pain_themes:
        theme["validation_status"] = _derive_validation_status(theme.get("confidence_score", 0.0))

    # 7. Assemble brief skeleton
    signal_counts = {
        "external": len(bundle["external_signals"]),
        "internal": len(bundle["internal_signals"]),
        "attitudinal": sum(1 for s in bundle["external_signals"] if s["signal_class"] == "attitudinal"),
        "behavioral": sum(1 for s in bundle["external_signals"] if s["signal_class"] == "behavioral")
    }

    assumptions = cross_ref.get("assumptions", []) if operating_mode == "net_new" else []

    brief = {
        "schema_version": "discovery_brief_v2",
        "prompt_version": PROMPT_VERSION,
        "session_id": bundle.get("session_id", str(uuid.uuid4())),
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "operating_mode": operating_mode,
        "prior_context_applied": prior_context_applied,
        "stale_context_warning": validation.stale_context_warning,
        "confidence_level": cross_ref["confidence_level"],
        "confidence_rationale": cross_ref["confidence_rationale"],
        "signal_counts": signal_counts,
        "pain_themes": pain_themes,
        "contradictions": cross_ref["contradictions"],
        "roadmap_gaps": cross_ref["roadmap_gaps"],
        "fast_follows": cross_ref.get("fast_follows", []),
        "low_hanging_fruit": cross_ref.get("low_hanging_fruit", []),
        "items_to_reconsider": cross_ref.get("items_to_reconsider", []),
        "assumptions": assumptions,
        "blocked_sections": validation.blocked_sections,
        "blocking_reason": validation.blocking_reason,
        "human_review_required": validation.human_review_required,
        "review_reason": validation.review_reason,
        "grounding_check_passed": True,
        "eval_passed": True
    }

    if not validation.contradiction_detection_enabled:
        brief["contradiction_note"] = "Contradiction detection disabled: insufficient internal signals."

    # 8. Confidence downgrade from input validation
    if validation.human_review_required:
        brief["confidence_level"] = "low"

    # 9. Grounding check
    print("Step 3: Running grounding check...")
    grounding_results = run_grounding_check(bundle, brief, client)
    brief = apply_grounding_results(brief, grounding_results)

    # 10. Schema validation
    output_validation = validate_output(brief)
    if not output_validation.valid:
        print(f"WARNING: Output schema validation failed: {output_validation.error}")
        brief["confidence_level"] = "low"
        brief["human_review_required"] = True
        brief["eval_passed"] = False

    # 11. Apply human_review_required from output validation
    if output_validation.human_review_required:
        brief["human_review_required"] = True
        new_reasons = "; ".join(output_validation.review_reasons)
        if brief.get("review_reason"):
            brief["review_reason"] = brief["review_reason"] + "; " + new_reasons
        else:
            brief["review_reason"] = new_reasons

    # 12. Write output
    timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H-%M-%S")
    brief_filename = f"discovery_brief_{timestamp}.json"
    brief_path = output_path / brief_filename
    brief_path.write_text(json.dumps(brief, indent=2))
    print(f"\nOutput written to: {brief_path}")

    # 13. Update memory
    memory.append_cycle(brief, brief_path=str(brief_path), human_reviewed=False)

    # 14. Update observability
    total_claims = len(grounding_results.get("results", []))
    unsupported = grounding_results.get("unsupported_count", 0)
    logger = ObservabilityLogger(OBSERVABILITY_PATH)
    logger.append_run(
        prompt_version=PROMPT_VERSION,
        grounding_check_passed=brief["grounding_check_passed"],
        unsupported_claim_count=unsupported,
        total_claims=total_claims,
        schema_valid=output_validation.valid,
        human_review_required=brief["human_review_required"]
    )

    # 15. Summary
    print(f"\n{'='*50}")
    print(f"Confidence: {brief['confidence_level']}")
    print(f"Pain themes: {len(brief['pain_themes'])}")
    print(f"Contradictions: {len(brief['contradictions'])}")
    print(f"Roadmap gaps: {len(brief['roadmap_gaps'])}")
    print(f"Human review required: {brief['human_review_required']}")
    if brief.get("review_reason"):
        print(f"Review reason: {brief['review_reason']}")
    print(f"Grounding check passed: {brief['grounding_check_passed']}")
    print(f"{'='*50}\n")

    return brief


def main():
    parser = argparse.ArgumentParser(description="Discovery Loop Agent v1.2")
    parser.add_argument("--input", required=True, help="Path to SignalBundle JSON")
    parser.add_argument("--output-dir", default="outputs", help="Output directory (default: outputs/)")
    args = parser.parse_args()
    run(args.input, args.output_dir)


if __name__ == "__main__":
    main()
