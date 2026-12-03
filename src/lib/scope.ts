import type { Programme, Scholarship } from "./types";

export type MatchKind = "explicit" | "scope";

/** Stable university key: the first two dash-separated tokens of a programme id (`<cc>-<slug>-...`). */
export function universityId(programmeId: string): string {
  return programmeId.split("-").slice(0, 2).join("-");
}

/** How an award reaches a programme: listed by id, or through a page-stated university/level scope. */
export function matchKind(s: Scholarship, p: Programme): MatchKind | null {
  if (p.scholarship_ids.includes(s.id) || s.eligible_programme_ids.includes(p.id)) return "explicit";
  if (s.scope_all_programmes !== true || s.scope_university === null) return null;
  if (s.scope_university !== universityId(p.id)) return null;
  if (s.scope_levels !== null && !s.scope_levels.includes(p.degree_level)) return null;
  return "scope";
}
