from __future__ import annotations

import hashlib
import json
import unittest
import uuid
from types import SimpleNamespace

from services.assurance.snowflake_assurance_writer import (
    AssurancePayloadError,
    write_assurance_run,
)
from services.assurance.snowflake_assurance_outbox_worker import AssuranceOutboxWorker, build_assurance_worker_with_existing_store


def make_run():
    run_id = str(uuid.uuid4())
    criteria_ids = [
        "g1_orphan_identity_and_digest_unchanged",
        "g1_canonical_rows_and_audit_prefix_unchanged",
        "g1_exactly_one_successful_read_event",
        "discovery_exact_pointer_and_payload_hash",
        "discovery_deterministic_replay",
        "writer_unauthorised_and_consent_negative_controls",
        "study_buddy_no_mastery_overclaim",
        "c4po_c5po_independent_boundary",
        "taap_private_access_negative_controls",
        "synthetic_invitation_journey",
        "clean_ci_archive_backed_replay",
        "human_release_approval",
    ]
    criteria = [
        {"id": item, "label": item, "description": item, "status": "BLOCKED", "ratio": None,
         "detail": "not run", "source_refs_count": 0}
        for item in criteria_ids
    ]
    report = {
        "schema": "DINGOOS-ASSURANCE-RUN-001",
        "schema_status": "PROPOSED_UNADOPTED",
        "canonical_evidence_mapping": "UNRETRIEVED",
        "protocol": "DINGOOS-FALSIFICATION-001",
        "evaluator_version": "0.2.0",
        "scope": "CommonGround POC assurance",
        "actor": {"id": str(uuid.uuid4()), "role": "educator"},
        "evaluation_status": "BLOCKED",
        "evidence_status": "UNVERIFIED",
        "evidence_origin": "OPERATOR_SUPPLIED",
        "source_refs_status": "DECLARED_NOT_AUTHENTICATED",
        "release_approval": False,
        "criteria": criteria,
        "metrics": {criteria_ids[0]: 1.0},
        "source_refs": [],
        "limitations": ["Operator supplied; not independently authenticated."],
    }
    report["criteria"][0].update({"status": "PASS", "ratio": 1, "source_refs_count": 1})
    report["source_refs"] = [{
        "criterion_id": criteria_ids[0],
        "source_ref": "https://github.com/example/repo/actions/runs/1",
        "artifact_sha256": "a" * 64,
        "evidence_class": "TEST_EVIDENCE",
        "captured_at": "2026-12-12T00:00:00Z",
    }]
    report_text = json.dumps(report, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return {
        "run_id": run_id,
        "actor_id": report["actor"]["id"],
        "actor_role": "educator",
        "report_text": report_text,
        "report_sha256": hashlib.sha256(report_text.encode()).hexdigest(),
    }


class FakeStore:
    def __init__(self):
        self.rows = {}
        self.put_calls = 0
        self.policy_enforcer = lambda principal, action, metadata: True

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

    def get(self, object_id, version=None, *, principal="local-system"):
        row = self.metadata(object_id, version, principal=principal)
        if row is None:
            raise KeyError(object_id)
        return row["payload"]

    def put(self, data, *, kind, classification, object_id, media_type,
            provenance, dependencies, protected, principal):
        self.put_calls += 1
        versions = self.rows.setdefault(object_id, [])
        version = len(versions) + 1
        row = {
            "object_id": object_id,
            "version": version,
            "kind": kind,
            "classification": classification,
            "plaintext_sha256": hashlib.sha256(data).hexdigest(),
            "provenance_json": json.dumps(provenance, sort_keys=True, separators=(",", ":")),
            "dependencies_json": "[]",
            "protected": int(protected),
            "payload": bytes(data),
        }
        versions.append(row)
        return SimpleNamespace(object_id=object_id, version=version)


class FakeRPC:
    def __init__(self, job):
        self.job = job
        self.completed = []
        self.failed = []

    def claim_next(self, worker_id, lease_seconds=120):
        job, self.job = self.job, None
        return job

    def complete(self, run_id, lease_token, receipt):
        self.completed.append((run_id, lease_token, receipt))
        return {"status": "canonical_written_proposed"}

    def fail(self, run_id, lease_token, error_code, retryable):
        self.failed.append((run_id, lease_token, error_code, retryable))
        return {"status": "blocked" if not retryable else "retryable"}


class AssuranceSnowflakeWriterTests(unittest.TestCase):
    def setUp(self):
        self.store = FakeStore()
        self.run = make_run()

    def test_writes_exact_report_as_proposed_and_unprotected(self):
        receipt = write_assurance_run(
            self.store, self.run, supabase_project_id="kvonywoqyaylqsfpscfj",
            principal="test-worker",
        )
        self.assertEqual(receipt.object_id, "ASR-" + self.run["run_id"])
        self.assertEqual(receipt.version, 1)
        self.assertEqual(receipt.classification, "PROPOSED")
        row = self.store.metadata(receipt.object_id)
        self.assertEqual(row["payload"], self.run["report_text"].encode())
        self.assertEqual(row["kind"], "DINGOOS_ASSURANCE_RUN")
        self.assertEqual(row["protected"], 0)
        provenance = json.loads(row["provenance_json"])
        self.assertEqual(provenance["evidence_status"], "UNVERIFIED")
        self.assertEqual(provenance["independent_verification"], "NOT_RUN")
        self.assertFalse(provenance["release_approval"])

    def test_retry_is_idempotent(self):
        first = write_assurance_run(self.store, self.run, supabase_project_id="kvonywoqyaylqsfpscfj", principal="test-worker")
        second = write_assurance_run(self.store, self.run, supabase_project_id="kvonywoqyaylqsfpscfj", principal="test-worker")
        self.assertTrue(first.created)
        self.assertFalse(second.created)
        self.assertEqual(first.object_id, second.object_id)
        self.assertEqual(first.version, second.version)
        self.assertEqual(self.store.put_calls, 1)

    def test_report_hash_mismatch_is_rejected(self):
        bad = dict(self.run, report_sha256="0" * 64)
        with self.assertRaisesRegex(AssurancePayloadError, "exact staged report bytes"):
            write_assurance_run(self.store, bad, supabase_project_id="kvonywoqyaylqsfpscfj", principal="test-worker")

    def test_release_promotion_is_rejected(self):
        report = json.loads(self.run["report_text"])
        report["release_approval"] = True
        text = json.dumps(report, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
        bad = dict(self.run, report_text=text, report_sha256=hashlib.sha256(text.encode()).hexdigest())
        with self.assertRaisesRegex(AssurancePayloadError, "unsupported evidence promotion"):
            write_assurance_run(self.store, bad, supabase_project_id="kvonywoqyaylqsfpscfj", principal="test-worker")

    def test_verified_label_is_rejected(self):
        report = json.loads(self.run["report_text"])
        report["evidence_status"] = "VERIFIED"
        text = json.dumps(report, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
        bad = dict(self.run, report_text=text, report_sha256=hashlib.sha256(text.encode()).hexdigest())
        with self.assertRaisesRegex(AssurancePayloadError, "unsupported evidence promotion"):
            write_assurance_run(self.store, bad, supabase_project_id="kvonywoqyaylqsfpscfj", principal="test-worker")

    def test_human_release_gate_must_remain_blocked(self):
        report = json.loads(self.run["report_text"])
        report["criteria"][-1]["status"] = "PASS"
        text = json.dumps(report, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
        bad = dict(self.run, report_text=text, report_sha256=hashlib.sha256(text.encode()).hexdigest())
        with self.assertRaisesRegex(AssurancePayloadError, "human release approval must remain BLOCKED"):
            write_assurance_run(self.store, bad, supabase_project_id="kvonywoqyaylqsfpscfj", principal="test-worker")

    def test_metric_status_mismatch_is_rejected(self):
        report = json.loads(self.run["report_text"])
        report["metrics"] = {"g1_orphan_identity_and_digest_unchanged": 0.5}
        text = json.dumps(report, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
        bad = dict(self.run, report_text=text, report_sha256=hashlib.sha256(text.encode()).hexdigest())
        with self.assertRaisesRegex(AssurancePayloadError, "criterion status does not match"):
            write_assurance_run(self.store, bad, supabase_project_id="kvonywoqyaylqsfpscfj", principal="test-worker")

    def test_overall_status_mismatch_is_rejected(self):
        report = json.loads(self.run["report_text"])
        report["evaluation_status"] = "PASS"
        text = json.dumps(report, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
        bad = dict(self.run, report_text=text, report_sha256=hashlib.sha256(text.encode()).hexdigest())
        with self.assertRaisesRegex(AssurancePayloadError, "overall evaluation status"):
            write_assurance_run(self.store, bad, supabase_project_id="kvonywoqyaylqsfpscfj", principal="test-worker")

    def test_same_object_id_with_different_content_is_not_versioned(self):
        first = write_assurance_run(self.store, self.run, supabase_project_id="kvonywoqyaylqsfpscfj", principal="test-worker")
        changed_report = json.loads(self.run["report_text"])
        changed_report["scope"] = "tampered"
        changed_text = json.dumps(changed_report, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
        changed = dict(self.run, report_text=changed_text, report_sha256=hashlib.sha256(changed_text.encode()).hexdigest())
        with self.assertRaisesRegex(AssurancePayloadError, "immutable assurance object ID"):
            write_assurance_run(self.store, changed, supabase_project_id="kvonywoqyaylqsfpscfj", principal="test-worker")
        self.assertEqual(self.store.put_calls, 1)
        self.assertEqual(first.version, 1)


class AssuranceOutboxWorkerTests(unittest.TestCase):
    def test_worker_writes_and_acknowledges_canonical_receipt(self):
        job = make_run()
        job["lease_token"] = str(uuid.uuid4())
        rpc = FakeRPC(job)
        store = FakeStore()
        worker = AssuranceOutboxWorker(rpc, store, project_id="kvonywoqyaylqsfpscfj",
                                       principal="test-worker", worker_id="test-worker")
        result = worker.process_one()
        self.assertEqual(result["status"], "canonical_written_proposed")
        self.assertEqual(result["canonical_object_id"], "ASR-" + job["run_id"])
        self.assertEqual(len(rpc.completed), 1)
        self.assertEqual(rpc.failed, [])

    def test_worker_blocks_bad_report_without_snowflake_write(self):
        job = make_run()
        job["lease_token"] = str(uuid.uuid4())
        job["report_sha256"] = "0" * 64
        rpc = FakeRPC(job)
        store = FakeStore()
        worker = AssuranceOutboxWorker(rpc, store, project_id="kvonywoqyaylqsfpscfj",
                                       principal="test-worker", worker_id="test-worker")
        result = worker.process_one()
        self.assertEqual(result["status"], "blocked")
        self.assertEqual(rpc.failed[0][2:], ("payload_hash_mismatch", False))
        self.assertEqual(store.put_calls, 0)

    def test_worker_blocks_without_trusted_policy_enforcer(self):
        job = make_run()
        job["lease_token"] = str(uuid.uuid4())
        rpc = FakeRPC(job)
        store = FakeStore()
        store.policy_enforcer = None
        worker = AssuranceOutboxWorker(rpc, store, project_id="kvonywoqyaylqsfpscfj",
                                       principal="test-worker", worker_id="test-worker")
        result = worker.process_one()
        self.assertEqual(result["status"], "blocked")
        self.assertEqual(rpc.failed[0][2:], ("configuration_missing", False))
        self.assertEqual(store.put_calls, 0)

    def test_worker_blocks_when_policy_denies_write(self):
        job = make_run()
        job["lease_token"] = str(uuid.uuid4())
        rpc = FakeRPC(job)
        store = FakeStore()
        store.policy_enforcer = lambda principal, action, metadata: action != "write"
        worker = AssuranceOutboxWorker(rpc, store, project_id="kvonywoqyaylqsfpscfj",
                                       principal="test-worker", worker_id="test-worker")
        result = worker.process_one()
        self.assertEqual(result["status"], "blocked")
        self.assertEqual(rpc.failed[0][2:], ("configuration_missing", False))
        self.assertEqual(store.put_calls, 0)

    def test_factory_uses_injected_existing_store_without_opening_a_root(self):
        store = FakeStore()
        class Client:
            def rpc(self, *args, **kwargs):
                raise AssertionError("factory must not invoke RPC")
        worker = build_assurance_worker_with_existing_store(
            Client(), store, project_id="kvonywoqyaylqsfpscfj",
            principal="test-worker", worker_id="test-worker",
        )
        self.assertIs(worker.store, store)

    def test_factory_rejects_store_without_policy_enforcer(self):
        store = FakeStore()
        store.policy_enforcer = None
        class Client:
            def rpc(self, *args, **kwargs):
                raise AssertionError("factory must not invoke RPC")
        with self.assertRaisesRegex(ValueError, "no policy enforcer"):
            build_assurance_worker_with_existing_store(
                Client(), store, project_id="kvonywoqyaylqsfpscfj",
                principal="test-worker", worker_id="test-worker",
            )

    def test_worker_idle_when_no_pending_runs(self):
        rpc = FakeRPC(None)
        worker = AssuranceOutboxWorker(rpc, FakeStore(), project_id="kvonywoqyaylqsfpscfj",
                                       principal="test-worker", worker_id="test-worker")
        self.assertEqual(worker.process_one(), {"status": "idle"})


if __name__ == "__main__":
    unittest.main()
