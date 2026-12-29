# A bug that comes and goes, or that used to work

> Adapted from mattpocock/skills (MIT, Copyright (c) 2026 Matt Pocock); path and notice in `NOTICE`.

Read this with `SKILL.md`: its steps hold, and this adds to steps 2 to 4.

## It comes and goes

1. **Measure it before any theory or edit.** Run the user's command in a loop, let the loop judge each result, and print `failed <x> of <n>` with one wrong output. Take enough runs to see several failures, also when the cause looks plain from the code: without this number nobody can tell a fix from luck.
2. None failed in a few hundred runs → raise the rate: run side by side, add load, start from an empty and from a used state, change the clock, the random seed, the order, the data. Still none → "It does not show" in `SKILL.md`.
3. Compare runs that failed with runs that passed. What differs: the time, a random value, the order of a set or of files, work done at the same time, something left by the run before, the network?
4. Pin that one thing so that it fails every time, then so that it never fails. Both work → that is the cause, and the pinned case is the test. A test that loops and hopes is none.
5. A retry, a longer wait or a wider limit is no fix: the fault still happens.
6. After the fix run the loop of 1 again, on the real product: as many runs as before, and at least 3 divided by the failure rate (1 in 10 → 30), or a pass can be luck. One failure → not fixed.

**Reply** adds, in these words: `failed <x> of <n>` before, `failed 0 of <n>` after.

## It used to work

1. Find a good version: the one the user names, else a tag or an older commit. Run the command there and see it right. It was never right → no version broke it: go on with step 3 of `SKILL.md`.
2. Search in a temp clone (`git clone -q <repo> <temp folder>`). In the user's repo never check out, bisect, stash or reset: the branch and the files stay where they are. Uncommitted changes there → run the clone's newest commit first: it is right → those changes broke it.
3. Write a check outside the clone that exits 0 when the output is right, 1 on the user's symptom, and 125 when it cannot tell (it does not start, or fails another way). See it say 0 on the good version and 1 on the bad one. Then, in the clone: `git bisect start <bad> <good>` and `git bisect run <the check>`.
4. Run the commit it names and the one before it: wrong and right. `git blame` alone is no proof: the last change of a line may only have moved it.
5. The old version fails now too → the change is not in the code: look at data, settings, versions of tools and packages.
6. Fix it on the user's branch as it is now. Keep what the commit was for; do not just revert it.
7. Delete the clone and the check.

**Reply** adds: the commit's hash and subject, what it was for, and the output of it and of the commit before.
