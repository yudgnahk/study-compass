const BASE = import.meta.env.BASE_URL.replace(/\/$/, "");

export function NoMatches({ clear }: { clear: () => void }) {
  return (
    <div className="mt-3 rounded-lg border border-dashed border-slate-300 bg-white p-8 text-center">
      <p className="font-medium">No programmes match these filters</p>
      <p className="mt-1 text-sm text-slate-600">Try removing a filter or searching for something broader.</p>
      <button type="button" onClick={clear} className="mt-3 rounded bg-slate-900 px-3 py-1.5 text-sm text-white">
        Clear filters
      </button>
    </div>
  );
}

export function EmptyDirectory() {
  return (
    <div className="rounded-lg border border-dashed border-slate-300 bg-white p-10 text-center" data-testid="empty-directory">
      <p className="text-lg font-medium">No programmes published yet</p>
      <p className="mx-auto mt-2 max-w-md text-sm text-slate-600">
        This directory only lists programmes found on official university pages. None have been
        added yet; check back soon or see the <a className="text-blue-700 underline" href={`${BASE}/changes/`}>recent changes</a> feed.
      </p>
    </div>
  );
}
