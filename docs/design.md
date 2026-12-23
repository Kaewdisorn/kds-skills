# Design

> Only what the shipped files do not say themselves · the text in `plugin/` is the design of each command; do not repeat it here · decisions: [plan.md](plan.md) · tool facts: `plugin/adapters/`, [compat.md](compat.md)

## Where each contract lives

| Contract | File |
| --- | --- |
| routing, autonomy, workers, close | `plugin/skills/kds-mode/SKILL.md` |
| worker rules, kickoff and result fields | `plugin/skills/kds-mode/worker.md` |
| one playbook per task type (D15), review panel, plan format (D22) | `plugin/skills/kds-mode/playbooks/` |
| budget, role defaults, model checks (D21) | `plugin/skills/kds-setup/SKILL.md` |
| store, state files, config keys (D6–D9) | `plugin/references/state-format.md` |
| first run in a repo | `plugin/references/setup-repo.md` |
| vault: pull, claim, save, work with no code repo (D24) | `plugin/references/vault-sync.md` |
| moving `.kds/` into the vault (D23) | `plugin/references/move-to-vault.md` |
| decision log for long runs | `plugin/references/decision-log.md` |
| tool names, commands, limits | `plugin/adapters/` |
| repo checks and CI | `guards/check.py`, `guards/README.md` |

A skill reads its supporting files by a path relative to its own `SKILL.md` folder (works in Claude Code, `agy` and Codex installs, `ran`). An adapted file names its source in `ref/` on its first lines (D19).

## Why the role defaults are what they are

- Code and prose roles: `claude:opus:xhigh`, as in pstack · `swarm workers`: a cheaper `high` seat, for mechanical edits and every verification
- `interrogate reviewers`: two model families, as pstack's panel · pstack's Fable seat is left out: `fable` needs usage credits on some accounts
- `defaults: <n>` in the user config lets a rerun of `kds-setup` tell an old default from the user's choice

## Adapter contract (D5)

Each `plugin/adapters/<tool>.md` has five sections:

1. **Identity** — tool name, last tested version, a plain-text pointer to `docs/compat.md` (no relative link: `docs/` is not shipped).
2. **Actions** — maps each action to the tool, or `skip` with a one-line fallback: `read_files`, `edit_files`, `run_shell`, `todo_list`, `ask_user`, `spawn_subagent`, `background_or_worktree`, `list_models`, `run_other_tool` (headless read-only command for a panel seat).
3. **Headless templates** — exact commands, argument-order quirks, output fields to check.
4. **Limits** — what is auto-denied, allowed frontmatter exceptions, and a ban on permission-bypass flags by default.
5. **Not tested** — actions not yet `ran`.

## Not tested

- A worker that cannot read the plugin folder (another tool, headless): its kickoff would have to embed `worker.md`
