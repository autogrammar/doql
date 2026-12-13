# Ticket 021: Reduce apply_nl cyclomatic complexity

- **ID**: ticket-021
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-13

## Goal and scope

Reduce `apply_nl` cyclomatic complexity in `packages/nlp2doql/src/nlp2doql/apply.py` from 16 to at most 15 by extracting action handlers (`_apply_validate`, `_apply_generate`, `_apply_patch`, `_apply_materialize`, `_apply_query`) without changing behavior (tracks Planfile `DOQL-013`).

## Acceptance criteria

- [x] AC-01: `apply_nl` CC probe passes at max 15.
- [x] AC-02: `packages/nlp2doql/tests/`, `packages/uri2doql/tests/`, and `tests/test_tooling_packages.py` pass without regression.

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.
