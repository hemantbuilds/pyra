"""Durable Device Broker session and L3 approval store (SQLite)."""

from __future__ import annotations

import json
import sqlite3
import threading
import time
from pathlib import Path
from typing import Any, Optional

SCHEMA = """
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS broker_sessions (
    session_id     TEXT PRIMARY KEY,
    principal      TEXT NOT NULL,
    client_name    TEXT NOT NULL,
    max_level      INTEGER NOT NULL,
    l2_tools_json  TEXT NOT NULL,
    l3_tools_json  TEXT NOT NULL,
    project_scope  TEXT,
    resource_scope TEXT,
    created_at     REAL NOT NULL,
    expires_at     REAL NOT NULL,
    revoked_at     REAL
);

CREATE INDEX IF NOT EXISTS idx_sessions_expires ON broker_sessions(expires_at);
CREATE INDEX IF NOT EXISTS idx_sessions_revoked ON broker_sessions(revoked_at);

CREATE TABLE IF NOT EXISTS broker_approvals (
    token_id         TEXT PRIMARY KEY,
    operation        TEXT NOT NULL,
    project_id       TEXT NOT NULL,
    board_id         TEXT NOT NULL,
    device_identity  TEXT NOT NULL,
    artifact_sha256  TEXT NOT NULL,
    programmer       TEXT NOT NULL,
    memory_address   TEXT NOT NULL,
    erase_required   INTEGER NOT NULL,
    expires_at       REAL NOT NULL,
    used             INTEGER NOT NULL DEFAULT 0,
    used_at          REAL,
    created_at       REAL NOT NULL,
    metadata_json    TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_approvals_expires ON broker_approvals(expires_at);
CREATE INDEX IF NOT EXISTS idx_approvals_used ON broker_approvals(used);

CREATE TABLE IF NOT EXISTS broker_approval_audit (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    token_id    TEXT NOT NULL,
    event       TEXT NOT NULL,
    created_at  REAL NOT NULL,
    detail_json TEXT NOT NULL
);
"""


class BrokerStateStore:
    """SQLite persistence for Broker sessions and L3 approvals."""

    def __init__(self, db_path: Path):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.RLock()
        self._conn = sqlite3.connect(str(self.db_path), timeout=30, check_same_thread=False)
        self._conn.row_factory = sqlite3.Row
        with self._lock:
            self._conn.execute("PRAGMA foreign_keys = ON")
            self._conn.execute("PRAGMA journal_mode = WAL")
            self._conn.executescript(SCHEMA)
            self._conn.commit()

    def close(self) -> None:
        with self._lock:
            self._conn.close()

    def _fail_closed(self, exc: Exception) -> None:
        raise PermissionError(f"broker state store unavailable: {type(exc).__name__}") from exc

    def put_session(self, row: dict[str, Any]) -> None:
        try:
            with self._lock:
                self._conn.execute(
                    """
                    INSERT INTO broker_sessions(
                        session_id, principal, client_name, max_level, l2_tools_json,
                        l3_tools_json, project_scope, resource_scope, created_at,
                        expires_at, revoked_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        row["session_id"],
                        row["principal"],
                        row["client_name"],
                        int(row["max_level"]),
                        json.dumps(sorted(row["l2_tools"])),
                        json.dumps(sorted(row["l3_tools"])),
                        row.get("project_scope"),
                        row.get("resource_scope"),
                        float(row["created_at"]),
                        float(row["expires_at"]),
                        row.get("revoked_at"),
                    ),
                )
                self._conn.commit()
        except Exception as exc:  # noqa: BLE001
            self._fail_closed(exc)

    def get_session(self, session_id: str) -> Optional[dict[str, Any]]:
        try:
            with self._lock:
                row = self._conn.execute(
                    "SELECT * FROM broker_sessions WHERE session_id = ?",
                    (session_id,),
                ).fetchone()
        except Exception as exc:  # noqa: BLE001
            self._fail_closed(exc)
        if row is None:
            return None
        return {
            "session_id": row["session_id"],
            "principal": row["principal"],
            "client_name": row["client_name"],
            "max_level": int(row["max_level"]),
            "l2_tools": json.loads(row["l2_tools_json"]),
            "l3_tools": json.loads(row["l3_tools_json"]),
            "project_scope": row["project_scope"],
            "resource_scope": row["resource_scope"],
            "created_at": float(row["created_at"]),
            "expires_at": float(row["expires_at"]),
            "revoked_at": row["revoked_at"],
        }

    def revoke_session(self, session_id: str) -> bool:
        try:
            with self._lock:
                cur = self._conn.execute(
                    "UPDATE broker_sessions SET revoked_at = ? WHERE session_id = ? AND revoked_at IS NULL",
                    (time.time(), session_id),
                )
                self._conn.commit()
                return cur.rowcount == 1
        except Exception as exc:  # noqa: BLE001
            self._fail_closed(exc)
            return False

    def put_approval(self, row: dict[str, Any]) -> None:
        try:
            with self._lock:
                self._conn.execute(
                    """
                    INSERT INTO broker_approvals(
                        token_id, operation, project_id, board_id, device_identity,
                        artifact_sha256, programmer, memory_address, erase_required,
                        expires_at, used, used_at, created_at, metadata_json
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 0, NULL, ?, ?)
                    """,
                    (
                        row["token_id"],
                        row["operation"],
                        row["project_id"],
                        row["board_id"],
                        row["device_identity"],
                        row["artifact_sha256"],
                        row["programmer"],
                        row["memory_address"],
                        1 if row["erase_required"] else 0,
                        float(row["expires_at"]),
                        float(row["created_at"]),
                        json.dumps(row.get("metadata") or {}),
                    ),
                )
                self._conn.execute(
                    "INSERT INTO broker_approval_audit(token_id, event, created_at, detail_json) VALUES (?, ?, ?, ?)",
                    (row["token_id"], "minted", time.time(), json.dumps({"operation": row["operation"]})),
                )
                self._conn.commit()
        except Exception as exc:  # noqa: BLE001
            self._fail_closed(exc)

    def get_approval(self, token_id: str) -> Optional[dict[str, Any]]:
        try:
            with self._lock:
                row = self._conn.execute(
                    "SELECT * FROM broker_approvals WHERE token_id = ?",
                    (token_id,),
                ).fetchone()
        except Exception as exc:  # noqa: BLE001
            self._fail_closed(exc)
        if row is None:
            return None
        return self._approval_row(row)

    def consume_approval(self, token_id: str) -> bool:
        """Atomically consume an unused approval. Returns True only for the winner."""
        try:
            with self._lock:
                self._conn.execute("BEGIN IMMEDIATE")
                cur = self._conn.execute(
                    """
                    UPDATE broker_approvals
                    SET used = 1, used_at = ?
                    WHERE token_id = ? AND used = 0
                    """,
                    (time.time(), token_id),
                )
                won = cur.rowcount == 1
                if won:
                    self._conn.execute(
                        "INSERT INTO broker_approval_audit(token_id, event, created_at, detail_json) VALUES (?, ?, ?, ?)",
                        (token_id, "consumed", time.time(), "{}"),
                    )
                self._conn.commit()
                return won
        except Exception as exc:  # noqa: BLE001
            try:
                self._conn.rollback()
            except Exception:
                pass
            self._fail_closed(exc)
            return False

    def invalidate_approval(self, token_id: str) -> bool:
        try:
            with self._lock:
                cur = self._conn.execute(
                    "UPDATE broker_approvals SET used = 1, used_at = ? WHERE token_id = ? AND used = 0",
                    (time.time(), token_id),
                )
                self._conn.execute(
                    "INSERT INTO broker_approval_audit(token_id, event, created_at, detail_json) VALUES (?, ?, ?, ?)",
                    (token_id, "invalidated", time.time(), "{}"),
                )
                self._conn.commit()
                return cur.rowcount == 1
        except Exception as exc:  # noqa: BLE001
            self._fail_closed(exc)
            return False

    def cleanup_expired(self, *, now: Optional[float] = None) -> dict[str, int]:
        """Expire sessions/approvals without deleting audit evidence."""
        ts = time.time() if now is None else float(now)
        try:
            with self._lock:
                sess = self._conn.execute(
                    "UPDATE broker_sessions SET revoked_at = COALESCE(revoked_at, ?) WHERE expires_at <= ? AND revoked_at IS NULL",
                    (ts, ts),
                )
                # Do not delete approval rows. Expired unused approvals remain as evidence.
                self._conn.commit()
                return {"sessions_marked_expired": sess.rowcount}
        except Exception as exc:  # noqa: BLE001
            self._fail_closed(exc)
            return {"sessions_marked_expired": 0}

    @staticmethod
    def _approval_row(row: sqlite3.Row) -> dict[str, Any]:
        return {
            "token_id": row["token_id"],
            "operation": row["operation"],
            "project_id": row["project_id"],
            "board_id": row["board_id"],
            "device_identity": row["device_identity"],
            "artifact_sha256": row["artifact_sha256"],
            "programmer": row["programmer"],
            "memory_address": row["memory_address"],
            "erase_required": bool(row["erase_required"]),
            "expires_at": float(row["expires_at"]),
            "used": bool(row["used"]),
            "used_at": row["used_at"],
            "created_at": float(row["created_at"]),
            "metadata": json.loads(row["metadata_json"] or "{}"),
        }
