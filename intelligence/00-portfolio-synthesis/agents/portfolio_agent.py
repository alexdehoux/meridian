from pathlib import Path

MODEL = "claude-sonnet-4-6"
PROMPT_VERSION = "v1.0"
MAX_TOKENS = 8096

SUBMIT_PORTFOLIO_BRIEF_TOOL = {
    "name": "submit_portfolio_brief",
    "description": "Submit the portfolio-level strategic analysis.",
    "input_schema": {
        "type": "object",
        "required": ["strategic_patterns", "cross_pm_contradictions", "portfolio_recommendation", "portfolio_confidence"],
        "additionalProperties": False,
        "properties": {
            "strategic_patterns": {
                "type": "array",
                "description": "2–4 patterns visible only at the portfolio level.",
                "items": {
                    "type": "object",
                    "required": ["pattern", "implication", "affected_areas"],
                    "additionalProperties": False,
                    "properties": {
                        "pattern": {"type": "string"},
                        "implication": {"type": "string"},
                        "affected_areas": {"type": "array", "items": {"type": "string"}}
                    }
                }
            },
            "cross_pm_contradictions": {
                "type": "array",
                "description": "Genuine conflicts between PM areas about the same problem or space. Empty array if none found.",
                "items": {
                    "type": "object",
                    "required": ["topic", "brief_a_session", "brief_b_session", "brief_a_signal", "brief_b_signal", "resolution_needed"],
                    "additionalProperties": False,
                    "properties": {
                        "topic": {"type": "string"},
                        "brief_a_session": {"type": "string"},
                        "brief_b_session": {"type": "string"},
                        "brief_a_signal": {"type": "string"},
                        "brief_b_signal": {"type": "string"},
                        "resolution_needed": {"type": "boolean"}
                    }
                }
            },
            "portfolio_recommendation": {
                "type": "string",
                "description": "2–3 sentence highest-leverage action for leadership."
            },
            "portfolio_confidence": {
                "type": "string",
                "enum": ["high", "medium", "low"]
            }
        }
    }
}

_PROMPT_PATH = Path(__file__).parent.parent / "prompt_versions" / "portfolio_synthesis_v1.0.txt"


def _load_system_prompt() -> str:
    return _PROMPT_PATH.read_text()


def synthesize(llm_context: str, client) -> dict:
    system_prompt = _load_system_prompt()

    response = client.messages.create(
        model=MODEL,
        max_tokens=MAX_TOKENS,
        system=system_prompt,
        tools=[SUBMIT_PORTFOLIO_BRIEF_TOOL],
        tool_choice={"type": "any"},
        messages=[{"role": "user", "content": llm_context}],
    )

    tool_block = next(b for b in response.content if b.type == "tool_use")
    result = tool_block.input
    return {
        "strategic_patterns": result["strategic_patterns"],
        "cross_pm_contradictions": result["cross_pm_contradictions"],
        "portfolio_recommendation": result["portfolio_recommendation"],
        "portfolio_confidence": result["portfolio_confidence"],
    }


# ── Meridian v2.0 ──────────────────────────────────────────────────────────────

MERIDIAN_PROMPT_VERSION = "meridian_v3.1"

TENSION_TYPES = [
    "METRIC_OWNERSHIP_OUTCOME_GAP",
    "INCENTIVE_PERPENDICULARITY",
    "PROXY_DIVERGENCE",
    "UNDECLARED_DEPENDENCY",
    "TEMPORAL_CAUSALITY_GAP",
    "CONFIDENCE_ASYMMETRY",
    "SEGMENT_FRAGMENTATION",
]

SUBMIT_MERIDIAN_BRIEF_TOOL = {
    "name": "submit_meridian_brief",
    "description": (
        "Submit the Meridian organizational intelligence brief. "
        "Detects strategic drift: the condition in which organizational confidence "
        "persists despite evidence divergence. Populate each field from cross-team "
        "signals only. Do not pad empty fields."
    ),
    "input_schema": {
        "type": "object",
        "required": [
            "organizational_hypotheses",
            "reinforcing_evidence",
            "contradictory_evidence",
            "hidden_operational_drivers",
            "local_optimization_patterns",
            "strategic_drift_assessment",
            "leadership_consequences",
            "recommended_interventions",
            "active_tension_summary",
            "portfolio_confidence",
            "cross_team_owners",
        ],
        "additionalProperties": False,
        "properties": {
            "organizational_hypotheses": {
                "type": "array",
                "description": (
                    "The dominant theories of change the organization is executing against. "
                    "Each hypothesis may be explicit (strategy memos, stated objectives) or implicit "
                    "(metric weighting, investment direction, confidence language). "
                    "Surface only hypotheses grounded in the provided team data."
                ),
                "items": {
                    "type": "object",
                    "required": ["statement", "source_teams", "reinforcement_count"],
                    "additionalProperties": False,
                    "properties": {
                        "statement": {
                            "type": "string",
                            "description": "The organizational hypothesis stated in one sentence.",
                        },
                        "source_teams": {
                            "type": "array",
                            "items": {"type": "string"},
                            "description": "Teams that hold or reinforce this hypothesis.",
                        },
                        "reinforcement_count": {
                            "type": "integer",
                            "minimum": 1,
                            "description": "Count of distinct team signals reinforcing this hypothesis.",
                        },
                    },
                },
            },
            "reinforcing_evidence": {
                "type": "array",
                "description": (
                    "Data across teams that makes the organizational hypothesis feel safe and "
                    "validated. This evidence is usually real — it explains why the organization "
                    "maintains the hypothesis."
                ),
                "items": {
                    "type": "object",
                    "required": ["claim", "sources"],
                    "additionalProperties": False,
                    "properties": {
                        "claim": {
                            "type": "string",
                            "description": "A specific evidence statement supporting an organizational hypothesis.",
                        },
                        "sources": {
                            "type": "array",
                            "items": {"type": "string"},
                            "description": "Session IDs of teams providing this evidence.",
                        },
                    },
                },
            },
            "contradictory_evidence": {
                "type": "array",
                "description": (
                    "Data that contradicts the dominant hypothesis but stays invisible, normalized, "
                    "or misclassified inside the organization. why_invisible must name the "
                    "structural cause — not 'teams didn't notice.'"
                ),
                "items": {
                    "type": "object",
                    "required": ["claim", "sources", "tension_type", "why_invisible"],
                    "additionalProperties": False,
                    "properties": {
                        "claim": {
                            "type": "string",
                            "description": "The contradicting evidence statement.",
                        },
                        "sources": {
                            "type": "array",
                            "items": {"type": "string"},
                            "description": "Session IDs of teams where this evidence appears.",
                        },
                        "tension_type": {
                            "type": "string",
                            "enum": TENSION_TYPES,
                            "description": (
                                "Primary organizational tension type from the Meridian taxonomy "
                                "that explains why this evidence stays invisible."
                            ),
                        },
                        "why_invisible": {
                            "type": "string",
                            "description": (
                                "The structural reason this evidence stays invisible, "
                                "consistent with the classified tension_type. "
                                "Name the specific system, boundary, ownership gap, or cycle."
                            ),
                        },
                    },
                },
            },
            "hidden_operational_drivers": {
                "type": "array",
                "description": (
                    "Factors that actually explain the outcome the organization is trying to "
                    "predict — signals absent from the current model because they cross team "
                    "boundaries, data systems, or measurement frameworks."
                ),
                "items": {
                    "type": "object",
                    "required": ["driver", "evidence", "tension_type", "why_missed"],
                    "additionalProperties": False,
                    "properties": {
                        "driver": {
                            "type": "string",
                            "description": "The operational factor driving the outcome.",
                        },
                        "evidence": {
                            "type": "string",
                            "description": "Signals that point to this driver.",
                        },
                        "tension_type": {
                            "type": "string",
                            "enum": TENSION_TYPES,
                            "description": (
                                "Primary organizational tension type explaining "
                                "why this driver was missed."
                            ),
                        },
                        "why_missed": {
                            "type": "string",
                            "description": (
                                "The structural reason this driver was never incorporated "
                                "into the organization's model."
                            ),
                        },
                    },
                },
            },
            "local_optimization_patterns": {
                "type": "array",
                "description": (
                    "How each team behaves rationally given its local view, while collectively "
                    "reinforcing the degrading assumption. Each team's local logic must be "
                    "genuinely defensible — the failure is structural, not human."
                ),
                "items": {
                    "type": "object",
                    "required": ["team", "local_logic", "portfolio_consequence"],
                    "additionalProperties": False,
                    "properties": {
                        "team": {
                            "type": "string",
                            "description": "The team name.",
                        },
                        "local_logic": {
                            "type": "string",
                            "description": (
                                "What the team sees and why their behavior is locally rational "
                                "and defensible given their information."
                            ),
                        },
                        "portfolio_consequence": {
                            "type": "string",
                            "description": (
                                "How that rational local behavior contributes to organizational "
                                "drift at the portfolio level."
                            ),
                        },
                    },
                },
            },
            "strategic_drift_assessment": {
                "type": "object",
                "description": (
                    "Assessment of the organizational drift condition. Strategic drift is "
                    "organizational confidence persisting despite evidence divergence — not "
                    "bad performance or model failure."
                ),
                "required": ["severity", "summary", "drift_vector", "confidence_basis", "active_tension_types"],
                "additionalProperties": False,
                "properties": {
                    "severity": {
                        "type": "string",
                        "enum": ["high", "medium", "low"],
                        "description": "Severity of the drift condition.",
                    },
                    "summary": {
                        "type": "string",
                        "description": (
                            "One paragraph — what is drifting and why. "
                            "Calm, specific, institutional in tone."
                        ),
                    },
                    "drift_vector": {
                        "type": "string",
                        "description": (
                            "The direction of divergence in one sentence "
                            "(e.g., 'Confidence is growing while economic dependency "
                            "is weakening in the highest-value cohort')."
                        ),
                    },
                    "confidence_basis": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "2–4 specific signals that anchor the drift assessment.",
                    },
                    "active_tension_types": {
                        "type": "array",
                        "items": {"type": "string", "enum": TENSION_TYPES},
                        "minItems": 1,
                        "description": (
                            "All tension types from the Meridian taxonomy that are actively "
                            "driving the drift. Minimum 1. List all that are genuinely active."
                        ),
                    },
                },
            },
            "leadership_consequences": {
                "type": "array",
                "items": {"type": "string"},
                "description": (
                    "What happens if the drift continues uninterrupted. Each statement must be "
                    "specific — name the cohort, the metric, the timeline if visible. "
                    "Not 'retention may decline' but the concrete mechanism and lag."
                ),
            },
            "recommended_interventions": {
                "type": "array",
                "description": (
                    "2–3 specific, decision-level actions that address the structural cause "
                    "identified in why_invisible or why_missed — not symptoms. "
                    "Name the metric, the decision-maker, the data source, the concrete action."
                ),
                "items": {
                    "type": "object",
                    "required": ["action", "rationale", "tension_addressed", "urgency"],
                    "additionalProperties": False,
                    "properties": {
                        "action": {
                            "type": "string",
                            "description": "The specific action to take.",
                        },
                        "rationale": {
                            "type": "string",
                            "description": "Why this intervention addresses the structural drift cause.",
                        },
                        "tension_addressed": {
                            "type": "string",
                            "enum": TENSION_TYPES,
                            "description": "The tension type this intervention directly resolves.",
                        },
                        "urgency": {
                            "type": "string",
                            "enum": ["immediate", "near_term", "monitor"],
                            "description": "Urgency level of the intervention.",
                        },
                    },
                },
            },
            "active_tension_summary": {
                "type": "string",
                "description": (
                    "One sentence naming the tension types in play and how they interact. "
                    "Written for a Director who has not read the full brief. "
                    "Example: 'Metric ownership gaps and segment fragmentation created the structural "
                    "conditions for proxy divergence to go undetected across three teams for two quarters.'"
                ),
            },
            "portfolio_confidence": {
                "type": "string",
                "enum": ["high", "medium", "low"],
                "description": (
                    "Confidence level based on signal quality and cross-team consistency. "
                    "high: multiple teams independently surface convergent or contradictory signals; "
                    "medium: partial overlap, mixed signal quality, or one structural cause inferred; "
                    "low: thin cross-team signal, or drift inferred from a single team's data."
                ),
            },
            "cross_team_owners": {
                "type": "array",
                "description": (
                    "Exactly 2 teams that own execution of the primary recommended intervention. "
                    "Only include teams explicitly named in recommended_interventions. "
                    "Each accountability must be a complete, self-contained phrase — "
                    "maximum 8 words, no ellipsis, no trailing clauses."
                ),
                "minItems": 2,
                "maxItems": 2,
                "items": {
                    "type": "object",
                    "required": ["team", "accountability"],
                    "additionalProperties": False,
                    "properties": {
                        "team": {
                            "type": "string",
                            "description": "Team name matching a team in local_optimization_patterns.",
                        },
                        "accountability": {
                            "type": "string",
                            "maxLength": 55,
                            "description": (
                                "What this team must do — 5 to 8 words, hard limit. "
                                "Good: 'define GMV capture rate as retention metric'. "
                                "Bad: 'conduct a joint review of payment concentration data with Finance'. "
                                "Write the core action only. No subclauses, no 'before X', no 'with Y team'."
                            ),
                        },
                    },
                },
            },
        },
    },
}

_MERIDIAN_PROMPT_PATH = Path(__file__).parent.parent / "prompt_versions" / "portfolio_synthesis_v3.1.txt"


def _load_meridian_prompt() -> str:
    return _MERIDIAN_PROMPT_PATH.read_text()


def synthesize_meridian(llm_context: str, client) -> dict:
    system_prompt = _load_meridian_prompt()

    response = client.messages.create(
        model=MODEL,
        max_tokens=MAX_TOKENS,
        system=system_prompt,
        tools=[SUBMIT_MERIDIAN_BRIEF_TOOL],
        tool_choice={"type": "any"},
        messages=[{"role": "user", "content": llm_context}],
    )

    tool_block = next(b for b in response.content if b.type == "tool_use")
    result = tool_block.input

    # Repair: ensure every intervention has required fields
    for item in result.get("recommended_interventions", []):
        if "urgency" not in item:
            item["urgency"] = "near_term"
        if "tension_addressed" not in item:
            item["tension_addressed"] = "METRIC_OWNERSHIP_OUTCOME_GAP"

    # Enforce word cap so the full UI sentence stays ≤ 30 words.
    # Sentence template: "Execution remains with the PM team, with {t1} accountable for {a1} and {t2} accountable for {a2}."
    # Fixed boilerplate = 8 + (n-1) "and"s + n×2 "accountable for" = 7 + 3n words.
    # Budget per accountability = floor((30 - boilerplate - team_name_words) / n), min 3.
    owners = result.get("cross_team_owners", [])
    if owners:
        n = len(owners)
        boilerplate = 7 + 3 * n
        team_name_words = sum(len(o.get("team", "").split()) for o in owners)
        per_cap = max(3, (30 - boilerplate - team_name_words) // n)
        for owner in owners:
            words = owner.get("accountability", "").split()
            if len(words) > per_cap:
                owner["accountability"] = " ".join(words[:per_cap])

    return {
        "organizational_hypotheses": result["organizational_hypotheses"],
        "reinforcing_evidence": result["reinforcing_evidence"],
        "contradictory_evidence": result["contradictory_evidence"],
        "hidden_operational_drivers": result["hidden_operational_drivers"],
        "local_optimization_patterns": result["local_optimization_patterns"],
        "strategic_drift_assessment": result["strategic_drift_assessment"],
        "leadership_consequences": result["leadership_consequences"],
        "recommended_interventions": result["recommended_interventions"],
        "active_tension_summary": result["active_tension_summary"],
        "portfolio_confidence": result["portfolio_confidence"],
        "cross_team_owners": result.get("cross_team_owners", []),
    }
