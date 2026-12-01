import unittest
from security_core import (
    AssetPolicy, DecoyEngagementPolicy, DingoOSSecurityCore, EventType,
    HashChainedAuditLedger, ResearchSignal, SecurityEvent,
    research_attention_score
)


def event(event_id, event_type, **kwargs):
    defaults = dict(
        event_id=event_id,
        occurred_at="2026-12-02T10:00:00+11:00",
        event_type=event_type,
        target_asset="ASSET-APP-01",
        principal_role="analyst",
        authenticated=True,
        mfa_verified=True,
        device_attested=True
    )
    defaults.update(kwargs)
    return SecurityEvent(**defaults)


class SecurityCoreTests(unittest.TestCase):
    def setUp(self):
        self.policy = AssetPolicy(
            asset_id="ASSET-APP-01",
            allowed_roles=frozenset({"analyst", "admin"}),
            require_mfa=True,
            require_device_attestation=True,
            critical_asset=True
        )
        self.core = DingoOSSecurityCore([self.policy])

    def test_explicit_authorised_access_is_allowed(self):
        result = self.core.evaluate(event("event-0001", EventType.AUTH_SUCCESS))
        self.assertEqual(result.action, "ALLOW_WITH_MONITORING")
        self.assertFalse(result.enforcement_executed)

    def test_unknown_asset_fails_closed(self):
        result = self.core.evaluate(event("event-0002", EventType.AUTH_SUCCESS, target_asset="UNKNOWN"))
        self.assertEqual(result.action, "DENY_AND_ALERT")
        self.assertIn("UNKNOWN_ASSET_DEFAULT_DENY", result.reason_codes)

    def test_role_mismatch_is_denied(self):
        result = self.core.evaluate(event("event-0003", EventType.AUTH_SUCCESS, principal_role="guest"))
        self.assertEqual(result.action, "DENY_AND_ALERT")
        self.assertIn("ROLE_NOT_AUTHORISED", result.reason_codes)

    def test_missing_mfa_and_device_attestation_are_denied(self):
        result = self.core.evaluate(event(
            "event-0004", EventType.AUTH_SUCCESS,
            mfa_verified=False, device_attested=False
        ))
        self.assertIn("MFA_REQUIRED", result.reason_codes)
        self.assertIn("DEVICE_ATTESTATION_REQUIRED", result.reason_codes)

    def test_honeytoken_touch_escalates_and_requires_human_review(self):
        result = self.core.evaluate(event("event-0005", EventType.HONEYTOKEN_TOUCH))
        self.assertEqual(result.severity.value, "CRITICAL")
        self.assertEqual(result.action, "DENY_AND_ESCALATE")
        self.assertTrue(result.human_review_required)

    def test_unauthorised_session_never_redirects_to_real_asset(self):
        result = self.core.evaluate(event("event-0006", EventType.UNAUTHORIZED_ACCESS))
        self.assertEqual(result.engagement_route, "NO_DECOY_REDIRECT")
        self.assertIsNone(result.decoy_id)

    def test_decoy_is_only_recommended_when_all_isolation_gates_pass(self):
        safe_decoy = DecoyEngagementPolicy(
            enabled=True, exercise_authorized=True, network_segment_verified=True,
            outbound_egress_blocked=True, decoy_id="DECOY-01"
        )
        core = DingoOSSecurityCore([self.policy], safe_decoy)
        result = core.evaluate(event("event-0007", EventType.UNAUTHORIZED_ACCESS))
        self.assertEqual(result.engagement_route, "ISOLATED_DECOY_RECOMMENDATION_ONLY")
        self.assertEqual(result.decoy_id, "DECOY-01")
        self.assertFalse(result.enforcement_executed)

    def test_decoy_is_not_recommended_without_egress_isolation(self):
        unsafe_decoy = DecoyEngagementPolicy(
            enabled=True, exercise_authorized=True, network_segment_verified=True,
            outbound_egress_blocked=False, decoy_id="DECOY-02"
        )
        core = DingoOSSecurityCore([self.policy], unsafe_decoy)
        result = core.evaluate(event("event-0008", EventType.UNAUTHORIZED_ACCESS))
        self.assertEqual(result.engagement_route, "NO_DECOY_REDIRECT")

    def test_audit_ledger_chains_entries_and_rejects_duplicate_ids(self):
        ledger = HashChainedAuditLedger()
        core = DingoOSSecurityCore([self.policy], ledger=ledger)
        core.evaluate(event("event-0009", EventType.AUTH_FAILURE))
        core.evaluate(event("event-0010", EventType.HONEYTOKEN_TOUCH))
        self.assertTrue(ledger.verify())
        with self.assertRaises(ValueError):
            core.evaluate(event("event-0009", EventType.AUTH_FAILURE))

    def test_research_signal_cannot_make_security_decision(self):
        result = research_attention_score(ResearchSignal(
            ambient_coherence=0.75, probability_weaving_score=3.2
        ))
        self.assertEqual(result["status"], "RESEARCH_ONLY_NOT_POLICY")
        self.assertIsNone(result["queue_priority_proposal"])
        self.assertIn("D2 information current: physical units and transport semantics unresolved", result["excluded"])

    def test_bad_timestamp_and_unrecognised_fields_are_rejected(self):
        with self.assertRaises(ValueError):
            event("event-0011", EventType.AUTH_SUCCESS, occurred_at="no date")
        with self.assertRaises(ValueError):
            SecurityEvent.from_mapping({
                "event_id": "event-0012",
                "occurred_at": "2026-12-02T10:00:00Z",
                "event_type": "AUTH_SUCCESS",
                "target_asset": "ASSET-APP-01",
                "password": "should never be accepted"
            })


if __name__ == "__main__":
    unittest.main()
