/**
 * Which trees the beta list shows for the chosen crop, country and soil.
 *
 * An empty axis on a tree means "any", so such a tree is generic on it. It
 * gets its own option (`GENERIC`) rather than matching every choice: "show me
 * the olive trees" should not also list the trees written for every crop, and
 * ticking both shows both.
 */

import type { BetaTreeSummary } from "@/api/decisionTreesBeta";
import type { FilterValues } from "@/components/Toolbar";

/** The option for trees that leave an axis empty. No crop path, country code
 *  or soil texture can contain an asterisk. */
export const GENERIC = "*";

export const FILTER_AXES = ["crop", "country", "soil"] as const;
export type BetaFilterAxis = (typeof FILTER_AXES)[number];

function targets(tree: BetaTreeSummary, axis: BetaFilterAxis): readonly string[] {
  if (axis === "crop") return tree.crop_paths;
  return axis === "country" ? tree.country_codes : tree.soil_textures;
}

/** `olive` covers `olive.oil`, and never `olive_other`. */
function covers(prefix: string, path: string): boolean {
  return path === prefix || path.startsWith(`${prefix}.`);
}

function matchesAxis(tree: BetaTreeSummary, axis: BetaFilterAxis, chosen: string): boolean {
  const own = targets(tree, axis);
  if (chosen === GENERIC) return own.length === 0;
  if (axis !== "crop") return own.includes(chosen);
  // Both ways round: "Olive" lists its varieties' trees too, and "Olive, oil"
  // lists the trees for all olives, because those run on an oil block.
  return own.some((path) => covers(chosen, path) || covers(path, chosen));
}

/** Choices on one axis widen the list; axes narrow each other. */
export function matchesFilters(tree: BetaTreeSummary, filters: FilterValues): boolean {
  return FILTER_AXES.every((axis) => {
    const chosen = filters[axis] ?? [];
    return chosen.length === 0 || chosen.some((value) => matchesAxis(tree, axis, value));
  });
}

export function matchesSearch(tree: BetaTreeSummary, search: string): boolean {
  const q = search.trim().toLowerCase();
  return q === "" || `${tree.code} ${tree.name_en} ${tree.name_ar ?? ""}`.toLowerCase().includes(q);
}

/**
 * The values some tree targets, sorted. A targeted variety also offers its
 * crop: with only `date_palm.medjool` trees, "Date palm" is still a choice.
 */
export function targetedValues(
  trees: readonly BetaTreeSummary[],
  axis: BetaFilterAxis,
): readonly string[] {
  const out = new Set<string>();
  for (const tree of trees) {
    for (const value of targets(tree, axis)) {
      out.add(value);
      if (axis === "crop") out.add(value.split(".")[0]);
    }
  }
  return [...out].sort();
}

/** Filters live in the address, so Back from a tree returns to the same list. */
export function filtersFromParams(params: URLSearchParams): FilterValues {
  return Object.fromEntries(
    FILTER_AXES.map((axis) => [axis, params.getAll(axis).filter((v) => v !== "")]),
  );
}

export function withFilters(params: URLSearchParams, filters: FilterValues): URLSearchParams {
  const next = new URLSearchParams(params);
  for (const axis of FILTER_AXES) {
    next.delete(axis);
    for (const value of filters[axis] ?? []) next.append(axis, value);
  }
  return next;
}
