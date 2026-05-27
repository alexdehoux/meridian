# Meridian — Portfolio Synthesis

Cross-portfolio reasoning engine. Takes N discovery briefs → classifies organizational tension types → produces a strategic drift artifact with named findings, structural causes, and recommended decisions.

## What It Does

Multiple team perspectives come in. The synthesis layer holds all of them simultaneously, maps signals across team boundaries, and classifies each structural failure using a seven-type tension taxonomy. Different failure types require different interventions — the taxonomy determines the recommendation.

This is not a summarizer. A summary of five team reports is five summaries. Meridian finds what only exists when you hold all five at once: the contradictions, the undeclared dependencies, the metrics no team owns, the cohorts that fall between ownership boundaries.

## Architecture

```
N × Discovery Briefs (from 01-discovery)
    ↓
processors/aggregator.py  (deterministic Python)
  - Extracts brief summaries, maps cross-team signals, builds synthesis context
    ↓
agents/portfolio_agent.py  (Claude Sonnet)
  - Single LLM call → classify tension types → produce strategic drift artifact
  - active_tension_types[], drift_vector, structural_cause, portfolio_confidence
    ↓
validators/output_validator.py
  - Schema validation + confidence checks
    ↓
strategic_drift_artifact_v2.json
```

Phase A (aggregator) is deterministic Python. Phase B (portfolio agent) is the LLM. The split is intentional — the system does not trust the LLM to validate its own output. Eval scoring runs after synthesis, not inside it.

## Tension Taxonomy

Every finding must be classified as one of seven structural failure types. The classification determines the intervention.

| Type | What It Means |
|---|---|
| `METRIC_OWNERSHIP_OUTCOME_GAP` | A team measures a proxy but doesn't own the outcome it predicts |
| `INCENTIVE_PERPENDICULARITY` | Two teams execute rationally against goals that conflict at portfolio level |
| `PROXY_DIVERGENCE` | Multiple teams measure different proxies for the same outcome; none measure it directly |
| `UNDECLARED_DEPENDENCY` | One team's plan assumes a deliverable another team has never committed to |
| `TEMPORAL_CAUSALITY_GAP` | A leading indicator and lagging revenue signal run on different measurement cycles |
| `CONFIDENCE_ASYMMETRY` | A real but weak signal is structurally overwhelmed by strong confidence language from other teams |
| `SEGMENT_FRAGMENTATION` | A customer cohort falls between two teams' ownership boundaries — no team owns the error |

## Run

```bash
export ANTHROPIC_API_KEY=your_key_here
cd intelligence/00-portfolio-synthesis/

.venv/bin/python portfolio_synthesis_layer.py \
  --briefs path/to/brief1.json path/to/brief2.json \
  --output-dir outputs/meridian
```

Minimum 2 briefs required. For the Retention Theory demo, use the six discovery briefs in `../01-discovery/outputs/strategic-drift/`.

## Evals

Three test cases, four scored dimensions, three hard gates. Current composite: 0.806 — Cleared.

```bash
source .venv/bin/activate
python evals/run_evals.py
```

Full eval documentation: `docs/evals-and-guardrails.md`

## Tests

```bash
.venv/bin/pytest tests/ -v
```
