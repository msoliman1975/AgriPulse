"""Async Keycloak admin-API client used by the tenancy module.

Replaces the manual `kcadm.sh` steps in `docs/runbooks/tenant-onboarding.md`
and `tenant-offboarding.md`. Endpoints touched:

  - POST /realms/{realm}/protocol/openid-connect/token  — service-account
                                                           client_credentials
  - GET / POST /admin/realms/{realm}/groups
  - GET / POST / DELETE /admin/realms/{realm}/users
  - PUT  /admin/realms/{realm}/users/{id}/groups/{gid}
  - POST /admin/realms/{realm}/users/{id}/role-mappings/realm
  - PUT  /admin/realms/{realm}/users/{id}/execute-actions-email
  - PUT  /admin/realms/{realm}/users/{id}  (enable=true|false)

Token caching is per-process; on token expiry we refresh once. The TTL
field comes from Keycloak's response — we subtract 30s of slack so we
never present a freshly-expired token.
"""

from __future__ import annotations

import asyncio
import json
import secrets
import time
from dataclasses import dataclass
from typing import Any, Protocol
from uuid import UUID

import httpx

from app.core.logging import get_logger
from app.core.settings import Settings, get_settings
from app.shared.keycloak.errors import (
    KeycloakNotConfiguredError,
    KeycloakRequestError,
)
from app.shared.keycloak.field_identity import MOBILE_CLIENT_ID, synthetic_email

_TOKEN_REFRESH_SLACK_SECONDS: float = 30.0
_GROUP_NAME_PREFIX: str = "tenant-"
_TEMP_PASSWORD_LENGTH: int = 16
# Unambiguous alphabet — no 0/O/1/l/I — so a temp credential read aloud
# or copy-pasted by an admin doesn't get mis-keyed.
_TEMP_PASSWORD_ALPHABET: str = "ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz23456789"


def group_name_for(slug: str) -> str:
    """Return the canonical Keycloak group name for a tenant slug."""
    return f"{_GROUP_NAME_PREFIX}{slug}"


def _generate_temp_password() -> str:
    """A one-time temporary password handed back to the inviting admin
    when no SMTP path is available. Keycloak forces UPDATE_PASSWORD on
    first login (the credential is set ``temporary=True``)."""
    return "".join(secrets.choice(_TEMP_PASSWORD_ALPHABET) for _ in range(_TEMP_PASSWORD_LENGTH))


@dataclass(frozen=True)
class InviteResult:
    """Outcome of provisioning a user's first-login credential.

    ``email_sent`` is True when the SMTP ``execute-actions-email`` went
    out. When it's False (SMTP disabled or the send failed), a one-time
    ``temporary_password`` is minted and returned so the inviting admin
    can hand the credential off out of band — the user is still forced
    to set their own password on first login.
    """

    keycloak_user_id: str
    email_sent: bool
    temporary_password: str | None = None


@dataclass(frozen=True)
class KeycloakUserState:
    """Snapshot of the fields the reconciler (IH-6) keeps in sync with the
    DB: whether the login is enabled and the tenant/platform claims."""

    enabled: bool
    tenant_id: str | None
    tenant_role: str | None
    platform_role: str | None


class KeycloakAdminClient(Protocol):
    """Surface area used by tenancy + iam provisioning paths."""

    async def ensure_group(self, slug: str) -> str: ...

    async def invite_user(
        self,
        *,
        email: str,
        full_name: str | None,
        group_id: str,
        roles: tuple[str, ...] = ("TenantOwner",),
        tenant_id: UUID | str | None = None,
    ) -> InviteResult: ...

    async def enrol_field_user(
        self,
        *,
        phone_e164: str,
        full_name: str | None,
        group_id: str,
        pin: str,
        tenant_id: UUID | str | None = None,
    ) -> str: ...

    async def set_field_pin(self, *, keycloak_user_id: str, pin: str) -> None: ...

    async def clear_login_failures(self, *, keycloak_user_id: str) -> None: ...

    async def verify_field_pin(self, *, username: str, pin: str) -> bool: ...

    async def add_existing_user_to_group(
        self,
        *,
        keycloak_user_id: str,
        group_id: str,
        roles: tuple[str, ...] = (),
        tenant_id: UUID | str | None = None,
    ) -> None: ...

    async def resend_invite(self, *, keycloak_user_id: str) -> InviteResult: ...

    async def get_user_state(self, *, keycloak_user_id: str) -> KeycloakUserState | None: ...

    async def set_tenant_attributes(
        self, *, keycloak_user_id: str, tenant_id: UUID | str, tenant_role: str | None
    ) -> None: ...

    async def set_farm_scopes(
        self, *, keycloak_user_id: str, scopes: list[dict[str, str]]
    ) -> None: ...

    async def disable_users_in_group(self, slug: str) -> int: ...

    async def enable_users_in_group(self, slug: str) -> int: ...

    async def delete_users_and_group(self, slug: str) -> int: ...

    async def disable_user(self, *, keycloak_user_id: str) -> None: ...

    async def enable_user(self, *, keycloak_user_id: str) -> None: ...

    async def delete_user(self, *, keycloak_user_id: str) -> None: ...

    async def logout_user(self, *, keycloak_user_id: str) -> None: ...

    async def invite_platform_admin(
        self,
        *,
        email: str,
        full_name: str | None,
        role: str = "PlatformAdmin",
    ) -> InviteResult: ...

    async def set_platform_role(self, *, keycloak_user_id: str, role: str) -> None: ...

    async def clear_platform_role(self, *, keycloak_user_id: str) -> None: ...

    async def aclose(self) -> None: ...


# ---- No-op fallback --------------------------------------------------------


class NoopKeycloakClient:
    """Wired when `keycloak_provisioning_enabled=False`.

    Every method logs a warning and returns a benign placeholder so the
    rest of the tenancy flow still completes. Operators following the
    runbook fallback continue to provision via `kcadm.sh` by hand; the
    tenancy service marks the tenant as `pending_provision` so it shows
    up in admin UI banners and can be completed via the retry endpoint
    once Keycloak is reachable.
    """

    def __init__(self) -> None:
        self._log = get_logger(__name__)

    async def ensure_group(self, slug: str) -> str:
        self._log.warning("keycloak_noop_ensure_group", slug=slug)
        raise KeycloakNotConfiguredError(
            "Keycloak provisioning disabled — set keycloak_provisioning_enabled=true"
        )

    async def invite_user(
        self,
        *,
        email: str,
        full_name: str | None,
        group_id: str,
        roles: tuple[str, ...] = ("TenantOwner",),
        tenant_id: UUID | str | None = None,
    ) -> InviteResult:
        del email, full_name, group_id, roles, tenant_id
        raise KeycloakNotConfiguredError(
            "Keycloak provisioning disabled — set keycloak_provisioning_enabled=true"
        )

    async def resend_invite(self, *, keycloak_user_id: str) -> InviteResult:
        del keycloak_user_id
        raise KeycloakNotConfiguredError(
            "Keycloak provisioning disabled — set keycloak_provisioning_enabled=true"
        )

    async def get_user_state(self, *, keycloak_user_id: str) -> KeycloakUserState | None:
        # Reconciler treats "unknown" as nothing to do.
        self._log.warning("keycloak_noop_get_user_state", keycloak_user_id=keycloak_user_id)
        return None

    async def set_tenant_attributes(
        self, *, keycloak_user_id: str, tenant_id: UUID | str, tenant_role: str | None
    ) -> None:
        del tenant_id, tenant_role
        self._log.warning("keycloak_noop_set_tenant_attributes", keycloak_user_id=keycloak_user_id)

    async def set_farm_scopes(self, *, keycloak_user_id: str, scopes: list[dict[str, str]]) -> None:
        del scopes
        self._log.warning("keycloak_noop_set_farm_scopes", keycloak_user_id=keycloak_user_id)

    async def enrol_field_user(
        self,
        *,
        phone_e164: str,
        full_name: str | None,
        group_id: str,
        pin: str,
        tenant_id: UUID | str | None = None,
    ) -> str:
        del full_name, group_id, pin, tenant_id
        self._log.warning("keycloak_noop_enrol_field_user")
        return f"noop-{phone_e164}"

    async def set_field_pin(self, *, keycloak_user_id: str, pin: str) -> None:
        del pin
        self._log.warning("keycloak_noop_set_field_pin", keycloak_user_id=keycloak_user_id)

    async def clear_login_failures(self, *, keycloak_user_id: str) -> None:
        self._log.warning("keycloak_noop_clear_login_failures", keycloak_user_id=keycloak_user_id)

    async def verify_field_pin(self, *, username: str, pin: str) -> bool:
        del username, pin
        self._log.warning("keycloak_noop_verify_field_pin")
        return False

    async def add_existing_user_to_group(
        self,
        *,
        keycloak_user_id: str,
        group_id: str,
        roles: tuple[str, ...] = (),
        tenant_id: UUID | str | None = None,
    ) -> None:
        del roles, tenant_id
        self._log.warning(
            "keycloak_noop_add_user_to_group",
            keycloak_user_id=keycloak_user_id,
            group_id=group_id,
        )
        raise KeycloakNotConfiguredError(
            "Keycloak provisioning disabled — set keycloak_provisioning_enabled=true"
        )

    async def disable_users_in_group(self, slug: str) -> int:
        self._log.warning("keycloak_noop_disable", slug=slug)
        return 0

    async def enable_users_in_group(self, slug: str) -> int:
        self._log.warning("keycloak_noop_enable", slug=slug)
        return 0

    async def delete_users_and_group(self, slug: str) -> int:
        self._log.warning("keycloak_noop_delete", slug=slug)
        return 0

    async def disable_user(self, *, keycloak_user_id: str) -> None:
        self._log.warning("keycloak_noop_disable_user", keycloak_user_id=keycloak_user_id)

    async def enable_user(self, *, keycloak_user_id: str) -> None:
        self._log.warning("keycloak_noop_enable_user", keycloak_user_id=keycloak_user_id)

    async def delete_user(self, *, keycloak_user_id: str) -> None:
        self._log.warning("keycloak_noop_delete_user", keycloak_user_id=keycloak_user_id)

    async def logout_user(self, *, keycloak_user_id: str) -> None:
        self._log.warning("keycloak_noop_logout_user", keycloak_user_id=keycloak_user_id)

    async def invite_platform_admin(
        self,
        *,
        email: str,
        full_name: str | None,
        role: str = "PlatformAdmin",
    ) -> InviteResult:
        del full_name
        self._log.warning("keycloak_noop_invite_platform_admin", email=email, role=role)
        raise KeycloakNotConfiguredError(
            "Keycloak provisioning disabled — set keycloak_provisioning_enabled=true"
        )

    async def set_platform_role(self, *, keycloak_user_id: str, role: str) -> None:
        self._log.warning(
            "keycloak_noop_set_platform_role",
            keycloak_user_id=keycloak_user_id,
            role=role,
        )

    async def clear_platform_role(self, *, keycloak_user_id: str) -> None:
        self._log.warning("keycloak_noop_clear_platform_role", keycloak_user_id=keycloak_user_id)

    async def aclose(self) -> None:
        return None


# ---- httpx implementation --------------------------------------------------


class HttpxKeycloakAdminClient:
    """Real client. Requires service-account creds in Settings."""

    def __init__(self, settings: Settings | None = None) -> None:
        self._settings = settings or get_settings()
        if not self._settings.keycloak_admin_client_secret:
            raise KeycloakNotConfiguredError(
                "keycloak_admin_client_secret is empty — provisioning client cannot start"
            )
        self._token_url = (
            f"{self._settings.keycloak_base_url.rstrip('/')}/realms/"
            f"{self._settings.keycloak_realm}/protocol/openid-connect/token"
        )
        self._admin_base = (
            f"{self._settings.keycloak_base_url.rstrip('/')}/admin/realms/"
            f"{self._settings.keycloak_realm}"
        )
        self._http = httpx.AsyncClient(
            timeout=self._settings.keycloak_admin_request_timeout_seconds
        )
        self._token: str | None = None
        self._token_expires_at: float = 0.0
        self._token_lock = asyncio.Lock()
        self._log = get_logger(__name__)

    # ---- token plumbing ----------------------------------------------------

    async def _bearer(self) -> str:
        if self._token is not None and time.monotonic() < self._token_expires_at:
            return self._token
        async with self._token_lock:
            if self._token is not None and time.monotonic() < self._token_expires_at:
                return self._token
            resp = await self._http.post(
                self._token_url,
                data={
                    "grant_type": "client_credentials",
                    "client_id": self._settings.keycloak_admin_client_id,
                    "client_secret": self._settings.keycloak_admin_client_secret,
                },
            )
            if resp.status_code >= 400:
                raise KeycloakRequestError(resp.status_code, resp.text, operation="token")
            payload = resp.json()
            self._token = payload["access_token"]
            ttl = float(payload.get("expires_in", 60))
            self._token_expires_at = time.monotonic() + max(0.0, ttl - _TOKEN_REFRESH_SLACK_SECONDS)
            return self._token

    async def _request(
        self,
        method: str,
        path: str,
        *,
        operation: str,
        json: dict[str, Any] | list[Any] | None = None,
        params: dict[str, str] | None = None,
        expected: tuple[int, ...] = (200, 201, 204, 404),
    ) -> httpx.Response:
        token = await self._bearer()
        url = f"{self._admin_base}{path}"
        resp = await self._http.request(
            method,
            url,
            headers={"Authorization": f"Bearer {token}"},
            json=json,
            params=params,
        )
        if resp.status_code not in expected:
            raise KeycloakRequestError(resp.status_code, resp.text, operation=operation)
        return resp

    # ---- public API --------------------------------------------------------

    async def ensure_group(self, slug: str) -> str:
        name = group_name_for(slug)
        existing = await self._find_group_id(name)
        if existing is not None:
            return existing

        resp = await self._request(
            "POST",
            "/groups",
            operation="create_group",
            json={"name": name, "attributes": {"tenant_slug": [slug]}},
            expected=(201, 409),
        )
        if resp.status_code == 409:
            # Race with a concurrent create — re-read.
            again = await self._find_group_id(name)
            if again is None:
                raise KeycloakRequestError(409, resp.text, operation="create_group")
            return again

        location = resp.headers.get("location") or resp.headers.get("Location")
        if location and "/" in location:
            return location.rsplit("/", 1)[-1]
        # Fallback: search by name.
        again = await self._find_group_id(name)
        if again is None:
            raise KeycloakRequestError(
                201, "no Location header and lookup miss", operation="create_group"
            )
        return again

    async def invite_user(
        self,
        *,
        email: str,
        full_name: str | None,
        group_id: str,
        roles: tuple[str, ...] = ("TenantOwner",),
        tenant_id: UUID | str | None = None,
    ) -> InviteResult:
        # We do NOT pass `groups` in the create body — KC requires the
        # group path, not the id, which makes mistakes easy. Add the user
        # via the explicit users/{id}/groups/{gid} call below.
        first, last = _split_full_name(full_name)
        body: dict[str, Any] = {
            "username": email,
            "email": email,
            "firstName": first,
            "lastName": last,
            "enabled": True,
            "emailVerified": False,
        }
        # Inline tenant_id + tenant_role into the create body so the JWT
        # claims work on first sign-in. We can't PUT them afterwards —
        # Keycloak's PUT /users/{id} treats missing fields as empty and
        # would wipe email/firstName/lastName (mirrors what
        # `invite_platform_admin` does for `platform_role`).
        if tenant_id is not None:
            attributes: dict[str, list[str]] = {"tenant_id": [str(tenant_id)]}
            # A farm-tier invite passes no roles. `tenant_id` still has to be
            # written, or the JWT carries no tenant context and every route
            # 403s on `_ensure_tenant` before RBAC is even consulted. This is
            # the same shape `enrol_field_user` writes for a scout.
            if roles:
                attributes["tenant_role"] = [roles[0]]
            body["attributes"] = attributes

        resp = await self._request(
            "POST", "/users", operation="create_user", json=body, expected=(201, 409)
        )
        if resp.status_code == 409:
            user_id = await self._find_user_id_by_email(email)
            if user_id is None:
                raise KeycloakRequestError(409, resp.text, operation="create_user")
        else:
            location = resp.headers.get("location") or resp.headers.get("Location")
            if not location or "/" not in location:
                # Some KC versions return 201 with no Location for service
                # accounts — fall back to a username search.
                user_id_opt = await self._find_user_id_by_email(email)
                if user_id_opt is None:
                    raise KeycloakRequestError(201, "no Location header", operation="create_user")
                user_id = user_id_opt
            else:
                user_id = location.rsplit("/", 1)[-1]

        await self._request(
            "PUT",
            f"/users/{user_id}/groups/{group_id}",
            operation="add_user_to_group",
            expected=(204,),
        )

        for role in roles:
            await self._assign_realm_role(user_id, role)

        # The user object + group membership + role mapping all exist at
        # this point, which is enough for the tenant to be usable. Issue
        # a first-login credential: email the reset link when SMTP is
        # available, otherwise mint a one-time temporary password that
        # the caller hands off out of band. See `_issue_credential`.
        result = await self._issue_credential(user_id, email=email)
        self._log.info(
            "keycloak_invite_user",
            email=email,
            user_id=user_id,
            group_id=group_id,
            email_sent=result.email_sent,
        )
        return result

    async def enrol_field_user(
        self,
        *,
        phone_e164: str,
        full_name: str | None,
        group_id: str,
        pin: str,
        tenant_id: UUID | str | None = None,
    ) -> str:
        """Provision a field worker who signs in with a phone and a PIN.

        Differs from ``invite_user`` in three ways, each because the person on
        the other end has no email address and may not read well:

        * the **username is the phone number**, not an address;
        * the email is synthetic and ``emailVerified`` stays false, so nothing
          ever tries to deliver to it;
        * the credential is set with ``temporary=False``. The normal invite path
          issues a temporary password, which forces Keycloak's UPDATE_PASSWORD
          browser form on first sign-in — a form this persona cannot complete on
          a phone in a field. Changing the PIN is offered inside the app instead.

        Returns the Keycloak user id. The PIN is the caller's to show once and
        then forget; it is never stored anywhere readable.
        """
        first, last = _split_full_name(full_name)
        body: dict[str, Any] = {
            "username": phone_e164,
            "email": synthetic_email(phone_e164),
            "firstName": first,
            "lastName": last,
            "enabled": True,
            "emailVerified": False,
        }
        if tenant_id is not None:
            # Same reason as invite_user: inline the claim, because a later PUT
            # treats missing fields as empty and wipes what we just set.
            body["attributes"] = {"tenant_id": [str(tenant_id)]}

        resp = await self._request(
            "POST", "/users", operation="create_field_user", json=body, expected=(201, 409)
        )
        if resp.status_code == 409:
            # Already provisioned — re-enrolling is a PIN reset, not a second
            # person. Looked up by username rather than email, because the
            # phone is the identity and the synthetic domain could change.
            existing = await self._find_user_id_by_username(phone_e164)
            if existing is None:
                raise KeycloakRequestError(409, resp.text, operation="create_field_user")
            user_id = existing
            await self._reclaim_field_user(keycloak_user_id=user_id, tenant_id=tenant_id)
        else:
            location = resp.headers.get("location") or resp.headers.get("Location")
            if location and "/" in location:
                user_id = location.rsplit("/", 1)[-1]
            else:
                found = await self._find_user_id_by_username(phone_e164)
                if found is None:
                    raise KeycloakRequestError(
                        201, "no Location header", operation="create_field_user"
                    )
                user_id = found

        await self._request(
            "PUT",
            f"/users/{user_id}/groups/{group_id}",
            operation="add_field_user_to_group",
            expected=(204,),
        )
        await self.set_field_pin(keycloak_user_id=user_id, pin=pin)
        self._log.info("keycloak_enrol_field_user", user_id=user_id)
        return user_id

    async def set_field_pin(self, *, keycloak_user_id: str, pin: str) -> None:
        """Set a non-temporary PIN — see ``enrol_field_user`` for why."""
        await self._request(
            "PUT",
            f"/users/{keycloak_user_id}/reset-password",
            operation="set_field_pin",
            json={"type": "password", "value": pin, "temporary": False},
            expected=(204,),
        )

    async def clear_login_failures(self, *, keycloak_user_id: str) -> None:
        """Lift a brute-force lockout. 404 is success: nothing to clear."""
        await self._request(
            "DELETE",
            f"/attack-detection/brute-force/users/{keycloak_user_id}",
            operation="clear_login_failures",
            expected=(204, 404),
        )

    async def verify_field_pin(self, *, username: str, pin: str) -> bool:
        """True when this PIN signs this person in.

        Goes through the same door as the app rather than comparing anything
        here, so a wrong PIN counts towards the lockout. A locked account also
        answers False. The tokens are discarded, and the caller ends the
        session this opens.
        """
        resp = await self._http.post(
            self._token_url,
            data={
                "grant_type": "password",
                "client_id": MOBILE_CLIENT_ID,
                "username": username,
                "password": pin,
            },
        )
        if resp.status_code == 200:
            return True
        if resp.status_code in (400, 401):
            return False
        raise KeycloakRequestError(resp.status_code, resp.text, operation="verify_field_pin")

    async def _reclaim_field_user(
        self, *, keycloak_user_id: str, tenant_id: UUID | str | None
    ) -> None:
        """Make an existing account usable by this enrolment.

        The account may be disabled, or may name a tenant its owner has left.
        GET then PUT the whole representation, because a PUT treats missing
        fields as empty (see ``_set_tenant_attributes``).
        """
        resp = await self._request(
            "GET",
            f"/users/{keycloak_user_id}",
            operation="reclaim_field_user_get",
            expected=(200,),
        )
        user = resp.json()
        user["enabled"] = True
        if tenant_id is not None:
            attributes = dict(user.get("attributes") or {})
            attributes["tenant_id"] = [str(tenant_id)]
            attributes.pop("tenant_role", None)
            user["attributes"] = attributes
        await self._request(
            "PUT",
            f"/users/{keycloak_user_id}",
            operation="reclaim_field_user_put",
            json=user,
            expected=(204,),
        )

    async def _find_user_id_by_username(self, username: str) -> str | None:
        resp = await self._request(
            "GET",
            "/users",
            operation="find_user_by_username",
            params={"username": username, "exact": "true"},
            expected=(200,),
        )
        rows = resp.json()
        return str(rows[0]["id"]) if rows else None

    async def add_existing_user_to_group(
        self,
        *,
        keycloak_user_id: str,
        group_id: str,
        roles: tuple[str, ...] = (),
        tenant_id: UUID | str | None = None,
    ) -> None:
        # PUT is idempotent in Keycloak — re-adding a user already in
        # the group is a no-op 204.
        await self._request(
            "PUT",
            f"/users/{keycloak_user_id}/groups/{group_id}",
            operation="add_existing_user_to_group",
            expected=(204,),
        )
        for role in roles:
            await self._assign_realm_role(keycloak_user_id, role)
        # See invite_user above for why we set tenant_id/tenant_role here,
        # and why tenant_id is written even for a role-less (farm-tier) add.
        if tenant_id is not None:
            await self._set_tenant_attributes(
                keycloak_user_id=keycloak_user_id,
                tenant_id=tenant_id,
                tenant_role=roles[0] if roles else None,
            )
        self._log.info(
            "keycloak_add_existing_user_to_group",
            user_id=keycloak_user_id,
            group_id=group_id,
            roles=list(roles),
        )

    async def resend_invite(self, *, keycloak_user_id: str) -> InviteResult:
        """Re-issue a first-login credential for an already-provisioned
        Keycloak user. Used by the `:resend-invite` endpoint when the
        original welcome email never arrived. Same email-or-temp-password
        policy as the initial invite."""
        result = await self._issue_credential(keycloak_user_id, email=None)
        self._log.info(
            "keycloak_resend_invite",
            user_id=keycloak_user_id,
            email_sent=result.email_sent,
        )
        return result

    async def get_user_state(self, *, keycloak_user_id: str) -> KeycloakUserState | None:
        resp = await self._request(
            "GET",
            f"/users/{keycloak_user_id}",
            operation="get_user_state",
            expected=(200, 404),
        )
        if resp.status_code == 404:
            return None
        user = resp.json()
        attrs = user.get("attributes") or {}

        def _first(key: str) -> str | None:
            values = attrs.get(key)
            return values[0] if values else None

        return KeycloakUserState(
            enabled=bool(user.get("enabled", False)),
            tenant_id=_first("tenant_id"),
            tenant_role=_first("tenant_role"),
            platform_role=_first("platform_role"),
        )

    async def set_tenant_attributes(
        self, *, keycloak_user_id: str, tenant_id: UUID | str, tenant_role: str | None
    ) -> None:
        await self._set_tenant_attributes(
            keycloak_user_id=keycloak_user_id,
            tenant_id=tenant_id,
            tenant_role=tenant_role,
        )

    async def disable_users_in_group(self, slug: str) -> int:
        return await self._toggle_users_in_group(slug, enabled=False)

    async def enable_users_in_group(self, slug: str) -> int:
        return await self._toggle_users_in_group(slug, enabled=True)

    async def delete_users_and_group(self, slug: str) -> int:
        name = group_name_for(slug)
        group_id = await self._find_group_id(name)
        if group_id is None:
            return 0
        users = await self._members(group_id)
        for user in users:
            await self._request(
                "DELETE",
                f"/users/{user['id']}",
                operation="delete_user",
                expected=(204, 404),
            )
        await self._request(
            "DELETE",
            f"/groups/{group_id}",
            operation="delete_group",
            expected=(204, 404),
        )
        self._log.info(
            "keycloak_delete_users_and_group",
            slug=slug,
            group_id=group_id,
            user_count=len(users),
        )
        return len(users)

    async def disable_user(self, *, keycloak_user_id: str) -> None:
        await self._request(
            "PUT",
            f"/users/{keycloak_user_id}",
            operation="disable_user",
            json={"enabled": False},
            expected=(204,),
        )

    async def enable_user(self, *, keycloak_user_id: str) -> None:
        await self._request(
            "PUT",
            f"/users/{keycloak_user_id}",
            operation="enable_user",
            json={"enabled": True},
            expected=(204,),
        )

    async def delete_user(self, *, keycloak_user_id: str) -> None:
        await self._request(
            "DELETE",
            f"/users/{keycloak_user_id}",
            operation="delete_user",
            expected=(204, 404),
        )

    async def logout_user(self, *, keycloak_user_id: str) -> None:
        """End every session this user holds, including offline ones.

        Disabling an account stops the *next* refresh; it does not invalidate a
        refresh token already on a handset until that token is used. A field
        session is issued with `offline_access` and lives for months, so when
        access is withdrawn the sessions have to be killed explicitly rather
        than left to expire.

        404 is success: no user means no session.
        """
        await self._request(
            "POST",
            f"/users/{keycloak_user_id}/logout",
            operation="logout_user",
            expected=(204, 404),
        )

    async def invite_platform_admin(
        self,
        *,
        email: str,
        full_name: str | None,
        role: str = "PlatformAdmin",
    ) -> InviteResult:
        """Create (or find) a Keycloak user with no tenant group + set
        the `platform_role` user attribute. Mirrors what
        `dev_promote_platform_admin.py` does so the JWT carries the
        platform_role claim on next sign-in.

        The user is also assigned the matching realm role + emailed a
        password-reset link, same as the tenant-side invite path.
        Failures during the password-reset email are logged-and-continued
        (matches the existing posture)."""
        first, last = _split_full_name(full_name)
        body = {
            "username": email,
            "email": email,
            "firstName": first,
            "lastName": last,
            "enabled": True,
            "emailVerified": False,
            "attributes": {"platform_role": [role]},
        }
        resp = await self._request(
            "POST", "/users", operation="create_platform_user", json=body, expected=(201, 409)
        )
        if resp.status_code == 409:
            user_id = await self._find_user_id_by_email(email)
            if user_id is None:
                raise KeycloakRequestError(409, resp.text, operation="create_platform_user")
            # User already exists — just set the attribute.
            await self.set_platform_role(keycloak_user_id=user_id, role=role)
        else:
            location = resp.headers.get("location") or resp.headers.get("Location")
            if not location or "/" not in location:
                user_id_opt = await self._find_user_id_by_email(email)
                if user_id_opt is None:
                    raise KeycloakRequestError(
                        201, "no Location header", operation="create_platform_user"
                    )
                user_id = user_id_opt
            else:
                user_id = location.rsplit("/", 1)[-1]

        # Realm role mapping — matches the convention from
        # `dev_bootstrap.py` that platform_role JWT claim is sourced
        # from the user attribute, not from the realm role. The realm
        # role is here for parity with TenantOwner and for any code
        # path that gates on the role itself.
        await self._assign_realm_role(user_id, role)

        return await self._issue_credential(user_id, email=email)

    async def set_platform_role(self, *, keycloak_user_id: str, role: str) -> None:
        """Set the `platform_role` user attribute. Idempotent — if
        the attribute already has this value, no observable change."""
        await self._request(
            "PUT",
            f"/users/{keycloak_user_id}",
            operation="set_platform_role",
            json={"attributes": {"platform_role": [role]}},
            expected=(204,),
        )

    async def _set_tenant_attributes(
        self,
        *,
        keycloak_user_id: str,
        tenant_id: UUID | str,
        tenant_role: str | None,
    ) -> None:
        """Set tenant_id + tenant_role user attributes on an existing
        Keycloak user.

        These become JWT claims via the per-client protocol mappers in
        `agripulse-api` (`tenant_id-mapper`, `tenant_role-mapper`). The
        backend auth middleware reads `tenant_role` directly for RBAC,
        so a user without these attributes has no tenant context
        regardless of their `public.tenant_role_assignments` row.

        Implementation note: Keycloak's PUT /users/{id} treats missing
        top-level fields (email/firstName/lastName) as "set to empty",
        so a naive `PUT {"attributes": {...}}` would wipe them. We GET
        first, merge the attributes additively, then PUT the full
        representation. `invite_user` avoids this round-trip by
        inlining attributes into the initial POST body — this helper is
        for the `add_existing_user_to_group` path.
        """
        resp = await self._request(
            "GET",
            f"/users/{keycloak_user_id}",
            operation="set_tenant_attributes_get",
            expected=(200,),
        )
        user = resp.json()
        attrs = dict(user.get("attributes") or {})
        attrs["tenant_id"] = [str(tenant_id)]
        if tenant_role is None:
            # A member moved to the farm tier. The attribute has to go, not
            # be set empty: the `tenant_role-mapper` would still emit a claim
            # and `_safe_enum` would drop it, which happens to be harmless
            # today but hides the real state from anyone reading Keycloak.
            # The realm role mapping is left alone on purpose — nothing in
            # the resolver reads realm roles, only this attribute.
            attrs.pop("tenant_role", None)
        else:
            attrs["tenant_role"] = [tenant_role]
        user["attributes"] = attrs
        await self._request(
            "PUT",
            f"/users/{keycloak_user_id}",
            operation="set_tenant_attributes",
            json=user,
            expected=(204,),
        )

    async def set_farm_scopes(self, *, keycloak_user_id: str, scopes: list[dict[str, str]]) -> None:
        """Project a user's full active farm scopes into the `farm_scopes`
        Keycloak user attribute so they surface in the JWT (via the
        `farm_scopes-mapper`) and the auth middleware grants farm-scoped
        capabilities.

        `scopes` is the FULL current set for the user — an empty list clears
        the attribute. Each scope is stored as a compact JSON object string;
        the multivalued mapper emits them as a JSON array of strings, which
        the middleware parses back into objects. Same GET-merge-PUT dance as
        `_set_tenant_attributes` so we don't blank the user's other fields.
        """
        resp = await self._request(
            "GET",
            f"/users/{keycloak_user_id}",
            operation="set_farm_scopes_get",
            expected=(200,),
        )
        user = resp.json()
        attrs = dict(user.get("attributes") or {})
        attrs["farm_scopes"] = [
            json.dumps(
                {"farm_id": str(s["farm_id"]), "role": s["role"]},
                separators=(",", ":"),
            )
            for s in scopes
        ]
        user["attributes"] = attrs
        await self._request(
            "PUT",
            f"/users/{keycloak_user_id}",
            operation="set_farm_scopes",
            json=user,
            expected=(204,),
        )

    async def clear_platform_role(self, *, keycloak_user_id: str) -> None:
        """Remove the `platform_role` user attribute. The user account
        stays — they may still be a tenant user."""
        await self._request(
            "PUT",
            f"/users/{keycloak_user_id}",
            operation="clear_platform_role",
            json={"attributes": {"platform_role": []}},
            expected=(204,),
        )

    async def aclose(self) -> None:
        await self._http.aclose()

    # ---- helpers -----------------------------------------------------------

    async def _find_group_id(self, name: str) -> str | None:
        resp = await self._request(
            "GET",
            "/groups",
            operation="search_groups",
            params={"search": name, "exact": "true"},
            expected=(200,),
        )
        for entry in resp.json():
            if entry.get("name") == name:
                return entry["id"]
        return None

    async def _find_user_id_by_email(self, email: str) -> str | None:
        resp = await self._request(
            "GET",
            "/users",
            operation="search_users",
            params={"email": email, "exact": "true"},
            expected=(200,),
        )
        rows = resp.json()
        if not rows:
            return None
        return rows[0]["id"]

    async def _members(self, group_id: str) -> list[dict[str, Any]]:
        resp = await self._request(
            "GET",
            f"/groups/{group_id}/members",
            operation="list_group_members",
            params={"max": "500"},
            expected=(200,),
        )
        return list(resp.json())

    async def _toggle_users_in_group(self, slug: str, *, enabled: bool) -> int:
        name = group_name_for(slug)
        group_id = await self._find_group_id(name)
        if group_id is None:
            return 0
        users = await self._members(group_id)
        for user in users:
            await self._request(
                "PUT",
                f"/users/{user['id']}",
                operation="set_user_enabled",
                json={"enabled": enabled},
                expected=(204,),
            )
        return len(users)

    async def _assign_realm_role(self, user_id: str, role_name: str) -> None:
        # Look up the role's representation (id required by the mapping API).
        # IH-4: the application roles (PlatformAdmin, TenantOwner, …) are
        # seeded into the realm by import + the promote job's
        # ensure-roles step, so a missing role here is a real error — a
        # typo or an un-promoted realm — not something to paper over by
        # silently creating a new role (which used to mask typos).
        resp = await self._request(
            "GET",
            f"/roles/{role_name}",
            operation="lookup_role",
            expected=(200, 404),
        )
        if resp.status_code == 404:
            raise KeycloakRequestError(
                404,
                f"realm role {role_name!r} does not exist — seed it via the realm "
                "import + promote ensure-roles step before assigning it",
                operation="lookup_role",
            )
        role = resp.json()
        await self._request(
            "POST",
            f"/users/{user_id}/role-mappings/realm",
            operation="assign_realm_role",
            json=[{"id": role["id"], "name": role["name"]}],
            expected=(204,),
        )

    async def _issue_credential(self, user_id: str, *, email: str | None) -> InviteResult:
        """Issue a first-login credential: email the UPDATE_PASSWORD link
        when SMTP is enabled, otherwise (or on a send failure) mint a
        one-time temporary password and return it.

        This is the single SMTP-failure-tolerant path used by
        ``invite_user``, ``invite_platform_admin``, and ``resend_invite``
        so onboarding never hard-depends on a working mail server.
        """
        email_sent = False
        if self._settings.keycloak_smtp_enabled:
            try:
                await self._send_password_reset(user_id)
                email_sent = True
            except KeycloakRequestError as exc:
                self._log.warning(
                    "keycloak_password_reset_email_failed",
                    user_id=user_id,
                    email=email,
                    error=str(exc),
                )
        temporary_password = None
        if not email_sent:
            temporary_password = await self._set_temporary_password(user_id)
        return InviteResult(
            keycloak_user_id=user_id,
            email_sent=email_sent,
            temporary_password=temporary_password,
        )

    async def _set_temporary_password(self, user_id: str) -> str:
        """Set a one-time temporary password on the user (forces
        UPDATE_PASSWORD on first login) and return the plaintext once."""
        password = _generate_temp_password()
        await self._request(
            "PUT",
            f"/users/{user_id}/reset-password",
            operation="set_temporary_password",
            json={"type": "password", "value": password, "temporary": True},
            expected=(204,),
        )
        return password

    async def _send_password_reset(self, user_id: str) -> None:
        params: dict[str, str] = {}
        redirect = self._settings.keycloak_invite_redirect_url
        if redirect:
            # Keycloak drops `redirect_uri` unless it is a registered
            # redirect of the client the action token is minted for, and
            # the default client is `account`. Send both, or the user
            # ends on the Keycloak account console after setting the
            # password instead of back in the app.
            params["redirect_uri"] = redirect
            client_id = self._settings.keycloak_invite_client_id
            if client_id:
                params["client_id"] = client_id
        await self._request(
            "PUT",
            f"/users/{user_id}/execute-actions-email",
            operation="execute_actions_email",
            json=["UPDATE_PASSWORD"],
            params=params or None,
            expected=(204,),
        )


# ---- Module-level singleton + injection point ----------------------------

_default: KeycloakAdminClient | None = None


def get_keycloak_client() -> KeycloakAdminClient:
    """Return the process-wide Keycloak client, creating it on first call.

    When `keycloak_provisioning_enabled=False` (default), returns a
    `NoopKeycloakClient`. Tests typically override via `set_keycloak_client`.
    """
    global _default
    if _default is not None:
        return _default
    settings = get_settings()
    if not settings.keycloak_provisioning_enabled:
        _default = NoopKeycloakClient()
    else:
        _default = HttpxKeycloakAdminClient(settings)
    return _default


def set_keycloak_client(client: KeycloakAdminClient | None) -> None:
    """Test hook — install or clear the singleton client."""
    global _default
    _default = client


_DEPLOYED_ENVS: frozenset[str] = frozenset({"staging", "production"})


def provisioning_config_problems(settings: Settings) -> list[str]:
    """Return machine-readable problem codes when a *deployed* environment
    isn't actually wired to provision into Keycloak (IH-3).

    Empty list = healthy (or a dev/test env where the Noop client is an
    acceptable default). Surfaced loudly at startup so a misconfigured
    cluster — where every tenant/user create silently lands in
    ``pending_provision`` and nothing reaches Keycloak — is obvious
    instead of looking healthy.
    """
    if settings.app_env not in _DEPLOYED_ENVS:
        return []
    problems: list[str] = []
    if not settings.keycloak_provisioning_enabled:
        problems.append("provisioning_disabled")
    elif not settings.keycloak_admin_client_secret:
        problems.append("admin_client_secret_missing")
    return problems


def _split_full_name(full_name: str | None) -> tuple[str, str]:
    """Split a display name into the first/last Keycloak insists on having.

    Neither half may come back empty. The realm has VERIFY_PROFILE enabled and
    the default user profile marks both required, so an incomplete profile
    makes Keycloak reject a **direct grant** with "Account is not fully set
    up" — not at enrolment, not in any log, but on the scout's phone, worded
    as though the credential were wrong.

    Single-word names are ordinary here ("Majed"), so the one token stands for
    both halves rather than leaving a hole that only shows up at sign-in.
    """
    if not full_name or not full_name.strip():
        return "", ""
    parts = full_name.strip().split(maxsplit=1)
    if len(parts) == 1:
        return parts[0], parts[0]
    return parts[0], parts[1]
