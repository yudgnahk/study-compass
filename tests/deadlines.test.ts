import { describe, expect, it } from "vitest";
import { allPassed, isPassed, orderByDeadline } from "../src/lib/dates";

describe("passed deadlines", () => {
  it("counts a day as open until it is over and a month until its last day", () => {
    expect(isPassed("2026-12-22", "2026-12-23")).toBe(true);
    expect(isPassed("2026-12-23", "2026-12-23")).toBe(false);
    expect(isPassed("2026-12", "2026-12-31")).toBe(false);
    expect(isPassed("2026-12", "2027-01-01")).toBe(true);
  });
  it("lists upcoming first, then undated, then passed, without touching the input", () => {
    const input = ["2026-10-31", null, "2027-05-01", "2027-02"];
    const copy = [...input];
    expect(orderByDeadline(input, (d) => d, "2026-12-23")).toEqual(["2027-02", "2027-05-01", null, "2026-10-31"]);
    expect(input).toEqual(copy);
  });
  it("says all passed only when at least one date is listed", () => {
    expect(allPassed(["2026-11-04"], "2026-12-23")).toBe(true);
    expect(allPassed(["2026-11-04", "2027-04-30"], "2026-12-23")).toBe(false);
    expect(allPassed([], "2026-12-23")).toBe(false);
  });
});
