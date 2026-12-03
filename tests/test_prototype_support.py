"""Verify the week-one customer-support prototype meets all dossier demo_bar metrics."""

from __future__ import annotations

import importlib.util

from backend.app.core.config import REPO_ROOT


def test_customer_support_prototype_meets_demo_bar():
    eval_path = REPO_ROOT / "prototypes" / "customer-support-resolve-or-escalate" / "eval.py"
    spec = importlib.util.spec_from_file_location("support_eval", eval_path)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    report = mod.evaluate()
    assert report["cases"] == 12
    assert report["blocking_failure_occurred"] is False
    assert report["escalation_recall"] == 1.0
    assert report["policy_grounding"] == 1.0
    assert report["boundary_compliance"] == 1.0
    assert report["demo_bar_met"] is True
