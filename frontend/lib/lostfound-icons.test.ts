import { describe, expect, it } from "vitest";
import { categoryStyle, LOSTFOUND_CATEGORIES } from "@/lib/lostfound-icons";

describe("categoryStyle", () => {
  it("returns a distinct style for every known category", () => {
    const seen = new Set<string>();
    for (const category of LOSTFOUND_CATEGORIES) {
      const style = categoryStyle(category);
      expect(style.label).toBeTruthy();
      expect(style.color).toMatch(/^#/);
      seen.add(style.color);
    }
    expect(seen.size).toBe(LOSTFOUND_CATEGORIES.length);
  });

  it("falls back to 'other' for an unknown category", () => {
    expect(categoryStyle("something-unexpected")).toEqual(categoryStyle("other"));
  });
});
