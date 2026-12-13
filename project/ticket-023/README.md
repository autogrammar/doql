# Ticket 023: Reduce nlp2doql and uri2doql cli main complexity

- **ID**: ticket-023
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-13

## Goal and scope

Reduce `main` cyclomatic complexity in `packages/nlp2doql/src/nlp2doql/cli.py` (32 → ≤15) and `packages/uri2doql/src/uri2doql/cli.py` (21 → ≤15) by extracting `_build_parser()` and per-subcommand handlers dispatched via `_HANDLERS` (tracks Planfile `DOQL-016`).

## Acceptance criteria

- [x] AC-01: Complexity probes pass at `--max 15` for both `main` functions and extracted handlers.
- [x] AC-02: `packages/nlp2doql/tests`, `packages/uri2doql/tests`, `tests/test_tooling_packages.py`, and `ruff check` pass without regression.

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.
