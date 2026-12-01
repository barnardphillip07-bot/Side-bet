import unittest
from dingoos_eis.engine import (
    HashChainLedger, bkt_update, contribution_score, leverage_multiplier,
    retention_schedule_score, topological_order,
)


class EISEngineTests(unittest.TestCase):
    def test_leverage_is_logarithmic_bounded_and_monotone(self):
        values = [leverage_multiplier(n) for n in (0, 1, 10, 100, 10000)]
        self.assertEqual(values[0], 1.0)
        self.assertEqual(values, sorted(values))
        self.assertLessEqual(values[-1], 2.0)

    def test_leverage_rejects_invalid_count(self):
        for value in (-1, 1.5, True):
            with self.assertRaises(ValueError):
                leverage_multiplier(value)

    def test_score_requires_complete_vector(self):
        scores = contribution_score(dict(D=80, M=80, E=80, R=80, U=80, C=80), 10)
        self.assertAlmostEqual(scores["base_score"], 80)
        with self.assertGreaterEqual(scores["total_score"], scores["base_score"])
        with self.assertRaises(ValueError):
            contribution_score({"D": 100})

    def test_bkt_correct_increases_mastery(self):
        self.assertGreater(bkt_update(.4, True, p_learn=.1, p_guess=.2, p_slip=.1), .4)

    def test_bkt_incorrect_decreases_mastery(self):
        self.assertLess(bkt_update(.8, False, p_learn=.05, p_guess=.2, p_slip=.1), .8)

    def test_retention_schedule(self):
        self.assertAlmostEqual(retention_schedule_score(.8, 10, 10), .4)

    def test_dag_order_and_cycle(self):
        order = topological_order({"a": [], "b": ["a"], "c": ["b"]})
        self.assertLess(order.index("a"), order.index("b"))
        with self.assertRaises(ValueError):
            topological_order({"a": ["b"], "b": ["a"]})

    def test_dag_missing_node(self):
        with self.assertRaises(ValueError):
            topological_order({"a": ["missing"]})

    def test_ledger_tamper_detection(self):
        ledger = HashChainLedger()
        ledger.append(event_type="CREDIT_PENDING", contribution_id="c1",
                      recipient_id="r1", amount=10, adjudication_ref="review-1",
                      timestamp="2026-12-01T00:00:00+00:00")
        self.assertTrue(ledger.verify())
        ledger.events[0]["amount"] = 999
        self.assertFalse(ledger.verify())


if __name__ == "__main__":
    unittest.main()
