// Archiving a tree must not look finished when it failed.
//
// The dialog used to close on failure as well as success, and its error line
// was rendered inside the dialog, so nobody ever saw it. The author was left
// believing a live tree had been switched off.

import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { fireEvent, render, screen, waitFor, within } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { beforeEach, describe, expect, it, vi } from "vitest";

import { ApiError } from "@/api/errors";
import { setupTestI18n } from "@/i18n/testing";

import { DecisionTreeListPage } from "./DecisionTreeListPage";

const api = vi.hoisted(() => ({
  list: vi.fn(),
  archive: vi.fn(),
  restore: vi.fn(),
}));

vi.mock("@/api/decisionTrees", async (importOriginal) => ({
  ...(await importOriginal<object>()),
  listDecisionTrees: api.list,
  archiveDecisionTree: api.archive,
  restoreDecisionTree: api.restore,
}));
vi.mock("@/api/countries", () => ({
  listCountries: () => Promise.resolve([]),
  listCountriesAdmin: () => Promise.resolve([]),
}));
// A platform admin: may manage trees, and has no tenant.
vi.mock("@/rbac/useCapability", () => ({
  useCapability: () => true,
  useClaims: () => ({ tenant_id: null }),
}));

function tree(code: string, archived = false) {
  return {
    id: code,
    code,
    tenant_id: null,
    name_en: `Name of ${code}`,
    name_ar: null,
    crop_paths: [],
    country_codes: [],
    soil_textures: [],
    scope: "block",
    current_version: 1,
    archived,
  };
}

function refusal(detail: string): ApiError {
  return new ApiError({ type: "about:blank", title: "Refused", status: 403, detail });
}

function renderPage(): void {
  const client = new QueryClient({
    defaultOptions: { queries: { retry: false }, mutations: { retry: false } },
  });
  render(
    <QueryClientProvider client={client}>
      <MemoryRouter>
        <DecisionTreeListPage />
      </MemoryRouter>
    </QueryClientProvider>,
  );
}

async function openArchive(row: number): Promise<HTMLElement> {
  const buttons = await screen.findAllByRole("button", { name: "Archive" });
  fireEvent.click(buttons[row]);
  return screen.findByRole("dialog");
}

function confirm(dialog: HTMLElement): void {
  fireEvent.click(within(dialog).getByRole("button", { name: "Archive" }));
}

describe("archiving a tree", () => {
  beforeEach(async () => {
    await setupTestI18n("en");
    vi.resetAllMocks();
    api.list.mockResolvedValue([tree("tree_a"), tree("tree_b")]);
  });

  it("keeps the dialog open and shows the server's reason when it fails", async () => {
    api.archive.mockRejectedValue(refusal("Platform tree is read-only."));
    renderPage();

    const dialog = await openArchive(0);
    confirm(dialog);

    expect(await within(dialog).findByText("Platform tree is read-only.")).toBeTruthy();
    expect(within(dialog).getByText(/Archive failed/)).toBeTruthy();
    expect(screen.getByRole("dialog")).toBeTruthy();
  });

  it("closes the dialog when it succeeds", async () => {
    api.archive.mockResolvedValue(undefined);
    renderPage();

    confirm(await openArchive(0));

    await waitFor(() => expect(screen.queryByRole("dialog")).toBeNull());
    expect(api.archive).toHaveBeenCalledWith("tree_a");
  });

  it("does not carry one tree's failure into the next tree's dialog", async () => {
    api.archive.mockRejectedValue(refusal("Platform tree is read-only."));
    renderPage();

    const first = await openArchive(0);
    confirm(first);
    await within(first).findByText(/Archive failed/);
    fireEvent.click(within(first).getByRole("button", { name: "Cancel" }));

    const second = await openArchive(1);
    expect(within(second).getByText(/Name of tree_b/)).toBeTruthy();
    expect(within(second).queryByText(/Archive failed/)).toBeNull();
  });

  it("cannot be cancelled while the request is in flight", async () => {
    api.archive.mockReturnValue(new Promise(() => undefined));
    renderPage();

    const dialog = await openArchive(0);
    confirm(dialog);

    const cancel = within(dialog).getByRole("button", { name: "Cancel" });
    await waitFor(() => expect(cancel).toHaveProperty("disabled", true));
    fireEvent.keyDown(document, { key: "Escape" });
    expect(screen.getByRole("dialog")).toBeTruthy();
  });
});

describe("restoring a tree", () => {
  it("names the tree and the reason when it fails", async () => {
    await setupTestI18n("en");
    vi.resetAllMocks();
    api.list.mockResolvedValue([tree("tree_a", true)]);
    api.restore.mockRejectedValue(refusal("Not yours to restore."));
    renderPage();

    fireEvent.click(await screen.findByRole("button", { name: "Restore" }));

    expect(await screen.findByText("Could not restore tree_a.")).toBeTruthy();
    expect(screen.getByText("Not yours to restore.")).toBeTruthy();
  });
});
