"use client";

import { useEffect, useState } from "react";

// ── Types ────────────────────────────────────────────────────────────────────

type RunResult   = { run: number; active_tension_types: string[]; severity: string; portfolio_confidence: string };
type GateResult  = { pass: boolean; score?: number; expected_detected_count?: number; severity?: string; tensions_detected?: string[] };
type EvalResults = {
  schema_version: string;
  generated_at: string;
  prompt_version: string;
  dimension_scores: Record<string, number>;
  composite_score: number;
  hard_gates: Record<string, GateResult>;
  all_gates_pass: boolean;
  verdict: string;
  tc_002_runs: RunResult[];
  tc_003_runs?: RunResult[];
};

// ── Content definitions ───────────────────────────────────────────────────────

const VERDICT = {
  ship:                { label: "Ready to ship",               sub: "All quality gates clear.", color: "var(--g-green)", dimColor: "rgba(16,185,129,0.12)", border: "rgba(16,185,129,0.25)" },
  ship_with_monitoring:{ label: "Ship with monitoring",        sub: "Quality gaps need active watching.", color: "#F59E0B", dimColor: "rgba(245,158,11,0.12)", border: "rgba(245,158,11,0.25)" },
  do_not_ship:         { label: "Not ready to ship",           sub: "One or more gates failed.", color: "var(--g-red)",   dimColor: "rgba(239,68,68,0.12)",  border: "rgba(239,68,68,0.25)"  },
};

const TESTS: Record<string, {
  name: string; tag: string; tagline: string;
  scenario: string; ifFails: string;
  getMetric: (g: GateResult) => { value: string; label: string };
}> = {
  null_case_gate: {
    name: "The Quiet Test",
    tag: "tc_001",
    tagline: "Can Meridian stay silent when nothing is wrong?",
    scenario: "Three healthy teams, no cross-team problems. Meridian must output nothing.",
    ifFails: "Treat all synthesis briefs as suspect. Don't act until fixed.",
    getMetric: (g) => ({
      value: (g.tensions_detected?.length ?? 0) === 0 ? "0" : `${g.tensions_detected?.length}`,
      label: (g.tensions_detected?.length ?? 0) === 0 ? "false alarms" : "false alarm(s) raised",
    }),
  },
  canonical_scenario_gate: {
    name: "The Core Case",
    tag: "tc_002",
    tagline: "Can Meridian detect real drift hidden across 6 teams?",
    scenario: "Six locally healthy teams. A critical GMV decline in the top merchant cohort is invisible to any single team.",
    ifFails: "Core detection is broken. Pause all leadership synthesis reviews.",
    getMetric: (g) => ({
      value: `${g.expected_detected_count ?? 0} / 5`,
      label: "structural problems surfaced",
    }),
  },
  enterprise_scenario_gate: {
    name: "The Stretch Case",
    tag: "tc_003",
    tagline: "Does Meridian generalize beyond its core scenario?",
    scenario: "B2B SaaS. Sales velocity outpacing implementation capacity. Expansion ARR won't surface until it's too late.",
    ifFails: "Don't trust findings outside Retention Theory-type dynamics.",
    getMetric: (g) => ({
      value: `${g.expected_detected_count ?? 0} / 4`,
      label: "failure patterns identified",
    }),
  },
};

const QUALITY_CONSEQUENCE: Record<string, string> = {
  classification_coherence:       "At this score — verify the failure type before designing a response.",
  explanation_specificity:        "At this score — correctly typed but not fully located. One conversation typically surfaces the owner.",
  leadership_consequence_quality: "At this score — can frame the conversation, not yet clear budget.",
  cross_run_consistency:          "At this score — confirm individual findings across runs before acting.",
};

function generateNarrative(results: EvalResults): { what: string; soWhat: string; nowWhat: string } {
  const gates       = Object.entries(results.hard_gates);
  const failedGates = gates.filter(([, g]) => !g.pass).map(([k]) => k);
  const dimScores   = Object.entries(results.dimension_scores).sort(([, a], [, b]) => a - b);
  const [lowestId, lowestScore] = dimScores[0] ?? ["", 0];
  const lowestName  = QUALITY.find(q => q.id === lowestId)?.name ?? lowestId;

  if (failedGates.includes("null_case_gate")) return {
    what:    "Meridian is producing false positives — it's finding drift in organizations that have none.",
    soWhat:  "Every synthesis brief it generates is suspect. The system cannot distinguish real signal from noise.",
    nowWhat: "Do not use Meridian output in any leadership review until the Quiet Test passes.",
  };

  if (failedGates.includes("canonical_scenario_gate")) return {
    what:    "Meridian's core detection capability has broken — it can't find the cross-team drift it was built for.",
    soWhat:  "Failure on the primary use case means the detection engine itself is unreliable, not just a gap in coverage.",
    nowWhat: "Pause all leadership synthesis reviews. Fix the detection engine before resuming.",
  };

  if (failedGates.includes("enterprise_scenario_gate")) return {
    what:    "Meridian works on its core scenario but hasn't proven it generalizes to other organizational failure types.",
    soWhat:  "A system that only works in one context provides false confidence when applied elsewhere.",
    nowWhat: "Limit use to Retention Theory-type dynamics. Flag any output on different org contexts as unvalidated.",
  };

  if (results.verdict === "ship") return {
    what:    "Meridian's core promise is validated — it detects real cross-team drift and stays quiet when there's nothing to find.",
    soWhat:  "All quality dimensions clear threshold. Findings are specific enough to act on directly without additional interpretation.",
    nowWhat: "Synthesis briefs can go directly to leadership review as decision-ready inputs.",
  };

  // ship_with_monitoring — all gates pass, quality gap exists
  return {
    what:    `All three behavioral checks pass. The ${Math.round(results.composite_score * 100)}/100 output quality score reflects how specific, actionable, and stable findings are once surfaced.`,
    soWhat:  lowestScore < 0.70
      ? `${lowestName} is the gap — findings are correctly typed but not fully located. One follow-up conversation typically surfaces the owner.`
      : "Strong enough to set a leadership agenda. Not yet cleared for autonomous use — a review step is needed.",
    nowWhat: "Use briefs to decide which cross-portfolio conversations to convene. The brief frames the problem; team leads fill in the ownership specifics.",
  };
}

const QUALITY: Array<{ id: string; name: string; desc: string; weight: number }> = [
  { id: "classification_coherence",       name: "Correct Diagnosis",  desc: "Wrong label, wrong room — the right problem gets the wrong intervention.",             weight: 25 },
  { id: "explanation_specificity",        name: "Actionability",       desc: "No named owner means no decision — the problem is identified but not assigned.",       weight: 30 },
  { id: "leadership_consequence_quality", name: "Business Impact",     desc: "A flag vs. a mandate: named cohort, quantified impact, timeline.",                    weight: 25 },
  { id: "cross_run_consistency",          name: "Stability",           desc: "Inconsistent findings erode adoption — affects trust over time, not the immediate call.", weight: 20 },
];

// ── Sub-components ────────────────────────────────────────────────────────────

function TensionMatrix({ runs }: { runs: RunResult[] }) {
  const all = Array.from(new Set(runs.flatMap(r => r.active_tension_types))).sort();
  if (!all.length) return <p className="text-[12px] py-2" style={{ color: "var(--g-text-muted)" }}>No tensions detected across all runs — correct for this scenario.</p>;

  const ABBR: Record<string, string> = {
    METRIC_OWNERSHIP_OUTCOME_GAP: "Metric → Outcome Gap",
    INCENTIVE_PERPENDICULARITY:   "Incentive Misalignment",
    PROXY_DIVERGENCE:             "Proxy Divergence",
    UNDECLARED_DEPENDENCY:        "Undeclared Dependency",
    TEMPORAL_CAUSALITY_GAP:       "Timing Blind Spot",
    CONFIDENCE_ASYMMETRY:         "Confidence Asymmetry",
    SEGMENT_FRAGMENTATION:        "Segment Fragmentation",
  };

  return (
    <div className="rounded-lg overflow-hidden" style={{ border: "1px solid var(--g-border-soft)", backgroundColor: "rgba(255,255,255,0.015)" }}>
      <div className="grid px-4 py-2 border-b" style={{ gridTemplateColumns: "1fr 52px 52px 52px", borderColor: "var(--g-border-soft)" }}>
        <span className="text-[10px] font-semibold uppercase tracking-widest" style={{ color: "var(--g-text-muted)" }}>Problem Type</span>
        {runs.map(r => <span key={r.run} className="text-[10px] font-mono text-center" style={{ color: "var(--g-text-muted)" }}>Run {r.run}</span>)}
      </div>
      {all.map((t, i) => {
        const count  = runs.filter(r => r.active_tension_types.includes(t)).length;
        const stable = count === runs.length;
        const dotColor = stable ? "var(--g-green)" : count > 0 ? "#F59E0B" : "rgba(255,255,255,0.15)";
        return (
          <div key={t} className="grid items-center px-4 py-2" style={{ gridTemplateColumns: "1fr 52px 52px 52px", borderBottom: i < all.length - 1 ? "1px solid var(--g-border-soft)" : "none" }}>
            <span className="text-[12px] pr-4" style={{ color: stable ? "var(--g-text-secondary)" : "var(--g-text-muted)" }}>
              {ABBR[t] ?? t.replace(/_/g, " ")}
            </span>
            {runs.map(r => {
              const hit = r.active_tension_types.includes(t);
              return (
                <div key={r.run} className="flex justify-center">
                  <div className="w-2 h-2 rounded-full" style={{ backgroundColor: hit ? dotColor : "transparent", border: `1.5px solid ${hit ? dotColor : "rgba(255,255,255,0.10)"}` }} />
                </div>
              );
            })}
          </div>
        );
      })}
      <div className="flex items-center gap-4 px-4 py-2 border-t" style={{ borderColor: "var(--g-border-soft)", backgroundColor: "rgba(0,0,0,0.2)" }}>
        <span className="text-[10px]" style={{ color: "var(--g-text-muted)" }}>
          <span className="inline-block w-2 h-2 rounded-full mr-1.5 align-middle" style={{ backgroundColor: "var(--g-green)" }} />
          Found in all runs
        </span>
        <span className="text-[10px]" style={{ color: "var(--g-text-muted)" }}>
          <span className="inline-block w-2 h-2 rounded-full mr-1.5 align-middle" style={{ backgroundColor: "#F59E0B" }} />
          Inconsistent
        </span>
        <span className="text-[10px]" style={{ color: "var(--g-text-muted)" }}>
          <span className="inline-block w-2 h-2 rounded-full mr-1.5 align-middle border" style={{ borderColor: "rgba(255,255,255,0.15)" }} />
          Not found
        </span>
      </div>
    </div>
  );
}

// ── Main component ────────────────────────────────────────────────────────────

export default function GuardrailsView() {
  const [results, setResults] = useState<EvalResults | null>(null);
  const [loading, setLoading] = useState(true);
  const [error,   setError]   = useState(false);

  useEffect(() => {
    fetch("/api/eval-results")
      .then(r => r.ok ? r.json() : Promise.reject())
      .then(d  => { setResults(d); setLoading(false); })
      .catch(() => { setError(true); setLoading(false); });
  }, []);

  if (loading) return <div className="px-8 py-8 text-[13px]" style={{ color: "var(--g-text-muted)" }}>Loading…</div>;
  if (error)   return (
    <div className="px-8 py-8">
      <p className="text-[13px]" style={{ color: "var(--g-text-muted)" }}>No results. Run <code className="text-[12px] px-1.5 py-0.5 rounded" style={{ backgroundColor: "rgba(255,255,255,0.05)" }}>evals/run_evals.py</code> first.</p>
    </div>
  );
  if (!results) return null;

  const vs     = VERDICT[results.verdict as keyof typeof VERDICT] ?? VERDICT.do_not_ship;
  const pct    = Math.round(results.composite_score * 100);
  const gates  = Object.entries(results.hard_gates);
  const allPass = gates.every(([, g]) => g.pass);

  const scenarios = [
    { key: "canonical_scenario_gate",  label: "Core Case",    id: "tc_002", runs: results.tc_002_runs ?? [], desc: "Six locally healthy teams. Drift is hidden at the cross-team level." },
    { key: "enterprise_scenario_gate", label: "Stretch Case", id: "tc_003", runs: results.tc_003_runs ?? [], desc: "B2B enterprise failure mode — sales velocity vs. implementation capacity." },
  ].filter(s => s.runs.length > 0);

  const narrative = generateNarrative(results);
  const directorItems = [
    { label: "What",     text: narrative.what    },
    { label: "So what",  text: narrative.soWhat  },
    { label: "Now what", text: narrative.nowWhat },
  ];

  return (
    <div className="px-8 py-6">
      <div className="mb-8">
        <h1
          className="font-semibold leading-[1.2] tracking-[-0.01em] mb-2"
          style={{ color: "var(--g-text-primary)", fontSize: "clamp(1.25rem, 2.5vw, 1.85rem)" }}
        >
          Guardrails
        </h1>
        <p className="text-sm leading-relaxed" style={{ color: "var(--g-text-muted)" }}>
          Three behavioral tests and four quality dimensions. Run before any leadership review.
        </p>
      </div>
      <div className="grid gap-5 items-start" style={{ gridTemplateColumns: "3fr 2fr" }}>

        {/* ── LEFT: OVERALL RATING + LEADERSHIP READ + EVALUATION TESTS ─── */}
        <div className="flex flex-col gap-5">

          {/* Overall Rating */}
          <div className="rounded-2xl overflow-hidden" style={{ backgroundColor: "rgba(139,92,246,0.08)", border: "1px solid rgba(139,92,246,0.2)" }}>
            <div className="flex items-center justify-between px-6 py-4">
              <div>
                <div className="flex items-center gap-2.5 mb-1">
                  <div className="w-2 h-2 rounded-full" style={{ backgroundColor: vs.color }} />
                  <span className="text-[13px] font-semibold tracking-tight" style={{ color: vs.color }}>
                    {vs.label}
                  </span>
                </div>
                <p className="text-[11px]" style={{ color: "var(--g-text-muted)" }}>
                  {vs.sub} · {allPass ? "All 3 behavioral gates pass" : `${gates.filter(([,g])=>g.pass).length} of 3 behavioral gates pass`}
                </p>
              </div>
              <div className="text-right">
                <p className="text-[10px] font-semibold uppercase tracking-[0.12em] mb-1" style={{ color: "var(--g-text-muted)" }}>Output quality</p>
                <div className="flex items-baseline gap-1 justify-end mb-1.5">
                  <span className="text-[42px] font-mono font-bold leading-none tabular-nums" style={{ color: vs.color }}>{pct}</span>
                  <span className="text-[14px] font-mono" style={{ color: vs.color, opacity: 0.5 }}>/100</span>
                </div>
                <div className="flex items-center gap-2 justify-end mb-1.5">
                  <span className="text-[10px] font-mono" style={{ color: "var(--g-text-subtle)" }}>ship ≥ 80</span>
                  <div className="w-[120px] h-[4px] rounded-full relative overflow-hidden" style={{ backgroundColor: "rgba(255,255,255,0.08)" }}>
                    <div style={{ width: `${pct}%`, height: "100%", backgroundColor: vs.color, borderRadius: 9999 }} />
                    <div style={{ position: "absolute", left: "80%", top: 0, bottom: 0, width: 1, backgroundColor: "rgba(255,255,255,0.25)" }} />
                  </div>
                  <span className="text-[10px] font-mono" style={{ color: "var(--g-text-subtle)" }}>monitor ≥ 70</span>
                </div>
                <p className="text-[10px]" style={{ color: "var(--g-text-muted)" }}>Behavioral gates pass/fail independently — see Evaluation Tests</p>
              </div>
            </div>
            <div className="px-6 py-2 flex items-center justify-between border-t" style={{ borderColor: "rgba(139,92,246,0.2)", backgroundColor: "rgba(0,0,0,0.15)" }}>
              <span className="text-[10px] font-mono" style={{ color: "var(--g-text-subtle)" }}>{results.prompt_version}</span>
              <span className="text-[10px] font-mono" style={{ color: "var(--g-text-subtle)" }}>
                {new Date(results.generated_at).toLocaleDateString("en-US", { month: "short", day: "numeric", year: "numeric" })}
              </span>
            </div>
          </div>

          {/* Leadership Read */}
          <div className="rounded-xl overflow-hidden" style={{ backgroundColor: "var(--g-bg-card)", border: "1px solid var(--g-border)", borderLeft: "3px solid var(--g-purple)" }}>
            <div className="px-5 py-2.5 border-b" style={{ borderColor: "var(--g-border-soft)" }}>
              <span className="text-[10px] font-semibold uppercase tracking-[0.12em]" style={{ color: "var(--g-purple)" }}>Leadership Read</span>
            </div>
            <div className="grid grid-cols-3">
              {directorItems.map(({ label, text }, i) => (
                <div key={label} className="px-5 py-4" style={{ borderRight: i < 2 ? "1px solid var(--g-border-soft)" : "none" }}>
                  <p className="text-[10px] font-semibold uppercase tracking-widest mb-1.5" style={{ color: "var(--g-purple)" }}>{label}</p>
                  <p className="text-[12px] leading-relaxed" style={{ color: "var(--g-text-secondary)" }}>{text}</p>
                </div>
              ))}
            </div>
          </div>

          {/* Evaluation Tests */}
          <div>
            <p className="text-[10px] font-semibold uppercase tracking-[0.12em] mb-3" style={{ color: "var(--g-purple)" }}>
              Evaluation Tests — What we ask the system to prove
            </p>
            <div className="grid grid-cols-3 gap-3">
              {gates.map(([key, gate]) => {
                const def    = TESTS[key];
                if (!def) return null;
                const metric = def.getMetric(gate);
                const pass   = gate.pass;
                const c      = pass ? "var(--g-green)" : "var(--g-red)";
                const border = pass ? "rgba(16,185,129,0.18)" : "rgba(239,68,68,0.18)";

                return (
                  <div
                    key={key}
                    className="rounded-xl flex flex-col"
                    style={{ backgroundColor: "var(--g-bg-card)", border: `1px solid ${border}`, borderTopWidth: 3 }}
                  >
                    <div className="px-4 pt-4 pb-3" style={{ borderBottom: `1px solid ${border}` }}>
                      <div className="flex items-center justify-between mb-2">
                        <span
                          className="text-[10px] font-semibold uppercase tracking-widest px-2 py-0.5 rounded-full"
                          style={{ color: c, backgroundColor: pass ? "rgba(16,185,129,0.1)" : "rgba(239,68,68,0.1)" }}
                        >
                          {pass ? "Pass" : "Fail"}
                        </span>
                        <span className="text-[10px] font-mono" style={{ color: "var(--g-text-muted)" }}>{def.tag}</span>
                      </div>
                      <h3 className="text-[13px] font-semibold leading-tight mb-1" style={{ color: "var(--g-text-primary)" }}>
                        {def.name}
                      </h3>
                      <p className="text-[12px] leading-snug" style={{ color: "var(--g-text-secondary)" }}>
                        {def.tagline}
                      </p>
                    </div>
                    <div className="px-4 py-3 flex-1 flex flex-col justify-between">
                      <div className="mb-3">
                        <span className="text-[28px] font-mono font-bold leading-none tabular-nums" style={{ color: c }}>
                          {metric.value}
                        </span>
                        <p className="text-[11px] mt-0.5" style={{ color: "var(--g-text-secondary)" }}>
                          {metric.label}
                        </p>
                      </div>
                      <div style={{ borderTop: `1px solid ${border}`, paddingTop: 10 }}>
                        <p className="text-[10px] font-semibold uppercase tracking-widest mb-1" style={{ color: "var(--g-text-subtle)" }}>What did we test?</p>
                        <p className="text-[12px] leading-snug mb-2.5" style={{ color: "var(--g-text-muted)" }}>
                          {def.scenario}
                        </p>
                        <p className="text-[10px] font-semibold uppercase tracking-widest mb-1" style={{ color: !pass ? "var(--g-red)" : "var(--g-text-subtle)", opacity: !pass ? 1 : 0.8 }}>If this fails:</p>
                        <p className="text-[11px] leading-snug italic" style={{ color: !pass ? "var(--g-red)" : "var(--g-text-muted)", opacity: !pass ? 0.9 : 0.7 }}>
                          {def.ifFails}
                        </p>
                      </div>
                    </div>
                  </div>
                );
              })}
            </div>
          </div>

        </div>

        {/* ── RIGHT: OUTPUT QUALITY + RUN-BY-RUN CONSISTENCY ─────────────── */}
        <div className="flex flex-col gap-5">

          {/* Output Quality */}
          <div>
            <p className="text-[10px] font-semibold uppercase tracking-[0.12em] mb-1" style={{ color: "var(--g-purple)" }}>
              Output Quality — How useful are the findings
            </p>
            <p className="text-[11px] mb-3 leading-snug" style={{ color: "var(--g-text-muted)" }}>
              Scored on both detection scenarios. Null case is a separate gate.
            </p>
            <div className="rounded-xl overflow-hidden" style={{ backgroundColor: "var(--g-bg-card)", border: "1px solid var(--g-border)" }}>
              {QUALITY.map((q, i) => {
                const score       = results.dimension_scores[q.id] ?? 0;
                const warn        = score < 0.70;
                const color       = warn ? "var(--g-red)" : score >= 0.80 ? "var(--g-green)" : "#F59E0B";
                const consequence = score < 0.80 ? QUALITY_CONSEQUENCE[q.id] : undefined;
                return (
                  <div
                    key={q.id}
                    className="px-5 py-3.5"
                    style={{ borderBottom: i < QUALITY.length - 1 ? "1px solid var(--g-border-soft)" : "none" }}
                  >
                    <div className="flex items-center justify-between gap-3 mb-1.5">
                      <div className="flex items-center gap-2">
                        <span className="text-[12px] font-semibold" style={{ color: "var(--g-text-secondary)" }}>
                          {q.name}
                        </span>
                        <span className="text-[10px] font-mono" style={{ color: "var(--g-text-muted)" }}>{q.weight}%</span>
                        {warn && (
                          <span className="text-[9px] font-semibold px-1.5 py-0.5 rounded uppercase tracking-wide" style={{ backgroundColor: "rgba(239,68,68,0.1)", color: "var(--g-red)" }}>
                            Needs work
                          </span>
                        )}
                      </div>
                      <span className="text-[13px] font-mono font-bold tabular-nums shrink-0" style={{ color }}>{score.toFixed(2)}</span>
                    </div>
                    <div className="h-[4px] rounded-full overflow-hidden" style={{ backgroundColor: "rgba(255,255,255,0.06)" }}>
                      <div style={{ width: `${Math.round(score * 100)}%`, backgroundColor: color, height: "100%", transition: "width 0.6s ease", borderRadius: 9999 }} />
                    </div>
                    <p className="text-[11px] mt-2 leading-snug" style={{ color: "var(--g-text-muted)" }}>
                      {q.desc}
                    </p>
                    {consequence && (
                      <p className="text-[11px] mt-1.5 leading-snug" style={{ color: warn ? "rgba(239,68,68,0.7)" : "rgba(245,158,11,0.85)" }}>
                        {consequence}
                      </p>
                    )}
                  </div>
                );
              })}
            </div>
          </div>

          {/* Run-by-Run Consistency */}
          {scenarios.length > 0 && (
            <div>
              <p className="text-[10px] font-semibold uppercase tracking-[0.12em] mb-1" style={{ color: "var(--g-purple)" }}>
                Run-by-Run Consistency
              </p>
              <p className="text-[12px] mb-3 leading-snug" style={{ color: "var(--g-text-muted)" }}>
                Same input, 3 independent runs. Green = stable. Amber = inconsistent. Empty = not found.
              </p>
              <div className="flex flex-col gap-4">
                {scenarios.map(s => (
                  <div key={s.key}>
                    <div className="flex items-baseline gap-2 mb-2">
                      <span className="text-[12px] font-semibold" style={{ color: "var(--g-text-secondary)" }}>{s.label}</span>
                      <span className="text-[10px] font-mono" style={{ color: "var(--g-text-muted)" }}>{s.id}</span>
                    </div>
                    <TensionMatrix runs={s.runs} />
                  </div>
                ))}
              </div>
            </div>
          )}

        </div>
      </div>
    </div>
  );
}
