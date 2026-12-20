# State and config format

Shared contract loaded by `kds-mode` (and followed by `kds-setup` and `kds-help`). Plain markdown only — no wikilinks or tool-specific syntax (D12).

## Store locations (D6–D8)

- **Repo config (always inside the git repo):** `<repo>/.kds/config` (optional for `store: repo`; required for `store: vault:…`). Never place absolute paths here (D7).
- **State store (`<store>`):**
  - `store: repo` (default) → `<repo>/.kds/`
  - `store: vault:<relative-path>` → `<vault_root>/<relative-path>/` (where `<relative-path>` must not start with `/` or contain `..`)
- **User config (machine-local, never committed):** `~/.config/kds/config`.

If repo config sets `store: vault:<rel>` and `vault_root` is unset or `<vault_root>/<rel>` does not exist, **stop and ask** — never fall back to `.kds/` and never create a new vault silently (D8).

## Files inside `<store>/`

### `state.md` (current facts only, ≤80 lines)

Never store history here. Use these five headings verbatim:

```markdown
# <repo-name> — state

> Public file: no private data (D13)

## In progress

- (none)

## Next

- [tiny | mid | hard] <next item>

## Waiting on the user

- (none)

## Status

- <short current verified snapshot>

## Log

- `log/<YYYY-MM-DD>.md` — <one-line summary>
```

Remove the D13 note only if the user confirms the repo is private (keep it by default).

### `log/<YYYY-MM-DD>.md` (append-only daily log)

Append a short section per session or milestone:
- Heading: `## <task or session>`
- Actions taken with evidence tags: `read` (file/page read), `ran` (command/test run and output seen), `live` (seen working in the real product)
- Unverified items: explicitly mark `not tested`
- Reversible choices made and why
- What is left / next pick

### Optional files (created on demand)

- **`plans/<task>.md`** — one per planned task (`kds-mode` `playbooks/plan.md` has the template): `## Goal` with done-when, `## Decisions`, then `## Slices`, each `- [ ] N. <title>: <what it demos>` with `waits on:` and `verify:` lines; `## In progress` in `state.md` names the plan and its slice; a slice's breakdown is written under it only when it starts; a finished slice is ticked `- [x]` with its evidence and commit. Kept after the task ends.
- **`resume.md`** — pause note while a task is paused mid-flight (`task`, `branch`, `last_commit`, `done_when`, `verified`, `unverified`, `next_step`, `blockers`, `key files`); deleted when the task is done.
- **`decisions.md`** — append-only decision log for autonomous, `figure-it-out` and other long runs: `| ts | task | decision | why | evidence | result |`; rules in [decision-log.md](decision-log.md).

## Config format and keys (D9)

Simple `key: value` lines (`#` comments allowed) so file-reading tools can parse them with no shell command.

Resolution order: **repo `.kds/config` → user `~/.config/kds/config` → defaults below**.

| Key | Scope | Values | Default |
| --- | --- | --- | --- |
| `store` | repo | `repo` \| `vault:<relative-path>` | `repo` |
| `vault_root` | user only | directory path (required only when `store: vault:…`) | unset |
| `verify` | repo | the command (or short how-to) that proves this repo's behaviour; offered by `kds-setup` | unset |
| `budget` | user only | `large` \| `medium` \| `small` (role default efforts lowered 0 / 1 / 2 steps on `xhigh > high > medium > low`) | `large` |
| role lines | user only | `feature, refactoring`, `bug-fix`, `judgment and prose`, `swarm workers`, `interrogate reviewers`: `<tool>:<model>[:<effort>]`, a comma list for the panel, or `inherit-parent` | the defaults in `kds-setup` |

`kds-setup` writes the user keys. The main chat has no line: it runs on the model the user picked in the tool.

## Public-repo rule (D13)

When `store: repo` in a public repo, state and log files must contain **no** secrets, tokens, IPs, host names, customer names, local paths, session IDs or private notes.
