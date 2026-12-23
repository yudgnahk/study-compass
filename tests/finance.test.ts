import { describe, expect, it } from "vitest";
import { universityId } from "../src/lib/scope";
import {
  compareNullLast,
  computeFinance,
  isStackable,
  rawTuition,
  toVnd,
} from "../src/lib/finance";
import type { FxSnapshot, Programme, Scholarship } from "../src/lib/types";

const fx: FxSnapshot = {
  as_of: "2026-12-03",
  status: "reference, not live",
  target_currency: "VND",
  rates: { EUR: 31000, NZD: 15500, USD: 26000 },
};

const prog = (o: Partial<Programme> = {}): Programme => ({
  id: "p1",
  university: "Fakeville University",
  country: "NZ",
  city: null,
  name: "MSc Fake",
  degree_level: "master",
  subjects: [],
  academic_year: "2027",
  duration_months: 24,
  duration_months_min: null,
  duration_months_max: null,
  credits: 120,
  currency: "NZD",
  tuition_raw: 40000,
  tuition_basis: "full_programme",
  tuition_basis_credits: null,
  tuition_academic_year: null,
  tuition_range_min: null,
  tuition_range_max: null,
  tuition_note: null,
  other_fees: [],
  tuition_status: "unverified",
  scholarship_ids: [],
  intakes: [],
  sources: [],
  evidence: [],
  verified_at: null,
  ...o,
});

const sch = (o: Partial<Scholarship> = {}): Scholarship => ({
  id: "s1",
  name: "Fake Award",
  university: null,
  country: null,
  eligible_programme_ids: [],
  scope_university: null,
  scope_levels: null,
  scope_all_programmes: null,
  competitive: null,
  eligible_nationalities: null,
  international_eligible: null,
  eligibility_text: null,
  currency: "NZD",
  award_type: "tuition_fixed",
  tuition_amount: 10000,
  tuition_percent: null,
  stipend_amount: null,
  stipend_period: null,
  award_period: null,
  renewal_conditions: null,
  stacking_rules: null,
  stacking_allowed: null,
  amount_is_cap: false,
  amount_levels: null,
  deadlines: [],
  source_ids: [],
  evidence: [],
  verification_status: "unverified",
  ...o,
});

describe("toVnd", () => {
  it("converts with the snapshot rate", () => {
    expect(toVnd(100, "EUR", fx)).toBe(3_100_000);
    expect(toVnd(100, "NZD", fx)).toBe(1_550_000);
  });
  it("returns null for a missing rate or currency", () => {
    expect(toVnd(100, "AUD", fx)).toBeNull();
    expect(toVnd(100, null, fx)).toBeNull();
    expect(toVnd(null, "EUR", fx)).toBeNull();
  });
  it("keeps confirmed zero as zero in any currency", () => {
    expect(toVnd(0, "AUD", fx)).toBe(0);
  });
  it("ignores non-positive rates", () => {
    expect(toVnd(5, "EUR", { ...fx, rates: { EUR: 0 } })).toBeNull();
  });
});

describe("rawTuition", () => {
  it("uses full programme amounts as is", () => {
    expect(rawTuition(prog())).toMatchObject({ amount: 40000, estimated: false });
  });
  it("estimates per-year from duration and labels it", () => {
    const r = rawTuition(prog({ tuition_raw: 20000, tuition_basis: "per_year", duration_months: 18 }));
    expect(r.amount).toBe(30000);
    expect(r.estimated).toBe(true);
    expect(r.assumption).toMatch(/18 months/);
  });
  it("estimates per-semester and per-credit", () => {
    expect(rawTuition(prog({ tuition_raw: 5000, tuition_basis: "per_semester", duration_months: 24 })).amount).toBe(20000);
    expect(rawTuition(prog({ tuition_raw: 400, tuition_basis: "per_credit", credits: 90 })).amount).toBe(36000);
  });
  it("is null when the multiplier is unknown", () => {
    expect(rawTuition(prog({ tuition_basis: "per_year", duration_months: null })).amount).toBeNull();
    expect(rawTuition(prog({ tuition_basis: "per_credit", credits: null })).amount).toBeNull();
    expect(rawTuition(prog({ tuition_basis: "per_semester", duration_months: null })).amount).toBeNull();
  });
  it("is null when the amount or basis is unknown", () => {
    expect(rawTuition(prog({ tuition_raw: null })).amount).toBeNull();
    expect(rawTuition(prog({ tuition_basis: null })).amount).toBeNull();
  });
  it("keeps confirmed zero without needing a basis", () => {
    expect(rawTuition(prog({ tuition_raw: 0, tuition_basis: null })).amount).toBe(0);
  });
});

describe("per_credits fee basis", () => {
  const unitec = { tuition_raw: 31327.2, tuition_basis: "per_credits" as const, tuition_basis_credits: 120 };
  it("scales to the programme only when the programme credits are explicit, labelled as an estimate", () => {
    const r = rawTuition(prog({ ...unitec, credits: 180 }));
    expect(r.amount).toBeCloseTo(46990.8, 5);
    expect(r.estimated).toBe(true);
    expect(r.assumption).toMatch(/120 credits x 180 programme credits/);
  });
  it("stays unknown without programme credits or without the basis credit count", () => {
    expect(rawTuition(prog({ ...unitec, credits: null })).amount).toBeNull();
    expect(rawTuition(prog({ ...unitec, credits: 180, tuition_basis_credits: null })).amount).toBeNull();
  });
  it("makes net an estimate too", () => {
    const f = computeFinance(prog({ ...unitec, credits: 180 }), [], fx);
    expect(f.net.estimated).toBe(true);
    expect(f.net.native).toBeCloseTo(46990.8, 5);
  });
});

describe("duration ranges", () => {
  it("never annualise a per-year fee when the duration is a range", () => {
    const p = prog({ tuition_raw: 20000, tuition_basis: "per_year", duration_months: null, duration_months_min: 12, duration_months_max: 18 });
    expect(rawTuition(p).amount).toBeNull();
  });
});

describe("scholarship caps and levels", () => {
  const linked = (o: Partial<Scholarship>) => [sch({ eligible_programme_ids: ["p1"], ...o })];
  it("does not count an up-to cap that is not documented for the programme's level, and keeps the note", () => {
    const f = computeFinance(prog(), linked({ tuition_amount: 15000, amount_is_cap: true }), fx);
    expect(f.max.kind).toBe("unknown");
    expect(f.max.native).toBeNull();
    expect(f.max.notes.join(" ")).toMatch(/up to/);
    expect(f.net.native).toBeNull();
  });
  it("counts a cap documented for the level and labels it as a maximum", () => {
    const f = computeFinance(prog(), linked({ tuition_amount: 10000, amount_is_cap: true, amount_levels: ["master"] }), fx);
    expect(f.max).toMatchObject({ kind: "amount", native: 10000 });
    expect(f.max.notes.join(" ")).toMatch(/maximum/);
    expect(f.net.native).toBe(30000);
  });
  it("does not count an amount documented for another level", () => {
    const awards = linked({ tuition_amount: 10000, amount_levels: ["phd"] });
    expect(computeFinance(prog(), awards, fx).max.kind).toBe("unknown");
    expect(computeFinance(prog({ degree_level: "phd" }), awards, fx).max.native).toBe(10000);
  });
  it("a non-cap amount with no level restriction still counts", () => {
    expect(computeFinance(prog(), linked({ tuition_amount: 8000 }), fx).max.native).toBe(8000);
  });
  it("uses another award's known amount when a cap is not counted", () => {
    const awards = [
      sch({ id: "cap", eligible_programme_ids: ["p1"], tuition_amount: 15000, amount_is_cap: true }),
      sch({ id: "fixed", eligible_programme_ids: ["p1"], tuition_amount: 3000 }),
    ];
    const f = computeFinance(prog(), awards, fx);
    expect(f.max).toMatchObject({ kind: "amount", native: 3000, awardIds: ["fixed"] });
  });
});

describe("computeFinance", () => {
  it("handles mixed currencies with one snapshot", () => {
    const eur = computeFinance(prog({ currency: "EUR", tuition_raw: 10000 }), [], fx);
    const nzd = computeFinance(prog({ currency: "NZD", tuition_raw: 10000 }), [], fx);
    expect(eur.raw.vnd).toBe(310_000_000);
    expect(nzd.raw.vnd).toBe(155_000_000);
  });

  it("reports no documented scholarship as zero reduction, net = raw", () => {
    const f = computeFinance(prog(), [], fx);
    expect(f.max.kind).toBe("none");
    expect(f.net.native).toBe(40000);
  });

  it("returns null net when raw tuition is unknown", () => {
    const f = computeFinance(prog({ tuition_raw: null }), [], fx);
    expect(f.raw.native).toBeNull();
    expect(f.net.native).toBeNull();
    expect(f.net.vnd).toBeNull();
  });

  it("treats confirmed zero tuition as zero net even with an award", () => {
    const f = computeFinance(prog({ tuition_raw: 0, scholarship_ids: ["s1"] }), [sch()], fx);
    expect(f.raw.native).toBe(0);
    expect(f.net.native).toBe(0);
    expect(f.net.vnd).toBe(0);
  });

  it("full waiver with unknown tuition is 100% with unknown amount and net 0", () => {
    const f = computeFinance(
      prog({ tuition_raw: null, scholarship_ids: ["s1"] }),
      [sch({ award_type: "tuition_waiver", tuition_amount: null })],
      fx,
    );
    expect(f.max.kind).toBe("full_waiver");
    expect(f.max.percent).toBe(100);
    expect(f.max.native).toBeNull();
    expect(f.net.native).toBe(0);
  });

  it("full waiver with known tuition shows the amount", () => {
    const f = computeFinance(
      prog({ scholarship_ids: ["s1"] }),
      [sch({ award_type: "tuition_percent", tuition_amount: null, tuition_percent: 100 })],
      fx,
    );
    expect(f.max.native).toBe(40000);
    expect(f.net.native).toBe(0);
  });

  it("applies percent awards to raw tuition", () => {
    const f = computeFinance(
      prog({ scholarship_ids: ["s1"] }),
      [sch({ award_type: "tuition_percent", tuition_amount: null, tuition_percent: 25 })],
      fx,
    );
    expect(f.max.native).toBe(10000);
    expect(f.net.native).toBe(30000);
  });

  it("percent award with unknown tuition has unknown amount and null net", () => {
    const f = computeFinance(
      prog({ tuition_raw: null, scholarship_ids: ["s1"] }),
      [sch({ award_type: "tuition_percent", tuition_amount: null, tuition_percent: 25 })],
      fx,
    );
    expect(f.max.kind).toBe("unknown");
    expect(f.max.percent).toBe(25);
    expect(f.net.native).toBeNull();
  });

  it("takes only the largest of non-stackable awards", () => {
    const f = computeFinance(
      prog({ scholarship_ids: ["a", "b"] }),
      [sch({ id: "a", tuition_amount: 5000 }), sch({ id: "b", tuition_amount: 8000 })],
      fx,
    );
    expect(f.max.native).toBe(8000);
    expect(f.max.stacked).toBe(false);
    expect(f.max.awardIds).toEqual(["b"]);
    expect(f.net.native).toBe(32000);
  });

  it("stacks only when every award with an amount explicitly permits it", () => {
    const all = computeFinance(
      prog({ scholarship_ids: ["a", "b"] }),
      [sch({ id: "a", tuition_amount: 5000, stacking_allowed: true }), sch({ id: "b", tuition_amount: 4000, stacking_allowed: true })],
      fx,
    );
    expect(all.max.native).toBe(9000);
    expect(all.max.stacked).toBe(true);
    expect(all.max.awardIds.sort()).toEqual(["a", "b"]);
    const mixed = computeFinance(
      prog({ scholarship_ids: ["a", "b", "c"] }),
      [
        sch({ id: "a", tuition_amount: 5000, stacking_allowed: true }),
        sch({ id: "b", tuition_amount: 4000, stacking_allowed: true }),
        sch({ id: "c", tuition_amount: 3000 }),
      ],
      fx,
    );
    expect(mixed.max.native).toBe(5000);
    expect(mixed.max.stacked).toBe(false);
  });

  it("treats explicit false like unknown and caps a stacked sum at tuition", () => {
    const off = computeFinance(
      prog({ scholarship_ids: ["a", "b"] }),
      [sch({ id: "a", tuition_amount: 5000, stacking_allowed: false }), sch({ id: "b", tuition_amount: 4000, stacking_allowed: false })],
      fx,
    );
    expect(off.max.native).toBe(5000);
    const capped = computeFinance(
      prog({ scholarship_ids: ["a", "b"] }),
      [sch({ id: "a", tuition_amount: 30000, stacking_allowed: true }), sch({ id: "b", tuition_amount: 25000, stacking_allowed: true })],
      fx,
    );
    expect(capped.max.native).toBe(40000);
    expect(capped.net.native).toBe(0);
  });

  it("prefers the largest single award when stacking is smaller", () => {
    const f = computeFinance(
      prog({ scholarship_ids: ["a", "b", "c"] }),
      [
        sch({ id: "a", tuition_amount: 1000, stacking_allowed: true }),
        sch({ id: "b", tuition_amount: 1000, stacking_allowed: true }),
        sch({ id: "c", tuition_amount: 15000 }),
      ],
      fx,
    );
    expect(f.max.native).toBe(15000);
    expect(f.max.stacked).toBe(false);
  });

  it("caps the reduction at raw tuition so net is never negative", () => {
    const f = computeFinance(prog({ scholarship_ids: ["s1"] }), [sch({ tuition_amount: 90000 })], fx);
    expect(f.max.native).toBe(40000);
    expect(f.net.native).toBe(0);
  });

  it("never counts stipends as tuition reductions", () => {
    const f = computeFinance(
      prog({ scholarship_ids: ["s1"] }),
      [sch({ award_type: "stipend", tuition_amount: null, stipend_amount: 30000 })],
      fx,
    );
    expect(f.max.kind).toBe("none");
    expect(f.net.native).toBe(40000);
  });

  it("ignores the stipend part of a mixed award", () => {
    const f = computeFinance(
      prog({ scholarship_ids: ["s1"] }),
      [sch({ award_type: "mixed", tuition_amount: 6000, stipend_amount: 20000 })],
      fx,
    );
    expect(f.max.native).toBe(6000);
  });

  it("treats an unknown-amount award as unknown, not zero", () => {
    const f = computeFinance(
      prog({ scholarship_ids: ["s1"] }),
      [sch({ award_type: "unknown", tuition_amount: null })],
      fx,
    );
    expect(f.max.kind).toBe("unknown");
    expect(f.net.native).toBeNull();
  });

  it("uses known awards when another award has an unknown amount", () => {
    const f = computeFinance(
      prog({ scholarship_ids: ["a", "b"] }),
      [sch({ id: "a", tuition_amount: 7000 }), sch({ id: "b", award_type: "tuition_fixed", tuition_amount: null })],
      fx,
    );
    expect(f.max.native).toBe(7000);
    expect(f.max.notes.join(" ")).toMatch(/unknown/);
  });

  it("ignores fixed awards in a different currency", () => {
    const f = computeFinance(
      prog({ scholarship_ids: ["s1"] }),
      [sch({ currency: "EUR", tuition_amount: 5000 })],
      fx,
    );
    expect(f.max.kind).toBe("unknown");
    expect(f.net.native).toBeNull();
  });

  it("links awards through eligible_programme_ids too", () => {
    const f = computeFinance(prog(), [sch({ eligible_programme_ids: ["p1"] })], fx);
    expect(f.max.native).toBe(10000);
  });

  it("skips awards that exclude the audience nationality", () => {
    const awards = [sch({ eligible_nationalities: ["DE", "FR"] })];
    const f = computeFinance(prog({ scholarship_ids: ["s1"] }), awards, fx);
    expect(f.max.kind).toBe("none");
    const vn = computeFinance(
      prog({ scholarship_ids: ["s1"] }),
      [sch({ eligible_nationalities: ["Vietnam"] })],
      fx,
    );
    expect(vn.max.native).toBe(10000);
  });

  it("leaves VND null for a currency without a rate", () => {
    const f = computeFinance(prog({ currency: "AUD", tuition_raw: 50000 }), [], fx);
    expect(f.raw.native).toBe(50000);
    expect(f.raw.vnd).toBeNull();
    expect(f.net.vnd).toBeNull();
  });

  it("marks net as estimated when raw is an estimate", () => {
    const f = computeFinance(prog({ tuition_raw: 20000, tuition_basis: "per_year" }), [], fx);
    expect(f.net.estimated).toBe(true);
  });
});

describe("isStackable", () => {
  it.each([
    [true, true],
    [false, false],
    [null, false],
  ])("%s -> %s", (flag, expected) => {
    expect(isStackable(flag)).toBe(expected);
  });
});

describe("compareNullLast", () => {
  const sort = (xs: (number | null)[], dir: "asc" | "desc") =>
    [...xs].sort((a, b) => compareNullLast(a, b, dir));
  const input = [5, null, 1, 3, null, 0];
  it("sorts ascending with nulls last", () => {
    expect(sort(input, "asc")).toEqual([0, 1, 3, 5, null, null]);
  });
  it("sorts descending with nulls last", () => {
    expect(sort(input, "desc")).toEqual([5, 3, 1, 0, null, null]);
  });
});

describe("confirmed zero, unknown basis and unknown eligibility", () => {
  it("treats confirmed zero tuition without currency as 0, net 0", () => {
    const f = computeFinance(prog({ tuition_raw: 0, currency: null, tuition_basis: null, tuition_status: "verified" }), [], fx);
    expect([f.raw.native, f.raw.vnd, f.net.native]).toEqual([0, 0, 0]);
  });

  it("never annualises or converts an unknown basis", () => {
    const p = prog({ tuition_raw: 9493.92, currency: "EUR", tuition_basis: "unknown", duration_months: 12 });
    const f = computeFinance(p, [], fx);
    expect([f.raw.native, f.raw.vnd, f.net.native]).toEqual([null, null, null]);
  });

  it("keeps a stored range out of raw tuition", () => {
    const p = prog({ tuition_raw: null, tuition_range_min: 9084, tuition_range_max: 10940, tuition_basis: "per_year" });
    expect(computeFinance(p, [], fx).raw.native).toBeNull();
  });

  it("skips a scholarship explicitly closed to international students, keeps unknown ones", () => {
    const linked = { eligible_programme_ids: ["p1"], award_type: "tuition_fixed" as const, tuition_amount: 1000, currency: "NZD" };
    expect(computeFinance(prog(), [sch({ ...linked, international_eligible: false })], fx).max.kind).toBe("none");
    expect(computeFinance(prog(), [sch({ ...linked, international_eligible: null })], fx).max.kind).toBe("amount");
  });
});

describe("university/level scope", () => {
  const ucMaster = prog({ id: "nz-canterbury-master-marketing-2027", currency: "NZD", tuition_raw: 59400 });
  const scoped = (o: Partial<Scholarship> = {}) =>
    sch({
      id: "sea",
      tuition_amount: 20000,
      scope_university: "nz-canterbury",
      scope_levels: ["master"],
      scope_all_programmes: true,
      ...o,
    });

  it("derives the university key from the programme id", () => {
    expect(universityId("nz-canterbury-master-marketing-2027")).toBe("nz-canterbury");
  });

  it("applies a scoped award to programmes of the same university and level, conditional", () => {
    const f = computeFinance(ucMaster, [scoped()], fx);
    expect(f.max.native).toBe(20000);
    expect(f.net.native).toBe(39400);
    expect(f.max.conditional).toBe(true);
    expect(f.availability).toBe("counted");
    expect(f.matches).toEqual([{ id: "sea", via: "scope" }]);
  });

  it("does not match another university, another level, or a scope without all-programmes", () => {
    expect(computeFinance(prog({ id: "nz-massey-master-x-2027" }), [scoped()], fx).availability).toBe("none");
    expect(computeFinance({ ...ucMaster, degree_level: "phd" }, [scoped()], fx).availability).toBe("none");
    expect(computeFinance(ucMaster, [scoped({ scope_all_programmes: null })], fx).availability).toBe("none");
    expect(computeFinance(ucMaster, [scoped({ scope_all_programmes: false })], fx).availability).toBe("none");
  });

  it("treats null scope_levels as every level", () => {
    const f = computeFinance({ ...ucMaster, degree_level: "phd" }, [scoped({ scope_levels: null })], fx);
    expect(f.max.native).toBe(20000);
  });

  it("respects nationality and international flags for scoped awards", () => {
    expect(computeFinance(ucMaster, [scoped({ eligible_nationalities: ["TH"] })], fx).availability).toBe("none");
    expect(computeFinance(ucMaster, [scoped({ eligible_nationalities: ["VN"] })], fx).max.native).toBe(20000);
    expect(computeFinance(ucMaster, [scoped({ international_eligible: false })], fx).availability).toBe("none");
  });

  it("does not count a cap that is not documented for the programme level", () => {
    const noLevel = computeFinance(ucMaster, [scoped({ amount_is_cap: true, amount_levels: null })], fx);
    expect(noLevel.max.kind).toBe("unknown");
    expect(noLevel.availability).toBe("may_apply");
    const wrongLevel = computeFinance(ucMaster, [scoped({ amount_is_cap: true, amount_levels: ["phd"], scope_levels: null })], fx);
    expect(wrongLevel.max.kind).toBe("unknown");
    const right = computeFinance(ucMaster, [scoped({ amount_is_cap: true, amount_levels: ["master"] })], fx);
    expect(right.max.native).toBe(20000);
    expect(right.max.capped).toBe(true);
  });

  it("keeps a scoped stipend out of max but reports that scholarships may apply", () => {
    const f = computeFinance(
      ucMaster,
      [scoped({ award_type: "stipend", tuition_amount: null, stipend_amount: 5000 })],
      fx,
    );
    expect(f.max.kind).toBe("none");
    expect(f.net.native).toBe(59400);
    expect(f.availability).toBe("may_apply");
  });

  it("unions explicit ids with scope and takes the largest, flagging competitive", () => {
    const f = computeFinance(
      { ...ucMaster, scholarship_ids: ["own"] },
      [sch({ id: "own", tuition_amount: 8000 }), scoped({ competitive: true })],
      fx,
    );
    expect(f.matches.map((m) => m.via).sort()).toEqual(["explicit", "scope"]);
    expect(f.max.native).toBe(20000);
    expect(f.max.competitive).toBe(true);
  });

  it("does not stack scoped awards unless all permit it", () => {
    const f = computeFinance(
      { ...ucMaster, scholarship_ids: ["own"] },
      [sch({ id: "own", tuition_amount: 8000, stacking_allowed: true }), scoped()],
      fx,
    );
    expect(f.max.stacked).toBe(false);
    expect(f.max.native).toBe(20000);
  });
});

describe("percentage awards that cover one year", () => {
  const award = sch({ award_type: "tuition_percent", tuition_amount: null, tuition_percent: 25, award_period: "One year" });
  const run = (o: Partial<Programme>, s: Partial<Scholarship> = {}) =>
    computeFinance(prog({ scholarship_ids: ["s1"], ...o }), [{ ...award, ...s }], fx);

  it("stays unknown, with the reason, when only a total for a longer programme is known", () => {
    const f = run({ duration_months: 15 });
    expect(f.max).toMatchObject({ native: null, vnd: null, kind: "unknown", percent: 25, oneYearOnly: true, awardIds: [] });
    expect(f.max.notes.join()).toContain("25% of one year's fees");
    expect(f.max.notes.join()).toContain("no single fee for one year");
    expect(f.net.native).toBeNull();
    expect(f.availability).toBe("may_apply");
  });
  it("stays unknown when the duration is unknown", () => {
    expect(run({ duration_months: null }).max.native).toBeNull();
    expect(run({ duration_months: null, duration_months_min: 12, duration_months_max: 18 }).max.native).toBeNull();
  });
  it("uses the yearly fee when the data states it", () => {
    const f = run({ tuition_raw: 20000, tuition_basis: "per_year", duration_months: 24 });
    expect([f.raw.native, f.max.native, f.net.native]).toEqual([40000, 5000, 35000]);
  });
  it("gives the amount but no net when the yearly fee is known and the total is not", () => {
    const f = run({ tuition_raw: 20000, tuition_basis: "per_year", duration_months: null });
    expect([f.raw.native, f.max.native, f.net.native]).toEqual([null, 5000, null]);
    expect(f.max).toMatchObject({ kind: "amount", percent: 25, oneYearOnly: true });
  });
  it("uses the full fee when the programme lasts 12 months or less", () => {
    expect(run({ duration_months: 12 }).max.native).toBe(10000);
    expect(run({ duration_months: null, duration_months_min: 9, duration_months_max: 12 }).net.native).toBe(30000);
    expect(run({ tuition_raw: 20000, tuition_basis: "per_year", duration_months: 6 }).max.native).toBe(2500);
  });
  it("does not treat a one-year 100% award as a full-programme waiver", () => {
    expect(run({ duration_months: 24 }, { tuition_percent: 100 }).net.native).toBeNull();
    expect(run({ duration_months: 12 }, { tuition_percent: 100 }).net.native).toBe(0);
  });
  it("keeps confirmed zero tuition at zero", () => {
    expect(run({ tuition_raw: 0, tuition_basis: null, duration_months: null }).net.native).toBe(0);
  });
  it("leaves awards for other periods on the whole fee", () => {
    for (const award_period of [null, "Two years", "1-3 years", "Up to 42 months", "Per academic year, for a maximum of two academic years"]) {
      expect(run({ duration_months: 24 }, { award_period }).max.native).toBe(10000);
    }
  });
  it("recognises the ways a page words one year", () => {
    for (const award_period of ["1 year", "First year of studies", "First 12 months of the programme", "12 months"]) {
      expect(run({ duration_months: 24 }, { award_period }).max.native).toBeNull();
    }
  });
});
