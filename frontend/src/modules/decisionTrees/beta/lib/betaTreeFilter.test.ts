import { describe, expect, it } from "vitest";

import type { BetaTreeSummary } from "@/api/decisionTreesBeta";

import {
  filtersFromParams,
  GENERIC,
  matchesFilters,
  targetedValues,
  withFilters,
} from "./betaTreeFilter";

const tree = (over: Partial<BetaTreeSummary>): BetaTreeSummary =>
  ({ crop_paths: [], country_codes: [], soil_textures: [], ...over }) as BetaTreeSummary;

describe("matchesFilters", () => {
  it("does not mistake a longer code for a variety", () => {
    expect(matchesFilters(tree({ crop_paths: ["citrus_orange"] }), { crop: ["citrus"] })).toBe(
      false,
    );
  });

  it("keeps generic trees out unless asked for", () => {
    const generic = tree({});
    expect(matchesFilters(generic, { crop: ["olive"] })).toBe(false);
    expect(matchesFilters(generic, { crop: [GENERIC], soil: [GENERIC] })).toBe(true);
    expect(matchesFilters(tree({ crop_paths: ["olive"] }), { crop: [GENERIC] })).toBe(false);
  });

  it("widens inside an axis and narrows across axes", () => {
    const t = tree({ crop_paths: ["olive"], soil_textures: ["sandy"] });
    expect(matchesFilters(t, { crop: ["mango", "olive"], soil: ["sandy"] })).toBe(true);
    expect(matchesFilters(t, { crop: ["olive"], soil: ["clay"] })).toBe(false);
  });
});

it("offers the crop above a targeted variety", () => {
  expect(targetedValues([tree({ crop_paths: ["date_palm.medjool"] })], "crop")).toEqual([
    "date_palm",
    "date_palm.medjool",
  ]);
});

it("round-trips through the address and leaves other params alone", () => {
  const params = withFilters(new URLSearchParams("tab=x&crop=old"), { crop: ["olive", GENERIC] });
  expect(params.get("tab")).toBe("x");
  expect(filtersFromParams(params)).toEqual({ crop: ["olive", GENERIC], country: [], soil: [] });
});
