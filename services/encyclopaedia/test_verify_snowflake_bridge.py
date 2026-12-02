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
