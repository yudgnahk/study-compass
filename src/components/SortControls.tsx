import { parseSort, SORT_LABEL, SORT_OPTIONS, sortValue, type Filters, type SortKey } from "../lib/filters";

export function SortHeader({ k, f, set }: { k: SortKey; f: Filters; set: (p: Partial<Filters>) => void }) {
  const active = f.sort === k;
  const next = active && f.dir === "asc" ? "desc" : "asc";
  return (
    <th scope="col" aria-sort={active ? (f.dir === "asc" ? "ascending" : "descending") : "none"} className="px-2 py-2 xl:px-3 text-left font-medium">
      <button
        type="button"
        onClick={() => set({ sort: k, dir: next })}
        className="inline-flex items-center gap-1 rounded text-left hover:text-blue-700"
        aria-label={`Sort by ${SORT_LABEL[k]}, ${next === "asc" ? "ascending" : "descending"}`}
      >
        {SORT_LABEL[k]}
        <span aria-hidden="true">{active ? (f.dir === "asc" ? "▲" : "▼") : "⇅"}</span>
      </button>
    </th>
  );
}

/** Sorting for the cards, which have no column headers. */
export function SortSelect({ f, set }: { f: Filters; set: (p: Partial<Filters>) => void }) {
  return (
    <div className="flex items-center gap-2 lg:hidden">
      <label htmlFor="f-sort" className="shrink-0 text-sm text-slate-600">Sort by</label>
      <select
        id="f-sort"
        value={sortValue(f)}
        onChange={(e) => set(parseSort(e.target.value))}
        className="h-11 min-w-0 flex-1 rounded border border-slate-300 bg-white px-2 text-sm"
      >
        {SORT_OPTIONS.map(([value, label]) => (
          <option key={value} value={value}>{label}</option>
        ))}
      </select>
    </div>
  );
}
