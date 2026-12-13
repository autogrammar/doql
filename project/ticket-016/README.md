# Ticket 016: Reduce _extract_data cyclomatic complexity

- **ID**: ticket-016
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-13

## Goal and scope

Reduce `_extract_data` CC from 30 to at most 15 without changing returned blocks,
query errors or public `query_uri` behaviour.

## Acceptance criteria

- [ ] AC-01: CC probe passes at max 15.
- [ ] AC-02: `packages/uri2doql/tests/test_query.py` remains green.
