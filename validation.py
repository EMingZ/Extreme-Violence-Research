# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
"""Validate the study CSV files and tabulate the results used in Figures 2 and 3."""

import csv
import re
from collections import Counter
from datetime import date

import argparse
import json
from pathlib import Path

from coding import check

FIELDS = [
    "case_id",
    "court",
    "event_date",
    "event_year",
    "setting_group",
    "target_scope",
    "target_selection",
    "precipitating_factor",
    "fatalities",
    "injuries",
    "documented_purpose",
    "inferred_purpose",
    "sex",
    "prior_conviction",
    "victim_group",
    "violence_type",
    "offence",
    "sentence_type",
    "sentence_months",
    "suspended_sentence",
    "combined_sentence",
    "judgment_date",
    "psychiatric_assessment",
    "case_type",
]


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        check(
            reader.fieldnames and len(set(reader.fieldnames)) == len(reader.fieldnames),
            "Duplicate headers",
        )
        return list(reader)


def schema(path):
    d = read(path)
    check([x["column"] for x in d] == FIELDS, "Dictionary order or names differ")
    return {x["column"]: x for x in d}


def tags(r, k):
    return set(r[k].split("|")) if r[k] else set()


def validate(rows, d):
    check(
        rows and len({x["case_id"] for x in rows}) == len(rows),
        "Empty or duplicate IDs",
    )
    for n, r in enumerate(rows, 2):

        def test(ok, msg, n=n):
            check(ok, f"CSV row {n}: {msg}")

        test(list(r) == FIELDS, "Column order or width")
        for k, v in r.items():
            test(isinstance(v, str) and v == v.strip(), k)
            meta = d[k]
            if not v:
                test(meta["missing_values"].startswith("Blank"), k + " missing")
                continue
            kind = meta["type"]
            if kind in ("category", "multilabel"):
                allowed = set(meta["allowed_values_or_unit"].split(" | "))
                missing = set(meta["missing_values"].split(" (")[0].split(" | ")) & {
                    "unknown",
                    "not_reported",
                    "not_applicable",
                    "indeterminate",
                }
                t = tags(r, k)
                test(t <= allowed | missing and len(t) == len(v.split("|")), k)
                test(
                    len(t) == 1
                    or (kind == "multilabel" and not t & (missing | {"undetermined"})),
                    k,
                )
            elif kind == "integer":
                test(re.fullmatch("[0-9]+", v), k)
            elif kind == "date":
                test(date.fromisoformat(v).isoformat() == v, k)
        test(
            r["event_year"].isdigit()
            and (
                not r["event_date"]
                or r["event_date"][:4] == r["event_year"]
                and r["event_date"] <= r["judgment_date"]
            ),
            "date conflict",
        )
        fixed = r["sentence_type"] == "fixed_term_imprisonment"
        test(
            (
                fixed
                and int(r["sentence_months"] or 0) > 0
                and r["suspended_sentence"] in ("yes", "no")
            )
            or (
                not fixed
                and not r["sentence_months"]
                and r["suspended_sentence"] == "not_applicable"
            ),
            "sentence conflict",
        )
        explicit = tags(r, "documented_purpose")
        inferred = tags(r, "inferred_purpose")
        test(
            (explicit or inferred)
            and not explicit & inferred
            and not ("undetermined" in explicit and inferred),
            "purpose conflict",
        )
        place = "setting_based" in tags(r, "target_selection")
        scope = r["target_scope"]
        test(
            scope == "multiple_direct_targets"
            or place == (scope == "persons_in_setting_exposed"),
            "scope conflict",
        )
        test(
            scope != "multiple_direct_targets"
            or tags(r, "target_selection") - {"setting_based"},
            "no direct target mode",
        )


def summary(rows):
    def count(k):
        return dict(Counter(x[k] for x in rows))

    def label(k, v):
        return sum(v in tags(x, k) for x in rows)

    types = ["acute", "mental_disorder", "substance_influenced", "cumulative"]
    documented = [tags(r, "documented_purpose") - {"undetermined"} for r in rows]
    inferred = [tags(r, "inferred_purpose") for r in rows]
    both = sum(bool(d and i) for d, i in zip(documented, inferred))
    a = sum(bool(d) for d in documented)
    b = sum(bool(d or i) for d, i in zip(documented, inferred))
    modes = ["specific_target", "opportunistic", "group_based", "setting_based"]
    purposes = [
        "emotional_release",
        "retaliation",
        "self_directed_outcome",
        "instrumental_goal",
        "attention_seeking",
    ]
    offences = [
        "endangering_public_security_by_dangerous_means",
        "arson",
        "intentional_homicide",
        "intentional_injury",
    ]
    scopes = ["multiple_direct_targets", "persons_in_setting_exposed", "single_target"]
    fig2 = {
        "years": {
            str(y): sum(r["event_year"] == str(y) for r in rows)
            for y in range(2009, 2024)
        },
        "selection": {
            t: {
                m: sum(
                    r["case_type"] == t and m in tags(r, "target_selection")
                    for r in rows
                )
                for m in modes
            }
            for t in types + ["other", "indeterminate"]
        },
        "purposes": {
            k: [
                label("documented_purpose", k),
                sum(
                    k in (tags(r, "documented_purpose") | tags(r, "inferred_purpose"))
                    for r in rows
                ),
            ]
            for k in purposes
        },
        "scope": {
            o: {
                s: sum(o in tags(r, "offence") and r["target_scope"] == s for r in rows)
                for s in scopes
            }
            for o in offences
        },
        "overlapping_offences": sum(
            len(tags(r, "offence") & set(offences)) > 1 for r in rows
        ),
    }
    return {
        "multiple_offences_all_codes": sum(len(tags(r, "offence")) > 1 for r in rows),
        "purpose_sources": {
            "documented_only": a - both,
            "inferred_only": b - a,
            "both": both,
            "neither": len(rows) - b,
        },
        "inferred_labels": dict(Counter(k for labels in inferred for k in sorted(labels))),
        "figure2": fig2,
        "records": len(rows),
        "fields": len(FIELDS),
        "years": count("event_year"),
        "cases_2014_2018": sum("2014" <= r["event_year"] <= "2018" for r in rows),
        "types": count("case_type"),
        "scope": count("target_scope"),
        "combined_modes": sum(
            {"specific_target", "opportunistic"} <= tags(r, "target_selection")
            for r in rows
        ),
        "setting": label("target_selection", "setting_based"),
        "setting_and_multiple": sum(
            "setting_based" in tags(r, "target_selection")
            and r["target_scope"] == "multiple_direct_targets"
            for r in rows
        ),
        "purposes": {"explicit": a, "including_inferred": b, "unknown": len(rows) - b},
        "assessments": count("psychiatric_assessment"),
        "sentences": count("sentence_type"),
        "available": {
            k: sum(bool(r[k]) for r in rows) for k in ("fatalities", "injuries")
        },
        "violence": {
            k: label("violence_type", k)
            for k in ("vehicle_related", "physical_assault", "fire")
        },
        "figure3_n": len(rows),
        "two_forms": sum(len(tags(r, "violence_type")) == 2 for r in rows),
        "figure3": {
            t: dict(
                Counter(vehicle_related=0, physical_assault=0, fire=0), **Counter(
                    v
                    for r in rows
                    if r["case_type"] == t
                    for v in r["violence_type"].split("|")
                )
            )
            for t in types + ["other", "indeterminate"]
        },
    }

def load_release(folder):
    rows = read(folder / "dataset.csv")
    validate(rows, schema(folder / "data_dictionary.csv"))
    check(len(rows) == 94, "Expected the 94-case release")
    check(all(2009 <= int(r["event_year"]) <= 2023 for r in rows), "Year outside study")
    return rows


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, help="Directory containing both CSV files")
    print(json.dumps(summary(load_release(parser.parse_args().folder)), indent=2))
