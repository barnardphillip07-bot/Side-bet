#!/usr/bin/env python3
"""Verify the read-only Encyclopaedia bridge against the recovered v0.11.0 store.

Example:
  python services/encyclopaedia/verify_snowflake_bridge.py \
    --archive /path/to/dingoos_knowledge_snowflake_v0.11.0.zip \
    --snowflake-source /path/to/extracted/v0.11.0/src

The script extracts only the archived object-store directory to a temporary copy.
The source ZIP is never modified. A normal get() appends one read-access audit
event to the temporary copy; it must not change object versions or orphan blobs.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import tempfile
from pathlib import Path
from zipfile import ZipFile


def extract_store_copy(archive: Path, destination: Path) -> Path:
    prefix = "dingoos_knowledge_snowflake_v0.11.0/dingoos-integrated-data/knowledge-object-store/"
    destination.mkdir(parents=True, exist_ok=True)
    with ZipFile(archive) as zipped:
        for info in zipped.infolist():
            if not info.filename.startswith(prefix):
                continue
            relative = info.filename[len(prefix):]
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
    package_root = args.snowflake_source.resolve()
    if not (package_root / "dingoos_ai_math" / "object_store.py").is_file():
        parser.error("--snowflake-source must point to the extracted v0.11.0 src directory")

    repo_root = Path(__file__).resolve().parents[2]
    sys.path.insert(0, str(repo_root))
    sys.path.insert(0, str(package_root))

    from services.encyclopaedia.snowflake_store_runtime import ClosingKnowledgeObjectStore as KnowledgeObjectStore
    from services.encyclopaedia.snowflake_encyclopaedia_bridge import (
        ReadOnlySnowflakeBridge,
    )

    archive_before = hashlib.sha256(args.archive.read_bytes()).hexdigest()
    with tempfile.TemporaryDirectory(prefix="dingoos-encyclopaedia-bridge-") as tmp:
        copied_root = extract_store_copy(args.archive, Path(tmp) / "knowledge-object-store")
        store = KnowledgeObjectStore(copied_root)

        before_objects = store.storage_report()["object_versions"]
        before_audit = store.verify_audit_chain()["checked"]
        before_orphans = len(store.scan_storage()["orphan_blobs"])
        before_dependencies = store.dependency_integrity_report()

        bridge = ReadOnlySnowflakeBridge(
            store, args.archive.read_bytes(), principal="local-system"
        )
        entries = bridge.list_entries()
        readable = next((item for item in entries if not item.get("protected")), None)
        if readable is None:
            raise RuntimeError("No unprotected catalogued object is available for the read-path test")

        entry = bridge.read_entry(readable["object_id"], int(readable["version"]))
        integrity = bridge.integrity_report()
        after_objects = store.storage_report()["object_versions"]
        after_audit = store.verify_audit_chain()["checked"]
        after_orphans = len(store.scan_storage()["orphan_blobs"])
        archive_after = hashlib.sha256(args.archive.read_bytes()).hexdigest()

        assert entry.plaintext_sha256 == readable["plaintext_sha256"]
        assert before_objects == after_objects, "read-only bridge changed object-version count"
        assert after_audit == before_audit + 1, "get() should append exactly one read audit event"
        assert before_orphans == after_orphans, "read-only bridge changed orphan blob count"
        assert before_dependencies["passed"] is True
        assert integrity["audit_chain"]["passed"] is True
        assert integrity["dependency_integrity"]["passed"] is True
        assert archive_before == archive_after, "source ZIP bytes changed"

        print(json.dumps({
            "result": "PASS",
            "archive_sha256": bridge.archive_sha256,
            "catalogued_objects": len(entries),
            "read_object_id": entry.object_id,
            "read_version": entry.version,
            "kind": entry.kind,
            "classification": entry.classification,
            "payload_bytes": len(entry.payload),
            "object_versions_before_after": [before_objects, after_objects],
            "audit_events_before_after": [before_audit, after_audit],
            "orphan_blobs_before_after": [before_orphans, after_orphans],
            "audit_chain_pass": integrity["audit_chain"]["passed"],
            "dependency_integrity_pass": integrity["dependency_integrity"]["passed"],
            "source_archive_mutated": False,
            "note": "All object-store reads ran against a temporary extracted copy; the source ZIP was unchanged.",
        }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
