# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
"""Check against published figure labels independently of plotting code."""

import os
import unittest
from pathlib import Path

from validation import load_release, summary


@unittest.skipUnless(os.getenv("EV_DATA"), "Set EV_DATA to the 94-case data directory")
class Release(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        p = Path(os.environ["EV_DATA"])
        cls.s = summary(load_release(p))

    def test_overview(self):
        q = self.s["figure2"]
        self.assertEqual(
            list(q["years"].values()),
            [1, 0, 1, 4, 7, 10, 13, 18, 17, 7, 11, 3, 1, 0, 1],
        )
        self.assertEqual(
            [list(v.values()) for v in q["selection"].values()],
            [
                [21, 29, 0, 18],
                [7, 15, 2, 14],
                [5, 13, 0, 9],
                [1, 5, 3, 4],
                [0, 0, 0, 1],
                [0, 0, 0, 1],
            ],
        )
        self.assertEqual(
            list(q["purposes"].values()), [[36, 41], [22, 32], [2, 2], [3, 4], [2, 2]]
        )
        self.assertEqual(
            [list(v.values()) for v in q["scope"].values()],
            [[46, 14, 0], [5, 16, 0], [11, 0, 3], [1, 0, 0]],
        )
        self.assertEqual(q["overlapping_offences"], 2)
        self.assertEqual(self.s["multiple_offences_all_codes"], 12)

    def test_purpose_sources(self):
        self.assertEqual(
            self.s["purpose_sources"],
            {"documented_only": 49, "inferred_only": 15, "both": 1, "neither": 29},
        )
        self.assertEqual(
            self.s["inferred_labels"],
            {"retaliation": 10, "emotional_release": 5, "instrumental_goal": 1},
        )

    def test_violence(self):
        s = self.s
        self.assertEqual(
            s["types"],
            {
                "acute": 44,
                "mental_disorder": 23,
                "substance_influenced": 14,
                "cumulative": 11,
                "other": 1,
                "indeterminate": 1,
            },
        )
        self.assertEqual(
            [
                [row[k] for k in ("vehicle_related", "physical_assault", "fire")]
                for row in s["figure3"].values()
            ],
            [[36, 17, 7], [8, 13, 8], [12, 8, 1], [4, 6, 3], [0, 0, 1], [0, 0, 1]],
        )
        self.assertEqual((s["figure3_n"], s["two_forms"]), (94, 31))

    def test_validation(self):
        s = self.s
        self.assertEqual(
            [
                s[k]
                for k in (
                    "records",
                    "fields",
                    "cases_2014_2018",
                    "combined_modes",
                    "setting",
                    "setting_and_multiple",
                )
            ],
            [94, 24, 65, 31, 47, 17],
        )
        self.assertEqual(
            s["purposes"], {"explicit": 50, "including_inferred": 65, "unknown": 29}
        )
        self.assertEqual(s["available"], {"fatalities": 24, "injuries": 75})
        self.assertEqual(s["assessments"]["yes"], 39)
        self.assertEqual(s["sentences"]["fixed_term_imprisonment"], 77)
        self.assertEqual(
            s["scope"],
            {
                "multiple_direct_targets": 61,
                "persons_in_setting_exposed": 30,
                "single_target": 3,
            },
        )
        self.assertEqual(s["violence"], {"vehicle_related": 60, "physical_assault": 44, "fire": 21})

    def test_zero_and_missing_casualties(self):
        rows = load_release(Path(os.environ["EV_DATA"]))
        for field, zeros, missing in (("fatalities", 5, 70), ("injuries", 3, 19)):
            with self.subTest(field=field):
                self.assertEqual(sum(r[field] == "0" for r in rows), zeros)
                self.assertEqual(sum(r[field] == "" for r in rows), missing)
