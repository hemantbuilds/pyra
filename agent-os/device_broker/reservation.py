"""Exclusive hardware device reservation."""

from __future__ import annotations

import sqlite3
import threading
import time
from pathlib import Path
from typing import Any, Optional

SCHEMA = """
CREATE TABLE IF NOT EXISTS device_reservations (
    device_identity TEXT PRIMARY KEY,
    owner           TEXT NOT NULL,
    acquired_at     REAL NOT NULL,
    expires_at      REAL NOT NULL,
    device_path     TEXT,
    released_at     REAL
);

CREATE TABLE IF NOT EXISTS device_reservation_audit (
    id               INTEGER PRIMARY KEY AUTOINCREMENT,
    device_identity  TEXT NOT NULL,
    owner            TEXT NOT NULL,
    event            TEXT NOT NULL,
    created_at       REAL NOT NULL,
    detail_json      TEXT NOT NULL
);
"""


def composite_identity(
    *,
    vid: str = "",
    pid: str = "",
    serial: str = "",
    busnum: str = "",
    devpath: str = "",
    sysfs_path: str = "",
    device_class: str = "",
    interface: str = "",
) -> str:
    """Build a composite identity. Serial absence is explicit, not silently ignored."""
    serial_part = (serial or "").strip() or "NOSERIAL"
    if busnum and devpath:
        topo = f"{busnum}:{devpath}"
    elif sysfs_path:
        topo = sysfs_path
    else:
        topo = "NOTOPO"
    klass = (device_class or "").strip() or "NOCLASS"
    iface = (interface or "").strip() or "NOIFACE"
    return f"{(vid or 'NOVID').lower()}:{(pid or 'NOPID').lower()}:{serial_part}:{topo}:{klass}:{iface}"


class DeviceReservationStore:
    def __init__(self, db_path: Path):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.RLock()
        self._conn = sqlite3.connect(str(self.db_path), timeout=30, check_same_thread=False)
        self._conn.row_factory = sqlite3.Row
        with self._lock:
            self._conn.executescript(SCHEMA)
            self._conn.commit()

    def close(self) -> None:
        with self._lock:
            self._conn.close()

    def _fail_closed(self, exc: Exception) -> None:
        raise PermissionError(f"device reservation store unavailable: {type(exc).__name__}") from exc

    def acquire(
        self,
        device_identity: str,
        *,
        owner: str,
        ttl_s: float = 120.0,
        device_path: Optional[str] = None,
    ) -> dict[str, Any]:
        now = time.time()
        identity = (device_identity or "").strip()
        if not identity:
            raise PermissionError("device identity required for reservation")
        try:
            with self._lock:
                self._conn.execute("BEGIN IMMEDIATE")
                row = self._conn.execute(
                    "SELECT * FROM device_reservations WHERE device_identity = ?",
                    (identity,),
                ).fetchone()
                if row is not None and row["released_at"] is None and float(row["expires_at"]) > now:
                    if row["owner"] != owner:
                        self._conn.rollback()
                        raise PermissionError("device already reserved")
                    # Same owner may renew.
                    self._conn.execute(
                        "UPDATE device_reservations SET expires_at = ?, device_path = ? WHERE device_identity = ?",
                        (now + float(ttl_s), device_path, identity),
                    )
                else:
                    self._conn.execute(
                        """
                        INSERT INTO device_reservations(
                            device_identity, owner, acquired_at, expires_at, device_path, released_at
                        ) VALUES (?, ?, ?, ?, ?, NULL)
                        ON CONFLICT(device_identity) DO UPDATE SET
                            owner = excluded.owner,
                            acquired_at = excluded.acquired_at,
                            expires_at = excluded.expires_at,
                            device_path = excluded.device_path,
                            released_at = NULL
                        """,
                        (identity, owner, now, now + float(ttl_s), device_path),
                    )
                self._conn.execute(
                    "INSERT INTO device_reservation_audit(device_identity, owner, event, created_at, detail_json) VALUES (?, ?, ?, ?, ?)",
                    (identity, owner, "acquired", now, "{}"),
                )
                self._conn.commit()
        except PermissionError:
            raise
        except Exception as exc:  # noqa: BLE001
            try:
                self._conn.rollback()
            except Exception:
                pass
            self._fail_closed(exc)
        return {
            "device_identity": identity,
            "owner": owner,
            "expires_at": now + float(ttl_s),
            "device_path": device_path,
        }

    def release(self, device_identity: str, *, owner: str) -> bool:
        now = time.time()
        try:
            with self._lock:
                cur = self._conn.execute(
                    """
                    UPDATE device_reservations
                    SET released_at = ?
                    WHERE device_identity = ? AND owner = ? AND released_at IS NULL
                    """,
                    (now, device_identity, owner),
                )
                if cur.rowcount:
                    self._conn.execute(
                        "INSERT INTO device_reservation_audit(device_identity, owner, event, created_at, detail_json) VALUES (?, ?, ?, ?, ?)",
                        (device_identity, owner, "released", now, "{}"),
                    )
                self._conn.commit()
                return cur.rowcount == 1
        except Exception as exc:  # noqa: BLE001
            try:
                self._conn.rollback()
            except Exception:
                pass
            self._fail_closed(exc)
            return False

    def recover_stale(self, *, now: Optional[float] = None) -> int:
        ts = time.time() if now is None else float(now)
        try:
            with self._lock:
                cur = self._conn.execute(
                    """
                    UPDATE device_reservations
                    SET released_at = ?
                    WHERE released_at IS NULL AND expires_at <= ?
                    """,
                    (ts, ts),
                )
                self._conn.commit()
                return cur.rowcount
        except Exception as exc:  # noqa: BLE001
            self._fail_closed(exc)
            return 0

    def current(self, device_identity: str) -> Optional[dict[str, Any]]:
        now = time.time()
        try:
            with self._lock:
                row = self._conn.execute(
                    "SELECT * FROM device_reservations WHERE device_identity = ?",
                    (device_identity,),
                ).fetchone()
        except Exception as exc:  # noqa: BLE001
            self._fail_closed(exc)
        if row is None:
            return None
        active = row["released_at"] is None and float(row["expires_at"]) > now
        return {
            "device_identity": row["device_identity"],
            "owner": row["owner"],
            "acquired_at": row["acquired_at"],
            "expires_at": row["expires_at"],
            "device_path": row["device_path"],
            "released_at": row["released_at"],
            "active": active,
        }
