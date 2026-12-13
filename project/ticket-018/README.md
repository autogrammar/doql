# Ticket 018: Refresh VALLM validation report for DOQL-008

- **ID**: ticket-018
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-13

## Goal and scope

Regenerate `project/validation.toon.yaml` after the DOQL-008 findings were verified
stale. The current report has 0 errors; remaining warnings are mostly missing
tree-sitter grammar in the offline environment.

## Acceptance criteria

- [ ] AC-01: regenerated report has 0 errors.
- [ ] AC-02: DOQL-008 can be closed as stale/resolved.
