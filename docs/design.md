# Design

> Status: target design for the redesign (`docs/plan.md` D19–D22, phases P5–P7), updated 2026-12-21 · shipped `0.3.0`: `kds-setup` and `kds-mode` follow this design; `kds-help` still runs the older design until P7 · tool facts live in [compat.md](compat.md), with evidence tags from `AGENTS.md` (`read`, `ran`, `live`, `not tested`)

Each command is rewritten from its pstack counterpart in `ref/pstack/` (D19). This file says what kds keeps, changes or adds; the adapted text itself lives in `plugin/`.

---

## 1. Plugin layout and file lookup

All shipped files live under `plugin/` (D18).

```text
plugin/
  .claude-plugin/plugin.json
  skills/
    kds-mode/
      SKILL.md               # entry, from poteto-mode (P6)
      worker.md              # read first by every worker, from pstack worker.md (P6)
      playbooks/             # by task type (D15)
    kds-setup/SKILL.md       # once per user, from setup-pstack (P5)
    kds-help/SKILL.md        # from poteto-help (P7)
  adapters/                  # index.md, claude.md, codex.md, agy.md (D5)
  references/
    state-format.md          # state and config contract
    setup-repo.md            # repo .kds/ setup, loaded by kds-mode
    decision-log.md          # decisions.md rules for long runs
    principles/              # pstack principles, read on demand
  LICENSE  NOTICE  README.md
```

Lookup: every skill reads supporting files by a path relative to its own `SKILL.md` folder (`../../adapters/…`, `../../references/…`, `playbooks/<name>.md`) · works in Claude Code (local and version cache) and `agy` (installed copy) (`ran`).

Tool names appear only in `plugin/adapters/` (D5). An adapted pstack file swaps Cursor names (`Task`, `subagent_type`, `AskQuestion`, `/loop`, cloud agents) for adapter actions (§7), and its first line names its source path in `ref/pstack/`.

---

## 2. Roles (D20)

| Role | Who | Does |
| --- | --- | --- |
| operator | the person | owns the run; every worker works for the operator, not for the agent that wrote its kickoff |
| main chat | the chat that receives `/kds:kds-mode` | owns the playbook, the todo list and every worker · reviews each worker's diff and writes its own summary |
| worker | any agent the main chat starts | the first line of its kickoff is `Read <path>/worker.md before anything else.` · works one task on its own branch · never asks the person; makes reversible choices and says why · stops only for D16 irreversible steps |
| review panel | models from other families (`interrogate reviewers`) | read-only; try to break the diff; only findings a run proves are kept |

Worker kickoff and result (kds additions to pstack's `worker.md`):
- Kickoff: `task`, `done-when`, `scope`, `out of scope`, `branch`, `checks to run`. When the worker cannot read the plugin folder (another tool, headless), the kickoff embeds `worker.md` instead of pointing to it (`not tested`).
- Result: `status` (`done` | `blocked` | `wip`), `commits`, `checks` with `read`/`ran`/`live`, `not tested`, `decisions made`, `open questions`.

Panel seats:
- A seat on the same tool runs as a subagent. A seat on another tool runs that tool headless and read-only, with the command in its adapter (`run_other_tool`); check the model the tool reports, not the alias passed.
- Unreachable seat (tool missing, signed out, timeout) → skip it with one line. No seat reachable → print one self-contained review prompt (what changed, done-when, rules incl. D13, output format) for the operator to run elsewhere.
- Output: numbered findings `1. [blocker | should-fix | nit] <path>:<line> — <issue>. Fix: <change>.`, a D13 line (`D13: clean` or findings), and a verdict (`pass` | `fix-and-re-review` | `stop`).
- The same blocker failing 2 fix + review cycles → stop and ask (D16).

---

## 3. `kds-mode` routing (P6)

1. Resolve config and store (§5). Missing vault → stop and ask (D8). Store `repo` with no `.kds/state.md` → run `references/setup-repo.md` (propose, wait for confirmation, write).
2. No task in the message, or "continue" → `session-pickup`: read the state store, re-verify the claims it relies on (branch, last check), show `## Next` and `## Waiting on the user`. `## In progress` names a plan → open it, take the first unticked slice, check it against `git log`, break that slice down and go on.
3. A task in the message → restate the goal and the smallest change that meets it. Decide whether to plan (D22): several steps, files or layers, work that continues across sessions, or "plan first" → `plan` playbook: grill first (skippable, say why), then write the plan and stop for the operator's OK · 1–2 files with an obvious approach, or "no plan" → no plan · say which and why. Then match a playbook by task type (D15), copy its steps into the todo list, write a checkable done-when, and work. No playbook fits, or the work is large or unattended → `figure-it-out`.
4. "new task" → match again; never carry on the previous playbook.
5. A prompt can carry: the goal, the done check, the proof wanted, what is already known, real constraints ("repro first", "don't change code yet"). None is required.

---

## 4. Autonomy, pause and decision log (D16)

Work: small reversible steps, each checked with evidence (`read`/`ran`/`live`) · commit locally when a step passes (one-line conventional commit, no attribution, no skipped hooks) · drop dead experiments instead of piling workarounds.

Stop and ask only for: done-when met (report what changed, evidence, not tested, commit hashes) · an irreversible step (push, publish, delete, deploy, overwrite without backup, tool or permission settings) · a preference no experiment settles · a dead end or 2 failed cycles on one blocker · a missing vault (D8).

Session overrides ("going to bed", "don't stop", "run until done") keep going on reversible work; irreversible steps still wait, collected in the final report.

Pause (`pause-safely`): finish or back out of the current step · `wip: <task>` commit on the task branch · write `<store>/resume.md` (`task`, `branch`, `last_commit`, `done_when`, `verified`, `unverified`, `next_step`, `blockers`) · point `## In progress` at it. Resume (`session-pickup`): re-verify before trusting · clear `resume.md` when the task ends.

Decision log for long or unattended work: `<store>/decisions.md`, append-only `| ts | task | decision | why | evidence | result |`.

---

## 5. Config (D6–D9, D21)

`key: value` lines, `#` comments · readable with file tools alone (shell may be denied headless). Resolution: repo `.kds/config` → user `~/.config/kds/config` → skill defaults.

```text
# .kds/config (repo, committed, never an absolute path)
store: repo
verify: <command that proves the app works>
```

```text
# ~/.config/kds/config (user, machine-local, written by kds-setup)
# defaults: 1
vault_root: <local path to private vault>
budget: large
feature, refactoring: claude:opus:xhigh
bug-fix: claude:opus:xhigh
judgment and prose: claude:opus:xhigh
swarm workers: claude:sonnet:high
interrogate reviewers: claude:opus:high, agy:gemini-4-neon-xhigh
```

The block above is the `defaults: 1` set, the same as budget `large`.

Value: `<tool>:<model>[:<effort>]` · `<tool>` is an adapter name · `<model>` is what that tool's `--model` takes (Claude Code: an alias or full name; `agy`: a slug from `agy models`, effort included in the slug, so no third part) · `<effort>` is `low` \| `medium` \| `high` \| `xhigh`, passed as `--effort` · a panel is a comma list, one seat per entry · `inherit-parent` runs the role on the main chat's model.

| Role (D20) | Default | Why |
| --- | --- | --- |
| `feature, refactoring` | `claude:opus:xhigh` | pstack default for code roles |
| `bug-fix` | `claude:opus:xhigh` | same |
| `judgment and prose` | `claude:opus:xhigh` | same |
| `swarm workers` | `claude:sonnet:high` | mechanical edits and every verification; pstack uses a cheaper `high` seat here |
| `interrogate reviewers` | `claude:opus:high, agy:gemini-4-neon-xhigh` | two families, as pstack's panel · pstack's Fable seat is left out: `fable` needs usage credits on some accounts (`docs/compat.md`) |

Budget (pstack rule), per value and per panel seat: `large` keeps each default effort, `medium` lowers one step, `small` two, on `xhigh > high > medium > low`, never below `low` or above `xhigh` · for `agy` the slug changes (`gemini-4-neon-xhigh` → `gemini-4-neon-high` at `medium`); a slug that does not exist falls to the same family's next lower one · effort for a subagent inside the main chat's own tool is `not tested`; `--effort` applies to headless calls.

A model counts as available only after a one-line headless call to it succeeds (`docs/compat.md`: an alias can be listed and still fail) · a tool that is not installed makes its values `unavailable`: a panel seat is kept or removed at the operator's pick; a single-value role is "needs a choice" and blocks the write until replaced · never written silently.

| Key | Scope | Values | Default |
| --- | --- | --- | --- |
| `store` | repo | `repo` \| `vault:<relative path>` (no leading `/`, no `..`) | `repo` |
| `verify` | repo | a command or a short how-to | unset |
| `vault_root` | user | local path | unset |
| `budget` | user | `large` \| `medium` \| `small`: role defaults lowered 0 / 1 / 2 steps on `xhigh > high > medium > low`, never above `xhigh` | `large` |
| role lines (D20) | user | `<tool>:<model>[:<effort>]`, a list for panels, or `inherit-parent` | table above |
| `defaults` | user | version of the defaults the file was written from, so a rerun can tell old defaults from choices | written by `kds-setup` |

`kds-setup` (P5), adapted from `setup-pstack`:
1. Read the current user config, if any; keep the operator's choices and `vault_root`, replace old defaults, drop retired keys and roles, and say which · a value that differs from what its budget gives is the operator's choice: a rerun at the same budget keeps it, a new budget moves its effort by the step difference · a file with no `budget` line counts as `large`.
2. Load the adapters of the running tool and of every tool a role names; list each tool's models (`list_models`).
3. Ask for a budget and apply it seat by seat; confirm each resulting model with a one-line call (and any model the operator picks later); show every role with its status and confirm or change.
4. Validate, then write the whole file after asking (idempotent reruns). Never print private values back.
5. Offer once, for the current repo, to record `verify:` in `.kds/config` (ask before writing; skip outside a repo).

Missing vault (D8): `store: vault:<rel>` with `vault_root` unset or `<vault_root>/<rel>` absent → stop and ask; never fall back to `.kds/`, never create a vault silently.

---

## 6. State format

Plain markdown (D12). `<store>` is `<repo>/.kds/` (`store: repo`) or `<vault_root>/<path>/` (P8).

- `state.md` — current facts only, ≤ 80 lines, headings `## In progress`, `## Next` (size tags `[tiny]`/`[mid]`/`[hard]`), `## Waiting on the user`, `## Status`, `## Log`
- `log/<YYYY-MM-DD>.md` — append-only: what was done, evidence, decisions, what is left
- `plans/<task>.md` — one per planned task (D22): `## Goal` with done-when, `## Decisions` (the grill's answers, so a new session does not ask again), then `## Slices`, each `- [ ] <what it demos>` with `waits on:` and `verify:` lines · a slice's breakdown is written under it when it starts · ticked `- [x]` with evidence and the commit · kept after the task ends
- `resume.md` — only while a task is paused (§4)
- `decisions.md` — optional decision log (§4)

In a public repo the store holds no secrets, IPs, host names, customer names, local paths, session ids or private notes (D13).

---

## 7. Adapter contract (D5)

Each `plugin/adapters/<tool>.md` has five sections:

1. **Identity** — tool name, last tested version, a plain-text pointer to `docs/compat.md` (no relative link: `docs/` is not shipped).
2. **Actions** — maps each action to the tool, or `skip — <one-line fallback>`: `read_files`, `edit_files`, `run_shell`, `todo_list`, `ask_user`, `spawn_subagent`, `background_or_worktree`, `list_models`, `run_other_tool` (headless read-only command for a panel seat).
3. **Headless templates** — exact commands, argument-order quirks, output fields to check (e.g. reported model, timeout reason).
4. **Limits** — what is auto-denied, allowed frontmatter exceptions, and a ban on permission-bypass flags by default.
5. **Not tested** — actions not yet `ran`.

A skill reads `../../adapters/index.md`, then the matched file; unknown tool → say what was checked and continue without tool-specific steps.

---

## 8. Guards and CI

Rules live in `guards/check.py` and `guards/README.md`; CI in `.github/workflows/ci.yml` (`live`). Invariants: manifest `skills` matches `plugin/skills/`, no symlinks (D4), links stay inside `plugin/`, skill frontmatter (`kds-` prefix, `disable-model-invocation: true`), D13 scan (allowlist `guards/allowlist.txt`), version bump for shipped changes, one-line commit messages (`wip:` allowed), no force push.
