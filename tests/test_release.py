# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
"""Check against published figure labels independently of plotting code."""

import os
import unittest
from pathlib import Path

from data import encode, read, schema, summary, validate


@unittest.skipUnless(os.getenv("EV_DATA"), "Set EV_DATA to a v1.0 data directory")
class Release(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        p = Path(os.environ["EV_DATA"])
        cls.rows = read(p / "dataset.csv")
        cls.d = schema(p / "data_dictionary.csv")
        validate(cls.rows, cls.d)
        cls.s = summary(cls.rows)

    def test_roundtrip(self):
        # Serialization check, not a reconstruction of original human decisions.
        reviewed = [dict(r, docket=r["case_id"], decision="include") for r in self.rows]
        for r in reviewed:
            for k, v in self.d.items():
                if v["type"] == "multilabel":
                    r[k] = r[k].split("|") if r[k] else []
        self.assertEqual(encode(reviewed, self.d), self.rows)

    def test_overview(self):
        q = self.s["figure2"]
        self.assertEqual(
            list(q["years"].values()),
            [1, 0, 1, 2, 8, 11, 15, 18, 17, 6, 10, 2, 1, 0, 1],
        )
        self.assertEqual(
            [list(v.values()) for v in q["selection"].values()],
            [
                [21, 31, 1, 18],
                [5, 10, 2, 12],
                [5, 12, 0, 8],
                [1, 5, 3, 4],
                [0, 0, 0, 1],
                [0, 0, 1, 1],
            ],
        )
        self.assertEqual(
            list(q["purposes"].values()), [[36, 40], [23, 33], [2, 2], [1, 2], [2, 2]]
        )
        self.assertEqual(
            [list(v.values()) for v in q["scope"].values()],
            [[46, 14, 0], [4, 16, 0], [11, 0, 2], [2, 0, 0]],
        )
        self.assertEqual(q["overlapping_offences"], 2)

    def test_violence(self):
        s = self.s
        self.assertEqual(
            s["types"],
            {
                "acute": 47,
                "mental_disorder": 19,
                "substance_influenced": 13,
                "cumulative": 11,
                "other": 1,
                "indeterminate": 2,
            },
        )
        self.assertEqual(
            [
                [row[k] for k in ("vehicle_related", "physical_assault", "fire")]
                for row in s["figure3"].values()
            ],
            [[39, 17, 7], [7, 9, 7], [11, 7, 1], [4, 6, 3], [0, 0, 1], [1, 1, 1]],
        )
        self.assertEqual((s["figure3_n"], s["two_forms"]), (93, 29))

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
            [93, 24, 67, 27, 44, 14],
        )
        self.assertEqual(
            s["purposes"], {"explicit": 49, "including_inferred": 64, "unknown": 29}
        )
        self.assertEqual(s["available"], {"fatalities": 23, "injuries": 74})
        self.assertEqual(s["assessments"]["yes"], 35)
        self.assertEqual(s["sentences"]["fixed_term_imprisonment"], 77)
        self.assertEqual(
            s["scope"],
            {
                "multiple_direct_targets": 61,
                "persons_in_setting_exposed": 30,
                "single_target": 2,
            },
        )
        self.assertEqual(
            schema(Path(__file__).parent / "schema.csv"),
            {
                k: {
                    n: v[n]
                    for n in (
                        "column",
                        "type",
                        "allowed_values_or_unit",
                        "missing_values",
                    )
                }
                for k, v in self.d.items()
            },
        )
