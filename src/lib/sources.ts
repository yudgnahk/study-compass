import type { Source } from "./types";

export interface SourceLink {
  url: string;
  label: string;
}

const hostOf = (url: string): string => new URL(url).hostname.replace(/^www\./, "");

/** Links to registered sources, labelled by host, plus the last path part when a host repeats. */
export function sourceLinks(ids: readonly string[], byId: ReadonlyMap<string, Source>): SourceLink[] {
  const urls = ids.flatMap((id) => byId.get(id)?.url ?? []);
  const hosts = urls.map(hostOf);
  return urls.map((url, i) => {
    const page = new URL(url).pathname.split("/").filter(Boolean).at(-1);
    const repeated = hosts.filter((h) => h === hosts[i]).length > 1;
    return { url, label: repeated && page ? `${hosts[i]}/…/${page}` : hosts[i] };
  });
}

/** Day by which every page was last read successfully; null when any never was. */
export function lastChecked(ids: readonly string[], byId: ReadonlyMap<string, Source>): string | null {
  const days = ids.map((id) => byId.get(id)?.last_success_at?.slice(0, 10) ?? null);
  if (days.length === 0 || days.includes(null)) return null;
  return days.reduce((a, b) => (b! < a! ? b : a));
}
