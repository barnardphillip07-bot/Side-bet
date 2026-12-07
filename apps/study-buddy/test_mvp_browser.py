"""Browser acceptance tests for the self-contained Study Buddy MVP."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import threading
import unittest
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]

class StudyBuddyStandaloneMVPTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        handler = partial(SimpleHTTPRequestHandler, directory=str(ROOT))
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.playwright = sync_playwright().start()
        cls.browser = cls.playwright.chromium.launch(headless=True, args=["--no-sandbox"])
        cls.url = f"http://127.0.0.1:{cls.server.server_port}/apps/study-buddy/mvp.html"

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.playwright.stop()
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join(timeout=2)

    def setUp(self):
        self.context = self.browser.new_context(accept_downloads=True)
        self.page = self.context.new_page()
        self.errors = []
        self.page.on("pageerror", lambda error: self.errors.append(str(error)))
        self.page.goto(self.url, wait_until="networkidle")

    def tearDown(self):
        self.context.close()
        self.assertEqual(self.errors, [], "Uncaught browser errors: " + str(self.errors))

    def complete_question(self, value, unit):
        self.page.locator("#answer").fill(value)
        if self.page.locator("#unit").count():
            self.page.locator("#unit").fill(unit)
        self.page.get_by_role("button", name="Check answer").click()

    def test_newton_lesson_explains_practices_and_exports(self):
        self.page.get_by_label("Topic").select_option("newton")
        self.page.get_by_role("button", name="Start lesson").click()
        self.assertIn("Newton's second law", self.page.locator("#lessonTitle").inner_text())
        for _ in range(3):
            self.page.get_by_role("button", name="Continue").click()
        self.page.get_by_role("button", name="Start practice").click()
        self.assertIn("Question 1 of 2", self.page.locator("#question").inner_text())
        self.complete_question("4", "m/s²")
        self.page.get_by_role("button", name="Next question").click()
        self.complete_question("10", "N")
        self.page.get_by_role("button", name="Finish lesson").click()
        self.assertIn("2 of 2 questions", self.page.locator("#resultText").inner_text())
        with self.page.expect_download() as download:
            self.page.get_by_role("button", name="Export progress JSON").click()
        self.assertEqual(download.value.suggested_filename, "study-buddy-progress.json")

    def test_linear_equations_and_density_calculations(self):
        self.page.get_by_label("Topic").select_option("algebra")
        self.page.get_by_role("button", name="Start lesson").click()
        for _ in range(3):
            self.page.get_by_role("button", name="Continue").click()
        self.page.get_by_role("button", name="Start practice").click()
        self.complete_question("5", "")
        self.page.get_by_role("button", name="Next question").click()
        self.complete_question("7", "")
        self.page.get_by_role("button", name="Finish lesson").click()
        self.assertIn("2 of 2", self.page.locator("#resultText").inner_text())
        self.page.get_by_role("button", name="Choose another lesson").click()
        self.page.get_by_label("Topic").select_option("density")
        self.page.get_by_role("button", name="Start lesson").click()
        for _ in range(3):
            self.page.get_by_role("button", name="Continue").click()
        self.page.get_by_role("button", name="Start practice").click()
        self.complete_question("3", "g/cm³")
        self.page.get_by_role("button", name="Next question").click()
        self.complete_question("2000", "kg/m³")
        self.page.get_by_role("button", name="Finish lesson").click()
        self.assertIn("2 of 2", self.page.locator("#resultText").inner_text())

    def test_resonance_lesson_discloses_provisional_project_inputs(self):
        self.page.get_by_label("Topic").select_option("resonance")
        self.page.get_by_role("button", name="Start lesson").click()
        for _ in range(3):
            self.page.get_by_role("button", name="Continue").click()
        self.page.get_by_role("button", name="Start practice").click()
        self.assertIn("Question 1 of 2", self.page.locator("#question").inner_text())
        self.complete_question("135.2", "Hz")
        self.assertIn("Correct", self.page.locator("#answerFeedback").inner_text())

    def test_explicit_local_opt_in_and_interrupted_session_recovery(self):
        self.page.get_by_label("Enable local progress recovery").check()
        self.page.get_by_label("Topic").select_option("newton")
        self.page.get_by_role("button", name="Start lesson").click()
        self.page.get_by_role("button", name="Continue").click()
        self.page.reload(wait_until="networkidle")
        self.assertTrue(self.page.get_by_role("button", name="Resume saved lesson").is_enabled())
        self.page.get_by_role("button", name="Resume saved lesson").click()
        self.assertIn("Step 2 of 4", self.page.locator("#stepLabel").inner_text())
        self.page.get_by_role("button", name="Clear").click()
        self.assertTrue(self.page.get_by_role("button", name="Resume saved lesson").is_disabled())

if __name__ == "__main__":
    unittest.main()
