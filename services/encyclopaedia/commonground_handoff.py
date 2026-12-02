"""Authenticated CommonGround read adapter for the read-only Snowflake bridge.

A production adapter must implement the repository protocol with a user-scoped
Supabase client/JWT. Never implement these reads with a service-role client in
a browser or trust identity/role/version fields submitted by the browser.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Mapping, Protocol

from services.encyclopaedia.snowflake_encyclopaedia_bridge import (
    ContributionEnvelope,
    ReadOnlySnowflakeBridge,
    make_versioned_contribution_envelope,
)


class CommonGroundReadRepository(Protocol):
    """Minimal user-scoped read contract; implementations must enforce RLS."""

    def get_active_profile(self, actor_id: str) -> Mapping[str, Any] | None: ...
    def get_contribution(self, contribution_id: str) -> Mapping[str, Any] | None: ...
    def get_contribution_version(
        self, contribution_id: str, version_number: int
    ) -> Mapping[str, Any] | None: ...


@dataclass(frozen=True)
class HandoffResult:
    envelope: ContributionEnvelope
    bridge_receipt: Mapping[str, Any]


class CommonGroundSnowflakeHandoff:
    """Read exact current CommonGround version and validate it at the bridge."""

    def __init__(
        self,
        repository: CommonGroundReadRepository,
        bridge: ReadOnlySnowflakeBridge,
    ) -> None:
        self._repository = repository
        self._bridge = bridge

    def handoff(
        self, *, authenticated_actor_id: str, contribution_id: str
    ) -> HandoffResult:
        if not authenticated_actor_id or not contribution_id:
            raise ValueError("authenticated actor and contribution IDs are required")

        # These records must be read under the caller's verified JWT/RLS context.
        profile = self._repository.get_active_profile(authenticated_actor_id)
        if not profile or profile.get("user_id") != authenticated_actor_id:
            raise PermissionError("active authenticated CommonGround profile required")
        if profile.get("status") != "active":
            raise PermissionError("CommonGround profile is not active")

        contribution = self._repository.get_contribution(contribution_id)
        if not contribution or contribution.get("contribution_id") != contribution_id:
            raise LookupError("CommonGround contribution not found")
        current_version = contribution.get("current_version")
        if not isinstance(current_version, int) or current_version < 1:
            raise ValueError("CommonGround current version is invalid")

        version = self._repository.get_contribution_version(
            contribution_id, current_version
        )
        if not version:
            raise LookupError("exact current CommonGround version not found")
        if version.get("contribution_id") != contribution_id:
            raise ValueError("version row belongs to a different contribution")
        if version.get("version_number") != current_version:
            raise ValueError("version row is stale; refusing handoff")

        envelope = make_versioned_contribution_envelope(
            contribution_id=contribution_id,
            contributor_id=str(version.get("contributor_id") or ""),
            current_version=current_version,
            version_number=version["version_number"],
            content=str(version.get("content") or ""),
            content_sha256=str(version.get("content_sha256") or ""),
            c4po_brief_json=str(version.get("c4po_brief_json") or ""),
            c4po_brief_sha256=str(version.get("c4po_brief_sha256") or ""),
            authenticated_actor_id=authenticated_actor_id,
            actor_role=str(profile.get("role") or ""),
            profile_active=True,
            contribution_status=str(contribution.get("status") or ""),
        )
        receipt = self._bridge.validate_contribution_handoff(envelope)
        return HandoffResult(envelope=envelope, bridge_receipt=receipt)
