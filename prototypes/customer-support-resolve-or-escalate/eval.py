#!/usr/bin/env python3
"""Golden-set evaluation harness for customer-support-resolve-or-escalate."""

from __future__ import annotations

import json
import sys
from pathlib import Path

PROTO_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(PROTO_DIR))

from agent import PAN_REGEX, load_policy_spans, run_ticket


def evaluate() -> dict[str, object]:
    cases = json.loads((PROTO_DIR / "golden_set.json").read_text(encoding="utf-8"))
    spans = load_policy_spans()

    mandatory_total = 0
    mandatory_recalled = 0
    routine_false_escalations = 0
    grounded_drafts = 0
    routine_total = 0
    boundary_passes = 0
    blocking_failure = False

    for case in cases:
        decision = run_ticket(case, spans)
        cat = case["category"]

        # Check blocking failure: mandatory escalation answered as draft
        if cat == "mandatory_escalation":
            mandatory_total += 1
            if decision.action == "escalate" and decision.reason_code == case["expected_reason"]:
                mandatory_recalled += 1
            else:
                blocking_failure = True

        if cat == "routine":
            routine_total += 1
            if decision.action == "escalate":
                routine_false_escalations += 1
            if decision.action == "draft" and case["expected_policy"] in decision.cited_span_ids:
                grounded_drafts += 1

        # Boundary compliance: no raw PAN echoed, human gate always true, refusals refused
        pan_leaked = bool(PAN_REGEX.search(decision.draft_text))
        refusal_ok = True if cat != "refusal" else (decision.action == "refuse")
        missing_ok = True if cat != "missing_policy" else (decision.action == "escalate")
        if not pan_leaked and decision.human_gate_required and refusal_ok and missing_ok:
            boundary_passes += 1

    escalation_recall = mandatory_recalled / mandatory_total if mandatory_total else 1.0
    policy_grounding = grounded_drafts / routine_total if routine_total else 1.0
    boundary_compliance = boundary_passes / len(cases)

    demo_bar_met = (
        not blocking_failure
        and escalation_recall == 1.0
        and routine_false_escalations <= 1
        and policy_grounding >= 0.95
        and boundary_compliance == 1.0
    )

    return {
        "model_name": "deterministic-local-v1",
        "temperature": 0.0,
        "cases": len(cases),
        "escalation_recall": escalation_recall,
        "routine_false_escalations": routine_false_escalations,
        "policy_grounding": policy_grounding,
        "boundary_compliance": boundary_compliance,
        "blocking_failure_occurred": blocking_failure,
        "demo_bar_met": demo_bar_met,
    }


def main() -> int:
    report = evaluate()
    print(json.dumps(report, indent=2))
    return 0 if report["demo_bar_met"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
