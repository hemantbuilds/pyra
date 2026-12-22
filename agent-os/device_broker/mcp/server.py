"""
Minimal MCP-compatible stdio server.

Implements a practical subset:
  - initialize / notifications/initialized
  - tools/list
  - tools/call
  - ping

Authentication is fail-closed. Caller-supplied metadata cannot grant authority.
The exposed catalogue is the approved read-oriented tool set.
"""

from __future__ import annotations

import json
import sys
from typing import Any, Optional, TextIO

from ..broker import DeviceBroker
from ..redaction import redact_text, redact_value
from ..types import CallContext
from .auth import authenticate, credentials_from_env

PROTOCOL_VERSION = "2024-11-05"
SERVER_INFO = {"name": "pyra-device-broker", "version": "0.4.0"}
MAX_OUTPUT_CHARS = 65536

MCP_READ_TOOLS = frozenset(
    {
        "get_system_info",
        "get_platform_info",
        "get_available_toolchains",
        "get_installed_tool_versions",
        "list_directory",
        "get_file_info",
        "read_text_file",
        "enumerate_usb_devices",
        "enumerate_serial_devices",
        "enumerate_debug_probes",
        "list_connected_devices_readonly",
        "get_execution_history",
    }
)

_AUTHORITY_KEYS = {
    "principal",
    "max_level",
    "authorization_level",
    "trusted",
    "trusted_client",
    "session_id",
    "client",
    "token",
    "mcp_token",
}


class McpStdioServer:
    def __init__(
        self,
        broker: DeviceBroker,
        *,
        infile: TextIO | None = None,
        outfile: TextIO | None = None,
        client_id: str | None = None,
        token: str | None = None,
        work_root=None,
    ):
        self.broker = broker
        self.infile = infile or sys.stdin
        self.outfile = outfile or sys.stdout
        env_id, env_token = credentials_from_env()
        self._client_id = client_id if client_id is not None else env_id
        self._token = token if token is not None else env_token
        self.work_root = work_root or getattr(broker.policy, "work_root", None)
        self.authenticated = False
        self.identity_client = ""
        self.identity_principal = ""
        self.bound_project_id: Optional[str] = None
        self.session_id: Optional[str] = None
        self._broker_client = None

    def _redact_text(self, text: str) -> str:
        out = redact_text(text or "")
        if self._token:
            out = out.replace(self._token, "[REDACTED]")
        return out

    def _write(self, message: dict[str, Any]) -> None:
        safe = redact_value(message)
        line = json.dumps(safe, ensure_ascii=False)
        if len(line) > MAX_OUTPUT_CHARS:
            line = json.dumps(
                {
                    "jsonrpc": "2.0",
                    "id": message.get("id"),
                    "error": {"code": -32000, "message": "MCP output exceeded size limit"},
                }
            )
        self.outfile.write(line + "\n")
        self.outfile.flush()

    def _result(self, id_: Any, result: Any) -> None:
        self._write({"jsonrpc": "2.0", "id": id_, "result": result})

    def _error(self, id_: Any, code: int, message: str) -> None:
        self._write({"jsonrpc": "2.0", "id": id_, "error": {"code": code, "message": self._redact_text(message)}})

    def _require_auth(self, id_: Any) -> bool:
        if not self.authenticated or not self.session_id:
            self._error(id_, -32001, "MCP client authentication required")
            return False
        session = self.broker._load_session(self.session_id)  # noqa: SLF001
        if session is None:
            self.authenticated = False
            self._error(id_, -32001, "MCP Broker session is invalid or revoked")
            return False
        return True

    def _bind_session(self) -> None:
        client = self.broker.create_client(
            principal=self.identity_principal,
            client=self.identity_client,
            max_level="L0",
        )
        self._broker_client = client
        self.session_id = client.session_id
        current = self.broker.current_project_id()
        self.bound_project_id = current

    def close(self) -> None:
        if self.session_id:
            try:
                self.broker.revoke_session(self.session_id)
            except Exception:
                pass
        self.authenticated = False
        self.session_id = None
        self._broker_client = None

    def handle_message(self, msg: dict[str, Any]) -> None:
        method = msg.get("method")
        id_ = msg.get("id")
        params = msg.get("params") or {}

        if method == "initialize":
            if isinstance(params, dict) and _AUTHORITY_KEYS.intersection(params.keys()):
                self._error(id_, -32001, "MCP metadata cannot grant authority")
                return
            meta = params.get("_meta") if isinstance(params, dict) else None
            if isinstance(meta, dict) and _AUTHORITY_KEYS.intersection(meta.keys()):
                self._error(id_, -32001, "MCP metadata cannot grant authority")
                return
            claimed_principal = None
            claimed_client = None
            if isinstance(params, dict):
                client_info = params.get("clientInfo") or {}
                if isinstance(client_info, dict):
                    # clientInfo.name is diagnostic only and is not trusted as principal.
                    claimed_client = None
                    claimed_principal = None
            auth = authenticate(
                self.work_root,
                client_id=self._client_id,
                token=self._token,
                claimed_principal=claimed_principal,
                claimed_client=claimed_client,
            )
            if not auth.ok:
                self.close()
                self._error(id_, -32001, f"MCP client authentication failed: {auth.reason}")
                return
            self.identity_client = auth.client_id
            self.identity_principal = auth.principal
            self._bind_session()
            if auth.project_id:
                current = self.broker.current_project_id()
                if current and str(auth.project_id) != str(current):
                    self.close()
                    self._error(id_, -32001, "MCP project scope rejected")
                    return
                self.bound_project_id = str(auth.project_id)
            self.authenticated = True
            self._result(
                id_,
                {
                    "protocolVersion": PROTOCOL_VERSION,
                    "capabilities": {"tools": {"listChanged": False}},
                    "serverInfo": SERVER_INFO,
                },
            )
            return

        if method == "notifications/initialized":
            return

        if method == "ping":
            if not self._require_auth(id_):
                return
            self._result(id_, {})
            return

        if method == "tools/list":
            if not self._require_auth(id_):
                return
            tools = [tool for tool in self.broker.list_tools() if tool.get("name") in MCP_READ_TOOLS]
            self._result(id_, {"tools": tools})
            return

        if method == "tools/call":
            if not self._require_auth(id_):
                return
            name = params.get("name")
            arguments = params.get("arguments") or {}
            meta = params.get("_meta") or {}
            if not name:
                self._error(id_, -32602, "missing tool name")
                return
            if isinstance(meta, dict) and _AUTHORITY_KEYS.intersection(meta.keys()):
                self._error(id_, -32001, "MCP metadata cannot grant authority")
                return
            if str(name) not in MCP_READ_TOOLS:
                self._error(id_, -32001, "MCP tool is not authorized")
                return
            project_id = None
            if isinstance(meta, dict):
                project_id = meta.get("project_id")
            current = self.broker.current_project_id()
            bound = self.bound_project_id or current
            if project_id and bound and str(project_id) != str(bound):
                self._error(id_, -32001, "MCP project scope rejected")
                return
            if project_id and current and str(project_id) != str(current):
                self._error(id_, -32001, "MCP project scope rejected")
                return
            ctx = CallContext(
                principal=self.identity_principal,
                max_level="L0",
                project_id=project_id or bound or current,
                client=self.identity_client,
                session_id=self.session_id,
            )
            result = self.broker.invoke(str(name), arguments, ctx=ctx)
            payload = redact_value(result.to_dict())
            text = self._redact_text(json.dumps(payload, ensure_ascii=False))
            if len(text) > MAX_OUTPUT_CHARS:
                text = text[:MAX_OUTPUT_CHARS]
            self._result(
                id_,
                {
                    "content": [{"type": "text", "text": text}],
                    "structuredContent": payload,
                    "isError": not result.ok,
                },
            )
            return

        if id_ is not None:
            self._error(id_, -32601, f"method not found: {method}")

    def serve_forever(self) -> None:
        try:
            for line in self.infile:
                line = line.strip()
                if not line:
                    continue
                try:
                    msg = json.loads(line)
                except json.JSONDecodeError:
                    self._write(
                        {
                            "jsonrpc": "2.0",
                            "id": None,
                            "error": {"code": -32700, "message": "parse error"},
                        }
                    )
                    continue
                if isinstance(msg, dict):
                    self.handle_message(msg)
        finally:
            self.close()


def serve_stdio(broker: DeviceBroker) -> None:
    McpStdioServer(broker).serve_forever()
