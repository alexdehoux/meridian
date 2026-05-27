"""
Strategic Drift Renderer — Phase 3 canonical output layer.

Transforms a portfolio_brief_v2 (meridian_brief) into a strategic_drift_artifact_v1.
Pure Python, no LLM calls. Deterministic extraction with hypothesis-first hierarchy.

The artifact is the product. It should feel:
- calm, compressed, institutional
- executive-readable
- strategically dangerous
"""

import re
from datetime import datetime, timezone


_STATUS_MAP = {
    "high": "Strategic Drift Detected",
    "medium": "Drift Signals Present",
    "low": "Early Drift Indicators",
    "none": "No Drift Detected",
}


def render(meridian_brief: dict) -> dict:
    """Transform portfolio_brief_v2 → strategic_drift_artifact_v1.

    Hypothesis-first hierarchy:
      dominant_hypothesis → evidence_tension → hidden_driver → executive_consequence
    """
    hypotheses = sorted(
        meridian_brief.get("organizational_hypotheses", []),
        key=lambda b: b.get("reinforcement_count", 0),
        reverse=True,
    )

    drivers = meridian_brief.get("hidden_operational_drivers", [])

    drift = meridian_brief.get("strategic_drift_assessment", {})
    severity = drift.get("severity", "medium")
    active_tension_types = drift.get("active_tension_types", [])

    reinforcing = [
        e["claim"] for e in meridian_brief.get("reinforcing_evidence", [])[:3]
    ]
    contradictory = [
        e["claim"] for e in meridian_brief.get("contradictory_evidence", [])[:3]
    ]

    blindspot = _extract_blindspot(drivers[0].get("why_missed", "")) if drivers else ""

    consequences = meridian_brief.get("leadership_consequences", [])
    executive_consequence = _first_two_sentences(consequences[0]) if consequences else ""

    interventions = meridian_brief.get("recommended_interventions", [])
    immediate = next(
        (i for i in interventions if i.get("urgency") == "immediate"),
        interventions[0] if interventions else None,
    )
    recommended_intervention = immediate["action"] if immediate else ""

    source_briefs = meridian_brief.get("source_briefs", [])
    team_count = meridian_brief.get("team_count", len(source_briefs))

    active_tension_summary = meridian_brief.get("active_tension_summary", "")

    cross_team_owners = _cap_cross_team_owners(
        meridian_brief.get("cross_team_owners")
        or _extract_cross_team_owners(
            meridian_brief.get("local_optimization_patterns", []),
            interventions,
        )
    )

    # Null case: low severity with no active tensions → no drift
    status_key = "none" if (severity == "low" and not active_tension_types) else severity

    return {
        "schema_version": "strategic_drift_artifact_v2",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "source_brief_version": meridian_brief.get("schema_version", "portfolio_brief_v2"),
        "team_count": team_count,
        "status": _STATUS_MAP.get(status_key, "Strategic Drift Detected"),
        "severity": severity,
        "drift_vector": drift.get("drift_vector", ""),
        "active_tension_types": active_tension_types,
        "active_tension_summary": active_tension_summary,
        "dominant_hypothesis": hypotheses[0]["statement"] if hypotheses else "",
        "reinforcing_evidence": reinforcing,
        "contradictory_evidence": contradictory,
        "hidden_operational_driver": drivers[0]["driver"] if drivers else "",
        "organizational_blindspot": blindspot,
        "executive_consequence": executive_consequence,
        "recommended_intervention": recommended_intervention,
        "cross_team_owners": cross_team_owners,
    }


def _extract_cross_team_owners(patterns: list, interventions: list) -> list:
    """Derive cross_team_owners from local_optimization_patterns × recommended_interventions.

    For each PM team in patterns (excluding executive roles), check whether the team
    is named in any intervention action. If yes, extract the accountability clause
    from that sentence. Cap at 2 owners for UI readability.
    """
    _EXEC_ROLES = {"executive product leadership", "executive leadership", "leadership"}
    owners = []
    seen = set()

    all_actions = " ".join(iv.get("action", "") for iv in interventions)

    for pattern in patterns:
        team = pattern.get("team", "")
        if not team or team.lower() in _EXEC_ROLES:
            continue
        if team in seen:
            continue

        # Check if this team is mentioned by name in any intervention action
        # Try full name and common short forms (e.g., "Finance/Platform Ops" ↔ "Finance Strategy + Platform Operations")
        team_tokens = set(re.split(r"[\s/+&,]+", team.lower())) - {"and", "the", "of", "for", "strategy", "expansion"}
        action_lower = all_actions.lower()
        if not any(tok in action_lower for tok in team_tokens if len(tok) > 3):
            continue

        # Find the specific intervention sentence that names this team
        accountability = ""
        for iv in interventions:
            action = iv.get("action", "")
            sentences = _split_sentences(action)
            for s in sentences:
                s_lower = s.lower()
                if any(tok in s_lower for tok in team_tokens if len(tok) > 3):
                    # Strip leading "TeamName must" clause → extract the object/purpose
                    accountability = re.sub(r"^[^.]*?\bmust\b\s*", "", s, flags=re.IGNORECASE).strip()
                    accountability = re.split(r"\.\s*", accountability)[0].strip().rstrip(".")
                    if not accountability:
                        accountability = s.strip().rstrip(".")
                    break
            if accountability:
                break

        if accountability:
            owners.append({"team": team, "accountability": accountability})
            seen.add(team)

        if len(owners) >= 2:
            break

    return owners


def _cap_cross_team_owners(owners: list) -> list:
    """Trim accountability strings so the full UI sentence stays ≤ 30 words.

    Sentence: "Execution remains with the PM team, with {t1} accountable for {a1} and {t2} accountable for {a2}."
    Fixed boilerplate = 7 + 3n words (8 opener + (n-1) "and"s + n×2 "accountable for").
    Per-accountability budget = floor((30 - boilerplate - team_name_words) / n), min 3.
    """
    if not owners:
        return owners
    n = len(owners)
    boilerplate = 7 + 3 * n
    team_name_words = sum(len(o.get("team", "").split()) for o in owners)
    per_cap = max(3, (30 - boilerplate - team_name_words) // n)
    result = []
    for o in owners:
        words = o.get("accountability", "").split()
        result.append({
            "team": o["team"],
            "accountability": " ".join(words[:per_cap]) if len(words) > per_cap else o["accountability"],
        })
    return result


def _extract_blindspot(why_missed: str) -> str:
    """Extract the core structural cause from a why_missed explanation.

    Takes first + last sentences: the first names what's structurally absent,
    the last restates the boundary that prevents correction.
    """
    sentences = _split_sentences(why_missed)
    if not sentences:
        return why_missed
    if len(sentences) == 1:
        return sentences[0]
    if len(sentences) == 2:
        return f"{sentences[0]} {sentences[1]}"
    return f"{sentences[0]} {sentences[-1]}"


def _first_two_sentences(text: str) -> str:
    sentences = _split_sentences(text)
    return " ".join(sentences[:2]) if sentences else text


def _split_sentences(text: str) -> list[str]:
    if not text:
        return []
    parts = re.split(r"(?<=[.!?])\s+", text.strip())
    return [p.strip() for p in parts if p.strip()]
