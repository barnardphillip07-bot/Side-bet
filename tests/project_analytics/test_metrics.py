import unittest
from datetime import datetime, timezone, timedelta

from dingoos_project_analytics.metrics import (
    ratio_metric, cycle_time_median, dependency_cycles,
)


class RatioMetricTests(unittest.TestCase):
    def test_measured_ratio(self):
        result = ratio_metric("EVD-COVERAGE", 3, 4)
        self.assertEqual(result.status, "MEASURED")
        self.assertEqual(result.value, 0.75)
        self.assertEqual(result.sample_size, 4)

    def test_missing_denominator_is_unmeasured(self):
        result = ratio_metric("EVD-COVERAGE", 0, None)
        self.assertEqual(result.status, "UNMEASURED")
        self.assertIsNone(result.value)

    def test_zero_denominator_is_unmeasured_not_zero_percent(self):
        result = ratio_metric("EVD-COVERAGE", 0, 0)
        self.assertEqual(result.status, "UNMEASURED")
        self.assertIsNone(result.value)

    def test_invalid_counts_rejected(self):
        with self.assertRaises(ValueError):
            ratio_metric("EVD-COVERAGE", 5, 4)


class CycleTimeTests(unittest.TestCase):
    def test_median_cycle_time(self):
        t0 = datetime(2026, 1, 1, tzinfo=timezone.utc)
        starts = [t0, t0]
        ends = [t0 + timedelta(seconds=10), t0 + timedelta(seconds=30)]
        result = cycle_time_median(starts, ends)
        self.assertEqual(result.value, 20.0)
        self.assertEqual(result.sample_size, 2)

    def test_no_data_is_unmeasured(self):
        result = cycle_time_median([], [])
        self.assertEqual(result.status, "UNMEASURED")


class DependencyCycleTests(unittest.TestCase):
    def test_detects_blocking_cycle(self):
        items = [
            {"id": "A", "dependencies": [{"target_id": "B", "relation": "BLOCKS"}]},
            {"id": "B", "dependencies": [{"target_id": "A", "relation": "REQUIRES_EVIDENCE"}]},
        ]
        self.assertEqual(dependency_cycles(items), [["A", "B", "A"]])

    def test_ignores_nonblocking_lineage_cycle(self):
        items = [
            {"id": "A", "dependencies": [{"target_id": "B", "relation": "DERIVES_FROM"}]},
            {"id": "B", "dependencies": [{"target_id": "A", "relation": "DERIVES_FROM"}]},
        ]
        self.assertEqual(dependency_cycles(items), [])


if __name__ == "__main__":
    unittest.main()
