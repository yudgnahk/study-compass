import { describe, expect, it } from "vitest";
import { buildChangeDays } from "../src/lib/changes";
import type { ChangeEvent, Programme, Scholarship } from "../src/lib/types";
import programmes from "./fixtures/demo/programmes.json";
import scholarships from "./fixtures/demo/scholarships.json";

const programme = {
  ...(programmes as Programme[])[0], id: "de-x-master-ds-2027", name: "Data Science", university: "X University", country: "DE", currency: "EUR", tuition_raw: 11889.4,
  intakes: [{ id: "de-x-master-ds-2027-fall", start_date: "2027-09", application_deadline: null, deadline_timezone: null, status: "unknown", source_id: null }],
} as Programme;
const award = { ...(scholarships as unknown as Scholarship[])[0], id: "de-x-award", name: "X Award", currency: "EUR", stipend_amount: 300 } as Scholarship;
let n = 0;
const event = (o: Partial<ChangeEvent>): ChangeEvent => ({
  id: String(n++), entity_id: programme.id, field: "tuition_raw", old_value: null, new_value: null, detected_at: "2026-12-14T10:00:00Z",
  source_id: null, verification_status: "unverified", event_type: "tuition_changed", ...o,
});
const days = (...events: ChangeEvent[]) => buildChangeDays(events, [programme], [award]);
const line = (o: Partial<ChangeEvent>) => days(event(o))[0].changes[0].lines[0];

describe("buildChangeDays", () => {
  it("gives a currency to the amount still on record, never to the old one", () => {
    expect(line({ old_value: 9493.92, new_value: 11889.4 })).toEqual({ label: "Tuition fee", before: "9,493.92", after: "EUR 11,889.40" });
  });
  it("gives no currency to an amount that is no longer on record", () => {
    expect(line({ old_value: 1, new_value: 2 })).toMatchObject({ before: "1", after: "2" });
  });
  it("uses the currencies recorded by a change of the same moment", () => {
    const [day] = days(event({ old_value: 100, new_value: 200 }), event({ field: "currency", old_value: "USD", new_value: "EUR" }));
    expect(day.changes[0].lines[0]).toMatchObject({ before: "USD 100", after: "EUR 200" });
  });
  it("writes dates, intakes, fee years, bases and other fees in words", () => {
    const intake = "intakes.de-x-master-ds-2027-fall";
    expect(line({ field: `${intake}.application_deadline`, old_value: "2027-01-15", new_value: "2027-02" })).toEqual({
      label: "Application deadline, Sep 2027 start", before: "15 Jan 2027", after: "Feb 2027",
    });
    expect(line({ field: intake, new_value: { application_deadline: "2026-11-15" } }).after).toBe("Application deadline: 15 Nov 2026");
    expect(line({ field: "tuition_academic_year", new_value: "2027" }).after).toBe("2027/28");
    expect(line({ field: "tuition_basis", new_value: "full_programme" }).after).toBe("full programme");
    expect(line({ field: "other_fees", old_value: [], new_value: [{ amount: 150, currency: "EUR", label: "Student levy" }] })).toMatchObject({
      before: null, after: "Student levy: EUR 150",
    });
  });
  it("never prints raw JSON or field names for a value it does not know", () => {
    expect(line({ field: "new_thing", new_value: { some_key: true, other: ["a", "b"] } })).toEqual({
      label: "New thing", before: null, after: "Some key: yes, Other: a, b",
    });
  });
  it("drops internal fields and the days left empty by that", () => {
    const internal = ["scope_university", "scope_levels", "scope_all_programmes", "competitive", "stipend_period", "amount_is_cap"];
    expect(days(...internal.map((field) => event({ entity_id: award.id, field, new_value: true, event_type: "award_changed" })))).toEqual([]);
  });
  it("groups by day, newest first, with new entries apart and one card per entry", () => {
    const result = days(
      event({ event_type: "new_programme", field: "programme", new_value: "Data Science", detected_at: "2026-12-03T01:00:00Z" }),
      event({ event_type: "new_scholarship", field: "scholarship", entity_id: award.id, new_value: "X Award", detected_at: "2026-12-03T02:00:00Z" }),
      event({ new_value: 5 }),
      event({ field: "tuition_basis", new_value: "per_year" }),
    );
    expect(result.map((d) => d.day)).toEqual(["2026-12-14", "2026-12-03"]);
    expect(result[0].changes).toHaveLength(1);
    expect(result[0].changes[0].lines).toHaveLength(2);
    expect(result[1].newProgrammes).toEqual([{ id: programme.id, name: "Data Science", university: "X University", isProgramme: true }]);
    expect(result[1].newScholarships[0]).toMatchObject({ name: "X Award", isProgramme: false });
  });
  it("marks a withdrawn official page and keeps the name of an entry that is gone", () => {
    const removed = { event_type: "removed", field: "programme", old_value: "Old name" } as const;
    expect(days(event({ ...removed, entity_id: "gone" }))[0].changes[0]).toMatchObject({ entry: { name: "Old name", isProgramme: false }, pageWithdrawn: true, lines: [] });
    expect(days(event(removed))[0].changes[0]).toMatchObject({ entry: { name: "Data Science", isProgramme: true }, pageWithdrawn: true });
  });
});
