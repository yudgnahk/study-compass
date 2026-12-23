import { describe, expect, it } from "vitest";
import { awardParts } from "../src/lib/awards";
import { fieldLabel } from "../src/lib/field-labels";
import { formatDurationLong, nextDeadlineLabel } from "../src/lib/format";
import type { Scholarship } from "../src/lib/types";
import scholarships from "./fixtures/demo/scholarships.json";

const intakes = [{ id: "de-x-master-ds-2027-fall", start_date: "2027-09" }];

describe("fieldLabel", () => {
  it("names stored fields in plain words", () => {
    expect(fieldLabel("tuition_raw")).toBe("Tuition fee");
    expect(fieldLabel("scholarship.stipend_amount")).toBe("Living allowance");
    expect(fieldLabel("other_fees.student-levy")).toBe("Other fee: student levy");
  });
  it("names an intake by its start date, or not at all when that is unknown", () => {
    expect(fieldLabel("intakes.de-x-master-ds-2027-fall.application_deadline", intakes)).toBe("Application deadline, Sep 2027 start");
    expect(fieldLabel("intakes.de-x-master-ds-2027-fall", intakes)).toBe("Intake, Sep 2027 start");
    expect(fieldLabel("intakes.gone.application_deadline", intakes)).toBe("Application deadline");
  });
  it("never shows underscores for a field it does not know", () => {
    expect(fieldLabel("some_new_field")).toBe("Some new field");
  });
});

describe("nextDeadlineLabel", () => {
  const at = (application_deadline: string | null, status: "unknown" | "rolling" = "unknown") => ({ application_deadline, status });
  it("shows the next date, rolling, or why there is none", () => {
    expect(nextDeadlineLabel([at("2026-11-15"), at("2027-05-15")], "2026-12-23")).toBe("15 May 2027");
    expect(nextDeadlineLabel([at(null, "rolling")], "2026-12-23")).toBe("Rolling");
    expect(nextDeadlineLabel([at("2026-11-15")], "2026-12-23")).toBe("All listed deadlines passed");
    expect(nextDeadlineLabel([at(null)], "2026-12-23")).toBe("Not listed");
    expect(nextDeadlineLabel([], "2026-12-23")).toBe("Not listed");
  });
});

describe("formatDurationLong", () => {
  it("writes the unit in full once", () => {
    const d = { months: null, min: null, max: null };
    expect(formatDurationLong({ ...d, months: 15 })).toBe("15 months");
    expect(formatDurationLong({ ...d, months: 12 })).toBe("1 year");
    expect(formatDurationLong({ ...d, min: 12, max: 24 })).toBe("1–2 years");
    expect(formatDurationLong(d)).toBe("—");
  });
});

describe("awardParts", () => {
  const base = (scholarships as unknown as Scholarship[])[0];
  const award = (o: Partial<Scholarship>): string[] =>
    awardParts({ ...base, tuition_amount: null, tuition_percent: null, stipend_amount: null, award_period: null, ...o });
  it("says what a percentage is taken from", () => {
    expect(award({ award_type: "tuition_percent", tuition_percent: 25, award_period: "One year" })).toEqual([
      "Reduced tuition", "25% of one year's fees", "period: One year",
    ]);
    expect(award({ award_type: "mixed", tuition_percent: 100 })[1]).toBe("100% of tuition");
  });
  it("names a missing amount, but not for a full waiver or a living allowance", () => {
    expect(award({ award_type: "unknown" })).toEqual(["Type of award not stated", "tuition amount not stated"]);
    expect(award({ award_type: "tuition_waiver" })).toEqual(["Full tuition waiver"]);
    expect(award({ award_type: "stipend" })).toEqual(["Living allowance"]);
  });
});
