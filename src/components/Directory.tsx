import { useEffect, useLayoutEffect, useMemo, useState } from "react";
import { applyFilters, DEFAULT_FILTERS, hiddenWithoutVnd, parseFilters, serializeFilters, type Filters } from "../lib/filters";
import { withCompare } from "../lib/compare";
import { todayIso } from "../lib/dates";
import type { Row } from "../lib/rows";
import { CompareControl } from "./CompareControl";
import { Comparison } from "./Comparison";
import { EmptyDirectory, NoMatches } from "./EmptyStates";
import { FeeStatusHelp } from "./FeeStatusHelp";
import { FilterForm } from "./FilterForm";
import { HiddenNote } from "./MaxTuition";
import { ProgrammeCards } from "./ProgrammeCards";
import { ProgrammeTable } from "./ProgrammeTable";
import { SortSelect } from "./SortControls";
import { useCompare } from "./useCompare";
import { useShortlist } from "./useShortlist";

interface Props {
  rows: Row[];
  fx: { as_of: string; status: string };
  builtOn: string;
}

export default function Directory({ rows, fx, builtOn }: Props) {
  const [f, setF] = useState<Filters>(DEFAULT_FILTERS);
  const [shortlist, toggle] = useShortlist();
  const [ready, setReady] = useState(false);
  const compare = useCompare({ rows, shortlist, toggle, ready });
  // Starts at the build day so the first render matches the static page.
  const [today, setToday] = useState(builtOn);

  // A layout effect, so the filtered list is the first one painted by React.
  useLayoutEffect(() => {
    setF(parseFilters(window.location.search));
    setToday(todayIso());
    setReady(true);
  }, []);

  useLayoutEffect(() => {
    if (ready) document.documentElement.removeAttribute("data-filters-pending");
  }, [ready]);

  useEffect(() => {
    if (!ready) return;
    const qs = withCompare(serializeFilters(f), compare.open);
    window.history.replaceState(null, "", qs ? `?${qs}` : window.location.pathname);
  }, [f, compare.open, ready]);

  const set = (p: Partial<Filters>) => setF((cur) => ({ ...cur, ...p }));
  const shown = useMemo(() => applyFilters(rows, f, shortlist), [rows, f, shortlist]);
  const hidden = useMemo(() => hiddenWithoutVnd(rows, f, shortlist), [rows, f, shortlist]);
  const list = { rows: shown, f, set, shortlist, toggle, today };

  if (rows.length === 0) return <EmptyDirectory />;

  return (
    <div>
      <FilterForm rows={rows} f={f} set={set} shortlistSize={compare.chosen.length} />

      <div data-results>
        <div className="mt-3 flex flex-col gap-x-6 gap-y-2 sm:flex-row sm:items-center sm:justify-between">
          <div className="flex flex-wrap items-center gap-x-4 gap-y-2">
            <p role="status" aria-live="polite" className="text-sm text-slate-600" data-testid="result-count">
              {shown.length} of {rows.length} programme{rows.length === 1 ? "" : "s"}
              <HiddenNote count={hidden} />
            </p>
            <CompareControl {...compare} />
          </div>
          <SortSelect f={f} set={set} />
        </div>

        {compare.open && <Comparison {...compare} today={today} />}

        <FeeStatusHelp />

        {shown.length === 0 ? (
          <NoMatches clear={() => set(DEFAULT_FILTERS)} />
        ) : (
          <>
            <ProgrammeTable {...list} />
            <ProgrammeCards {...list} />
          </>
        )}

        <p className="mt-4 text-xs text-slate-500">
          VND values use one reference snapshot dated {fx.as_of} ({fx.status}). &quot;Best case&quot; means a scholarship was
          subtracted: it assumes you are eligible and win it, and is not guaranteed. Scholarships marked conditional apply
          university-wide per the official page and are usually competitive; see each programme for assumptions.
        </p>
      </div>
    </div>
  );
}
