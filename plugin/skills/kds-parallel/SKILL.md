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

`ORCA_AGENT_SESSION_ID` is set → workers run in Orca: read [orca.md](orca.md) first. Else, even with Orca installed, use subagents.

## 1. Start

1. Read the repo's rules, project notes and the code involved. The branch is past the prompt's commit → say what changed. Uncommitted changes are the user's: leave them.
2. Make your own work folder outside the repo for specs, cases, `state.md` and what today's code prints.
3. Jobs with models are the user's OK, and go to workers. No model → do the job yourself if its spec would cost more than the work, else show one table and wait: cheap for long reading, normal for plain code, expensive for tangled work, another vendor's for the review. A model will not start → ask, never swap.
4. Ask all questions in one message, each with your advice and the project document and section behind it, or "none". Start what does not wait on them.

## 2. Specs

Each job gets a new worker, branch and worktree, at most 3 at a time. First set each one's files and the joining order. One that builds on another starts from its checked commit.

Before any code, write expected results and your own cases, unseen by workers.

A spec stands alone and leaves nothing to explore: goal, start commit, files it may edit, repo rules, names other jobs use, checks. Mark rules you made up. Add:

> Use `kds-build`; where it says stop or ask, report to me. No push, merge, server, vault or workers of your own; no AI credit unless the repo asks. Failed twice on one problem → stop; report what you tried, saw, and assumed both times. Else report the commit, check output, and tests run and skipped per folder.

A job is a bug, or a fix left one → read [bug.md](bug.md).

After the start, check each model, effort and start commit, write `state.md` (read it first after a compact), suggest `/compact`, and end your turn: no polling. Permission and trust questions go to the user, never around them. Only `kds-vault save` changes the vault.

## 3. Check

A report is not evidence. Read the diff, run your cases, and undo each new condition in a copy to see a test fail. A skipped test did not run. One script runs all checks, printing a summary and failures. A small fix gets the checks it touches.

- Faults → a new worker in the same worktree, with the spec, last report and fix list. The same worker only for a small fix right after its report, or work hard to move.
- Failed twice on one problem → test what both tries assumed, then a new worker on the expensive model; tell the user. Fails too → stop that job and ask; others go on.
- Before a job's third round, tell the user what is left and why.

## 4. Join and review

1. Join the branches on a new one in its own worktree. Run all tests and your cases.
2. Once, do [kds-review](../kds-review/SKILL.md) on `<start>..<joined>` with the prompt's model. Take out what that vendor must never see. Add to the brief where being wrong costs most and the rules you made up. Empty answer → the same model once more. Empty again or no quota → no other model: say so and wait.
3. Fix what is proven, test first, wherever it repeats. Undo each fix to see its test fail, run all tests. No second review.

## 5. Report

Short: each job done or not, with measured numbers; what was simulated or seen for real; findings and their outcome; what the reviewer did not see; what is untested; what the user must decide, advised as in step 1.

Then ask whether to merge the joined branch, naming its jobs, and to push. Do only what the answer covers, then delete only your own worktrees and branches whose work was merged.
