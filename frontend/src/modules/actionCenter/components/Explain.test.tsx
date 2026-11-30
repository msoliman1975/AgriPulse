import { render, screen } from "@testing-library/react";
import { beforeEach, describe, expect, it } from "vitest";

import type { TreePathStep } from "@/api/actionCenter";
import { setupTestI18n } from "@/i18n/testing";

import { formatStepValue } from "@/modules/actionCenter/lib/format";

import { TreePathList } from "./Explain";

// A folding walk files the node's kind and what it did (`detail`) in the same
// values map as the readings.
const step: TreePathStep = {
  node_id: "n_crown",
  matched: false,
  label_en: "Did yesterday's minimum fall to -12 C or below?",
  label_ar: null,
  values: {
    "weather.derived_yesterday.temp_min": 10.8,
    kind: "condition",
    detail: { finding: "none", band: "low" },
  },
};

describe("TreePathList values", () => {
  beforeEach(async () => {
    await setupTestI18n("en");
  });

  it("prints a step's detail as its fields, not [object Object]", () => {
    render(<TreePathList path={[step]} isAr={false} />);
    expect(screen.getByText("finding: none, band: low")).toBeInTheDocument();
    expect(screen.queryByText("[object Object]")).not.toBeInTheDocument();
  });

  it("does not list the node's kind as a reading", () => {
    render(<TreePathList path={[step]} isAr={false} />);
    expect(screen.getByText("10.8")).toBeInTheDocument();
    expect(screen.queryByText("kind")).not.toBeInTheDocument();
  });
});

describe("formatStepValue", () => {
  it("formats scalars, lists and nested objects", () => {
    expect(formatStepValue(null)).toBe("—");
    expect(formatStepValue([1, 2])).toBe("1, 2");
    expect(formatStepValue({ a: { b: 1 } })).toBe("a: b: 1");
    expect(formatStepValue(false)).toBe("false");
  });
});
