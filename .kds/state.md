# kds-skills — state

> This repo's own state (`docs/plan.md` D11) · read first in every session · public file: no private data (D13)

## In progress

- (none)

## Next

- [mid] P3 CI and guards: `claude plugin validate .` plus lint (`--strict` on `plugin/`), D13 scan, optional `guards/` hooks (`docs/design.md` §10)
- [hard] P4 Core: `kds-setup`, `kds-mode` (`lead.md`), `plugin/references/setup-repo.md`, `plugin/adapters/`
- [mid] P1 Compatibility (rest): Codex once installed · write-mode, worktree/background and long autonomous runs (`docs/compat.md`)

## Waiting on the user

- Install Codex on the work machine before P1 (Codex)

## Status

- Plugin `kds` 0.0.2 on GitHub (`main`, `plugin/` layout, D18) · GitHub install and update work in Claude Code; GitHub URL install works in `agy` (`docs/compat.md`) · `/kds:kds-help` works in Claude Code and `agy`, local and GitHub installs (`docs/compat.md`)
- This machine: Claude Code uses the local install (`plugin/` in place); `agy` has a GitHub copy (0.0.2)
- `claude plugin validate .` (marketplace) and `claude plugin validate plugin --strict` pass
- Tools on the first machine: Claude Code 2.1.346, `agy` 1.6.1, Codex not installed

## Log

- `log/2026-12-19.md` — research and decisions that led to the plan
- `log/2026-12-20.md` — pstack and mattpocock/skills read (not every skill in full) · plan revised · P0 · P1 Claude Code and `agy` (install, update, headless subagents, resume, timeout) · review by `agy` (Gemini Neon High) · moved to `plugin/` (D18) and 0.0.2 on GitHub · docs cleanup · P2 `docs/design.md` approved
