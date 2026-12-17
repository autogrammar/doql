# Ticket 027: Vite generator crashes: local slug shadows the slug() helper

- **ID**: ticket-027
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: PUBLICATION
- **Created**: 2026-12-17

## Goal and scope

`_gen_vite_config()` and `_gen_index_html()` in `doql/generators/vite_gen.py`
both began with `slug = slug(spec.app_name)`. The assignment makes `slug` a
local name, so the call raises `UnboundLocalError` (ruff F823). As a result,
`doql build` stopped whenever the spec has a Vite interface. The value was
never used, so this change removes both lines.

## Acceptance criteria

- [x] AC-01: `vite_gen.generate()` writes vite.config.ts, tsconfig.json and index.html.

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.

## Verification

There is 1 new test in `tests/test_vite_generator.py`. It fails on the
previous code with `UnboundLocalError` and passes with the fix. The
generator suites (`test_generators.py`, `test_web_generator.py`) pass: 18
tests.
