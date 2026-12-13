# Ticket 022: Reduce _watch_files cyclomatic complexity

- **ID**: ticket-022
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-13

## Goal and scope

Reduce `_watch_files` cyclomatic complexity in `doql/cli/build.py` from 15 to at most 14 (and CI limit 15) by extracting `_watch_with_watchfiles`, `_make_watchdog_handler`, `_watch_with_watchdog`, `_poll_paths_once`, and `_watch_with_polling` without changing behavior (tracks Planfile `DOQL-012`).

## Acceptance criteria

- [x] AC-01: `_watch_files` CC probe passes at max 14.
- [x] AC-02: `tests/test_watch_files.py`, `tests/integration/test_build_from_device.py`, and `mypy doql` pass without regression.

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.
