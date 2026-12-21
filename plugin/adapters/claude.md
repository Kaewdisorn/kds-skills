# Adapter: Claude Code

## 1. Identity & install notes

- Tool: Claude Code (latest tested: `2.1.353`, `ran`).
- Install / update details: see `docs/compat.md` in `https://github.com/Kaewdisorn/kds-skills`.
- Command prefix: `/kds:<command>` (user-invoked skills).
- Tool version is not visible inside a skill; report `"unknown"` when asked.

## 2. Capability mapping

| Action | Mechanism / fallback |
| --- | --- |
| `read_files` | Built-in file-reading tool (`Read`). Reading plugin files from outside the plugin dir in headless `-p` requires `allowed-tools: Read` in skill frontmatter (`ran`). |
| `edit_files` | Built-in edit/write tools; headless `-p --permission-mode acceptEdits` writes files, incl. a path added with `--add-dir` (`ran`); `auto` is `not tested`. |
| `run_shell` | Built-in shell tool; in headless `-p` a command runs only when `--allowedTools` allows it (e.g. `"Bash(git *)"`), otherwise it is denied (`ran`). |
| `todo_list` | Built-in task/todo list tool; skip with a plain-text markdown checklist if unavailable. |
| `ask_user` | Direct question to the user (interactive). Never ask inside a spawned worker. |
| `spawn_subagent` | `Agent` tool (`Explore` tested foreground and background under `--permission-mode plan`, `ran`). A read-only review seat: `subagent_type: Explore` (it has no edit tools but can run shell, so check `git status` after it). A worker that edits files: `subagent_type: general-purpose` with `model: opus` read `worker.md` and fixed a seeded bug (`ran`) · `model` takes an alias (`opus`, `sonnet`, `haiku`, `fable`) and no effort, so the role's effort is dropped (`read`) · a full model name is `not tested`: rejected → omit `model`. Custom `--agents` is `not tested`. |
| `background_or_worktree` | `--bg` / `claude agents` and `-w`/`--worktree` seen in `--help` (`not tested`). |
| `list_models` | No listing command: the models are the aliases `opus`, `sonnet`, `haiku`, `fable` (the same four the `Agent` tool takes), or a full model name (`read`). Listed is not available: confirm each with the model check in §3. |
| `run_other_tool` | Non-interactive `claude -p` in `plan` mode (see §3): a read-only review or a one-line model check. |

## 3. Headless invocation templates

Read-only review (tested flags, `ran`) · a long prompt goes in a file passed on stdin (`ran`); a command-line prompt that long can be refused:

```sh
claude -p --model <model> --effort <effort> --permission-mode plan --permission-prompts none --output-format json < <prompt file>
```

Model check, one line (`ran`): `is_error: false` and a `modelUsage` key means the model is available · `is_error: true` means it is not, and `result` says why (e.g. `fable`: usage credits needed):

```sh
claude -p --model <model> --permission-mode plan --permission-prompts none --output-format json "Reply with the single word ok." < /dev/null
```

Optional resume and model overrides:
- Resume a prior run: add `--resume <session_id>` (`ran`).
- Model / effort from a role line `claude:<model>:<effort>` in `~/.config/kds/config`: `--model <model>`, `--effort <effort>` (`--effort` takes `low`, `medium`, `high`, `xhigh`, `max` (`read`); its effect is `not tested`).
- Timeout: no verified built-in flag (`not tested`); wrap with the caller's timeout.
- Output fields to inspect (`--output-format json`, `ran`): `session_id`, `result`, `subagent_stats`, `permission_denials`, `terminal_reason`, `total_cost_usd`, `num_turns`, `modelUsage`, `is_error` · the reported model is the `modelUsage` key.

Quirks (`ran`):
- Claude Code's own instructions can ask for a `Co-Authored-By` trailer on commits; a model may follow them over a skill's "no attribution" rule (seen once on sonnet, while another run amended the trailer away). The repo's commit-msg hook is what enforces it.
- Redirect stdin (`< /dev/null`) in scripts to avoid a ~3 s wait warning.
- Check `modelUsage` instead of assuming a `--model` alias maps literally: the same alias can map differently from run to run (on 2026-12-20 `--model haiku` reported `claude-haiku-5-5` in one run and `claude-sonnet-5-5` in a later one), so check it on every call; a full name (e.g. `claude-haiku-5-5`) is the way to pin it.

## 4. Permission & safety limits

- Never pass `--dangerously-skip-permissions` or `bypassPermissions` by default.
- Frontmatter exception (D5): `allowed-tools: Read` is allowed on skills that read plugin files from outside the plugin directory (`kds-help`, `kds-setup`, `kds-mode`) so headless `-p` does not deny plugin-file reads (`ran` on `kds-help`).
- Verify actual tool actions in `permission_denials` when running headless reviews.

## 5. Untested / gaps

- Headless `auto` permission mode.
- Background sessions (`--bg`, `claude agents`), worktree isolation (`--worktree`), custom `--agents`.
- `--effort` behaviour per model, effort for an `Agent` subagent (the tool takes a model, not an effort), and built-in timeout control.
- Runs longer than one headless call: an autonomous run with sonnet workers finished a 2-slice plan in one `-p` call (`ran`, P6); multi-hour runs are `not tested`.
