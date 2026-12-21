# Playbook: Plan

> Adapted from pstack `skills/poteto-mode/playbooks/multi-phase-plan.md` and `skills/figure-it-out/SKILL.md` (MIT, Copyright (c) 2026 Lauren Tan) and mattpocock/skills `skills/productivity/grilling/SKILL.md` and `skills/engineering/to-tickets/SKILL.md` (MIT, Copyright (c) 2026 Matt Pocock); full notices in the plugin's `NOTICE` file.

**You own the plan, then run it slice by slice.** The plan is a checklist of vertical slices on disk, so any session and any tool can pick it up. Nothing is built before the operator's OK, and no session override skips that OK.

No shell → kds-mode **Work** step 4: no throwaway branches, no `git log`, no commits, never read inside `.git/`, runtime checks `not tested`, stop at the first slice whose `verify:` cannot run (step 10), and hand the operator the exact commands. Commits below are for store `repo`; a vault store commits only the code.

## Make the plan

1. **Skip check.** "plan first" always plans; "no plan" never does. Otherwise one or two files with an obvious approach → say "no plan, because …" and go to the task's playbook, or kds-mode **Work** when none fits.
2. **Ground.** Read the code and the state store first. Facts are your job, never the operator's: look them up (a subagent for a wide search). A choice an experiment can settle → try it on a throwaway branch or file and recommend from what you saw.
3. **Grill.** Interview the operator until you share one understanding. Map the decisions as a tree: each decision branches into the ones that hang off it. Each round, ask the whole frontier, every decision whose prerequisites are settled, and no question that depends on another one still open. Number each question, give your recommended answer, and word it so "yes" accepts it:

   ```
   **Q1 - <title>:** <question, with the options>
   → <recommended answer>
   ```

   Wait for the answers, recompute the frontier, ask the next round. Only decisions are the operator's: product, scope, preference, risk. When the answers leave no open decision, go straight to step 4; the OK comes at step 6. Skip the grill when the prompt already settles every decision or the operator says "no questions", and say so.
4. **Write `<store>/plans/<task>.md`** (`<task>` in kebab case):

   ```markdown
   # <Task> — plan

   ## Goal

   <the goal> · Done when: <a check that can fail>

   ## Decisions

   - <each grill answer, and each choice you settled by experiment, with its evidence>

   ## Slices

   - [ ] 1. <title>: <the user-visible behaviour you can demo when it is done>
     - waits on: <slice numbers, or —>
     - verify: <the command or the real-surface check, and what passing looks like>
   ```

   Slice rules: each slice is one thin end-to-end behaviour a user can see, cut through every layer the feature needs (storage, logic, interface, tests). Never one layer per slice (storage, then the CLI, then the API), even when the prompt lists layers: the first slice is the thinnest path through all of them (for example: add one task and see it listed, through storage and the CLI), and later slices widen it. Each slice is demoable on its own and fits one fresh context. Prefactoring means reshaping existing code so a slice is easy; it goes first, and it is never a new layer built ahead of a feature. Then the riskiest unknown. Ask of every slice "what can a user see when this is done?"; no answer, or only "tests pass", means a horizontal slice: recut it. A wide mechanical change (a rename across the codebase) is the exception: expand (add the new form beside the old), migrate callers in batches, then contract (delete the old form), each its own slice. No file paths or code in slices; they go stale. Tests alone do not verify a slice that has a real surface: drive the surface too.
5. **Point `## In progress`** in `<store>/state.md` at the plan by its store-relative path (`plan: plans/<task>.md, slice 0 of N, waiting for OK`), add a log entry, and commit the plan, the state and the log together (`docs(plan): plan <task>`).
6. **Stop for the OK.** Show the slices as a numbered list with what each demos and what it waits on, and ask: is each slice a user-visible behaviour through every layer, is the granularity right, are the waits-on edges real, should any slice merge or split? Edit until the operator approves. Execution starts only on an explicit go. On the go, set `## In progress` to `slice 1 of N, in progress` and commit it with any plan edits.

## Run the plan

7. **Pick the slice.** The first unticked slice whose waits-on are all ticked. Check the ticks against `git log` first. Commits landed for an unticked slice → run its `verify:` and tick it before going on. A ticked slice with no commits behind it → stop and report the drift.
8. **Break it down now, never earlier.** Under its checkbox, add `- breakdown:` with small sub-checkboxes, each one verifiable unit. A breakdown already there (a paused slice) → resume at its first unticked unit; do not rewrite it. Write no breakdown for later slices: that is guessing.
9. **Work each unit** under the matching task playbook, or kds-mode **Work** when none fits: state the hypothesis, make the smallest change, check it on the real artifact, keep it or revert it (`sequence-verifiable-units`). Tick each unit as it lands. A task playbook used for a unit returns here instead of running kds-mode **Close**.
10. **Close the slice.** Run its `verify:` line.
    - Pass → tick it `- [x]`, add `- done:` with the evidence and the commit subjects, update `## In progress` (`slice N of M done`), add a log entry, and commit.
    - Fail → fix it within the slice, or change the plan (step 11). The same failure after 2 fix cycles → stop and ask.
    - Cannot run (no shell, a denied command) or inconclusive → do not tick it. Record the units done and the `not tested` check under the slice, give the operator the exact `verify:` and commit commands, and stop. "Inconclusive" is not a pass.
11. **The plan was wrong** (a slice does not fit, a waits-on edge is wrong, a new fact) → edit the plan first, record why under `## Decisions`, and tell the operator. A changed goal or a new one-way decision → stop and ask.
12. **Between slices,** report the slice and stop for a go, unless the operator said to run the plan through ("run the plan", "run until done", "don't stop", "going to bed"). Then go on under `autonomous-run.md` in this folder (decision log included), still stopping for every kds-mode **Autonomy** stop. A new session opened with "continue" counts as the go for the next slice.
13. **All slices ticked** → check the Goal's done-when on the real product, clear the plan from `## In progress` (and delete `resume.md` if present), then kds-mode **Close**. The plan file stays as the record.

**Reply:** while planning, the grill round or the plan path with its numbered slices and a request for the OK. While running, the slice done, its evidence and commits, what changed in the plan, and the next slice.
