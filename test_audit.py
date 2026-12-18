import json
import unittest
from pathlib import Path

import numpy as np

from audit import equal_tie_selection


class AuditTests(unittest.TestCase):
    def test_ties_are_fractional_and_fill_capacity(self):
        observed = equal_tie_selection(np.array([.8, .5, .5, .1]), 2)
        np.testing.assert_allclose(observed, [1, .5, .5, 0])

    def test_published_metrics_reconcile(self):
        data = json.loads(Path(__file__).with_name('results.json').read_text())
        audit = data['audit']
        self.assertLess(audit['train_to'], audit['test_from'])
        self.assertEqual(audit['raw_rows'], audit['train_rows'] + audit['test_rows'] +
                         audit['excluded_missing_date_or_label_or_id'])
        for row in data['ranking'].values():
            self.assertAlmostEqual(row['slots'], row['attendees_selected'] + row['no_shows_selected'])
            self.assertAlmostEqual(row['precision'], row['attendees_selected'] / row['slots'])

    def test_tie_selection_at_full_capacity_and_summary_reconciles(self):
        from audit import summarize

        observed = equal_tie_selection(np.array([.9, .1, .1]), 3)
        np.testing.assert_allclose(observed, [1, 1, 1])
        summary = summarize([("2026-01-01", 10, 3, 6, 2.5),
                             ("2026-01-02", 5, 2, 3, 1.0)])
        self.assertEqual(summary["rows"], 15)
        self.assertEqual(summary["slots"], 5)
        self.assertAlmostEqual(summary["precision"], 3.5 / 5)
        self.assertAlmostEqual(summary["recall"], 3.5 / 9)
        self.assertAlmostEqual(summary["no_shows_selected"], 1.5)
        self.assertAlmostEqual(summary["attendees_outside_cutoff"], 5.5)
