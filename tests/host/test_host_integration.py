"""Desktop discovery, allowlisted launch denial, and web-search contract."""

from __future__ import annotations

from device_broker.broker import DeviceBroker
from device_broker.policy import BrokerPolicy
from device_broker.types import CallContext
from master.contracts import IntentKind
from master.model_gateway import deterministic_intent


def test_desktop_and_search_intents():
    assert deterministic_intent("what desktop session is this").kind == IntentKind.DESKTOP_STATUS
    assert deterministic_intent("search the web for Zephyr RTOS GPIO").kind == IntentKind.WEB_SEARCH
    assert deterministic_intent("open the file manager").kind == IntentKind.LAUNCH_APPLICATION


def test_agent_cannot_launch_application(tmp_path):
    work = tmp_path / "PyraWork"
    work.mkdir()
    broker = DeviceBroker(BrokerPolicy(work_root=work))
    called = {"n": 0}

    def boom(**kwargs):
        called["n"] += 1
        return {"running": True}

    broker._program_runner = None
    # Replace handler path by invoking the real tool as an agent principal.
    result = broker.invoke(
        "launch_application",
        {"application": "terminal"},
        ctx=CallContext(principal="agent:research", max_level="L1", client="agent_runtime"),
    )
    assert result.status in ("denied", "failed")
    assert "PERMISSION_DENIED" in (result.error or "") or result.status == "denied"
    broker.close()


def test_unknown_app_does_not_shell_out(tmp_path, monkeypatch):
    work = tmp_path / "PyraWork"
    work.mkdir()
    broker = DeviceBroker(BrokerPolicy(work_root=work))
    monkeypatch.setenv("WAYLAND_DISPLAY", "wayland-0")
    monkeypatch.setenv("XDG_RUNTIME_DIR", "/tmp")
    monkeypatch.setenv("XDG_SESSION_TYPE", "wayland")
    result = broker.invoke(
        "launch_application",
        {"application": "rm -rf /"},
        ctx=CallContext(principal="master", max_level="L1"),
    )
    assert not result.ok
    assert "APPLICATION_NOT_FOUND" in (result.error or "")
    broker.close()


def test_web_search_rejects_empty(tmp_path):
    work = tmp_path / "PyraWork"
    work.mkdir()
    broker = DeviceBroker(BrokerPolicy(work_root=work))
    result = broker.invoke(
        "web_search",
        {"query": ""},
        ctx=CallContext(principal="master", max_level="L0"),
    )
    assert not result.ok
    broker.close()
