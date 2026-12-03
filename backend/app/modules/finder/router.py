"""Phase 4: Deterministic AI Opportunity Finder, Necessity Matrix, and Feasibility Calculator."""

from __future__ import annotations

from collections.abc import Generator
from typing import Annotated, Any, Literal

from fastapi import APIRouter, Depends, Request
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from backend.app.models.ecosystem import OpportunityAssessment
from backend.app.search.fts import search_fts5

router = APIRouter(prefix="/api/v1/ai", tags=["opportunity-finder"])


def get_db(request: Request) -> Generator[Session]:
    factory = request.app.state.session_factory
    db = factory()
    try:
        yield db
    finally:
        db.close()


DbSession = Annotated[Session, Depends(get_db)]

SituationType = Literal[
    "fixed_rules",
    "repetitive_transfer",
    "simple_reporting",
    "numeric_prediction",
    "unstructured_docs",
    "knowledge_search",
    "visual_defects",
    "resource_allocation",
    "draft_generation",
    "multistep_decisions",
    "irreversible_actions",
]

NECESSITY_MATRIX: dict[SituationType, dict[str, Any]] = {
    "fixed_rules": {
        "is_ai_recommended": False,
        "recommended_approach": "Deterministic Rule Engine (No AI)",
        "rationale": "Explicit, stable business rules are faster, cheaper, 100% auditable, and zero-hallucination in code.",
        "patterns": [],
    },
    "repetitive_transfer": {
        "is_ai_recommended": False,
        "recommended_approach": "Workflow Automation / ETL / RPA (No AI)",
        "rationale": "Structured system-to-system data movement does not benefit from probabilistic language models.",
        "patterns": [],
    },
    "simple_reporting": {
        "is_ai_recommended": False,
        "recommended_approach": "SQL & Business Intelligence Dashboard (No AI)",
        "rationale": "Aggregating structured relational metrics should be computed deterministically in SQL.",
        "patterns": [],
    },
    "numeric_prediction": {
        "is_ai_recommended": True,
        "recommended_approach": "Traditional Machine Learning / Forecasting",
        "rationale": "Tabular regression, classification, and time-series models outperform LLMs on numeric accuracy and cost.",
        "patterns": ["traditional-ml-pipeline"],
    },
    "unstructured_docs": {
        "is_ai_recommended": True,
        "recommended_approach": "Structured LLM Extraction with Span Verification",
        "rationale": "Free-text documents across varying templates benefit from schema-constrained extraction + deterministic span checks.",
        "patterns": ["extract-cite-verify"],
    },
    "knowledge_search": {
        "is_ai_recommended": True,
        "recommended_approach": "Hybrid Search + Cited RAG",
        "rationale": "Combining lexical FTS/BM25 with semantic retrieval grounds answers in verified organizational documents.",
        "patterns": ["hybrid-rag", "retrieve-draft-escalate"],
    },
    "visual_defects": {
        "is_ai_recommended": True,
        "recommended_approach": "Computer Vision Pipeline",
        "rationale": "Dedicated detection and segmentation models (YOLO/CNN) deliver deterministic latency for visual inspection.",
        "patterns": ["traditional-ml-pipeline"],
    },
    "resource_allocation": {
        "is_ai_recommended": True,
        "recommended_approach": "Mathematical Optimization + Solver-Backed Explainer",
        "rationale": "Constraint solvers (OR-Tools/LP) guarantee feasibility; an optional LLM only narrates solver outputs.",
        "patterns": ["solver-backed"],
    },
    "draft_generation": {
        "is_ai_recommended": True,
        "recommended_approach": "Grounded Generative Drafting with Human Review",
        "rationale": "Generative models accelerate first drafts when grounded in policy spans and held behind human send gates.",
        "patterns": ["retrieve-draft-escalate", "role-crew"],
    },
    "multistep_decisions": {
        "is_ai_recommended": True,
        "recommended_approach": "Bounded Agentic Workflow (LangGraph)",
        "rationale": "Dynamic multi-step routing and tool calls require stateful orchestration with explicit refusal and escalation checks.",
        "patterns": ["retrieve-draft-escalate", "supervisor"],
    },
    "irreversible_actions": {
        "is_ai_recommended": True,
        "recommended_approach": "Controlled Workflow with Mandatory Human Approval Gate",
        "rationale": "Any action moving money, altering medical/legal records, or notifying external parties must halt for human sign-off.",
        "patterns": ["human-in-the-loop", "retrieve-draft-escalate"],
    },
}

DEFAULT_WEIGHTS: dict[str, float] = {
    "business_value": 0.25,
    "data_readiness": 0.20,
    "ai_suitability": 0.20,
    "technical_feasibility": 0.15,
    "risk_controllability": 0.10,
    "measurable_outcomes": 0.10,
}

REGULATED_INDUSTRIES = {"healthcare", "legal", "human-resources", "insurance", "pharmaceuticals", "government"}


class AssessRequest(BaseModel):
    industry: str = "general"
    situation_type: SituationType
    problem_statement: str = Field(..., min_length=5, max_length=2000)


class FeasibilityRequest(BaseModel):
    industry: str = "general"
    problem_statement: str = Field(..., min_length=5, max_length=2000)
    sensitivity: Literal["public", "internal", "confidential", "regulated"] = "internal"
    irreversible_actions: bool = False
    business_value: int = Field(..., ge=0, le=100)
    data_readiness: int = Field(..., ge=0, le=100)
    ai_suitability: int = Field(..., ge=0, le=100)
    technical_feasibility: int = Field(..., ge=0, le=100)
    risk_controllability: int = Field(..., ge=0, le=100)
    measurable_outcomes: int = Field(..., ge=0, le=100)


@router.post("/assess")
def assess_ai_necessity(req: AssessRequest, db: DbSession) -> dict[str, Any]:
    decision = NECESSITY_MATRIX[req.situation_type]
    hits = search_fts5(db, f"{req.industry} {req.problem_statement}", entity_types=["use_case"], limit=5)
    return {
        "industry": req.industry,
        "situation_type": req.situation_type,
        "is_ai_recommended": decision["is_ai_recommended"],
        "recommended_approach": decision["recommended_approach"],
        "rationale": decision["rationale"],
        "suggested_patterns": decision["patterns"],
        "matched_use_cases": [
            {"id": h.entity_id, "title": h.title, "summary": h.summary} for h in hits
        ],
    }


@router.get("/feasibility/weights")
def get_feasibility_weights() -> dict[str, float]:
    return DEFAULT_WEIGHTS


@router.post("/feasibility")
def calculate_feasibility(req: FeasibilityRequest, db: DbSession) -> dict[str, Any]:
    dims = {
        "business_value": req.business_value,
        "data_readiness": req.data_readiness,
        "ai_suitability": req.ai_suitability,
        "technical_feasibility": req.technical_feasibility,
        "risk_controllability": req.risk_controllability,
        "measurable_outcomes": req.measurable_outcomes,
    }
    score = round(sum(dims[k] * DEFAULT_WEIGHTS[k] for k in DEFAULT_WEIGHTS), 1)

    gates: list[str] = []
    if req.sensitivity == "regulated" or req.industry in REGULATED_INDUSTRIES:
        gates.append("REGULATED-DATA-GATE: Synthetic-only demo data and documented regulatory controls mandatory.")
    if req.irreversible_actions:
        gates.append("HUMAN-APPROVAL-GATE: Explicit human sign-off required before every external write or notification.")
    if req.ai_suitability < 40:
        gates.append("NO-AI-ADVISORY: Low AI suitability score; evaluate deterministic rules, SQL, or workflow automation first.")

    if req.ai_suitability < 40:
        verdict = "Use Conventional Software (No AI)"
    elif score >= 75 and not gates:
        verdict = "Strong Candidate"
    elif score >= 60:
        verdict = "Conditional Candidate (Satisfy Gates & Weak Dimensions)"
    else:
        verdict = "Defer — Resolve Data/Feasibility Gaps First"

    record = OpportunityAssessment(
        industry=req.industry,
        problem_statement=req.problem_statement,
        recommended_approach=verdict,
        is_ai_recommended=req.ai_suitability >= 40,
        weighted_score=score,
        verdict=verdict,
        dimensions_json=dims,
        weights_json=DEFAULT_WEIGHTS,
        regulatory_gates_json=gates,
    )
    db.add(record)
    db.commit()

    return {
        "id": record.id,
        "weighted_score": score,
        "verdict": verdict,
        "is_ai_recommended": record.is_ai_recommended,
        "dimensions": dims,
        "weights": DEFAULT_WEIGHTS,
        "regulatory_gates": gates,
    }
