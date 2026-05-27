import { NextResponse } from "next/server";
import fs from "fs/promises";
import path from "path";
import type { MeridianTeamPerspective, TeamSignal } from "@/lib/meridian-types";

const BUNDLE_DIR = path.join(
  process.cwd(),
  "..",
  "intelligence",
  "01-discovery",
  "inputs",
  "strategic-drift"
);

const TEAM_ORDER = [
  "SMB Growth",
  "Mid-Market Expansion",
  "Merchant Intelligence",
  "Merchant Research",
  "Finance Strategy + Platform Operations",
];

const COLORS: MeridianTeamPerspective["color"][] = [
  "blue",
  "emerald",
  "violet",
  "orange",
  "rose",
];

function humanizeMetricName(name: string): string {
  return name.replace(/_/g, " ").replace(/\b\w/g, (c) => c.toUpperCase());
}

function formatMetricValue(metric: Record<string, unknown>): string {
  if (typeof metric.delta === "string") return metric.delta;
  if (metric.current_value != null) {
    const unit = String(metric.unit ?? "");
    if (unit === "percent") return `${metric.current_value}%`;
    if (unit === "features") return `${metric.current_value} features`;
    return String(metric.current_value);
  }
  if (typeof metric.trend === "string") {
    const t = metric.trend;
    return t.length > 22 ? t.slice(0, 20) + "…" : t;
  }
  return "–";
}

function toDirection(trend: unknown): "up" | "down" | "stable" {
  if (trend === "up") return "up";
  if (trend === "down") return "down";
  return "stable";
}

function firstSentence(text: string): string {
  const match = text.match(/^[^.!?]+[.!?]/);
  return match ? match[0].trim() : text.slice(0, 120).trim();
}

type BundleData = {
  session_id?: string;
  source_team?: string;
  team_focus?: string | null;
  local_interpretation?: string;
  organizational_assumptions?: string[];
  observed_metrics?: Record<string, unknown>[];
  operational_signals?: string[];
  recommended_actions?: string[];
  risks?: string[];
};

function bundleToTeam(
  data: BundleData,
  color: MeridianTeamPerspective["color"]
): MeridianTeamPerspective {
  const teamName = data.source_team ?? "Unknown";
  const focus =
    data.team_focus ||
    (data.local_interpretation ? firstSentence(data.local_interpretation) : "");
  const hypothesis = data.local_interpretation ?? "";

  const metrics: Record<string, unknown>[] = data.observed_metrics ?? [];
  let signals: TeamSignal[];

  if (metrics.length > 0) {
    signals = metrics.slice(0, 4).map((m) => ({
      label: humanizeMetricName(String(m.name ?? "")),
      value: formatMetricValue(m),
      direction: toDirection(m.trend),
    }));
  } else {
    signals = (data.operational_signals ?? []).slice(0, 4).map((s) => ({
      label: s,
      value: "–",
      direction: "stable" as const,
    }));
  }

  return {
    id: (data.session_id ?? teamName).replace(/[^a-z0-9-]/gi, "-").toLowerCase(),
    team: teamName,
    focus,
    hypothesis,
    color,
    signals,
    assumptions: data.organizational_assumptions ?? [],
    recommended_action: data.recommended_actions?.[0] ?? null,
    risks: data.risks ?? [],
  };
}

export async function GET() {
  let files: string[];
  try {
    files = await fs.readdir(BUNDLE_DIR);
  } catch {
    return NextResponse.json({ error: "Bundle directory not found" }, { status: 404 });
  }

  const bundleFiles = files.filter((f) => f.endsWith(".json"));

  const bundles = await Promise.all(
    bundleFiles.map(async (f) => {
      const content = await fs.readFile(path.join(BUNDLE_DIR, f), "utf-8");
      return JSON.parse(content) as BundleData;
    })
  );

  const indexed = new Map<string, BundleData>();
  for (const b of bundles) {
    if (b.source_team) indexed.set(b.source_team, b);
  }

  const teams: MeridianTeamPerspective[] = [];
  for (let i = 0; i < TEAM_ORDER.length; i++) {
    const teamName = TEAM_ORDER[i];
    const data = indexed.get(teamName);
    if (data) teams.push(bundleToTeam(data, COLORS[i]));
  }

  // Include any bundles not in the fixed order
  for (const b of bundles) {
    if (b.source_team && !TEAM_ORDER.includes(b.source_team)) {
      teams.push(bundleToTeam(b, COLORS[teams.length % COLORS.length]));
    }
  }

  return NextResponse.json(teams);
}
