# Ticket 015: Reduce _safe_value cyclomatic complexity

- **ID**: ticket-015
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-13

## Goal and scope

Reduce `_safe_value` CC from 16 to at most 15 without changing serialization,
fallbacks or exception handling.

## Acceptance criteria

- [ ] AC-01: CC probe passes at max 15.
- [ ] AC-02: `tests/test_digital_twin.py` remains green.
