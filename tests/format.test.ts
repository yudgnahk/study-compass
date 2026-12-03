import { describe, expect, it } from "vitest";
import { feeYearLabel, formatRange } from "../src/lib/format";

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
