import { describe, expect, it } from "vitest";

import { activityTypeName, workStatusName, workTitle } from "@/i18n/activityTypes";

describe("activity type names", () => {
  it("names board work by its type in the screen's language", () => {
    expect(workTitle("ar", { kind: "plan_activity", title: "observation" })).toBe("ملاحظة");
    expect(workTitle("en", { kind: "plan_activity", title: "trap_service" })).toBe("Trap service");
  });

  it("keeps a visit's own title, and an unknown type's code", () => {
    expect(workTitle("ar", { kind: "scouting_visit", title: "Check pump" })).toBe("Check pump");
    expect(activityTypeName("ar", "brand_new")).toBe("brand_new");
  });
});

describe("work status names", () => {
  it("names a status in the screen's language, and keeps an unknown code", () => {
    expect(workStatusName("ar", "scheduled")).toBe("مجدولة");
    expect(workStatusName("en", "in_progress")).toBe("In progress");
    expect(workStatusName("ar", "weird")).toBe("weird");
  });
});
