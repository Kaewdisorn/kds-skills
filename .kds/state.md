# kds-skills — state

> This repo's own state (`docs/plan.md` D11) · read first in every session · public file: no private data (D13)

## In progress

- (none)

## Next

- [mid] P5 `kds-setup`: rewrite from `ref/pstack/skills/setup-pstack/` (D21, `docs/design.md` §5) · `list_models` in each adapter · `plugin/NOTICE` · repo setup moves to `kds-mode` · `agy.md`: do not read `.git/config` · bump `0.2.0`
- [hard] P6 `kds-mode`: rewrite from `poteto-mode` (D15, D16, D20, `docs/design.md` §2–§4)
- [tiny] P7 `kds-help`: rewrite from `poteto-help`
- [mid] P1 Compatibility (rest): Codex · `auto`/`--sandbox`, worktree/background, `--effort`, long runs · one tool calling another headless (`docs/compat.md`)

## Waiting on the user

- Install Codex on the work machine before P1 (Codex)

## Status

- Plugin `kds` `0.1.0` on GitHub (`main`), built on the older lead / worker / reviewer design · D19–D21 (pstack as the model) are decided in docs only; `plugin/` is unchanged until each command is rewritten
- `ref/` holds unchanged copies of pstack `0.15.51` and mattpocock-skills `1.3.2` (`ref/README.md`, not shipped)
- This machine: Claude Code uses the local install (`plugin/` in place); `agy` has the GitHub `0.1.0` copy; `guards/hooks` enabled on this clone (`live`)
- `claude plugin validate .`, `claude plugin validate plugin --strict` (`ICON_MISSING` notice only), and `guards/check.py --all` pass
- Tools on the first machine: Claude Code 2.1.346, `agy` 1.6.1, Codex not installed

## Log

- `log/2026-12-19.md` — research and decisions that led to the first plan
- `log/2026-12-20.md` — P0–P4 (`0.1.0` shipped) · `ref/` copies · redesign after pstack (D19–D21)
