import { countryName, formatBasis, formatDurationView, formatFee, formatFeeYear, formatRange, LEVEL_LABEL } from "./format";
import { internationalClosed } from "./notices";
import type { Programme } from "./types";

function listedTuition(p: Programme): string | null {
  if (p.tuition_status === "needs_review" || p.tuition_status === "stale") return null;
  if (p.tuition_raw === 0) return "No tuition fee.";
  const range = p.tuition_range_min !== null && p.tuition_range_max !== null;
  if (!range && p.tuition_raw === null) return null;
  const fee = range ? formatRange(p.tuition_range_min!, p.tuition_range_max!, p.currency) : formatFee(p.tuition_raw, p.currency);
  const year = p.tuition_academic_year && `${formatFeeYear(p.tuition_academic_year, p.country)} fee`;
  return `Listed tuition: ${fee} (${[formatBasis(p.tuition_basis, p.tuition_basis_credits), year].filter(Boolean).join(", ")}).`;
}

function duration(p: Programme): string | null {
  const range = p.duration_months_min !== null && p.duration_months_max !== null;
  if (!range && p.duration_months === null) return null;
  return `Duration: ${formatDurationView({ months: p.duration_months, min: p.duration_months_min, max: p.duration_months_max })}.`;
}

/** Page description for search engines and shared links; unknown fields are left out. */
export function programmeDescription(p: Programme): string {
  const place = [p.university, p.city, countryName(p.country)].filter(Boolean).join(", ");
  const level = LEVEL_LABEL[p.degree_level];
  return [
    `${p.name}${p.name.includes(level) ? "" : ` (${level})`} at ${place}.`,
    internationalClosed(p.tuition_note) ? "The university's page says international applications are not available." : null,
    duration(p),
    listedTuition(p),
  ].filter(Boolean).join(" ");
}
