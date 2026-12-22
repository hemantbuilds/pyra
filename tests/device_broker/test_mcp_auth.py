"""Authenticated local stdio MCP tests (proposed MCP-012/013; SEC-MCP-01 preserved)."""

from __future__ import annotations

import json
from io import StringIO

import pytest

from device_broker.broker import DeviceBroker
from device_broker.mcp.auth import authenticate, provision_client, revoke_client
from device_broker.mcp.server import MCP_READ_TOOLS, McpStdioServer
from device_broker.policy import BrokerPolicy
from project_os import ProjectOS

CLIENT_ID = "cursor-pyra"
TOKEN = "mcp-secret-token-value"
PRINCIPAL = "mcp_cursor"


@pytest.fixture
def pos(tmp_path):
    work = tmp_path / "PyraWork"
    work.mkdir()
    (work / "global").mkdir()
    (work / "projects").mkdir()
    return ProjectOS(work)


@pytest.fixture
def broker(pos):
    return DeviceBroker(BrokerPolicy(work_root=pos.work_root), project_resolver=pos.active_project)


def _server(broker, pos, *, client_id=CLIENT_ID, token=TOKEN):
    return McpStdioServer(
        broker,
        infile=StringIO(),
        outfile=StringIO(),
        client_id=client_id,
        token=token,
        work_root=pos.work_root,
    )


def _init(server):
    server.handle_message({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}})
    return json.loads(server.outfile.getvalue().strip().splitlines()[-1])


def _call(server, name, meta=None):
    server.handle_message(
        {
            "jsonrpc": "2.0",
            "id": 9,
            "method": "tools/call",
            "params": {"name": name, "arguments": {}, "_meta": meta or {}},
        }
    )
    return json.loads(server.outfile.getvalue().strip().splitlines()[-1])


def test_valid_client_authentication_binds_l0_session(broker, pos):
    proj = pos.create("Alpha", make_active=True)
    provision_client(pos.work_root, client_id=CLIENT_ID, principal=PRINCIPAL, token=TOKEN, project_id=proj["id"])
    server = _server(broker, pos)
    msg = _init(server)
    assert "result" in msg
    assert server.authenticated is True
    session = broker._load_session(server.session_id)  # noqa: SLF001
    assert session is not None
    assert session.principal == PRINCIPAL
    assert session.client_name == CLIENT_ID
    assert session.max_level.label() == "L0"
    call = _call(server, "get_system_info")
    assert call["result"]["isError"] is False
    server.close()
    pos.close()


def test_invalid_unknown_and_expired_credentials_fail_closed(broker, pos):
    pos.create("Alpha", make_active=True)
    provision_client(pos.work_root, client_id=CLIENT_ID, principal=PRINCIPAL, token=TOKEN)
    bad = _server(broker, pos, token="wrong-token")
    bad_msg = _init(bad)
    unknown = _server(broker, pos, client_id="unknown-client")
    unknown_msg = _init(unknown)
    provision_client(
        pos.work_root,
        client_id="expired-client",
        principal=PRINCIPAL,
        token=TOKEN,
        ttl_s=-1,
    )
    expired = _server(broker, pos, client_id="expired-client")
    expired_msg = _init(expired)
    assert "error" in bad_msg
    assert "error" in unknown_msg
    assert "error" in expired_msg
    assert TOKEN not in json.dumps(bad_msg)
    pos.close()


def test_principal_client_mismatch_and_metadata_escalation_denied(broker, pos):
    pos.create("Alpha", make_active=True)
    provision_client(pos.work_root, client_id=CLIENT_ID, principal=PRINCIPAL, token=TOKEN)
    mismatch = authenticate(
        pos.work_root,
        client_id=CLIENT_ID,
        token=TOKEN,
        claimed_principal="engineering_os",
        claimed_client=CLIENT_ID,
    )
    assert mismatch.ok is False
    server = _server(broker, pos)
    _init(server)
    forged = _call(server, "get_system_info", {"principal": "engineering_os", "max_level": "L3"})
    assert "error" in forged
    assert "authority" in forged["error"]["message"]
    server.close()
    pos.close()


def test_cross_project_and_unauthorized_tools_denied(broker, pos):
    alpha = pos.create("Alpha", make_active=True)
    beta = pos.create("Beta", make_active=False)
    provision_client(pos.work_root, client_id=CLIENT_ID, principal=PRINCIPAL, token=TOKEN, project_id=alpha["id"])
    server = _server(broker, pos)
    _init(server)
    server.handle_message({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
    listed = json.loads(server.outfile.getvalue().strip().splitlines()[-1])
    names = {tool["name"] for tool in listed["result"]["tools"]}
    assert names <= MCP_READ_TOOLS
    assert "run_allowed_command" not in names
    assert "program_firmware" not in names
    denied_tool = _call(server, "run_allowed_command")
    denied_l3 = _call(server, "program_firmware")
    cross = _call(server, "get_system_info", {"project_id": beta["id"]})
    assert "error" in denied_tool
    assert "error" in denied_l3
    assert "error" in cross
    server.close()
    pos.close()


def test_session_invalidation_and_revoked_client(broker, pos):
    pos.create("Alpha", make_active=True)
    provision_client(pos.work_root, client_id=CLIENT_ID, principal=PRINCIPAL, token=TOKEN)
    server = _server(broker, pos)
    _init(server)
    sid = server.session_id
    server.close()
    assert broker._load_session(sid) is None  # noqa: SLF001
    after = _call(server, "get_system_info")
    assert "error" in after
    revoke_client(pos.work_root, CLIENT_ID)
    again = _server(broker, pos)
    revoked = _init(again)
    assert "error" in revoked
    pos.close()


def test_unauthenticated_tools_are_rejected(broker, pos):
    pos.create("Alpha", make_active=True)
    server = _server(broker, pos, client_id=None, token=None)
    server.handle_message({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
    msg = json.loads(server.outfile.getvalue().strip().splitlines()[-1])
    assert "error" in msg
    pos.close()
