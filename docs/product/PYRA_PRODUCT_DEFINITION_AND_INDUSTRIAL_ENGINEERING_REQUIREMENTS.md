# PYRA — Product Definition and Industrial Engineering Requirements

| Field | Value |
|---|---|
| **Document** | PYRA — Product Definition and Industrial Engineering Requirements |
| **Version** | 3.0 |
| **Status** | Authoritative product definition (proposed expansion over Architecture Baseline v1.0) |
| **Date** | 2026-12-06 |
| **Scope** | Requirements and architecture definition only — no implementation in this exercise |
| **Baseline authority** | `docs/architecture/PYRA_ARCHITECTURE_BASELINE.md` v1.0 (frozen 2026-11-10) |
| **Implementation reference** | Phase reports through Phase 7 + ops diagnostic (2026-11-22); **not** stale `IMPLEMENTATION_STATUS.md` |

**Relationship to prior docs:** Architecture Baseline v1.0 remains the frozen implementation contract. This document defines the *target product*. Deviations from Baseline ownership or security invariants require an Architecture Change Request (ACR). The earlier v2.0 product draft is superseded by this document for product definition purposes.

---

## 1. Executive Summary

**PYRA** is a local-first Personal AI Operating System that coordinates specialist AI agents to manage engineering projects and technical automation. It is not a chatbot, not a single autonomous agent with unrestricted shell access, and not identical to Mark-LIII.

**Mark-LIII is one frontend.** The Master, Project OS, Agent Runtime, Device Broker, and Engineering OS form the product core and must remain reachable from web, CLI, messaging, API, and MCP clients.

**Engineering principle:** AI reasons, plans, and proposes. Deterministic tools execute. Evidence records prove results. Humans retain design and release authority. Build ≠ flash ≠ boot ≠ verified requirement. ERC/DRC pass ≠ electrically correct design. AI analysis pass ≠ certified/qualified product.

**Today (verified):** Mark→Dot→Master control plane; Project OS; Device Broker L0–L3 with session-bound L2 and operation-bound L3 approvals; Engineering OS discovery + L2 bring-up path; Agent Runtime with research + seven engineering specialists; ModelGateway (Ollama; LiteLLM deferred); host ops for desktop discovery / allowlisted launch / Wikipedia search fallback; **256** regression tests after ops repair. Physical MCU program/verify and live Zephyr `west` builds were **not** demonstrated on the demo host.

**Target:** Multi-frontend platform; lean specialist roster covering full lifecycle; KiCad-centric hardware design (CopperPilot-inspired Research→Design→Review→Run); comprehensive Device Broker terminal/OS/hardware access; Knowledge/RAG; MCP client+server; Automation OS (n8n); industrial ethics, qualification gates, and standards-aware assurance — without claiming certification by automation alone.

---

## 2. Product Vision and Scope

### 2.1 Vision

Support the lifecycle:

**Idea → Requirements → Research → System Architecture → Hardware Design → Firmware → Simulation → Bring-up → Integration → Verification → Qualification → Documentation → Release**

through coordinated agents, persistent project knowledge, real engineering tools, controlled host/hardware execution, and human oversight.

### 2.2 In scope

- Frontend-independent Master and shared Project OS
- Multi-agent engineering and automation under least privilege
- Real KiCad/firmware/test artifacts with change review and evidence
- Programmatic host and lab access via Device Broker
- RAG, MCP, n8n, Google Workspace, Telegram/WhatsApp (with cost/license honesty)
- AI governance and industrial qualification *support*

### 2.3 Out of scope / non-goals

- Replacing KiCad, compilers, or certified toolchains with a proprietary closed EDA stack
- Making n8n, LangGraph, or MCP the Master/brain
- Unrestricted model-controlled root as default
- Binding product identity to Mark-LIII internals
- Exposing privileged APIs from static GitHub Pages
- Claiming product certification from AI or automated checks alone

---

## 3. Existing System and Implementation Status

### 3.1 Control plane (implemented)

```text
User → Mark-LIII → Dot (in-process) → Master → Project OS | Agent Runtime | Eng OS
                                              → BrokerClient → Device Broker → host/hardware
```

Dot is not a separate process. Master default: `127.0.0.1:8765`. Work root: `~/PyraWork`.

### 3.2 Phase status (evidence-based)

| Phase | Capability | Status |
|---|---|---|
| 0–4 | Audit, Master+Dot, Project OS, Broker L0/L1, Eng discovery | **Complete** |
| 5a | Official MCP SDK PoC | **Not done** |
| 5b–5d1 | Runtime, research, ModelGateway hardening | **Complete with limits** (LiteLLM deferred) |
| 6 / 6.1 | L2 build/serial + session trust | **Complete with restrictions** |
| 7 | 7 specialists + L3 approvals + eng workflow | **Complete with restrictions** |
| Ops 2026-11-22 | Start script, desktop, launch, search | **Complete with limits** |

**Implemented specialists:** `echo`, `broker_probe`, `research`, `planning`, `requirements`, `architecture`, `hardware_eng`, `firmware_eng`, `verification`, `documentation`.

**Broker tools today:** L0 discovery/read/search; L1 workspace writes + allowlisted command/app launch; L2 `west_build`, `serial_capture_passive` (session); L3 `program_firmware`, `erase_flash` (session + one-time approval).

### 3.3 Proven vs not proven

| Proven | Not proven on demo host |
|---|---|
| Master/Dot health; Mark-shaped interact; Project OS artifacts; specialist fan-out; USB discovery; L2/L3 deny-path security; desktop session; mousepad launch; Wikipedia search | Live `west` build; physical RT1170 program/verify; Wayland input synthesis; KiCad EDA loop; n8n; official MCP SDK; multi-frontend auth; industrial qualification |

**Doc drift:** Baseline §11.1 and freeze OV-2/OV-5 still describe L2/L3/approvals/specialists as “not yet”; **code and Phase 6–7 reports supersede that narrative**. Prefer phase reports for implementation truth.

### 3.4 Baseline decisions — disposition

| Decision | Disposition |
|---|---|
| Master coordinator; Project OS truth; Runtime+PydanticAI; ModelGateway; BrokerClient→Broker; MCP external-only; Eng OS evidence; n8n not brain; operation-bound L3; serial op separation; no self-auth | **Retain** (extend where noted) |
| Mark as *the* UI | **Retain with extension** — Mark becomes one frontend (**ACR** for product identity) |
| Device Broker tool set | **Retain with extension** — broader terminal/OS/lab under same policy |
| LangGraph selective; LiteLLM conditional | **Retain** |
| Knowledge/RAG plane; API Gateway; workers; industrial gates | **New** — introduce via ACR package |

---

## 4. Target System Architecture

### 4.1 Subsystems

| Subsystem | Owns | Must not own |
|---|---|---|
| **Master** | Intent, planning, delegation, approvals binding, consolidation | Specialist internals, hardware authorization |
| **Agent Runtime** | Agent register/run/pause/terminate, contracts | Independent project DB |
| **Project OS** | Projects, requirements, tasks, decisions, artifacts, history | Tool policy |
| **Engineering OS** | Deterministic eng stages, evidence rules | Uncontrolled host access |
| **Device Broker** | AuthZ, validate, execute, audit host/hardware | Workflow decisions |
| **ModelGateway** | Provider routing, profiles, fallback, cost/privacy | Project state, tools |
| **Knowledge OS** | Ingest, index, retrieve, cite (project-isolated) | Execution privilege |
| **Integration Layer** | MCP client/server, external APIs | Broker bypass |
| **Automation OS** | Deterministic n8n workflows | Multi-agent reasoning |
| **Frontend Layer** | UX channels (Mark, web, CLI, bots, API clients) | Core state ownership |

### 4.2 Target diagram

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

### 4.3 Platform requirements

| ID | Priority | Statement | Acceptance |
|---|---|---|---|
| PYRA-FR-PLT-001 | MUST | Core services operate without Mark | Master serves API/CLI with Mark stopped |
| PYRA-FR-PLT-002 | MUST | All frontends share Project OS | Create on CLI; visible on web/bot |
| PYRA-FR-PLT-003 | MUST | Critical claims require evidence artifacts | Verification cannot PASS without evidence ID |
| PYRA-FR-PLT-004 | MUST | Host/hardware effects only via Device Broker | No specialist path mutates host outside audit |

---

## 5. Master and Multi-Agent Architecture

### 5.1 Master

Master understands requests and project context; decomposes work; selects specialists; manages dependencies, parallelism, approvals, failures, and resume; consolidates results. It does not monopolize specialized engineering work and must not depend on Mark.

| ID | Priority | Acceptance |
|---|---|---|
| PYRA-FR-MAS-001 | MUST | Deterministic intent rules + model fallback |
| PYRA-FR-MAS-002 | MUST | WBS/tasks persisted in Project OS |
| PYRA-FR-MAS-003 | MUST | Invokes specialists only via Runtime |
| PYRA-FR-MAS-004 | MUST | Sensitive ops enter WAITING_FOR_APPROVAL; resume on authenticated confirm |
| PYRA-FR-MAS-005 | MUST | Interrupted workflows reload from Project OS after restart |

### 5.2 Lean agent roster

Independent agents only where ownership, permissions, or review independence demand it. Modes cover overlapping specialties.

| Agent | Role | Status | Notes |
|---|---|---|---|
| `project_mgr` | Plans, milestones, status | Extend `planning` | |
| `research` | Cited research | **I** | |
| `requirements` | Req analysis, acceptance, traceability | **I**/E | |
| `systems` | Architecture, ICDs, trade-offs, risk inputs | Extend `architecture` | |
| `hardware` | Electronics + power modes; HW context | Extend `hardware_eng` | |
| `sourcing` | Datasheets, alts, BOM, availability | Mode or agent | |
| `pcb` | KiCad schematic/PCB edits on worker | **P** | |
| `pcb_review` | Independent review vs generation | **P** | Separable from `pcb` |
| `firmware` | FW arch/impl in real repos | Extend `firmware_eng` | Modes: RTOS/driver/boot |
| `simulation` | SPICE/digital sim evidence | **P** | |
| `bringup` | Discovery, first power, peripheral checks | Eng OS + agent | |
| `verification` | Plans + evidence-gated PASS/FAIL | **I**/E | Includes qual checklist support |
| `documentation` | Reports from artifacts | **I** | |
| `automation` | n8n/GWS/comms orchestration briefs | **P** | |
| `code` | Coding-agent adapter (Cursor/ACP) | **P** | Not a flash authority |

**I** = implemented; **E** = extend; **P** = proposed.

### 5.3 Agent contract fields (normative)

Every registered agent declares: responsibility; inputs/outputs; tools; knowledge needs; model profile; max permission level; dependencies; may_delegate; validation criteria; escalation conditions.

| ID | Priority | Acceptance |
|---|---|---|
| PYRA-FR-AGT-001 | MUST | Registry exposes contracts and max level |
| PYRA-FR-AGT-002 | MUST | Tool calls use BrokerClient allowlists |
| PYRA-FR-AGT-003 | MUST | Artifact writes include agent_id, task_id, version |
| PYRA-FR-AGT-004 | MUST | Generation and independent review are separable roles for critical HW |
| PYRA-FR-AGT-005 | SHOULD | Parallel runs lock owned artifact kinds |

Agents cannot escalate their own privileges or silently overwrite others’ artifacts.

---

## 6. Complete Engineering Lifecycle

### 6.1 Unified workflow

```text
Intake → Requirements → Research/Feasibility → System Architecture
  → Hardware (Research/Design/Review) → Firmware → Simulation
  → Bring-up → Build → Program (approved) → Integrate → Verify
  → Qualify → Document → Release
```

| ID | Priority | Acceptance |
|---|---|---|
| PYRA-FR-ENG-001 | MUST | NL objective creates project + initial WBS |
| PYRA-FR-ENG-002 | MUST | Critical gaps trigger clarification before irreversible design |
| PYRA-FR-ENG-003 | MUST | Requirements have unique IDs, acceptance criteria, verification method, status |
| PYRA-FR-ENG-004 | MUST | Requirements trace to design, implementation, tests, evidence |
| PYRA-FR-ENG-005 | SHOULD | Change to requirement/ICD triggers impact analysis task |

### 6.2 Systems engineering deliverables

Block diagrams; HW/SW partition; interfaces; power/comms architecture; ICDs; trade-off notes; risk inputs. Diagrams: Mermaid/PlantUML sources stored with renders.

### 6.3 Task states

`CREATED → PLANNED → READY → RUNNING → (BLOCKED | WAITING_FOR_APPROVAL) → (FAILED | CANCELLED | COMPLETED) → VERIFIED`

A successful-looking agent message is not sufficient for COMPLETED or VERIFIED.

---

## 7. Hardware Design and CopperPilot-Inspired Workflow

### 7.1 Reference model (from CopperPilot docs)

Official CopperPilot documentation organizes work as **Research / Design / Review / Run** inside real EDA projects ([copperpilot.ai/documentation](https://copperpilot.ai/documentation); overview and product guides). PYRA adopts this *capability pattern*, not a hard dependency on CopperPilot’s commercial hosted agent.

| Stage | CopperPilot-documented behaviors (source) | PYRA requirement |
|---|---|---|
| **Research** | Component `@` context; datasheets/PDFs; rationale retention across revisions | Datasheet/app-note/errata ingest; compare/alts; lifecycle/sourcing; BOM drafts with citations |
| **Design** | KiCad/Altium project chat; reference schematics from datasheets; agentic wiring with **accept changes**; placement/routing tutorials | Edit real KiCad projects; symbols/footprints; pinmux/power tree; placement/routing assistance; **reviewable change sets + rollback** |
| **Review** | Datasheet+errata review; continuity/pathway checks; severity findings | Independent review agent/mode; ERC/DRC tool evidence; electrical/thermal/power-budget checks; manufacturing notes |
| **Run** | Firmware write/compile with approval; upload; benchmarks; LTspice-class sim demos; git-linked firmware | SPICE via open tools; build/program via Broker; runtime observation; engineering reports |

CopperPilot CLI client is MIT; hosted agent is commercial (account/plans). **KiCad + `kicad-cli` + ngspice are Core.** CopperPilot integration is **Optional**.

### 7.2 Hardware requirements

| ID | Priority | Statement | Acceptance |
|---|---|---|---|
| PYRA-FR-HW-001 | MUST | Work on real KiCad project files under project workspace | Open/edit `.kicad_sch`/`.kicad_pcb` on worker |
| PYRA-FR-HW-002 | MUST | Research outputs cite datasheets/errata/sources | BOM/research artifacts include source URIs |
| PYRA-FR-HW-003 | MUST | Design edits produce reviewable diffs; human accept before commit to design baseline | Change set + accept/reject recorded |
| PYRA-FR-HW-004 | MUST | ERC/DRC via `kicad-cli` with stored reports | Exit code + JSON/report in Project OS |
| PYRA-FR-HW-005 | MUST | ERC/DRC PASS must not be labeled “design correct” | Status vocabulary distinguishes tool-validated vs human-approved |
| PYRA-FR-HW-006 | MUST | Generation and review roles separable | Different agent/mode IDs on critical reviews |
| PYRA-FR-HW-007 | SHOULD | Optional CopperPilot backend behind same contracts | Native KiCad path works without CopperPilot |

### 7.3 Evidence classes

`Proposed → Generated → Tool-validated → Human-approved → Prototype-validated`

---

## 8. Firmware Development

| ID | Priority | Acceptance |
|---|---|---|
| PYRA-FR-FW-001 | MUST | Firmware lives in version-controlled project repo |
| PYRA-FR-FW-002 | MUST | Pin/peripheral config traceable to approved HW docs |
| PYRA-FR-FW-003 | MUST | Datasheet/ref-manual validation for critical peripherals |
| PYRA-FR-FW-004 | MUST | Coding agents cannot flash without Broker L3 approval path |
| PYRA-FR-FW-005 | SHOULD | Per-project toolchain profile (Zephyr first; FreeRTOS/ESP-IDF/etc. as required) |

Platforms to support as required: Zephyr, FreeRTOS, RTEMS, Embedded Linux, bare-metal, vendor SDKs, PlatformIO, CMake, GCC/Clang; Rust embedded **Evaluate**.

---

## 9. Bring-up, Simulation and Integrated Testing

| Domain | Capability | Evidence |
|---|---|---|
| Simulation | ngspice (Core); digital sim as needed | Netlist hash + logs |
| Bring-up | USB/serial/JTAG discovery; board ID; boot logs; peripheral/sensor/power checks | Structured bring-up report |
| Program | L3 approval-bound | Probe/target/artifact hash/result |
| Test | Unit/integration/HIL/system/regression/soak | Linked to requirement IDs |

Evaluate: pytest, Twister, Renode, QEMU, Labgrid, OpenHTF.

| ID | Priority | Acceptance |
|---|---|---|
| PYRA-FR-TST-001 | MUST | PASS requires evidence artifact IDs |
| PYRA-FR-TST-002 | MUST | Incomplete/uncertain never reported as PASS |
| PYRA-FR-TST-003 | MUST | Board identity evidence-based (no silent default) |
| PYRA-FR-BLD-001 | MUST | Build success ≠ programmed ≠ runtime verified |

---

## 10. Device Broker and Host Access

### 10.1 Requirement

Comprehensive programmatic access to the host and connected engineering hardware — terminal execution, OS operations, and lab interfaces — through Device Broker. Not “open a GUI terminal.”

### 10.2 Capability domains

Non-interactive commands; persistent PTY sessions; scripts; FS; packages/venvs; builds; process control; services; logs; network inspect; USB/UART/SPI/I2C/CAN/GPIO; JTAG/SWD; probes/instruments; controlled desktop/browser; remote workers.

### 10.3 Operation classes

| Class | Examples | Default policy |
|---|---|---|
| Routine user-level | Workspace builds, pytest, git status | Allowlisted autonomy |
| Elevated | apt, systemctl | Approval or admin profile |
| Credentialed | Send mail, share Drive | Least-privilege OAuth + approval class |
| Destructive | mkfs, mass delete, fuse program, flash/erase | Always operation-bound approval |

| ID | Priority | Acceptance |
|---|---|---|
| PYRA-FR-DEV-001 | MUST | All host effects audited (argv, cwd, redacted env, exit, capped I/O) |
| PYRA-FR-DEV-002 | MUST | Agents cannot escalate own max_level or bypass Broker |
| PYRA-FR-DEV-003 | MUST | MCP cannot bypass Broker for host/hardware side effects |
| PYRA-FR-DEV-004 | MUST | Persistent sessions Broker-managed with timeouts |
| PYRA-FR-DEV-005 | MUST | No unconstrained `bash -c` from model |
| PYRA-FR-DEV-006 | SHOULD | Configurable trusted automation profiles per user/project |

Retain L0–L3 model; extend tool catalog without weakening Phase 6.1 session trust or Phase 7 approval binding.

---

## 11. RAG, Knowledge and MCP

### 11.1 Knowledge OS

Ingest datasheets, manuals, app notes, standards (licensed), repos, schematics, BOMs, logs, tests, decisions. Pipeline: parse/OCR → chunk → embed → hybrid retrieve → cite → project ACL.

| ID | Priority | Acceptance |
|---|---|---|
| PYRA-FR-RAG-001 | MUST | Engineering answers cite document id + locus when used for decisions |
| PYRA-FR-RAG-002 | MUST | Vendor docs labeled vs unverified web |
| PYRA-FR-RAG-003 | MUST | Cross-project isolation enforced |

**Core direction:** Docling (MIT, ARM64 capable) on worker for heavy PDF; embeddings local-first; vector store Evaluate (Qdrant or pgvector).

### 11.2 MCP

PYRA as **client** (approved servers) and **server** (approved PYRA tools). Official MCP Python SDK Evaluate→Adopt for external path; keep BrokerClient internal.

| ID | Priority | Acceptance |
|---|---|---|
| PYRA-FR-MCP-001 | MUST | Server registry with trust, scopes, health, audit |
| PYRA-FR-MCP-002 | MUST | Secrets never in ordinary prompts/logs |
| PYRA-FR-MCP-003 | MUST | Side effects still Device Broker–mediated |

---

## 12. Automation and External Integrations

| Integration | Class | Notes |
|---|---|---|
| n8n Community | Source-available (Sustainable Use License — **not** OSI open source) | Internal/personal OK if only org builds workflows; AI end-users configuring workflows may need commercial license |
| Google Workspace MCP | Official Google; OAuth; quotas | Least privilege; send/share/delete gated |
| Telegram Bot API | Free bot channel; `python-telegram-bot` LGPL | Notifications, approvals, status |
| WhatsApp Cloud API | **Paid** per delivered message; Business account | Not free production messaging |
| GitHub/GitLab | APIs + webhooks | Via Integration Layer / n8n |

| ID | Priority | Acceptance |
|---|---|---|
| PYRA-FR-AUT-001 | MUST | Master triggers automation; callbacks update Project OS |
| PYRA-FR-AUT-002 | MUST | n8n is not the agent orchestrator |
| PYRA-FR-COM-001 | MUST | Channels share project/session/approval binding |
| PYRA-FR-GWS-001 | MUST | OAuth tokens in secret store; high-impact acts approved |

---

## 13. Model and Coding-Agent Architecture

Retain PYRA-owned **ModelGateway**. Local-first coordinator (Ollama/Qwen/Gemma); cloud (Gemini/OpenAI/Anthropic) by policy; per-agent profiles; fallback; structured output; cost/privacy controls. LiteLLM **Conditional**.

**Cursor:** Subscription ≠ unlimited generic API. Programmatic paths include CLI (`agent -p`), ACP (`agent acp`), and SDK (`@cursor/sdk` / `cursor-sdk`) authenticated with API keys; usage may be metered. Confirm entitlements before dependence (**OD-CUR-01**).

| ID | Priority | Acceptance |
|---|---|---|
| PYRA-FR-MOD-001 | MUST | Master/Runtime model access only via ModelGateway |
| PYRA-FR-MOD-002 | MUST | Sensitive egress requires policy allow |
| PYRA-FR-COD-001 | MUST | Coding agents confined to project workspace; reviewable diffs |
| PYRA-FR-COD-002 | MUST | Coding agents use Broker for host ops; no L3 self-grant |

---

## 14. Frontends and Remote Access

| Frontend | Role |
|---|---|
| Mark-LIII | Voice/HUD (replaceable) |
| Web app | Primary visual ops |
| CLI | Power/automation |
| Telegram / WhatsApp | Mobile ops |
| REST / WebSocket | Programmatic |
| MCP clients | External IDEs |
| GitHub Pages | Static UI only — **no** privileged credentials |

```text
Public HTTPS Gateway → Auth → Master (private)
Optional: Tailscale/WireGuard to home Pi; never expose Broker bare on WAN
```

| ID | Priority | Acceptance |
|---|---|---|
| PYRA-FR-FE-001 | MUST | Replacing Mark does not require Master rewrite |
| PYRA-FR-FE-002 | MUST | UIs show agents, tools, approvals, evidence links |
| PYRA-FR-NET-001 | MUST | Privileged APIs authenticated; Pages never embeds Broker secrets |

---

## 15. Industrial Ethics, Safety and AI Governance

### 15.1 Principles

1. **Human accountability** — AI is not final design/release authority; critical decisions need recorded human approval.  
2. **Engineering integrity** — No fabricated specs, citations, tests, or compliance claims; no silent mods; provenance required; uncertainty visible; failed verification ≠ PASS.  
3. **Independent verification** — Generation and verification separable; critical designs need independent review; evidence reproducible.  
4. **IP and privacy** — Protect proprietary and customer data; local vs cloud policy; no unauthorized egress; project isolation.  
5. **Safety and misuse** — Identify hazardous applications; restrict unsafe/unlawful use; extra oversight for safety-relevant work.  
6. **Auditability** — Record agent, model/provider, tools, I/O hashes, approvals, artifacts.

### 15.2 AI management standards (evaluate / support)

| Standard | Role for PYRA |
|---|---|
| **ISO/IEC 42001:2023** | AI management system pattern — policies, risk, operation, improvement for org using/providing AI ([iso.org](https://www.iso.org/standard/42001)) |
| **ISO/IEC 42005:2025** | AI system impact assessment guidance across lifecycle ([iso.org](https://www.iso.org/standard/42005)) |

PYRA should support impact-assessment records and governance workflows; it does not itself “certify” an organization to 42001.

| ID | Priority | Acceptance |
|---|---|---|
| PYRA-FR-GOV-001 | MUST | Critical design/release actions require recorded human approver identity |
| PYRA-FR-GOV-002 | MUST | Audit trail reconstructs who/what/why for L2/L3 and design baseline changes |
| PYRA-FR-GOV-003 | MUST | System refuses to label incomplete evidence as PASS or “certified” |
| PYRA-FR-GOV-004 | SHOULD | AI impact assessment template aligned to 42005 concepts per deployment |

---

## 16. Engineering Qualification and Standards Support

### 16.1 Applicability principle

Not every standard applies to every project. At intake, PYRA must help build an **applicability matrix** from customer, market, and hazard context.

| Area | Evaluate when applicable |
|---|---|
| Quality | ISO 9001 |
| AI governance | ISO/IEC 42001, 42005 |
| Functional safety | IEC 61508; ISO 26262 (auto) |
| Aerospace | DO-178C, DO-254, DO-160 |
| Medical | ISO 13485, ISO 14971, IEC 62304 |
| Industrial cybersecurity | IEC 62443 |
| PCB/assembly | Applicable IPC standards |

Standards text access requires legitimate licensed/authorized sources — do not scrape copyrighted standards into public RAG.

### 16.2 Qualification gates

1. Requirements review  
2. Architecture review  
3. Design review  
4. Implementation review  
5. Verification readiness  
6. Integration verification  
7. Qualification testing  
8. Release approval  

Support: FMEA/hazard analysis hooks; risk register; configuration management; change control; IV&V tasking; coverage/evidence maps; tool-qualification *considerations* when tools contribute regulated evidence.

| ID | Priority | Acceptance |
|---|---|---|
| PYRA-FR-QUAL-001 | MUST | Project records applicable standards list (may be empty) with rationale |
| PYRA-FR-QUAL-002 | MUST | Gate transitions require recorded outcomes and evidence links |
| PYRA-FR-QUAL-003 | MUST | Non-conformances and corrective actions trackable |
| PYRA-FR-QUAL-004 | MUST | UI/API never claim “certified/qualified/compliant” from AI/auto-check alone |

**Hard rule:** PYRA supports evidence generation and assurance process. Formal acceptance and certification remain with the responsible organization, qualified personnel, and authorities.

---

## 17. Security, Audit and Configuration Management

Retain Baseline security invariants: no unrestricted agent shell; no direct agent→hardware; no Broker bypass; no self-authorization/escalation; operation-bound L3; secrets out of ordinary logs; project isolation; remote auth.

| ID | Priority | Acceptance |
|---|---|---|
| PYRA-NFR-SEC-001 | MUST | Deny-path suites remain green as tools expand |
| PYRA-NFR-SEC-002 | MUST | Design baselines versioned; rollback to prior accepted revision |
| PYRA-NFR-SEC-003 | MUST | Configuration items (HW/FW/docs/tools versions) identifiable per release candidate |

---

## 18. Deployment and Distributed Workers

**Pi 5** = always-on controller (Master, Project OS, Broker control plane, light services), not mandatory host for KiCad/heavy sim/Docling/large builds.

```text
Master (Pi) → authenticated Worker → jailed executor → kicad-cli | west | docling | pytest
```

| ID | Priority | Acceptance |
|---|---|---|
| PYRA-FR-DST-001 | MUST | Workers authenticate; same Broker policy model |
| PYRA-FR-DST-002 | MUST | Pi degrades gracefully if worker offline (tasks BLOCKED, not fake success) |
| PYRA-FR-DST-003 | SHOULD | n8n on secondary host if RAM constrained |

---

## 19. Technology Selection

| Technology | Purpose | License / cost | Class | Limitation |
|---|---|---|---|---|
| Mark-LIII | Voice FE | Upstream CC BY-NC (personal OK; commercial caution) | Core FE | Not the product core |
| FastAPI Master / Project OS / Broker / Eng OS / Runtime | Platform | App + deps | **Core** | — |
| PydanticAI | Specialists | Apache-2.0 | **Core** | — |
| Ollama | Local models | MIT | **Core** | Small models weak at live structured JSON |
| KiCad + kicad-cli | EDA + ERC/DRC | GPL-3+ | **Core** | Prefer worker, not Pi GUI |
| ngspice | SPICE | BSD-like | **Core** | — |
| Docling | Doc parse | MIT | **Core** (worker) | Heavy on Pi |
| Official MCP SDK | External MCP | MIT (package) | **Evaluate→Core** | PoC pending |
| n8n | Automation | SUL fair-code | **Core plane** | Not OSI OSS; workflow-edit license limits |
| Telegram PTB | Messaging | LGPL-3 | **Optional** | — |
| Google Workspace MCP | GWS | Google terms/quotas | **Optional** | OAuth/admin limits |
| WhatsApp Cloud API | Messaging | Paid | **Optional** | Business account + message fees |
| CopperPilot | AI PCB assist | Commercial + MIT CLI | **Optional** | Not required |
| Cursor CLI/SDK/ACP | Coding agent | Subscription + API key usage | **Evaluate** | Confirm metering |
| LangGraph | Durable graphs | Verify license | **Evaluate** | Only if Project OS graph insufficient |
| LiteLLM | Provider helper | MIT | **Evaluate** | Conditional value |
| Qdrant / pgvector | Vectors | Apache / PostgreSQL | **Evaluate** | Pick one primary |
| Renode/Labgrid/OpenHTF | HIL/emulation | Various OSS | **Evaluate** | |
| Playwright | Browser auto | Apache-2.0 | **Optional** | Wayland limits on Pi session |
| CrewAI / OpenClaw-as-core / cFS | — | — | **Deferred/Rejected** | Baseline |

Avoid duplicate orchestration brains and agent inflation.

---

## 20. Requirements and Acceptance Criteria

### 20.1 Requirement metadata

Each major requirement: ID, statement, priority (MUST/SHOULD/COULD), rationale, acceptance, verification method, dependencies, status (`IT|IL|DI|PN|TR|HV`).

### 20.2 Product acceptance (definition complete / implementable)

1. Mark stoppable; Master serves other clients on shared Project OS.  
2. NL eng objective → project + requirement IDs + WBS.  
3. KiCad worker path produces ERC/DRC evidence.  
4. Firmware changes in git with build evidence.  
5. Programming requires operation-bound approval with probe/target/hash evidence.  
6. Verification PASS always cites evidence IDs.  
7. Broker audits terminal and hardware mutations.  
8. MCP cannot bypass Broker.  
9. RAG citations + project isolation for eng answers.  
10. A messaging or web channel can complete an L3 approval.  
11. Qualification gates record human authority; no auto “certified” claims.  
12. Security deny-path tests remain green as capabilities expand.

---

## 21. Existing-versus-Target Gap Analysis

| Subsystem | Now | Target | Gap |
|---|---|---|---|
| Frontends | Mark-centric | Multi-FE + gateway | PN |
| Master | IT | Multi-FE auth, richer planning | PI |
| Agents | 10 IDs, deterministic eng default | Lean extended roster + HW/PCB/review | PI/PN |
| Project OS | IT + eng JSON | Reqs/BOM/EDA/qual/RAG pointers | PI/PN |
| Eng OS | Discovery + L2 bring-up | Full lifecycle stages | PI |
| Device Broker | L0–L3 limited catalog | Comprehensive terminal/OS/lab | PI/PN |
| KiCad/HW | None | Research/Design/Review/Run | PN/TR |
| Firmware loop | Design artifacts; limited real repo loop | Full repo+traceability | PI/PN |
| Knowledge/RAG | None | Docling+vector+cite | PN/TR |
| MCP official SDK | Custom subset | Client+server | TR |
| Automation | None integrated | n8n SUL-compliant | PN |
| Comms/GWS | None | Telegram first; WA/GWS optional | PN |
| Workers | None | Required for EDA/heavy jobs | PN |
| Governance/qual | Principles partial via Broker | Full gates + standards matrix | PN |
| Physical L3 / west | IL / missing toolchain | HV on real boards | HV |

---

## 22. Product Roadmap and Open Decisions

### 22.1 Capability streams (no calendar promises)

| Stream | Objective | Depends |
|---|---|---|
| A Core consolidation | API gateway, identity, evidence model, PTY/terminal | Existing Master/Broker |
| B Device access | Broad OS/lab tools under policy | A |
| C Workers | Pi controller + Linux EDA/build worker | A |
| D Agents | Extend roster; separable pcb_review | A |
| E Hardware | KiCad Research/Design/Review/Run | C, D |
| F Firmware/Test | Repo loop, Twister/pytest, HIL evaluate | E, B |
| G Knowledge/MCP | RAG + official MCP | A |
| H Automation/Comms | n8n, Telegram, GWS; WA later | A |
| I Governance/Qual | Gates, applicability matrix, audit UX | A, Project OS extend |

**Critical path:** A → B/C → E → F; G/H/I parallel after A.

### 22.2 Open decisions

| ID | Question | Options | Recommendation |
|---|---|---|---|
| OD-FE-01 | Web UI stack | HTMX / Svelte / React | Prefer light ops UI for Pi |
| OD-ID-01 | Identity | Local / Authelia / OIDC | Authelia or Tailscale identity first |
| OD-WF-01 | Durable workflows | Project OS graph vs LangGraph | Extend Project OS until pain justifies LangGraph |
| OD-VEC-01 | Vector DB | Qdrant vs pgvector | PoC; one primary |
| OD-HW-01 | CopperPilot | Integrate / postpone | Optional after native KiCad path |
| OD-CUR-01 | Cursor API cost/limits | Measure | Confirm before hard dependence |
| OD-WA-01 | WhatsApp | Now / later | Later; Telegram first |
| OD-N8N-01 | n8n host | Pi / secondary | Secondary |
| OD-DESK-01 | GUI automation | Wayland limits / worker desktop | Worker/X11 for serious GUI |

---

## References

### Internal

- `docs/architecture/PYRA_ARCHITECTURE_BASELINE.md`
- `docs/architecture/ARCHITECTURE_FREEZE_REVIEW.md`
- `docs/architecture/technology-adoption/ADRS_ARCHITECTURE_CORRECTIONS.md`
- `docs/implementation/PHASE6*.md`, `PHASE7*.md`
- `docs/operations/PYRA_RUNTIME_INTEGRATION_DIAGNOSTIC.md`
- Code: `agent-os/**`, `Mark-LIII/plugins/pyra_dot.py`, `scripts/pyra-master.sh`

### External

- CopperPilot documentation hub: https://copperpilot.ai/documentation  
  - Overview: https://copperpilot.ai/documentation/articles/copperpilot-overview  
  - Research context: https://copperpilot.ai/documentation/product/research/component-context  
  - Run/firmware: https://copperpilot.ai/documentation/write-firmware  
- KiCad CLI: https://docs.kicad.org/master/en/cli/cli.html  
- ISO/IEC 42001: https://www.iso.org/standard/42001  
- ISO/IEC 42005: https://www.iso.org/standard/42005  
- n8n SUL FAQ: https://docs.n8n.io/n8n-community-license/community-license/license-faq  
- MCP Python SDK: https://py.sdk.modelcontextprotocol.io/  
- WhatsApp Business pricing: https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing  
- Google Workspace MCP: https://developers.google.com/workspace/guides/configure-mcp-servers  

---

## Appendix A — Status codes

| Code | Meaning |
|---|---|
| IT | Implemented and tested in documented scope |
| IL | Implemented with known limitations |
| DI | Designed in Baseline; not implemented |
| PI | Partially implemented |
| PN | Proposed in this product definition |
| TR | Needs technology PoC |
| HV | Needs hardware validation |

---

## Appendix B — Defining principle

**PYRA must not merely generate engineering outputs. It must manage the engineering process, validate its work with tools and evidence, expose uncertainty, preserve auditable history, and support accountable human approval through the product lifecycle — including future industrial and safety-relevant contexts — without claiming certification by automation alone.**

*— End of PYRA Product Definition and Industrial Engineering Requirements v3.0 —*
