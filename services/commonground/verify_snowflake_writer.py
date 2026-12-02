#!/usr/bin/env python3
"""Verify the governed CommonGround writer against a temporary v0.11.0 copy.

No live CommonGround data or source archive is changed. The test contribution,
approval and verification identities are synthetic fixtures and remain only in
the temporary copy of the recovered Snowflake store.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import tempfile
import uuid
from pathlib import Path
from zipfile import ZipFile

STORE_PREFIX = "dingoos_knowledge_snowflake_v0.11.0/dingoos-integrated-data/knowledge-object-store/"


def extract_store_copy(archive: Path, destination: Path) -> Path:
    destination.mkdir(parents=True, exist_ok=True)
    with ZipFile(archive) as zipped:
        for info in zipped.infolist():
            if not info.filename.startswith(STORE_PREFIX):
                continue
            relative = info.filename[len(STORE_PREFIX):]
            if not relative:
                continue
            target = (destination / relative).resolve()
            if destination.resolve() not in target.parents and target != destination.resolve():
                raise ValueError(f"Unsafe archive member path: {info.filename}")
            if info.is_dir():
                target.mkdir(parents=True, exist_ok=True)
            else:
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(zipped.read(info.filename))
    if not (destination / "snowflake.sqlite3").is_file():
        raise FileNotFoundError("Recovered v0.11.0 object-store database is missing")
    return destination


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--archive", required=True, type=Path)
    parser.add_argument("--snowflake-source", required=True, type=Path)
    args = parser.parse_args()
    if not args.archive.is_file():
        parser.error("archive file does not exist")
    source = args.snowflake_source.resolve()
    if not (source / "dingoos_ai_math" / "object_store.py").is_file():
        parser.error("--snowflake-source must point to the extracted v0.11.0 src directory")

    repo_root = Path(__file__).resolve().parents[2]
    sys.path.insert(0, str(repo_root))
    sys.path.insert(0, str(source))
    from services.encyclopaedia.snowflake_store_runtime import ClosingKnowledgeObjectStore as KnowledgeObjectStore
    from services.encyclopaedia.snowflake_encyclopaedia_bridge import ReadOnlySnowflakeBridge
    from services.encyclopaedia.discovery import search_entries
    from services.commonground.snowflake_writer import ApprovalEvidence, write_approved_contribution

    archive_hash_before = hashlib.sha256(args.archive.read_bytes()).hexdigest()
    with tempfile.TemporaryDirectory(prefix="dingoos-commonground-writer-") as tmp:
        store = KnowledgeObjectStore(extract_store_copy(args.archive, Path(tmp) / "store"))
        before = store.storage_report()["object_versions"]
        audit_before = store.verify_audit_chain()["checked"]
        orphan_before = len(store.scan_storage()["orphan_blobs"])
        source_meta = next(item for item in store.list_objects(principal="local-system") if not item["protected"])

        content = "Synthetic test contribution; not a DingoOS original or a scientific finding."
        content_hash = hashlib.sha256(content.encode("utf-8")).hexdigest()
        brief = json.dumps({"purpose": "writer integration test", "mode": "snapshot"},
                           sort_keys=True, separators=(",", ":"), ensure_ascii=False)
        brief_hash = hashlib.sha256(brief.encode("utf-8")).hexdigest()
        approval = ApprovalEvidence(
            author_id=str(uuid.uuid4()),
            approver_id=str(uuid.uuid4()),
            approver_role="educator",
            approver_status="active",
            approver_aal="aal1",
            approver_mfa_verified=False,
            consent_granted=True,
            consent_scope="community",
            consent_notice_status="approved",
            consent_version="CG-PRIVACY-TEST-1",
            current_privacy_notice_version="CG-PRIVACY-TEST-1",
            consented_at="2026-12-02T01:55:00+11:00",
            rights_confirmed=True,
            rights_basis="synthetic_test_fixture",
            approved_at="2026-12-02T02:00:00+11:00",
            approved_version=1,
            contribution_status="approved",
            verifier_id=str(uuid.uuid4()),
            verifier_role="verifier_c5po",
            verifier_status="active",
            verification_passed=True,
            verification_version=1,
            verification_evidence_sha256=content_hash,
        )
        kwargs = {
            "contribution_id": str(uuid.uuid4()),
            "contribution_version": 1,
            "title": "Synthetic writer integration fixture",
            "content": content,
            "c4po_brief_json": brief,
            "c4po_brief_sha256": brief_hash,
            "approval": approval,
            "dependencies": [{"object_id": source_meta["object_id"], "version": source_meta["version"]}],
            "principal": "local-system",
        }

        first = write_approved_contribution(store, **kwargs)
        second = write_approved_contribution(store, **kwargs)

        # Rebuild the discovery projection from the exact Snowflake version.
        # CommonGround writes plain UTF-8 text; the discovery layer must not
        # assume every canonical object is a JSON mapping.
        bridge = ReadOnlySnowflakeBridge(
            store, args.archive.read_bytes(), principal="local-system"
        )
        indexed_entry = bridge.read_entry(first.object_id, first.version)
        hits = search_entries(
            [indexed_entry], "Synthetic test contribution",
            classification="PROPOSED", limit=10,
        )
        replay_hits = search_entries(
            [indexed_entry], "Synthetic test contribution",
            classification="PROPOSED", limit=10,
        )
        assert len(hits) == 1
        assert hits[0].pointer.object_id == first.object_id
        assert hits[0].pointer.version == first.version
        assert hits[0].pointer.sha256 == content_hash
        assert hits[0].classification == "PROPOSED"
        assert hits[0].title == kwargs["title"]
        assert [(h.pointer.object_id, h.pointer.version, h.pointer.sha256) for h in hits] == [
            (h.pointer.object_id, h.pointer.version, h.pointer.sha256) for h in replay_hits
        ]
        assert search_entries(
            [indexed_entry], "Synthetic test contribution",
            classification="ORIGINAL", limit=10,
        ) == []

        metadata = store.metadata(first.object_id, first.version, principal="local-system")
        raw = store.get(first.object_id, first.version, principal="local-system")
        provenance = json.loads(metadata["provenance_json"])
        after = store.storage_report()["object_versions"]
        audit_after = store.verify_audit_chain()["checked"]
        orphan_after = len(store.scan_storage()["orphan_blobs"])
        dependency = store.dependency_integrity_report()
        audit = store.verify_audit_chain()
        archive_hash_after = hashlib.sha256(args.archive.read_bytes()).hexdigest()

        assert first.created is True and second.created is False
        assert first.object_id == second.object_id and first.version == second.version == 1
        assert metadata["classification"] == "PROPOSED" and metadata["protected"] == 0
        assert raw == content.encode("utf-8")
        assert provenance["c4po_handoff"]["sha256"] == brief_hash
        assert provenance["c5po_verification"]["evidence_sha256"] == content_hash
        assert provenance["is_orig_dingoos_principle"] is False
        assert provenance["publication_status"] == "PENDING_SEPARATE_HUMAN_GOVERNANCE"
        assert after == before + 1
        assert audit_after >= audit_before + 2
        assert orphan_after == orphan_before == 21
        assert dependency["passed"] is True and audit["passed"] is True
        assert archive_hash_before == archive_hash_after

        print(json.dumps({
            "result": "PASS",
            "object_id": first.object_id,
            "version": first.version,
            "classification": metadata["classification"],
            "content_sha256": content_hash,
            "idempotent_retry_created_second_version": second.created,
            "object_versions_before_after": [before, after],
            "audit_events_before_after": [audit_before, audit_after],
            "orphan_blobs_before_after": [orphan_before, orphan_after],
            "audit_chain_pass": audit["passed"],
            "dependency_integrity_pass": dependency["passed"],
            "original_archive_unchanged": archive_hash_before == archive_hash_after,
            "note": "Synthetic fixture written only to a temporary extracted copy; never published.",
        }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
