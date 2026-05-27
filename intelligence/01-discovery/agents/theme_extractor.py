# agents/theme_extractor.py
from pathlib import Path

import anthropic

MODEL = "claude-sonnet-4-6"
PROMPT_PATH = Path(__file__).parent.parent / "prompt_versions" / "discovery_loop_v1.1.txt"

SUBMIT_THEMES_TOOL = {
    "name": "submit_themes",
    "description": "Submit extracted themes with verbatim evidence",
    "input_schema": {
        "type": "object",
        "required": ["themes"],
        "properties": {
            "themes": {
                "type": "array",
                "items": {
                    "type": "object",
                    "required": ["theme", "evidence", "confidence_score", "signal_class_present"],
                    "properties": {
                        "theme": {"type": "string"},
                        "evidence": {"type": "array", "items": {"type": "string"}},
                        "confidence_score": {"type": "number", "minimum": 0, "maximum": 1},
                        "signal_class_present": {"type": "string", "enum": ["attitudinal", "behavioral", "both"]}
                    }
                }
            }
        }
    }
}


def extract_themes_for_source(
    source_type: str,
    signals: list[dict],
    client: anthropic.Anthropic
) -> dict:
    prompt_template = PROMPT_PATH.read_text()
    step1_section = prompt_template.split("=== STEP 2:")[0].replace("=== STEP 1: THEME EXTRACTION (per source type) ===\n\n", "")

    signals_text = "\n\n".join([
        f"[{s['date']}] {s['content']}" for s in signals
    ])

    prompt = step1_section.replace("{source_type}", source_type).replace("{signals}", signals_text)

    response = client.messages.create(
        model=MODEL,
        max_tokens=4096,
        tools=[SUBMIT_THEMES_TOOL],
        tool_choice={"type": "tool", "name": "submit_themes"},
        messages=[{"role": "user", "content": prompt}]
    )

    tool_block = next((b for b in response.content if b.type == "tool_use"), None)
    if tool_block is None:
        raise ValueError(
            f"LLM did not return a tool_use block for source_type={source_type}. "
            f"Response: {[b.type for b in response.content]}"
        )
    return {"source_type": source_type, "themes": tool_block.input["themes"]}


def extract_all_themes(bundle: dict, client: anthropic.Anthropic) -> list[dict]:
    by_source: dict[str, list] = {}
    for signal in bundle["external_signals"]:
        by_source.setdefault(signal["source_type"], []).append(signal)

    results = []
    for source_type, signals in by_source.items():
        result = extract_themes_for_source(source_type, signals, client)
        results.append(result)

    return results
