"""Read-only Chromium smoke tests against the currently deployed Study Buddy app.

Exercises the public learner UI and in-memory pathways only. It does not sign in,
write learner data, enable cloud persistence, or modify the deployment.
"""
import os
import unittest

from playwright.sync_api import sync_playwright


DEPLOYED_URL = os.environ.get(
    "STUDY_BUDDY_DEPLOYED_URL",
    "https://aoddewfkyzpmljxhzzca.supabase.co/functions/v1/study-buddy-poc/study-buddy/",
)


@unittest.skipUnless(
    os.environ.get("STUDY_BUDDY_DEPLOYED_URL"),
    "Deployed smoke checks run only when an explicit deployment URL is supplied.",
)
class DeployedStudyBuddySmokeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.playwright = sync_playwright().start()
        cls.browser = cls.playwright.chromium.launch(
            headless=True, args=["--no-sandbox"]
        )

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.playwright.stop()

    def setUp(self):
        self.context = self.browser.new_context(
            viewport={"width": 1280, "height": 900},
            accept_downloads=True,
        )
        self.page = self.context.new_page()
        self.page_errors = []
        self.write_requests = []
        self.page.on("pageerror", lambda error: self.page_errors.append(str(error)))
        self.page.on(
            "request",
            lambda request: self.write_requests.append(
                (request.method, request.url)
            ) if request.method not in ("GET", "HEAD", "OPTIONS") else None,
        )
        response = self.page.goto(
            DEPLOYED_URL, wait_until="networkidle", timeout=60000
        )
        self.assertIsNotNone(response, "Deployed Study Buddy returned no HTTP response.")
        self.assertEqual(
            response.status, 200,
            "Deployed Study Buddy learner route did not return HTTP 200.",
        )
        content_type = response.headers.get("content-type", "").lower()
        self.assertTrue(
            content_type.startswith("text/html"),
            "Deployed Study Buddy must return HTML MIME type; got " + repr(content_type),
        )
        home_heading = self.page.get_by_role(
            "heading", name="Choose what you want to learn"
        )
        self.assertTrue(
            home_heading.is_visible(),
            "The deployed learner home screen did not render. "
            + "url=" + self.page.url
            + "; title=" + self.page.title()
            + "; content-type=" + response.headers.get("content-type", "<missing>")
            + "; body=" + self.page.locator("body").inner_text()[:700],
        )

    def tearDown(self):
        self.context.close()
        self.assertEqual(
            self.page_errors, [],
            "Uncaught browser errors: " + str(self.page_errors),
        )
        self.assertEqual(
            self.write_requests, [],
            "The read-only smoke journey unexpectedly attempted a data write: "
            + repr(self.write_requests),
        )

    def test_deployed_academic_lesson_journey(self):
        self.page.get_by_label("Topic").select_option("newton")
        self.page.get_by_label("Explanation level").select_option("beginner")
        self.page.get_by_role("button", name="Start learning session").click()

        teaching_steps = 0
        while self.page.locator("#guided-model-panel").is_visible():
            teaching_steps += 1
            self.assertLessEqual(teaching_steps, 8, "Teaching sequence did not advance.")
            continue_button = self.page.get_by_role("button", name="Continue")
            if continue_button.is_visible():
                continue_button.click()
            else:
                self.page.get_by_role("button", name="Start practice").click()

        self.page.get_by_label("Your answer").fill("3")
        self.page.get_by_label("Unit (if needed)").fill("m/s²")
        self.page.get_by_role("button", name="Check my answer").click()
        self.assertIn("Correct", self.page.locator("#answer-feedback").inner_text())

        self.page.get_by_role("button", name="Continue to practice").click()
        self.page.get_by_label("Your answer").fill("5")
        self.page.get_by_label("Unit (if needed)").fill("m/s²")
        self.page.get_by_role("button", name="Check my answer").click()
        self.assertIn("Correct", self.page.locator("#answer-feedback").inner_text())
        self.page.get_by_role("button", name="Finish session").click()
        self.assertEqual(
            self.page.locator("#final-score").inner_text(),
            "2 / 2 first-try checks",
        )
        self.assertTrue(
            self.page.locator("#cloud-save-button").is_disabled(),
            "Cloud persistence must remain disabled in this deployed POC.",
        )

    def test_deployed_personal_development_demonstration_and_transfer(self):
        self.page.get_by_label("Pathway").select_option("girls")
        self.page.get_by_label("Learning cohort").select_option("12-13")
        self.page.get_by_label("Capability focus").select_option(
            "relationships-and-boundaries"
        )
        self.page.get_by_role("button", name="Start development activity").click()
        self.assertTrue(self.page.locator("#development-activity").is_visible())
        self.assertIn(
            "Respect boundaries and ask for help",
            self.page.locator("#development-activity-title").inner_text(),
        )

        for _ in range(3):
            self.page.get_by_role("button", name="Next step").click()
        self.assertEqual(
            self.page.locator("#development-stage-title").inner_text(),
            "Demonstrate",
        )
        next_button = self.page.get_by_role("button", name="Next step")
        self.assertTrue(next_button.is_disabled())
        self.page.get_by_label("Demonstrate your thinking").fill(
            "I would explain the boundary, give a reason and ask a trusted adult for support."
        )
        next_button.click()

        self.assertEqual(
            self.page.locator("#development-stage-title").inner_text(),
            "Reflect",
        )
        self.page.get_by_label("Reflection (optional)").fill(
            "I would check whether my response was respectful and safe."
        )
        self.page.get_by_role("button", name="Next step").click()

        self.assertEqual(
            self.page.locator("#development-stage-title").inner_text(),
            "Transfer",
        )
        finish_button = self.page.get_by_role("button", name="Finish activity")
        self.assertTrue(finish_button.is_disabled())
        self.page.get_by_label(
            "Transfer: apply the capability in a new situation"
        ).fill(
            "I would use the same boundary and help-seeking approach in another group situation."
        )
        finish_button.click()
        self.assertFalse(self.page.locator("#development-activity").is_visible())
        self.assertIn(
            "Demonstration response: submitted in this page session; "
            "transfer attempt: submitted in this page session",
            self.page.locator("#development-pathway-status").inner_text(),
        )

    def test_deployed_mobile_layout(self):
        self.page.set_viewport_size({"width": 390, "height": 844})
        self.assertLessEqual(
            self.page.locator("body").evaluate("el => el.scrollWidth"),
            390,
            "The deployed learner app overflows a 390px mobile viewport.",
        )
        self.assertTrue(
            self.page.get_by_role(
                "heading", name="Choose what you want to learn"
            ).is_visible()
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
