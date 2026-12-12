"""Live authenticated Chromium acceptance for the isolated Study Buddy POC.

Uses only the three existing synthetic Auth accounts. No account creation,
credential printing, production URL, or fixture cleanup is performed.
One bounded Newton progress row may be written once; subsequent runs reuse it.
"""
import json
import os
import re
import time
import unittest
from urllib.parse import quote, urlparse

from playwright.sync_api import sync_playwright


ACCEPTANCE_URL = os.environ.get(
    "STUDY_BUDDY_ACCEPTANCE_URL",
    "https://kvonywoqyaylqsfpscfj.supabase.co/functions/v1/commonground-app/study-buddy/",
)
LEARNER_A_ID = "327cec10-3203-421b-9fc2-b7b9a42d5d68"
LEARNER_B_ID = "c25ae2d3-40b4-4b98-b06a-ca885d4e5961"
EDUCATOR_ID = "fd6c5010-f323-4c75-a614-f872af9f68df"

EXPECTED_RESULTS = [
    {
        "question_kind": "diagnostic",
        "first_attempt_correct": True,
        "eventually_correct": True,
        "attempts": 1,
        "hint_used": False,
        "resolution": "CORRECT_ANSWER",
    },
    {
        "question_kind": "practice",
        "first_attempt_correct": True,
        "eventually_correct": True,
        "attempts": 1,
        "hint_used": False,
        "resolution": "CORRECT_ANSWER",
    },
]


class AuthenticatedStudyBuddyAcceptance(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        required = [
            "STUDY_BUDDY_LEARNER_A_EMAIL",
            "STUDY_BUDDY_LEARNER_A_PASSWORD",
            "STUDY_BUDDY_LEARNER_B_EMAIL",
            "STUDY_BUDDY_LEARNER_B_PASSWORD",
            "STUDY_BUDDY_EDUCATOR_EMAIL",
            "STUDY_BUDDY_EDUCATOR_PASSWORD",
        ]
        missing = [name for name in required if not os.environ.get(name)]
        if missing:
            raise RuntimeError(
                "Authenticated acceptance is blocked: configure the existing "
                "synthetic-account GitHub Actions secrets: " + ", ".join(missing)
            )
        cls.accounts = {
            "learner_a": (
                os.environ["STUDY_BUDDY_LEARNER_A_EMAIL"],
                os.environ["STUDY_BUDDY_LEARNER_A_PASSWORD"],
                LEARNER_A_ID,
                "participant",
            ),
            "learner_b": (
                os.environ["STUDY_BUDDY_LEARNER_B_EMAIL"],
                os.environ["STUDY_BUDDY_LEARNER_B_PASSWORD"],
                LEARNER_B_ID,
                "participant",
            ),
            "educator": (
                os.environ["STUDY_BUDDY_EDUCATOR_EMAIL"],
                os.environ["STUDY_BUDDY_EDUCATOR_PASSWORD"],
                EDUCATOR_ID,
                "educator",
            ),
        }
        cls.playwright = sync_playwright().start()
        cls.browser = cls.playwright.chromium.launch(
            headless=True, args=["--no-sandbox"]
        )

    @classmethod
    def tearDownClass(cls):
        if hasattr(cls, "browser"):
            cls.browser.close()
        if hasattr(cls, "playwright"):
            cls.playwright.stop()

    def setUp(self):
        self.context = self.browser.new_context(
            viewport={"width": 1280, "height": 900},
            accept_downloads=True,
        )
        self.page = self.context.new_page()
        self.page_errors = []
        self.page.on("pageerror", lambda error: self.page_errors.append(str(error)))
        response = self.page.goto(ACCEPTANCE_URL, wait_until="networkidle", timeout=60000)
        self.assertIsNotNone(response, "Study Buddy did not return an HTTP response.")
        self.assertEqual(response.status, 200, "Study Buddy acceptance route did not load.")
        self.supabase_url = self.page.locator(
            'meta[name="commonground-supabase-url"]'
        ).get_attribute("content")
        self.publishable_key = self.page.locator(
            'meta[name="commonground-supabase-publishable-key"]'
        ).get_attribute("content")
        self.assertTrue(self.supabase_url and self.publishable_key)
        self.project_ref = urlparse(self.supabase_url).hostname.split(".")[0]

    def tearDown(self):
        self.context.close()
        self.assertEqual(self.page_errors, [], "Uncaught browser errors occurred.")

    def auth_headers(self, access_token):
        return {
            "apikey": self.publishable_key,
            "Authorization": "Bearer " + access_token,
            "Accept": "application/json",
        }

    def sign_in_existing_account(self, account_key):
        email, password, expected_id, expected_role = self.accounts[account_key]
        response = self.page.request.post(
            self.supabase_url + "/auth/v1/token?grant_type=password",
            headers={
                "apikey": self.publishable_key,
                "Content-Type": "application/json",
            },
            data={"email": email, "password": password},
            timeout=30000,
        )
        self.assertEqual(
            response.status,
            200,
            "Existing synthetic account authentication failed; check secret mapping.",
        )
        token_data = response.json()
        user = token_data.get("user") or {}
        self.assertEqual(user.get("id"), expected_id, "Credential maps to the wrong fixture identity.")
        self.assertTrue(token_data.get("access_token") and token_data.get("refresh_token"))
        profile_response = self.page.request.get(
            self.supabase_url
            + "/rest/v1/cg_profiles?select=user_id,role,status,consent_accepted_at,consent_version"
            + "&user_id=eq."
            + expected_id,
            headers=self.auth_headers(token_data["access_token"]),
        )
        self.assertEqual(profile_response.status, 200)
        profiles = profile_response.json()
        self.assertEqual(len(profiles), 1, "Existing fixture profile is missing or ambiguous.")
        profile = profiles[0]
        self.assertEqual(profile["role"], expected_role)
        self.assertEqual(profile["status"], "active")
        self.assertTrue(profile.get("consent_accepted_at"))
        self.assertTrue(profile.get("consent_version"))
        return token_data, profile

    def install_browser_session(self, token_data):
        expires_in = int(token_data.get("expires_in", 3600))
        session = {
            "access_token": token_data["access_token"],
            "token_type": token_data.get("token_type", "bearer"),
            "expires_in": expires_in,
            "expires_at": int(time.time()) + expires_in,
            "refresh_token": token_data["refresh_token"],
            "user": token_data["user"],
        }
        storage_key = "sb-" + self.project_ref + "-auth-token"
        self.page.evaluate(
            """({key, value}) => localStorage.setItem(key, JSON.stringify(value))""",
            {"key": storage_key, "value": session},
        )
        self.page.reload(wait_until="networkidle", timeout=60000)
        self.page.wait_for_function(
            "() => globalThis.__studyBuddyAuthenticated === true",
            timeout=20000,
        )
        self.assertTrue(self.page.locator("#commonground-signin-link").is_hidden())

    def start_and_complete_newton(self):
        self.page.get_by_label("Topic").select_option("newton")
        self.page.get_by_label("Explanation level").select_option("beginner")
        self.page.get_by_role("button", name="Start learning session").click()
        while self.page.locator("#guided-model-panel").is_visible():
            continue_button = self.page.get_by_role("button", name="Continue")
            if continue_button.is_visible():
                continue_button.click()
            else:
                self.page.get_by_role("button", name="Start practice").click()
        self.page.get_by_label("Your answer").fill("3")
        self.page.get_by_label("Unit (if needed)").fill("m/s²")
        self.page.get_by_role("button", name="Check my answer").click()
        self.page.get_by_role("button", name="Continue to practice").click()
        self.page.get_by_label("Your answer").fill("5")
        self.page.get_by_label("Unit (if needed)").fill("m/s²")
        self.page.get_by_role("button", name="Check my answer").click()
        self.page.get_by_role("button", name="Finish session").click()
        self.assertTrue(self.page.locator("#export-panel").is_visible())

    def api_rows_for_session(self, token, session_id):
        response = self.page.request.get(
            self.supabase_url
            + "/rest/v1/cg_study_buddy_sessions?select=session_id,user_id,lesson_id,consent_version"
            + "&session_id=eq."
            + quote(session_id, safe=""),
            headers=self.auth_headers(token),
        )
        self.assertEqual(response.status, 200)
        return response.json()

    def test_authenticated_save_reload_and_cross_role_isolation(self):
        learner_a, profile_a = self.sign_in_existing_account("learner_a")
        self.install_browser_session(learner_a)
        self.start_and_complete_newton()

        save_button = self.page.locator("#cloud-save-button")
        self.assertTrue(save_button.is_disabled(), "Cloud save must wait for explicit approval.")
        self.page.get_by_label(
            "I approve saving or exporting this session's learning results."
        ).check()
        self.assertFalse(save_button.is_disabled())

        # Idempotency: reuse a prior test result instead of appending a duplicate row.
        existing = self.page.request.get(
            self.supabase_url
            + "/rest/v1/cg_study_buddy_sessions?select=session_id,results"
            + "&user_id=eq."
            + LEARNER_A_ID
            + "&lesson_id=eq.newton&explanation_level=eq.beginner&order=created_at.desc&limit=20",
            headers=self.auth_headers(learner_a["access_token"]),
        )
        self.assertEqual(existing.status, 200)
        matching = [
            row for row in existing.json() if row.get("results") == EXPECTED_RESULTS
        ]
        if matching:
            session_id = matching[0]["session_id"]
        else:
            save_button.click()
            self.page.get_by_text(
                re.compile(r"Saved privately to your CommonGround account")
            ).wait_for(timeout=30000)
            status = self.page.locator("#cloud-save-status").inner_text()
            match = re.search(
                r"\(([0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})\)",
                status,
            )
            self.assertIsNotNone(match, "Save confirmation did not expose a session receipt.")
            session_id = match.group(1)

        # Reload proves the authenticated browser session survives navigation/restart.
        self.page.reload(wait_until="networkidle", timeout=60000)
        self.page.wait_for_function(
            "() => globalThis.__studyBuddyAuthenticated === true",
            timeout=20000,
        )
        owner_rows = self.api_rows_for_session(learner_a["access_token"], session_id)
        self.assertEqual(len(owner_rows), 1)
        self.assertEqual(owner_rows[0]["user_id"], LEARNER_A_ID)
        self.assertEqual(owner_rows[0]["lesson_id"], "newton")

        learner_b, _ = self.sign_in_existing_account("learner_b")
        other_rows = self.api_rows_for_session(learner_b["access_token"], session_id)
        self.assertEqual(other_rows, [], "A second learner must not read the first learner's row.")

        # Attempting to write as learner B while claiming learner A must be denied.
        denied_as_other = self.page.request.post(
            self.supabase_url + "/rest/v1/cg_study_buddy_sessions",
            headers={
                **self.auth_headers(learner_b["access_token"]),
                "Content-Type": "application/json",
                "Prefer": "return=minimal",
            },
            data={
                "user_id": LEARNER_A_ID,
                "consent_version": profile_a["consent_version"],
                "lesson_id": "newton",
                "explanation_level": "beginner",
                "results": EXPECTED_RESULTS,
                "first_try_correct": 2,
                "eventually_correct": 2,
                "question_count": 2,
            },
        )
        self.assertIn(denied_as_other.status, (401, 403))

        educator, educator_profile = self.sign_in_existing_account("educator")
        denied_educator = self.page.request.post(
            self.supabase_url + "/rest/v1/cg_study_buddy_sessions",
            headers={
                **self.auth_headers(educator["access_token"]),
                "Content-Type": "application/json",
                "Prefer": "return=minimal",
            },
            data={
                "user_id": EDUCATOR_ID,
                "consent_version": educator_profile["consent_version"],
                "lesson_id": "newton",
                "explanation_level": "beginner",
                "results": EXPECTED_RESULTS,
                "first_try_correct": 2,
                "eventually_correct": 2,
                "question_count": 2,
            },
        )
        self.assertIn(denied_educator.status, (401, 403))


if __name__ == "__main__":
    unittest.main(verbosity=2)
