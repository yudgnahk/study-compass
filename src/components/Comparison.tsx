import type { ReactNode } from "react";
import { tuitionBasisNote } from "../lib/compare";
import { countryName, LEVEL_LABEL } from "../lib/format";
import type { Row } from "../lib/rows";
import { COMPARE_ID } from "./CompareControl";
import { MaxCell, NetCell, RawCell } from "./FinanceCells";
import { Checked, ClosedTag, Deadline, durationOf, NameLink } from "./RowParts";
import type { Compare } from "./useCompare";

const HEADING_ID = "comparison-title";
const LABEL_REM = 7;
const COLUMN_REM = 11;
const CELL = "border-b border-slate-200 p-2 text-left align-top sm:px-3";
const LABEL = `${CELL} sticky left-0 z-10 border-r bg-slate-50 text-xs font-medium text-slate-600`;

interface Fact {
  label: string;
  cell: (r: Row) => ReactNode;
}

function Tuition({ row }: { row: Row }) {
  const note = tuitionBasisNote(row);
  return (
    <>
      <RawCell row={row} />
      {note && <span className="block text-xs text-slate-500">{note}</span>}
    </>
  );
}

function OfficialPages({ row }: { row: Row }) {
  if (row.official_pages.length === 0) return <span className="text-slate-500">Not recorded</span>;
  return (
    <ul className="space-y-1">
      {row.official_pages.map((l) => (
        <li key={l.url}>
          <a href={l.url} rel="noopener noreferrer" className="break-all text-blue-700 hover:underline">{l.label}</a>
        </li>
      ))}
    </ul>
  );
}

const CLOSED: Fact = {
  label: "International applications",
  cell: (r) => (r.international_closed ? <ClosedTag /> : <span className="text-slate-500">No notice recorded</span>),
};

const factsFor = (rows: readonly Row[], today: string): Fact[] => [
  { label: "University", cell: (r) => <>{r.university}<span className="block text-slate-600">{countryName(r.country)}{r.city ? `, ${r.city}` : ""}</span></> },
  ...(rows.some((r) => r.international_closed) ? [CLOSED] : []),
  { label: "Level", cell: (r) => LEVEL_LABEL[r.degree_level] },
  { label: "Duration", cell: durationOf },
  { label: "Tuition", cell: (r) => <Tuition row={r} /> },
  { label: "Scholarship", cell: (r) => <MaxCell f={r.finance} /> },
  { label: "Tuition after scholarship", cell: (r) => <NetCell row={r} today={today} /> },
  { label: "Next deadline", cell: (r) => <Deadline row={r} today={today} /> },
  { label: "Last checked and fee status", cell: (r) => <Checked row={r} /> },
  { label: "Official pages", cell: (r) => <OfficialPages row={r} /> },
];

function RemoveButton({ row, remove }: { row: Row; remove: (id: string) => void }) {
  return (
    <button
      type="button"
      onClick={() => remove(row.id)}
      aria-label={`Remove ${row.name} at ${row.university} from shortlist`}
      className="h-11 rounded border border-slate-500 px-3 text-sm hover:bg-slate-50 md:h-8"
    >
      Remove
    </button>
  );
}

function CompareTable({ rows, today, remove }: { rows: Row[]; today: string; remove: (id: string) => void }) {
  const facts: Fact[] = [...factsFor(rows, today), { label: "Shortlist", cell: (r) => <RemoveButton row={r} remove={remove} /> }];
  return (
    <table className="w-full table-fixed border-separate border-spacing-0 text-sm" style={{ minWidth: `${LABEL_REM + COLUMN_REM * rows.length}rem` }}>
      <thead>
        <tr>
          <th scope="col" className={`${LABEL} w-28 sm:w-40`}>Programme</th>
          {rows.map((r) => (
            <th key={r.id} scope="col" className={CELL}>
              <NameLink row={r} /><span className="sr-only"> at {r.university}</span>
            </th>
          ))}
        </tr>
      </thead>
      <tbody>
        {facts.map(({ label, cell }) => (
          <tr key={label}>
            <th scope="row" className={LABEL}>{label}</th>
            {rows.map((r) => <td key={r.id} className={CELL}>{cell(r)}</td>)}
          </tr>
        ))}
      </tbody>
    </table>
  );
}

/** Shortlisted programmes side by side, in the order they were added. */
export function Comparison({ chosen, setOpen, remove, heading, today }: Compare & { today: string }) {
  return (
    <section id={COMPARE_ID} aria-labelledby={HEADING_ID} className="mt-3 rounded-lg border border-slate-400 bg-white">
      <div className="flex items-center justify-between gap-3 p-3">
        <h2 id={HEADING_ID} ref={heading} tabIndex={-1} className="font-medium">
          Comparing {chosen.length} programmes
        </h2>
        <button type="button" onClick={() => setOpen(false)} className="h-11 shrink-0 rounded border border-slate-500 px-3 text-sm font-medium hover:bg-slate-50 md:h-9">
          Close comparison
        </button>
      </div>
      {/* `relative` keeps the hidden text inside the box, so it cannot widen the page. */}
      <div role="region" aria-label="Comparison table" tabIndex={0} className="relative overflow-x-auto border-t border-slate-200">
        <CompareTable rows={chosen} today={today} remove={remove} />
      </div>
      <p className="p-3 text-xs text-slate-500">Your shortlist is kept in this browser only. A copied link does not include it.</p>
    </section>
  );
}
