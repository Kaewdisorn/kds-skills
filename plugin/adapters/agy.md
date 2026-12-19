# Adapter: Antigravity (`agy`)

## 1. Identity & install notes

- Tool: Antigravity / `agy` (latest tested: `1.6.1`, `ran`).
- Install / update details: see `docs/compat.md` in `https://github.com/Kaewdisorn/kds-skills`.
- Command prefix: `/kds:<command>` (`/kds-help` without prefix does not expand, `ran`).

## 2. Capability mapping

| Action | Mechanism / fallback |
| --- | --- |
| `read_files` | Built-in file-reading tools (works in headless `-p`, `ran`). |
| `edit_files` | Built-in edit/write tools (interactive; write modes in headless `-p` are `not tested`). |
| `run_shell` | Interactive shell tool; **auto-denied in headless `-p`** (`ran`). Skills run headless must use file-reading tools only. |
| `todo_list` | Built-in step/todo list if available; otherwise skip with a plain-text markdown checklist. |
| `ask_user` | Direct question to the user (interactive). Never ask inside a spawned worker. |
| `spawn_subagent` | `invoke_subagent` (`research` confirmed via `--output-format stream-json` under `--mode plan`, `ran`). `agy agents` is empty without custom agents (`ran`). |
| `background_or_worktree` | Not verified (`not tested`); skip automatic worktree creation and note in one line. |
| `headless_review` | Non-interactive `agy` in `plan` mode (see §3). |

## 3. Headless invocation templates

Read-only review (tested flags, `ran`):

```sh
agy --mode plan --output-format json --print-timeout <duration> -p "<review prompt>"
```

Optional resume, streaming and model overrides:
- Resume a prior run: add `--conversation <id>` (alias `-r` / `--resume`) (`ran`).
- Inspect subagent/tool events: use `--output-format stream-json` (`ran`).
- Model / effort overrides (only when set in `~/.config/kds/config`): `--model <model>`, `--effort <level>` (`--effort` per model is `not tested`).
- Timeout: `--print-timeout <duration>` exits `1` with JSON `status: "ERROR"` and `finished_reason: "print_timeout"` (`DEADLINE_EXCEEDED`); `--help` default is `0s` (`ran`).
- Output fields to inspect (`--output-format json`, `ran`): `conversation_id`, `status`, `response`, `duration_seconds`, `num_turns`, `usage`, `finished_reason`.

Quirks (`ran`):
- `-p` consumes the next argument as its prompt: always put other flags **before** `-p "..."` or attach via `-p="..."`.
- In Git Bash on Windows, prefix commands passing a leading `/command` with `MSYS_NO_PATHCONV=1`.

## 4. Permission & safety limits

- Never pass `--dangerously-skip-permissions` by default.
- Headless `-p` auto-denies shell tools (`ran`); do not require shell commands in read-only or headless skills.
- Unknown tool-specific frontmatter fields (such as `allowed-tools: Read`) are ignored (`ran`).

## 5. Untested / gaps

- Write-permission modes in headless `-p` (`--sandbox`, `--input-format stream-json`).
- `--effort` behaviour per model.
- Copying top-level `plugin/adapters/` and `plugin/references/` during `agy plugin install` (verify in P4).
- Long multi-turn autonomous worker runs (D16, P5).
