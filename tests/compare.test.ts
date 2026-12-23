import { describe, expect, it } from "vitest";
import { compareStep, parseCompare, shortlistedRows, tuitionBasisNote, withCompare } from "../src/lib/compare";
import { DEFAULT_FILTERS, isFiltered, panelFilterCount, parseFilters, serializeFilters } from "../src/lib/filters";
import { buildRows } from "../src/lib/rows";
import type { Programme, Source } from "../src/lib/types";
import fx from "./fixtures/demo/fx.json";
import programmes from "./fixtures/demo/programmes.json";
import scholarships from "./fixtures/demo/scholarships.json";

const rows = buildRows(programmes as Programme[], scholarships as never, fx);
const [first] = programmes as Programme[];
const rowOf = (p: Partial<Programme>) => buildRows([{ ...first, ...p }], [], fx)[0];

describe("shortlistedRows", () => {
  it("keeps the order in which programmes were added", () => {
    const ids = [rows[2].id, rows[0].id];
    expect(shortlistedRows(rows, new Set(ids)).map((r) => r.id)).toEqual(ids);
  });
  it("ignores ids that no longer exist", () => {
    expect(shortlistedRows(rows, new Set(["gone", rows[1].id]))).toEqual([rows[1]]);
  });
});

describe("compareStep", () => {
  it("opens for 2 to 4 programmes and says what to do otherwise", () => {
    expect(compareStep(0)).toEqual({ ready: false, hint: null });
    expect(compareStep(1)).toEqual({ ready: false, hint: "Shortlist one more programme to compare them." });
    expect([2, 3, 4].map((n) => compareStep(n).ready)).toEqual([true, true, true]);
    expect(compareStep(5)).toEqual({ ready: false, hint: "You can compare up to 4 programmes. Take 1 off your shortlist." });
    expect(compareStep(7).hint).toContain("Take 3 off");
  });
});

describe("compare in the URL", () => {
  it("is added next to the filters and left out when closed", () => {
    expect(withCompare("country=NZ", true)).toBe("country=NZ&compare=1");
    expect(withCompare("", true)).toBe("compare=1");
    expect(withCompare("country=NZ", false)).toBe("country=NZ");
  });
  it("reads back, and rejects other values", () => {
    expect(parseCompare("?country=NZ&compare=1")).toBe(true);
    expect(parseCompare("?compare=yes")).toBe(false);
    expect(parseCompare("")).toBe(false);
  });
  it("is not a filter", () => {
    const f = { ...DEFAULT_FILTERS, country: "NZ" };
    expect(parseFilters(`?${withCompare(serializeFilters(f), true)}`)).toEqual(f);
    const none = parseFilters("?compare=1");
    expect(isFiltered(none)).toBe(false);
    expect(panelFilterCount(none)).toBe(0);
  });
});

describe("tuitionBasisNote", () => {
  const fee = { tuition_raw: 1000, currency: "EUR", tuition_range_min: null, tuition_range_max: null, duration_months: 24 };
  it("says that a total covers the whole programme, and which fee it comes from", () => {
    expect(tuitionBasisNote(rowOf({ ...fee, tuition_basis: "full_programme" }))).toBe("Whole programme");
    expect(tuitionBasisNote(rowOf({ ...fee, tuition_basis: "per_year" }))).toBe("Whole programme, from EUR 1,000 per year");
  });
  it("adds nothing to an unknown total or to no fee", () => {
    expect(tuitionBasisNote(rowOf({ ...fee, tuition_raw: null, tuition_basis: null }))).toBeNull();
    expect(tuitionBasisNote(rowOf({ ...fee, tuition_basis: "unknown" }))).toBeNull();
    expect(tuitionBasisNote(rowOf({ ...fee, tuition_raw: 0, tuition_basis: "full_programme" }))).toBeNull();
  });
});

describe("official pages of a row", () => {
  it("links the registered sources only", () => {
    const source = { id: "s1", url: "https://uni.example/fees", last_success_at: null } as Source;
    const [row] = buildRows([{ ...first, sources: ["s1", "gone"] }], [], fx, [source]);
    expect(row.official_pages).toEqual([{ url: "https://uni.example/fees", label: "uni.example" }]);
  });
});
