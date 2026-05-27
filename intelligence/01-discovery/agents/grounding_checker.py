# agents/grounding_checker.py
import json
from pathlib import Path

import anthropic

MODEL = "claude-sonnet-4-6"
PROMPT_PATH = Path(__file__).parent.parent / "prompt_versions" / "discovery_loop_v1.1.txt"

SUBMIT_GROUNDING_CHECK_TOOL = {
    "name": "submit_grounding_check",
    "description": "Submit grounding audit results",
    "input_schema": {
        "type": "object",
        "required": ["results", "overall_passed", "unsupported_count"],
        "properties": {
            "overall_passed": {"type": "boolean"},
            "unsupported_count": {"type": "integer"},
            "results": {
                "type": "array",
                "items": {
                    "type": "object",
                    "required": ["field_path", "claim", "verdict"],
                    "properties": {
                        "field_path": {"type": "string"},
                        "claim": {"type": "string"},
                        "verdict": {"type": "string", "enum": ["supported", "unsupported"]}
                    }
                }
            }
        }
    }
}


def _collect_claims_to_check(brief: dict) -> list[dict]:
    claims = []
    for i, theme in enumerate(brief.get("pain_themes", [])):
        for j, ev in enumerate(theme.get("evidence", [])):
            claims.append({"field_path": f"pain_themes[{i}].evidence[{j}]", "claim": ev})
    for i, c in enumerate(brief.get("contradictions", [])):
        claims.append({"field_path": f"contradictions[{i}].external_evidence", "claim": c.get("external_evidence", "")})
        claims.append({"field_path": f"contradictions[{i}].internal_evidence", "claim": c.get("internal_evidence", "")})
    for i, ff in enumerate(brief.get("fast_follows", [])):
        for j, ev in enumerate(ff.get("evidence", [])):
            claims.append({"field_path": f"fast_follows[{i}].evidence[{j}]", "claim": ev})
    for i, lhf in enumerate(brief.get("low_hanging_fruit", [])):
        for j, ev in enumerate(lhf.get("evidence", [])):
            claims.append({"field_path": f"low_hanging_fruit[{i}].evidence[{j}]", "claim": ev})
    return claims


def _all_signals_text(bundle: dict) -> str:
    parts = []
    for s in bundle.get("external_signals", []):
        parts.append(f"[{s['source_type']} {s['date']}] {s['content']}")
    for s in bundle.get("internal_signals", []):
        parts.append(f"[{s['source_type']} {s['date']}] {s['content']}")
    return "\n\n".join(parts)


def run_grounding_check(bundle: dict, brief: dict, client: anthropic.Anthropic) -> dict:
    claims = _collect_claims_to_check(brief)
    if not claims:
        return {"overall_passed": True, "unsupported_count": 0, "results": []}

    prompt_template = PROMPT_PATH.read_text()
    grounding_section = prompt_template.split("=== GROUNDING CHECK ===\n\n")[1]

    prompt = grounding_section.replace(
        "{all_signals}", _all_signals_text(bundle)
    ).replace(
        "{synthesis_output}", json.dumps({"claims_to_check": claims}, indent=2)
    )

    response = client.messages.create(
        model=MODEL,
        max_tokens=4096,
        tools=[SUBMIT_GROUNDING_CHECK_TOOL],
        tool_choice={"type": "tool", "name": "submit_grounding_check"},
        messages=[{"role": "user", "content": prompt}]
    )

    tool_block = next((b for b in response.content if b.type == "tool_use"), None)
    if tool_block is None:
        raise ValueError(
            f"LLM did not return a tool_use block for grounding_check. "
            f"Response: {[b.type for b in response.content]}"
        )
    return tool_block.input
