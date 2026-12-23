import { AWARD_KIND } from "./awards";
import { fieldLabel } from "./field-labels";
import { LEVEL_LABEL, STATUS_LABEL, countryName, formatBasis, formatFeeYear, formatPartialDate } from "./format";
import type { AwardType, DegreeLevel, TuitionBasis, VerificationStatus } from "./types";

export const MONEY_FIELDS: readonly string[] = ["tuition_raw", "tuition_range_min", "tuition_range_max", "tuition_amount", "stipend_amount"];
const HIDDEN_KEYS = ["id", "source_id", "precision"];
const PARTIAL_DATE = /^\d{4}-\d{2}(-\d{2})?$/;

export interface ValueContext {
  currency: string | null;
  country: string | null;
}

const money = (amount: number, currency: string | null): string =>
  [currency, amount.toLocaleString("en-US", { minimumFractionDigits: Number.isInteger(amount) ? 0 : 2, maximumFractionDigits: 2 })].filter(Boolean).join(" ");

function text(field: string, value: string, country: string | null): string {
  if (PARTIAL_DATE.test(value)) return formatPartialDate(value);
  if (field === "tuition_academic_year" && country && /^\d{4}$/.test(value)) return formatFeeYear(value, country);
  if (field === "tuition_basis") return formatBasis(value as TuitionBasis, null);
  if (field === "award_type") return AWARD_KIND[value as AwardType] ?? value;
  if (field === "tuition_status" || field === "verification_status") return STATUS_LABEL[value as VerificationStatus] ?? value;
  if (field === "eligible_nationalities") return countryName(value);
  return LEVEL_LABEL[value as DegreeLevel] ?? value;
}

function record(value: Record<string, unknown>, context: ValueContext): string | null {
  if (typeof value.label === "string" && typeof value.amount === "number") {
    return `${value.label}: ${money(value.amount, typeof value.currency === "string" ? value.currency : null)}`;
  }
  const parts = Object.entries(value).flatMap(([key, item]) => {
    const shown = HIDDEN_KEYS.includes(key) ? null : displayValue(key, item, context);
    return shown === null ? [] : [`${fieldLabel(key)}: ${shown}`];
  });
  return parts.join(", ") || null;
}

/** A stored value in words; null when there is nothing to show. */
export function displayValue(field: string, value: unknown, context: ValueContext): string | null {
  if (value === null || value === undefined || value === "") return null;
  if (typeof value === "boolean") return value ? "yes" : "no";
  if (typeof value === "number") return MONEY_FIELDS.includes(field) ? money(value, context.currency) : String(value);
  if (typeof value === "string") return text(field, value, context.country);
  if (Array.isArray(value)) return value.flatMap((item) => displayValue(field, item, context) ?? []).join(", ") || null;
  return record(value as Record<string, unknown>, context);
}
