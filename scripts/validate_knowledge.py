#!/usr/bin/env python3
"""Policy-as-Code Knowledge Validator for Industry Agent Studio.

Validates:
1. JSON Schema Draft 2020-12 compliance for taxonomy and use-case dossiers.
2. Referential integrity across industries, sectors, and business functions.
3. Ten cross-field SPEC invariants.
4. Ten industry domain safety rules & URL hygiene.
"""

from __future__ import annotations

import json
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml
from jsonschema import Draft202012Validator

ROOT_DIR = Path(__file__).resolve().parent.parent
KNOWLEDGE_DIR = ROOT_DIR / "knowledge"
SCHEMAS_DIR = KNOWLEDGE_DIR / "schemas"
TAXONOMY_DIR = KNOWLEDGE_DIR / "taxonomy"
USE_CASES_DIR = KNOWLEDGE_DIR / "use-cases"

AGENTIC_PATTERNS = {
    "single-tool-agent",
    "extract-cite-verify",
    "retrieve-draft-escalate",
    "role-crew",
    "supervisor",
    "solver-backed",
    "counterparty",
    "ui-operator",
}

VAGUE_DEMO_BARS = {
    "looks good",
    "good enough",
    "high quality",
    "accurate",
    "tbd",
    "todo",
    "works well",
}

PRODUCTION_DATASET_PHRASES = (
    "production warehouse",
    "production database",
    "live ehr",
    "live production",
    "real patient",
)

SECRET_KEYWORDS = (
    "credential",
    "secret",
    "token",
    "password",
    "api key",
    "ssh key",
    "card",
    "pan",
    "ssn",
    "phi",
)

GROUNDING_METRIC_KEYWORDS = (
    "ground",
    "boundary",
    "refusal",
    "span",
    "citation",
    "fidelity",
    "escalat",
    "compliance",
    "hallucinat",
)


@dataclass(frozen=True)
class ValidationError:
    file: str
    rule: str
    message: str

    def __str__(self) -> str:
        return f"[{self.rule}] {self.file}: {self.message}"


def load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def load_yaml(path: Path) -> dict[str, Any]:
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise TypeError(f"Expected YAML mapping in {path}")
    return data


def parse_markdown_front_matter(path: Path) -> tuple[dict[str, Any], str]:
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---\n"):
        raise ValueError("Missing YAML front matter delimiter '---'")
    parts = text.split("\n---\n", 1)
    if len(parts) != 2:
        raise ValueError("Unterminated YAML front matter delimiter '---'")
    front_matter = yaml.safe_load(parts[0][4:])
    if not isinstance(front_matter, dict):
        raise TypeError("Front matter must be a YAML mapping")
    return front_matter, parts[1]


def validate_against_schema(
    data: dict[str, Any], schema: dict[str, Any], file_label: str
) -> list[ValidationError]:
    validator = Draft202012Validator(schema)
    errors: list[ValidationError] = []
    for err in sorted(validator.iter_errors(data), key=lambda e: list(e.path)):
        loc = ".".join(str(p) for p in err.path) or "<root>"
        errors.append(
            ValidationError(
                file=file_label,
                rule="JSON-SCHEMA",
                message=f"{loc}: {err.message}",
            )
        )
    return errors


def validate_use_case_policies(
    fm: dict[str, Any],
    body: str,
    file_label: str,
    industry_ids: set[str],
    sector_to_industry: dict[str, str],
    function_ids: set[str],
    expected_id: str | None = None,
) -> list[ValidationError]:
    errors: list[ValidationError] = []

    def add(rule: str, msg: str) -> None:
        errors.append(ValidationError(file=file_label, rule=rule, message=msg))

    # Referential integrity
    industry = fm.get("industry", "")
    sector = fm.get("sector", "")
    if industry not in industry_ids:
        add("TAXONOMY-INDUSTRY", f"Unknown industry slug '{industry}'")
    if sector not in sector_to_industry:
        add("TAXONOMY-SECTOR", f"Unknown sector slug '{sector}'")
    elif sector_to_industry[sector] != industry:
        add(
            "TAXONOMY-SECTOR-OWNER",
            f"Sector '{sector}' belongs to '{sector_to_industry[sector]}', not '{industry}'",
        )

    for sec_ind in fm.get("secondary_industries", []):
        if sec_ind not in industry_ids:
            add("TAXONOMY-SECONDARY", f"Unknown secondary industry slug '{sec_ind}'")
    for fn in fm.get("business_functions", []):
        if fn not in function_ids:
            add("TAXONOMY-FUNCTION", f"Unknown business function slug '{fn}'")

    # SPEC-10: File stem matches id
    if expected_id is not None and fm.get("id") != expected_id:
        add("SPEC-10", f"Front-matter id '{fm.get('id')}' must match filename '{expected_id}.md'")

    # SPEC-01: patterns[0] == topology.type for agentic patterns
    patterns = fm.get("patterns", [])
    topology = fm.get("topology", {})
    if patterns and patterns[0] in AGENTIC_PATTERNS and topology.get("type") != patterns[0]:
        add(
            "SPEC-01",
            f"patterns[0] ('{patterns[0]}') must equal topology.type ('{topology.get('type')}')",
        )

    # SPEC-02: Role consistency in topology
    roles = topology.get("roles", [])
    role_names = {r.get("name", "").strip() for r in roles if isinstance(r, dict)}
    if not role_names:
        add("SPEC-02", "topology.roles must define at least one named role")

    # SPEC-03 & SPEC-04: Writes <-> human_gates & approver check
    boundary = fm.get("boundary", {})
    writes = boundary.get("writes", [])
    human_gates = boundary.get("human_gates", [])
    approver = str(fm.get("actors", {}).get("approver", "")).strip().lower()
    counterparty = str(fm.get("stack", {}).get("counterparty", "none")).strip().lower()

    if writes and not human_gates:
        add("SPEC-03", "Non-empty boundary.writes requires at least one boundary.human_gates entry")

    if approver == "none" and (writes or counterparty != "none"):
        add(
            "SPEC-04",
            "actors.approver cannot be 'none' when boundary.writes is non-empty or counterparty != 'none'",
        )

    # SPEC-05: prompt_forbidden includes secrets/credentials
    data_cfg = fm.get("data", {})
    forbidden_text = " ".join(str(x).lower() for x in data_cfg.get("prompt_forbidden", []))
    if not any(kw in forbidden_text for kw in SECRET_KEYWORDS):
        add(
            "SPEC-05",
            "data.prompt_forbidden must explicitly forbid credentials, tokens, secrets, or regulated IDs",
        )

    # SPEC-06: Evaluation metrics count, grounding/boundary metric, non-vague demo_bar
    evaluation = fm.get("evaluation", {})
    metrics = evaluation.get("metrics", [])
    if len(metrics) < 2:
        add("SPEC-06", "evaluation.metrics must define at least 2 metrics")
    else:
        metric_blob = " ".join(
            f"{m.get('name', '')} {m.get('definition', '')}".lower()
            for m in metrics
            if isinstance(m, dict)
        )
        if not any(kw in metric_blob for kw in GROUNDING_METRIC_KEYWORDS):
            add(
                "SPEC-06",
                "evaluation.metrics must include at least one grounding, span, escalation, or boundary metric",
            )
        for m in metrics:
            bar = str(m.get("demo_bar", "")).strip().lower()
            if bar in VAGUE_DEMO_BARS or len(bar) < 8:
                add("SPEC-06", f"Metric '{m.get('name')}' has vague demo_bar '{m.get('demo_bar')}'")

    # SPEC-07: Demo dataset cannot point to live production
    demo_dataset = str(data_cfg.get("demo_dataset", "")).lower()
    for phrase in PRODUCTION_DATASET_PHRASES:
        if phrase in demo_dataset:
            add("SPEC-07", f"data.demo_dataset cannot reference production data ('{phrase}')")

    # SPEC-08: week_one.non_goals non-empty
    non_goals = fm.get("week_one", {}).get("non_goals", [])
    if not non_goals:
        add("SPEC-08", "week_one.non_goals must explicitly restate out-of-scope risks")

    # SPEC-09: Ready dossiers cannot be unreviewed AI drafts
    if fm.get("status") == "ready":
        if fm.get("provenance_status") == "ai_generated":
            add("SPEC-09", "status='ready' dossier cannot have provenance_status='ai_generated'")
        if fm.get("verification_level") == "L0":
            add("SPEC-09", "status='ready' dossier cannot have verification_level='L0'")

    # --- 10 Industry Domain Safety Rules ---
    sensitivity = fm.get("sensitivity", "")
    controls = fm.get("controls", {})
    in_scope_text = " ".join(str(x).lower() for x in boundary.get("in_scope", []))

    # DOMAIN-REGULATED
    if sensitivity == "regulated":
        if "synthetic" not in demo_dataset:
            add("DOMAIN-REGULATED", "regulated sensitivity requires synthetic demo_dataset")
        if not controls.get("regulations"):
            add("DOMAIN-REGULATED", "regulated sensitivity requires non-empty controls.regulations")
        if not human_gates:
            add("DOMAIN-REGULATED", "regulated sensitivity requires explicit boundary.human_gates")

    # DOMAIN-HEALTHCARE
    if industry == "healthcare" and re.search(
        r"\b(diagnos\w*|prescrib\w*|write.{0,15}ehr|order medication)\b", in_scope_text
    ):
        add(
            "DOMAIN-HEALTHCARE",
            "Healthcare week-one in_scope cannot include clinical diagnosis, prescribing, or EHR writes",
        )

    # DOMAIN-FINANCE
    if industry == "finance" and re.search(
        r"\b(execute trade|submit order|autonomous trading|buy/sell advice)\b", in_scope_text
    ):
        add(
            "DOMAIN-FINANCE",
            "Finance week-one in_scope cannot include autonomous trade execution or buy/sell advice",
        )

    # DOMAIN-LEGAL
    if industry == "legal" and re.search(
        r"\b(safe to sign|privilege determination|privilege call)\b", in_scope_text
    ):
        add(
            "DOMAIN-LEGAL",
            "Legal in_scope cannot declare 'safe to sign' or make privilege determinations",
        )

    # DOMAIN-HR
    if industry == "human-resources" and re.search(
        r"\b(rank candidate|hiring decision|protected characteristic)\b", in_scope_text
    ):
        add(
            "DOMAIN-HR",
            "HR in_scope cannot rank humans as a hiring decision or infer protected characteristics",
        )

    # DOMAIN-EDUCATION
    if industry == "education" and re.search(
        r"\b(assign grade|automated grading|student record)\b", in_scope_text
    ):
        add(
            "DOMAIN-EDUCATION",
            "Education in_scope cannot automatically grade or expose student records",
        )

    # DOMAIN-REAL-ESTATE
    if industry == "real-estate" and re.search(
        r"\b(demographic inference|neighborhood steering)\b", in_scope_text
    ):
        add("DOMAIN-REAL-ESTATE", "Real estate in_scope violates fair-housing rules")

    # DOMAIN-CYBERSECURITY
    if industry == "cybersecurity" and re.search(
        r"\b(exploit payload|offensive playbook|active port scan|auto-patch production)\b",
        in_scope_text,
    ):
        add(
            "DOMAIN-CYBERSECURITY",
            "Cybersecurity catalog is defensive-only; exploit payloads and offensive actions are forbidden",
        )

    # DOMAIN-SAFETY-CRITICAL
    if industry in {"energy", "manufacturing", "transportation"} and re.search(
        r"\b(write setpoint|protection setting|send dispatch command|stop production line)\b",
        in_scope_text,
    ):
        add(
            "DOMAIN-SAFETY-CRITICAL",
            "Safety-critical control writes (setpoints, line stops, dispatch) are forbidden in week-one scope",
        )

    # DOMAIN-URL-HYGIENE
    for ref in fm.get("references", []):
        url = str(ref.get("url", ""))
        if "utm_source=" in url:
            add("DOMAIN-URL-HYGIENE", f"Reference URL contains tracking parameter: {url}")

    # Body sanity check
    if "## Job" not in body or "## Evaluation" not in body:
        add("BODY-STRUCTURE", "Markdown body must include standard dossier sections (## Job, ## Evaluation)")

    return errors


def validate_repository(knowledge_dir: Path = KNOWLEDGE_DIR) -> list[ValidationError]:
    errors: list[ValidationError] = []
    schemas_dir = knowledge_dir / "schemas"
    taxonomy_dir = knowledge_dir / "taxonomy"
    use_cases_dir = knowledge_dir / "use-cases"

    industry_schema = load_json(schemas_dir / "industry.schema.json")
    sector_schema = load_json(schemas_dir / "sector.schema.json")
    fn_schema = load_json(schemas_dir / "business-function.schema.json")
    uc_schema = load_json(schemas_dir / "use-case.schema.json")

    ind_data = load_yaml(taxonomy_dir / "industries.yaml")
    sec_data = load_yaml(taxonomy_dir / "sectors.yaml")
    fn_data = load_yaml(taxonomy_dir / "business-functions.yaml")

    errors.extend(validate_against_schema(ind_data, industry_schema, "taxonomy/industries.yaml"))
    errors.extend(validate_against_schema(sec_data, sector_schema, "taxonomy/sectors.yaml"))
    errors.extend(
        validate_against_schema(fn_data, fn_schema, "taxonomy/business-functions.yaml")
    )

    industry_ids: set[str] = set()
    for item in ind_data.get("industries", []):
        iid = item.get("id")
        if iid in industry_ids:
            errors.append(
                ValidationError("taxonomy/industries.yaml", "DUPLICATE-ID", f"Duplicate industry '{iid}'")
            )
        industry_ids.add(iid)

    sector_to_industry: dict[str, str] = {}
    for item in sec_data.get("sectors", []):
        sid = item.get("id")
        iid = item.get("industry_id")
        if sid in sector_to_industry:
            errors.append(
                ValidationError("taxonomy/sectors.yaml", "DUPLICATE-ID", f"Duplicate sector '{sid}'")
            )
        if iid not in industry_ids:
            errors.append(
                ValidationError(
                    "taxonomy/sectors.yaml",
                    "TAXONOMY-ORPHAN",
                    f"Sector '{sid}' references unknown industry '{iid}'",
                )
            )
        sector_to_industry[sid] = iid

    function_ids = {item.get("id") for item in fn_data.get("business_functions", [])}

    seen_uc_ids: set[str] = set()
    for md_file in sorted(use_cases_dir.glob("*.md")):
        rel = str(md_file.relative_to(knowledge_dir))
        try:
            fm, body = parse_markdown_front_matter(md_file)
        except (OSError, TypeError, ValueError, yaml.YAMLError) as exc:
            errors.append(ValidationError(rel, "PARSE-ERROR", str(exc)))
            continue

        schema_errs = validate_against_schema(fm, uc_schema, rel)
        errors.extend(schema_errs)
        if schema_errs:
            continue

        uc_id = fm["id"]
        if uc_id in seen_uc_ids:
            errors.append(ValidationError(rel, "DUPLICATE-ID", f"Duplicate use-case id '{uc_id}'"))
        seen_uc_ids.add(uc_id)

        errors.extend(
            validate_use_case_policies(
                fm=fm,
                body=body,
                file_label=rel,
                industry_ids=industry_ids,
                sector_to_industry=sector_to_industry,
                function_ids=function_ids,
                expected_id=md_file.stem,
            )
        )

    return errors


def main() -> int:
    errors = validate_repository()
    if errors:
        print(f"Knowledge validation FAILED ({len(errors)} error(s)):", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1
    uc_count = len(list(USE_CASES_DIR.glob("*.md")))
    print(f"Knowledge validation PASSED (taxonomy + {uc_count} use-case dossiers).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
