import { describe, expect, it } from "vitest";
import { programmeDescription } from "../src/lib/describe";
import type { Programme } from "../src/lib/types";
import programmes from "./fixtures/demo/programmes.json";

const base: Programme = {
  ...(programmes[0] as Programme),
  name: "Master of AI", university: "Mock University", city: null, country: "NZ", degree_level: "master",
  duration_months: null, duration_months_min: null, duration_months_max: null,
  tuition_raw: null, tuition_range_min: null, tuition_range_max: null, tuition_basis: null,
  tuition_basis_credits: null, tuition_academic_year: null, tuition_note: null, currency: "NZD",
};

describe("programmeDescription", () => {
  it("leaves out everything that is unknown", () => {
    expect(programmeDescription(base)).toBe("Master of AI at Mock University, New Zealand.");
  });
  it("adds duration and the listed fee with its basis", () => {
    const p: Programme = { ...base, city: "Wellington", duration_months: 18, tuition_raw: 40000, tuition_basis: "per_year", tuition_academic_year: "2027" };
    expect(programmeDescription(p)).toBe(
      "Master of AI at Mock University, Wellington, New Zealand. Duration: 18 mo. Listed tuition: NZD 40,000 (per year, 2027 fee).",
    );
  });
  it("adds the level only when the name does not say it", () => {
    expect(programmeDescription({ ...base, name: "Doctoral studies (PhD)", degree_level: "phd" })).toContain("Doctoral studies (PhD) at");
    expect(programmeDescription({ ...base, name: "Data Science" })).toContain("Data Science (Master) at");
  });
  it("names a range and a confirmed zero", () => {
    expect(programmeDescription({ ...base, tuition_range_min: 290, tuition_range_max: 2900, tuition_basis: "per_year" })).toContain(
      "Listed tuition: NZD 290 – 2,900 (per year).",
    );
    expect(programmeDescription({ ...base, tuition_raw: 0 })).toContain(" No tuition fee.");
  });
  it("leaves out a fee whose page is withdrawn or could not be read lately", () => {
    const p: Programme = { ...base, duration_months: 12, tuition_raw: 40000, tuition_basis: "per_year" };
    for (const tuition_status of ["needs_review", "stale"] as const) {
      expect(programmeDescription({ ...p, tuition_status })).toBe("Master of AI at Mock University, New Zealand. Duration: 1 yr.");
    }
    expect(programmeDescription({ ...p, tuition_status: "unverified" })).toContain("Listed tuition");
  });
  it("says first that the university takes no international applications", () => {
    const p: Programme = { ...base, duration_months: 12, tuition_note: "VUW: international applications are not available" };
    expect(programmeDescription(p)).toBe(
      "Master of AI at Mock University, New Zealand. The university's page says international applications are not available. Duration: 1 yr.",
    );
  });
});
