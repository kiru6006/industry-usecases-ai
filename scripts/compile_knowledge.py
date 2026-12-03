#!/usr/bin/env python3
"""Compile Git-first knowledge/ files into the SQLite database and FTS5 index."""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from backend.app.compiler.compile_knowledge import compile_knowledge
from backend.app.core.config import settings
from backend.app.core.database import build_engine


def main() -> int:
    engine = build_engine(settings.database_url)
    try:
        report = compile_knowledge(engine, settings.knowledge_dir)
    finally:
        engine.dispose()
    print(
        f"Compiled knowledge successfully: hash={report.compile_hash[:12]} "
        f"industries={report.industries} sectors={report.sectors} "
        f"functions={report.business_functions} use_cases={report.use_cases} "
        f"versions_created={report.versions_created}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
