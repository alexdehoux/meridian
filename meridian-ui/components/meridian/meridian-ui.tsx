/*
  Shared design primitives for all Meridian views.
  Import from here — never redefine locally.

  Color contract (on #0A0A0C background):
  var(--g-text-primary)   #EDEDED  ~20:1 ✓  hero, card headlines
  var(--g-text-secondary) #D4D4D4  ~13:1 ✓  body text
  var(--g-text-tertiary)  #A1A1A1   ~8:1 ✓  secondary labels
  var(--g-text-muted)     #888888  ~5.7:1 ✓  section labels, subtitles
  var(--g-text-subtle)    #717171  ~4.5:1 ✓  minimum — decorative only
  aria-hidden="true"               <4.5:1    decorative elements only
*/

// ── Card surfaces ─────────────────────────────────────────────────────────────

export const CARD = {
  backgroundColor: "var(--g-bg-card)",
  border: "1px solid var(--g-border)",
} as const;

// Card with purple accent border — Root Cause, featured sections
export const CARD_ACCENT = {
  backgroundColor: "var(--g-bg-card)",
  border: "1px solid rgba(139,92,246,0.3)",
} as const;

// Inset/nested card — ownership gap, sub-panels
export const INSET_CARD = {
  backgroundColor: "rgba(255,255,255,0.02)",
  border: "1px solid var(--g-border-soft)",
} as const;

// ── Tension pills ──────────────────────────────────────────────────────────────

export const TENSION_PILL = {
  color: "var(--g-purple)",
  backgroundColor: "rgba(139,92,246,0.08)",
  border: "1px solid rgba(139,92,246,0.22)",
} as const;

// ── Components ────────────────────────────────────────────────────────────────

export function SectionLabel({ text, color }: { text: string; color: string }) {
  return (
    <p className="text-[10px] font-semibold tracking-[0.12em] uppercase mb-3" style={{ color }}>
      {text}
    </p>
  );
}

export function IconWrap({ children }: { children: React.ReactNode }) {
  return (
    <div
      className="w-7 h-7 rounded-full flex items-center justify-center shrink-0 mt-0.5"
      style={{ backgroundColor: "rgba(139,92,246,0.08)", border: "1px solid rgba(139,92,246,0.2)" }}
    >
      {children}
    </div>
  );
}
