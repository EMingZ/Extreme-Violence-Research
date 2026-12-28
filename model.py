# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
"""Independent research implementation. No app imports or stored credentials."""

import json
import os
import re
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PROMPTS = {"screen": "screening.txt", "extract": "extraction_v2.6.txt"}


def check(condition, message):
    if not condition:
        raise ValueError(message)


def unique(pairs):
    check(len(dict(pairs)) == len(pairs), "Duplicate JSON keys")
    return dict(pairs)


def parse(text):
    return json.loads(text, object_pairs_hook=unique)


def payload(task, document, model):
    prompt = (ROOT / "prompts" / PROMPTS[task]).read_text(encoding="utf8").strip()
    check(document.strip(), "Empty document")
    return {
        "model": model,
        "temperature": 0.0,
        "stream": False,
        "messages": [
            {
                "role": "system",
                "content": "You are a helpful assistant that extracts data from Chinese legal documents and outputs only JSON.",
            },
            {"role": "user", "content": prompt + "\n\n" + document},
        ],
    }


def stage(s):
    keys = ("extreme", "excluded", "opportunistic", "group_based",
            "public_risk", "court_link", "target_link", "impaired")
    check(isinstance(s, dict) and set(s) == set(keys) | {"basis"}, "Bad stage schema")
    check(isinstance(s["basis"], str) and s["basis"].strip(), "Missing basis")
    check(
        all(s[k] is None or type(s[k]) is bool for k in keys),
        "Expected boolean or null",
    )
    for key, expected in zip(keys[:2], (True, False)):
        if s[key] is None:
            return "review"
        if s[key] != expected:
            return "exclude"
    # A judicial finding suffices. Inference requires both kinds of evidence.
    evidence = (s["target_link"], s["impaired"])
    inferred = False if False in evidence else (None if None in evidence else True)
    routes = (s["opportunistic"], s["group_based"], s["public_risk"],
              s["court_link"], inferred)
    if True in routes:
        return "include"
    return "review" if None in routes else "exclude"


def interpret(task, content):
    text = re.sub(r"^\s*```(?:json)?\s*|\s*```\s*$", "", content)
    result = parse(text)
    if task == "screen":
        check(isinstance(result, list) and result, "No stages")
        decisions = [stage(s) for s in result]
        verdict = next(v for v in ("include", "review", "exclude") if v in decisions)
        return {"suggestion": verdict, "stages": result, "human_review_required": True}
    template = (ROOT / "prompts" / PROMPTS["extract"]).read_text(encoding="utf8")
    keys = list(parse(template[template.rindex("{") :]))
    check(
        isinstance(result, dict) and set(result) == set(keys),
        "Incorrect extraction keys",
    )
    check(
        all(isinstance(v, str) and v.strip() for v in result.values()),
        "Expected nonempty strings",
    )
    return {k: result[k] for k in keys}


def live(body):
    # Only reached on explicit opt-in. No raw logs or credentials saved.
    req = urllib.request.Request(
        "https://api.deepseek.com/chat/completions",
        data=json.dumps(body).encode(),
        headers={
            "Content-Type": "application/json",
            "Authorization": "Bearer " + os.environ["DEEPSEEK_API_KEY"],
        },
    )
    with urllib.request.urlopen(req, timeout=180) as response:
        choice = json.load(response)["choices"][0]
    check(choice.get("finish_reason") == "stop", "Incomplete response")
    return choice["message"]["content"]
