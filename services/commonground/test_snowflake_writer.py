import hashlib
import json
import unittest
import uuid
from types import SimpleNamespace

from services.commonground.snowflake_writer import (
    ApprovalEvidence,
    write_approved_contribution,
)


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)


class FakeStore:
    def __init__(self):
        self.rows = {}
        self.put_calls = 0

    def metadata(self, object_id, version=None, *, principal="local-system"):
        versions = self.rows.get(object_id, [])
        if not versions:
            return None
        if version is None:
            return dict(versions[-1])
        for row in versions:
            if row["version"] == version:
                return dict(row)
        return None

    def put(self, data, *, kind, classification, object_id=None, media_type="text/plain",
            provenance=None, dependencies=(), protected=False, principal="local-system"):
        self.put_calls += 1
        versions = self.rows.setdefault(object_id, [])
        version = len(versions) + 1
        digest = hashlib.sha256(data).hexdigest()
        row = {
            "object_id": object_id,
            "version": version,
            "kind": kind,
            "classification": classification,
            "plaintext_sha256": digest,
            "provenance_json": canonical(provenance or {}),
            "dependencies_json": canonical(list(dependencies)),
            "protected": protected,
            "data": data,
        }
        versions.append(row)
        return SimpleNamespace(
            object_id=object_id,
            version=version,
            plaintext_sha256=digest,
        )


class SnowflakeWriterTests(unittest.TestCase):
    def setUp(self):
        self.store = FakeStore()
        self.contribution_id = str(uuid.uuid4())
        self.author = str(uuid.uuid4())
        self.approver = str(uuid.uuid4())
        self.verifier = str(uuid.uuid4())
        self.content = "A measured community contribution with traceable evidence."
        self.brief = canonical({"purpose": "assessment handoff", "mode": "snapshot"})
        self.approval = ApprovalEvidence(
            author_id=self.author,
            approver_id=self.approver,
            approver_role="educator",
            approver_status="active",
            approver_aal="aal1",
            approver_mfa_verified=False,
            consent_granted=True,
            consent_scope="community",
            consent_notice_status="approved",
            consent_version="CG-PRIVACY-1",
            current_privacy_notice_version="CG-PRIVACY-1",
            consented_at="2026-12-02T01:55:00+11:00",
            rights_confirmed=True,
            rights_basis="author_owned",
            approved_at="2026-12-02T02:00:00+11:00",
            approved_version=1,
            contribution_status="approved",
            verifier_id=self.verifier,
            verifier_role="verifier_c5po",
            verifier_status="active",
            verification_passed=True,
            verification_version=1,
            verification_evidence_sha256=hashlib.sha256(self.content.encode()).hexdigest(),
        )
        self.kwargs = dict(
            contribution_id=self.contribution_id,
            contribution_version=1,
            title="Measured contribution",
            content=self.content,
            c4po_brief_json=self.brief,
            c4po_brief_sha256=hashlib.sha256(self.brief.encode()).hexdigest(),
            approval=self.approval,
            principal="trusted-service",
        )

    def test_valid_write_is_proposed_and_not_published(self):
        receipt = write_approved_contribution(self.store, **self.kwargs)
        self.assertTrue(receipt.created)
        self.assertEqual(receipt.version, 1)
        self.assertEqual(receipt.classification, "PROPOSED")
        self.assertEqual(receipt.publication_status, "PENDING_SEPARATE_HUMAN_GOVERNANCE")
        row = self.store.metadata(receipt.object_id)
        provenance = json.loads(row["provenance_json"])
        self.assertFalse(provenance["is_orig_dingoos_principle"])
        self.assertEqual(provenance["c4po_handoff"]["json"], self.brief)
        self.assertEqual(provenance["c5po_verification"]["verifier_id"], self.verifier)
        self.assertFalse(row["protected"])

    def test_retry_is_idempotent(self):
        first = write_approved_contribution(self.store, **self.kwargs)
        second = write_approved_contribution(self.store, **self.kwargs)
        self.assertTrue(first.created)
        self.assertFalse(second.created)
        self.assertEqual(first.object_id, second.object_id)
        self.assertEqual(first.version, second.version)
        self.assertEqual(self.store.put_calls, 1)

    def test_changed_handoff_creates_a_new_immutable_version(self):
        first = write_approved_contribution(self.store, **self.kwargs)
        new_brief = canonical({"purpose": "revised assessment handoff"})
        updated = dict(self.kwargs, c4po_brief_json=new_brief,
                       c4po_brief_sha256=hashlib.sha256(new_brief.encode()).hexdigest())
        second = write_approved_contribution(self.store, **updated)
        self.assertEqual(first.object_id, second.object_id)
        self.assertEqual(second.version, 2)
        self.assertEqual(self.store.put_calls, 2)

    def test_unapproved_contribution_is_rejected(self):
        bad = dict(self.kwargs, approval=ApprovalEvidence(**{
            **self.approval.__dict__, "contribution_status": "review"
        }))
        with self.assertRaisesRegex(ValueError, "exact current approved"):
            write_approved_contribution(self.store, **bad)

    def test_self_verification_and_self_approval_are_rejected(self):
        bad_approval = ApprovalEvidence(**{**self.approval.__dict__, "verifier_id": self.author})
        with self.assertRaisesRegex(ValueError, "independent"):
            write_approved_contribution(self.store, **dict(self.kwargs, approval=bad_approval))
        bad_approval = ApprovalEvidence(**{**self.approval.__dict__, "approver_id": self.author})
        with self.assertRaisesRegex(ValueError, "independent"):
            write_approved_contribution(self.store, **dict(self.kwargs, approval=bad_approval))

    def test_failed_or_wrong_version_c5po_evidence_is_rejected(self):
        bad = ApprovalEvidence(**{**self.approval.__dict__, "verification_passed": False})
        with self.assertRaisesRegex(ValueError, "passing independent"):
            write_approved_contribution(self.store, **dict(self.kwargs, approval=bad))
        bad = ApprovalEvidence(**{**self.approval.__dict__, "verification_version": 2})
        with self.assertRaisesRegex(ValueError, "exact contribution version"):
            write_approved_contribution(self.store, **dict(self.kwargs, approval=bad))

    def test_invalid_c4po_snapshot_or_digest_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "valid JSON"):
            write_approved_contribution(self.store, **dict(self.kwargs, c4po_brief_json="{"))
        with self.assertRaisesRegex(ValueError, "digest"):
            write_approved_contribution(self.store, **dict(self.kwargs, c4po_brief_sha256="0" * 64))

    def test_missing_or_duplicate_exact_dependency_is_rejected(self):
        dep = {"object_id": "missing-object", "version": 1}
        with self.assertRaisesRegex(ValueError, "does not exist"):
            write_approved_contribution(self.store, **dict(self.kwargs, dependencies=[dep]))
        self.store.rows["source-object"] = [{
            "object_id": "source-object", "version": 1, "kind": "SOURCE",
            "classification": "ESTABLISHED", "plaintext_sha256": "a" * 64,
            "provenance_json": "{}", "dependencies_json": "[]", "protected": False,
        }]
        dep = {"object_id": "source-object", "version": 1}
        with self.assertRaisesRegex(ValueError, "duplicate"):
            write_approved_contribution(self.store, **dict(self.kwargs, dependencies=[dep, dep]))

    def test_invalid_actor_roles_and_naive_timestamp_are_rejected(self):
        bad = ApprovalEvidence(**{**self.approval.__dict__, "verifier_role": "educator"})
        with self.assertRaisesRegex(ValueError, "active verifier_c5po"):
            write_approved_contribution(self.store, **dict(self.kwargs, approval=bad))
        bad = ApprovalEvidence(**{**self.approval.__dict__, "approved_at": "2026-12-02T02:00:00"})
        with self.assertRaisesRegex(ValueError, "timezone-aware"):
            write_approved_contribution(self.store, **dict(self.kwargs, approval=bad))

    def test_admin_approval_requires_aal2_mfa(self):
        admin = ApprovalEvidence(**{
            **self.approval.__dict__,
            "approver_role": "admin",
            "approver_aal": "aal1",
            "approver_mfa_verified": False,
        })
        with self.assertRaisesRegex(ValueError, "AAL2/MFA"):
            write_approved_contribution(self.store, **dict(self.kwargs, approval=admin))
        approved_admin = ApprovalEvidence(**{
            **self.approval.__dict__,
            "approver_role": "admin",
            "approver_aal": "aal2",
            "approver_mfa_verified": True,
        })
        receipt = write_approved_contribution(self.store, **dict(self.kwargs, approval=approved_admin))
        self.assertTrue(receipt.created)

    def test_protected_or_original_dependencies_are_rejected(self):
        self.store.rows["protected-source"] = [{
            "object_id": "protected-source", "version": 1, "kind": "BIF_ORIGINAL",
            "classification": "ORIGINAL", "plaintext_sha256": "b" * 64,
            "provenance_json": "{}", "dependencies_json": "[]", "protected": True,
        }]
        dep = {"object_id": "protected-source", "version": 1}
        with self.assertRaisesRegex(ValueError, "protected/original"):
            write_approved_contribution(self.store, **dict(self.kwargs, dependencies=[dep]))

    def test_consent_and_rights_are_mandatory(self):
        no_consent = ApprovalEvidence(**{**self.approval.__dict__, "consent_granted": False})
        with self.assertRaisesRegex(ValueError, "sharing consent"):
            write_approved_contribution(self.store, **dict(self.kwargs, approval=no_consent))
        draft_notice = ApprovalEvidence(**{**self.approval.__dict__, "consent_notice_status": "draft"})
        with self.assertRaisesRegex(ValueError, "approved, versioned privacy notice"):
            write_approved_contribution(self.store, **dict(self.kwargs, approval=draft_notice))
        private_scope = ApprovalEvidence(**{**self.approval.__dict__, "consent_scope": "private"})
        with self.assertRaisesRegex(ValueError, "sharing consent"):
            write_approved_contribution(self.store, **dict(self.kwargs, approval=private_scope))
        no_rights = ApprovalEvidence(**{**self.approval.__dict__, "rights_confirmed": False})
        with self.assertRaisesRegex(ValueError, "rights/permission"):
            write_approved_contribution(self.store, **dict(self.kwargs, approval=no_rights))

    def test_consent_must_match_current_approved_notice_version(self):
        stale = ApprovalEvidence(**{
            **self.approval.__dict__,
            "consent_version": "CG-PRIVACY-OLD",
        })
        with self.assertRaisesRegex(ValueError, "currently approved privacy-notice version"):
            write_approved_contribution(self.store, **dict(self.kwargs, approval=stale))


if __name__ == "__main__":
    unittest.main()
