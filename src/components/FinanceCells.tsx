import type { Finance } from "../lib/finance";
import { DASH, feeYearLabel, formatBasis, formatFee, formatMoney, formatRange, formatVnd, MAY_APPLY, maxTags, netTag, NONE_FOUND, ONE_YEAR_UNKNOWN, oneYearShare } from "../lib/format";
import { AWARD_PASSED_TAG, countedAwardPassed } from "../lib/notices";
import type { Row } from "../lib/rows";

function Stack({ main, sub, tag }: { main: string; sub?: string; tag?: string }) {
  return (
    <span className="block">
      <span className="block font-medium tabular-nums">{main}</span>
      {sub && <span className="block text-xs text-slate-500 tabular-nums">{sub}</span>}
      {tag && <span className="block text-xs text-amber-700">{tag}</span>}
    </span>
  );
}

function amountView(native: number | null, currency: string | null, vnd: number | null, tag?: string) {
  if (native === null) return <Stack main="Unknown" />;
  return (
    <Stack
      main={formatMoney(native, currency)}
      sub={vnd === null ? (native === 0 ? undefined : "VND rate unavailable") : formatVnd(vnd)}
      tag={tag}
    />
  );
}

/** Raw tuition; a stored range, or a fee that cannot be scaled to the programme, is shown but never sorted or converted. */
export function RawCell({ row }: { row: Row }) {
  const { raw } = row.finance;
  const t = row.tuition;
  const year = feeYearLabel(t.fee_year, row.academic_year, row.country);
  const yearTag = year && (
    <span className="block text-xs text-amber-700">{year.label}{year.previous ? ", previous-year fee" : ""}</span>
  );
  if (raw.native === null && t.range_min !== null && t.range_max !== null) {
    return (
      <span className="block">
        <Stack main={formatRange(t.range_min, t.range_max, raw.currency)} sub={`Range, ${formatBasis(t.basis, t.basis_credits)}`} />
        {yearTag}
      </span>
    );
  }
  if (raw.native === null && t.raw !== null) {
    return (
      <span className="block">
        <Stack main="Unknown" sub={`${formatMoney(t.raw, raw.currency)} listed ${formatBasis(t.basis, t.basis_credits)}`} />
        {yearTag}
      </span>
    );
  }
  if (raw.native === 0) {
    return (
      <span className="block">
        <Stack main={formatFee(0, raw.currency)} />
        {yearTag}
      </span>
    );
  }
  return (
    <span className="block">
      {amountView(raw.native, raw.currency, raw.vnd, raw.estimated ? "Estimate" : undefined)}
      {yearTag}
    </span>
  );
}

export function MaxCell({ f }: { f: Finance }) {
  const m = f.max;
  const share = oneYearShare(m);
  if (f.availability === "none") return <Stack main={NONE_FOUND.main} sub={NONE_FOUND.sub} />;
  if (f.availability === "may_apply" && share) return <Stack main={share} sub={ONE_YEAR_UNKNOWN} />;
  if (f.availability === "may_apply") return <Stack main={MAY_APPLY.main} sub={MAY_APPLY.sub} />;
  const tag = [share, maxTags(m)].filter(Boolean).join(" · ") || undefined;
  if (m.kind === "full_waiver") {
    return m.native === null ? (
      <Stack main="100% waiver" sub="Amount unknown" tag={tag} />
    ) : (
      <Stack main="100% waiver" sub={`${formatMoney(m.native, m.currency)} ${formatVnd(m.vnd)}`.trim()} tag={tag} />
    );
  }
  return amountView(m.native, m.currency, m.vnd, tag);
}

export function NetAmount({ f }: { f: Finance }) {
  const n = f.net;
  if (n.native === null) return <Stack main="Unknown" />;
  if (f.raw.native === 0) return <Stack main={formatFee(0, n.currency)} />;
  return (
    <Stack
      main={formatMoney(n.native, n.currency)}
      sub={n.vnd === null ? "VND rate unavailable" : formatVnd(n.vnd)}
      tag={netTag(f)}
    />
  );
}

export function NetCell({ row, today }: { row: Row; today: string }) {
  return (
    <span className="block">
      <NetAmount f={row.finance} />
      {countedAwardPassed(row.counted_award_deadlines, today) && (
        <span className="block text-xs font-medium text-red-800">{AWARD_PASSED_TAG}</span>
      )}
    </span>
  );
}

export const Dash = () => <span className="text-slate-400">{DASH}</span>;
