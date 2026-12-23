import { countryName } from "../lib/format";
import { MaxCell, NetCell, RawCell } from "./FinanceCells";
import type { ListProps } from "./ProgrammeTable";
import { Checked, Deadline, durationOf, ProgrammeLink, Star, SubjectChips } from "./RowParts";

export function ProgrammeCards({ rows, f, set, shortlist, toggle, today }: ListProps) {
  return (
    <ul className="mt-3 grid gap-3 md:grid-cols-2 lg:hidden" aria-label="Programmes">
      {rows.map((r) => (
        <li key={r.id} className="rounded-lg border border-slate-200 bg-white p-4">
          <div className="flex items-start justify-between gap-2">
            <div>
              <p className="text-sm text-slate-600">{r.university} · {countryName(r.country)}{r.city ? `, ${r.city}` : ""}</p>
              <p className="mt-0.5"><ProgrammeLink row={r} /></p>
              <SubjectChips subjects={r.subjects} active={f.subject} pick={(subject) => set({ subject })} />
            </div>
            <Star row={r} on={shortlist.has(r.id)} toggle={toggle} />
          </div>
          <dl className="mt-3 grid grid-cols-2 gap-x-3 gap-y-2 text-sm">
            <div><dt className="text-xs text-slate-500">Raw Tuition</dt><dd><RawCell row={r} /></dd></div>
            <div><dt className="text-xs text-slate-500">Max Scholarship</dt><dd><MaxCell f={r.finance} /></dd></div>
            <div><dt className="text-xs text-slate-500">Net Tuition</dt><dd><NetCell row={r} today={today} /></dd></div>
            <div><dt className="text-xs text-slate-500">Duration</dt><dd>{durationOf(r)}</dd></div>
            <div><dt className="text-xs text-slate-500">Next Deadline</dt><dd><Deadline row={r} today={today} /></dd></div>
            <div><dt className="text-xs text-slate-500">Last Checked</dt><dd><Checked row={r} /></dd></div>
          </dl>
        </li>
      ))}
    </ul>
  );
}
