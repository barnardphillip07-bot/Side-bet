#!/usr/bin/env python3
"""Verify the read-only Encyclopaedia bridge against the recovered v0.11.0 store.

Example:
  python services/encyclopaedia/verify_snowflake_bridge.py \
    --archive /path/to/dingoos_knowledge_snowflake_v0.11.0.zip \
    --snowflake-source /path/to/extracted/v0.11.0/src

The script extracts only the archived object-store directory to a temporary copy.
The source ZIP is never modified. A normal get() appends one read-access audit
event to the temporary copy; it must not change canonical object/dependency
records or orphan blobs.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sqlite3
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


def _canonical_row_map(rows, identity_fields: tuple[str, ...], table: str) -> dict[str, str]:
    result: dict[str, str] = {}
    for row in rows:
        identity = ":".join(str(row[field]) for field in identity_fields)
        if identity in result:
            raise ValueError(f"Duplicate canonical identity in {table}: {identity}")
        payload = json.dumps(
            row, sort_keys=True, ensure_ascii=False, separators=(",", ":")
        ).encode("utf-8")
        result[identity] = hashlib.sha256(payload).hexdigest()
    return dict(sorted(result.items()))


def canonical_record_snapshot(store) -> dict[str, dict[str, str]]:
    """Hash every canonical object-version and dependency row through SQLite read-only.

    Counts alone cannot detect same-count record substitution or metadata changes.
    This captures the complete persisted row for each immutable object version and
    each normalized dependency edge. Missing/unknown schema fails closed.
    """
    db_uri = store.db_path.resolve().as_uri() + "?mode=ro"
    with sqlite3.connect(db_uri, uri=True) as db:
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA query_only=ON")
        object_rows = [
            dict(row) for row in db.execute(
                "SELECT * FROM object_versions ORDER BY object_id, version"
            ).fetchall()
        ]
        dependency_rows = [
            dict(row) for row in db.execute(
                "SELECT * FROM dependency_edges "
                "ORDER BY object_id, version, dependency_id, dependency_version"
            ).fetchall()
        ]

    return {
        "object_versions": _canonical_row_map(
            object_rows, ("object_id", "version"), "object_versions"
        ),
        "dependency_edges": _canonical_row_map(
            dependency_rows,
            ("object_id", "version", "dependency_id", "dependency_version"),
            "dependency_edges",
        ),
    }


def audit_event_snapshot(store) -> list[dict]:
    """Return the complete ordered audit history without opening a write connection."""
    db_uri = store.db_path.resolve().as_uri() + "?mode=ro"
    with sqlite3.connect(db_uri, uri=True) as db:
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA query_only=ON")
        return [
            dict(row) for row in db.execute(
                "SELECT * FROM audit_events ORDER BY rowid"
            ).fetchall()
        ]


def orphan_blob_snapshot(store, store_root: Path) -> dict[str, str]:
    """Map every scanner-reported orphan identity to its actual on-disk SHA-256.

    KnowledgeObjectStore.scan_storage() returns paths relative to store.blobs,
    not the database/store root. The blob directory is therefore the resolution
    root. It must remain inside the supplied temporary store root. Scanner records
    may carry a stable blob_id/id; unknown shapes fail closed.
    """
    report = store.scan_storage()
    if not isinstance(report, dict) or not isinstance(report.get("orphan_blobs"), list):
        raise TypeError("scan_storage() must return an orphan_blobs list")

    store_root_resolved = store_root.resolve(strict=True)
    blob_root = Path(getattr(store, "blobs", store_root_resolved)).resolve(strict=True)
    try:
        blob_root.relative_to(store_root_resolved)
    except ValueError as exc:
        raise ValueError("Blob directory escapes temporary store") from exc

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
            candidate = blob_root / candidate
        resolved = candidate.resolve(strict=True)
        try:
            relative = resolved.relative_to(blob_root).as_posix()
        except ValueError as exc:
            raise ValueError(f"Orphan blob escapes temporary blob directory: {raw_path}") from exc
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

        before_records = canonical_record_snapshot(store)
        before_audit_events = audit_event_snapshot(store)
        before_objects = len(before_records["object_versions"])
        before_audit = len(before_audit_events)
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
        after_records = canonical_record_snapshot(store)
        after_audit_events = audit_event_snapshot(store)
        after_objects = len(after_records["object_versions"])
        after_audit = len(after_audit_events)
        after_orphan_snapshot = orphan_blob_snapshot(store, copied_root)
        after_orphans = len(after_orphan_snapshot)
        archive_after = hashlib.sha256(args.archive.read_bytes()).hexdigest()

        appended_events = after_audit_events[len(before_audit_events):]
        assert entry.plaintext_sha256 == readable["plaintext_sha256"]
        assert before_objects == after_objects, "read-only bridge changed object-version count"
        assert before_records == after_records, (
            "read-only bridge changed canonical object-version records or dependency edges"
        )
        assert len(appended_events) == 1, "get() should append exactly one read audit event"
        read_event = appended_events[0]
        assert after_audit == before_audit + 1
        assert after_audit_events[:len(before_audit_events)] == before_audit_events, (
            "read path altered or truncated historical audit events"
        )
        assert read_event["action"] == "get", "unexpected audit action appended by read path"
        assert read_event["object_id"] == entry.object_id
        assert int(read_event["version"]) == entry.version
        assert read_event["outcome"] == "success"
        assert read_event["principal"] == "local-system"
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
            "canonical_object_version_records_unchanged": (
                before_records["object_versions"] == after_records["object_versions"]
            ),
            "dependency_edge_records_unchanged": (
                before_records["dependency_edges"] == after_records["dependency_edges"]
            ),
            "audit_events_before_after": [before_audit, after_audit],
            "historical_audit_prefix_unchanged": (
                after_audit_events[:len(before_audit_events)] == before_audit_events
            ),
            "appended_read_event": {
                "action": read_event["action"],
                "object_id": read_event["object_id"],
                "version": read_event["version"],
                "outcome": read_event["outcome"],
                "principal": read_event["principal"],
            },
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
