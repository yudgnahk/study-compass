import { useEffect, useState } from "react";
import { MILLION, millionsToVnd } from "../lib/filters";

interface Props {
  vnd: number | null;
  onChange: (vnd: number | null) => void;
}

export function MaxTuition({ vnd, onChange }: Props) {
  const [text, setText] = useState("");

  // Keeps half-typed text such as "1." while still following URL and "Clear filters" changes.
  useEffect(() => {
    setText((cur) => (millionsToVnd(cur) === vnd ? cur : vnd === null ? "" : String(vnd / MILLION)));
  }, [vnd]);

  const type = (value: string) => {
    setText(value);
    onChange(millionsToVnd(value));
  };

  return (
    <div>
      <label htmlFor="f-max" className="block text-xs font-medium text-slate-600">Max raw tuition, in million VND</label>
      <div className="mt-1 flex items-center rounded border border-slate-300 bg-white focus-within:outline-2 focus-within:outline-blue-600">
        <input
          id="f-max"
          type="number"
          min={0}
          step="any"
          inputMode="decimal"
          value={text}
          onChange={(e) => type(e.target.value)}
          placeholder="No limit, e.g. 500"
          aria-describedby="f-max-total"
          className="w-full min-w-0 rounded bg-transparent px-2 py-1.5 text-sm outline-none"
        />
        <span aria-hidden="true" className="shrink-0 pr-2 text-xs text-slate-500">million VND</span>
      </div>
      <p id="f-max-total" className="mt-1 text-xs text-slate-500">
        {vnd !== null && `Up to ${vnd.toLocaleString("en-US")} VND`}
      </p>
    </div>
  );
}

export function HiddenNote({ count }: { count: number }) {
  if (count === 0) return null;
  const many = count !== 1;
  return (
    <span className="block text-amber-800">
      {count} programme{many ? "s are" : " is"} hidden by the tuition limit because {many ? "they have" : "it has"} no total in VND.
    </span>
  );
}
