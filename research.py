# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
"""Offline by default. All outputs must be new paths."""

import argparse
import csv
import json
import subprocess
import sys
from pathlib import Path

from data import FIELDS, draft, encode, read, schema, summary, validate
from model import ROOT, check, interpret, live, parse, payload


def write(path, text):
    with path.open("x", encoding="utf8") as f:
        f.write(text)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    sub = cli.add_subparsers(dest="task", required=True)
    for task in ["screen", "extract", "draft", "encode", "validate", "figures"]:
        p = sub.add_parser(task)
        p.add_argument("input", type=Path)
        if task in ("screen", "extract"):
            group = p.add_mutually_exclusive_group(required=True)
            group.add_argument(
                "--response",
                type=Path,
                help="Offline JSON content, not the API envelope",
            )
            group.add_argument(
                "--send-to-deepseek",
                action="store_true",
                help="Upload this document to DeepSeek; charges may apply",
            )
            p.add_argument("--model", default="deepseek-flash")
        else:
            p.add_argument("dictionary", type=Path)
        if task != "validate":
            p.add_argument("output", type=Path)
    args = cli.parse_args()
    if hasattr(args, "output"):
        check(not args.output.exists(), "Output exists")
    if args.task in ("screen", "extract"):
        batch = args.input.is_dir()
        docs = sorted(args.input.glob("*.txt")) if batch else [args.input]
        check(
            docs and all(f.is_file() and not f.is_symlink() for f in docs),
            "Expected regular document files",
        )
        if batch:
            if not args.send_to_deepseek:
                check(
                    args.response.is_dir(), "Batch replay requires a response directory"
                )
            args.output.mkdir()
        for doc in docs:
            body = payload(args.task, doc.read_text(encoding="utf-8-sig"), args.model)
            if args.send_to_deepseek:
                content = live(body)
            else:
                fixture = (
                    args.response / (doc.stem + ".json") if batch else args.response
                )
                content = fixture.read_text(encoding="utf-8-sig")
            result = interpret(args.task, content)
            output = args.output / (doc.stem + ".json") if batch else args.output
            write(output, json.dumps(result, ensure_ascii=False, indent=2) + "\n")
        return
    d = schema(args.dictionary)
    if args.task == "draft":
        paths = (
            sorted(args.input.glob("*.json")) if args.input.is_dir() else [args.input]
        )
        check(paths, "No candidate files")
        drafts = [
            draft(interpret("extract", p.read_text(encoding="utf-8-sig")), d)
            for p in paths
        ]
        write(args.output, json.dumps(drafts, ensure_ascii=False, indent=2) + "\n")
        return
    if args.task == "encode":
        rows = encode(parse(args.input.read_text(encoding="utf-8-sig")), d)
        with args.output.open("x", encoding="utf-8-sig", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=FIELDS)
            writer.writeheader()
            writer.writerows(rows)
        return
    rows = read(args.input)
    validate(rows, d)
    report = summary(rows)
    print(json.dumps(report, indent=2, sort_keys=True))
    if args.task == "figures":
        check(
            len(rows) == 93 and report["figure3_n"] == 90, "Plots are specific to v1.0"
        )
        args.output.mkdir()
        for panel in [2, 3]:
            subprocess.run(
                [
                    sys.executable,
                    str(ROOT / f"plot{panel}.py"),
                    str(args.input),
                    str(args.output),
                ],
                check=True,
            )


if __name__ == "__main__":
    main()
