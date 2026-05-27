import { parseSSELine, splitSSEBuffer } from "@/lib/sse-parser";

describe("parseSSELine", () => {
  it("parses a valid data line", () => {
    const event = parseSSELine('data: {"type":"log","message":"hello"}');
    expect(event).toEqual({ type: "log", message: "hello" });
  });

  it("parses a line without the data: prefix", () => {
    const event = parseSSELine('{"type":"complete","output":{}}');
    expect(event).toEqual({ type: "complete", output: {} });
  });

  it("returns null for empty lines", () => {
    expect(parseSSELine("")).toBeNull();
    expect(parseSSELine("   ")).toBeNull();
  });

  it("returns null for non-JSON lines", () => {
    expect(parseSSELine("data: not json")).toBeNull();
  });

  it("parses section events", () => {
    const event = parseSSELine('data: {"type":"section","name":"stat_strip","data":{"count":5}}');
    expect(event).toEqual({ type: "section", name: "stat_strip", data: { count: 5 } });
  });
});

describe("splitSSEBuffer", () => {
  it("splits on double newlines and returns remainder", () => {
    const { parts, remainder } = splitSSEBuffer("a\n\nb\n\nc");
    expect(parts).toEqual(["a", "b"]);
    expect(remainder).toBe("c");
  });

  it("handles empty buffer", () => {
    const { parts, remainder } = splitSSEBuffer("");
    expect(parts).toEqual([]);
    expect(remainder).toBe("");
  });
});
