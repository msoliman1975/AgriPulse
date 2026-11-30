import { useTranslation } from "react-i18next";

import type { FarmMember } from "@/api/farmMembers";
import { Button } from "@/components/Button";
import { displayUser } from "@/lib/userDisplay";
import { useTenantUsers } from "@/queries/users";

interface Props {
  members: FarmMember[];
  canRevoke: boolean;
  onRevoke?: (farmScopeId: string) => void;
}

export function MembersList({ members, canRevoke, onRevoke }: Props): JSX.Element {
  const { t, i18n } = useTranslation("farms");
  // A member is a membership id; the person behind it comes from the tenant's
  // users. Until they load, or for someone no longer listed, the short id.
  const users = useTenantUsers();
  const nameOf = (membership: string): string => {
    const u = (users.data ?? []).find((x) => x.membership_id === membership);
    return u ? displayUser(u, membership, i18n.language) : `${membership.slice(0, 8)}…`;
  };
  const active = members.filter((m) => m.revoked_at === null);
  if (active.length === 0) {
    return <p className="text-sm text-ap-muted">{t("members.empty")}</p>;
  }
  return (
    <ul className="divide-y divide-ap-line">
      {active.map((m) => (
        <li key={m.id} className="flex items-center justify-between py-2 text-sm">
          <span>
            <span className="font-medium text-ap-ink">{nameOf(m.membership_id)}</span>
            <span className="ms-2 text-xs text-ap-muted">{t(`roles.${m.role}`)}</span>
          </span>
          <span className="flex items-center gap-3">
            <time className="text-xs text-ap-muted">
              {new Date(m.granted_at).toLocaleDateString(i18n.language)}
            </time>
            {canRevoke && onRevoke ? (
              <Button variant="ghost" className="text-ap-crit" onClick={() => onRevoke(m.id)}>
                {t("members.revoke")}
              </Button>
            ) : null}
          </span>
        </li>
      ))}
    </ul>
  );
}
