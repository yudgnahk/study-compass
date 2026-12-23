import { displayValue, MONEY_FIELDS } from "./change-values";
import { fieldLabel } from "./field-labels";
import { STATUS_LABEL } from "./format";
import type { ChangeEvent, Programme, Scholarship } from "./types";

export interface ChangeEntry {
  id: string;
  name: string;
  university: string | null;
  /** The entry has a page of its own to link to. */
  isProgramme: boolean;
}
export interface ChangeLine {
  label: string;
  before: string | null;
  after: string | null;
}
export interface ChangeCard {
  entry: ChangeEntry;
  lines: ChangeLine[];
  /** The crawler records "removed" when an official page is gone; the entry itself stays listed. */
  pageWithdrawn: boolean;
  statuses: string[];
}
export interface ChangeDay {
  day: string;
  newProgrammes: ChangeEntry[];
  newScholarships: ChangeEntry[];
  changes: ChangeCard[];
}

interface Records {
  programmes: ReadonlyMap<string, Programme>;
  scholarships: ReadonlyMap<string, Scholarship>;
}

const INTERNAL_FIELDS = ["competitive", "stipend_period", "amount_is_cap"];
const isInternal = (field: string): boolean => field.startsWith("scope_") || INTERNAL_FIELDS.includes(field);

function groupBy<T>(items: readonly T[], keyOf: (item: T) => string): [string, T[]][] {
  const keys = [...new Set(items.map(keyOf))];
  return keys.map((key) => [key, items.filter((item) => keyOf(item) === key)]);
}

function entryOf(event: ChangeEvent, records: Records): ChangeEntry {
  const programme = records.programmes.get(event.entity_id);
  const found = programme ?? records.scholarships.get(event.entity_id);
  const stored = [event.new_value, event.old_value].find((v) => typeof v === "string") as string | undefined;
  const isWhole = event.field === "programme" || event.field === "scholarship";
  return {
    id: event.entity_id,
    name: found?.name ?? (isWhole && stored ? stored : "An entry no longer listed"),
    university: found?.university ?? null,
    isProgramme: programme !== undefined,
  };
}

/** Currencies the data ties to each side: a currency change of the same moment, or the amount still on record. */
function currencies(event: ChangeEvent, siblings: readonly ChangeEvent[], records: Records): [string | null, string | null] {
  const change = siblings.find((e) => e.field === "currency" && e.detected_at === event.detected_at);
  const known = (v: unknown): string | null => (typeof v === "string" ? v : null);
  if (change) return [known(change.old_value), known(change.new_value)];
  const found = records.programmes.get(event.entity_id) ?? records.scholarships.get(event.entity_id);
  const current = found && MONEY_FIELDS.includes(event.field) ? (found as unknown as Record<string, unknown>)[event.field] : undefined;
  return [null, found && current === event.new_value ? found.currency : null];
}

function lineOf(event: ChangeEvent, siblings: readonly ChangeEvent[], records: Records): ChangeLine {
  const programme = records.programmes.get(event.entity_id);
  const [before, after] = currencies(event, siblings, records);
  const country = programme?.country ?? records.scholarships.get(event.entity_id)?.country ?? null;
  const field = event.field.split(".").at(-1) ?? event.field;
  return {
    label: fieldLabel(event.field, programme?.intakes),
    before: displayValue(field, event.old_value, { currency: before, country }),
    after: displayValue(field, event.new_value, { currency: after, country }),
  };
}

function cardOf(events: readonly ChangeEvent[], records: Records): ChangeCard {
  const removal = events.find((e) => e.event_type === "removed");
  return {
    entry: entryOf(removal ?? events[0], records),
    lines: events.filter((e) => e !== removal).map((e) => lineOf(e, events, records)),
    pageWithdrawn: removal !== undefined,
    statuses: [...new Set(events.map((e) => STATUS_LABEL[e.verification_status]))],
  };
}

function dayOf(day: string, events: readonly ChangeEvent[], records: Records): ChangeDay {
  const added = (type: ChangeEvent["event_type"]): ChangeEntry[] =>
    events.filter((e) => e.event_type === type).map((e) => entryOf(e, records)).sort((a, b) => a.name.localeCompare(b.name));
  const changed = events.filter((e) => e.event_type !== "new_programme" && e.event_type !== "new_scholarship");
  return {
    day,
    newProgrammes: added("new_programme"),
    newScholarships: added("new_scholarship"),
    changes: groupBy(changed, (e) => e.entity_id).map(([, group]) => cardOf(group, records)),
  };
}

/** The change feed as a visitor reads it: by day, newest first, without internal fields. */
export function buildChangeDays(
  events: readonly ChangeEvent[],
  programmes: readonly Programme[],
  scholarships: readonly Scholarship[],
): ChangeDay[] {
  const records: Records = {
    programmes: new Map(programmes.map((p) => [p.id, p])),
    scholarships: new Map(scholarships.map((s) => [s.id, s])),
  };
  const shown = events.filter((e) => !isInternal(e.field)).sort((a, b) => b.detected_at.localeCompare(a.detected_at));
  return groupBy(shown, (e) => e.detected_at.slice(0, 10)).map(([day, group]) => dayOf(day, group, records));
}
