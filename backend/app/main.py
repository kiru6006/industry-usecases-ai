"""FastAPI application factory for Industry Agent Studio / AI UseCase Atlas."""

from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import select

from backend.app.ai.provider import LLMProvider, build_llm_provider
from backend.app.compiler.compile_knowledge import compile_knowledge
from backend.app.core.config import settings
from backend.app.core.database import build_engine, init_database, make_session_factory
from backend.app.models.catalog import CompileMetadata
from backend.app.modules.catalog.router import router as catalog_router
from backend.app.modules.ecosystem.router import router as ecosystem_router
from backend.app.modules.evaluation.router import router as evaluation_router
from backend.app.modules.finder.router import router as finder_router
from backend.app.modules.workspace.router import router as workspace_router


def create_app(
    *,
    database_url: str | None = None,
    knowledge_dir: Path | None = None,
    auto_compile: bool = True,
    llm_provider: LLMProvider | None = None,
) -> FastAPI:
    db_url = database_url or settings.database_url
    k_dir = knowledge_dir or settings.knowledge_dir

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        engine = build_engine(db_url)
        init_database(engine)
        session_factory = make_session_factory(engine)
        app.state.engine = engine
        app.state.session_factory = session_factory
        app.state.llm_provider = llm_provider or build_llm_provider(
            settings.llm_provider,
            ollama_base_url=settings.ollama_base_url,
            ollama_model=settings.ollama_model,
        )

        if auto_compile:
            with session_factory() as db:
                has_meta = db.scalar(select(CompileMetadata.id)) is not None
            if not has_meta:
                compile_knowledge(engine, k_dir)

        yield
        engine.dispose()

    app = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.exception_handler(HTTPException)
    async def problem_details_handler(request: Request, exc: HTTPException) -> JSONResponse:
        return JSONResponse(
            status_code=exc.status_code,
            media_type="application/problem+json",
            content={
                "type": f"https://industry-agent-studio/errors/http-{exc.status_code}",
                "title": "Request Error",
                "status": exc.status_code,
                "detail": exc.detail,
                "instance": str(request.url.path),
            },
        )

    app.include_router(catalog_router)
    app.include_router(ecosystem_router)
    app.include_router(finder_router)
    app.include_router(workspace_router)
    app.include_router(evaluation_router)
    return app


app = create_app()
