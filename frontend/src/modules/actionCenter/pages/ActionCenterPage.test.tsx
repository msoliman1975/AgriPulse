import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { beforeEach, describe, expect, it, vi } from "vitest";

import type { ActionItemGroup, ActionItemListResponse } from "@/api/actionCenter";
import { setupTestI18n } from "@/i18n/testing";

import { ActionCenterPage } from "./ActionCenterPage";

function group(key: string, label: string): ActionItemGroup {
  return {
    key,
    label,
    count: 0,
    critical_count: 0,
    block_count: 0,
    cell_count: 0,
    aggregate_count: 0,
    recurring_count: 0,
    spreading_count: 0,
    responsible_membership_id: null,
    items: [],
  };
}

// The api labels groups in English; the page must show them in the UI language.
const response: ActionItemListResponse = {
  total: 0,
  status_counts: {},
  grouped_by: "action_type",
  groups: [
    group("scout", "Scout"),
    group("harvest_window", "Harvest window"),
    group("unclassified", "Unclassified"),
    group("brand_new_type", "Brand new type"),
  ],
};

vi.mock("@/hooks/useActiveFarm", () => ({ useActiveFarmId: () => "farm-1" }));
vi.mock("@/rbac/useCapability", () => ({ useCapability: () => false }));
vi.mock("@/queries/users", () => ({ useTenantUsers: () => ({ data: [] }) }));
vi.mock("@/queries/actionCenter", () => ({
  useActionItems: () => ({ data: response, isLoading: false, isError: false }),
  useCloseActionItem: () => ({ mutate: vi.fn(), isPending: false, isError: false }),
}));

function renderPage() {
  const qc = new QueryClient({ defaultOptions: { queries: { retry: false } } });
  return render(
    <QueryClientProvider client={qc}>
      <MemoryRouter>
        <ActionCenterPage />
      </MemoryRouter>
    </QueryClientProvider>,
  );
}

describe("ActionCenterPage group headers", () => {
  beforeEach(async () => {
    await setupTestI18n("ar");
  });

  it("shows action-type groups in Arabic, not the api's English labels", () => {
    renderPage();
    expect(screen.getByText("استكشاف")).toBeInTheDocument();
    expect(screen.getByText("نافذة الحصاد")).toBeInTheDocument();
    expect(screen.getByText("غير مصنّف")).toBeInTheDocument();
    expect(screen.queryByText("Scout")).not.toBeInTheDocument();
    expect(screen.queryByText("Harvest window")).not.toBeInTheDocument();
  });

  it("keeps the api label for a type with no translation", () => {
    renderPage();
    expect(screen.getByText("Brand new type")).toBeInTheDocument();
  });
});
