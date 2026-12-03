import { computeFinance, type Finance } from "./finance";
import type { FxSnapshot, Intake, Programme, Scholarship, VerificationStatus } from "./types";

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
  tuition_status: VerificationStatus;
  intakes: Intake[];
  verified_at: string | null;
  hasScholarship: boolean;
  finance: Finance;
}

export function buildRows(
  programmes: readonly Programme[],
  scholarships: readonly Scholarship[],
  fx: FxSnapshot,
): Row[] {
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
      tuition_status: p.tuition_status,
      intakes: p.intakes,
      verified_at: p.verified_at,
      hasScholarship: finance.max.kind !== "none" || p.scholarship_ids.length > 0,
      finance,
    };
  });
}
