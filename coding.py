# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
"""Decision rules for facts assessed by a human reader."""


def check(condition, message):
    if not condition:
        raise ValueError(message)


def stage(*, extreme, exclusion, on_site, association, public_risk):
    """Fig. 1. Each input is a reviewed finding for the same stage."""
    flags = extreme, exclusion, on_site, association, public_risk
    check(all(type(x) is bool for x in flags), "Expected five reviewed booleans")
    return extreme and not exclusion and (on_site or association or public_risk)


def eligible(stages):
    """One qualifying stage suffices. Validate all stages, even after a match."""
    decisions = [stage(**item) for item in stages]
    check(decisions, "No stages supplied")
    return any(decisions)


def classify(evidence):
    """Apply priority to reviewed findings, never infer findings from diagnoses."""
    order = ["substance_influenced", "mental_disorder", "cumulative", "acute", "other"]
    check(
        set(evidence) == set(order) and all(type(v) is bool for v in evidence.values()),
        "Review each case-type criterion",
    )
    return next((k for k in order if evidence[k]), "indeterminate")
