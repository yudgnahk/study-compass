import { useEffect, useLayoutEffect, useMemo, useRef, useState } from "react";
import { flushSync } from "react-dom";
import { compareStep, parseCompare, shortlistedRows } from "../lib/compare";
import type { Row } from "../lib/rows";

interface Props {
  rows: Row[];
  shortlist: ReadonlySet<string>;
  toggle: (id: string) => void;
  /** True once the shortlist and the URL have been read. */
  ready: boolean;
}

/** Open state of the comparison, and where the focus goes when it changes. */
export function useCompare({ rows, shortlist, toggle, ready }: Props) {
  const chosen = useMemo(() => shortlistedRows(rows, shortlist), [rows, shortlist]);
  const [wanted, setWanted] = useState(false);
  const heading = useRef<HTMLHeadingElement>(null);
  const control = useRef<HTMLElement>(null);
  const step = compareStep(chosen.length);
  const open = wanted && step.ready;

  useLayoutEffect(() => setWanted(parseCompare(window.location.search)), []);

  // Forgotten once it cannot be shown, so a later star does not reopen it by surprise.
  useEffect(() => {
    if (ready && !step.ready) setWanted(false);
  }, [ready, step.ready]);

  const change = (update: () => void) => {
    flushSync(update);
    (heading.current ?? control.current)?.focus();
  };
  const setOpen = (next: boolean) => change(() => setWanted(next));
  const remove = (id: string) => change(() => toggle(id));

  return { chosen, step, open, setOpen, remove, heading, control };
}

export type Compare = ReturnType<typeof useCompare>;
