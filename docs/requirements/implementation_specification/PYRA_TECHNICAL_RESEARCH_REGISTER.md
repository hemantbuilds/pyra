# PYRA — Technical Research Register

| Field | Value |
|---|---|
| Document ID | PYRA-RES |
| Version | 2.0 |
| Access date | 2026-12-13 |
| Rule | Primary sources preferred; host facts measured locally |

---

## Register

| Research ID | Question | Existing decision | Source / URL | Version / date | Finding | Compatibility | License | Recommendation | Confidence | PoC / test |
|---|---|---|---|---|---|---|---|---|---|---|
| RES-KICAD-01 | Can ERC/DRC be automated with machine-readable results? | KiCad Core; native first | https://docs.kicad.org/10.0/en/cli/cli.html | KiCad 10.0 CLI manual (also master 10.99 docs) | `sch erc` / `pcb drc`; `--format json`; `--exit-code-violations` 0 clean / 5 violations; DRC `--schematic-parity` | `kicad-cli` **not on controller PATH** 2026-12-13 | KiCad GPL-3+ | Keep ADR-009; install on worker, not assumed on Pi | High for CLI contract; low for local availability | TC-HW-004 BLOCKED |
| RES-MCP-01 | Can official Python MCP SDK run here? | Evaluate external SDK | https://py.sdk.modelcontextprotocol.io/ ; https://github.com/modelcontextprotocol/python-sdk pyproject | Docs: SDK v2; requires-python >=3.11. PyPI page also listed mcp 2.3.0 with Python >=3.10 — **treat docs+pyproject as authoritative; confirm pin in PoC** | Official client/server; stdio, Streamable HTTP, SSE | Host Python 3.13.5 satisfies >=3.11 | MIT | OV-1 still required before adopt | Medium (version pin conflict PyPI vs pyproject) | OV-1 |
| RES-MCP-02 | What does current PYRA MCP speak? | Custom subset until PoC | `device_broker/mcp/server.py` | protocolVersion `2024-11-05` | initialize, ping, tools/list, tools/call only | Not SDK v2 | n/a | Keep until PoC; do not claim SDK compatibility | High | NEG MCP L3 |
| RES-HOST-01 | What toolchains exist on the controller? | Pi is controller not EDA host | local `command -v`, dpkg | 2026-12-13 | west/kicad-cli/ngspice absent; openocd present; Ollama client 0.40.14 daemon **down** | Live west/KiCad/sim BLOCKED | n/a | Do not claim toolchain readiness | High | TC-FW-WEST, TC-HW-004 |
| RES-PY-01 | Runtime versions | FastAPI platform | venv metadata | 2026-12-13 | Python 3.13.5; FastAPI 0.162.2; pydantic 2.14.3; pydantic-ai-slim 2.66.0; httpx 0.28.1; uvicorn 0.54.0; pytest 8.4.2 | Matches requirements.txt pins loosely | deps OSS | Record in V&V env | High | EV-PYTEST |
| RES-PI-01 | Controller resources | Pi 5 primary host | `/proc/device-tree/model`, `free`, `nproc` | 2026-12-13 | Pi 5 Model B Rev 1.0; 4 CPU; 7.9 GiB RAM; 2 GiB swap unused at sample | OV-6 still unmeasured as a controlled benchmark | n/a | Run TBD-PERF-03; do not invent RAM budget | High for snapshot; low for always-on budget | benchmark |
| RES-N8N-01 | SUL vs AI workflow editing | n8n not brain | https://docs.n8n.io/n8n-community-license/community-license/license-faq | accessed 2026-12-06; reconfirmed policy still cited | End-user or AI-on-behalf workflow building needs commercial license | PYRA agents must not expose workflow editing under SUL | SUL not OSI | ADR-008 | High for 2026-12-06 FAQ text; re-read before deploy | Inspection |
| RES-ISO-01 | 42001/42005 applicability | Support not certify | https://www.iso.org/standard/42001 ; https://www.iso.org/standard/42005 | 42001:2023; 42005:2025 | AIMS + impact assessment guidance | PYRA can store records; cannot certify | Standards copyrighted | No scrape into RAG | High for catalog facts | Inspection |
| RES-AUTH-01 | Does current API fail closed? | Baseline remote auth | `master/api.py` `_check_token` | code 2026-12-13 | Missing Authorization returns without 401 when token set | SEC-010 FAIL | n/a | Fix before non-loopback | High | TC-SEC-010 |
| RES-OLLAMA-01 | Local inference availability | Ollama RETAIN | `ollama --version`; healthz design | client 0.40.14 | Daemon not reachable during audit | Live model classify BLOCKED | MIT Ollama | Start daemon for live demos; tests may mock | High | TC-REC-002 |

---

## Not researched as proof

Marketing pages and community posts were not used as compatibility proof. Cursor metering, WhatsApp pricing, and GWS MCP remain **unverified this revision** beyond prior product citations; OD-CUR-01 stays open. Re-fetch official pages at implementation time.

## Research gaps

| ID | Gap |
|---|---|
| RG-01 | Named PDFs not on disk |
| RG-02 | MCP PyPI vs pyproject Python lower bound discrepancy |
| RG-03 | OV-1/OV-3/OV-4/OV-6 still open |
| RG-04 | No live KiCad/west/ngspice on controller |
