# PYRA — Deployment and Operations Specification

| Field | Value |
|---|---|
| Document ID | PYRA-OPS |
| Version | 1.0 |
| Date | 2026-12-13 |
| Controller observed | Raspberry Pi 5 Model B Rev 1.0, aarch64, 4 cores, 7.9 GiB RAM |

Workers are **not implemented**. ACR-004 is awaiting approval. This document specifies required operations for the current controller and the target worker plane without treating workers as deployed.

---

## 1. Controller role

SHALL host: Master, Dot (in-process), Project OS, Device Broker control plane, Agent Runtime, ModelGateway, Engineering OS.

SHOULD NOT be assumed to host: KiCad GUI, heavy Docling, large parallel builds.

AS-IS start: `scripts/pyra-master.sh {start|stop|status}`; process `python -m master` from `agent-os`. Bind default loopback `:8765`.

Work root default `~/PyraWork`. Broker audit: `<work_root>/broker_audit.db`. Project DB under work root (Project OS).

---

## 2. Configuration

| Variable | Default | Notes |
|---|---|---|
| PYRA_HOST | 127.0.0.1 | Do not bind WAN without Gateway/auth |
| PYRA_PORT | 8765 | |
| PYRA_TOKEN | dev-local-token | Change for any non-dev use |
| OLLAMA_HOST | http://127.0.0.1:11434 | Daemon may be down |
| OLLAMA_MODEL | qwen2.5:3b | |
| PYRA_WORK_ROOT | ~/PyraWork | |
| PYRA_TIMEOUT_S | 45 | |
| PYRA_GATEWAY_* | 45 / 1 / 0.25 / 256 | timeout, retries, backoff, num_predict |

Example file: `configuration/master.env.example`.

---

## 3. Worker plane (TARGET — ACR-004)

| Topic | Requirement |
|---|---|
| Registration | Authenticated worker_id + identity; reject unknown |
| Capabilities | OS, arch, toolchains, resources, devices |
| Heartbeat | Periodic; miss → UNHEALTHY |
| Scheduling | Match toolchain/hardware; no worker self-schedule of L3 |
| Queue | Persistent job records in Project OS / Broker |
| Concurrency | Per-worker limit TBD after benchmark |
| CPU/RAM/disk | cgroup or equivalent limits TBD-PERF |
| Timeout | Job timeout_s required |
| Workspace | Isolated directory per project/job |
| Artifacts | Transfer + sha256 verify |
| Network fail | Job BLOCKED/FAILED; retry policy explicit; no fake success |
| Revocation | REVOKED cannot take jobs |
| Compatibility | Record worker software versions on job |
| Device reservation | Exclusive lock; expiry |
| Updates | Drain then update |

SSH MAY be a transport adapter. SSH alone is not the worker architecture.

Unavailable worker during a task: Master marks task BLOCKED; evidence retains partial logs if any.

---

## 4. Resource and performance TBDs

No numeric SLOs adopted.

| ID | Metric | Procedure | Threshold |
|---|---|---|---|
| TBD-PERF-01 | API p95 | TC-PERF-001 | unset |
| TBD-PERF-02 | Concurrent agents | load test | unset |
| TBD-PERF-03 | Always-on RSS | OV-6 measure Master+Broker+Ollama | unset |
| TBD-PERF-04 | Disk growth | retention policy | unset |

Controller vs worker limits SHALL be specified separately after measurement.

---

## 5. Monitoring and logs

AS-IS: uvicorn/Master logging; Broker audit SQLite; healthz includes ollama up/down.

TARGET: structured logs; secret redaction; audit retention TBD; no secret values in logs.

OTEL remains Baseline ADOPT INCREMENTALLY — not required to claim current ops readiness.

---

## 6. Backup and restore

AS-IS: no documented backup job found in repo scripts for Project OS + audit DB.

TARGET:

- Backup `PYRA_WORK_ROOT` (SQLite + artifacts + audit) with consistency (WAL checkpoint).
- Restore test on a spare directory.
- RPO/RTO TBD after ops decision.

---

## 7. Recovery

| Event | Behavior |
|---|---|
| Master restart | SQLite/artifacts survive; reload workflow_state; Broker sessions/approvals currently lost |
| Ollama down | healthz ollama=down; model features degrade |
| Broker crash | audit file remains; memory trust state lost |
| Disk full | writes fail; SHALL NOT mark PASS |

---

## 8. Availability

Single-controller personal/lab deployment. No HA claimed. Availability target TBD.

---

## 9. Security operations

- Keep loopback until ACR-002/auth harden.
- Rotate PYRA_TOKEN; never commit secrets.
- Do not expose `/broker/v1/*` on WAN.
- Lab flash only with human L3 approval and authorized procedure.

---

## 10. Maintenance

Toolchain versions SHALL be recorded per build job. Controller `openocd` presence does not imply a validated programming backend (flash still fail-closed without injected runner).
