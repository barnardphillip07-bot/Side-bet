#!/usr/bin/env python3
"""Run an isolated read-only Encyclopaedia bridge contract against Snowflake v0.11.0.

Example:
  python services/encyclopaedia/verify_snowflake_bridge.py \
    --archive /path/to/dingoos_knowledge_snowflake_v0.11.0.zip \
    --snowflake-source /path/to/extracted/v0.11.0/src
The archive is read only. All writes in this harness go to a disposable scratch store.
"""
from __future__ import annotations

import argparse
import json
import sys
import tempfile
from pathlib import Path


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

    from dingoos_ai_math.object_store import KnowledgeObjectStore
    from services.encyclopaedia.snowflake_encyclopaedia_bridge import (
        ReadOnlySnowflakeBridge,
    )

    archive_bytes = args.archive.read_bytes()
    with tempfile.TemporaryDirectory(prefix="dingoos-encyclopaedia-bridge-") as tmp:
        store = KnowledgeObjectStore(Path(tmp) / "scratch-store")
        payload = json.dumps(
            {"title": "Bridge contract test", "body": "Scratch-only read-path check."},
            sort_keys=True,
            separators=(",", ":"),
        ).encode("utf-8")
        receipt = store.put(
            payload,
            kind="ENCYCLOPAEDIA_ENTRY",
            classification="DERIVED",
            media_type="application/json",
            provenance={"origin": "TEST_FIXTURE", "status": "NOT_CANONICAL"},
            dependencies=(),
            principal="bridge-contract-test",
        )

        before = store.storage_report()["object_versions"]
        bridge = ReadOnlySnowflakeBridge(
            store, archive_bytes, principal="bridge-contract-test"
        )
        listed = bridge.list_entries()
        entry = bridge.read_entry(receipt.object_id, receipt.version)
        after = store.storage_report()["object_versions"]
        integrity = bridge.integrity_report()

        assert any(x["object_id"] == receipt.object_id for x in listed)
        assert entry.payload == payload
        assert entry.plaintext_sha256 == receipt.plaintext_sha256
        assert entry.kind == "ENCYCLOPAEDIA_ENTRY"
        assert entry.classification == "DERIVED"
        assert entry.provenance["origin"] == "TEST_FIXTURE"
        assert before == after, "read-only bridge changed canonical object-version count"
        assert integrity["audit_chain"]["passed"] is True
        assert integrity["dependency_integrity"]["passed"] is True

        print(json.dumps({
            "result": "PASS",
            "archive_sha256": bridge.archive_sha256,
            "object_id": entry.object_id,
            "version": entry.version,
            "content_sha256": entry.plaintext_sha256,
            "object_versions_before": before,
            "object_versions_after": after,
            "audit_chain": integrity["audit_chain"],
            "dependency_integrity": integrity["dependency_integrity"],
            "note": "Scratch-only object; source archive and canonical source store were not modified.",
        }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
