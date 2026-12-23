import { formatPartialDate } from "./format";
import type { Intake } from "./types";

type IntakeStart = Pick<Intake, "id" | "start_date">;

const FIELD_LABEL: Record<string, string> = {
  name: "Name",
  university: "University",
  city: "City",
  subjects: "Subjects",
  degree_level: "Degree level",
  academic_year: "Academic year",
  duration_months: "Duration in months",
  duration_months_min: "Shortest duration in months",
  duration_months_max: "Longest duration in months",
  credits: "Credits",
  currency: "Currency",
  tuition_raw: "Tuition fee",
  tuition_basis: "What the fee covers",
  tuition_basis_credits: "Credits the fee covers",
  tuition_academic_year: "Fee year",
  tuition_range_min: "Lowest tuition fee",
  tuition_range_max: "Highest tuition fee",
  tuition_note: "Note on the fee",
  other_fees: "Other fees",
  start_date: "Start date",
  application_deadline: "Application deadline",
  deadline_timezone: "Deadline time zone",
  eligible_nationalities: "Eligible nationalities",
  international_eligible: "Open to international students",
  eligibility_text: "Who can apply",
  tuition_amount: "Amount off tuition",
  tuition_percent: "Percentage off tuition",
  stipend_amount: "Living allowance",
  award_type: "Type of award",
  award_period: "Period covered",
  renewal_conditions: "Renewal conditions",
  stacking_rules: "Combining with other awards",
  stacking_allowed: "Can be combined with other awards",
  amount_levels: "Degree levels the amount applies to",
  deadlines: "Deadlines",
};

const sentence = (s: string): string => {
  const words = s.replace(/[_-]+/g, " ").trim();
  return words.charAt(0).toUpperCase() + words.slice(1);
};

/** Plain name for a stored field path such as "intakes.<id>.application_deadline". */
export function fieldLabel(path: string, intakes: readonly IntakeStart[] = []): string {
  const [head, id, field] = path.replace(/^(programme|scholarship)\./, "").split(".");
  if (head === "other_fees" && id) return `Other fee: ${id.replace(/-/g, " ")}`;
  if (head !== "intakes" || !id) return FIELD_LABEL[head] ?? sentence(head);
  const start = intakes.find((i) => i.id === id)?.start_date;
  const name = field ? (FIELD_LABEL[field] ?? sentence(field)) : "Intake";
  return start && field !== "start_date" ? `${name}, ${formatPartialDate(start)} start` : name;
}
