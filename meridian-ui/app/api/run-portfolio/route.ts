import { NextRequest } from "next/server";
import { spawn } from "child_process";
import path from "path";
import fs from "fs/promises";
import os from "os";
import type { PortfolioOutput, DiscoveryBrief } from "@/lib/types";

const AGENT_DIR = path.join(process.cwd(), "..", "intelligence", "00-portfolio-synthesis");
const PYTHON_BIN = path.join(AGENT_DIR, ".venv", "bin", "python");
const OUTPUT_DIR = path.join(AGENT_DIR, "outputs");
const SESSIONS_DIR = path.join(process.cwd(), "data", "sessions");

function encode(obj: unknown): Uint8Array {
  return new TextEncoder().encode(`data: ${JSON.stringify(obj)}\n\n`);
}

function delay(ms: number): Promise<void> {
  return new Promise((r) => setTimeout(r, ms));
}

export async function POST(req: NextRequest) {
  const body = await req.json();
  const { briefIds } = body as { briefIds: string[] };

  if (!Array.isArray(briefIds) || briefIds.length < 2) {
    return Response.json({ error: "briefIds must be an array of 2+ filenames" }, { status: 400 });
  }

  if (!briefIds.every((id) => typeof id === "string")) {
    return Response.json({ error: "briefIds must contain only string filenames" }, { status: 400 });
  }

  // Load each saved brief by filename
  const briefs: DiscoveryBrief[] = [];
  for (const filename of briefIds) {
    const safe = path.basename(filename); // prevent path traversal
    const raw = await fs.readFile(path.join(SESSIONS_DIR, safe), "utf-8");
    briefs.push(JSON.parse(raw) as DiscoveryBrief);
  }

  const tmpFile = path.join(os.tmpdir(), `sc_portfolio_${Date.now()}.json`);
  await fs.writeFile(tmpFile, JSON.stringify({ discovery_briefs: briefs }));

  const stream = new ReadableStream({
    async start(controller) {
      let closed = false;
      const safeClose = () => { if (!closed) { closed = true; controller.close(); } };
      try {
        await fs.mkdir(OUTPUT_DIR, { recursive: true });
        controller.enqueue(encode({ type: "log", message: `Synthesizing ${briefs.length} discovery briefs…` }));

        const proc = spawn(
          PYTHON_BIN,
          ["portfolio_synthesis_layer.py", "--input", tmpFile, "--output-dir", OUTPUT_DIR],
          { cwd: AGENT_DIR, env: { ...process.env, PYTHONUNBUFFERED: "1" } }
        );

        let stderrBuffer = "";
        proc.stdout.on("data", (chunk: Buffer) => {
          for (const line of chunk.toString().split("\n").filter(Boolean)) {
            controller.enqueue(encode({ type: "log", message: line }));
          }
        });
        proc.stderr.on("data", (chunk: Buffer) => { stderrBuffer += chunk.toString(); });

        proc.on("close", async (code) => {
          if (code === 0) {
            try {
              const files = await fs.readdir(OUTPUT_DIR);
              const jsonFiles = files
                .filter((f) => f.startsWith("portfolio_") && f.endsWith(".json"))
                .sort().reverse();

              if (!jsonFiles[0]) {
                controller.enqueue(encode({ type: "error", message: "No portfolio output file found" }));
              } else {
                const raw = await fs.readFile(path.join(OUTPUT_DIR, jsonFiles[0]), "utf-8");
                const rawOutput = JSON.parse(raw) as PortfolioOutput;

                // Normalize to PortfolioOutput shape
                const output: PortfolioOutput = {
                  ...rawOutput,
                  briefs_analyzed: briefs.length,
                  confidence_level: rawOutput.portfolio_confidence,
                };

                controller.enqueue(encode({
                  type: "section", name: "stat_strip",
                  data: {
                    briefs_analyzed: briefs.length,
                    pm_count: output.pm_count,
                    shared_gaps_found: output.shared_roadmap_gaps?.length ?? 0,
                    cross_pm_contradictions: output.cross_pm_contradictions?.length ?? 0,
                    confidence_level: output.portfolio_confidence,
                  },
                }));

                await delay(300);

                for (const theme of (output.portfolio_themes ?? [])) {
                  controller.enqueue(encode({ type: "section", name: "portfolio_theme", data: theme }));
                  await delay(200);
                }

                for (const gap of (output.shared_roadmap_gaps ?? [])) {
                  controller.enqueue(encode({ type: "section", name: "shared_gap", data: gap }));
                  await delay(200);
                }

                for (const contradiction of (output.cross_pm_contradictions ?? [])) {
                  controller.enqueue(encode({ type: "section", name: "cross_pm_contradiction", data: contradiction }));
                  await delay(200);
                }

                if (output.strategic_patterns) {
                  controller.enqueue(encode({ type: "section", name: "strategic_patterns", data: output.strategic_patterns }));
                  await delay(300);
                }

                controller.enqueue(encode({ type: "section", name: "recommendation", data: output.portfolio_recommendation }));
                controller.enqueue(encode({ type: "complete", output }));
              }
            } catch (e) {
              controller.enqueue(encode({ type: "error", message: String(e) }));
            }
          } else {
            const detail = stderrBuffer.trim().split("\n").pop() ?? "";
            controller.enqueue(encode({ type: "error", message: detail || `Process exited with code ${code}` }));
          }
          await fs.unlink(tmpFile).catch(() => {});
          safeClose();
        });

        proc.on("error", (err) => {
          controller.enqueue(encode({ type: "error", message: err.message }));
          fs.unlink(tmpFile).catch(() => {});
          safeClose();
        });
      } catch (err) {
        controller.enqueue(encode({ type: "error", message: String(err) }));
        await fs.unlink(tmpFile).catch(() => {});
        safeClose();
      }
    },
  });

  return new Response(stream, {
    headers: { "Content-Type": "text/event-stream", "Cache-Control": "no-cache", Connection: "keep-alive" },
  });
}
