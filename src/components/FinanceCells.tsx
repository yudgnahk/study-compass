import type { Finance } from "../lib/finance";
import { DASH, formatMoney, formatVnd } from "../lib/format";

function Stack({ main, sub, tag }: { main: string; sub?: string; tag?: string }) {
  return (
    <span className="block">
      <span className="block font-medium tabular-nums">{main}</span>
      {sub && <span className="block text-xs text-slate-500 tabular-nums">{sub}</span>}
      {tag && <span className="block text-xs text-amber-700">{tag}</span>}
    </span>
  );
}

function amountView(native: number | null, currency: string | null, vnd: number | null, estimated: boolean) {
  if (native === null) return <Stack main="Unknown" />;
  return (
    <Stack
      main={formatMoney(native, currency)}
      sub={vnd === null ? (native === 0 ? undefined : "VND rate unavailable") : formatVnd(vnd)}
      tag={estimated ? "Estimate" : undefined}
    />
  );
}

export function RawCell({ f }: { f: Finance }) {
  return amountView(f.raw.native, f.raw.currency, f.raw.vnd, f.raw.estimated);
}

export function MaxCell({ f }: { f: Finance }) {
  const m = f.max;
  if (m.kind === "none") return <Stack main="None documented" />;
  if (m.kind === "unknown") {
    return <Stack main="Unknown" sub={m.percent ? `${m.percent}% of tuition` : undefined} />;
  }
  if (m.kind === "full_waiver") {
    return m.native === null ? (
      <Stack main="100% waiver" sub="Amount unknown" />
    ) : (
      <Stack main="100% waiver" sub={`${formatMoney(m.native, m.currency)} ${formatVnd(m.vnd)}`.trim()} />
    );
  }
  return amountView(m.native, m.currency, m.vnd, false);
}

export function NetCell({ f }: { f: Finance }) {
  const n = f.net;
  if (n.native === null) return <Stack main="Unknown" />;
  return (
    <Stack
      main={formatMoney(n.native, n.currency)}
      sub={n.vnd === null ? "VND rate unavailable" : formatVnd(n.vnd)}
      tag={n.estimated ? "Estimate, best case" : "Best case"}
    />
  );
}

export const Dash = () => <span className="text-slate-400">{DASH}</span>;
