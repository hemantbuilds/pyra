# PYRA — Interface Control Document

| Field | Value |
|---|---|
| Document ID | PYRA-ICD |
| Version | 1.0 |
| Date | 2026-12-13 |
| Status | Proposed; AS-IS contracts taken from source |
| Schema versioning | No package-wide `schema_version` field exists today. Target: add `schema_version: "1.0"` on new persisted records. |
| Serialization | JSON (HTTP, MCP JSON-RPC, Project OS artifacts). SQLite for Project OS structured tables and Broker audit. |

Compatibility rule: additive optional fields MAY be introduced. Removing or renaming required fields requires a version bump and migration note. Unknown fields SHALL be ignored on read for JSON artifacts unless a contract test says otherwise.

---

## 1. Communication map

| Hop | Mechanism (AS-IS) | AuthN | AuthZ | Timeout | Retry | Idempotency | Audit |
|---|---|---|---|---|---|---|---|
| Frontend → Master | HTTP JSON FastAPI | Shared token; **header optional** (FAIL vs SEC-010) | Token only; no user identity | Client 90s Mark plugin; server request_timeout 45s | None at HTTP layer | Interact is not idempotent | Partial via Project OS events / Broker audit |
| Master → Project OS | In-process Python | Process trust | Work-root jail | N/A | N/A | Writes are not request-idempotent | events table |
| Master → Agent Runtime | In-process `AgentRuntime.run` | Process trust | Runtime caps L1 | `timeout_s` / manifest 30s default | `max_retries` default 0 | New `task_id` each run unless caller supplies | Result lifecycle list |
| Master → Engineering OS | In-process service | Process trust | Eng OS uses Broker engineering client | Tool timeouts | Limited | Workflow resume via artifact | Eng artifacts |
| Eng OS / Master → Device Broker | In-process `BrokerClient` | Session id for L2/L3 | L0–L3 + allowlists + L3 approval | Tool/process timeouts | No automatic retry of L3 | L3 approval single-use | `broker_audit.db` |
| Master → ModelGateway | In-process + HTTP to Ollama | Process trust; Ollama local | Policy incomplete for cloud egress | `gateway_timeout_s` 45s | `gateway_max_retries` 1 | Completions not idempotent | Logs; cost trace incomplete |
| Knowledge OS → consumers | **Not implemented** | — | — | — | — | — | — |
| Integration → external | Custom MCP stdio; others absent | MCP stdio unauthenticated on process | Default max_level; **no session** | Process lifetime | None | tools/call not idempotent | Broker audit if invoke succeeds/denies |
| Master → Workers | **Not implemented** | — | — | — | — | — | — |

Internal agents SHALL continue to use BrokerClient, not MCP.

---

## 2. HTTP API (AS-IS)

Base: `http://{PYRA_HOST}:{PYRA_PORT}` default `127.0.0.1:8765`.

Auth header: `Authorization: Bearer <PYRA_TOKEN>` or raw token. Invalid token → 401. **Omitted header currently accepted even when token set.**

Error envelope for unhandled: `{"status":"error","detail":"..."}` HTTP 500.

### GET `/healthz`

Response `HealthResponse`: `status`, `service`, `version`, `ollama` (`up`/`down`), `model`. Unauthenticated in code (`healthz` has no `_check_token`). Target: MAY remain unauthenticated on loopback only.

### POST `/v1/interact` and POST `/dot/v1/interact`

Request `InteractRequest`:

| Field | Type | Req | Default | Constraint |
|---|---|---|---|---|
| text | string | yes | — | min_length 1 |
| source | string | no | `dot` | mark\|dot\|cli\|dashboard (convention) |
| session_id | string\|null | no | null | opaque |
| project_id | string\|null | no | null | Project OS id |
| mark_confirm_available | bool | no | false | |
| metadata | object | no | {} | |

Response `InteractResponse`:

| Field | Type | Req | Notes |
|---|---|---|---|
| speech | string | yes | User-facing text |
| intent | Intent | yes | kind, risk_level, confidence 0..1 |
| project_id | string\|null | no | |
| capability | string\|null | no | |
| hud | object\|null | no | string map |
| needs_confirm | NeedsConfirm\|null | no | L3 wait |
| status | string | yes | ok\|degraded\|error |
| evidence | object | no | unstructured today |

`NeedsConfirm`: `id`, `level` (L0–L3), `action`, `preview`, `expires_at` optional ISO string.

Example request:

```json
{"text":"list projects","source":"cli","project_id":null}
```

Example confirm:

```json
{
  "speech": "Programming requires confirmation.",
  "status": "ok",
  "needs_confirm": {
    "id": "confirm_…",
    "level": "L3",
    "action": "program_firmware",
    "preview": "board=… sha256=…",
    "expires_at": null
  },
  "intent": {"kind":"engineering_workflow","risk_level":"L3","confidence":0.8}
}
```

Idempotency: repeating the same utterance MAY start a new classification. Confirm IDs SHALL be single-use (target; consume path exists for approval tokens).

### GET `/v1/capabilities`

`{"capabilities":[...]}` — capability catalog.

### GET `/v1/projects`

`active_project_id`, `projects` list from Project OS.

### GET `/v1/projects/active/context`

`active_project_id`, `context` from `context_pack` or nulls.

### GET `/v1/agents`

`agents`: list of `AgentManifest.model_dump()`, `capabilities`.

### POST `/v1/agents/run`

Body is **untyped dict**. Required in practice: `project_id` or active project; `agent_id` or `capability`. Optional: `task_id`, `description`, `inputs`, `timeout_s`, `correlation_id`, `max_level` (then capped to L1).

Response: `AgentResult` JSON.

Error: 400 if project or agent/capability missing.

**ICD requirement:** replace with typed `AgentTask` body (PYRA-FR-IFC-001).

### GET `/broker/v1/tools`

`{"tools":[...]}` ToolSpec listing.

### POST `/broker/v1/call`

Untyped dict: `tool` required; `arguments` object; optional `principal`, `max_level`, `project_id`. Uses default BrokerClient **without** engineering session. L2/L3 therefore deny unless a session is attached (it is not, on this HTTP path).

**ICD requirement:** PYRA-FR-DEV-027.

### GET `/dot/v1/health`

`status`, `service=dot`, `embedded=true`, `master=ok`, `interact` path. No token check.

---

## 3. Data contracts

### 3.1 AgentManifest (AS-IS)

| Field | Type | Req | Default |
|---|---|---|---|
| agent_id | string | yes | |
| name | string | yes | |
| description | string | no | "" |
| version | string | no | "0.1.0" |
| capabilities | string[] | no | [] |
| input_schema | object | no | {} |
| output_schema | object | no | {} |
| allowed_tools | string[] | no | [] |
| max_level | string | no | "L0" |
| timeout_s | number | no | 30.0 |
| max_retries | int | no | 0 |
| framework | string | no | native\|pydantic_ai |

**SpecialistContract (target name):** AgentManifest plus: responsibility, knowledge_needs, model_profile, may_delegate, validation_criteria, escalation_conditions. Those extra fields are **not** on the current Pydantic model.

### 3.2 AgentTask (AS-IS)

| Field | Type | Req | Default | Constraint |
|---|---|---|---|---|
| task_id | string | yes | | min 1 |
| project_id | string | yes | | stripped non-empty |
| requesting_component | string | no | master | |
| agent_id | string\|null | no | | |
| capability | string\|null | no | | one of agent_id/capability required at resolve |
| description | string | yes | | min 1 |
| inputs | object | no | {} | |
| project_context | object | no | {} | |
| allowed_capabilities | string[] | no | [] | |
| timeout_s | number\|null | no | | |
| correlation_id | string\|null | no | | |
| max_level | string | no | L1 | capped by runtime |

Example:

```json
{
  "task_id": "t_abc",
  "project_id": "p_1712e3584618",
  "agent_id": "requirements",
  "description": "Derive requirements",
  "inputs": {"objective": "blink LED"},
  "max_level": "L1"
}
```

### 3.3 AgentResult (AS-IS)

| Field | Type | Req | Default |
|---|---|---|---|
| agent_id | string | yes | |
| task_id | string | yes | |
| project_id | string | yes | |
| status | ExecutionStatus | yes | PENDING\|RUNNING\|COMPLETED\|FAILED\|CANCELLED\|BLOCKED\|REJECTED |
| summary | string | no | "" |
| result | object | no | {} |
| evidence | object[] | no | [] |
| warnings | string[] | no | [] |
| errors | string[] | no | [] |
| recommended_next_action | string\|null | no | |
| lifecycle | string[] | no | [] |
| correlation_id | string\|null | no | |

**Gap:** no `schema_version`; evidence items are untyped dicts; COMPLETED is not the same as VERIFIED.

Target error: `status=FAILED|REJECTED|BLOCKED` with non-empty `errors`.

### 3.4 Project (AS-IS SQLite)

| Field | Type | Req | Notes |
|---|---|---|---|
| id | TEXT PK | yes | `p_` + 12 hex typical via new_id |
| name | TEXT | yes | |
| slug | TEXT unique | yes | slugify |
| state | TEXT | yes | created\|planning\|active\|blocked\|paused\|under_review\|completed\|archived |
| goal | TEXT | yes | default "" |
| description | TEXT | yes | default "" |
| created_at / updated_at / last_active_at | TEXT | yes/yes/no | UTC ISO |
| workspace_path | TEXT | yes | |
| archived | INTEGER | yes | 0/1 |

IDs: `project_os/ids.py` `new_id(prefix)` → prefix + 12 hex chars.

### 3.5 Task (AS-IS)

`id`, `project_id`, `title`, `description`, `state` ∈ {pending, in_progress, blocked, done, cancelled}, `priority` int, `parent_id`, timestamps.

**Not** the product lifecycle CREATED…VERIFIED.

### 3.6 ProjectArtifact / engineering artifact (AS-IS)

File: `projects/<project_id>/artifacts/engineering/<kind>_<UTCSTAMP>.json` plus `<kind>_latest.json`.

Payload:

```json
{
  "kind": "requirements",
  "project_id": "p_…",
  "agent_id": "requirements",
  "task_id": "…",
  "saved_at": "ISO-8601",
  "data": {}
}
```

**Gaps:** no content_hash field required; no revision integer; latest pointer overwrites; not in SQLite.

Target ProjectArtifact SHALL add: `artifact_id`, `revision`, `status` (Proposed\|Generated\|Tool-validated\|Human-approved\|Prototype-validated), `content_hash`, `evidence_links`.

### 3.7 EngineeringTask

No dedicated type. Phase 7 uses workflow stages + Project OS tasks. Target: persist `engineering_task` with `stage`, `depends_on[]`, `task_state`, `execution_state`.

### 3.8 ApprovalRequest / ApprovalDecision / ApprovalToken (AS-IS)

Mint inputs: `operation` ∈ {program_firmware, erase_flash}, `project_id`, `board_id`, `device_identity`, `artifact_sha256` (64 hex), `programmer`, `memory_address`, `erase_required`, `ttl_s` default 900, `metadata`.

Token: `token_id` 32 hex, `used`, `expires_at` epoch float, `created_at`.

Consume requires matching bound fields. Missing/unknown/used/expired/mismatch → `PermissionError`.

Master exposes wait as `NeedsConfirm`, not a separate ApprovalDecision record with human identity. **Gap:** authenticated approver identity is not a required stored field.

Target ApprovalDecision SHALL store: `approval_id`, `decision` approve\|deny, `approver_identity`, `timestamp`, bound fields.

### 3.9 BrokerSession (AS-IS)

Frozen dataclass: `session_id` 32 hex, `principal`, `client_name`, `max_level`, `l2_tools`, `l3_tools`. In-memory only.

### 3.10 BrokerOperation / CallContext / ToolResult (AS-IS)

CallContext: `principal` default master, `max_level` default L1, `project_id`, `client`, `approval_id`, `session_id`.

ToolResult: `ok`, `tool`, `status` completed\|denied\|failed, `level`, `data`, `error`, `operation_id` (`op_`+12 hex), `project_id`, `speech`.

### 3.11 ExecutionEvidence (target; partial AS-IS)

AS-IS: AgentResult.evidence list; Eng OS reports; Broker audit rows.

Target ExecutionEvidence:

| Field | Type | Req |
|---|---|---|
| evidence_id | string | yes |
| project_id | string | yes |
| kind | enum | yes (tool_report, build_log, serial_capture, approval, measurement) |
| content_hash | sha256 hex | yes |
| producer | string | yes |
| created_at | ISO-8601 | yes |
| uri_or_path | string | yes |

### 3.12 WorkerRegistration / Heartbeat / Job

**Not implemented.** Target contracts (ACR-004 awaiting):

WorkerRegistration: `worker_id`, `identity_pubkey`, `os`, `arch`, `toolchains[]`, `resources{cpu,ram_mb,disk_mb}`, `devices[]`.

Heartbeat: `worker_id`, `ts`, `load`, `health` ok\|degraded.

WorkerJob: `job_id`, `project_id`, `task_id`, `tool`, `args`, `max_level`, `workspace_rev`, `timeout_s`. Result: `status`, `exit_code`, `artifact_hashes[]`, `log_hash`.

### 3.13 ModelRequest / ModelResponse

No single public ModelRequest type. ModelGateway uses intent classification + complete helpers with timeout/retries. Target:

ModelRequest: `profile_id`, `messages` or `prompt`, `schema` optional, `timeout_s`, `privacy_class`.

ModelResponse: `text` or `json`, `provider`, `model`, `usage`, `error`.

AS-IS: Ollama HTTP; daemon may be down (`healthz.ollama=down`). Cloud invoke incomplete.

### 3.14 KnowledgeDocument / KnowledgeRetrievalResult

**Not implemented.** Target:

KnowledgeDocument: `doc_id`, `project_id`, `source_uri`, `revision`, `authority` official\|vendor\|web\|project, `content_hash`, `ingested_at`.

KnowledgeRetrievalResult: `query_id`, `hits[]{doc_id, locus, score, snippet, authority}`. Citations required for decision use.

---

## 4. Engineering specialist output contracts (AS-IS)

Defined in `agent_runtime/engineering_contracts.py`: ProjectPlan, SystemRequirements/Requirement, SystemArchitecture, HardwareDesign, FirmwareDesign, VerificationPlan/Report, EngineeringReport. Status enums are local (`proposed`…), not the package verification model.

---

## 5. MCP stdio (AS-IS)

JSON-RPC 2.0 lines. Methods: initialize, notifications/initialized, ping, tools/list, tools/call. Protocol version advertised: `2024-11-05`. tools/call builds CallContext from `_meta` principal/max_level/project_id **without session_id**.

Target: official SDK only after OV-1; still Broker-mediated.

---

## 6. Identifier formats

| Kind | Format |
|---|---|
| Project | `p_` + 12 hex (typical) |
| Generic new_id | optional prefix + 12 hex |
| Broker session / approval token_id | 32 hex |
| operation_id | `op_` + 12 hex |
| audit event | `ae_` + 12 hex |
| artifact file | `{kind}_{YYYYMMDDTHHMMSSZ}.json` |

---

## 7. Migration

1. Add typed HTTP models without breaking current JSON field names.
2. Persist Broker sessions/approvals with migration from empty store (in-memory cannot migrate historical tokens).
3. Artifact schema add optional hash/revision; readers accept old files missing those keys.
4. Unify task state via mapping table; do not rewrite historical `done` rows without a recorded migration.
