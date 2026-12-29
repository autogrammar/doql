# Ticket 028: Check DOQL documentation drift without overwriting managed README projections (PLF-26116)

- **ID**: ticket-028
- **Owner**: agent:codex (implementation)
- **Status**: IN_PROGRESS
- **Workflow state**: VALIDATION
- **Created**: 2026-12-29

## Goal and scope

PLF-26116, SESSION_EXECUTION_AUTHORIZATION for local documentation work.
Preserve existing DOQL documentation bytes. Give the DOQL producer a read-only
check and prevent a Markdown export from replacing an owned README. Keep the
native parser and the separate Wellmanifest Registry projection. Local review only.

## Acceptance criteria

- [x] AC-01: Existing output is reproducible and unchanged files keep their timestamps.
- [x] AC-02: docs --check fails on missing, unsafe, partial or drifted input/output without writes or update checks.
- [x] AC-03: Managed README files survive CLI and library Markdown export attempts.
- [x] AC-04: Regression tests and existing exporter tests pass.

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.
