# Ticket 017: Reduce _validate_digital_twins cyclomatic complexity

- **ID**: ticket-017
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-13

## Goal and scope

Reduce `_validate_digital_twins` cyclomatic complexity in `doql/parsers/validators.py` from 21 to at most 15 by extracting cohesive helpers without changing validation errors, warnings or returned results (tracks `DOQL-011`).

## Acceptance criteria

- [x] AC-01: `_validate_digital_twins` CC probe passes at max 15.
- [x] AC-02: `tests/test_digital_twin.py`, `tests/test_parser.py`, `tests/test_css_parser.py`, and `tests/test_workflows.py` pass without regression.

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.
