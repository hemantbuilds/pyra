# PYRA — Architecture Decision Register and ACRs

| Field | Value |
|---|---|
| Document ID | PYRA-ADR |
| Version | 2.0 |
| Date | 2026-12-13 |
| Baseline | v1.0 frozen |
| Approval rule | No ADR/ACR is **Approved** unless an explicit approval record exists. None found. |

---

## ADR-001 — Retain Hybrid ownership

| Field | Content |
|---|---|
| Status | **Selected for specification; not a new Baseline change** |
| Context | Target product expands surfaces |
| Problem | Risk of second brain / Broker bypass |
| Options | Retain Baseline ownership; replace Master with LangGraph/n8n; OpenClaw/cFS |
| Criteria | Security invariants, existing tests, Baseline |
| Selected | Retain Master / Project OS / Runtime / Broker / Eng OS / ModelGateway |
| Consequences | New planes need ACRs |
| Security | Preserves Broker boundary |
| Requirements | PLT, MAS, DEV, MOD |
| ACR | None (retain) |

## ADR-006 — Project OS graph before LangGraph

Selected: extend Project OS persistence. LangGraph remains CONDITIONAL. OV-4 not run. Status: selected direction, PoC not executed.

## ADR-007 — MCP external-only

Selected: BrokerClient internal; official SDK Evaluate for external path. Status: **POC_REQUIRED** (OV-1). Custom MCP remains.

## ADR-008 — n8n SUL posture

Selected: org-built workflows only under Community SUL. Status: selected policy; n8n not deployed.

## ADR-009 — Native KiCad first

Selected: KiCad+kicad-cli+ngspice before CopperPilot. Status: selected; not implemented; tools absent on controller PATH.

## ADR-010 — Agents remain L1

Selected: Runtime cap L1; Eng OS mediates L2/L3. Status: implemented cap; HTTP agents/run still accepts caller max_level then caps.

## ADR-011 — Baseline doc errata

Selected: update stale §11.1/OV narrative without changing invariants. Status: **not applied** (this exercise does not edit Baseline).

## ADR-012 — LiteLLM conditional

Selected: keep Gateway-owned providers until OV-3. Status: LiteLLM not adopted.

---

## Unresolved / Evaluate

| ID | Topic | Status |
|---|---|---|
| OD-FE-01 | Web UI stack | Unresolved |
| OD-ID-01 | Identity | Unresolved; blocks ACR-002 |
| OD-WF-01 | LangGraph trigger | Unresolved |
| OD-VEC-01 | Qdrant vs pgvector | Unresolved |
| OD-HW-01 | CopperPilot timing | Postpone after native KiCad |
| OD-CUR-01 | Cursor metering | Unresolved |
| OD-WA-01 | WhatsApp | Later |
| OD-N8N-01 | n8n host | Secondary recommended |
| OD-DESK-01 | GUI automation | Worker/X11 recommended |

---

## Architecture Change Requests (awaiting approval)

### ACR-001 — Multi-frontend product identity

| Field | Content |
|---|---|
| Status | **Awaiting approval** |
| Baseline affected | §11.1 / §11.2 principle 1: Mark-LIII retained as the user interface |
| Proposed change | Mark becomes one replaceable frontend; Master/Project OS are product core |
| Alternatives | Keep Mark-only; rewrite UX inside Mark |
| Security | Requires real AuthN for non-Mark clients; Pages must hold no secrets |
| Consequences | FE contracts; Dot remains Mark adapter |
| Requirements | FE-*, PLT-001/002, NET-* |
| Implementation | **SHALL NOT** treat as approved Baseline |

### ACR-002 — API Gateway and Notification Hub

| Field | Content |
|---|---|
| Status | **Awaiting approval** |
| Baseline affected | Deployment boundary; Master currently is the HTTP edge |
| Proposed change | Edge AuthN/notification plane in front of Master; Master remains orchestrator |
| Alternatives | Harden Master in place only |
| Security | Needed before WAN exposure; must not become a second brain |
| Requirements | NET-*, SEC-010 |
| Note | SEC-010 fail-closed token check can proceed **without** a new gateway |

### ACR-003 — Knowledge OS subsystem

| Field | Content |
|---|---|
| Status | **Awaiting approval** |
| Baseline affected | Frozen component list; Baseline deferred Docling/Qdrant |
| Proposed change | New Knowledge OS: ingest/index/retrieve/cite; Project OS remains SoT |
| Alternatives | RAG inside Project OS; external SaaS only |
| Security | Project ACL; no execution privilege; licensed standards only |
| Requirements | RAG-* |
| Tech | Docling DEFER in Baseline → needs ACR to adopt as Core |

### ACR-004 — Distributed worker plane

| Field | Content |
|---|---|
| Status | **Awaiting approval** |
| Baseline affected | Deployment architecture; Broker currently local |
| Proposed change | Authenticated workers as execution capacity under Broker policy; SSH is an adapter, not the architecture |
| Alternatives | All work on Pi; ad-hoc SSH scripts |
| Security | Worker identity, jail, same L0–L3, no worker orchestration authority |
| Requirements | DST-*, DEV-016..026 |
| Failure | Worker loss → BLOCKED, not success |

### ACR-005 — Engineering workflow ownership (optional)

| Field | Content |
|---|---|
| Status | **Awaiting decision** |
| Issue | CONFLICT-OWN-01 Phase 7 machine in Master |
| Options | (a) Move to Eng OS without ACR if contracts preserved (b) ACR to assign Master as workflow owner |
| Recommendation | (a) restore Baseline ownership; no silent Master ownership |

---

## Approval log

| Record | Date | Approver | Scope |
|---|---|---|---|
| — | — | — | **No approved ACRs on file** |
