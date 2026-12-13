# PYRA — Security and Authorization Specification

| Field | Value |
|---|---|
| Document ID | PYRA-SEC |
| Version | 1.0 |
| Date | 2026-12-13 |
| Boundary | Device Broker is the host/hardware security boundary |
| Rule | Do not weaken Phase 6.1 session trust or Phase 7 approval binding |

---

## 1. Identity

| Identity | AS-IS | Target |
|---|---|---|
| User | Not modeled; shared `PYRA_TOKEN` | Authenticated user id on every privileged call (ACR-002 / OD-ID-01) |
| Master | Process identity `master` | Service identity |
| Agent | `agent:<id>` principal on some denials | Same; cannot mint sessions with L3 |
| Engineering OS | `principal=engineering_os` + Broker session | Same |
| Worker | None | Registered worker identity (ACR-004) |
| MCP client | `mcp-client` default | Authenticated MCP client + session |
| HTTP Broker caller | Caller-supplied `principal` | Forbidden (DEV-027 FAIL today) |

Authentication AS-IS: shared secret token. Invalid token 401. Omitted header currently allowed (SEC-010 FAIL).

Revocation AS-IS: change `PYRA_TOKEN` and restart. No session revocation list (sessions die with process).

Default token `dev-local-token` is a deployment hazard if bound off-loopback.

---

## 2. Authorization L0–L3

Evaluation order (AS-IS Broker.invoke):

1. Resolve tool; unknown → deny/fail.
2. Parse required level vs ctx.max_level.
3. If L2+: require valid `session_id` in `_sessions`; session.max_level; tool ∈ session.l2_tools or l3_tools; ctx.principal SHOULD match session (verify in tests/phase61).
4. If L3: consume approval bound to operation fields.
5. Execute handler; audit.

Spoofing principal without session_id SHALL NOT obtain L2/L3.

L3 tool grants at session create: only `engineering_os`.

Agent Runtime: even if task.max_level is L3, cap to L1.

`launch_application`: deny principals starting with `agent:`.

Denial: `ToolResult.status=denied`, audited.

### Permitted / prohibited (current catalog)

L0 read/discovery including USB/serial/probes, desktop_session_info, web_search.  
L1 workspace write, allowlisted commands, launch_application (non-agent).  
L2 west_build, serial_capture_passive — engineering session only.  
L3 program_firmware, erase_flash — engineering session + approval.

Prohibited: unrestricted `bash -c`; agent L2/L3; MCP L2/L3 without session (currently denies — keep until session+auth exist); self-minted approvals.

---

## 3. L3 approval binding

Every L3 approval SHALL bind:

| Field | AS-IS |
|---|---|
| token_id | yes |
| operation | program_firmware \| erase_flash |
| project_id | yes |
| board_id | yes |
| device_identity | yes (target/probe identity composite as provided) |
| artifact_sha256 | 64 hex |
| programmer | yes |
| memory_address | yes |
| erase_required | yes |
| expires_at | default TTL 900s |
| used | single-use |
| created_at | yes |
| authenticated approver | **missing** |
| task_id | in metadata optional, not always required |

Consume is under a lock and sets `used=True` atomically relative to the in-process store.

Replay: reused token denied. Restart: store empty — tokens vanish (cannot replay old tokens, but also cannot complete a waiting approval without remint). Concurrent consume: lock serializes.

Erase and program use separate mints. `erase_required=true` on program_firmware is rejected; erase first with its own approval.

program_firmware recomputes file hash and compares to artifact_sha256 before backend.

No live backend: fail closed `FileNotFoundError` programmer backend not configured. **Never fake success.**

---

## 4. Hardware resource management

AS-IS: discovery tools enumerate USB/serial/probes. Board identity evidence-based in Eng OS. Build lock per workspace key. **No** reservation expiry/renewal/ownership table.

TARGET: reservation SM in SM spec. Disconnect during program → FAILED.

---

## 5. Command execution

AS-IS:

- Allowlist `CommandSpec` exact argv prefixes; max_args.
- `shell=False`; `start_new_session=True`.
- Timeout → SIGTERM process group, grace 2s, SIGKILL.
- Output capped (`max_output_bytes`).
- cwd constrained by path jail `resolve_in_roots`.
- Env: process_exec passes provided env; target SHALL start from a minimal allowlisted env and strip secrets.

Cancellation: timeout path exists; explicit cancel API incomplete.

---

## 6. Secrets

AS-IS: `redaction.py` redacts keys/patterns in audit. Mark `config/api_keys.json` gitignored. No central secret manager.

TARGET:

- Secret store (file permissions 0600 or OS keyring).
- Inject into worker/job env by Broker, never into model prompts.
- Rotation: replace secret, revoke old, audit.
- Logs/prompts: redaction required; deny logging raw Authorization.

---

## 7. Sessions

Opaque `session_id` is the L2/L3 trust root (Phase 6.1). HTTP default client has no engineering session — L2/L3 deny on `/broker/v1/call` today. That is safer than granting, but DEV-027 still fails because principal/max_level are caller-controlled for L0/L1.

Sessions SHALL become durable (SEC-011) without making session_id guessable (keep 128-bit random).

---

## 8. Audit

SQLite `broker_audit.db` under work root. Fields: id, operation_id, created_at, status, principal, client, project_id, tool, level, args_json (redacted), result_json, error, approval_id, duration_ms.

Restart: audit DB survives. Sessions/approvals do not.

Retention: TBD (no numeric policy). SHALL NOT delete audit to hide L3.

---

## 9. Negative tests (minimum)

| ID | Case | Expected |
|---|---|---|
| NEG-01 | Agent max_level L3 request | Capped/denied |
| NEG-02 | L2 without session | denied |
| NEG-03 | Spoof principal engineering_os without session | denied |
| NEG-04 | L3 without approval_id | denied |
| NEG-05 | Reuse approval | denied |
| NEG-06 | Expired approval | denied |
| NEG-07 | Hash mismatch | denied |
| NEG-08 | Erase with program token | denied |
| NEG-09 | MCP L3 tools/call | denied |
| NEG-10 | agent: launch_application | denied |
| NEG-11 | Path escape jail | denied |
| NEG-12 | Non-allowlisted command | denied |
| NEG-13 | Omitted Authorization with token set | **401 required; currently FAIL** |
| NEG-14 | HTTP broker_call principal spoof | **deny required; currently FAIL** |
| NEG-15 | Cross-project artifact path | denied |
| NEG-16 | PASS without evidence | reject (target; partial) |

Existing suites cover many of NEG-01..12 (256 passed). NEG-13/14 are known FAILs.

---

## 10. MCP and integrations

MCP SHALL NOT become an internal bus. Side effects Broker-mediated. Unauthenticated MCP off-loopback forbidden. Discovery ≠ authorization.

n8n/Telegram/GWS, when added, SHALL NOT call host tools except via Master→Broker.

---

## 11. Security verification status

| Control | Impl | Ver |
|---|---|---|
| L0–L3 + session + approval | IMPLEMENTED | PASS for consume/deny tests |
| Runtime L1 cap | IMPLEMENTED | PASS |
| Fail-closed flash | IMPLEMENTED | PASS (deny/fail, not HV) |
| HTTP auth fail-closed | NOT MET | FAIL |
| HTTP Broker principal binding | NOT MET | FAIL |
| Durable approvals | PLANNED | NOT_VERIFIED |
| Physical flash auth path | fail-closed | HW NOT_VALIDATED |
