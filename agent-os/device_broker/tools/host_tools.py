"""Host desktop discovery, allowlisted app launch, and web search (no shell)."""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import TYPE_CHECKING, Any

from ..permissions import PermissionLevel
from .registry import ToolRegistry, ToolSpec

if TYPE_CHECKING:
    from ..broker import DeviceBroker

# Names the user may request → executable basename. No arbitrary paths.
APP_ALLOWLIST: dict[str, str] = {
    "terminal": "lxterminal",
    "lxterminal": "lxterminal",
    "file_manager": "pcmanfm",
    "pcmanfm": "pcmanfm",
    "files": "pcmanfm",
    "text_editor": "mousepad",
    "mousepad": "mousepad",
    "editor": "mousepad",
    "firefox": "firefox",
    "browser": "firefox",
    "chromium": "chromium",
}


def register(reg: ToolRegistry, broker: "DeviceBroker") -> None:
    reg.register(ToolSpec(
        name="desktop_session_info",
        description="Report the active graphical session and what PYRA can actually use (Level 0).",
        level=PermissionLevel.L0,
        category="desktop",
        handler=lambda **kw: desktop_session_info(**kw),
        input_schema={"type": "object", "properties": {}},
    ))
    reg.register(ToolSpec(
        name="launch_application",
        description=(
            "Launch an allowlisted desktop application in the current user session (Level 1). "
            "Not available to specialist agents."
        ),
        level=PermissionLevel.L1,
        category="desktop",
        handler=lambda **kw: launch_application(broker, **kw),
        input_schema={
            "type": "object",
            "properties": {"application": {"type": "string"}},
            "required": ["application"],
        },
    ))
    reg.register(ToolSpec(
        name="web_search",
        description="Run an external web search and return titles, URLs, and snippets (Level 0).",
        level=PermissionLevel.L0,
        category="search",
        handler=lambda **kw: web_search(**kw),
        input_schema={
            "type": "object",
            "properties": {
                "query": {"type": "string"},
                "max_results": {"type": "integer"},
            },
            "required": ["query"],
        },
    ))


def _runtime_dir() -> Path | None:
    raw = os.environ.get("XDG_RUNTIME_DIR") or f"/run/user/{os.getuid()}"
    path = Path(raw)
    return path if path.is_dir() else None


def desktop_session_info(**_: Any) -> dict[str, Any]:
    runtime = _runtime_dir()
    wayland_name = os.environ.get("WAYLAND_DISPLAY") or ""
    display = os.environ.get("DISPLAY") or ""
    session_type = (os.environ.get("XDG_SESSION_TYPE") or "").lower()
    wayland_sock = None
    if runtime and wayland_name:
        candidate = runtime / wayland_name
        if candidate.exists():
            wayland_sock = str(candidate)
    compositor = None
    try:
        out = subprocess.run(
            ["ps", "-u", str(os.getuid()), "-o", "comm="],
            capture_output=True,
            text=True,
            timeout=3,
            check=False,
        )
        names = {line.strip() for line in out.stdout.splitlines()}
        for cand in ("labwc", "wayfire", "sway", "gnome-shell", "kwin_wayland"):
            if cand in names:
                compositor = cand
                break
    except Exception as exc:  # noqa: BLE001
        compositor = None
        session_error = f"{type(exc).__name__}: {exc}"
    else:
        session_error = None

    accessible = bool(wayland_sock) or (session_type == "x11" and bool(display))
    if not accessible:
        reason = (
            "Desktop session socket is not visible to this process. "
            "WAYLAND_DISPLAY/XDG_RUNTIME_DIR may be unset because PYRA was "
            "started outside the logged-in graphical session."
        )
        code = "DESKTOP_SESSION_UNAVAILABLE"
    else:
        reason = None
        code = None

    available = sorted({exe for exe in APP_ALLOWLIST.values() if shutil.which(exe)})
    return {
        "session_type": session_type or ("wayland" if wayland_sock else "unknown"),
        "user": os.environ.get("USER") or str(os.getuid()),
        "wayland_display": wayland_name or None,
        "wayland_socket": wayland_sock,
        "display": display or None,
        "xdg_runtime_dir": str(runtime) if runtime else None,
        "compositor": compositor,
        "desktop_accessible": accessible,
        "input_synthesis": "unsupported_on_wayland" if (wayland_sock or session_type == "wayland") else "unknown",
        "screen_capture": "not_available_without_portal",
        "launchable_applications": available,
        "failure_code": code,
        "explanation": reason,
        "diagnostic": session_error,
    }


def launch_application(broker: "DeviceBroker", *, application: str, **_: Any) -> dict[str, Any]:
    principal = getattr(broker, "_call_principal", "") or ""
    if str(principal).startswith("agent:"):
        raise PermissionError(
            "PERMISSION_DENIED: specialist agents cannot launch desktop applications"
        )
    key = (application or "").strip().lower()
    if key not in APP_ALLOWLIST:
        raise FileNotFoundError(
            f"APPLICATION_NOT_FOUND: {application!r} is not on the allowlist "
            f"({', '.join(sorted(set(APP_ALLOWLIST)))})"
        )
    exe_name = APP_ALLOWLIST[key]
    exe = shutil.which(exe_name)
    if not exe:
        raise FileNotFoundError(f"APPLICATION_NOT_FOUND: {exe_name} is not installed")

    info = desktop_session_info()
    if not info.get("desktop_accessible"):
        raise PermissionError(
            "DESKTOP_SESSION_UNAVAILABLE: " + (info.get("explanation") or "no desktop session")
        )

    env = os.environ.copy()
    proc = subprocess.Popen(
        [exe],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.PIPE,
        start_new_session=True,
        env=env,
    )
    time.sleep(0.6)
    alive = proc.poll() is None
    if not alive:
        err = ""
        try:
            err = (proc.stderr.read() if proc.stderr else b"").decode("utf-8", "replace")[:300]
        except Exception:
            err = ""
        raise RuntimeError(
            f"APPLICATION_LAUNCH_FAILED: {exe_name} exited immediately "
            f"(code {proc.returncode}). {err}".strip()
        )
    wayland_inherited = False
    try:
        raw = Path(f"/proc/{proc.pid}/environ").read_bytes().split(b"\0")
        wayland_inherited = any(item.startswith(b"WAYLAND_DISPLAY=") and len(item) > len(b"WAYLAND_DISPLAY=") for item in raw)
    except OSError:
        wayland_inherited = False
    return {
        "application": key,
        "executable": exe,
        "pid": proc.pid,
        "running": True,
        "session_type": info.get("session_type"),
        "compositor": info.get("compositor"),
        "wayland_inherited": wayland_inherited,
        "window_verified": False,
        "note": (
            "Process is alive and inherited WAYLAND_DISPLAY."
            if wayland_inherited
            else "Process is alive but did not inherit WAYLAND_DISPLAY; a window may not appear."
        ),
    }


def web_search(*, query: str, max_results: int = 5, **_: Any) -> dict[str, Any]:
    q = (query or "").strip()
    if not q or len(q) > 300:
        raise ValueError("query must be 1–300 characters")
    limit = max(1, min(int(max_results or 5), 8))
    url = "https://api.duckduckgo.com/?" + urllib.parse.urlencode({
        "q": q,
        "format": "json",
        "no_html": "1",
        "skip_disambig": "1",
    })
    req = urllib.request.Request(url, headers={"User-Agent": "PYRA/1.0 (local)"})
    payload: dict[str, Any] = {}
    ddg_error = None
    try:
        with urllib.request.urlopen(req, timeout=12) as resp:
            raw = resp.read().decode("utf-8", "replace").strip()
            if raw:
                payload = json.loads(raw)
    except urllib.error.URLError as exc:
        payload = {}
        ddg_error = f"{type(exc).__name__}: {exc}"
    except (TimeoutError, json.JSONDecodeError):
        payload = {}
    else:
        ddg_error = None

    results: list[dict[str, str]] = []

    def _add(title: str, href: str, snippet: str) -> None:
        if href and title and len(results) < limit:
            results.append({"title": title.strip(), "url": href.strip(), "snippet": snippet.strip()})

    abstract = (payload.get("AbstractText") or "").strip()
    abstract_url = (payload.get("AbstractURL") or "").strip()
    heading = (payload.get("Heading") or q).strip()
    if abstract and abstract_url:
        _add(heading, abstract_url, abstract)

    def _walk(node: Any) -> None:
        if isinstance(node, dict):
            if node.get("FirstURL") and node.get("Text"):
                text = str(node["Text"])
                title, _, snippet = text.partition(" - ")
                _add(title or text, str(node["FirstURL"]), snippet or text)
            for child in node.get("Topics") or []:
                _walk(child)
        elif isinstance(node, list):
            for item in node:
                _walk(item)

    _walk(payload.get("RelatedTopics") or [])
    provider = "duckduckgo_instant"
    if not results:
        try:
            results = _duckduckgo_html(q, limit)
            provider = "duckduckgo_html"
        except Exception:
            results = []
    if not results:
        try:
            results = _wikipedia_search(q, limit)
            provider = "wikipedia"
        except Exception as exc:  # noqa: BLE001
            raise RuntimeError(
                "SEARCH_PROVIDER_UNAVAILABLE: DuckDuckGo returned nothing usable "
                f"({ddg_error or 'empty'}) and Wikipedia failed ({type(exc).__name__}: {exc})"
            ) from exc
    if not results:
        raise RuntimeError(
            "SEARCH_PROVIDER_UNAVAILABLE: no external search provider returned results "
            f"(DuckDuckGo: {ddg_error or 'empty'}; Wikipedia: no hits)"
        )
    return {
        "provider": provider,
        "query": q,
        "result_count": len(results),
        "results": results,
    }


def _duckduckgo_html(query: str, limit: int) -> list[dict[str, str]]:
    """Real HTML result page. Instant-answer JSON is often empty for newsy queries."""
    url = "https://html.duckduckgo.com/html/?" + urllib.parse.urlencode({"q": query})
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "Mozilla/5.0 (compatible; PYRA/1.0; local research)"},
    )
    with urllib.request.urlopen(req, timeout=12) as resp:
        html = resp.read().decode("utf-8", "replace")
    found: list[dict[str, str]] = []
    for href, raw_title in re.findall(
        r'class="result__a"[^>]*href="([^"]+)"[^>]*>(.*?)</a>',
        html,
        flags=re.S,
    ):
        title = re.sub(r"<[^>]+>", "", raw_title)
        title = re.sub(r"\s+", " ", title).strip()
        target = href
        parsed = urllib.parse.urlparse(href)
        qs = urllib.parse.parse_qs(parsed.query)
        if "uddg" in qs:
            target = urllib.parse.unquote(qs["uddg"][0])
        if title and target.startswith("http") and len(found) < limit:
            found.append({"title": title, "url": target, "snippet": title})
    return found


def _wikipedia_search(query: str, limit: int) -> list[dict[str, str]]:
    """Wikimedia search. Requires a descriptive User-Agent or the API returns 403."""
    url = "https://en.wikipedia.org/w/api.php?" + urllib.parse.urlencode({
        "action": "query",
        "list": "search",
        "srsearch": query,
        "srlimit": str(limit),
        "format": "json",
    })
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "PYRA/1.0 (local research assistant; Raspberry Pi)"},
    )
    with urllib.request.urlopen(req, timeout=12) as resp:
        payload = json.loads(resp.read().decode("utf-8", "replace"))
    found: list[dict[str, str]] = []
    for item in (payload.get("query") or {}).get("search") or []:
        title = str(item.get("title") or "").strip()
        if not title:
            continue
        snippet = re.sub(r"<[^>]+>", "", str(item.get("snippet") or ""))
        snippet = re.sub(r"\s+", " ", snippet).strip()
        href = "https://en.wikipedia.org/wiki/" + urllib.parse.quote(title.replace(" ", "_"))
        found.append({"title": title, "url": href, "snippet": snippet})
    return found
