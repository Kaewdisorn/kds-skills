---
name: kds-help
description: Shows which agent tool loaded the kds plugin and its version, whether the current repo is set up for kds, and the kds commands. Use when the user runs kds-help or asks what kds can do or whether it is installed.
disable-model-invocation: true
allowed-tools: Read
---

# kds-help

Answer in the user's language. Read only: use file-reading tools, run no shell command, change no file.

## Steps

1. **Tool.** Name the agent tool you are running in (for example Claude Code, Codex, Antigravity) and its version if you can see it. If you cannot tell, say "unknown".
2. **Plugin version.** Read `../../.claude-plugin/plugin.json`, relative to the folder of this `SKILL.md`. Report its `name` and `version`. If the file cannot be read, say so and give the path you tried.
3. **This repo.** In the current working repo, check whether `.kds/config` and `.kds/state.md` exist.
   - Both missing: "not set up for kds".
   - Only one present: "partly set up" and name the missing file; then report as below for the one that exists.
   - Present: report the `store:` line of `.kds/config` (default `repo` if there is no config) and the first three items under `## Next` in `.kds/state.md`.
4. **Commands.** List them:

| Command | What it does | Status |
| --- | --- | --- |
| `kds-help` | This report | available |
| `kds-setup` | Set up the current repo once (writes `.kds/`) | planned |
| `kds-mode` | Start a session, pick a task, work it to done | planned |

## Reply format

```
kds <version> · loaded by <tool> <tool version>
repo: <set up, store: …  |  not set up for kds>
next: <up to three items, or "-">
commands: <table above>
```

Each line states what it is based on: `read` (a file was read) or `unknown`.
