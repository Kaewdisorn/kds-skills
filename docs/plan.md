# kds-skills — plan

> Status: draft, updated 2026-12-20 · the current task list lives in `.kds/state.md`; this file holds what the repo is, the decisions, and the phases.

## 1. What this repo is

`kds-skills` is one plugin (`kds`) that installs into several coding agents: Claude Code, Codex and Antigravity (`agy`) first.

It gives any repo a way of working with AI agents that survives across sessions, machines and tools:

- **one entry** — the user runs `kds-mode`, picks a task, and the agent works it to its done-when on its own (D10, D16)
- **roles** — lead (talks with the user, picks, hands out), worker (one task on its own branch), reviewer (a different model family from the lead) · all playbooks inside `kds-mode`
- **engineering** — playbooks for plan, architecture, implement, debug, review and PR (D15)
- **state** — what is in progress, next, waiting on the user, decided · plain markdown any person or tool can read
- **guards** — optional git hooks and CI checks (secrets, force push, state format), the same whatever tool made the commit
- **safety** — reversible work goes ahead · irreversible work is asked first (D16)

## 2. Goals and non-goals

Goals:

- install once per user, use in every repo, in each supported tool
- work with nothing but a git repo · vault, hooks, CI and launchers are optional
- three user-invoked skills; everything else is a playbook loaded on demand
- measurable: an eval set, so each change shows whether it helped

Non-goals:

- copying skills from other packs (ideas only, written new)
- a new agent runtime or CLI
- tool-specific features in the core (a tool that lacks a step skips it with one line)

## 3. Decisions

| # | Decision | Why |
| --- | --- | --- |
| D1 | Ship as a plugin, installed at user level · fallback: copy `skills/` into the tool's user skills folder · never copy skills into each work repo | one source, updates by version, works in every repo |
| D2 | Repo `kds-skills`, plugin `name: kds` · skill names keep the `kds-` prefix (`kds-mode`, `kds-setup`, `kds-help`), so Claude Code shows `/kds:kds-mode` | a tool without a plugin prefix would otherwise show `/help` or `/setup`, which clash with built-in commands |
| D3 | One manifest set: `plugin/.claude-plugin/plugin.json` (explicit `skills` array) + `.claude-plugin/marketplace.json` at the repo root (source `./plugin`) | Codex falls back to `.claude-plugin/` and accepts a `skills` array; Copilot reads the same files · `agy` converts it on install (`docs/compat.md`) |
| D4 | No symlinks inside the plugin | Codex copies the plugin into its cache and drops symlinks |
| D5 | Skill and playbook text names no tool · a per-tool adapter (`adapters/<tool>.md`) maps tool names (subagent, todo list, ask the user) and says what is skipped · exception: a tool-specific frontmatter field is allowed when other tools ignore it, recorded in `docs/compat.md` (e.g. `allowed-tools: Read` for Claude Code) | same text in every tool |
| D6 | State has one format; where it lives is configurable: `store: repo` (default, `<repo>/.kds/`) or `store: vault:<path in vault>` (a private markdown vault) | works with nothing, scales to a private record |
| D7 | The repo's `.kds/config` names the store, never an absolute path · each machine's user config (`~/.config/kds/config`) holds its vault path | a public repo leaks no local path |
| D8 | A project set to `store: vault` whose vault is not found stops and asks · it never falls back to `.kds/` | otherwise state splits between two places |
| D9 | Config resolution: repo config → user config → defaults in the skill | runs with no config at all |
| D10 | Three user-invoked skills (`disable-model-invocation: true`): `kds-mode` (entry), `kds-setup` (once per repo, writes `.kds/`), `kds-help` (commands, loaded tool and plugin version, repo config; replaces a separate probe skill) · everything else is a playbook file inside `kds-mode`, never a skill · a user-invoked skill never calls another one | one entry, nothing to hide from the `/` menu, small context |
| D11 | This repo uses its own state format in `.kds/` (dogfooding) | the format is tested on real work from day one |
| D12 | Files in English · plain markdown, no tool-specific syntax (no wikilinks) | readable in any tool and in Obsidian |
| D13 | The repo is public: no secrets, IPs, host names, customer names, local paths or private notes in any file, `.kds/` included · private data goes to the user's private vault | everything committed here is published |
| D14 | Nothing is pushed without the user's OK | a push publishes |
| D15 | Engineering playbooks live in `kds-mode`: `plan`, `architecture`, `implement`, `debug`, `review`, `pr` · written new from ideas in pstack and mattpocock/skills · they use the same state, done-when and reviewer as the rest | the user works as an engineer; one entry and one state instead of a second pack |
| D16 | Autonomy: after the user picks a task, `kds-mode` writes a checkable done-when and works to it without asking · small reversible choices are made and logged with the reason · it stops and asks only for: done-when met (report), an irreversible step (push, publish, delete, deploy, tool or permission settings), a preference no experiment can settle, a dead end or repeated review failure · a pause leaves a `wip:` commit and a resume note in the state store | the user picks once; safety stays with the user |
| D17 | License: MIT | others may install, change and reuse it; same as the prior art |
| D18 | Shipped files live in `plugin/`; the repo root keeps the marketplace, docs, `.kds/` and agent instructions | an install gets only the plugin (no `.git/`, `.kds/`, `docs/`); root `CLAUDE.md` stays out of the plugin, so `validate --strict` passes |

## 4. Prior art

Ideas from pstack and mattpocock/skills (both MIT), written new: `docs/prior-art.md`. If any text is ever copied, keep its MIT notice.

## 5. Layout (target)

```
.claude-plugin/     marketplace.json            (source ./plugin)
plugin/             shipped (D18)
  .claude-plugin/   plugin.json
  skills/
    kds-mode/       SKILL.md  worker.md  playbooks/  references/
    kds-setup/      SKILL.md
    kds-help/       SKILL.md
  adapters/         claude.md  codex.md  agy.md
  LICENSE  README.md
guards/             hooks/  check script  ci/
tests/              lint/  evals/
docs/               plan.md  design.md  compat.md  prior-art.md
.kds/               this repo's own state
CHANGELOG.md  LICENSE  README.md  AGENTS.md  CLAUDE.md
```

Playbooks: `lead` (session start, pick, close), `worker`, `reviewer`, `handoff` / `pause`, `retro` · engineering per D15.

How a skill finds its own files: a path relative to its `SKILL.md` folder (works in Claude Code and `agy`, `docs/compat.md`); adapters and shared references must sit where that path reaches.

## 6. Phases

Each phase ends in a commit the user has seen. Sizes: `[tiny]` `[mid]` `[hard]`.

| Phase | Size | Work | Done when |
| --- | --- | --- | --- |
| P0 Skeleton | tiny | `README.md`, `LICENSE`, `.gitignore`, `plugin.json` + `marketplace.json`, a first `kds-help` skill that replies which tool and plugin version loaded it | `claude plugin validate .` passes |
| P1 Compatibility | mid | install in Claude Code (local path and GitHub), `agy`, Codex · record install command, command names, update behaviour, subagent support, how a skill finds its own folder | `docs/compat.md` has a row per tool with evidence |
| P2 Design | mid | `docs/design.md`: playbook format and routing, roles and hand-off, how the reviewer runs on another model family (a second tool from the command line, or the user hands it over), headless permission limits per tool, autonomy and stop list (D16), state format (`state.md`, `log/`, resume note, decision log), config (D6–D9), adapter contract and how a skill finds adapters and shared references, guard list | the user approves it |
| P3 CI and guards | mid | CI: `claude plugin validate .` and `claude plugin validate plugin --strict`, lint (frontmatter, file size caps, broken links, the plugin's `skills` array matches `plugin/skills/`), a scan for private data and secrets (D13) · `guards/`: the same checks as optional git hooks | CI green on main |
| P4 Core | hard | `kds-setup` and `kds-mode` with the `lead` playbook, `store: repo` · `kds-help` reports the store and the task in progress | a fresh repo goes from install to a closed session in each installed P1 tool (Codex once installed) |
| P5 Hand-off | hard | needs the P1 subagent and long-run tests · `worker`, `reviewer`, `handoff` / `pause`, `retro` playbooks, branch per task, autonomous run (D16), adapters | one task picked, worked to done-when and reviewed across two tools |
| P6 Engineering | hard | read the source skills in full, then write `plan`, `architecture`, `implement`, `debug`, `review`, `pr` (D15) | each playbook used on one real task |
| P7 Vault store | mid | `store: vault:…` (D6–D8), pull at start, commit and push at close | one project runs from a private vault on two machines |
| P8 Evals | mid | 5–10 real tasks, with no plugin / with plugin · measure done-when passed, user corrections, tokens, right playbook picked | a results table in `tests/evals/` |

## 7. Open questions

- Codex is not installed on the first machine yet: needed for P1.
- The D1 fallback (copy `skills/` only) leaves out `adapters/`: keep the fallback or drop it (P2).
- `kds-mode` in a repo with no `.kds/`: tell the user to run `kds-setup`, or share the setup steps as a reference both skills load (D10 forbids one calling the other).
- `retro` stays a playbook; promote it to a user-invoked skill only if it is used often.
- Support Copilot and Gemini CLI too, or only the three tools?
