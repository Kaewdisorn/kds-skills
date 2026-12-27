---
name: kds-build
description: Builds a small task or the next slice of a plan until it works on the real product, then commits it locally; stops before any edit if it needs a plan. Use when the user runs kds-build.
argument-hint: "<a task> | <a card or slice>"
allowed-tools: Read
disable-model-invocation: true
---

# kds-build

> Adapted from mattpocock/skills (MIT, Copyright (c) 2026 Matt Pocock) and pstack (MIT, Copyright (c) 2026 Lauren Tan); paths and notices in `NOTICE`.

Build what the user asked for and nothing beside it. Answer in the user's language; code and commit messages follow the repo.

A plan, card or slice is named or in this chat, or no task → read [plan.md](plan.md) first; it wins over step 1.3. No plan → ask for a task.

## 1. Look

1. Read the repo's own instructions (`AGENTS.md`, `CLAUDE.md`, contributing guide) and the code the task touches. They win.
2. Run `git status`. Changes already there are the user's: leave them, and note which files have them.
3. The task is several results that each work alone, or it leaves open a choice only the user can make (what it should do, data lost for good) → edit nothing, not even the clear part. Name the parts or the question, give `kds-plan <the task>`, and stop.
4. Run the project's tests once, before any edit: what fails now is not from your change.
5. Before your first edit, write a short note to the user: what will work, each step in order if it has more than one part, and the real check. Go on without an OK.

A small choice the task leaves open → choose what fits the code around it, and name it in the reply. Docs that list what you change, such as a README's commands, are part of the task.

## 2. Build, test first

The project has tests, and the behaviour shows through a public interface (a command, a route, an exported function) → one behaviour at a time:

1. Write one test where the project keeps them. Do not ask.
2. Run it and see it fail because the behaviour is missing, not because of a typo.
3. Write the least code that makes it pass.

- Test through the interface, not the inside: the test must survive a rewrite of the code.
- Expected values come from the task or a worked example, never from the code's own way.
- Fake only what is outside the project: the network, the clock.
- Never weaken a test to make it pass. The task changes what a test expects → change that test, and say so.

No tests, or no interface a test can use → add no test setup. Step 3 is the check: say so in the reply.

## 3. Check it on the real product

First take out of your diff what the task did not ask for. Then run the product as its user does and read the output: the new behaviour, one edge of it, and something near it that must not change.

- Use throwaway data in a temp folder, never the user's own data. Stop what you started and remove what you made.
- Then run the whole test suite once, and the other checks the repo names.
- Something fails → fix it and run again. It failed in step 1 too → leave it, say so, and go on.
- It cannot be run here → say "not tested" and why, and do not commit.

## 4. Commit

Only after step 3 passed. The user said not to commit → skip this step.

1. A file you changed also holds the user's changes → do not commit, and say why: git would take their lines too.
2. Make one commit on the current branch, by the repo's message rules (none → match the last commits). No attribution line unless asked.
3. Name your files in the commit: `git commit -m "<message>" -- <files>`, after `git add` of the new ones. What the user had staged stays staged, out of your commit.
4. A hook refuses → fix what it names if it is in your change, and do step 3 again. Else stop and say so. Never skip a hook.

Never push.

**Reply**, all of it in your last message, not a line saying it is coming: what works now · the command you ran on the real product and what it printed · the tests · the commit, or why there is none · choices you made, and anything left. Part of the task is not done → say in one line that `kds-vault save` records it.
