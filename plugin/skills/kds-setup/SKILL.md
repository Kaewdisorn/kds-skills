---
name: kds-setup
description: Once per user, picks a reasoning budget and a model per role for each installed tool, writes ~/.config/kds/config, then offers to record the current repo's proof command. Use when the user runs kds-setup or asks to configure kds models or budget.
disable-model-invocation: true
allowed-tools: Read
---

# kds-setup

> Adapted from pstack `skills/setup-pstack/SKILL.md` (MIT, Copyright (c) 2026 Lauren Tan; full notice in the plugin's `NOTICE` file).

Answer in the user's language; write files in English.

Write `~/.config/kds/config`, the user's machine-local config, which sets kds's model per role. Every kds playbook reads it and falls back to the defaults in step 6 when a line or the file is absent. The main chat has no line: it runs on the model the user picked in the tool. This skill does not set up a repo's `.kds/` state; `kds-mode` does that on its first run in a repo.

## Steps

### 1. Load adapters

Read `../../adapters/index.md` (relative to this file), match the running tool, and read its adapter. Also read the adapter of every other tool that a default or a current role line names. Each adapter gives `list_models` (how to list models) and `run_other_tool` (a one-line read-only headless call).

### 2. Detect available models

For each tool, run its `list_models` action. A tool that is not installed, not signed in, or has no adapter: mark every seat on it `unavailable` and go on. With no listing for a tool, ask the user to paste the model names they have.

Then confirm each model a role would use with that tool's one-line headless call (prompt: `Reply with the single word ok.`). A model counts as available only when that call succeeds: a listed name can still fail, for example for lack of usage credits. Say how many calls you will run before running them. If shell commands are denied, say so and mark those models `unconfirmed`. Never write a model you have not confirmed, unless the user confirms it in step 4. `inherit-parent` is always valid.

### 3. Load the current config

The defaults are the role lines in step 6. If `~/.config/kds/config` exists, read it: its `budget` and role lines are the current choices. Keep every non-role key (such as `vault_root`) as it is, and never print its value. A role line not in step 6 is from a retired role: drop it and say so. A file without a `# defaults:` line was written by hand: treat every value as the user's choice. When a later version changes the defaults, a value equal to an older default is replaced with the new one, and every other value stays. Tell the user which values you replaced.

### 4. Budget, map, and confirm

**(a) Ask for a budget.** Use the adapter's `ask_user` action with these exact options, and name the current budget when the file has one. With no file, say that `large` matches the defaults.

- `large — xhigh reasoning`
- `medium — high reasoning`
- `small — medium reasoning`

**(b) Apply it.** Start from the defaults; on a rerun keep any role the user changed (another tool, model, list or `inherit-parent`). Each role's target effort is its default effort lowered by the budget: `large` keeps it, `medium` lowers it one step, `small` two, on `xhigh > high > medium > low`. No role goes above `xhigh` or below `low`. Set every real value in the role, panel seats included, to its target:

- A value of the form `<tool>:<model>:<effort>`: replace the effort part.
- A tool whose model names carry the effort (for example `gemini-4-neon-xhigh`): swap that suffix. If that name is not in the step 2 list, use the same family's name with the highest effort at or below the target; with none, mark the role `needs a choice`.
- `inherit-parent` does not change.

**(c) Show and confirm.** Show every role with its value and a status: `confirmed`, `unconfirmed`, `needs a choice`, or `unavailable` (its tool cannot be reached). List each line step 3 dropped and each value it replaced. Ask whether to accept as is or change roles; offer the confirmed models at `xhigh` or below, plus `inherit-parent`. A panel role (`interrogate reviewers`) is a comma list with one seat per entry; it should span at least two model families. For an `unavailable` seat, ask whether to keep it for later (it is skipped at run time with one line) or remove it.

### 5. Validate

Every real value written is confirmed (or confirmed by the user in step 4) and at `xhigh` or below. A panel with fewer than two families after removing `unavailable` seats gets a one-line warning. If a chosen value fails, go back to step 4.

### 6. Write the file

Ask before writing: the file is outside the repo. Create `~/.config/kds/` if missing. Overwrite the whole file so reruns give the same result, keeping step 3's non-role keys. Shape (these role lines are the `defaults: 1` set, the same as `large`):

```
# kds user config, written by kds-setup. One line per role; delete a line to use the default.
# Value: <tool>:<model>[:<effort>], a comma list for a panel, or inherit-parent (the main chat's model).
# defaults: 1
budget: large
feature, refactoring: claude:opus:xhigh
bug-fix: claude:opus:xhigh
judgment and prose: claude:opus:xhigh
swarm workers: claude:sonnet:high
interrogate reviewers: claude:opus:high, agy:gemini-4-neon-xhigh
```

### 7. Confirm

Tell the user the file was written and that it applies to the next `kds-mode` run. Rerunning this skill updates it. Nothing is committed: the file is not in any repo.

### 8. Offer a proof command for this repo (optional)

Skip this step outside a git repo. If `.kds/config` already has a `verify:` line, report it and stop. Otherwise look for the scripted way this repo proves its behaviour: a test or check script in the build files, a test runner config, or the commands its CI runs. Offer once: "Record `<command>` as this repo's proof command, so agents can prove a change works before they call it done?" On yes, ask whether to run it once now to show it passes, then add `verify: <command>` to `.kds/config` (create the file with only that line if it is missing; never overwrite other lines). On no, move on without pushing. Do not commit; say which file changed.
