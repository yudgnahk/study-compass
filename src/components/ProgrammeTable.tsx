import type { Filters } from "../lib/filters";
import { countryName } from "../lib/format";
import type { Row } from "../lib/rows";
import { MaxCell, NetCell, RawCell } from "./FinanceCells";
import { Checked, Deadline, durationOf, ProgrammeLink, Star, SubjectChips } from "./RowParts";
import { SortHeader } from "./SortControls";

export interface ListProps {
  rows: Row[];
  f: Filters;
  set: (p: Partial<Filters>) => void;
  shortlist: ReadonlySet<string>;
  toggle: (id: string) => void;
  today: string;
}

export function ProgrammeTable({ rows, f, set, shortlist, toggle, today }: ListProps) {
  return (
    <div className="mt-3 hidden overflow-x-auto rounded-lg border border-slate-200 bg-white lg:block">
      <table className="min-w-full text-sm">
        <caption className="sr-only">Programmes with tuition, scholarships and deadlines</caption>
        <thead className="bg-slate-50 text-xs uppercase tracking-wide text-slate-600">
          <tr>
            <th scope="col" className="px-2 py-2 xl:px-3"><span className="sr-only">Shortlist</span></th>
            <th scope="col" className="px-2 py-2 xl:px-3 text-left font-medium">University</th>
            <th scope="col" className="px-2 py-2 xl:px-3 text-left font-medium">Country / City</th>
            <th scope="col" className="px-2 py-2 xl:px-3 text-left font-medium">Programme</th>
            <th scope="col" className="px-2 py-2 xl:px-3 text-left font-medium">Duration</th>
            <SortHeader k="raw" f={f} set={set} />
            <SortHeader k="max" f={f} set={set} />
            <SortHeader k="net" f={f} set={set} />
            <th scope="col" className="px-2 py-2 xl:px-3 text-left font-medium">Next Deadline</th>
            <th scope="col" className="px-2 py-2 xl:px-3 text-left font-medium">Last Checked</th>
          </tr>
        </thead>
        <tbody className="divide-y divide-slate-100 align-top">
          {rows.map((r) => (
            <tr key={r.id} className="hover:bg-slate-50">
              <td className="px-2 py-2 xl:px-3"><Star row={r} on={shortlist.has(r.id)} toggle={toggle} /></td>
              <td className="px-2 py-2 xl:px-3">{r.university}</td>
              <td className="px-2 py-2 xl:px-3">{countryName(r.country)}{r.city ? ` / ${r.city}` : ""}</td>
              <td className="px-2 py-2 xl:px-3">
                <ProgrammeLink row={r} />
                <SubjectChips subjects={r.subjects} active={f.subject} pick={(subject) => set({ subject })} />
              </td>
              <td className="px-2 py-2 xl:px-3 whitespace-nowrap">{durationOf(r)}</td>
              <td className="px-2 py-2 xl:px-3"><RawCell row={r} /></td>
              <td className="px-2 py-2 xl:px-3"><MaxCell f={r.finance} /></td>
              <td className="px-2 py-2 xl:px-3"><NetCell row={r} today={today} /></td>
              <td className="px-2 py-2 xl:px-3 whitespace-nowrap"><Deadline row={r} today={today} /></td>
              <td className="px-2 py-2 xl:px-3 whitespace-nowrap"><Checked row={r} /></td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
