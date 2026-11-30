import { render, screen } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";

import type { FarmMember } from "@/api/farmMembers";
import { setupTestI18n } from "@/i18n/testing";

import { MembersList } from "./MembersList";

vi.mock("@/queries/users", () => ({
  useTenantUsers: () => ({
    data: [
      {
        membership_id: "c3863c09-3a4f-49f4-adb9-f30374a3dea3",
        full_name: "Karim Mansour",
        full_name_ar: "كريم منصور",
        identity_kind: "email",
        email: "karim@example.com",
        phone: null,
      },
    ],
  }),
}));

const member = (id: string, membership: string): FarmMember => ({
  id,
  membership_id: membership,
  farm_id: "farm-1",
  role: "FarmManager",
  granted_at: "2026-11-19T07:51:53Z",
  revoked_at: null,
});

describe("MembersList", () => {
  beforeEach(async () => {
    await setupTestI18n("ar");
  });

  it("names each member instead of printing a membership id", () => {
    render(
      <MembersList
        members={[member("m1", "c3863c09-3a4f-49f4-adb9-f30374a3dea3")]}
        canRevoke={false}
      />,
    );
    expect(screen.getByText("كريم منصور")).toBeInTheDocument();
    expect(screen.queryByText("c3863c09…")).not.toBeInTheDocument();
  });

  it("falls back to the short id for someone not in the user list", () => {
    render(
      <MembersList
        members={[member("m2", "deadbeef-0000-0000-0000-000000000000")]}
        canRevoke={false}
      />,
    );
    expect(screen.getByText("deadbeef…")).toBeInTheDocument();
  });
});
