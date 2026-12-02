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


def orphan_blob_snapshot(store, store_root: Path) -> dict[str, str]:
    """Map every scanner-reported orphan identity to its actual on-disk SHA-256.

    The identity is the store-relative path, optionally prefixed by a stable
    blob_id/id supplied by scan_storage(). Paths must resolve inside the copied
    store and exist as regular files. Unknown scanner shapes fail closed rather
    than silently reducing the comparison to a count.
    """
    report = store.scan_storage()
    if not isinstance(report, dict) or not isinstance(report.get("orphan_blobs"), list):
        raise TypeError("scan_storage() must return an orphan_blobs list")

    root = store_root.resolve(strict=True)
    snapshot: dict[str, str] = {}
    for orphan in report["orphan_blobs"]:
        stable_id = None
        if isinstance(orphan, (str, Path)):
            raw_path = orphan
        elif isinstance(orphan, dict):
            raw_path = next(
                (orphan[key] for key in ("path", "blob_path", "file_path", "relative_path")
                 if orphan.get(key) is not None),
                None,
            )
            stable_id = orphan.get("blob_id", orphan.get("id"))
        else:
            raw_path = getattr(orphan, "path", None)
            stable_id = getattr(orphan, "blob_id", getattr(orphan, "id", None))

        if not isinstance(raw_path, (str, Path)) or not str(raw_path):
            raise TypeError(f"Unsupported orphan blob record: {orphan!r}")

        candidate = Path(raw_path)
        if not candidate.is_absolute():
            candidate = root / candidate
        resolved = candidate.resolve(strict=True)
        try:
            relative = resolved.relative_to(root).as_posix()
        except ValueError as exc:
            raise ValueError(f"Orphan blob escapes temporary store: {raw_path}") from exc
        if not resolved.is_file():
            raise ValueError(f"Orphan blob is not a regular file: {raw_path}")

        identity = f"{stable_id}:{relative}" if stable_id is not None else relative
        if identity in snapshot:
            raise ValueError(f"Duplicate orphan blob identity from scan_storage(): {identity}")
        snapshot[identity] = hashlib.sha256(resolved.read_bytes()).hexdigest()

    return dict(sorted(snapshot.items()))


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
        before_orphan_snapshot = orphan_blob_snapshot(store, copied_root)
        before_orphans = len(before_orphan_snapshot)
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
        after_orphan_snapshot = orphan_blob_snapshot(store, copied_root)
        after_orphans = len(after_orphan_snapshot)
        archive_after = hashlib.sha256(args.archive.read_bytes()).hexdigest()

        assert entry.plaintext_sha256 == readable["plaintext_sha256"]
        assert before_objects == after_objects, "read-only bridge changed object-version count"
        assert after_audit == before_audit + 1, "get() should append exactly one read audit event"
        assert before_orphan_snapshot == after_orphan_snapshot, (
            "read-only bridge changed orphan blob identities or content hashes"
        )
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
            "orphan_blob_identity_sha256_before_after": {
                "before": before_orphan_snapshot,
                "after": after_orphan_snapshot,
            },
            "orphan_blob_identity_sha256_unchanged": (
                before_orphan_snapshot == after_orphan_snapshot
            ),
            "audit_chain_pass": integrity["audit_chain"]["passed"],
            "dependency_integrity_pass": integrity["dependency_integrity"]["passed"],
            "source_archive_mutated": False,
            "note": "All object-store reads ran against a temporary extracted copy; the source ZIP was unchanged.",
        }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
