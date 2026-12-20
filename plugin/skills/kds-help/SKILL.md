---
name: kds-help
description: Shows which agent tool loaded the kds plugin and its version, whether the current repo is set up for kds, active task and next items, and the kds commands. Use when the user runs kds-help or asks what kds can do or whether it is installed.
disable-model-invocation: true
allowed-tools: Read
---

# kds-help

Answer in the user's language. Read only: use file-reading tools, run no shell command, change no file.

## Steps

1. **Tool.** Read `../../adapters/index.md` (relative to the folder of this `SKILL.md`) to match the agent tool you are running in and name it (plus its version if visible; otherwise `"unknown"`). If the file cannot be read, say so and give the path you tried; if no entry matches, report `"unknown"`.
2. **Plugin version.** Read `../../.claude-plugin/plugin.json`, relative to the folder of this `SKILL.md`. Report its `name` and `version`. If the file cannot be read, say so and give the path you tried.
3. **This repo.** In the current working repo, look for `.kds/config` and `.kds/state.md`.
   - Neither: `"not set up for kds"`.
   - `.kds/config` with a `store: vault:…` line: `"set up, store: vault:…"` · the state is in the vault, not here; do not look for `.kds/state.md`.
   - Otherwise the store is `repo` (also when there is no config).
     - `.kds/state.md` present: `"set up, store: repo"`, the items under `## In progress`, and the first three items under `## Next`.
     - `.kds/state.md` missing: `"partly set up: .kds/state.md missing"`.
4. **Commands.** List them. Tools with a plugin prefix show them as `/kds:<command>`.

| Command | What it does | Status |
| --- | --- | --- |
| `kds-help` | This report | available |
| `kds-setup` | Once per user: budget and a model per role (writes `~/.config/kds/config`), and this repo's proof command | available |
| `kds-mode` | Start a session, pick a task, work it to done; sets up `.kds/` in a new repo | available |

## Reply format

```
kds <version> (read | unknown) · loaded by <tool> <tool version or "unknown">
repo: <not set up for kds | set up, store: … | partly set up: … missing> (read)
in progress: <items, or "-">
next: <up to three items, or "-">
commands: <the table above>
```
