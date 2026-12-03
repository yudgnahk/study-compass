import type { FxSnapshot, Programme, Scholarship } from "./types";

export type SortDir = "asc" | "desc";

export interface Audience {
  code: string;
  name: string;
}
export const DEFAULT_AUDIENCE: Audience = { code: "VN", name: "Vietnam" };

export interface Amount {
  native: number | null;
  vnd: number | null;
  currency: string | null;
}

export interface RawTuition extends Amount {
  estimated: boolean;
  assumption: string | null;
}

export type ReductionKind = "none" | "amount" | "full_waiver" | "unknown";

export interface MaxScholarship extends Amount {
  kind: ReductionKind;
  percent: number | null;
  awardIds: string[];
  stacked: boolean;
  notes: string[];
}

export interface NetTuition extends Amount {
  estimated: boolean;
}

export interface Finance {
  raw: RawTuition;
  max: MaxScholarship;
  net: NetTuition;
}

const MONTHS_PER_SEMESTER = 6;
const STACK_YES = /\b(stack(able|ed)?|combin(e|ed|able)|cumulative|in addition to)\b/i;
const STACK_NO = /\b(not|cannot|can't|no|non|unable|neither|only one|exclusive|instead)\b/i;

export function toVnd(amount: number | null, currency: string | null, fx: FxSnapshot): number | null {
  if (amount === null) return null;
  if (amount === 0) return 0;
  if (!currency) return null;
  const rate = fx.rates[currency];
  if (typeof rate !== "number" || !(rate > 0)) return null;
  return Math.round(amount * rate);
}

/** Stacking is allowed only when the rules text affirms it and contains no negation. */
export function isStackable(rules: string | null): boolean {
  return !!rules && STACK_YES.test(rules) && !STACK_NO.test(rules);
}

/** Orders numbers, always placing nulls last regardless of direction. */
export function compareNullLast(a: number | null, b: number | null, dir: SortDir): number {
  if (a === null && b === null) return 0;
  if (a === null) return 1;
  if (b === null) return -1;
  return dir === "asc" ? a - b : b - a;
}

const unknownRaw = (): { amount: null; estimated: false; assumption: string | null } => ({
  amount: null,
  estimated: false,
  assumption: null,
});

export function rawTuition(p: Programme): { amount: number | null; estimated: boolean; assumption: string | null } {
  const t = p.tuition_raw;
  if (t === null) return unknownRaw();
  if (t === 0) return { amount: 0, estimated: false, assumption: null };
  switch (p.tuition_basis) {
    case "full_programme":
      return { amount: t, estimated: false, assumption: null };
    case "per_year":
      return scaled(t, p.duration_months, 12, "per-year rate x", "months / 12");
    case "per_semester":
      return scaled(t, p.duration_months, MONTHS_PER_SEMESTER, "per-semester rate x", `months / ${MONTHS_PER_SEMESTER}`);
    case "per_credit":
      return p.credits === null
        ? unknownRaw()
        : { amount: t * p.credits, estimated: true, assumption: `per-credit rate x ${p.credits} credits` };
    default:
      return unknownRaw();
  }
}

function scaled(t: number, months: number | null, per: number, lead: string, unit: string) {
  if (months === null) return unknownRaw();
  return { amount: (t * months) / per, estimated: true, assumption: `${lead} ${months} ${unit}` };
}

function appliesTo(s: Scholarship, p: Programme, audience: Audience): boolean {
  const linked = p.scholarship_ids.includes(s.id) || s.eligible_programme_ids.includes(p.id);
  if (!linked) return false;
  if (s.eligible_nationalities === null) return true;
  const wanted = [audience.code, audience.name].map((x) => x.toLowerCase());
  return s.eligible_nationalities.some((n) => wanted.includes(n.toLowerCase()));
}

interface Candidate {
  id: string;
  full: boolean;
  amount: number | null;
  percent: number | null;
  stackable: boolean;
  note: string | null;
}

function candidate(s: Scholarship, p: Programme, raw: number | null): Candidate | null {
  const base = { id: s.id, percent: null, stackable: isStackable(s.stacking_rules), note: null };
  if (s.award_type === "stipend") return null;
  if (s.award_type === "tuition_waiver") return { ...base, full: true, amount: raw, percent: 100 };
  const pct = s.tuition_percent;
  if (pct !== null && s.award_type !== "tuition_fixed") {
    if (pct >= 100) return { ...base, full: true, amount: raw, percent: 100 };
    return { ...base, full: false, amount: raw === null ? null : (raw * pct) / 100, percent: pct };
  }
  if (s.tuition_amount === null) return { ...base, full: false, amount: null, note: `${s.name}: amount unknown` };
  if (s.currency !== p.currency) {
    return { ...base, full: false, amount: null, note: `${s.name}: currency differs from tuition, amount unknown` };
  }
  return { ...base, full: false, amount: s.tuition_amount };
}

function emptyMax(currency: string | null): MaxScholarship {
  return { native: null, vnd: null, currency, kind: "none", percent: null, awardIds: [], stacked: false, notes: [] };
}

function bestReduction(cands: Candidate[], raw: number | null): Omit<MaxScholarship, "vnd" | "currency"> {
  const base = emptyMax(null);
  const notes = cands.flatMap((c) => (c.note ? [c.note] : []));
  const full = cands.find((c) => c.full);
  if (full) {
    return { ...base, kind: "full_waiver", native: raw, percent: 100, awardIds: [full.id], notes };
  }
  const known = cands.filter((c): c is Candidate & { amount: number } => c.amount !== null);
  if (known.length === 0) {
    const percent = Math.max(0, ...cands.map((c) => c.percent ?? 0)) || null;
    return { ...base, kind: cands.length ? "unknown" : "none", native: cands.length ? null : 0, percent, notes };
  }
  const largest = known.reduce((a, b) => (b.amount > a.amount ? b : a));
  const stackable = known.filter((c) => c.stackable);
  const sum = stackable.reduce((t, c) => t + c.amount, 0);
  const stacked = stackable.length > 1 && sum > largest.amount;
  const amount = stacked ? sum : largest.amount;
  return {
    ...base,
    kind: "amount",
    native: raw === null ? amount : Math.min(amount, raw),
    awardIds: stacked ? stackable.map((c) => c.id) : [largest.id],
    stacked,
    notes,
  };
}

export function computeFinance(
  p: Programme,
  scholarships: readonly Scholarship[],
  fx: FxSnapshot,
  audience: Audience = DEFAULT_AUDIENCE,
): Finance {
  const r = rawTuition(p);
  const cur = p.currency;
  const raw: RawTuition = {
    native: r.amount,
    currency: cur,
    vnd: toVnd(r.amount, cur, fx),
    estimated: r.estimated,
    assumption: r.assumption,
  };

  const cands = scholarships
    .filter((s) => appliesTo(s, p, audience))
    .flatMap((s) => {
      const c = candidate(s, p, r.amount);
      return c ? [c] : [];
    });
  const red = bestReduction(cands, r.amount);
  const max: MaxScholarship = { ...red, currency: cur, vnd: toVnd(red.native, cur, fx) };

  const net = netTuition(raw, max, fx);
  return { raw, max, net };
}

function netTuition(raw: RawTuition, max: MaxScholarship, fx: FxSnapshot): NetTuition {
  const cur = raw.currency;
  const make = (native: number | null): NetTuition => ({
    native,
    currency: cur,
    vnd: toVnd(native, cur, fx),
    estimated: raw.estimated,
  });
  if (raw.native === 0 || max.kind === "full_waiver") return make(0);
  if (raw.native === null || max.native === null) return make(null);
  return make(Math.max(0, raw.native - max.native));
}
