#!/usr/bin/env python3
"""Reproducible, read-only Advanced POC check against the recovered v0.11.0 archive.

This command extracts only a disposable copy of the object store. It reads every
visible catalogued object version through the existing read-only bridge, rebuilds
the existing deterministic discovery projection twice, and proves that canonical
rows, dependency edges, historical audit events, orphan identities/hashes and the
source ZIP remain unchanged. Expected get() audit events are confined to the
temporary copy.

Example:
  python services/encyclopaedia/verify_advanced_poc_archive.py \
    --archive /secure/path/dingoos_knowledge_snowflake_v0.11.0.zip \
    --snowflake-source /secure/path/extracted-v0.11.0/src

The archive is owner-controlled input. Do not commit it or its protected source
material into this repository. This check is not a live Supabase/authentication
test and does not perform writes to the canonical archive.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import tempfile
from pathlib import Path
from zipfile import ZipFile

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT))

from services.encyclopaedia.verify_snowflake_bridge import (
    audit_event_snapshot,
    canonical_record_snapshot,
    extract_store_copy,
    orphan_blob_snapshot,
)


def _entry_query(entry) -> str:
    """Use the same title precedence as the existing discovery projection."""
    try:
        payload = entry.json_payload()
    except (UnicodeDecodeError, json.JSONDecodeError, ValueError):
        payload = None
    if isinstance(payload, dict):
        title = payload.get("title") or payload.get("name")
    else:
        title = None
    if not title and isinstance(entry.provenance, dict):
        title = entry.provenance.get("title")
    return str(title or entry.object_id).strip()


def _search(entries, query: str):
    return search_entries(entries, query, limit=max(1, len(entries)))


def _replay_discovery(entries, queries):
    """Run discovery twice with one identical, complete result limit."""
    replay_limit = max(1, len(entries))
    first = {
        query: _normalise_hits(
            search_entries(entries, query, limit=replay_limit)
        )
        for query in queries
    }
    second = {
        query: _normalise_hits(
            search_entries(entries, query, limit=replay_limit)
        )
        for query in queries
    }
    return first, second


def _normalise_hits(hits) -> list[dict]:
    return [
        {
            "object_id": hit.pointer.object_id,
            "version": hit.pointer.version,
            "sha256": hit.pointer.sha256,
            "title": hit.title,
            "kind": hit.kind,
            "classification": hit.classification,
            "score": hit.score,
            "reasons": list(hit.reasons),
        }
        for hit in hits
    ]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", required=True, type=Path)
    parser.add_argument("--snowflake-source", required=True, type=Path)
    args = parser.parse_args()

    if not args.archive.is_file():
        parser.error("archive file does not exist")
    package_root = args.snowflake_source.resolve()
    if not (package_root / "dingoos_ai_math" / "object_store.py").is_file():
        parser.error("--snowflake-source must point to the extracted v0.11.0 src directory")

    with ZipFile(args.archive) as zipped:
        bad_member = zipped.testzip()
        if bad_member is not None:
            raise ValueError(f"Archive CRC check failed for member: {bad_member}")
        zip_member_count = len(zipped.infolist())

    archive_bytes = args.archive.read_bytes()
    archive_before = hashlib.sha256(archive_bytes).hexdigest()
    sys.path.insert(0, str(package_root))

    from services.encyclopaedia.snowflake_store_runtime import (
        ClosingKnowledgeObjectStore,
    )
    from services.encyclopaedia.snowflake_encyclopaedia_bridge import (
        ReadOnlySnowflakeBridge,
    )
    from services.encyclopaedia.discovery import search_entries

    with tempfile.TemporaryDirectory(prefix="dingoos-advanced-poc-") as tmp:
        store_root = extract_store_copy(
            args.archive, Path(tmp) / "knowledge-object-store"
        )
        store = ClosingKnowledgeObjectStore(store_root)
        before_records = canonical_record_snapshot(store)
        before_audit = audit_event_snapshot(store)
        before_orphans = orphan_blob_snapshot(store, store_root)
        before_dependencies = store.dependency_integrity_report()

        bridge = ReadOnlySnowflakeBridge(
            store, archive_bytes, principal="local-system"
        )
        listed = list(bridge.list_entries())
        if not listed:
            raise RuntimeError("No visible catalogued Snowflake object versions found")

        entries = []
        for item in listed:
            if item.get("protected"):
                continue
            entries.append(
                bridge.read_entry(item["object_id"], int(item["version"]))
            )
        if not entries:
            raise RuntimeError("No readable unprotected catalogued versions found")

        # Every query is based on the title the projection itself will index.
        # A result must point back to the exact object version and payload digest.
        queries = sorted({_entry_query(entry) for entry in entries if _entry_query(entry)})
        if not queries:
            raise RuntimeError("No deterministic discovery queries could be derived")

        first_pass, second_pass = _replay_discovery(entries, queries)
        if first_pass != second_pass:
            raise AssertionError("Discovery replay is not deterministic")

        indexed = {
            (entry.object_id, int(entry.version)): entry.plaintext_sha256
            for entry in entries
        }
        for query, hits in first_pass.items():
            if not hits:
                raise AssertionError(f"Discovery returned no result for source title: {query}")
        for entry in entries:
            hits = _search(entries, _entry_query(entry))
            if not any(
                hit.pointer.object_id == entry.object_id
                and hit.pointer.version == int(entry.version)
                and hit.pointer.sha256 == entry.plaintext_sha256
                for hit in hits
            ):
                raise AssertionError(
                    f"Exact source version/digest not discoverable: "
                    f"{entry.object_id}@{entry.version}"
                )

        integrity = bridge.integrity_report()
        after_records = canonical_record_snapshot(store)
        after_audit = audit_event_snapshot(store)
        after_orphans = orphan_blob_snapshot(store, store_root)
        after_dependencies = store.dependency_integrity_report()
        archive_after = hashlib.sha256(args.archive.read_bytes()).hexdigest()

        appended = after_audit[len(before_audit):]
        expected_reads = {
            (entry.object_id, int(entry.version)) for entry in entries
        }
        actual_reads = {
            (event["object_id"], int(event["version"]))
            for event in appended
            if event.get("action") == "get"
            and event.get("outcome") == "success"
            and event.get("principal") == "local-system"
        }

        assert before_records == after_records, (
            "Read/discovery changed canonical object-version rows or dependency edges"
        )
        assert before_audit == after_audit[:len(before_audit)], (
            "Historical audit prefix changed"
        )
        assert len(appended) == len(entries), (
            "Unexpected audit side effects: expected one get event per readable version"
        )
        assert actual_reads == expected_reads, (
            "Read audit events do not correspond exactly to the retrieved versions"
        )
        assert before_orphans == after_orphans, (
            "Read/discovery changed orphan blob identities or content hashes"
        )
        assert before_dependencies == after_dependencies
        assert before_dependencies.get("passed") is True
        assert integrity["audit_chain"].get("passed") is True
        assert integrity["dependency_integrity"].get("passed") is True
        assert archive_before == archive_after, "Source archive bytes changed"

        print(json.dumps({
            "result": "PASS",
            "archive_sha256": archive_before,
            "zip_member_count": zip_member_count,
            "zip_crc_check_passed": True,
            "visible_catalogued_versions": len(listed),
            "readable_versions": len(entries),
            "deterministic_queries": len(queries),
            "discovery_replay_identical": True,
            "every_readable_version_resolves_by_exact_id_version_digest": True,
            "canonical_object_and_dependency_rows_unchanged": True,
            "historical_audit_prefix_unchanged": True,
            "expected_temporary_read_events": len(appended),
            "orphan_identity_and_content_hash_map_unchanged": True,
            "audit_chain_passed": True,
            "dependency_integrity_passed": True,
            "source_archive_unchanged": True,
            "scope": "ISOLATED_ARCHIVE_REPRODUCTION_NOT_LIVE_APPLICATION_OR_AUTH_TEST",
        }, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
