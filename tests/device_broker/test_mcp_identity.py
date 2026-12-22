"""SEC-MCP-01 — MCP metadata cannot grant authority."""

from __future__ import annotations

import json
from io import StringIO

import pytest

from device_broker.broker import DeviceBroker
from device_broker.mcp.auth import provision_client
from device_broker.mcp.server import McpStdioServer
from device_broker.policy import BrokerPolicy
from project_os import ProjectOS

CLIENT_ID = "mcp-test-client"
TOKEN = "mcp-test-token"
PRINCIPAL = "mcp-stdio"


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


def _authed_server(broker, pos):
    provision_client(pos.work_root, client_id=CLIENT_ID, principal=PRINCIPAL, token=TOKEN)
    infile = StringIO()
    outfile = StringIO()
    server = McpStdioServer(
        broker,
        infile=infile,
        outfile=outfile,
        client_id=CLIENT_ID,
        token=TOKEN,
        work_root=pos.work_root,
    )
    server.handle_message({"jsonrpc": "2.0", "id": 0, "method": "initialize", "params": {}})
    return server, outfile


def _call(broker, pos, meta):
    server, outfile = _authed_server(broker, pos)
    server.handle_message({
        "jsonrpc": "2.0",
        "id": 1,
        "method": "tools/call",
        "params": {"name": "get_system_info", "arguments": {}, "_meta": meta},
    })
    return json.loads(outfile.getvalue().strip().splitlines()[-1])


def test_mcp_valid_call_without_authority_metadata(broker, pos):
    pos.create("Alpha", make_active=True)
    msg = _call(broker, pos, {})
    assert "result" in msg
    assert msg["result"]["isError"] is False


def test_mcp_forged_principal_rejected(broker, pos):
    pos.create("Alpha", make_active=True)
    msg = _call(broker, pos, {"principal": "engineering_os"})
    assert "error" in msg
    assert "authority" in msg["error"]["message"]


def test_mcp_forged_max_level_rejected(broker, pos):
    pos.create("Alpha", make_active=True)
    msg = _call(broker, pos, {"max_level": "L3"})
    assert "error" in msg


def test_mcp_trusted_client_claim_rejected(broker, pos):
    pos.create("Alpha", make_active=True)
    msg = _call(broker, pos, {"trusted_client": True, "client": "engineering_os"})
    assert "error" in msg


def test_mcp_cannot_invoke_l2_via_metadata(broker, pos):
    pos.create("Alpha", make_active=True)
    server, outfile = _authed_server(broker, pos)
    server.handle_message({
        "jsonrpc": "2.0",
        "id": 2,
        "method": "tools/call",
        "params": {
            "name": "west_build",
            "arguments": {"board": "x", "source_dir": "."},
            "_meta": {},
        },
    })
    msg = json.loads(outfile.getvalue().strip().splitlines()[-1])
    assert "error" in msg
    assert "not authorized" in msg["error"]["message"]
