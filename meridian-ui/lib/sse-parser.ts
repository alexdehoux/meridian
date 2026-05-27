import type { PipelineEvent } from "./types";

export function parseSSELine(raw: string): PipelineEvent | null {
  const line = raw.replace(/^data: /, "").trim();
  if (!line) return null;
  try {
    return JSON.parse(line) as PipelineEvent;
  } catch {
    return null;
  }
}

export function splitSSEBuffer(buffer: string): { parts: string[]; remainder: string } {
  const chunks = buffer.split("\n\n");
  const remainder = chunks.pop() ?? "";
  return { parts: chunks.filter(Boolean), remainder };
}

export async function* readSSEStream(
  body: ReadableStream<Uint8Array>
): AsyncGenerator<PipelineEvent> {
  const reader = body.getReader();
  const decoder = new TextDecoder();
  let buffer = "";

  while (true) {
    const { done, value } = await reader.read();
    if (done) break;
    buffer += decoder.decode(value, { stream: true });
    const { parts, remainder } = splitSSEBuffer(buffer);
    buffer = remainder;
    for (const part of parts) {
      const event = parseSSELine(part);
      if (event) yield event;
    }
  }
}
