# kds

The `kds` plugin gives any git repository a portable workflow for working with AI agents across sessions, machines and tools, after pstack's way of working, keeping state in plain markdown.

Commands (prefixed as `/kds:<command>` in tools with plugin prefixes):
- `kds-setup` — once per user: picks a reasoning budget and a model per role for each installed tool, asks for your private notes vault if you have one, writes `~/.config/kds/config`, and offers to record the current repo's proof command.
- `kds-mode` — entry command, after pstack's `poteto-mode`: takes the task in the same message, resumes or pauses a session, sets up the state in a new repo after confirmation (`.kds/`, or a folder in your notes vault), routes the task to a playbook and works it to a checkable done-when.
- `kds-help` — answers which command, playbook or prompt fits, how to set kds up, and how to fix a run; hands back a prompt to type and starts no work.

Third-party notices: `NOTICE`. Documentation, compatibility notes, and source: https://github.com/Kaewdisorn/kds-skills
