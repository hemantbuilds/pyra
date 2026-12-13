# PYRA runtime integration diagnostic

**Date:** 2026-11-22  
**Host:** Raspberry Pi 5, user `hem`, Wayland/`labwc`  
**Verdict:** the four reported failures had concrete causes. Master+Dot, desktop discovery, allowlisted application launch, and external search now work through Device Broker, with the limitations below.

## Original symptoms

1. PYRA could not start or reach Dot.
2. PYRA could not access the desktop display.
3. PYRA could not launch applications.
4. PYRA could not perform web searches.

## Runtime state before the fix

| Check | Observation |
|---|---|
| Desktop | `labwc` running as `hem`. `XDG_SESSION_TYPE=wayland`, `WAYLAND_DISPLAY=wayland-0`, socket `/run/user/1000/wayland-0` |
| Master / Dot | Nothing listening on `127.0.0.1:8765` |
| Ollama | `ollama serve` present; Master health later reported `ollama: up` |
| Dot architecture | Not a separate process. `DotGateway` is inside Master (`/dot/v1/interact`) |
| Start command Mark prints | `./scripts/pyra-master.sh start` — **the script did not exist** |
| Host tools | `desktop_session_info`, `launch_application`, `web_search` were already registered, but launch/search utterances crashed on missing parsers |

## Root causes

1. **Dot.** Mark's plugin talks to `http://127.0.0.1:8765/dot/v1/interact`. Master was not running, and the only documented start command was a missing script. Dot is in-process; there is nothing else to start.
2. **Display.** Tools only see the desktop if Master inherits `WAYLAND_DISPLAY` and `XDG_RUNTIME_DIR`. A process started outside the graphical session cannot open the compositor socket. Keyboard/mouse synthesis is not available on this Wayland session.
3. **Application launch.** Intent routing called `_extract_app_name`, which was not defined, so every launch request failed before the Broker tool ran. `lxterminal` also exits immediately on this host (parent returns 0, no `lxterminal` process remains). `mousepad` stays up and inherits the Wayland socket.
4. **Web search.** Same missing-parser failure (`_extract_search_query`). After that was fixed, DuckDuckGo's instant API returned an empty body and the HTML endpoint returned an anomaly/bot page. Wikipedia's API returns real results when given a proper User-Agent.

## Changes

| File | Change |
|---|---|
| `scripts/pyra-master.sh` | Start/stop/status for Master+Dot, health wait, desktop-env warning, port cleanup |
| `agent-os/master/api.py` | `GET /dot/v1/health` |
| `agent-os/master/broker_handlers.py` | App name and search-query parsers |
| `agent-os/device_broker/tools/host_tools.py` | Wayland inheritance check, DDG failure fallback to Wikipedia |
| `agent-os/device_broker/broker.py` | Clear speech for desktop, launch, and search results |
| `Mark-LIII/plugins/pyra_dot.py` | Plugin description routes desktop, launch, and search through Dot |
| `tests/host/test_host_integration.py` | Intent, allowlist, and agent-denial tests |

## Security

- Launch is L1, allowlisted executables only (`lxterminal`, `pcmanfm`, `mousepad`, `firefox`, `chromium`). No shell.
- Principals starting with `agent:` are denied. Live check: `agent:research` → `PERMISSION_DENIED`, tool not executed as a successful launch.
- Research may call `web_search` (L0). It cannot launch applications.
- L2/L3 session and approval rules were not relaxed. Full suite: **256 passed**.

## Live results on this Pi

| Test | Result |
|---|---|
| `./scripts/pyra-master.sh start` | Ready at `http://127.0.0.1:8765`, pid recorded, Wayland env inherited |
| `GET /healthz` and `GET /dot/v1/health` | Both `status: ok` |
| `POST /dot/v1/interact` “what desktop session is this” | `wayland` via `labwc`, socket `/run/user/1000/wayland-0`, user `hem` |
| “open the text editor” | `mousepad` pid alive, `wayland_inherited: true`. Process then stopped. Window pixels were not captured |
| “open the terminal” | `lxterminal` exits immediately (code 0). Reported as launch failure, not success |
| “search the web for Zephyr RTOS” | 5 Wikipedia results. First URL: `https://en.wikipedia.org/wiki/Zephyr_(operating_system)` |
| Agent launch | Denied |
| Restart | `stop` then `start` came back healthy |
| Regression | 256 passed |

## Capability matrix

| Capability | Before | After | Evidence |
|---|---|---|---|
| Master startup | FAIL | PASS | `pyra-master.sh start`, `/healthz` |
| Dot integration | FAIL | PASS | `/dot/v1/health` and `/dot/v1/interact` |
| Mark LIII connection | PARTIAL | PARTIAL | Plugin targets the tested endpoint. Voice session was not driven in this run |
| Display discovery | FAIL | PASS | Live Broker result matches `labwc` and `wayland-0` |
| Desktop interaction | NOT IMPLEMENTED | PARTIAL | Session is visible. Input synthesis stays unsupported on Wayland |
| Application launching | FAIL | PARTIAL | `mousepad` launched in the Wayland session. `lxterminal` does not stay up. Window not screenshot-verified |
| Web search | FAIL | PARTIAL | Real Wikipedia results. DuckDuckGo is blocked/empty from this host |
| Agent tool access | PARTIAL | PASS | Research may search. Agents cannot launch apps |
| Broker security | PASS | PASS | Agent denial plus existing L2/L3 suite |
| Service restart | NOT TESTED | PASS | stop/start cycle |

## Remaining limitations

- Dot is not a separate service. If Master is down, Dot is down.
- Start Master from a desktop terminal. SSH without `WAYLAND_DISPLAY` and `XDG_RUNTIME_DIR` cannot launch GUI apps.
- No synthetic keyboard, mouse, or screen capture on this Wayland session.
- Web search is Wikipedia when DuckDuckGo refuses the client. It is not a general page-ranking engine.
- Mark's own `open_app` / `web_search` actions are separate from this Broker path. Ask through Dot/PYRA for the repaired tools.

## Commands

Start (from the graphical session):

```bash
cd ~/pyra && ./scripts/pyra-master.sh start
```

Health:

```bash
./scripts/pyra-master.sh status
curl -s http://127.0.0.1:8765/healthz
curl -s http://127.0.0.1:8765/dot/v1/health
```

Stop:

```bash
./scripts/pyra-master.sh stop
```

Say to Mark, once Master is up:

- “What desktop session is this?”
- “Open the text editor.”
- “Search the web for Zephyr RTOS.”

Mark must route those through the `pyra_dot` plugin. Restart Mark after the plugin description change so it reloads.
