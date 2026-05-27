# Meridian — Discovery

**Version:** v1.1 | **Model:** claude-sonnet-4-6

First stage of the Meridian pipeline. Ingests a signal bundle (interviews, support tickets, behavioral data, internal signals) per team and produces a typed discovery brief. Those briefs feed into `00-portfolio-synthesis`, where Meridian reasons across all team perspectives simultaneously.

A discovery brief is not the output — it is the input to the synthesis. Its value comes from being structured and schema-validated, which makes cross-team comparison deterministic rather than interpretive.

## Quick Start

    python3 -m venv .venv && source .venv/bin/activate
    pip install -r requirements.txt
    export ANTHROPIC_API_KEY=your_key_here
    python3 discovery_loop.py --input inputs/sample_signal_bundle.json

Output is written to `outputs/discovery_brief_<timestamp>.json`.

## How It Works

1. **Input validation** — Schema check + minimum signal count check. Sparse inputs (< 5 external signals) block recommendation sections and flag for human review.
2. **Step 1: Theme extraction** — LLM extracts themes independently per source type. Verbatim quotes only. No cross-referencing in this step.
3. **Step 2: Cross-reference** — LLM cross-references themes across source types, finds contradictions between external and internal signals, maps gaps to roadmap.
4. **Grounding check** — Second LLM pass audits every evidence field against the original signals. Unsupported claims are removed.
5. **Schema validation** — Output validated against `schemas/discovery_brief_v1.json`. Invalid output downgrades confidence to "low".
6. **Memory + observability** — Cycle appended to `memory/system_memory.json`. Eval stats appended to `observability/eval_trends.json`.

## Confidence Levels

| Level | Meaning |
|---|---|
| `high` | >= 8 external signals, behavioral + attitudinal mix present |
| `medium` | 5-7 external signals, or attitudinal-only |
| `low` | < 5 external signals OR schema validation failed OR grounding check failed |

`low` confidence always triggers `human_review_required: true`.

## Human Review Required When

- Any contradiction with `severity: critical`
- `confidence_level: low`
- `grounding_check_passed: false`
- Signal counts below minimum threshold
- Any finding implicates regulatory or compliance surface area

**Briefs with `human_review_required: true` must not be used as inputs to downstream synthesis without human sign-off.**

## Failure Modes

**Garbage-in amplification.** Sanitized meeting notes remove real conflicts. Raw, unfiltered input is required. See `inputs/good_input_guide.md`.

**Sparse signal fabrication risk.** Below 5 external signals, the LLM may generate plausible-sounding themes from thin evidence. The sparse signal handler blocks recommendation sections before this can occur.

**Attitudinal-only blindness.** Interview notes without behavioral confirmation are insufficient for high-stakes prioritization. Signal class is tracked and labeled in every output.

**Contradiction false positives.** Two signals using different language for the same thing may be flagged as contradictions. Human review on contradiction precision is the calibration mechanism.

## Eval Dataset

Three golden test cases in `eval_datasets/`:

| Case | Signal count | Expected output |
|---|---|---|
| `tc_001_high_signal.json` | 12 external, 4 internal | high confidence, >= 1 critical contradiction |
| `tc_002_medium_signal.json` | 5 external, 2 internal | medium confidence, no critical contradictions |
| `tc_003_sparse_signal.json` | 3 external, 1 internal | low confidence, blocked recommendations, human review required |

## Running Tests

    pytest tests/ -v
