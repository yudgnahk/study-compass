import { existsSync, readFileSync } from "node:fs";
import { resolve } from "node:path";
import type { ChangeEvent, FxSnapshot, Programme, Scholarship, Source } from "./types";

const dir = (): string => resolve(process.env.DATA_DIR ?? "data");

function readJson<T>(file: string, fallback?: T): T {
  const path = resolve(dir(), file);
  if (!existsSync(path)) {
    if (fallback !== undefined) return fallback;
    throw new Error(`Missing data file: ${path}`);
  }
  return JSON.parse(readFileSync(path, "utf8")) as T;
}

export const loadProgrammes = (): Programme[] => readJson<Programme[]>("programmes.json");
export const loadScholarships = (): Scholarship[] => readJson<Scholarship[]>("scholarships.json");
export const loadChanges = (): ChangeEvent[] => readJson<ChangeEvent[]>("changes.json");
export const loadFx = (): FxSnapshot => readJson<FxSnapshot>("fx.json");
export const loadSources = (): Source[] => readJson<Source[]>("sources.json", []);
