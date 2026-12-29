---
name: kds-debug
description: Finds the cause of a bug from real runs, fixes it where it starts and everywhere it repeats, then commits locally. Use on kds-debug.
argument-hint: "<the symptom: what you ran, what came out, what should come out>"
allowed-tools: Read
disable-model-invocation: true
---

# kds-debug

> Adapted from mattpocock/skills (MIT, Copyright (c) 2026 Matt Pocock) and pstack (MIT, Copyright (c) 2026 Lauren Tan); paths and notices in `NOTICE`.

Find why it goes wrong, prove it with runs, then fix that. A fix that "might help" is a guess: it does not ship. Answer in the user's language; code and commits follow the repo.

No symptom given → ask what they ran, what came out and what they expected.

## 1. Look

1. Read the repo's instructions (`AGENTS.md`, `CLAUDE.md`, contributing guide). They win.
2. Run `git status`. Existing changes are the user's: leave them, and note those files. They may also be the cause.
3. Run the existing tests once: failures now are pre-existing, or the bug itself.

## 2. See it fail

Before any theory and any edit, get one command that shows the user's exact symptom, not another failure nearby. Use theirs when they gave one; else a test, a script, a request to a local server or a replayed input. Run it and keep the output: the same command proves the fix.

- Make it fast and give the same result each run: fixed time, seed and data.
- Work on throwaway copies of data, never real user data. Never change a live system.
- Write `<REDACTED>` for every secret in what you show.

Then cut inputs, settings and steps one at a time, running again after each cut, until everything left is needed for it to fail. Obvious from one short run → skip the cuts.

## 3. Find the cause

1. Write down the few causes that would explain it, likeliest first, each with what a run would show if it were true. `git log` on the area helps.
2. Test them with runs, first the one that rules out the most, changing one thing at a time. Print the real values between steps; reading code only suggests.
3. Debug lines in the repo carry one unique tag, e.g. `[DEBUG-a4f2]`.
4. Follow the wrong value back to the first place that did something wrong. Where it shows is rarely where it starts. Ask of the state found there: may it exist? Yes → handle it there. No → find what made it: a guard, retry, clamp or rounding later on only hides it.
5. You have the cause when it explains all of the symptom, and changing only that makes it go away.

Search the whole project for the same fault, also written another way. Prove each place with a run: only those that really go wrong are part of the fix.

Remove every debug line; search for the tag to be sure. Then, before any edit, a test included, write this to the user and go on without an OK:

> Cause: `<file>:<line>` <what it does wrong> · proof: <run and output> · same fault: `<file>:<line>` or none · fix: <the change>

## 4. Fix, check, commit

Read [../kds-build/SKILL.md](../kds-build/SKILL.md) and do its steps 2 to 4 (build test first, check on the real product, commit), with these:

- The first test is the smallest case that failed, at an interface that goes through the cause; one more per other place. None can reach it → add none, and say so.
- Change the least that removes the cause. No extra guards, no clean-up nearby.
- Run the command of step 2 again as the user gave it, not only the small case, and each other place.
- A fix fails → take it out before the next try. Two failed on one idea → write down what both assumed, and test that before a third.

File not there → write the failing test and see it fail, fix, run the command and all tests, and make one local commit of only your files by the repo's message rules. Never push or skip hooks.

**Reply** (all in your last message): the cause, with file and line, and the run that proves it · the fix, and the other places · the same command before and after, with its output · tests · commit (or why none) · what was not tested or is left, such as data already wrong.
