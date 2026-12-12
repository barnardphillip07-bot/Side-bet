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
        cls.main_url = f"http://127.0.0.1:{cls.server.server_port}/apps/study-buddy/index.html"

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
        self.assertIn("2 of 4", self.page.locator("#stepLabel").inner_text())
        self.page.get_by_role("button", name="Clear").click()
        self.assertTrue(self.page.get_by_role("button", name="Resume saved lesson").is_disabled())


    def test_integrated_algebra_reasoning_transfer_and_private_reflection(self):
        self.page.goto(self.main_url, wait_until="networkidle")
        self.page.get_by_label("Topic").select_option("algebra")
        self.page.get_by_role("button", name="Start learning session").click()

        # Existing scored diagnostic and practice remain unchanged.
        self.page.locator("#answer").fill("5")
        self.page.get_by_role("button", name="Check my answer").click()
        self.page.get_by_role("button", name="Continue to practice").click()
        self.page.locator("#answer").fill("5")
        self.page.get_by_role("button", name="Check my answer").click()
        self.page.get_by_role("button", name="Continue to derivation practice").click()
        self.assertTrue(self.page.locator("#derivation-panel").is_visible())

        stages = [
            ("3x + 5 = 20", "5", "SUBTRACT_BOTH_SIDES", "5", "3x = 15", "DIVIDE_BOTH_SIDES", "3", "x = 5"),
            ("2x - 4 = 10", "7", "ADD_BOTH_SIDES", "4", "2x = 14", "DIVIDE_BOTH_SIDES", "2", "x = 7"),
            ("4x - 9 = 11", "5", "ADD_BOTH_SIDES", "9", "4x = 20", "DIVIDE_BOTH_SIDES", "4", "x = 5"),
        ]
        for index, (initial, expected, op1, operand1, eq1, op2, operand2, eq2) in enumerate(stages):
            self.assertEqual(self.page.locator("#derivation-initial").input_value(), initial)
            if index == 0:
                # A wrong first transformation must identify the first failed step.
                self.page.locator("#derivation-op-1").select_option("ADD_BOTH_SIDES")
                self.page.locator("#derivation-operand-1").fill("5")
                self.page.locator("#derivation-equation-1").fill("3x = 15")
                self.page.locator("#derivation-op-2").select_option("DIVIDE_BOTH_SIDES")
                self.page.locator("#derivation-operand-2").fill("3")
                self.page.locator("#derivation-equation-2").fill("x = 5")
                self.page.get_by_role("button", name="Check my derivation").click()
                self.assertIn("First issue at step 1", self.page.locator("#derivation-feedback").inner_text())

            self.page.locator("#derivation-op-1").select_option(op1)
            self.page.locator("#derivation-operand-1").fill(operand1)
            self.page.locator("#derivation-equation-1").fill(eq1)
            self.page.locator("#derivation-op-2").select_option(op2)
            self.page.locator("#derivation-operand-2").fill(operand2)
            self.page.locator("#derivation-equation-2").fill(eq2)
            self.page.get_by_role("button", name="Check my derivation").click()
            self.assertIn("preserve equality", self.page.locator("#derivation-feedback").inner_text())
            self.assertIn("NOT ASSESSED", self.page.locator("#derivation-feedback").inner_text())
            if index < 2:
                self.page.get_by_role("button", name="Continue to next equation").click()

        self.assertTrue(self.page.locator("#reflection-panel").is_visible())
        self.page.locator("#reflection-input").fill("The same operation keeps both sides equal.")
        self.page.get_by_role("button", name="Finish algebra learning journey").click()
        self.assertTrue(self.page.locator("#result-panel").is_visible())
        self.assertIn("2 / 2 first-try checks", self.page.locator("#final-score").inner_text())
        self.assertEqual(self.page.locator("#reflection-input").input_value(), "")
        self.assertFalse(self.page.locator("#derivation-panel").is_visible())

    def test_algebra_derivation_progress_recovers_after_interruption(self):
        self.page.goto(self.main_url, wait_until="networkidle")
        self.page.get_by_label("Enable local session recovery").check()
        self.page.get_by_label("Topic").select_option("algebra")
        self.page.get_by_role("button", name="Start learning session").click()
        self.page.locator("#answer").fill("5")
        self.page.get_by_role("button", name="Check my answer").click()
        self.page.get_by_role("button", name="Continue to practice").click()
        self.page.locator("#answer").fill("5")
        self.page.get_by_role("button", name="Check my answer").click()
        self.page.get_by_role("button", name="Continue to derivation practice").click()

        self.page.locator("#derivation-op-1").select_option("SUBTRACT_BOTH_SIDES")
        self.page.locator("#derivation-operand-1").fill("5")
        self.page.locator("#derivation-equation-1").fill("3x = 15")
        self.page.locator("#derivation-op-2").select_option("DIVIDE_BOTH_SIDES")
        self.page.locator("#derivation-operand-2").fill("3")
        self.page.locator("#derivation-equation-2").fill("x = 5")
        self.page.get_by_role("button", name="Check my derivation").click()
        self.assertIn("preserve equality", self.page.locator("#derivation-feedback").inner_text())

        self.page.reload(wait_until="networkidle")
        self.page.get_by_role("button", name="Resume saved lesson").click()
        self.assertTrue(self.page.locator("#derivation-panel").is_visible())
        self.assertIn("previously verified", self.page.locator("#derivation-stage-label").inner_text())

        checkpoint = self.page.evaluate("JSON.parse(localStorage.getItem('dingoos.study-buddy.checkpoint.v1'))")
        self.assertEqual(checkpoint["derivationCompletedStages"], [True, False, False])
        self.assertNotIn("reflectionText", checkpoint)
        self.assertNotIn("derivation-equation-1", str(checkpoint))

        self.page.get_by_role("button", name="Continue to next equation").click()
        self.assertIn("2 of 3", self.page.locator("#derivation-stage-label").inner_text())
        self.page.locator("#derivation-op-1").select_option("ADD_BOTH_SIDES")
        self.page.locator("#derivation-operand-1").fill("4")
        self.page.locator("#derivation-equation-1").fill("2x = 14")
        self.page.locator("#derivation-op-2").select_option("DIVIDE_BOTH_SIDES")
        self.page.locator("#derivation-operand-2").fill("2")
        self.page.locator("#derivation-equation-2").fill("x = 7")
        self.page.get_by_role("button", name="Check my derivation").click()
        self.assertIn("preserve equality", self.page.locator("#derivation-feedback").inner_text())

        self.page.get_by_role("button", name="Continue to next equation").click()
        self.assertIn("3 of 3", self.page.locator("#derivation-stage-label").inner_text())
        self.page.locator("#derivation-op-1").select_option("ADD_BOTH_SIDES")
        self.page.locator("#derivation-operand-1").fill("9")
        self.page.locator("#derivation-equation-1").fill("4x = 20")
        self.page.locator("#derivation-op-2").select_option("DIVIDE_BOTH_SIDES")
        self.page.locator("#derivation-operand-2").fill("4")
        self.page.locator("#derivation-equation-2").fill("x = 5")
        self.page.get_by_role("button", name="Check my derivation").click()
        self.assertIn("preserve equality", self.page.locator("#derivation-feedback").inner_text())
        self.assertTrue(self.page.locator("#reflection-panel").is_visible())

        self.page.reload(wait_until="networkidle")
        self.page.get_by_role("button", name="Resume saved lesson").click()
        self.assertTrue(self.page.locator("#reflection-panel").is_visible())
        self.assertIn("3 of 3", self.page.locator("#derivation-stage-label").inner_text())
        self.assertEqual(self.page.locator("#reflection-input").input_value(), "")
        self.page.get_by_role("button", name="Finish algebra learning journey").click()
        self.assertTrue(self.page.locator("#result-panel").is_visible())
        checkpoint = self.page.evaluate("JSON.parse(localStorage.getItem('dingoos.study-buddy.checkpoint.v1'))")
        self.assertEqual(checkpoint["derivationCompletedStages"], [True, True, True])
        self.assertNotIn("reflectionText", checkpoint)

if __name__ == "__main__":
    unittest.main()
