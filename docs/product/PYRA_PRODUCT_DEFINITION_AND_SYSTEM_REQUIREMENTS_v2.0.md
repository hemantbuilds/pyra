# PYRA — Product Definition, System Requirements and Target Architecture

| Field | Value |
|---|---|
| **Document title** | PYRA — Product Definition, System Requirements and Target Architecture |
| **Version** | **2.0 — Proposed Expanded Product Definition** |
| **Status** | AUTHORITATIVE PRODUCT DEFINITION (proposed expansion over Architecture Baseline v1.0) |
| **Date** | 2026-12-06 |
| **Host baseline studied** | Raspberry Pi 5, 8 GB RAM, Debian 13, ARM64, Ollama, Hailo-8, Mark-LIII |
| **Authority relationship** | This document defines the *target product*. Architecture Baseline v1.0 remains the frozen *implementation baseline* until Architecture Change Requests (ACRs) are approved. Where this document extends Baseline, changes are marked **EXTEND**, **RE-EVALUATE**, or **ACR REQUIRED**. |
| **Scope of this exercise** | Documentation and requirements engineering ONLY. No code, installs, commits, or claimed implementations of new features. |

---

## 1. Document control and revision history

| Rev | Date | Author role | Summary |
|---|---|---|---|
| 1.0 | 2026-11-10 | Architecture freeze | `docs/architecture/PYRA_ARCHITECTURE_BASELINE.md` — Hybrid Alt C frozen |
| 1.x | 2026-11-10 → 2026-11-22 | Implementation | Phases 0–7 + host ops repair documented in `docs/implementation/*`, `docs/operations/*` |
| **2.0** | **2026-12-06** | Product / systems architecture | This document — expanded Personal AI OS product definition, multi-frontend, full engineering lifecycle, MCP/RAG/EDA/comms |

**Source hierarchy for claims about “what exists today”:**

1. Live code under `agent-os/`, `Mark-LIII/plugins/pyra_dot.py`, `scripts/`, `tests/`
2. Phase reports (`PHASE5*`, `PHASE6*`, `PHASE7*`) and `docs/operations/PYRA_RUNTIME_INTEGRATION_DIAGNOSTIC.md`
3. Architecture Baseline v1.0 and freeze ADRs
4. Historical design docs `00`–`14` and `PYRA_AGENT_TEAM_PLAN.md` (superseded where they conflict)

**Known stale documents (do not use as current implementation truth):**

- `docs/implementation/IMPLEMENTATION_STATUS.md` still claims Phase 5+ “Not started”
- Baseline §11.1 / roadmap still list L2/L3 and approval tokens as “not yet” — **code has advanced**
- Freeze OV-2 / OV-5 marked incomplete at freeze time — **later implemented** (with restrictions)

---

## 2. Executive summary

**PYRA** is a local-first **Personal AI Operating System**: a coordinated engineering and automation platform in which a central Master intelligence decomposes work, specialist agents reason and produce structured artifacts, deterministic services execute tools and hardware operations, and Project OS preserves durable project truth across interfaces and restarts.

**Mark-LIII is one frontend, not the product.** The same Master, Project OS, Agent Runtime, Device Broker, and Engineering OS must be reachable from voice, web, CLI, messaging bots, REST/MCP clients, and future mobile apps.

**What exists today (verified against repo + phase reports):** Mark → Dot → Master control plane; Project OS; Device Broker L0–L3 with session-bound L2 and operation-bound L3 approvals; Engineering OS discovery + L2 bring-up path; Agent Runtime with research + seven engineering specialists; ModelGateway (Ollama; LiteLLM deferred); host ops for desktop discovery / allowlisted launch / Wikipedia search fallback; regression **256 passed** after 2026-11-22 ops repair. Physical MCU program/verify and live Zephyr `west` builds were **not** demonstrated on the demo host.

**What this v2.0 definition adds as target product:** multi-frontend identity and API gateway; expanded agent roster (management, hardware/EDA, firmware, verification, automation); full requirements→PCB→firmware→HIL lifecycle with KiCad-centric EDA; comprehensive Device Broker terminal/OS execution; MCP client+server ecosystem; RAG knowledge plane; Google Workspace; Telegram/WhatsApp channels; Cursor/coding-agent integration; Automation OS (n8n); distributed workers beyond the Pi; evidence/traceability as a first-class subsystem.

**Non-negotiable product rules retained and extended:**

- AI proposes; deterministic tools execute; evidence proves results.
- Device Broker remains the only authorized host/hardware execution path.
- Internal tools use BrokerClient → Device Broker; MCP is interoperability, not a bypass.
- Agents cannot self-authorize or escalate privileges.
- Build ≠ flash ≠ boot ≠ verified requirement.
- Project context is never “only in chat.”

---

## 3. Product vision

PYRA must become an integrated AI engineering and automation environment capable of taking an engineering objective from idea through requirements, research, system/hardware/firmware/software design, simulation, procurement support, bring-up, programming, debugging, HIL/system test, documentation, and long-term maintenance — while also supporting personal/technical automation and multi-channel access.

It must **not** be designed as:

- a conventional chatbot,
- a voice-assistant wrapper around shell commands,
- a single autonomous agent with unrestricted root,
- or a proprietary replacement for KiCad, compilers, debuggers, or CI systems.

It **must** orchestrate established engineering tools, persist project truth, coordinate specialist agents, and keep humans in the loop for irreversible and safety-sensitive actions.

---

## 4. Product goals and non-goals

### 4.1 Goals

| ID | Goal |
|---|---|
| G1 | Frontend-independent Personal AI OS with Mark as a replaceable face |
| G2 | Master-coordinated multi-agent engineering team with contracts and evidence |
| G3 | End-to-end embedded product lifecycle (requirements → PCB → FW → verify) |
| G4 | Comprehensive, audited device and terminal access without Broker bypass |
| G5 | MCP ecosystem for external tools; PYRA also exposable as MCP |
| G6 | RAG over datasheets, manuals, repos, and project artifacts with citations |
| G7 | Multi-channel ops (web, Telegram, WhatsApp, CLI, API) on shared state |
| G8 | Local-first with optional cloud/Cursor coding specialists |
| G9 | Pi as always-on controller; heavy EDA/build/sim on workers |
| G10 | Traceability: requirements ↔ design ↔ tests ↔ evidence |

### 4.2 Non-goals

| ID | Non-goal |
|---|---|
| NG1 | Replacing KiCad / Zephyr / OpenOCD with a closed proprietary EDA stack |
| NG2 | Making n8n or LangGraph the “brain” or Master |
| NG3 | Unrestricted model-controlled root shell as the default tool |
| NG4 | Claiming ERC/DRC/build/flash success without tool evidence |
| NG5 | Binding product identity to Mark-LIII internals |
| NG6 | Exposing privileged local APIs directly from a static GitHub Pages site |
| NG7 | Allowing one project’s confidential knowledge to leak into another |
| NG8 | Shipping every heavy tool on the Raspberry Pi 5 |

---

## 5. Current project state

### 5.1 Host environment (observed)

- Raspberry Pi 5, ~8 GB RAM, Debian 13, ARM64, Wayland/labwc
- Ollama with `qwen2.5:3b`, `gemma3:1b` (current local models — not product ceiling)
- Hailo-8 present (perception accelerator; not chat LLM)
- Master+Dot: `127.0.0.1:8765` via `scripts/pyra-master.sh`
- Work root: `~/PyraWork`

### 5.2 Implementation chronology (evidence-based)

| Phase | Capability | Status | Evidence |
|---|---|---|---|
| 0 | Architecture mapping | Complete | `ARCHITECTURE_MAPPING.md` |
| 1 | Master + Dot + Mark plugin | Complete | `agent-os/master`, `Mark-LIII/plugins/pyra_dot.py` |
| 2 | Project OS | Complete | `agent-os/project_os/` |
| 3 | Device Broker L0/L1 | Complete | `agent-os/device_broker/` |
| 4 | Eng OS discovery | Complete | `engineering_os/` |
| 5a | Official MCP SDK PoC | **Not done** | Baseline OV-1 |
| 5b–5d1 | Runtime, research, ModelGateway hardening | Complete w/ limits | Phase reports; LiteLLM deferred |
| 6 / 6.1 | L2 build/serial + session trust | Complete w/ restrictions | 214→233 tests |
| 7 | 7 specialists + L3 approvals + eng workflow | Complete w/ restrictions | 252 tests; no live RT1170 program |
| Ops 2026-11-22 | Start script, desktop, launch, search | Complete w/ limits | 256 tests; Wayland/DDG limits |

### 5.3 Proven vs not proven on demo host

**Proven:** Master/Dot health; Mark-shaped interact; Project OS artifacts; specialist fan-out; USB discovery; L2/L3 security deny paths; desktop session info; mousepad launch; Wikipedia search; start/stop script.

**Not proven:** live `west` Zephyr build; physical RT1170 program/verify; Wayland input synthesis/screenshots; general web ranking search; n8n plane; official MCP SDK; LangGraph durability; KiCad EDA loop; multi-frontend auth.

---

## 6. Existing architecture and implementation

### 6.1 Control plane (as implemented)

```text
User
  → Mark-LIII (Gemini Live face)
      → plugins/pyra_dot.py  POST /dot/v1/interact
          → DotGateway (in-process)
              → Master Orchestrator
                  → ModelGateway (Ollama classify/fallback)
                  → Project OS | Agent Runtime | Engineering OS | Broker handlers
                      → BrokerClient → Device Broker → host/hardware
```

**Dot is not a separate service.** If Master is down, Dot is down.

### 6.2 Implemented specialists

`echo`, `broker_probe`, `research`, `planning`, `requirements`, `architecture`, `hardware_eng`, `firmware_eng`, `verification`, `documentation`.

Phase 7 workflow order: plan → requirements → architecture → hardware → firmware → Eng OS build → verification plan → NeedsConfirm → program → verification report → documentation.

### 6.3 Device Broker tools today

| Level | Tools (implemented) |
|---|---|
| L0 | FS read/info, system/platform/toolchain info, USB/serial/probe enum, desktop_session_info, web_search, history |
| L1 | FS write/copy/mkdir, run_allowed_command, launch_application |
| L2 | west_build, serial_capture_passive (session-bound) |
| L3 | program_firmware, erase_flash (session + operation-bound approval) |

### 6.4 Existing decision disposition for v2.0

| Existing decision | Disposition | Notes |
|---|---|---|
| Master central coordinator | **Retain unchanged** | Frontend-independent APIs required |
| Project OS authoritative state | **Retain with extension** | Expand schema for reqs/BOM/EDA/tests/RAG |
| Agent Runtime + PydanticAI | **Retain with extension** | Larger roster; coding-agent adapters |
| ModelGateway PYRA-owned | **Retain with extension** | Cursor/cloud routing policies |
| LiteLLM CONDITIONAL | **Retain** | Adopt only if measurable value |
| Device Broker mandatory | **Retain with extension** | Terminal sessions, richer OS/HW ops, workers |
| BrokerClient internal path | **Retain unchanged** | |
| MCP external interoperability | **Retain with extension** | Official SDK client+server; registry; trust |
| n8n Automation OS (not brain) | **Retain with extension** | Licensing SUL constraints documented |
| LangGraph selective | **Retain / re-evaluate timing** | Needed when multi-day durable graphs exceed Project OS checkpoints |
| Operation-bound L3 approvals | **Retain with extension** | Broader privileged-op taxonomy |
| Serial op separation | **Retain unchanged** | |
| Mark plugin face | **Retain with extension** | Mark becomes *one* of many frontends — **ACR** for product identity wording |
| No OpenClaw/CrewAI/cFS as core | **Retain** | |
| Playwright-first desktop | **Retain / extend** | Wayland limits remain; remote desktop/worker paths |

**ACR REQUIRED (product-level):** Explicitly redefine Mark as non-central frontend; introduce Identity/API Gateway; introduce Knowledge/RAG plane; introduce Communication adapters; introduce Worker execution plane; expand Device Broker to comprehensive terminal/OS control under policy.

---

## 7. Target product architecture

### 7.1 Logical architecture (target)

```text
┌──────────────────────────────────────────────────────────────────────────┐
│ FRONTENDS (replaceable)                                                  │
│ Mark-LIII │ Web App │ CLI │ Telegram │ WhatsApp │ MCP clients │ Mobile │
└───────────────────────────────┬──────────────────────────────────────────┘
                                │ AuthN/AuthZ + session
                    ┌───────────▼───────────┐
                    │  API Gateway / Edge   │  (TLS, tokens, rate limit,
                    │  + Notification Hub   │   no privileged APIs on GH Pages)
                    └───────────┬───────────┘
                                │
                    ┌───────────▼───────────┐
                    │     PYRA MASTER       │  intent, plan, delegate,
                    │     (coordinator)     │  approvals, consolidate
                    └───────────┬───────────┘
          ┌───────────┬─────────┼─────────┬───────────┬────────────┐
          ▼           ▼         ▼         ▼           ▼            ▼
   Project OS   Agent Runtime  ModelGw  Eng OS   Automation OS   Knowledge
   (truth)      (specialists)  (models) (det.)   (n8n)           (RAG)
          │           │                    │
          │           ▼                    ▼
          │     BrokerClient ────────► Device Broker ◄── MCP Adapter
          │                            (policy/audit)
          │                                 │
          └──────── artifacts/evidence ─────┤
                                            ▼
                              Host / Probes / Workers / Lab gear
```

### 7.2 Architecture diagrams (normative sketches)

**D1 — Complete target architecture:** as §7.1.

**D2 — Master and agent team:** Master → Runtime registry → specialist pool; Project OS shared state; BrokerClient only for tools.

**D3 — Engineering lifecycle:** see §13.

**D4 — Hardware design workflow:** Requirements → Component research → Schematic (KiCad) → ERC → PCB → DRC → Review gates → Manufacturing outputs.

**D5 — Firmware workflow:** HW context → Architecture → Sources in repo → Build → Static/unit → Flash (approved) → Runtime evidence → Link to requirements.

**D6 — Device access:** Caller → Broker session → policy → executor (local or worker) → evidence/audit.

**D7 — MCP ecosystem:** External MCP servers → PYRA MCP Client → policy map → Broker or Integration Service; PYRA MCP Server exposes approved read/act tools to external hosts.

**D8 — RAG pipeline:** Ingest → parse/OCR → chunk → embed → index → retrieve → cite → answer; project isolation filters.

**D9 — Automation:** Master emits workflow intent → n8n webhook/MCP → deterministic nodes → callback to Project OS/Master.

**D10 — Frontends:** All channels → Gateway → Master; approvals can complete on any authenticated channel.

**D11 — Distributed compute:** Pi controller + Linux workstation worker(s) for KiCad/sim/large builds; cloud models optional.

### 7.3 Core requirements — platform identity

| ID | Name | Priority | Description | Acceptance |
|---|---|---|---|---|
| PYRA-FR-PLT-001 | Frontend independence | MUST | Master and Project OS operate without Mark process | Master reachable via API/CLI with Mark stopped |
| PYRA-FR-PLT-002 | Shared project truth | MUST | All frontends read/write same Project OS | Create project on CLI; visible on web/Telegram |
| PYRA-FR-PLT-003 | Evidence over claims | MUST | Critical claims require tool evidence records | Verification agent cannot PASS without evidence ID |
| PYRA-FR-PLT-004 | Broker exclusivity | MUST | Host/hardware effects only via Device Broker | No specialist path mutates host outside Broker audit |

---

## 8. Master AI design

### 8.1 Role

The Master is the **central intelligence and coordinator**. It does not monopolize specialized engineering work. It understands requests and project context; decomposes objectives; selects specialists; manages dependencies, parallelism, approvals, failures, and consolidation; and maintains operational awareness of projects, tasks, agents, configs, tests, and history.

### 8.2 Interfaces

| Peer | Interaction |
|---|---|
| Frontends / Gateway | Authenticated interact, streaming events, approval responses |
| Agent Runtime | `run(AgentTask)`, cancel, status |
| Project OS | CRUD projects/tasks/artifacts/decisions/approvals |
| ModelGateway | Intent classification, planning, summarization |
| Engineering OS | Deterministic eng stages |
| Device Broker | Via services/handlers or eng client sessions — never raw shell |
| Automation OS | Trigger/monitor n8n workflows |
| Knowledge/RAG | Retrieve cited context for planning |
| Notification Hub | Progress, approvals, failures |

### 8.3 Requirements

| ID | Name | Priority | Acceptance |
|---|---|---|---|
| PYRA-FR-MAS-001 | Intent understanding | MUST | Classifies engineering vs project vs device vs research intents with deterministic rules + model fallback |
| PYRA-FR-MAS-002 | Task decomposition | MUST | Produces WBS with dependencies stored in Project OS |
| PYRA-FR-MAS-003 | Specialist selection | MUST | Maps tasks to registered agents by capability tags |
| PYRA-FR-MAS-004 | Approval orchestration | MUST | Sensitive ops enter WAITING_FOR_APPROVAL; resume on authenticated confirm |
| PYRA-FR-MAS-005 | Resume interrupted work | MUST | After restart, incomplete workflows reload from Project OS |
| PYRA-FR-MAS-006 | Conflict arbitration | SHOULD | Detects conflicting specialist outputs; requests review or human decision |
| PYRA-FR-MAS-007 | Mark independence | MUST | No Master import of Mark UI modules |

### 8.4 Non-requirements

Master must not: execute hardware ops itself; hold the only copy of project state in LLM context; authorize its own privilege escalation; or depend on a single model provider.

---

## 9. Multi-agent team architecture

### 9.1 Design rules

- Every agent has id, responsibility, I/O contracts, tools, permissions, dependencies, validation, escalation.
- Do not invent agents only to inflate count; prefer capability modes inside a parent agent when overlap is high.
- Agents register via Agent Runtime; lifecycle: register → instantiate → schedule → monitor → pause/resume → terminate.
- Shared context = Project OS artifacts + approved knowledge retrieval; isolated context = agent scratch + run transcript.
- Agents must not silently overwrite others’ artifacts; writes are versioned with ownership and review state.
- Parallelism allowed when dependencies and artifact locks permit; sequential when evidence gates require it.

### 9.2 Initial roster strategy

| Role group | Independent agents (target) | May start as modes |
|---|---|---|
| Management | `master` (system), `project_mgr`, `research`, `requirements`, `systems`, `risk_review` | — |
| Hardware | `hw_architect`, `electronics`, `pcb_design`, `hw_bringup` | power/SI/lab as modes of electronics/pcb/bringup |
| Firmware/SW | `fw_architect`, `fw_dev`, `host_sw`, `devops_ci`, `code_review` | RTOS/driver/bootloader/protocol as fw_dev modes |
| Verification | `test_planning`, `hil`, `system_vnv`, `documentation` | unit/integration as modes |
| Automation/ops | `automation`, `gws`, `comms`, `github_ops`, `knowledge` | calendar/notify as modes |

### 9.3 Lifecycle requirements

| ID | Priority | Acceptance |
|---|---|---|
| PYRA-FR-AGT-001 | MUST | Runtime registry lists agents with contracts and max level |
| PYRA-FR-AGT-002 | MUST | Master invokes only via Runtime; no direct PydanticAI from Master |
| PYRA-FR-AGT-003 | MUST | Agent tool calls go through BrokerClient with allowlist |
| PYRA-FR-AGT-004 | MUST | Artifact writes include agent_id, timestamp, parent_task_id, version |
| PYRA-FR-AGT-005 | SHOULD | Parallel runs acquire advisory locks on owned artifact kinds |

---

## 10. Agent responsibilities and contracts

> Status column: **I** = implemented today; **P** = proposed target; **E** = existing to extend.

### 10.1 Management and coordination

#### Agent: `project_mgr` (P)

| Field | Content |
|---|---|
| Responsibility | Plans, schedules, milestones, status |
| Inputs | Objective, constraints, Project OS snapshot |
| Outputs | ProjectPlan, schedule, task graph |
| Tools | Project OS APIs; read-only knowledge |
| Permissions | L0 (+ L1 project file writes via Broker) |
| Model | Medium reasoning local/cloud |
| Independent? | Yes for planning; delegates execution |
| Validation | Plan references requirements IDs; tasks have owners |
| Escalation | Ambiguous scope → clarify with user |

#### Agent: `research` (I/E)

| Field | Content |
|---|---|
| Responsibility | Technical/web/datasheet research with citations |
| Inputs | Research brief, project filters |
| Outputs | ResearchReport + source list |
| Tools | web_search (L0); RAG retrieve; Drive read (future MCP) |
| Permissions | L0 |
| Validation | Claims cite sources; separates vendor vs web |

#### Agent: `requirements` (I/E)

| Field | Content |
|---|---|
| Responsibility | Functional/NFR capture, clarification, acceptance criteria, traceability stubs |
| Outputs | SystemRequirements with IDs |
| Validation | Each MUST req has verification method |

#### Agent: `systems` (P)

| Field | Content |
|---|---|
| Responsibility | System architecture, HW/SW partition, ICDs, risk inputs |
| Outputs | SystemArchitecture, ICD drafts, diagrams (Mermaid/PlantUML) |
| Dependencies | requirements |

#### Agent: `risk_review` (P)

| Field | Content |
|---|---|
| Responsibility | Design reviews, risk register, issue tracking |
| Outputs | RiskRegister, ReviewFindings |
| Independent? | Review-only; cannot approve L3 |

### 10.2 Hardware engineering team

#### `hw_architect` (P) — block diagrams, stack-up strategy, major IC selection rationale  
#### `electronics` (P) — circuit blocks, pin maps, power tree; may include Power/SI modes  
#### `component_sourcing` (P mode or agent) — datasheets, alts, lifecycle, BOM drafts  
#### `pcb_design` (P) — KiCad schematic/PCB generation & edits via worker tools  
#### `pcb_review` (P) — ERC/DRC orchestration, review checklist, never equates DRC=correct design  
#### `simulation` (P) — ngspice/etc. netlist+results as evidence  
#### `hw_bringup` (P/E from eng OS) — discovery, first-power, peripheral checks  
#### `lab_instrumentation` (P) — optional instrument APIs

**CopperPilot philosophy (research finding):** Prefer bolt-on AI that drives **existing KiCad projects** with deterministic `kicad-cli` ERC/DRC evidence, rather than a closed proprietary EDA. CopperPilot’s **CLI client is MIT** but the **hosted design agent is commercial** (account required; paid tiers). PYRA recommendation: **EVALUATE** CopperPilot as optional specialist backend; **ADOPT** KiCad + `kicad-cli` as mandatory open toolchain; do not make CopperPilot a hard dependency.

### 10.3 Firmware and software team

#### `fw_architect` (P), `fw_dev` (P/E from `firmware_eng`), `host_sw` (P), `backend_api` (P), `frontend_dev` (P), `devops_ci` (P), `code_review` (P), coding-agent adapter (Cursor/ACP) (P)

Firmware agents must edit **real repositories**, derive context from approved hardware docs, and validate against datasheets/reference manuals — schematic extraction alone is insufficient.

### 10.4 Verification team

#### `test_planning` (P/E), `unit_test` (P mode), `integration_test` (P mode), `hil` (P), `system_vnv` (P/E `verification`), `debug_fa` (P), `documentation` (I/E)

**Hard rule:** Verification never marks PASS without recorded evidence artifact IDs.

### 10.5 Automation and personal ops

#### `automation` (P), `gws` (P), `comms` (P), `github_ops` (P), `knowledge` (P)

---

## 11. Project OS and memory

### 11.1 Authority

Project OS remains the **authoritative** store for projects, tasks, decisions, artifacts, approvals, and history. Conversational memory is ephemeral assistance only.

### 11.2 Target data domains

Projects · Requirements · Tasks/Milestones · Agent assignments · Decisions · Architecture · Hardware designs (KiCad paths) · Firmware/software repos · Documents/datasheets · BOMs · Test plans/results · Build artifacts · Programming records · Runtime logs · Approvals · Risks/Issues · Event history · RAG index pointers

### 11.3 Requirements

| ID | Priority | Acceptance |
|---|---|---|
| PYRA-FR-POS-001 | MUST | Survive process restart with intact active project |
| PYRA-FR-POS-002 | MUST | Engineering artifacts versioned (latest + stamped) |
| PYRA-FR-POS-003 | MUST | Cross-project isolation for memory and RAG |
| PYRA-FR-POS-004 | SHOULD | Export/import project bundle |
| PYRA-FR-POS-005 | MUST | Distinguish agent chat memory ≠ project memory ≠ workflow state ≠ global knowledge |

**Technology:** Retain SQLite+filesystem core on Pi (**RETAIN**); **EVALUATE** PostgreSQL+pgvector on worker/server when multi-user/RAG scale demands it.

---

## 12. Workflow orchestration and long-running tasks

### 12.1 Ownership model

| Concern | Owner |
|---|---|
| Intent & consolidation | Master |
| Specialist execution | Agent Runtime |
| Deterministic eng steps | Engineering OS |
| External deterministic automations | n8n |
| Durable multi-day graphs | Selective LangGraph **or** extended Project OS task graph — **open decision OD-WF-01** |
| Authoritative state | Project OS |

### 12.2 Task states (normative)

`CREATED` → `PLANNED` → `READY` → `RUNNING` → (`BLOCKED` \| `WAITING_FOR_APPROVAL`) → (`FAILED` \| `CANCELLED` \| `COMPLETED`) → `VERIFIED` (optional gate)

A task is not COMPLETED merely because an agent returned a successful-looking message.

### 12.3 Requirements

| ID | Priority | Acceptance |
|---|---|---|
| PYRA-FR-WF-001 | MUST | Dependency graph persisted |
| PYRA-FR-WF-002 | MUST | Pause/resume/cancel supported |
| PYRA-FR-WF-003 | MUST | Approval wait does not lose state on restart |
| PYRA-FR-WF-004 | SHOULD | Parallel branches with merge gates |
| PYRA-FR-WF-005 | MUST | Progress events emitted to Notification Hub |

---

## 13. Complete engineering lifecycle

### 13.1 End-to-end flow

```text
Idea → Intake Q&A → Requirements → Research/Feasibility → System Architecture
  → Hardware Arch → Electronics → Schematic → PCB → DRC/ERC/Review
  → Firmware Arch → FW Impl → Host/SW (as needed) → Simulation
  → Procurement support → Bring-up → Build → Program (approved)
  → Debug → Unit/Integration/HIL/System V&V → Docs → Maintenance
```

### 13.2 Project initiation

| ID | Priority | Description | Acceptance |
|---|---|---|---|
| PYRA-FR-ENG-001 | MUST | NL objective creates Project OS project | Project id returned; initial WBS stored |
| PYRA-FR-ENG-002 | MUST | Missing critical info triggers clarification questions | No irreversible design without answered MUST gaps |
| PYRA-FR-ENG-003 | SHOULD | Complexity/risk estimate produced | Estimate artifact linked to project |

### 13.3 Sequence (happy path)

1. User states objective on any frontend.  
2. Master creates/switches project; `project_mgr` + `requirements` run.  
3. Research/systems produce architecture + ICD stubs.  
4. Hardware path produces KiCad workspace + BOM + reviews.  
5. Firmware path binds to approved HW context and repo.  
6. Eng OS/Broker execute build/bring-up/program with evidence.  
7. Verification links tests to requirements; documentation consolidates.

---

## 14. Systems engineering

Deliverables: system block diagrams; subsystem decomposition; HW/SW partitioning; interfaces; communication/power architecture; data-flow; timing/performance analysis; FMEA/risk inputs; ICDs.

Diagram tooling: **ADOPT** Mermaid for docs; **ADOPT** PlantUML where sequence/deployment denser; store source alongside rendered artifacts in Project OS.

| ID | Priority | Acceptance |
|---|---|---|
| PYRA-FR-SYS-001 | MUST | Architecture artifacts reference requirement IDs |
| PYRA-FR-SYS-002 | MUST | ICDs define owner, protocol, rate, voltage, error handling |
| PYRA-FR-SYS-003 | SHOULD | Change to ICD triggers impact analysis task |

---

## 15. Hardware engineering

### 15.1 Philosophy

Inspired by CopperPilot: **work inside real EDA projects**; use AI for research, generation, review; use **KiCad deterministic checks** as evidence; never treat AI prose as electrical truth.

### 15.2 Capability requirements

| ID | Priority | Capability |
|---|---|---|
| PYRA-FR-HW-001 | MUST | Component research with datasheet citations |
| PYRA-FR-HW-002 | MUST | Preliminary BOM with MPN, alts, lifecycle notes |
| PYRA-FR-HW-003 | MUST | Generate/modify KiCad schematics on a worker with project isolation |
| PYRA-FR-HW-004 | MUST | Footprint/symbol validation gates |
| PYRA-FR-HW-005 | MUST | PCB placement/routing support (human-gated for complex high-speed) |
| PYRA-FR-HW-006 | MUST | Distinguish AI review vs ERC/DRC vs simulation vs human review vs prototype |
| PYRA-FR-HW-007 | MUST | ERC/DRC pass ≠ “design correct” labeling |

### 15.3 Evidence classes

| Class | Meaning |
|---|---|
| Proposed | Agent suggestion only |
| Generated | Files written, unverified |
| Tool-validated | ERC/DRC/sim executed with reports |
| Human-approved | Engineer acceptance recorded |
| Prototype-validated | Lab measurements recorded |

---

## 16. KiCad and EDA integration

### 16.1 Mandatory toolchain

| Tool | Role | License | Recommendation |
|---|---|---|---|
| KiCad | Schematic/PCB | GPL-3+ (open source) | **ADOPT** |
| `kicad-cli` | ERC/DRC/export automation | Same | **ADOPT** |
| ngspice | SPICE (via KiCad) | BSD-ish open | **ADOPT** as available |
| CopperPilot hosted | AI PCB agent | Commercial; CLI MIT thin client | **EVALUATE** optional |
| FreeCAD / OpenSCAD | Mechanics | LGPL/GPL | **CONDITIONAL** |
| LTspice | Sim | Proprietary free; automation limits | **DEFER**/manual |
| OpenEMS | EM | GPL | **DEFER** |
| Verilator / Icarus | Digital sim | open | **CONDITIONAL** if FPGA/HDL |

**ARM64 note:** Prefer running KiCad GUI/`kicad-cli` on an **x86_64 or well-supported Linux workstation worker**. Do not require full KiCad on the Pi controller.

### 16.2 CLI evidence pattern (normative)

```text
kicad-cli sch erc --format json --exit-code-violations -o erc.json board.kicad_sch
kicad-cli pcb drc --format json --schematic-parity --exit-code-violations -o drc.json board.kicad_pcb
```

Exit code and JSON reports become Project OS evidence artifacts.

| ID | Priority | Acceptance |
|---|---|---|
| PYRA-FR-EDA-001 | MUST | KiCad projects live under project workspace paths |
| PYRA-FR-EDA-002 | MUST | ERC/DRC invoked via Broker/worker with stored reports |
| PYRA-FR-EDA-003 | SHOULD | Gerber/BOM export jobsets automated for release candidates |

---

## 17. Component research and BOM

| ID | Priority | Acceptance |
|---|---|---|
| PYRA-FR-BOM-001 | MUST | BOM entries include MPN, manufacturer, qty, refs, sources |
| PYRA-FR-BOM-002 | MUST | Datasheet URIs stored; retrieval citeable via RAG |
| PYRA-FR-BOM-003 | SHOULD | Lifecycle/availability flags (active/NRND/obsolete) when sources allow |
| PYRA-FR-BOM-004 | MUST | Unverified distributor claims labeled unverified |

---

## 18. Simulation and design verification

| Kind | Tooling direction | Evidence |
|---|---|---|
| Electrical ERC | kicad-cli | JSON report |
| PCB DRC + schematic parity | kicad-cli | JSON report |
| Analog SPICE | ngspice | Raw + plotted summaries |
| Digital | Verilator/Icarus when applicable | Logs |
| SI/thermal | Review checklists + later tools | Explicit uncertainty if not simulated |

| ID | Priority | Acceptance |
|---|---|---|
| PYRA-FR-SIM-001 | MUST | Simulation results stored with netlist hash + command |
| PYRA-FR-SIM-002 | MUST | Failed sim blocks “verified” claims |

---

## 19. Firmware engineering

### 19.1 Scope

Architecture, MCU selection analysis, HAL/drivers, clocks/pinmux, IRQ/DMA, RTOS, memory, bootloader/update, protocols, diagnostics, power/fault, security features, tests, build configs, debug.

### 19.2 Platform profiles (evaluate / adopt as required)

Zephyr · FreeRTOS · RTEMS · Embedded Linux · Bare-metal · NXP MCUXpresso · STM32Cube · ESP-IDF · PlatformIO · CMake · GCC/Clang · Rust embedded (conditional)

### 19.3 Requirements

| ID | Priority | Acceptance |
|---|---|---|
| PYRA-FR-FW-001 | MUST | Firmware lives in version-controlled project repo |
| PYRA-FR-FW-002 | MUST | Pin/peripheral config traceable to approved HW docs |
| PYRA-FR-FW-003 | MUST | Datasheet/ref-manual validation tasks exist for critical peripherals |
| PYRA-FR-FW-004 | SHOULD | Toolchain profile recorded per project |
| PYRA-FR-FW-005 | MUST | Coding agents cannot flash without Broker L3 approval path |

---

## 20. Build, flash and debugging

| Operation | Class | Evidence required |
|---|---|---|
| Build | L2 | cmdline, exit code, log, artifact hash |
| Static analysis / unit tests | L1/L2 | reports |
| Program | L3 | probe id, target id, artifact hash, programmer result |
| Erase | L3 separate | approval distinct from program |
| Runtime observe | L0/L2 | serial/log capture bounded |

Tooling: OpenOCD, pyOCD, probe-rs, esptool, vendor tools — **ADOPT AS REQUIRED** via Broker.

| ID | Priority | Acceptance |
|---|---|---|
| PYRA-FR-BLD-001 | MUST | Build success ≠ programmed |
| PYRA-FR-BLD-002 | MUST | Programmed ≠ runtime verified |
| PYRA-FR-BLD-003 | MUST | Fail-closed if programmer backend unset |

---

## 21. Hardware bring-up

Capabilities: USB/serial/JTAG discovery; board ID; boot log capture; reset/boot mode; clock/GPIO/peripheral/sensor/comms checks; optional PSU/instrument integration.

Integrations to evaluate: pyserial, OpenOCD, pyOCD, probe-rs, Labgrid, OpenHTF, pytest, vendor scope/PSU APIs, logic analyzer APIs.

| ID | Priority | Acceptance |
|---|---|---|
| PYRA-FR-BRU-001 | MUST | Board identity evidence-based (no silent default board) |
| PYRA-FR-BRU-002 | MUST | Bring-up steps produce structured reports |
| PYRA-FR-BRU-003 | SHOULD | Labgrid/OpenHTF evaluated before custom HIL framework |

---

## 22. Integrated testing and HIL

Coordinate: unit · HAL · host/RTOS sim · FW integration · comms · HIL · system · regression · performance · fault injection · soak.

Evaluate: Renode, QEMU, pytest, Twister, Robot Framework, Labgrid, OpenHTF.

| ID | Priority | Acceptance |
|---|---|---|
| PYRA-FR-TST-001 | MUST | Tests link to requirement IDs |
| PYRA-FR-TST-002 | MUST | PASS requires evidence artifact |
| PYRA-FR-TST-003 | MUST | Uncertain/incomplete represented explicitly (not silent pass) |
| PYRA-FR-TST-004 | SHOULD | HIL profiles per board in Eng OS |

---

## 23. Device Broker and complete device access

### 23.1 Product requirement

The AI team must have **comprehensive operational access** to the host and connected lab hardware through Device Broker — not merely a few app launches. This is a **core platform capability**.

### 23.2 Access domains

Terminal/programmatic execution · Filesystem · Packages/venvs · Services/processes · Network inspect · USB/serial/GPIO/SPI/I2C/CAN/CAN-FD · JTAG/SWD · Desktop/GUI · Worker remoting

### 23.3 Controlled completeness (not uncontrolled root)

| Tier | Examples | Default policy |
|---|---|---|
| User-level routine | builds in workspace, pytest, git status | Autonomable under allowlists |
| Elevated | apt install, systemctl | Explicit approval or admin policy profile |
| Destructive | mkfs, rm -rf critical, fuse program, flash erase | Always explicit operation-bound approval |
| Credentialed | OAuth send mail, share Drive | Least privilege + approval classes |

| ID | Priority | Acceptance |
|---|---|---|
| PYRA-FR-DEV-001 | MUST | All host effects audited |
| PYRA-FR-DEV-002 | MUST | Agents cannot escalate own max_level |
| PYRA-FR-DEV-003 | MUST | MCP cannot bypass Broker policy |
| PYRA-FR-DEV-004 | MUST | Persistent terminal sessions are Broker-managed with timeouts |
| PYRA-FR-DEV-005 | MUST | Structured evidence: argv, cwd, env redaction, exit, stdout/stderr caps |
| PYRA-FR-DEV-006 | SHOULD | Trusted automation profiles configurable per user/project |

---

## 24. Terminal and operating-system execution

### 24.1 Programmatic terminal (not GUI-terminal-only)

| ID | Priority | Description |
|---|---|---|
| PYRA-FR-DEV-010 | MUST | Non-interactive command execution with exit codes |
| PYRA-FR-DEV-011 | MUST | Long-running process supervision + terminate |
| PYRA-FR-DEV-012 | SHOULD | Persistent PTY sessions with bounded input for supported interactive tools |
| PYRA-FR-DEV-013 | MUST | Package/venv operations policy-gated |
| PYRA-FR-DEV-014 | MUST | Log/process/USB/serial inspection tools |
| PYRA-FR-DEV-015 | MUST | No raw `bash -c` unconstrained from model |

### 24.2 Desktop/GUI

| Approach | Status |
|---|---|
| Playwright browser automation | **ADOPT WHEN REQUIRED** via Broker |
| Wayland keyboard/mouse synthesis | Limited today — document; prefer X11 session or remote desktop worker |
| Screenshot/window discovery | **EVALUATE** portal/compositor-specific; else worker VNC/RDP |
| App launch allowlist | **RETAIN** and expand carefully |

---

## 25. MCP ecosystem

### 25.1 Dual role

1. **PYRA as MCP client** — discover/use approved external servers (GWS, GitHub, browser, KiCad helpers, n8n, docs).  
2. **PYRA as MCP server** — expose approved project/status/tools to external AI hosts.

### 25.2 Research findings

- Official MCP Python SDK package `mcp` (v2 stable line), Python 3.11+, transports: stdio, Streamable HTTP, SSE ([py.sdk.modelcontextprotocol.io](https://py.sdk.modelcontextprotocol.io/)).
- Existing PYRA custom MCP stdio subset remains until PoC migrates (**EVALUATE → ADOPT** official SDK for external path).

### 25.3 Requirements

| ID | Priority | Acceptance |
|---|---|---|
| PYRA-FR-MCP-001 | MUST | Registry of servers with trust level, scopes, health |
| PYRA-FR-MCP-002 | MUST | Tool invocations audited |
| PYRA-FR-MCP-003 | MUST | Host/hardware side effects still pass Device Broker |
| PYRA-FR-MCP-004 | MUST | OAuth/secrets never enter ordinary prompts/logs |
| PYRA-FR-MCP-005 | SHOULD | Version compatibility checks on connect |

---

## 26. RAG and engineering knowledge

### 26.1 Pipeline

Ingest → identify → parse/OCR/tables → metadata → chunk → embed → index → hybrid retrieve → rerank → context assemble → answer **with citations** → version/update/delete → project ACL filters.

### 26.2 Corpora

Global: standards, public app notes (licensed). Project: datasheets, manuals, repos, designs, tests, decisions. Never cross-leak.

### 26.3 Technology direction

| Component | Candidate | Class | Notes |
|---|---|---|---|
| Parse | Docling (MIT, ARM64 images exist) | **ADOPT** (prefer worker for heavy PDF) | [docling-project](https://github.com/docling-project/docling) |
| OCR | Tesseract / Docling OCR | **ADOPT AS REQUIRED** | |
| Embeddings | Ollama embeddings / sentence-transformers | **EVALUATE** | Local-first |
| Vector store | Qdrant or pgvector | **EVALUATE** | Chroma ok for PoC; prefer operable ops story |
| Orchestration | LlamaIndex thin or custom | **CONDITIONAL** | Avoid mega-framework lock-in |
| Apache Tika | Alternative parse | **EVALUATE** | |

| ID | Priority | Acceptance |
|---|---|---|
| PYRA-FR-RAG-001 | MUST | Answers cite document id + section/page when used for engineering decisions |
| PYRA-FR-RAG-002 | MUST | Vendor docs labeled distinctly from web scrapes |
| PYRA-FR-RAG-003 | MUST | Project isolation enforced |
| PYRA-FR-RAG-004 | SHOULD | Re-index on artifact update events |

---

## 27. ModelGateway and AI providers

### 27.1 Providers

| Class | Options | Notes |
|---|---|---|
| Local | Ollama (Qwen/Gemma/others), local embeddings | Default coordinator path |
| Cloud | Gemini, Anthropic, OpenAI, others | Policy + cost tracking |
| Coding | Cursor SDK/CLI/ACP | See §28 |
| Vision/speech | Hailo perception; Mark Gemini Live | Face vs Master separation |

### 27.2 Requirements

| ID | Priority | Acceptance |
|---|---|---|
| PYRA-FR-MOD-001 | MUST | PYRA-owned ModelGateway remains sole model access for Master/Runtime |
| PYRA-FR-MOD-002 | MUST | Per-agent model profiles |
| PYRA-FR-MOD-003 | MUST | Fallback on provider failure |
| PYRA-FR-MOD-004 | MUST | Sensitive data egress requires policy allow |
| PYRA-FR-MOD-005 | SHOULD | Token/cost accounting |
| PYRA-FR-MOD-006 | CONDITIONAL | LiteLLM only after measurable benefit PoC |

### 27.3 Model selection policy (initial)

| Task | Preference |
|---|---|
| Master routing | Small local + rules first |
| Research/requirements/architecture | Mid/large cloud or strong local |
| Hardware/firmware coding | Cursor/coding agent or strong code model |
| Verification summarization | Mid model; evidence rules dominate |
| Speech/wake | Mark stack / local wake |

---

## 28. Cursor and coding-agent integration

### 28.1 Research findings (separate subscription vs API)

Cursor provides:

1. **IDE subscription** — interactive development (not a generic free API).  
2. **User API keys** — dashboard API Keys for CLI/SDK (`CURSOR_API_KEY`).  
3. **CLI** — `agent -p` headless; `agent acp` JSON-RPC stdio Agent Client Protocol server.  
4. **SDK** — `@cursor/sdk` (TS) / `cursor-sdk` (Python): local or cloud runtimes; inference hosted by Cursor.  
5. **MCP** — Cursor can consume MCP servers; not the same as PYRA Broker.

**Do not assume** subscription alone = unrestricted programmable API or zero extra usage cost. Treat API/CLI usage as potentially metered; confirm account entitlements (**open decision OD-CUR-01**).

### 28.2 Integration pattern

```text
Master → coding specialist adapter → Cursor CLI/SDK/ACP session in project workspace
       → patches/tests via Broker-approved commands
       → summary + diff back to Project OS
       → hardware/flash still Broker L3 only
```

| ID | Priority | Acceptance |
|---|---|---|
| PYRA-FR-COD-001 | MUST | Coding agent confined to project workspace |
| PYRA-FR-COD-002 | MUST | No Broker bypass for host/hardware |
| PYRA-FR-COD-003 | SHOULD | Branch + PR/review gate before merge |
| PYRA-FR-COD-004 | MUST | Session resumable; change summary stored |

Also evaluate ACP-compatible agents, OpenCode, Copilot, Claude Code as alternate adapters behind the same contract.

---

## 29. n8n and Automation OS

### 29.1 Role

Deterministic workflows: schedules, webhooks, email, GitHub events, GWS, Telegram/WhatsApp notifies, CI signals, reporting. **Not** multi-agent reasoning.

### 29.2 Licensing (research)

n8n Community is **source-available fair-code** under **Sustainable Use License**, not OSI “open source.” Free self-host for internal/personal use when only org members create/edit workflows. Allowing external end users (or an AI agent acting for them) to **build/configure** workflows requires commercial licensing ([n8n License FAQ](https://docs.n8n.io/n8n-community-license/community-license/license-faq)).

| ID | Priority | Acceptance |
|---|---|---|
| PYRA-FR-AUT-001 | MUST | Master triggers n8n; n8n callbacks update Project OS |
| PYRA-FR-AUT-002 | MUST | n8n not used as agent orchestrator |
| PYRA-FR-AUT-003 | SHOULD | Run n8n on secondary host if Pi RAM constrained |
| PYRA-FR-AUT-004 | MUST | Document SUL constraints in deployment guide |

---

## 30. Google Workspace

Official **Google Workspace MCP servers** exist for Gmail, Drive, Docs, Sheets, Slides, Calendar, Chat, Tasks, People ([Google docs](https://developers.google.com/workspace/guides/configure-mcp-servers)). Use least-privilege OAuth scopes. Quotas and Workspace edition limits apply; not all features free.

| ID | Priority | Acceptance |
|---|---|---|
| PYRA-FR-GWS-001 | MUST | OAuth tokens in secret store |
| PYRA-FR-GWS-002 | MUST | Send-mail / share / delete require approval classes |
| PYRA-FR-GWS-003 | SHOULD | Engineering reports publishable to Docs/Drive |

---

## 31. Telegram and WhatsApp

### 31.1 Telegram

- Bot API is free for bots; library **python-telegram-bot** (LGPL-3).  
- Suitable for notifications, approvals, status, file delivery, remote interact.

### 31.2 WhatsApp

- Official path: **WhatsApp Business Platform / Cloud API**.  
- **Not free for production messaging**: Meta charges per delivered business-initiated message by category/market; service messages have limited free tier; Business account, display name, payment method required ([Meta pricing](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing)).  
- Unofficial “free WhatsApp web reverse engineering” is **REJECT** for PYRA (ToS/reliability/security).

### 31.3 Unified communication adapter

| ID | Priority | Acceptance |
|---|---|---|
| PYRA-FR-COM-001 | MUST | Channel adapters share session/project binding |
| PYRA-FR-COM-002 | MUST | Approvals require authenticated channel identity mapping |
| PYRA-FR-COM-003 | SHOULD | Telegram first; WhatsApp when business account ready |

---

## 32. Frontend architecture

| Frontend | Role | Auth |
|---|---|---|
| Mark-LIII | Voice/HUD | Local token + future user identity |
| Web app | Primary visual ops | OAuth/OIDC session |
| GitHub Pages | Static marketing/status UI only | **No privileged API keys**; calls cloud gateway |
| CLI | Power users/automation | Device code / API token |
| Telegram/WhatsApp | Mobile ops | Linked user identity |
| MCP clients | External IDEs | OAuth/token |
| Mobile app | Future | Same IdP |

| ID | Priority | Acceptance |
|---|---|---|
| PYRA-FR-FE-001 | MUST | Replacing Mark does not require Master rewrite |
| PYRA-FR-FE-002 | MUST | All UIs show agent activity, approvals, evidence links |
| PYRA-FR-FE-003 | MUST | GitHub Pages never embeds Device Broker credentials |

---

## 33. Web and remote access

```text
Browser/GH Pages → HTTPS API Gateway (public) → Auth → Master (private network)
                                          ↘ optional Cloudflare Tunnel / WireGuard / Tailscale to home Pi
```

| ID | Priority | Acceptance |
|---|---|---|
| PYRA-FR-NET-001 | MUST | Privileged APIs not exposed unauthenticated on WAN |
| PYRA-FR-NET-002 | MUST | Remote access uses tunnel/VPN or authenticated gateway |
| PYRA-FR-NET-003 | SHOULD | mTLS or short-lived tokens for workers |

---

## 34. APIs and external integrations

Expose versioned: Master REST · WebSocket/SSE events · Project · Agent · Workflow · Broker (carefully scoped) · MCP · Webhooks · Notifications · Worker API.

| ID | Priority | Acceptance |
|---|---|---|
| PYRA-FR-API-001 | MUST | `/v1` versioning + problem+json errors |
| PYRA-FR-API-002 | MUST | AuthZ on every mutating route |
| PYRA-FR-API-003 | SHOULD | OpenAPI published for frontends |

---

## 35. Security and permissions

### 35.1 Principles (retained)

1–10 as specified in the request (no self-auth, no escalation, MCP≠bypass, secrets hygiene, project boundaries, destructive approvals, auditability, evidence≠claim, remote auth, explainability).

### 35.2 Threat model (summary)

| Threat | Mitigation |
|---|---|
| Prompt injection → shell | Allowlists, Broker, no unconstrained shell |
| Agent spoofing principal | Session_id trust root |
| Approval replay | One-time tokens |
| Cross-project leak | ACL + RAG filters |
| Supply-chain MCP server | Trust registry, pin versions |
| GitHub Pages credential leak | No secrets in static site |
| WhatsApp/Telegram account takeover | Link codes, confirm high impact |

### 35.3 Requirements

| ID | Priority | Acceptance |
|---|---|---|
| PYRA-NFR-SEC-001 | MUST | Full audit for L1+ mutations |
| PYRA-NFR-SEC-002 | MUST | Secret store separate from Project memory |
| PYRA-NFR-SEC-003 | MUST | Security tests for deny paths remain green when expanding tools |
| PYRA-NFR-SEC-004 | SHOULD | Prompt-injection test corpus for Broker-facing agents |

---

## 36. Deployment architecture

### 36.1 Current always-on (Pi)

| Service | Mode |
|---|---|
| Mark-LIII | On-demand / user session |
| Master+Dot | Always-on or on-demand via `pyra-master.sh` |
| Ollama | Always-on recommended |
| Device Broker | In-process with Master today |
| Project OS DB | Local SQLite |

### 36.2 Target deployment

| Node | Runs |
|---|---|
| Pi controller | Master, Gateway agent, Project OS, Broker control plane, light RAG query, notifications |
| Linux workstation worker | KiCad, heavy Docling, large builds, simulations |
| Optional automation host | n8n |
| Cloud | Model APIs, Cursor cloud agents, WhatsApp Cloud API |

Supervision: systemd user services; structured logs; backups of `~/PyraWork`.

---

## 37. Distributed compute architecture

```text
Master (Pi)
  → Worker Broker Client
       → Worker Agent (SSH/Tailscale/mTLS)
            → local Device Broker executor (jailed)
                 → kicad-cli / west / pytest / docling
```

| ID | Priority | Acceptance |
|---|---|---|
| PYRA-FR-DST-001 | MUST | Workers authenticate to controller |
| PYRA-FR-DST-002 | MUST | Same policy model as local Broker |
| PYRA-FR-DST-003 | SHOULD | Job queue with cancel and log streaming |
| PYRA-FR-DST-004 | MUST | Pi remains usable if worker offline (degraded mode) |

---

## 38. Technology adoption matrix

### 38.1 Legend

**ADOPT / RETAIN / CONDITIONAL / EVALUATE / DEFER / REJECT** — same semantics as Baseline.

### 38.2 Core platform

| Name | Purpose | License class | ARM64 | Rec | Priority | Sources |
|---|---|---|---|---|---|---|
| Mark-LIII | Voice/HUD frontend | Upstream CC BY-NC 4.0 (personal OK; commercial caution) | Yes | **RETAIN** (as one FE) | P0 | Repo |
| FastAPI Master | Coordinator API | MIT | Yes | **RETAIN** | P0 | Repo |
| Project OS SQLite+FS | State | Public domain/SQLite + app code | Yes | **RETAIN** | P0 | Repo |
| Agent Runtime + PydanticAI | Specialists | Apache-2.0 (PydanticAI) | Yes | **RETAIN/EXTEND** | P0 | Repo |
| Device Broker + BrokerClient | Security boundary | App code | Yes | **RETAIN/EXTEND** | P0 | Repo |
| Engineering OS | Deterministic eng | App code | Yes | **RETAIN/EXTEND** | P0 | Repo |
| ModelGateway | Provider abstraction | App code | Yes | **RETAIN** | P0 | Repo |
| Ollama | Local models | MIT | Yes | **RETAIN** | P0 | ollama.com |
| Official MCP Python SDK (`mcp`) | MCP client/server | MIT (verify package) | Yes | **EVALUATE→ADOPT** | P1 | py.sdk.modelcontextprotocol.io |
| Custom MCP subset | Interim external | App | Yes | **RETAIN until SDK PoC** | P1 | Repo |
| LangGraph | Durable graphs | Commercial source-available nuances — verify | Yes | **CONDITIONAL** | P2 | Baseline |
| LiteLLM | Provider helper | MIT | Yes | **CONDITIONAL** | P2 | Baseline |
| OpenTelemetry | Observability | Apache-2.0 | Yes | **ADOPT INCREMENTAL** | P2 | Baseline |
| CrewAI / OpenClaw-as-core / cFS | — | — | — | **REJECT / EXCLUDED** | — | Baseline |

### 38.3 Knowledge / data

| Name | Purpose | License | Rec | Notes |
|---|---|---|---|---|
| Docling | Doc parse | MIT | **ADOPT** (worker) | ARM64 images exist; heavy on Pi |
| Tesseract | OCR | Apache-2.0 | **ADOPT AS NEEDED** | |
| Qdrant | Vectors | Apache-2.0 | **EVALUATE** | |
| pgvector | Vectors in Postgres | PostgreSQL | **EVALUATE** | Multi-user scale |
| Chroma | Vectors PoC | Apache-2.0 | **DEFER** as primary | Ops maturity |
| sentence-transformers / Ollama emb | Embeddings | Apache/MIT | **EVALUATE** | Local-first |

### 38.4 EDA / embedded / test

| Name | Purpose | License | Rec | Exec where |
|---|---|---|---|---|
| KiCad + kicad-cli | Schematic/PCB/ERC/DRC | GPL-3+ | **ADOPT** | Worker |
| ngspice | SPICE | BSD-like | **ADOPT** | Worker |
| CopperPilot hosted + MIT CLI | AI PCB agent | Commercial + MIT client | **EVALUATE** | Optional |
| Zephyr / west | RTOS + build | Apache-2.0 | **ADOPT AS REQUIRED** | Worker/Pi |
| FreeRTOS / ESP-IDF / PlatformIO | Alts | Various open | **ADOPT AS REQUIRED** | |
| OpenOCD / pyOCD / probe-rs / esptool | Debug/flash | Various open | **ADOPT AS REQUIRED** | Broker |
| Renode / QEMU | Emulation | Various | **EVALUATE** | Worker |
| Labgrid / OpenHTF / pytest / Twister | HIL/test | Various open | **EVALUATE** | Lab |
| Playwright | Browser auto | Apache-2.0 | **ADOPT WHEN REQUIRED** | Broker |

### 38.5 Comms / automation / frontend

| Name | Purpose | License / cost | Rec | Notes |
|---|---|---|---|---|
| n8n Community | Automation | SUL fair-code (not OSI OSS) | **RETAIN** separate plane | Don’t let AI users edit workflows without license review |
| python-telegram-bot | Telegram | LGPL-3 | **ADOPT** | Bot API free |
| WhatsApp Cloud API | Messaging | Paid per message | **CONDITIONAL** | Business account required |
| Google Workspace MCP | GWS tools | Google terms + API quotas | **ADOPT** | Least-privilege OAuth |
| Cursor CLI/SDK/ACP | Coding agent | Subscription + API key usage | **EVALUATE/ADOPT** | Confirm metering |
| FastAPI+Web UI (TBD framework) | Web FE | Prefer OSS | **EVALUATE** | e.g. React/Svelte — open decision |
| Tailscale/WireGuard | Remote access | Various | **ADOPT** | Prefer over exposing Broker |

### 38.6 Overlap rules

- Do not run LangGraph **and** n8n as competing brains — different planes.  
- Do not adopt both Qdrant and pgvector as primaries without role split.  
- CopperPilot optional; KiCad mandatory.  
- Cursor is a coding backend, not Master.

---

## 39. Data architecture

| Store | Contents | Isolation |
|---|---|---|
| `pyra.db` (SQLite) | Projects, tasks, approvals metadata | Per installation; future multi-user schema |
| `projects/<id>/` | Repos, KiCad, artifacts, evidence | Project ACL |
| `global/` | Shared non-secret templates | No secrets |
| Secret store | Tokens, OAuth, API keys | OS keyring / sealed file — never RAG-indexed |
| Vector index | Chunk embeddings + doc ids | Project+global namespaces |
| Audit DB | Broker events | Append-oriented |

Event history: append-only log for workflow transitions. Checkpoints: Project OS snapshots + artifact stamps. Backup: scheduled tarball/DB dump encrypted off-box.

---

## 40. Observability and audit

| Signal | Sink |
|---|---|
| API metrics/traces | OTEL → local collector (incremental) |
| Broker audit | SQLite/log |
| Agent run transcripts | Project OS (redacted) |
| Build/flash evidence | Artifact store + hashes |
| Health | `/healthz`, worker heartbeat |

| ID | Priority | Acceptance |
|---|---|---|
| PYRA-NFR-OBS-001 | MUST | Reconstruct “what executed why” for L2/L3 within audit retention |
| PYRA-NFR-OBS-002 | SHOULD | Dashboard of active agents/tasks |

---

## 41. Non-functional requirements

> Targets below are **proposed**, not measured, unless noted.

| ID | Area | Proposed target | Notes |
|---|---|---|---|
| PYRA-NFR-PERF-001 | Master `/healthz` | < 100 ms local | Proposed |
| PYRA-NFR-PERF-002 | Interact ack | < 2 s to first token/event | Proposed |
| PYRA-NFR-PERF-003 | Restart resume | < 30 s to reload WAITING tasks | Proposed |
| PYRA-NFR-PERF-004 | Concurrent agents on Pi | ≥ 2 light agents | Proposed; measure OV-6 style |
| PYRA-NFR-REL-001 | Project OS durability | No data loss on SIGTERM after fsync | MUST |
| PYRA-NFR-REL-002 | Provider failure | Degrade to local/rules | MUST |
| PYRA-NFR-REL-003 | Worker disconnect | Tasks BLOCKED not silent success | MUST |
| PYRA-NFR-SCAL-001 | Multi-project | ≥ 10 stored projects | Proposed |
| PYRA-NFR-SCAL-002 | Heavy EDA | Offloaded to worker | MUST for KiCad path |

---

## 42. Failure handling and recovery

| Failure | Behavior |
|---|---|
| Specialist crash | Task FAILED; partial artifacts kept; Master may retry/escalate |
| Build timeout | Process group kill (existing 6.1 pattern); evidence=timeout |
| Approval expiry | DENIED; require remint |
| RAG index corrupt | Rebuild job; answers without citations blocked for MUST eng claims |
| n8n down | Automation tasks BLOCKED; core eng continues |
| Model refusal/empty | Deterministic fallback or clarify — never invent flash success |
| Hardware gone | Discovery refresh; block program |

Rollback: VCS revert for code/KiCad; DB restore for metadata; irreversible flash/erase not silently rolled back — require explicit recovery procedure.

---

## 43. Implementation status and capability gap analysis

### 43.1 Status codes

| Code | Meaning |
|---|---|
| IT | Implemented and tested (within documented scope) |
| IL | Implemented with known limitations |
| DI | Designed in Baseline/docs; not implemented |
| PI | Partially implemented |
| PN | Proposed new in v2.0 |
| TR | Needs technology research/PoC |
| HV | Needs hardware validation |

### 43.2 Gap matrix (major subsystems)

| Subsystem | Today | Target | Gap code | Notes |
|---|---|---|---|---|
| Mark frontend | IT | One of many FE | PN | Identity decoupling ACR |
| Dot/Master | IT | Multi-FE gateway | PI/PN | Auth gateway missing |
| Project OS core | IT | Full eng data model | PI/PN | Reqs/BOM/EDA/RAG pointers |
| Agent Runtime | IT | Large roster | PI/PN | 10 agents now; many proposed |
| Research agent | IL | Cited RAG+web | PI | Live small-model weak |
| Eng specialists (7) | IL | Full lifecycle agents | PI | Deterministic synthesize default |
| Device Broker L0–L1 | IT | Broad OS/terminal | PI/PN | Need PTY/session exec expansion |
| Device Broker L2 | IL | General build matrix | IL | west often missing on host |
| Device Broker L3 | IL | Multi-programmer profiles | IL/HV | No live RT1170 demo |
| Eng OS discovery | IT | Lab instruments | PI | |
| KiCad EDA loop | — | Full HW design | PN/TR | Worker required |
| CopperPilot optional | — | Optional backend | TR | Commercial hosted |
| Firmware repo loop | PI | Full FW lifecycle | PN | Designs exist; not full impl agents |
| HIL/Renode/Labgrid | — | Integrated test OS | TR/DEFER pieces | |
| Official MCP SDK | DI | Client+server | TR | OV-1 still open |
| RAG/Docling | DI/DEFER hist. | Core knowledge | PN/TR | |
| n8n Automation OS | DI | Integrated | PN | Licensing SUL |
| GWS MCP | — | Personal ops | PN | Official servers exist |
| Telegram | — | Channel | PN | |
| WhatsApp | — | Channel | PN | Paid API |
| Web UI | — | Primary visual | PN | |
| Cursor coding adapter | — | Coding specialist | PN/TR | API key entitlements |
| LangGraph durability | DI | Selective | TR | |
| Distributed workers | — | Required for EDA | PN | |
| Wayland desktop control | IL | Limited | IL | Prefer worker/X11 |
| Web search | IL | Robust search | IL | Wikipedia fallback |
| Multi-user IdP | — | AuthN | PN | |

### 43.3 Explicit discrepancies retained

- Phase 7 **252** tests ≠ physical MCU program success.  
- Ops **256** tests ≠ unlimited desktop control.  
- Baseline freeze text outdated on L2/L3/approvals/specialists — **code ahead of freeze narrative**; this v2.0 treats code+phase reports as current implementation truth for those items.

---

## 44. Product roadmap (capability-based)

No calendar promises. Critical path vs parallel streams.

### Stream A — Core platform consolidation (P0)

Objective: multi-FE auth gateway; Project OS schema extension; Broker terminal sessions; evidence model.  
Depends: existing Master/Broker.  
Deliverables: API gateway, identity, structured ExecutionEvidence, PTY tool.  
Acceptance: CLI+HTTP clients share project; audited command exec.  
Risks: over-broad shell allowlist.  
Complexity: High.

### Stream B — Agent team expansion (P0/P1)

Objective: project_mgr, systems, risk_review, split HW/FW/test agents.  
Depends: A contracts.  
Acceptance: contracts + tests per agent; no privilege escalation.

### Stream C — Device & terminal control (P0)

Objective: comprehensive programmatic OS access under policy.  
Acceptance: build/test/package flows via Broker evidence; destructive ops gated.

### Stream D — MCP ecosystem (P1)

Objective: official SDK client, registry, PYRA MCP server surface.  
Acceptance: OV-1 style PoC; Broker non-bypass tests.

### Stream E — RAG & knowledge (P1)

Objective: Docling ingest + vector store + citations.  
Prefer worker for heavy PDF.  
Acceptance: datasheet Q&A with page citations; isolation tests.

### Stream F — Hardware design / KiCad (P1)

Objective: worker KiCad + ERC/DRC evidence + BOM.  
Optional CopperPilot evaluate.  
Acceptance: sample board project tool-validated; human review gate.

### Stream G — Firmware engineering (P1)

Objective: repo-based FW agents + profiles (Zephyr first).  
Depends: F context + C builds.  
Acceptance: blinky→bring-up on supported board with evidence.

### Stream H — Bring-up & lab (P2)

Objective: richer discovery, instruments, Labgrid/OpenHTF evaluate.

### Stream I — Integrated testing (P2)

Objective: req-linked tests, Renode/QEMU where useful, HIL.

### Stream J — Automation OS (P1/P2)

Objective: n8n on secondary host; Master triggers; SUL-compliant.

### Stream K — Communication frontends (P1)

Objective: Telegram first; WhatsApp when account/budget ready.

### Stream L — Google Workspace (P1)

Objective: official MCP; approval classes for send/share.

### Stream M — Remote workers (P0 for EDA)

Objective: Pi controller + workstation executor.

### Stream N — Web interface (P1)

Objective: project/agent/approval UX.

### Stream O — Observability (P2)

Objective: OTEL incremental; audit UX.

**Critical path (suggested):** A → C → M → F → G → I, with B/D/E/K/L parallel after A.

---

## 45. Risks and mitigations

| Risk | Impact | Mitigation |
|---|---|---|
| Pi resource exhaustion | Master instability | Workers; on-demand services; RAM budgets |
| Unconstrained terminal access | Host compromise | Allowlists, profiles, approvals, audit |
| Commercial tool lock-in (CopperPilot/Cursor) | Cost/dependency | KiCad/VCS remain source of truth |
| n8n license misunderstanding | Legal | SUL review; no end-user workflow editing via agents |
| WhatsApp cost | Budget | Telegram-first; templates discipline |
| Wayland automation gap | Desktop ops fail | Worker desktop; honest capability matrix |
| Hallucinated electrical design | Respin | ERC/DRC/sim/human gates; evidence classes |
| Stale docs vs code | Bad planning | This v2.0 + refresh IMPLEMENTATION_STATUS |
| Prompt injection via datasheets/web | Tool abuse | Broker mediation; untrusted content handling |
| Hailo mistaken for LLM | Wrong arch | Perception-only policy |

---

## 46. Open decisions register

| ID | Question | Options | Recommendation | If delayed |
|---|---|---|---|---|
| OD-FE-01 | Primary web UI stack | React / Svelte / HTMX+Jinja | Evaluate Svelte or HTMX for Pi-light ops UI | Web stream blocked |
| OD-ID-01 | Identity provider | Local users / Auth.js / Keycloak / Authelia | Authelia/Tailscale identity for home lab first | Weak multi-FE auth |
| OD-WF-01 | Durable engine | Extended Project OS graph vs LangGraph | Extend Project OS until pain justifies LangGraph | Multi-day workflows fragile |
| OD-VEC-01 | Vector DB | Qdrant vs pgvector vs SQLite PoC | PoC both; prefer operable single node | RAG quality drift |
| OD-HW-01 | CopperPilot | Integrate / postpone / never | Evaluate on one board; keep KiCad native path | May slow HW agent UX |
| OD-CUR-01 | Cursor API entitlements/cost | Measure real key usage | Confirm dashboard limits before depending | Surprise bills |
| OD-WA-01 | WhatsApp | Business API now / later / never | Later; Telegram first | No WA channel |
| OD-N8N-01 | n8n host | Pi / secondary PC / cloud | Secondary PC | Pi RAM pressure |
| OD-DESK-01 | Desktop strategy | Stay Wayland / secondary X11 / remote Windows worker | Remote/worker for GUI automation | Limited GUI agency |
| OD-DB-01 | Multi-user DB | Stay SQLite / Postgres | SQLite until multi-user | Migration cost later |
| OD-MCP-01 | PYRA public MCP surface | Read-only first vs act tools | Read-only + approval-gated acts | Security review heavier |

---

## 47. Acceptance criteria (product-level)

The expanded PYRA product is acceptably defined/implemented when:

1. Mark can be stopped and Master still serves CLI/web clients on shared Project OS.  
2. A NL eng objective creates a project with requirements IDs and WBS.  
3. KiCad worker path produces ERC/DRC evidence artifacts.  
4. Firmware changes land in git with build evidence.  
5. Programming requires operation-bound approval and records probe/target/hash.  
6. Verification PASS always cites evidence IDs.  
7. Broker audits cover terminal and hardware mutations.  
8. MCP external tools cannot bypass Broker.  
9. RAG answers for eng decisions cite sources and respect project isolation.  
10. Telegram (or chosen channel) can complete an approval for a waiting L3 op.  
11. Security deny-path suites remain green as tools expand.  
12. Capability matrix honestly separates IT/IL/PN without marketing inflation.

---

## 48. Glossary

| Term | Definition |
|---|---|
| Master | Central coordinator service |
| Dot | Mark↔Master routing boundary (in-process today) |
| Project OS | Authoritative project state store |
| Agent Runtime | Specialist lifecycle manager |
| Device Broker | Policy, execution, audit for host/hardware |
| BrokerClient | Internal tool access API |
| Engineering OS | Deterministic engineering workflows |
| ModelGateway | PYRA-owned model provider abstraction |
| Automation OS | Deterministic n8n plane |
| Evidence | Tool-produced record (log, report, hash, capture) |
| Operation-bound approval | One-time token tied to exact sensitive op parameters |
| Frontend | Any UX channel; Mark is one frontend |
| Worker | Remote compute executor under Broker policy |
| ACR | Architecture Change Request vs Baseline v1.0 |

---

## 49. References

### 49.1 Internal (repository)

- `docs/architecture/PYRA_ARCHITECTURE_BASELINE.md` (v1.0 freeze)
- `docs/architecture/ARCHITECTURE_FREEZE_REVIEW.md`
- `docs/architecture/technology-adoption/*` and `ADRS_ARCHITECTURE_CORRECTIONS.md`
- `docs/implementation/PHASE5*.md`, `PHASE6*.md`, `PHASE7*.md`
- `docs/operations/PYRA_RUNTIME_INTEGRATION_DIAGNOSTIC.md`
- `docs/PYRA_AGENT_TEAM_PLAN.md` (historical)
- Code: `agent-os/**`, `Mark-LIII/plugins/pyra_dot.py`, `scripts/pyra-master.sh`, `tests/**`

### 49.2 External (research accessed 2026-12-06)

- MCP Python SDK docs: https://py.sdk.modelcontextprotocol.io/
- KiCad CLI: https://docs.kicad.org/master/en/cli/cli.html
- CopperPilot / copper-pilot-cli: https://copperpilot.ai/ , https://github.com/CopperPilot/copper-pilot-cli
- n8n Sustainable Use License FAQ: https://docs.n8n.io/n8n-community-license/community-license/license-faq
- WhatsApp Business pricing: https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing
- Google Workspace MCP: https://developers.google.com/workspace/guides/configure-mcp-servers
- Docling: https://github.com/docling-project/docling
- python-telegram-bot: https://github.com/python-telegram-bot/python-telegram-bot
- Cursor MCP docs: https://cursor.com/docs/mcp ; CLI/SDK/ACP via Cursor documentation (API key required; subscription ≠ unlimited API)

---

## Appendix A — Requirement index (selected MUST IDs)

PYRA-FR-PLT-001..004 · PYRA-FR-MAS-001..007 · PYRA-FR-AGT-001..004 · PYRA-FR-POS-001..005 · PYRA-FR-WF-001..005 · PYRA-FR-ENG-001..003 · PYRA-FR-SYS-001..002 · PYRA-FR-HW-001..007 · PYRA-FR-EDA-001..002 · PYRA-FR-BOM-001..002 · PYRA-FR-SIM-001..002 · PYRA-FR-FW-001..005 · PYRA-FR-BLD-001..003 · PYRA-FR-BRU-001..002 · PYRA-FR-TST-001..003 · PYRA-FR-DEV-001..006 · PYRA-FR-DEV-010..015 · PYRA-FR-MCP-001..004 · PYRA-FR-RAG-001..003 · PYRA-FR-MOD-001..004 · PYRA-FR-COD-001..002 · PYRA-FR-AUT-001..002 · PYRA-FR-GWS-001..002 · PYRA-FR-COM-001..002 · PYRA-FR-FE-001..003 · PYRA-FR-NET-001..002 · PYRA-FR-API-001..002 · PYRA-FR-DST-001..002 · PYRA-NFR-SEC-001..003 · PYRA-NFR-REL-001..003 · PYRA-NFR-OBS-001

*(Additional SHOULD/COULD/DEFERRED IDs appear inline in sections; expand to full RTM spreadsheet in a later systems-engineering pass.)*

---

## Appendix B — Existing vs target one-page view

| Layer | Now | Target |
|---|---|---|
| Face | Mark-centric usage | Multi-frontend OS |
| Brain | Master+small specialist set | Master+full eng/ops roster |
| Memory | Project OS + eng JSON | + requirements/BOM/EDA/tests/RAG |
| Hands | Broker L0–L3 limited tools | Comprehensive terminal/OS/lab + workers |
| Knowledge | Minimal | Docling+vector RAG with citations |
| Automation | None integrated | n8n SUL-compliant |
| Comms | Local only | Telegram/+WhatsApp/GWS |
| Coding | Limited local | Cursor/ACP adapters |
| EDA | None | KiCad-native (+ optional CopperPilot) |
| Proof | Strong security tests; partial physical demo | Full evidence-linked V&V on real HW |

---

## Appendix C — Diagram pack (textual)

Use these as normative sketches for future canvas/SVG renderings:

1. **Target architecture** — §7.1  
2. **Master/agents** — Master hub with Runtime spokes; Project OS ring; Broker floor  
3. **Engineering lifecycle** — §13.1  
4. **Hardware workflow** — §15–16  
5. **Firmware workflow** — §19–20  
6. **Device access** — §23–24  
7. **MCP** — §25  
8. **RAG** — §26  
9. **Automation** — §29  
10. **Frontends** — §32–33  
11. **Distributed compute** — §37  

---

**— End of PYRA Product Definition and System Requirements v2.0 —**

*This document defines the product. It does not implement it. Implementation requires approved roadmap streams and ACRs against Architecture Baseline v1.0 where boundaries change.*
