"""Read-only runtime security contract for the deployed under-16 learner surface.

These checks verify technical controls only. They do not determine statutory
service classification or certify legal, privacy, safeguarding, or accessibility
compliance.
"""
import os
import unittest

from playwright.sync_api import sync_playwright


BASE_URL = os.environ.get(
    "STUDY_BUDDY_DEPLOYED_URL",
    "https://aoddewfkyzpmljxhzzca.supabase.co/functions/v1/study-buddy-poc/study-buddy/",
)


class DeployedYouthSecurityContract(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.playwright = sync_playwright().start()
        cls.request = cls.playwright.request.new_context()

    @classmethod
    def tearDownClass(cls):
        cls.request.dispose()
        cls.playwright.stop()

    def test_learner_document_has_security_and_privacy_headers(self):
        response = self.request.get(BASE_URL, timeout=60000)
        self.assertEqual(response.status, 200)
        headers = {key.lower(): value for key, value in response.headers.items()}

        self.assertIn("text/html", headers.get("content-type", "").lower())
        self.assertEqual(headers.get("x-content-type-options"), "nosniff")
        self.assertEqual(headers.get("x-frame-options"), "DENY")
        self.assertEqual(headers.get("referrer-policy"), "no-referrer")

        permissions = headers.get("permissions-policy", "").replace(" ", "")
        self.assertIn("camera=()", permissions)
        self.assertIn("microphone=()", permissions)
        self.assertIn("geolocation=()", permissions)

        csp = headers.get("content-security-policy", "")
        self.assertIn("default-src 'self'", csp)
        self.assertIn("frame-ancestors 'none'", csp)
        self.assertIn("base-uri 'self'", csp)
        self.assertIn("form-action 'self'", csp)
        self.assertEqual(headers.get("cache-control"), "no-store")

    def test_static_learner_route_rejects_all_mutating_http_methods(self):
        for method in ("POST", "PUT", "PATCH", "DELETE"):
            with self.subTest(method=method):
                response = self.request.fetch(
                    BASE_URL,
                    method=method,
                    timeout=30000,
                )
                self.assertEqual(
                    response.status,
                    405,
                    method + " must not be accepted by the static learner asset route.",
                )
                self.assertEqual(response.headers.get("allow"), "GET, HEAD")

    def test_public_learner_surface_does_not_expose_social_networking_controls(self):
        response = self.request.get(BASE_URL, timeout=60000)
        self.assertEqual(response.status, 200)
        html = response.text().lower()

        # The Study Buddy surface is an education workspace, not a public social feed.
        # These assertions are intentionally limited to the learner entry document.
        forbidden_controls = (
            "follow user",
            "followers",
            "public profile",
            "direct message",
            "infinite scroll",
            "trending feed",
            "like count",
        )
        for phrase in forbidden_controls:
            with self.subTest(phrase=phrase):
                self.assertNotIn(phrase, html)

    def test_core_learner_page_does_not_request_common_ad_tracking_endpoints(self):
        browser = self.playwright.chromium.launch(
            headless=True, args=["--no-sandbox"]
        )
        try:
            page = browser.new_page()
            requested_urls = []
            page.on("request", lambda request: requested_urls.append(request.url.lower()))
            response = page.goto(BASE_URL, wait_until="networkidle", timeout=60000)
            self.assertIsNotNone(response)
            self.assertEqual(response.status, 200)

            tracking_markers = (
                "google-analytics.com",
                "googletagmanager.com",
                "doubleclick.net",
                "facebook.com/tr",
                "connect.facebook.net",
                "analytics.tiktok.com",
                "snap.licdn.com",
                "adsystem",
            )
            matches = [
                url for url in requested_urls
                if any(marker in url for marker in tracking_markers)
            ]
            self.assertEqual(matches, [], "Unexpected advertising/analytics requests: " + repr(matches))
            self.assertTrue(
                page.get_by_role("heading", name="Choose what you want to learn").is_visible()
            )
        finally:
            browser.close()


if __name__ == "__main__":
    unittest.main(verbosity=2)
