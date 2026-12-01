import unittest
from study_buddy.service import InMemoryProgressStore, StudyBuddy

class StudyBuddyVerticalSliceTests(unittest.TestCase):
    def setUp(self):
        self.store = InMemoryProgressStore()
        self.buddy = StudyBuddy(self.store)
    def test_lesson_contains_objective_explanation_example_question(self):
        lesson = self.buddy.start("newton_second_law")
        self.assertIn("F = m", lesson.objective)
        self.assertIn("F = m × a", lesson.explanation)
        self.assertIn("6 N", lesson.worked_example)
        self.assertIn("resultant force", lesson.question)
    def test_correct_answer_passes(self):
        self.buddy.start("newton_second_law")
        result = self.buddy.assess("6 N")
        self.assertEqual(result.score, 100)
        self.assertTrue(result.passed)
    def test_missing_unit_is_partial_credit(self):
        self.buddy.start("newton_second_law")
        result = self.buddy.assess("6")
        self.assertEqual(result.score, 50)
        self.assertFalse(result.passed)
        self.assertIn("unit", result.feedback)
    def test_wrong_value_does_not_pass(self):
        self.buddy.start("newton_second_law")
        self.assertFalse(self.buddy.assess("9 N").passed)
    def test_wrong_value_containing_six_digit_does_not_pass(self):
        self.buddy.start("newton_second_law")
        self.assertFalse(self.buddy.assess("16 N").passed)
    def test_level_changes_explanation(self):
        foundation = self.buddy.start("newton_second_law", "foundation").explanation
        advanced = self.buddy.start("newton_second_law", "advanced").explanation
        self.assertNotEqual(foundation, advanced)
        self.assertIn("dp/dt", advanced)
    def test_invalid_topic_and_level_rejected(self):
        with self.assertRaises(ValueError): self.buddy.start("quantum gravity")
        with self.assertRaises(ValueError): self.buddy.start("newton_second_law", "expert")
    def test_progress_requires_approval(self):
        self.buddy.start("newton_second_law")
        self.buddy.assess("6 N")
        self.assertFalse(self.buddy.approve_progress(False))
        self.assertEqual(self.store.records, [])
    def test_approved_progress_is_recorded_once(self):
        self.buddy.start("newton_second_law", "intermediate")
        self.buddy.assess("6 N")
        self.assertTrue(self.buddy.approve_progress(True))
        self.assertTrue(self.buddy.approve_progress(True))
        self.assertEqual(len(self.store.records), 1)
        self.assertEqual(self.store.records[0]["score"], "100")
    def test_cannot_assess_before_start(self):
        with self.assertRaises(RuntimeError): self.buddy.assess("6 N")
    def test_cannot_save_before_assessment(self):
        self.buddy.start("newton_second_law")
        with self.assertRaises(RuntimeError): self.buddy.approve_progress(True)

if __name__ == "__main__":
    unittest.main()
