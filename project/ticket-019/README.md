# Ticket 019: Reduce materialize_uri cyclomatic complexity

- **ID**: ticket-019
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-13

## Goal and scope

Reduce `materialize_uri` cyclomatic complexity in `packages/uri2doql/src/uri2doql/materialize.py` from 21 to at most 15 by extracting source-specific helpers (`_materialize_file`, `_materialize_generate`, `_materialize_block`) without changing materialization behavior (tracks Planfile `DOQL-017`).

## Acceptance criteria

- [x] AC-01: `materialize_uri` CC probe passes at max 15.
- [x] AC-02: `packages/uri2doql/tests/`, `packages/nlp2doql/tests/`, and `tests/test_tooling_packages.py` pass without regression.

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.
