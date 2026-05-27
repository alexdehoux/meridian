import { NextResponse } from "next/server";
import fs from "fs/promises";
import path from "path";

const MERIDIAN_OUTPUT_DIR = path.join(
  process.cwd(),
  "..",
  "intelligence",
  "00-portfolio-synthesis",
  "outputs",
  "meridian"
);

export async function GET() {
  let files: string[];
  try {
    files = await fs.readdir(MERIDIAN_OUTPUT_DIR);
  } catch {
    return NextResponse.json({ error: "Meridian output directory not found" }, { status: 404 });
  }

  const artifactFiles = files
    .filter((f) => f.startsWith("strategic_drift_artifact_") && f.endsWith(".json"))
    .sort()
    .reverse();

  if (artifactFiles.length === 0) {
    return NextResponse.json({ error: "No strategic drift artifact found" }, { status: 404 });
  }

  const latestPath = path.join(MERIDIAN_OUTPUT_DIR, artifactFiles[0]);
  const content = await fs.readFile(latestPath, "utf-8");
  const artifact = JSON.parse(content);

  return NextResponse.json(artifact);
}
