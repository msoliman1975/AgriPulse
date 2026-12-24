/** Filtering the beta list by crop, country and soil, in both scopes. */

import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { fireEvent, render, screen, waitFor, within } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { beforeEach, describe, expect, it, vi } from "vitest";

import { setupTestI18n } from "@/i18n/testing";

import { BetaTreeListPage } from "./BetaTreeListPage";

const api = vi.hoisted(() => ({
  trees: vi.fn(),
  crops: vi.fn(),
  adminCrops: vi.fn(),
  varieties: vi.fn(),
  adminVarieties: vi.fn(),
  countries: vi.fn(),
  adminCountries: vi.fn(),
  tenantId: null as string | null,
}));

vi.mock("@/api/decisionTreesBeta", async (original) => ({
  ...(await original<object>()),
  listBetaTrees: api.trees,
}));
vi.mock("@/api/crops", async (original) => ({
  ...(await original<object>()),
  listCrops: api.crops,
  listCropVarieties: api.varieties,
}));
vi.mock("@/api/cropCatalog", async (original) => ({
  ...(await original<object>()),
  listAdminCrops: api.adminCrops,
  listAdminVarieties: api.adminVarieties,
}));
vi.mock("@/api/countries", async (original) => ({
  ...(await original<object>()),
  listCountries: api.countries,
  listCountriesAdmin: api.adminCountries,
}));
vi.mock("@/rbac/useCapability", () => ({
  useCapability: () => false,
  useClaims: () => ({ tenant_id: api.tenantId }),
}));

function tree(code: string, crop_paths: string[], country_codes: string[] = []) {
  return {
    id: code,
    code,
    tenant_id: null,
    name_en: `Name ${code}`,
    name_ar: `اسم ${code}`,
    crop_paths,
    country_codes,
    soil_textures: [],
    scope: "block",
    current_version: null,
    draft_version: 1,
  };
}

const TREES = [
  tree("olive_fly", ["olive"], ["EG"]),
  tree("olive_oil", ["olive.oil"], ["EG"]),
  tree("olive_green", ["olive.green"], ["EG"]),
  tree("medjool_heat", ["date_palm.medjool"]),
  tree("frost", []),
];
const CROPS = [
  { id: "c1", code: "olive", name_en: "Olive", name_ar: "زيتون" },
  { id: "c2", code: "date_palm", name_en: "Date palm", name_ar: "نخيل التمر" },
];
const VARIETIES: Record<string, object[]> = {
  c1: [
    { id: "v1", path: "olive.oil", name_en: "Oil", name_ar: "زيت" },
    { id: "v2", path: "olive.green", name_en: "Green table", name_ar: "مائدة أخضر" },
  ],
  c2: [{ id: "v3", path: "date_palm.medjool", name_en: "Medjool", name_ar: "مجدول" }],
};

function renderPage(url = "/"): void {
  const client = new QueryClient({ defaultOptions: { queries: { retry: false } } });
  render(
    <QueryClientProvider client={client}>
      <MemoryRouter initialEntries={[url]}>
        <BetaTreeListPage />
      </MemoryRouter>
    </QueryClientProvider>,
  );
}

function shown(): string[] {
  return TREES.map((x) => x.code).filter((code) => screen.queryByText(code) !== null);
}

async function pick(axis: string, option: string): Promise<void> {
  const trigger = screen.getByRole("button", { name: new RegExp(`^${axis}`) });
  if (trigger.getAttribute("aria-expanded") !== "true") fireEvent.click(trigger);
  fireEvent.click(await screen.findByLabelText(option));
}

describe.each([
  ["platform", null],
  ["tenant", "t1"],
])("beta list filters (%s)", (scope, tenantId) => {
  beforeEach(async () => {
    await setupTestI18n("en");
    vi.resetAllMocks();
    api.tenantId = tenantId;
    api.trees.mockResolvedValue(TREES);
    const own = scope === "platform";
    const refuse = (): Promise<never> => Promise.reject(new Error("403"));
    const varieties = (id: string): Promise<object[]> => Promise.resolve(VARIETIES[id]);
    const countries = [{ code: "EG", name_en: "Egypt", name_ar: "مصر" }];
    // The other scope's routes refuse, as the API does.
    api.adminCrops.mockImplementation(() => (own ? Promise.resolve(CROPS) : refuse()));
    api.crops.mockImplementation(() => (own ? refuse() : Promise.resolve(CROPS)));
    api.adminVarieties.mockImplementation(own ? varieties : refuse);
    api.varieties.mockImplementation(own ? refuse : varieties);
    api.adminCountries.mockImplementation(() => (own ? Promise.resolve(countries) : refuse()));
    api.countries.mockImplementation(() => (own ? refuse() : Promise.resolve(countries)));
  });

  it("shows a crop's trees, then adds the generic ones", async () => {
    renderPage();
    await screen.findByText("olive_fly");
    expect(shown()).toHaveLength(5);
    await pick("Crop", "Olive");
    expect(shown()).toEqual(["olive_fly", "olive_oil", "olive_green"]);
    await pick("Crop", "All crops (generic)");
    expect(shown()).toEqual(["olive_fly", "olive_oil", "olive_green", "frost"]);
  });

  it("narrows to a variety and keeps the trees for the whole crop", async () => {
    renderPage();
    await screen.findByText("olive_fly");
    await pick("Crop", "Olive › Oil");
    expect(shown()).toEqual(["olive_fly", "olive_oil"]);
  });

  it("combines crop and country", async () => {
    renderPage("/?crop=date_palm");
    await screen.findByText("medjool_heat");
    expect(shown()).toEqual(["medjool_heat"]);
    await pick("Country", "Egypt");
    expect(shown()).toEqual([]);
    const clear = await screen.findByRole("button", { name: "Clear filters" });
    fireEvent.click(clear);
    await waitFor(() => expect(shown()).toHaveLength(5));
  });

  it("names the targets in the row", async () => {
    renderPage("/?crop=date_palm");
    const row = (await screen.findByText("medjool_heat")).closest("tr")!;
    expect(await within(row).findByText("Date palm › Medjool")).toBeTruthy();
    expect(within(row).getByText("Any country")).toBeTruthy();
  });
});
