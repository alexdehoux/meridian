"use client";

import type { StrategicDriftArtifact } from "@/lib/meridian-types";
import { TENSION_TYPE_LABELS } from "@/lib/meridian-types";
import { CARD, CARD_ACCENT, INSET_CARD, TENSION_PILL, SectionLabel, IconWrap } from "./meridian-ui";

/*
  Narrative: the Leadership View is the decision layer. Five beats, single
  screen — Problem → Situation → Impact → Root Cause → Next Steps.
  Color contract and shared primitives live in meridian-ui.tsx.
*/

// ── Severity → color (mirrors rendering_contract_v1.json status_severity_map) ──

const SEVERITY_COLOR: Record<string, string> = {
  high:   "var(--g-red)",
  medium: "var(--g-amber)",
  low:    "var(--g-blue)",
};

// ── Text helpers ──────────────────────────────────────────────────────────────

function firstSentences(text: string, n: number): string {
  if (!text) return "";
  const parts = text.match(/[^.!?]+[.!?]+(\s|$)/g) ?? [text];
  return parts.slice(0, n).join("").trim();
}

function wordCap(text: string, max: number): string {
  const words = text.trim().split(/\s+/);
  if (words.length <= max) return text.trim();
  return words.slice(0, max).join(" ") + "…";
}

// Split a recommended_intervention into a lead-in + numbered steps when the
// text carries "(1) … (2) …" markers; otherwise return it as prose.
function splitIntervention(text: string): { lead: string; steps: string[] } {
  const m = text.match(/^([\s\S]*?)(\(1\)[\s\S]*)$/);
  if (!m) return { lead: text, steps: [] };
  const steps = m[2]
    .split(/\(\d+\)/)
    .map((s) => s.trim().replace(/^[,;]\s*/, ""))
    .filter(Boolean);
  return { lead: m[1].trim().replace(/:?\s*$/, ""), steps };
}

// Highlight percentages / dollar amounts in accent purple
function MetricText({ text }: { text: string }) {
  const re = /\-?\d+\.?\d*%|\$[\d,KMB]+[\+\-]?(?:–[\d,KMB]+)?/;
  const parts = text.split(new RegExp(`(${re.source})`, "g"));
  return (
    <>
      {parts.map((p, i) =>
        re.test(p) ? (
          <span key={i} style={{ color: "var(--g-purple)", fontWeight: 600 }}>{p}</span>
        ) : p
      )}
    </>
  );
}

// Highlight time phrases in accent purple
function TimeText({ text }: { text: string }) {
  const re = /two quarters?|one quarter|three quarters?|six months?|\d+ quarters?|\d+ months?|\d+ weeks?/i;
  const parts = text.split(new RegExp(`(${re.source})`, "gi"));
  return (
    <>
      {parts.map((p, i) =>
        re.test(p) ? (
          <span key={i} style={{ color: "var(--g-purple)" }}>{p}</span>
        ) : p
      )}
    </>
  );
}

// ── Icons ─────────────────────────────────────────────────────────────────────

// "What The Org Believes" — lightbulb: a hypothesis, a belief held as truth
function LightbulbIcon() {
  return (
    <svg width="15" height="15" viewBox="0 0 15 15" fill="none" aria-hidden="true">
      <path d="M7.5 1.5C5 1.5 3 3.5 3 6c0 2 1.3 3.7 3 4.4V12h3v-1.6c1.7-.7 3-2.4 3-4.4 0-2.5-2-4.5-4.5-4.5Z"
        stroke="var(--g-purple)" strokeWidth="1.3" strokeLinejoin="round" />
      <path d="M5.5 12.5h4M6 13.5h3" stroke="var(--g-purple)" strokeWidth="1.2" strokeLinecap="round" />
    </svg>
  );
}

// "What's Actually Happening" — waveform: real signal, observed data
function WaveformIcon() {
  return (
    <svg width="15" height="15" viewBox="0 0 15 15" fill="none" aria-hidden="true">
      <path d="M1 7.5h2.5L5 4l2 7 1.5-5L10 9.5l1-2H14"
        stroke="var(--g-purple)" strokeWidth="1.3" strokeLinecap="round" strokeLinejoin="round" />
    </svg>
  );
}

// "Impact — If Uncorrected" — timer: consequence is time-bound
function TimerIcon() {
  return (
    <svg width="15" height="15" viewBox="0 0 15 15" fill="none" aria-hidden="true">
      <circle cx="7.5" cy="8.5" r="5" stroke="var(--g-purple)" strokeWidth="1.3" />
      <path d="M7.5 6V9l2 1.5" stroke="var(--g-purple)" strokeWidth="1.3" strokeLinecap="round" strokeLinejoin="round" />
      <path d="M5.5 1.5h4M7.5 1.5v1.5" stroke="var(--g-purple)" strokeWidth="1.3" strokeLinecap="round" />
    </svg>
  );
}

// "Root Cause" — key: unlocks the underlying structural driver
function KeyIcon() {
  return (
    <svg width="15" height="15" viewBox="0 0 15 15" fill="none" aria-hidden="true">
      <circle cx="5.5" cy="7.5" r="3.5" stroke="var(--g-purple)" strokeWidth="1.3" />
      <path d="M8.5 7.5H14M11.5 7.5v2M13.5 7.5v1.5" stroke="var(--g-purple)" strokeWidth="1.3" strokeLinecap="round" />
    </svg>
  );
}

// "Next Steps" — compass: navigate from here, orientation toward action
function CompassIcon() {
  return (
    <svg width="15" height="15" viewBox="0 0 15 15" fill="none" aria-hidden="true">
      <circle cx="7.5" cy="7.5" r="5.5" stroke="var(--g-purple)" strokeWidth="1.2" />
      <path d="M9.5 5.5L7.5 7.5L5.5 9.5" stroke="var(--g-purple)" strokeWidth="1.3" strokeLinecap="round" strokeLinejoin="round" />
      <path d="M5.5 5.5L7.5 7.5L9.5 9.5" stroke="var(--g-purple)" strokeWidth="1.1" strokeLinecap="round" strokeLinejoin="round" strokeOpacity="0.35" />
      <circle cx="7.5" cy="7.5" r="1" fill="var(--g-purple)" />
    </svg>
  );
}



// ── Component ─────────────────────────────────────────────────────────────────

interface LeadershipViewProps {
  artifact: StrategicDriftArtifact;
}

export default function LeadershipView({ artifact }: LeadershipViewProps) {
  const severityColor = SEVERITY_COLOR[artifact.severity] ?? "var(--g-red)";

  const reality      = artifact.contradictory_evidence[0] ?? "";
  const consequence  = firstSentences(artifact.executive_consequence, 2);
  // The hidden operational driver IS the root cause — use it directly as the
  // headline. There is no separate synthesized root_cause_statement field, so
  // the card carries two distinct ideas only: the mechanism + the ownership gap.
  const rootCause    = artifact.root_cause_statement ?? artifact.hidden_operational_driver;
  const ownershipGap = artifact.organizational_blindspot;
  const tensions     = artifact.active_tension_types ?? [];
  const { lead: interventionLead, steps: interventionSteps } =
    splitIntervention(artifact.recommended_intervention);

  const owners = artifact.cross_team_owners ?? [];
  const ownershipBody = owners.length === 0
    ? "Prioritization, cross-functional coordination, and execution remain with the PM team."
    : (() => {
        const parts = owners.map((o, i) => {
          const connector = i === 0 ? "" : i === owners.length - 1 ? " and " : ", ";
          return `${connector}${o.team} accountable for ${o.accountability}`;
        }).join("");
        return `Execution remains with the PM team, with ${parts}.`;
      })();

  return (
    <div className="flex flex-col min-h-full px-6 md:px-8 py-6">

      {/* ── 2-column body ── */}
      <div className="grid grid-cols-1 xl:grid-cols-[66%_1fr] gap-4">

        {/* ════ LEFT COLUMN: hero + situation + root cause ════ */}
        <div className="flex flex-col gap-4">

          {/* BEAT 1 — THE PROBLEM */}
          <div>
            <div className="flex items-center gap-2 mb-3">
              <svg width="12" height="12" viewBox="0 0 12 12" fill="none" aria-hidden="true">
                <circle cx="6" cy="6" r="5" stroke={severityColor} strokeWidth="1.2" />
                <circle cx="6" cy="6" r="2.2" fill={severityColor} />
              </svg>
              <span
                className="text-[10px] font-semibold tracking-[0.14em] uppercase"
                style={{ color: severityColor }}
              >
                {artifact.status}
              </span>
              <span
                className="text-[10px] font-medium tracking-[0.1em] uppercase"
                style={{ color: "var(--g-text-muted)" }}
              >
                · {artifact.severity} severity
              </span>
            </div>

            <h1
              className="font-semibold leading-[1.2] tracking-[-0.01em]"
              style={{ color: "var(--g-text-primary)", fontSize: "clamp(1.25rem, 2.5vw, 1.85rem)" }}
            >
              <MetricText text={artifact.drift_vector} />
            </h1>
          </div>

          {/* BEAT 2 — SITUATION */}
          <div className="rounded-xl overflow-hidden" style={CARD}>
            <div className="grid grid-cols-1 md:grid-cols-[1fr_36px_1fr]">

              {/* Belief */}
              <div className="px-5 py-4">
                <SectionLabel text="What The Org Believes" color="var(--g-purple)" />
                <div className="flex items-start gap-3">
                  <div
                    className="w-7 h-7 rounded-full flex items-center justify-center shrink-0 mt-0.5"
                    style={{ backgroundColor: "rgba(139,92,246,0.08)", border: "1px solid rgba(139,92,246,0.2)" }}
                  >
                    <LightbulbIcon />
                  </div>
                  <p className="text-[13px] leading-relaxed" style={{ color: "var(--g-text-secondary)" }}>
                    {artifact.dominant_hypothesis}
                  </p>
                </div>
              </div>

              {/* Swap arrows — decorative */}
              <div
                className="hidden md:flex items-center justify-center"
                style={{ borderLeft: "1px solid var(--g-border-soft)", borderRight: "1px solid var(--g-border-soft)" }}
                aria-hidden="true"
              >
                <svg width="16" height="13" viewBox="0 0 18 14" fill="none">
                  <path d="M12 1l5 5-5 5M6 13L1 8l5-5" stroke="var(--g-text-muted)" strokeWidth="1.3" strokeLinecap="round" strokeLinejoin="round" />
                </svg>
              </div>

              {/* Reality */}
              <div className="px-5 py-4" style={{ borderTop: "1px solid var(--g-border-soft)" }}>
                <SectionLabel text="What's Actually Happening" color="var(--g-purple)" />
                <div className="flex items-start gap-3">
                  <div
                    className="w-7 h-7 rounded-full flex items-center justify-center shrink-0 mt-0.5"
                    style={{ backgroundColor: "rgba(139,92,246,0.08)", border: "1px solid rgba(139,92,246,0.2)" }}
                  >
                    <WaveformIcon />
                  </div>
                  <p className="text-[13px] leading-relaxed font-medium" style={{ color: "var(--g-text-primary)" }}>
                    <MetricText text={reality} />
                  </p>
                </div>
              </div>
            </div>
          </div>

          {/* BEAT 4 — ROOT CAUSE */}
          <div className="rounded-xl px-5 py-4" style={CARD_ACCENT}>
            <SectionLabel text="Root Cause" color="var(--g-purple)" />

            {/* The one sentence leadership can repeat */}
            <div className="flex items-start gap-3 mb-4">
              <IconWrap><KeyIcon /></IconWrap>
              <p
                className="font-semibold leading-snug"
                style={{ color: "var(--g-text-primary)", fontSize: "clamp(0.95rem, 1.5vw, 1.1rem)" }}
              >
                <MetricText text={rootCause} />
              </p>
            </div>

            {/* The ownership gap — why no team caught it */}
            <div className="rounded-lg px-3.5 py-3 mb-4" style={INSET_CARD}>
              <p className="text-[9.5px] font-semibold tracking-[0.1em] uppercase mb-1.5" style={{ color: "var(--g-text-muted)" }}>
                The Ownership Gap
              </p>
              <p className="text-[11px] leading-relaxed" style={{ color: "var(--g-text-tertiary)" }}>
                {ownershipGap}
              </p>
            </div>

            {/* Tension-type pills */}
            {tensions.length > 0 && (
              <div className="flex flex-wrap gap-1.5">
                {tensions.map((t) => (
                  <span key={t} className="text-[9.5px] font-medium px-2 py-1 rounded-md" style={TENSION_PILL}>
                    {TENSION_TYPE_LABELS[t] ?? t}
                  </span>
                ))}
              </div>
            )}
          </div>
        </div>

        {/* ════ RIGHT COLUMN: impact + next steps ════ */}
        <div className="flex flex-col gap-4">

          {/* BEAT 3 — IMPACT */}
          <div className="rounded-xl px-5 py-4" style={CARD}>
            <SectionLabel text="Impact — If Uncorrected" color="var(--g-purple)" />
            <div className="flex items-start gap-3">
              <IconWrap><TimerIcon /></IconWrap>
              <p className="text-[13px] leading-relaxed" style={{ color: "var(--g-text-secondary)" }}>
                <TimeText text={consequence} />
              </p>
            </div>
          </div>

          {/* BEAT 5 — NEXT STEPS */}
          <div className="rounded-xl px-5 py-4" style={CARD}>
            <SectionLabel text="Next Steps — Recommended Intervention" color="var(--g-purple)" />
            <div className="flex items-start gap-3">
              <IconWrap><CompassIcon /></IconWrap>
              <div className="flex-1 min-w-0">
                <p className="text-[12px] leading-relaxed" style={{ color: "var(--g-text-secondary)" }}>
                  <TimeText text={interventionLead} />
                </p>
                {interventionSteps.length > 0 && (
                  <ol className="mt-2.5 flex flex-col gap-1.5">
                    {interventionSteps.map((step, i) => (
                      <li key={i} className="flex items-start gap-2">
                        <span
                          className="text-[10px] font-semibold shrink-0 mt-0.5"
                          style={{ color: "var(--g-purple)" }}
                        >
                          {i + 1}.
                        </span>
                        <span className="text-[11px] leading-relaxed" style={{ color: "var(--g-text-tertiary)" }}>
                          {step}
                        </span>
                      </li>
                    ))}
                  </ol>
                )}
              </div>
            </div>
          </div>

          {/* PM TEAM OWNERSHIP */}
          <div className="rounded-xl px-5 py-4" style={INSET_CARD}>
            <SectionLabel text="PM Team Ownership" color="var(--g-purple)" />
            <div className="flex items-start gap-3">
              <IconWrap>
                {/* People / team icon */}
                <svg width="13" height="13" viewBox="0 0 13 13" fill="none" aria-hidden="true">
                  <circle cx="5" cy="4" r="2" stroke="var(--g-purple)" strokeWidth="1.1" />
                  <path d="M1.5 11c0-1.93 1.567-3.5 3.5-3.5S8.5 9.07 8.5 11" stroke="var(--g-purple)" strokeWidth="1.1" strokeLinecap="round" />
                  <circle cx="9.5" cy="4.5" r="1.5" stroke="var(--g-purple)" strokeWidth="1.1" />
                  <path d="M11.5 11c0-1.38-.895-2.56-2.136-2.948" stroke="var(--g-purple)" strokeWidth="1.1" strokeLinecap="round" />
                </svg>
              </IconWrap>
              <div className="flex-1 min-w-0">
                <p className="text-[12px] leading-relaxed" style={{ color: "var(--g-text-secondary)" }}>
                  <MetricText text={ownershipBody} />
                </p>
              </div>
            </div>
          </div>
        </div>
      </div>

    </div>
  );
}
