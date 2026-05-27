export interface ExternalSignal {
  source_type: "interview" | "nps" | "support_ticket" | "review" | "behavioral";
  content: string;
  date: string;
  signal_weight: "high" | "medium" | "low";
  signal_class: "attitudinal" | "behavioral";
}

export interface InternalSignal {
  source_type: "meeting_notes" | "slack_export" | "retro" | "design_review" | "postmortem";
  content: string;
  date: string;
}

export interface RoadmapItem {
  item_id: string;
  title: string;
  status: string;
  description?: string;
}

export interface SignalBundle {
  schema_version: string;
  session_id: string;
  created_at: string;
  context_age_days: number;
  external_signals: ExternalSignal[];
  internal_signals: InternalSignal[];
  roadmap_snapshot: RoadmapItem[];
}

export interface ValidationResult {
  valid: boolean;
  error?: string;
  stale_context_warning?: boolean;
  contradiction_detection_enabled?: boolean;
  human_review_required?: boolean;
  review_reason?: string;
  blocked_sections?: string[];
  signal_counts?: {
    external: number;
    internal: number;
    attitudinal: number;
    behavioral: number;
    roadmap: number;
  };
  detected_mode?: "existing_product" | "net_new";
}

export interface Contradiction {
  id: string;
  severity: "critical" | "moderate" | "low";
  implication: string;
  external_claim?: string;
  internal_claim?: string;
  external_evidence?: string;
  internal_evidence?: string;
  resolved?: boolean;
}

export interface PainTheme {
  theme: string;
  frequency?: "high" | "medium" | "low";
  confidence_score?: number;
  signal_class_present?: string;
  validation_status?: "validated" | "directional" | "hypothesis";
  evidence?: string[];
}

export interface RoadmapGap {
  description: string;
  evidence_strength?: string;
  supporting_evidence?: string[];
}

export interface DiscoveryBrief {
  schema_version: string;
  prompt_version: string;
  session_id: string;
  generated_at: string;
  stale_context_warning: boolean;
  confidence_level: "high" | "medium" | "low";
  confidence_rationale: string;
  signal_counts: {
    external: number;
    internal: number;
    attitudinal: number;
    behavioral: number;
  };
  pain_themes: PainTheme[];
  contradictions: Contradiction[];
  roadmap_gaps: RoadmapGap[];
  fast_follows?: RoadmapItem[];
  low_hanging_fruit?: RoadmapItem[];
  items_to_reconsider?: RoadmapItem[];
  blocked_sections?: string[];
  human_review_required: boolean;
  review_reason?: string;
  grounding_check_passed: boolean;
  eval_passed: boolean;
  executive_summary?: string;
}

export interface PriorContextItem {
  type: "prior_contradiction" | "prior_decision" | "unresolved_gap";
  reference_id: string;
  summary: string;
  cycle_date?: string;
  dismissed?: boolean;
}

export interface MemoryData {
  prior_context: PriorContextItem[];
  total_cycles: number;
}

export interface ExecutionStep {
  step: number;
  label: string;
  status: "pending" | "running" | "complete" | "warning";
  detail?: string;
}

export type ContradictionReviewState = Record<string, { reviewed: boolean; note?: string; escalated?: boolean }>;

// --- Pipeline types ---

export type StepId = 1 | 2 | 3 | 4 | 5 | 6;
export type PortfolioStepId = 0;
export type AnyStepId = PortfolioStepId | StepId;
export type StepStatus = "pending" | "running" | "complete" | "error";

export interface PipelineStepState {
  id: AnyStepId;
  label: string;
  status: StepStatus;
  summary?: string;      // one-liner shown in sidebar when complete
  liveDetail?: string;   // "analyzing gap 2/3…" shown while running
}

export interface PipelineEvent {
  type: "step" | "section" | "complete" | "error" | "log";
  step?: number;
  status?: StepStatus;
  detail?: string;
  name?: string;    // section name e.g. "stat_strip", "theme_card"
  data?: unknown;   // section payload
  output?: unknown; // final output on complete
  message?: string; // log/error text
}

// --- Per-agent output types ---

export interface CompetitiveGap {
  gap_id: string;
  gap_name: string;
  verdict: "open" | "crowded" | "unclear";
  context: string;
  competitors_with_it: string[];
}

export interface CompetitiveOutput {
  gaps_analyzed: number;
  open_count: number;
  crowded_count: number;
  overall_urgency: "high" | "medium" | "low";
  urgency_rationale: string;
  gaps: CompetitiveGap[];
}

export interface PrioritizationCandidate {
  candidate_id: string;
  name: string;
  composite_score: number;
  evidence_strength: "high" | "medium" | "low";
  effort_signal: "high" | "medium" | "low";
  recommended_action: string;
  rationale?: string;
}

export interface PrioritizationOutput {
  candidates_scored: number;
  top_score: number;
  confidence_level: "high" | "medium" | "low";
  human_review_required: boolean;
  candidates: PrioritizationCandidate[];
  top_recommendation: PrioritizationCandidate;
}

export interface PRDOutput {
  guardrail_triggered: boolean;
  guardrail_metric?: string;
  sections: {
    problem: string;
    goals: string;
    users: string;
    solution: string;
    requirements: string;
    metrics: string;
    risks: string;
    timeline: string;
    open_questions: string;
    appendix: string;
  };
}

export interface MetricCard {
  metric_id: string;
  name: string;
  current_value: string;
  trend: "up" | "down" | "stable";
  status: "on_track" | "at_risk" | "off_track";
  is_guardrail: boolean;
  narrative_hint: string;
  sparkline_data?: number[];
}

export interface MetricsOutput {
  overall_status: "on_track" | "at_risk" | "off_track";
  guardrail_status: "healthy" | "at_risk" | "triggered";
  days_post_launch: number;
  metrics: MetricCard[];
}

export interface CommsOutput {
  weekly_update: {
    engineering: string;
    leadership: string;
    stakeholder: string;
  };
  strategic_brief: {
    brief_type: string;
    headline: string;
    body: string;
    recommended_action: string;
    risks: string[];
  };
}

export interface PortfolioTheme {
  theme_cluster: string;
  contributing_themes: string[];
  signal_count_total?: number;
  appears_in_count?: number;
}

export interface SharedGap {
  gap_summary: string;
  appears_in: string[];
  platform_opportunity?: string;
}

export interface CrossPMContradiction {
  topic: string;
  brief_a_session: string;
  brief_b_session: string;
  brief_a_signal?: string;
  brief_b_signal?: string;
  resolution_needed?: boolean;
}

export interface PortfolioOutput {
  pm_count: number;
  portfolio_confidence: "high" | "medium" | "low";
  portfolio_themes: PortfolioTheme[];
  shared_roadmap_gaps: SharedGap[];
  cross_pm_contradictions: CrossPMContradiction[];
  strategic_patterns?: string;
  portfolio_recommendation?: string;
  human_review_required: boolean;
  review_reason?: string;
  // flattened stat helpers added by route
  briefs_analyzed?: number;
  confidence_level?: "high" | "medium" | "low";
}

export interface SavedSessionMeta {
  filename: string;
  session_id: string;
  generated_at: string;
  run_name?: string;
}
