from __future__ import annotations

import http.client
import json
import tempfile
import threading
import unittest
from pathlib import Path
from zipfile import ZipFile
from http.server import ThreadingHTTPServer

from local_read_server import (
    STORE_PREFIX,
    _matches_query,
    _payload_text,
    extract_store_copy,
    make_handler,
)


class FakeApplication:
    def __init__(self, apps: Path):
        self.apps = apps
        self.seen_query = None

    def health(self):
        return {"status": "ok", "mode": "LOCAL_READ_ONLY_ARCHIVE_COPY"}

    def search(self, query, *, offset=0, limit=20):
        self.seen_query = query
        rows = [{"object_id": "obj-1", "version": 1, "classification": "DERIVED"}]
        return {"results": rows[offset:offset + limit], "query": query, "offset": offset, "limit": limit, "total": len(rows), "has_more": offset + limit < len(rows)}

    def read_entry(self, object_id, version):
        if object_id == "private":
            raise PermissionError()
        if object_id != "obj-1":
            raise KeyError(object_id)
        return {"object_id": object_id, "version": version, "payload": {"title": "test"}}


class LocalReadServerTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.apps = Path(self.temp.name) / "apps"
        self.apps.mkdir()
        (self.apps / "index.html").write_text("<h1>local</h1>", encoding="utf-8")
        self.app = FakeApplication(self.apps)
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(self.app))
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.port = self.server.server_address[1]

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=2)
        self.temp.cleanup()

    def request(self, method, path):
        connection = http.client.HTTPConnection("127.0.0.1", self.port, timeout=3)
        connection.request(method, path)
        response = connection.getresponse()
        body = response.read()
        connection.close()
        return response.status, response.getheader("Content-Type"), body

    def test_health_endpoint(self):
        status, content_type, body = self.request("GET", "/api/health")
        self.assertEqual(status, 200)
        self.assertIn("application/json", content_type)
        self.assertEqual(json.loads(body)["status"], "ok")

    def test_search_endpoint_passes_query_and_returns_results(self):
        status, _, body = self.request("GET", "/api/search?q=phase%20current")
        self.assertEqual(status, 200)
        self.assertEqual(self.app.seen_query, "phase current")
        self.assertEqual(len(json.loads(body)["results"]), 1)
        self.assertEqual(json.loads(body)["total"], 1)

    def test_search_pagination_rejects_invalid_bounds(self):
        self.assertEqual(self.request("GET", "/api/search?q=test&offset=-1")[0], 400)
        self.assertEqual(self.request("GET", "/api/search?q=test&limit=1000")[0], 400)

    def test_entry_endpoint_returns_exact_record(self):
        status, _, body = self.request("GET", "/api/entry?object_id=obj-1&version=1")
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(body)["object_id"], "obj-1")

    def test_entry_endpoint_fails_closed(self):
        self.assertEqual(self.request("GET", "/api/entry")[0], 400)
        self.assertEqual(self.request("GET", "/api/entry?object_id=missing&version=1")[0], 404)
        self.assertEqual(self.request("GET", "/api/entry?object_id=private&version=1")[0], 403)

    def test_write_methods_are_not_available(self):
        self.assertEqual(self.request("POST", "/api/search")[0], 405)

    def test_static_file_serving(self):
        status, _, body = self.request("GET", "/")
        self.assertEqual(status, 200)
        self.assertIn(b"<h1>local</h1>", body)

    def test_path_traversal_is_rejected(self):
        self.assertEqual(self.request("GET", "/%2e%2e/secret")[0], 400)


class ArchiveHelperTests(unittest.TestCase):
    def test_query_matching_is_case_insensitive_and_requires_all_terms(self):
        self.assertTrue(_matches_query("Ambient Coherence phase current", "phase COHERENCE"))
        self.assertFalse(_matches_query("Ambient Coherence phase current", "phase missing"))
        self.assertTrue(_matches_query("anything", ""))

    def test_payload_preview_handles_json_and_plain_text(self):
        value, title, preview = _payload_text(b'{"title":"Example","body":"A short test"}')
        self.assertEqual(title, "Example")
        self.assertEqual(preview, "A short test")
        value, title, preview = _payload_text(b"plain text payload")
        self.assertEqual(title, "")
        self.assertEqual(preview, "plain text payload")

    def test_archive_store_extracts_to_a_separate_directory(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            archive = root / "fixture.zip"
            with ZipFile(archive, "w") as zipped:
                zipped.writestr(STORE_PREFIX + "snowflake.sqlite3", b"fixture")
            destination = extract_store_copy(archive, root / "copy")
            self.assertEqual((destination / "snowflake.sqlite3").read_bytes(), b"fixture")
            self.assertEqual(archive.read_bytes()[:2], b"PK")

    def test_archive_path_traversal_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            archive = root / "malicious.zip"
            with ZipFile(archive, "w") as zipped:
                zipped.writestr(STORE_PREFIX + "snowflake.sqlite3", b"fixture")
                zipped.writestr(STORE_PREFIX + "../escape", b"not allowed")
            with self.assertRaises(ValueError):
                extract_store_copy(archive, root / "copy")


if __name__ == "__main__":
    unittest.main()
