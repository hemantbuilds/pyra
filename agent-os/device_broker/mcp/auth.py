"""Authenticated MCP client identity for local stdio transport.

Tokens are stored as salted hashes. Caller-supplied metadata cannot establish
a trusted principal. Unknown, expired, revoked, or mismatched credentials fail
closed.
"""

from __future__ import annotations

import hashlib
import hmac
import json
import os
import secrets
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Optional

REGISTRY_NAME = "mcp_clients.json"


@dataclass
class McpClientRecord:
    client_id: str
    principal: str
    token_salt: str
    token_hash: str
    project_id: Optional[str] = None
    expires_at: Optional[float] = None
    revoked: bool = False


@dataclass
class McpAuthResult:
    ok: bool
    reason: str
    client_id: str = ""
    principal: str = ""
    project_id: Optional[str] = None


def registry_path(work_root: Path | str) -> Path:
    return Path(work_root) / "global" / REGISTRY_NAME


def _hash_token(token: str, salt: str) -> str:
    return hashlib.sha256((salt + token).encode("utf-8")).hexdigest()


def load_registry(work_root: Path | str) -> dict[str, Any]:
    path = registry_path(work_root)
    if not path.is_file():
        return {"clients": {}}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return {"clients": {}}
    if not isinstance(data, dict):
        return {"clients": {}}
    data.setdefault("clients", {})
    return data


def save_registry(work_root: Path | str, data: dict[str, Any]) -> Path:
    path = registry_path(work_root)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2), encoding="utf-8")
    return path


def provision_client(
    work_root: Path | str,
    *,
    client_id: str,
    principal: str,
    token: str,
    project_id: Optional[str] = None,
    ttl_s: Optional[float] = None,
) -> McpClientRecord:
    salt = secrets.token_hex(16)
    record = McpClientRecord(
        client_id=client_id,
        principal=principal,
        token_salt=salt,
        token_hash=_hash_token(token, salt),
        project_id=project_id,
        expires_at=(time.time() + float(ttl_s)) if ttl_s is not None else None,
        revoked=False,
    )
    data = load_registry(work_root)
    data["clients"][client_id] = {
        "client_id": record.client_id,
        "principal": record.principal,
        "token_salt": record.token_salt,
        "token_hash": record.token_hash,
        "project_id": record.project_id,
        "expires_at": record.expires_at,
        "revoked": record.revoked,
    }
    save_registry(work_root, data)
    return record


def revoke_client(work_root: Path | str, client_id: str) -> bool:
    data = load_registry(work_root)
    row = data.get("clients", {}).get(client_id)
    if not row:
        return False
    row["revoked"] = True
    save_registry(work_root, data)
    return True


def authenticate(
    work_root: Path | str,
    *,
    client_id: Optional[str],
    token: Optional[str],
    claimed_principal: Optional[str] = None,
    claimed_client: Optional[str] = None,
) -> McpAuthResult:
    if not client_id or not token:
        return McpAuthResult(ok=False, reason="authentication_failed")
    data = load_registry(work_root)
    row = (data.get("clients") or {}).get(client_id)
    if not row:
        return McpAuthResult(ok=False, reason="unknown_client")
    if row.get("revoked"):
        return McpAuthResult(ok=False, reason="revoked_credentials")
    expires_at = row.get("expires_at")
    if expires_at is not None and time.time() > float(expires_at):
        return McpAuthResult(ok=False, reason="expired_credentials")
    expected = str(row.get("token_hash") or "")
    salt = str(row.get("token_salt") or "")
    actual = _hash_token(token, salt)
    if not expected or not hmac.compare_digest(expected, actual):
        return McpAuthResult(ok=False, reason="authentication_failed")
    principal = str(row.get("principal") or "")
    if claimed_principal and claimed_principal != principal:
        return McpAuthResult(ok=False, reason="principal_mismatch")
    if claimed_client and claimed_client != client_id:
        return McpAuthResult(ok=False, reason="client_mismatch")
    return McpAuthResult(
        ok=True,
        reason="authenticated",
        client_id=client_id,
        principal=principal,
        project_id=row.get("project_id"),
    )


def credentials_from_env() -> tuple[Optional[str], Optional[str]]:
    return os.environ.get("PYRA_MCP_CLIENT_ID"), os.environ.get("PYRA_MCP_TOKEN")
