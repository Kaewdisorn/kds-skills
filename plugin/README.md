# kds

The `kds` plugin gives any git repository a portable workflow for working with AI agents across sessions, machines and tools, keeping state in plain markdown.

Commands (prefixed as `/kds:<command>` in tools with plugin prefixes):
- `kds-help` — reports the active tool, plugin version, repository setup, current task, and next items.
- `kds-setup` — initializes a repository once (creates `.kds/` state files or `.kds/config` after confirmation).
- `kds-mode` — entry command that loads the tool adapter, resolves config, runs setup if `.kds/` is missing, and runs the active playbook (currently `lead`).

Documentation, compatibility notes, and source: https://github.com/Kaewdisorn/kds-skills
