---
name: kds-setup
description: Once per user, picks a reasoning budget and a model per role for each installed tool, asks for the notes vault if there is one, writes ~/.config/kds/config, then offers to record the current repo's proof command. Use when the user runs kds-setup or asks to configure kds models or budget.
disable-model-invocation: true
allowed-tools: Read
---

# kds-setup

> Adapted from pstack `skills/setup-pstack/SKILL.md` (MIT, Copyright (c) 2026 Lauren Tan; full notice in the plugin's `NOTICE` file).

Answer in the user's language; write files in English.

Write `~/.config/kds/config`, the user's machine-local config, which sets kds's model per role. Every kds playbook reads it and falls back to the defaults in step 7 when a line or the file is absent. The main chat has no line: it runs on the model the user picked in the tool. This skill does not set up a repo's `.kds/` state; `kds-mode` does that on its first run in a repo.

## Steps

### 1. Load the current config

The defaults are the role lines in step 7. If `~/.config/kds/config` exists, read it: its `budget` and role lines are the current choices. Never print the value of `vault_root`, also when the user just typed it. Drop and report any other line that is not a step 7 role line, `budget`, `vault_root` or a `#` comment: this covers retired keys from older versions (`reviewer`, `review_tier_default`, `reviewer_tool`, `reviewer_model`, `worker_model`, `reviewer_effort`, `worker_effort`) and retired roles. A file with only `vault_root` came from a repo's setup: no choices yet, as with no file. Any other file without a `# defaults:` line was written by hand: treat every value as the user's choice. When a later version changes the defaults, a value equal to an older default is replaced with the new one, and every other value stays. Tell the user which values you replaced.

### 2. Load adapters

Read `../../adapters/index.md` (relative to this file), match the running tool, and read its adapter. Also read the adapter of every other tool that a default or a step 1 role line names. Each adapter gives `list_models` (how to list models) and `run_other_tool` (a one-line read-only headless call).

### 3. List available models

For each tool, run its `list_models` action. A tool that is not installed, not signed in, or has no adapter: mark every seat on it `unavailable` and go on. With no listing for a tool, ask the user to paste the model names they have. A listed name is a candidate, not yet confirmed: it can still fail, for example for lack of usage credits.

### 4. Budget, map, confirm by call, and show

**(a) Ask for a budget.** Use the adapter's `ask_user` action with these exact options, and name the current budget when the file has one. With no file, say that `large` matches the defaults.

- `large — xhigh reasoning`
- `medium — high reasoning`
- `small — medium reasoning`

**(b) Apply it, seat by seat.** Start from the defaults; on a rerun keep any role the user changed (another tool, model, effort, list or `inherit-parent`). A file with no `budget` line counts as `large`. A budget step is `large` 0, `medium` 1, `small` 2, on `xhigh > high > medium > low`, never above `xhigh` or below `low`. Work out each value, and each seat of a panel, on its own:

- A default value or seat, or a file value equal to the default lowered by the file's budget: its target is the default's effort lowered by the new budget's steps.
- Any other value or seat from the file (the user changed it): keep its effort when the budget stays the same; when it changes, move it by the difference in steps between the old and new budget (`medium` → `small` lowers one step, `small` → `large` raises two). This keeps reruns from lowering it again.
- A panel seat marked `unavailable` in step 3: leave it unchanged.
- A single-value role whose tool is `unavailable`: mark it `needs a choice` (it cannot be skipped at run time, and its default may be on the same tool).

Then set each value to its target:

- A value of the form `<tool>:<model>:<effort>`: replace the effort part with the target.
- A tool whose model names carry the effort (for example `gemini-4-neon-xhigh`): swap that suffix. If that name is not in the step 3 list, use the same family's name with the highest effort at or below the target; with none, mark it `needs a choice`.
- `inherit-parent` does not change.

**(c) Confirm by call.** Run the adapter's one-line check (prompt: `Reply with the single word ok.`) once for each distinct model in the mapped values, skipping `unavailable` seats, `needs a choice` values and `inherit-parent`. Say how many calls you will run before running them. A call that succeeds marks the model `confirmed`; a call that fails marks every value using it `needs a choice` and says why. If shell commands are denied, say so and mark those models `unconfirmed`. `inherit-parent` is always valid.

**(d) Show and confirm.** Show every role with its value and a status: `confirmed`, `unconfirmed`, `needs a choice`, or `unavailable` (its tool cannot be reached). List each line step 1 dropped and each value it replaced. Ask whether to accept as is or change roles; offer every step 3 candidate at `xhigh` or below, plus `inherit-parent`. Run the step (c) check on any model the user newly picks before accepting it. A panel role (`interrogate reviewers`) is a comma list with one seat per entry; it should span at least two model families. For an `unavailable` panel seat, ask whether to keep it for later (it is skipped at run time with one line) or remove it. A single-value role marked `needs a choice` must get an available model or `inherit-parent` before writing.

### 5. Vault folder

kds can keep a project's state in a private notes vault instead of the repo; `kds-mode` offers that per repo.

- `vault_root` is set → say that a vault folder is set, not where, and whether it is still there. Keep it unless the user asks to change it or it is gone.
- Not set → ask once: "Do you have a private notes vault, a folder that is best a git repo, where kds may keep project state? Give its full path, or skip." Skip → no line, and no second question.
- Check that a given folder exists with a read-only look. Missing → ask again; never create it, search for one or guess. Write `~` out in full.

### 6. Validate

Every value written is `confirmed`, or `unconfirmed` and accepted by the user in step 4(d), and at `xhigh` or below. Exempt from this check: `inherit-parent`, and an `unavailable` panel seat the user chose to keep. A single-value role is never written `unavailable` or `needs a choice`. Count the panel's families without its `unavailable` seats, kept or not: fewer than two gets a one-line warning. If a chosen value fails, go back to step 4(d).

### 7. Write the file

Ask before writing: the file is outside the repo. Create `~/.config/kds/` if missing. Overwrite the whole file so reruns give the same result, with a `vault_root: <absolute path>` line after `budget` when step 5 has one (show it to the user as `vault_root: (set)`). Shape (these role lines are the `defaults: 1` set, the same as `large`):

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

### 8. Confirm

Tell the user the file was written and that it applies to the next `kds-mode` run. Rerunning this skill updates it. Nothing is committed: the file is not in any repo.

### 9. Offer a proof command for this repo (optional)

Skip this step outside a git repo, and in the notes vault or a folder of it that is not a git repo of its own. If `.kds/config` already has a `verify:` line, report it and stop. Otherwise look for the scripted way this repo proves its behaviour: a test or check script in the build files, a test runner config, or the commands its CI runs. Offer once: "Record `<command>` as this repo's proof command, so agents can prove a change works before they call it done?" On yes, ask whether to run it once now to show it passes, then add `verify: <command>` to `.kds/config` (create the file with only that line if it is missing; never overwrite other lines). On no, move on without pushing. Do not commit; say which file changed.
