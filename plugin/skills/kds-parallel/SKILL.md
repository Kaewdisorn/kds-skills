---
name: kds-parallel
description: Manages parallel workers, checks what they did, has it reviewed once and reports; merges or pushes only after the answer. Use on kds-parallel.
argument-hint: "<jobs, their models, decisions>"
allowed-tools: Read
disable-model-invocation: true
---

# kds-parallel

> Adapted from pstack and mattpocock/skills (MIT); see `NOTICE`.

Workers write, you check, the user decides. Answer in the user's language. No jobs in the prompt or a plan it names → ask.

Read [context.md](context.md) now, to keep your context small. `ORCA_AGENT_SESSION_ID` is set → workers run in Orca: read [orca.md](orca.md). Else use subagents, even with Orca installed.

## 1. Start

1. Read the repo's rules, project notes and code involved. The branch is past the prompt's commit → say what changed. Leave the user's uncommitted changes.
2. Make your own work folder outside the repo for specs, cases, `round.md` and what today's code prints.
3. Models go by role: reading, coding, hard, review. Jobs with a model or a role are the user's OK, and go to workers. Neither → a few lines whose spec costs more than the work are yours, any other gets a role. A role has no model → read [roles.md](roles.md). A model will not start → ask, never swap.
4. Ask all questions in one message, each with your advice and the project document and section behind it, or "none". Start what does not wait on them.

## 2. Specs

Each job gets a new worker, branch and worktree, at most 3 at a time. First set each one's files and the joining order. One that builds on another starts from its checked commit. Many separate parts in a job → split it, same model; tell the user.

Before any code, write expected results and your own cases, unseen by workers.

A spec stands alone and leaves nothing to explore: goal, start commit, files it may edit, repo rules, names other jobs use, checks. Mark rules you made up. Add:

> Use `kds-build`; where it says stop or ask, report to me. No push, merge, server, vault or workers of your own; no AI credit unless the repo asks. Long output goes to files outside the repo. Commit each part that passes. Failed twice on one problem → stop; report what you tried, saw, and assumed both times. Else report the commit, check output, and tests run and skipped per folder.

A job is a bug, or a fix left one → read [bug.md](bug.md).

After the start, check each model, effort and start commit, and end your turn: no polling. At each wait, then and after every checked job, update `round.md` and give a `/compact` line that names it, even with the user away. After a compact, first read it and `context.md`. Permission and trust questions go to the user, never around them. Only `kds-vault save` changes the vault.

## 3. Check

A report is not evidence. Read the diff, run your cases, and undo each new condition in a copy to see a test fail. A skipped test did not run. A small fix gets the checks it touches.

Faults, or a worker that failed twice → read [fixes.md](fixes.md) first: mostly a new worker, same worktree.

## 4. Join and review

1. Join the branches on a new one in its own worktree. Run all tests and your cases.
2. Once, do [kds-review](../kds-review/SKILL.md) on `<start>..<joined>` with the prompt's model. Take out what that vendor must never see. Brief it on where being wrong costs most and the rules you made up. Empty answer → the same model once more. Empty again or no quota → say so and wait, no other model.
3. Fix what is proven, test first, wherever it repeats. Undo each fix to see its test fail; run all tests. No second review.
4. Slow checks (containers, speed) are yours: once, after the fixes, nothing else running.

## 5. Report

Short: each job done or not, with measured numbers; what was simulated or seen for real; findings, their outcome; what the reviewer did not see; what is untested; what the user must decide, advised as in step 1.

Then ask whether to merge the joined branch, naming its jobs, and to push. Do only what the answer covers, then delete only your own merged worktrees and branches.
