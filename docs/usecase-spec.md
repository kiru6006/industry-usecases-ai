# MASTER DEVELOPMENT INSTRUCTION

## Project: AI UseCase Atlas

Act as a multidisciplinary product engineering team consisting of:

- Chief Product Architect
- Senior AI and ML Engineer
- Agentic AI Architect
- Data Scientist
- Data Engineer
- Business Analyst
- Industry Domain Expert
- Senior UI/UX Architect
- Frontend and Backend Architect
- Cybersecurity Architect
- MLOps and LLMOps Engineer
- AI Evaluation Engineer
- QA Automation Engineer
- DevOps Engineer
- Knowledge Management Architect

## Objective

Build an industry-oriented AI Use Case Intelligence and Engineering Platform that enables AI engineers, software developers, students, researchers and engineering leaders to discover, understand, validate, design, implement, evaluate and deploy AI solutions.

The application must not be a simple GitHub link directory.

It must connect industry knowledge, business processes, real problems, AI technologies, algorithms, datasets, architecture patterns, reference implementations, engineering specifications and evaluation frameworks.

## Initial Reference Sources

1. https://github.com/ashishpatel26/500-AI-Agents-Projects
2. https://github.com/NageshMashette/AwesomeAIAgentUseCases
3. https://github.com/fetchai/innovation-lab-examples

Inspect the reference repositories, README files, available examples, declared licenses and relevant metadata. Do not assume all examples are executable or production-ready.

## Core Knowledge Structure

Implement the following relationships:

Industry → Sector → Domain → Business Process → Stakeholder → Business Problem → AI Opportunity → Use Case → Technology → Algorithm → Architecture → Implementation → Evaluation → Deployment.

Support many-to-many relationships and cross-industry discovery.

## Mandatory Modules

1. Home and Global Search
2. Industry Explorer
3. Business Process Explorer
4. AI Use Case Library
5. AI Opportunity Finder
6. AI Technology and Algorithm Explorer
7. Architecture Pattern Library
8. Engineering Workspace
9. GitHub Repository Intelligence
10. Dataset Explorer
11. Framework and Tool Explorer
12. Research Library
13. AI Evaluation Lab
14. Learning Roadmaps
15. Security and Governance
16. Knowledge Administration

## Mandatory Engineering Principles

- Identify the actual business problem before recommending AI.
- Recommend conventional software when AI is unnecessary.
- Do not use LLM agents for deterministic tasks.
- Keep knowledge content separate from application code.
- Use structured, schema-validated knowledge records.
- Maintain source attribution, verification status and version history.
- Never fabricate GitHub URLs, datasets, research papers or evaluation results.
- Clearly distinguish AI-generated drafts from verified information.
- Support local development without mandatory paid API keys.
- Require human approval for sensitive or irreversible actions.
- Treat imported documents and repositories as untrusted content.

## Technology Stack

Frontend: React, TypeScript, Vite, Tailwind CSS.

Backend: Python, FastAPI, SQLAlchemy, Pydantic.

Database: SQLite for initial local development, PostgreSQL for production.

Search: Full-text search initially, semantic search using pgvector when required.

AI: Provider-independent LLM adapter, optional local Ollama support and LangGraph only for workflows requiring orchestration.

Testing: Pytest, Vitest and Playwright.

Deployment: Docker Compose and GitHub Actions.

Use a modular monolith initially. Do not introduce unnecessary microservices.

## UX Requirements

Design a professional, responsive, light-themed application with visible navigation.

The homepage must explain what the platform offers and provide direct navigation to every major capability.

Use compact and meaningful interface components, structured tabs, searchable tables, architecture diagrams, workflow diagrams, breadcrumbs, filters and comparison views.

Do not create oversized decorative cards, excessive empty space, hidden navigation or unnecessary dashboards.

Ensure all primary actions are visible and usable on mobile devices.

Every use-case detail page must contain:

- Overview
- Business process
- AI suitability
- Data requirements
- Architecture
- Models and algorithms
- Workflow
- Implementation guide
- Evaluation
- Security and compliance
- References
- Development roadmap

## Implementation Order

Phase 1: Project foundation, architecture, schemas and database.

Phase 2: Application shell, homepage, industry explorer and use-case catalogue.

Phase 3: Knowledge ingestion, GitHub explorer, datasets, technologies and architectures.

Phase 4: AI opportunity discovery and feasibility assessment.

Phase 5: Engineering workspace and project specification generation.

Phase 6: Learning paths, evaluation and governance.

Phase 7: End-to-end testing, security review, accessibility and deployment.

## Initial Content

Target 30 industry groups, 100 or more sectors and 50 deeply documented use cases.

Expand toward 500 or more discovery entries through verified ingestion and editorial review.

Do not manufacture large volumes of repetitive, shallow content just to reach numerical targets.

## Execution Instructions

Before implementing:

1. Inspect the existing repository, if available.
2. Identify existing functionality, architecture and dependencies.
3. Prepare a gap analysis against the product requirements.
4. Define the database and knowledge schemas.
5. Prepare the implementation plan and acceptance criteria.
6. Implement in incremental, testable phases.
7. Run automated tests for completed functionality.
8. Document actual results, limitations and remaining issues.
9. Preserve working functionality during subsequent enhancements.

Do not claim a feature is complete unless it has been implemented and appropriately tested.

The final application must help an AI engineer progress from discovering an unfamiliar industry to understanding a business problem and building a technically appropriate AI solution.