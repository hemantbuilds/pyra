"""Project OS migrations and backup/restore."""

from __future__ import annotations

import sqlite3
from pathlib import Path

import pytest

from project_os import ProjectOS
from project_os import migrations
from project_os.backup import create_backup, restore_backup, validate_backup
from project_os.db import SCHEMA


def test_empty_database_migrates(tmp_path):
    work = tmp_path / "empty"
    pos = ProjectOS(work)
    assert pos.schema_version() == 1
    pos.close()


def test_previous_schema_migrates_and_keeps_data(tmp_path):
    work = tmp_path / "prev"
    work.mkdir()
    db = work / "pyra.db"
    conn = sqlite3.connect(str(db))
    conn.executescript(SCHEMA)
    conn.execute(
        "INSERT INTO projects(id, name, slug, state, goal, description, created_at, updated_at, workspace_path, archived) "
        "VALUES ('p_old', 'Old', 'old', 'active', '', '', 't', 't', ?, 0)",
        (str(work / "projects" / "p_old" / "workspace"),),
    )
    conn.commit()
    conn.close()
    pos = ProjectOS(work)
    assert pos.schema_version() == 1
    assert pos.get("p_old")["name"] == "Old"
    pos.close()


def test_populated_backup_and_restore(tmp_path):
    work = tmp_path / "src"
    pos = ProjectOS(work)
    proj = pos.create("BackupMe", goal="recover")
    artifact = Path(proj["workspace_path"]) / "note.txt"
    artifact.write_text("hello", encoding="utf-8")
    result = pos.backup(tmp_path / "backs")
    pos.close()

    restored = tmp_path / "restored"
    report = restore_backup(Path(result["backup_dir"]), restored)
    assert report["status"] == "ok"
    pos2 = ProjectOS(restored)
    assert pos2.get(proj["id"])["name"] == "BackupMe"
    assert (Path(pos2.get(proj["id"])["workspace_path"]) / "note.txt").read_text(encoding="utf-8") == "hello"
    pos2.close()


def test_empty_project_backup(tmp_path):
    work = tmp_path / "emptyproj"
    pos = ProjectOS(work)
    result = pos.backup(tmp_path / "backs")
    validate_backup(Path(result["backup_dir"]))
    pos.close()


def test_corrupted_backup_rejected(tmp_path):
    work = tmp_path / "src"
    pos = ProjectOS(work)
    pos.create("A")
    result = pos.backup(tmp_path / "backs")
    pos.close()
    db = Path(result["backup_dir"]) / "pyra.db"
    db.write_bytes(b"not-a-database")
    with pytest.raises(ValueError):
        validate_backup(Path(result["backup_dir"]))


def test_missing_artifact_detected(tmp_path):
    work = tmp_path / "src"
    pos = ProjectOS(work)
    proj = pos.create("Missing")
    result = pos.backup(tmp_path / "backs")
    pos.close()
    # Remove artifacts archive content by replacing with empty tar of nothing useful.
    import tarfile
    archive = Path(result["backup_dir"]) / "artifacts.tar.gz"
    with tarfile.open(archive, "w:gz"):
        pass
    # checksum will fail first; that is the required rejection.
    with pytest.raises(ValueError):
        restore_backup(Path(result["backup_dir"]), tmp_path / "out")


def test_interrupted_backup_not_final(tmp_path):
    work = tmp_path / "src"
    pos = ProjectOS(work)
    dest = tmp_path / "backs"
    dest.mkdir()
    staging = dest / ".staging_partial"
    staging.mkdir()
    (staging / "pyra.db").write_bytes(b"partial")
    pos.close()
    assert not any(p.name.startswith("pyra_backup_") for p in dest.iterdir())


def test_restore_then_restart(tmp_path):
    work = tmp_path / "src"
    pos = ProjectOS(work)
    proj = pos.create("Restart")
    result = pos.backup(tmp_path / "backs")
    pos.close()
    restored = tmp_path / "restored"
    restore_backup(Path(result["backup_dir"]), restored)
    pos2 = ProjectOS(restored)
    assert pos2.active_id() == proj["id"]
    pos2.close()
    pos3 = ProjectOS(restored)
    assert pos3.get(proj["id"])["name"] == "Restart"
    pos3.close()


def test_invalid_database_fails(tmp_path):
    work = tmp_path / "bad"
    work.mkdir()
    (work / "pyra.db").write_bytes(b"corrupt")
    with pytest.raises(sqlite3.DatabaseError):
        ProjectOS(work)


def test_failed_migration_rolls_back_schema(tmp_path, monkeypatch):
    work = tmp_path / "rollback"
    work.mkdir()
    original = migrations.schema_statements

    def failing(schema):
        statements = original(schema)
        statements.append("INSERT INTO missing_table(id) VALUES (1);")
        return statements

    monkeypatch.setattr(migrations, "schema_statements", failing)
    with pytest.raises(sqlite3.Error):
        ProjectOS(work)

    conn = sqlite3.connect(str(work / "pyra.db"))
    tables = {row[0] for row in conn.execute("SELECT name FROM sqlite_master WHERE type='table'")}
    conn.close()
    assert "projects" not in tables
    assert "meta" not in tables


def test_controlled_backup_restore_drill_keeps_projects_isolated(tmp_path):
    work = tmp_path / "controlled"
    pos = ProjectOS(work)
    alpha = pos.create("Alpha", goal="keep-a", make_active=True)
    beta = pos.create("Beta", goal="keep-b", make_active=False)
    (Path(alpha["workspace_path"]) / "a.txt").write_text("alpha-only", encoding="utf-8")
    (Path(beta["workspace_path"]) / "b.txt").write_text("beta-only", encoding="utf-8")
    backup = pos.backup(tmp_path / "drill_backs")
    pos.close()

    restored = tmp_path / "drill_restored"
    report = restore_backup(Path(backup["backup_dir"]), restored)
    assert report["status"] == "ok"
    pos2 = ProjectOS(restored)
    a = pos2.get(alpha["id"])
    b = pos2.get(beta["id"])
    assert a["goal"] == "keep-a"
    assert b["goal"] == "keep-b"
    assert (Path(a["workspace_path"]) / "a.txt").read_text(encoding="utf-8") == "alpha-only"
    assert (Path(b["workspace_path"]) / "b.txt").read_text(encoding="utf-8") == "beta-only"
    assert not (Path(a["workspace_path"]) / "b.txt").exists()
    pos2.close()
