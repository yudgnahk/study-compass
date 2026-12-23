import { allPassed, nextDeadline, type IntakeDeadline } from "./dates";
import type { Finance, MaxScholarship } from "./finance";
import type { PartialDate, Programme, Scholarship, ScholarshipDeadline, StipendPeriod, VerificationStatus } from "./types";

export const DASH = "—";

const COUNTRY_NAMES: Record<string, string> = {
  AU: "Australia", AT: "Austria", BE: "Belgium", BN: "Brunei", CA: "Canada", CH: "Switzerland", DE: "Germany",
  DK: "Denmark", ES: "Spain", FI: "Finland", FR: "France", GB: "United Kingdom", ID: "Indonesia", IE: "Ireland",
  IT: "Italy", KH: "Cambodia", LA: "Laos", MM: "Myanmar", MY: "Malaysia", NL: "Netherlands", NO: "Norway",
  NZ: "New Zealand", PH: "Philippines", SE: "Sweden", SG: "Singapore", TH: "Thailand", TL: "Timor-Leste",
  US: "United States", VN: "Vietnam",
};

/** Full English country name for an ISO code; the code itself when the name is unknown. */
export function countryName(code: string): string {
  const upper = code.toUpperCase();
  if (COUNTRY_NAMES[upper]) return COUNTRY_NAMES[upper];
  try {
    const name = new Intl.DisplayNames(["en"], { type: "region" }).of(upper);
    return name && name !== "Unknown Region" ? name : code;
  } catch {
    return code;
  }
}

export function formatMoney(amount: number | null, currency: string | null): string {
  if (amount === null) return "Unknown";
  const n = Math.round(amount).toLocaleString("en-US");
  return currency ? `${currency} ${n}` : n;
}

/** A tuition fee: zero is only ever stored when confirmed, so it is named instead of shown as "0". */
export function formatFee(amount: number | null, currency: string | null): string {
  return amount === 0 ? "No tuition fee" : formatMoney(amount, currency);
}

export function formatRange(min: number, max: number, currency: string | null): string {
  const lo = Math.round(min).toLocaleString("en-US");
  const hi = Math.round(max).toLocaleString("en-US");
  return `${currency ? `${currency} ` : ""}${lo} – ${hi}`;
}

// Universities here run on the calendar year and print "2027 fees".
const CALENDAR_YEAR_COUNTRIES = ["AU", "NZ"];

/** "2027" in calendar-year countries, "2027/28" elsewhere. */
export function formatFeeYear(feeYear: string, country: string): string {
  if (CALENDAR_YEAR_COUNTRIES.includes(country)) return feeYear;
  return `${feeYear}/${String((Number(feeYear) + 1) % 100).padStart(2, "0")}`;
}

/** The fee year when it differs from the record year; previous=true when it is the earlier year. */
export function feeYearLabel(feeYear: string | null, recordYear: string, country: string): { label: string; previous: boolean } | null {
  if (!feeYear || feeYear === recordYear) return null;
  return { label: `${formatFeeYear(feeYear, country)} fee`, previous: Number(feeYear) < Number(recordYear) };
}

export function formatVnd(vnd: number | null): string {
  return vnd === null ? DASH : `≈ ${vnd.toLocaleString("en-US")} VND`;
}

export function formatDuration(months: number | null): string {
  if (months === null) return DASH;
  if (months % 12 === 0) return `${months / 12} yr`;
  return `${months} mo`;
}

export interface DurationView {
  months: number | null;
  min: number | null;
  max: number | null;
}

/** A range is shown as a range ("12–18 mo"); a single value as before; never one bound alone. */
export function formatDurationView(d: DurationView): string {
  if (d.min !== null && d.max !== null) {
    if (d.min % 12 === 0 && d.max % 12 === 0) return `${d.min / 12}–${d.max / 12} yr`;
    return `${d.min}–${d.max} mo`;
  }
  return formatDuration(d.months);
}

/** The same duration in full words: "15 months", "2 years". */
export function formatDurationLong(d: DurationView): string {
  return formatDurationView(d).replace(/ mo$/, " months").replace(/^1 yr$/, "1 year").replace(/ yr$/, " years");
}

const MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];

/** Keeps the stored precision: YYYY-MM never gains an invented day. */
export function formatPartialDate(d: PartialDate | null): string {
  if (!d) return DASH;
  const [y, m, day] = d.split("-");
  if (!m) return y;
  const mon = MONTHS[Number(m) - 1] ?? m;
  return day ? `${Number(day)} ${mon} ${y}` : `${mon} ${y}`;
}

/** The next open deadline, or why there is none. */
export function nextDeadlineLabel(intakes: readonly IntakeDeadline[], today: string): string {
  const next = nextDeadline(intakes, today);
  if (next.kind === "date") return formatPartialDate(next.date);
  if (next.kind === "rolling") return "Rolling";
  const dates = intakes.flatMap((i) => i.application_deadline ?? []);
  return allPassed(dates, today) ? "All listed deadlines passed" : "Not listed";
}

/** The crawler sets these automatically, so no label may suggest that a person checked. */
export const STATUS_LABEL: Record<VerificationStatus, string> = {
  verified: "Confirmed",
  unverified: "Not fully confirmed",
  stale: "May be out of date",
  needs_review: "Page withdrawn",
};

export const STATUS_AUTOMATIC = "Set by an automatic check, not by a person.";
const PAGE_HELP =
  "May be out of date: an official page could not be read for over a week. Page withdrawn: the page is gone or says the offer ended.";
export const FEE_STATUS_HELP =
  `Confirmed: the official page states the fee, what it covers and its year, or that there is none. Not fully confirmed: part of that is missing or unclear. ${PAGE_HELP}`;
export const AWARD_STATUS_HELP =
  `Confirmed: the details listed were found on the official page. Not fully confirmed: some were unclear there. ${PAGE_HELP}`;
export const LAST_CHECKED_HELP = "Last checked: every page listed as a source was last read on this day or later.";

export const LEVEL_LABEL = { master: "Master", phd: "PhD" } as const;

/** "24 Oct 2026 (Semester 1 2027)"; the stored precision is kept. */
export function formatDeadline(d: ScholarshipDeadline): string {
  const date = formatPartialDate(d.date);
  return d.intake ? `${date} (${d.intake})` : date;
}

export function formatBasis(basis: Programme["tuition_basis"], credits: number | null): string {
  if (basis === "per_credits") return credits === null ? "per credit block" : `per ${credits} credits`;
  const labels = {
    full_programme: "full programme",
    per_year: "per year",
    per_semester: "per semester",
    per_credit: "per credit",
    unknown: "basis not stated",
  } as const;
  return basis === null ? "basis not stated" : labels[basis];
}

const PERIOD_LABEL: Record<StipendPeriod, string> = { month: " per month", year: " per year", total: " in total" };

/** A stipend with its basis (per month, per year, in total) when the page states one. */
export function formatStipend(s: Pick<Scholarship, "stipend_amount" | "stipend_period" | "currency">): string | null {
  if (s.stipend_amount === null) return null;
  return `${formatMoney(s.stipend_amount, s.currency)}${s.stipend_period === null ? "" : PERIOD_LABEL[s.stipend_period]}`;
}

/** A tuition amount as stated, with "up to" when it is a cap and the levels it is documented for. */
export function formatTuitionAward(s: Pick<Scholarship, "tuition_amount" | "currency" | "amount_is_cap" | "amount_levels">): string | null {
  if (s.tuition_amount === null) return null;
  const levels = s.amount_levels === null ? "" : ` (${s.amount_levels.map((l) => LEVEL_LABEL[l]).join(", ")} level)`;
  return `${s.amount_is_cap ? "up to " : ""}${formatMoney(s.tuition_amount, s.currency)}${levels}`;
}

export const NONE_FOUND = { main: "No scholarship found", sub: "on official pages we monitor" } as const;
export const MAY_APPLY = { main: "Scholarships may apply", sub: "see conditions" } as const;
/** "25% of one year's fees" when the figure rests on a one-year percentage award. */
export const oneYearShare = (max: Pick<MaxScholarship, "percent" | "oneYearOnly">): string | undefined =>
  max.oneYearOnly ? `${max.percent}% of one year's fees` : undefined;

export const ONE_YEAR_UNKNOWN = "Amount unknown: no single fee for one year is listed";

/** Qualifiers for a counted figure: never guaranteed, so scope-derived and competitive awards say so. */
export function maxTags(max: Pick<MaxScholarship, "conditional" | "competitive" | "capped">): string | undefined {
  const parts = [max.capped && "Up to", max.conditional && "Conditional", max.competitive && "Competitive"].filter(
    (p): p is string => typeof p === "string",
  );
  return parts.length ? parts.join(" · ") : undefined;
}

/** True when the net figure is lower because an award was taken off. */
export function awardSubtracted(f: Pick<Finance, "raw" | "max" | "net">): boolean {
  return f.net.native !== null && f.raw.native !== 0 && f.max.awardIds.length > 0;
}

export function netTag(f: Pick<Finance, "raw" | "max" | "net">): string | undefined {
  const best = awardSubtracted(f);
  if (f.net.estimated && f.net.native !== null) return best ? "Estimate, best case" : "Estimate";
  return best ? "Best case" : undefined;
}

const SUBJECT_ALIASES: Record<string, string> = { "Artificial Intelligence": "AI" };

/** One name per subject, so two spellings in the data act as one. */
export const canonicalSubject = (s: string): string => SUBJECT_ALIASES[s.trim()] ?? s.trim();

/** Subjects for display: merged, de-duplicated, order kept. */
export function subjectList(subjects: readonly string[]): string[] {
  return [...new Set(subjects.map(canonicalSubject).filter(Boolean))];
}

/** Every name a visitor may search a subject by. */
export function subjectNames(subjects: readonly string[]): string[] {
  const list = subjectList(subjects);
  const aliases = Object.entries(SUBJECT_ALIASES).flatMap(([alias, name]) => (list.includes(name) ? [alias] : []));
  return [...list, ...aliases];
}
