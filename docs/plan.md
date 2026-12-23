# kds-skills — plan

> What this repo is, the decisions, and the phases · current tasks: `.kds/state.md` · open it when a task touches a decision, not at every session start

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
| D6 | State has one format; where it lives is configurable: `store: repo` (default, `<repo>/.kds/`) or `store: vault:<path in vault>` (a project folder in a private markdown vault, laid out exactly like `.kds/`) | works with nothing, scales to a private record |
| D7 | The repo's `.kds/config` names the store, never an absolute path · each machine's user config (`~/.config/kds/config`) holds its vault path, budget and models | a public repo leaks no local path |
| D8 | A project set to `store: vault` whose vault is not found stops and asks · it never falls back to `.kds/` · only the setup of a new repo creates a project folder in the vault, after an OK | otherwise state splits between two places |
| D9 | Config resolution: repo config → user config → defaults in the skill | runs with no config at all |
| D10 | Three user-invoked skills (`disable-model-invocation: true`): `kds-mode` (entry; takes the task in the same message), `kds-setup` (once per user, D21), `kds-help` (which command, playbook or prompt fits; loaded tool and version) · everything else is a playbook or reference inside the plugin, never a skill · a user-invoked skill never calls another one | one entry, a small `/` menu, small context |
| D11 | This repo uses its own state format in `.kds/` (dogfooding) | the format is tested on real work from day one |
| D12 | Files in English · plain markdown, no tool-specific syntax (no wikilinks) | readable in any tool and in Obsidian |
| D13 | The repo is public: no secrets, IPs, host names, customer names, local paths or private notes in any file, `.kds/` included · private data goes to the user's private vault | everything committed here is published |
| D14 | Nothing is pushed without the user's OK · one exception: the vault store (D24) | a push publishes; a private vault that is not pushed leaves the next machine with old state |
| D15 | Playbooks follow pstack's set, by task type: `session-pickup`, `pause-safely`, `investigation`, `bug-fix`, `feature`, `refactoring`, `autonomous-run`, `opening-a-pr`, `plan` (D22), and `figure-it-out` when none fits · more are added one at a time · engineering gaps are filled from mattpocock/skills (`tdd`, `diagnosing-bugs`, `to-spec`, `to-tickets`) | the operator says the goal; the playbook holds the rigor |
| D16 | Autonomy: `kds-mode` restates the goal, writes a checkable done-when and works to it without asking · reversible choices are made and logged with the reason · it stops and asks only for: done-when met (report), an irreversible step (push, publish, delete, deploy, tool or permission settings), a preference no experiment can settle, a dead end or repeated review failure · "going to bed", "don't stop", "run until done" keep it going on reversible work · a pause leaves a `wip:` commit and the next step in the task's card | the operator picks once; safety stays with the operator (pstack's "never block on the human", minus irreversible steps) |
| D17 | License: MIT | others may install, change and reuse it; same as the prior art |
| D18 | Shipped files live in `plugin/`; the repo root keeps the marketplace, docs, `.kds/`, `ref/` and agent instructions | an install gets only the plugin; root `CLAUDE.md` stays out of the plugin, so `validate --strict` passes |
| D19 | pstack is the model for behaviour; mattpocock/skills fills what pstack lacks (multi-tool packaging, engineering skills) · unchanged copies of both live in `ref/` · text is adapted from them, not only the ideas: each adapted file names its source path and keeps the MIT notice (`plugin/NOTICE`) · Cursor-only parts move to adapters or are cut | pstack's wording is what makes it work; rewriting from ideas loses it |
| D20 | Roles are pstack's: the operator (the person), the main chat (owns the playbook, the todo list and every worker; reviews each diff itself), workers (`Read <path>/worker.md` is the first line of every kickoff; never ask the person), review panels (`interrogate`: models from other families try to break the diff) · config role names are pstack's, starting with `feature, refactoring`, `bug-fix`, `judgment and prose`, `swarm workers` (mechanical edits and every verification) and `interrogate reviewers` · a role is added only with the playbook that reads it · the main chat has no config line (it runs on the model the operator chose) | adapted playbooks read the same names; no translation layer |
| D21 | `kds-setup` works like `setup-pstack`: once per user it asks for a budget (`large`/`medium`/`small`), shows each role's model per tool, asks for the notes vault's folder if there is one, and writes `~/.config/kds/config`, then offers once to record the current repo's proof command (`verify:`) · a value is `<tool>:<model>[:<effort>]` · a model counts only after a one-line call to it succeeds · a repo's `.kds/` is set up by `kds-mode` when missing, after confirmation | setup is about the person's models; repo state appears where it is needed |
| D22 | Planning is a `kds-mode` playbook (`plan`), not a fourth skill (D10) · it opens with a grill (mattpocock `grilling`) for decisions that are the operator's; facts are looked up, never asked · the plan is the task's card (D25): a checklist of vertical slices (mattpocock `to-tickets`) · nothing is built before the operator's OK · a slice is broken down only when it starts · ADRs and a glossary are left out for now | a plan on disk survives context resets and reads the same in every tool; breaking down later slices early is guessing |
| D23 | A project has one store, never a synced copy · private or team work, or a public repo with private notes: the vault · otherwise `.kds/` · changing store is a one-time move into the vault, a step in `kds-mode` run only when asked for, not a convert skill | two copies drift, and an agent then continues from the wrong one |
| D24 | The vault is only the record: kds brings no branch rules to it · it works on the branch the vault is on: pull at the start, commit only the project's own files, push without asking · a pull that did not happen, a conflict or a failing hook stops and asks, never force, never skip a hook · code repos keep D14 | agents on any machine continue from the same state with the least process |
| D25 | State is a board and cards: `state.md` holds one line per task, its heading is the status (about 2 KB, at most 7 under `## Next`) · `tasks/<task>.md` holds all that is needed to go on (`## Now`, `## Decisions`, `## Steps`, about 6 KB) and replaces `plans/` and `resume.md` · status is never repeated in the card · a finished card is deleted · stores with `plans/` and `resume.md` are still read, and converted only after an OK | people see all work on one page; an agent reads two short files, not the history |

## 4. Prior art

pstack and mattpocock/skills (both MIT): `ref/` holds the copies, `docs/prior-art.md` maps what is taken, adapted or left out.

## 5. Layout

```
.claude-plugin/     marketplace.json            (source ./plugin)
plugin/             shipped (D18)
  .claude-plugin/   plugin.json
  skills/
    kds-mode/       SKILL.md  worker.md  playbooks/
    kds-setup/      SKILL.md
    kds-help/       SKILL.md  references/prompts.md
  adapters/         index.md  claude.md  codex.md  agy.md
  references/       state-format.md  setup-repo.md  vault-sync.md  move-to-vault.md  decision-log.md  principles/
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

Each phase ends in a commit the user has seen. Sizes: `[tiny]` `[mid]` `[hard]`. Done: P0 Skeleton, P2 Design, P3 CI and guards, P4 Core, P5 `kds-setup`, P6 `kds-mode`, P7 `kds-help`.

| Phase | Size | Work | Done when |
| --- | --- | --- | --- |
| P1 Compatibility (rest) | mid | Codex install and run · `auto`/`--sandbox`, worktree/background, `--effort`, autonomous runs longer than one headless call · `agy` or Codex calling another tool headless as a panel seat (Claude Code calling `agy` works) | `docs/compat.md` covers each with evidence |
| P8 Vault store | hard | D23–D25 · card: `.kds/tasks/vault-store.md` | one real project is opened, closed and continued on a second machine through the vault, with no state left in its code repo |
| P9 Evals | mid | 5–10 real tasks, with no plugin / with plugin, and with the main chat on two reasoning levels (it has no config line, D20) · measure done-when passed, operator corrections, tokens, right playbook picked | a results table in `tests/evals/` |

## 7. Open questions

- None open. Later options: Copilot / Gemini CLI adapters, more pstack playbooks (`perf-issue`, `hillclimb`, `prototype`, `babysit`, `shipping`) and their roles.
