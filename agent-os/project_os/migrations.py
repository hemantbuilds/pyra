"""Versioned Project OS SQLite migrations."""

from __future__ import annotations

import shutil
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

from .db import SCHEMA

TARGET_VERSION = 1


def _utc() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def current_version(conn: sqlite3.Connection) -> int:
    row = conn.execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND name='meta'"
    ).fetchone()
    if row is None:
        return 0
    ver = conn.execute("SELECT value FROM meta WHERE key = 'schema_version'").fetchone()
    if ver is None:
        # Existing pre-migration databases already have the v1 tables.
        tables = {
            r[0]
            for r in conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table'"
            ).fetchall()
        }
        if "projects" in tables:
            return 0
        return 0
    return int(ver[0])


def schema_statements(schema: str) -> list[str]:
    """Split a schema script into individual statements. Avoid executescript auto-commit."""
    statements: list[str] = []
    buf: list[str] = []
    for line in schema.splitlines():
        if not line.strip():
            continue
        buf.append(line)
        if line.strip().endswith(";"):
            statements.append("\n".join(buf))
            buf = []
    if buf:
        raise RuntimeError("schema statement missing terminator")
    return statements


def backup_database(db_path: Path, backup_dir: Path) -> Path:
    backup_dir.mkdir(parents=True, exist_ok=True)
    dest = backup_dir / f"pyra.db.pre_migration.{datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')}"
    src = sqlite3.connect(str(db_path))
    dst = sqlite3.connect(str(dest))
    try:
        src.backup(dst)
    finally:
        dst.close()
        src.close()
    return dest


def apply_migrations(conn: sqlite3.Connection, db_path: Path, work_root: Path) -> dict:
    """Apply pending migrations transactionally. Backup first when upgrading an existing DB."""
    log_path = work_root / "migration.log"
    started = _utc()
    version = current_version(conn)
    result = {
        "from_version": version,
        "to_version": TARGET_VERSION,
        "backup_path": None,
        "applied": [],
        "status": "ok",
    }
    if version > TARGET_VERSION:
        raise RuntimeError(
            f"database schema version {version} is newer than supported {TARGET_VERSION}"
        )
    if version == TARGET_VERSION:
        return result

    if db_path.exists() and db_path.stat().st_size > 0:
        backup = backup_database(db_path, work_root / "backups" / "pre_migration")
        result["backup_path"] = str(backup)

    try:
        # Apply schema statements in one transaction. Version is written in the same
        # transaction so a failed migration cannot leave a mixed schema/version pair.
        if version < 1:
            conn.execute("BEGIN IMMEDIATE")
            for statement in schema_statements(SCHEMA):
                conn.execute(statement)
            conn.execute(
                "INSERT INTO meta(key, value) VALUES('schema_version', '1') "
                "ON CONFLICT(key) DO UPDATE SET value = excluded.value"
            )
            conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table' AND name='projects'"
            ).fetchone()
            conn.commit()
            result["applied"].append(1)
    except Exception:
        try:
            conn.rollback()
        except Exception:
            pass
        result["status"] = "failed"
        log_path.write_text(
            f"{started} migration failed from {version} to {TARGET_VERSION}\n",
            encoding="utf-8",
        )
        raise

    log_path.write_text(
        f"{started} migration ok from {result['from_version']} to {TARGET_VERSION} "
        f"applied={result['applied']} backup={result['backup_path']}\n",
        encoding="utf-8",
    )
    return result
