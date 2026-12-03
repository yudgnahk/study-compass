import { describe, expect, it } from "vitest";
import { countryName, maxTags, subjectList, feeYearLabel, formatBasis, formatDeadline, formatDurationView, formatRange, formatStipend, formatTuitionAward } from "../src/lib/format";

describe("feeYearLabel", () => {
  it("is null when the fee year is unknown or equals the record year", () => {
    expect(feeYearLabel(null, "2027")).toBeNull();
    expect(feeYearLabel("2027", "2027")).toBeNull();
  });

  it("labels an earlier fee year as a previous-year fee", () => {
    expect(feeYearLabel("2026", "2027")).toEqual({ label: "2026/27 fee", previous: true });
    expect(feeYearLabel("2099", "2100")).toEqual({ label: "2099/00 fee", previous: true });
  });

  it("labels a later fee year without the previous-year flag", () => {
    expect(feeYearLabel("2028", "2027")).toEqual({ label: "2028/29 fee", previous: false });
  });
});

describe("formatRange", () => {
  it("shows both bounds in the native currency", () => {
    expect(formatRange(9084, 10940, "NZD")).toBe("NZD 9,084 – 10,940");
    expect(formatRange(1, 2, null)).toBe("1 – 2");
  });
});

describe("formatDurationView", () => {
  it("shows a range, never one bound, and keeps single values", () => {
    expect(formatDurationView({ months: null, min: 12, max: 18 })).toBe("12–18 mo");
    expect(formatDurationView({ months: null, min: 12, max: 24 })).toBe("1–2 yr");
    expect(formatDurationView({ months: 18, min: null, max: null })).toBe("18 mo");
    expect(formatDurationView({ months: null, min: null, max: null })).toBe("—");
  });
});

describe("formatBasis", () => {
  it("names the credit block of a per_credits fee", () => {
    expect(formatBasis("per_credits", 120)).toBe("per 120 credits");
    expect(formatBasis("per_year", null)).toBe("per year");
    expect(formatBasis(null, null)).toBe("basis not stated");
  });
});

describe("scholarship labels", () => {
  it("keeps date precision and the intake label", () => {
    expect(formatDeadline({ date: "2026-10-24", intake: "Semester 1 2027", precision: "day" })).toBe("24 Oct 2026 (Semester 1 2027)");
    expect(formatDeadline({ date: "2027-04", intake: null, precision: "month" })).toBe("Apr 2027");
  });
  it("marks caps and levels", () => {
    const base = { tuition_amount: 10000, currency: "NZD", amount_is_cap: true, amount_levels: ["master" as const] };
    expect(formatTuitionAward(base)).toBe("up to NZD 10,000 (Master level)");
    expect(formatTuitionAward({ ...base, amount_is_cap: false, amount_levels: null })).toBe("NZD 10,000");
    expect(formatTuitionAward({ ...base, tuition_amount: null })).toBeNull();
  });
});

describe("formatStipend", () => {
  it("states the basis only when known", () => {
    const base = { stipend_amount: 300, stipend_period: "month" as const, currency: "EUR" };
    expect(formatStipend(base)).toBe("EUR 300 per month");
    expect(formatStipend({ ...base, stipend_period: "total" })).toBe("EUR 300 in total");
    expect(formatStipend({ ...base, stipend_period: null })).toBe("EUR 300");
    expect(formatStipend({ ...base, stipend_amount: null })).toBeNull();
  });
});

describe("countryName", () => {
  it("returns full English names and falls back to the code", () => {
    expect(countryName("NZ")).toBe("New Zealand");
    expect(countryName("DE")).toBe("Germany");
    expect(countryName("nl")).toBe("Netherlands");
    expect(countryName("ZZ")).toBe("ZZ");
  });
});

describe("maxTags and subjectList", () => {
  it("never implies a guarantee for scoped, competitive or capped figures", () => {
    expect(maxTags({ conditional: false, competitive: false, capped: false })).toBeUndefined();
    expect(maxTags({ conditional: true, competitive: true, capped: true })).toBe("Up to · Conditional · Competitive");
  });
  it("de-duplicates subjects", () => {
    expect(subjectList(["AI", " AI ", "", "Finance"])).toEqual(["AI", "Finance"]);
  });
});
