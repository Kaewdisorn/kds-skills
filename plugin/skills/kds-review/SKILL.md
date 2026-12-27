---
name: kds-review
description: Reviews uncommitted work for bugs and reports only those a run has proven, with the command and its output; changes no code. Use on kds-review.
argument-hint: "[what the work should do] [with agy]"
allowed-tools: Read
disable-model-invocation: true
---

# kds-review

> Adapted from pstack (MIT, Copyright (c) 2026 Lauren Tan) and mattpocock/skills (MIT, Copyright (c) 2026 Matt Pocock); paths and notices in `NOTICE`.

Find what is wrong in the uncommitted work and prove it. Change nothing in the project: no edit, no git command that writes, nothing installed. Run its code only in the copies below: even a test run leaves files. Answer in the user's language.

## 1. Scope

1. Run `git status --short -uall` from the repo's top folder. Nothing uncommitted → say so, ask what to review, stop.
2. New files that look like secrets (`.env`, keys, credentials) stay closed: never read or copy them, and name them in the report.
3. Before step 2, write to the user: `Scope: uncommitted work: <files>`, and any left out.
4. Work out what the change should do: the user's words, docs, tests, callers.

## 2. Copy

Make two copies in a new temp folder outside the project: `review` for the reviewer, `check` for you. They hold tracked files as they are now and new files that are not ignored; no deleted or ignored files, no git history. In a POSIX shell, from the top folder, one `-x` per secret from step 1:

```sh
t=$(mktemp -d); mkdir "$t/review" "$t/check"; echo "$t"
git diff HEAD > "$t/change.diff"
git ls-files -z -co --exclude-standard -x '.env*' |
  while IFS= read -r -d '' f; do if [ -f "$f" ] || [ -L "$f" ]; then printf '%s\0' "$f"; fi; done |
  tar --null -T - -cf - | tee "$t/files.tar" | tar -xf - -C "$t/review"
tar -xf - -C "$t/check" < "$t/files.tar"
```

The diff has no new files: list them for the reviewer.

## 3. Review

The user named another CLI or model (`with agy`) → read [other-model.md](other-model.md) and do that instead.

Start one subagent that has not seen this chat, and wait. Give it the paths of `review` and `change.diff`, the new files, what the change should do, and this brief, not your own suspicions:

> Find bugs this change brings in. Work only inside this copy, and put scripts and data there too. Prove each bug by running the real code: give the file and line, the exact command, the output it printed, and the output it should print with where that is written. Do not touch the network, a live service or anything outside the copy, and install nothing. Could not prove it → list it as a suspicion with the reason. Leave out style, naming, structure, missing tests and what might matter later. No findings is a good answer.

No subagent tool here → do the same yourself in `review`, and say in the report that it was not independent.

## 4. Prove it again

Run each claimed bug yourself in `check`, and read the output. Keep it only if all hold:

- The output is wrong by something written: the user's words, docs, a test, a caller. Not by taste.
- The change causes it. In doubt → run it on the old code too (`git archive HEAD` into another folder in the temp one); wrong there too → drop it.

Join claims with one cause. Could not be run (missing dependency, live service) → "Not proven". Ran right → drop it.

Then delete the temp folder; `git status` must be as in step 1.

## 5. Report

```markdown
Scope: uncommitted work: <files> · left out: <secrets>
Reviewed by: <a subagent that had not seen this chat, its model if known | this chat itself, not independent> · every finding run again by me

1. **<what goes wrong>** `<file>:<line>`
   - run: `<the exact commands, from the project's folder, their data in a temp folder>`
   - got: <the output, as printed>
   - expected: <the output> (<where that is written>)

Not proven: <suspicion, and what stopped the proof>
```

- Worst first. None → "No findings" instead of the list, and what was run.
- "Not proven": short, gone when empty. No style, praise or advice.
- Findings → end with `kds-build fix <numbers, e.g. 1, 3>`. Then stop.
