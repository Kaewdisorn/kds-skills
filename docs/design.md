# Design

> Status: approved 2026-12-20 (P2) · aligned with [plan.md](plan.md) (D1–D18) and [compat.md](compat.md) (`kds` 0.0.2, 2026-12-20)

This document specifies how `kds` works before P3 (CI and guards) and P4–P5 (core plugin and hand-off) are built. Claims about tool behaviour carry the evidence tags from `AGENTS.md` (`read`, `ran`, `live`, or `not tested`).

---

## 1. Plugin layout and file lookup

All shipped files live under `plugin/` (D18). Every skill reads supporting files via relative paths from its own `SKILL.md` directory — this works in Claude Code (local and version cache) and `agy` (installed copy) (`ran`, [compat.md](compat.md)).

```text
plugin/
  .claude-plugin/plugin.json
  skills/
    kds-mode/
      SKILL.md               # entry router (user-invoked)
      worker.md              # rules loaded first by any spawned worker
      playbooks/
        lead.md              # session start, task pick, session close
        reviewer.md          # independent read-only review contract
        handoff.md           # pause / resume protocol
        retro.md             # optional session retrospective
        # P6 engineering: plan, architecture, implement, debug, review, pr
    kds-setup/SKILL.md       # once-per-repo setup (user-invoked)
    kds-help/SKILL.md        # tool, version, repo store, commands (user-invoked)
  adapters/
    index.md                 # maps tool name → adapter filename (keeps D5)
    claude.md
    codex.md
    agy.md
  references/
    state-format.md          # shared state & config contract
    setup-repo.md            # shared setup steps (see §11 Q2)
  LICENSE
  README.md
```

Relative lookup rules:
- Plugin manifest: `../../.claude-plugin/plugin.json` (verified in Claude Code and `agy`, `ran`).
- Tool adapter index and file: `../../adapters/index.md` then `../../adapters/<file>` (`not tested` with `claude plugin validate plugin --strict` and `agy plugin install`; verify in P3/P4).
- Shared references: `../../references/<file>.md` (reachable from all three skills without duplicating text; `not tested` for strict validate/install — verify in P3/P4).
- Playbooks inside `kds-mode`: `playbooks/<name>.md` and `worker.md` relative to `kds-mode/SKILL.md`.

Tool names appear only inside `plugin/adapters/`, never in skills, playbooks or references (D5). Tool-specific frontmatter fields ignored by other tools (e.g. `allowed-tools: Read`) are allowed per D5 and recorded in `docs/compat.md`. Note: shipped `plugin/skills/kds-help/SKILL.md` currently includes inline tool-name examples (line 14); clean that up in P4.

---

## 2. Playbook format and routing

`kds-mode` is the single entry skill (D10). It reads `../../adapters/index.md` to identify the active adapter, loads it, resolves config and state store (§7–§8), and routes the request to **one** playbook at a time.

### Routing steps

1. Resolve config and state store (`repo` or `vault:…`). If `store: vault:…` is missing, stop and ask (D8).
2. If the repo has no `.kds/` and the user starts a session, follow `../../references/setup-repo.md` (ask before creating files — see §11 Q2).
3. Match the user's request:
   - Session start / "continue" / no task named → `playbooks/lead.md`.
   - Pause / hand off / wrap up → `playbooks/handoff.md`.
   - Review requested on a diff or branch → `playbooks/reviewer.md`.
   - Retrospective requested → `playbooks/retro.md`.
   - Specific engineering task (once P6 lands) → matching engineering playbook.
   - Ambiguous → show at most 3 candidate playbooks and ask once.
4. Copy the chosen playbook's checklist into the tool's todo list (or plain-text checklist if the adapter skips todo lists).
5. Pick the role tier (§3), write a checkable `done-when`, and run.

### Playbook template

Every file in `playbooks/` uses these sections (plain markdown, no YAML required unless a guard checks a header):

1. **Purpose / When to use** — 1–2 lines describing triggers and non-triggers.
2. **Inputs** — required context (e.g. task line, `git diff`, `done-when`).
3. **Role tier** — default tier (`0`, `1`, or `2`) and conditions that upgrade it.
4. **Steps** — short imperative checklist (copied into the todo list).
5. **Done-when** — template for a checkable exit condition.
6. **Stop triggers** — playbook-specific stops in addition to §6.
7. **Output / Hand-off** — exact artifact or summary left behind (with evidence tags).

Size guideline: keep each playbook concise (~60–120 lines) so loading one never bloats context.

---

## 3. Roles and hand-off (tiered, not rigid)

`kds` does **not** force a three-role `lead → worker → reviewer` pipeline on every task. That adds latency, token cost and hand-off loss for small changes. Instead, roles scale by risk, size and parallelism:

| Tier | Active roles | When to use | Hand-off overhead |
| --- | --- | --- | --- |
| **Tier 0 — Solo** | `lead` only | Tiny, low-risk, easily reversible work (typos, docs tweaks, trivial state updates) | None |
| **Tier 1 — Maker + Checker** *(default for real changes)* | `lead` edits directly → independent `reviewer` checks read-only | Non-trivial changes: anything under `plugin/` or `.claude-plugin/`, logic/script changes, architecture docs, CI/guards | Diff + `done-when` only |
| **Tier 2 — Full** | `lead` → `worker` (own branch/worktree) → `reviewer` | Context-heavy tasks, parallel tasks, or long autonomous runs (D16) | Brief → result summary → diff review |

Tier rule: **never silently downgrade** a task that matches a Tier 1 trigger (shipped files, manifests, scripts/guards, or irreversible-adjacent changes). If the user explicitly asks to skip review, record that choice in the session log.

### Worker contract (`worker.md`)

When Tier 2 spawns a worker:
- Pass the resolved path to `worker.md` (`Read <path>/worker.md before anything else.`) when the worker can read the plugin directory; when running cross-tool or outside the skill's read scope, embed the concise `worker.md` rules directly in the kickoff prompt (portable plugins have no cross-tool plugin-dir variable, and headless workers do not inherit `SKILL.md`'s `allowed-tools: Read` — worker kickoff delivery is `not tested` until P5).
- A worker works on one task on its own branch or worktree, edits only within scope, and runs relevant checks.
- A worker never asks the user directly; blockers, preference calls and irreversible steps are returned in its summary for `lead` to escalate.
- Kickoff brief fields: `task`, `done-when`, `scope` (files/areas), `out of scope`, `branch/worktree`, `checks to run`.
- Result summary fields: `status` (`done` | `blocked` | `wip`), `commits`, `checks` (with `read`/`ran`/`live` tags), `not tested`, `decisions made`, `open questions`.

### Artifact-based hand-off

- **To `reviewer`:** send only the diff or target files, `done-when`, and applicable repo rules — **never** the maker's full chat transcript. This keeps token cost down and avoids confirmation bias.
- **To next session:** persist only current facts in `state.md` and evidence in `log/<YYYY-MM-DD>.md` (plus `resume.md` on pause).

---

## 4. Cross-tool reviewer

The reviewer must run on a **different model family** from the maker when possible (`plan.md` §1).

### Two execution modes

1. **Auto (headless CLI):** `lead` invokes the alternate tool in read-only headless mode using the command template in `../../adapters/<reviewer-tool>.md`.
   - Always check the reported model when the tool exposes it (e.g. `modelUsage` in Claude Code JSON output — `--model haiku` reported `claude-sonnet-5-5` in [compat.md](compat.md), `ran`).
   - Treat the reviewer as untrusted-edit / read-only: run in plan/read-only mode and never pass permission-bypass flags.
2. **Manual hand-off (fallback):** if no alternate tool is installed, signed in, or reachable (or headless CLI fails/times out), `lead` outputs a single self-contained review prompt containing:
   - What changed (branch, commit range or file list / diff summary)
   - `done-when`
   - Rules to check (including D13 public-repo scan)
   - Required output format (below)
   and stops for the user to run it in another tool and paste back the findings.

### Review output contract

The reviewer edits no files and returns numbered findings:

```markdown
1. [blocker | should-fix | nit] <path>:<line> — <issue>. Fix: <concrete change>.
```

Plus a one-line D13 leak check (`D13: clean` or numbered leak findings) and a verdict (`pass` | `fix-and-re-review` | `stop`).

### Retry cap

If the same `blocker` fails review **2 times** in a row (two fix + re-review cycles), stop and escalate to the user with the findings and options (D16).

---

## 5. Headless permission limits per tool

Grounded in [compat.md](compat.md) (`ran` unless marked `not tested`). Adapters encode exact flags; core playbooks stay tool-agnostic (D5).

| Capability | Claude Code (`2.1.346`) | Antigravity (`agy` `1.6.1`) | Codex |
| --- | --- | --- | --- |
| Read-only headless review | `-p --permission-mode plan --permission-prompts none` (`ran`) | `--mode plan -p "..."` (`ran`) | `not tested` |
| Shell tools in headless mode | shell-tool execution `not tested`; reading plugin files from outside the plugin dir requires `allowed-tools: Read` in skill frontmatter (`ran`) | auto-denied; skills run headless must use file-reading tools only (`ran`) | `not tested` |
| Subagents in headless mode | foreground and background `Explore` work under `--permission-mode plan` (`ran`) | built-in `research` works via `invoke_subagent` under `--mode plan` (`ran`, `stream-json`) | `not tested` |
| Resume handle | `--output-format json` → `session_id`; `--resume <id>` (`ran`) | `--output-format json` → `conversation_id`; `--conversation <id>` (`ran`) | `not tested` |
| Timeout control | none verified (`not tested`); wrap with caller timeout | `--print-timeout <dur>` exits `1`, JSON `finished_reason: "print_timeout"` (`ran`) | `not tested` |
| CLI quirks | redirect stdin (`< /dev/null`) to skip ~3 s wait; verify `modelUsage` instead of assuming `--model` alias (`ran`) | put flags before `-p "..."` or use `-p="..."` (`-p` consumes next arg); Git Bash needs `MSYS_NO_PATHCONV=1` for leading `/` (`ran`) | `not tested` |
| Write-mode autonomous run | `acceptEdits` / `auto` / `--worktree` / `--bg` (`not tested`) | `--sandbox` / `--input-format stream-json` (`not tested`) | `not tested` |

Safety rule: adapters **never** default to `--dangerously-skip-permissions` or `bypassPermissions`. Any write-enabled unattended mode requires explicit user opt-in and verification in P1/P5.

---

## 6. Autonomy and stop list (D16)

After the user picks a task:

1. Write a **checkable `done-when`** before editing (test/command exit status, validated file state, or review verdict).
2. Work through the playbook checklist using small, reversible steps. Make minor reversible choices without asking and note why (in the session log or `decisions.md`).
3. Verify each step with concrete evidence (`read` / `ran` / `live`). Discard dead experiments instead of piling workarounds.
4. Commit locally when a logical step passes (single-line conventional commit, no attribution lines, no skipped hooks).

### Stop and ask only for

1. **Done-when met** — report what changed, evidence tags, what was not tested, and commit hash(es).
2. **Irreversible action** — push, publish, delete, deploy, overwrite without backup, or changing tool/permission settings.
3. **Preference call** — a design/product choice no experiment or existing decision settles.
4. **Dead end or repeated failure** — blocked tool/missing dependency, or 2 failed fix/review cycles on the same blocker.
5. **Missing vault store** — repo sets `store: vault:…` and the vault cannot be found (D8).

### Pause and resume (`playbooks/handoff.md`)

When pausing mid-task:
1. If changes exist on the task branch, leave a `wip: <short task>` commit (no force push, no secrets — D13).
2. Write `<store>/resume.md` with: `task`, `branch`, `last_commit`, `done_when`, `verified` (with evidence tags), `unverified`, `next_step`, `blockers`.
3. Update `<store>/state.md` (`## In progress` points to `resume.md`).

On resume:
1. Pull if appropriate (never force/reset).
2. Read `resume.md` and **re-verify** critical prior claims (e.g. git status, branch, last test result) before trusting them.
3. Clear or delete `resume.md` once the task completes or is abandoned (ask before deleting if not superseded by `state.md` + `log/`).

---

## 7. State format

Plain markdown, no wikilinks or tool-specific syntax (D12). Under `store: repo` (default), `<store>` is `<repo>/.kds/`. Under `store: vault:<path>` (P7), `<store>` is `<vault_root>/<path>/`.

### Repo config location

- **`<repo>/.kds/config`** (optional for `store: repo`; required in the repo for `store: vault:…`) — always lives inside the git repo, never inside the vault (D7), so `kds` can locate the store on any machine. See §8.

### Files in `<store>/`

- **`state.md`** — current facts only, **never history**. Target cap: ≤80 lines. Required headings:
  - `## In progress` — active task(s) or `- (none)` (link `resume.md` if paused)
  - `## Next` — prioritised queue with size tag (`[tiny]`, `[mid]`, `[hard]`)
  - `## Waiting on the user` — active blockers only (not standing rules)
  - `## Status` — short current snapshot (versions, verified capabilities)
  - `## Log` — one-line index of recent log files
- **`log/<YYYY-MM-DD>.md`** — append-only daily record: session/task heading, actions with evidence tags (`read` / `ran` / `live`), `not tested`, decisions made, what is left.
- **`resume.md`** — temporary pause note (see §6). Present only while a task is paused mid-flight.
- **`decisions.md`** *(optional, created on demand)* — append-only markdown table for non-obvious autonomous choices during Tier 2 or long runs:
  `| ts | task | decision | why | evidence | result |`

Public-repo rule (D13): when `store: repo` in a public repo, state files contain **no** secrets, IPs, hostnames, customer names, local paths, session IDs or private notes.

---

## 8. Config resolution (D6–D9)

Format: simple `key: value` lines (`#` comments allowed). Chosen so any agent can parse it with file-reading tools alone (works even when shell tools are denied, e.g. `agy` headless).

```text
# .kds/config (repo-level, committed — NEVER absolute paths, D7)
store: repo
reviewer: auto
```

```text
# ~/.config/kds/config (user-level, machine-local — never committed)
vault_root: <local path to private vault>
reviewer: auto
# optional model/effort overrides (default: inherit from session / alternate tool)
budget: medium                 # large | medium | small (reduces from role defaults)
reviewer_tool: <alternate tool>
reviewer_model: <model id>
reviewer_effort: high          # xhigh | high | medium | low
worker_model: <model id>
worker_effort: medium          # xhigh | high | medium | low
```

Initial keys:

| Key | Scope | Values | Default |
| --- | --- | --- | --- |
| `store` | repo | `repo` \| `vault:<relative-path>` (must not start with `/` or contain `..`, D7) | `repo` |
| `vault_root` | user only | directory path (never in repo config, D7) | unset |
| `reviewer` | repo or user | `auto` \| `manual` \| `<tool>` | `auto` (falls back to `manual`) |
| `review_tier_default` | repo or user | `0` \| `1` \| `2` | `1` (Tier 0 allowed for tiny docs-only edits) |
| `budget` | user only | `large` \| `medium` \| `small` (lowers effort by 0 / 1 / 2 steps from role defaults on `xhigh > high > medium > low`, not from unknown session effort) | unset (inherit) |
| `reviewer_tool` | user only | tool name matched in `plugin/adapters/index.md` | alternate tool |
| `reviewer_model`, `worker_model` | user only | tool-specific model ID (never hardcoded in core, D5; override `budget`) | unset (inherit) |
| `reviewer_effort`, `worker_effort` | user only | `xhigh` \| `high` \| `medium` \| `low` (override `budget`; flag support per tool `not tested`) | unset (inherit) |

Resolution order (D9): **repo `.kds/config` → user `~/.config/kds/config` → skill defaults**.

Repo setup vs user config (`plugin/references/setup-repo.md`):
- Both `kds-setup` and `kds-mode` (when `.kds/` is missing) load `plugin/references/setup-repo.md` (D10: neither skill calls the other) and always ask the user to confirm before writing files.
- Choosing **`store: repo`** creates `.kds/state.md`, `.kds/log/<YYYY-MM-DD>.md`, optional `.kds/config`, and proposes a short pointer in `AGENTS.md` (and `CLAUDE.md` = `@AGENTS.md` if absent, never overwriting existing content).
- Choosing **`store: vault:<relative-path>`** (full vault sync in P7) creates **only** `.kds/config` in the repo — never local `state.md` or `log/`.
- `setup-repo.md` never writes `~/.config/kds/config` automatically and never installs git hooks; if `~/.config/kds/config` does not exist, it prints one optional line noting where to configure `vault_root`, `budget`, or model/effort overrides, and if `guards/hooks/` exists in the repo, it recommends enabling `git config core.hooksPath guards/hooks` (asking before running, D16). No 4th user-invoked command is added for user config (D10); an optional `kds-mode` config playbook may be added post-P5.

Missing-vault invariant (D8):
- If repo config sets `store: vault:<rel>` and `vault_root` is unset or `<vault_root>/<rel>` does not exist → **stop and ask**. Never fall back to `.kds/` and never create a new vault silently.
- Note: `plugin/skills/kds-help/SKILL.md` already checks for a `store: vault:…` line in `.kds/config` and skips local `state.md`; this schema stays 100% compatible.

---

## 9. Adapter contract (D5)

Every file in `plugin/adapters/<tool>.md` implements the same five sections so skills and playbooks stay tool-agnostic:

1. **Identity & install notes** — tool name, latest tested version, and a plain-text reference to `` `docs/compat.md` `` (or the repository URL) — never a relative markdown link, because `docs/` is excluded from `plugin/` (D18).
2. **Capability mapping** — table mapping generic playbook actions to tool primitives, or `skip — <one-line fallback>`:
   - `read_files`
   - `edit_files`
   - `run_shell`
   - `todo_list`
   - `ask_user`
   - `spawn_subagent`
   - `background_or_worktree`
   - `headless_review`
3. **Headless invocation templates** — exact read-only review command (plus resume and timeout flags if verified), argument ordering quirks, and output fields to inspect (e.g. `modelUsage`, `finished_reason`).
4. **Permission & safety limits** — what is auto-denied, required frontmatter exceptions (e.g. `allowed-tools: Read` for Claude Code), and explicit ban on default permission-bypass flags.
5. **Untested / gaps** — short list of capabilities not yet verified with `ran`.

How a skill selects its adapter:
- Read `../../adapters/index.md` via file-reading tools. It maps known tool names to their adapter filename (keeping tool names inside `plugin/adapters/`, D5).
- Read the matched `../../adapters/<file>`. If the tool is unknown or the file is missing, report what was tried and fall back to manual mode (no silent guessing).

---

## 10. Guard list (P3 CI and optional `guards/`)

CI runs on every push/PR to `main`; `guards/` ships the same core checks as optional git hooks so any agent tool hits the same gate.

| Check | CI | Optional hook | What it enforces |
| --- | --- | --- | --- |
| Marketplace validate | yes | `pre-push` | `claude plugin validate .` passes |
| Plugin strict validate | yes | `pre-push` | `claude plugin validate plugin --strict` passes |
| Manifest & layout sync | yes | `pre-commit` | `plugin/.claude-plugin/plugin.json` `skills` matches `plugin/skills/*`; no symlinks in `plugin/` (D4) |
| Frontmatter lint | yes | `pre-commit` | User-invoked skills have `name`, `description`, `disable-model-invocation: true`, `kds-` prefix (D2) |
| Relative link check | yes | `pre-commit` | Markdown links and `../../` paths inside `plugin/` resolve within `plugin/` |
| Size caps | yes | warn only | Initial draft caps: `SKILL.md` ≤120 lines, playbook ≤150 lines, `.kds/state.md` ≤80 lines |
| D13 secret & private-data scan | yes | `pre-commit` | Secrets/tokens, private IPv4 ranges, absolute user paths (`/Users/`, `/home/`, `C:\Users\`), known private strings — with explicit allowlist for test fixtures |
| State format check | yes | `pre-commit` | Required headings in `.kds/state.md` (when present) |
| Version-bump check | yes (PR/diff) | `pre-push` | Changes under `plugin/` or `.claude-plugin/marketplace.json` require `version` bump in `plugin/.claude-plugin/plugin.json` |
| Commit message check | no | `commit-msg` | Single-line conventional commit (scope optional), allowing `wip` for pause commits (D16, §6); no body, no `Co-Authored-By:` or attribution lines |
| Force-push / branch guard | no | `pre-push` | Block force push to `main` (documentation reminder; hooks are opt-in) |

Notes:
- Running `claude plugin validate` in unauthenticated headless CI is `not tested` (verify in P3). Optional `pre-push` hooks should warn and skip those checks if `claude` is not installed on the machine.
- D13 scan: run on staged files in `pre-commit` and tracked repo files in CI. Keep regex rules simple and auditable (shell/Python with zero extra dependencies).

---

## 11. Resolved decisions (`plan.md` §7, approved 2026-12-20)

1. **D1 fallback:** **Plugin-only** — drop the manual `skills/`-only copy fallback. Revisit only if Codex plugin installation fails when tested in P1.
2. **`kds-mode` in a repo with no `.kds/`:** Share minimal repo-setup steps in `plugin/references/setup-repo.md`, loaded by both `kds-setup` and `kds-mode` (respects D10: neither skill calls the other), with draft-and-confirm before writing.
3. **`retro`:** Keep as an on-demand playbook (`playbooks/retro.md`); in P5 combine navigation/checks/standards review with structural-fix ordering (architecture/types/lint/tests before docs). Promote to a user-invoked skill only if real usage shows repeated invocation.
4. **Tool scope:** Focus on **Claude Code, Codex and `agy`** until P5 completes. The manifest stays compatible with Copilot and Gemini CLI (D3) for potential post-P5 adapters.
