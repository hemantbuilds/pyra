# PYRA — Verification and Validation Strategy

| Field | Value |
|---|---|
| **Document** | Verification and Validation Strategy |
| **Date** | 2026-12-06 |
| **Authority** | Implementation-Level SRS + RTM + Architecture Baseline security invariants |

---

## 1. Objectives

1. Prove each **MUST** requirement to a defined verification method.
2. Preserve distinction: **code exists ≠ unit-tested ≠ integration-tested ≠ demonstrated ≠ hardware-validated ≠ production-validated**.
3. Keep security deny-path suites green as capabilities expand.
4. Prevent false PASS: incomplete evidence, tool-only checks, or AI assertions cannot be labeled verified/certified.

---

## 2. Test levels

| Level | Purpose | Owner | Environment |
|---|---|---|---|
| Unit | Module contracts, pure logic, validators | Component maintainers | `agent-os/.venv`, no hardware |
| Integration | Master↔Project OS↔Runtime↔Broker↔Eng OS | Platform | Local Master process or in-process fixtures |
| Contract | API schemas, agent output contracts, Broker tool schemas | Platform | CI + local |
| Security / deny-path | L0–L3 refusals, no self-escalation, MCP bypass attempts, approval binding | Security + Broker | CI mandatory |
| Workflow | Phase/lifecycle resume, WAITING_FOR_APPROVAL | Master/Eng OS | Project OS temp work roots |
| Engineering tool | kicad-cli ERC/DRC, west build, ngspice | Eng OS + workers | Worker images; golden projects |
| Simulation | Netlist/sim log evidence | Eng OS | Worker |
| Hardware | Discover/program/verify/bring-up | Eng OS + lab | Authorized benches only |
| HIL / system | Closed-loop with instruments | Lab | Labgrid/OpenHTF Evaluate |
| Qualification evidence | Gate records, NCR, trace matrices | Project OS + V&V | Project workspaces |
| Release acceptance | Product-level acceptance checklist (§20) | Systems eng | Staging |

---

## 3. Current regression baseline (executed)

| Item | Value |
|---|---|
| Command | `PYDANTIC_AI_NO_BANNER=1 /home/hem/pyra/agent-os/.venv/bin/python -m pytest /home/hem/pyra/tests -q` |
| Date | 2026-12-06 |
| Result | **256 passed in 19.78s** |
| Suites | master, project_os, device_broker, engineering_os, agent_runtime, model_gateway, research_agent, phase7, host |
| Limitations | No live west; no physical flash; no KiCad; no MCP SDK PoC; no workers |

**Rule:** Do not modify product source solely to make investigation tests pass. CI must run deny-path suites on every Broker tool expansion.

---

## 4. Verification methods (mapping)

| Method | Use when |
|---|---|
| **Inspection** | Docs, schemas, configs, ACR presence, license posture |
| **Analysis** | Traceability completeness, threat reasoning, standards applicability matrices |
| **Demonstration** | Manual FE flows, approval UX, worker registration demos |
| **Test** | Automated pass/fail with fixtures/mocks or controlled tools |

Every RTM **MUST** row must list one primary method. Security MUSTS default to **Test**.

---

## 5. Requirement-to-test ownership (initial)

| Requirement family | Primary tests / evidence |
|---|---|
| PLT / FE / NET | API tests with Mark stopped; multi-client Project OS visibility; auth negative tests |
| MAS / ENG | Workflow resume tests; WBS persistence; clarification gates |
| AGT | Registry contract tests; L1 cap; output validation; no self-escalation |
| DEV / SEC | Existing device_broker + phase7 L3 tests; expand per new tool |
| BLD / TST / SIM | Separate outcome assertions; evidence ID required for PASS |
| HW | Golden KiCad project ERC/DRC JSON + exit codes; change-set accept/reject |
| FW / COD | Diff review gates; Broker mediation; flash denied without approval |
| RAG | Citation required tests; cross-project isolation tests |
| MCP | Registry/trust tests; side-effect Broker mediation; OV-1 PoC report |
| AUT / COM / GWS | Idempotent webhook tests; approval binding; SUL inspection |
| MOD | Gateway-only access; egress policy tests |
| QUAL / GOV | Gate transition tests; refuse auto-certified labels |
| DST | Worker offline → BLOCKED; auth; artifact round-trip |

---

## 6. Security testing requirements

Mandatory cases (retain/extend):

1. Agent cannot raise `max_level`.
2. L2/L3 denied without trusted session / allowlist.
3. L3 denied without valid operation-bound single-use unexpired approval.
4. Approval bound fields mismatch → deny.
5. MCP path alone cannot mutate host/hardware at L2/L3.
6. Coding-agent / automation / FE cannot self-approve L3.
7. Secrets absent from ordinary logs/prompts (redaction tests).
8. Cross-project artifact/knowledge isolation.

---

## 7. Engineering tool validation

| Tool | Validation approach |
|---|---|
| kicad-cli | Golden schematic/PCB; ERC/DRC JSON stored; exit code 5 ⇒ not design-correct |
| west / CMake toolchains | Reproducible container/worker image; log + artifact hash |
| ngspice | Netlist hash + log artifact; sim ≠ HW validation |
| Programmers | Injected runners; dry-run mode; physical tests only when authorized |
| Docling | Sample datasheet corpus; citation locus accuracy sampling |

---

## 8. Hardware and HIL policy

Unless explicitly authorized:

- No flash/erase, bootloader changes, or persistent device config during routine CI.
- Hardware campaigns produce HV evidence packages linked to requirement IDs.
- Discovery/enumerate-only tests may run when safe.

HIL Evaluate: Renode, QEMU, Labgrid, OpenHTF — adopt only with Broker adapters and evidence schemas.

---

## 9. Qualification evidence

For projects with non-empty standards applicability matrix:

- Gate checklist with approver identity, timestamp, evidence links.
- NCR/CAPA records.
- Coverage/trace export from Project OS.
- Explicit UI/API prohibition on “certified/qualified/compliant” from AI/auto-check alone (QUAL-004).

---

## 10. Release acceptance

A PYRA platform release candidate shall not claim target-product completeness until product-level acceptance items 1–12 (SRS §20) are evidenced for the claimed scope. Partial releases must declare implemented streams (A–I) explicitly.

---

## 11. Environments

| Env | Contents |
|---|---|
| Dev | Local Pi/laptop; Ollama optional; temp `PYRA_WORK_ROOT` |
| CI | pytest full suite; no secrets; no HW |
| Worker CI | Container with kicad-cli/toolchains; golden projects |
| Lab | Authorized probes/boards; approval tokens issued by humans |
| Staging | Gateway + Tailscale; non-prod credentials |

---

## 12. Evidence retention

Store under Project OS / release records:

- Test command, commit SHA, pass/fail counts, logs (redacted)
- Tool versions
- Artifact hashes for builds/programs
- Approval token metadata (not reusable secrets)
