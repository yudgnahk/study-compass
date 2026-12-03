// Mirrors crawler/models.py; crawler/tests/test_types_alignment.py keeps them in sync.

export type DegreeLevel = "master" | "phd";
export type TuitionBasis = "full_programme" | "per_year" | "per_semester" | "per_credit" | "per_credits" | "unknown";
export type VerificationStatus = "unverified" | "verified" | "needs_review" | "stale";
export type AwardType =
  | "tuition_fixed"
  | "tuition_percent"
  | "tuition_waiver"
  | "stipend"
  | "mixed"
  | "unknown";
export type StipendPeriod = "month" | "year" | "total";
export type DatePrecision = "day" | "month";
export type IntakeStatus = "upcoming" | "open" | "closed" | "rolling" | "unknown";
export type SourceKind = "programme" | "tuition" | "scholarship" | "admission" | "discovery";
export type FetchMode = "http" | "browser";
export type BrowserUA = "honest" | "default";
export type SourceStatus = "pending" | "ok" | "failed" | "stale" | "removed";
export type ChangeEventType =
  | "new_programme"
  | "new_scholarship"
  | "tuition_changed"
  | "award_changed"
  | "deadline_changed"
  | "field_changed"
  | "removed";

/** YYYY-MM or YYYY-MM-DD; precision is the format. */
export type PartialDate = string;

export interface FieldEvidence {
  source_id: string;
  field_path: string;
  excerpt: string;
  retrieved_at: string;
  academic_year: string | null;
  verification_status: VerificationStatus;
}

export interface Intake {
  id: string;
  start_date: PartialDate | null;
  application_deadline: PartialDate | null;
  deadline_timezone: string | null;
  status: IntakeStatus;
  source_id: string | null;
}

export interface ScholarshipDeadline {
  date: PartialDate;
  intake: string | null;
  precision: DatePrecision;
}

export interface OtherFee {
  label: string;
  amount: number;
  currency: string;
}

export interface Programme {
  id: string;
  university: string;
  country: string;
  city: string | null;
  name: string;
  degree_level: DegreeLevel;
  subjects: string[];
  academic_year: string;
  duration_months: number | null;
  duration_months_min: number | null;
  duration_months_max: number | null;
  credits: number | null;
  currency: string | null;
  tuition_raw: number | null;
  tuition_basis: TuitionBasis | null;
  tuition_basis_credits: number | null;
  tuition_academic_year: string | null;
  tuition_range_min: number | null;
  tuition_range_max: number | null;
  tuition_note: string | null;
  other_fees: OtherFee[];
  tuition_status: VerificationStatus;
  scholarship_ids: string[];
  intakes: Intake[];
  sources: string[];
  evidence: FieldEvidence[];
  verified_at: string | null;
}

export interface Scholarship {
  id: string;
  name: string;
  university: string | null;
  country: string | null;
  eligible_programme_ids: string[];
  /** university_id ("<cc>-<slug>") the page's scope names; null when it states none. */
  scope_university: string | null;
  scope_levels: DegreeLevel[] | null;
  /** The page opens the award to every programme of scope_university (at scope_levels). */
  scope_all_programmes: boolean | null;
  /** The page says selection is competitive or merit-based. */
  competitive: boolean | null;
  eligible_nationalities: string[] | null;
  international_eligible: boolean | null;
  eligibility_text: string | null;
  currency: string | null;
  award_type: AwardType;
  tuition_amount: number | null;
  tuition_percent: number | null;
  stipend_amount: number | null;
  stipend_period: StipendPeriod | null;
  award_period: string | null;
  renewal_conditions: string | null;
  stacking_rules: string | null;
  stacking_allowed: boolean | null;
  amount_is_cap: boolean;
  amount_levels: DegreeLevel[] | null;
  deadlines: ScholarshipDeadline[];
  source_ids: string[];
  evidence: FieldEvidence[];
  verification_status: VerificationStatus;
}

export interface Source {
  id: string;
  url: string;
  kind: SourceKind;
  fetch_mode: FetchMode;
  browser_ua: BrowserUA;
  related_ids: string[];
  last_checked_at: string | null;
  last_success_at: string | null;
  content_hash: string | null;
  adapter_hash: string | null;
  etag: string | null;
  last_modified: string | null;
  status: SourceStatus;
  error: string | null;
}

export interface ChangeEvent {
  id: string;
  entity_id: string;
  field: string;
  old_value: unknown;
  new_value: unknown;
  detected_at: string;
  source_id: string | null;
  verification_status: VerificationStatus;
  event_type: ChangeEventType;
}

export interface FxSnapshot {
  as_of: string;
  status: string;
  target_currency: string;
  rates: Record<string, number>;
}
