import { allPassed, isPassed, orderByDeadline, todayIso, type IntakeDeadline } from "./dates";
import { nextDeadlineLabel } from "./format";

const dateOf = (el: HTMLElement): string | null => el.dataset.deadline || null;

function markList(list: HTMLElement, today: string): void {
  const items = [...list.querySelectorAll<HTMLElement>(":scope > [data-deadline]")];
  for (const item of items) {
    const date = dateOf(item);
    if (date === null || !isPassed(date, today)) continue;
    item.classList.add("text-slate-500");
    item.querySelector("[data-passed-tag]")?.removeAttribute("hidden");
  }
  list.append(...orderByDeadline(items, dateOf, today));
}

/** Runs in the browser because the static pages are not rebuilt every day. */
export function markPassedDeadlines(root: ParentNode, today: string = todayIso()): void {
  root.querySelectorAll<HTMLElement>("[data-deadline-list]").forEach((list) => markList(list, today));
  root.querySelectorAll<HTMLElement>("[data-show-if-passed]").forEach((el) => {
    const dates = (el.dataset.showIfPassed ?? "").split(" ").filter(Boolean);
    if (allPassed(dates, today)) el.removeAttribute("hidden");
  });
  root.querySelectorAll<HTMLElement>("[data-next-deadline]").forEach((el) => {
    const intakes = JSON.parse(el.dataset.nextDeadline ?? "[]") as IntakeDeadline[];
    el.textContent = nextDeadlineLabel(intakes, today);
  });
}
