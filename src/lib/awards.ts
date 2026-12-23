import { coversOneYear } from "./finance";
import { formatStipend, formatTuitionAward } from "./format";
import type { AwardType, Scholarship } from "./types";

export const AWARD_KIND: Record<AwardType, string> = {
  tuition_fixed: "Reduced tuition",
  tuition_percent: "Reduced tuition",
  tuition_waiver: "Full tuition waiver",
  stipend: "Living allowance",
  mixed: "Tuition support and living allowance",
  unknown: "Type of award not stated",
};

/** "25% of one year's fees" or "100% of tuition". */
export const percentText = (s: Pick<Scholarship, "tuition_percent" | "award_period">): string | null =>
  s.tuition_percent === null ? null : `${s.tuition_percent}% of ${coversOneYear(s) ? "one year's fees" : "tuition"}`;

/** What an award gives, in plain words; an amount the page does not state is named as such. */
export function awardParts(s: Scholarship): string[] {
  const percent = s.award_type === "tuition_waiver" ? null : percentText(s);
  const amount = formatTuitionAward(s);
  const stipend = formatStipend(s);
  const unstated = s.tuition_amount === null && s.tuition_percent === null && !["stipend", "tuition_waiver"].includes(s.award_type);
  return [
    AWARD_KIND[s.award_type],
    percent,
    amount && `${amount} off tuition`,
    stipend && (s.award_type === "stipend" ? stipend : `living allowance ${stipend}`),
    unstated && "tuition amount not stated",
    s.award_period && `period: ${s.award_period}`,
  ].filter((part): part is string => typeof part === "string");
}
