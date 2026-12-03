"""SQLite FTS5 SearchBackend implementation."""

from __future__ import annotations

import re
from dataclasses import dataclass

from sqlalchemy import text
from sqlalchemy.orm import Session


@dataclass(frozen=True)
class SearchHit:
    entity_type: str
    entity_id: str
    title: str
    summary: str
    snippet: str
    rank: float


def _sanitize_fts_query(raw: str) -> str:
    tokens = re.findall(r"[A-Za-z0-9_-]+", raw.strip())
    if not tokens:
        return ""
    return " OR ".join(f'"{tok}"*' for tok in tokens[:8])


def search_fts5(
    db: Session,
    query: str,
    *,
    entity_types: list[str] | None = None,
    include_drafts: bool = False,
    limit: int = 20,
) -> list[SearchHit]:
    fts_expr = _sanitize_fts_query(query)
    if not fts_expr:
        return []

    where_clauses = ["search_index MATCH :q"]
    params: dict[str, object] = {"q": fts_expr, "lim": limit}

    if not include_drafts:
        where_clauses.append("editorial_status != 'draft'")

    if entity_types:
        placeholders = ", ".join(f":t_{i}" for i in range(len(entity_types)))
        where_clauses.append(f"entity_type IN ({placeholders})")
        for i, et in enumerate(entity_types):
            params[f"t_{i}"] = et

    sql = f"""
        SELECT
            entity_type,
            entity_id,
            title,
            summary,
            snippet(search_index, 3, '<mark>', '</mark>', '...', 24) AS snip,
            bm25(search_index, 0, 0, 10.0, 5.0, 4.0, 1.0) AS score
        FROM search_index
        WHERE {' AND '.join(where_clauses)}
        ORDER BY score ASC
        LIMIT :lim
    """
    rows = db.execute(text(sql), params).mappings().all()
    return [
        SearchHit(
            entity_type=str(r["entity_type"]),
            entity_id=str(r["entity_id"]),
            title=str(r["title"]),
            summary=str(r["summary"]),
            snippet=str(r["snip"]),
            rank=float(r["score"]),
        )
        for r in rows
    ]
