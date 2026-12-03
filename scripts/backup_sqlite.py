#!/usr/bin/env python3
"""Safe SQLite Online Backup API utility with integrity_check verification."""

from __future__ import annotations

import sqlite3
import sys
from datetime import UTC, datetime
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent


def backup_sqlite(source_db: Path, backup_dir: Path) -> Path:
    if not source_db.exists():
        raise FileNotFoundError(f"SQLite database not found: {source_db}")
    backup_dir.mkdir(parents=True, exist_ok=True)
    ts = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")
    target = backup_dir / f"atlas-{ts}.db"

    with sqlite3.connect(source_db) as src, sqlite3.connect(target) as dst:
        src.backup(dst)
        check = dst.execute("PRAGMA integrity_check;").fetchone()
        if not check or check[0] != "ok":
            raise RuntimeError(f"Backup integrity check failed: {check}")
    return target


def main() -> int:
    src = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT_DIR / "data" / "atlas.db"
    out_dir = Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT_DIR / "data" / "backups"
    target = backup_sqlite(src, out_dir)
    print(f"Verified SQLite hot backup created: {target}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
