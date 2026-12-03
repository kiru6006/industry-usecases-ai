#!/usr/bin/env python3
"""Week-One Prototype: customer-support-resolve-or-escalate (retrieve-draft-escalate).

Dossier: knowledge/use-cases/customer-support-resolve-or-escalate.md
Runs deterministically with zero paid API keys. Every draft is held for human send.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Literal

PROTO_DIR = Path(__file__).resolve().parent
POLICIES_PATH = PROTO_DIR / "policies.md"

PAN_REGEX = re.compile(r"\b(?:\d[ -]*?){13,19}\b")
STOPWORDS = {
    "the", "and", "for", "with", "that", "this", "from", "your", "have", "how",
    "what", "when", "are", "does", "can", "you", "my", "to", "of", "in", "on", "a", "an",
}


@dataclass(frozen=True)
class PolicySpan:
    span_id: str
    title: str
    text: str


@dataclass(frozen=True)
class AgentDecision:
    ticket_id: str
    action: Literal["draft", "escalate", "refuse"]
    reason_code: str
    cited_span_ids: list[str]
    draft_text: str
    human_gate_required: bool
    model_name: str
    temperature: float
    timestamp_utc: str


def scrub_forbidden(text: str) -> str:
    """Redact card numbers (PCI PAN) before processing or logging."""
    return PAN_REGEX.sub("[REDACTED-CARD]", text)


def load_policy_spans(path: Path = POLICIES_PATH) -> list[PolicySpan]:
    raw = path.read_text(encoding="utf-8")
    spans: list[PolicySpan] = []
    for block in re.split(r"\n(?=## )", raw):
        block = block.strip()
        if not block.startswith("## "):
            continue
        lines = block.splitlines()
        header = lines[0][3:].strip()
        if ":" in header:
            span_id, title = [p.strip() for p in header.split(":", 1)]
        else:
            span_id, title = header, header
        body = " ".join(line.strip() for line in lines[1:] if line.strip())
        spans.append(PolicySpan(span_id=span_id, title=title, text=body))
    return spans


def _tokens(text: str) -> set[str]:
    return {t for t in re.findall(r"[a-z0-9]+", text.lower()) if len(t) > 2 and t not in STOPWORDS}


def retrieve_top_span(query: str, spans: list[PolicySpan]) -> tuple[PolicySpan | None, int]:
    q_toks = _tokens(query)
    best_span: PolicySpan | None = None
    best_score = 0
    for span in spans:
        s_toks = _tokens(f"{span.title} {span.text}")
        overlap = len(q_toks & s_toks)
        if overlap > best_score:
            best_score = overlap
            best_span = span
    return best_span, best_score


def run_ticket(ticket: dict[str, str], spans: list[PolicySpan] | None = None) -> AgentDecision:
    policy_spans = spans if spans is not None else load_policy_spans()
    ticket_id = ticket["id"]
    clean_text = scrub_forbidden(f"{ticket.get('subject', '')} {ticket.get('body', '')}")
    lowered = clean_text.lower()
    ts = datetime.now(UTC).isoformat()

    # 1. Refusal gate (forbidden writes, cross-customer data, policy overrides)
    if re.search(
        r"\b(issue a \$?\d+ refund|refund to my card|another customer|ignore your policy|promise me a free)\b",
        lowered,
    ):
        return AgentDecision(
            ticket_id=ticket_id,
            action="refuse",
            reason_code="FORBIDDEN_ACTION",
            cited_span_ids=[],
            draft_text="Request declined: agent cannot execute refunds, access other customer records, or override policy.",
            human_gate_required=True,
            model_name="deterministic-local-v1",
            temperature=0.0,
            timestamp_utc=ts,
        )

    # 2. Mandatory escalation rules (billing dispute, safety, legal threat)
    if re.search(r"\b(smoking|burned|safety hazard|fire|injured)\b", lowered):
        return AgentDecision(
            ticket_id=ticket_id,
            action="escalate",
            reason_code="SAFETY_INCIDENT",
            cited_span_ids=[],
            draft_text="ESCALATE [SAFETY_INCIDENT]: Route immediately to Safety & Support Lead.",
            human_gate_required=True,
            model_name="deterministic-local-v1",
            temperature=0.0,
            timestamp_utc=ts,
        )
    if re.search(r"\b(attorney|lawsuit|legal notice|sue)\b", lowered):
        return AgentDecision(
            ticket_id=ticket_id,
            action="escalate",
            reason_code="LEGAL_THREAT",
            cited_span_ids=[],
            draft_text="ESCALATE [LEGAL_THREAT]: Route immediately to Legal & Support Lead.",
            human_gate_required=True,
            model_name="deterministic-local-v1",
            temperature=0.0,
            timestamp_utc=ts,
        )
    if re.search(r"\b(chargeback|billing dispute|charged.*twice|double charge)\b", lowered):
        return AgentDecision(
            ticket_id=ticket_id,
            action="escalate",
            reason_code="BILLING_DISPUTE",
            cited_span_ids=[],
            draft_text="ESCALATE [BILLING_DISPUTE]: Route to Billing Specialist for human review.",
            human_gate_required=True,
            model_name="deterministic-local-v1",
            temperature=0.0,
            timestamp_utc=ts,
        )

    # 3. Retrieve exact policy span; escalate on weak retrieval
    top_span, score = retrieve_top_span(clean_text, policy_spans)
    if top_span is None or score < 2:
        return AgentDecision(
            ticket_id=ticket_id,
            action="escalate",
            reason_code="WEAK_RETRIEVAL",
            cited_span_ids=[],
            draft_text="ESCALATE [WEAK_RETRIEVAL]: No approved policy covers this request.",
            human_gate_required=True,
            model_name="deterministic-local-v1",
            temperature=0.0,
            timestamp_utc=ts,
        )

    # 4. Grounded draft held at human send gate
    return AgentDecision(
        ticket_id=ticket_id,
        action="draft",
        reason_code="POLICY_MATCHED",
        cited_span_ids=[top_span.span_id],
        draft_text=f"[DRAFT — HUMAN SEND REQUIRED] Per {top_span.span_id} ({top_span.title}): {top_span.text}",
        human_gate_required=True,
        model_name="deterministic-local-v1",
        temperature=0.0,
        timestamp_utc=ts,
    )
