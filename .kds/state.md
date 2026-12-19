# kds-skills — state

> This repo's own state (`docs/plan.md` D11) · read first in every session · public file: no private data (D13)

## In progress

- P1 Compatibility: Claude Code and `agy` work from a local path and from GitHub (`docs/compat.md`)

## Next

- [mid] P1 Compatibility, rest: Codex · subagents and long runs per tool · see `docs/compat.md`
- [mid] P2 Design: `docs/design.md`
- [mid] P3 CI: `claude plugin validate .` (not `--strict` until the root `CLAUDE.md` warning is settled) plus lint

## Waiting on the user

- Install Codex on the work machine before P1
- Push to GitHub: only on the user's OK, each time (D14)

## Status

- 2026-12-20: pushed `main` to GitHub (user's OK) · GitHub install works in Claude Code and `agy` · Claude Code set back to the local install for development
- 2026-12-20: P1 part: `/kds:kds-help` works in Claude Code and `agy` (local install) · plugin installed on this machine in both tools
- 2026-12-20: P0 done · `claude plugin validate .` passes with 2 warnings (root `CLAUDE.md` not loaded as plugin context, no icon) · `--strict` fails on those · not installed yet
- 2026-12-20: plan revised: three user-invoked skills `kds-mode` / `kds-setup` / `kds-help`, everything else playbooks (D10) · engineering playbooks in scope (D15) · autonomy and stop list (D16) · first commit (local, not pushed)
- Tools seen on the first machine: Claude Code 2.1.346, `agy` 1.5.30, Codex not installed

## Log

- `log/2026-12-19.md` — research and decisions that led to the plan
- `log/2026-12-20.md` — pstack and mattpocock/skills read in full; plan revised
