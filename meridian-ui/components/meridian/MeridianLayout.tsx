"use client";

import Link from "next/link";
import type { MeridianTab } from "@/lib/meridian-types";

/*
  Color contract (WCAG AA on #0A0A0C, ~luminance 0.001):
  #EDEDED  ~20:1 ✓   primary text
  #D4D4D4  ~13:1 ✓   body text
  #A1A1A1   ~8:1 ✓   tertiary text
  #888888  ~5.7:1 ✓  muted text
  #717171  ~4.5:1 ✓  minimum (subtle labels)
  Anything below #717171 must be aria-hidden="true"
*/

interface MeridianLayoutProps {
  activeTab: MeridianTab;
  onTabChange: (tab: MeridianTab) => void;
  children: React.ReactNode;
}

const HEADER_TITLES: Record<MeridianTab, string> = {
  inputs:     "Inputs",
  synthesis:  "Synthesis",
  leadership: "Leadership View",
  guardrails: "Guardrails",
};

// ── Logo mark ─────────────────────────────────────────────────────────────────

function MeridianMark() {
  return (
    <svg width="20" height="20" viewBox="0 0 20 20" fill="none" aria-hidden="true">
      <path
        d="M10 1L11.8 8.2L19 10L11.8 11.8L10 19L8.2 11.8L1 10L8.2 8.2Z"
        fill="#EDEDED"
        fillOpacity="0.9"
      />
    </svg>
  );
}

// ── Nav icons ─────────────────────────────────────────────────────────────────

function SourcesIcon() {
  return (
    <svg width="13" height="13" viewBox="0 0 13 13" fill="none" aria-hidden="true">
      <ellipse cx="6.5" cy="3.5" rx="4.5" ry="1.8" stroke="currentColor" strokeWidth="1.15" />
      <path d="M2 3.5v3c0 1 2 1.8 4.5 1.8s4.5-.8 4.5-1.8v-3" stroke="currentColor" strokeWidth="1.15" />
      <path d="M2 6.5v3c0 1 2 1.8 4.5 1.8s4.5-.8 4.5-1.8v-3" stroke="currentColor" strokeWidth="1.15" />
    </svg>
  );
}

function SynthesisIcon() {
  return (
    <svg width="13" height="13" viewBox="0 0 13 13" fill="none" aria-hidden="true">
      <circle cx="3.5" cy="3" r="1.8" stroke="currentColor" strokeWidth="1.15" />
      <circle cx="9.5" cy="3" r="1.8" stroke="currentColor" strokeWidth="1.15" />
      <circle cx="6.5" cy="10" r="1.8" stroke="currentColor" strokeWidth="1.15" />
      <path d="M3.5 4.8L6.5 8.2M9.5 4.8L6.5 8.2" stroke="currentColor" strokeWidth="1.1" strokeLinecap="round" />
    </svg>
  );
}

function LeadershipIcon() {
  return (
    <svg width="13" height="13" viewBox="0 0 13 13" fill="none" aria-hidden="true">
      <ellipse cx="6.5" cy="6.5" rx="2.5" ry="1.7" stroke="currentColor" strokeWidth="1.15" />
      <ellipse cx="6.5" cy="6.5" rx="5.5" ry="4" stroke="currentColor" strokeWidth="1.15" />
      <circle cx="6.5" cy="6.5" r="1" fill="currentColor" />
    </svg>
  );
}

function GuardrailsIcon() {
  return (
    <svg width="13" height="13" viewBox="0 0 13 13" fill="none" aria-hidden="true">
      <path
        d="M6.5 1.5L2 3.5V7c0 2.5 2 4.2 4.5 5C11 11.2 13 9.5 13 7h-1V3.5L6.5 1.5Z"
        stroke="currentColor" strokeWidth="1.15" strokeLinejoin="round"
      />
      <path d="M4.5 6.5l1.5 1.5L8.5 5.5" stroke="currentColor" strokeWidth="1.15" strokeLinecap="round" strokeLinejoin="round" />
    </svg>
  );
}

const NAV: { id: MeridianTab; label: string; sub: string; Icon: React.FC }[] = [
  { id: "inputs",     label: "Inputs",          sub: "5 team perspectives",       Icon: SourcesIcon },
  { id: "synthesis",  label: "Synthesis",       sub: "Cross-portfolio analysis",  Icon: SynthesisIcon },
  { id: "leadership", label: "Leadership View", sub: "Decision & recommendation", Icon: LeadershipIcon },
  { id: "guardrails", label: "Guardrails",      sub: "Eval framework",            Icon: GuardrailsIcon },
];

// ── Layout ────────────────────────────────────────────────────────────────────

export default function MeridianLayout({ activeTab, onTabChange, children }: MeridianLayoutProps) {
  return (
    <div className="flex h-screen overflow-hidden" style={{ backgroundColor: "var(--g-bg-page)" }}>

      {/* ── Sidebar ── */}
      <aside
        className="w-[210px] shrink-0 flex flex-col h-screen"
        style={{ backgroundColor: "var(--g-bg-sidebar)", borderRight: "1px solid var(--g-border)" }}
        aria-label="Meridian navigation"
      >
        {/* Logo */}
        <div className="px-5 pt-6 pb-5">
          <div className="flex items-center gap-2.5 mb-5">
            <MeridianMark />
            {/* #EDEDED ~20:1 ✓ */}
            <span className="text-[13px] font-semibold tracking-[0.14em] uppercase" style={{ color: "var(--g-text-primary)" }}>
              Meridian
            </span>
          </div>

          {/* Session pill */}
          <div
            className="flex items-center gap-2 px-3 py-2 rounded-lg"
            style={{ backgroundColor: "rgba(255,255,255,0.04)", border: "1px solid var(--g-border)" }}
          >
            {/* #888888 ~5.7:1 ✓ */}
            <span className="text-[10px] font-medium tracking-[0.08em] uppercase truncate" style={{ color: "var(--g-text-muted)" }}>
              Q2 FY2026 Synthesis
            </span>
            <div className="ml-auto w-1.5 h-1.5 rounded-full shrink-0" style={{ backgroundColor: "var(--g-green)" }} aria-hidden="true" />
          </div>
        </div>

        {/* Section label — #717171 ~4.5:1 ✓ */}
        <div className="px-5 mb-1.5">
          <span className="text-[9px] font-semibold tracking-[0.14em] uppercase" style={{ color: "var(--g-text-subtle)" }}>
            Platform
          </span>
        </div>

        {/* Nav items */}
        <nav className="flex-1 px-2 pb-2" aria-label="Main navigation">
          {NAV.map(({ id, label, sub, Icon }) => {
            const active = activeTab === id;
            return (
              <button
                key={id}
                onClick={() => onTabChange(id)}
                aria-current={active ? "page" : undefined}
                className="w-full flex items-center gap-3 px-3 py-2.5 rounded-lg text-left mb-0.5 transition-colors focus-visible:outline-none focus-visible:ring-1 focus-visible:ring-white/30"
                style={{ backgroundColor: active ? "rgba(255,255,255,0.05)" : "transparent" }}
              >
                {/* Active: #8B5CF6 ✓ / Inactive: #888888 ~5.7:1 ✓ */}
                <span style={{ color: active ? "var(--g-purple)" : "var(--g-text-muted)" }}>
                  <Icon />
                </span>
                <div className="flex-1 min-w-0">
                  {/* Active: #EDEDED ~20:1 ✓ / Inactive: #A1A1A1 ~8:1 ✓ */}
                  <div
                    className="text-[11px] font-medium leading-tight"
                    style={{ color: active ? "var(--g-text-primary)" : "var(--g-text-tertiary)" }}
                  >
                    {label}
                  </div>
                  {/* #888888 ~5.7:1 ✓ — informational subtitle */}
                  <div className="text-[10px] leading-tight mt-0.5 truncate" style={{ color: "var(--g-text-muted)" }}>
                    {sub}
                  </div>
                </div>
                {active && (
                  <div className="w-1.5 h-1.5 rounded-full shrink-0" style={{ backgroundColor: "var(--g-purple)" }} aria-hidden="true" />
                )}
              </button>
            );
          })}
        </nav>

        {/* Divider */}
        <div style={{ height: "1px", backgroundColor: "var(--g-border-soft)", margin: "0 16px" }} aria-hidden="true" />

        {/* User */}
        <div className="px-4 py-4 flex items-center gap-3">
          {/* Avatar */}
          <div
            className="flex items-center justify-center text-[10px] font-semibold"
            style={{
              width: "32px",
              height: "32px",
              minWidth: "32px",
              borderRadius: "50%",
              overflow: "hidden",
              backgroundColor: "rgba(255,255,255,0.06)",
              color: "var(--g-text-muted)",
              border: "1px solid var(--g-border)",
            }}
            aria-hidden="true"
          >
            AR
          </div>
          <div className="flex-1 min-w-0">
            {/* #A1A1A1 ~8:1 ✓ */}
            <div className="text-[11px] font-medium leading-tight" style={{ color: "var(--g-text-tertiary)" }}>Alex Rivera</div>
            {/* #888888 ~5.7:1 ✓ */}
            <div className="text-[10px] leading-tight" style={{ color: "var(--g-text-muted)" }}>Head of Product</div>
          </div>
          <Link
            href="/"
            className="shrink-0 focus-visible:outline-none focus-visible:ring-1 focus-visible:ring-white/30 rounded"
            aria-label="Back to pipeline"
            /* #888888 ~5.7:1 ✓ */
            style={{ color: "var(--g-text-muted)" }}
          >
            <svg width="12" height="12" viewBox="0 0 12 12" fill="none" aria-hidden="true">
              <path d="M5 2l4 4-4 4M2 6h7" stroke="currentColor" strokeWidth="1.2" strokeLinecap="round" strokeLinejoin="round" />
            </svg>
          </Link>
        </div>
      </aside>

      {/* ── Main content ── */}
      <div className="flex flex-col flex-1 min-w-0 overflow-hidden">

        {/* Header bar */}
        <div
          className="h-10 flex items-center justify-between px-7 shrink-0"
          style={{ borderBottom: "1px solid var(--g-border-soft)" }}
        >
          {/* #888888 ~5.7:1 ✓ */}
          <span className="text-[10px] font-semibold tracking-[0.14em] uppercase" style={{ color: "var(--g-text-muted)" }}>
            {HEADER_TITLES[activeTab]}
          </span>
          {/* #A1A1A1 ~8:1 ✓ */}
          <button
            className="flex items-center gap-1.5 text-[11px] px-3 py-1.5 rounded-md transition-colors focus-visible:outline-none focus-visible:ring-1 focus-visible:ring-white/30"
            style={{
              color: "var(--g-text-tertiary)",
              border: "1px solid var(--g-border)",
              backgroundColor: "rgba(255,255,255,0.02)",
            }}
          >
            <svg width="11" height="11" viewBox="0 0 11 11" fill="none" aria-hidden="true">
              <rect x="1" y="1" width="9" height="9" rx="1.2" stroke="currentColor" strokeWidth="1" />
              <path d="M3.5 1v2.5M7.5 1v2.5" stroke="currentColor" strokeWidth="1" strokeLinecap="round" />
              <path d="M1 4.5h9" stroke="currentColor" strokeWidth="1" />
            </svg>
            Open synthesis brief
            {/* Arrow decorative — aria-hidden ✓ */}
            <span aria-hidden="true" style={{ color: "var(--g-text-muted)" }}>↗</span>
          </button>
        </div>

        {/* Content */}
        <main className="flex-1 overflow-y-auto" id="main-content">
          {children}
        </main>

        {/* Persistent disclaimer — #888888 ~5.7:1 ✓ muted, 11px min readable size */}
        <div
          className="shrink-0 px-7 py-2.5"
          style={{ borderTop: "1px solid var(--g-border-soft)" }}
        >
          <p className="text-[11px] leading-relaxed" style={{ color: "var(--g-text-muted)" }}>
            * This analysis is based on synthetic data generated for demonstration purposes. All team names, metrics, and signals are illustrative and do not represent real organizational data.
          </p>
        </div>
      </div>
    </div>
  );
}
