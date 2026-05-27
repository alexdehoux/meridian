export type TensionType =
  | "METRIC_OWNERSHIP_OUTCOME_GAP"
  | "INCENTIVE_PERPENDICULARITY"
  | "PROXY_DIVERGENCE"
  | "UNDECLARED_DEPENDENCY"
  | "TEMPORAL_CAUSALITY_GAP"
  | "CONFIDENCE_ASYMMETRY"
  | "SEGMENT_FRAGMENTATION";

export const TENSION_TYPE_LABELS: Record<TensionType, string> = {
  METRIC_OWNERSHIP_OUTCOME_GAP: "Metric ownership gap",
  INCENTIVE_PERPENDICULARITY: "Incentive perpendicularity",
  PROXY_DIVERGENCE: "Proxy divergence",
  UNDECLARED_DEPENDENCY: "Undeclared dependency",
  TEMPORAL_CAUSALITY_GAP: "Temporal causality gap",
  CONFIDENCE_ASYMMETRY: "Confidence asymmetry",
  SEGMENT_FRAGMENTATION: "Segment fragmentation",
};

export interface StrategicDriftArtifact {
  schema_version: string;
  generated_at: string;
  source_brief_version: string;
  team_count: number;
  status: string;
  severity: "high" | "medium" | "low";
  drift_vector: string;
  active_tension_types: TensionType[];
  active_tension_summary: string;
  dominant_hypothesis: string;
  reinforcing_evidence: string[];
  contradictory_evidence: string[];
  hidden_operational_driver: string;
  organizational_blindspot: string;
  executive_consequence: string;
  recommended_intervention: string;

  // Single synthesized root-cause sentence. Emitted by the synthesis pipeline
  // (Phase B); the Leadership View falls back to hidden_operational_driver
  // until the renderer produces it.
  root_cause_statement?: string;

  // Structured cross-team owners. When present, the UI renders the spanning
  // ownership sentence. When absent, defaults to PM-team-only body.
  cross_team_owners?: { team: string; accountability: string }[];
}

export interface TeamSignal {
  label: string;
  value: string;
  direction: "up" | "down" | "stable";
}

export interface MeridianTeamPerspective {
  id: string;
  team: string;
  focus: string;
  hypothesis: string;
  color: "blue" | "emerald" | "violet" | "orange" | "rose";
  signals: TeamSignal[];
  assumptions: string[];
  recommended_action: string | null;
  risks: string[];
}

export type MeridianTab = "inputs" | "synthesis" | "leadership" | "guardrails";
