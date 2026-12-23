import { formatBasis, formatMoney } from "./format";
import type { Row } from "./rows";

export const COMPARE_MIN = 2;
export const COMPARE_MAX = 4;
const COMPARE_PARAM = "compare";

/** Shortlisted programmes that still exist, in the order they were added. */
export function shortlistedRows(rows: readonly Row[], shortlist: ReadonlySet<string>): Row[] {
  const byId = new Map(rows.map((r) => [r.id, r]));
  return [...shortlist].flatMap((id) => byId.get(id) ?? []);
}

export interface CompareStep {
  ready: boolean;
  hint: string | null;
}

/** Whether `count` programmes can be compared, and what to do when they cannot. */
export function compareStep(count: number): CompareStep {
  if (count === 0) return { ready: false, hint: null };
  if (count < COMPARE_MIN) return { ready: false, hint: "Shortlist one more programme to compare them." };
  if (count <= COMPARE_MAX) return { ready: true, hint: null };
  return {
    ready: false,
    hint: `You can compare up to ${COMPARE_MAX} programmes. Take ${count - COMPARE_MAX} off your shortlist.`,
  };
}

export const parseCompare = (search: string): boolean => new URLSearchParams(search).get(COMPARE_PARAM) === "1";

/** Kept out of `Filters`, so it is neither counted nor cleared as a filter. */
export function withCompare(query: string, open: boolean): string {
  const p = new URLSearchParams(query);
  if (open) p.set(COMPARE_PARAM, "1");
  return p.toString();
}

/** What a tuition total covers; null when the tuition cell already says it. */
export function tuitionBasisNote(row: Row): string | null {
  const { raw } = row.finance;
  const { raw: listed, basis, basis_credits } = row.tuition;
  if (raw.native === null || raw.native === 0) return null;
  if (basis === "full_programme") return "Whole programme";
  return `Whole programme, from ${formatMoney(listed, raw.currency)} ${formatBasis(basis, basis_credits)}`;
}
