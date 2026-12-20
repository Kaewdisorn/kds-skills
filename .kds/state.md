# kds-skills — state

> This repo's own state (`docs/plan.md` D11) · read first in every session · public file: no private data (D13)

## In progress

- (none)

## Next

- [hard] P5 Hand-off: `worker.md`, `playbooks/{reviewer,handoff,retro}.md`, branch per task, autonomous run (D16) · fold in `agy.md` note not to read `.git/config` directly and `setup-repo.md` offer to create commented `~/.config/kds/config` template
- [mid] P1 Compatibility (rest): Codex once installed · `auto`/`--sandbox`, worktree/background, `--effort` and long autonomous runs (`docs/compat.md`)

## Waiting on the user

- Install Codex on the work machine before P1 (Codex)
- Decide the proposed D19: pstack as the main model for `kds-mode` behaviour, mattpocock filling gaps; adapt core pstack text with its MIT notice (recommended) or keep writing new · then `docs/plan.md` gets D19, D15 and the non-goal updated, plus a pstack-to-kds gap table before P5

## Status

- Plugin `kds` `0.1.0` on GitHub (`main`, `plugin/` layout, D18) · P0, P2, P3, P4 done (CI green: `50532988656`, `live`; E2E write+close verified headless on Claude Code & `agy`, Codex pending P1)
- This machine: Claude Code uses the local install (`plugin/` in place); `agy` has the GitHub `0.1.0` copy (14 files, verified `ran`); `guards/hooks` enabled on this clone (`live`)
- `ref/` holds unchanged copies of pstack `0.15.51` and mattpocock-skills `1.3.2` (`ref/README.md`, not shipped)
- `claude plugin validate .`, `claude plugin validate plugin --strict` (`ICON_MISSING` notice only), and `guards/check.py --all` pass
- Tools on the first machine: Claude Code 2.1.346, `agy` 1.6.1, Codex not installed

## Log

- `log/2026-12-19.md` — research and decisions that led to the plan
- `log/2026-12-20.md` — P0 · P1 (Claude Code + `agy`) · D18 `plugin/` (0.0.2) · P2 approved · P3 CI/guards (`live`) · P4 `0.1.0` shipped, CI green, E2E write+close tested and closed
