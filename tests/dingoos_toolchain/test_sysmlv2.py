import json
from pathlib import Path
import unittest
from urllib.parse import parse_qs, urlsplit

from jsonschema import Draft202012Validator

from dingoos_toolchain.sysmlv2 import (
    SysMLV2ApiError,
    SysMLV2ReadOnlyClient,
    to_verification_gate,
)

PROJECT_ID = "046b6c7f-0b8a-43b9-b35d-6489e6daee91"
COMMIT_ID = "046b6c7f-0b8a-43b9-b35d-6489e6daee92"
ELEMENT_ID = "046b6c7f-0b8a-43b9-b35d-6489e6daee93"


class FakeResponse:
    def __init__(self, payload, *, status=200, content_type="application/json"):
        if isinstance(payload, bytes):
            self.body = payload
        else:
            self.body = json.dumps(payload, separators=(",", ":")).encode("utf-8")
        self.status = status
        self.headers = {"Content-Type": content_type}
        self.closed = False

    def getcode(self):
        return self.status

    def read(self, size=-1):
        return self.body if size < 0 else self.body[:size]

    def close(self):
        self.closed = True


class FakeOpener:
    def __init__(self, response):
        self.response = response
        self.requests = []

    def open(self, request, timeout):
        self.requests.append((request, timeout))
        return self.response


class SysMLV2AdapterTests(unittest.TestCase):
    def make_client(self, payload, **kwargs):
        response = FakeResponse(payload, **kwargs.pop("response_options", {}))
        opener = FakeOpener(response)
        client = SysMLV2ReadOnlyClient(
            "https://sysml.example.test/api",
            bearer_token="test-token",
            opener=opener,
            **kwargs,
        )
        return client, opener, response

    def test_lists_projects_with_read_only_get_and_hashes_exact_response(self):
        payload = [
            {"@id": PROJECT_ID, "@type": "Project", "name": "Vehicle Model"},
            {"@id": COMMIT_ID, "@type": "Project", "name": "Control Model"},
        ]
        client, opener, response = self.make_client(payload)
        page = client.list_projects(page_size=2)
        request, timeout = opener.requests[0]

        self.assertEqual(request.get_method(), "GET")
        self.assertEqual(request.get_header("Authorization"), "Bearer test-token")
        self.assertEqual(urlsplit(request.full_url).path, "/api/projects")
        self.assertEqual(page.items[0]["name"], "Vehicle Model")
        self.assertEqual(len(page.response_sha256), 64)
        self.assertFalse(page.last_page)
        self.assertTrue(response.closed)
        self.assertGreaterEqual(timeout, 0.1)

    def test_paginates_with_explicit_cursor_without_claiming_full_snapshot(self):
        client, opener, _ = self.make_client([{"@id": PROJECT_ID, "@type": "Project"}])
        page = client.list_projects(page_size=20, page_after="cursor + marker")
        query = parse_qs(urlsplit(opener.requests[0][0].full_url).query)
        self.assertEqual(query["page[size]"], ["20"])
        self.assertEqual(query["page[after]"], ["cursor + marker"])
        self.assertTrue(page.last_page)

    def test_lists_branches_commits_and_elements_using_uuid_scoped_routes(self):
        for method, expected_path, args in (
            ("list_branches", f"/api/projects/{PROJECT_ID}/branches", (PROJECT_ID,)),
            ("list_commits", f"/api/projects/{PROJECT_ID}/commits", (PROJECT_ID,)),
            ("list_elements", f"/api/projects/{PROJECT_ID}/commits/{COMMIT_ID}/elements", (PROJECT_ID, COMMIT_ID)),
            ("list_relationships", f"/api/projects/{PROJECT_ID}/commits/{COMMIT_ID}/elements/{ELEMENT_ID}/relationships", (PROJECT_ID, COMMIT_ID, ELEMENT_ID)),
        ):
            client, opener, _ = self.make_client([])
            getattr(client, method)(*args)
            request = opener.requests[0][0]
            self.assertEqual(request.get_method(), "GET")
            self.assertEqual(urlsplit(request.full_url).path, expected_path)

    def test_accepts_json_ld(self):
        client, _, _ = self.make_client(
            [{"@id": PROJECT_ID, "@type": "Project"}],
            response_options={"content_type": "application/ld+json; charset=utf-8"},
        )
        page = client.list_projects()
        self.assertEqual(page.content_type, "application/ld+json")

    def test_maps_to_existing_eis_verification_gate_schema(self):
        client, _, _ = self.make_client([{"@id": PROJECT_ID, "@type": "Project"}])
        page = client.list_projects()
        gate = to_verification_gate(page, subject_id=PROJECT_ID)
        schema_path = Path("schemas/dingoos/verification-gate.schema.json")
        schema = json.loads(schema_path.read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(schema)
        Draft202012Validator(schema).validate(gate)
        self.assertEqual(gate["domain"], "engineering")
        self.assertEqual(gate["result"], "PASS")
        self.assertEqual(gate["input_hashes"], [page.response_sha256])
        self.assertEqual(gate["reviewer_type"], "automated")
        self.assertTrue(gate["limitations"])

    def test_gate_discloses_that_api_pass_is_not_model_validation(self):
        client, _, _ = self.make_client([])
        gate = to_verification_gate(client.list_projects(), subject_id=PROJECT_ID)
        joined = " ".join(gate["limitations"]).lower()
        self.assertIn("not sysml textual-syntax or semantic validation", joined)
        self.assertIn("physical validation", joined)

    def test_rejects_non_https_remote_endpoint(self):
        with self.assertRaises(SysMLV2ApiError):
            SysMLV2ReadOnlyClient("http://sysml.example.test")

    def test_allows_http_only_for_explicit_loopback_testing(self):
        with self.assertRaises(SysMLV2ApiError):
            SysMLV2ReadOnlyClient("http://127.0.0.1:9000")
        client = SysMLV2ReadOnlyClient(
            "http://127.0.0.1:9000",
            allow_http_localhost=True,
            opener=FakeOpener(FakeResponse([])),
        )
        self.assertEqual(client.list_projects().items, ())

    def test_rejects_credentials_query_and_fragment_in_base_url(self):
        for url in (
            "https://user:pass@sysml.example.test",
            "https://sysml.example.test?token=abc",
            "https://sysml.example.test#fragment",
        ):
            with self.subTest(url=url), self.assertRaises(SysMLV2ApiError):
                SysMLV2ReadOnlyClient(url)

    def test_rejects_invalid_identifiers_before_network_request(self):
        client, opener, _ = self.make_client([])
        with self.assertRaises(SysMLV2ApiError):
            client.list_elements("../escape", COMMIT_ID)
        self.assertEqual(opener.requests, [])

    def test_rejects_invalid_pagination_and_control_characters(self):
        client, opener, _ = self.make_client([])
        for kwargs in (
            {"page_size": 0},
            {"page_size": True},
            {"page_size": 1001},
            {"page_after": "cursor\nInjected: header"},
        ):
            with self.subTest(kwargs=kwargs), self.assertRaises(SysMLV2ApiError):
                client.list_projects(**kwargs)
        self.assertEqual(opener.requests, [])

    def test_rejects_redirects(self):
        client, _, _ = self.make_client([], response_options={"status": 302})
        with self.assertRaisesRegex(SysMLV2ApiError, "redirects"):
            client.list_projects()

    def test_rejects_wrong_content_type_invalid_json_and_oversized_response(self):
        bad_type, _, _ = self.make_client(
            [], response_options={"content_type": "text/html"}
        )
        with self.assertRaisesRegex(SysMLV2ApiError, "Content-Type|content type"):
            bad_type.list_projects()

        invalid_json, _, _ = self.make_client(
            b"not-json", response_options={"content_type": "application/json"}
        )
        with self.assertRaisesRegex(SysMLV2ApiError, "valid UTF-8 JSON"):
            invalid_json.list_projects()

        oversized, _, _ = self.make_client(
            [{"@id": PROJECT_ID}], max_response_bytes=8
        )
        with self.assertRaisesRegex(SysMLV2ApiError, "size limit"):
            oversized.list_projects()

    def test_rejects_non_array_or_non_object_collection_payloads(self):
        object_payload, _, _ = self.make_client({"@id": PROJECT_ID})
        with self.assertRaisesRegex(SysMLV2ApiError, "JSON array"):
            object_payload.list_projects()

        scalar_item, _, _ = self.make_client([{"@id": PROJECT_ID}, "not-an-object"])
        with self.assertRaisesRegex(SysMLV2ApiError, "non-object"):
            scalar_item.list_projects()


if __name__ == "__main__":
    unittest.main()
