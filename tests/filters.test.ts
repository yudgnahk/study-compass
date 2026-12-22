import { describe, expect, it } from "vitest";
import { nextDeadline, intakeYears } from "../src/lib/dates";
import { applyFilters, DEFAULT_FILTERS, isFiltered, parseFilters, parseSort, panelFilterCount, serializeFilters, SORT_OPTIONS, sortValue } from "../src/lib/filters";
import { buildRows } from "../src/lib/rows";
import { formatPartialDate } from "../src/lib/format";
import type { Programme } from "../src/lib/types";
import fx from "./fixtures/demo/fx.json";
import programmes from "./fixtures/demo/programmes.json";
import scholarships from "./fixtures/demo/scholarships.json";

const rows = buildRows(programmes as Programme[], scholarships as never, fx);
const none = new Set<string>();

describe("applyFilters", () => {
  it("defaults to raw tuition ascending with nulls last", () => {
    const out = applyFilters(rows, DEFAULT_FILTERS, none).map((r) => r.finance.raw.vnd);
    expect(out[0]).toBe(0);
    const firstNull = out.indexOf(null);
    expect(out.slice(firstNull).every((v) => v === null)).toBe(true);
  });
  it("keeps nulls last when sorting descending", () => {
    const out = applyFilters(rows, { ...DEFAULT_FILTERS, sort: "net", dir: "desc" }, none).map((r) => r.finance.net.vnd);
    const firstNull = out.indexOf(null);
    expect(out.slice(firstNull).every((v) => v === null)).toBe(true);
  });
  it("filters by level, country, search and max tuition", () => {
    expect(applyFilters(rows, { ...DEFAULT_FILTERS, level: "phd" }, none)).toHaveLength(1);
    expect(applyFilters(rows, { ...DEFAULT_FILTERS, country: "NL" }, none)).toHaveLength(2);
    expect(applyFilters(rows, { ...DEFAULT_FILTERS, q: "mock ai" }, none)).toHaveLength(1);
    const capped = applyFilters(rows, { ...DEFAULT_FILTERS, maxVnd: 1_000_000_000 }, none);
    expect(capped.every((r) => r.finance.raw.vnd !== null && r.finance.raw.vnd <= 1_000_000_000)).toBe(true);
  });
  it("filters by scholarship, status, year and shortlist", () => {
    expect(applyFilters(rows, { ...DEFAULT_FILTERS, scholarship: "no" }, none).every((r) => !r.hasScholarship)).toBe(true);
    expect(applyFilters(rows, { ...DEFAULT_FILTERS, status: "stale" }, none)).toHaveLength(1);
    expect(applyFilters(rows, { ...DEFAULT_FILTERS, year: "2027" }, none).length).toBeGreaterThan(0);
    expect(applyFilters(rows, { ...DEFAULT_FILTERS, shortlist: true }, new Set([rows[0].id]))).toHaveLength(1);
  });
});

describe("query params", () => {
  it("round-trips", () => {
    const f = { ...DEFAULT_FILTERS, q: "ai", country: "DE", maxVnd: 5, sort: "net" as const, dir: "desc" as const, scholarship: "yes" as const };
    expect(parseFilters(serializeFilters(f))).toEqual(f);
  });
  it("is empty for defaults and rejects junk", () => {
    expect(serializeFilters(DEFAULT_FILTERS)).toBe("");
    expect(isFiltered(DEFAULT_FILTERS)).toBe(false);
    expect(parseFilters("?sort=evil&max=abc&sch=maybe")).toEqual(DEFAULT_FILTERS);
  });
});

describe("phone controls", () => {
  it("counts the filters behind the button, not the search field or the sort", () => {
    expect(panelFilterCount(DEFAULT_FILTERS)).toBe(0);
    expect(panelFilterCount({ ...DEFAULT_FILTERS, q: "ai", sort: "net", dir: "desc" })).toBe(0);
    expect(panelFilterCount({ ...DEFAULT_FILTERS, country: "NZ", maxVnd: 5, shortlist: true })).toBe(3);
  });
  it("offers every sort in both directions and reads each one back", () => {
    expect(SORT_OPTIONS).toHaveLength(6);
    for (const [value] of SORT_OPTIONS) expect(sortValue(parseSort(value))).toBe(value);
    expect(parseSort("net-desc")).toEqual({ sort: "net", dir: "desc" });
    expect(parseSort("evil")).toEqual({ sort: "raw", dir: "asc" });
  });
});

describe("dates", () => {
  const i = (deadline: string | null, status: "open" | "rolling" | "closed" = "open") => ({
    id: "x", start_date: null, application_deadline: deadline, deadline_timezone: null, status, source_id: null,
  });
  it("picks the earliest upcoming deadline, treating YYYY-MM as end of month", () => {
    expect(nextDeadline([i("2026-11-30"), i("2027-02"), i("2026-12")], "2026-12-03")).toEqual({ kind: "date", date: "2026-12" });
  });
  it("falls back to rolling, then none", () => {
    expect(nextDeadline([i(null, "rolling")], "2026-12-03")).toEqual({ kind: "rolling" });
    expect(nextDeadline([i("2020-01-01", "closed")], "2026-12-03")).toEqual({ kind: "none" });
  });
  it("derives intake years with academic-year fallback", () => {
    expect(intakeYears([], "2027")).toEqual(["2027"]);
    expect(formatPartialDate("2027-02")).toBe("Feb 2027");
    expect(formatPartialDate("2027-02-05")).toBe("5 Feb 2027");
    expect(formatPartialDate(null)).toBe("—");
  });
});
