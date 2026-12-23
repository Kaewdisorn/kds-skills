---
name: kds-help
description: Points the user to the kds command, playbook or prompt that fits what they want, and how to set kds up or fix a run, after pstack's poteto-help. Answers with a prompt to type and starts no work. Use when the user runs kds-help or asks how to use kds, which playbook fits a task, or whether kds is installed.
disable-model-invocation: true
allowed-tools: Read
---

# kds-help

> Adapted from pstack `skills/poteto-help/SKILL.md` (MIT, Copyright (c) 2026 Lauren Tan; full notice in the plugin's `NOTICE` file).

Answer in the user's language. Read only: open each file whole, by its path, with the file-reading tool; search and listing tools may be denied on plugin files and outside the repo. Run no shell command, change no file. Never print private values (such as `vault_root`). A plugin file that fails to read → say which file and answer from the rest; a missing config or state file is a fact to use, not an error. Every path below is relative to the folder of this `SKILL.md`.

Answer the user's question about kds, hand them a prompt they can type, and link the file the answer came from. Do not start the work: the user asked how, and a `kds-mode` run spends real tokens, so let them send the prompt. A message that asks for work ("fix this bug", "use kds to add X") gets the same answer: the `kds-mode` prompt for that task, to type. A setup request ("set up my models") gets `/kds:kds-setup` to type. Never run `kds-mode`, `kds-setup` or a playbook from here; one user-invoked skill never runs another.

This file maps questions to the files that hold the answers. Those files own the details: read the file you route to before you quote it, and trust it when it disagrees with this map. They sit in the installed plugin, which the user may not open, so link the public copy: `https://github.com/Kaewdisorn/kds-skills/blob/main/plugin/` followed by the path inside the plugin (for example `skills/kds-mode/playbooks/bug-fix.md`). `main` can be newer than the installed version.

First read `../../adapters/index.md`, then the running tool's adapter, and `../../.claude-plugin/plugin.json`: they give the tool, its command prefix and limits, and the plugin version for the status line. Then read `.kds/config` and `.kds/state.md` in the current repo for the `repo:` part: a `store: vault:…` line → `set up, store: vault:…` · `.kds/state.md` present → `set up, store: repo` · no `.kds/`, and the working folder is inside `vault_root` or has a `state.md` with kds's headings → `vault folder, no code repo` · otherwise `not set up`. Commands here are written with the `/kds:` prefix; use the prefix the adapter gives.

## Find out what they need

Infer the need from the message and the conversation. A named situation ("which playbook for a bug?") goes straight to its section. Still unclear → ask one multiple-choice question, then answer only the section picked:

- Get set up
- Start a task with `kds-mode`
- Pick a playbook
- Fix a run that went wrong

Check the state that changes the answer, and mention it only when it does (in a vault folder with no code repo the last two do not apply):

- No `~/.config/kds/config`, or one with only `vault_root` → `kds-setup` has not run for this user, so every role uses its default model. When the user is new or the question is about setup, cost or models, add one line: run `/kds:kds-setup` once.
- No `.kds/state.md` in the current repo and no `store: vault:…` line in `.kds/config` → the first `kds-mode` run asks where the state lives (`.kds/` in the repo, or a folder in a private notes vault) and waits for an OK.
- No `verify:` line in `.kds/config` and the question is about proving a change works → `kds-setup` offers to record the repo's proof command, or the prompt can state the check.

## Get set up

1. Install: the README at `https://github.com/Kaewdisorn/kds-skills#install` has the install commands for each supported tool.
2. Run `/kds:kds-setup` once per user. It asks for a reasoning budget, shows a model for each role, asks for a notes vault folder if there is one, writes `~/.config/kds/config`, then offers once to record the current repo's proof command. Read `../kds-setup/SKILL.md` before you quote it.
3. Start a real task with `/kds:kds-mode`, a goal, and a check that can pass or fail.

Installing changes nothing until the user types a command: all three are user-invoked. Offer to word the first prompt with them, per `references/prompts.md`.

Cost: the tokens go to workers and review panels. Rerun `/kds:kds-setup` with a smaller budget or cheaper models · a role set to `inherit-parent` runs on the main chat's model, which saves tokens when that model is cheaper · a shorter `interrogate reviewers` list runs fewer seats, one per entry (one seat loses the other-family check) · save `kds-mode` for work that needs rigor.

## Start a task with `kds-mode`

`/kds:kds-mode <task>` takes the task in the same message, matches it to a playbook, copies the playbook's steps into the todo list, and works to a checkable done-when. With no task, or "continue", it picks up from the state store (`.kds/state.md`, or the vault the repo's `.kds/config` names). A good prompt states the goal and how to tell it is done; it does not list steps. Read `references/prompts.md` before you help word one.

- Several steps, files or layers, or work across sessions → it writes a plan and stops for an OK before building · "plan first" always plans, "no plan" never does
- "new task" mid-chat → it routes again instead of carrying on the last playbook
- "pause" → a `wip:` commit and the next step in the task's card · "continue" in a new session resumes
- To see all work → open `.kds/state.md`: one line per task, its heading is its status, details in `.kds/tasks/<task>.md`
- "move the state to the vault" → moves this repo's `.kds/` into the private vault once, after an OK; the old files go only after the vault is pushed. There is no move back
- No code repo (notes, documents, planning) → open the tool in the project's folder in the vault and type the task: the board is that folder's `state.md`
- "run until done", "going to bed" → it keeps going on reversible work · pushes, deletes and other irreversible steps still wait for the user, and so does the OK on a new plan · for unattended multi-step work say "figure it out", or approve the plan first and then say "run the plan"

## Pick a playbook

Playbooks are step lists inside `kds-mode`, not commands. Describing the task picks one; a phrase can name one. Read the Route section of `../kds-mode/SKILL.md` and the playbook file in `../kds-mode/playbooks/` before you name it, and give one prompt.

Close calls:

- `plan` breaks a multi-step task into slices and stops for an OK · `figure-it-out` runs one large or unattended change by itself and writes its own plan
- `investigation` answers a question and changes nothing · `bug-fix` repairs something broken, failing test first
- `feature` adds behaviour · `refactoring` keeps behaviour and changes structure
- `interrogate` has models from other families try to break a diff · `kds-mode` already reviews each worker's diff itself
- `autonomous-run` wraps any other route ("run until done") · `session-pickup` and `pause-safely` resume and stop one

Principles are one-rule files `kds-mode` reads and cites. The user steers with the name, as in "apply prove-it-works: show me the real output". The Principles section of `../kds-mode/SKILL.md` lists them.

Not in kds: pstack's other skills (`/how`, `/why`, `/arena`, `/swarm`, `/blast-radius`, `/reflect`, …) and Cursor features (`/loop`, Custom Modes, Bugbot). Questions about how or why code works go to `investigation`; resuming earlier work goes to `session-pickup`.

## Fix a run that went wrong

| Symptom | Fix |
| --- | --- |
| A question got treated as the next step of the last task | Say "new task", or start a new chat. |
| A new model choice had no effect | `kds-mode` reads `~/.config/kds/config` when it starts: start the next task with `/kds:kds-mode`. The main chat has no config line: it runs on the model picked in the tool. A worker runs on the main chat's model when its role is `inherit-parent`, names another tool, or the tool rejects the model, or when the adapter cannot pass a model or has no subagents; the run's reply says which. |
| Runs cost more than expected | See the cost paragraph under Get set up. |
| The reply claims success without proof | Ask for the real command output or the behaviour seen. That is the prove-it-works principle. |
| It stops to ask about reversible work | Say "don't stop", or pre-answer the question in the prompt. It still stops for irreversible steps and for a new plan's OK. |
| It stopped and asked about a vault | `.kds/config` says `store: vault:…` but this machine has no `vault_root`, or the project's folder is not in the vault. It never falls back to `.kds/`. No `vault_root` → give it the vault's full path; it saves it and goes on. Folder missing → pull the vault, or fix the `store:` line. |
| It stopped because the vault could not be pulled | The state may be older than on your other machine. Allow `git`, get online or settle the diverged vault, then start again, or tell it to go on with the state as it is. |
| It made no commits and marked checks `not tested` | The tool had no shell, or shell commands were denied. Commit the uncommitted files it listed with the command it gave, and run the checks yourself. |
| `/kds-help` does nothing | Type it with the prefix the adapter gives (`/kds:kds-help` where the tool has a plugin prefix), and check the plugin is installed. |

`references/prompts.md` has one-line steers for a run that drifts.

## Reply

Lead with the answer. Give at most one example prompt in a code block, adapted from `references/prompts.md` when one fits, then the public link to the file the answer came from. Keep it short unless the user asked for the whole map. End with one status line, from files you read:

```
kds <version from ../../.claude-plugin/plugin.json, or "unknown"> · <tool, from the adapter match, or "unknown"> · repo: <set up, store: repo | set up, store: vault:… | vault folder, no code repo | not set up>
```
