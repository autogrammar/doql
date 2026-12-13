# Ticket 014: Reduce cmd_workflows cyclomatic complexity

- **ID**: ticket-014
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-13

## Goal and scope

Reduce `cmd_workflows` CC from 15 to at most 14 without changing output,
JSON shape, exit codes or messages.

## Acceptance criteria

- [ ] AC-01: CC probe passes at max 14.
- [ ] AC-02: `tests/test_workflows.py` remains green.
