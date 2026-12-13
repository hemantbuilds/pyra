# PYRA — Implementation-Ready System Requirements

| Field | Value |
|---|---|
| Document | PYRA Implementation-Ready System Requirements |
| Version | 4.0 |
| Date | 2026-12-06 |
| Status | **Build specification** (implementation-ready) |
| Baseline | Architecture Baseline v1.0 (frozen) |
| Evidence | pytest **256 passed** (2026-12-06) |
| Full RTM | Repo: `docs/requirements/implementation_specification/PYRA_REQUIREMENTS_TRACEABILITY.csv` |

**Authority:** Baseline owns frozen ownership/security. This v4.0 states what to build. ACR required for Baseline-breaking changes. Status: IT tested · IL limits · PI partial · PN not built · TR PoC · HV hardware.

---

## 1. Product

PYRA is a local-first **AI Engineering Operating System** spanning Idea → Requirements → Research → Architecture → Hardware → Firmware → Simulation → Bring-up → Integration → Verification → Qualification → Documentation → Release.

**Not** a chatbot, unrestricted shell agent, Mark synonym, n8n/LangGraph brain, or automatic certifier.

**Pillars:** Intelligence · Execution · Trust/Verification/Assurance.

**Rule:** AI proposes; tools execute; evidence proves; humans approve design/release. Build ≠ flash ≠ runtime. ERC/DRC ≠ electrically correct. AI ≠ certified.

**In:** FE-independent core; least-privilege agents; real KiCad/FW/test artifacts; Broker host/lab; Knowledge/MCP/n8n/GWS/Telegram/WhatsApp (honest license/cost); governance & qual *support*.

**Out:** Replacing certified toolchains; MCP/n8n as Master; model root by default; secrets on GitHub Pages; certification-by-automation.

**Deploy:** Pi 5 controller; heavy EDA/Docling/builds on workers; Ollama local-first.

---

## 2. What exists now

```text
Mark → Dot(in-process) → Master :8765 → Project OS | Runtime(L1) | Eng OS
                                      → BrokerClient → Device Broker → host/HW
```

| Area | Status |
|---|---|
| Master/Dot/Project OS | IT/IL — API without Mark works |
| Runtime (10 agents) | IL — L1 hard cap |
| ModelGateway | IL — Ollama; LiteLLM deferred |
| Broker L0–L3 + op-bound L3 approvals | IL — flash backends fail-closed; sessions in-memory |
| Eng OS discovery + L2 west_build path | IL — live west/MCU **HV not done** |
| Phase 7 workflow + approve resume | IL |
| Knowledge / KiCad / n8n / workers / gateway / official MCP SDK | PN/TR |

**Routes:** `/healthz`, `/v1/interact|capabilities|projects|agents`, `/broker/v1/tools|call`, `/dot/v1/*`.

**Broker now:** L0 discovery/read/search; L1 workspace + allowlisted cmd/app; L2 `west_build`, `serial_capture_passive`; L3 `program_firmware`, `erase_flash` + single-use approval.

**Doc drift:** Baseline §11.1 “L2/L3 not yet” is stale — **code wins** (doc errata).

---

## 3. Target architecture

| Component | Owns | Must not |
|---|---|---|
| Master | Plan, delegate, approval binding | Specialist internals, HW AuthZ |
| Agent Runtime | Lifecycle/contracts | Project DB |
| Project OS | Authoritative state/artifacts | Tool policy |
| Eng OS | Eng stages + evidence rules | Uncontrolled host |
| Device Broker | AuthZ/execute/audit host+HW | Workflow decisions |
| ModelGateway | Model routing/profiles | Project state/tools |
| Knowledge OS* | Ingest/index/cite | Execution privilege |
| Integration Layer | MCP + connectors | Broker bypass |
| Automation OS | Deterministic n8n | Agent brain |
| Frontends | UX | Core state |
| Workers* | Execution capacity | Orchestration |

\* ACR required.

```text
FEs → Auth → API Gateway* → Master → ModelGateway
        ├ Project OS ├ Runtime ├ Eng OS ├ Knowledge* ├ Automation
        └ BrokerClient → Device Broker ← MCP* → Host|Probes|Workers*
```

**ACRs before coding:** (1) multi-FE identity (2) API Gateway (3) Knowledge OS (4) worker plane.

**Retain:** ownership model; BrokerClient internal; MCP external-only; n8n not brain; op-bound L3; build≠flash≠runtime; no self-auth.


### Platform requirements

| ID | Pri | Requirement | Status |
|---|---|---|---|
| PLT-001 | MUST | Core platform operation must be independent of Mark-LIII. | IL |
| PLT-002 | MUST | All frontends must use a common authoritative Project OS. | IL |
| PLT-003 | MUST | Critical engineering results must be evidence-backed. | IL |
| PLT-004 | MUST | Host and hardware side effects must be controlled by Device Broker. | IL |
| PLT-005 | MUST | Subsystems must communicate through defined interfaces. | PN |
| PLT-006 | MUST | Project data and execution evidence must maintain project identity and traceability. | PN |
| PLT-007 | MUST | The platform must support authenticated remote workers. | PN |
| PLT-008 | MUST | Authorization must be independent of AI-generated recommendations. | PN |
| PLT-009 | MUST | Core services must support controlled recovery. | PN |
| PLT-010 | SHOULD | Engineering workloads should be deployable independently of the central controller. | PN |

---

## 4. Master and agents

**Master must:** rules+model intent; WBS in Project OS; specialists only via Runtime; L3 → `WAITING_FOR_APPROVAL` + bound token; resume after restart from Project OS; Mark-independent.

**Task states:** CREATED→PLANNED→READY→RUNNING→(BLOCKED|WAITING_FOR_APPROVAL)→(FAILED|CANCELLED|COMPLETED)→VERIFIED. Fluent text ≠ COMPLETED/VERIFIED.

**Roster:** extend planning→project_mgr, architecture→systems, hardware_eng→hardware; add pcb + **pcb_review** (separable), simulation, sourcing, automation, code adapter; keep research/requirements/verification/documentation.

**ADR-010:** Runtime stays **L1**. Eng OS/Master mediate L2/L3. Agents cannot self-escalate or bypass Broker.

**Contract fields:** responsibility, I/O, tools, knowledge, model profile, max level, deps, may_delegate, validation, escalation.


| ID | Pri | Requirement | Status |
|---|---|---|---|
| MAS-001 | MUST | Interpret user objectives using deterministic intent rules and model-based reasoning with defined fallback … | IL |
| MAS-002 | MUST | Decompose objectives into persistent work breakdown structures and tasks. | IL |
| MAS-003 | MUST | Invoke specialists exclusively through Agent Runtime. | IL |
| MAS-004 | MUST | Coordinate authenticated approval workflows for sensitive operations. | IL |
| MAS-005 | MUST | Recover interrupted workflows from persistent project state. | IL |
| MAS-006 | MUST | Validate specialist outputs against task acceptance criteria. | PI |
| MAS-007 | MUST | Support sequential and parallel task execution according to dependencies. | PI |
| MAS-008 | MUST | Maintain an auditable record of delegation and orchestration decisions. | PI |
| MAS-009 | SHOULD | Support specialist reassignment and controlled retries. | PI |
| AGT-001 | MUST | Maintain a registry of specialist contracts and capabilities. | IL |
| AGT-002 | MUST | Restrict tool execution to explicitly permitted interfaces and BrokerClient policies. | IL |
| AGT-003 | MUST | Associate generated artifacts with agent, task and version identifiers. | IL |
| AGT-004 | MUST | Separate generation and independent review roles for critical hardware outputs. | PN |
| AGT-005 | SHOULD | Prevent conflicting parallel modifications to shared artifacts. | PI |
| AGT-006 | MUST | Validate agent outputs against declared output contracts. | PI |
| AGT-007 | MUST | Support controlled termination, timeout and failure reporting. | PI |
| AGT-008 | MUST | Prevent agents from escalating their own permissions or modifying authorization policy. | IT |
| AGT-009 | SHOULD | Support reusable specialist modes for overlapping technical disciplines. | PI |

---

## 5. Engineering lifecycle

Stages: Intake→Reqs→Research→Architecture→Hardware(Research/Design/Review)→Firmware→Simulation→Bring-up→Build→Program(approved)→Integrate→Verify→Qualify→Document→Release.

Each stage: entry/exit criteria, outputs, evidence, human gate when baselining. Phase 7 covers a subset; add KiCad stages, simulation, qual gates, formal req IDs/trace.


| ID | Pri | Requirement | Status |
|---|---|---|---|
| ENG-001 | MUST | A natural-language objective shall create a project record and an initial WBS. | PI |
| ENG-002 | MUST | Critical information gaps shall trigger clarification before affected design decisions or irreversible oper… | PI |
| ENG-003 | MUST | Requirements shall have unique IDs, acceptance criteria, verification methods and lifecycle status. | PI |
| ENG-004 | MUST | Requirements shall be traceable to architecture, design, implementation, tests and verification evidence. | PI |
| ENG-005 | SHOULD | Changes to requirements or ICDs shall create impact-analysis tasks. | PI |
| ENG-006 | MUST | Lifecycle stages shall support dependencies, parallel execution and feedback to earlier stages. | PI |
| ENG-007 | MUST | Each configured stage shall define its required inputs, expected outputs and completion criteria. | PI |
| ENG-008 | MUST | Acceptance of critical engineering baselines shall require the designated human approval. | PI |
| ENG-009 | MUST | Changes to baselined artifacts shall retain revision history and identify affected downstream artifacts and… | PI |
| ENG-010 | MUST | Stage completion and release decisions shall be supported by recorded artifacts and evidence. | PI |
| ENG-011 | MUST | Engineering artifacts shall be stored within the relevant Project OS workspace. | PI |
| ENG-012 | MUST | Artifacts shall retain identity, type, revision, owner, status and creation/modification history. | PI |
| ENG-013 | MUST | Artifacts shall support traceability to related requirements, tasks, decisions and verification evidence. | PI |
| ENG-014 | MUST | Editable diagram sources, including Mermaid or PlantUML, shall be retained alongside rendered diagrams. | PI |
| ENG-015 | MUST | Changes to an accepted artifact shall create a new revision rather than silently replacing the accepted bas… | PI |
| ENG-016 | MUST | Every task shall have a persistent ID, owner, status, inputs, expected outputs and acceptance criteria. | PI |
| ENG-017 | MUST | Task transitions shall be validated against permitted state transitions. | PI |
| ENG-018 | MUST | Task state, execution history, failure details and approval records shall persist across Master restarts. | PI |
| ENG-019 | MUST | A task shall not be marked VERIFIED solely on the basis of an agent's completion message. | PI |
| ENG-020 | MUST | Verification shall reference the applicable acceptance criteria and supporting evidence. | PI |
| ENG-021 | MUST | Failed, blocked and interrupted tasks shall retain their execution history and available outputs. | PI |
| ENG-022 | MUST | Reopened tasks shall identify the triggering change, failure or verification result. | PI |

---

## 6. Hardware (KiCad core)

**ADR-009:** Native KiCad + `kicad-cli` + ngspice on workers first. CopperPilot optional later. Pattern: Research/Design/Review/Run.

`kicad-cli sch erc|pcb drc --format json --exit-code-violations` → 0 clean / 5 violations. Store reports. ERC/DRC PASS ≠ “design correct”. Change sets need human accept. pcb ≠ pcb_review.


| ID | Pri | Requirement | Status |
|---|---|---|---|
| HW-001 | MUST | Work with real KiCad project files inside the project workspace. | PN |
| HW-002 | MUST | Hardware research shall retain source references. | PN |
| HW-003 | MUST | Design modifications shall produce reviewable change sets. | PN |
| HW-004 | MUST | Execute ERC and DRC using kicad-cli. | PN |
| HW-005 | MUST | ERC/DRC PASS shall not be represented as proof of design correctness. | PN |
| HW-006 | MUST | Critical hardware design generation and independent review shall be separable. | PN |
| HW-007 | SHOULD | Support an optional CopperPilot backend through a defined integration interface. | PN |
| HW-008 | MUST | Component selection shall consider applicable electrical, thermal, mechanical and environmental constraints. | PN |
| HW-009 | MUST | Component symbols, footprints and associated library references shall be traceable. | PN |
| HW-010 | MUST | Power architecture checks shall consider operating voltage, nominal and peak current, power dissipation and… | PN |
| HW-011 | MUST | PCB review shall consider applicable electrical, layout and manufacturing constraints. | PN |
| HW-012 | MUST | Hardware design changes shall be revision-controlled and reversible. | PN |
| HW-013 | MUST | Simulation outputs shall retain model references, configuration and assumptions. | PN |
| HW-014 | MUST | Prototype validation shall reference the tested hardware revision. | PN |

---

## 7. Firmware and build integrity

FW in project git; pinmux traces to approved HW; coding agents cannot flash without Broker L3; Zephyr first. **BLD:** build success ≠ programmed ≠ runtime verified.


| ID | Pri | Requirement | Status |
|---|---|---|---|
| FW-001 | MUST | Software and firmware shall reside in version-controlled project repositories. | PI |
| FW-002 | MUST | Hardware-dependent software configuration shall be traceable to approved hardware documentation. | PI |
| FW-003 | MUST | Hardware-facing implementations shall be validated against applicable datasheets, reference manuals and int… | PI |
| FW-004 | MUST | Programming and other restricted hardware operations shall use the Device Broker authorization path. | PI |
| FW-005 | MUST | Each project shall maintain a development toolchain profile. | PN |
| FW-006 | MUST | Development agents shall inspect existing repository structure and dependencies before modifying code. | PN |
| FW-007 | MUST | Generated or modified code shall produce reviewable change sets. | PN |
| FW-008 | MUST | Build and verification workflows shall be reproducible using recorded configurations. | PN |
| FW-009 | MUST | Development workflows shall support applicable unit tests, integration tests, static analysis and simulation. | PN |
| FW-010 | MUST | Build, simulation, programming and runtime verification shall have separate result states. | PN |
| FW-011 | MUST | Software and programmable-logic artifacts shall be traceable to requirements, interfaces and verification e… | PN |
| FW-012 | SHOULD | Development workflows shall support configurable coding standards and project-specific review rules. | PN |
| FW-013 | SHOULD | Previously accepted source and configuration revisions shall support controlled rollback. | PN |
| FW-014 | MUST | FPGA workflows shall distinguish RTL simulation, synthesis, implementation and hardware validation. | PN |
| BLD-001 | MUST | Build success, programming success and runtime verification shall be separate states. | IT |
| BLD-002 | MUST | Programming operations shall identify the target and artifact. | PI |
| BLD-003 | MUST | Restricted programming operations shall require the applicable Broker authorization. | PI |
| BLD-004 | MUST | Programming results shall be retained in Project OS. | PI |
| BLD-005 | MUST | Programming failure shall not be reported as successful deployment. | PI |

---

## 8. Bring-up, simulation, test

Evidence-based board ID (no silent default). Passive serial exists; UART TX still to add as L2+. ngspice Core. PASS needs evidence IDs; incomplete ≠ PASS.


| ID | Pri | Requirement | Status |
|---|---|---|---|
| TST-001 | MUST | PASS results shall reference evidence artifact IDs. | PI |
| TST-002 | MUST | Incomplete, missing or uncertain results shall never be reported as PASS. | PI |
| TST-003 | MUST | Board and target identity shall be evidence-based. | PI |
| TST-004 | MUST | Bring-up operations shall record discovered hardware and connection information. | PN |
| TST-005 | MUST | Bring-up checks shall support configurable power, boot, interface and peripheral validation. | PN |
| TST-006 | MUST | Bring-up reports shall identify failures and unavailable checks. | PN |
| TST-007 | MUST | Test procedures shall define prerequisites, inputs, expected results and acceptance criteria. | PN |
| TST-008 | MUST | Test results shall link to applicable requirement IDs. | PN |
| TST-009 | MUST | Test execution shall record the software revision and target hardware identity where applicable. | PN |
| TST-010 | MUST | Test failures shall retain relevant logs, measurements and failure information. | PN |
| TST-011 | MUST | HIL workflows shall identify the connected hardware and test equipment. | PN |
| TST-012 | MUST | Repeated and long-duration tests shall record execution duration and relevant operating conditions. | PN |
| TST-013 | MUST | Verification status shall be derived from recorded results and defined acceptance criteria. | PN |
| SIM-001 | MUST | Simulation runs shall retain input files and configuration. | PN |
| SIM-002 | MUST | Simulation results shall identify the tool and version used. | PN |
| SIM-003 | MUST | Simulation outputs shall be linked to the applicable design or source revision. | PN |
| SIM-004 | MUST | Simulation assumptions and limitations shall be recorded. | PN |
| SIM-005 | MUST | Simulation PASS shall not be represented as physical hardware validation. | PN |

---

## 9. Device Broker and workers

All host/HW effects via Broker. Keep L0–L3. Extend catalog without weakening session trust or L3 binding. Audit: principal, project/task, tool, argv, cwd, redacted env, exit, capped I/O, approval id, hashes.

| Class | Policy |
|---|---|
| Routine | Allowlisted |
| Elevated (apt/systemctl) | Approval/admin profile |
| Credentialed external | OAuth + approval |
| Destructive/flash/erase | Always op-bound approval |

**Near-term:** durable sessions/approvals; strict Auth off-localhost; inject flash runners; worker register/heartbeat/capabilities; SSH=adapter only.

Worker offline → task **BLOCKED**.


| ID | Pri | Requirement | Status |
|---|---|---|---|
| DEV-001 | MUST | All host and hardware side effects must be audited. | IL |
| DEV-002 | MUST | Agents cannot escalate their permissions or bypass the Broker. | IL |
| DEV-003 | MUST | MCP integrations cannot bypass the Broker for host or hardware side effects. | IL |
| DEV-004 | MUST | Persistent sessions must be Broker-managed, authorized and time-limited. | IL |
| DEV-005 | MUST | Models cannot execute unrestricted shell commands directly. | IL |
| DEV-006 | SHOULD | Trusted automation profiles must be configurable per user and project. | PI |
| DEV-007 | MUST | Every operation must carry an authenticated execution identity and project context. | PI |
| DEV-008 | MUST | L0–L3 authorization must be enforced at the Broker for every operation. | IT |
| DEV-009 | MUST | L3 operations must use explicit, operation-bound, expiring and single-use approval. | IT |
| DEV-010 | MUST | Exclusive hardware resources must support ownership and conflict prevention. | PI |
| DEV-011 | MUST | Execution sessions must support cancellation, timeout handling and process cleanup. | PI |
| DEV-012 | MUST | Execution records must preserve relevant inputs, results and evidence references with secrets redacted. | PI |
| DEV-013 | MUST | Desktop and remote execution adapters must not bypass Broker authorization. | PI |
| DEV-014 | SHOULD | Hardware and tool integrations should use a registered adapter interface. | PI |
| DEV-015 | MUST | Command success, programming success and runtime verification must remain separate outcomes. | IT |
| DEV-016 | MUST | PYRA must support registering and managing multiple authorized remote engineering nodes. | PN |
| DEV-017 | MUST | Remote connections must use authenticated and verified machine identities. | PN |
| DEV-018 | MUST | PYRA must discover remote operating systems, architectures, toolchains and available resources. | PN |
| DEV-019 | MUST | PYRA must support creating isolated project workspaces on remote nodes. | PN |
| DEV-020 | MUST | PYRA must support remote source synchronization, command execution and artifact retrieval. | PN |
| DEV-021 | MUST | Remote operations must follow the same Broker authorization, audit and L0–L3 permission model as local oper… | PN |
| DEV-022 | MUST | Remote hardware access must remain subject to device ownership and operation-bound approval rules. | PN |
| DEV-023 | MUST | Remote execution must support timeout, cancellation, failure reporting and cleanup. | PN |
| DEV-024 | SHOULD | PYRA should select remote nodes based on operating system, toolchain, hardware and resource requirements. | PN |
| DEV-025 | SHOULD | PYRA should support multiple connection adapters, including SSH, Ansible and remote execution agents. | PN |
| DEV-026 | MUST | Remote execution results and artifacts must be linked to their originating project, task and execution record. | PN |
| DST-001 | MUST | Workers authenticate and follow the same Broker authorization model. | PN |
| DST-002 | MUST | Worker unavailability results in BLOCKED or another accurate non-success state. | PN |
| DST-003 | MUST | Workers expose registered identities and capability profiles. | PN |
| DST-004 | MUST | Master dispatches tasks according to worker capabilities and task requirements. | PN |
| DST-005 | MUST | Remote execution uses isolated, project-scoped workspaces. | PN |
| DST-006 | MUST | Execution results, logs and artifacts are linked to the originating task. | PN |
| DST-007 | MUST | Remote workers cannot bypass Broker permissions or approval requirements. | PN |
| DST-008 | MUST | Worker disconnection and interrupted execution are handled without false success. | PN |
| DST-009 | MUST | Hardware access supports device identity and conflict prevention. | PN |
| DST-010 | SHOULD | Workers support resource limits, task cancellation and controlled cleanup. | PN |
| DST-011 | SHOULD | n8n may run on a secondary host when Pi resources are constrained. | PN |

---

## 10. Knowledge OS and MCP

**Knowledge (ACR):** Docling→chunk→embed→hybrid retrieve→cite; project ACL. Vector DB = index, not SoT. Cite doc id+locus; isolate projects.

**MCP:** Official SDK for external path (PoC OV-1); BrokerClient internal. Discovery ≠ authorization. Side effects Broker-mediated. No secrets in prompts/logs.


| ID | Pri | Requirement | Status |
|---|---|---|---|
| RAG-001 | MUST | Engineering answers used for decisions must cite document ID and source location. | PN |
| RAG-002 | MUST | Official documentation must be distinguished from unverified external information. | PN |
| RAG-003 | MUST | Cross-project isolation must be enforced during ingestion and retrieval. | PN |
| RAG-004 | MUST | Indexed documents must retain source identity and available revision metadata. | PN |
| RAG-005 | MUST | Retrieval must support keyword, semantic and metadata-based search. | PN |
| RAG-006 | MUST | Retrieved content must preserve source-location information. | PN |
| RAG-007 | MUST | Conflicting or superseded sources must be identifiable. | PN |
| RAG-008 | MUST | Insufficient evidence must not be presented as a verified answer. | PN |
| RAG-009 | MUST | Knowledge updates must support re-indexing and source lifecycle management. | PN |
| RAG-010 | MUST | Project-controlled knowledge must respect Project OS ownership and access permissions. | PN |
| RAG-011 | SHOULD | Knowledge retrieval should support multiple document types, source formats and engineering domains. | PN |
| RAG-012 | SHOULD | Heavy ingestion and indexing workloads should be deployable on authorized workers. | PN |
| MCP-001 | MUST | Maintain an MCP server registry with trust, scopes, health and audit information. | TR |
| MCP-002 | MUST | Secrets must never appear in ordinary prompts or logs. | TR |
| MCP-003 | MUST | Host and hardware side effects must remain Device Broker-mediated. | TR |
| MCP-004 | MUST | External MCP servers must be explicitly approved before use. | TR |
| MCP-005 | MUST | Tool discovery must not automatically authorize tool execution. | TR |
| MCP-006 | MUST | MCP client operations must enforce configured identity and permission scopes. | TR |
| MCP-007 | MUST | PYRA's MCP Server must expose only explicitly approved tools and resources. | TR |
| MCP-008 | MUST | External MCP access must respect project-level isolation. | TR |
| MCP-009 | MUST | MCP invocations and their outcomes must be auditable. | TR |
| MCP-010 | SHOULD | Support configurable MCP server connection and health-management policies. | TR |

---

## 11. Automation and integrations

Master triggers; n8n executes deterministic workflows; callbacks update Project OS. **n8n ≠ orchestrator.**

**SUL (ADR-008):** Community OK only if org builds/edits workflows. End-user or AI-configured workflow logic needs commercial license. Prefer secondary host.

Telegram first; WhatsApp paid/later; GWS narrow OAuth + gated high-impact; GitHub/GitLab via Integration Layer.


| ID | Pri | Requirement | Status |
|---|---|---|---|
| AUT-001 | MUST | Master must initiate and control PYRA automation workflows. | PN |
| AUT-002 | MUST | n8n must not replace Master or Agent Runtime as the PYRA orchestrator. | PN |
| AUT-003 | MUST | External integrations must use registered connector interfaces. | PN |
| AUT-004 | MUST | Automation triggers and callbacks must update the appropriate Project OS records. | PN |
| AUT-005 | MUST | Automation definitions and execution history must be persisted. | PN |
| AUT-006 | MUST | Event processing must support validation, deduplication and controlled retries. | PN |
| AUT-007 | MUST | External service failures must not corrupt completed PYRA engineering operations. | PN |
| AUT-008 | MUST | Sensitive external actions must follow configured authorization and approval policies. | PN |
| AUT-009 | MUST | Integration actions and outcomes must be auditable. | PN |
| AUT-010 | SHOULD | Support event-driven, scheduled and manually initiated workflows. | PN |
| AUT-011 | SHOULD | Support integration health monitoring and failure recovery. | PN |
| AUT-012 | SHOULD | Support replaceable workflow execution backends. | PN |
| COM-001 | MUST | All communication channels must preserve user, project, session and approval binding. | PN |
| COM-002 | MUST | Incoming commands must be associated with an authenticated and authorized user. | PN |
| COM-003 | MUST | Communication channels must not independently grant execution permissions. | PN |
| COM-004 | MUST | Approval requests must reference the specific action and workflow requiring approval. | PN |
| GWS-001 | MUST | OAuth tokens must be stored in controlled secret management. | PN |
| GWS-002 | MUST | Google Workspace permissions must use the narrowest practical OAuth scopes. | PN |
| GWS-003 | MUST | High-impact Google Workspace operations must require configured authorization. | PN |
| GWS-004 | SHOULD | Google Workspace connectors should support quota handling and token renewal. | PN |

---

## 12. Models and coding agents

Model access only via ModelGateway. Local-first; cloud by egress policy; profiles; LiteLLM Conditional only after value PoC.

Coding-agent adapter (Cursor CLI/SDK/ACP Evaluate — confirm metering). Workspace-bound; reviewable diffs; Broker for host; no L3 self-grant; done ≠ build/HW/verify success.


| ID | Pri | Requirement | Status |
|---|---|---|---|
| MOD-001 | MUST | Master and PYRA-native specialists must access models only through ModelGateway. | IL |
| MOD-002 | MUST | Sensitive data egress must require policy authorization. | PI |
| MOD-003 | MUST | Model selection and fallback must support per-agent profiles. | PI |
| MOD-004 | MUST | Model usage, errors and applicable costs must be traceable. | PI |
| MOD-005 | SHOULD | Local and cloud models should be interchangeable through a common interface. | PI |
| COD-001 | MUST | Coding agents must operate within authorized project workspaces and produce reviewable changes. | PN |
| COD-002 | MUST | Coding agents must use Device Broker for authorized host operations and cannot self-grant L3. | PN |
| COD-003 | MUST | External coding providers must be accessed through a provider-independent adapter. | PN |
| COD-004 | MUST | Agent identity, run identity, project and task references must be recorded. | PN |
| COD-005 | MUST | Coding-agent execution must support status tracking, failure reporting and cancellation where supported. | PN |
| COD-006 | MUST | Provider-generated changes must be reviewed before integration into protected project baselines. | PN |
| COD-007 | MUST | Provider credentials must be securely stored and must not be exposed in prompts or logs. | PN |
| COD-008 | MUST | Provider API availability, rate limits and usage restrictions must be handled. | PN |
| COD-009 | SHOULD | Support local, cloud and authorized self-hosted coding-agent execution. | PN |
| COD-010 | MUST | Coding-agent completion must not automatically imply build, hardware or verification success. | PN |

---

## 13. Frontends and remote access

Mark = one replaceable FE. Add web/CLI/bots. Pages = static, no secrets. `HTTPS Gateway → Auth → Master`. Tailscale/WireGuard OK. Never expose Broker on WAN. FE disconnect must not destroy workflow or bypass AuthZ.


| ID | Pri | Requirement | Status |
|---|---|---|---|
| FE-001 | MUST | Replacing Mark-LIII must not require a Master rewrite. | IL |
| FE-002 | MUST | Authorized frontends expose projects, agents, tasks, approvals and evidence. | PN |
| FE-003 | MUST | All frontends use common Master API contracts and consistent Project OS state. | PN |
| FE-004 | MUST | Frontend disconnection does not terminate accepted backend workflows. | PN |
| FE-005 | MUST | Reconnected clients can recover workflow state and pending approvals. | PN |
| FE-006 | MUST | Approval interactions use the central authorization path. | PN |
| NET-001 | MUST | Privileged APIs require authentication and authorization. | PN |
| NET-002 | MUST | Master and internal services remain private behind the API Gateway. | PN |
| NET-003 | MUST | Device Broker is never directly exposed to the public internet. | PN |
| NET-004 | MUST | Static frontend assets contain no privileged credentials. | PN |
| NET-005 | MUST | WebSocket connections enforce authentication and project-level authorization. | PN |
| NET-006 | SHOULD | Private remote access supports Tailscale or WireGuard. | PN |
| NET-007 | MUST | Remote frontend access and remote worker execution use separate authorization boundaries. | PN |

---

## 14. Governance and qualification

Human accountability; integrity; independent review; privacy; misuse controls; auditability. Support ISO/IEC 42001/42005 patterns — **do not auto-certify**.

Per-project standards applicability matrix (may be empty). Gates: Reqs→Arch→Design→Impl→Ver readiness→Integration→Qual test→Release. Track NCRs. Refuse auto “certified/qualified/compliant” labels.


| ID | Pri | Requirement | Status |
|---|---|---|---|
| GOV-001 | MUST | Critical design and release decisions require recorded human approval. | PI |
| GOV-002 | MUST | Audit records reconstruct who performed an action, what changed and why. | PI |
| GOV-003 | MUST | Incomplete or inconclusive evidence cannot be reported as PASS. | PI |
| GOV-004 | MUST | Agents cannot approve their own work where independent review is required. | PI |
| GOV-005 | MUST | Project data access and external data transfer follow project-specific policies. | PI |
| GOV-006 | MUST | AI agents cannot modify their own authorization or governance policies. | PI |
| GOV-007 | MUST | Safety-relevant projects record hazards, risks, mitigations and responsible authorities. | PI |
| GOV-008 | MUST | Formal qualification, certification and release claims require authorized human acceptance and supporting e… | PI |
| GOV-009 | SHOULD | Provide AI impact-assessment workflows aligned with ISO/IEC 42005 concepts. | PI |
| GOV-010 | SHOULD | Support configurable governance profiles for different engineering domains and organizational requirements. | PI |
| QUAL-001 | MUST | Project records applicable standards and editions, or an explicit rationale for non-applicability. | PN |
| QUAL-002 | MUST | Qualification gate transitions require recorded outcomes, reviewers and evidence links. | PN |
| QUAL-003 | MUST | Non-conformances and corrective actions are traceable through closure. | PN |
| QUAL-004 | MUST | UI/API cannot claim certification, qualification or compliance from AI or automated checks alone. | PN |
| QUAL-005 | MUST | Applicable requirements map to design, implementation and verification evidence. | PN |
| QUAL-006 | MUST | Gate entry and exit criteria are defined and evaluated. | PN |
| QUAL-007 | MUST | Qualification records identify relevant hardware, firmware, software, tools and test configurations. | PN |
| QUAL-008 | MUST | Critical reviews record reviewer identity and approval outcome. | PN |
| QUAL-009 | SHOULD | Support FMEA, hazard analysis, IV&V and tool-assurance workflows. | PN |
| QUAL-010 | SHOULD | Generate qualification and compliance-support reports from traceable project records. | PN |

---

## 15. Security and CM

**Invariants:** no unrestricted shell; no direct agent→HW; no Broker bypass; no self-auth/escalation; op-bound one-time L3; no secrets in ordinary logs; project isolation; Broker validates approvals; serial classes separated.

Versioned design baselines + rollback. Deny-path suites stay green as tools expand. Harden: durable sessions; mandatory bearer off-localhost; sync Mark plugin copies.


| ID | Pri | Requirement | Status |
|---|---|---|---|
| SEC-001 | MUST | Security deny-path suites remain green as tools and integrations expand. | IT |
| SEC-002 | MUST | Accepted design baselines are versioned and can be restored. | PI |
| SEC-003 | MUST | Configuration items are identifiable for every release candidate. | PI |
| SEC-004 | MUST | Privileged operations are authenticated, authorized and audited. | PI |
| SEC-005 | MUST | Agents cannot bypass Broker controls or escalate their permissions. | PI |
| SEC-006 | MUST | Secrets are protected from ordinary prompts, logs and artifacts. | PI |
| SEC-007 | MUST | Project-level access isolation is enforced across agents, tools and workers. | PI |
| SEC-008 | MUST | L3 approvals are operation-bound, expiring and single-use. | PI |
| SEC-009 | MUST | Security-relevant changes and authorization decisions are traceable. | PI |
| CM-001 | MUST | Release candidates identify hardware, firmware, software, documents and toolchain versions. | PI |
| CM-002 | MUST | Accepted baseline changes retain revision history and review records. | PI |
| CM-003 | MUST | Build and verification evidence identifies its source revision and execution configuration. | PI |
| CM-004 | SHOULD | Generate a release configuration manifest from authoritative Project OS records. | PI |
| TECH-001 | MUST | Every adopted technology has a documented purpose and architectural owner. | PN |
| TECH-002 | MUST | Technology adoption records identify version, license and relevant usage restrictions. | PN |
| TECH-003 | MUST | Core platform responsibilities are not duplicated by competing orchestration components. | PN |
| TECH-004 | MUST | External providers are accessed through replaceable adapters where applicable. | PN |
| TECH-005 | MUST | Technology status distinguishes selected, implemented, tested and production-validated capabilities. | PN |
| TECH-006 | SHOULD | Technology evaluations include resource, cost, security and maintenance comparisons. | PN |
| TECH-007 | SHOULD | Core dependencies and external integrations are periodically reviewed for compatibility and lifecycle changes. | PN |

---

## 16. Architecture decisions (binding)

| ID | Decision | ACR |
|---|---|---|
| ADR-001 | Retain Hybrid Alt C ownership | No |
| ADR-002 | Multi-FE; Mark = one FE | **Yes** |
| ADR-003 | Knowledge OS; vectors ≠ SoT | **Yes** |
| ADR-004 | API Gateway + Notification Hub | **Yes** |
| ADR-005 | Workers under Broker; SSH=adapter | **Yes** |
| ADR-006 | Extend Project OS before LangGraph | No |
| ADR-007 | Official MCP SDK external-only | PoC |
| ADR-008 | n8n SUL: org-built workflows only | No |
| ADR-009 | Native KiCad before CopperPilot | No |
| ADR-010 | Agents L1; Eng OS mediates elevated ops | Maybe |
| ADR-011 | Baseline doc errata (stale OV text) | Doc |
| ADR-012 | LiteLLM Conditional | No |

---

## 17. Gaps and build order

| Gap | Class |
|---|---|
| Multi-FE + gateway | ACR / PN |
| Broker catalog breadth + durable sessions | PI/PN |
| Workers | ACR / PN |
| KiCad Research/Design/Review/Run | PN |
| Knowledge OS | ACR / PN |
| Official MCP SDK | TR |
| n8n + Telegram (+GWS; WA later) | PN |
| Coding-agent adapter | PN |
| Qual gates / NCR | PN |
| Live west + physical program | HV |

**Streams:** A Core (auth, durable sessions, evidence) → B/C Broker+workers → E KiCad → F FW/test; G/H/I Knowledge/MCP, automation, gov after A.

**Open:** OD-FE-01 · OD-ID-01 · OD-WF-01 · OD-VEC-01 · OD-HW-01 · OD-CUR-01 · OD-WA-01 · OD-N8N-01 · OD-DESK-01.

---

## 18. Release acceptance (must evidence)

1. Mark stoppable; shared Project OS across clients  
2. NL objective → project + req IDs + WBS  
3. KiCad worker ERC/DRC evidence  
4. FW in git + build evidence  
5. Program needs op-bound approval + probe/target/hash  
6. PASS cites evidence IDs  
7. Broker audits host/HW mutations  
8. MCP cannot bypass Broker  
9. RAG citations + project isolation  
10. Web/messaging can complete L3 approval  
11. Qual gates record human authority; no auto-certified claims  
12. Deny-path tests remain green  

---

## 19. Verification

| Level | Env |
|---|---|
| Unit/contract/deny-path | CI |
| Workflow | Temp Project OS |
| Eng tools | Worker + golden projects |
| Hardware | Authorized lab only |

**Ran:** `pytest tests -q` → 256 passed. Does not prove live west, flash, KiCad, MCP SDK, workers.

CI security minimum: no self-escalate; L2/L3 session/approval binding; MCP bypass deny; no secrets in logs; cross-project isolation; PASS without evidence rejected.

---

## 20. Implementation checklists

### A — Core
A1 ACR multi-FE/gateway · A2 mandatory bearer off-localhost · A3 durable Broker sessions/approvals · A4 PASS requires evidence IDs · A5 Baseline errata · A6 sync Mark plugin · A7 multi-FE NeedsConfirm notify

### B — Broker tools
B1 PTY/session timeout/cancel · B2 project allowlist profiles · B3 serial TX L2+ · B4 inject flash runners fail-closed · B5 deny-path per new tool

### C — Workers
C1 ACR · C2 register/heartbeat/capabilities · C3 workspace+artifact round-trip · C4 offline→BLOCKED · C5 same L0–L3 remotely

### D — Agents
D1 extend roster names · D2 pcb + pcb_review contracts · D3 output schema validation · D4 keep L1 + Eng OS mediation

### E — KiCad
E1 worker KiCad CLI · E2 edit real projects · E3 ERC/DRC JSON artifacts · E4 change-set accept · E5 no “design correct” on ERC-only · E6 CopperPilot only after E1–E5

### F — FW/test
F1 coding-agent adapter · F2 reviewable diffs · F3 build↔commit evidence · F4 authorized HV · F5 Twister/HIL evaluate

### G — Knowledge/MCP
G1 ACR Knowledge OS · G2 Docling+cite · G3 isolation tests · G4 pick vector DB · G5 MCP SDK PoC · G6 MCP registry

### H — Automation/comms
H1 n8n secondary + SUL review · H2 Master trigger/callback · H3 Telegram bound approvals · H4 GWS secrets+gates · H5 WA deferred

### I — Governance/qual
I1 applicability matrix · I2 eight gates + approver · I3 NCR/CAPA · I4 block auto-certified labels · I5 42005 template

---

## 21. Minimal data contracts

**AgentTask:** task_id, agent_id, project_id, mode?, inputs, max_level (≤L1 via Runtime), timeout_s  
**AgentResult:** status, outputs, artifacts[], evidence_ids[], error?  
**L3 Approval:** approval_id, operation, project/task, target/probe?, artifact_hash?, expires_at, single_use, principal  
**Artifact:** id, kind, revision, project/task/agent, status ladder, content_hash, evidence_links?  
**Worker:** id, identity, os/arch, toolchains[], resources, devices?, health  

---

## 22. Failure matrix (summary)

| Failure | Behavior |
|---|---|
| Model/tool fail | FAILED/retry; no invented PASS |
| Broker deny | DENIED audited |
| Approval expired | Remint required |
| Worker lost | BLOCKED |
| FE disconnect | Workflow persists WAITING_FOR_APPROVAL |
| ERC exit 5 | Store fail; not “design correct” |
| Flash runner missing | Fail-closed |
| Cross-project RAG | Forbidden |
| n8n down | Automation FAILED; eng state intact |

---

## 23. Technology classes

**Core:** FastAPI platform, PydanticAI, Ollama, KiCad+kicad-cli, ngspice, Docling(worker), Broker/Eng/Runtime/Project OS  
**Core plane:** n8n (SUL-compliant)  
**Optional:** Mark, Telegram, GWS, WhatsApp, CopperPilot, Playwright  
**Evaluate:** MCP SDK, Cursor CLI/SDK/ACP, Qdrant/pgvector, LangGraph selective, LiteLLM, Renode/Labgrid/OpenHTF  
**Rejected:** CrewAI, OpenClaw-as-core, cFS  

---

## 24. References

- Baseline: `docs/architecture/PYRA_ARCHITECTURE_BASELINE.md`  
- RTM/ADR/gap/V&V: `docs/requirements/implementation_specification/`  
- KiCad CLI: https://docs.kicad.org/master/en/cli/cli.html  
- n8n SUL FAQ: https://docs.n8n.io/n8n-community-license/community-license/license-faq  
- MCP Python SDK: https://py.sdk.modelcontextprotocol.io/  
- ISO/IEC 42001 / 42005: iso.org standards 42001, 42005  

---

## 25. Defining principle

PYRA must manage the engineering process, validate with tools and evidence, expose uncertainty, preserve auditable history, and support accountable human approval — without claiming certification by automation alone.

*— End v4.0 —*


---

## 26. How to implement from this document

1. Read Baseline v1.0 security/ownership before any design change.  
2. If work touches Gateway, Knowledge OS, workers, or multi-FE identity → file ACR first.  
3. Pick a stream checklist item (A–I); implement behind existing owners (do not invent a second Master).  
4. Add/extend Broker tools with deny-path tests in the same PR.  
5. Persist artifacts/evidence in Project OS; never claim PASS without evidence IDs.  
6. Update RTM status when verified (IT/IL/PI/PN/TR/HV).  

### Owner quick map

| If you are building… | You primarily change… | You must call… |
|---|---|---|
| Planning / approvals / FE API | `agent-os/master/` | Project OS, Runtime, BrokerClient |
| Specialist behavior | `agent-os/agent_runtime/` | BrokerClient (≤L1), ModelGateway |
| Project/req/artifact schemas | `agent-os/project_os/` | — |
| Discovery/build/program flow | `agent-os/engineering_os/` + Master workflow | BrokerClient sessions |
| Host/HW tools & policy | `agent-os/device_broker/` | Approval store, audit |
| Mark UX only | `Mark-LIII/plugins/` | Dot HTTP API |

### Definition of done for a feature PR

- Requirement IDs listed in PR description  
- Owner component respected  
- Tests: happy path + deny path if Broker/Auth touched  
- No new orchestration brain  
- No secrets in logs  
- Status note for HV items still pending  

---

## 27. Interface sketch (non-normative examples)

### NeedsConfirm (L3)

```json
{
  "status": "WAITING_FOR_APPROVAL",
  "confirm_id": "…",
  "operation": "program_firmware",
  "risk_level": "L3",
  "bound": {
    "project_id": "…",
    "artifact_hash": "sha256:…",
    "target": "…",
    "probe": "…"
  },
  "expires_at": "ISO-8601"
}
```

### Verification result

```json
{
  "result": "PASS",
  "requirement_ids": ["REQ-…"],
  "evidence_ids": ["EV-…"],
  "notes": "runtime observed …"
}
```

`result=PASS` with empty `evidence_ids` must be rejected by API/validators.

### Worker task

```json
{
  "worker_id": "…",
  "tool": "kicad_cli_drc",
  "project_id": "…",
  "workspace_sync": {"rev": "gitsha"},
  "args": ["pcb","drc","--format","json","--exit-code-violations"],
  "max_level": "L2"
}
```

---

## 28. Priority guidance

| Priority band | Examples | When to schedule |
|---|---|---|
| P0 security/integrity | Durable sessions, Auth harden, deny-path, evidence-gated PASS | Stream A immediately |
| P1 enable heavy eng | Workers + KiCad ERC/DRC path | After A |
| P2 product surfaces | Web/Telegram approvals, Knowledge/MCP PoC | Parallel after A |
| P3 optional | CopperPilot, WhatsApp, LiteLLM, HIL frameworks | After Core path works |

Do not block P0 on optional Evaluate technologies.

---

## 29. Requirement ID legend

IDs in tables are shortened (`PLT-001` = `PYRA-FR-PLT-001`; `DEV-001` = `PYRA-FR-DEV-001`; `SEC-001` = `PYRA-NFR-SEC-001`). Full IDs and acceptance text live in the RTM CSV.

| Prefix | Topic |
|---|---|
| PLT/MAS/AGT | Platform, Master, Agents |
| ENG/HW/FW/BLD/TST/SIM | Lifecycle, hardware, firmware, build, test, sim |
| DEV/DST | Broker, distributed workers |
| RAG/MCP/AUT/COM/GWS | Knowledge, MCP, automation, comms, Google Workspace |
| MOD/COD/FE/NET | Models, coding agents, frontends, network |
| GOV/QUAL/SEC/CM/TECH | Governance, qualification, security, CM, tech gov |


---

## 30. Glossary

| Term | Meaning |
|---|---|
| ACR | Architecture Change Request against Baseline v1.0 |
| BrokerClient | Internal API to Device Broker (agents/Eng OS) |
| Evidence | Stored artifact required to claim PASS |
| HV | Physical hardware validation |
| L0–L3 | Broker permission levels |
| Mark-LIII | Current voice/HUD FE (replaceable) |
| Project OS | Authoritative project state |
| RTM | Requirements Traceability Matrix (CSV in repo) |
| SUL | n8n Sustainable Use License |
| Worker | Authenticated remote execution node |

### Document control

| Version | Date | Notes |
|---|---|---|
| 3.0 | 2026-12-06 | Product definition (archived on Drive) |
| 4.0 | 2026-12-06 | Implementation-ready build spec (~50 pages); ADRs + checklists + compact RTM tables |

