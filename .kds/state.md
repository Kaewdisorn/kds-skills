# kds-skills — state

> This repo's own state (`docs/plan.md` D11) · read first in every session · public file: no private data (D13)

## In progress

- (none)

## Next

- [mid] P6 `live` rest: a small code task under `kds-mode` · check that a role value changed by hand is used, `agy:gemini-4-neon-medium` answers a call (never called yet), the proof command runs after the edit, and a panel review runs
- [mid] P1 Compatibility (rest): Codex from GitHub and its update path · rerun `kds-setup` in Codex on `0.4.1` (on `0.4.0` every model showed `unconfirmed`; the `agy` seat was not lowered under `small`) · `agy -p` cannot run another tool (no shell) · autonomous runs longer than one headless call (`docs/compat.md`)
- [mid] More pstack skills as `kds-mode` playbooks (`/arena`, `/blast-radius`, `/architect`, `/reflect`, …): pick which, one at a time (D10, D15)

## Waiting on the user

- P6 `live` run, rest: a code task with `kds-mode` in a real repo (next session, when the user has one) to exercise the worker, panel review and `verify:`

## Status

- Plugin `kds` `0.4.1` on GitHub (`main`, `72b749e`, pushed 2026-12-21): `kds-setup` (P5), `kds-mode` (P6), `kds-help` (P7), and Codex adapter (P1); E2E on Claude Code, `agy`, and Codex (`ran`), reviews by `agy:gemini-4-neon-high` `pass`, Codex interactive `live` (commit with approval, `/skills`, `kds-setup` wrote config with `unconfirmed` models)
- Codex `0.179.0` (this machine): `kds` `0.4.1` copy installed from the clone, same files as `plugin/` (`ran`), not run yet on `0.4.1`; on `0.4.0`: `kds-help` and `kds-mode` E2E, sandbox, `--worktree`, subagent, resume, models, Claude Code calling a Codex review seat `ran`; interactive `/skills`, `kds-setup`, `kds-mode` commit with approval `live` (`docs/compat.md`, `plugin/adapters/codex.md`)
- `ref/` holds unchanged copies of pstack `0.15.51` and mattpocock-skills `1.3.2` (`ref/README.md`, not shipped)
- Two machines, each with its own clone (hooks and plugin installs are per machine):
  - home: Claude Code uses the local install (`plugin/` in place, so `git pull` brings the latest); `agy` holds a `0.4.1` copy (reinstalled from GitHub 2026-12-21); `/kds:kds-help` showed its menu in both Claude Code (`kds 0.4.1` footer) and `agy`, `kds-setup` wrote a config with every model `confirmed`, and a docs-only task in a real repo kept `.kds/state.md`, the log and one-line conventional commits (`live`; the worker, panel review and hand-edited role values were not exercised); `guards/hooks` enabled (`live`) · Claude Code 2.1.346, `agy` 1.6.1, Codex not installed
  - work: `guards/hooks` enabled, `check.py --all` and the `commit-msg` / `pre-commit` hooks `ran`; `pre-push` ran on the `0.3.0` push (`live`) · `kds` `0.4.1` installed from the clone in Claude Code (read in place), `agy` (a copy, reinstalled 2026-12-22), and Codex `0.179.0` (a copy) · no `~/.config/kds/config` yet (test config removed) · Claude Code 2.1.354, `agy` 1.6.1, Codex 0.179.0, Python 3.13 (`python`; `python3` is the Store stub)
- `claude plugin validate .`, `claude plugin validate plugin --strict` (`ICON_MISSING` notice only), and `guards/check.py --all` pass

## Log

- `log/2026-12-19.md` — research and decisions that led to the first plan
- `log/2026-12-20.md` — P0–P4 (`0.1.0` shipped) · `ref/` copies · redesign after pstack (D19–D21) · P5 `kds-setup` (`0.2.0`)
- `log/2026-12-21.md` — P6 `kds-mode` slices 1–7 (entry, pickup, pause, workers, bug fix, review panel, plan, task playbooks, long runs and hand-off) · work machine set up · `0.3.0` released · P7 `kds-help` (`0.4.0`)
- `log/2026-12-22.md` — work machine: install check, `agy` reinstalled at `0.4.1`
