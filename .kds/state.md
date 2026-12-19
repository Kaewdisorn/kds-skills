# kds-skills — state

> This repo's own state (`docs/plan.md` D11) · read first in every session · public file: no private data (D13)

## In progress

- (none)

## Next

- [mid] P4 closeout: push `0.1.0` (on user OK), reinstall GitHub copy if desired, run one interactive write+close session on a fresh repo (Claude Code + `agy`)
- [mid] P1 Compatibility (rest): Codex once installed · write-mode, worktree/background, `--effort` and long autonomous runs (`docs/compat.md`)
- [hard] P5 Hand-off: `worker.md`, `playbooks/{reviewer,handoff,retro}.md`, branch per task, autonomous run (D16)

## Waiting on the user

- Push P4 (`0.1.0`) to GitHub when ready (D14)
- Install Codex on the work machine before P1 (Codex)

## Status

- Plugin `kds` `0.1.0` locally (GitHub still `0.0.2` until pushed) · `plugin/` layout (D18) with `kds-help`, `kds-setup`, `kds-mode` (`lead` playbook), `adapters/`, `references/`
- This machine: Claude Code uses the local install (`plugin/` in place); `agy` reinstalled from local repo (copies `adapters/`, `references/`, all 3 skills); `guards/hooks` enabled on this clone (`live`)
- `claude plugin validate .`, `claude plugin validate plugin --strict` (`ICON_MISSING` notice only), and `guards/check.py --all` pass · CI green on `main` for `0.0.2` (`50528289858`, `live`)
- Tools on the first machine: Claude Code 2.1.346, `agy` 1.6.1, Codex not installed

## Log

- `log/2026-12-19.md` — research and decisions that led to the plan
- `log/2026-12-20.md` — plan revised · P0 · P1 Claude Code and `agy` · D18 `plugin/` (0.0.2) · P2 `docs/design.md` approved · P3 CI and guards (green on `main`, hooks `live`) · P4 Core built, tested headless, reviewed (`pass`), bumped to `0.1.0`
