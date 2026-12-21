# Adapter: Antigravity (`agy`)

## 1. Identity & install notes

- Tool: Antigravity / `agy` (latest tested: `1.6.1`, `ran`).
- Install / update details: see `docs/compat.md` in `https://github.com/Kaewdisorn/kds-skills`.
- Command prefix: `/kds:<command>` (`/kds-help` without prefix does not expand, `ran`).

## 2. Capability mapping

| Action | Mechanism / fallback |
| --- | --- |
| `read_files` | Built-in file-reading tools (works in headless `-p`, `ran`). Never read `.git/config` or other files under `.git/`: `read_file` on `.git/config` is denied and stops the run (`ran`); use `git` commands, or skip the check and say so. |
| `edit_files` | Built-in edit/write tools; headless `--mode accept-edits` writes files, incl. `~/.config/kds/config` outside the workspace (`ran`); `--sandbox` is `not tested`. |
| `run_shell` | Interactive shell tool; **auto-denied in headless `-p`** (`ran`). Skills run headless must use file-reading tools only. A headless prompt (a review, a worker brief) must say up front that shell commands are unavailable and the needed input (e.g. a diff) is in a named file: otherwise the first turn can end empty after the denied command and need a second turn (`ran`). |
| `todo_list` | Built-in step/todo list if available; otherwise skip with a plain-text markdown checklist. |
| `ask_user` | Direct question to the user (interactive). Never ask inside a spawned worker. |
| `spawn_subagent` | `invoke_subagent` (`research` confirmed via `--output-format stream-json` under `--mode plan`, `ran`). `agy agents` is empty without custom agents (`ran`). A read-only review seat: type `research` (whether it can edit files is `not tested`: tell it it is read-only). A worker that edits files: `invoke_subagent` with type `self` (headless `accept-edits`: it read `worker.md` and fixed a seeded bug, `ran`). Choosing a model for a subagent is `not tested`: spawn with no model. |
| `background_or_worktree` | Not verified (`not tested`); skip automatic worktree creation and note in one line. |
| `list_models` | `agy models` prints one `<slug>\t<label>` line per model; the effort is part of the slug (e.g. `gemini-4-neon-xhigh`, `claude-opus-5-5-high`) (`ran`). Needs a shell: in headless `-p` ask the operator to run it and paste the list. |
| `run_other_tool` | Non-interactive `agy` in `plan` mode (see §3): a read-only review or a one-line model check. |

## 3. Headless invocation templates

Read-only review (tested flags, `ran`) · headless `agy` has no shell and stops when it reads inside `.git/`, so the prompt says up front: shell commands are unavailable, do not try them, do not read inside `.git/`, reply only in the review format · a long prompt goes in a file the short prompt tells it to read (`ran`); a command-line prompt that long can be refused · give a real timeout, e.g. `600s`, since the default `0s` waits forever:

```sh
agy --mode plan --model <slug> --output-format json --print-timeout 600s -p "Shell commands are unavailable; do not try them. Do not read inside .git/. Read <prompt file> and follow it. Reply only in its output format."
```

Model check, one line (`ran`): `status: "SUCCESS"` means the model answered · the JSON has no model field, so which model ran cannot be checked from the output · in `--mode plan` the reply may be a plan instead of `ok`: judge by `status` only (`ran`):

```sh
agy --mode plan --model <slug> --output-format json --print-timeout 120s -p "Reply with the single word ok."
```

Optional resume, streaming and model overrides:
- Resume a prior run: add `--conversation <id>` (`ran`; `--help` aliases `-r` / `--resume` are `not tested`).
- Inspect subagent/tool events: use `--output-format stream-json` (`ran`).
- Model from a role line `agy:<slug>` in `~/.config/kds/config`: `--model <slug>` (`ran`) · the slug carries the effort, so no `--effort` (it takes `none`, `low`, `medium`, `high`, `xhigh`, `max` (`read`); its effect is `not tested`).
- Timeout: `--print-timeout <duration>` exits `1` with JSON `status: "ERROR"` and `finished_reason: "print_timeout"` (`DEADLINE_EXCEEDED`); `--help` default is `0s` (`ran`).
- Output fields to inspect (`--output-format json`, `ran`): `conversation_id`, `status`, `response`, `duration_seconds`, `num_turns`, `usage`, `finished_reason`, `denied_actions` · no reported-model field: say "not reported by the tool".

Quirks (`ran`):
- `-p` consumes the next argument as its prompt: always put other flags **before** `-p "..."` or attach via `-p="..."`.
- In Git Bash on Windows, prefix commands passing a leading `/command` with `MSYS_NO_PATHCONV=1`.

## 4. Permission & safety limits

- Never pass `--dangerously-skip-permissions` by default.
- Headless `-p` auto-denies shell tools (`ran`); do not require shell commands in read-only or headless skills.
- Unknown tool-specific frontmatter fields (such as `allowed-tools: Read`) are ignored (`ran`).

## 5. Untested / gaps

- `--sandbox` and `--input-format stream-json` in headless `-p`.
- What `--effort` changes, and whether a `--model` slug is honoured (the output does not report the model).
- Choosing a model for an `invoke_subagent` worker.
- Autonomous runs with a shell: headless runs have none, so they hold at the first unverified slice (`ran`, P6).
