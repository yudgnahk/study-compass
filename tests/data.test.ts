import { describe, expect, it } from "vitest";
import fx from "../data/fx.json";
import programmes from "../data/programmes.json";

describe("data files", () => {
  it("has an array of programmes", () => {
    expect(Array.isArray(programmes)).toBe(true);
  });

  it("has the reference FX snapshot", () => {
    expect(fx.target_currency).toBe("VND");
    expect(fx.rates).toEqual({ EUR: 31000, NZD: 15500, USD: 26000 });
  });
});
