# kds-skills — state

> This repo's own state (`docs/plan.md` D11) · read first in every session · public file: no private data (D13)

## In progress

- (none)

## Next

- [hard] P6 `kds-mode`: rewrite from `poteto-mode` (D15, D16, D20, `docs/design.md` §2–§4)
- [tiny] P7 `kds-help`: rewrite from `poteto-help`
- [tiny] P5 leftovers: one interactive (`live`) `kds-setup` run · rerun on `agy` · single-value role on an unavailable tool · file with no `budget` line
- [mid] P1 Compatibility (rest): Codex · `auto`/`--sandbox`, worktree/background, `--effort`, long runs · one tool calling another headless (`docs/compat.md`)

## Waiting on the user

- Install Codex on the work machine before P1 (Codex)

## Status

- Plugin `kds` `0.2.0` on GitHub (`main`): `kds-setup` rewritten after `setup-pstack` (P5 done; E2E `ran` on Claude Code and `agy`; review by `agy:gemini-4-neon-high` passed after 5 rounds) · `kds-mode` and `kds-help` still run the older lead / worker / reviewer design until P6 and P7
- `ref/` holds unchanged copies of pstack `0.15.51` and mattpocock-skills `1.3.2` (`ref/README.md`, not shipped)
- This machine: Claude Code uses the local install (`plugin/` in place); `agy` has the GitHub `0.2.0` copy; `guards/hooks` enabled on this clone (`live`)
- `claude plugin validate .`, `claude plugin validate plugin --strict` (`ICON_MISSING` notice only), and `guards/check.py --all` pass
- Tools on the first machine: Claude Code 2.1.346, `agy` 1.6.1, Codex not installed

## Log

- `log/2026-12-19.md` — research and decisions that led to the first plan
- `log/2026-12-20.md` — P0–P4 (`0.1.0` shipped) · `ref/` copies · redesign after pstack (D19–D21) · P5 `kds-setup` (`0.2.0`)
