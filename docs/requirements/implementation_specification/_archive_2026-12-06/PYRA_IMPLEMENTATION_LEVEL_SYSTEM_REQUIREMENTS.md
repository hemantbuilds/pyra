# PYRA — Implementation-Level System Requirements Specification

| Field | Value |
|---|---|
| **Document** | PYRA Implementation-Level System Requirements |
| **Version** | 1.0 |
| **Date** | 2026-12-06 |
| **Status** | Implementation-ready engineering specification |
| **Primary product source** | Drive v3.0 — `PYRA_PRODUCT_DEFINITION_AND_INDUSTRIAL_ENGINEERING_REQUIREMENTS.docx` (`1bMwMtBNPCXIhPMTaDSP-7TYmraJhIhF-`) |
| **Architecture authority** | `docs/architecture/PYRA_ARCHITECTURE_BASELINE.md` v1.0 (frozen 2026-11-10) |
| **Investigation evidence** | Repository audit + `pytest` **256 passed** (2026-12-06, 19.78s) |
| **Companion deliverables** | RTM CSV, Gap Analysis, ADR Register, Research Register, V&V Strategy, Review Summary |

## Document authority and change control

1. Architecture Baseline v1.0 remains the **frozen implementation contract** for ownership and security invariants.
2. Product Definition v3.0 (Drive) defines the **expanded target product**.
3. This specification refines v3.0 into implementable, verifiable requirements. It does **not** silently rewrite Baseline ownership.
4. Conflicts that change frozen ownership, security invariants, or integration contracts require an **Architecture Change Request (ACR)** before implementation.
5. Short-form IDs in Drive sections 10–13 (`DEV-001`, `RAG-001`, …) are normalized herein to `PYRA-FR-*` / `PYRA-NFR-*` while retaining the original ID in the RTM.

### Normative language

- **MUST** — mandatory for conformance to the target product.
- **SHOULD** — required unless a recorded justification exists.
- **COULD** — desirable; not blocking.

### Status codes (implementation)

| Code | Meaning |
|---|---|
| IT | Implemented and tested in documented scope |
| IL | Implemented with known limitations |
| PI | Partially implemented |
| PN | Proposed / not implemented |
| TR | Needs technology PoC |
| HV | Needs hardware validation |
| DI | Designed in Baseline; not implemented |

---

## 0. Repository map (evidence baseline)

| Path | Role |
|---|---|
| `agent-os/master/` | Master API, orchestrator, ModelGateway, Phase 7 engineering workflow |
| `agent-os/project_os/` | Authoritative project state + engineering artifacts |
| `agent-os/agent_runtime/` | Specialist registry/lifecycle (L1 hard cap) |
| `agent-os/device_broker/` | L0–L3 AuthZ, sessions, approvals, tools, audit |
| `agent-os/engineering_os/` | Discovery, bring-up build path via BrokerClient |
| `agent-os/integrations/dot/` | In-process Dot gateway (Mark↔Master) |
| `Mark-LIII/plugins/pyra_dot.py` | Mark frontend plugin (replaceable FE) |
| `tests/` | 256 collected regression tests |
| `scripts/pyra-master.sh` | Service wrapper |
| `configuration/master.env.example` | Host/port/token/Ollama/work-root |

**Default bind:** `127.0.0.1:8765`. **Work root:** `~/PyraWork`.

**Master routes (current):** `/healthz`, `/v1/interact`, `/dot/v1/health`, `/dot/v1/interact`, `/v1/capabilities`, `/v1/projects`, `/v1/projects/active/context`, `/v1/agents`, `/v1/agents/run`, `/broker/v1/tools`, `/broker/v1/call`.

**Broker tools (current):** L0 discovery/read/search/desktop; L1 workspace write + allowlisted command/app launch; L2 `west_build`, `serial_capture_passive`; L3 `program_firmware`, `erase_flash` (session + one-time approval). Flash/erase backends fail-closed until runners injected. Live west/MCU program **not** demonstrated on demo host.

**Specialists (current):** `echo`, `broker_probe`, `research`, `planning`, `requirements`, `architecture`, `hardware_eng`, `firmware_eng`, `verification`, `documentation`.

---

## 1. Executive Summary

### Purpose and scope

PYRA is an AI Engineering Operating System that coordinates specialist agents, persistent project knowledge, deterministic engineering tools, and controlled host/hardware execution across the product lifecycle:

**Idea → Requirements → Research → Architecture → Hardware → Firmware → Simulation → Bring-up → Integration → Verification → Qualification → Documentation → Release.**

Three pillars:

1. **Engineering Intelligence** — planning, decomposition, specialist reasoning, research with citations.
2. **Engineering Execution** — real tools (KiCad, toolchains, Broker-mediated host/lab ops) producing artifacts.
3. **Trust, Verification and Assurance** — evidence, separable review, operation-bound approvals, qualification support without auto-certification.

### Existing implementation findings

Verified by code inspection and pytest (256 passed, 2026-12-06):

- Control plane Mark→Dot→Master→{Project OS, Agent Runtime, Eng OS}→BrokerClient→Device Broker is **Implemented**.
- L0–L3 permission model, session-bound L2, operation-bound L3 approvals are **Implemented** (backends for live flash remain fail-closed / HV).
- Phase 7 multi-stage engineering workflow with WAITING_FOR_APPROVAL resume is **Implemented with restrictions**.
- Knowledge OS, KiCad loop, n8n, official MCP SDK, multi-FE gateway, workers, qualification gates are **Not implemented**.

### Target behavior

Deliver a multi-frontend, evidence-centric engineering OS that preserves Baseline security invariants while expanding Broker capability, engineering lifecycle completeness, Knowledge/MCP/Automation planes, and distributed workers — via ACRs where Baseline ownership/contracts change.

### Component ownership (normative — Baseline retained)

| Component | Owns | Must not own |
|---|---|---|
| Master | Intent, planning, delegation, approval binding, consolidation | Specialist internals, hardware AuthZ |
| Agent Runtime | Registration, lifecycle, contracts | Independent project DB |
| Project OS | Authoritative project/artifact/state | Tool policy |
| Engineering OS | Deterministic eng stages + evidence rules | Uncontrolled host access |
| Device Broker | AuthZ, validate, execute, audit host/hardware | Workflow decisions |
| ModelGateway | Provider routing/profiles/fallback | Project state, tools |
| Knowledge OS *(target, ACR)* | Ingest/index/retrieve/cite | Execution privilege |
| Integration Layer *(target)* | MCP/external connectors | Broker bypass |
| Automation OS | Deterministic n8n workflows | Multi-agent brain |
| Frontends | UX channels | Core state ownership |
| Remote workers *(target, ACR)* | Execution capacity | Independent orchestration authority |


### Functional / NFR requirements — Platform (Section 4)

#### PYRA-FR-PLT-001

| Field | Value |
|---|---|
| Requirement | Core platform operation must be independent of Mark-LIII. |
| Priority | MUST |
| Owner | Master / Platform |
| Status | IL — Master/API/Dot exist; multi-FE/gateway incomplete |
| Acceptance criteria | Master, Project OS and approved interfaces remain usable with Mark-LIII stopped. |
| Verification | Test / Partial |
| Evidence | tests/ 256 passed 2026-12-06 |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-PLT-002

| Field | Value |
|---|---|
| Requirement | All frontends must use a common authoritative Project OS. |
| Priority | MUST |
| Owner | Master / Platform |
| Status | IL — Master/API/Dot exist; multi-FE/gateway incomplete |
| Acceptance criteria | A project created through one interface is available through another, subject to access permissions. |
| Verification | Test / Partial |
| Evidence | tests/ 256 passed 2026-12-06 |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-PLT-003

| Field | Value |
|---|---|
| Requirement | Critical engineering results must be evidence-backed. |
| Priority | MUST |
| Owner | Master / Platform |
| Status | IL — Master/API/Dot exist; multi-FE/gateway incomplete |
| Acceptance criteria | A verification result cannot be marked PASS without linked evidence and applicable acceptance criteria. |
| Verification | Test / Partial |
| Evidence | tests/ 256 passed 2026-12-06 |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-PLT-004

| Field | Value |
|---|---|
| Requirement | Host and hardware side effects must be controlled by Device Broker. |
| Priority | MUST |
| Owner | Master / Platform |
| Status | IL — Master/API/Dot exist; multi-FE/gateway incomplete |
| Acceptance criteria | No specialist or external integration can perform privileged operations through an alternative path. |
| Verification | Test / Partial |
| Evidence | tests/ 256 passed 2026-12-06 |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-PLT-005

| Field | Value |
|---|---|
| Requirement | Subsystems must communicate through defined interfaces. |
| Priority | MUST |
| Owner | Master / Platform |
| Status | PN — Target platform extensions |
| Acceptance criteria | Component interactions can be tested without depending on internal implementation details of unrelated subsystems. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-PLT-006

| Field | Value |
|---|---|
| Requirement | Project data and execution evidence must maintain project identity and traceability. |
| Priority | MUST |
| Owner | Master / Platform |
| Status | PN — Target platform extensions |
| Acceptance criteria | Artifacts and operation records identify their originating project and associated task where applicable. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-PLT-007

| Field | Value |
|---|---|
| Requirement | The platform must support authenticated remote workers. |
| Priority | MUST |
| Owner | Master / Platform |
| Status | PN — Target platform extensions |
| Acceptance criteria | Worker jobs are authenticated, scoped and auditable; unavailable workers do not produce false success. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-PLT-008

| Field | Value |
|---|---|
| Requirement | Authorization must be independent of AI-generated recommendations. |
| Priority | MUST |
| Owner | Master / Platform |
| Status | PN — Target platform extensions |
| Acceptance criteria | Model output cannot grant permissions, approve its own operations or modify Broker policy. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-PLT-009

| Field | Value |
|---|---|
| Requirement | Core services must support controlled recovery. |
| Priority | MUST |
| Owner | Master / Platform |
| Status | PN — Target platform extensions |
| Acceptance criteria | Restarting a service does not silently lose persisted project state or incorrectly complete interrupted work. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-PLT-010

| Field | Value |
|---|---|
| Requirement | Engineering workloads should be deployable independently of the central controller. |
| Priority | SHOULD |
| Owner | Master / Platform |
| Status | PN — Target platform extensions |
| Acceptance criteria | Heavy workloads can execute on suitable workers while the central project authority remains on PYRA. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.


---

## 2. Product Vision and Scope

### Purpose

Define in-scope lifecycle management and explicit non-goals so implementation does not reinvent EDA/toolchains or create a second orchestration brain.

### Target behavior

- In scope: frontend-independent Master; multi-agent least-privilege engineering; real KiCad/firmware/test artifacts; Broker host/lab access; RAG/MCP/n8n/GWS/Telegram/WhatsApp with license/cost honesty; AI governance and industrial qualification *support*.
- Out of scope: replacing certified toolchains; n8n/LangGraph/MCP as Master; unrestricted model root; Mark-bound product identity; privileged APIs on static GitHub Pages; claiming certification from automation alone.

### Architecture constraints

Retain Baseline principles 1–18 except where an approved ACR explicitly changes Mark-as-sole-UI product identity and introduces Knowledge OS / Gateway / Workers.

### Open questions

- OD-FE-01 Web UI stack; OD-ID-01 identity provider; calendar-free roadmap streams A–I (see §22).

---

## 3. Existing System and Implementation Status

### Evidence summary

| Area | Status | Evidence |
|---|---|---|
| Master + Dot HTTP | IT/IL | `master/api.py`, tests/master |
| Project OS | IT | `project_os/*`, tests/project_os |
| Agent Runtime + 10 agents | IL | L1 cap; eng specialists often deterministic |
| ModelGateway | IL | Ollama invoke; LiteLLM deferred |
| Device Broker L0–L3 | IL | tests/device_broker + phase7 L3; flash backends fail-closed |
| Engineering OS discovery/build | IL | tests/engineering_os; live west HV |
| Phase 7 workflow | IL | `master/engineering_workflow.py`, tests/phase7 |
| Official MCP SDK | TR | Custom MCP only; OV-1 open |
| Knowledge/RAG | PN | No code |
| KiCad/CopperPilot | PN/TR | No code |
| n8n/Telegram/WA/GWS | PN | No integration |
| Workers | PN | No code |
| Physical program/verify | HV | Not demonstrated |

### Doc drift (not ACR)

Baseline §11.1 and OV-2/OV-5 still claim specialists/L2/L3/approvals “not yet”; **code and Phase 6–7 reports supersede**. Prefer phase reports + this specification for implementation truth. Update Baseline narrative via documentation ACR/errata.



---

## 4. Target System Architecture

### Purpose

Define subsystem boundaries, dependency direction, and platform requirements without duplicating ownership.

### Target interaction flow

```text
Frontends (Mark | Web | CLI | Telegram | WhatsApp | MCP clients)
        │ AuthN/AuthZ
        ▼
API Gateway + Notification Hub ──► Master ──► ModelGateway
                                   │
        ┌──────────────┬───────────┼───────────┬──────────────┐
        ▼              ▼           ▼           ▼              ▼
   Project OS    Agent Runtime  Eng OS   Knowledge OS   Automation OS
        │              │           │
        │              ▼           ▼
        │         BrokerClient ──► Device Broker ◄── MCP adapter
        │                              │
        └──── artifacts / evidence ────┴──► Host | Probes | Workers
```

### ACR required for

- API Gateway / Notification Hub as distinct deployable
- Knowledge OS as owned subsystem
- Worker plane as first-class remote execution
- Multi-frontend product identity (Mark becomes one FE)

### Interfaces (current + target)

| Interface | Current | Target |
|---|---|---|
| Master REST | Implemented (local token) | Authenticated multi-FE + WS notifications |
| BrokerClient | Implemented in-process | Same internal path; remote via worker adapter |
| MCP | Custom stdio subset | Official SDK client+server; Broker-mediated effects |
| Project OS FS/SQLite | Implemented | Extended schemas for reqs/BOM/qual/RAG pointers |


### Functional / NFR requirements — Platform requirements (detail)

#### PYRA-FR-PLT-001

| Field | Value |
|---|---|
| Requirement | Core platform operation must be independent of Mark-LIII. |
| Priority | MUST |
| Owner | Master / Platform |
| Status | IL — Master/API/Dot exist; multi-FE/gateway incomplete |
| Acceptance criteria | Master, Project OS and approved interfaces remain usable with Mark-LIII stopped. |
| Verification | Test / Partial |
| Evidence | tests/ 256 passed 2026-12-06 |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-PLT-002

| Field | Value |
|---|---|
| Requirement | All frontends must use a common authoritative Project OS. |
| Priority | MUST |
| Owner | Master / Platform |
| Status | IL — Master/API/Dot exist; multi-FE/gateway incomplete |
| Acceptance criteria | A project created through one interface is available through another, subject to access permissions. |
| Verification | Test / Partial |
| Evidence | tests/ 256 passed 2026-12-06 |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-PLT-003

| Field | Value |
|---|---|
| Requirement | Critical engineering results must be evidence-backed. |
| Priority | MUST |
| Owner | Master / Platform |
| Status | IL — Master/API/Dot exist; multi-FE/gateway incomplete |
| Acceptance criteria | A verification result cannot be marked PASS without linked evidence and applicable acceptance criteria. |
| Verification | Test / Partial |
| Evidence | tests/ 256 passed 2026-12-06 |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-PLT-004

| Field | Value |
|---|---|
| Requirement | Host and hardware side effects must be controlled by Device Broker. |
| Priority | MUST |
| Owner | Master / Platform |
| Status | IL — Master/API/Dot exist; multi-FE/gateway incomplete |
| Acceptance criteria | No specialist or external integration can perform privileged operations through an alternative path. |
| Verification | Test / Partial |
| Evidence | tests/ 256 passed 2026-12-06 |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-PLT-005

| Field | Value |
|---|---|
| Requirement | Subsystems must communicate through defined interfaces. |
| Priority | MUST |
| Owner | Master / Platform |
| Status | PN — Target platform extensions |
| Acceptance criteria | Component interactions can be tested without depending on internal implementation details of unrelated subsystems. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-PLT-006

| Field | Value |
|---|---|
| Requirement | Project data and execution evidence must maintain project identity and traceability. |
| Priority | MUST |
| Owner | Master / Platform |
| Status | PN — Target platform extensions |
| Acceptance criteria | Artifacts and operation records identify their originating project and associated task where applicable. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-PLT-007

| Field | Value |
|---|---|
| Requirement | The platform must support authenticated remote workers. |
| Priority | MUST |
| Owner | Master / Platform |
| Status | PN — Target platform extensions |
| Acceptance criteria | Worker jobs are authenticated, scoped and auditable; unavailable workers do not produce false success. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-PLT-008

| Field | Value |
|---|---|
| Requirement | Authorization must be independent of AI-generated recommendations. |
| Priority | MUST |
| Owner | Master / Platform |
| Status | PN — Target platform extensions |
| Acceptance criteria | Model output cannot grant permissions, approve its own operations or modify Broker policy. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-PLT-009

| Field | Value |
|---|---|
| Requirement | Core services must support controlled recovery. |
| Priority | MUST |
| Owner | Master / Platform |
| Status | PN — Target platform extensions |
| Acceptance criteria | Restarting a service does not silently lose persisted project state or incorrectly complete interrupted work. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-PLT-010

| Field | Value |
|---|---|
| Requirement | Engineering workloads should be deployable independently of the central controller. |
| Priority | SHOULD |
| Owner | Master / Platform |
| Status | PN — Target platform extensions |
| Acceptance criteria | Heavy workloads can execute on suitable workers while the central project authority remains on PYRA. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.


### Platform requirement notes (implementation)

- **PYRA-FR-PLT-001:** Acceptance test: stop Mark process; `GET /healthz` and `POST /v1/interact` succeed.
- **PYRA-FR-PLT-004:** Contract test: no Agent Runtime path invokes host mutation without BrokerClient; MCP tools that mutate must call Broker.

---

## 5. Master and Multi-Agent Architecture

### Existing findings

- `Orchestrator.handle` classifies intent and dispatches capability handlers.
- Engineering workflow stage machine persists `workflow_state` and pauses at L3 `NeedsConfirm`.
- Agent Runtime registers contracts; `PHASE_MAX_LEVEL = "L1"` — agents cannot exercise L2/L3 even if Broker would allow Engineering OS.
- Generation vs independent review for PCB is **not** implemented as separate agent IDs.

### Target agent roster

| Agent | Role | Status |
|---|---|---|
| project_mgr | Plans/milestones | Extend `planning` |
| research | Cited research | Implemented |
| requirements | Req analysis/traceability | Implemented/extend |
| systems | Architecture/ICDs | Extend `architecture` |
| hardware | Electronics | Extend `hardware_eng` |
| sourcing | Datasheets/BOM | Mode or agent (PN) |
| pcb / pcb_review | KiCad edit / independent review | PN — separable |
| firmware | FW in repos | Extend `firmware_eng` |
| simulation | SPICE/digital evidence | PN |
| bringup | Discovery/first power | Eng OS + agent |
| verification | Evidence-gated PASS/FAIL | Implemented/extend |
| documentation | Reports | Implemented |
| automation | n8n/GWS briefs | PN |
| code | Coding-agent adapter | PN |

### Agent state model

`CREATED → PLANNED → READY → RUNNING → (BLOCKED | WAITING_FOR_APPROVAL) → (FAILED | CANCELLED | COMPLETED) → VERIFIED`

A fluent agent message alone is insufficient for COMPLETED/VERIFIED.


### Functional / NFR requirements — Master and Agents

#### PYRA-FR-MAS-001

| Field | Value |
|---|---|
| Requirement | Interpret user objectives using deterministic intent rules and model-based reasoning with defined fallback behaviour. |
| Priority | MUST |
| Owner | Master |
| Status | IL — Orchestrator + eng workflow + approvals; richer planning partial |
| Acceptance criteria | Model unavailability does not bypass workflow validation or authorization. |
| Verification | Test / Partial |
| Evidence | tests/ 256 passed 2026-12-06 |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-MAS-002

| Field | Value |
|---|---|
| Requirement | Decompose objectives into persistent work breakdown structures and tasks. |
| Priority | MUST |
| Owner | Master |
| Status | IL — Orchestrator + eng workflow + approvals; richer planning partial |
| Acceptance criteria | Tasks, dependencies, ownership and status are stored in Project OS. |
| Verification | Test / Partial |
| Evidence | tests/ 256 passed 2026-12-06 |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-MAS-003

| Field | Value |
|---|---|
| Requirement | Invoke specialists exclusively through Agent Runtime. |
| Priority | MUST |
| Owner | Master |
| Status | IL — Orchestrator + eng workflow + approvals; richer planning partial |
| Acceptance criteria | All specialist executions have registered agent identities and execution records. |
| Verification | Test / Partial |
| Evidence | tests/ 256 passed 2026-12-06 |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-MAS-004

| Field | Value |
|---|---|
| Requirement | Coordinate authenticated approval workflows for sensitive operations. |
| Priority | MUST |
| Owner | Master |
| Status | IL — Orchestrator + eng workflow + approvals; richer planning partial |
| Acceptance criteria | Workflow enters WAITING_FOR_APPROVAL and resumes only after valid approval. |
| Verification | Test / Partial |
| Evidence | tests/ 256 passed 2026-12-06 |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-MAS-005

| Field | Value |
|---|---|
| Requirement | Recover interrupted workflows from persistent project state. |
| Priority | MUST |
| Owner | Master |
| Status | IL — Orchestrator + eng workflow + approvals; richer planning partial |
| Acceptance criteria | Restart does not silently lose tasks, duplicate sensitive operations or falsely complete work. |
| Verification | Test / Partial |
| Evidence | tests/ 256 passed 2026-12-06 |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-MAS-006

| Field | Value |
|---|---|
| Requirement | Validate specialist outputs against task acceptance criteria. |
| Priority | MUST |
| Owner | Master |
| Status | PI — Master extensions |
| Acceptance criteria | Invalid or incomplete outputs cannot be accepted as completed results. |
| Verification | Test / Partial |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-MAS-007

| Field | Value |
|---|---|
| Requirement | Support sequential and parallel task execution according to dependencies. |
| Priority | MUST |
| Owner | Master |
| Status | PI — Master extensions |
| Acceptance criteria | A dependent task cannot start before its required inputs are available and accepted. |
| Verification | Test / Partial |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-MAS-008

| Field | Value |
|---|---|
| Requirement | Maintain an auditable record of delegation and orchestration decisions. |
| Priority | MUST |
| Owner | Master |
| Status | PI — Master extensions |
| Acceptance criteria | Each task records its origin, assigned specialist, status and resulting artifacts. |
| Verification | Test / Partial |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-MAS-009

| Field | Value |
|---|---|
| Requirement | Support specialist reassignment and controlled retries. |
| Priority | SHOULD |
| Owner | Master |
| Status | PI — Master extensions |
| Acceptance criteria | Failed tasks can be reassigned or retried without losing previous execution evidence. |
| Verification | Test / Partial |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-AGT-001

| Field | Value |
|---|---|
| Requirement | Maintain a registry of specialist contracts and capabilities. |
| Priority | MUST |
| Owner | Agent Runtime |
| Status | IL — Registry/contracts/L1 BrokerClient; L2/L3 capped |
| Acceptance criteria | Registry exposes each agent's responsibility, inputs, outputs, tools and maximum permission level. |
| Verification | Test / Partial |
| Evidence | tests/ 256 passed 2026-12-06 |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-AGT-002

| Field | Value |
|---|---|
| Requirement | Restrict tool execution to explicitly permitted interfaces and BrokerClient policies. |
| Priority | MUST |
| Owner | Agent Runtime |
| Status | IL — Registry/contracts/L1 BrokerClient; L2/L3 capped |
| Acceptance criteria | Unauthorized tool requests are rejected and audited. |
| Verification | Test / Partial |
| Evidence | tests/ 256 passed 2026-12-06 |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-AGT-003

| Field | Value |
|---|---|
| Requirement | Associate generated artifacts with agent, task and version identifiers. |
| Priority | MUST |
| Owner | Agent Runtime |
| Status | IL — Registry/contracts/L1 BrokerClient; L2/L3 capped |
| Acceptance criteria | Artifact records contain agent_id, task_id and revision information. |
| Verification | Test / Partial |
| Evidence | tests/ 256 passed 2026-12-06 |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-AGT-004

| Field | Value |
|---|---|
| Requirement | Separate generation and independent review roles for critical hardware outputs. |
| Priority | MUST |
| Owner | Agent Runtime |
| Status | PN — pcb_review role not registered |
| Acceptance criteria | Review records identify a distinct reviewer identity. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-AGT-005

| Field | Value |
|---|---|
| Requirement | Prevent conflicting parallel modifications to shared artifacts. |
| Priority | SHOULD |
| Owner | Agent Runtime |
| Status | PI — Agent contract extensions |
| Acceptance criteria | Artifact ownership, locking or version-conflict detection prevents silent overwrites. |
| Verification | Test / Partial |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-AGT-006

| Field | Value |
|---|---|
| Requirement | Validate agent outputs against declared output contracts. |
| Priority | MUST |
| Owner | Agent Runtime |
| Status | PI — Agent contract extensions |
| Acceptance criteria | Missing mandatory fields or invalid output structures are rejected. |
| Verification | Test / Partial |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-AGT-007

| Field | Value |
|---|---|
| Requirement | Support controlled termination, timeout and failure reporting. |
| Priority | MUST |
| Owner | Agent Runtime |
| Status | PI — Agent contract extensions |
| Acceptance criteria | Failed or terminated executions retain their status and available evidence. |
| Verification | Test / Partial |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-AGT-008

| Field | Value |
|---|---|
| Requirement | Prevent agents from escalating their own permissions or modifying authorization policy. |
| Priority | MUST |
| Owner | Agent Runtime |
| Status | IT — Agent Runtime hard-caps L1; deny escalation tested |
| Acceptance criteria | Permission changes require the designated platform authorization process. |
| Verification | Test / Passed |
| Evidence | tests/ 256 passed 2026-12-06 |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-AGT-009

| Field | Value |
|---|---|
| Requirement | Support reusable specialist modes for overlapping technical disciplines. |
| Priority | SHOULD |
| Owner | Agent Runtime |
| Status | PI — Agent contract extensions |
| Acceptance criteria | New modes can be registered without unnecessary duplication of agent ownership. |
| Verification | Test / Partial |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.


---

## 6. Complete Engineering Lifecycle

### Stage model (target)

`Intake → Requirements → Research/Feasibility → System Architecture → Hardware (Research/Design/Review) → Firmware → Simulation → Bring-up → Build → Program (approved) → Integrate → Verify → Qualify → Document → Release`

### Current Phase 7 mapping

`planning → requirements → architecture → hardware → firmware → implementation_build → verification_plan → awaiting_programming_approval → programming → verification_report → documentation → complete`

Gaps vs target: no formal KiCad HW stages, no simulation stage, no qualification gates, limited requirement ID/trace schema.


### Functional / NFR requirements — Engineering lifecycle

#### PYRA-FR-ENG-001

| Field | Value |
|---|---|
| Requirement | A natural-language objective shall create a project record and an initial WBS. |
| Priority | MUST |
| Owner | Engineering OS / Project OS |
| Status | PI — Phase7 WBS/artifacts partial; formal req IDs incomplete |
| Acceptance criteria | Observable behavior satisfies: A natural-language objective shall create a project record and an initial WBS. |
| Verification | Test / Partial |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-ENG-002

| Field | Value |
|---|---|
| Requirement | Critical information gaps shall trigger clarification before affected design decisions or irreversible operations. |
| Priority | MUST |
| Owner | Engineering OS / Project OS |
| Status | PI — Phase7 WBS/artifacts partial; formal req IDs incomplete |
| Acceptance criteria | Observable behavior satisfies: Critical information gaps shall trigger clarification before affected design decisions or irreversible operations. |
| Verification | Test / Partial |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-ENG-003

| Field | Value |
|---|---|
| Requirement | Requirements shall have unique IDs, acceptance criteria, verification methods and lifecycle status. |
| Priority | MUST |
| Owner | Engineering OS / Project OS |
| Status | PI — Phase7 WBS/artifacts partial; formal req IDs incomplete |
| Acceptance criteria | Observable behavior satisfies: Requirements shall have unique IDs, acceptance criteria, verification methods and lifecycle status. |
| Verification | Test / Partial |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-ENG-004

| Field | Value |
|---|---|
| Requirement | Requirements shall be traceable to architecture, design, implementation, tests and verification evidence. |
| Priority | MUST |
| Owner | Engineering OS / Project OS |
| Status | PI — Phase7 WBS/artifacts partial; formal req IDs incomplete |
| Acceptance criteria | Observable behavior satisfies: Requirements shall be traceable to architecture, design, implementation, tests and verification evidence. |
| Verification | Test / Partial |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-ENG-005

| Field | Value |
|---|---|
| Requirement | Changes to requirements or ICDs shall create impact-analysis tasks. |
| Priority | SHOULD |
| Owner | Engineering OS / Project OS |
| Status | PI — Lifecycle partially in engineering_workflow |
| Acceptance criteria | Observable behavior satisfies: Changes to requirements or ICDs shall create impact-analysis tasks. |
| Verification | Test / Partial |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-ENG-006

| Field | Value |
|---|---|
| Requirement | Lifecycle stages shall support dependencies, parallel execution and feedback to earlier stages. |
| Priority | MUST |
| Owner | Engineering OS / Project OS |
| Status | PI — Lifecycle partially in engineering_workflow |
| Acceptance criteria | Observable behavior satisfies: Lifecycle stages shall support dependencies, parallel execution and feedback to earlier stages. |
| Verification | Test / Partial |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-ENG-007

| Field | Value |
|---|---|
| Requirement | Each configured stage shall define its required inputs, expected outputs and completion criteria. |
| Priority | MUST |
| Owner | Engineering OS / Project OS |
| Status | PI — Lifecycle partially in engineering_workflow |
| Acceptance criteria | Observable behavior satisfies: Each configured stage shall define its required inputs, expected outputs and completion criteria. |
| Verification | Test / Partial |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-ENG-008

| Field | Value |
|---|---|
| Requirement | Acceptance of critical engineering baselines shall require the designated human approval. |
| Priority | MUST |
| Owner | Engineering OS / Project OS |
| Status | PI — Lifecycle partially in engineering_workflow |
| Acceptance criteria | Observable behavior satisfies: Acceptance of critical engineering baselines shall require the designated human approval. |
| Verification | Test / Partial |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-ENG-009

| Field | Value |
|---|---|
| Requirement | Changes to baselined artifacts shall retain revision history and identify affected downstream artifacts and tests. |
| Priority | MUST |
| Owner | Engineering OS / Project OS |
| Status | PI — Lifecycle partially in engineering_workflow |
| Acceptance criteria | Observable behavior satisfies: Changes to baselined artifacts shall retain revision history and identify affected downstream artifacts and tests. |
| Verification | Test / Partial |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-ENG-010

| Field | Value |
|---|---|
| Requirement | Stage completion and release decisions shall be supported by recorded artifacts and evidence. |
| Priority | MUST |
| Owner | Engineering OS / Project OS |
| Status | PI — Lifecycle partially in engineering_workflow |
| Acceptance criteria | Stage gates |
| Verification | Test / Partial |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-ENG-011

| Field | Value |
|---|---|
| Requirement | Engineering artifacts shall be stored within the relevant Project OS workspace. |
| Priority | MUST |
| Owner | Engineering OS / Project OS |
| Status | PI — Lifecycle partially in engineering_workflow |
| Acceptance criteria | Observable behavior satisfies: Engineering artifacts shall be stored within the relevant Project OS workspace. |
| Verification | Test / Partial |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-ENG-012

| Field | Value |
|---|---|
| Requirement | Artifacts shall retain identity, type, revision, owner, status and creation/modification history. |
| Priority | MUST |
| Owner | Engineering OS / Project OS |
| Status | PI — Lifecycle partially in engineering_workflow |
| Acceptance criteria | Observable behavior satisfies: Artifacts shall retain identity, type, revision, owner, status and creation/modification history. |
| Verification | Test / Partial |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-ENG-013

| Field | Value |
|---|---|
| Requirement | Artifacts shall support traceability to related requirements, tasks, decisions and verification evidence. |
| Priority | MUST |
| Owner | Engineering OS / Project OS |
| Status | PI — Lifecycle partially in engineering_workflow |
| Acceptance criteria | Observable behavior satisfies: Artifacts shall support traceability to related requirements, tasks, decisions and verification evidence. |
| Verification | Test / Partial |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-ENG-014

| Field | Value |
|---|---|
| Requirement | Editable diagram sources, including Mermaid or PlantUML, shall be retained alongside rendered diagrams. |
| Priority | MUST |
| Owner | Engineering OS / Project OS |
| Status | PI — Lifecycle partially in engineering_workflow |
| Acceptance criteria | Observable behavior satisfies: Editable diagram sources, including Mermaid or PlantUML, shall be retained alongside rendered diagrams. |
| Verification | Test / Partial |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-ENG-015

| Field | Value |
|---|---|
| Requirement | Changes to an accepted artifact shall create a new revision rather than silently replacing the accepted baseline. |
| Priority | MUST |
| Owner | Engineering OS / Project OS |
| Status | PI — Lifecycle partially in engineering_workflow |
| Acceptance criteria | 6.3 Task Lifecycle and State Management |
| Verification | Test / Partial |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-ENG-016

| Field | Value |
|---|---|
| Requirement | Every task shall have a persistent ID, owner, status, inputs, expected outputs and acceptance criteria. |
| Priority | MUST |
| Owner | Engineering OS / Project OS |
| Status | PI — Lifecycle partially in engineering_workflow |
| Acceptance criteria | Observable behavior satisfies: Every task shall have a persistent ID, owner, status, inputs, expected outputs and acceptance criteria. |
| Verification | Test / Partial |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-ENG-017

| Field | Value |
|---|---|
| Requirement | Task transitions shall be validated against permitted state transitions. |
| Priority | MUST |
| Owner | Engineering OS / Project OS |
| Status | PI — Lifecycle partially in engineering_workflow |
| Acceptance criteria | Observable behavior satisfies: Task transitions shall be validated against permitted state transitions. |
| Verification | Test / Partial |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-ENG-018

| Field | Value |
|---|---|
| Requirement | Task state, execution history, failure details and approval records shall persist across Master restarts. |
| Priority | MUST |
| Owner | Engineering OS / Project OS |
| Status | PI — Lifecycle partially in engineering_workflow |
| Acceptance criteria | Observable behavior satisfies: Task state, execution history, failure details and approval records shall persist across Master restarts. |
| Verification | Test / Partial |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-ENG-019

| Field | Value |
|---|---|
| Requirement | A task shall not be marked VERIFIED solely on the basis of an agent's completion message. |
| Priority | MUST |
| Owner | Engineering OS / Project OS |
| Status | PI — Lifecycle partially in engineering_workflow |
| Acceptance criteria | Observable behavior satisfies: A task shall not be marked VERIFIED solely on the basis of an agent's completion message. |
| Verification | Test / Partial |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-ENG-020

| Field | Value |
|---|---|
| Requirement | Verification shall reference the applicable acceptance criteria and supporting evidence. |
| Priority | MUST |
| Owner | Engineering OS / Project OS |
| Status | PI — Lifecycle partially in engineering_workflow |
| Acceptance criteria | Observable behavior satisfies: Verification shall reference the applicable acceptance criteria and supporting evidence. |
| Verification | Test / Partial |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-ENG-021

| Field | Value |
|---|---|
| Requirement | Failed, blocked and interrupted tasks shall retain their execution history and available outputs. |
| Priority | MUST |
| Owner | Engineering OS / Project OS |
| Status | PI — Lifecycle partially in engineering_workflow |
| Acceptance criteria | Observable behavior satisfies: Failed, blocked and interrupted tasks shall retain their execution history and available outputs. |
| Verification | Test / Partial |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-ENG-022

| Field | Value |
|---|---|
| Requirement | Reopened tasks shall identify the triggering change, failure or verification result. |
| Priority | MUST |
| Owner | Engineering OS / Project OS |
| Status | PI — Lifecycle partially in engineering_workflow |
| Acceptance criteria | Completion principle: PYRA distinguishes between work being generated, work being executed successfully and an engineering result being verified. These are separate states and shall not be treated as interchangeable. |
| Verification | Test / Partial |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.


---

## 7. Hardware Design (CopperPilot-inspired pattern)

### Technical findings

- Official CopperPilot docs organize **Research / Design / Review / Run** inside real EDA projects. PYRA adopts the *capability pattern*; CopperPilot commercial agent is **Optional**.
- **Core:** KiCad + `kicad-cli` + ngspice.
- `kicad-cli sch erc` / `pcb drc` support `--format json` and `--exit-code-violations` (exit 0 clean, 5 violations) per KiCad CLI docs (accessed 2026-12-06).
- ERC/DRC PASS ≠ electrically correct design; vocabulary must distinguish tool-validated vs human-approved.

### Ownership

Engineering OS owns deterministic KiCad/ERC/DRC/SPICE invocations via Device Broker on workers. `pcb` generates; `pcb_review` independently reviews.


### Functional / NFR requirements — Hardware design

#### PYRA-FR-HW-001

| Field | Value |
|---|---|
| Requirement | Work with real KiCad project files inside the project workspace. |
| Priority | MUST |
| Owner | Engineering OS / hardware specialists |
| Status | PN — No KiCad path implemented |
| Acceptance criteria | Open and edit .kicad_sch and .kicad_pcb through a controlled worker. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-HW-002

| Field | Value |
|---|---|
| Requirement | Hardware research shall retain source references. |
| Priority | MUST |
| Owner | Engineering OS / hardware specialists |
| Status | PN — No KiCad path implemented |
| Acceptance criteria | Datasheets, application notes and errata references are recorded in research and BOM artifacts. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-HW-003

| Field | Value |
|---|---|
| Requirement | Design modifications shall produce reviewable change sets. |
| Priority | MUST |
| Owner | Engineering OS / hardware specialists |
| Status | PN — No KiCad path implemented |
| Acceptance criteria | Engineer can inspect, accept or reject changes before baseline update. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-HW-004

| Field | Value |
|---|---|
| Requirement | Execute ERC and DRC using kicad-cli. |
| Priority | MUST |
| Owner | Engineering OS / hardware specialists |
| Status | PN — No KiCad path implemented |
| Acceptance criteria | Exit codes and generated reports are retained in Project OS. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-HW-005

| Field | Value |
|---|---|
| Requirement | ERC/DRC PASS shall not be represented as proof of design correctness. |
| Priority | MUST |
| Owner | Engineering OS / hardware specialists |
| Status | PN — No KiCad path implemented |
| Acceptance criteria | Tool validation, engineering review and prototype validation have separate statuses. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-HW-006

| Field | Value |
|---|---|
| Requirement | Critical hardware design generation and independent review shall be separable. |
| Priority | MUST |
| Owner | Engineering OS / hardware specialists |
| Status | PN — No KiCad path implemented |
| Acceptance criteria | Review records identify distinct generation and review agent/mode identities. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-HW-007

| Field | Value |
|---|---|
| Requirement | Support an optional CopperPilot backend through a defined integration interface. |
| Priority | SHOULD |
| Owner | Engineering OS / hardware specialists |
| Status | PN — No KiCad path implemented |
| Acceptance criteria | Native KiCad workflows continue to function without CopperPilot. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-HW-008

| Field | Value |
|---|---|
| Requirement | Component selection shall consider applicable electrical, thermal, mechanical and environmental constraints. |
| Priority | MUST |
| Owner | Engineering OS / hardware specialists |
| Status | PN — No KiCad path implemented |
| Acceptance criteria | Component evaluation records identify applicable constraints, datasheet limits and selection rationale. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-HW-009

| Field | Value |
|---|---|
| Requirement | Component symbols, footprints and associated library references shall be traceable. |
| Priority | MUST |
| Owner | Engineering OS / hardware specialists |
| Status | PN — No KiCad path implemented |
| Acceptance criteria | Design artifacts identify the selected library items and their sources or revisions. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-HW-010

| Field | Value |
|---|---|
| Requirement | Power architecture checks shall consider operating voltage, nominal and peak current, power dissipation and design margins where applicable. |
| Priority | MUST |
| Owner | Engineering OS / hardware specialists |
| Status | PN — No KiCad path implemented |
| Acceptance criteria | Power-budget artifacts contain calculated values, assumptions and identified violations. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-HW-011

| Field | Value |
|---|---|
| Requirement | PCB review shall consider applicable electrical, layout and manufacturing constraints. |
| Priority | MUST |
| Owner | Engineering OS / hardware specialists |
| Status | PN — No KiCad path implemented |
| Acceptance criteria | Review findings identify affected design objects and applicable constraints. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-HW-012

| Field | Value |
|---|---|
| Requirement | Hardware design changes shall be revision-controlled and reversible. |
| Priority | MUST |
| Owner | Engineering OS / hardware specialists |
| Status | PN — No KiCad path implemented |
| Acceptance criteria | Accepted baseline remains unchanged until approval; previous revisions and change sets remain accessible. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-HW-013

| Field | Value |
|---|---|
| Requirement | Simulation outputs shall retain model references, configuration and assumptions. |
| Priority | MUST |
| Owner | Engineering OS / hardware specialists |
| Status | PN — No KiCad path implemented |
| Acceptance criteria | Results identify the model, input configuration, tool version and execution outcome. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-HW-014

| Field | Value |
|---|---|
| Requirement | Prototype validation shall reference the tested hardware revision. |
| Priority | MUST |
| Owner | Engineering OS / hardware specialists |
| Status | PN — No KiCad path implemented |
| Acceptance criteria | Test records identify the board revision, test configuration, measurements and result. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.


---

## 8. Firmware and Software Development

### Existing findings

- Firmware *design* artifacts produced by `firmware_eng`.
- L2 `west_build` path exists; PlatformIO detection only.
- Coding agents must not flash without Broker L3 (COD/FW requirements); adapter not yet built.
- Agent Runtime L1 cap currently prevents agent-driven L2 builds (Engineering OS principal used instead).

### Platforms (as required)

Zephyr (first), FreeRTOS, RTEMS, Embedded Linux, bare-metal, vendor SDKs, PlatformIO, CMake, GCC/Clang; Rust embedded **Evaluate**. FPGA RTL sim/synth/impl/HW validation are distinct activities.


### Functional / NFR requirements — Firmware and build integrity

#### PYRA-FR-FW-001

| Field | Value |
|---|---|
| Requirement | Software and firmware shall reside in version-controlled project repositories. |
| Priority | MUST |
| Owner | Engineering OS / firmware specialists |
| Status | PI — Design artifacts + L3 coding-agent flash gate; repo loop incomplete |
| Acceptance criteria | Changes are associated with repository revisions and project history. |
| Verification | Test / Partial |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-FW-002

| Field | Value |
|---|---|
| Requirement | Hardware-dependent software configuration shall be traceable to approved hardware documentation. |
| Priority | MUST |
| Owner | Engineering OS / firmware specialists |
| Status | PI — Design artifacts + L3 coding-agent flash gate; repo loop incomplete |
| Acceptance criteria | Pin assignments, interfaces and peripheral configuration reference the applicable hardware revision. |
| Verification | Test / Partial |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-FW-003

| Field | Value |
|---|---|
| Requirement | Hardware-facing implementations shall be validated against applicable datasheets, reference manuals and interface specifications. |
| Priority | MUST |
| Owner | Engineering OS / firmware specialists |
| Status | PI — Design artifacts + L3 coding-agent flash gate; repo loop incomplete |
| Acceptance criteria | Relevant configuration and implementation decisions have documented references or review results. |
| Verification | Test / Partial |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-FW-004

| Field | Value |
|---|---|
| Requirement | Programming and other restricted hardware operations shall use the Device Broker authorization path. |
| Priority | MUST |
| Owner | Engineering OS / firmware specialists |
| Status | PI — Design artifacts + L3 coding-agent flash gate; repo loop incomplete |
| Acceptance criteria | Agents cannot bypass Broker authorization or directly perform restricted operations. |
| Verification | Test / Partial |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-FW-005

| Field | Value |
|---|---|
| Requirement | Each project shall maintain a development toolchain profile. |
| Priority | MUST |
| Owner | Engineering OS / firmware specialists |
| Status | PN — Expanded FW platforms |
| Acceptance criteria | Languages, tool versions, SDKs, dependencies and build configurations are recorded. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-FW-006

| Field | Value |
|---|---|
| Requirement | Development agents shall inspect existing repository structure and dependencies before modifying code. |
| Priority | MUST |
| Owner | Engineering OS / firmware specialists |
| Status | PN — Expanded FW platforms |
| Acceptance criteria | Changes are based on existing project context and preserve unrelated content. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-FW-007

| Field | Value |
|---|---|
| Requirement | Generated or modified code shall produce reviewable change sets. |
| Priority | MUST |
| Owner | Engineering OS / firmware specialists |
| Status | PN — Expanded FW platforms |
| Acceptance criteria | Changes can be inspected, accepted or rejected before integration into the project baseline. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-FW-008

| Field | Value |
|---|---|
| Requirement | Build and verification workflows shall be reproducible using recorded configurations. |
| Priority | MUST |
| Owner | Engineering OS / firmware specialists |
| Status | PN — Expanded FW platforms |
| Acceptance criteria | Build records identify source revision, target, configuration, tool versions and results. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-FW-009

| Field | Value |
|---|---|
| Requirement | Development workflows shall support applicable unit tests, integration tests, static analysis and simulation. |
| Priority | MUST |
| Owner | Engineering OS / firmware specialists |
| Status | PN — Expanded FW platforms |
| Acceptance criteria | Execution results and reports are stored against the corresponding task and source revision. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-FW-010

| Field | Value |
|---|---|
| Requirement | Build, simulation, programming and runtime verification shall have separate result states. |
| Priority | MUST |
| Owner | Engineering OS / firmware specialists |
| Status | PN — Expanded FW platforms |
| Acceptance criteria | Success in one activity cannot be represented as success in another. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-FW-011

| Field | Value |
|---|---|
| Requirement | Software and programmable-logic artifacts shall be traceable to requirements, interfaces and verification evidence. |
| Priority | MUST |
| Owner | Engineering OS / firmware specialists |
| Status | PN — Expanded FW platforms |
| Acceptance criteria | Project OS maintains relevant artifact and evidence relationships. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-FW-012

| Field | Value |
|---|---|
| Requirement | Development workflows shall support configurable coding standards and project-specific review rules. |
| Priority | SHOULD |
| Owner | Engineering OS / firmware specialists |
| Status | PN — Expanded FW platforms |
| Acceptance criteria | Applicable rules and findings are recorded per project. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-FW-013

| Field | Value |
|---|---|
| Requirement | Previously accepted source and configuration revisions shall support controlled rollback. |
| Priority | SHOULD |
| Owner | Engineering OS / firmware specialists |
| Status | PN — Expanded FW platforms |
| Acceptance criteria | Earlier revisions remain accessible and can be restored through controlled repository operations. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-FW-014

| Field | Value |
|---|---|
| Requirement | FPGA workflows shall distinguish RTL simulation, synthesis, implementation and hardware validation. |
| Priority | MUST |
| Owner | Engineering OS / firmware specialists |
| Status | PN — Expanded FW platforms |
| Acceptance criteria | Each stage retains its own tool results and evidence. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-BLD-001

| Field | Value |
|---|---|
| Requirement | Build success, programming success and runtime verification shall be separate states. |
| Priority | MUST |
| Owner | Engineering OS / Device Broker |
| Status | IT — Build≠program≠verify enforced in workflow/docs/tests |
| Acceptance criteria | Each operation records its own result. |
| Verification | Test / Passed |
| Evidence | tests/ 256 passed 2026-12-06 |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-BLD-002

| Field | Value |
|---|---|
| Requirement | Programming operations shall identify the target and artifact. |
| Priority | MUST |
| Owner | Engineering OS / Device Broker |
| Status | PI — Build evidence extensions |
| Acceptance criteria | Records contain target identity, artifact hash and operation result. |
| Verification | Test / Partial |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-BLD-003

| Field | Value |
|---|---|
| Requirement | Restricted programming operations shall require the applicable Broker authorization. |
| Priority | MUST |
| Owner | Engineering OS / Device Broker |
| Status | PI — Build evidence extensions |
| Acceptance criteria | Operation cannot proceed without valid authorization. |
| Verification | Test / Partial |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-BLD-004

| Field | Value |
|---|---|
| Requirement | Programming results shall be retained in Project OS. |
| Priority | MUST |
| Owner | Engineering OS / Device Broker |
| Status | PI — Build evidence extensions |
| Acceptance criteria | Records include tool/probe information, target, artifact, timestamp and result. |
| Verification | Test / Partial |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-BLD-005

| Field | Value |
|---|---|
| Requirement | Programming failure shall not be reported as successful deployment. |
| Priority | MUST |
| Owner | Engineering OS / Device Broker |
| Status | PI — Build evidence extensions |
| Acceptance criteria | Failed or uncertain operations retain their actual status and available logs. |
| Verification | Test / Partial |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.


---

## 9. Bring-up, Simulation and Integrated Testing

### Existing findings

- USB/serial/debug probe enumeration L0 implemented.
- Passive serial L2 implemented; UART TX intentionally unregistered.
- Board identity evidence-based (no silent default) — Baseline invariant retained.
- Simulation/HIL (ngspice, Renode, Labgrid, OpenHTF, Twister) not integrated.

### Evidence classes

`Proposed → Generated → Tool-validated → Human-approved → Prototype-validated`

PASS requires evidence artifact IDs; incomplete ≠ PASS; build ≠ programmed ≠ runtime verified.


### Functional / NFR requirements — Test and simulation

#### PYRA-FR-TST-001

| Field | Value |
|---|---|
| Requirement | PASS results shall reference evidence artifact IDs. |
| Priority | MUST |
| Owner | Engineering OS / verification |
| Status | PI — Evidence rules partial in Phase7; board ID evidence-based |
| Acceptance criteria | Every reported PASS links to recorded test evidence. |
| Verification | Test / Partial |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-TST-002

| Field | Value |
|---|---|
| Requirement | Incomplete, missing or uncertain results shall never be reported as PASS. |
| Priority | MUST |
| Owner | Engineering OS / verification |
| Status | PI — Evidence rules partial in Phase7; board ID evidence-based |
| Acceptance criteria | Inconclusive tests receive an appropriate non-PASS status. |
| Verification | Test / Partial |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-TST-003

| Field | Value |
|---|---|
| Requirement | Board and target identity shall be evidence-based. |
| Priority | MUST |
| Owner | Engineering OS / verification |
| Status | PI — Evidence rules partial in Phase7; board ID evidence-based |
| Acceptance criteria | Target identity is derived from discovery or explicit verified configuration; no silent default. |
| Verification | Test / Partial |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-TST-004

| Field | Value |
|---|---|
| Requirement | Bring-up operations shall record discovered hardware and connection information. |
| Priority | MUST |
| Owner | Engineering OS / verification |
| Status | PN — HIL/system test plane missing |
| Acceptance criteria | Reports identify the target, interface and discovery result. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-TST-005

| Field | Value |
|---|---|
| Requirement | Bring-up checks shall support configurable power, boot, interface and peripheral validation. |
| Priority | MUST |
| Owner | Engineering OS / verification |
| Status | PN — HIL/system test plane missing |
| Acceptance criteria | Executed checks and their results are retained. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-TST-006

| Field | Value |
|---|---|
| Requirement | Bring-up reports shall identify failures and unavailable checks. |
| Priority | MUST |
| Owner | Engineering OS / verification |
| Status | PN — HIL/system test plane missing |
| Acceptance criteria | Report distinguishes PASS, FAIL, NOT RUN and INCONCLUSIVE. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-TST-007

| Field | Value |
|---|---|
| Requirement | Test procedures shall define prerequisites, inputs, expected results and acceptance criteria. |
| Priority | MUST |
| Owner | Engineering OS / verification |
| Status | PN — HIL/system test plane missing |
| Acceptance criteria | Each managed test has a defined execution and evaluation basis. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-TST-008

| Field | Value |
|---|---|
| Requirement | Test results shall link to applicable requirement IDs. |
| Priority | MUST |
| Owner | Engineering OS / verification |
| Status | PN — HIL/system test plane missing |
| Acceptance criteria | Traceability exists between requirements, test cases and evidence. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-TST-009

| Field | Value |
|---|---|
| Requirement | Test execution shall record the software revision and target hardware identity where applicable. |
| Priority | MUST |
| Owner | Engineering OS / verification |
| Status | PN — HIL/system test plane missing |
| Acceptance criteria | Results identify the tested configuration. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-TST-010

| Field | Value |
|---|---|
| Requirement | Test failures shall retain relevant logs, measurements and failure information. |
| Priority | MUST |
| Owner | Engineering OS / verification |
| Status | PN — HIL/system test plane missing |
| Acceptance criteria | Failure evidence remains accessible for investigation. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-TST-011

| Field | Value |
|---|---|
| Requirement | HIL workflows shall identify the connected hardware and test equipment. |
| Priority | MUST |
| Owner | Engineering OS / verification |
| Status | PN — HIL/system test plane missing |
| Acceptance criteria | Test records identify the target and relevant instruments/interfaces. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-TST-012

| Field | Value |
|---|---|
| Requirement | Repeated and long-duration tests shall record execution duration and relevant operating conditions. |
| Priority | MUST |
| Owner | Engineering OS / verification |
| Status | PN — HIL/system test plane missing |
| Acceptance criteria | Reports contain duration, configuration and observed results. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-TST-013

| Field | Value |
|---|---|
| Requirement | Verification status shall be derived from recorded results and defined acceptance criteria. |
| Priority | MUST |
| Owner | Engineering OS / verification |
| Status | PN — HIL/system test plane missing |
| Acceptance criteria | Agent-generated completion messages alone cannot establish PASS. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-SIM-001

| Field | Value |
|---|---|
| Requirement | Simulation runs shall retain input files and configuration. |
| Priority | MUST |
| Owner | Engineering OS |
| Status | PN — ngspice not integrated |
| Acceptance criteria | Simulation can be associated with its exact inputs and tool configuration. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-SIM-002

| Field | Value |
|---|---|
| Requirement | Simulation results shall identify the tool and version used. |
| Priority | MUST |
| Owner | Engineering OS |
| Status | PN — ngspice not integrated |
| Acceptance criteria | Execution records contain tool identity and version. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-SIM-003

| Field | Value |
|---|---|
| Requirement | Simulation outputs shall be linked to the applicable design or source revision. |
| Priority | MUST |
| Owner | Engineering OS |
| Status | PN — ngspice not integrated |
| Acceptance criteria | Results reference the corresponding artifact revision. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-SIM-004

| Field | Value |
|---|---|
| Requirement | Simulation assumptions and limitations shall be recorded. |
| Priority | MUST |
| Owner | Engineering OS |
| Status | PN — ngspice not integrated |
| Acceptance criteria | Reports identify relevant model assumptions and unsupported conditions. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-SIM-005

| Field | Value |
|---|---|
| Requirement | Simulation PASS shall not be represented as physical hardware validation. |
| Priority | MUST |
| Owner | Engineering OS |
| Status | PN — ngspice not integrated |
| Acceptance criteria | Simulation and prototype validation retain separate evidence states. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.


---

## 10. Device Broker and Host Access

### Existing findings

- Permissions L0–L3, sessions, operation-bound L3 approvals, audit — Implemented.
- Tool catalog limited vs comprehensive terminal/OS/lab target.
- Sessions/approvals in-memory (not durable across Master restart) — gap.
- MCP stdio path cannot alone exercise L2/L3 (deny) — correct security posture.
- Remote engineering nodes — Not implemented (DEV-016+).

### Operation classes

| Class | Default policy |
|---|---|
| Routine user-level | Allowlisted autonomy |
| Elevated (apt/systemctl) | Approval or admin profile |
| Credentialed external | Least-privilege OAuth + approval |
| Destructive / flash / erase | Always operation-bound approval |

SSH is a transport adapter, not the architecture.


### Functional / NFR requirements — Device Broker and distributed execution

#### PYRA-FR-DEV-001
*Original ID:* `DEV-001`

| Field | Value |
|---|---|
| Requirement | All host and hardware side effects must be audited. |
| Priority | MUST |
| Owner | Device Broker |
| Status | IL — Broker L0–L3 + audit + approvals; catalog limited |
| Acceptance criteria | Observable behavior satisfies: All host and hardware side effects must be audited. |
| Verification | Test / Partial |
| Evidence | tests/ 256 passed 2026-12-06 |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-DEV-002
*Original ID:* `DEV-002`

| Field | Value |
|---|---|
| Requirement | Agents cannot escalate their permissions or bypass the Broker. |
| Priority | MUST |
| Owner | Device Broker |
| Status | IL — Broker L0–L3 + audit + approvals; catalog limited |
| Acceptance criteria | Observable behavior satisfies: Agents cannot escalate their permissions or bypass the Broker. |
| Verification | Test / Partial |
| Evidence | tests/ 256 passed 2026-12-06 |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-DEV-003
*Original ID:* `DEV-003`

| Field | Value |
|---|---|
| Requirement | MCP integrations cannot bypass the Broker for host or hardware side effects. |
| Priority | MUST |
| Owner | Device Broker |
| Status | IL — Broker L0–L3 + audit + approvals; catalog limited |
| Acceptance criteria | Observable behavior satisfies: MCP integrations cannot bypass the Broker for host or hardware side effects. |
| Verification | Test / Partial |
| Evidence | tests/ 256 passed 2026-12-06 |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-DEV-004
*Original ID:* `DEV-004`

| Field | Value |
|---|---|
| Requirement | Persistent sessions must be Broker-managed, authorized and time-limited. |
| Priority | MUST |
| Owner | Device Broker |
| Status | IL — Broker L0–L3 + audit + approvals; catalog limited |
| Acceptance criteria | Observable behavior satisfies: Persistent sessions must be Broker-managed, authorized and time-limited. |
| Verification | Test / Partial |
| Evidence | tests/ 256 passed 2026-12-06 |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-DEV-005
*Original ID:* `DEV-005`

| Field | Value |
|---|---|
| Requirement | Models cannot execute unrestricted shell commands directly. |
| Priority | MUST |
| Owner | Device Broker |
| Status | IL — Broker L0–L3 + audit + approvals; catalog limited |
| Acceptance criteria | Observable behavior satisfies: Models cannot execute unrestricted shell commands directly. |
| Verification | Test / Partial |
| Evidence | tests/ 256 passed 2026-12-06 |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-DEV-006
*Original ID:* `DEV-006`

| Field | Value |
|---|---|
| Requirement | Trusted automation profiles must be configurable per user and project. |
| Priority | SHOULD |
| Owner | Device Broker |
| Status | PI — Broker extensions |
| Acceptance criteria | Observable behavior satisfies: Trusted automation profiles must be configurable per user and project. |
| Verification | Test / Partial |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-DEV-007
*Original ID:* `DEV-007`

| Field | Value |
|---|---|
| Requirement | Every operation must carry an authenticated execution identity and project context. |
| Priority | MUST |
| Owner | Device Broker |
| Status | PI — Broker extensions |
| Acceptance criteria | Observable behavior satisfies: Every operation must carry an authenticated execution identity and project context. |
| Verification | Test / Partial |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-DEV-008
*Original ID:* `DEV-008`

| Field | Value |
|---|---|
| Requirement | L0–L3 authorization must be enforced at the Broker for every operation. |
| Priority | MUST |
| Owner | Device Broker |
| Status | IT — L0–L3 + operation-bound L3 implemented+tested |
| Acceptance criteria | Observable behavior satisfies: L0–L3 authorization must be enforced at the Broker for every operation. |
| Verification | Test / Passed |
| Evidence | tests/ 256 passed 2026-12-06 |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-DEV-009
*Original ID:* `DEV-009`

| Field | Value |
|---|---|
| Requirement | L3 operations must use explicit, operation-bound, expiring and single-use approval. |
| Priority | MUST |
| Owner | Device Broker |
| Status | IT — L0–L3 + operation-bound L3 implemented+tested |
| Acceptance criteria | Observable behavior satisfies: L3 operations must use explicit, operation-bound, expiring and single-use approval. |
| Verification | Test / Passed |
| Evidence | tests/ 256 passed 2026-12-06 |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-DEV-010
*Original ID:* `DEV-010`

| Field | Value |
|---|---|
| Requirement | Exclusive hardware resources must support ownership and conflict prevention. |
| Priority | MUST |
| Owner | Device Broker |
| Status | PI — Broker extensions |
| Acceptance criteria | Observable behavior satisfies: Exclusive hardware resources must support ownership and conflict prevention. |
| Verification | Test / Partial |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-DEV-011
*Original ID:* `DEV-011`

| Field | Value |
|---|---|
| Requirement | Execution sessions must support cancellation, timeout handling and process cleanup. |
| Priority | MUST |
| Owner | Device Broker |
| Status | PI — Broker extensions |
| Acceptance criteria | Observable behavior satisfies: Execution sessions must support cancellation, timeout handling and process cleanup. |
| Verification | Test / Partial |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-DEV-012
*Original ID:* `DEV-012`

| Field | Value |
|---|---|
| Requirement | Execution records must preserve relevant inputs, results and evidence references with secrets redacted. |
| Priority | MUST |
| Owner | Device Broker |
| Status | PI — Broker extensions |
| Acceptance criteria | Observable behavior satisfies: Execution records must preserve relevant inputs, results and evidence references with secrets redacted. |
| Verification | Test / Partial |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-DEV-013
*Original ID:* `DEV-013`

| Field | Value |
|---|---|
| Requirement | Desktop and remote execution adapters must not bypass Broker authorization. |
| Priority | MUST |
| Owner | Device Broker |
| Status | PI — Broker extensions |
| Acceptance criteria | Observable behavior satisfies: Desktop and remote execution adapters must not bypass Broker authorization. |
| Verification | Test / Partial |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-DEV-014
*Original ID:* `DEV-014`

| Field | Value |
|---|---|
| Requirement | Hardware and tool integrations should use a registered adapter interface. |
| Priority | SHOULD |
| Owner | Device Broker |
| Status | PI — Broker extensions |
| Acceptance criteria | Observable behavior satisfies: Hardware and tool integrations should use a registered adapter interface. |
| Verification | Test / Partial |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-DEV-015
*Original ID:* `DEV-015`

| Field | Value |
|---|---|
| Requirement | Command success, programming success and runtime verification must remain separate outcomes. |
| Priority | MUST |
| Owner | Device Broker |
| Status | IT — Separate outcomes enforced |
| Acceptance criteria | Observable behavior satisfies: Command success, programming success and runtime verification must remain separate outcomes. |
| Verification | Test / Passed |
| Evidence | tests/ 256 passed 2026-12-06 |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-DEV-016
*Original ID:* `DEV-016`

| Field | Value |
|---|---|
| Requirement | PYRA must support registering and managing multiple authorized remote engineering nodes. |
| Priority | MUST |
| Owner | Device Broker |
| Status | PN — Remote nodes not implemented |
| Acceptance criteria | Observable behavior satisfies: PYRA must support registering and managing multiple authorized remote engineering nodes. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-DEV-017
*Original ID:* `DEV-017`

| Field | Value |
|---|---|
| Requirement | Remote connections must use authenticated and verified machine identities. |
| Priority | MUST |
| Owner | Device Broker |
| Status | PN — Remote nodes not implemented |
| Acceptance criteria | Observable behavior satisfies: Remote connections must use authenticated and verified machine identities. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-DEV-018
*Original ID:* `DEV-018`

| Field | Value |
|---|---|
| Requirement | PYRA must discover remote operating systems, architectures, toolchains and available resources. |
| Priority | MUST |
| Owner | Device Broker |
| Status | PN — Remote nodes not implemented |
| Acceptance criteria | Observable behavior satisfies: PYRA must discover remote operating systems, architectures, toolchains and available resources. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-DEV-019
*Original ID:* `DEV-019`

| Field | Value |
|---|---|
| Requirement | PYRA must support creating isolated project workspaces on remote nodes. |
| Priority | MUST |
| Owner | Device Broker |
| Status | PN — Remote nodes not implemented |
| Acceptance criteria | Observable behavior satisfies: PYRA must support creating isolated project workspaces on remote nodes. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-DEV-020
*Original ID:* `DEV-020`

| Field | Value |
|---|---|
| Requirement | PYRA must support remote source synchronization, command execution and artifact retrieval. |
| Priority | MUST |
| Owner | Device Broker |
| Status | PN — Remote nodes not implemented |
| Acceptance criteria | Observable behavior satisfies: PYRA must support remote source synchronization, command execution and artifact retrieval. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-DEV-021
*Original ID:* `DEV-021`

| Field | Value |
|---|---|
| Requirement | Remote operations must follow the same Broker authorization, audit and L0–L3 permission model as local operations. |
| Priority | MUST |
| Owner | Device Broker |
| Status | PN — Remote nodes not implemented |
| Acceptance criteria | Observable behavior satisfies: Remote operations must follow the same Broker authorization, audit and L0–L3 permission model as local operations. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-DEV-022
*Original ID:* `DEV-022`

| Field | Value |
|---|---|
| Requirement | Remote hardware access must remain subject to device ownership and operation-bound approval rules. |
| Priority | MUST |
| Owner | Device Broker |
| Status | PN — Remote nodes not implemented |
| Acceptance criteria | Observable behavior satisfies: Remote hardware access must remain subject to device ownership and operation-bound approval rules. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-DEV-023
*Original ID:* `DEV-023`

| Field | Value |
|---|---|
| Requirement | Remote execution must support timeout, cancellation, failure reporting and cleanup. |
| Priority | MUST |
| Owner | Device Broker |
| Status | PN — Remote nodes not implemented |
| Acceptance criteria | Observable behavior satisfies: Remote execution must support timeout, cancellation, failure reporting and cleanup. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-DEV-024
*Original ID:* `DEV-024`

| Field | Value |
|---|---|
| Requirement | PYRA should select remote nodes based on operating system, toolchain, hardware and resource requirements. |
| Priority | SHOULD |
| Owner | Device Broker |
| Status | PN — Remote nodes not implemented |
| Acceptance criteria | Observable behavior satisfies: PYRA should select remote nodes based on operating system, toolchain, hardware and resource requirements. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-DEV-025
*Original ID:* `DEV-025`

| Field | Value |
|---|---|
| Requirement | PYRA should support multiple connection adapters, including SSH, Ansible and remote execution agents. |
| Priority | SHOULD |
| Owner | Device Broker |
| Status | PN — Remote nodes not implemented |
| Acceptance criteria | Observable behavior satisfies: PYRA should support multiple connection adapters, including SSH, Ansible and remote execution agents. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-DEV-026
*Original ID:* `DEV-026`

| Field | Value |
|---|---|
| Requirement | Remote execution results and artifacts must be linked to their originating project, task and execution record. |
| Priority | MUST |
| Owner | Device Broker |
| Status | PN — Remote nodes not implemented |
| Acceptance criteria | Observable behavior satisfies: Remote execution results and artifacts must be linked to their originating project, task and execution record. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-DST-001

| Field | Value |
|---|---|
| Requirement | Workers authenticate and follow the same Broker authorization model. |
| Priority | MUST |
| Owner | Device Broker / Worker plane |
| Status | PN — Workers not implemented |
| Acceptance criteria | Observable behavior satisfies: Workers authenticate and follow the same Broker authorization model. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-DST-002

| Field | Value |
|---|---|
| Requirement | Worker unavailability results in BLOCKED or another accurate non-success state. |
| Priority | MUST |
| Owner | Device Broker / Worker plane |
| Status | PN — Workers not implemented |
| Acceptance criteria | Observable behavior satisfies: Worker unavailability results in BLOCKED or another accurate non-success state. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-DST-003

| Field | Value |
|---|---|
| Requirement | Workers expose registered identities and capability profiles. |
| Priority | MUST |
| Owner | Device Broker / Worker plane |
| Status | PN — Workers not implemented |
| Acceptance criteria | Observable behavior satisfies: Workers expose registered identities and capability profiles. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-DST-004

| Field | Value |
|---|---|
| Requirement | Master dispatches tasks according to worker capabilities and task requirements. |
| Priority | MUST |
| Owner | Device Broker / Worker plane |
| Status | PN — Workers not implemented |
| Acceptance criteria | Observable behavior satisfies: Master dispatches tasks according to worker capabilities and task requirements. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-DST-005

| Field | Value |
|---|---|
| Requirement | Remote execution uses isolated, project-scoped workspaces. |
| Priority | MUST |
| Owner | Device Broker / Worker plane |
| Status | PN — Workers not implemented |
| Acceptance criteria | Observable behavior satisfies: Remote execution uses isolated, project-scoped workspaces. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-DST-006

| Field | Value |
|---|---|
| Requirement | Execution results, logs and artifacts are linked to the originating task. |
| Priority | MUST |
| Owner | Device Broker / Worker plane |
| Status | PN — Workers not implemented |
| Acceptance criteria | Observable behavior satisfies: Execution results, logs and artifacts are linked to the originating task. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-DST-007

| Field | Value |
|---|---|
| Requirement | Remote workers cannot bypass Broker permissions or approval requirements. |
| Priority | MUST |
| Owner | Device Broker / Worker plane |
| Status | PN — Workers not implemented |
| Acceptance criteria | Observable behavior satisfies: Remote workers cannot bypass Broker permissions or approval requirements. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-DST-008

| Field | Value |
|---|---|
| Requirement | Worker disconnection and interrupted execution are handled without false success. |
| Priority | MUST |
| Owner | Device Broker / Worker plane |
| Status | PN — Workers not implemented |
| Acceptance criteria | Observable behavior satisfies: Worker disconnection and interrupted execution are handled without false success. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-DST-009

| Field | Value |
|---|---|
| Requirement | Hardware access supports device identity and conflict prevention. |
| Priority | MUST |
| Owner | Device Broker / Worker plane |
| Status | PN — Workers not implemented |
| Acceptance criteria | Observable behavior satisfies: Hardware access supports device identity and conflict prevention. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-DST-010

| Field | Value |
|---|---|
| Requirement | Workers support resource limits, task cancellation and controlled cleanup. |
| Priority | SHOULD |
| Owner | Device Broker / Worker plane |
| Status | PN — Workers not implemented |
| Acceptance criteria | Observable behavior satisfies: Workers support resource limits, task cancellation and controlled cleanup. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-DST-011

| Field | Value |
|---|---|
| Requirement | n8n may run on a secondary host when Pi resources are constrained. |
| Priority | SHOULD |
| Owner | Device Broker / Worker plane |
| Status | PN — Workers not implemented |
| Acceptance criteria | Deployment principle: The Pi coordinates engineering work; workers provide execution capacity. Worker failure must affect task availability, not the integrity of project state or verification results. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.


---

## 11. Knowledge OS, RAG and MCP

### Existing findings

- Knowledge OS: **Not implemented**.
- Device Broker custom MCP server exists; official MCP Python SDK PoC **not done** (Baseline OV-1). SDK v2 docs (py.sdk.modelcontextprotocol.io, accessed 2026-12-06) require Python 3.11+; protocol revision 2026-07-28 with v1 compatibility.

### Constraints

- Vector DB is an **index**, not source of truth; Project OS / original files remain authoritative.
- Tool discovery ≠ tool authorization.
- Side effects remain Broker-mediated.


### Functional / NFR requirements — Knowledge and MCP

#### PYRA-FR-RAG-001
*Original ID:* `RAG-001`

| Field | Value |
|---|---|
| Requirement | Engineering answers used for decisions must cite document ID and source location. |
| Priority | MUST |
| Owner | Knowledge OS |
| Status | PN — Knowledge OS not implemented |
| Acceptance criteria | Observable behavior satisfies: Engineering answers used for decisions must cite document ID and source location. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-RAG-002
*Original ID:* `RAG-002`

| Field | Value |
|---|---|
| Requirement | Official documentation must be distinguished from unverified external information. |
| Priority | MUST |
| Owner | Knowledge OS |
| Status | PN — Knowledge OS not implemented |
| Acceptance criteria | Observable behavior satisfies: Official documentation must be distinguished from unverified external information. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-RAG-003
*Original ID:* `RAG-003`

| Field | Value |
|---|---|
| Requirement | Cross-project isolation must be enforced during ingestion and retrieval. |
| Priority | MUST |
| Owner | Knowledge OS |
| Status | PN — Knowledge OS not implemented |
| Acceptance criteria | Observable behavior satisfies: Cross-project isolation must be enforced during ingestion and retrieval. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-RAG-004
*Original ID:* `RAG-004`

| Field | Value |
|---|---|
| Requirement | Indexed documents must retain source identity and available revision metadata. |
| Priority | MUST |
| Owner | Knowledge OS |
| Status | PN — Knowledge OS not implemented |
| Acceptance criteria | Observable behavior satisfies: Indexed documents must retain source identity and available revision metadata. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-RAG-005
*Original ID:* `RAG-005`

| Field | Value |
|---|---|
| Requirement | Retrieval must support keyword, semantic and metadata-based search. |
| Priority | MUST |
| Owner | Knowledge OS |
| Status | PN — Knowledge OS not implemented |
| Acceptance criteria | Observable behavior satisfies: Retrieval must support keyword, semantic and metadata-based search. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-RAG-006
*Original ID:* `RAG-006`

| Field | Value |
|---|---|
| Requirement | Retrieved content must preserve source-location information. |
| Priority | MUST |
| Owner | Knowledge OS |
| Status | PN — Knowledge OS not implemented |
| Acceptance criteria | Observable behavior satisfies: Retrieved content must preserve source-location information. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-RAG-007
*Original ID:* `RAG-007`

| Field | Value |
|---|---|
| Requirement | Conflicting or superseded sources must be identifiable. |
| Priority | MUST |
| Owner | Knowledge OS |
| Status | PN — Knowledge OS not implemented |
| Acceptance criteria | Observable behavior satisfies: Conflicting or superseded sources must be identifiable. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-RAG-008
*Original ID:* `RAG-008`

| Field | Value |
|---|---|
| Requirement | Insufficient evidence must not be presented as a verified answer. |
| Priority | MUST |
| Owner | Knowledge OS |
| Status | PN — Knowledge OS not implemented |
| Acceptance criteria | Observable behavior satisfies: Insufficient evidence must not be presented as a verified answer. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-RAG-009
*Original ID:* `RAG-009`

| Field | Value |
|---|---|
| Requirement | Knowledge updates must support re-indexing and source lifecycle management. |
| Priority | MUST |
| Owner | Knowledge OS |
| Status | PN — Knowledge OS not implemented |
| Acceptance criteria | Observable behavior satisfies: Knowledge updates must support re-indexing and source lifecycle management. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-RAG-010
*Original ID:* `RAG-010`

| Field | Value |
|---|---|
| Requirement | Project-controlled knowledge must respect Project OS ownership and access permissions. |
| Priority | MUST |
| Owner | Knowledge OS |
| Status | PN — Knowledge OS not implemented |
| Acceptance criteria | Observable behavior satisfies: Project-controlled knowledge must respect Project OS ownership and access permissions. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-RAG-011
*Original ID:* `RAG-011`

| Field | Value |
|---|---|
| Requirement | Knowledge retrieval should support multiple document types, source formats and engineering domains. |
| Priority | SHOULD |
| Owner | Knowledge OS |
| Status | PN — Knowledge OS not implemented |
| Acceptance criteria | Observable behavior satisfies: Knowledge retrieval should support multiple document types, source formats and engineering domains. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-RAG-012
*Original ID:* `RAG-012`

| Field | Value |
|---|---|
| Requirement | Heavy ingestion and indexing workloads should be deployable on authorized workers. |
| Priority | SHOULD |
| Owner | Knowledge OS |
| Status | PN — Knowledge OS not implemented |
| Acceptance criteria | Observable behavior satisfies: Heavy ingestion and indexing workloads should be deployable on authorized workers. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-MCP-001
*Original ID:* `MCP-001`

| Field | Value |
|---|---|
| Requirement | Maintain an MCP server registry with trust, scopes, health and audit information. |
| Priority | MUST |
| Owner | Integration Layer |
| Status | TR — Custom MCP subset; official SDK PoC not done |
| Acceptance criteria | Observable behavior satisfies: Maintain an MCP server registry with trust, scopes, health and audit information. |
| Verification | Demonstration / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-MCP-002
*Original ID:* `MCP-002`

| Field | Value |
|---|---|
| Requirement | Secrets must never appear in ordinary prompts or logs. |
| Priority | MUST |
| Owner | Integration Layer |
| Status | TR — Custom MCP subset; official SDK PoC not done |
| Acceptance criteria | Observable behavior satisfies: Secrets must never appear in ordinary prompts or logs. |
| Verification | Demonstration / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-MCP-003
*Original ID:* `MCP-003`

| Field | Value |
|---|---|
| Requirement | Host and hardware side effects must remain Device Broker-mediated. |
| Priority | MUST |
| Owner | Integration Layer |
| Status | TR — Custom MCP subset; official SDK PoC not done |
| Acceptance criteria | Observable behavior satisfies: Host and hardware side effects must remain Device Broker-mediated. |
| Verification | Demonstration / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-MCP-004
*Original ID:* `MCP-004`

| Field | Value |
|---|---|
| Requirement | External MCP servers must be explicitly approved before use. |
| Priority | MUST |
| Owner | Integration Layer |
| Status | TR — Custom MCP subset; official SDK PoC not done |
| Acceptance criteria | Observable behavior satisfies: External MCP servers must be explicitly approved before use. |
| Verification | Demonstration / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-MCP-005
*Original ID:* `MCP-005`

| Field | Value |
|---|---|
| Requirement | Tool discovery must not automatically authorize tool execution. |
| Priority | MUST |
| Owner | Integration Layer |
| Status | TR — Custom MCP subset; official SDK PoC not done |
| Acceptance criteria | Observable behavior satisfies: Tool discovery must not automatically authorize tool execution. |
| Verification | Demonstration / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-MCP-006
*Original ID:* `MCP-006`

| Field | Value |
|---|---|
| Requirement | MCP client operations must enforce configured identity and permission scopes. |
| Priority | MUST |
| Owner | Integration Layer |
| Status | TR — Custom MCP subset; official SDK PoC not done |
| Acceptance criteria | Observable behavior satisfies: MCP client operations must enforce configured identity and permission scopes. |
| Verification | Demonstration / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-MCP-007
*Original ID:* `MCP-007`

| Field | Value |
|---|---|
| Requirement | PYRA's MCP Server must expose only explicitly approved tools and resources. |
| Priority | MUST |
| Owner | Integration Layer |
| Status | TR — Custom MCP subset; official SDK PoC not done |
| Acceptance criteria | Observable behavior satisfies: PYRA's MCP Server must expose only explicitly approved tools and resources. |
| Verification | Demonstration / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-MCP-008
*Original ID:* `MCP-008`

| Field | Value |
|---|---|
| Requirement | External MCP access must respect project-level isolation. |
| Priority | MUST |
| Owner | Integration Layer |
| Status | TR — Custom MCP subset; official SDK PoC not done |
| Acceptance criteria | Observable behavior satisfies: External MCP access must respect project-level isolation. |
| Verification | Demonstration / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-MCP-009
*Original ID:* `MCP-009`

| Field | Value |
|---|---|
| Requirement | MCP invocations and their outcomes must be auditable. |
| Priority | MUST |
| Owner | Integration Layer |
| Status | TR — Custom MCP subset; official SDK PoC not done |
| Acceptance criteria | Observable behavior satisfies: MCP invocations and their outcomes must be auditable. |
| Verification | Demonstration / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-MCP-010
*Original ID:* `MCP-010`

| Field | Value |
|---|---|
| Requirement | Support configurable MCP server connection and health-management policies. |
| Priority | SHOULD |
| Owner | Integration Layer |
| Status | TR — Custom MCP subset; official SDK PoC not done |
| Acceptance criteria | Observable behavior satisfies: Support configurable MCP server connection and health-management policies. |
| Verification | Demonstration / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.


---

## 12. Automation and External Integrations

### Technical findings

- **n8n SUL:** Community self-host OK when only org builds/edits workflows; end-users (or AI agents acting for them) configuring workflow logic requires commercial license (n8n License FAQ, accessed 2026-12-06). PYRA MUST NOT expose n8n workflow editing to end-users via AI under SUL.
- WhatsApp Cloud API is paid per delivered message — Optional, later.
- Telegram Bot API — preferred first messaging channel.
- Google Workspace — OAuth least privilege; high-impact gated.

### Constraint

n8n is Automation OS, **not** PYRA's brain. Master triggers; callbacks update Project OS.


### Functional / NFR requirements — Automation and communications

#### PYRA-FR-AUT-001
*Original ID:* `AUT-001`

| Field | Value |
|---|---|
| Requirement | Master must initiate and control PYRA automation workflows. |
| Priority | MUST |
| Owner | Automation OS / Integration Layer |
| Status | PN — Automation/comms not integrated |
| Acceptance criteria | Observable behavior satisfies: Master must initiate and control PYRA automation workflows. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-AUT-002
*Original ID:* `AUT-002`

| Field | Value |
|---|---|
| Requirement | n8n must not replace Master or Agent Runtime as the PYRA orchestrator. |
| Priority | MUST |
| Owner | Automation OS / Integration Layer |
| Status | PN — Automation/comms not integrated |
| Acceptance criteria | Observable behavior satisfies: n8n must not replace Master or Agent Runtime as the PYRA orchestrator. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-AUT-003
*Original ID:* `AUT-003`

| Field | Value |
|---|---|
| Requirement | External integrations must use registered connector interfaces. |
| Priority | MUST |
| Owner | Automation OS / Integration Layer |
| Status | PN — Automation/comms not integrated |
| Acceptance criteria | Observable behavior satisfies: External integrations must use registered connector interfaces. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-AUT-004
*Original ID:* `AUT-004`

| Field | Value |
|---|---|
| Requirement | Automation triggers and callbacks must update the appropriate Project OS records. |
| Priority | MUST |
| Owner | Automation OS / Integration Layer |
| Status | PN — Automation/comms not integrated |
| Acceptance criteria | Observable behavior satisfies: Automation triggers and callbacks must update the appropriate Project OS records. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-AUT-005
*Original ID:* `AUT-005`

| Field | Value |
|---|---|
| Requirement | Automation definitions and execution history must be persisted. |
| Priority | MUST |
| Owner | Automation OS / Integration Layer |
| Status | PN — Automation/comms not integrated |
| Acceptance criteria | Observable behavior satisfies: Automation definitions and execution history must be persisted. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-AUT-006
*Original ID:* `AUT-006`

| Field | Value |
|---|---|
| Requirement | Event processing must support validation, deduplication and controlled retries. |
| Priority | MUST |
| Owner | Automation OS / Integration Layer |
| Status | PN — Automation/comms not integrated |
| Acceptance criteria | Observable behavior satisfies: Event processing must support validation, deduplication and controlled retries. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-AUT-007
*Original ID:* `AUT-007`

| Field | Value |
|---|---|
| Requirement | External service failures must not corrupt completed PYRA engineering operations. |
| Priority | MUST |
| Owner | Automation OS / Integration Layer |
| Status | PN — Automation/comms not integrated |
| Acceptance criteria | Observable behavior satisfies: External service failures must not corrupt completed PYRA engineering operations. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-AUT-008
*Original ID:* `AUT-008`

| Field | Value |
|---|---|
| Requirement | Sensitive external actions must follow configured authorization and approval policies. |
| Priority | MUST |
| Owner | Automation OS / Integration Layer |
| Status | PN — Automation/comms not integrated |
| Acceptance criteria | Observable behavior satisfies: Sensitive external actions must follow configured authorization and approval policies. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-AUT-009
*Original ID:* `AUT-009`

| Field | Value |
|---|---|
| Requirement | Integration actions and outcomes must be auditable. |
| Priority | MUST |
| Owner | Automation OS / Integration Layer |
| Status | PN — Automation/comms not integrated |
| Acceptance criteria | Observable behavior satisfies: Integration actions and outcomes must be auditable. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-AUT-010
*Original ID:* `AUT-010`

| Field | Value |
|---|---|
| Requirement | Support event-driven, scheduled and manually initiated workflows. |
| Priority | SHOULD |
| Owner | Automation OS / Integration Layer |
| Status | PN — Automation/comms not integrated |
| Acceptance criteria | Observable behavior satisfies: Support event-driven, scheduled and manually initiated workflows. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-AUT-011
*Original ID:* `AUT-011`

| Field | Value |
|---|---|
| Requirement | Support integration health monitoring and failure recovery. |
| Priority | SHOULD |
| Owner | Automation OS / Integration Layer |
| Status | PN — Automation/comms not integrated |
| Acceptance criteria | Observable behavior satisfies: Support integration health monitoring and failure recovery. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-AUT-012
*Original ID:* `AUT-012`

| Field | Value |
|---|---|
| Requirement | Support replaceable workflow execution backends. |
| Priority | SHOULD |
| Owner | Automation OS / Integration Layer |
| Status | PN — Automation/comms not integrated |
| Acceptance criteria | Observable behavior satisfies: Support replaceable workflow execution backends. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-COM-001
*Original ID:* `COM-001`

| Field | Value |
|---|---|
| Requirement | All communication channels must preserve user, project, session and approval binding. |
| Priority | MUST |
| Owner | Integration Layer |
| Status | PN — Automation/comms not integrated |
| Acceptance criteria | Observable behavior satisfies: All communication channels must preserve user, project, session and approval binding. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-COM-002
*Original ID:* `COM-002`

| Field | Value |
|---|---|
| Requirement | Incoming commands must be associated with an authenticated and authorized user. |
| Priority | MUST |
| Owner | Integration Layer |
| Status | PN — Automation/comms not integrated |
| Acceptance criteria | Observable behavior satisfies: Incoming commands must be associated with an authenticated and authorized user. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-COM-003
*Original ID:* `COM-003`

| Field | Value |
|---|---|
| Requirement | Communication channels must not independently grant execution permissions. |
| Priority | MUST |
| Owner | Integration Layer |
| Status | PN — Automation/comms not integrated |
| Acceptance criteria | Observable behavior satisfies: Communication channels must not independently grant execution permissions. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-COM-004
*Original ID:* `COM-004`

| Field | Value |
|---|---|
| Requirement | Approval requests must reference the specific action and workflow requiring approval. |
| Priority | MUST |
| Owner | Integration Layer |
| Status | PN — Automation/comms not integrated |
| Acceptance criteria | Observable behavior satisfies: Approval requests must reference the specific action and workflow requiring approval. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-GWS-001
*Original ID:* `GWS-001`

| Field | Value |
|---|---|
| Requirement | OAuth tokens must be stored in controlled secret management. |
| Priority | MUST |
| Owner | Integration Layer |
| Status | PN — Automation/comms not integrated |
| Acceptance criteria | Observable behavior satisfies: OAuth tokens must be stored in controlled secret management. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-GWS-002
*Original ID:* `GWS-002`

| Field | Value |
|---|---|
| Requirement | Google Workspace permissions must use the narrowest practical OAuth scopes. |
| Priority | MUST |
| Owner | Integration Layer |
| Status | PN — Automation/comms not integrated |
| Acceptance criteria | Observable behavior satisfies: Google Workspace permissions must use the narrowest practical OAuth scopes. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-GWS-003
*Original ID:* `GWS-003`

| Field | Value |
|---|---|
| Requirement | High-impact Google Workspace operations must require configured authorization. |
| Priority | MUST |
| Owner | Integration Layer |
| Status | PN — Automation/comms not integrated |
| Acceptance criteria | Observable behavior satisfies: High-impact Google Workspace operations must require configured authorization. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-GWS-004
*Original ID:* `GWS-004`

| Field | Value |
|---|---|
| Requirement | Google Workspace connectors should support quota handling and token renewal. |
| Priority | SHOULD |
| Owner | Integration Layer |
| Status | PN — Automation/comms not integrated |
| Acceptance criteria | Observable behavior satisfies: Google Workspace connectors should support quota handling and token renewal. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.


---

## 13. Model and Coding-Agent Architecture

### Existing findings

- ModelGateway owns Ollama invoke path; OpenAI resolve exists for agents; LiteLLM deferred.
- No Cursor CLI/SDK/ACP adapter yet. Subscription ≠ unlimited API — confirm metering (OD-CUR-01).
- Distinguish: model inference APIs ≠ coding-agent SDKs ≠ cloud agent APIs ≠ CLI ≠ ACP sessions.
- Local coding-agent runtime does **not** imply local model inference.


### Functional / NFR requirements — Models and coding agents

#### PYRA-FR-MOD-001
*Original ID:* `MOD-001`

| Field | Value |
|---|---|
| Requirement | Master and PYRA-native specialists must access models only through ModelGateway. |
| Priority | MUST |
| Owner | ModelGateway |
| Status | IL — ModelGateway Ollama path; cloud partial |
| Acceptance criteria | Observable behavior satisfies: Master and PYRA-native specialists must access models only through ModelGateway. |
| Verification | Test / Partial |
| Evidence | tests/ 256 passed 2026-12-06 |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-MOD-002
*Original ID:* `MOD-002`

| Field | Value |
|---|---|
| Requirement | Sensitive data egress must require policy authorization. |
| Priority | MUST |
| Owner | ModelGateway |
| Status | PI — ModelGateway extensions |
| Acceptance criteria | Observable behavior satisfies: Sensitive data egress must require policy authorization. |
| Verification | Test / Partial |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-MOD-003
*Original ID:* `MOD-003`

| Field | Value |
|---|---|
| Requirement | Model selection and fallback must support per-agent profiles. |
| Priority | MUST |
| Owner | ModelGateway |
| Status | PI — ModelGateway extensions |
| Acceptance criteria | Observable behavior satisfies: Model selection and fallback must support per-agent profiles. |
| Verification | Test / Partial |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-MOD-004
*Original ID:* `MOD-004`

| Field | Value |
|---|---|
| Requirement | Model usage, errors and applicable costs must be traceable. |
| Priority | MUST |
| Owner | ModelGateway |
| Status | PI — ModelGateway extensions |
| Acceptance criteria | Observable behavior satisfies: Model usage, errors and applicable costs must be traceable. |
| Verification | Test / Partial |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-MOD-005
*Original ID:* `MOD-005`

| Field | Value |
|---|---|
| Requirement | Local and cloud models should be interchangeable through a common interface. |
| Priority | SHOULD |
| Owner | ModelGateway |
| Status | PI — ModelGateway extensions |
| Acceptance criteria | Observable behavior satisfies: Local and cloud models should be interchangeable through a common interface. |
| Verification | Test / Partial |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-COD-001
*Original ID:* `COD-001`

| Field | Value |
|---|---|
| Requirement | Coding agents must operate within authorized project workspaces and produce reviewable changes. |
| Priority | MUST |
| Owner | Coding Agent Adapter / Agent Runtime |
| Status | PN — Coding-agent adapter not implemented |
| Acceptance criteria | Observable behavior satisfies: Coding agents must operate within authorized project workspaces and produce reviewable changes. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-COD-002
*Original ID:* `COD-002`

| Field | Value |
|---|---|
| Requirement | Coding agents must use Device Broker for authorized host operations and cannot self-grant L3. |
| Priority | MUST |
| Owner | Coding Agent Adapter / Agent Runtime |
| Status | PN — Coding-agent adapter not implemented |
| Acceptance criteria | Observable behavior satisfies: Coding agents must use Device Broker for authorized host operations and cannot self-grant L3. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-COD-003
*Original ID:* `COD-003`

| Field | Value |
|---|---|
| Requirement | External coding providers must be accessed through a provider-independent adapter. |
| Priority | MUST |
| Owner | Coding Agent Adapter / Agent Runtime |
| Status | PN — Coding-agent adapter not implemented |
| Acceptance criteria | Observable behavior satisfies: External coding providers must be accessed through a provider-independent adapter. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-COD-004
*Original ID:* `COD-004`

| Field | Value |
|---|---|
| Requirement | Agent identity, run identity, project and task references must be recorded. |
| Priority | MUST |
| Owner | Coding Agent Adapter / Agent Runtime |
| Status | PN — Coding-agent adapter not implemented |
| Acceptance criteria | Observable behavior satisfies: Agent identity, run identity, project and task references must be recorded. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-COD-005
*Original ID:* `COD-005`

| Field | Value |
|---|---|
| Requirement | Coding-agent execution must support status tracking, failure reporting and cancellation where supported. |
| Priority | MUST |
| Owner | Coding Agent Adapter / Agent Runtime |
| Status | PN — Coding-agent adapter not implemented |
| Acceptance criteria | Observable behavior satisfies: Coding-agent execution must support status tracking, failure reporting and cancellation where supported. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-COD-006
*Original ID:* `COD-006`

| Field | Value |
|---|---|
| Requirement | Provider-generated changes must be reviewed before integration into protected project baselines. |
| Priority | MUST |
| Owner | Coding Agent Adapter / Agent Runtime |
| Status | PN — Coding-agent adapter not implemented |
| Acceptance criteria | Observable behavior satisfies: Provider-generated changes must be reviewed before integration into protected project baselines. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-COD-007
*Original ID:* `COD-007`

| Field | Value |
|---|---|
| Requirement | Provider credentials must be securely stored and must not be exposed in prompts or logs. |
| Priority | MUST |
| Owner | Coding Agent Adapter / Agent Runtime |
| Status | PN — Coding-agent adapter not implemented |
| Acceptance criteria | Observable behavior satisfies: Provider credentials must be securely stored and must not be exposed in prompts or logs. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-COD-008
*Original ID:* `COD-008`

| Field | Value |
|---|---|
| Requirement | Provider API availability, rate limits and usage restrictions must be handled. |
| Priority | MUST |
| Owner | Coding Agent Adapter / Agent Runtime |
| Status | PN — Coding-agent adapter not implemented |
| Acceptance criteria | Observable behavior satisfies: Provider API availability, rate limits and usage restrictions must be handled. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-COD-009
*Original ID:* `COD-009`

| Field | Value |
|---|---|
| Requirement | Support local, cloud and authorized self-hosted coding-agent execution. |
| Priority | SHOULD |
| Owner | Coding Agent Adapter / Agent Runtime |
| Status | PN — Coding-agent adapter not implemented |
| Acceptance criteria | Observable behavior satisfies: Support local, cloud and authorized self-hosted coding-agent execution. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-COD-010
*Original ID:* `COD-010`

| Field | Value |
|---|---|
| Requirement | Coding-agent completion must not automatically imply build, hardware or verification success. |
| Priority | MUST |
| Owner | Coding Agent Adapter / Agent Runtime |
| Status | PN — Coding-agent adapter not implemented |
| Acceptance criteria | Observable behavior satisfies: Coding-agent completion must not automatically imply build, hardware or verification success. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.


---

## 14. Frontends and Remote Access

### Existing findings

- Mark-LIII plugin talks to Dot/Master; Master usable without Mark (API) — IL.
- No web ops UI, Telegram/WA bots, or hardened public HTTPS gateway yet.
- Frontend disconnect must not destroy workflow state (workflow_state in Project OS already supports resume for eng workflow).

### Security

Never expose Broker bare on WAN; Pages must not embed privileged secrets; Tailscale/WireGuard preferred for home Pi.


### Functional / NFR requirements — Frontends and network

#### PYRA-FR-FE-001

| Field | Value |
|---|---|
| Requirement | Replacing Mark-LIII must not require a Master rewrite. |
| Priority | MUST |
| Owner | Frontend Layer |
| Status | IL — Master API independent; Mark still primary FE |
| Acceptance criteria | Observable behavior satisfies: Replacing Mark-LIII must not require a Master rewrite. |
| Verification | Test / Partial |
| Evidence | tests/ 256 passed 2026-12-06 |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-FE-002

| Field | Value |
|---|---|
| Requirement | Authorized frontends expose projects, agents, tasks, approvals and evidence. |
| Priority | MUST |
| Owner | Frontend Layer |
| Status | PN — Web/CLI/bots incomplete |
| Acceptance criteria | Observable behavior satisfies: Authorized frontends expose projects, agents, tasks, approvals and evidence. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-FE-003

| Field | Value |
|---|---|
| Requirement | All frontends use common Master API contracts and consistent Project OS state. |
| Priority | MUST |
| Owner | Frontend Layer |
| Status | PN — Web/CLI/bots incomplete |
| Acceptance criteria | Observable behavior satisfies: All frontends use common Master API contracts and consistent Project OS state. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-FE-004

| Field | Value |
|---|---|
| Requirement | Frontend disconnection does not terminate accepted backend workflows. |
| Priority | MUST |
| Owner | Frontend Layer |
| Status | PN — Web/CLI/bots incomplete |
| Acceptance criteria | Observable behavior satisfies: Frontend disconnection does not terminate accepted backend workflows. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-FE-005

| Field | Value |
|---|---|
| Requirement | Reconnected clients can recover workflow state and pending approvals. |
| Priority | MUST |
| Owner | Frontend Layer |
| Status | PN — Web/CLI/bots incomplete |
| Acceptance criteria | Observable behavior satisfies: Reconnected clients can recover workflow state and pending approvals. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-FE-006

| Field | Value |
|---|---|
| Requirement | Approval interactions use the central authorization path. |
| Priority | MUST |
| Owner | Frontend Layer |
| Status | PN — Web/CLI/bots incomplete |
| Acceptance criteria | Observable behavior satisfies: Approval interactions use the central authorization path. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-NET-001

| Field | Value |
|---|---|
| Requirement | Privileged APIs require authentication and authorization. |
| Priority | MUST |
| Owner | API Gateway / Master |
| Status | PN — Public gateway/Tailscale auth incomplete |
| Acceptance criteria | Observable behavior satisfies: Privileged APIs require authentication and authorization. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-NET-002

| Field | Value |
|---|---|
| Requirement | Master and internal services remain private behind the API Gateway. |
| Priority | MUST |
| Owner | API Gateway / Master |
| Status | PN — Public gateway/Tailscale auth incomplete |
| Acceptance criteria | Observable behavior satisfies: Master and internal services remain private behind the API Gateway. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-NET-003

| Field | Value |
|---|---|
| Requirement | Device Broker is never directly exposed to the public internet. |
| Priority | MUST |
| Owner | API Gateway / Master |
| Status | PN — Public gateway/Tailscale auth incomplete |
| Acceptance criteria | Observable behavior satisfies: Device Broker is never directly exposed to the public internet. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-NET-004

| Field | Value |
|---|---|
| Requirement | Static frontend assets contain no privileged credentials. |
| Priority | MUST |
| Owner | API Gateway / Master |
| Status | PN — Public gateway/Tailscale auth incomplete |
| Acceptance criteria | Observable behavior satisfies: Static frontend assets contain no privileged credentials. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-NET-005

| Field | Value |
|---|---|
| Requirement | WebSocket connections enforce authentication and project-level authorization. |
| Priority | MUST |
| Owner | API Gateway / Master |
| Status | PN — Public gateway/Tailscale auth incomplete |
| Acceptance criteria | Observable behavior satisfies: WebSocket connections enforce authentication and project-level authorization. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-NET-006

| Field | Value |
|---|---|
| Requirement | Private remote access supports Tailscale or WireGuard. |
| Priority | SHOULD |
| Owner | API Gateway / Master |
| Status | PN — Public gateway/Tailscale auth incomplete |
| Acceptance criteria | Observable behavior satisfies: Private remote access supports Tailscale or WireGuard. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-NET-007

| Field | Value |
|---|---|
| Requirement | Remote frontend access and remote worker execution use separate authorization boundaries. |
| Priority | MUST |
| Owner | API Gateway / Master |
| Status | PN — Public gateway/Tailscale auth incomplete |
| Acceptance criteria | Architectural rule: Frontends present and initiate operations; Master coordinates them; Project OS retains authoritative state; Device Broker controls permitted execution. No frontend is an independent execution or authorization authority. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.


---

## 15. Industrial Ethics, Safety and AI Governance

### Principles (normative)

Human accountability; engineering integrity; independent verification; IP/privacy; safety/misuse controls; auditability.

### Standards support

- ISO/IEC 42001:2023 — AI management system pattern (support policies/risk/operation; PYRA does not certify orgs).
- ISO/IEC 42005:2025 — AI system impact assessment guidance (support templates/records).

Do not reproduce copyrighted standards text in RAG without licensed sources.


### Functional / NFR requirements — Governance

#### PYRA-FR-GOV-001

| Field | Value |
|---|---|
| Requirement | Critical design and release decisions require recorded human approval. |
| Priority | MUST |
| Owner | Master / Project OS |
| Status | PI — Approval identity partial; full gov templates missing |
| Acceptance criteria | Observable behavior satisfies: Critical design and release decisions require recorded human approval. |
| Verification | Test / Partial |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-GOV-002

| Field | Value |
|---|---|
| Requirement | Audit records reconstruct who performed an action, what changed and why. |
| Priority | MUST |
| Owner | Master / Project OS |
| Status | PI — Approval identity partial; full gov templates missing |
| Acceptance criteria | Observable behavior satisfies: Audit records reconstruct who performed an action, what changed and why. |
| Verification | Test / Partial |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-GOV-003

| Field | Value |
|---|---|
| Requirement | Incomplete or inconclusive evidence cannot be reported as PASS. |
| Priority | MUST |
| Owner | Master / Project OS |
| Status | PI — Approval identity partial; full gov templates missing |
| Acceptance criteria | Observable behavior satisfies: Incomplete or inconclusive evidence cannot be reported as PASS. |
| Verification | Test / Partial |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-GOV-004

| Field | Value |
|---|---|
| Requirement | Agents cannot approve their own work where independent review is required. |
| Priority | MUST |
| Owner | Master / Project OS |
| Status | PI — Approval identity partial; full gov templates missing |
| Acceptance criteria | Observable behavior satisfies: Agents cannot approve their own work where independent review is required. |
| Verification | Test / Partial |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-GOV-005

| Field | Value |
|---|---|
| Requirement | Project data access and external data transfer follow project-specific policies. |
| Priority | MUST |
| Owner | Master / Project OS |
| Status | PI — Approval identity partial; full gov templates missing |
| Acceptance criteria | Observable behavior satisfies: Project data access and external data transfer follow project-specific policies. |
| Verification | Test / Partial |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-GOV-006

| Field | Value |
|---|---|
| Requirement | AI agents cannot modify their own authorization or governance policies. |
| Priority | MUST |
| Owner | Master / Project OS |
| Status | PI — Approval identity partial; full gov templates missing |
| Acceptance criteria | Observable behavior satisfies: AI agents cannot modify their own authorization or governance policies. |
| Verification | Test / Partial |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-GOV-007

| Field | Value |
|---|---|
| Requirement | Safety-relevant projects record hazards, risks, mitigations and responsible authorities. |
| Priority | MUST |
| Owner | Master / Project OS |
| Status | PI — Approval identity partial; full gov templates missing |
| Acceptance criteria | Observable behavior satisfies: Safety-relevant projects record hazards, risks, mitigations and responsible authorities. |
| Verification | Test / Partial |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-GOV-008

| Field | Value |
|---|---|
| Requirement | Formal qualification, certification and release claims require authorized human acceptance and supporting evidence. |
| Priority | MUST |
| Owner | Master / Project OS |
| Status | PI — Approval identity partial; full gov templates missing |
| Acceptance criteria | Observable behavior satisfies: Formal qualification, certification and release claims require authorized human acceptance and supporting evidence. |
| Verification | Test / Partial |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-GOV-009

| Field | Value |
|---|---|
| Requirement | Provide AI impact-assessment workflows aligned with ISO/IEC 42005 concepts. |
| Priority | SHOULD |
| Owner | Master / Project OS |
| Status | PI — Approval identity partial; full gov templates missing |
| Acceptance criteria | Observable behavior satisfies: Provide AI impact-assessment workflows aligned with ISO/IEC 42005 concepts. |
| Verification | Test / Partial |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-GOV-010

| Field | Value |
|---|---|
| Requirement | Support configurable governance profiles for different engineering domains and organizational requirements. |
| Priority | SHOULD |
| Owner | Master / Project OS |
| Status | PI — Approval identity partial; full gov templates missing |
| Acceptance criteria | Governance boundary: PYRA enforces workflow controls, records decisions and organizes evidence. It does not replace engineering responsibility, regulatory authorities, independent assessors or formal certification processes. |
| Verification | Test / Partial |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.


---

## 16. Engineering Qualification and Standards Support

### Applicability principle

Build per-project applicability matrix; empty list allowed with rationale. PYRA supports evidence and gates; **formal certification remains with responsible organization**.

Evaluate when applicable: ISO 9001; ISO/IEC 42001/42005; IEC 61508; ISO 26262; DO-178C/254/160; ISO 13485/14971; IEC 62304; IEC 62443; IPC.

### Gates

Requirements → Architecture → Design → Implementation → Verification readiness → Integration verification → Qualification testing → Release approval.


### Functional / NFR requirements — Qualification

#### PYRA-FR-QUAL-001

| Field | Value |
|---|---|
| Requirement | Project records applicable standards and editions, or an explicit rationale for non-applicability. |
| Priority | MUST |
| Owner | Project OS / Engineering OS |
| Status | PN — Qualification gates not implemented |
| Acceptance criteria | Observable behavior satisfies: Project records applicable standards and editions, or an explicit rationale for non-applicability. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-QUAL-002

| Field | Value |
|---|---|
| Requirement | Qualification gate transitions require recorded outcomes, reviewers and evidence links. |
| Priority | MUST |
| Owner | Project OS / Engineering OS |
| Status | PN — Qualification gates not implemented |
| Acceptance criteria | Observable behavior satisfies: Qualification gate transitions require recorded outcomes, reviewers and evidence links. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-QUAL-003

| Field | Value |
|---|---|
| Requirement | Non-conformances and corrective actions are traceable through closure. |
| Priority | MUST |
| Owner | Project OS / Engineering OS |
| Status | PN — Qualification gates not implemented |
| Acceptance criteria | Observable behavior satisfies: Non-conformances and corrective actions are traceable through closure. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-QUAL-004

| Field | Value |
|---|---|
| Requirement | UI/API cannot claim certification, qualification or compliance from AI or automated checks alone. |
| Priority | MUST |
| Owner | Project OS / Engineering OS |
| Status | PN — Qualification gates not implemented |
| Acceptance criteria | Observable behavior satisfies: UI/API cannot claim certification, qualification or compliance from AI or automated checks alone. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-QUAL-005

| Field | Value |
|---|---|
| Requirement | Applicable requirements map to design, implementation and verification evidence. |
| Priority | MUST |
| Owner | Project OS / Engineering OS |
| Status | PN — Qualification gates not implemented |
| Acceptance criteria | Observable behavior satisfies: Applicable requirements map to design, implementation and verification evidence. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-QUAL-006

| Field | Value |
|---|---|
| Requirement | Gate entry and exit criteria are defined and evaluated. |
| Priority | MUST |
| Owner | Project OS / Engineering OS |
| Status | PN — Qualification gates not implemented |
| Acceptance criteria | Observable behavior satisfies: Gate entry and exit criteria are defined and evaluated. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-QUAL-007

| Field | Value |
|---|---|
| Requirement | Qualification records identify relevant hardware, firmware, software, tools and test configurations. |
| Priority | MUST |
| Owner | Project OS / Engineering OS |
| Status | PN — Qualification gates not implemented |
| Acceptance criteria | Observable behavior satisfies: Qualification records identify relevant hardware, firmware, software, tools and test configurations. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-QUAL-008

| Field | Value |
|---|---|
| Requirement | Critical reviews record reviewer identity and approval outcome. |
| Priority | MUST |
| Owner | Project OS / Engineering OS |
| Status | PN — Qualification gates not implemented |
| Acceptance criteria | Observable behavior satisfies: Critical reviews record reviewer identity and approval outcome. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-QUAL-009

| Field | Value |
|---|---|
| Requirement | Support FMEA, hazard analysis, IV&V and tool-assurance workflows. |
| Priority | SHOULD |
| Owner | Project OS / Engineering OS |
| Status | PN — Qualification gates not implemented |
| Acceptance criteria | Observable behavior satisfies: Support FMEA, hazard analysis, IV&V and tool-assurance workflows. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-FR-QUAL-010

| Field | Value |
|---|---|
| Requirement | Generate qualification and compliance-support reports from traceable project records. |
| Priority | SHOULD |
| Owner | Project OS / Engineering OS |
| Status | PN — Qualification gates not implemented |
| Acceptance criteria | Qualification boundary: PYRA organizes engineering assurance activities and evidence. Formal acceptance, qualification and certification remain with the responsible organization, authorized personnel and applicable authorities. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.


---

## 17. Security, Audit and Configuration Management

### Baseline security invariants (retained)

No unrestricted agent shell; no direct agent→hardware; no Broker bypass; no self-authorization/escalation; operation-bound L3; secrets out of ordinary logs; project isolation; remote auth; serial op separation; Device Broker validates approvals.

### Current gaps

In-memory sessions/approvals; optional Authorization header when token configured; Mark/plugin copy divergence; durable audit export UX incomplete.


### Functional / NFR requirements — Security and CM

#### PYRA-NFR-SEC-001

| Field | Value |
|---|---|
| Requirement | Security deny-path suites remain green as tools and integrations expand. |
| Priority | MUST |
| Owner | Device Broker / Master |
| Status | IT — 256 deny-path/security regression tests green 2026-12-06 |
| Acceptance criteria | Observable behavior satisfies: Security deny-path suites remain green as tools and integrations expand. |
| Verification | Test / Passed |
| Evidence | tests/ 256 passed 2026-12-06 |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-NFR-SEC-002

| Field | Value |
|---|---|
| Requirement | Accepted design baselines are versioned and can be restored. |
| Priority | MUST |
| Owner | Device Broker / Master |
| Status | PI — Security baseline mostly code; durable sessions missing |
| Acceptance criteria | Observable behavior satisfies: Accepted design baselines are versioned and can be restored. |
| Verification | Test / Partial |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-NFR-SEC-003

| Field | Value |
|---|---|
| Requirement | Configuration items are identifiable for every release candidate. |
| Priority | MUST |
| Owner | Device Broker / Master |
| Status | PI — Security baseline mostly code; durable sessions missing |
| Acceptance criteria | Observable behavior satisfies: Configuration items are identifiable for every release candidate. |
| Verification | Test / Partial |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-NFR-SEC-004

| Field | Value |
|---|---|
| Requirement | Privileged operations are authenticated, authorized and audited. |
| Priority | MUST |
| Owner | Device Broker / Master |
| Status | PI — Security baseline mostly code; durable sessions missing |
| Acceptance criteria | Observable behavior satisfies: Privileged operations are authenticated, authorized and audited. |
| Verification | Test / Partial |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-NFR-SEC-005

| Field | Value |
|---|---|
| Requirement | Agents cannot bypass Broker controls or escalate their permissions. |
| Priority | MUST |
| Owner | Device Broker / Master |
| Status | PI — Security baseline mostly code; durable sessions missing |
| Acceptance criteria | Observable behavior satisfies: Agents cannot bypass Broker controls or escalate their permissions. |
| Verification | Test / Partial |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-NFR-SEC-006

| Field | Value |
|---|---|
| Requirement | Secrets are protected from ordinary prompts, logs and artifacts. |
| Priority | MUST |
| Owner | Device Broker / Master |
| Status | PI — Security baseline mostly code; durable sessions missing |
| Acceptance criteria | Observable behavior satisfies: Secrets are protected from ordinary prompts, logs and artifacts. |
| Verification | Test / Partial |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-NFR-SEC-007

| Field | Value |
|---|---|
| Requirement | Project-level access isolation is enforced across agents, tools and workers. |
| Priority | MUST |
| Owner | Device Broker / Master |
| Status | PI — Security baseline mostly code; durable sessions missing |
| Acceptance criteria | Observable behavior satisfies: Project-level access isolation is enforced across agents, tools and workers. |
| Verification | Test / Partial |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-NFR-SEC-008

| Field | Value |
|---|---|
| Requirement | L3 approvals are operation-bound, expiring and single-use. |
| Priority | MUST |
| Owner | Device Broker / Master |
| Status | PI — Security baseline mostly code; durable sessions missing |
| Acceptance criteria | Observable behavior satisfies: L3 approvals are operation-bound, expiring and single-use. |
| Verification | Test / Partial |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-NFR-SEC-009

| Field | Value |
|---|---|
| Requirement | Security-relevant changes and authorization decisions are traceable. |
| Priority | MUST |
| Owner | Device Broker / Master |
| Status | PI — Security baseline mostly code; durable sessions missing |
| Acceptance criteria | Observable behavior satisfies: Security-relevant changes and authorization decisions are traceable. |
| Verification | Test / Partial |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-NFR-CM-001

| Field | Value |
|---|---|
| Requirement | Release candidates identify hardware, firmware, software, documents and toolchain versions. |
| Priority | MUST |
| Owner | Project OS |
| Status | PI — Artifacts versioned partially; release CM incomplete |
| Acceptance criteria | Observable behavior satisfies: Release candidates identify hardware, firmware, software, documents and toolchain versions. |
| Verification | Test / Partial |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-NFR-CM-002

| Field | Value |
|---|---|
| Requirement | Accepted baseline changes retain revision history and review records. |
| Priority | MUST |
| Owner | Project OS |
| Status | PI — Artifacts versioned partially; release CM incomplete |
| Acceptance criteria | Observable behavior satisfies: Accepted baseline changes retain revision history and review records. |
| Verification | Test / Partial |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-NFR-CM-003

| Field | Value |
|---|---|
| Requirement | Build and verification evidence identifies its source revision and execution configuration. |
| Priority | MUST |
| Owner | Project OS |
| Status | PI — Artifacts versioned partially; release CM incomplete |
| Acceptance criteria | Observable behavior satisfies: Build and verification evidence identifies its source revision and execution configuration. |
| Verification | Test / Partial |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-NFR-CM-004

| Field | Value |
|---|---|
| Requirement | Generate a release configuration manifest from authoritative Project OS records. |
| Priority | SHOULD |
| Owner | Project OS |
| Status | PI — Artifacts versioned partially; release CM incomplete |
| Acceptance criteria | Security and configuration rule: No engineering result should be treated as reproducible or release-ready unless its source configuration, execution context and associated evidence can be identified. |
| Verification | Test / Partial |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.


---

## 18. Deployment and Distributed Workers

### Deployment model

- **Pi 5:** always-on controller (Master, Project OS, Broker control plane, light services).
- **Workers:** KiCad, heavy Docling, large builds, serious GUI automation.

Worker offline → tasks BLOCKED (not fake success). Workers authenticate; same Broker policy model.



---

## 19. Technology Selection

See `PYRA_TECHNICAL_RESEARCH_REGISTER.md` and `PYRA_ARCHITECTURE_DECISION_REGISTER.md`.

Normative classes: Core / Optional / Evaluate / Deferred / Rejected per product v3.0 §19. Rejected: CrewAI, OpenClaw-as-core, cFS. Do not install every listed tool by default.


### Functional / NFR requirements — Technology governance

#### PYRA-NFR-TECH-001

| Field | Value |
|---|---|
| Requirement | Every adopted technology has a documented purpose and architectural owner. |
| Priority | MUST |
| Owner | Architecture governance |
| Status | PN — Tech governance process docs only |
| Acceptance criteria | Observable behavior satisfies: Every adopted technology has a documented purpose and architectural owner. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-NFR-TECH-002

| Field | Value |
|---|---|
| Requirement | Technology adoption records identify version, license and relevant usage restrictions. |
| Priority | MUST |
| Owner | Architecture governance |
| Status | PN — Tech governance process docs only |
| Acceptance criteria | Observable behavior satisfies: Technology adoption records identify version, license and relevant usage restrictions. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-NFR-TECH-003

| Field | Value |
|---|---|
| Requirement | Core platform responsibilities are not duplicated by competing orchestration components. |
| Priority | MUST |
| Owner | Architecture governance |
| Status | PN — Tech governance process docs only |
| Acceptance criteria | Observable behavior satisfies: Core platform responsibilities are not duplicated by competing orchestration components. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-NFR-TECH-004

| Field | Value |
|---|---|
| Requirement | External providers are accessed through replaceable adapters where applicable. |
| Priority | MUST |
| Owner | Architecture governance |
| Status | PN — Tech governance process docs only |
| Acceptance criteria | Observable behavior satisfies: External providers are accessed through replaceable adapters where applicable. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-NFR-TECH-005

| Field | Value |
|---|---|
| Requirement | Technology status distinguishes selected, implemented, tested and production-validated capabilities. |
| Priority | MUST |
| Owner | Architecture governance |
| Status | PN — Tech governance process docs only |
| Acceptance criteria | Observable behavior satisfies: Technology status distinguishes selected, implemented, tested and production-validated capabilities. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-NFR-TECH-006

| Field | Value |
|---|---|
| Requirement | Technology evaluations include resource, cost, security and maintenance comparisons. |
| Priority | SHOULD |
| Owner | Architecture governance |
| Status | PN — Tech governance process docs only |
| Acceptance criteria | Observable behavior satisfies: Technology evaluations include resource, cost, security and maintenance comparisons. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.

#### PYRA-NFR-TECH-007

| Field | Value |
|---|---|
| Requirement | Core dependencies and external integrations are periodically reviewed for compatibility and lifecycle changes. |
| Priority | SHOULD |
| Owner | Architecture governance |
| Status | PN — Tech governance process docs only |
| Acceptance criteria | Technology selection rule: PYRA owns its architecture, project state, authorization and execution policies. Third-party technologies provide replaceable capabilities; they must not become competing control planes. |
| Verification | Inspection / Not verified |
| Evidence | Drive v3.0 + gap analysis |

**Behavior:** Satisfy the normative statement. Persist relevant artifacts/evidence in Project OS; mediate host/hardware side effects exclusively through Device Broker; fail closed on authorization failures.

**Failure handling:** Record FAILED/BLOCKED/DENIED with reason; never coerce incomplete evidence to PASS; retain audit for L2/L3 attempts.

**Security:** Enforce L0–L3; no agent self-escalation; operation-bound single-use L3 approvals where applicable; redact secrets from logs/prompts.


---

## 20. Requirements and Acceptance Criteria

### Product-level acceptance (definition of done for target platform)

1. Mark stoppable; Master serves other clients on shared Project OS.
2. NL eng objective → project + requirement IDs + WBS.
3. KiCad worker path produces ERC/DRC evidence.
4. Firmware changes in git with build evidence.
5. Programming requires operation-bound approval with probe/target/hash evidence.
6. Verification PASS always cites evidence IDs.
7. Broker audits terminal and hardware mutations.
8. MCP cannot bypass Broker.
9. RAG citations + project isolation for eng answers.
10. Messaging or web channel can complete an L3 approval.
11. Qualification gates record human authority; no auto “certified” claims.
12. Security deny-path tests remain green as capabilities expand.

### Requirement change log

| Change | Detail |
|---|---|
| Normalized short IDs | `DEV-*`,`RAG-*`,`MCP-*`,`AUT-*`,`COM-*`,`GWS-*`,`MOD-*`,`COD-*` → `PYRA-FR-*` |
| Retained full IDs | All `PYRA-FR-*` / `PYRA-NFR-*` from Drive §§4–20 |
| Disposition | All original requirements Retained or Refined (acceptance/owner/verification added); none Rejected |

---

## 21–22. Gap analysis and roadmap

See companion files:

- `PYRA_CURRENT_TARGET_GAP_ANALYSIS.md`
- `PYRA_ARCHITECTURE_DECISION_REGISTER.md`
- Product streams A–I and open decisions OD-* retained from Drive v3.0.

---

## Appendix A — Test execution evidence

```text
Command: PYDANTIC_AI_NO_BANNER=1 /home/hem/pyra/agent-os/.venv/bin/python -m pytest /home/hem/pyra/tests -q
Environment: Raspberry Pi host, repo /home/hem/pyra, sandbox network-limited OK for unit suite
Result: 256 passed in 19.78s (2026-12-06)
Limitations: Does not prove live west builds, physical MCU program/verify, KiCad, MCP SDK, or worker execution
```

## Appendix B — Defining principle

PYRA must not merely generate engineering outputs. It must manage the engineering process, validate work with tools and evidence, expose uncertainty, preserve auditable history, and support accountable human approval — without claiming certification by automation alone.

*— End of PYRA Implementation-Level System Requirements v1.0 —*
