/**
 * Names for plan activity types.
 *
 * Board work reaches the app with its type code as the title (`/me/work` has
 * no free-text title for an activity), so a scout saw "observation" on an
 * Arabic screen. The Arabic matches the web Plan board's names.
 */

import type { Lang } from "@/i18n";

const NAMES: Record<string, { ar: string; en: string }> = {
  planting: { ar: "زراعة", en: "Planting" },
  fertilizing: { ar: "تسميد", en: "Fertilizing" },
  spraying: { ar: "رش", en: "Spraying" },
  pruning: { ar: "تقليم", en: "Pruning" },
  harvesting: { ar: "حصاد", en: "Harvesting" },
  irrigation: { ar: "ري", en: "Irrigation" },
  soil_prep: { ar: "إعداد التربة", en: "Soil preparation" },
  observation: { ar: "ملاحظة", en: "Observation" },
  pollination: { ar: "تلقيح", en: "Pollination" },
  growth_regulator: { ar: "منظم نمو", en: "Growth regulator" },
  thinning: { ar: "خف الثمار", en: "Thinning" },
  bagging: { ar: "تكييس", en: "Bagging" },
  hilling: { ar: "ترديم", en: "Hilling" },
  bending: { ar: "تدلية العذوق", en: "Bunch bending" },
  trap_service: { ar: "خدمة المصائد", en: "Trap service" },
};

/** The type's name in `lang`, or the code itself for a type this build does not know. */
export function activityTypeName(lang: Lang, code: string): string {
  return NAMES[code]?.[lang] ?? code;
}

/** A work item's title for display: board work is named by its type. */
export function workTitle(lang: Lang, item: { kind: string; title: string }): string {
  return item.kind === "plan_activity" ? activityTypeName(lang, item.title) : item.title;
}

const STATUSES: Record<string, { ar: string; en: string }> = {
  scheduled: { ar: "مجدولة", en: "Scheduled" },
  assigned: { ar: "مسندة", en: "Assigned" },
  accepted: { ar: "مقبولة", en: "Accepted" },
  open: { ar: "مفتوحة", en: "Open" },
  in_progress: { ar: "قيد التنفيذ", en: "In progress" },
  completed: { ar: "منجزة", en: "Completed" },
  skipped: { ar: "لم تكن مطلوبة", en: "Not needed" },
  cancelled: { ar: "ملغاة", en: "Cancelled" },
  closed: { ar: "مغلقة", en: "Closed" },
};

/** A work status as a word, or the code for a status this build does not know. */
export function workStatusName(lang: Lang, status: string): string {
  return STATUSES[status]?.[lang] ?? status;
}
