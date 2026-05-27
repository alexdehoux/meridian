import { NextResponse } from "next/server";
import path from "path";
import fs from "fs/promises";

const MEMORY_PATH = path.join(
  process.cwd(),
  "..",
  "intelligence",
  "01-discovery",
  "memory",
  "system_memory.json"
);

export async function GET() {
  try {
    const raw = await fs.readFile(MEMORY_PATH, "utf-8");
    const memory = JSON.parse(raw);

    const items: Array<{
      type: string;
      reference_id: string;
      summary: string;
      cycle_date?: string;
    }> = [];

    // Top-level persistent contradictions
    for (const c of memory.persistent_contradictions ?? []) {
      if (!c.resolved) {
        items.push({
          type: "prior_contradiction",
          reference_id: c.contradiction_id ?? c.id ?? String(Math.random()),
          summary: c.description ?? c.summary ?? String(c),
          cycle_date: c.first_seen?.slice(0, 10) ?? c.date?.slice(0, 10),
        });
      }
    }

    // Top-level unresolved roadmap gaps
    for (const g of memory.unresolved_roadmap_gaps ?? []) {
      if (!g.resolved) {
        items.push({
          type: "unresolved_gap",
          reference_id: g.gap_id ?? g.id ?? String(Math.random()),
          summary: g.description ?? g.summary ?? String(g),
          cycle_date: g.first_seen?.slice(0, 10) ?? g.date?.slice(0, 10),
        });
      }
    }

    // Prior decisions not yet tracked
    for (const d of memory.prior_decisions ?? []) {
      if (!d.outcome_tracked) {
        items.push({
          type: "prior_decision",
          reference_id: d.decision_id ?? d.id ?? String(Math.random()),
          summary: d.description ?? d.summary ?? String(d),
          cycle_date: d.date?.slice(0, 10),
        });
      }
    }

    const cycles: unknown[] = memory.discovery_cycles ?? [];

    return NextResponse.json({
      prior_context: items,
      total_cycles: cycles.length,
    });
  } catch {
    return NextResponse.json({ prior_context: [], total_cycles: 0 });
  }
}
