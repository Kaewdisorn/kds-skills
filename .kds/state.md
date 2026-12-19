# kds-skills — state

> This repo's own state (`docs/plan.md` D11) · read first in every session · public file: no private data (D13)

## In progress

- P1 Compatibility: Claude Code and `agy` work from a local path and from GitHub (`docs/compat.md`)

## Next

- [mid] P1 Compatibility, rest: Codex · subagents and long runs per tool · see `docs/compat.md`
- [mid] P2 Design: `docs/design.md`
- [mid] P3 CI and guards: `claude plugin validate .` plus lint (`--strict` on `plugin/`)

## Waiting on the user

- Install Codex on the work machine before P1
- Push to GitHub: only on the user's OK, each time (D14)

## Status

- Plugin `kds` 0.0.2 on GitHub (`main`, `plugin/` layout, D18) · GitHub install and update work in Claude Code; GitHub URL install works in `agy` (`docs/compat.md`) · `/kds:kds-help` works in Claude Code and `agy`, local and GitHub installs (`docs/compat.md`)
- This machine: Claude Code uses the local install (`plugin/` in place); `agy` has a GitHub copy (0.0.2)
- `claude plugin validate .` (marketplace) and `claude plugin validate plugin --strict` pass
- Tools on the first machine: Claude Code 2.1.346, `agy` 1.5.30, Codex not installed

## Log

- `log/2026-12-19.md` — research and decisions that led to the plan
- `log/2026-12-20.md` — pstack and mattpocock/skills read (not every skill in full) · plan revised · P0 · P1 Claude Code and `agy` · review by `agy` (Gemini Neon High)
