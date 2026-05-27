# Meridian UI

Director-facing interface for the Meridian organizational intelligence layer. Five team perspectives on the left, cross-portfolio synthesis in the center, leadership summary and recommended action on the right.

## Setup

```bash
# 1. Install dependencies
npm install

# 2. Set your Anthropic API key — copy the example file and fill it in
cp .env.local.example .env.local
# open .env.local and replace the placeholder with your key

# 3. Start the dev server
npm run dev
```

Open [http://localhost:3000/meridian](http://localhost:3000/meridian).

## Views

- **Inputs** — The five team signal bundles feeding the current synthesis run
- **Synthesis** — The live strategic drift artifact: organizational hypotheses, contradictory evidence, hidden operational drivers, tension classification
- **Leadership** — Executive-ready summary with drift vector, consequences, and recommended interventions
- **Guardrails** — Eval results: composite score, hard gate status, cross-run consistency across the three synthesis runs

## Architecture

- `app/meridian/page.tsx` — main route
- `components/meridian/` — four view components plus layout
- `app/api/run-discovery/` — streams SSE from the 01-discovery Python subprocess
- `app/api/run-portfolio/` — streams SSE from the 00-portfolio-synthesis Python subprocess
- `app/api/meridian-artifact/` — reads the latest synthesis artifact from disk
- `app/api/eval-results/` — reads the latest eval result from disk
- `lib/meridian-demo.ts` — demo data for the canonical Retention Theory scenario
