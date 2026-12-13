# PYRA — State Machine Specification

| Field | Value |
|---|---|
| Document ID | PYRA-SM |
| Version | 1.0 |
| Date | 2026-12-13 |
| Rule | Task, execution, approval, Broker operation, and verification states are distinct (PYRA-FR-SM-001) |

AS-IS machines are what code stores today. TARGET machines are required for the product. Implementations SHALL map, not silently rename historical rows.

---

## 0. Difficult cases (normative)

| Case | Required behavior |
|---|---|
| Master restart during task | Reload Project OS / `workflow_state`; in-flight Broker process may be orphaned — mark execution FAILED or UNKNOWN, do not PASS |
| Worker disconnect | Job BLOCKED/FAILED; no success. Workers not implemented |
| Broker crash | In-memory sessions/approvals lost today; after restart L2/L3 must deny until new session; unconsumed approvals currently vanish (SEC-011) |
| Approval expiry while waiting | Transition EXPIRED; confirm rejected; remint required |
| Duplicate task submit | New task_id unless idempotency key supplied (key not implemented) |
| Duplicate approval submit | Second consume denied (`approval already used`) |
| Retry after partial completion | New operation_id; do not reuse L3 token |
| Cancel during execution | Agent CANCELLED where supported; process group SIGTERM/SIGKILL for Broker jobs |
| Artifact modified during verification | Hash mismatch SHALL fail verification / L3 bind |
| Hardware disconnect during programming | Operation FAILED; do not mark programmed; reservation released (reservation SM not implemented) |

---

## 1. Project lifecycle

### AS-IS states (`VALID_PROJECT_STATES`)

`created`, `planning`, `active`, `blocked`, `paused`, `under_review`, `completed`, `archived`

Create: `created` or `active` if `make_active`. Switch sets `active`. Archive sets archived flag/state.

### TARGET

Same states permitted. Transitions:

| From | To | Trigger | Actor |
|---|---|---|---|
| created | planning | WBS started | Master |
| planning | active | User/Master activate | Master |
| active | blocked | Dependency/worker/approval wait at project level | Master |
| active | paused | User pause | Master / FE |
| active | under_review | Baseline review | Master |
| under_review | active | Review rejected/changes | Master |
| under_review | completed | Human accept + evidence | Master |
| * | archived | Archive | Master |
| archived | active | Unarchive (if implemented) | Master |

Persistence: `projects.state`. Restart: SQLite survives. Cancel N/A (use paused/archived).

---

## 2. Engineering / Project task lifecycle

### AS-IS (`VALID_TASK_STATES`)

`pending`, `in_progress`, `blocked`, `done`, `cancelled`

### TARGET (product)

`CREATED → PLANNED → READY → RUNNING → (BLOCKED | WAITING_FOR_APPROVAL) → (FAILED | CANCELLED | COMPLETED) → VERIFIED`

Mapping (until schema change):

| TARGET | AS-IS task.state |
|---|---|
| CREATED/PLANNED/READY | pending |
| RUNNING | in_progress |
| BLOCKED / WAITING_FOR_APPROVAL | blocked |
| COMPLETED | done |
| FAILED | blocked or cancelled (lossy — **must add FAILED**) |
| CANCELLED | cancelled |
| VERIFIED | **not representable** — store verification_state separately |

Authorized actor: Master. Agents SHALL NOT set VERIFIED.

Preconditions for VERIFIED: verification_state=PASS and evidence_ids non-empty.

Timeout: task-level timeout TBD-PERF-02; on timeout RUNNING→FAILED.

Restart: SQLite task rows survive; in-memory agent run does not.

---

## 3. Agent execution lifecycle

### AS-IS `ExecutionStatus`

`PENDING → RUNNING → COMPLETED | FAILED | CANCELLED | BLOCKED | REJECTED`

No WAITING_FOR_APPROVAL on AgentResult. Approvals are Master/Broker concerns.

Actor: Agent Runtime. Timeout: task.timeout_s or manifest.timeout_s. Cancel: cooperative where implemented (`test_cancellation`). Restart: result not durable unless Master saved artifact.

TARGET: keep ExecutionStatus; persist last result on task record.

---

## 4. Broker operation lifecycle

### AS-IS `AuditStatus`

`requested → validated | denied → executing → completed | failed`

Invoke path records these in `broker_audit.db` (survives restart). Execution itself is in-process.

TARGET: same plus `cancelled`. Timeout → failed with error. Cancel → process group kill.

Actor: Device Broker only.

---

## 5. Approval lifecycle

### Baseline TARGET

`REQUESTED → VALIDATED → WAITING_FOR_APPROVAL → APPROVED → EXECUTING → COMPLETED | FAILED | DENIED | EXPIRED`

### AS-IS

Master mints Broker token, returns NeedsConfirm, persists workflow stage `awaiting_programming_approval`. On confirm, Broker `validate_and_consume` then program/erase. Token `used=true`. Expiry checked at consume.

Gaps: no durable store; approver identity not a first-class field; deny path exists in workflow.

Actor to APPROVED: authenticated human via Master. Agents SHALL NOT approve.

Duplicate confirm: consume fails closed.

---

## 6. Verification lifecycle

AS-IS VerificationReport.overall_status: `pass|fail|partial|blocked`. TestCase.status: `planned|passed|failed|blocked|not_run`.

TARGET:

`PLANNED → RUNNING → PASS | FAIL | INCONCLUSIVE | BLOCKED`

PASS requires evidence_ids. Simulation PASS ≠ hardware PASS.

Actor: verification specialist proposes; Master records; human may accept.

---

## 7. Artifact lifecycle

AS-IS: write new timestamped JSON; replace `*_latest.json`. No formal status field.

TARGET statuses: `Proposed → Generated → Tool-validated → Human-approved → Prototype-validated` plus `Superseded`.

Change to accepted baseline SHALL create new revision, not silent overwrite (product HW/CM). AS-IS latest pointer violates revision discipline.

Actor: producing agent/Eng OS; human for Human-approved.

---

## 8. Worker lifecycle (TARGET — not implemented)

`UNREGISTERED → REGISTERED → READY → BUSY → READY`  
`READY|BUSY → UNHEALTHY → READY | REVOKED`  
`* → REVOKED`

Heartbeat miss → UNHEALTHY → jobs BLOCKED. Maintenance: drain BUSY then update.

---

## 9. Hardware reservation lifecycle (TARGET — not implemented)

`FREE → RESERVED → IN_USE → FREE`  
`RESERVED|IN_USE → EXPIRED → FREE`  
Disconnect → FAILED operation + FREE after recovery.

AS-IS: workspace build lock only (`workspace_build_lock`). No device reservation table.

---

## 10. Phase 7 workflow stages (AS-IS, Master-owned — CONFLICT-OWN-01)

`planning → requirements → architecture → hardware → firmware → implementation_build → verification_plan → awaiting_programming_approval → programming → verification_report → documentation → complete`

This is a stage cursor, not a substitute for the machines above. Persist `workflow_state` artifact. Resume after restart implemented for this cursor.

---

## 11. Diagrams

```text
Approval (target)
REQUESTED -> VALIDATED -> WAITING_FOR_APPROVAL -> APPROVED -> EXECUTING -> COMPLETED
                                         | deny              | fail
                                         v                   v
                                       DENIED              FAILED
WAITING_FOR_APPROVAL --TTL--> EXPIRED
```

```text
Broker op
requested -> validated -> executing -> completed
         \-> denied                 \-> failed
```
