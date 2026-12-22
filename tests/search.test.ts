import { describe, expect, it } from "vitest";
import { applyFilters, DEFAULT_FILTERS, parseFilters } from "../src/lib/filters";
import { subjectList } from "../src/lib/format";
import { buildRows } from "../src/lib/rows";
import { matchesSearch } from "../src/lib/search";
import type { Programme } from "../src/lib/types";
import fx from "./fixtures/demo/fx.json";
import programmes from "./fixtures/demo/programmes.json";
import scholarships from "./fixtures/demo/scholarships.json";

const none = new Set<string>();
const rows = buildRows(programmes as Programme[], scholarships as never, fx);

describe("search and subjects", () => {
  const base = { ...rows[0], university: "University of Tuebingen", name: "Machine Learning", subjects: ["AI"], degree_level: "phd" as const };
  it("ignores accents, and ü also matches ue", () => {
    expect(matchesSearch(base, "Tübingen")).toBe(true);
    expect(matchesSearch({ ...base, university: "Università di Zürich" }, "universita zuerich")).toBe(true);
    expect(matchesSearch({ ...base, university: "Zürich" }, "zurich")).toBe(true);
    expect(matchesSearch(base, "Köln")).toBe(false);
  });
  it("matches the degree level and both names of a merged subject", () => {
    expect(matchesSearch(base, "phd artificial intelligence")).toBe(true);
    expect(matchesSearch(base, "master")).toBe(false);
  });
  it("treats AI and Artificial Intelligence as one subject, also in old URLs", () => {
    expect(subjectList(["Artificial Intelligence", "AI"])).toEqual(["AI"]);
    const f = parseFilters("?subject=Artificial+Intelligence");
    const both = [base, { ...base, id: "x", subjects: ["Artificial Intelligence"] }];
    expect(applyFilters(both, f, none)).toHaveLength(2);
  });
});
