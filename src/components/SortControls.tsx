import { SORT_LABEL, type Filters, type SortKey } from "../lib/filters";

export function SortHeader({ k, f, set }: { k: SortKey; f: Filters; set: (p: Partial<Filters>) => void }) {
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
