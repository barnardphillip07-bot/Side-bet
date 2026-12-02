from __future__ import annotations

import gc
import tempfile
import unittest
import warnings
from pathlib import Path

from services.encyclopaedia.snowflake_store_runtime import connect_sqlite


class TestClosingSQLiteRuntime(unittest.TestCase):
    def test_connection_closes_after_normal_context(self):
        with tempfile.TemporaryDirectory(prefix="dingoos-store-runtime-") as tmp:
            with warnings.catch_warnings(record=True) as caught:
                warnings.simplefilter("always", ResourceWarning)
                with connect_sqlite(Path(tmp) / "store.sqlite3") as db:
                    db.execute("CREATE TABLE fixture (value TEXT)")
                    db.execute("INSERT INTO fixture VALUES ('ok')")
                gc.collect()
            leaks = [w for w in caught if issubclass(w.category, ResourceWarning)]
            self.assertEqual(leaks, [], "SQLite connections must close after normal exit")

    def test_connection_closes_after_exception(self):
        with tempfile.TemporaryDirectory(prefix="dingoos-store-runtime-") as tmp:
            conn = connect_sqlite(Path(tmp) / "store.sqlite3")
            with self.assertRaisesRegex(RuntimeError, "rollback fixture"):
                with conn as db:
                    db.execute("CREATE TABLE fixture (value TEXT)")
                    raise RuntimeError("rollback fixture")
            with self.assertRaises(Exception):
                conn.execute("SELECT 1")


if __name__ == "__main__":
    unittest.main()
