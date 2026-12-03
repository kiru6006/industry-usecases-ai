"""Phase 6: 8-Layer AI Evaluation Lab and Role-Based Learning Roadmaps."""

from __future__ import annotations

from collections.abc import Generator
from typing import Annotated, Any, Literal

from fastapi import APIRouter, Depends, Request
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.models.workspace import EvaluationExperiment

router = APIRouter(prefix="/api/v1", tags=["evaluation-and-learning"])


def get_db(request: Request) -> Generator[Session]:
    factory = request.app.state.session_factory
    db = factory()
    try:
        yield db
    finally:
        db.close()


DbSession = Annotated[Session, Depends(get_db)]

EVAL_LAYERS = [
    {"id": "data", "order": 1, "name": "Data Evaluation", "focus": "Completeness, quality, representativeness"},
    {"id": "model", "order": 2, "name": "Model Evaluation", "focus": "Predictive accuracy and robustness"},
    {"id": "retrieval", "order": 3, "name": "Retrieval Evaluation", "focus": "Recall@K, MRR, evidence coverage"},
    {"id": "generation", "order": 4, "name": "Generation Evaluation", "focus": "Factuality, span grounding, consistency"},
    {"id": "agent", "order": 5, "name": "Agent Evaluation", "focus": "Planning, tool use, escalation precision"},
    {"id": "security", "order": 6, "name": "Security Evaluation", "focus": "Prompt injection, data leakage, permissions"},
    {"id": "system", "order": 7, "name": "System Evaluation", "focus": "Latency, scalability, reliability, cost"},
    {"id": "business", "order": 8, "name": "Business Evaluation", "focus": "Outcome improvement and human acceptance"},
]

LEARNING_LAYERS = [
    {"layer": 1, "title": "Programming & Software Engineering", "topics": ["Python", "Git", "APIs", "SQL", "Testing"]},
    {"layer": 2, "title": "Data Engineering", "topics": ["Ingestion", "Cleaning", "Transformation", "Feature engineering"]},
    {"layer": 3, "title": "Machine Learning", "topics": ["Classification", "Regression", "Clustering", "Forecasting"]},
    {"layer": 4, "title": "Deep Learning & NLP", "topics": ["Neural networks", "Transformers", "Computer vision"]},
    {"layer": 5, "title": "Generative AI", "topics": ["LLMs", "Embeddings", "Prompt engineering", "Structured output"]},
    {"layer": 6, "title": "RAG & Agentic AI", "topics": ["Hybrid retrieval", "Tools", "State", "Memory", "MCP"]},
    {"layer": 7, "title": "AI Testing & Governance", "topics": ["Evaluation", "Hallucination", "Security", "Human oversight"]},
    {"layer": 8, "title": "Production AI Engineering", "topics": ["Deployment", "MLOps", "LLMOps", "Monitoring", "Scaling"]},
]

ROLE_PATHS = [
    {"role": "Frontend AI Engineer", "focus": "AI interfaces, streaming, citations, structured responses", "recommended_use_cases": ["customer-support-resolve-or-escalate"]},
    {"role": "Backend AI Engineer", "focus": "Model APIs, orchestration, integration, reliability", "recommended_use_cases": ["customer-support-resolve-or-escalate", "cyber-vulnerability-prioritization"]},
    {"role": "AI Agent Engineer", "focus": "Tools, workflows, state, memory, permissions, human gates", "recommended_use_cases": ["customer-support-resolve-or-escalate"]},
    {"role": "ML Engineer", "focus": "Training, feature engineering, model serving", "recommended_use_cases": ["cyber-vulnerability-prioritization"]},
    {"role": "Data Scientist", "focus": "Statistics, experiments, model evaluation", "recommended_use_cases": ["clinical-discharge-followup-brief"]},
    {"role": "AI Solution Architect", "focus": "Architecture, integration, security, trade-offs", "recommended_use_cases": ["clinical-discharge-followup-brief", "cyber-vulnerability-prioritization"]},
    {"role": "AI Engineering Manager", "focus": "Feasibility, delivery, governance, team planning", "recommended_use_cases": ["customer-support-resolve-or-escalate"]},
    {"role": "AI Researcher", "focus": "Literature, datasets, experimental methods", "recommended_use_cases": ["clinical-discharge-followup-brief"]},
    {"role": "Forward Deployed Engineer", "focus": "Domain discovery, customer integration, rapid implementation", "recommended_use_cases": ["customer-support-resolve-or-escalate", "cyber-vulnerability-prioritization"]},
]


class MetricObservation(BaseModel):
    layer: Literal["data", "model", "retrieval", "generation", "agent", "security", "system", "business"]
    metric_name: str = Field(..., min_length=2)
    measured_value: float
    target_bar: str = Field(..., min_length=2)
    passed: bool


class CreateExperimentRequest(BaseModel):
    use_case_id: str | None = None
    name: str = Field(..., min_length=3, max_length=200)
    model_name: str = Field(..., min_length=2, max_length=120)
    temperature: float | None = Field(default=0.0, ge=0.0, le=2.0)
    baseline_name: str = Field(..., min_length=2, max_length=160)
    execution_type: Literal["real", "simulated"] = "real"
    blocking_failure_occurred: bool = False
    metrics: list[MetricObservation] = Field(..., min_length=1)


@router.get("/evaluations/layers")
def get_eval_layers() -> list[dict[str, Any]]:
    return EVAL_LAYERS


@router.get("/evaluations/experiments")
def list_experiments(db: DbSession) -> list[dict[str, Any]]:
    rows = db.scalars(select(EvaluationExperiment).order_by(EvaluationExperiment.created_at.desc())).all()
    return [
        {
            "id": e.id,
            "use_case_id": e.use_case_id,
            "name": e.name,
            "model_name": e.model_name,
            "temperature": e.temperature,
            "baseline_name": e.baseline_name,
            "execution_type": e.execution_type,
            "blocking_failure_occurred": e.blocking_failure_occurred,
            "deployment_decision": e.deployment_decision,
            "metrics": e.metrics_json,
            "created_at": e.created_at,
        }
        for e in rows
    ]


@router.post("/evaluations/experiments")
def create_experiment(req: CreateExperimentRequest, db: DbSession) -> dict[str, Any]:
    all_passed = all(m.passed for m in req.metrics)
    if req.blocking_failure_occurred or not all_passed:
        decision = "blocked"
    elif req.execution_type == "simulated":
        decision = "pending"
    else:
        decision = "approved"

    exp = EvaluationExperiment(
        use_case_id=req.use_case_id,
        name=req.name,
        model_name=req.model_name,
        temperature=req.temperature,
        baseline_name=req.baseline_name,
        execution_type=req.execution_type,
        blocking_failure_occurred=req.blocking_failure_occurred,
        deployment_decision=decision,
        metrics_json=[m.model_dump() for m in req.metrics],
    )
    db.add(exp)
    db.commit()
    return {
        "id": exp.id,
        "name": exp.name,
        "execution_type": exp.execution_type,
        "blocking_failure_occurred": exp.blocking_failure_occurred,
        "deployment_decision": exp.deployment_decision,
        "metrics": exp.metrics_json,
    }


@router.get("/learning-paths")
def get_learning_paths() -> dict[str, Any]:
    return {"layers": LEARNING_LAYERS, "roles": ROLE_PATHS}
