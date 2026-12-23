import { computeFinance, type Finance } from "./finance";
import { awardSubtracted } from "./format";
import { internationalClosed } from "./notices";
import { lastChecked, sourceLinks, type SourceLink } from "./sources";
import type { FxSnapshot, Intake, PartialDate, Programme, Scholarship, Source, VerificationStatus } from "./types";

export interface TuitionView {
  raw: number | null;
  basis: Programme["tuition_basis"];
  basis_credits: number | null;
  range_min: number | null;
  range_max: number | null;
  fee_year: string | null;
}

/** Slim, serialisable programme row shipped to the directory island. */
export interface Row {
  id: string;
  university: string;
  country: string;
  city: string | null;
  name: string;
  degree_level: Programme["degree_level"];
  subjects: string[];
  academic_year: string;
  duration_months: number | null;
  duration_months_min: number | null;
  duration_months_max: number | null;
  tuition_status: VerificationStatus;
  tuition: TuitionView;
  intakes: Intake[];
  last_checked: string | null;
  official_pages: SourceLink[];
  hasScholarship: boolean;
  international_closed: boolean;
  /** Listed deadlines of each award taken off in the net figure. */
  counted_award_deadlines: PartialDate[][];
  finance: Finance;
}

function countedDeadlines(finance: Finance, scholarships: readonly Scholarship[]): PartialDate[][] {
  if (!awardSubtracted(finance)) return [];
  return scholarships.filter((s) => finance.max.awardIds.includes(s.id)).map((s) => s.deadlines.map((d) => d.date));
}

export function buildRows(
  programmes: readonly Programme[],
  scholarships: readonly Scholarship[],
  fx: FxSnapshot,
  sources: readonly Source[] = [],
): Row[] {
  const byId = new Map(sources.map((s) => [s.id, s]));
  return programmes.map((p) => {
    const finance = computeFinance(p, scholarships, fx);
    return {
      id: p.id,
      university: p.university,
      country: p.country,
      city: p.city,
      name: p.name,
      degree_level: p.degree_level,
      subjects: p.subjects,
      academic_year: p.academic_year,
      duration_months: p.duration_months,
      duration_months_min: p.duration_months_min,
      duration_months_max: p.duration_months_max,
      tuition_status: p.tuition_status,
      tuition: {
        raw: p.tuition_raw,
        basis: p.tuition_basis,
        basis_credits: p.tuition_basis_credits,
        range_min: p.tuition_range_min,
        range_max: p.tuition_range_max,
        fee_year: p.tuition_academic_year,
      },
      intakes: p.intakes,
      last_checked: lastChecked(p.sources, byId),
      official_pages: sourceLinks(p.sources, byId),
      hasScholarship: finance.availability !== "none",
      international_closed: internationalClosed(p.tuition_note),
      counted_award_deadlines: countedDeadlines(finance, scholarships),
      finance,
    };
  });
}
