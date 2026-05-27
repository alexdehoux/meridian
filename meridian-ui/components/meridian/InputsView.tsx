"use client";

import { useState } from "react";
import type { MeridianTeamPerspective } from "@/lib/meridian-types";
import { CARD, INSET_CARD, SectionLabel } from "./meridian-ui";

// Per-team color identity — not in the global design system; team-specific only.
const COLOR_MAP: Record<string, { dot: string; tagBg: string; tagText: string; ring: string; hypoFg: string }> = {
  blue:    { dot: "#2563EB", tagBg: "rgba(37,99,235,0.12)",  tagText: "#93C5FD", ring: "rgba(37,99,235,0.25)",  hypoFg: "#93C5FD" },
  emerald: { dot: "#059669", tagBg: "rgba(5,150,105,0.12)",  tagText: "#6EE7B7", ring: "rgba(5,150,105,0.25)",  hypoFg: "#6EE7B7" },
  violet:  { dot: "#7C3AED", tagBg: "rgba(124,58,237,0.12)", tagText: "#C4B5FD", ring: "rgba(124,58,237,0.25)", hypoFg: "#C4B5FD" },
  orange:  { dot: "#EA580C", tagBg: "rgba(234,88,12,0.12)",  tagText: "#FDBA74", ring: "rgba(234,88,12,0.25)",  hypoFg: "#FDBA74" },
  rose:    { dot: "#E11D48", tagBg: "rgba(225,29,72,0.12)",  tagText: "#FDA4AF", ring: "rgba(225,29,72,0.25)",  hypoFg: "#FDA4AF" },
};

function DirectionArrow({ direction }: { direction: "up" | "down" | "stable" }) {
  if (direction === "up")   return <span className="text-xs" style={{ color: "var(--g-green)" }} aria-label="increasing">↑</span>;
  if (direction === "down") return <span className="text-xs" style={{ color: "var(--g-red)" }}   aria-label="decreasing">↓</span>;
  return <span className="text-xs" style={{ color: "var(--g-text-muted)" }} aria-label="stable">→</span>;
}

interface InputsViewProps {
  teams: MeridianTeamPerspective[];
}

export default function InputsView({ teams }: InputsViewProps) {
  const [activeIdx, setActiveIdx] = useState(0);
  const team = teams[activeIdx];
  const c = COLOR_MAP[team?.color] ?? COLOR_MAP.blue;

  return (
    <div className="px-8 py-7">

      {/* Header */}
      <div className="flex items-start justify-between mb-6">
        <div>
          <h1 className="text-2xl font-semibold tracking-tight mb-1" style={{ color: "var(--g-text-primary)" }}>
            Inputs
          </h1>
          <p className="text-sm max-w-lg leading-relaxed" style={{ color: "var(--g-text-muted)" }}>
            Each PM team reads the business through its own metrics and priorities.
          </p>
        </div>
        <a
          href="/"
          className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-medium transition-colors shrink-0"
          style={{
            backgroundColor: "rgba(139,92,246,0.12)",
            border: "1px solid rgba(139,92,246,0.3)",
            color: "#C4B5FD",
          }}
        >
          <span style={{ fontSize: "14px", lineHeight: 1 }}>+</span>
          Add team input
        </a>
      </div>

      {/* Tab bar */}
      <div
        role="tablist"
        aria-label="Team perspectives"
        className="flex gap-0 mb-5"
        style={{ borderBottom: "1px solid var(--g-border-soft)" }}
      >
        {teams.map((t, i) => {
          const tc = COLOR_MAP[t.color] ?? COLOR_MAP.blue;
          const isActive = i === activeIdx;
          return (
            <button
              key={t.id}
              role="tab"
              aria-selected={isActive}
              aria-controls="team-panel"
              onClick={() => setActiveIdx(i)}
              className="flex items-center gap-2 px-4 py-2.5 text-sm font-medium transition-colors"
              style={{
                color: isActive ? "var(--g-text-primary)" : "var(--g-text-muted)",
                background: "none",
                borderTop: "none",
                borderLeft: "none",
                borderRight: "none",
                borderBottom: isActive ? `2px solid ${tc.dot}` : "2px solid transparent",
                marginBottom: "-1px",
                cursor: "pointer",
                outline: "none",
              }}
            >
              <span
                className="w-2 h-2 rounded-full shrink-0"
                style={{ backgroundColor: tc.dot }}
                aria-hidden="true"
              />
              {t.team}
            </button>
          );
        })}
      </div>

      {/* Tab panel */}
      {team && (
        <div
          id="team-panel"
          role="tabpanel"
          aria-label={`${team.team} perspective`}
          className="rounded-xl overflow-hidden"
          style={CARD}
        >
          {/* Team identity */}
          <div
            className="flex items-center gap-3 px-6 py-4"
            style={{ borderBottom: "1px solid var(--g-border-soft)" }}
          >
            <div
              className="w-9 h-9 rounded-full flex items-center justify-center text-sm font-bold shrink-0"
              style={{ backgroundColor: c.dot, color: "#fff" }}
              aria-hidden="true"
            >
              {team.team.charAt(0)}
            </div>
            <div>
              <div className="text-[15px] font-semibold leading-tight" style={{ color: "var(--g-text-primary)" }}>
                {team.team}
              </div>
              <div className="text-xs mt-0.5" style={{ color: "var(--g-text-muted)" }}>
                {team.focus}
              </div>
            </div>
          </div>

          {/* Two-column body: Hypothesis + Assumptions | Signals */}
          <div className="grid grid-cols-1 md:grid-cols-2">

            {/* Left: Hypothesis + Assumptions */}
            <div className="px-6 py-5 flex flex-col gap-5" style={{ borderRight: "1px solid var(--g-border-soft)" }}>

              {/* Hypothesis */}
              <div>
                <SectionLabel text="Team Hypothesis" color="var(--g-purple)" />
                <div
                  className="rounded-lg px-4 py-3.5 text-sm leading-relaxed"
                  style={{
                    backgroundColor: "rgba(255,255,255,0.03)",
                    border: `1px solid ${c.ring}`,
                    color: c.hypoFg,
                  }}
                >
                  &ldquo;{team.hypothesis}&rdquo;
                </div>
              </div>

              {/* Operating Assumptions */}
              {team.assumptions.length > 0 && (
                <div>
                  <SectionLabel text="Operating Assumptions" color="var(--g-purple)" />
                  <ol className="flex flex-col gap-1.5 list-none m-0 p-0">
                    {team.assumptions.map((a, i) => (
                      <li key={i} className="flex gap-2.5 items-start">
                        <span
                          className="text-[10px] font-mono font-semibold mt-0.5 shrink-0 w-4 text-right"
                          style={{ color: "var(--g-text-muted)" }}
                        >
                          {i + 1}.
                        </span>
                        <span className="text-xs leading-relaxed" style={{ color: "var(--g-text-secondary)" }}>
                          {a}
                        </span>
                      </li>
                    ))}
                  </ol>
                </div>
              )}
            </div>

            {/* Right: Signals + Recommended Action + Risks */}
            <div className="px-6 py-5 flex flex-col gap-5">

              {/* Signals */}
              <div>
                <SectionLabel text="Supporting Signals" color="var(--g-purple)" />
                <div className="flex flex-col gap-2">
                  {team.signals.map((signal, i) => (
                    <div
                      key={i}
                      className="flex items-center justify-between gap-2 rounded-md px-3 py-2"
                      style={INSET_CARD}
                    >
                      <span className="text-xs" style={{ color: "var(--g-text-tertiary)" }}>
                        {signal.label}
                      </span>
                      <div className="flex items-center gap-1.5 shrink-0">
                        <span className="text-xs font-mono font-semibold" style={{ color: "var(--g-text-primary)" }}>
                          {signal.value}
                        </span>
                        <DirectionArrow direction={signal.direction} />
                      </div>
                    </div>
                  ))}
                </div>
              </div>

              {/* Recommended Action */}
              {team.recommended_action && (
                <div>
                  <SectionLabel text="Recommended Action" color="var(--g-purple)" />
                  <div
                    className="rounded-md px-3 py-2.5 text-xs leading-relaxed"
                    style={INSET_CARD}
                  >
                    <span style={{ color: "var(--g-text-secondary)" }}>{team.recommended_action}</span>
                  </div>
                </div>
              )}

              {/* Risks */}
              {team.risks.length > 0 && (
                <div>
                  <SectionLabel text="Risks Flagged" color="var(--g-purple)" />
                  <div className="flex flex-col gap-1.5">
                    {team.risks.map((risk, i) => (
                      <div
                        key={i}
                        className="flex gap-2 items-start rounded-md px-3 py-2"
                        style={{ ...INSET_CARD, borderColor: "rgba(234,88,12,0.2)" }}
                      >
                        <span className="text-[10px] mt-0.5 shrink-0" style={{ color: "var(--g-text-muted)" }}>▲</span>
                        <span className="text-xs leading-relaxed" style={{ color: "var(--g-text-secondary)" }}>{risk}</span>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>
          </div>
        </div>
      )}

      {/* Footer callout */}
      <div
        className="mt-5 px-5 py-3 rounded-lg"
        style={{ backgroundColor: "rgba(255,255,255,0.02)", border: "1px solid var(--g-border-soft)" }}
      >
        <p className="text-xs" style={{ color: "var(--g-text-muted)" }}>
          Every view is locally rational. Meridian compares them to surface where they align, conflict, or hide a blind spot.
        </p>
      </div>

      {/* Loaded inputs manifest */}
      <div className="mt-7">
        <SectionLabel text="Loaded" color="var(--g-purple)" />
        <div className="rounded-xl overflow-hidden" style={CARD}>
          {teams.map((t, i) => {
            const tc = COLOR_MAP[t.color] ?? COLOR_MAP.blue;
            const isActive = i === activeIdx;
            return (
              <button
                key={t.id}
                onClick={() => setActiveIdx(i)}
                className="w-full flex items-center gap-3 px-4 py-3 text-left transition-colors"
                style={{
                  borderBottom: i < teams.length - 1 ? "1px solid var(--g-border-soft)" : "none",
                  backgroundColor: isActive ? "rgba(139,92,246,0.06)" : "transparent",
                  cursor: "pointer",
                }}
              >
                <span className="w-2 h-2 rounded-full shrink-0" style={{ backgroundColor: tc.dot }} />
                <div className="flex-1 min-w-0">
                  <span className="text-[13px] font-medium" style={{ color: "var(--g-text-primary)" }}>
                    {t.team}
                  </span>
                  <span className="text-[11px] ml-2" style={{ color: "var(--g-text-muted)" }}>
                    {t.focus}
                  </span>
                </div>
                <span
                  className="text-[10px] px-2 py-0.5 rounded-full font-medium shrink-0"
                  style={{
                    backgroundColor: "rgba(34,197,94,0.1)",
                    color: "var(--g-green)",
                    border: "1px solid rgba(34,197,94,0.2)",
                  }}
                >
                  loaded
                </span>
              </button>
            );
          })}
        </div>
      </div>
    </div>
  );
}
