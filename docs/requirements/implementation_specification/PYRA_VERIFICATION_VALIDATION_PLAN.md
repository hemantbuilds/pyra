# PYRA — Verification and Validation Plan

| Field | Value |
|---|---|
| Document ID | PYRA-VVP |
| Version | 1.0 |
| Date | 2026-12-13 |
| Companion | `PYRA_TEST_SPECIFICATION.md` |
| Executed evidence | `PYDANTIC_AI_NO_BANNER=1 agent-os/.venv/bin/python -m pytest tests -q` → **256 passed in 19.36s** (2026-12-13) |

---

## 1. Objectives

Prove MUST requirements by Inspection, Analysis, Demonstration, or Test. Keep implementation, verification, hardware, and technology-evaluation statuses separate.

Priority: Broker bypass, permission escalation, L3 reuse, cross-project access, false PASS, hardware claims without evidence, audit loss on restart.

---

## 2. Methods

| Method | When |
|---|---|
| Test | Default for MUST software/security |
| Inspection | Docs, ACR presence, licenses, schema |
| Analysis | Traceability, applicability matrices |
| Demonstration | FE/approval UX when automated test insufficient |

Every RTM MUST has `verification_method` and `test_id`.

---

## 3. Levels and environments

| Level | Env | Software | Hardware |
|---|---|---|---|
| Unit/contract/deny-path | CI/local venv | Python 3.13.5; pytest 8.4.2; pydantic 2.14.3; FastAPI 0.162.2 | none |
| Integration | temp `PYRA_WORK_ROOT` | same | optional USB enum only if safe |
| Eng tools | worker image | kicad-cli / west / ngspice — **not installed on this Pi PATH** | none |
| Hardware | authorized lab | programmers | **BLOCKED** this exercise — no flash/erase |
| Qual gates | project workspace | n/a | n/a |

Ollama daemon was down during audit; model live tests that need the daemon are **BLOCKED** until Ollama is up. Unit tests mocked/overrode gateway as designed.

---

## 4. Evidence rules

| Claim | Evidence required |
|---|---|
| Test PASS | command, date, counts, log path |
| Requirement PASS | named test id + result |
| Build success | log + artifact hash |
| Program success | approval id + probe/target + artifact hash + backend result |
| Runtime verify | serial/measurement evidence, not compile log |
| Hardware validated | physical bench record |
| ERC/DRC | JSON report + exit code; not “design correct” |

Do not mark PASS without execution.

---

## 5. Gates

| Gate | Entry | Exit |
|---|---|---|
| Spec ready for design | This package complete | Open ACRs listed |
| Controlled implementation | ACR-001..004 decided or scoped out | SEC-010/DEV-027 fixed or waived in writing |
| Integration | Core + ICD typed APIs | Contract tests |
| Hardware validation | Lab authorization | HV records |
| Production | Not claimed | PRODUCTION_VALIDATED absent |

---

## 6. Regression

Run full `tests/` on every Broker/auth change. Extend deny-path with each new tool. CI is currently **absent** — adding CI is an implementation task, not done here.

---

## 7. Hardware policy

This exercise did not flash, erase, or change persistent device configuration. HV tests are BLOCKED / NOT_VALIDATED.

---

## 8. Traceability

RTM `test_id` → test spec. Test spec maps back to requirement_id. Orphans: none after QA if every MUST has a TC.

---

## 9. Known verification gaps

- SEC-010 and DEV-027 FAIL (inspection of code; dedicated tests not in suite).
- Physical west/MCU not run.
- KiCad/MCP SDK/workers/RAG not implemented — tests NOT_VERIFIED.
- Approval durability across restart NOT_VERIFIED.
