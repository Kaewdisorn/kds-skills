# kds-skills — state

> This repo's own state (`docs/plan.md` D11) · read first in every session · public file: no private data (D13)

## In progress

- P7 `kds-help`: plan `plans/p7-kds-help.md`, slice 0 of 3, waiting for OK

## Next

- [tiny] P7 `kds-help`: rewrite from `poteto-help` (plan written)
- [mid] P1 Compatibility (rest): Codex · `auto`/`--sandbox`, worktree/background, `--effort`, autonomous runs longer than one headless call · `agy` or Codex calling another tool headless (`docs/compat.md`)
- [mid] More pstack skills as `kds-mode` playbooks (`/arena`, `/blast-radius`, `/architect`, `/reflect`, …): pick which, one at a time (D10, D15)

## Waiting on the user

- P6 `live` run (after the release): restart Claude Code, run `/kds:kds-setup`, then `/kds:kds-mode <a small task>` in a real repo on a test branch, and report what happened
- Install Codex on the work machine before P1 (Codex)

## Status

- Plugin `kds` `0.3.1` on GitHub (`main`, pushed 2026-12-21; `0.3.1` = `0.3.0` plus a Codex adapter wording fix): `kds-setup` (P5) and `kds-mode` (P6) rewritten after pstack; `kds-mode` E2E on Claude Code and `agy` (`ran`), review by `agy:gemini-4-neon-high` `pass`, `live` `not tested`; `kds-help` still the older design until P7
- `ref/` holds unchanged copies of pstack `0.15.51` and mattpocock-skills `1.3.2` (`ref/README.md`, not shipped)
- Two machines, each with its own clone (hooks and plugin installs are per machine):
  - home: Claude Code uses the local install (`plugin/` in place, so `git pull` brings `0.3.0`); `agy` holds a copy from before `0.3.0`: reinstall after the pull; `guards/hooks` enabled (`live`) · Claude Code 2.1.346, `agy` 1.6.1, Codex not installed
  - work: `guards/hooks` enabled, `check.py --all` and the `commit-msg` / `pre-commit` hooks `ran`; `pre-push` ran on the `0.3.0` push (`live`) · `kds` installed from the clone in Claude Code (read in place) and `agy` (a copy), both `ran` · no `~/.config/kds/config` yet (run `kds-setup`) · Claude Code 2.1.353, `agy` 1.6.1, Python 3.13 (`python`; `python3` is the Store stub), Codex not installed
- `claude plugin validate .`, `claude plugin validate plugin --strict` (`ICON_MISSING` notice only), and `guards/check.py --all` pass

## Log

- `log/2026-12-19.md` — research and decisions that led to the first plan
- `log/2026-12-20.md` — P0–P4 (`0.1.0` shipped) · `ref/` copies · redesign after pstack (D19–D21) · P5 `kds-setup` (`0.2.0`)
- `log/2026-12-21.md` — P6 `kds-mode` slices 1–7 (entry, pickup, pause, workers, bug fix, review panel, plan, task playbooks, long runs and hand-off) · work machine set up · `0.3.0` released
