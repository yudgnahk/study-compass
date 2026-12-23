import { nextDeadline } from "../lib/dates";
import { INTERNATIONAL_CLOSED_TAG } from "../lib/notices";
import { DASH, formatDurationView, formatPartialDate, LEVEL_LABEL, STATUS_LABEL, subjectList } from "../lib/format";
import type { Row } from "../lib/rows";

const BASE = import.meta.env.BASE_URL.replace(/\/$/, "");
const href = (id: string) => `${BASE}/programmes/${id}/`;

export const durationOf = (r: Row): string =>
  formatDurationView({ months: r.duration_months, min: r.duration_months_min, max: r.duration_months_max });

export function Deadline({ row, today }: { row: Row; today: string }) {
  const d = nextDeadline(row.intakes, today);
  if (d.kind === "rolling") return <span>Rolling</span>;
  if (d.kind === "date") return <span>{formatPartialDate(d.date)}</span>;
  return <span className="text-slate-500">{DASH}</span>;
}

export function Checked({ row }: { row: Row }) {
  return (
    <span className="block">
      <span className="block">{row.last_checked ? formatPartialDate(row.last_checked) : "Not yet"}</span>
      <span className="block text-xs text-slate-500">Fee: {STATUS_LABEL[row.tuition_status].toLowerCase()}</span>
    </span>
  );
}

export function Star({ row, on, toggle }: { row: Row; on: boolean; toggle: (id: string) => void }) {
  return (
    <button
      type="button"
      onClick={() => toggle(row.id)}
      aria-pressed={on}
      aria-label={`${on ? "Remove" : "Add"} ${row.name} at ${row.university} ${on ? "from" : "to"} shortlist`}
      className={`grid h-11 w-11 shrink-0 place-items-center rounded text-2xl leading-none hover:bg-slate-100 lg:h-8 lg:w-8 lg:text-xl ${on ? "text-amber-700" : "text-slate-500 hover:text-slate-700"}`}
    >
      {on ? "★" : "☆"}
    </button>
  );
}

export function NameLink({ row }: { row: Row }) {
  return <a href={href(row.id)} className="font-medium text-blue-700 underline-offset-2 hover:underline">{row.name}</a>;
}

export function ClosedTag() {
  return <span className="mt-1 block w-fit rounded bg-red-50 px-1.5 py-0.5 text-xs text-red-800">{INTERNATIONAL_CLOSED_TAG}</span>;
}

export function ProgrammeLink({ row }: { row: Row }) {
  return (
    <span>
      <NameLink row={row} />{" "}
      <span className="ml-1 rounded bg-slate-100 px-1.5 py-0.5 text-xs text-slate-700">{LEVEL_LABEL[row.degree_level]}</span>
      {row.international_closed && <ClosedTag />}
    </span>
  );
}

export function SubjectChips({ subjects, active, pick }: { subjects: string[]; active: string; pick: (s: string) => void }) {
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
            className={`min-h-6 rounded-full border px-2 py-0.5 text-xs ${active === s ? "border-blue-600 bg-blue-50 text-blue-800" : "border-slate-500 bg-white text-slate-700 hover:border-slate-700"}`}
          >
            {s}
          </button>
        </li>
      ))}
    </ul>
  );
}
