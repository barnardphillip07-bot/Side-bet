from __future__ import annotations

import hashlib
import sqlite3
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

from services.encyclopaedia.verify_snowflake_bridge import (
    canonical_record_snapshot,
    orphan_blob_snapshot,
)


def _create_canonical_fixture(db_path: Path) -> None:
    with sqlite3.connect(db_path) as db:
        db.executescript("""
            CREATE TABLE object_versions (
                object_id TEXT NOT NULL,
                version INTEGER NOT NULL,
                kind TEXT NOT NULL,
                classification TEXT NOT NULL,
                plaintext_sha256 TEXT NOT NULL,
                stored_sha256 TEXT NOT NULL,
                PRIMARY KEY (object_id, version)
            );
            CREATE TABLE dependency_edges (
                object_id TEXT NOT NULL,
                version INTEGER NOT NULL,
                dependency_id TEXT NOT NULL,
                dependency_version INTEGER NOT NULL,
                PRIMARY KEY (object_id, version, dependency_id)
            );
            INSERT INTO object_versions VALUES
                ('OBJ-A', 1, 'ENTRY', 'PROPOSED', 'plain-a', 'stored-a'),
                ('OBJ-B', 1, 'ENTRY', 'RELEASED', 'plain-b', 'stored-b');
            INSERT INTO dependency_edges VALUES ('OBJ-B', 1, 'OBJ-A', 1);
        """)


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

    def test_resolves_scan_storage_paths_from_store_blob_directory(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            blob_root = root / "objects"
            nested = blob_root / "01"
            nested.mkdir(parents=True)
            blob = nested / "orphan.blob"
            blob.write_bytes(b"actual Snowflake blob-root layout")

            class Store:
                blobs = blob_root

                def scan_storage(self):
                    return {"orphan_blobs": ["01/orphan.blob"]}

            result = orphan_blob_snapshot(Store(), root)
            self.assertEqual(result, {
                "01/orphan.blob": hashlib.sha256(b"actual Snowflake blob-root layout").hexdigest()
            })

    def test_rejects_blob_directory_outside_temporary_store(self):
        with tempfile.TemporaryDirectory() as tmp, tempfile.TemporaryDirectory() as outside:
            class Store:
                blobs = Path(outside)

                def scan_storage(self):
                    return {"orphan_blobs": []}

            with self.assertRaisesRegex(ValueError, "Blob directory escapes temporary store"):
                orphan_blob_snapshot(Store(), Path(tmp))

    def test_rejects_paths_outside_the_temporary_store(self):
        with tempfile.TemporaryDirectory() as tmp, tempfile.TemporaryDirectory() as outside:
            outside_blob = Path(outside) / "orphan.blob"
            outside_blob.write_bytes(b"must not be followed")

            class Store:
                def scan_storage(self):
                    return {"orphan_blobs": [str(outside_blob)]}

            with self.assertRaisesRegex(ValueError, "escapes temporary blob directory"):
                orphan_blob_snapshot(Store(), Path(tmp))

    def test_fails_closed_on_unknown_scanner_record_shape(self):
        with tempfile.TemporaryDirectory() as tmp:
            class Store:
                def scan_storage(self):
                    return {"orphan_blobs": [{"unknown": "record"}]}

            with self.assertRaises(TypeError):
                orphan_blob_snapshot(Store(), Path(tmp))


class TestCanonicalRecordSnapshot(unittest.TestCase):
    def test_hashes_complete_object_version_rows_not_only_counts(self):
        with tempfile.TemporaryDirectory() as tmp:
            db_path = Path(tmp) / "snowflake.sqlite3"
            _create_canonical_fixture(db_path)
            store = SimpleNamespace(db_path=db_path)

            before = canonical_record_snapshot(store)
            with sqlite3.connect(db_path) as db:
                db.execute(
                    "UPDATE object_versions SET classification='QUARANTINED' "
                    "WHERE object_id='OBJ-A' AND version=1"
                )
            after = canonical_record_snapshot(store)

            self.assertEqual(len(before["object_versions"]), len(after["object_versions"]))
            self.assertNotEqual(before["object_versions"], after["object_versions"])

    def test_detects_dependency_edge_substitution_at_same_count(self):
        with tempfile.TemporaryDirectory() as tmp:
            db_path = Path(tmp) / "snowflake.sqlite3"
            _create_canonical_fixture(db_path)
            store = SimpleNamespace(db_path=db_path)

            before = canonical_record_snapshot(store)
            with sqlite3.connect(db_path) as db:
                db.execute("DELETE FROM dependency_edges")
                db.execute(
                    "INSERT INTO dependency_edges VALUES ('OBJ-B', 1, 'OBJ-C', 1)"
                )
            after = canonical_record_snapshot(store)

            self.assertEqual(len(before["dependency_edges"]), len(after["dependency_edges"]))
            self.assertNotEqual(before["dependency_edges"], after["dependency_edges"])

    def test_snapshot_uses_read_only_database_access(self):
        with tempfile.TemporaryDirectory() as tmp:
            db_path = Path(tmp) / "snowflake.sqlite3"
            _create_canonical_fixture(db_path)
            store = SimpleNamespace(db_path=db_path)
            before_bytes = hashlib.sha256(db_path.read_bytes()).hexdigest()

            canonical_record_snapshot(store)

            after_bytes = hashlib.sha256(db_path.read_bytes()).hexdigest()
            self.assertEqual(before_bytes, after_bytes)

    def test_missing_canonical_table_fails_closed(self):
        with tempfile.TemporaryDirectory() as tmp:
            db_path = Path(tmp) / "snowflake.sqlite3"
            with sqlite3.connect(db_path) as db:
                db.execute(
                    "CREATE TABLE object_versions (object_id TEXT, version INTEGER)"
                )
            with self.assertRaises(sqlite3.OperationalError):
                canonical_record_snapshot(SimpleNamespace(db_path=db_path))


if __name__ == "__main__":
    unittest.main()
