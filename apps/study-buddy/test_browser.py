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
        # Complete the authored teaching sequence before testing practice controls.
        while self.page.locator("#guided-model-panel").is_visible():
            self.page.get_by_role("button", name="Continue").click() if self.page.get_by_role("button", name="Continue").is_visible() else self.page.get_by_role("button", name="Start practice").click()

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

    def test_local_snowflake_mode_uses_only_loopback_archive_and_discloses_privacy(self):
        archive_hash = "b" * 64
        content_hash = "a" * 64
        health = {
            "status": "ok",
            "mode": "LOCAL_READ_ONLY_ARCHIVE_COPY",
            "archive_sha256": archive_hash,
            "audit_chain": {"passed": True},
            "dependency_integrity": {"passed": True},
            "storage_scan": {
                "passed": True,
                "missing_blobs": 0,
                "corrupt_blobs": 0,
                "unsafe_paths": 0,
                "orphan_blobs": 21,
            },
        }
        records = {
            "results": [{
                "object_id": "fixture-object-001",
                "version": 2,
                "kind": "MATH_REFERENCE",
                "classification": "ESTABLISHED",
                "plaintext_sha256": content_hash,
                "title": "Newton's second law reference",
                "preview": "Net force equals mass times acceleration.",
                "score": 1.0,
                "provenance": {"origin": "RECOVERED_SOURCE", "source_ref": "fixture-only"},
                "dependencies": [],
            }],
            "total": 1,
            "has_more": False,
        }
        requests = []
        self.page.on("request", lambda request: requests.append(request.url))
        self.page.route(
            "**/api/health",
            lambda route: route.fulfill(status=200, content_type="application/json", body=json.dumps(health)),
        )
        self.page.route(
            "**/api/search?*",
            lambda route: route.fulfill(status=200, content_type="application/json", body=json.dumps(records)),
        )
        self.page.goto(
            self.base_url + "/apps/study-buddy/?knowledge_source=local-snowflake",
            wait_until="networkidle",
        )

        privacy = self.page.locator("#study-knowledge-privacy-note").inner_text().lower()
        self.assertIn("local-only", privacy)
        self.assertIn("not sent to supabase", privacy)
        self.assertIn("original archive zip remains unchanged", privacy)
        self.assertIn("local knowledge snowflake", self.page.locator("#study-knowledge-search").evaluate("(form) => form.closest('section').querySelector('.tag').textContent.toLowerCase()"))

        self.page.locator("#study-knowledge-query").fill("Newton's second law")
        self.page.locator("#study-knowledge-search-button").click()
        status = self.page.locator("#study-knowledge-status")
        self.page.wait_for_function(
            "() => document.querySelector('#study-knowledge-status').textContent.toLowerCase().includes('exact payload digests were checked')",
            timeout=5000,
        )
        self.assertIn("exact payload digests were checked", status.inner_text().lower())
        results = self.page.locator("#study-knowledge-results").inner_text()
        self.assertIn("Newton's second law reference", results)
        self.assertIn("fixture-object-001@2", results)
        self.assertIn(content_hash, results)
        self.assertIn(archive_hash, results)
        self.assertTrue(any("/api/health" in url for url in requests))
        self.assertTrue(any("/api/search" in url for url in requests))
        self.assertFalse(any("supabase.co" in url or "/rpc/" in url or "/rest/v1/" in url for url in requests))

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
        self.page.get_by_label("I approve saving or exporting this session's learning results.").check()
        self.assertFalse(export_button.is_disabled())
        self.assertTrue(self.page.locator("#cloud-save-button").is_disabled())
        self.assertIn("not configured", self.page.locator("#cloud-save-status").inner_text().lower())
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
        self.assertFalse(self.page.get_by_label("I approve saving or exporting this session's learning results.").is_checked())

    def test_invalid_values_do_not_count_or_advance(self):
        self.start_lesson()
        self.answer("0x10", "g/cm³")
        self.page.get_by_role("button", name="Check my answer").click()
        self.assertIn("valid finite decimal", self.page.locator("#answer-feedback").inner_text())
        self.assertIn("Step 1 of 2", self.page.locator("#step-label").inner_text())
        self.assertFalse(self.page.get_by_role("button", name="Show worked solution & continue").is_visible())

    def enter_algebra_derivation(self):
        self.start_lesson(topic="algebra")
        self.answer("5")
        self.page.get_by_role("button", name="Check my answer").click()
        self.page.get_by_role("button", name="Continue to practice").click()
        self.answer("5")
        self.page.get_by_role("button", name="Check my answer").click()
        self.page.get_by_role("button", name="Continue to derivation practice").click()

    def complete_derivation_steps(self, first_operand="5", first_equation="3x = 15", second_operand="3", second_equation="x = 5"):
        self.page.locator("#derivation-op-1").select_option("SUBTRACT_BOTH_SIDES")
        self.page.locator("#derivation-operand-1").fill(first_operand)
        self.page.locator("#derivation-equation-1").fill(first_equation)
        self.page.locator("#derivation-op-2").select_option("DIVIDE_BOTH_SIDES")
        self.page.locator("#derivation-operand-2").fill(second_operand)
        self.page.locator("#derivation-equation-2").fill(second_equation)
        self.page.get_by_role("button", name="Check my derivation").click()

    def test_restricted_derivation_checker_runs_in_browser_without_mastery_claim(self):
        self.enter_algebra_derivation()
        self.complete_derivation_steps()
        feedback = self.page.locator("#derivation-feedback").inner_text()
        self.assertIn("give x = 5", feedback)
        self.assertIn("NOT ASSESSED", feedback)
        self.page.locator("#derivation-equation-1").fill("3x = 14")
        self.page.get_by_role("button", name="Check my derivation").click()
        feedback = self.page.locator("#derivation-feedback").inner_text()
        self.assertIn("step 1", feedback)
        self.assertIn("NOT ASSESSED", feedback)

    def test_derivation_feedback_and_changed_equation_transfer(self):
        self.enter_algebra_derivation()
        self.complete_derivation_steps()
        self.assertIn("give x = 5", self.page.locator("#derivation-feedback").inner_text())

        self.page.get_by_role("button", name="Continue to next equation").click()
        self.assertIn("2x - 4 = 10", self.page.locator("#derivation-initial").input_value())
        self.assertEqual(self.page.locator("#derivation-operand-1").input_value(), "")
        self.page.get_by_role("button", name="Check my derivation").click()
        self.assertIn("Enter a finite expected solution", self.page.locator("#derivation-feedback").inner_text())

        self.page.locator("#derivation-op-1").select_option("SUBTRACT_BOTH_SIDES")
        self.page.locator("#derivation-operand-1").fill("4")
        self.page.locator("#derivation-equation-1").fill("2x = 14")
        self.page.locator("#derivation-op-2").select_option("DIVIDE_BOTH_SIDES")
        self.page.locator("#derivation-operand-2").fill("2")
        self.page.locator("#derivation-equation-2").fill("x = 7")
        self.page.get_by_role("button", name="Check my derivation").click()
        feedback = self.page.locator("#derivation-feedback").inner_text()
        self.assertIn("First issue at step 1", feedback)
        self.assertIn("apply the same operation to the left and right sides", feedback)

        self.page.locator("#derivation-op-1").select_option("ADD_BOTH_SIDES")
        self.page.locator("#derivation-operand-1").fill("4")
        self.page.locator("#derivation-equation-1").fill("2x = 14")
        self.page.get_by_role("button", name="Check my derivation").click()
        feedback = self.page.locator("#derivation-feedback").inner_text()
        self.assertIn("give x = 7", feedback)
        self.assertTrue(self.page.locator("#derivation-transfer-button").is_visible())
        self.assertEqual(self.page.locator("#derivation-transfer-button").inner_text(), "Continue to next equation")

    def test_problem_intake_routes_equation_to_local_solver_without_cloud_write(self):
        requests = []
        self.page.on("request", lambda request: requests.append(request.url))
        before = len(requests)
        self.page.locator("#problem-intake-input").fill("3x + 5 = 20")
        self.page.get_by_role("button", name="Check supported equation locally").click()
        self.assertIn("Solution: x = 5", self.page.locator("#math-solver-answer").inner_text())
        self.assertIn("does not send your text to CommonGround", self.page.locator("#problem-intake-status").inner_text())
        self.assertFalse(any("/rest/v1/" in url or "/rpc/" in url for url in requests[before:]))

    def test_problem_intake_requires_explicit_choice_and_rejects_blank_input(self):
        status = self.page.locator("#problem-intake-status")
        self.page.get_by_role("button", name="Check supported equation locally").click()
        self.assertIn("Enter a maths or science problem first", status.inner_text())
        self.page.locator("#problem-intake-input").fill("Why does increasing mass reduce acceleration for the same force?")
        self.assertIn("stays on this page until you choose", self.page.locator("#problem-intake-privacy-note").inner_text())
        self.page.get_by_role("button", name="Search published sources").click()
        self.assertEqual(self.page.locator("#study-knowledge-query").input_value(),
                         "Why does increasing mass reduce acceleration for the same force?")
        self.assertIn("Sending this query to CommonGround", status.inner_text())

    def test_exact_rational_equation_solver_shows_steps_and_substitution(self):
        self.page.locator("#math-equation").fill("3x + 5 = 20")
        self.page.get_by_role("button", name="Solve equation").click()
        self.assertIn("Solution: x = 5", self.page.locator("#math-solver-answer").inner_text())
        self.assertIn("Exact rational substitution: 20 = 20", self.page.locator("#math-solver-answer").inner_text())
        steps = self.page.locator("#math-solver-steps").inner_text()
        self.assertIn("Subtract 5 on both sides", steps)
        self.assertIn("Divide both sides by 3", steps)

    def test_equation_solver_rejects_variable_on_both_sides(self):
        self.page.locator("#math-equation").fill("2x + 3 = x + 5")
        self.page.get_by_role("button", name="Solve equation").click()
        self.assertIn("Equation not solved", self.page.locator("#math-solver-answer").inner_text())
        self.assertIn("No answer or citation was produced", self.page.locator("#math-source-status").inner_text())

    def test_mobile_layout_stacks_panels_without_horizontal_overflow(self):
        self.page.set_viewport_size({"width": 390, "height": 844})
        self.page.reload(wait_until="networkidle")
        selector = self.page.locator("aside.card").bounding_box()
        workspace = self.page.locator(".layout > section.card").bounding_box()
        self.assertIsNotNone(selector)
        self.assertIsNotNone(workspace)
        self.assertGreater(workspace["y"], selector["y"] + selector["height"] - 1)
        self.assertLessEqual(self.page.locator("body").evaluate("el => el.scrollWidth"), 390)


    def test_resonance_guided_lesson_and_provisional_model_disclosure(self):
        self.page.get_by_label("Topic").select_option("resonance")
        self.page.get_by_role("button", name="Start learning session").click()
        guided = self.page.locator("#guided-model-panel")
        self.assertTrue(guided.is_visible())
        self.assertIn("Teaching · 1 of 4", self.page.locator("#guided-step-count").inner_text())
        self.assertIn("single-degree-of-freedom", self.page.locator("#guided-step-body").inner_text())
        self.page.get_by_role("button", name="Continue").click()
        self.assertIn("Teaching · 2 of 4", self.page.locator("#guided-step-count").inner_text())
        self.page.get_by_role("button", name="Continue").click()
        self.assertIn("provisional", self.page.locator("#guided-step-evidence").inner_text())
        self.page.get_by_role("button", name="Continue").click()
        self.assertIn("135.229 Hz", self.page.locator("#guided-step-body").inner_text())
        self.page.get_by_role("button", name="Start practice").click()
        self.assertTrue(self.page.locator("#question-panel").is_visible())
        self.assertIn("nearest 0.1 Hz", self.page.locator("#question-text").inner_text())
        self.answer("135.2", "Hz")
        self.page.get_by_role("button", name="Check my answer").click()
        self.assertIn("Correct", self.page.locator("#answer-feedback").inner_text())
        self.page.get_by_role("button", name="Continue to practice").click()
        self.answer("0.707", "×")
        self.page.get_by_role("button", name="Check my answer").click()
        self.assertIn("Correct", self.page.locator("#answer-feedback").inner_text())
        self.page.get_by_role("button", name="Finish session").click()
        self.assertEqual(self.page.locator("#final-score").inner_text(), "2 / 2 first-try checks")
        self.page.get_by_label("I approve saving or exporting this session's learning results.").check()
        with self.page.expect_download() as download_info:
            self.page.get_by_role("button", name="Export approved progress (.json)").click()
        record = json.loads(Path(download_info.value.path()).read_text(encoding="utf-8"))
        self.assertEqual(record["lesson"]["id"], "resonance")
        self.assertEqual(record["total"], 2)
        self.assertEqual(record["eventually_correct"], 2)

    def test_resonance_teaching_phase_recovers_after_reload(self):
        self.page.get_by_label("Enable local session recovery").check()
        self.page.get_by_label("Topic").select_option("resonance")
        self.page.get_by_role("button", name="Start learning session").click()
        self.page.get_by_role("button", name="Continue").click()
        self.page.get_by_role("button", name="Continue").click()
        self.page.reload(wait_until="networkidle")
        self.page.get_by_role("button", name="Resume saved lesson").click()
        self.assertTrue(self.page.locator("#guided-model-panel").is_visible())
        self.assertIn("Teaching · 3 of 4", self.page.locator("#guided-step-count").inner_text())

    def test_opt_in_local_resume_recovers_an_interrupted_lesson(self):
        self.page.get_by_label("Enable local session recovery").check()
        self.start_lesson()
        self.answer("2", "m/s²")
        self.page.get_by_role("button", name="Check my answer").click()
        self.assertIn("Not quite", self.page.locator("#answer-feedback").inner_text())
        self.page.reload(wait_until="networkidle")
        resume = self.page.get_by_role("button", name="Resume saved lesson")
        self.assertTrue(resume.is_visible())
        resume.click()
        self.assertIn("Step 1 of 2", self.page.locator("#step-label").inner_text())
        self.assertIn("Newton's second law", self.page.locator("#lesson-title").inner_text())
        self.answer("3", "m/s²")
        self.page.get_by_role("button", name="Check my answer").click()
        self.assertIn("Correct", self.page.locator("#answer-feedback").inner_text())
        self.page.get_by_role("button", name="Continue to practice").click()
        self.assertIn("Guided practice", self.page.locator("#step-label").inner_text())
        self.page.get_by_role("button", name="Clear saved lesson").click()
        self.assertFalse(self.page.get_by_role("button", name="Resume saved lesson").is_visible())


    def test_multi_subject_home_hub_and_local_learner_context(self):
        self.assertTrue(self.page.get_by_role("heading", name="Choose what you want to learn").is_visible())
        language = self.page.locator(".subject-card").filter(has=self.page.get_by_role("heading", name="English & LOTE"))
        self.assertIn("PLANNED PATHWAY", language.inner_text())
        self.assertTrue(language.get_by_role("button", name="Pathway in design").is_disabled())
        self.assertIn("Not yet implemented", language.inner_text())
        for label, topic, expected in [
            ("Open linear equations", "algebra", "Solving linear equations"),
            ("Open density lesson", "density", "Density"),
            ("Newton's second law", "newton", "Newton's second law"),
            ("Cantilever resonance", "resonance", "cantilever resonance"),
        ]:
            self.page.get_by_role("button", name=label).click()
            self.assertEqual(self.page.locator("#topic").input_value(), topic)
            self.assertTrue(self.page.locator("#lesson-panel").is_visible())
            self.assertIn(expected.lower(), self.page.locator("#lesson-title").inner_text().lower())
            self.page.reload(wait_until="networkidle")
        self.page.get_by_label("University").check()
        self.assertIn("University context selected", self.page.locator("#learner-context-note").inner_text())
        self.assertIn("assumptions explicit", self.page.locator("#learner-scaffold-text").inner_text())
        self.assertIn("questions, scoring and saved progress remain unchanged", self.page.locator("#learner-context-note").inner_text())


    def test_personal_and_practical_development_pathways_are_session_only(self):
        self.page.get_by_label("Pathway").select_option("boys")
        self.page.get_by_label("Learning cohort").select_option("14-15")
        self.page.get_by_label("Capability focus").select_option("practical-independence")
        self.page.get_by_role("button", name="Start development activity").click()

        self.assertTrue(self.page.locator("#development-activity").is_visible())
        self.assertTrue(self.page.locator("#development-activity-title").evaluate("el => el === document.activeElement"), "Activity start must move keyboard focus to its heading.")
        self.assertIn("Manage a week of competing commitments", self.page.locator("#development-activity-title").inner_text())
        self.assertIn("Boys' pathway", self.page.locator("#development-pathway-framing").inner_text())
        self.assertIn("14-15 learning cohort", self.page.locator("#development-pathway-framing").inner_text())
        self.assertIn("Step 1 of 6", self.page.locator("#development-stage-count").inner_text())
        self.assertEqual(self.page.locator("#development-stage-title").inner_text(), "Goal")

        self.page.get_by_role("button", name="Next step").click()
        self.assertTrue(self.page.locator("#development-stage-title").evaluate("el => el === document.activeElement"), "Moving activity stages must move focus to the new heading.")
        self.assertEqual(self.page.locator("#development-stage-title").inner_text(), "Learn and model")
        self.page.get_by_role("button", name="Next step").click()
        self.assertEqual(self.page.locator("#development-stage-title").inner_text(), "Practise")
        self.page.get_by_role("button", name="Previous step").click()
        self.assertEqual(self.page.locator("#development-stage-title").inner_text(), "Learn and model")

        self.page.get_by_label("Pathway").select_option("girls")
        self.page.get_by_label("Learning cohort").select_option("12-13")
        self.page.get_by_label("Capability focus").select_option("relationships-and-boundaries")
        self.page.get_by_role("button", name="Start development activity").click()
        self.assertIn("Respect boundaries and ask for help", self.page.locator("#development-activity-title").inner_text())
        self.assertIn("Girls' pathway", self.page.locator("#development-pathway-framing").inner_text())
        boundary = self.page.locator("#development-assessment-boundary").inner_text()
        self.assertIn("trusted adult", boundary)
        self.assertIn("immediate danger", boundary)
        self.assertIn("local emergency services", boundary)
        self.assertIn("Do not share identifying details", boundary)

        # Demonstration and transfer require an actual learner response; text stays in page memory only.
        for _ in range(3):
            self.page.get_by_role("button", name="Next step").click()
        self.assertEqual(self.page.locator("#development-stage-title").inner_text(), "Demonstrate")
        self.assertTrue(self.page.get_by_role("button", name="Next step").is_disabled())
        self.page.get_by_label("Demonstrate your thinking").fill(
            "I would state the boundary clearly, explain the reason and ask a trusted adult for support."
        )
        self.page.get_by_role("button", name="Next step").click()
        self.assertEqual(self.page.locator("#development-stage-title").inner_text(), "Reflect")
        self.page.get_by_label("Reflection (optional)").fill("I would review whether the response was respectful and safe.")
        self.page.get_by_role("button", name="Next step").click()
        self.assertEqual(self.page.locator("#development-stage-title").inner_text(), "Transfer")
        self.assertTrue(self.page.get_by_role("button", name="Finish activity").is_disabled())
        self.page.get_by_label("Transfer: apply the capability in a new situation").fill(
            "I would apply the same boundary and help-seeking approach in a different group situation."
        )
        self.page.get_by_role("button", name="Finish activity").click()
        self.assertFalse(self.page.locator("#development-activity").is_visible())
        self.assertIn("Demonstration response: submitted in this page session; transfer attempt: submitted in this page session",
                      self.page.locator("#development-pathway-status").inner_text())
        self.assertEqual(
            self.page.evaluate("Object.keys(localStorage).filter(key => key.includes('development')).length"),
            0
        )
        self.assertEqual(
            self.page.evaluate("Object.keys(sessionStorage).filter(key => key.includes('development')).length"),
            0
        )

    def test_context_sensitive_scaffolding_is_session_only_and_does_not_change_lesson_content(self):
        self.start_lesson(topic="algebra", level="intermediate")
        original = {
            "title": self.page.locator("#lesson-title").inner_text(),
            "objective": self.page.locator("#objective").inner_text(),
            "formula": self.page.locator("#formula").inner_text(),
            "question": self.page.locator("#question-text").inner_text(),
        }
        self.assertIn("one idea at a time", self.page.locator("#learner-scaffold-text").inner_text())

        self.page.get_by_label("University").check()
        self.assertIn("assumptions explicit", self.page.locator("#learner-scaffold-text").inner_text())
        self.page.get_by_label("Adult / lifelong learning").check()
        self.assertIn("familiar situation", self.page.locator("#learner-scaffold-text").inner_text())

        self.assertEqual(self.page.locator("#lesson-title").inner_text(), original["title"])
        self.assertEqual(self.page.locator("#objective").inner_text(), original["objective"])
        self.assertEqual(self.page.locator("#formula").inner_text(), original["formula"])
        self.assertEqual(self.page.locator("#question-text").inner_text(), original["question"])

        self.page.reload(wait_until="networkidle")
        self.assertTrue(self.page.get_by_label("School").is_checked())
        self.start_lesson(topic="algebra", level="intermediate")
        self.assertIn("one idea at a time", self.page.locator("#learner-scaffold-text").inner_text())

    def test_subject_hub_keyboard_context_selection_and_lesson_activation(self):
        school = self.page.get_by_label("School")
        school.focus()
        self.page.keyboard.press("ArrowRight")
        self.assertTrue(self.page.get_by_label("University").is_checked())
        self.page.keyboard.press("ArrowRight")
        self.assertTrue(self.page.get_by_label("Adult / lifelong learning").is_checked())
        self.page.keyboard.press("Tab")
        focused = self.page.locator(":focus")
        self.assertEqual(focused.get_attribute("data-start-lesson"), "algebra")
        self.page.keyboard.press("Enter")
        self.assertEqual(self.page.locator("#topic").input_value(), "algebra")
        self.assertTrue(self.page.locator("#lesson-panel").is_visible())

    def test_skip_link_is_first_keyboard_target_and_moves_focus_to_main(self):
        self.page.keyboard.press("Tab")
        skip = self.page.get_by_role("link", name="Skip to main content")
        self.assertTrue(skip.evaluate("el => el === document.activeElement"))
        self.page.keyboard.press("Enter")
        self.assertEqual(self.page.locator("main").get_attribute("id"), "main-content")
        self.assertEqual(self.page.evaluate("document.activeElement.id"), "main-content")
        self.assertTrue(self.page.locator("main").evaluate("el => el.matches(':focus')"))

    def test_knowledge_search_explains_query_transmission_and_personal_data_boundary(self):
        note = self.page.locator("#study-knowledge-privacy-note")
        self.assertTrue(note.is_visible())
        self.assertIn("sent to CommonGround", note.inner_text())
        self.assertIn("Do not enter your name", note.inner_text())
        self.assertIn("study-knowledge-privacy-note", self.page.locator("#study-knowledge-query").get_attribute("aria-describedby"))

    def test_visible_interactive_controls_have_accessible_names(self):
        unnamed = self.page.evaluate("""() => {
          const visible = el => !!(el.getClientRects().length) && getComputedStyle(el).visibility !== 'hidden';
          const controls = [...document.querySelectorAll('button, a[href], input:not([type=hidden]), select, textarea, [role=button], [role=link]')].filter(visible);
          return controls.filter(el => {
            const labelledBy = el.getAttribute('aria-labelledby');
            const labelledByText = labelledBy ? labelledBy.split(/\\s+/).map(id => document.getElementById(id)?.innerText || '').join(' ').trim() : '';
            const labelText = el.labels ? [...el.labels].map(label => label.innerText).join(' ').trim() : '';
            const name = el.getAttribute('aria-label') || labelledByText || labelText || el.getAttribute('title') || (el.matches('button,a,[role=button],[role=link]') ? el.innerText.trim() : '');
            return !name;
          }).map(el => el.outerHTML.slice(0, 240));
        }""")
        self.assertEqual(unnamed, [], "Visible controls without accessible names: " + str(unnamed))
        self.assertEqual(self.page.locator("h1").count(), 1)

    def test_accessibility_palette_contrast_meets_text_and_focus_thresholds(self):
        ratios = self.page.evaluate("""() => {
          const rgb = value => value.match(/[\\d.]+/g).slice(0, 3).map(Number);
          const linear = c => { c /= 255; return c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4; };
          const luminance = value => { const [r, g, b] = rgb(value).map(linear); return 0.2126*r + 0.7152*g + 0.0722*b; };
          const ratio = (a, b) => { const [hi, lo] = [luminance(a), luminance(b)].sort((x, y) => y - x); return (hi + 0.05) / (lo + 0.05); };
          const body = getComputedStyle(document.body);
          const tag = getComputedStyle(document.querySelector('.tag'));
          const button = getComputedStyle(document.querySelector('button:not(:disabled)'));
          const disabled = getComputedStyle(document.querySelector('.subject-card button:disabled'));
          const skip = getComputedStyle(document.querySelector('.skip-link'));
          return {
            bodyText: ratio(body.color, body.backgroundColor),
            tagText: ratio(tag.color, tag.backgroundColor),
            buttonText: ratio(button.color, button.backgroundColor),
            disabledButtonText: ratio(disabled.color, disabled.backgroundColor),
            focusBorder: ratio(skip.borderTopColor, skip.backgroundColor)
          };
        }""")
        self.assertGreaterEqual(ratios["bodyText"], 4.5, ratios)
        self.assertGreaterEqual(ratios["tagText"], 4.5, ratios)
        self.assertGreaterEqual(ratios["buttonText"], 4.5, ratios)
        self.assertGreaterEqual(ratios["disabledButtonText"], 4.5, ratios)
        self.assertGreaterEqual(ratios["focusBorder"], 3.0, ratios)

    def test_reduced_motion_and_forced_colours_preferences_are_applied(self):
        self.page.emulate_media(reduced_motion="reduce")
        duration = self.page.locator(".progress span").evaluate("el => getComputedStyle(el).transitionDuration")
        self.assertLess(float(duration.replace("s", "")), 0.001)
        self.page.emulate_media(forced_colors="active")
        self.assertTrue(self.page.evaluate("matchMedia('(forced-colors: active)').matches"))
        border_style = self.page.locator(".tag").nth(0).evaluate("el => getComputedStyle(el).borderTopStyle")
        self.assertEqual(border_style, "solid")

    def test_focus_indicator_is_visible_and_high_contrast_mode_has_fallback(self):
        self.page.keyboard.press("Tab")
        style = self.page.locator(":focus").evaluate("el => getComputedStyle(el)")
        self.assertEqual(style["outlineStyle"], "solid")
        self.assertGreaterEqual(float(style["outlineWidth"].replace("px", "")), 3)
        css = self.page.locator("style").first.inner_text()
        self.assertIn("@media(forced-colors:active)", css)
        self.assertIn("prefers-reduced-motion:reduce", css)


    def test_reduced_motion_uses_non_animated_programmatic_scrolling(self):
        self.page.emulate_media(reduced_motion="reduce")
        self.page.evaluate("""
          window.__studyBuddyScrollOptions = [];
          // Spy on the options supplied by the application. Do not invoke the
          // browser-native method here: forwarding a native prototype method
          // through this test wrapper can lose its Web IDL receiver and throw
          // "Illegal invocation", masking the reduced-motion assertion.
          Element.prototype.scrollIntoView = function(options) {
            window.__studyBuddyScrollOptions.push({
              target: this.id || this.className || this.tagName,
              options: options || {}
            });
          };
        """)
        self.page.get_by_role("button", name="Start development activity").click()
        calls = self.page.evaluate("window.__studyBuddyScrollOptions")
        activity_calls = [call for call in calls if call["target"] == "development-activity"]
        self.assertTrue(activity_calls, "Expected the development activity panel to be brought into view.")
        self.assertEqual(activity_calls[-1]["options"].get("behavior"), "auto")

    def test_subject_hub_semantics_keyboard_and_narrow_mobile_reflow(self):
        self.assertEqual(self.page.locator("main").count(), 1)
        self.assertEqual(self.page.locator("header").count(), 1)
        self.assertEqual(self.page.get_by_role("group", name="Learning context").count(), 1)
        self.assertTrue(self.page.get_by_role("heading", name="Choose what you want to learn").is_visible())
        self.page.keyboard.press("Tab")
        self.assertTrue(self.page.locator(":focus").count() == 1)
        # 640 CSS px is a narrow-layout proxy for a 1280 px viewport at 200% zoom;
        # it is not a substitute for testing actual browser zoom or assistive technology.
        for width in (320, 375, 390, 640):
            self.page.set_viewport_size({"width": width, "height": 844})
            self.assertLessEqual(self.page.locator("body").evaluate("el => el.scrollWidth"), width)
            self.assertTrue(self.page.get_by_role("heading", name="English & LOTE").is_visible())


if __name__ == "__main__":
    unittest.main()
