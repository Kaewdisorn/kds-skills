---
name: kds-build
description: Builds a small task until it works on the real product, then commits it locally; stops before any edit if it needs a plan. Use when the user runs kds-build with a task.
argument-hint: "<a task>"
disable-model-invocation: true
---

# kds-build

> Adapted from mattpocock/skills (MIT, Copyright (c) 2026 Matt Pocock) and pstack (MIT, Copyright (c) 2026 Lauren Tan); paths and notices in `NOTICE`.

Build what the user asked for and nothing beside it. Answer in the user's language; code and commit messages follow the repo. No task given → ask for it.

## 1. Look

1. Read the repo's own instructions (`AGENTS.md`, `CLAUDE.md`, contributing guide) and the code the task touches. They win.
2. Run `git status`. Changes already there are the user's: leave them, and note which files have them.
3. The task is several results that each work alone, or it leaves open a choice only the user can make (what it should do, data lost for good) → edit nothing, not even the clear part. Name the parts or the question, give `kds-plan <the task>`, and stop.
4. Run the project's tests once, before any edit: what fails now is not from your change.
5. Say in a few lines what will work when this is done, the check on the real product that will show it. Several steps → name every one of them, in order. Then go on without an OK.

A small choice the task leaves open → choose what fits the code around it, and name it in the reply. Docs in the repo that list what you change, such as the commands in a README, are part of the task.

## 2. Build, test first

The project has tests, and the behaviour shows through a public interface (a command, a route, an exported function) → one behaviour at a time:

1. Write one test where the project keeps its tests. Do not ask where.
2. Run it and see it fail because the behaviour is missing, not because of a typo.
3. Write the least code that makes it pass.

- Test through the interface, not the inside: the test must survive a rewrite of the code.
- Expected values come from the task or a worked example, never worked out the way the code does it.
- Fake only what is outside the project: the network, the clock.
- Never weaken a test to make it pass. The task changes what a test expects → change that test, and say so.

No tests in the project, or the behaviour has no interface a test can use → add no test setup. Step 3 is the check: say so in the reply.

## 3. Check it on the real product

First read your whole diff and take out what the task did not ask for. Then run the product the way its user does, and look at the output: the new behaviour, one edge of it, and something near it that must not change.

- Use throwaway data in a temp folder, never the user's own data. Stop what you started and remove what you made.
- Then run the whole test suite once, and the other checks the repo names.
- Something fails → fix the cause and run it again. It failed in step 1 too → leave it, say so, and go on.
- It cannot be run here → say "not tested" and why, and do not commit.

## 4. Commit

Only after step 3 passed. The user said not to commit → skip this step.

1. A file you changed also holds the user's own changes → do not commit, and say why: git would take their lines too.
2. Commit on the current branch, by the repo's rules for messages. The rules name none → write it like the last commits. No attribution line unless the repo asks for one.
3. Name your files in the commit: `git commit -m "<message>" -- <files>`, after `git add` of the new ones. Something the user had staged stays staged, and out of your commit.
4. A hook refuses → fix what it names if it is in your change, and do step 3 again. Else stop and say so. Never skip a hook.

Never push.

**Reply**, all of it in your last message: what works now · the command you ran on the real product and what it printed · the tests · the commit, or why there is none · choices you made, and anything left. Part of the task is not done → say in one line that `kds-vault save` records it.
