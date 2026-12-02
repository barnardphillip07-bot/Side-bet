from __future__ import annotations

import json
import unittest
from urllib.parse import parse_qs, urlsplit

from services.encyclopaedia.supabase_read_repository import (
    SupabaseRestReadRepository,
)


class TestSupabaseRestReadRepository(unittest.TestCase):
    def setUp(self):
        self.calls = []

        def transport(url, headers):
            self.calls.append((url, dict(headers)))
            path = urlsplit(url).path
            if path.endswith("/cg_profiles"):
                return json.dumps([{"user_id":"u1","role":"participant","status":"active"}]).encode()
            if path.endswith("/cg_emergent_contributions"):
                return json.dumps([{"contribution_id":"c1","current_version":2,"status":"review"}]).encode()
            return json.dumps([{
                "contribution_id":"c1","version_number":2,"contributor_id":"u1",
                "content":"original body","content_sha256":"a"*64,
                "c4po_brief_json":"{}","c4po_brief_sha256":"b"*64
            }]).encode()

        self.repo = SupabaseRestReadRepository(
            supabase_url="https://project.supabase.co",
            publishable_key="sb_publishable_test",
            access_token="user-jwt-not-service-role",
            transport=transport,
        )

    def test_reads_profile_contribution_and_exact_version_using_user_jwt(self):
        self.assertEqual(self.repo.get_active_profile("u1")["status"], "active")
        self.assertEqual(self.repo.get_contribution("c1")["current_version"], 2)
        version = self.repo.get_contribution_version("c1", 2)
        self.assertEqual(version["version_number"], 2)
        self.assertEqual(len(self.calls), 3)
        for url, headers in self.calls:
            self.assertEqual(headers["Authorization"], "Bearer user-jwt-not-service-role")
            self.assertEqual(headers["apikey"], "sb_publishable_test")
            self.assertNotIn("service_role", headers["Authorization"])
            self.assertEqual(parse_qs(urlsplit(url).query)["select"], [
                "user_id,role,status"
            ] if urlsplit(url).path.endswith("/cg_profiles") else parse_qs(urlsplit(url).query)["select"])

    def test_uses_exact_contribution_and_version_filters(self):
        self.repo.get_contribution_version("c1", 2)
        query = parse_qs(urlsplit(self.calls[-1][0]).query)
        self.assertEqual(query["contribution_id"], ["eq.c1"])
        self.assertEqual(query["version_number"], ["eq.2"])

    def test_rejects_non_supabase_or_non_https_host(self):
        with self.assertRaisesRegex(ValueError, "HTTPS on a supabase.co host"):
            SupabaseRestReadRepository(
                supabase_url="http://attacker.example",
                publishable_key="public",
                access_token="user-token",
                transport=lambda *_: b"[]",
            )

    def test_rejects_missing_credentials(self):
        with self.assertRaisesRegex(ValueError, "publishable key and user access token"):
            SupabaseRestReadRepository(
                supabase_url="https://project.supabase.co",
                publishable_key="",
                access_token="",
                transport=lambda *_: b"[]",
            )


if __name__ == "__main__":
    unittest.main()
