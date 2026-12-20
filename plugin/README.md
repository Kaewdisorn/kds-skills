# kds

The `kds` plugin gives any git repository a portable workflow for working with AI agents across sessions, machines and tools, after pstack's way of working, keeping state in plain markdown.

Commands (prefixed as `/kds:<command>` in tools with plugin prefixes):
- `kds-setup` — once per user: picks a reasoning budget and a model per role for each installed tool, writes `~/.config/kds/config`, and offers to record the current repo's proof command.
- `kds-mode` — entry command, after pstack's `poteto-mode`: takes the task in the same message, resumes or pauses a session, sets up `.kds/` in a new repo after confirmation, routes the task to a playbook and works it to a checkable done-when.
- `kds-help` — reports the active tool, plugin version, repository setup, current task, and next items.

Third-party notices: `NOTICE`. Documentation, compatibility notes, and source: https://github.com/Kaewdisorn/kds-skills
