---
name: kds-build
description: Builds a small task, refactor or next slice of a plan until it works for real, then commits locally; stops before editing if it needs a plan. Use on kds-build.
argument-hint: "<a task> | <a card or slice>"
allowed-tools: Read
disable-model-invocation: true
---

# kds-build

> Adapted from mattpocock/skills (MIT, Copyright (c) 2026 Matt Pocock) and pstack (MIT, Copyright (c) 2026 Lauren Tan); paths and notices in `NOTICE`.

Build only what the user asked for. Answer in their language; code and commits follow the repo.

Plan, card or slice named or in this chat, or no task → read [plan.md](plan.md) first; it wins over 1.3. No plan → ask for a task.

## 1. Look

1. Read the repo's instructions (`AGENTS.md`, `CLAUDE.md`, contributing guide) and the code touched. They win.
2. Run `git status`. Existing changes are the user's: leave them, and note those files.
3. Several standalone results, or an open choice only the user can make (what it should do, data lost for good) → edit nothing, not even clear parts. Name parts or question, give `kds-plan <the task>`, and stop.
4. Run existing tests once before any edit: failures now are pre-existing.
5. Before your first edit, write a short note to the user: what will work, each step in order if several parts, and the real check. Go on without an OK.

Small open choice → match nearby code, and name it in the reply. Docs listing what you change (e.g. README commands) are part of the task.

## 2. Build, test first

Project has tests and a public interface (command, route, export) → one behaviour at a time:

1. Write one test where the project keeps them. Do not ask.
2. Run it and see it fail from missing behaviour, not a typo.
3. Write the least code to make it pass.

- Test through the interface, not internals: tests must survive a rewrite.
- Expected values come from the task or a worked example, never the code.
- Fake only what is outside the project: network, clock.
- Never weaken a test. The task changes what a test expects → update that test, and say so.

No tests or no testable interface → add no test setup; step 3 is the check (say so in the reply).

### Refactor (structure only)

Skip red-green; current output is the expected value. Pin it **before** moving code:
- Has tests → add tests for uncovered behaviour you move and see them pass first.
- No tests → add no test setup; run a throwaway check on the real product (temp folder) before editing to record output, then rerun in step 3 and confirm it matches.

Move in small steps (keeping the pin green), update all callers and drop the old shape. Mix in no bug fixes or new behaviour (note bugs in the reply).

## 3. Check it on the real product

Drop unasked changes from your diff. Run the product as a user and read the output: new behaviour (refactor: the pin), one edge, and something nearby that must not change.

- Use throwaway data in a temp folder, never real user data. Stop what you started and delete what you made.
- Run the full test suite and any other checks the repo names.
- Failure → fix. Any edit → rerun check & tests. Failed in step 1 too → leave it, say so, and go on.
- It cannot be run here → say "not tested" and why, and do not commit.

## 4. Commit

Only after step 3 passed. The user said not to commit → skip this step.

1. A file you changed also holds the user's changes → do not commit, and say why (git would include their lines).
2. Make one commit on the current branch, by the repo's message rules (none → match the last commits). No attribution line unless asked.
3. Name only your files: `git commit -m "<message>" -- <files>` (after `git add` for new ones). Leave the user's staged files staged.
4. Hook refuses → fix if in your change and redo step 3; else stop and say so. Never skip hooks.

Never push.

**Reply** (all in your last message, not a line saying it is coming): what works · real command run and output · tests · commit (or why none) · choices and anything left. Unfinished part → note in one line that `kds-vault save` records it.
