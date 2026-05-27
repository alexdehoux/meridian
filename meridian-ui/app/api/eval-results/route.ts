import { NextResponse } from "next/server";
import fs from "fs/promises";
import path from "path";

const RESULTS_DIR = path.join(
  process.cwd(),
  "..",
  "intelligence",
  "00-portfolio-synthesis",
  "evals",
  "results"
);

export async function GET() {
  let files: string[];
  try {
    files = await fs.readdir(RESULTS_DIR);
  } catch {
    return NextResponse.json({ error: "No eval results found" }, { status: 404 });
  }

  const resultFiles = files
    .filter((f) => f.startsWith("eval_results_") && f.endsWith(".json"))
    .sort()
    .reverse();

  if (resultFiles.length === 0) {
    return NextResponse.json({ error: "No eval results found" }, { status: 404 });
  }

  const latest = await fs.readFile(path.join(RESULTS_DIR, resultFiles[0]), "utf-8");
  return NextResponse.json(JSON.parse(latest));
}
