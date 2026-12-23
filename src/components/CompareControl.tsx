import type { Ref } from "react";
import type { Compare } from "./useCompare";

export const COMPARE_ID = "comparison";

/** The button for 2 to 4 shortlisted programmes, otherwise what to do to get there. */
export function CompareControl({ chosen, step, open, setOpen, control }: Compare) {
  if (step.ready) {
    return (
      <button
        ref={control as Ref<HTMLButtonElement>}
        type="button"
        onClick={() => setOpen(!open)}
        aria-expanded={open}
        aria-controls={open ? COMPARE_ID : undefined}
        className="h-11 shrink-0 rounded bg-slate-900 px-3 text-sm font-medium text-white hover:bg-slate-700 md:h-9"
      >
        Compare ({chosen.length})
      </button>
    );
  }
  if (!step.hint) return null;
  return <p ref={control as Ref<HTMLParagraphElement>} tabIndex={-1} className="text-sm text-slate-600">{step.hint}</p>;
}
