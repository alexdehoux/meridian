# agents/cross_referencer.py
import json
import uuid
from pathlib import Path

import anthropic

MODEL = "claude-sonnet-4-6"
PROMPT_PATH = Path(__file__).parent.parent / "prompt_versions" / "discovery_loop_v1.2.txt"

SUBMIT_CROSS_REFERENCE_TOOL = {
    "name": "submit_cross_reference",
    "description": "Submit cross-referenced synthesis including contradictions, gaps, and recommendations",
    "input_schema": {
        "type": "object",
        "required": ["pain_themes", "contradictions", "roadmap_gaps", "fast_follows", "low_hanging_fruit", "items_to_reconsider", "confidence_level", "confidence_rationale"],
        "properties": {
            "pain_themes": {
                "type": "array",
                "items": {
                    "type": "object",
                    "required": ["theme", "frequency", "evidence", "confidence_score", "signal_class_present"],
                    "properties": {
                        "theme": {"type": "string"},
                        "frequency": {"type": "string", "enum": ["high", "medium", "low", "unknown"]},
                        "evidence": {"type": "array", "items": {"type": "string"}},
                        "confidence_score": {"type": "number"},
                        "signal_class_present": {"type": "string", "enum": ["attitudinal", "behavioral", "both"]}
                    }
                }
            },
            "contradictions": {
                "type": "array",
                "items": {
                    "type": "object",
                    "required": ["external_claim", "external_evidence", "internal_claim", "internal_evidence", "severity", "implication"],
                    "properties": {
                        "external_claim": {"type": "string"},
                        "external_evidence": {"type": "string"},
                        "internal_claim": {"type": "string"},
                        "internal_evidence": {"type": "string"},
                        "severity": {"type": "string", "enum": ["critical", "moderate", "minor"]},
                        "implication": {"type": "string"}
                    }
                }
            },
            "roadmap_gaps": {
                "type": "array",
                "items": {
                    "type": "object",
                    "required": ["description", "evidence_strength", "supporting_evidence"],
                    "properties": {
                        "description": {"type": "string"},
                        "evidence_strength": {"type": "string", "enum": ["strong", "moderate", "weak"]},
                        "supporting_evidence": {"type": "array", "items": {"type": "string"}}
                    }
                }
            },
            "fast_follows": {
                "type": "array",
                "items": {
                    "type": "object",
                    "required": ["roadmap_item_id", "finding", "recommended_action", "effort_signal", "evidence"],
                    "properties": {
                        "roadmap_item_id": {"type": "string"},
                        "finding": {"type": "string"},
                        "recommended_action": {"type": "string"},
                        "effort_signal": {"type": "string", "enum": ["S", "M", "L", "unknown"]},
                        "evidence": {"type": "array", "items": {"type": "string"}}
                    }
                }
            },
            "low_hanging_fruit": {
                "type": "array",
                "items": {
                    "type": "object",
                    "required": ["description", "evidence"],
                    "properties": {
                        "description": {"type": "string"},
                        "evidence": {"type": "array", "items": {"type": "string"}}
                    }
                }
            },
            "items_to_reconsider": {
                "type": "array",
                "items": {
                    "type": "object",
                    "required": ["roadmap_item_id", "reason", "evidence"],
                    "properties": {
                        "roadmap_item_id": {"type": "string"},
                        "reason": {"type": "string"},
                        "evidence": {"type": "array", "items": {"type": "string"}}
                    }
                }
            },
            "confidence_level": {"type": "string", "enum": ["high", "medium", "low"]},
            "confidence_rationale": {"type": "string"},
            "assumptions": {
                "type": "array",
                "items": {"type": "string"},
                "description": "Key assumptions underlying the synthesis (net_new mode only). Return empty array for existing_product."
            }
        }
    }
}


def _build_prior_context_block(prior_context: dict) -> str:
    lines = []
    for c in prior_context.get("persistent_contradictions", []):
        desc = c.get("description", str(c))
        lines.append(f"- Persistent contradiction (unresolved): {desc}")
    for g in prior_context.get("unresolved_roadmap_gaps", []):
        desc = g.get("description", str(g))
        lines.append(f"- Unresolved roadmap gap: {desc}")
    for d in prior_context.get("prior_decisions", []):
        desc = d.get("description", str(d))
        lines.append(f"- Prior decision on record: {desc}")
    if not lines:
        return ""
    return "Prior context from memory (check whether current signals confirm, refute, or add nuance):\n" + "\n".join(lines)


def cross_reference(
    bundle: dict,
    step1_outputs: list[dict],
    blocked_sections: list[str],
    client: anthropic.Anthropic,
    prior_context: dict = None,
    operating_mode: str = "existing_product"
) -> dict:
    if prior_context is None:
        prior_context = {}

    prompt_template = PROMPT_PATH.read_text()
    step2_section = prompt_template.split("=== STEP 2: CROSS-REFERENCE + CONTRADICTIONS ===\n\n")[1].split("=== GROUNDING CHECK ===")[0]

    prior_context_block = _build_prior_context_block(prior_context)

    prompt = step2_section.replace(
        "{step1_outputs}", json.dumps(step1_outputs, indent=2)
    ).replace(
        "{internal_signals}", json.dumps(bundle["internal_signals"], indent=2)
    ).replace(
        "{roadmap_snapshot}", json.dumps(bundle["roadmap_snapshot"], indent=2)
    ).replace(
        "{prior_context_block}", prior_context_block
    ).replace(
        "{operating_mode}", operating_mode
    )

    if blocked_sections:
        prompt += f"\n\nNOTE: The following sections are blocked due to insufficient signal count: {blocked_sections}. Return empty arrays for these sections."

    response = client.messages.create(
        model=MODEL,
        max_tokens=8096,
        tools=[SUBMIT_CROSS_REFERENCE_TOOL],
        tool_choice={"type": "tool", "name": "submit_cross_reference"},
        messages=[{"role": "user", "content": prompt}]
    )

    tool_block = next((b for b in response.content if b.type == "tool_use"), None)
    if tool_block is None:
        raise ValueError(
            f"LLM did not return a tool_use block for cross_reference. "
            f"Response: {[b.type for b in response.content]}"
        )
    result = tool_block.input

    # Add UUIDs to contradictions (LLM doesn't generate these)
    for c in result.get("contradictions", []):
        c["id"] = str(uuid.uuid4())
        c["resolved"] = False

    # Enforce blocked sections
    for section in blocked_sections:
        result[section] = []

    return result
