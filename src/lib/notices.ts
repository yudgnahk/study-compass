import { allPassed } from "./dates";
import type { PartialDate } from "./types";

// The crawler stores this note only when the official page prints exactly that sentence.
const INTERNATIONAL_CLOSED = /^[^:]+: international applications are not available$/;

export const INTERNATIONAL_CLOSED_TAG = "University's page: international applications not available";
export const AWARD_PASSED_TAG = "Listed scholarship deadlines passed";

/** True when the official page says it takes no international applications. */
export const internationalClosed = (tuitionNote: string | null): boolean =>
  tuitionNote !== null && INTERNATIONAL_CLOSED.test(tuitionNote);

/** True when an award in the net figure has listed deadlines and all of them are over. */
export const countedAwardPassed = (deadlines: readonly (readonly PartialDate[])[], today: string): boolean =>
  deadlines.some((dates) => allPassed(dates, today));
