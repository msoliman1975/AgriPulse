import { useQueries, useQuery } from "@tanstack/react-query";
import { useTranslation } from "react-i18next";

import { listAdminCrops, listAdminVarieties } from "@/api/cropCatalog";
import { listCrops, listCropVarieties } from "@/api/crops";
import { localizedField } from "@/lib/localizedField";

import { countriesForScope, type AuthoringScope } from "../../lib/authoringScope";

const STALE = 5 * 60_000;

/**
 * Readable names for crop paths and country codes, from the catalogue routes
 * this scope may read (`/v1/crops` refuses a platform admin). An unknown value
 * falls back to its own code, so a failed read never hides a tree.
 */
export function useTargetNames(
  scope: AuthoringScope,
  cropPaths: readonly string[],
): { cropName: (path: string) => string; countryName: (code: string) => string } {
  const { i18n } = useTranslation();
  const platform = scope === "platform";
  const crops = useQuery({
    queryKey: ["decision_trees", "crop_names", scope] as const,
    queryFn: () => (platform ? listAdminCrops() : listCrops()),
    staleTime: STALE,
  });
  const countries = useQuery({
    queryKey: ["decision_trees", "countries", scope] as const,
    queryFn: () => countriesForScope(scope),
    staleTime: STALE,
  });
  // Only the crops some tree narrows to a variety.
  const narrowed = new Set(cropPaths.filter((p) => p.includes(".")).map((p) => p.split(".")[0]));
  const varieties = useQueries({
    queries: (crops.data ?? [])
      .filter((crop) => narrowed.has(crop.code))
      .map((crop) => ({
        queryKey: ["decision_trees", "variety_names", scope, crop.id] as const,
        queryFn: () => (platform ? listAdminVarieties(crop.id) : listCropVarieties(crop.id)),
        staleTime: STALE,
      })),
  });

  const names = new Map<string, string>();
  const add = (key: string, row: { name_en: string; name_ar: string | null }): void => {
    names.set(key, localizedField(i18n.language, row.name_en, row.name_ar) ?? key);
  };
  for (const crop of crops.data ?? []) add(crop.code, crop);
  for (const query of varieties) for (const variety of query.data ?? []) add(variety.path, variety);

  return {
    cropName: (path) =>
      path
        .split(".")
        .map((part, i, parts) => names.get(parts.slice(0, i + 1).join(".")) ?? part)
        .join(" › "),
    countryName: (code) => {
      const row = (countries.data ?? []).find((c) => c.code === code);
      return row ? (localizedField(i18n.language, row.name_en, row.name_ar) ?? code) : code;
    },
  };
}
