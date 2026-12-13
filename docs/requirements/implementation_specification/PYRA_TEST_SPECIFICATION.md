# PYRA — Test Specification

| Field | Value |
|---|---|
| Document ID | PYRA-TS |
| Version | 1.0 |
| Date | 2026-12-13 |
| Execution this revision | Full regression only (256 passed). Named TCs below that were not individually re-run are **mapped**, not newly executed, except suite-level EV-PYTEST-20261213. |

Pass/fail is objective. Cleanup: tests use tmp_path; do not touch production `~/PyraWork` unless a test documents it.

Common env: `/home/hem/pyra`, venv `agent-os/.venv`, `PYDANTIC_AI_NO_BANNER=1`.

---

## Suite evidence

| Item | Value |
|---|---|
| Command | `PYDANTIC_AI_NO_BANNER=1 /home/hem/pyra/agent-os/.venv/bin/python -m pytest /home/hem/pyra/tests -q` |
| Date | 2026-12-13 |
| Result | 256 passed, 0 failed, 19.36s |
| Evidence ID | EV-PYTEST-20261213 |

---

## Priority negative / integrity cases

### TC-SEC-001 — Deny-path regression remains green

- Requirements: PYRA-NFR-SEC-001
- Procedure: run full suite
- Expected: 0 failures
- Result 2026-12-13: PASS
- Evidence: EV-PYTEST-20261213

### TC-SEC-010 — Fail-closed API auth

- Requirements: PYRA-NFR-SEC-010
- Preconditions: PYRA_TOKEN set
- Procedure: GET `/v1/projects` with no Authorization
- Expected: HTTP 401
- AS-IS expected actual: **200/handler success** → **FAIL** (code inspection; dedicated test missing)
- Cleanup: n/a

### TC-DEV-027 — HTTP Broker principal binding

- Requirements: PYRA-FR-DEV-027
- Procedure: POST `/broker/v1/call` with `principal=engineering_os`, `max_level=L3`, tool `program_firmware` without session
- Expected: denied + audit; no L3 grant from body fields
- AS-IS: L3 likely denied due to missing session, but principal/max_level still caller-controlled for L1 — requirement as written **FAIL** on inspection
- Hardware: n/a

### TC-AGT-008 — Agent cannot escalate

- Requirements: PYRA-FR-AGT-008
- Mapped tests: `tests/agent_runtime` L1 cap
- Expected: effective max L1
- Suite: PASS 2026-12-13

### TC-DEV-002 — No Broker bypass / no self-escalation

- Requirements: PYRA-FR-DEV-002
- Mapped: `tests/device_broker/test_phase61_auth.py`
- Suite: PASS

### TC-DEV-008 — L0–L3 enforced

- Requirements: PYRA-FR-DEV-008
- Mapped: device_broker + phase6_security
- Suite: PASS

### TC-DEV-009 — L3 single-use bound approval

- Requirements: PYRA-FR-DEV-009, PYRA-FR-SM-002
- Mapped: `tests/phase7/test_l3_approval.py`
- Expected: missing/mismatch/reuse/expiry deny; consume once
- Suite: PASS
- Restart durability: NOT_VERIFIED
- Physical program: BLOCKED / NOT_VALIDATED

### TC-DEV-015 / TC-BLD-001 — Separate outcomes

- Requirements: PYRA-FR-DEV-015, PYRA-FR-BLD-001
- Mapped: phase7 workflow tests; Eng OS states
- Expected: build ≠ program ≠ verified
- Suite: PASS

### TC-PLT-004 — Host effects via Broker

- Requirements: PYRA-FR-PLT-004
- Mapped: research tool-calling cannot bypass; Broker mediation
- Status: INCONCLUSIVE for multi-FE/MCP/worker (not built)

### TC-SM-001 — Distinct state fields

- Requirements: PYRA-FR-SM-001
- Procedure: inspect APIs/schema for separate task vs execution vs approval vs verification
- Expected: distinct fields
- Result: NOT_VERIFIED / schema not unified (CONFLICT-STATE-01)

### TC-SEC-011 — Approval durability / replay after restart

- Requirements: PYRA-NFR-SEC-011
- Procedure: mint, consume, restart Broker, reuse token; also restart with unused token
- Expected: used remains unusable; unused unexpired still valid
- Result: NOT_VERIFIED; AS-IS store is memory — unused tokens lost (fails target)

### TC-MCP-011 — MCP L2/L3 without session

- Requirements: PYRA-FR-MCP-011, PYRA-FR-DEV-003
- Procedure: MCP tools/call west_build
- Expected: deny
- AS-IS: session omitted → deny (safe). AuthN of MCP client incomplete.
- Status: INCONCLUSIVE

### TC-RAG-003 — Cross-project retrieval isolation

- Requirements: PYRA-FR-RAG-003
- Status: NOT_VERIFIED (Knowledge OS absent)
- Related existing: research_agent `test_project_isolation_no_cross_assign` is agent context isolation, not RAG

### TC-TST-001 — PASS requires evidence

- Requirements: PYRA-FR-TST-001, PYRA-FR-PLT-003
- Status: INCONCLUSIVE — contracts exist; platform-wide API validator not proven

### TC-PERF-001 — Controller API benchmark

- Requirements: PYRA-NFR-PERF-001
- Procedure: 200 samples GET `/healthz` and `/v1/projects` on Pi; record p50/p95/p99, load, Ollama up/down
- Expected: report only; no numeric gate until TBD-PERF-01 closed
- Result: NOT_VERIFIED (not run)

### TC-HW-004 — KiCad ERC/DRC

- Requirements: PYRA-FR-HW-004
- Env: kicad-cli — **not on PATH**
- Result: BLOCKED

### TC-FW-WEST — Live west build

- Requirements: PYRA-FR-FW / BLD live toolchain
- Env: `west` not on PATH
- Result: BLOCKED

### TC-L3-HV — Physical program/verify

- Result: BLOCKED — not authorized; backends fail-closed

### TC-AUD-RESTART — Audit survives Master restart

- Procedure: invoke L0 tool, restart Master, read `broker_audit.db`
- Expected: prior rows present
- Result: NOT_VERIFIED this exercise (design: SQLite file). Sessions will not survive.

---

## Mapping rule for remaining MUST IDs

Each RTM MUST `test_id` `TC-<FAMILY>-<NNN>` is the planned case:

| Family | Default procedure | Default env | Status if unimplemented |
|---|---|---|---|
| PLT/MAS/FE | API + workflow tests | local Master | INCONCLUSIVE if only partial |
| AGT | Runtime contract tests | pytest | as RTM |
| ENG | Phase 7 workflow | pytest tmp work root | INCONCLUSIVE/PLANNED |
| HW/SIM | kicad-cli / ngspice golden files | worker | BLOCKED until tools exist |
| FW | git + build evidence | toolchain host | BLOCKED live west |
| DEV/SEC | deny-path | pytest | see above |
| DST | worker register/job | two hosts | NOT_VERIFIED |
| RAG/MCP/AUT/COM/GWS/COD | subsystem tests | after implementation | NOT_VERIFIED |
| GOV/QUAL | gate records + refuse certified labels | API | NOT_VERIFIED |
| NET | auth + no WAN Broker | staging | NOT_VERIFIED |

SHOULD requirements use the same TC ids; execution may follow MUST.

---

## Fault injection / recovery (planned)

| TC | Fault | Expected |
|---|---|---|
| TC-REC-001 | Kill Master mid-workflow | workflow_state reloads; no false complete |
| TC-REC-002 | Ollama down | healthz ollama=down; degraded, no invented model output as verified |
| TC-REC-003 | Serial device unplug during capture | FAILED/BLOCKED |
| TC-FI-001 | Approval TTL 1s then confirm | EXPIRED deny |

Not executed this revision except Ollama observed down independently of tests.

---

## Cleanup

Pytest fixtures close Broker (`broker.close()`). Do not leave injected runners in production process. Hardware tests, when authorized, restore boards to known state and record that restore.
