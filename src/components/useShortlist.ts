import { useLayoutEffect, useState } from "react";

const SHORTLIST_KEY = "study-compass:shortlist";

function load(): Set<string> {
  try {
    return new Set(JSON.parse(localStorage.getItem(SHORTLIST_KEY) ?? "[]"));
  } catch {
    return new Set();
  }
}

function save(ids: ReadonlySet<string>): void {
  try {
    localStorage.setItem(SHORTLIST_KEY, JSON.stringify([...ids]));
  } catch {
    /* storage unavailable: the shortlist lasts for this visit */
  }
}

/** Programme ids kept in this browser only. */
export function useShortlist(): [ReadonlySet<string>, (id: string) => void] {
  const [ids, setIds] = useState<ReadonlySet<string>>(new Set());
  useLayoutEffect(() => setIds(load()), []);

  const toggle = (id: string) => {
    const next = new Set(ids.has(id) ? [...ids].filter((x) => x !== id) : [...ids, id]);
    save(next);
    setIds(next);
  };
  return [ids, toggle];
}
