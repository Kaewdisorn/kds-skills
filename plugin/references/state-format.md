# State and config format

Shared contract loaded by `kds-setup`, `kds-mode` and `kds-help`. Plain markdown only — no wikilinks or tool-specific syntax (D12). Keep tool names out of this file (D5).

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

- **`resume.md`** — temporary pause note while a task is paused mid-flight (`task`, `branch`, `last_commit`, `done_when`, `verified`, `unverified`, `next_step`, `blockers`).
- **`decisions.md`** — append-only markdown table for non-obvious autonomous choices during long runs: `| ts | task | decision | why | evidence | result |`.

## Config format and keys (D9)

Simple `key: value` lines (`#` comments allowed) so file-reading tools can parse them with no shell command.

Resolution order: **repo `.kds/config` → user `~/.config/kds/config` → defaults below**.

| Key | Scope | Values | Default |
| --- | --- | --- | --- |
| `store` | repo | `repo` \| `vault:<relative-path>` | `repo` |
| `vault_root` | user only | directory path (required only when `store: vault:…`) | unset |
| `reviewer` | repo or user | `auto` \| `manual` \| `<tool>` | `auto` (falls back to `manual`) |
| `review_tier_default` | repo or user | `0` \| `1` \| `2` | `1` |
| `budget` | user only | `large` \| `medium` \| `small` (lowers effort by 0 / 1 / 2 steps from role defaults on `xhigh > high > medium > low`) | unset (inherit) |
| `reviewer_tool` | user only | adapter key from `../adapters/index.md` | alternate tool |
| `reviewer_model`, `worker_model` | user only | tool-specific model ID (overrides `budget`) | unset (inherit) |
| `reviewer_effort`, `worker_effort` | user only | `xhigh` \| `high` \| `medium` \| `low` (overrides `budget`) | unset (inherit) |

When unset, `lead` and `worker` inherit the active session's model and effort; `reviewer` invokes an alternate tool's default (never silently inheriting the maker's model) or falls back to manual hand-off.

## Public-repo rule (D13)

When `store: repo` in a public repo, state and log files must contain **no** secrets, tokens, IPs, host names, customer names, local paths, session IDs or private notes.
