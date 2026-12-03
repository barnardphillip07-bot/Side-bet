"""Chromium end-to-end acceptance tests for the Study Buddy browser POC."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import threading
import unittest

from playwright.sync_api import sync_playwright

REPO_ROOT = Path(__file__).resolve().parents[2]


class StudyBuddyBrowserTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        handler = partial(SimpleHTTPRequestHandler, directory=str(REPO_ROOT))
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
        cls.server_thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.server_thread.start()
        cls.base_url = "http://127.0.0.1:" + str(cls.server.server_port)
        cls.playwright = sync_playwright().start()
        launch_args = {"headless": True, "args": ["--no-sandbox"]}
        system_chromium = os.environ.get("CHROMIUM_EXECUTABLE")
        if system_chromium:
            launch_args["executable_path"] = system_chromium
        cls.browser = cls.playwright.chromium.launch(**launch_args)

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.playwright.stop()
        cls.server.shutdown()
        cls.server.server_close()
        cls.server_thread.join(timeout=2)

    def setUp(self):
        self.context = self.browser.new_context(viewport={"width": 1280, "height": 900}, accept_downloads=True)
        self.page = self.context.new_page()
        self.page_errors = []
        self.page.on("pageerror", lambda error: self.page_errors.append(str(error)))
        self.page.goto(self.base_url + "/apps/study-buddy/", wait_until="networkidle")

    def tearDown(self):
        self.context.close()
        self.assertEqual(self.page_errors, [], "Uncaught browser errors: " + str(self.page_errors))

    def start_lesson(self, topic="newton", level="beginner"):
        self.page.get_by_label("Topic").select_option(topic)
        self.page.get_by_label("Explanation level").select_option(level)
        self.page.get_by_role("button", name="Start learning session").click()

    def answer(self, value, unit=""):
        self.page.get_by_label("Your answer").fill(value)
        self.page.get_by_label("Unit (if needed)").fill(unit)

    def complete_newton(self, first_value="3", first_unit="m/s²", second_value="5", second_unit="m/s²"):
        self.start_lesson()
        self.answer(first_value, first_unit)
        self.page.get_by_role("button", name="Check my answer").click()
        self.page.get_by_role("button", name="Continue to practice").click()
        self.answer(second_value, second_unit)
        self.page.get_by_role("button", name="Check my answer").click()
        self.page.get_by_role("button", name="Finish session").click()

    def test_topic_and_explanation_level_selection(self):
        self.start_lesson("algebra", "advanced")
        self.assertIn("Solving linear equations", self.page.locator("#lesson-title").inner_text())
        self.assertIn("reversible transformations", self.page.locator("#lesson-intro").inner_text())
        self.assertIn("Diagnostic", self.page.locator("#step-label").inner_text())

    def test_wrong_answer_retry_then_correct_answer(self):
        self.start_lesson()
        self.answer("2", "m/s²")
        self.page.get_by_role("button", name="Check my answer").click()
        self.assertIn("Not quite", self.page.locator("#answer-feedback").inner_text())
        self.assertIn("Step 1 of 2", self.page.locator("#step-label").inner_text())
        self.assertTrue(self.page.get_by_role("button", name="Try again").is_visible())
        self.assertTrue(self.page.get_by_role("button", name="Show worked solution & continue").is_visible())
        self.answer("3", "m/s^2")
        self.page.get_by_role("button", name="Try again").click()
        self.assertIn("Correct", self.page.locator("#answer-feedback").inner_text())
        self.assertIn("6 N ÷ 2 kg", self.page.locator("#answer-feedback").inner_text())
        self.page.get_by_role("button", name="Continue to practice").click()
        self.assertIn("Guided practice", self.page.locator("#step-label").inner_text())

    def test_worked_solution_does_not_inflate_solved_score(self):
        self.start_lesson()
        self.answer("0", "m/s²")
        self.page.get_by_role("button", name="Check my answer").click()
        self.page.get_by_role("button", name="Show worked solution & continue").click()
        self.assertIn("Worked solution", self.page.locator("#answer-feedback").inner_text())
        self.page.get_by_role("button", name="Continue to practice").click()
        self.answer("5", "m/s²")
        self.page.get_by_role("button", name="Check my answer").click()
        self.page.get_by_role("button", name="Finish session").click()
        self.assertEqual(self.page.locator("#final-score").inner_text(), "1 / 2 first-try checks")
        self.assertIn("1 of 2 questions were eventually solved correctly", self.page.locator("#final-feedback").inner_text())
        self.assertIn("1 were completed after viewing a worked solution", self.page.locator("#final-feedback").inner_text())

    def test_approved_export_and_session_consent_reset(self):
        self.complete_newton()
        export_button = self.page.get_by_role("button", name="Export approved progress (.json)")
        self.assertTrue(export_button.is_disabled())
        self.page.get_by_label("I approve exporting this session's learning results.").check()
        self.assertFalse(export_button.is_disabled())
        with self.page.expect_download() as download_info:
            export_button.click()
        download = download_info.value
        self.assertRegex(download.suggested_filename, r"^study-buddy-progress-newton-")
        record = json.loads(Path(download.path()).read_text(encoding="utf-8"))
        self.assertEqual(record["schema"], "DINGOOS-STUDY-BUDDY-POC-PROGRESS-001")
        self.assertEqual(record["score_first_attempt"], 2)
        self.assertEqual(record["eventually_correct"], 2)
        self.assertEqual(record["solved_after_feedback"], 0)
        self.assertEqual(record["worked_solutions_shown"], 0)
        self.assertIn("NOT CONNECTED TO KNOWLEDGE SNOWFLAKE", record["persistence"])
        self.assertNotIn("email", record)
        self.assertNotIn("full_name", record)
        self.assertNotIn("date_of_birth", record)
        self.page.get_by_role("button", name="Try this lesson again").click()
        self.assertFalse(self.page.locator("#export-panel").is_visible())
        self.assertFalse(self.page.get_by_label("I approve exporting this session's learning results.").is_checked())


    def test_explicit_device_save_and_resume_survives_reload(self):
        self.start_lesson()
        self.answer("3", "m/s²")
        self.page.get_by_role("button", name="Check my answer").click()
        consent = self.page.get_by_label("I approve saving this progress on this browser.")
        consent.check()
        save = self.page.get_by_role("button", name="Save progress on this device")
        self.assertFalse(save.is_disabled())
        save.click()
        self.assertIn("saved on this browser only", self.page.locator("#device-save-status").inner_text())
        self.page.reload(wait_until="networkidle")
        resume = self.page.get_by_role("button", name="Resume saved session")
        self.assertFalse(resume.is_disabled())
        resume.click()
        self.assertIn("Restored saved result: correct answer recorded", self.page.locator("#answer-feedback").inner_text())
        self.page.get_by_role("button", name="Continue to practice").click()
        self.assertIn("Guided practice", self.page.locator("#step-label").inner_text())
        self.answer("5", "m/s²")
        self.page.get_by_role("button", name="Check my answer").click()
        self.page.get_by_role("button", name="Finish session").click()
        self.assertEqual(self.page.locator("#final-score").inner_text(), "2 / 2 first-try checks")
        self.page.get_by_role("button", name="Clear saved progress").click()
        self.assertTrue(self.page.get_by_role("button", name="Resume saved session").is_disabled())

    def test_invalid_values_do_not_count_or_advance(self):
        self.start_lesson()
        self.answer("0x10", "g/cm³")
        self.page.get_by_role("button", name="Check my answer").click()
        self.assertIn("valid finite decimal", self.page.locator("#answer-feedback").inner_text())
        self.assertIn("Step 1 of 2", self.page.locator("#step-label").inner_text())
        self.assertFalse(self.page.get_by_role("button", name="Show worked solution & continue").is_visible())

    def test_mobile_layout_stacks_panels_without_horizontal_overflow(self):
        self.page.set_viewport_size({"width": 390, "height": 844})
        self.page.reload(wait_until="networkidle")
        selector = self.page.locator("aside.card").bounding_box()
        workspace = self.page.locator(".layout > section.card").bounding_box()
        self.assertIsNotNone(selector)
        self.assertIsNotNone(workspace)
        self.assertGreater(workspace["y"], selector["y"] + selector["height"] - 1)
        self.assertLessEqual(self.page.locator("body").evaluate("el => el.scrollWidth"), 390)


if __name__ == "__main__":
    unittest.main()
