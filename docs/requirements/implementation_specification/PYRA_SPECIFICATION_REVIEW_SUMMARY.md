# PYRA — Specification Review Summary

| Field | Value |
|---|---|
| Document ID | PYRA-REV |
| Version | 2.0 |
| Date | 2026-12-13 |
| Package | `docs/requirements/implementation_specification/` |
| Overall readiness | **Ready for detailed design** of the current core; **ready for implementation planning** of the target product. **Not** ready for controlled implementation of the full target, integration testing of unimplemented planes, hardware validation, or production. |

---

## 1. What was reviewed

- Drive Product Definition v3.0 archive (DOCX). Named PDF `ARCHIVE_…v3.0.docx.pdf` **not found**.
- Drive `SUPERSEDED_PYRA_v4.0_46p`. Named PDF **not found**. Explicitly superseded.
- Later Drive v4.0 50-page Doc — proposed, not approved.
- Architecture Baseline v1.0.
- Existing RTM (248 rows) — inspected; rebuilt to 257 rows with split statuses.
- Local condensed v3.0 MD — incomplete vs Drive.
- Phase/ops reports; stale IMPLEMENTATION_STATUS.md noted as unreliable.
- Source: `agent-os/**`, tests, config, start script. No CI.

## 2. What was verified against source code

Confirmed in code: Master routes; auth omit-header gap; Broker sessions/approvals in-memory; L3 engineering_os-only grants; flash fail-closed; Runtime L1 cap; Project/task state enums; Phase 7 stages in Master; custom MCP without session; engineering artifacts as JSON files; process-group execution; audit SQLite.

Executed: full pytest **256 passed in 19.36s** (2026-12-13). Did not flash hardware. Did not start Ollama (daemon down). west/kicad-cli/ngspice absent.

## 3. What was researched

KiCad CLI official docs (ERC/DRC JSON, exit 0/5). MCP Python SDK official docs/repo (Python >=3.11; pin caution). Host inventory. Prior n8n SUL and ISO catalog findings retained with dates.

## 4. Documents created/updated

| File | Role |
|---|---|
| PYRA_IMPLEMENTATION_LEVEL_SYSTEM_REQUIREMENTS.md | SRS v5.0 |
| PYRA_REQUIREMENTS_TRACEABILITY.csv | RTM 257 |
| PYRA_INTERFACE_CONTROL_DOCUMENT.md | ICD |
| PYRA_STATE_MACHINE_SPECIFICATION.md | State machines |
| PYRA_SECURITY_AUTHORIZATION_SPECIFICATION.md | Security |
| PYRA_VERIFICATION_VALIDATION_PLAN.md | V&V plan |
| PYRA_TEST_SPECIFICATION.md | Tests |
| PYRA_CURRENT_TARGET_GAP_ANALYSIS.md | Gaps |
| PYRA_ARCHITECTURE_DECISION_REGISTER.md | ADR + ACR awaiting |
| PYRA_TECHNICAL_RESEARCH_REGISTER.md | Research |
| PYRA_DEPLOYMENT_OPERATIONS_SPECIFICATION.md | Ops |
| PYRA_SPECIFICATION_REVIEW_SUMMARY.md | This report |

Prior 2026-12-06 RTM/SRS copies preserved under `_archive_2026-12-06/`. Product Definition originals not overwritten. Baseline not edited.

## 5. Critical gaps closed (specification, not product)

- Document hierarchy and missing-PDF report.
- Split status model; PASS withheld except named deny-path/integrity tests.
- AS-IS ICD from actual Pydantic/SQLite/HTTP.
- Distinct state machines vs product lifecycle.
- Security FAILs recorded (SEC-010, DEV-027).
- ACRs marked awaiting approval.
- TBDs for performance instead of invented limits.
- CONFLICT-OWN-01 and state conflicts exposed.

## 6. Decisions still open

ACR-001..004 awaiting approval. ACR-005 / CONFLICT-OWN-01. OD-FE-01, OD-ID-01, OD-WF-01, OD-VEC-01, OD-CUR-01, OD-N8N-01, OD-DESK-01. OV-1, OV-3, OV-4, OV-6. TBD-PERF-*.

## 7–8. Subsystem readiness

| Subsystem | Classification | Why not higher |
|---|---|---|
| Master | SOFTWARE VERIFIED (control-plane subset) | Auth FAIL; untyped broker/agent HTTP; workflow ownership conflict |
| Project OS | SOFTWARE VERIFIED (CRUD/artifacts subset) | Task states ≠ product SM; artifact revision weak |
| Agent Runtime | SOFTWARE VERIFIED (L1 + contracts) | Output schema extras; no L2 mediation API |
| Specialists | IMPLEMENTED, NOT VERIFIED as engineering authority | Often deterministic; AI path depends on Ollama |
| ModelGateway | IMPLEMENTED, NOT VERIFIED live this audit | Ollama daemon down; cloud incomplete |
| Engineering OS | SOFTWARE VERIFIED (discovery/L2 software tests) | Live west BLOCKED; flash HV not done |
| Device Broker | SOFTWARE VERIFIED (policy/deny/approval consume) | Catalog incomplete; memory store; HTTP identity gap |
| Knowledge OS | NOT SPECIFIED in code; PARTIALLY SPECIFIED here | ACR-003 unapproved; not implemented |
| Integration/MCP | PARTIALLY SPECIFIED / custom MCP IMPLEMENTED subset | OV-1; no MCP auth |
| Automation OS | NOT SPECIFIED in code; PARTIALLY SPECIFIED here | Not implemented |
| Coding adapter | NOT SPECIFIED in code | Not implemented |
| Frontends | IMPLEMENTED Mark plugin only | Multi-FE not built; ACR-001 |
| Workers | NOT SPECIFIED in code | ACR-004 |
| Qualification | PARTIALLY SPECIFIED | No gates in code |

No subsystem is HARDWARE VALIDATED or PRODUCTION VALIDATED.

## 9. Recommended sequence

See gap analysis §4. First close security FAILs and durable Broker store. Then ACR decisions. Then workers/KiCad if approved. HV last and only when authorized.

## 10. Evidence for readiness

- Baseline freeze + ACR policy.
- Code inspection paths cited in SRS/ICD/SEC.
- EV-PYTEST-20261213.
- Host inventory 2026-12-13.
- Unapproved ACRs and two FAIL requirements prevent “implementation ready” for the platform as a whole.

**Next level blocked by:** unapproved ACRs; SEC-010/DEV-027 FAIL; durable session/approval gap; missing CI; no HV; unimplemented target planes; unresolved ownership/state conflicts.
