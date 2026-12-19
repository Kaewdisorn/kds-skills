# Adapter: Claude Code

## 1. Identity & install notes

- Tool: Claude Code (latest tested: `2.1.346`, `ran`).
- Install / update details: see `docs/compat.md` in `https://github.com/Kaewdisorn/kds-skills`.
- Command prefix: `/kds:<command>` (user-invoked skills).
- Tool version is not visible inside a skill; report `"unknown"` when asked.

## 2. Capability mapping

| Action | Mechanism / fallback |
| --- | --- |
| `read_files` | Built-in file-reading tool (`Read`). Reading plugin files from outside the plugin dir in headless `-p` requires `allowed-tools: Read` in skill frontmatter (`ran`). |
| `edit_files` | Built-in edit/write tools (interactive; write modes in headless `-p` are `not tested`). |
| `run_shell` | Built-in shell tool (headless `-p` shell execution is `not tested`). |
| `todo_list` | Built-in task/todo list tool; skip with a plain-text markdown checklist if unavailable. |
| `ask_user` | Direct question to the user (interactive). Never ask inside a spawned worker. |
| `spawn_subagent` | `Agent` tool (`Explore` tested foreground and background under `--permission-mode plan`, `ran`). Custom `--agents` is `not tested`. |
| `background_or_worktree` | `--bg` / `claude agents` and `-w`/`--worktree` seen in `--help` (`not tested`). |
| `headless_review` | Non-interactive `claude -p` in `plan` mode (see §3). |

## 3. Headless invocation templates

Read-only review (tested flags, `ran`):

```sh
claude -p --permission-mode plan --permission-prompts none --output-format json "<review prompt>" < /dev/null
```

Optional resume and model overrides:
- Resume a prior run: add `--resume <session_id>` (`ran`).
- Model / effort overrides (only when set in `~/.config/kds/config`): `--model <model>`, `--effort <level>` (`--effort` per model is `not tested`).
- Timeout: no verified built-in flag (`not tested`); wrap with the caller's timeout.
- Output fields to inspect (`--output-format json`, `ran`): `session_id`, `result`, `subagent_stats`, `permission_denials`, `terminal_reason`, `total_cost_usd`, `num_turns`, `modelUsage`.

Quirks (`ran`):
- Redirect stdin (`< /dev/null`) in scripts to avoid a ~3 s wait warning.
- Check `modelUsage` instead of assuming a `--model` alias maps literally (`--model haiku` reported `claude-sonnet-5-5` on the test machine).

## 4. Permission & safety limits

- Never pass `--dangerously-skip-permissions` or `bypassPermissions` by default.
- Frontmatter exception (D5): `allowed-tools: Read` is allowed on skills that read plugin files from outside the plugin directory (`kds-help`, `kds-setup`, `kds-mode`) so headless `-p` does not deny plugin-file reads (`ran` on `kds-help`).
- Verify actual tool actions in `permission_denials` when running headless reviews.

## 5. Untested / gaps

- Headless shell-tool execution and write-permission modes (`acceptEdits`, `auto`).
- Background sessions (`--bg`, `claude agents`), worktree isolation (`--worktree`), custom `--agents`.
- `--effort` behaviour per model and built-in timeout control.
- Long multi-turn autonomous worker runs (D16, P5).
