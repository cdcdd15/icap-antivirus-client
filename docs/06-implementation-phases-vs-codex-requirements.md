# ICAP Antivirus Client — Implementation Phases vs Codex Requirements

**P1–P8 define the implementation phases**, whereas **R1–R8 define the requirements and deliverables for Codex**.

## P1–P8 — Implementation roadmap

They determine **what is implemented and in which sequence**.

## R1–R8 — Codex requirements

They determine **what Codex must produce and which deliverables to prioritize**.

| Phases (P) | Requirements (R) |
|---|---|
| P1 — Project baseline | R1 — Maven project and roadmap |
| P2 — ICAP protocol | R2 — Implementation and tests |
| P3 — TCP client and mock server | R3 — Standalone mock server |
| P4 — Responses and exceptions | R4 — Certificate scripts |
| P5 — TLS | R5 — Essential documentation |
| P6 — Integration tests | R6 — Reproduction instructions |
| P7 — Enterprise readiness | R7 — Optional Docker infrastructure |
| P8 — Docker integration | R8 — AGENTS.md directives |

The rows do not represent direct mappings.

For example, R2 applies throughout P1–P8, while R3 applies primarily to P3–P6. R8 governs the entire implementation process.

**Organizational distinction:**

- **Roadmap:** two parts, eight sequential phases.
- **Codex requirements:** three priority groups, eight cross-cutting deliverables.

P describes execution order; R describes expected outputs and implementation obligations.
