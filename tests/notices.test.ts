import { describe, expect, it } from "vitest";
import { countedAwardPassed, internationalClosed } from "../src/lib/notices";
import { buildRows } from "../src/lib/rows";
import type { Programme } from "../src/lib/types";
import fx from "./fixtures/demo/fx.json";
import programmes from "./fixtures/demo/programmes.json";
import scholarships from "./fixtures/demo/scholarships.json";

const VUW_NOTE = "VUW: international applications are not available";

describe("internationalClosed", () => {
  it("is true only for the exact statement the crawler stores", () => {
    expect(internationalClosed(VUW_NOTE)).toBe(true);
  });
  it("never guesses from a missing or different note", () => {
    expect(internationalClosed(null)).toBe(false);
    expect(internationalClosed("Higher amount is for 180 credits")).toBe(false);
    expect(internationalClosed("International applications are not available in Trimester 3")).toBe(false);
  });
});

describe("countedAwardPassed", () => {
  it("is true when one counted award has only passed deadlines", () => {
    expect(countedAwardPassed([["2026-11-04"]], "2026-12-23")).toBe(true);
    expect(countedAwardPassed([["2027-04-30"], ["2026-10-01", "2026-11-04"]], "2026-12-23")).toBe(true);
  });
  it("is false while a date is left, or when none is listed", () => {
    expect(countedAwardPassed([["2026-11-04", "2027-04-30"]], "2026-12-23")).toBe(false);
    expect(countedAwardPassed([[]], "2026-12-23")).toBe(false);
    expect(countedAwardPassed([], "2026-12-23")).toBe(false);
  });
});

describe("notice fields on a row", () => {
  const rows = buildRows(programmes as Programme[], scholarships as never, fx);

  it("carries the university's statement", () => {
    const [first, ...rest] = programmes as Programme[];
    const changed = buildRows([{ ...first, tuition_note: VUW_NOTE }, ...rest], scholarships as never, fx);
    expect(changed[0].international_closed).toBe(true);
    expect(rows.every((r) => !r.international_closed)).toBe(true);
  });
  it("lists deadlines only for awards taken off the tuition", () => {
    const listed = rows.filter((r) => r.counted_award_deadlines.length > 0);
    expect(listed.length).toBeGreaterThan(0);
    expect(listed.every((r) => r.counted_award_deadlines.length === r.finance.max.awardIds.length)).toBe(true);
    expect(rows.filter((r) => r.finance.raw.native === 0).every((r) => r.counted_award_deadlines.length === 0)).toBe(true);
  });
});
