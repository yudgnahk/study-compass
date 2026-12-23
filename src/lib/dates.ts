import type { Intake, PartialDate } from "./types";

/** Last instant-day of a YYYY-MM or YYYY-MM-DD value, as YYYY-MM-DD. */
function endOf(d: PartialDate): string {
  if (d.length > 7) return d;
  const [y, m] = d.split("-").map(Number);
  const last = new Date(Date.UTC(y, m, 0)).getUTCDate();
  return `${d}-${String(last).padStart(2, "0")}`;
}

/** True once the whole stated day or month is over. */
export const isPassed = (d: PartialDate, today: string): boolean => endOf(d) < today;

/** True when at least one date is listed and none is left. */
export const allPassed = (dates: readonly PartialDate[], today: string): boolean =>
  dates.length > 0 && dates.every((d) => isPassed(d, today));

/** Upcoming first (soonest on top), then undated, then passed; returns a new array. */
export function orderByDeadline<T>(items: readonly T[], dateOf: (item: T) => PartialDate | null, today: string): T[] {
  const rank = (d: PartialDate | null) => (d === null ? 1 : isPassed(d, today) ? 2 : 0);
  return [...items].sort((a, b) => {
    const [x, y] = [dateOf(a), dateOf(b)];
    return rank(x) - rank(y) || (x && y ? endOf(x).localeCompare(endOf(y)) : 0);
  });
}

export type IntakeDeadline = Pick<Intake, "status" | "application_deadline">;

export type NextDeadline =
  | { kind: "date"; date: PartialDate }
  | { kind: "rolling" }
  | { kind: "none" };

/** Earliest deadline not yet passed; rolling intakes show only when no dated deadline remains. */
export function nextDeadline(intakes: readonly IntakeDeadline[], today: string): NextDeadline {
  const upcoming = intakes
    .filter((i) => i.status !== "closed" && i.application_deadline !== null)
    .map((i) => i.application_deadline as PartialDate)
    .filter((d) => !isPassed(d, today))
    .sort((a, b) => endOf(a).localeCompare(endOf(b)));
  if (upcoming.length > 0) return { kind: "date", date: upcoming[0] };
  if (intakes.some((i) => i.status === "rolling")) return { kind: "rolling" };
  return { kind: "none" };
}

export function intakeYears(intakes: readonly Intake[], academicYear: string): string[] {
  const years = intakes.flatMap((i) => (i.start_date ? [i.start_date.slice(0, 4)] : []));
  return years.length > 0 ? [...new Set(years)] : [academicYear.slice(0, 4)];
}

export const todayIso = (): string => new Date().toISOString().slice(0, 10);
