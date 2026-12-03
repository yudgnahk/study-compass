import type { PartialDate, VerificationStatus } from "./types";

export const DASH = "—";

export function formatMoney(amount: number | null, currency: string | null): string {
  if (amount === null) return "Unknown";
  const n = Math.round(amount).toLocaleString("en-US");
  return currency ? `${currency} ${n}` : n;
}

export function formatRange(min: number, max: number, currency: string | null): string {
  const lo = Math.round(min).toLocaleString("en-US");
  const hi = Math.round(max).toLocaleString("en-US");
  return `${currency ? `${currency} ` : ""}${lo} – ${hi}`;
}

/** "2026/27 fee" when the fee year differs from the record year; previous=true when it is the earlier year. */
export function feeYearLabel(feeYear: string | null, recordYear: string): { label: string; previous: boolean } | null {
  if (!feeYear || feeYear === recordYear) return null;
  const y = Number(feeYear);
  const label = `${y}/${String((y + 1) % 100).padStart(2, "0")} fee`;
  return { label, previous: y < Number(recordYear) };
}

export function formatVnd(vnd: number | null): string {
  return vnd === null ? DASH : `≈ ${vnd.toLocaleString("en-US")} VND`;
}

export function formatDuration(months: number | null): string {
  if (months === null) return DASH;
  if (months % 12 === 0) return `${months / 12} yr`;
  return `${months} mo`;
}

const MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];

/** Keeps the stored precision: YYYY-MM never gains an invented day. */
export function formatPartialDate(d: PartialDate | null): string {
  if (!d) return DASH;
  const [y, m, day] = d.split("-");
  if (!m) return y;
  const mon = MONTHS[Number(m) - 1] ?? m;
  return day ? `${Number(day)} ${mon} ${y}` : `${mon} ${y}`;
}

export const STATUS_LABEL: Record<VerificationStatus, string> = {
  unverified: "Unverified",
  verified: "Verified",
  needs_review: "Needs review",
  stale: "Stale",
};

export const LEVEL_LABEL = { master: "Master", phd: "PhD" } as const;
