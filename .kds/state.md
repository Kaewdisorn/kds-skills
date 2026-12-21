# kds-skills — state

> This repo's own state (`docs/plan.md` D11) · read first in every session · public file: no private data (D13)

## In progress

- plan: `.kds/plans/p6-kds-mode.md`, slice 7 of 7 in progress: a–d and f done (E2E `ran`, review `pass`), e (`live` run) waits on the user, then g (release `0.3.0`: `main` fast-forwards to `p6-wip`) · the work is on branch `p6-wip`

## Next

- [hard] P6 `kds-mode`: rewrite from `poteto-mode` (D15, D16, D20, D22 `plan` playbook, `docs/design.md` §2–§4, §6)
- [tiny] P7 `kds-help`: rewrite from `poteto-help`
- [mid] P1 Compatibility (rest): Codex · `auto`/`--sandbox`, worktree/background, `--effort`, long runs · one tool calling another headless (`docs/compat.md`)

## Waiting on the user

- P6 slice 7 e: on the work machine, restart Claude Code, run `/kds:kds-setup`, then `/kds:kds-mode <a small task>` in a real repo on a test branch, and report what happened
- Install Codex on the work machine before P1 (Codex)

## Status

- Plugin `kds` `0.2.0` on GitHub (`main`): `kds-setup` rewritten after `setup-pstack` (P5 done; E2E `ran` on Claude Code and `agy`; review by `agy:gemini-4-neon-high` passed after 5 rounds) · on branch `p6-wip` (pushed, unreleased): `kds-mode` rewritten after `poteto-mode` with pickup, pause, workers, bug fix and review panel, plan, feature, refactoring, investigation, autonomous run, figure-it-out, opening a PR and the decision log (P6 slices 1–6); `kds-help` still the older design until P7
- `ref/` holds unchanged copies of pstack `0.15.51` and mattpocock-skills `1.3.2` (`ref/README.md`, not shipped)
- Two machines, each with its own clone (hooks and plugin installs are per machine):
  - home: Claude Code uses the local install (`plugin/` in place); `agy` has the local clone installed (unreleased P6 work); `guards/hooks` enabled (`live`) · Claude Code 2.1.346, `agy` 1.6.1, Codex not installed
  - work: `guards/hooks` enabled, `check.py --all` and the `commit-msg` / `pre-commit` hooks `ran`; `pre-push` not tested · `kds` installed from the clone in Claude Code (read in place) and `agy` (a copy), both `ran` · no `~/.config/kds/config` yet (run `kds-setup`) · Claude Code 2.1.353, `agy` 1.6.1, Python 3.13 (`python`; `python3` is the Store stub), Codex not installed
- `claude plugin validate .`, `claude plugin validate plugin --strict` (`ICON_MISSING` notice only), and `guards/check.py --all` pass

## Log

- `log/2026-12-19.md` — research and decisions that led to the first plan
- `log/2026-12-20.md` — P0–P4 (`0.1.0` shipped) · `ref/` copies · redesign after pstack (D19–D21) · P5 `kds-setup` (`0.2.0`)
- `log/2026-12-21.md` — P6 slices 1–6 (`kds-mode` entry, pickup, pause, workers, bug fix, review panel, plan, task playbooks, long runs and hand-off)
