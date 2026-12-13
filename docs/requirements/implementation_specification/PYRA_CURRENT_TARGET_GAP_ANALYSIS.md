# PYRA — Current vs Target Gap Analysis

| Field | Value |
|---|---|
| Document ID | PYRA-GAP |
| Version | 2.0 |
| Date | 2026-12-13 |
| Method | Source inspection + pytest 256 passed; not documentation-only |
| RTM | 257 requirements |

Status fields follow SRS §5. Proposed architecture (Gateway, Knowledge OS, workers, multi-FE) is **not** treated as approved.

---

## 1. Capability vs code vs tests

| Capability | Document says | Code | Tests | Executed | Evidence | Incomplete |
|---|---|---|---|---|---|---|
| Master API without Mark | PLT-001 | `/v1/interact` exists | master tests | suite PASS | api.py | Multi-FE auth incomplete |
| Project OS truth | PLT-002 | SQLite + FS | project_os 12 | PASS | db.py | Multi-client FE not built |
| Evidence-gated PASS | PLT-003 | Partial contracts | phase7/verification models | INCONCLUSIVE | engineering_contracts | No global validator |
| Broker mediation | PLT-004 | BrokerClient internal | deny-path | INCONCLUSIVE | broker.py | HTTP principal spoof; MCP no session |
| Agent Runtime | AGT-* | 10 agents, L1 cap | 34+ | PASS cap | runtime.py | No pcb_review; schema extras missing |
| ModelGateway | MOD-001 | Ollama invoke | model_gateway | suite PASS; daemon down at audit | model_gateway.py | Cloud/egress/cost |
| L0–L3 + sessions | DEV-008 | Yes | phase61_auth | PASS | broker.py | In-memory sessions |
| L3 approvals | DEV-009 | Yes in-memory | test_l3_approval | PASS | approval.py | No durable store; no HV flash |
| Flash/erase | L3 tools | Fail-closed without runner | injected runner tests | PASS deny/mock | flash_tools.py | Live program NOT_VALIDATED |
| west_build | L2 | Tool exists | L2 tests with fakes | PASS software | build_tools | `west` not on PATH; HV BLOCKED |
| Passive serial | L2 | Tool exists | phase6 | PASS software | serial_tools | UART TX unregistered |
| Phase 7 workflow | lifecycle subset | Master STAGE_ORDER | phase7 | PASS | engineering_workflow.py | CONFLICT-OWN-01; no KiCad/sim/qual |
| Board ID evidence | TST-003 | board_id.py | eng os | INCONCLUSIVE | identify.py | Physical HV not repeated |
| MCP | external | Custom stdio subset | limited | INCONCLUSIVE | mcp/server.py | OV-1 not run; protocol 2024-11-05 |
| Knowledge OS | RAG-* | Absent | none | NOT_VERIFIED | — | Entire plane |
| KiCad | HW-* | Absent | none | BLOCKED | kicad-cli missing | Entire plane |
| n8n/comms/GWS | AUT/COM/GWS | Absent | none | NOT_VERIFIED | — | Entire plane |
| Workers | DST-* | Absent | none | NOT_VERIFIED | — | ACR-004 |
| Gateway/identity | NET/FE | Shared token | none for 401 omit | FAIL SEC-010 | api.py | ACR-001/002 |
| Qual gates | QUAL-* | Absent | none | NOT_VERIFIED | — | Entire plane |
| CI | implied quality | No workflows | n/a | n/a | no .github | Regression not gated |

---

## 2. Gap matrix

| Area | Current | Target | Gap class | Change | Dependency | ACR |
|---|---|---|---|---|---|---|
| Auth fail-closed | Omit header allowed | 401 | Security | SEC-010 | — | No |
| HTTP Broker identity | Caller principal/max_level | Session-derived | Security | DEV-027 | SEC-010 | No |
| Durable sessions/approvals | Memory | Persist + replay rules | Security | SEC-011 | — | No |
| Eng workflow ownership | Master module | Eng OS owns stages | Architectural conflict | Move or ACR | Baseline | Maybe |
| Task/verification states | Multiple enums | Distinct SMs | Interface | SM-001 | Project OS | No |
| Typed HTTP bodies | dict on two POSTs | ICD schemas | Interface | IFC-001 | — | No |
| Broker catalog | ~24 tools | Terminal/OS/lab | Missing | Add under policy | deny-path tests | No |
| UART TX | Unregistered | Controlled L2+ | Missing | New tool | serial class | No |
| Flash backends | Fail-closed | Live programmers | Hardware | Inject runners + HV | lab auth | No |
| KiCad/ngspice | Not installed | Worker ERC/DRC/SPICE | Missing + env | Native path ADR-009 | ACR-004 | No for KiCad itself |
| Knowledge OS | None | RAG+cite | Architectural | ACR-003 | vector TBD | **Yes** |
| MCP SDK | Custom | Official external | PoC | OV-1 | Py≥3.11 (host 3.13 OK) | No |
| n8n | None | Automation OS | Missing | SUL-safe deploy | ADR-008 | No |
| Coding adapter | None | Cursor/ACP/SDK | Missing | Adapter | OD-CUR-01 | No |
| Multi-FE + Gateway | Mark + local API | Auth gateway | Architectural | ACR-001/002 | OD-ID-01 | **Yes** |
| Workers | None | Authenticated plane | Architectural | ACR-004 | Broker policy | **Yes** |
| Qual/gov records | Principles only | Gates + matrix | Missing | Project OS schemas | — | No |
| CI | None | pytest on change | Verification | Add pipeline | — | No |
| Baseline narrative | Stale §11.1 | Match code | Documentation | ADR-011 errata | — | Doc |
| Performance numbers | None | Measured then TBD close | TBD | Benchmarks | Pi image | No |
| Audit restart | SQLite survives | Required | Verification gap | TC-AUD-RESTART | — | No |

---

## 3. What must not change without ACR

Master orchestration; Project OS truth; Runtime lifecycle; Broker AuthZ; Eng OS evidence rules; ModelGateway; MCP not internal bus; n8n not brain; op-bound L3; no self-auth; BrokerClient internal path.

---

## 4. Implementation sequence (planning only)

1. Fix FAIL security items (SEC-010, DEV-027) and durable Broker store (SEC-011).  
2. Resolve CONFLICT-OWN-01 and state-model mapping.  
3. Decide ACR-001..004.  
4. If ACR-004 approved: workers; then KiCad.  
5. MCP PoC; Knowledge OS after ACR-003.  
6. Automation/comms; qual gates.  
7. Authorized HV campaign.

Do not start product implementation from this exercise.
