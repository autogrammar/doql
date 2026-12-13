# Ticket 024: Split dsl2doql grammar parse_line into verb parsers

- **ID**: ticket-024
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-13

## Goal and scope

Split `parse_line` in `packages/dsl2doql/src/dsl2doql/grammar.py` (CC 39 → ≤5) into small cohesive per-verb parser helpers dispatched via `_VERB_PARSERS` while keeping behavior identical (tracks Planfile `DOQL-005`).

## Acceptance criteria

- [x] AC-01: `parse_line` and extracted helpers have CC ≤ 10 (`parse_line` CC probe passes at `--max 15`).
- [x] AC-02: `packages/dsl2doql/tests/` and `ruff check` pass without regression.

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.
