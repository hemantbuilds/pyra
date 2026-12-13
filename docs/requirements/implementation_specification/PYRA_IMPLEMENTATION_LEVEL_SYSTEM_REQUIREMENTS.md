# PYRA — Implementation-Level System Requirements

| Field | Value |
|---|---|
| Document ID | PYRA-SRS-IMPL |
| Version | 5.0 |
| Date | 2026-12-13 |
| Status | **Proposed implementation specification** — not an approved Architecture Baseline change |
| Classification | Requirements / design-ready for current core; **not** implementation-ready for target product as a whole |
| Baseline authority | `docs/architecture/PYRA_ARCHITECTURE_BASELINE.md` v1.0 (frozen 2026-11-10) |
| Product-definition reference | Drive `ARCHIVE_PYRA_PRODUCT_DEFINITION_v3.0.docx` (ID `1bMwMtBNPCXIhPMTaDSP-7TYmraJhIhF-`) |
| Superseded draft | Drive `SUPERSEDED_PYRA_v4.0_46p` — **not authoritative** |
| RTM | `PYRA_REQUIREMENTS_TRACEABILITY.csv` (257 rows) |
| Evidence | pytest **256 passed in 19.36s** on 2026-12-13; source inspection of `agent-os/**` |

This document does **not** overwrite Baseline v1.0 or Product Definition v3.0. Proposed Baseline deviations are ACRs **awaiting approval**.

---

## 0. Document hierarchy

| Rank | Document | Authority | Notes |
|---|---|---|---|
| 1 | Architecture Baseline v1.0 | **Authoritative frozen contract** | Ownership, security invariants, ACR policy |
| 2 | Product Definition v3.0 | **Product-definition reference** | Target product; not proof of implementation |
| 3 | This SRS v5.0 + companion specs | **Proposed implementation specification** | Build interpretation; ACRs unapproved |
| 4 | Drive v4.0 50-page Doc (`1BsAj2Iuz5wumpVfZppRopIO5zgTJPLVLWzRANBaD5hU`) | Proposed, later than 46p, **not approved** | Compact build draft |
| 5 | SUPERSEDED_PYRA_v4.0_46p | **Superseded** | Do not treat as latest |
| 6 | DRAFT_TOO_LONG_PYRA_v4.0_do_not_use | Historical draft | Ignore for authority |
| 7 | Local condensed v3.0 MD | Incomplete subset of Drive v3.0 | Do not use as complete requirement inventory |
| 8 | Phase 6/7 reports + ops diagnostic | Implementation evidence | Prefer over stale `IMPLEMENTATION_STATUS.md` |
| 9 | Baseline §11.1 / OV-2/OV-5 text | **Stale narrative** | Code has L2/L3/specialists/approvals |
| 10 | v2.0 product draft | Historical | Superseded by v3.0 for product definition |

### Missing named sources

The request named:

- `ARCHIVE_PYRA_PRODUCT_DEFINITION_v3.0.docx.pdf`
- `SUPERSEDED_PYRA_v4.0_46p.pdf`

**These PDF filenames were not found** in the repository, `~/docs_pyra`, or a filesystem search. Equivalents used:

| Requested name | Actual source opened |
|---|---|
| ARCHIVE … v3.0.docx.pdf | Drive DOCX `ARCHIVE_PYRA_PRODUCT_DEFINITION_v3.0.docx` (readable) |
| SUPERSEDED … 46p.pdf | Drive Google Doc `SUPERSEDED_PYRA_v4.0_46p` (readable) |

No contents were fabricated for missing PDFs.

---

## 1. Scope

PYRA is an AI Engineering Operating System covering:

Idea → Requirements → Research → Architecture → Hardware → Firmware → Simulation → Prototyping → Bring-up → Integration → Verification → Qualification → Documentation → Release.

In scope for this specification: current implemented core plus target capabilities from v3.0, with explicit implementation status.

Out of scope: implementing missing product features in this exercise; claiming certification; treating AI output as accepted engineering output.

---

## 2. Definitions

| Term | Meaning |
|---|---|
| SHALL / SHOULD / MAY | Normative obligation / recommended / optional. Legacy product tables used MUST/SHOULD/COULD; this package treats MUST≡SHALL, COULD≡MAY. |
| BrokerClient | In-process client to Device Broker |
| L0–L3 | Broker permission levels |
| Evidence | Stored artifact required before PASS |
| ACR | Architecture Change Request; unapproved until explicit record |
| TBD | Controlled unknown; not a guessed number |
| HV | Hardware validation on physical targets |

Normative “MUST” in inherited requirement text is retained for ID stability. In new requirement text this SRS uses SHALL.

---

## 3. System context (as implemented 2026-12-13)

```text
Mark-LIII plugin → HTTP → Master+Dot (127.0.0.1:8765)
                              ├ Project OS (SQLite + ~/PyraWork)
                              ├ Agent Runtime (PHASE_MAX_LEVEL=L1)
                              ├ Engineering OS (discovery / bring-up build)
                              └ BrokerClient → Device Broker → host
```

Default config (`master/config.py`): host `127.0.0.1`, port `8765`, token default `dev-local-token`, Ollama `http://127.0.0.1:11434`, model `qwen2.5:3b`, work root `~/PyraWork`, timeouts 45s.

Controller observed: Raspberry Pi 5 Model B Rev 1.0, aarch64, 4 cores, 7.9 GiB RAM. `west`, `kicad-cli`, `ngspice` **not on PATH**. `openocd` present at `/usr/bin/openocd`. Ollama client 0.40.14; **daemon was not reachable** during this audit.

No CI workflows found (no `.github`).

---

## 4. Architecture references and ownership

Frozen ownership (Baseline §11.4) is unchanged. Target additions (Knowledge OS, Gateway, workers, multi-FE) remain **ACR-awaiting**.

| Component | Owns | Implemented? |
|---|---|---|
| Master | Orchestration, approval UX binding | Yes, with limits |
| Project OS | Authoritative project/task/artifact state | Yes |
| Agent Runtime | Specialist lifecycle | Yes; L1 cap |
| ModelGateway | Model access | Yes; Ollama path |
| Engineering OS | Deterministic eng workflows/evidence | Partial; Phase 7 stages live in **Master** (CONFLICT-OWN-01) |
| Device Broker | Host/HW AuthZ, execute, audit | Yes; catalog limited |
| Knowledge OS | Retrieval/citations | **No** |
| Integration Layer | MCP/external | Custom MCP subset only |
| Automation OS | n8n | **No** |
| Frontends | UX | Mark plugin |
| Workers | Remote execution capacity | **No** |

---

## 5. Status model (authoritative for this package)

Do not collapse these fields.

### Implementation status

| Value | Meaning | Allowed next |
|---|---|---|
| PLANNED | No production code for the obligation | IN_PROGRESS, RETIRED |
| IN_PROGRESS | Partial code or incomplete contract | IMPLEMENTED, PLANNED (if abandoned), RETIRED |
| IMPLEMENTED | Code exists for the stated obligation in documented scope | RETIRED |
| RETIRED | No longer required | none |

Design documents alone SHALL NOT set IMPLEMENTED.

### Verification status

| Value | Meaning |
|---|---|
| NOT_VERIFIED | No verification executed for this requirement |
| PASS | Named verification executed; evidence recorded; criteria met |
| FAIL | Named verification executed; criteria not met |
| INCONCLUSIVE | Related tests passed but do not fully prove the obligation |
| BLOCKED | Required hardware/infra unavailable |

PASS SHALL NOT be assigned from a green suite unless the test actually exercises the obligation.

### Hardware validation

NOT_APPLICABLE | NOT_VALIDATED | PENDING | PASS | FAIL

### Technology evaluation

NOT_EVALUATED | POC_REQUIRED | POC_IN_PROGRESS | ACCEPTED | DEFERRED | REJECTED

### Maturity

CONCEPT | PROTOTYPE | OPERATIONAL | PRODUCTION_VALIDATED

Historical codes IT/IL/PI/PN/TR/HV are preserved in RTM `historical_status_code`.

---

## 6. Current implementation facts (code, not docs)

| Fact | Evidence |
|---|---|
| Master routes listed in ICD | `master/api.py` |
| Auth omits check if Authorization header absent | `master/api.py` `_check_token` |
| `/broker/v1/call` accepts caller `principal` and `max_level` | `master/api.py` `broker_call` |
| `/v1/agents/run` body is untyped `dict` | `master/api.py` |
| Agent Runtime caps L1 | `agent_runtime/runtime.py` `PHASE_MAX_LEVEL` |
| Sessions in-memory dict | `device_broker/broker.py` `_sessions` |
| Approvals in-memory | `device_broker/approval.py` |
| L3 grants only `principal==engineering_os` | `create_client` |
| Flash fail-closed without injected runner | `flash_tools.py` |
| Process exec `shell=False`, process group kill | `process_exec.py` |
| Audit SQLite under work root | `audit.py` `broker_audit.db` |
| Project states: created/planning/active/blocked/paused/under_review/completed/archived | `project_os/manager.py` |
| Task states: pending/in_progress/blocked/done/cancelled | same |
| Agent execution states: PENDING/RUNNING/COMPLETED/FAILED/CANCELLED/BLOCKED/REJECTED | `agent_runtime/contracts.py` |
| Eng OS states: planned/running/blocked/failed/built/waiting_approval/verified | `engineering_os/states.py` |
| Custom MCP protocolVersion `2024-11-05`; no session on tools/call | `mcp/server.py` |
| 10 agents registered | `bootstrap.py` |
| Engineering artifacts JSON files, not SQLite rows | `engineering_artifacts.py` |
| Checkpoint restore does not rewind workspace files | prior audit / Project OS limits |

---

## 7. Conflicts (do not silently resolve)

| ID | Conflict | Proposed resolution | Status |
|---|---|---|---|
| CONFLICT-OWN-01 | Baseline: Eng OS owns eng workflows. Code: Phase 7 stage machine in Master. | Move stage API to Eng OS, or ACR if Master remains owner | Open |
| CONFLICT-STATE-01 | Product task lifecycle vs Project OS task states vs Agent ExecutionStatus vs Eng OS states | Adopt SM spec distinct machines; map, do not rename silently | Open |
| CONFLICT-AUTH-01 | Baseline remote auth vs omitted Authorization allowed | Implement PYRA-NFR-SEC-010 | Open / FAIL today |
| CONFLICT-HTTP-BROKER-01 | Caller-supplied principal on HTTP Broker | Implement PYRA-FR-DEV-027 | Open / FAIL today |
| CONFLICT-DOC-01 | Baseline §11.1 says L2/L3 not implemented | Doc errata ADR-011; do not change security invariants | Open |
| CONFLICT-V4-01 | SUPERSEDED v4.0 called itself implementation-ready | This package rejects that claim | Closed as documentation defect |

---

## 8. Subsystem requirements

Full inventory is the RTM. Tables below are the normative catalog. Acceptance criteria live in the RTM.


### 8.1 Platform


| ID | Pri | SHALL / obligation | Owner | Impl | Ver | HW | Test |
|---|---|---|---|---|---|---|---|
| `PYRA-FR-PLT-001` | MUST | Core platform operation must be independent of Mark-LIII. | Master / Platform | IMPLEMENTED | INCONCLUSIVE | NOT_APPLICABLE | `TC-PLT-001` |
| `PYRA-FR-PLT-002` | MUST | All frontends must use a common authoritative Project OS. | Master / Platform | IMPLEMENTED | INCONCLUSIVE | NOT_APPLICABLE | `TC-PLT-002` |
| `PYRA-FR-PLT-003` | MUST | Critical engineering results must be evidence-backed. | Master / Platform | IMPLEMENTED | INCONCLUSIVE | NOT_APPLICABLE | `TC-PLT-003` |
| `PYRA-FR-PLT-004` | MUST | Host and hardware side effects must be controlled by Device Broker. | Master / Platform | IMPLEMENTED | INCONCLUSIVE | NOT_APPLICABLE | `TC-PLT-004` |
| `PYRA-FR-PLT-005` | MUST | Subsystems must communicate through defined interfaces. | Master / Platform | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-PLT-005` |
| `PYRA-FR-PLT-006` | MUST | Project data and execution evidence must maintain project identity and traceability. | Master / Platform | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-PLT-006` |
| `PYRA-FR-PLT-007` | MUST | The platform must support authenticated remote workers. | Master / Platform | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-PLT-007` |
| `PYRA-FR-PLT-008` | MUST | Authorization must be independent of AI-generated recommendations. | Master / Platform | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-PLT-008` |
| `PYRA-FR-PLT-009` | MUST | Core services must support controlled recovery. | Master / Platform | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-PLT-009` |
| `PYRA-FR-PLT-010` | SHOULD | Engineering workloads should be deployable independently of the central controller. | Master / Platform | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-PLT-010` |



### 8.2 Master and agents


| ID | Pri | SHALL / obligation | Owner | Impl | Ver | HW | Test |
|---|---|---|---|---|---|---|---|
| `PYRA-FR-MAS-001` | MUST | Interpret user objectives using deterministic intent rules and model-based reasoning with defined fallback behaviour. | Master | IMPLEMENTED | INCONCLUSIVE | NOT_APPLICABLE | `TC-MAS-001` |
| `PYRA-FR-MAS-002` | MUST | Decompose objectives into persistent work breakdown structures and tasks. | Master | IMPLEMENTED | INCONCLUSIVE | NOT_APPLICABLE | `TC-MAS-002` |
| `PYRA-FR-MAS-003` | MUST | Invoke specialists exclusively through Agent Runtime. | Master | IMPLEMENTED | INCONCLUSIVE | NOT_APPLICABLE | `TC-MAS-003` |
| `PYRA-FR-MAS-004` | MUST | Coordinate authenticated approval workflows for sensitive operations. | Master | IMPLEMENTED | INCONCLUSIVE | NOT_APPLICABLE | `TC-MAS-004` |
| `PYRA-FR-MAS-005` | MUST | Recover interrupted workflows from persistent project state. | Master | IMPLEMENTED | INCONCLUSIVE | NOT_APPLICABLE | `TC-MAS-005` |
| `PYRA-FR-MAS-006` | MUST | Validate specialist outputs against task acceptance criteria. | Master | IN_PROGRESS | INCONCLUSIVE | NOT_APPLICABLE | `TC-MAS-006` |
| `PYRA-FR-MAS-007` | MUST | Support sequential and parallel task execution according to dependencies. | Master | IN_PROGRESS | INCONCLUSIVE | NOT_APPLICABLE | `TC-MAS-007` |
| `PYRA-FR-MAS-008` | MUST | Maintain an auditable record of delegation and orchestration decisions. | Master | IN_PROGRESS | INCONCLUSIVE | NOT_APPLICABLE | `TC-MAS-008` |
| `PYRA-FR-MAS-009` | SHOULD | Support specialist reassignment and controlled retries. | Master | IN_PROGRESS | INCONCLUSIVE | NOT_APPLICABLE | `TC-MAS-009` |
| `PYRA-FR-AGT-001` | MUST | Maintain a registry of specialist contracts and capabilities. | Agent Runtime | IMPLEMENTED | INCONCLUSIVE | NOT_APPLICABLE | `TC-AGT-001` |
| `PYRA-FR-AGT-002` | MUST | Restrict tool execution to explicitly permitted interfaces and BrokerClient policies. | Agent Runtime | IMPLEMENTED | INCONCLUSIVE | NOT_APPLICABLE | `TC-AGT-002` |
| `PYRA-FR-AGT-003` | MUST | Associate generated artifacts with agent, task and version identifiers. | Agent Runtime | IMPLEMENTED | INCONCLUSIVE | NOT_APPLICABLE | `TC-AGT-003` |
| `PYRA-FR-AGT-004` | MUST | Separate generation and independent review roles for critical hardware outputs. | Agent Runtime | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-AGT-004` |
| `PYRA-FR-AGT-005` | SHOULD | Prevent conflicting parallel modifications to shared artifacts. | Agent Runtime | IN_PROGRESS | INCONCLUSIVE | NOT_APPLICABLE | `TC-AGT-005` |
| `PYRA-FR-AGT-006` | MUST | Validate agent outputs against declared output contracts. | Agent Runtime | IN_PROGRESS | INCONCLUSIVE | NOT_APPLICABLE | `TC-AGT-006` |
| `PYRA-FR-AGT-007` | MUST | Support controlled termination, timeout and failure reporting. | Agent Runtime | IN_PROGRESS | INCONCLUSIVE | NOT_APPLICABLE | `TC-AGT-007` |
| `PYRA-FR-AGT-008` | MUST | Prevent agents from escalating their own permissions or modifying authorization policy. | Agent Runtime | IMPLEMENTED | PASS | NOT_APPLICABLE | `TC-AGT-008` |
| `PYRA-FR-AGT-009` | SHOULD | Support reusable specialist modes for overlapping technical disciplines. | Agent Runtime | IN_PROGRESS | INCONCLUSIVE | NOT_APPLICABLE | `TC-AGT-009` |



### 8.3 Engineering lifecycle


| ID | Pri | SHALL / obligation | Owner | Impl | Ver | HW | Test |
|---|---|---|---|---|---|---|---|
| `PYRA-FR-ENG-001` | MUST | A natural-language objective shall create a project record and an initial WBS. | Engineering OS / Project OS | IN_PROGRESS | INCONCLUSIVE | NOT_APPLICABLE | `TC-ENG-001` |
| `PYRA-FR-ENG-002` | MUST | Critical information gaps shall trigger clarification before affected design decisions or irreversible operations. | Engineering OS / Project OS | IN_PROGRESS | INCONCLUSIVE | NOT_APPLICABLE | `TC-ENG-002` |
| `PYRA-FR-ENG-003` | MUST | Requirements shall have unique IDs, acceptance criteria, verification methods and lifecycle status. | Engineering OS / Project OS | IN_PROGRESS | INCONCLUSIVE | NOT_APPLICABLE | `TC-ENG-003` |
| `PYRA-FR-ENG-004` | MUST | Requirements shall be traceable to architecture, design, implementation, tests and verification evidence. | Engineering OS / Project OS | IN_PROGRESS | INCONCLUSIVE | NOT_APPLICABLE | `TC-ENG-004` |
| `PYRA-FR-ENG-005` | SHOULD | Changes to requirements or ICDs shall create impact-analysis tasks. | Engineering OS / Project OS | IN_PROGRESS | INCONCLUSIVE | NOT_APPLICABLE | `TC-ENG-005` |
| `PYRA-FR-ENG-006` | MUST | Lifecycle stages shall support dependencies, parallel execution and feedback to earlier stages. | Engineering OS / Project OS | IN_PROGRESS | INCONCLUSIVE | NOT_APPLICABLE | `TC-ENG-006` |
| `PYRA-FR-ENG-007` | MUST | Each configured stage shall define its required inputs, expected outputs and completion criteria. | Engineering OS / Project OS | IN_PROGRESS | INCONCLUSIVE | NOT_APPLICABLE | `TC-ENG-007` |
| `PYRA-FR-ENG-008` | MUST | Acceptance of critical engineering baselines shall require the designated human approval. | Engineering OS / Project OS | IN_PROGRESS | INCONCLUSIVE | NOT_APPLICABLE | `TC-ENG-008` |
| `PYRA-FR-ENG-009` | MUST | Changes to baselined artifacts shall retain revision history and identify affected downstream artifacts and tests. | Engineering OS / Project OS | IN_PROGRESS | INCONCLUSIVE | NOT_APPLICABLE | `TC-ENG-009` |
| `PYRA-FR-ENG-010` | MUST | Stage completion and release decisions shall be supported by recorded artifacts and evidence. | Engineering OS / Project OS | IN_PROGRESS | INCONCLUSIVE | NOT_APPLICABLE | `TC-ENG-010` |
| `PYRA-FR-ENG-011` | MUST | Engineering artifacts shall be stored within the relevant Project OS workspace. | Engineering OS / Project OS | IN_PROGRESS | INCONCLUSIVE | NOT_APPLICABLE | `TC-ENG-011` |
| `PYRA-FR-ENG-012` | MUST | Artifacts shall retain identity, type, revision, owner, status and creation/modification history. | Engineering OS / Project OS | IN_PROGRESS | INCONCLUSIVE | NOT_APPLICABLE | `TC-ENG-012` |
| `PYRA-FR-ENG-013` | MUST | Artifacts shall support traceability to related requirements, tasks, decisions and verification evidence. | Engineering OS / Project OS | IN_PROGRESS | INCONCLUSIVE | NOT_APPLICABLE | `TC-ENG-013` |
| `PYRA-FR-ENG-014` | MUST | Editable diagram sources, including Mermaid or PlantUML, shall be retained alongside rendered diagrams. | Engineering OS / Project OS | IN_PROGRESS | INCONCLUSIVE | NOT_APPLICABLE | `TC-ENG-014` |
| `PYRA-FR-ENG-015` | MUST | Changes to an accepted artifact shall create a new revision rather than silently replacing the accepted baseline. | Engineering OS / Project OS | IN_PROGRESS | INCONCLUSIVE | NOT_APPLICABLE | `TC-ENG-015` |
| `PYRA-FR-ENG-016` | MUST | Every task shall have a persistent ID, owner, status, inputs, expected outputs and acceptance criteria. | Engineering OS / Project OS | IN_PROGRESS | INCONCLUSIVE | NOT_APPLICABLE | `TC-ENG-016` |
| `PYRA-FR-ENG-017` | MUST | Task transitions shall be validated against permitted state transitions. | Engineering OS / Project OS | IN_PROGRESS | INCONCLUSIVE | NOT_APPLICABLE | `TC-ENG-017` |
| `PYRA-FR-ENG-018` | MUST | Task state, execution history, failure details and approval records shall persist across Master restarts. | Engineering OS / Project OS | IN_PROGRESS | INCONCLUSIVE | NOT_APPLICABLE | `TC-ENG-018` |
| `PYRA-FR-ENG-019` | MUST | A task shall not be marked VERIFIED solely on the basis of an agent's completion message. | Engineering OS / Project OS | IN_PROGRESS | INCONCLUSIVE | NOT_APPLICABLE | `TC-ENG-019` |
| `PYRA-FR-ENG-020` | MUST | Verification shall reference the applicable acceptance criteria and supporting evidence. | Engineering OS / Project OS | IN_PROGRESS | INCONCLUSIVE | NOT_APPLICABLE | `TC-ENG-020` |
| `PYRA-FR-ENG-021` | MUST | Failed, blocked and interrupted tasks shall retain their execution history and available outputs. | Engineering OS / Project OS | IN_PROGRESS | INCONCLUSIVE | NOT_APPLICABLE | `TC-ENG-021` |
| `PYRA-FR-ENG-022` | MUST | Reopened tasks shall identify the triggering change, failure or verification result. | Engineering OS / Project OS | IN_PROGRESS | INCONCLUSIVE | NOT_APPLICABLE | `TC-ENG-022` |
| `PYRA-FR-ENG-023` | MUST | Deterministic engineering stage execution and evidence rules SHALL be owned by Engineering OS. Master SHALL orchestrate and persist workflow state but SHALL NOT embed tool execution. Phase 7 workflow code in Master is a known ownership discrepancy to resolve without weakening Broker mediation. | Engineering OS | IN_PROGRESS | INCONCLUSIVE | NOT_APPLICABLE | `TC-ENG-023` |



### 8.4 Hardware engineering


| ID | Pri | SHALL / obligation | Owner | Impl | Ver | HW | Test |
|---|---|---|---|---|---|---|---|
| `PYRA-FR-HW-001` | MUST | Work with real KiCad project files inside the project workspace. | Engineering OS / hardware… | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-HW-001` |
| `PYRA-FR-HW-002` | MUST | Hardware research shall retain source references. | Engineering OS / hardware… | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-HW-002` |
| `PYRA-FR-HW-003` | MUST | Design modifications shall produce reviewable change sets. | Engineering OS / hardware… | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-HW-003` |
| `PYRA-FR-HW-004` | MUST | Execute ERC and DRC using kicad-cli. | Engineering OS / hardware… | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-HW-004` |
| `PYRA-FR-HW-005` | MUST | ERC/DRC PASS shall not be represented as proof of design correctness. | Engineering OS / hardware… | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-HW-005` |
| `PYRA-FR-HW-006` | MUST | Critical hardware design generation and independent review shall be separable. | Engineering OS / hardware… | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-HW-006` |
| `PYRA-FR-HW-007` | SHOULD | Support an optional CopperPilot backend through a defined integration interface. | Engineering OS / hardware… | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-HW-007` |
| `PYRA-FR-HW-008` | MUST | Component selection shall consider applicable electrical, thermal, mechanical and environmental constraints. | Engineering OS / hardware… | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-HW-008` |
| `PYRA-FR-HW-009` | MUST | Component symbols, footprints and associated library references shall be traceable. | Engineering OS / hardware… | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-HW-009` |
| `PYRA-FR-HW-010` | MUST | Power architecture checks shall consider operating voltage, nominal and peak current, power dissipation and design margins where applicable. | Engineering OS / hardware… | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-HW-010` |
| `PYRA-FR-HW-011` | MUST | PCB review shall consider applicable electrical, layout and manufacturing constraints. | Engineering OS / hardware… | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-HW-011` |
| `PYRA-FR-HW-012` | MUST | Hardware design changes shall be revision-controlled and reversible. | Engineering OS / hardware… | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-HW-012` |
| `PYRA-FR-HW-013` | MUST | Simulation outputs shall retain model references, configuration and assumptions. | Engineering OS / hardware… | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-HW-013` |
| `PYRA-FR-HW-014` | MUST | Prototype validation shall reference the tested hardware revision. | Engineering OS / hardware… | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-HW-014` |



### 8.5 Firmware and build integrity


| ID | Pri | SHALL / obligation | Owner | Impl | Ver | HW | Test |
|---|---|---|---|---|---|---|---|
| `PYRA-FR-FW-001` | MUST | Software and firmware shall reside in version-controlled project repositories. | Engineering OS / firmware… | IN_PROGRESS | INCONCLUSIVE | NOT_APPLICABLE | `TC-FW-001` |
| `PYRA-FR-FW-002` | MUST | Hardware-dependent software configuration shall be traceable to approved hardware documentation. | Engineering OS / firmware… | IN_PROGRESS | INCONCLUSIVE | NOT_APPLICABLE | `TC-FW-002` |
| `PYRA-FR-FW-003` | MUST | Hardware-facing implementations shall be validated against applicable datasheets, reference manuals and interface specifications. | Engineering OS / firmware… | IN_PROGRESS | INCONCLUSIVE | NOT_APPLICABLE | `TC-FW-003` |
| `PYRA-FR-FW-004` | MUST | Programming and other restricted hardware operations shall use the Device Broker authorization path. | Engineering OS / firmware… | IN_PROGRESS | INCONCLUSIVE | NOT_APPLICABLE | `TC-FW-004` |
| `PYRA-FR-FW-005` | MUST | Each project shall maintain a development toolchain profile. | Engineering OS / firmware… | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-FW-005` |
| `PYRA-FR-FW-006` | MUST | Development agents shall inspect existing repository structure and dependencies before modifying code. | Engineering OS / firmware… | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-FW-006` |
| `PYRA-FR-FW-007` | MUST | Generated or modified code shall produce reviewable change sets. | Engineering OS / firmware… | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-FW-007` |
| `PYRA-FR-FW-008` | MUST | Build and verification workflows shall be reproducible using recorded configurations. | Engineering OS / firmware… | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-FW-008` |
| `PYRA-FR-FW-009` | MUST | Development workflows shall support applicable unit tests, integration tests, static analysis and simulation. | Engineering OS / firmware… | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-FW-009` |
| `PYRA-FR-FW-010` | MUST | Build, simulation, programming and runtime verification shall have separate result states. | Engineering OS / firmware… | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-FW-010` |
| `PYRA-FR-FW-011` | MUST | Software and programmable-logic artifacts shall be traceable to requirements, interfaces and verification evidence. | Engineering OS / firmware… | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-FW-011` |
| `PYRA-FR-FW-012` | SHOULD | Development workflows shall support configurable coding standards and project-specific review rules. | Engineering OS / firmware… | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-FW-012` |
| `PYRA-FR-FW-013` | SHOULD | Previously accepted source and configuration revisions shall support controlled rollback. | Engineering OS / firmware… | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-FW-013` |
| `PYRA-FR-FW-014` | MUST | FPGA workflows shall distinguish RTL simulation, synthesis, implementation and hardware validation. | Engineering OS / firmware… | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-FW-014` |
| `PYRA-FR-BLD-001` | MUST | Build success, programming success and runtime verification shall be separate states. | Engineering OS / Device B… | IMPLEMENTED | PASS | NOT_VALIDATED | `TC-BLD-001` |
| `PYRA-FR-BLD-002` | MUST | Programming operations shall identify the target and artifact. | Engineering OS / Device B… | IN_PROGRESS | INCONCLUSIVE | NOT_VALIDATED | `TC-BLD-002` |
| `PYRA-FR-BLD-003` | MUST | Restricted programming operations shall require the applicable Broker authorization. | Engineering OS / Device B… | IN_PROGRESS | INCONCLUSIVE | NOT_VALIDATED | `TC-BLD-003` |
| `PYRA-FR-BLD-004` | MUST | Programming results shall be retained in Project OS. | Engineering OS / Device B… | IN_PROGRESS | INCONCLUSIVE | NOT_VALIDATED | `TC-BLD-004` |
| `PYRA-FR-BLD-005` | MUST | Programming failure shall not be reported as successful deployment. | Engineering OS / Device B… | IN_PROGRESS | INCONCLUSIVE | NOT_VALIDATED | `TC-BLD-005` |



### 8.6 Bring-up, simulation, test


| ID | Pri | SHALL / obligation | Owner | Impl | Ver | HW | Test |
|---|---|---|---|---|---|---|---|
| `PYRA-FR-TST-001` | MUST | PASS results shall reference evidence artifact IDs. | Engineering OS / verifica… | IN_PROGRESS | INCONCLUSIVE | NOT_APPLICABLE | `TC-TST-001` |
| `PYRA-FR-TST-002` | MUST | Incomplete, missing or uncertain results shall never be reported as PASS. | Engineering OS / verifica… | IN_PROGRESS | INCONCLUSIVE | NOT_APPLICABLE | `TC-TST-002` |
| `PYRA-FR-TST-003` | MUST | Board and target identity shall be evidence-based. | Engineering OS / verifica… | IMPLEMENTED | INCONCLUSIVE | NOT_VALIDATED | `TC-TST-003` |
| `PYRA-FR-TST-004` | MUST | Bring-up operations shall record discovered hardware and connection information. | Engineering OS / verifica… | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-TST-004` |
| `PYRA-FR-TST-005` | MUST | Bring-up checks shall support configurable power, boot, interface and peripheral validation. | Engineering OS / verifica… | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-TST-005` |
| `PYRA-FR-TST-006` | MUST | Bring-up reports shall identify failures and unavailable checks. | Engineering OS / verifica… | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-TST-006` |
| `PYRA-FR-TST-007` | MUST | Test procedures shall define prerequisites, inputs, expected results and acceptance criteria. | Engineering OS / verifica… | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-TST-007` |
| `PYRA-FR-TST-008` | MUST | Test results shall link to applicable requirement IDs. | Engineering OS / verifica… | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-TST-008` |
| `PYRA-FR-TST-009` | MUST | Test execution shall record the software revision and target hardware identity where applicable. | Engineering OS / verifica… | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-TST-009` |
| `PYRA-FR-TST-010` | MUST | Test failures shall retain relevant logs, measurements and failure information. | Engineering OS / verifica… | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-TST-010` |
| `PYRA-FR-TST-011` | MUST | HIL workflows shall identify the connected hardware and test equipment. | Engineering OS / verifica… | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-TST-011` |
| `PYRA-FR-TST-012` | MUST | Repeated and long-duration tests shall record execution duration and relevant operating conditions. | Engineering OS / verifica… | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-TST-012` |
| `PYRA-FR-TST-013` | MUST | Verification status shall be derived from recorded results and defined acceptance criteria. | Engineering OS / verifica… | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-TST-013` |
| `PYRA-FR-SIM-001` | MUST | Simulation runs shall retain input files and configuration. | Engineering OS | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-SIM-001` |
| `PYRA-FR-SIM-002` | MUST | Simulation results shall identify the tool and version used. | Engineering OS | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-SIM-002` |
| `PYRA-FR-SIM-003` | MUST | Simulation outputs shall be linked to the applicable design or source revision. | Engineering OS | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-SIM-003` |
| `PYRA-FR-SIM-004` | MUST | Simulation assumptions and limitations shall be recorded. | Engineering OS | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-SIM-004` |
| `PYRA-FR-SIM-005` | MUST | Simulation PASS shall not be represented as physical hardware validation. | Engineering OS | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-SIM-005` |



### 8.7 Device Broker


| ID | Pri | SHALL / obligation | Owner | Impl | Ver | HW | Test |
|---|---|---|---|---|---|---|---|
| `PYRA-FR-DEV-001` | MUST | All host and hardware side effects must be audited. | Device Broker | IMPLEMENTED | INCONCLUSIVE | NOT_VALIDATED | `TC-DEV-001` |
| `PYRA-FR-DEV-002` | MUST | Agents cannot escalate their permissions or bypass the Broker. | Device Broker | IMPLEMENTED | PASS | NOT_APPLICABLE | `TC-DEV-002` |
| `PYRA-FR-DEV-003` | MUST | MCP integrations cannot bypass the Broker for host or hardware side effects. | Device Broker | IMPLEMENTED | INCONCLUSIVE | NOT_VALIDATED | `TC-DEV-003` |
| `PYRA-FR-DEV-004` | MUST | Persistent sessions must be Broker-managed, authorized and time-limited. | Device Broker | IMPLEMENTED | INCONCLUSIVE | NOT_APPLICABLE | `TC-DEV-004` |
| `PYRA-FR-DEV-005` | MUST | Models cannot execute unrestricted shell commands directly. | Device Broker | IMPLEMENTED | INCONCLUSIVE | NOT_APPLICABLE | `TC-DEV-005` |
| `PYRA-FR-DEV-006` | SHOULD | Trusted automation profiles must be configurable per user and project. | Device Broker | IN_PROGRESS | INCONCLUSIVE | NOT_APPLICABLE | `TC-DEV-006` |
| `PYRA-FR-DEV-007` | MUST | Every operation must carry an authenticated execution identity and project context. | Device Broker | IN_PROGRESS | INCONCLUSIVE | NOT_APPLICABLE | `TC-DEV-007` |
| `PYRA-FR-DEV-008` | MUST | L0–L3 authorization must be enforced at the Broker for every operation. | Device Broker | IMPLEMENTED | PASS | NOT_APPLICABLE | `TC-DEV-008` |
| `PYRA-FR-DEV-009` | MUST | L3 operations must use explicit, operation-bound, expiring and single-use approval. | Device Broker | IMPLEMENTED | PASS | NOT_VALIDATED | `TC-DEV-009` |
| `PYRA-FR-DEV-010` | MUST | Exclusive hardware resources must support ownership and conflict prevention. | Device Broker | IN_PROGRESS | INCONCLUSIVE | NOT_VALIDATED | `TC-DEV-010` |
| `PYRA-FR-DEV-011` | MUST | Execution sessions must support cancellation, timeout handling and process cleanup. | Device Broker | IN_PROGRESS | INCONCLUSIVE | NOT_APPLICABLE | `TC-DEV-011` |
| `PYRA-FR-DEV-012` | MUST | Execution records must preserve relevant inputs, results and evidence references with secrets redacted. | Device Broker | IN_PROGRESS | INCONCLUSIVE | NOT_APPLICABLE | `TC-DEV-012` |
| `PYRA-FR-DEV-013` | MUST | Desktop and remote execution adapters must not bypass Broker authorization. | Device Broker | IN_PROGRESS | INCONCLUSIVE | NOT_APPLICABLE | `TC-DEV-013` |
| `PYRA-FR-DEV-014` | SHOULD | Hardware and tool integrations should use a registered adapter interface. | Device Broker | IN_PROGRESS | INCONCLUSIVE | NOT_VALIDATED | `TC-DEV-014` |
| `PYRA-FR-DEV-015` | MUST | Command success, programming success and runtime verification must remain separate outcomes. | Device Broker | IMPLEMENTED | PASS | NOT_VALIDATED | `TC-DEV-015` |
| `PYRA-FR-DEV-016` | MUST | PYRA must support registering and managing multiple authorized remote engineering nodes. | Device Broker | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-DEV-016` |
| `PYRA-FR-DEV-017` | MUST | Remote connections must use authenticated and verified machine identities. | Device Broker | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-DEV-017` |
| `PYRA-FR-DEV-018` | MUST | PYRA must discover remote operating systems, architectures, toolchains and available resources. | Device Broker | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-DEV-018` |
| `PYRA-FR-DEV-019` | MUST | PYRA must support creating isolated project workspaces on remote nodes. | Device Broker | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-DEV-019` |
| `PYRA-FR-DEV-020` | MUST | PYRA must support remote source synchronization, command execution and artifact retrieval. | Device Broker | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-DEV-020` |
| `PYRA-FR-DEV-021` | MUST | Remote operations must follow the same Broker authorization, audit and L0–L3 permission model as local operations. | Device Broker | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-DEV-021` |
| `PYRA-FR-DEV-022` | MUST | Remote hardware access must remain subject to device ownership and operation-bound approval rules. | Device Broker | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-DEV-022` |
| `PYRA-FR-DEV-023` | MUST | Remote execution must support timeout, cancellation, failure reporting and cleanup. | Device Broker | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-DEV-023` |
| `PYRA-FR-DEV-024` | SHOULD | PYRA should select remote nodes based on operating system, toolchain, hardware and resource requirements. | Device Broker | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-DEV-024` |
| `PYRA-FR-DEV-025` | SHOULD | PYRA should support multiple connection adapters, including SSH, Ansible and remote execution agents. | Device Broker | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-DEV-025` |
| `PYRA-FR-DEV-026` | MUST | Remote execution results and artifacts must be linked to their originating project, task and execution record. | Device Broker | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-DEV-026` |
| `PYRA-FR-DEV-027` | MUST | The HTTP Device Broker call endpoint SHALL NOT accept a caller-chosen principal or max_level that exceeds the authenticated session grant. Principal SHALL be derived from the authenticated identity and Broker-issued session. | Master | IN_PROGRESS | FAIL | NOT_APPLICABLE | `TC-DEV-027` |



### 8.8 Distributed workers


| ID | Pri | SHALL / obligation | Owner | Impl | Ver | HW | Test |
|---|---|---|---|---|---|---|---|
| `PYRA-FR-DST-001` | MUST | Workers authenticate and follow the same Broker authorization model. | Device Broker / Worker plane | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-DST-001` |
| `PYRA-FR-DST-002` | MUST | Worker unavailability results in BLOCKED or another accurate non-success state. | Device Broker / Worker plane | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-DST-002` |
| `PYRA-FR-DST-003` | MUST | Workers expose registered identities and capability profiles. | Device Broker / Worker plane | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-DST-003` |
| `PYRA-FR-DST-004` | MUST | Master dispatches tasks according to worker capabilities and task requirements. | Device Broker / Worker plane | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-DST-004` |
| `PYRA-FR-DST-005` | MUST | Remote execution uses isolated, project-scoped workspaces. | Device Broker / Worker plane | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-DST-005` |
| `PYRA-FR-DST-006` | MUST | Execution results, logs and artifacts are linked to the originating task. | Device Broker / Worker plane | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-DST-006` |
| `PYRA-FR-DST-007` | MUST | Remote workers cannot bypass Broker permissions or approval requirements. | Device Broker / Worker plane | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-DST-007` |
| `PYRA-FR-DST-008` | MUST | Worker disconnection and interrupted execution are handled without false success. | Device Broker / Worker plane | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-DST-008` |
| `PYRA-FR-DST-009` | MUST | Hardware access supports device identity and conflict prevention. | Device Broker / Worker plane | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-DST-009` |
| `PYRA-FR-DST-010` | SHOULD | Workers support resource limits, task cancellation and controlled cleanup. | Device Broker / Worker plane | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-DST-010` |
| `PYRA-FR-DST-011` | SHOULD | n8n may run on a secondary host when Pi resources are constrained. | Device Broker / Worker plane | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-DST-011` |



### 8.9 Knowledge OS and MCP


| ID | Pri | SHALL / obligation | Owner | Impl | Ver | HW | Test |
|---|---|---|---|---|---|---|---|
| `PYRA-FR-RAG-001` | MUST | Engineering answers used for decisions must cite document ID and source location. | Knowledge OS | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-RAG-001` |
| `PYRA-FR-RAG-002` | MUST | Official documentation must be distinguished from unverified external information. | Knowledge OS | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-RAG-002` |
| `PYRA-FR-RAG-003` | MUST | Cross-project isolation must be enforced during ingestion and retrieval. | Knowledge OS | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-RAG-003` |
| `PYRA-FR-RAG-004` | MUST | Indexed documents must retain source identity and available revision metadata. | Knowledge OS | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-RAG-004` |
| `PYRA-FR-RAG-005` | MUST | Retrieval must support keyword, semantic and metadata-based search. | Knowledge OS | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-RAG-005` |
| `PYRA-FR-RAG-006` | MUST | Retrieved content must preserve source-location information. | Knowledge OS | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-RAG-006` |
| `PYRA-FR-RAG-007` | MUST | Conflicting or superseded sources must be identifiable. | Knowledge OS | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-RAG-007` |
| `PYRA-FR-RAG-008` | MUST | Insufficient evidence must not be presented as a verified answer. | Knowledge OS | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-RAG-008` |
| `PYRA-FR-RAG-009` | MUST | Knowledge updates must support re-indexing and source lifecycle management. | Knowledge OS | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-RAG-009` |
| `PYRA-FR-RAG-010` | MUST | Project-controlled knowledge must respect Project OS ownership and access permissions. | Knowledge OS | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-RAG-010` |
| `PYRA-FR-RAG-011` | SHOULD | Knowledge retrieval should support multiple document types, source formats and engineering domains. | Knowledge OS | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-RAG-011` |
| `PYRA-FR-RAG-012` | SHOULD | Heavy ingestion and indexing workloads should be deployable on authorized workers. | Knowledge OS | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-RAG-012` |
| `PYRA-FR-MCP-001` | MUST | Maintain an MCP server registry with trust, scopes, health and audit information. | Integration Layer | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-MCP-001` |
| `PYRA-FR-MCP-002` | MUST | Secrets must never appear in ordinary prompts or logs. | Integration Layer | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-MCP-002` |
| `PYRA-FR-MCP-003` | MUST | Host and hardware side effects must remain Device Broker-mediated. | Integration Layer | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-MCP-003` |
| `PYRA-FR-MCP-004` | MUST | External MCP servers must be explicitly approved before use. | Integration Layer | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-MCP-004` |
| `PYRA-FR-MCP-005` | MUST | Tool discovery must not automatically authorize tool execution. | Integration Layer | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-MCP-005` |
| `PYRA-FR-MCP-006` | MUST | MCP client operations must enforce configured identity and permission scopes. | Integration Layer | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-MCP-006` |
| `PYRA-FR-MCP-007` | MUST | PYRA's MCP Server must expose only explicitly approved tools and resources. | Integration Layer | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-MCP-007` |
| `PYRA-FR-MCP-008` | MUST | External MCP access must respect project-level isolation. | Integration Layer | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-MCP-008` |
| `PYRA-FR-MCP-009` | MUST | MCP invocations and their outcomes must be auditable. | Integration Layer | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-MCP-009` |
| `PYRA-FR-MCP-010` | SHOULD | Support configurable MCP server connection and health-management policies. | Integration Layer | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-MCP-010` |
| `PYRA-FR-MCP-011` | MUST | External MCP tool calls that cause host or hardware side effects SHALL authenticate the MCP client and SHALL attach a Broker session. Discovery of tools SHALL NOT grant L2/L3. | Integration Layer | IN_PROGRESS | INCONCLUSIVE | NOT_APPLICABLE | `TC-MCP-011` |



### 8.10 Automation and integrations


| ID | Pri | SHALL / obligation | Owner | Impl | Ver | HW | Test |
|---|---|---|---|---|---|---|---|
| `PYRA-FR-AUT-001` | MUST | Master must initiate and control PYRA automation workflows. | Automation OS / Integrati… | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-AUT-001` |
| `PYRA-FR-AUT-002` | MUST | n8n must not replace Master or Agent Runtime as the PYRA orchestrator. | Automation OS / Integrati… | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-AUT-002` |
| `PYRA-FR-AUT-003` | MUST | External integrations must use registered connector interfaces. | Automation OS / Integrati… | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-AUT-003` |
| `PYRA-FR-AUT-004` | MUST | Automation triggers and callbacks must update the appropriate Project OS records. | Automation OS / Integrati… | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-AUT-004` |
| `PYRA-FR-AUT-005` | MUST | Automation definitions and execution history must be persisted. | Automation OS / Integrati… | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-AUT-005` |
| `PYRA-FR-AUT-006` | MUST | Event processing must support validation, deduplication and controlled retries. | Automation OS / Integrati… | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-AUT-006` |
| `PYRA-FR-AUT-007` | MUST | External service failures must not corrupt completed PYRA engineering operations. | Automation OS / Integrati… | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-AUT-007` |
| `PYRA-FR-AUT-008` | MUST | Sensitive external actions must follow configured authorization and approval policies. | Automation OS / Integrati… | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-AUT-008` |
| `PYRA-FR-AUT-009` | MUST | Integration actions and outcomes must be auditable. | Automation OS / Integrati… | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-AUT-009` |
| `PYRA-FR-AUT-010` | SHOULD | Support event-driven, scheduled and manually initiated workflows. | Automation OS / Integrati… | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-AUT-010` |
| `PYRA-FR-AUT-011` | SHOULD | Support integration health monitoring and failure recovery. | Automation OS / Integrati… | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-AUT-011` |
| `PYRA-FR-AUT-012` | SHOULD | Support replaceable workflow execution backends. | Automation OS / Integrati… | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-AUT-012` |
| `PYRA-FR-COM-001` | MUST | All communication channels must preserve user, project, session and approval binding. | Integration Layer | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-COM-001` |
| `PYRA-FR-COM-002` | MUST | Incoming commands must be associated with an authenticated and authorized user. | Integration Layer | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-COM-002` |
| `PYRA-FR-COM-003` | MUST | Communication channels must not independently grant execution permissions. | Integration Layer | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-COM-003` |
| `PYRA-FR-COM-004` | MUST | Approval requests must reference the specific action and workflow requiring approval. | Integration Layer | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-COM-004` |
| `PYRA-FR-GWS-001` | MUST | OAuth tokens must be stored in controlled secret management. | Integration Layer | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-GWS-001` |
| `PYRA-FR-GWS-002` | MUST | Google Workspace permissions must use the narrowest practical OAuth scopes. | Integration Layer | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-GWS-002` |
| `PYRA-FR-GWS-003` | MUST | High-impact Google Workspace operations must require configured authorization. | Integration Layer | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-GWS-003` |
| `PYRA-FR-GWS-004` | SHOULD | Google Workspace connectors should support quota handling and token renewal. | Integration Layer | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-GWS-004` |



### 8.11 Models and coding agents


| ID | Pri | SHALL / obligation | Owner | Impl | Ver | HW | Test |
|---|---|---|---|---|---|---|---|
| `PYRA-FR-MOD-001` | MUST | Master and PYRA-native specialists must access models only through ModelGateway. | ModelGateway | IMPLEMENTED | INCONCLUSIVE | NOT_APPLICABLE | `TC-MOD-001` |
| `PYRA-FR-MOD-002` | MUST | Sensitive data egress must require policy authorization. | ModelGateway | IN_PROGRESS | INCONCLUSIVE | NOT_APPLICABLE | `TC-MOD-002` |
| `PYRA-FR-MOD-003` | MUST | Model selection and fallback must support per-agent profiles. | ModelGateway | IN_PROGRESS | INCONCLUSIVE | NOT_APPLICABLE | `TC-MOD-003` |
| `PYRA-FR-MOD-004` | MUST | Model usage, errors and applicable costs must be traceable. | ModelGateway | IN_PROGRESS | INCONCLUSIVE | NOT_APPLICABLE | `TC-MOD-004` |
| `PYRA-FR-MOD-005` | SHOULD | Local and cloud models should be interchangeable through a common interface. | ModelGateway | IN_PROGRESS | INCONCLUSIVE | NOT_APPLICABLE | `TC-MOD-005` |
| `PYRA-FR-COD-001` | MUST | Coding agents must operate within authorized project workspaces and produce reviewable changes. | Coding Agent Adapter / Ag… | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-COD-001` |
| `PYRA-FR-COD-002` | MUST | Coding agents must use Device Broker for authorized host operations and cannot self-grant L3. | Coding Agent Adapter / Ag… | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-COD-002` |
| `PYRA-FR-COD-003` | MUST | External coding providers must be accessed through a provider-independent adapter. | Coding Agent Adapter / Ag… | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-COD-003` |
| `PYRA-FR-COD-004` | MUST | Agent identity, run identity, project and task references must be recorded. | Coding Agent Adapter / Ag… | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-COD-004` |
| `PYRA-FR-COD-005` | MUST | Coding-agent execution must support status tracking, failure reporting and cancellation where supported. | Coding Agent Adapter / Ag… | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-COD-005` |
| `PYRA-FR-COD-006` | MUST | Provider-generated changes must be reviewed before integration into protected project baselines. | Coding Agent Adapter / Ag… | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-COD-006` |
| `PYRA-FR-COD-007` | MUST | Provider credentials must be securely stored and must not be exposed in prompts or logs. | Coding Agent Adapter / Ag… | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-COD-007` |
| `PYRA-FR-COD-008` | MUST | Provider API availability, rate limits and usage restrictions must be handled. | Coding Agent Adapter / Ag… | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-COD-008` |
| `PYRA-FR-COD-009` | SHOULD | Support local, cloud and authorized self-hosted coding-agent execution. | Coding Agent Adapter / Ag… | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-COD-009` |
| `PYRA-FR-COD-010` | MUST | Coding-agent completion must not automatically imply build, hardware or verification success. | Coding Agent Adapter / Ag… | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-COD-010` |



### 8.12 Frontends and remote access


| ID | Pri | SHALL / obligation | Owner | Impl | Ver | HW | Test |
|---|---|---|---|---|---|---|---|
| `PYRA-FR-FE-001` | MUST | Replacing Mark-LIII must not require a Master rewrite. | Frontend Layer | IMPLEMENTED | INCONCLUSIVE | NOT_APPLICABLE | `TC-FE-001` |
| `PYRA-FR-FE-002` | MUST | Authorized frontends expose projects, agents, tasks, approvals and evidence. | Frontend Layer | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-FE-002` |
| `PYRA-FR-FE-003` | MUST | All frontends use common Master API contracts and consistent Project OS state. | Frontend Layer | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-FE-003` |
| `PYRA-FR-FE-004` | MUST | Frontend disconnection does not terminate accepted backend workflows. | Frontend Layer | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-FE-004` |
| `PYRA-FR-FE-005` | MUST | Reconnected clients can recover workflow state and pending approvals. | Frontend Layer | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-FE-005` |
| `PYRA-FR-FE-006` | MUST | Approval interactions use the central authorization path. | Frontend Layer | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-FE-006` |
| `PYRA-FR-NET-001` | MUST | Privileged APIs require authentication and authorization. | API Gateway / Master | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-NET-001` |
| `PYRA-FR-NET-002` | MUST | Master and internal services remain private behind the API Gateway. | API Gateway / Master | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-NET-002` |
| `PYRA-FR-NET-003` | MUST | Device Broker is never directly exposed to the public internet. | API Gateway / Master | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-NET-003` |
| `PYRA-FR-NET-004` | MUST | Static frontend assets contain no privileged credentials. | API Gateway / Master | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-NET-004` |
| `PYRA-FR-NET-005` | MUST | WebSocket connections enforce authentication and project-level authorization. | API Gateway / Master | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-NET-005` |
| `PYRA-FR-NET-006` | SHOULD | Private remote access supports Tailscale or WireGuard. | API Gateway / Master | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-NET-006` |
| `PYRA-FR-NET-007` | MUST | Remote frontend access and remote worker execution use separate authorization boundaries. | API Gateway / Master | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-NET-007` |



### 8.13 Governance and qualification


| ID | Pri | SHALL / obligation | Owner | Impl | Ver | HW | Test |
|---|---|---|---|---|---|---|---|
| `PYRA-FR-GOV-001` | MUST | Critical design and release decisions require recorded human approval. | Master / Project OS | IN_PROGRESS | INCONCLUSIVE | NOT_APPLICABLE | `TC-GOV-001` |
| `PYRA-FR-GOV-002` | MUST | Audit records reconstruct who performed an action, what changed and why. | Master / Project OS | IN_PROGRESS | INCONCLUSIVE | NOT_APPLICABLE | `TC-GOV-002` |
| `PYRA-FR-GOV-003` | MUST | Incomplete or inconclusive evidence cannot be reported as PASS. | Master / Project OS | IN_PROGRESS | INCONCLUSIVE | NOT_APPLICABLE | `TC-GOV-003` |
| `PYRA-FR-GOV-004` | MUST | Agents cannot approve their own work where independent review is required. | Master / Project OS | IN_PROGRESS | INCONCLUSIVE | NOT_APPLICABLE | `TC-GOV-004` |
| `PYRA-FR-GOV-005` | MUST | Project data access and external data transfer follow project-specific policies. | Master / Project OS | IN_PROGRESS | INCONCLUSIVE | NOT_APPLICABLE | `TC-GOV-005` |
| `PYRA-FR-GOV-006` | MUST | AI agents cannot modify their own authorization or governance policies. | Master / Project OS | IN_PROGRESS | INCONCLUSIVE | NOT_APPLICABLE | `TC-GOV-006` |
| `PYRA-FR-GOV-007` | MUST | Safety-relevant projects record hazards, risks, mitigations and responsible authorities. | Master / Project OS | IN_PROGRESS | INCONCLUSIVE | NOT_APPLICABLE | `TC-GOV-007` |
| `PYRA-FR-GOV-008` | MUST | Formal qualification, certification and release claims require authorized human acceptance and supporting evidence. | Master / Project OS | IN_PROGRESS | INCONCLUSIVE | NOT_APPLICABLE | `TC-GOV-008` |
| `PYRA-FR-GOV-009` | SHOULD | Provide AI impact-assessment workflows aligned with ISO/IEC 42005 concepts. | Master / Project OS | IN_PROGRESS | INCONCLUSIVE | NOT_APPLICABLE | `TC-GOV-009` |
| `PYRA-FR-GOV-010` | SHOULD | Support configurable governance profiles for different engineering domains and organizational requirements. | Master / Project OS | IN_PROGRESS | INCONCLUSIVE | NOT_APPLICABLE | `TC-GOV-010` |
| `PYRA-FR-QUAL-001` | MUST | Project records applicable standards and editions, or an explicit rationale for non-applicability. | Project OS / Engineering OS | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-QUAL-001` |
| `PYRA-FR-QUAL-002` | MUST | Qualification gate transitions require recorded outcomes, reviewers and evidence links. | Project OS / Engineering OS | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-QUAL-002` |
| `PYRA-FR-QUAL-003` | MUST | Non-conformances and corrective actions are traceable through closure. | Project OS / Engineering OS | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-QUAL-003` |
| `PYRA-FR-QUAL-004` | MUST | UI/API cannot claim certification, qualification or compliance from AI or automated checks alone. | Project OS / Engineering OS | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-QUAL-004` |
| `PYRA-FR-QUAL-005` | MUST | Applicable requirements map to design, implementation and verification evidence. | Project OS / Engineering OS | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-QUAL-005` |
| `PYRA-FR-QUAL-006` | MUST | Gate entry and exit criteria are defined and evaluated. | Project OS / Engineering OS | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-QUAL-006` |
| `PYRA-FR-QUAL-007` | MUST | Qualification records identify relevant hardware, firmware, software, tools and test configurations. | Project OS / Engineering OS | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-QUAL-007` |
| `PYRA-FR-QUAL-008` | MUST | Critical reviews record reviewer identity and approval outcome. | Project OS / Engineering OS | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-QUAL-008` |
| `PYRA-FR-QUAL-009` | SHOULD | Support FMEA, hazard analysis, IV&V and tool-assurance workflows. | Project OS / Engineering OS | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-QUAL-009` |
| `PYRA-FR-QUAL-010` | SHOULD | Generate qualification and compliance-support reports from traceable project records. | Project OS / Engineering OS | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-QUAL-010` |



### 8.14 Security, CM, technology governance


| ID | Pri | SHALL / obligation | Owner | Impl | Ver | HW | Test |
|---|---|---|---|---|---|---|---|
| `PYRA-NFR-SEC-001` | MUST | Security deny-path suites remain green as tools and integrations expand. | Device Broker / Master | IMPLEMENTED | PASS | NOT_APPLICABLE | `TC-SEC-001` |
| `PYRA-NFR-SEC-002` | MUST | Accepted design baselines are versioned and can be restored. | Device Broker / Master | IN_PROGRESS | INCONCLUSIVE | NOT_APPLICABLE | `TC-SEC-002` |
| `PYRA-NFR-SEC-003` | MUST | Configuration items are identifiable for every release candidate. | Device Broker / Master | IN_PROGRESS | INCONCLUSIVE | NOT_APPLICABLE | `TC-SEC-003` |
| `PYRA-NFR-SEC-004` | MUST | Privileged operations are authenticated, authorized and audited. | Device Broker / Master | IN_PROGRESS | INCONCLUSIVE | NOT_APPLICABLE | `TC-SEC-004` |
| `PYRA-NFR-SEC-005` | MUST | Agents cannot bypass Broker controls or escalate their permissions. | Device Broker / Master | IN_PROGRESS | INCONCLUSIVE | NOT_APPLICABLE | `TC-SEC-005` |
| `PYRA-NFR-SEC-006` | MUST | Secrets are protected from ordinary prompts, logs and artifacts. | Device Broker / Master | IN_PROGRESS | INCONCLUSIVE | NOT_APPLICABLE | `TC-SEC-006` |
| `PYRA-NFR-SEC-007` | MUST | Project-level access isolation is enforced across agents, tools and workers. | Device Broker / Master | IN_PROGRESS | INCONCLUSIVE | NOT_APPLICABLE | `TC-SEC-007` |
| `PYRA-NFR-SEC-008` | MUST | L3 approvals are operation-bound, expiring and single-use. | Device Broker / Master | IN_PROGRESS | INCONCLUSIVE | NOT_APPLICABLE | `TC-SEC-008` |
| `PYRA-NFR-SEC-009` | MUST | Security-relevant changes and authorization decisions are traceable. | Device Broker / Master | IN_PROGRESS | INCONCLUSIVE | NOT_APPLICABLE | `TC-SEC-009` |
| `PYRA-NFR-SEC-010` | MUST | When PYRA_TOKEN is configured, every privileged Master API request SHALL include a valid bearer token. Requests that omit Authorization SHALL be rejected with HTTP 401. | Master | IN_PROGRESS | FAIL | NOT_APPLICABLE | `TC-SEC-010` |
| `PYRA-NFR-SEC-011` | MUST | Device Broker session records and L3 approval tokens SHALL be persisted such that process restart does not revive consumed tokens and does not silently drop unconsumed unexpired approvals without an auditable EXPIRED or INVALIDATED transition. | Device Broker | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-SEC-011` |
| `PYRA-NFR-CM-001` | MUST | Release candidates identify hardware, firmware, software, documents and toolchain versions. | Project OS | IN_PROGRESS | INCONCLUSIVE | NOT_APPLICABLE | `TC-CM-001` |
| `PYRA-NFR-CM-002` | MUST | Accepted baseline changes retain revision history and review records. | Project OS | IN_PROGRESS | INCONCLUSIVE | NOT_APPLICABLE | `TC-CM-002` |
| `PYRA-NFR-CM-003` | MUST | Build and verification evidence identifies its source revision and execution configuration. | Project OS | IN_PROGRESS | INCONCLUSIVE | NOT_APPLICABLE | `TC-CM-003` |
| `PYRA-NFR-CM-004` | SHOULD | Generate a release configuration manifest from authoritative Project OS records. | Project OS | IN_PROGRESS | INCONCLUSIVE | NOT_APPLICABLE | `TC-CM-004` |
| `PYRA-NFR-TECH-001` | MUST | Every adopted technology has a documented purpose and architectural owner. | Architecture governance | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-TECH-001` |
| `PYRA-NFR-TECH-002` | MUST | Technology adoption records identify version, license and relevant usage restrictions. | Architecture governance | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-TECH-002` |
| `PYRA-NFR-TECH-003` | MUST | Core platform responsibilities are not duplicated by competing orchestration components. | Architecture governance | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-TECH-003` |
| `PYRA-NFR-TECH-004` | MUST | External providers are accessed through replaceable adapters where applicable. | Architecture governance | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-TECH-004` |
| `PYRA-NFR-TECH-005` | MUST | Technology status distinguishes selected, implemented, tested and production-validated capabilities. | Architecture governance | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-TECH-005` |
| `PYRA-NFR-TECH-006` | SHOULD | Technology evaluations include resource, cost, security and maintenance comparisons. | Architecture governance | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-TECH-006` |
| `PYRA-NFR-TECH-007` | SHOULD | Core dependencies and external integrations are periodically reviewed for compatibility and lifecycle changes. | Architecture governance | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-TECH-007` |



### 8.15 New requirements added by this audit


| ID | Pri | SHALL / obligation | Owner | Impl | Ver | HW | Test |
|---|---|---|---|---|---|---|---|
| `PYRA-FR-IFC-001` | MUST | Each internal hop (Frontend→Master, Master→Project OS, Master→Runtime, Master→Eng OS, Eng OS→Broker, Master→ModelGateway) SHALL have a documented request/response schema, authn/authz, timeout, error, and audit rule. | Master / Platform | IN_PROGRESS | INCONCLUSIVE | NOT_APPLICABLE | `TC-IFC-001` |
| `PYRA-FR-SM-001` | MUST | Task state, agent execution state, approval state, Broker operation state, and verification state SHALL be stored as distinct fields. A task SHALL NOT enter VERIFIED unless verification_state is PASS with evidence IDs. | Project OS | IN_PROGRESS | NOT_VERIFIED | NOT_APPLICABLE | `TC-SM-001` |
| `PYRA-FR-SM-002` | MUST | L3 approval SHALL follow REQUESTED, VALIDATED, WAITING_FOR_APPROVAL, APPROVED, EXECUTING, then COMPLETED or FAILED or DENIED or EXPIRED. Duplicate confirm submissions SHALL NOT execute the operation twice. | Master | IMPLEMENTED | INCONCLUSIVE | NOT_VALIDATED | `TC-SM-002` |
| `PYRA-NFR-PERF-001` | SHOULD | Master health and local project-list APIs SHALL have a measured p95 latency recorded by the controller benchmark procedure. Numerical p95 limits remain TBD-PERF-01 until the benchmark is run on the target Pi image. | Operations | PLANNED | NOT_VERIFIED | NOT_APPLICABLE | `TC-PERF-001` |


---

## 9. Functional behavior (implementation rules)

1. Master SHALL invoke specialists only through Agent Runtime.
2. Host/hardware side effects SHALL go through Device Broker.
3. Agents SHALL NOT escalate `max_level` or mint approvals.
4. L3 SHALL require Broker-minted, operation-bound, single-use, expiring approval.
5. Build success SHALL NOT be reported as programmed or verified.
6. Verification PASS SHALL include evidence IDs.
7. AI-generated artifacts SHALL remain Proposed/Generated until review rules say otherwise.
8. Frontend disconnect SHALL NOT delete Project OS workflow state.

---

## 10. Non-functional, performance, TBD

No arbitrary latency/throughput numbers are adopted.

| TBD ID | Topic | Why unknown | Owner | Investigation | Blocks |
|---|---|---|---|---|---|
| TBD-PERF-01 | Master API p95 | No benchmark run | Operations | TC-PERF-001 on Pi image | PERF SHOULD |
| TBD-PERF-02 | Concurrent agents | Runtime not load-tested | Runtime | Load test | NFR concurrency |
| TBD-PERF-03 | Pi always-on RAM set | Baseline OV-6 still open | Operations | Measure Master+Ollama+Broker | Deployment |
| TBD-PERF-04 | Artifact storage growth | No corpus | Project OS | Retention policy | CM |
| TBD-ID-01 | Identity provider | OD-ID-01 | Security | ACR-002 | Multi-FE |
| TBD-VEC-01 | Vector store | OD-VEC-01 | Knowledge OS | PoC | RAG |
| TBD-CUR-01 | Cursor metering | OD-CUR-01 | Coding adapter | Account measurement | COD |
| TBD-MCP-01 | SDK pin v1 vs v2 | PoC not run | Integration | OV-1 | MCP |

Controller vs worker: controller holds Master/Project OS/Broker control plane. KiCad/Docling/heavy builds belong on workers **if ACR-004 is approved**. Until then, do not pretend workers exist.

---

## 11. Interface requirements

See `PYRA_INTERFACE_CONTROL_DOCUMENT.md`. SHALL: typed contracts for HTTP bodies that are currently `dict`; Broker HTTP principal binding; MCP session binding.

---

## 12. Security requirements

See `PYRA_SECURITY_AUTHORIZATION_SPECIFICATION.md`. Frozen invariants remain in force. Known FAILs: SEC-010, DEV-027.

---

## 13. Failure and recovery

See state-machine spec. Master restart SHALL reload `workflow_state` from Project OS (implemented for Phase 7). Broker sessions/approvals currently do **not** survive restart (SEC-011 PLANNED). Worker failure is N/A until workers exist; required behavior when implemented: job BLOCKED, not success.

---

## 14. Deployment

Pi 5 controller. Service wrapper `scripts/pyra-master.sh`. No systemd unit audited as product requirement fulfillment. Details: `PYRA_DEPLOYMENT_OPERATIONS_SPECIFICATION.md`.

---

## 15. Acceptance

Product-level acceptance from v3.0 §20 remains the target gate. Current evidence supports only a subset of control-plane and deny-path claims. Hardware program/verify is **not** accepted.

---

## 16. Open issues register

See review summary and RTM `open_issue`. Unapproved ACRs: ACR-001..004.

---

## 17. Revision history

| Version | Date | Change |
|---|---|---|
| 5.0 | 2026-12-13 | New implementation specification package; split status model; ICD/SM/security/V&V/test/ops; RTM rebuilt; v4.0 46p treated as superseded |

*— End PYRA-SRS-IMPL v5.0 —*
