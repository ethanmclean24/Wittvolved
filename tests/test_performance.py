from dataclasses import replace
import unittest
from unittest.mock import patch

from performance.run import Attempt, measure, run_workflow


class BenchmarkTest(unittest.TestCase):
    def test_reconciles_concurrent_successes_with_stored_events(self):
        result = measure(workers=2, attempts=6)
        self.assertEqual((result.successes, result.errors, result.stored_events), (6, 0, 6))
        self.assertTrue(result.checks_passed)

    def test_workload_errors_are_counted_and_missing_writes_fail_reconciliation(self):
        def incomplete_workload(service, index):
            if index == 0:
                return Attempt(0.5, "Busy attempt", error="SQLITE_BUSY: database is locked")
            return replace(run_workflow(service, index), event_id=9999)

        with patch("performance.run.run_workflow", incomplete_workload):
            result = measure(workers=1, attempts=2)
        self.assertEqual((result.successes, result.errors, result.sqlite_busy_errors), (1, 1, 1))
        self.assertEqual(result.post_write, "pass")
        self.assertFalse(result.reconciled)
        self.assertFalse(result.checks_passed)
