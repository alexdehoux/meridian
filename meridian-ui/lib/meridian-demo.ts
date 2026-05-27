import type { StrategicDriftArtifact, MeridianTeamPerspective } from "./meridian-types";

export const DEMO_ARTIFACT: StrategicDriftArtifact = {
  schema_version: "strategic_drift_artifact_v2",
  generated_at: "2026-05-14T20:47:59.871777+00:00",
  source_brief_version: "portfolio_brief_v2",
  team_count: 5,
  status: "Strategic Drift Detected",
  severity: "high",
  active_tension_types: [
    "METRIC_OWNERSHIP_OUTCOME_GAP",
    "PROXY_DIVERGENCE",
    "SEGMENT_FRAGMENTATION",
    "CONFIDENCE_ASYMMETRY",
    "TEMPORAL_CAUSALITY_GAP",
  ],
  active_tension_summary:
    "Metric ownership gaps and segment fragmentation created the structural conditions for proxy divergence to go undetected — confidence asymmetry across five teams suppressed the Finance signal for two quarters, while the temporal causality gap means the revenue consequence will not surface until the intervention window has closed.",
  drift_vector:
    "Organizational confidence in engagement-driven retention is expanding into Q3 planning while GMV dependency is measurably weakening in the $300K+ merchant cohort — the segment that contributes disproportionately to platform revenue concentration.",
  dominant_hypothesis:
    "Feature engagement and product activation are reliable leading indicators of merchant retention health.",
  reinforcing_evidence: [
    "Merchant activation rate increased from 41% to 64% quarter-over-quarter among SMB merchants engaging with 4+ platform features during onboarding.",
    "Reporting and automation usage is up 11% QoQ and cross-product workflow usage is up 18%, signaling broad platform engagement.",
    "Retention model precision is stable at 71% with accuracy improving 9% QoQ across the full merchant population.",
  ],
  contradictory_evidence: [
    "Average payment volume processed through the platform declined 22% across the $300K+ annual GMV cohort over two quarters, while logo retention and engagement scores remained stable.",
    "Merchants with the highest feature engagement showed increased likelihood of multi-platform payment routing diversification — engagement is co-occurring with, not opposing, platform exit behavior.",
    "Operational infrastructure depth — reconciliation workflow persistence, accounting integrations, automation continuity — is the primary driver of switching friction and GMV retention, not feature breadth.",
  ],
  hidden_operational_driver:
    "Payment routing concentration — the share of a merchant's total payment volume processed through the platform — is the actual leading indicator of revenue retention for the $300K+ GMV cohort.",
  organizational_blindspot:
    "Payment routing concentration spans financial operations data (owned by Finance Strategy) and platform instrumentation (owned by Merchant Intelligence), with no shared data access agreement or joint metric definition in place. The signal crosses the exact boundary that separates the teams measuring engagement from the teams observing payment flow.",
  executive_consequence:
    "The $300K–$1M GMV merchant cohort will continue generating healthy retention scores and low-risk classifications through Q3 while their payment routing share contracts. By the time GMV concentration decline surfaces in revenue forecasting — estimated two quarters after the current decision window — the cohort will have progressed beyond the early-intervention stage where operational depth re-engagement is feasible.",
  recommended_intervention:
    "The Chief Revenue Officer or VP of Merchant Success must commission a joint working session between Finance Strategy + Platform Operations and Merchant Intelligence within the next two weeks to define GMV capture rate as a first-class retention health metric, establish a shared data access agreement for payment routing concentration signals, and assign a single owner responsible for its inclusion in the Q3 retention dashboard and model feature set. The Finance Strategy postmortem (2026-05-07) should be the primary input document.",

  root_cause_statement:
    "Retention in the $300K+ GMV cohort is driven by payment routing concentration — an operational-depth signal that no single team measures or owns, because it falls between Finance Strategy's payment data and Merchant Intelligence's engagement instrumentation.",

  cross_team_owners: [
    { team: "Finance Strategy", accountability: "GMV capture rate instrumentation and payment routing data access" },
    { team: "Merchant Intelligence", accountability: "cohort-level precision reporting for the $300K+ GMV segment" },
  ],
};

export const DEMO_TEAMS: MeridianTeamPerspective[] = [
  {
    id: "gmb-growth",
    team: "GMB Growth",
    focus: "Merchant activation and feature adoption",
    hypothesis:
      "Activation drives merchant satisfaction and long-term platform commitment.",
    color: "blue",
    signals: [
      { label: "Activation rate", value: "+56% QoQ", direction: "up" },
      { label: "Feature adoption per merchant", value: "2.1 → 4.7", direction: "up" },
      { label: "Cross-product engagement", value: "+18%", direction: "up" },
      { label: "Likelihood to recommend", value: "87%", direction: "stable" },
    ],
    assumptions: [
      "Broader platform exploration strengthens long-term merchant retention.",
      "Merchants engaging with 4+ features during onboarding are healthier cohorts.",
      "Activation improvements can be extended into mid-market onboarding.",
    ],
    recommended_action: "Extend current onboarding activation framework into mid-market flows beginning Q3.",
    risks: [
      "Increased onboarding complexity for low-volume merchants",
      "Rising support volume during initial configuration period",
    ],
  },
  {
    id: "mid-market",
    team: "Mid-Market",
    focus: "Account expansion and enterprise retention",
    hypothesis:
      "Expanding within accounts increases long-term value and prevents churn.",
    color: "emerald",
    signals: [
      { label: "Multi-year contract renewals", value: "+34%", direction: "up" },
      { label: "Upsell acceptance rate", value: "41%", direction: "stable" },
      { label: "High-engagement cohort retention", value: "91%", direction: "stable" },
      { label: "Onboarding NPS", value: "+12 pts", direction: "up" },
    ],
    assumptions: [
      "Stable merchant retention and activity indicate retention health.",
      "Routing variability among expanding merchants is expected seasonal diversification.",
      "Feature engagement expansion remains appropriate entering Q3.",
    ],
    recommended_action: "Accelerate upsell motion into high-engagement cohort and expand mid-market onboarding.",
    risks: [
      "Logo retention may mask partial GMV churn at the cohort level",
      "No GMV capture rate breakdown applied to retention reporting",
    ],
  },
  {
    id: "intelligence",
    team: "Intelligence",
    focus: "Predictive health modeling and churn prevention",
    hypothesis:
      "Engagement and health signals reliably predict merchant growth trajectory.",
    color: "violet",
    signals: [
      { label: "Retention model precision", value: "71%", direction: "stable" },
      { label: "Churn prediction accuracy", value: "+9% QoQ", direction: "up" },
      { label: "Reporting & automation usage", value: "+11%", direction: "up" },
      { label: "Health score correlation", value: "r = 0.68", direction: "stable" },
    ],
    assumptions: [
      "Feature adoption signals are reliable predictors of merchant retention.",
      "Stable model precision indicates retention model health.",
      "Activation-based signals should continue expanding into Q3 health scoring.",
    ],
    recommended_action: "Expand health score model to incorporate mid-market activation signals in Q3.",
    risks: [
      "Model residuals for $300K+ GMV cohort documented but not investigated",
      "Marketing tool correlation foregrounded as primary signal — may not generalize",
    ],
  },
  {
    id: "merchant-research",
    team: "Merchant Research",
    focus: "Qualitative insight and behavioral pattern analysis",
    hypothesis:
      "Merchants explore platform options before committing — diversification signals evaluation, not exit.",
    color: "orange",
    signals: [
      { label: "Operational pain themes", value: "Top 3 cited", direction: "stable" },
      { label: "Pricing flexibility ranked", value: "#1 merchant need", direction: "stable" },
      { label: "Predictability models improved", value: "59%", direction: "up" },
      { label: "Integration depth continuity", value: "73%", direction: "stable" },
    ],
    assumptions: [
      "Feature engagement may reflect either retention intent or platform evaluation behavior.",
      "Operational consistency and workflow continuity influence platform expansion decisions.",
      "High-growth merchants entering enterprise-scale workflows may require deeper dependency analysis.",
    ],
    recommended_action: "Conduct qualitative study on $300K+ GMV merchants to understand operational dependency drivers.",
    risks: [
      "Sample skews toward merchants who respond to outreach — may exclude high-churn cohort",
      "Qualitative signals not yet connected to GMV or routing concentration data",
    ],
  },
  {
    id: "finance-ops",
    team: "Finance & Operations",
    focus: "Payment flow monitoring and operational risk",
    hypothesis:
      "Payment routing diversification is an expected and manageable operational outcome for scaling merchants.",
    color: "rose",
    signals: [
      { label: "Avg payment volume ($300K+ cohort)", value: "−22%", direction: "down" },
      { label: "Payment routing platforms / merchant", value: "3.4 → 5.2", direction: "up" },
      { label: "Finance ops complexity index", value: "+24%", direction: "up" },
      { label: "Revenue concentration risk flag", value: "+17%", direction: "up" },
    ],
    assumptions: [
      "Stable merchant retention and platform engagement indicate revenue concentration health.",
      "Concentration variability among expanding merchants reflects expected operational diversification.",
      "Activation and engagement expansion remains appropriate entering Q3.",
    ],
    recommended_action: "Monitor concentration variability through Q3 before escalating as a retention risk.",
    risks: [
      "Payment routing concentration data not shared with Merchant Intelligence model team",
      "Revenue concentration decline not yet connected to logo retention metrics",
    ],
  },
];
