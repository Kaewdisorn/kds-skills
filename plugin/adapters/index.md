# Adapters index

Maps the active agent tool to its adapter file in this folder. Keeping tool names inside `plugin/adapters/` lets skills, playbooks and references stay tool-agnostic (D5).

| Tool | Match hints | Adapter |
| --- | --- | --- |
| Claude Code | `Claude Code`, `claude` | [claude.md](claude.md) |
| Antigravity | `Antigravity`, `agy` | [agy.md](agy.md) |
| Codex | `Codex`, `codex` | [codex.md](codex.md) |

## Lookup rule

1. Match the running tool against the table above.
2. Read the linked adapter file via file-reading tools.
3. If the tool cannot be identified or has no adapter here, report what was checked and fall back to manual mode (no silent guessing; read-only where unsure, manual review hand-off).
