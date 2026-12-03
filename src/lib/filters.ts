import { compareNullLast, type SortDir } from "./finance";
import { intakeYears } from "./dates";
import { countryName } from "./format";
import type { Row } from "./rows";

export type SortKey = "raw" | "max" | "net";

export interface Filters {
  q: string;
  country: string;
  subject: string;
  level: string;
  year: string;
  scholarship: "" | "yes" | "no";
  status: string;
  maxVnd: number | null;
  shortlist: boolean;
  sort: SortKey;
  dir: SortDir;
}

export const DEFAULT_FILTERS: Filters = {
  q: "",
  country: "",
  subject: "",
  level: "",
  year: "",
  scholarship: "",
  status: "",
  maxVnd: null,
  shortlist: false,
  sort: "raw",
  dir: "asc",
};

const SORT_KEYS: SortKey[] = ["raw", "max", "net"];

export function parseFilters(search: string): Filters {
  const p = new URLSearchParams(search);
  const sort = p.get("sort") as SortKey;
  const max = Number(p.get("max"));
  const sch = p.get("sch");
  return {
    q: p.get("q") ?? "",
    country: p.get("country") ?? "",
    subject: p.get("subject") ?? "",
    level: p.get("level") ?? "",
    year: p.get("year") ?? "",
    scholarship: sch === "yes" || sch === "no" ? sch : "",
    status: p.get("status") ?? "",
    maxVnd: p.get("max") && Number.isFinite(max) && max > 0 ? max : null,
    shortlist: p.get("list") === "1",
    sort: SORT_KEYS.includes(sort) ? sort : DEFAULT_FILTERS.sort,
    dir: p.get("dir") === "desc" ? "desc" : "asc",
  };
}

/** Only non-default values are written, keeping shared URLs short. */
export function serializeFilters(f: Filters): string {
  const p = new URLSearchParams();
  if (f.q) p.set("q", f.q);
  if (f.country) p.set("country", f.country);
  if (f.subject) p.set("subject", f.subject);
  if (f.level) p.set("level", f.level);
  if (f.year) p.set("year", f.year);
  if (f.scholarship) p.set("sch", f.scholarship);
  if (f.status) p.set("status", f.status);
  if (f.maxVnd !== null) p.set("max", String(f.maxVnd));
  if (f.shortlist) p.set("list", "1");
  if (f.sort !== DEFAULT_FILTERS.sort || f.dir !== DEFAULT_FILTERS.dir) {
    p.set("sort", f.sort);
    p.set("dir", f.dir);
  }
  return p.toString();
}

export function isFiltered(f: Filters): boolean {
  return (
    serializeFilters({ ...f, sort: DEFAULT_FILTERS.sort, dir: DEFAULT_FILTERS.dir }) !== ""
  );
}

function matches(r: Row, f: Filters, shortlist: ReadonlySet<string>): boolean {
  if (f.q) {
    const hay = `${r.university} ${r.name} ${r.city ?? ""} ${countryName(r.country)} ${r.subjects.join(" ")}`.toLowerCase();
    if (!f.q.toLowerCase().split(/\s+/).every((t) => hay.includes(t))) return false;
  }
  if (f.country && r.country !== f.country) return false;
  if (f.subject && !r.subjects.includes(f.subject)) return false;
  if (f.level && r.degree_level !== f.level) return false;
  if (f.year && !intakeYears(r.intakes, r.academic_year).includes(f.year)) return false;
  if (f.scholarship === "yes" && !r.hasScholarship) return false;
  if (f.scholarship === "no" && r.hasScholarship) return false;
  if (f.status && r.tuition_status !== f.status) return false;
  if (f.maxVnd !== null && (r.finance.raw.vnd === null || r.finance.raw.vnd > f.maxVnd)) return false;
  if (f.shortlist && !shortlist.has(r.id)) return false;
  return true;
}

export function applyFilters(rows: readonly Row[], f: Filters, shortlist: ReadonlySet<string>): Row[] {
  return rows
    .filter((r) => matches(r, f, shortlist))
    .sort((a, b) => compareNullLast(a.finance[f.sort].vnd, b.finance[f.sort].vnd, f.dir));
}
