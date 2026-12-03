import unittest

from study_buddy.mvp import (Lesson, RubricCriterion, demo_lesson,
                             evaluate_answer, run_session)


class StudyBuddyMVPTests(unittest.TestCase):
    def test_demo_lesson_has_objective_and_diagnostic(self):
        lesson = demo_lesson()
        self.assertTrue(lesson.objective)
        self.assertTrue(lesson.diagnostic_question)
        self.assertGreaterEqual(len(lesson.rubric), 3)

    def test_all_declared_terms_match(self):
        result = evaluate_answer(demo_lesson(),
            "The net force causes acceleration; acceleration equals force divided by mass; units m/s^2.")
        self.assertEqual((result.score, result.total), (3, 3))

    def test_partial_evidence_is_reported(self):
        result = evaluate_answer(demo_lesson(), "Net force causes acceleration.")
        self.assertLess(result.score, result.total)
        self.assertIn("Revisit", result.feedback)

    def test_case_and_punctuation_do_not_change_matching(self):
        a = evaluate_answer(demo_lesson(), "NET FORCE; acceleration; mass; m/s^2")
        b = evaluate_answer(demo_lesson(), "net force, acceleration, mass, m/s^2")
        self.assertEqual(a.score, b.score)

    def test_empty_answer_rejected(self):
        with self.assertRaises(ValueError):
            evaluate_answer(demo_lesson(), "  ")

    def test_empty_rubric_rejected(self):
        with self.assertRaises(ValueError):
            Lesson("t", "l", "o", "e", "w", "q", ())

    def test_progress_not_saved_by_default(self):
        result = run_session(demo_lesson(), "net force and mass")
        self.assertEqual(result.topic, "Newton's second law")

    def test_approval_without_authenticated_adapter_fails_closed(self):
        with self.assertRaisesRegex(RuntimeError, "Knowledge Snowflake"):
            run_session(demo_lesson(), "net force", approve_progress=True)

    def test_approved_progress_calls_supplied_adapter(self):
        class Sink:
            def __init__(self): self.records = []
            def save_approved_progress(self, record): self.records.append(record)
        sink = Sink()
        run_session(demo_lesson(), "net force and mass", approve_progress=True,
                    progress_sink=sink)
        self.assertEqual(len(sink.records), 1)
        self.assertEqual(sink.records[0]["topic"], "Newton's second law")


if __name__ == "__main__":
    unittest.main()
