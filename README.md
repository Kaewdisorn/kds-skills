# kds-skills

`kds` is an agent-skills plugin for Claude Code, Codex and Antigravity (`agy`). It gives any repo a way of working with AI agents that survives across sessions, machines and tools: one entry command, a lead / worker / reviewer flow, engineering playbooks, and state kept as plain markdown.

> Status: early draft (P0). Only `kds-help` exists so far. See [docs/plan.md](docs/plan.md).

## Commands

| Command | What it does | Status |
| --- | --- | --- |
| `kds-help` | Shows the loaded tool, plugin version, this repo's kds setup and the commands | P0 |
| `kds-setup` | Sets up a repo for kds once (writes `.kds/`) | planned |
| `kds-mode` | The entry: start a session, pick a task, work it to done | planned |

In Claude Code the commands carry the plugin prefix, e.g. `/kds:kds-help`.

## Install (Claude Code)

```
claude plugin marketplace add Kaewdisorn/kds-skills
claude plugin install kds@kds-skills
```

Codex and `agy`: not tested yet (phase P1).

## License

MIT, see [LICENSE](LICENSE).
