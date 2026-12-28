# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
import copy
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from data import encode, schema, summary, validate
from model import ROOT, interpret, live, parse, payload
from research import main

EX = ROOT / "examples"
D = schema(ROOT / "tests/schema.csv")


def fixture(name):
    return (EX / name).read_text(encoding="utf8")


class TestResearch(unittest.TestCase):
    def setUp(self):
        self.review = parse(fixture("reviewed.json"))
        self.r = encode(self.review, D)[0]

    def test_screen_order(self):
        s = parse(fixture("stages.json"))[0]
        for changes, result in [
            ({"excluded": True}, "exclude"),
            ({"extreme": False}, "exclude"),
            ({"opportunistic": None}, "review"),
            ({"opportunistic": False}, "exclude"),
            ({}, "include"),
        ]:
            self.assertEqual(
                interpret("screen", json.dumps([{**s, **changes}]))["suggestion"],
                result,
            )
        self.assertEqual(
            interpret("screen", json.dumps([{**s, "excluded": True}, s]))["suggestion"],
            "include",
        )
        for bad in [[], [{}], [{**s, "extreme": 1}], [{**s, "basis": ""}]]:
            with self.assertRaises(ValueError):
                interpret("screen", json.dumps(bad))

    def test_screening_and_extraction_rules_agree(self):
        screening = payload("screen", "example", "offline")["messages"][1]["content"]
        extraction = payload("extract", "example", "offline")["messages"][1]["content"]
        rules = screening.split("逐一核实：", 1)[1].split("只返回JSON数组", 1)[0].strip()
        self.assertIn("court_link", rules)
        self.assertIn(rules, extraction)

    def test_distorted_target_selection(self):
        base = {**parse(fixture("stages.json"))[0], "opportunistic": False}
        for changes, expected in [
            ({"court_link": True, "impaired": None}, "include"),
            ({"target_link": True, "impaired": True}, "include"),
            ({"impaired": True}, "exclude"),
            ({"target_link": True}, "exclude"),
            ({"target_link": True, "impaired": None}, "review"),
            ({"court_link": True, "excluded": True}, "exclude"),
            ({"court_link": True, "extreme": False}, "exclude"),
            ({"court_link": None, "group_based": True}, "include"),
            ({"public_risk": True}, "include"),
        ]:
            response = json.dumps([{**base, **changes}])
            self.assertEqual(interpret("screen", response)["suggestion"], expected)

    def test_extract(self):
        f = fixture("response.json")
        self.assertEqual(len(interpret("extract", "```json\n" + f + "```")), 21)
        for bad in ["{}", "null", '{"a":1,"a":2}', f[:-3], f.replace('男"', '"')]:
            with self.assertRaises(ValueError):
                interpret("extract", bad)

    @patch("model.urllib.request.urlopen")
    @patch.dict("os.environ", {"DEEPSEEK_API_KEY": "example-only"})
    def test_request_without_network(self, url):
        body = payload("extract", fixture("judgment.txt"), "deepseek-flash")
        self.assertEqual(body["temperature"], 0)
        self.assertTrue(
            body["messages"][1]["content"].endswith(fixture("judgment.txt"))
        )
        response = url.return_value.__enter__.return_value
        response.read.return_value = json.dumps(
            {
                "choices": [
                    {
                        "finish_reason": "stop",
                        "message": {"content": fixture("response.json")},
                    }
                ]
            }
        )
        self.assertEqual(len(interpret("extract", live(body))), 21)
        response.read.return_value = '{"choices":[{"finish_reason":"length"}]}'
        with self.assertRaises(ValueError):
            live(body)

    def test_duplicates(self):
        x = copy.deepcopy(self.review[0])
        x["docket"] = "(2020) 示例刑初1号"
        with self.assertRaises(ValueError):
            encode(self.review + [x], D)
        with self.assertRaises(ValueError):
            validate([self.r, self.r], D)
        self.review[0]["offence"] *= 2
        self.assertEqual(encode(self.review, D)[0]["offence"], "intentional_injury")

    def test_conflicts(self):
        for k, v in [
            ("target_scope", "persons_in_setting_exposed"),
            ("offence", "arson|arson"),
            ("case_type", "invalid"),
            ("event_date", "2021-12-01"),
            ("fatalities", "-1"),
            ("judgment_date", "2019-01-01"),
            ("sentence_months", ""),
            ("inferred_purpose", "emotional_release"),
            ("documented_purpose", ""),
            ("sex", ""),
            ("victim_group", "indeterminate|drivers"),
        ]:
            with self.subTest(k=k), self.assertRaises(ValueError):
                validate([{**self.r, k: v}], D)

    def test_blank_and_zero(self):
        self.assertEqual(summary([self.r])["available"]["fatalities"], 1)
        self.assertEqual(
            summary([{**self.r, "fatalities": ""}])["available"]["fatalities"], 0
        )

    def test_manual_decision(self):
        self.review[0]["event_date"] = "2020年6月1日"
        self.assertEqual(
            encode(self.review + [{"docket": "test", "decision": "exclude"}], D)[0],
            self.r,
        )
        self.review[0]["decision"] = "review"
        with self.assertRaises(ValueError):
            encode(self.review, D)

    def test_batch(self):
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            for name in ["a", "b"]:
                (root / (name + ".txt")).write_text(
                    fixture("judgment.txt"), encoding="utf8"
                )
                (root / (name + ".json")).write_text(
                    fixture("response.json"), encoding="utf8"
                )
            with (
                patch(
                    "sys.argv",
                    ["research.py", "extract", t, str(root / "out"), "--response", t],
                ),
                patch("research.live") as net,
            ):
                main()
                net.assert_not_called()
                self.assertEqual(len(list((root / "out").glob("*.json"))), 2)
                with self.assertRaises(ValueError):
                    main()

    def test_case_priority(self):
        r = self.review[0]
        ev = {
            "substance_influenced": True,
            "mental_disorder": True,
            "cumulative": True,
            "acute": True,
            "other": True,
        }
        r["case_evidence"] = ev
        with self.assertRaises(ValueError):
            encode([r], D)
        r.pop("case_type")
        for k in ev:
            self.assertEqual(encode([r], D)[0]["case_type"], k)
            ev[k] = False
        self.assertEqual(encode([r], D)[0]["case_type"], "indeterminate")

    def test_draft_requires_review(self):
        from data import draft

        record = draft(parse(fixture("response.json")), D)["reviewed"]
        self.assertEqual(record["docket"], self.review[0]["docket"])
        with self.assertRaises(ValueError):
            encode([record], D)
