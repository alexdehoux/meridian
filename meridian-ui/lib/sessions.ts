import type { SavedSessionMeta, DiscoveryBrief } from "./types";

export async function listSessions(): Promise<SavedSessionMeta[]> {
  const res = await fetch("/api/sessions");
  const data = await res.json();
  return data.sessions ?? [];
}

export async function saveSession(brief: DiscoveryBrief, runName?: string): Promise<void> {
  await fetch("/api/sessions", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ brief, runName }),
  });
}
