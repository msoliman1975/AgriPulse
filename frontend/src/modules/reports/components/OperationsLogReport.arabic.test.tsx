import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { render, screen } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";

import type { OperationsLogReportResponse } from "@/api/reports";
import { setupTestI18n } from "@/i18n/testing";

import { OperationsLogReport } from "./OperationsLogReport";

// The api sends codes and English text, with an Arabic copy where one exists.
const response: OperationsLogReportResponse = {
  farm_id: "farm-1",
  farm_name: "Demo",
  farm_name_ar: null,
  period: { since: "2026-09-01T00:00:00Z", until: "2026-11-29T00:00:00Z" },
  summary: {
    activities_total: 2,
    activities_completed: 0,
    activities_skipped: 0,
    alerts_opened: 1,
    alerts_resolved: 0,
    recommendations_total: 0,
    recommendations_applied: 0,
    recommendations_dismissed: 0,
  },
  entries: [
    {
      time: "2026-11-29T00:00:00Z",
      kind: "activity",
      block_name: "M2",
      block_name_ar: null,
      title: "hilling",
      title_ar: null,
      activity_type: "hilling",
      status: "scheduled",
      severity: null,
      detail: null,
    },
    {
      time: "2026-11-28T00:00:00Z",
      kind: "activity",
      block_name: "M5",
      block_name_ar: null,
      title: "Irrigation - winter regime",
      title_ar: "الري — النظام الشتوي",
      activity_type: "irrigation",
      status: "completed",
      severity: null,
      detail: null,
    },
    {
      time: "2026-11-27T00:00:00Z",
      kind: "alert",
      block_name: "M28",
      block_name_ar: null,
      title: "Cold injury likely",
      title_ar: "ضرر برد محتمل",
      status: "open",
      severity: "warning",
      detail: null,
    },
  ],
};

vi.mock("@/queries/reports", () => ({
  useOperationsLogReport: () => ({ data: response, isLoading: false, isError: false }),
}));

function renderReport() {
  const qc = new QueryClient({ defaultOptions: { queries: { retry: false } } });
  return render(
    <QueryClientProvider client={qc}>
      <OperationsLogReport farmId="farm-1" since="2026-09-01" until="2026-11-29" />
    </QueryClientProvider>,
  );
}

describe("OperationsLogReport in Arabic", () => {
  beforeEach(async () => {
    await setupTestI18n("ar");
  });

  it("names activity types and statuses in Arabic", () => {
    renderReport();
    expect(screen.getByText("ترديم")).toBeInTheDocument();
    expect(screen.getByText("مجدول")).toBeInTheDocument();
    expect(screen.queryByText("hilling")).not.toBeInTheDocument();
    expect(screen.queryByText("scheduled")).not.toBeInTheDocument();
  });

  it("shows the Arabic title of an activity or alert when there is one", () => {
    renderReport();
    expect(screen.getByText("الري — النظام الشتوي")).toBeInTheDocument();
    expect(screen.getByText("ضرر برد محتمل")).toBeInTheDocument();
    expect(screen.queryByText("Cold injury likely")).not.toBeInTheDocument();
  });
});
