# Ticket 020: Reduce resolve_prompt_to_doql_uri cyclomatic complexity

- **ID**: ticket-020
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-13

## Goal and scope

Reduce `resolve_prompt_to_doql_uri` cyclomatic complexity in `packages/uri2doql/src/uri2doql/resolve.py` from 19 to at most 15 by extracting hint tables and cohesive helpers (`_block_uri`, `_resolve_entity_hits`, `_dedupe_by_confidence`) without changing URI resolution behavior (tracks Planfile `DOQL-019`).

## Acceptance criteria

- [x] AC-01: `resolve_prompt_to_doql_uri` CC probe passes at max 15.
- [x] AC-02: `packages/uri2doql/tests/`, `packages/nlp2doql/tests/`, and `tests/test_tooling_packages.py` pass without regression.

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.
