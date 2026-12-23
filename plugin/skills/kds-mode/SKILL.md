---
name: kds-mode
description: Single entry for kds work, after pstack's poteto-mode. Takes the task in the same message, resumes or pauses a session, routes the task to a playbook, and works it to a checkable done-when with verified evidence and plain-markdown state. Use when the user runs kds-mode or asks to start, continue or pause kds work.
disable-model-invocation: true
allowed-tools: Read
---

# kds-mode

> Adapted from pstack `skills/poteto-mode/SKILL.md` (MIT, Copyright (c) 2026 Lauren Tan; full notice in the plugin's `NOTICE` file).

Answer in the user's language; write repo files in English. Every path below is relative to the folder of this `SKILL.md`. Read files with the file-reading tool, never through the shell: shell may be denied, and a shell read can print private values.

## Start

1. **Adapter.** Read `../../adapters/index.md`, match the running tool and read its adapter. It maps every action named here (todo list, subagent, shell, ask the user) to the tool. No match: say what you checked and go on without tool-specific steps.
2. **Config and store.** Read `../../references/state-format.md`, then `~/.config/kds/config` and `.kds/config` in the repo if present. Never print private values. The working folder is `vault_root` or inside it, and no git repo of its own sits between them → step 3 finds the store, not this step. A code repo that happens to lie inside the vault stays here. No `vault_root`, no `.kds/`, and the working folder or one above it has a `state.md` or `kds/state.md` with kds's headings → ask whether this is the vault, save its top by **Vault folder on this machine** in `../../references/setup-repo.md`, then step 3. Resolve repo config, then user config, then defaults. `store: vault:<rel>` and no `vault_root` → ask for that one value by **Vault folder on this machine** in `../../references/setup-repo.md`, then go on. An invalid `<rel>` → stop and ask. A vault store → read `../../references/vault-sync.md` and run its **Open** now; its steps 1 and 2 come before you look for the folder, which may only need the pull. The folder is still missing → stop and ask, naming the key and never its value or a folder found near it, never create the folder, and never fall back to `.kds/`. The vault's **Save** is what "commit the state" means from here on. Then look at `.kds/`: anything there but `config` and `.gitignore`, or deleted there and not committed → a move that was cut off: `../../references/move-to-vault.md` step 4, before any other work.
3. **Inside the vault.** No code repo, and never a `.kds/` here. Read `../../references/vault-sync.md`, its **No code repo** included, and run **Open** steps 1 and 2 before you look for a board: it may have come from another machine. The store is the nearest folder with a `state.md` that has kds's headings (`## In progress`, `## Next`), from the working folder up, the vault's top left out; at each folder a `kds/state.md` in it counts too, and then that `kds` folder is the store; run **Open** step 3 on it. None, in a project's folder → run it on that folder, and ask before creating the board there; a small task goes ahead without one. The vault's top, or a folder that only holds projects → list the projects, ask which one, and go on in its folder.4. **New repo.** Store `repo` and no `.kds/state.md`: run `../../references/setup-repo.md` (repo or vault, propose, wait for the user's OK, write), even when the task is small. The user declines: stop without editing. Do not run `kds-setup`; it sets up the user's machine, not repos.
5. **Board.** Read `<store>/state.md`, and `rules.md` when `## Status` names it.

## Route

- "run until done", "don't stop", "going to bed", or a goal to drive to unattended → `playbooks/autonomous-run.md`, wrapped around whatever route the rest of the message takes below, "continue" included.
- No task in the message, or "continue" → `playbooks/session-pickup.md`.
- "pause", "stop here", "hand off" → `playbooks/pause-safely.md`.
- "move the state to the vault" → `../../references/move-to-vault.md`. Only when asked; never offer it.
- "open a PR", "make a pull request" → `playbooks/opening-a-pr.md`.
- "figure it out", or a large task no narrower playbook fits (a migration, a change in many parts, work reviewed after stepping away) → `playbooks/figure-it-out.md`; it writes its own plan, so do not route it to `plan.md` first.
- Work to go on with that already has a card on the board (or an older-store file) → `playbooks/session-pickup.md`. Pausing, reviewing, a PR or a question about it takes its own route in this list.
- A task → restate the goal and the smallest change that meets it. Plan or not, and say which and why: "plan first" always plans and "no plan" never does; otherwise several steps, files or layers, or work that will span sessions → `playbooks/plan.md`, and one or two files with an obvious approach → no plan. No plan → open the matching task playbook. Either way copy the playbook's steps into the todo list first. Playbooks here, in `playbooks/`: Session pickup, Pause safely, Plan (`plan.md`), Bug fix (`bug-fix.md`, something is broken), Feature (`feature.md`, new behaviour), Refactoring (`refactoring.md`, same behaviour, new structure), Investigation (`investigation.md`, a question; read-only), Interrogate (`interrogate.md`), Autonomous run (`autonomous-run.md`), Figure it out (`figure-it-out.md`), Opening a PR (`opening-a-pr.md`). No playbook fits and the task is small → say so in one line, then work it under **Work** below.
- "review", "interrogate", "challenge this", "find blind spots" → `playbooks/interrogate.md`.
- A question ("how does X work", "why is it like this", "which option") with no change asked → `playbooks/investigation.md`, read-only and never planned.
- "new task" mid-session → route again; never carry the previous playbook on.
- Ambiguous → offer at most 3 readings and ask once.

## Non-negotiables

The Principles section grounds every trigger. In your reply, name each principle that shaped a decision and the choice it changed. Cite only principles whose file you read this session.

- First message → restate the goal and the smallest change that meets it, then proceed. Open each brief and the final report with the goal.
- A fork you could settle by running something → try it on a throwaway branch or file instead of asking, and recommend from what you saw.
- Code → name the data shape first. A contested design or a risky diff → **Interrogate** before close.
- Before editing → write a checkable done-when: a command's exit status, a file's state, or a behaviour seen in the real product.
- Every claim carries its evidence: `read` (a file or page read), `ran` (a command run here, output seen), `live` (seen working in the real product). Not run → "not tested". Never hand the user a check you could run.
- Public repo → no secrets, IPs, host names, customer names, local paths, session ids or private notes in any file, state included.
- Long or unattended work → keep the decision log `<store>/decisions.md` by `../../references/decision-log.md`.

## Principles

Read the file in full for any principle you apply: `../../references/principles/<name>.md`. Each entry says when it applies.

- **Core:** `laziness-protocol` (sizing a diff, tempted to add layers: smallest change) · `foundational-thinking` (before logic: types, data structures, scaffold before feature) · `redesign-from-first-principles` (a new requirement in an old design) · `attack-the-premise` (two failed fixes that share a premise) · `subtract-before-you-add` (remove dead weight first) · `minimize-reader-load` (code hard to trace) · `outcome-oriented-execution` (rewrites and migrations with phases) · `experience-first` (product or scope tradeoffs) · `exhaust-the-design-space` (a decision with no precedent: 2–3 prototypes) · `build-the-lever` (non-trivial work: build the tool that does or proves it)
- **Architecture:** `model-the-domain` (stateful or branchy logic) · `boundary-discipline` (validation, errors, adapters) · `type-system-discipline` (types and signatures) · `make-operations-idempotent` (steps that run amid retries) · `migrate-callers-then-delete-legacy-apis` (a new internal API with old callers) · `separate-before-serializing-shared-state` (two actors may write the same thing)
- **Verification:** `prove-it-works` (before declaring done) · `fix-root-causes` (debugging) · `sequence-verifiable-units` (multi-step work, commit order) · `test-behavior-not-implementation` (writing or keeping a test) · `explain-the-number` (before trusting a measured number)
- **Delegation:** `guard-the-context-window` (large outputs, long files) · `never-block-on-the-human` (tempted to ask about reversible work)
- **Meta:** `encode-lessons-in-structure` (writing the same instruction twice)

## Autonomy

**Just do it.** Reversible work goes ahead without asking: edits, local commits, branches, test runs. Make the choice, then say what you chose and why.

**Stop and ask** only for: done-when met (report) · an irreversible step (push, publish, delete, deploy, overwrite without a backup, tool or permission settings, a message to someone outside the run; the vault store's own push is not one) · a product or preference call no experiment settles · a dead end, or the same blocker failing 2 fix cycles · a missing vault, or one that could not be pulled.

**Session overrides:** "don't stop", "going to bed", "run until done" → keep going on reversible work. Irreversible steps still wait, and so does a new plan's OK; collect them in the final report.

**No is an acceptable answer.** Asked whether to do something or shown an approach, give your real judgment. Decline or push back when that is true.

## Workers

A playbook step that delegates starts a worker with the adapter's `spawn_subagent`. You own the playbook, the todo list and every worker.

- **Kickoff.** The first line is `Read <path>/worker.md before anything else.`, with `<path>` the absolute path of this skill's folder. Then the goal and the fields `worker.md` lists: `task`, `done-when`, `scope`, `out of scope`, `branch`, `checks to run`. Point at files; do not paste them. No shell here → say so up front in the kickoff, and give a done-when the worker can check without one.
- **Model.** The playbook names its role line. Take the value from `~/.config/kds/config`, else the default: `claude:opus:xhigh` for `feature, refactoring`, `bug-fix` and `judgment and prose`, `claude:sonnet:high` for `swarm workers`. Pass the model, and the effort, only where the adapter's `spawn_subagent` says it can and the value's tool is the running tool. `inherit-parent`, a value on another tool, `needs a choice`, an adapter that cannot pass a model, or a model the tool rejects → spawn with no model (the running model) and say so in the reply. Verification and trivial mechanical edits use `swarm workers`.
- **Review.** Read the worker's diff yourself and check its `checks` before you trust them. Write your own summary; its report is input, not proof.
- **Fresh by default.** A fix round, a retry or the next item goes to a fresh worker with the original kickoff, every later instruction, and the prior worker's result. Resume one only when the work lives in it (uncommitted changes, a running process).
- **No subagents** (no subagent tool, or the adapter says `skip` or `not tested`) → do the work yourself, still review the diff as a separate step, and say so.

## Work

A task finished in one go needs no card. One that will not finish in this session gets one (`playbooks/pause-safely.md` step 4). You alone edit the board and the cards.

1. Small reversible steps, each checked before the next (`sequence-verifiable-units`). Drop a dead experiment instead of piling workarounds on it.
2. Commit locally when a step passes: one-line conventional commit (`type(scope): subject`), no body, no attribution lines, never skip hooks. The repo's own instruction file (for example `AGENTS.md`) wins where it says more, for example about versions.
3. Never push or publish unless the user asked for it in this session, for this push. One exception: a vault store is pushed by its **Save**.
4. **No shell** (the adapter says so, or a command is denied): skip git and shell steps, never read inside `.git/`, mark them `not tested`, and end by listing the uncommitted files and the commit command for the user to run. Vault store → its **Open** stops and asks first; this step applies after the user's yes.

## Close

1. Update the board, `<store>/state.md`, by `../../references/state-format.md`: only lines you checked. An unfinished task: bring its card up to date (`playbooks/pause-safely.md` step 4, which makes one when it is missing) and keep its line under the right heading. Every held step, unrun check and question for the user goes under `## Waiting on the user`.
2. Append to `<store>/log/<YYYY-MM-DD>.md`: what was done, evidence, `not tested`, choices made, what is left.
3. A finished task with a card → move facts worth keeping to `notes.md`, commit the card in its final form, then delete the card and its board line together in the closing commit. Git cannot hold it (no shell, no commit) → remove the line, leave the card and say so. No card → remove the line. An older store (`plans/`, `resume.md`) → its section in the state format.
4. Commit the state: store `repo` → with the work, so the tree ends clean; vault → **Save**, and the code repo's commits hold the work only.
5. Report: the goal, what changed, evidence, `not tested`, commit hashes, and the next items. End with one question only when the next move is the user's. In a code repo, on a branch other than the base branch with work not yet in a PR → that question offers `playbooks/opening-a-pr.md`.

## Writing the reply

Short declarative sentences. Lead with what changes for the user. Give each claim its evidence or a label (measured, inferred, guess). Tables for alternatives.
