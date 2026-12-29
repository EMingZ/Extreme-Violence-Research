# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
import itertools
import unittest

from coding import classify, eligible, stage


class Rules(unittest.TestCase):
    def test_stage_truth_table(self):
        keys = ("extreme", "exclusion", "on_site", "association", "public_risk")
        for flags in itertools.product((False, True), repeat=5):
            result = stage(**dict(zip(keys, flags)))
            self.assertEqual(result, flags[:2] == (True, False) and sum(flags[2:]) > 0)

    def test_stage_boundaries(self):
        first = dict(extreme=True, exclusion=True, on_site=False,
                     association=False, public_risk=False)
        later = dict(first, exclusion=False, association=True)
        self.assertTrue(eligible([first, later]))
        self.assertFalse(eligible([first, dict(later, extreme=False)]))
        with self.assertRaises(ValueError):
            eligible([later, dict(first, public_risk=None)])
        with self.assertRaises(ValueError):
            eligible([])

    def test_priority(self):
        order = ["substance_influenced", "mental_disorder", "cumulative", "acute", "other"]
        flags = dict.fromkeys(order, True)
        for name in order:
            self.assertEqual(classify(flags), name)
            flags[name] = False
        self.assertEqual(classify(flags), "indeterminate")
        with self.assertRaises(ValueError):
            classify({})
