# kds-skills — state

> This repo's own state (`docs/plan.md` D11) · read first in every session · public file: no private data (D13)

## In progress

- P4 Core: Chunks A & B done (`adapters/`, `references/`, `kds-setup`, `kds-mode` + `lead.md`, `kds-help`, manifests, READMEs) · next: Chunk C (tests, `agy` copy check, Neon High review, bump `0.1.0`)

## Next

- [hard] P4 Core (Chunk C): test on a fresh repo (Claude Code + `agy`), verify `agy` copies `adapters/` and `references/`, Tier 1 review, `chore(release): 0.1.0`
- [mid] P1 Compatibility (rest): Codex once installed · write-mode, worktree/background, `--effort` and long autonomous runs (`docs/compat.md`)

## Waiting on the user

- Install Codex on the work machine before P1 (Codex)

## Status

- Plugin `kds` 0.0.2 on GitHub (`main`, `plugin/` layout, D18) · GitHub install and update work in Claude Code; GitHub URL install works in `agy` (`docs/compat.md`) · `/kds:kds-help` works in Claude Code and `agy`, local and GitHub installs (`docs/compat.md`)
- This machine: Claude Code uses the local install (`plugin/` in place); `agy` has a GitHub copy (0.0.2); `guards/hooks` enabled on this clone (`pre-commit`, `commit-msg`, `pre-push` verified `live`)
- `claude plugin validate .` (marketplace), `claude plugin validate plugin --strict`, and `guards/check.py --all` pass · GitHub Actions CI green on `main` (run `50528289858`: `checks` 8s, `validate` 14s, `live`)
- Tools on the first machine: Claude Code 2.1.346, `agy` 1.6.1, Codex not installed

## Log

- `log/2026-12-19.md` — research and decisions that led to the plan
- `log/2026-12-20.md` — plan revised · P0 · P1 Claude Code and `agy` · D18 `plugin/` (0.0.2) · P2 `docs/design.md` approved · P3 CI and guards (green on `main`, hooks `live`) · P4 Chunks A & B done
