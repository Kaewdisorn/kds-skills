# kds-skills — state

> This repo's own state (`docs/plan.md` D11) · read first in every session · public file: no private data (D13)

## In progress

- P1 Compatibility: Claude Code and `agy` work from a local path and from GitHub (`docs/compat.md`)

## Next

- [mid] P1 Compatibility, rest: Codex · subagents and long runs per tool · see `docs/compat.md`
- [mid] P2 Design: `docs/design.md`
- [mid] P3 CI and guards: `claude plugin validate .` plus lint (not `--strict` until the root `CLAUDE.md` warning and what an install ships are settled, `docs/plan.md` §7)

## Waiting on the user

- Install Codex on the work machine before P1
- Push to GitHub: only on the user's OK, each time (D14)

## Status

- Plugin `kds` 0.0.1 on GitHub (`main`) · 0.0.2 committed locally, not pushed · `/kds:kds-help` works in Claude Code and `agy`, local and GitHub installs (`docs/compat.md`)
- This machine: Claude Code uses the local install (repo in place); `agy` has a GitHub copy
- `claude plugin validate .` passes with 2 warnings (root `CLAUDE.md`, no icon); `--strict` fails on them
- Tools on the first machine: Claude Code 2.1.346, `agy` 1.5.30, Codex not installed

## Log

- `log/2026-12-19.md` — research and decisions that led to the plan
- `log/2026-12-20.md` — pstack and mattpocock/skills read (not every skill in full) · plan revised · P0 · P1 Claude Code and `agy` · review by `agy` (Gemini Neon High)
