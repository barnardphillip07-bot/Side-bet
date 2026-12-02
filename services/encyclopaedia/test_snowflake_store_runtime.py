from __future__ import annotations

import gc
import tempfile
import unittest
import warnings
from pathlib import Path

from services.encyclopaedia.snowflake_store_runtime import ClosingKnowledgeObjectStore


class TestClosingKnowledgeObjectStore(unittest.TestCase):
    def test_round_trip_integrity_and_connection_cleanup(self):
        with tempfile.TemporaryDirectory(prefix="dingoos-store-runtime-") as tmp:
            with warnings.catch_warnings(record=True) as caught:
                warnings.simplefilter("always", ResourceWarning)
                store = ClosingKnowledgeObjectStore(Path(tmp) / "store")
                receipt = store.put(
                    b"resource-safe wrapper fixture",
                    kind="RUNTIME_TEST",
                    classification="DERIVED",
                    principal="test",
                )
                self.assertEqual(
                    store.get(receipt.object_id, receipt.version, principal="test"),
                    b"resource-safe wrapper fixture",
                )
                self.assertTrue(store.verify_audit_chain()["passed"])
                self.assertTrue(store.dependency_integrity_report()["passed"])
                self.assertEqual(store.storage_report()["object_versions"], 1)
                del store
                gc.collect()
            leaks = [w for w in caught if issubclass(w.category, ResourceWarning)]
            self.assertEqual(leaks, [], "SQLite connections must close after each store operation")

    def test_connection_closes_after_exception(self):
        with tempfile.TemporaryDirectory(prefix="dingoos-store-runtime-") as tmp:
            store = ClosingKnowledgeObjectStore(Path(tmp) / "store")
            conn = store._connect()
            with self.assertRaisesRegex(RuntimeError, "rollback fixture"):
                with conn as db:
                    db.execute("SELECT 1")
                    raise RuntimeError("rollback fixture")
            with self.assertRaises(Exception):
                conn.execute("SELECT 1")
            del store


if __name__ == "__main__":
    unittest.main()
