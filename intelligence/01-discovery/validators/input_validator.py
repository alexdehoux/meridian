import json
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path
from typing import Optional

import jsonschema
from dateutil.parser import parse as parse_date
from dateutil.parser import ParserError

SCHEMA_PATH = Path(__file__).parent.parent / "schemas" / "signal_bundle_v1.json"
MIN_EXTERNAL_SIGNALS = 5
MIN_INTERNAL_SIGNALS = 2
STALE_ROADMAP_DAYS = 14

_SCHEMA: dict = json.loads(SCHEMA_PATH.read_text())


@dataclass
class ValidationResult:
    valid: bool
    error: Optional[str] = None
    human_review_required: bool = False
    review_reason: Optional[str] = None
    blocked_sections: list[str] = field(default_factory=list)
    blocking_reason: Optional[str] = None
    stale_context_warning: bool = False
    contradiction_detection_enabled: bool = True
    external_signal_count: int = 0
    internal_signal_count: int = 0


def validate_input(bundle: dict) -> ValidationResult:
    try:
        jsonschema.validate(bundle, _SCHEMA)
    except jsonschema.ValidationError as e:
        return ValidationResult(valid=False, error=e.message)

    result = ValidationResult(valid=True)
    result.external_signal_count = len(bundle.get("external_signals", []))
    result.internal_signal_count = len(bundle.get("internal_signals", []))

    if result.external_signal_count < MIN_EXTERNAL_SIGNALS:
        result.human_review_required = True
        result.review_reason = (
            f"External signals: {result.external_signal_count} (min: {MIN_EXTERNAL_SIGNALS}). "
            "Findings are directional only."
        )
        result.blocked_sections = ["fast_follows", "items_to_reconsider"]
        result.blocking_reason = (
            "Recommendations require minimum signal threshold. "
            "Collect additional signals before running recommendations."
        )

    if result.internal_signal_count < MIN_INTERNAL_SIGNALS:
        result.contradiction_detection_enabled = False

    today = date.today()
    for item in bundle.get("roadmap_snapshot", []):
        try:
            snapshot_date = parse_date(item["snapshot_date"]).date()
            if (today - snapshot_date).days > STALE_ROADMAP_DAYS:
                result.stale_context_warning = True
                break
        except (ParserError, ValueError):
            result.stale_context_warning = True
            break

    return result
