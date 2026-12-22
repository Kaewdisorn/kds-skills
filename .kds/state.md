# kds-skills — state

> This repo's own state (`docs/plan.md` D11) · read first in every session · public file: no private data (D13)

## In progress

- plan: `plans/p8-vault-store.md`, slice 0 of 6, waiting for OK

## Next

- [mid] P8 vault store: slice 1, after the OK
- [mid] P6 `live` rest: a small code task under `kds-mode` in a real repo · check that a role value changed by hand is used, `agy:gemini-4-neon-medium` answers a call (never called yet), the proof command runs after the edit, and a panel review runs
- [mid] P1 Compatibility (rest), list in `docs/compat.md`: Codex from GitHub and its update path · rerun `kds-setup` in Codex on `0.4.1` (on `0.4.0` every model showed `unconfirmed`; the `agy` seat was not lowered under `small`) · autonomous runs longer than one headless call
- [mid] More pstack skills as `kds-mode` playbooks (`/arena`, `/blast-radius`, `/architect`, `/reflect`, …): pick which, one at a time (D10, D15)

## Waiting on the user

- P8 plan: OK on the slices and on Q1–Q5
- P6 `live`: a code task in a real repo
- Work machine: run `kds-setup` once (no user config yet)

## Status

- Plugin `kds` `0.4.1` on GitHub (`72b749e`, 2026-12-21): `kds-setup`, `kds-mode`, `kds-help` · tested results per tool: `docs/compat.md`
- Home machine: `kds` `0.4.1` in Claude Code (reads the clone in place) and `agy` (a copy from GitHub) · user config written, every model `confirmed` · Codex not installed · `guards/hooks` enabled
- Work machine: `kds` `0.4.1` in Claude Code (reads the clone in place), `agy` and Codex `0.179.0` (copies from the clone; neither run yet on `0.4.1`) · no user config · `guards/hooks` enabled · Python is `python` (`python3` is the Store stub)
- `guards/check.py --all` passes (`ran` 2026-12-22)

## Log

- `log/2026-12-19.md` — research and first decisions
- `log/2026-12-20.md` — P0–P5, redesign after pstack
- `log/2026-12-21.md` — P6, P7, Codex, releases `0.3.0`–`0.4.1`
- `log/2026-12-22.md` — install check, P8 plan, docs trimmed
