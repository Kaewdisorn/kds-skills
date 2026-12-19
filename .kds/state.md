# kds-skills — state

> This repo's own state (`docs/plan.md` D11) · read first in every session · public file: no private data (D13)

## In progress

- (none)

## Next

- [mid] P4 closeout: run one interactive write+close session on a fresh repo (Claude Code + `agy`, after reinstalling `agy` from `0.1.0` on GitHub)
- [mid] P1 Compatibility (rest): Codex once installed · write-mode, worktree/background, `--effort` and long autonomous runs (`docs/compat.md`)
- [hard] P5 Hand-off: `worker.md`, `playbooks/{reviewer,handoff,retro}.md`, branch per task, autonomous run (D16)

## Waiting on the user

- Install Codex on the work machine before P1 (Codex)

## Status

- Plugin `kds` `0.1.0` on GitHub (`main`, `plugin/` layout, D18) with `kds-help`, `kds-setup`, `kds-mode` (`lead` playbook), `adapters/`, `references/` · CI green (`50532988656`: `checks` 9s, `validate` 10s, `live`)
- This machine: Claude Code uses the local install (`plugin/` in place); `agy` has a local pre-review-fix `0.0.2` copy (reinstall from GitHub `0.1.0` before next test); `guards/hooks` enabled on this clone (`live`)
- `claude plugin validate .`, `claude plugin validate plugin --strict` (`ICON_MISSING` notice only), and `guards/check.py --all` pass
- Tools on the first machine: Claude Code 2.1.346, `agy` 1.6.1, Codex not installed

## Log

- `log/2026-12-19.md` — research and decisions that led to the plan
- `log/2026-12-20.md` — plan revised · P0 · P1 Claude Code and `agy` · D18 `plugin/` (0.0.2) · P2 `docs/design.md` approved · P3 CI and guards (green on `main`, hooks `live`) · P4 Core built, tested headless, reviewed (`pass`), bumped to `0.1.0`
