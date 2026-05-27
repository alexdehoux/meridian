# validators/output_validator.py
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

import jsonschema

SCHEMA_PATH = Path(__file__).parent.parent / "schemas" / "discovery_brief_v2.json"


@dataclass
class OutputValidationResult:
    valid: bool
    error: Optional[str] = None
    human_review_required: bool = False
    review_reasons: list = None

    def __post_init__(self):
        if self.review_reasons is None:
            self.review_reasons = []


def validate_output(brief: dict) -> OutputValidationResult:
    schema = json.loads(SCHEMA_PATH.read_text())
    try:
        jsonschema.validate(brief, schema)
    except jsonschema.ValidationError as e:
        return OutputValidationResult(valid=False, error=e.message)

    result = OutputValidationResult(valid=True)

    if brief.get("confidence_level") == "low":
        result.human_review_required = True
        result.review_reasons.append("confidence_level: low")

    for contradiction in brief.get("contradictions", []):
        if contradiction.get("severity") == "critical":
            result.human_review_required = True
            result.review_reasons.append(f"Critical contradiction: {contradiction.get('id', 'unknown')}")

    if not brief.get("grounding_check_passed", True):
        result.human_review_required = True
        result.review_reasons.append("grounding_check_passed: false")

    return result


def apply_grounding_results(brief: dict, grounding_results: dict) -> dict:
    brief = dict(brief)

    unsupported_paths = {
        r["field_path"]
        for r in grounding_results.get("results", [])
        if r["verdict"] == "unsupported"
    }

    if not unsupported_paths:
        brief["grounding_check_passed"] = True
        return brief

    brief["grounding_check_passed"] = False

    for i, theme in enumerate(brief.get("pain_themes", [])):
        theme["evidence"] = [
            ev for j, ev in enumerate(theme["evidence"])
            if f"pain_themes[{i}].evidence[{j}]" not in unsupported_paths
        ]

    for i, c in enumerate(brief.get("contradictions", [])):
        if f"contradictions[{i}].external_evidence" in unsupported_paths:
            c["external_evidence"] = "[REMOVED: failed grounding check]"
        if f"contradictions[{i}].internal_evidence" in unsupported_paths:
            c["internal_evidence"] = "[REMOVED: failed grounding check]"

    for i, ff in enumerate(brief.get("fast_follows", [])):
        ff["evidence"] = [
            ev for j, ev in enumerate(ff["evidence"])
            if f"fast_follows[{i}].evidence[{j}]" not in unsupported_paths
        ]

    return brief
