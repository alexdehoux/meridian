# Meridian

**An organizational intelligence layer for product leaders.**

I spent years watching the same pattern: five teams, solid data, green dashboards — and an org-level conclusion that was wrong. The signal that would have caught it existed. It lived at the intersection of team boundaries, where no single PM had ownership and no process was designed to look. I built Meridian to see if AI could hold what the structure prevented any individual from seeing.

---

## The Problem It Solves

At director scale, a product organization generates five independent partial views of user reality per sprint. Those views are synthesized in isolation, reported in isolation, and acted on in isolation. The contradictions between them — the signal that only exists when you hold all five simultaneously — never surfaces.

Standing reviews don't fix this. They surface the contradiction for ninety minutes, then produce action items that drift.

Meridian holds all five perspectives at once, reasons across team boundaries without organizational incentives or ownership constraints, and produces a synthesis no single team could produce alone.

---

## Demo Scenario: The Retention Theory Problem

**The setup:** A commerce platform with $200M+ ARR. Five teams, all with green metrics. Mid-market push underway.

**The wrong theory the org is executing against:** Feature adoption → engagement → retention. Each team's data supports it. The cross-portfolio picture refutes it.

| Team | What their data shows | What it actually means |
|------|----------------------|----------------------|
| SMB Growth | Activation rate up 23% | Driven by $200K+ GMV merchants in their last positive spike before departure |
| Mid-Market | 84% logo retention | GMV capture rate declined from 71% → 49%; phantom retention masking partial churn |
| Merchant Intelligence | 71% precision retention model | Systematically wrong for $300K+ cohort; residuals documented, never investigated |

**What Meridian surfaces:** Four organizational blind spots — a redundancy (two teams building the same health score with the same flaw), a contradiction (the activation strategy optimizes for pre-churn behavior), a dependency (the correct model requires Platform Engineering data no PM can access), and a gap ($300K–$1.2M true-GMV merchants on the wrong success motion, undercounted in platform data).

No single team could see this. The structure prevented it.

---

## Architecture

Two-phase design with a hard boundary between deterministic and probabilistic reasoning:

```
intelligence/
├── 01-discovery/          Per-team signal extraction
│                          Structured inputs → typed schema → discovery brief
│
└── 00-portfolio-synthesis/ Cross-portfolio reasoning
                           5 briefs in → tension classification → strategic drift artifact
```

**01-discovery** runs once per team. It takes a structured signal bundle — metrics, operational signals, hypotheses, assumptions — and produces a typed discovery brief. Deterministic validation at input and output. Schema-versioned.

**00-portfolio-synthesis** runs across all briefs simultaneously. It uses a tension taxonomy to classify what type of organizational failure created each blind spot: metric ownership gaps, proxy divergence, incentive misalignment, undeclared dependencies. Different failures require different interventions — the taxonomy determines the recommendation.

**meridian-ui** is the director-facing interface: a left sidebar navigates four views — Inputs (the five team perspectives), Synthesis (cross-portfolio analysis), Leadership View (decision and recommendation), and Guardrails (eval results and hard gate status).

![Inputs — five team perspectives](docs/assets/inputs-view.png)

![Synthesis — cross-portfolio analysis](docs/assets/synthesis-view.png)

![Leadership View — decision and recommendation](docs/assets/leadership-view.png)

---

## Eval Results

The portfolio synthesis layer is evaluated across three test cases: a null case (clean data — Meridian must stay quiet), the Retention Theory canonical scenario, and an Enterprise Expansion scenario testing a B2B motion failure. Four scored dimensions — classification coherence, explanation specificity, leadership consequence quality, and cross-run consistency — plus three hard gates that override the composite score.

The rubric is designed to produce scores in the 0.70–0.88 range, not 1.0. A system that scores 1.0 on its own evals is measuring the wrong things.

Run the evals: `intelligence/00-portfolio-synthesis/evals/run_evals.py`

![Guardrails — eval results and hard gate status](docs/assets/guardrails-view.png)

---

## Repo Structure

```
Meridian/
├── THESIS.md                        Design rationale and architectural commitments
├── intelligence/
│   ├── 01-discovery/                Per-team signal extraction agent
│   └── 00-portfolio-synthesis/      Cross-portfolio synthesis + eval framework
├── meridian-ui/                     Next.js director interface
├── sample-data/
│   └── strategic-drift/             Five team bundles for the Retention Theory scenario
└── docs/
    └── evals-and-guardrails.md
```

---

## Running It

**Prerequisites:** Python 3.11+, Node 18+, an Anthropic API key ([get one here](https://console.anthropic.com/))

**Step 1 — Set your API key**

For the UI, copy the example env file and fill it in:
```bash
cp meridian-ui/.env.local.example meridian-ui/.env.local
# then open meridian-ui/.env.local and replace the placeholder with your key
```

For Python scripts (evals, synthesis layer), export it in your shell:
```bash
export ANTHROPIC_API_KEY=your_key_here
```

**Step 2 — Run the UI**
```bash
cd meridian-ui
npm install
npm run dev
# → http://localhost:3000/meridian
```

**Step 3 — Run evals (optional)**
```bash
cd intelligence/00-portfolio-synthesis
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python evals/run_evals.py
```

**Step 4 — Run portfolio synthesis directly (optional)**
```bash
cd intelligence/00-portfolio-synthesis
python portfolio_synthesis_layer.py --mode meridian --briefs <brief1.json> <brief2.json> --output-dir outputs/meridian
```

---

## Design Rationale

→ [THESIS.md](./THESIS.md) — the org problem, the architectural commitments, and what Meridian deliberately does not do.
