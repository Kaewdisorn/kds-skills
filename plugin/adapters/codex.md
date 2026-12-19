# Adapter: Codex

## 1. Identity & install notes

- Tool: Codex (status: `not tested` — not installed on the first machine).
- Install / update details: see `docs/compat.md` in `https://github.com/Kaewdisorn/kds-skills`.
- Expected manifest support: `.claude-plugin/` with `skills` array and no symlinks (D3, D4) — `not tested`.

## 2. Capability mapping

| Action | Mechanism / fallback |
| --- | --- |
| `read_files` | `not tested` |
| `edit_files` | `not tested` |
| `run_shell` | `not tested` |
| `todo_list` | `not tested` (fallback: plain-text markdown checklist) |
| `ask_user` | `not tested` |
| `spawn_subagent` | `not tested` |
| `background_or_worktree` | `not tested` |
| `headless_review` | `not tested` (fallback: manual review hand-off) |

## 3. Headless invocation templates

`not tested` — use manual review hand-off until Codex is installed and verified in P1.

## 4. Permission & safety limits

- Never pass permission-bypass flags by default.
- Whether Codex honours or ignores `allowed-tools` frontmatter (D5) is `not tested`.

## 5. Untested / gaps

- Everything: install, command name, `.claude-plugin/` loading (including `adapters/` and `references/`), update behaviour, `allowed-tools`, subagents, resume, timeout, model/effort flags, and autonomous runs.
