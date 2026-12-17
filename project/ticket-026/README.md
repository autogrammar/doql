# Ticket 026: Import the query handlers used by dsl2doql token dispatch

- **ID**: ticket-026
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: PUBLICATION
- **Created**: 2026-12-17

## Goal and scope

`dsl2doql.handlers.command.handle_from_tokens()`, which `bus.py` uses,
dispatched QUERY, VALIDATE and RESOLVE to `handle_query`, `handle_validate`
and `handle_resolve`. Those functions are defined in `handlers/query.py` but
were never imported. Its `except Exception` turned the resulting `NameError`
into `DslResult(ok=False, error="name 'handle_query' is not defined")`, so
these three verbs always failed through the token path (ruff F821). This
change adds the module-level import; `query.py` does not import `command.py`,
so there is no cycle.

## Acceptance criteria

- [x] AC-01: The token dispatch reaches the three query handlers.

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.

## Verification

There are 4 new tests in `packages/dsl2doql/tests/test_token_dispatch.py`.
All 4 fail on the previous code and pass with the fix. The existing dsl2doql
suite passes: 24 tests. ruff F821 is clean for `command.py`.
