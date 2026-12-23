import { FEE_STATUS_HELP, LAST_CHECKED_HELP, STATUS_AUTOMATIC } from "../lib/format";

const TEXT = `${STATUS_AUTOMATIC} ${FEE_STATUS_HELP} ${LAST_CHECKED_HELP}`;

/** Folded below `md`, where the text would push the first result off the screen. */
export function FeeStatusHelp() {
  return (
    <>
      <details className="text-xs text-slate-600 md:hidden">
        <summary className="cursor-pointer py-1.5 font-medium">What the fee status means</summary>
        <p className="pb-1">{TEXT}</p>
      </details>
      <p className="mt-1 hidden text-xs text-slate-500 md:block">
        <strong className="font-medium">Fee status.</strong> {TEXT}
      </p>
    </>
  );
}
