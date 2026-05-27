"use client";

import type { MeridianTeamPerspective, StrategicDriftArtifact } from "@/lib/meridian-types";
import { TENSION_TYPE_LABELS } from "@/lib/meridian-types";
import { CARD, TENSION_PILL, SectionLabel } from "./meridian-ui";

interface SynthesisViewProps {
  teams: MeridianTeamPerspective[];
  artifact: StrategicDriftArtifact;
}

export default function SynthesisView({ artifact }: SynthesisViewProps) {
  return (
    <div className="flex flex-col min-h-full px-6 md:px-8 py-6">

      {/* Hero */}
      <div className="mb-8">
        <h1
          className="font-semibold leading-[1.2] tracking-[-0.01em] mb-2"
          style={{ color: "var(--g-text-primary)", fontSize: "clamp(1.25rem, 2.5vw, 1.85rem)" }}
        >
          Synthesis
        </h1>
        <p className="text-sm leading-relaxed" style={{ color: "var(--g-text-muted)" }}>
          {artifact.team_count} independent team views. Here&rsquo;s the evidence collision that produced the finding.
        </p>
      </div>

      {/* 3-column grid */}
      <div className="grid grid-cols-1 xl:grid-cols-3 gap-4">

        {/* Column 1 — What Teams Agreed On */}
        <div className="rounded-xl px-5 py-4" style={CARD}>
          <SectionLabel text="What Teams Agreed On" color="var(--g-purple)" />
          <div className="flex flex-col gap-3">
            {artifact.reinforcing_evidence.map((e, i) => (
              <div key={i} className="flex items-start gap-2.5">
                <span
                  className="text-[11px] font-semibold shrink-0 mt-0.5"
                  style={{ color: "var(--g-green)" }}
                  aria-hidden="true"
                >
                  ↑
                </span>
                <p className="text-[13px] leading-relaxed" style={{ color: "var(--g-text-secondary)" }}>
                  {e}
                </p>
              </div>
            ))}
          </div>
        </div>

        {/* Column 2 — Where It Broke Down */}
        <div className="rounded-xl px-5 py-4" style={CARD}>
          <SectionLabel text="Where It Broke Down" color="var(--g-purple)" />
          <div className="flex flex-col gap-3">
            {artifact.contradictory_evidence.map((e, i) => (
              <div key={i} className="flex items-start gap-2.5">
                <span
                  className="text-[11px] font-semibold shrink-0 mt-0.5"
                  style={{ color: "var(--g-red)" }}
                  aria-hidden="true"
                >
                  ↓
                </span>
                <p className="text-[13px] leading-relaxed" style={{ color: "var(--g-text-secondary)" }}>
                  {e}
                </p>
              </div>
            ))}
          </div>
        </div>

        {/* Column 3 — The Pattern */}
        <div className="rounded-xl px-5 py-4" style={CARD}>
          <SectionLabel text="The Pattern" color="var(--g-purple)" />

          {artifact.active_tension_types?.length > 0 && (
            <div className="flex flex-wrap gap-1.5 mb-4">
              {artifact.active_tension_types.map((t) => (
                <span
                  key={t}
                  className="text-[9.5px] font-medium px-2 py-1 rounded-md"
                  style={TENSION_PILL}
                >
                  {TENSION_TYPE_LABELS[t] ?? t}
                </span>
              ))}
            </div>
          )}

          <div style={{ height: "1px", backgroundColor: "var(--g-border-soft)" }} className="mb-4" />

          <p className="text-[13px] leading-relaxed" style={{ color: "var(--g-text-secondary)" }}>
            {artifact.active_tension_summary}
          </p>
        </div>

      </div>
    </div>
  );
}
