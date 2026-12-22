import { describe, expect, it } from "vitest";
import { lastChecked, sourceLinks } from "../src/lib/sources";
import type { Source } from "../src/lib/types";

describe("sources", () => {
  const src = (id: string, url: string, last_success_at: string | null) => ({ id, url, last_success_at }) as Source;
  const byId = new Map(
    [
      src("a", "https://www.uni.example/fees/", "2026-12-20T01:00:00Z"),
      src("b", "https://www.uni.example/apply.pdf", "2026-12-22T01:00:00Z"),
      src("c", "https://other.example/", null),
    ].map((s) => [s.id, s]),
  );
  it("shows the host, and the page too when a host repeats", () => {
    expect(sourceLinks(["a"], byId).map((l) => l.label)).toEqual(["uni.example"]);
    expect(sourceLinks(["a", "b", "c"], byId).map((l) => l.label)).toEqual(["uni.example/…/fees", "uni.example/…/apply.pdf", "other.example"]);
  });
  it("skips ids without a registered source", () => {
    expect(sourceLinks(["missing"], byId)).toEqual([]);
  });
  it("dates a programme by its least recently read page, unknown when one was never read", () => {
    expect(lastChecked(["a", "b"], byId)).toBe("2026-12-20");
    expect(lastChecked(["a", "c"], byId)).toBeNull();
    expect(lastChecked([], byId)).toBeNull();
  });
});
