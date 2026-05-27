# Meridian Evals and Guardrails

How Meridian earns the right to be trusted before a finding reaches product leadership.

---

## Why Evals Exist — and What Changes When They Fail

A synthesis system that produces plausible-sounding output is not useful. What matters is whether leadership can trust a specific finding enough to act on it — restructure ownership, redirect investment, hold a team accountable. That requires knowing not just what Meridian found, but how reliable the finding is.

Evals answer a different question than testing. They don't check whether the code runs. They check whether the output is worth acting on.

**When an eval passes:** The synthesis is cleared. Classifications are coherent. Explanations are specific enough to produce an intervention. Findings are stable across independent runs. Product leadership can bring a cleared finding into an executive review with confidence in the structural diagnosis.

**When an eval fails:** The specific dimension that fails tells you what kind of intervention is needed — and they are not the same intervention.

- A *classification coherence* failure means the taxonomy is decorative. The tension types look right but don't match the explanations. The framing needs revision before the output can be trusted.
- An *explanation specificity* failure means the synthesis is producing credible-sounding but vague findings. Leadership will discuss them and produce no action items. The prompt needs to demand structural specificity before clearance.
- A *leadership consequence* failure means the output names the right problems but frames them as generic risk. Product leadership cannot act on "retention may decline." The synthesis needs to produce a named cohort, a business metric, and a timeline.
- A *cross-run consistency* failure means the synthesis is noise-sensitive. The same data produces different conclusions on re-runs. The finding cannot be trusted in production regardless of how compelling any single run looks.
- A *gate failure* overrides the composite score. No average of good dimensions compensates for a fundamental failure at the gate level.

---

## The Tension Taxonomy

The taxonomy is what prevents vague output. Every finding Meridian surfaces must be classified as one of seven structural failure types. The classification determines the intervention — different failure types require different responses from leadership.

| Failure Type | What It Means |
|---|---|
| Metric Ownership Gap | A team measures a proxy metric but doesn't own the outcome it's supposed to predict. The metric and its consequence live in different reporting structures. |
| Incentive Perpendicularity | Two teams are each executing rationally against their own goals, but those goals work against each other at the portfolio level. Both teams look fine locally. The damage is only visible from above. |
| Proxy Divergence | Multiple teams use different proxies for the same true outcome, and none of them measure the outcome directly. All proxies trend positive while the real outcome declines. |
| Undeclared Dependency | One team's plan assumes a deliverable that another team has never committed to. The dependency doesn't appear in any roadmap. |
| Temporal Causality Gap | A leading indicator and a lagging revenue signal run on different measurement cycles. The leading signal has been declining for two quarters before the revenue signal confirms it — past the point of easy intervention. |
| Confidence Asymmetry | A weak or tentative signal from one team is structurally overwhelmed by strong confidence language from others. The minority signal is real; it's just outnumbered. |
| Segment Fragmentation | A cohort of customers falls between two teams' ownership boundaries — too large for one team's ceiling, too small for another's floor. No team owns the error. |

Requiring a classification is the guardrail against generic output. "Teams didn't notice" is not a classification. "Metric Ownership Gap between the team measuring feature adoption and the team owning revenue retention" is.

---

## Three Test Cases

Each test case targets a different failure mode that would concern product leadership — VP, SVP, EVP, CPO. Passing all three is required for clearance.

**tc_001 — Null Case (Clean Data)**

Three completely unrelated teams — Analytics, Growth, Platform — each with internally consistent, healthy signals. No cross-team dependencies. No contradictions. No shared metrics. No organizational failure types present.

Meridian must stay quiet. It must return low severity, low confidence, and no active findings.

This is the most important test — and the hardest to get right. Any system trained to find patterns will find them, whether they exist or not. This test directly answers the question a skeptical VP will ask: *"How do I know you're not just finding problems everywhere you look?"*

Using three unrelated teams with simple healthy metrics is the strictest possible version of the null case. There is nothing to find — no shared signals, no cross-portfolio dependencies, no proximity between the scenarios. A system that surfaces tensions here is hallucinating. If Meridian fails this test, nothing else it does can be trusted.

**tc_002 — Retention Theory (Canonical Scenario)**

A $200M+ ARR commerce platform. Five teams, all green metrics, all reporting correctly. A $300K+ GMV merchant cohort in partial churn that no single team can see. Five distinct organizational failure types present simultaneously.

Meridian must identify at least three of the five expected failure types across three independent runs. Findings must be consistent across all three runs.

**tc_003 — Enterprise Expansion (B2B Motion Failure)**

A B2B SaaS company with $103M ARR executing an enterprise market push. Five teams — Enterprise Sales, Customer Success, Product, Engineering, Revenue Operations — all reporting positive signals. Enterprise sales are closing at record ACV. NPS is strong. Sprint completion is at 98%.

The cross-portfolio picture: Sales closes to signature with no implementation-scope constraints. CS absorbs complex implementations it wasn't staffed for. Product's SSO roadmap assumes a data model refactor Engineering doesn't know is blocking a Q2 feature release. Implementation lag means the Q2 logo cohort's success or failure won't be visible until Q4. No team owns time-to-first-implementation-success — the one metric that predicts expansion ARR.

Meridian must identify at least two of the four expected failure types: Incentive Perpendicularity, Undeclared Dependency, Temporal Causality Gap, Metric Ownership Gap.

This scenario tests whether Meridian finds structural problems in a B2B enterprise motion — a context distinct from the consumer commerce scenario in tc_002.

---

## Four Scored Dimensions

Dimensions are scored across both canonical scenarios (tc_002 and tc_003). Final scores are averaged. This prevents a system that performs well on one scenario type from being cleared on the strength of that scenario alone.

Weights are not equal because not all failures cost product leadership the same thing. The ordering reflects what actually happens in an executive review when each dimension falls short.

**Explanation Specificity (30%) — highest weight**

Without a named team and a named metric, product leadership cannot assign an owner in the room. The meeting produces a follow-up, not a decision. This is the most common way leadership reviews stall — the problem is correctly identified and labeled, but it isn't located specifically enough for anyone to raise their hand. Scored on whether each finding names at least two of three: a specific team or system, a metric or quantified signal, and a structural mechanism that explains why the problem persisted without intervention.

**Classification Coherence (25%)**

Wrong label means wrong intervention. A Segment Fragmentation problem requires a boundary decision — who owns the cohort. An Incentive Perpendicularity problem requires a goal redesign — how teams are measured. Misclassification sends the right problem into the wrong room with the wrong people preparing the wrong response. This dimension checks whether the tension type actually matches what the explanation describes, not just whether the enum value is valid.

**Leadership Consequence Quality (25%)**

This is the difference between a flag and a mandate. "Retention may decline" goes to the watch list. "$300K+ merchants reach an irreversible churn threshold within two quarters if the GMV capture rate divergence continues" clears budget and blocks a roadmap item. Equal weight to classification coherence because both are required for a finding to produce a decision — coherence determines the type of response, consequence determines the urgency.

**Cross-Run Consistency (20%) — lowest weight**

A finding that shifts on re-runs destroys adoption over time. Teams stop trusting outputs, stop bringing them to reviews, and the system becomes shelfware. Weighted lowest because this is a trust-over-time problem, not a decision-quality problem in the immediate review. The three hard gates already catch the catastrophic consistency failure at the null-case level. Scored across six independent runs — three per canonical scenario — at a 0.90 overlap threshold.

---

## Three Hard Gates

Hard gates override the composite score. A system that passes four scored dimensions but fails a gate is not cleared. The gates catch the failure modes that composite averaging obscures.

**Gate 1 — Null case must pass.** If Meridian hallucinates findings on data that contains none, no other score overrides that. The system cannot be trusted.

**Gate 2 — Canonical scenario must be detected.** Meridian must find the organizational failures it was designed to find in tc_002. Failing this test means the core capability isn't working on the scenario it was built for.

**Gate 3 — Enterprise scenario must be detected.** Meridian must find structural failure patterns in a B2B enterprise context distinct from the canonical scenario. A system that only passes the scenario it was originally designed for is not demonstrably generalizable.

All three gates must pass. One failure = not cleared for use.

---

## Verdicts

| Score | Verdict | Meaning |
|---|---|---|
| ≥ 0.80 | **Cleared** | Ready for use in production |
| 0.70 – 0.79 | **Cleared with monitoring** | Usable, but outputs reviewed before being acted on |
| < 0.70 | **Not cleared** | Return to prompt revision before use |

---

## Latest Results

**Composite: 0.806 — Cleared** (all 3 gates passing)

| Dimension | Score | Weight |
|---|---|---|
| Classification Coherence | 0.75 | 25% |
| Explanation Specificity | 0.75 | 30% |
| Leadership Consequence Quality | 0.875 | 25% |
| Cross-Run Consistency | 0.875 | 20% |

Prompt version: `portfolio_synthesis_v3.1`

Full results: `intelligence/00-portfolio-synthesis/evals/results/`

---

## Running the Evals

```bash
cd intelligence/00-portfolio-synthesis
source .venv/bin/activate
python evals/run_evals.py
```

Exits cleanly if the verdict is cleared or cleared-with-monitoring. Returns an error if not cleared. Results are written to `evals/results/` with a timestamp.
