from __future__ import annotations

import hashlib
import tempfile
import unittest
from pathlib import Path

from services.encyclopaedia.verify_snowflake_bridge import orphan_blob_snapshot


class TestOrphanBlobSnapshot(unittest.TestCase):
    def test_records_every_orphan_identity_and_actual_content_hash(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "orphan-a.blob").write_bytes(b"unresolved provenance A")
            (root / "nested").mkdir()
            (root / "nested" / "orphan-b.blob").write_bytes(b"unresolved provenance B")

            class Store:
                def scan_storage(self):
                    return {"orphan_blobs": [
                        {"blob_id": "blob-A", "path": "orphan-a.blob"},
                        {"blob_id": "blob-B", "path": "nested/orphan-b.blob"},
                    ]}

            result = orphan_blob_snapshot(Store(), root)
            self.assertEqual(result, {
                "blob-A:orphan-a.blob": hashlib.sha256(b"unresolved provenance A").hexdigest(),
                "blob-B:nested/orphan-b.blob": hashlib.sha256(b"unresolved provenance B").hexdigest(),
            })

    def test_content_change_is_detected_even_when_count_is_unchanged(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            blob = root / "orphan.blob"
            blob.write_bytes(b"original")

            class Store:
                def scan_storage(self):
                    return {"orphan_blobs": ["orphan.blob"]}

            before = orphan_blob_snapshot(Store(), root)
            blob.write_bytes(b"modified")
            after = orphan_blob_snapshot(Store(), root)
            self.assertEqual(len(before), len(after))
            self.assertNotEqual(before, after)

    def test_rejects_paths_outside_the_temporary_store(self):
        with tempfile.TemporaryDirectory() as tmp, tempfile.TemporaryDirectory() as outside:
            outside_blob = Path(outside) / "orphan.blob"
            outside_blob.write_bytes(b"must not be followed")

            class Store:
                def scan_storage(self):
                    return {"orphan_blobs": [str(outside_blob)]}

            with self.assertRaisesRegex(ValueError, "escapes temporary store"):
                orphan_blob_snapshot(Store(), Path(tmp))

    def test_fails_closed_on_unknown_scanner_record_shape(self):
        with tempfile.TemporaryDirectory() as tmp:
            class Store:
                def scan_storage(self):
                    return {"orphan_blobs": [{"unknown": "record"}]}

            with self.assertRaises(TypeError):
                orphan_blob_snapshot(Store(), Path(tmp))


if __name__ == "__main__":
    unittest.main()


class TestVersionedCommonGroundHandoff(unittest.TestCase):
    def setUp(self):
        import json
        self.content = "Human-authored learning contribution; preserve exactly."
        self.content_hash = hashlib.sha256(self.content.encode("utf-8")).hexdigest()
        self.brief = '{"purpose":"review","source":"C4PO","version":1}'
        self.brief_hash = hashlib.sha256(self.brief.encode("utf-8")).hexdigest()
        self.args = {
            "contribution_id": "contribution-001",
            "contributor_id": "user-001",
            "current_version": 3,
            "version_number": 3,
            "content": self.content,
            "content_sha256": self.content_hash,
            "c4po_brief_json": self.brief,
            "c4po_brief_sha256": self.brief_hash,
            "authenticated_actor_id": "user-001",
            "actor_role": "participant",
            "profile_active": True,
            "contribution_status": "developing",
        }

    def test_envelope_pins_exact_version_and_preserves_both_source_snapshots(self):
        from services.encyclopaedia.snowflake_encyclopaedia_bridge import make_versioned_contribution_envelope
        envelope = make_versioned_contribution_envelope(**self.args)
        import json
        payload = json.loads(envelope.content_json.decode("utf-8"))
        self.assertEqual(envelope.source_version, 3)
        self.assertEqual(payload["contribution_version"], 3)
        self.assertEqual(payload["content"], self.content)
        self.assertEqual(payload["c4po_brief_json"], self.brief)
        self.assertEqual(envelope.content_sha256, self.content_hash)
        self.assertEqual(envelope.c4po_handoff_sha256, self.brief_hash)
        self.assertEqual(envelope.c4po_brief_json, self.brief.encode("utf-8"))
        self.assertEqual(envelope.status, "READY_FOR_READ_ONLY_BRIDGE")
        self.assertEqual(envelope.envelope_sha256, hashlib.sha256(envelope.content_json).hexdigest())

    def test_rejects_stale_version(self):
        from services.encyclopaedia.snowflake_encyclopaedia_bridge import make_versioned_contribution_envelope
        self.args["version_number"] = 2
        with self.assertRaisesRegex(ValueError, "exact current contribution version"):
            make_versioned_contribution_envelope(**self.args)

    def test_rejects_content_hash_mismatch(self):
        from services.encyclopaedia.snowflake_encyclopaedia_bridge import make_versioned_contribution_envelope
        self.args["content"] = "tampered content"
        with self.assertRaisesRegex(ValueError, "content SHA-256"):
            make_versioned_contribution_envelope(**self.args)

    def test_rejects_c4po_brief_hash_mismatch(self):
        from services.encyclopaedia.snowflake_encyclopaedia_bridge import make_versioned_contribution_envelope
        self.args["c4po_brief_json"] = '{"purpose":"changed"}'
        with self.assertRaisesRegex(ValueError, "C4PO brief SHA-256"):
            make_versioned_contribution_envelope(**self.args)

    def test_rejects_non_owner_participant(self):
        from services.encyclopaedia.snowflake_encyclopaedia_bridge import make_versioned_contribution_envelope
        self.args["authenticated_actor_id"] = "different-user"
        with self.assertRaisesRegex(PermissionError, "only the contributor"):
            make_versioned_contribution_envelope(**self.args)

    def test_rejects_inactive_profile_and_archived_contribution(self):
        from services.encyclopaedia.snowflake_encyclopaedia_bridge import make_versioned_contribution_envelope
        self.args["profile_active"] = False
        with self.assertRaisesRegex(PermissionError, "active CommonGround profile"):
            make_versioned_contribution_envelope(**self.args)
        self.args["profile_active"] = True
        self.args["contribution_status"] = "archived"
        with self.assertRaisesRegex(ValueError, "archived contributions"):
            make_versioned_contribution_envelope(**self.args)


class TestReadOnlyBridgeHandoffValidation(unittest.TestCase):
    def setUp(self):
        from services.encyclopaedia.snowflake_encyclopaedia_bridge import make_versioned_contribution_envelope
        content = "A verified source string must remain byte-for-byte intact."
        brief = '{"purpose":"C4PO review","revision":2}'
        self.envelope = make_versioned_contribution_envelope(
            contribution_id="cg-123",
            contributor_id="user-123",
            current_version=4,
            version_number=4,
            content=content,
            content_sha256=hashlib.sha256(content.encode("utf-8")).hexdigest(),
            c4po_brief_json=brief,
            c4po_brief_sha256=hashlib.sha256(brief.encode("utf-8")).hexdigest(),
            authenticated_actor_id="user-123",
            actor_role="participant",
            profile_active=True,
            contribution_status="review",
        )

    def test_bridge_validates_without_store_or_canonical_write(self):
        from services.encyclopaedia.snowflake_encyclopaedia_bridge import validate_contribution_handoff
        result = validate_contribution_handoff(self.envelope)
        self.assertEqual(result["result"], "READ_ONLY_VALIDATED_NOT_INGESTED")
        self.assertEqual(result["contribution_version"], 4)
        self.assertFalse(result["canonical_write_performed"])
        self.assertFalse(result["store_audit_event_appended"])

    def test_rejects_modified_envelope_bytes(self):
        from dataclasses import replace
        from services.encyclopaedia.snowflake_encyclopaedia_bridge import validate_contribution_handoff
        tampered = replace(self.envelope, content_json=self.envelope.content_json + b" ")
        with self.assertRaisesRegex(ValueError, "envelope SHA-256 mismatch"):
            validate_contribution_handoff(tampered)

    def test_rejects_modified_c4po_snapshot_after_envelope_creation(self):
        from dataclasses import replace
        from services.encyclopaedia.snowflake_encyclopaedia_bridge import validate_contribution_handoff
        tampered = replace(self.envelope, c4po_brief_json=b'{"purpose":"tampered"}')
        with self.assertRaisesRegex(ValueError, "snapshot bytes changed"):
            validate_contribution_handoff(tampered)

    def test_rejects_wrong_version_or_contribution_identity(self):
        from dataclasses import replace
        from services.encyclopaedia.snowflake_encyclopaedia_bridge import validate_contribution_handoff
        with self.assertRaisesRegex(ValueError, "contribution version mismatch"):
            validate_contribution_handoff(replace(self.envelope, source_version=5))
        with self.assertRaisesRegex(ValueError, "contribution identity mismatch"):
            validate_contribution_handoff(replace(self.envelope, contribution_id="other"))


class TestCommonGroundSnowflakeHandoffService(unittest.TestCase):
    def setUp(self):
        import hashlib
        self.content = "A complete CommonGround contribution body."
        self.brief = '{"scope":"C4PO design review"}'
        self.profile = {"user_id":"user-1","role":"participant","status":"active"}
        self.contribution = {
            "contribution_id":"cg-1","current_version":2,"status":"review"
        }
        self.version = {
            "contribution_id":"cg-1","version_number":2,"contributor_id":"user-1",
            "content":self.content,
            "content_sha256":hashlib.sha256(self.content.encode()).hexdigest(),
            "c4po_brief_json":self.brief,
            "c4po_brief_sha256":hashlib.sha256(self.brief.encode()).hexdigest(),
        }

    def _service(self):
        from services.encyclopaedia.commonground_handoff import CommonGroundSnowflakeHandoff
        from services.encyclopaedia.snowflake_encyclopaedia_bridge import validate_contribution_handoff
        class Repository:
            def get_active_profile(inner, actor_id): return self.profile
            def get_contribution(inner, contribution_id): return self.contribution
            def get_contribution_version(inner, contribution_id, version_number): return self.version
        class Bridge:
            def validate_contribution_handoff(inner, envelope): return validate_contribution_handoff(envelope)
        return CommonGroundSnowflakeHandoff(Repository(), Bridge())

    def test_authenticated_read_adapter_hands_exact_current_version_to_bridge(self):
        result = self._service().handoff(authenticated_actor_id="user-1", contribution_id="cg-1")
        self.assertEqual(result.envelope.source_version, 2)
        self.assertEqual(result.bridge_receipt["result"], "READ_ONLY_VALIDATED_NOT_INGESTED")
        self.assertFalse(result.bridge_receipt["canonical_write_performed"])

    def test_rejects_profile_subject_mismatch(self):
        self.profile = {"user_id":"somebody-else","role":"admin","status":"active"}
        with self.assertRaisesRegex(PermissionError, "active authenticated"):
            self._service().handoff(authenticated_actor_id="user-1", contribution_id="cg-1")

    def test_rejects_stale_or_missing_current_version(self):
        self.version = {**self.version, "version_number":1}
        with self.assertRaisesRegex(ValueError, "stale"):
            self._service().handoff(authenticated_actor_id="user-1", contribution_id="cg-1")
        self.version = None
        with self.assertRaisesRegex(LookupError, "exact current"):
            self._service().handoff(authenticated_actor_id="user-1", contribution_id="cg-1")
