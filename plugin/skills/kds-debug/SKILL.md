---
name: kds-debug
description: Finds the cause of a bug from real runs, fixes it there and wherever it repeats, then commits locally; only explains when asked why. Use on kds-debug.
argument-hint: "<what you ran, what came out, what should>"
allowed-tools: Read
disable-model-invocation: true
---

# kds-debug

> Adapted from mattpocock/skills (MIT, Copyright (c) 2026 Matt Pocock) and pstack (MIT, Copyright (c) 2026 Lauren Tan); paths and notices in `NOTICE`.

Find why it goes wrong, prove it with runs, then fix that. A fix that "might help" does not ship. Answer in the user's language; code and commits follow the repo.

No symptom → ask for it. Only asked why → write nothing in the repo (probe in a temp copy) and stop after step 3.

## 1. Look

1. Read the repo's instructions (`AGENTS.md`, `CLAUDE.md`). They win.
2. Run `git status`. Existing changes are the user's: leave them. They may be the cause.
3. Run the tests once: failures now are pre-existing, or the bug itself.

## 2. See it fail

It comes and goes, or used to work → read [hard.md](hard.md) first.

Before any theory or edit, get one command that shows the user's exact symptom, not a failure nearby: theirs, else a test, script, local request or replayed input. Run it and keep the output: it proves the fix.

- Make it fast and repeatable: fixed time, seed and data.
- Use temp copies of data, never the real data, and delete them after. Never change a live system.
- Write `<REDACTED>` for every secret in what you show.

Then cut inputs, settings and steps one at a time, rerunning, until all that is left is needed. Already short → skip.

**It does not show** after a real try (their data, older commits, other settings) → no fix, no guard "in case". Say what you ran and saw, and what you need: a file, a version, a log. An idea from reading is a suspicion: call it that. Stop.

## 3. Find the cause

1. List the few causes that would explain it, likeliest first, each with what a run would show if true.
2. Test them with runs, one change at a time. Print the real values; reading code only suggests.
3. Debug lines in the repo carry one unique tag, e.g. `[DEBUG-a4f2]`.
4. Follow the wrong value back to the first place that did something wrong. May the state found there exist? Yes → handle it there. No → find what made it: a guard, retry, clamp or rounding later on only hides it.
5. You have the cause when it explains all of the symptom, and changing only that makes it go away.

Search the whole project for the same fault, also written another way (`grep -n`: never count lines yourself). Prove each place with a run.

Remove every debug line; search for the tag. Report the cause, edit nothing and stop when:

- What is right is the user's to say: docs, tests and their words do not settle it → ask, with what each choice changes and one you recommend.
- The fix rewrites stored data → say what could be lost and a safe way, and ask.
- It is too big for one commit → `kds-plan <the task>`.

## 4. Fix, check, commit

Read [../kds-build/SKILL.md](../kds-build/SKILL.md). Then, **before the first edit**, a test included, send the user this line, and go on without an OK:

> Cause: `<file>:<line>` <what it does wrong> · proof: <run and output> · same fault: `<file>:<line>` or none · fix: <the change>

Do its steps 2 to 4, with these:

- The first test is the smallest failing case, through the cause; one more per other place.
- Change the least that removes the cause: no guards or clean-up.
- Run the full command of step 2 again, and each other place.
- A fix fails → take it out before the next try. Two failed on one idea → write down what both assumed and test it first.

File not there → failing test, fix, run the command and all tests, one local commit of only your files by the repo's rules. Never push or skip hooks.

**Reply** (all in your last message): the cause with `<file>:<line>` and its proof · other places · the fix, or why none · the same command before and after · tests · commit · what was not tested or is left, such as data already wrong.
