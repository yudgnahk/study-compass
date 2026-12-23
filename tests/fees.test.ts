import { describe, expect, it } from "vitest";
import { computeFinance } from "../src/lib/finance";
import { formatFee, netTag } from "../src/lib/format";
import type { Programme, Scholarship } from "../src/lib/types";
import fx from "./fixtures/demo/fx.json";
import programmes from "./fixtures/demo/programmes.json";
import scholarships from "./fixtures/demo/scholarships.json";

describe("zero, unknown and best case", () => {
  const programme = { ...(programmes as Programme[])[0], currency: "EUR", tuition_basis: "full_programme", scholarship_ids: [] } as Programme;
  const award = {
    ...(scholarships as unknown as Scholarship[])[0],
    id: "w", award_type: "tuition_waiver", eligible_programme_ids: [programme.id], eligible_nationalities: null, international_eligible: true,
  } as Scholarship;
  const finance = (raw: number | null, awards: Scholarship[]) => computeFinance({ ...programme, tuition_raw: raw }, awards, fx);

  it("names a zero fee and keeps unknown distinct", () => {
    expect(formatFee(0, "EUR")).toBe("No tuition fee");
    expect(formatFee(null, "EUR")).toBe("Unknown");
    expect(formatFee(5, "EUR")).toBe("EUR 5");
  });
  it("tags best case only when an award was subtracted", () => {
    expect(netTag(finance(1000, []))).toBeUndefined();
    expect(netTag(finance(0, [award]))).toBeUndefined();
    expect(netTag(finance(1000, [award]))).toBe("Best case");
    expect(netTag(finance(null, [award]))).toBe("Best case");
    expect(netTag(finance(null, []))).toBeUndefined();
  });
});
