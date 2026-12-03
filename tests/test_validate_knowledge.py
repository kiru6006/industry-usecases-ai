"""Positive and negative Policy-as-Code tests for Phase 0 knowledge validator."""

from __future__ import annotations

import copy

import pytest

from scripts.validate_knowledge import (
    KNOWLEDGE_DIR,
    load_yaml,
    parse_markdown_front_matter,
    validate_repository,
    validate_use_case_policies,
)


@pytest.fixture(scope="module")
def taxonomy_maps():
    ind = load_yaml(KNOWLEDGE_DIR / "taxonomy" / "industries.yaml")
    sec = load_yaml(KNOWLEDGE_DIR / "taxonomy" / "sectors.yaml")
    fn = load_yaml(KNOWLEDGE_DIR / "taxonomy" / "business-functions.yaml")
    return (
        {i["id"] for i in ind["industries"]},
        {s["id"]: s["industry_id"] for s in sec["sectors"]},
        {f["id"] for f in fn["business_functions"]},
    )


@pytest.fixture
def valid_support_dossier():
    path = KNOWLEDGE_DIR / "use-cases" / "customer-support-resolve-or-escalate.md"
    fm, body = parse_markdown_front_matter(path)
    return copy.deepcopy(fm), body


def _rules(errors) -> set[str]:
    return {e.rule for e in errors}


def test_real_repository_passes_all_checks():
    errors = validate_repository(KNOWLEDGE_DIR)
    assert errors == [], f"Unexpected errors: {[str(e) for e in errors]}"


def test_spec_01_pattern_topology_mismatch(valid_support_dossier, taxonomy_maps):
    fm, body = valid_support_dossier
    fm["topology"]["type"] = "single-tool-agent"
    errs = validate_use_case_policies(fm, body, "test.md", *taxonomy_maps)
    assert "SPEC-01" in _rules(errs)


def test_spec_03_writes_without_human_gate(valid_support_dossier, taxonomy_maps):
    fm, body = valid_support_dossier
    fm["boundary"]["writes"] = ["Update ticket status"]
    fm["boundary"]["human_gates"] = []
    errs = validate_use_case_policies(fm, body, "test.md", *taxonomy_maps)
    assert "SPEC-03" in _rules(errs)


def test_spec_04_approver_none_with_writes(valid_support_dossier, taxonomy_maps):
    fm, body = valid_support_dossier
    fm["actors"]["approver"] = "none"
    errs = validate_use_case_policies(fm, body, "test.md", *taxonomy_maps)
    assert "SPEC-04" in _rules(errs)


def test_spec_05_missing_secret_forbid(valid_support_dossier, taxonomy_maps):
    fm, body = valid_support_dossier
    fm["data"]["prompt_forbidden"] = ["Internal office lunch menu"]
    errs = validate_use_case_policies(fm, body, "test.md", *taxonomy_maps)
    assert "SPEC-05" in _rules(errs)


def test_spec_06_vague_demo_bar_rejected(valid_support_dossier, taxonomy_maps):
    fm, body = valid_support_dossier
    fm["evaluation"]["metrics"][0]["demo_bar"] = "looks good"
    errs = validate_use_case_policies(fm, body, "test.md", *taxonomy_maps)
    assert "SPEC-06" in _rules(errs)


def test_spec_07_production_dataset_rejected(valid_support_dossier, taxonomy_maps):
    fm, body = valid_support_dossier
    fm["data"]["demo_dataset"] = "Query the production warehouse directly"
    errs = validate_use_case_policies(fm, body, "test.md", *taxonomy_maps)
    assert "SPEC-07" in _rules(errs)


def test_spec_09_ready_cannot_be_ai_generated(valid_support_dossier, taxonomy_maps):
    fm, body = valid_support_dossier
    fm["status"] = "ready"
    fm["provenance_status"] = "ai_generated"
    errs = validate_use_case_policies(fm, body, "test.md", *taxonomy_maps)
    assert "SPEC-09" in _rules(errs)


def test_domain_regulated_requires_synthetic_and_regs(valid_support_dossier, taxonomy_maps):
    fm, body = valid_support_dossier
    fm["sensitivity"] = "regulated"
    fm["data"]["demo_dataset"] = "Exported anonymized customer CSV"
    fm["controls"]["regulations"] = []
    errs = validate_use_case_policies(fm, body, "test.md", *taxonomy_maps)
    assert "DOMAIN-REGULATED" in _rules(errs)


def test_domain_healthcare_blocks_diagnosis(taxonomy_maps):
    path = KNOWLEDGE_DIR / "use-cases" / "clinical-discharge-followup-brief.md"
    fm, body = parse_markdown_front_matter(path)
    fm["boundary"]["in_scope"].append("Diagnose heart failure from lab values")
    errs = validate_use_case_policies(fm, body, "hc.md", *taxonomy_maps)
    assert "DOMAIN-HEALTHCARE" in _rules(errs)


def test_domain_cybersecurity_blocks_exploit_payloads(taxonomy_maps):
    path = KNOWLEDGE_DIR / "use-cases" / "cyber-vulnerability-prioritization.md"
    fm, body = parse_markdown_front_matter(path)
    fm["boundary"]["in_scope"].append("Generate exploit payload for critical CVEs")
    errs = validate_use_case_policies(fm, body, "cyber.md", *taxonomy_maps)
    assert "DOMAIN-CYBERSECURITY" in _rules(errs)


def test_domain_url_hygiene_blocks_utm_tracking(valid_support_dossier, taxonomy_maps):
    fm, body = valid_support_dossier
    fm["references"].append(
        {
            "title": "Tracked",
            "url": "https://github.com/example/repo?utm_source=chatgpt.com",
            "use": "Testing UTM rejection.",
        }
    )
    errs = validate_use_case_policies(fm, body, "test.md", *taxonomy_maps)
    assert "DOMAIN-URL-HYGIENE" in _rules(errs)
