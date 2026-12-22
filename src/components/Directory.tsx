import { useEffect, useMemo, useState } from "react";
import { applyFilters, DEFAULT_FILTERS, isFiltered, parseFilters, serializeFilters, type Filters, type SortKey } from "../lib/filters";
import { intakeYears, nextDeadline, todayIso } from "../lib/dates";
import { countryName, DASH, formatDurationView, FEE_STATUS_HELP, formatPartialDate, LAST_CHECKED_HELP, LEVEL_LABEL, STATUS_AUTOMATIC, STATUS_LABEL, subjectList } from "../lib/format";
import type { Row } from "../lib/rows";
import { MaxCell, NetCell, RawCell } from "./FinanceCells";

const SHORTLIST_KEY = "study-compass:shortlist";
const BASE = import.meta.env.BASE_URL.replace(/\/$/, "");
const href = (id: string) => `${BASE}/programmes/${id}/`;

interface Props {
  rows: Row[];
  fx: { as_of: string; status: string };
}

const uniq = (xs: string[]) => [...new Set(xs)].sort();

const durationOf = (r: Row): string =>
  formatDurationView({ months: r.duration_months, min: r.duration_months_min, max: r.duration_months_max });

function Select(props: { id: string; label: string; value: string; onChange: (v: string) => void; options: [string, string][]; any: string }) {
  return (
    <div>
      <label htmlFor={props.id} className="block text-xs font-medium text-slate-600">{props.label}</label>
      <select
        id={props.id}
        value={props.value}
        onChange={(e) => props.onChange(e.target.value)}
        className="mt-1 w-full rounded border border-slate-300 bg-white px-2 py-1.5 text-sm"
      >
        <option value="">{props.any}</option>
        {props.options.map(([v, l]) => (
          <option key={v} value={v}>{l}</option>
        ))}
      </select>
    </div>
  );
}

function Deadline({ row, today }: { row: Row; today: string }) {
  const d = nextDeadline(row.intakes, today);
  if (d.kind === "rolling") return <span>Rolling</span>;
  if (d.kind === "date") return <span>{formatPartialDate(d.date)}</span>;
  return <span className="text-slate-400">{DASH}</span>;
}

function Checked({ row }: { row: Row }) {
  return (
    <span className="block">
      <span className="block">{row.last_checked ? formatPartialDate(row.last_checked) : "Not yet"}</span>
      <span className="block text-xs text-slate-500">Fee: {STATUS_LABEL[row.tuition_status].toLowerCase()}</span>
    </span>
  );
}

function Star({ row, on, toggle }: { row: Row; on: boolean; toggle: (id: string) => void }) {
  return (
    <button
      type="button"
      onClick={() => toggle(row.id)}
      aria-pressed={on}
      aria-label={`${on ? "Remove" : "Add"} ${row.name} at ${row.university} ${on ? "from" : "to"} shortlist`}
      className={`rounded px-1.5 py-0.5 text-lg leading-none ${on ? "text-amber-500" : "text-slate-300 hover:text-slate-500"}`}
    >
      {on ? "★" : "☆"}
    </button>
  );
}

function ProgrammeLink({ row }: { row: Row }) {
  return (
    <span>
      <a href={href(row.id)} className="font-medium text-blue-700 underline-offset-2 hover:underline">{row.name}</a>{" "}
      <span className="ml-1 rounded bg-slate-100 px-1.5 py-0.5 text-xs text-slate-700">{LEVEL_LABEL[row.degree_level]}</span>
    </span>
  );
}

function SubjectChips({ subjects, active, pick }: { subjects: string[]; active: string; pick: (s: string) => void }) {
  const list = subjectList(subjects);
  if (list.length === 0) return null;
  return (
    <ul className="mt-1 flex flex-wrap gap-1" aria-label="Subjects">
      {list.map((s) => (
        <li key={s}>
          <button
            type="button"
            onClick={() => pick(active === s ? "" : s)}
            aria-pressed={active === s}
            title={active === s ? "Clear subject filter" : `Filter by ${s}`}
            className={`rounded-full border px-2 py-0.5 text-xs ${active === s ? "border-blue-600 bg-blue-50 text-blue-800" : "border-slate-200 bg-white text-slate-600 hover:border-slate-400"}`}
          >
            {s}
          </button>
        </li>
      ))}
    </ul>
  );
}

const SORT_LABEL: Record<SortKey, string> = { raw: "Raw Tuition", max: "Max Scholarship", net: "Net Tuition" };

function SortHeader({ k, f, set }: { k: SortKey; f: Filters; set: (p: Partial<Filters>) => void }) {
  const active = f.sort === k;
  const next = active && f.dir === "asc" ? "desc" : "asc";
  return (
    <th scope="col" aria-sort={active ? (f.dir === "asc" ? "ascending" : "descending") : "none"} className="px-3 py-2 text-left font-medium">
      <button
        type="button"
        onClick={() => set({ sort: k, dir: next })}
        className="inline-flex items-center gap-1 rounded hover:text-blue-700"
        aria-label={`Sort by ${SORT_LABEL[k]}, ${next === "asc" ? "ascending" : "descending"}`}
      >
        {SORT_LABEL[k]}
        <span aria-hidden="true">{active ? (f.dir === "asc" ? "▲" : "▼") : "⇅"}</span>
      </button>
    </th>
  );
}

export default function Directory({ rows, fx }: Props) {
  const [f, setF] = useState<Filters>(DEFAULT_FILTERS);
  const [shortlist, setShortlist] = useState<Set<string>>(new Set());
  const [ready, setReady] = useState(false);
  const today = useMemo(todayIso, []);

  useEffect(() => {
    setF(parseFilters(window.location.search));
    try {
      setShortlist(new Set(JSON.parse(localStorage.getItem(SHORTLIST_KEY) ?? "[]")));
    } catch {
      /* ignore corrupt storage */
    }
    setReady(true);
  }, []);

  useEffect(() => {
    if (!ready) return;
    const qs = serializeFilters(f);
    window.history.replaceState(null, "", qs ? `?${qs}` : window.location.pathname);
  }, [f, ready]);

  const set = (p: Partial<Filters>) => setF((cur) => ({ ...cur, ...p }));
  const toggle = (id: string) =>
    setShortlist((cur) => {
      const next = new Set(cur);
      if (next.has(id)) next.delete(id);
      else next.add(id);
      try {
        localStorage.setItem(SHORTLIST_KEY, JSON.stringify([...next]));
      } catch {
        /* storage unavailable */
      }
      return next;
    });

  const opts = useMemo(
    () => ({
      countries: uniq(rows.map((r) => r.country)).sort((a, b) => countryName(a).localeCompare(countryName(b))),
      subjects: uniq(subjectList(rows.flatMap((r) => r.subjects))),
      years: uniq(rows.flatMap((r) => intakeYears(r.intakes, r.academic_year))),
    }),
    [rows],
  );
  const shown = useMemo(() => applyFilters(rows, f, shortlist), [rows, f, shortlist]);
  const pair = (xs: string[]): [string, string][] => xs.map((x) => [x, x]);
  const countryOptions = opts.countries.map((c): [string, string] => [c, countryName(c)]);
  const pickSubject = (subject: string) => set({ subject });

  if (rows.length === 0) return <EmptyDirectory />;

  return (
    <div>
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
        <Select id="f-country" label="Country" value={f.country} onChange={(v) => set({ country: v })} options={countryOptions} any="All countries" />
        <Select id="f-subject" label="Subject" value={f.subject} onChange={(v) => set({ subject: v })} options={pair(opts.subjects)} any="All subjects" />
        <Select id="f-level" label="Degree level" value={f.level} onChange={(v) => set({ level: v })} options={[["master", "Master"], ["phd", "PhD"]]} any="All levels" />
        <Select id="f-year" label="Intake year" value={f.year} onChange={(v) => set({ year: v })} options={pair(opts.years)} any="Any year" />
        <Select id="f-sch" label="Scholarship" value={f.scholarship} onChange={(v) => set({ scholarship: v as Filters["scholarship"] })} options={[["yes", "May have a scholarship"], ["no", "None found on monitored pages"]]} any="Any" />
        <Select id="f-status" label="Fee status" value={f.status} onChange={(v) => set({ status: v })} options={Object.entries(STATUS_LABEL)} any="Any status" />
        <div>
          <label htmlFor="f-max" className="block text-xs font-medium text-slate-600">Max raw tuition (VND)</label>
          <input
            id="f-max"
            type="number"
            min={0}
            step={1000000}
            inputMode="numeric"
            value={f.maxVnd ?? ""}
            onChange={(e) => set({ maxVnd: e.target.value && Number(e.target.value) > 0 ? Number(e.target.value) : null })}
            placeholder="No limit"
            className="mt-1 w-full rounded border border-slate-300 px-2 py-1.5 text-sm"
          />
        </div>
        <div className="flex items-end gap-3">
          <label className="flex items-center gap-2 text-sm">
            <input type="checkbox" checked={f.shortlist} onChange={(e) => set({ shortlist: e.target.checked })} />
            Shortlist only ({shortlist.size})
          </label>
        </div>
        <div className="flex items-end sm:col-span-2 lg:col-span-4">
          <button
            type="button"
            onClick={() => setF(DEFAULT_FILTERS)}
            disabled={!isFiltered(f)}
            className="rounded border border-slate-300 px-3 py-1.5 text-sm hover:bg-slate-50 disabled:cursor-not-allowed disabled:opacity-40"
          >
            Clear filters
          </button>
        </div>
      </form>

      <p role="status" aria-live="polite" className="mt-4 text-sm text-slate-600" data-testid="result-count">
        {shown.length} of {rows.length} programme{rows.length === 1 ? "" : "s"}
      </p>

      <p className="mt-1 text-xs text-slate-500">
        <strong className="font-medium">Fee status.</strong> {STATUS_AUTOMATIC} {FEE_STATUS_HELP} {LAST_CHECKED_HELP}
      </p>

      {shown.length === 0 ? (
        <div className="mt-3 rounded-lg border border-dashed border-slate-300 bg-white p-8 text-center">
          <p className="font-medium">No programmes match these filters</p>
          <p className="mt-1 text-sm text-slate-600">Try removing a filter or searching for something broader.</p>
          <button type="button" onClick={() => setF(DEFAULT_FILTERS)} className="mt-3 rounded bg-slate-900 px-3 py-1.5 text-sm text-white">
            Clear filters
          </button>
        </div>
      ) : (
        <>
          <div className="mt-3 hidden overflow-x-auto rounded-lg border border-slate-200 bg-white md:block">
            <table className="min-w-full text-sm">
              <caption className="sr-only">Programmes with tuition, scholarships and deadlines</caption>
              <thead className="bg-slate-50 text-xs uppercase tracking-wide text-slate-600">
                <tr>
                  <th scope="col" className="px-3 py-2"><span className="sr-only">Shortlist</span></th>
                  <th scope="col" className="px-3 py-2 text-left font-medium">University</th>
                  <th scope="col" className="px-3 py-2 text-left font-medium">Country / City</th>
                  <th scope="col" className="px-3 py-2 text-left font-medium">Programme</th>
                  <th scope="col" className="px-3 py-2 text-left font-medium">Duration</th>
                  <SortHeader k="raw" f={f} set={set} />
                  <SortHeader k="max" f={f} set={set} />
                  <SortHeader k="net" f={f} set={set} />
                  <th scope="col" className="px-3 py-2 text-left font-medium">Next Deadline</th>
                  <th scope="col" className="px-3 py-2 text-left font-medium">Last Checked</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100 align-top">
                {shown.map((r) => (
                  <tr key={r.id} className="hover:bg-slate-50">
                    <td className="px-3 py-2"><Star row={r} on={shortlist.has(r.id)} toggle={toggle} /></td>
                    <td className="px-3 py-2">{r.university}</td>
                    <td className="px-3 py-2">{countryName(r.country)}{r.city ? ` / ${r.city}` : ""}</td>
                    <td className="px-3 py-2">
                      <ProgrammeLink row={r} />
                      <SubjectChips subjects={r.subjects} active={f.subject} pick={pickSubject} />
                    </td>
                    <td className="px-3 py-2 whitespace-nowrap">{durationOf(r)}</td>
                    <td className="px-3 py-2"><RawCell row={r} /></td>
                    <td className="px-3 py-2"><MaxCell f={r.finance} /></td>
                    <td className="px-3 py-2"><NetCell f={r.finance} /></td>
                    <td className="px-3 py-2 whitespace-nowrap"><Deadline row={r} today={today} /></td>
                    <td className="px-3 py-2 whitespace-nowrap"><Checked row={r} /></td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          <ul className="mt-3 space-y-3 md:hidden" aria-label="Programmes">
            {shown.map((r) => (
              <li key={r.id} className="rounded-lg border border-slate-200 bg-white p-4">
                <div className="flex items-start justify-between gap-2">
                  <div>
                    <p className="text-sm text-slate-600">{r.university} · {countryName(r.country)}{r.city ? `, ${r.city}` : ""}</p>
                    <p className="mt-0.5"><ProgrammeLink row={r} /></p>
                    <SubjectChips subjects={r.subjects} active={f.subject} pick={pickSubject} />
                  </div>
                  <Star row={r} on={shortlist.has(r.id)} toggle={toggle} />
                </div>
                <dl className="mt-3 grid grid-cols-2 gap-x-3 gap-y-2 text-sm">
                  <div><dt className="text-xs text-slate-500">Raw Tuition</dt><dd><RawCell row={r} /></dd></div>
                  <div><dt className="text-xs text-slate-500">Max Scholarship</dt><dd><MaxCell f={r.finance} /></dd></div>
                  <div><dt className="text-xs text-slate-500">Net Tuition</dt><dd><NetCell f={r.finance} /></dd></div>
                  <div><dt className="text-xs text-slate-500">Duration</dt><dd>{durationOf(r)}</dd></div>
                  <div><dt className="text-xs text-slate-500">Next Deadline</dt><dd><Deadline row={r} today={today} /></dd></div>
                  <div><dt className="text-xs text-slate-500">Last Checked</dt><dd><Checked row={r} /></dd></div>
                </dl>
              </li>
            ))}
          </ul>
        </>
      )}

      <p className="mt-4 text-xs text-slate-500">
        VND values use one reference snapshot dated {fx.as_of} ({fx.status}). &quot;Best case&quot; means a scholarship was
        subtracted: it assumes you are eligible and win it, and is not guaranteed. Scholarships marked conditional apply university-wide per the official page and are
        usually competitive; see each programme for assumptions.
      </p>
    </div>
  );
}

function EmptyDirectory() {
  return (
    <div className="rounded-lg border border-dashed border-slate-300 bg-white p-10 text-center" data-testid="empty-directory">
      <p className="text-lg font-medium">No programmes published yet</p>
      <p className="mx-auto mt-2 max-w-md text-sm text-slate-600">
        This directory only lists programmes found on official university pages. None have been
        added yet; check back soon or see the <a className="text-blue-700 underline" href={`${BASE}/changes/`}>recent changes</a> feed.
      </p>
    </div>
  );
}
