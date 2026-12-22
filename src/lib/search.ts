import { countryName, LEVEL_LABEL, subjectNames } from "./format";
import type { Row } from "./rows";

const UMLAUT: Record<string, string> = { ä: "ae", ö: "oe", ü: "ue", ø: "oe", å: "aa" };
const LETTER: Record<string, string> = { ø: "o", ß: "ss", æ: "ae", ł: "l" };

const stripAccents = (s: string): string =>
  s.replace(/[øßæł]/g, (c) => LETTER[c]).normalize("NFD").replace(/\p{M}/gu, "");

/** Both common spellings of a text: "tubingen" and "tuebingen" for "Tübingen". */
function spellings(text: string): string[] {
  const s = text.normalize("NFC").toLowerCase();
  return [...new Set([stripAccents(s), stripAccents(s.replace(/[äöüøå]/g, (c) => UMLAUT[c]))])];
}

type Searchable = Pick<Row, "university" | "name" | "city" | "country" | "subjects" | "degree_level">;

export function matchesSearch(r: Searchable, query: string): boolean {
  const text = [r.university, r.name, r.city ?? "", countryName(r.country), LEVEL_LABEL[r.degree_level], ...subjectNames(r.subjects)].join(" ");
  const hay = spellings(text).join(" ");
  return query.split(/\s+/).every((term) => spellings(term).some((t) => hay.includes(t)));
}
