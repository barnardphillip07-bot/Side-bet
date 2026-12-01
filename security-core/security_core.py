"""
DingoOS Security Core — defensive-only reference prototype.

This module validates structured events and returns policy decisions. It does
not connect to networks, scan targets, execute commands, change firewall rules,
block identities, or redirect live sessions.

The DingoOS equation adapter is deliberately non-authoritative. Conventional
access-control policy determines every security action. Research signals may
help order a human analyst's queue only after their input semantics are defined.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from enum import Enum
import hashlib
import json
import re
from typing import Any, Mapping, Sequence


class EventType(str, Enum):
    AUTH_SUCCESS = "AUTH_SUCCESS"
    AUTH_FAILURE = "AUTH_FAILURE"
    UNAUTHORIZED_ACCESS = "UNAUTHORIZED_ACCESS"
    HONEYTOKEN_TOUCH = "HONEYTOKEN_TOUCH"
    PRIVILEGE_ESCALATION = "PRIVILEGE_ESCALATION"
    SUSPICIOUS_EGRESS = "SUSPICIOUS_EGRESS"
    UNKNOWN_DEVICE = "UNKNOWN_DEVICE"


class Severity(str, Enum):
    INFO = "INFO"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


EVENT_ID = re.compile(r"^[A-Za-z0-9_.:-]{8,80}$")
ASSET_ID = re.compile(r"^[A-Za-z0-9_.:-]{1,80}$")
ROLE_ID = re.compile(r"^[A-Za-z0-9_.:-]{1,64}$")


def _utc_timestamp(value: str) -> str:
    if not isinstance(value, str):
        raise TypeError("occurred_at must be an ISO-8601 string.")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError("occurred_at must be a valid ISO-8601 timestamp.") from exc
    if parsed.tzinfo is None:
        raise ValueError("occurred_at must include a timezone.")
    return parsed.astimezone(timezone.utc).isoformat()


@dataclass(frozen=True)
class SecurityEvent:
    event_id: str
    occurred_at: str
    event_type: EventType
    target_asset: str
    principal_role: str = "unknown"
    authenticated: bool = False
    mfa_verified: bool = False
    device_attested: bool = False

    def __post_init__(self) -> None:
        if not isinstance(self.event_id, str) or not EVENT_ID.fullmatch(self.event_id):
            raise ValueError("event_id must be an opaque pseudonymous identifier.")
        if not isinstance(self.target_asset, str) or not ASSET_ID.fullmatch(self.target_asset):
            raise ValueError("target_asset must be a valid asset identifier.")
        if not isinstance(self.principal_role, str) or not ROLE_ID.fullmatch(self.principal_role):
            raise ValueError("principal_role must be a valid role token.")
        object.__setattr__(self, "occurred_at", _utc_timestamp(self.occurred_at))
        if not isinstance(self.event_type, EventType):
            try:
                object.__setattr__(self, "event_type", EventType(self.event_type))
            except ValueError as exc:
                raise ValueError("Unsupported security event type.") from exc
        for field_name in ("authenticated", "mfa_verified", "device_attested"):
            if not isinstance(getattr(self, field_name), bool):
                raise TypeError(field_name + " must be boolean.")

    @classmethod
    def from_mapping(cls, raw: Mapping[str, Any]) -> "SecurityEvent":
        if not isinstance(raw, Mapping):
            raise TypeError("Security event must be a mapping.")
        allowed = {
            "event_id", "occurred_at", "event_type", "target_asset",
            "principal_role", "authenticated", "mfa_verified", "device_attested"
        }
        unknown = set(raw) - allowed
        if unknown:
            raise ValueError("Security event contains disallowed fields: " + ", ".join(sorted(unknown)))
        required = {"event_id", "occurred_at", "event_type", "target_asset"}
        missing = required - set(raw)
        if missing:
            raise ValueError("Security event is missing fields: " + ", ".join(sorted(missing)))
        return cls(**dict(raw))


@dataclass(frozen=True)
class AssetPolicy:
    asset_id: str
    allowed_roles: frozenset[str]
    require_mfa: bool = True
    require_device_attestation: bool = True
    critical_asset: bool = False

    def __post_init__(self) -> None:
        if not ASSET_ID.fullmatch(self.asset_id):
            raise ValueError("Invalid asset_id.")
        roles = frozenset(self.allowed_roles)
        if not roles or any(not isinstance(role, str) or not ROLE_ID.fullmatch(role) for role in roles):
            raise ValueError("At least one valid allowed role is required.")
        object.__setattr__(self, "allowed_roles", roles)
        for name in ("require_mfa", "require_device_attestation", "critical_asset"):
            if not isinstance(getattr(self, name), bool):
                raise TypeError(name + " must be boolean.")


@dataclass(frozen=True)
class DecoyEngagementPolicy:
    enabled: bool = False
    exercise_authorized: bool = False
    network_segment_verified: bool = False
    outbound_egress_blocked: bool = False
    decoy_id: str | None = None

    @property
    def safe_to_recommend(self) -> bool:
        return bool(
            self.enabled
            and self.exercise_authorized
            and self.network_segment_verified
            and self.outbound_egress_blocked
            and isinstance(self.decoy_id, str)
            and ASSET_ID.fullmatch(self.decoy_id)
        )


@dataclass(frozen=True)
class SecurityDecision:
    event_id: str
    action: str
    severity: Severity
    reason_codes: tuple[str, ...]
    engagement_route: str
    decoy_id: str | None
    human_review_required: bool
    enforcement_executed: bool = False
    authority: str = "DETERMINISTIC_POLICY"


class HashChainedAuditLedger:
    """
    In-memory demonstration ledger. Hash chaining detects accidental or
    unsophisticated modification while the process state is trusted; it is
    not durable, signed or immutable storage.
    """
    GENESIS = "0" * 64

    def __init__(self) -> None:
        self._entries: list[dict[str, Any]] = []
        self._event_ids: set[str] = set()

    @staticmethod
    def _canonical(value: Any) -> bytes:
        return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode("utf-8")

    def append(self, event: SecurityEvent, decision: SecurityDecision) -> dict[str, Any]:
        if event.event_id in self._event_ids:
            raise ValueError("Duplicate event_id; replay or duplicate processing detected.")
        previous_hash = self._entries[-1]["entry_hash"] if self._entries else self.GENESIS
        record = {
            "event": {
                "event_id": event.event_id,
                "occurred_at": event.occurred_at,
                "event_type": event.event_type.value,
                "target_asset": event.target_asset,
                "principal_role": event.principal_role,
                "authenticated": event.authenticated,
                "mfa_verified": event.mfa_verified,
                "device_attested": event.device_attested
            },
            "decision": {
                "action": decision.action,
                "severity": decision.severity.value,
                "reason_codes": list(decision.reason_codes),
                "engagement_route": decision.engagement_route,
                "decoy_id": decision.decoy_id,
                "human_review_required": decision.human_review_required,
                "enforcement_executed": False
            },
            "previous_hash": previous_hash
        }
        entry_hash = hashlib.sha256(self._canonical(record)).hexdigest()
        entry = {"record": record, "entry_hash": entry_hash}
        self._entries.append(entry)
        self._event_ids.add(event.event_id)
        return json.loads(json.dumps(entry))

    @property
    def entries(self) -> tuple[dict[str, Any], ...]:
        return tuple(json.loads(json.dumps(entry)) for entry in self._entries)

    def verify(self) -> bool:
        previous_hash = self.GENESIS
        seen: set[str] = set()
        for entry in self._entries:
            record = entry.get("record")
            if not isinstance(record, dict) or record.get("previous_hash") != previous_hash:
                return False
            event_id = record.get("event", {}).get("event_id")
            if not isinstance(event_id, str) or event_id in seen:
                return False
            expected = hashlib.sha256(self._canonical(record)).hexdigest()
            if entry.get("entry_hash") != expected:
                return False
            previous_hash = expected
            seen.add(event_id)
        return True


class DingoOSSecurityCore:
    """
    Deterministic policy engine and analyst decision support.
    Unknown assets, roles and malformed requests fail closed.
    """
    def __init__(
        self,
        asset_policies: Sequence[AssetPolicy],
        decoy_policy: DecoyEngagementPolicy | None = None,
        ledger: HashChainedAuditLedger | None = None
    ) -> None:
        policies = tuple(asset_policies)
        self._policies = {policy.asset_id: policy for policy in policies}
        if len(self._policies) != len(policies):
            raise ValueError("Duplicate asset policies are not permitted.")
        self.decoy_policy = decoy_policy or DecoyEngagementPolicy()
        self.ledger = ledger or HashChainedAuditLedger()

    def _decoy_route(self, event: SecurityEvent) -> tuple[str, str | None]:
        eligible = event.event_type in {
            EventType.UNAUTHORIZED_ACCESS,
            EventType.HONEYTOKEN_TOUCH,
            EventType.PRIVILEGE_ESCALATION,
            EventType.SUSPICIOUS_EGRESS
        }
        if eligible and self.decoy_policy.safe_to_recommend:
            return "ISOLATED_DECOY_RECOMMENDATION_ONLY", self.decoy_policy.decoy_id
        return "NO_DECOY_REDIRECT", None

    def evaluate(self, event: SecurityEvent) -> SecurityDecision:
        if not isinstance(event, SecurityEvent):
            raise TypeError("evaluate requires a validated SecurityEvent.")

        policy = self._policies.get(event.target_asset)
        route, decoy_id = self._decoy_route(event)
        critical = bool(policy and policy.critical_asset)

        if policy is None:
            decision = SecurityDecision(
                event.event_id, "DENY_AND_ALERT", Severity.HIGH,
                ("UNKNOWN_ASSET_DEFAULT_DENY",), route, decoy_id, True
            )
        elif event.event_type == EventType.HONEYTOKEN_TOUCH:
            decision = SecurityDecision(
                event.event_id, "DENY_AND_ESCALATE", Severity.CRITICAL,
                ("CANARY_OR_HONEYTOKEN_TOUCHED",), route, decoy_id, True
            )
        elif event.event_type == EventType.PRIVILEGE_ESCALATION:
            decision = SecurityDecision(
                event.event_id, "DENY_AND_ESCALATE", Severity.CRITICAL,
                ("PRIVILEGE_ESCALATION_INDICATOR",), route, decoy_id, True
            )
        elif event.event_type == EventType.SUSPICIOUS_EGRESS:
            decision = SecurityDecision(
                event.event_id, "DENY_EGRESS_REQUEST_AND_ESCALATE", Severity.HIGH,
                ("SUSPICIOUS_EGRESS_INDICATOR",), route, decoy_id, True
            )
        elif event.event_type in {
            EventType.AUTH_FAILURE, EventType.UNAUTHORIZED_ACCESS, EventType.UNKNOWN_DEVICE
        }:
            decision = SecurityDecision(
                event.event_id, "DENY_AND_ALERT",
                Severity.HIGH if critical else Severity.MEDIUM,
                ("AUTHENTICATION_OR_DEVICE_CONTROL_FAILED",), route, decoy_id, critical
            )
        else:
            failures = []
            if event.principal_role not in policy.allowed_roles:
                failures.append("ROLE_NOT_AUTHORISED")
            if policy.require_mfa and not event.mfa_verified:
                failures.append("MFA_REQUIRED")
            if policy.require_device_attestation and not event.device_attested:
                failures.append("DEVICE_ATTESTATION_REQUIRED")
            if not event.authenticated:
                failures.append("AUTHENTICATION_REQUIRED")

            if failures:
                decision = SecurityDecision(
                    event.event_id, "DENY_AND_ALERT",
                    Severity.HIGH if critical else Severity.MEDIUM,
                    tuple(failures), route, decoy_id, critical
                )
            else:
                decision = SecurityDecision(
                    event.event_id, "ALLOW_WITH_MONITORING", Severity.INFO,
                    ("EXPLICIT_POLICY_REQUIREMENTS_MET",), route, None, False
                )

        self.ledger.append(event, decision)
        return decision


@dataclass(frozen=True)
class ResearchSignal:
    """
    Non-authoritative DingoOS research signal.
    It may sort an analyst queue; it must never override access policy.
    """
    ambient_coherence: float | None = None
    probability_weaving_score: float | None = None
    information_current_dimensionally_closed: bool = False
    circulation_model_qualified: bool = False

    def __post_init__(self) -> None:
        if self.ambient_coherence is not None:
            if not isinstance(self.ambient_coherence, (int, float)) or not math.isfinite(self.ambient_coherence):
                raise ValueError("ambient_coherence must be finite when provided.")
            if not 0.0 <= float(self.ambient_coherence) <= 1.0:
                raise ValueError("ambient_coherence must be within [0,1].")
        if self.probability_weaving_score is not None:
            if not isinstance(self.probability_weaving_score, (int, float)) or not math.isfinite(self.probability_weaving_score):
                raise ValueError("probability_weaving_score must be finite when provided.")
        if not isinstance(self.information_current_dimensionally_closed, bool):
            raise TypeError("information_current_dimensionally_closed must be boolean.")
        if not isinstance(self.circulation_model_qualified, bool):
            raise TypeError("circulation_model_qualified must be boolean.")


def research_attention_score(signal: ResearchSignal) -> dict[str, Any]:
    """
    Illustrative queue-priority proposal only. Missing/undefined signals are
    omitted. This is not a probability, attack verdict, risk score, or control.
    """
    available = []
    if signal.ambient_coherence is not None:
        available.append(("D1_AC", float(signal.ambient_coherence)))
    if signal.probability_weaving_score is not None:
        available.append(("D3_SCORE", float(signal.probability_weaving_score)))
    return {
        "status": "RESEARCH_ONLY_NOT_POLICY",
        "signals": [{"source": name, "value": value} for name, value in available],
        "queue_priority_proposal": None,
        "excluded": [
            "D2 information current: physical units and transport semantics unresolved",
            "D4 circulation: not qualified as an operational energy or cost model",
            "No DingoOS equation may authenticate identity, grant access, deny access or trigger containment"
        ]
    }
