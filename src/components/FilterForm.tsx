import { useMemo } from "react";
import { DEFAULT_FILTERS, isFiltered, type Filters } from "../lib/filters";
import { intakeYears } from "../lib/dates";
import { countryName, STATUS_LABEL, subjectList } from "../lib/format";
import type { Row } from "../lib/rows";
import { MaxTuition } from "./MaxTuition";
import { Select } from "./Select";

interface Props {
  rows: Row[];
  f: Filters;
  set: (p: Partial<Filters>) => void;
  shortlistSize: number;
}

const uniq = (xs: string[]) => [...new Set(xs)].sort();
const pair = (xs: string[]): [string, string][] => xs.map((x) => [x, x]);

const optionsOf = (rows: Row[]) => ({
  countries: uniq(rows.map((r) => r.country))
    .map((c): [string, string] => [c, countryName(c)])
    .sort((a, b) => a[1].localeCompare(b[1])),
  subjects: pair(uniq(subjectList(rows.flatMap((r) => r.subjects)))),
  years: pair(uniq(rows.flatMap((r) => intakeYears(r.intakes, r.academic_year)))),
});

export function FilterForm({ rows, f, set, shortlistSize }: Props) {
  const opts = useMemo(() => optionsOf(rows), [rows]);
  return (
    <form
      role="search"
      aria-label="Filter programmes"
      onSubmit={(e) => e.preventDefault()}
      className="grid gap-3 rounded-lg border border-slate-200 bg-white p-4 sm:grid-cols-2 lg:grid-cols-4"
    >
      <div className="sm:col-span-2">
        <label htmlFor="f-q" className="block text-xs font-medium text-slate-600">Search</label>
        <input
          id="f-q"
          type="search"
          value={f.q}
          onChange={(e) => set({ q: e.target.value })}
          placeholder="University, programme, degree, subject"
          className="mt-1 w-full rounded border border-slate-300 px-2 py-1.5 text-sm"
        />
      </div>
      <Select id="f-country" label="Country" value={f.country} onChange={(v) => set({ country: v })} options={opts.countries} any="All countries" />
      <Select id="f-subject" label="Subject" value={f.subject} onChange={(v) => set({ subject: v })} options={opts.subjects} any="All subjects" />
      <Select id="f-level" label="Degree level" value={f.level} onChange={(v) => set({ level: v })} options={[["master", "Master"], ["phd", "PhD"]]} any="All levels" />
      <Select id="f-year" label="Intake year" value={f.year} onChange={(v) => set({ year: v })} options={opts.years} any="Any year" />
      <Select id="f-sch" label="Scholarship" value={f.scholarship} onChange={(v) => set({ scholarship: v as Filters["scholarship"] })} options={[["yes", "May have a scholarship"], ["no", "None found on monitored pages"]]} any="Any" />
      <Select id="f-status" label="Fee status" value={f.status} onChange={(v) => set({ status: v })} options={Object.entries(STATUS_LABEL)} any="Any status" />
      <MaxTuition vnd={f.maxVnd} onChange={(maxVnd) => set({ maxVnd })} />
      <div className="flex items-end gap-3">
        <label className="flex items-center gap-2 text-sm">
          <input type="checkbox" checked={f.shortlist} onChange={(e) => set({ shortlist: e.target.checked })} />
          Shortlist only ({shortlistSize})
        </label>
      </div>
      <div className="flex items-end sm:col-span-2 lg:col-span-4">
        <button
          type="button"
          onClick={() => set(DEFAULT_FILTERS)}
          disabled={!isFiltered(f)}
          className="rounded border border-slate-300 px-3 py-1.5 text-sm hover:bg-slate-50 disabled:cursor-not-allowed disabled:opacity-40"
        >
          Clear filters
        </button>
      </div>
    </form>
  );
}
