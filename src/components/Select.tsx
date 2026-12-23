export function Select(props: { id: string; label: string; value: string; onChange: (v: string) => void; options: [string, string][]; any: string }) {
  return (
    <div>
      <label htmlFor={props.id} className="block text-xs font-medium text-slate-600">{props.label}</label>
      <select
        id={props.id}
        value={props.value}
        onChange={(e) => props.onChange(e.target.value)}
        className="mt-1 w-full rounded border border-slate-300 bg-white px-2 py-1.5 text-sm"
      >
        <option value="">{props.any}</option>
        {props.options.map(([v, l]) => (
          <option key={v} value={v}>{l}</option>
        ))}
      </select>
    </div>
  );
}
