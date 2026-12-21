# kds-skills — plan

> Status: updated 2026-12-20 · the current task list lives in `.kds/state.md`; this file holds what the repo is, the decisions, and the phases.

## 1. What this repo is

`kds-skills` is one plugin (`kds`) that brings pstack's way of working to several coding agents: Claude Code, Codex and Antigravity (`agy`) first. pstack is the model; mattpocock/skills fills what pstack lacks (D19).

- **one entry** — `kds-mode <task>`: it matches the task to a playbook, copies the steps into the todo list, and works to a checkable done-when (D10, D16)
- **setup once per user** — `kds-setup` picks the reasoning budget and a model per role, like `setup-pstack` (D21)
- **roles** — pstack's: the operator (the person), the main chat, workers that read `worker.md` first, review panels across model families (D20)
- **state** — what is in progress, next, waiting on the user · plain markdown any person or tool can read (D6)
- **guards** — optional git hooks and CI checks (secrets, force push, state format), the same whatever tool made the commit
- **safety** — reversible work goes ahead · irreversible work is asked first (D16)

## 2. Goals and non-goals

Goals:

- install once per user, use in every repo, in each supported tool
- work with nothing but a git repo · vault, hooks, CI and launchers are optional
- three user-invoked skills; everything else is a playbook loaded on demand
- measurable: an eval set, so each change shows whether it helped

Non-goals:

- features of one tool in the core (Cursor `/loop`, cloud agents, Bugbot): a tool that lacks a step skips it with one line
- a new agent runtime or CLI

## 3. Decisions

| # | Decision | Why |
| --- | --- | --- |
| D1 | Ship as a plugin, installed at user level · never copy skills into each work repo | one source, one install path, updates by version |
| D2 | Repo `kds-skills`, plugin `name: kds` · skill names keep the `kds-` prefix (`kds-mode`, `kds-setup`, `kds-help`), so Claude Code shows `/kds:kds-mode` | a tool without a plugin prefix would otherwise show `/help` or `/setup`, which clash with built-in commands |
| D3 | One manifest set: `plugin/.claude-plugin/plugin.json` (explicit `skills` array) + `.claude-plugin/marketplace.json` at the repo root (source `./plugin`) | Codex falls back to `.claude-plugin/` and accepts a `skills` array; Copilot reads the same files · `agy` converts it on install (`docs/compat.md`) |
| D4 | No symlinks inside the plugin | Codex copies the plugin into its cache and drops symlinks |
| D5 | Skill and playbook text names no tool · a per-tool adapter (`adapters/<tool>.md`) maps tool names (subagent, todo list, ask the user, model list) and says what is skipped · a tool-specific frontmatter field is allowed when other tools ignore it, recorded in `docs/compat.md` | same text in every tool |
| D6 | State has one format; where it lives is configurable: `store: repo` (default, `<repo>/.kds/`) or `store: vault:<path in vault>` (a private markdown vault) | works with nothing, scales to a private record |
| D7 | The repo's `.kds/config` names the store, never an absolute path · each machine's user config (`~/.config/kds/config`) holds its vault path, budget and models | a public repo leaks no local path |
| D8 | A project set to `store: vault` whose vault is not found stops and asks · it never falls back to `.kds/` | otherwise state splits between two places |
| D9 | Config resolution: repo config → user config → defaults in the skill | runs with no config at all |
| D10 | Three user-invoked skills (`disable-model-invocation: true`): `kds-mode` (entry; takes the task in the same message), `kds-setup` (once per user, D21), `kds-help` (which command, playbook or prompt fits; loaded tool and version) · everything else is a playbook or reference inside the plugin, never a skill · a user-invoked skill never calls another one | one entry, a small `/` menu, small context |
| D11 | This repo uses its own state format in `.kds/` (dogfooding) | the format is tested on real work from day one |
| D12 | Files in English · plain markdown, no tool-specific syntax (no wikilinks) | readable in any tool and in Obsidian |
| D13 | The repo is public: no secrets, IPs, host names, customer names, local paths or private notes in any file, `.kds/` included · private data goes to the user's private vault | everything committed here is published |
| D14 | Nothing is pushed without the user's OK | a push publishes |
| D15 | Playbooks follow pstack's set, by task type: `session-pickup`, `pause-safely`, `investigation`, `bug-fix`, `feature`, `refactoring`, `autonomous-run`, `opening-a-pr`, `plan` (D22), and `figure-it-out` when none fits · more are added one at a time · engineering gaps are filled from mattpocock/skills (`tdd`, `diagnosing-bugs`, `to-spec`, `to-tickets`) | the operator says the goal; the playbook holds the rigor |
| D16 | Autonomy: `kds-mode` restates the goal, writes a checkable done-when and works to it without asking · reversible choices are made and logged with the reason · it stops and asks only for: done-when met (report), an irreversible step (push, publish, delete, deploy, tool or permission settings), a preference no experiment can settle, a dead end or repeated review failure · "going to bed", "don't stop", "run until done" keep it going on reversible work · a pause leaves a `wip:` commit and a resume note in the state store | the operator picks once; safety stays with the operator (pstack's "never block on the human", minus irreversible steps) |
| D17 | License: MIT | others may install, change and reuse it; same as the prior art |
| D18 | Shipped files live in `plugin/`; the repo root keeps the marketplace, docs, `.kds/`, `ref/` and agent instructions | an install gets only the plugin; root `CLAUDE.md` stays out of the plugin, so `validate --strict` passes |
| D19 | pstack is the model for behaviour; mattpocock/skills fills what pstack lacks (multi-tool packaging, engineering skills) · unchanged copies of both live in `ref/` · text is adapted from them, not only the ideas: each adapted file names its source path and keeps the MIT notice (`plugin/NOTICE`) · Cursor-only parts move to adapters or are cut | pstack's wording is what makes it work; rewriting from ideas loses it |
| D20 | Roles are pstack's: the operator (the person), the main chat (owns the playbook, the todo list and every worker; reviews each diff itself), workers (`Read <path>/worker.md` is the first line of every kickoff; never ask the person), review panels (`interrogate`: models from other families try to break the diff) · config role names are pstack's, starting with `feature, refactoring`, `bug-fix`, `judgment and prose`, `swarm workers` (mechanical edits and every verification) and `interrogate reviewers` · a role is added only with the playbook that reads it · the main chat has no config line (it runs on the model the operator chose) | adapted playbooks read the same names; no translation layer |
| D21 | `kds-setup` works like `setup-pstack`: once per user it asks for a budget (`large`/`medium`/`small`), shows each role's model per tool, writes `~/.config/kds/config`, then offers once to record the current repo's proof command (`verify:` in `.kds/config`) · a value is `<tool>:<model>[:<effort>]` (defaults, budget rule and rerun rules in `docs/design.md` §5) · a model counts only after a one-line call to it succeeds · an unavailable panel seat is kept or removed at the operator's pick; a single-value role on an unavailable tool is `needs a choice` and blocks the write until replaced · a repo's `.kds/` is set up by `kds-mode` when missing (`references/setup-repo.md`), after confirmation | setup is about the person's models; repo state appears where it is needed |
| D22 | Planning is a `kds-mode` playbook (`plan`), not a fourth skill (D10) · `kds-mode` plans when the work spans several steps, files or layers, or must continue across sessions, or when the operator says "plan first"; it skips for 1–2 files with an obvious approach or when told "no plan", and always says which it chose and why · the playbook opens with a grill (mattpocock `grilling`): rounds of numbered questions, each with a recommended answer, only for decisions that are the operator's; facts are looked up and choices an experiment can settle are tried, never asked (pstack) · the grill is skipped when the prompt already settles the decisions or the operator says "no questions", and it says so · `grill-with-docs` (ADRs, glossary) is left out for now · the plan is `<store>/plans/<task>.md`: goal and done-when, the grill's answers under `## Decisions`, then a checklist of vertical slices (mattpocock `to-tickets`), each with what it demos, what it waits on and how it is verified (pstack `multi-phase-plan`) · it stops for the operator's OK before any slice starts · a slice is broken down only when it starts, under its own checkbox, never ahead (pstack `figure-it-out`); a slice found wrong updates the checklist first · a finished slice is ticked with evidence and committed · `## In progress` in `state.md` points at the plan and slice, so `session-pickup` opens it, finds the first unticked slice and checks it against `git log` before going on | a plan on disk survives context resets and reads the same in every tool; breaking down later slices early is guessing |

## 4. Prior art

pstack and mattpocock/skills (both MIT): `ref/` holds the copies, `docs/prior-art.md` maps what is taken, adapted or left out.

## 5. Layout (target)

```
.claude-plugin/     marketplace.json            (source ./plugin)
plugin/             shipped (D18)
  .claude-plugin/   plugin.json
  skills/
    kds-mode/       SKILL.md  worker.md  playbooks/
    kds-setup/      SKILL.md
    kds-help/       SKILL.md
  adapters/         index.md  claude.md  codex.md  agy.md
  references/       state-format.md  setup-repo.md  decision-log.md  principles/
  LICENSE  NOTICE  README.md
.github/workflows/ ci.yml
guards/             check.py  allowlist.txt  README.md  hooks/
ref/                pstack/  mattpocock-skills/  (third-party reference, not shipped)
tests/              evals/                      (P9, not created yet)
docs/               plan.md  design.md  compat.md  prior-art.md
.kds/               this repo's own state
LICENSE  README.md  AGENTS.md  CLAUDE.md
```

How a skill finds its own files: a path relative to its `SKILL.md` folder (works in Claude Code and `agy`, `docs/compat.md`); adapters and shared references must sit where that path reaches.

## 6. Phases

The redesign goes one command at a time. Each phase ends in a commit the user has seen. Sizes: `[tiny]` `[mid]` `[hard]`. Done: P0 Skeleton, P2 Design, P3 CI and guards, P4 Core (`kds` `0.1.0`, the older lead / worker / reviewer design that D19–D21 replace), P5 `kds-setup` (`0.2.0`).

| Phase | Size | Work | Done when |
| --- | --- | --- | --- |
| P6 `kds-mode` | hard | rewrite from `poteto-mode`: task in the same message, routing by task type, `worker.md`, the D15 playbooks, the `plan` playbook and `<store>/plans/` (D22), decision log, `interrogate` panel | one task per playbook worked to done-when on two tools, a diff reviewed by a panel seat on another tool, a planned task resumed from its plan in a new session |
| P7 `kds-help` | tiny | rewrite from `poteto-help`: find what the operator wants, answer that part, hand back a prompt to type | asked "which playbook for X" on two tools, gives the right prompt |
| P1 Compatibility (rest) | mid | Codex install and run · `auto`/`--sandbox`, worktree/background, `--effort`, long autonomous runs · one tool calling another headless as a panel seat | `docs/compat.md` covers each with evidence |
| P8 Vault store | mid | `store: vault:…` (D6–D8), pull at start, commit and push at close | one project runs from a private vault on two machines |
| P9 Evals | mid | 5–10 real tasks, with no plugin / with plugin, and with the main chat on two reasoning levels (it has no config line, D20) · measure done-when passed, operator corrections, tokens, right playbook picked | a results table in `tests/evals/` |

## 7. Open questions

- None open. Later options: Copilot / Gemini CLI adapters, more pstack playbooks (`perf-issue`, `hillclimb`, `prototype`, `babysit`, `shipping`) and their roles.
