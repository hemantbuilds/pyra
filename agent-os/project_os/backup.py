"""Project OS backup and restore. Secrets are excluded."""

from __future__ import annotations

import hashlib
import json
import shutil
import sqlite3
import tarfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

SECRET_NAME_MARKERS = (".env", "secret", "token", "credential", "password")


def _utc() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _is_secret(path: Path) -> bool:
    name = path.name.lower()
    return any(marker in name for marker in SECRET_NAME_MARKERS)


def create_backup(work_root: Path, dest_dir: Path) -> dict[str, Any]:
    work_root = Path(work_root)
    dest_dir = Path(dest_dir)
    dest_dir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    staging = dest_dir / f".staging_{stamp}"
    if staging.exists():
        shutil.rmtree(staging)
    staging.mkdir(parents=True)

    db_src = work_root / "pyra.db"
    db_dst = staging / "pyra.db"
    if db_src.exists():
        src = sqlite3.connect(str(db_src))
        dst = sqlite3.connect(str(db_dst))
        try:
            src.backup(dst)
        finally:
            dst.close()
            src.close()
    else:
        sqlite3.connect(str(db_dst)).close()

    archive = staging / "artifacts.tar.gz"
    with tarfile.open(archive, "w:gz") as tar:
        for folder in ("projects", "global"):
            root = work_root / folder
            if not root.exists():
                continue
            for path in root.rglob("*"):
                if path.is_file() and not _is_secret(path):
                    tar.add(path, arcname=str(path.relative_to(work_root)))

    files = {
        "pyra.db": sha256_file(db_dst),
        "artifacts.tar.gz": sha256_file(archive),
    }
    manifest = {
        "created_at": _utc(),
        "work_root": str(work_root),
        "schema_note": "Project OS SQLite plus project/global artifacts. Secrets excluded.",
        "files": files,
        "complete": True,
    }
    manifest_path = staging / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    manifest["files"]["manifest.json"] = sha256_file(manifest_path)
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")

    final = dest_dir / f"pyra_backup_{stamp}"
    if final.exists():
        shutil.rmtree(final)
    staging.rename(final)
    return {"backup_dir": str(final), "manifest": manifest}


def validate_backup(backup_dir: Path) -> dict[str, Any]:
    backup_dir = Path(backup_dir)
    manifest_path = backup_dir / "manifest.json"
    if not manifest_path.exists():
        raise ValueError("backup manifest missing")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if not manifest.get("complete"):
        raise ValueError("backup marked incomplete")
    for name, expected in (manifest.get("files") or {}).items():
        if name == "manifest.json":
            continue
        path = backup_dir / name
        if not path.exists():
            raise ValueError(f"backup file missing: {name}")
        actual = sha256_file(path)
        if actual != expected:
            raise ValueError(f"checksum mismatch: {name}")
    return manifest


def restore_backup(backup_dir: Path, target_root: Path) -> dict[str, Any]:
    backup_dir = Path(backup_dir)
    target_root = Path(target_root)
    manifest = validate_backup(backup_dir)
    staging = target_root.parent / f".restore_{target_root.name}"
    if staging.exists():
        shutil.rmtree(staging)
    staging.mkdir(parents=True)

    shutil.copy2(backup_dir / "pyra.db", staging / "pyra.db")
    with tarfile.open(backup_dir / "artifacts.tar.gz", "r:gz") as tar:
        try:
            tar.extractall(staging, filter="data")
        except TypeError:
            tar.extractall(staging)

    conn = sqlite3.connect(str(staging / "pyra.db"))
    conn.row_factory = sqlite3.Row
    try:
        conn.execute("PRAGMA foreign_keys = ON")
        projects = conn.execute("SELECT id, workspace_path FROM projects").fetchall()
        missing = []
        for row in projects:
            proj_root = staging / "projects" / row["id"]
            if not proj_root.exists():
                missing.append(row["id"])
        fk = conn.execute("PRAGMA foreign_key_check").fetchall()
    finally:
        conn.close()

    if missing:
        shutil.rmtree(staging)
        raise ValueError(f"missing project artifacts after restore: {missing}")
    if fk:
        shutil.rmtree(staging)
        raise ValueError("referential integrity check failed")

    if target_root.exists():
        shutil.rmtree(target_root)
    staging.rename(target_root)
    report = {
        "restored_at": _utc(),
        "backup_dir": str(backup_dir),
        "target_root": str(target_root),
        "projects": [r["id"] for r in projects],
        "missing_artifacts": missing,
        "status": "ok",
        "manifest_created_at": manifest.get("created_at"),
    }
    (target_root / "restore_report.json").write_text(
        json.dumps(report, indent=2) + "\n", encoding="utf-8"
    )
    return report
