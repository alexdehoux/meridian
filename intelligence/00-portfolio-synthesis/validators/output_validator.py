import json
from pathlib import Path
import jsonschema

_SCHEMAS_DIR = Path(__file__).parent.parent / "schemas"
_SCHEMA_PATH = _SCHEMAS_DIR / "portfolio_brief_v1.json"


def load_schema(filename: str = "portfolio_brief_v1.json") -> dict:
    with open(_SCHEMAS_DIR / filename) as f:
        return json.load(f)


def validate(portfolio_brief: dict) -> list[str]:
    schema_version = portfolio_brief.get("schema_version")

    if schema_version == "portfolio_brief_v2":
        return _validate_v2(portfolio_brief)
    else:
        # Covers portfolio_brief_v1, missing schema_version, and any unknown value.
        # For unknown/missing versions the v1 jsonschema validator will reject via the
        # `const` constraint, preserving the original "Schema validation failed" error.
        return _validate_v1(portfolio_brief)


def _validate_v1(portfolio_brief: dict) -> list[str]:
    schema = load_schema("portfolio_brief_v1.json")
    try:
        jsonschema.validate(instance=portfolio_brief, schema=schema)
    except jsonschema.ValidationError as e:
        return [f"Schema validation failed: {e.message}"]

    warnings = []
    contradictions = portfolio_brief.get("cross_pm_contradictions", [])
    unresolved = [c for c in contradictions if c.get("resolution_needed")]
    if unresolved:
        topics = ", ".join(c["topic"] for c in unresolved)
        warnings.append(f"Unresolved cross-PM contradictions: {topics}")

    patterns = portfolio_brief.get("strategic_patterns", [])
    if len(patterns) < 2:
        warnings.append("Fewer than 2 strategic patterns identified — portfolio synthesis may be thin.")

    if portfolio_brief.get("portfolio_confidence") == "low":
        warnings.append("Low portfolio confidence — recommend additional discovery before roadmap decisions.")

    return warnings


def _validate_v2(portfolio_brief: dict) -> list[str]:
    schema = load_schema("portfolio_brief_v2.json")
    try:
        jsonschema.validate(instance=portfolio_brief, schema=schema)
    except jsonschema.ValidationError as e:
        return [f"Schema validation failed: {e.message}"]

    warnings = []
    drift = portfolio_brief.get("strategic_drift_assessment", {})
    if drift.get("severity") == "high" and portfolio_brief.get("human_review_required") is False:
        warnings.append("High-severity strategic drift — human review recommended.")

    if not portfolio_brief.get("organizational_hypotheses"):
        warnings.append("No organizational hypotheses detected — synthesis may be thin.")

    if not portfolio_brief.get("contradictory_evidence"):
        warnings.append("No contradictory evidence detected — Meridian value may be limited.")

    return warnings
