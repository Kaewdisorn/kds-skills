---
name: kds-review
description: Reviews uncommitted and unpushed work, a commit or a branch; reports only bugs a run has proven, changes no code. Use on kds-review.
argument-hint: "[<commit> | <branch>] [with agy]"
allowed-tools: Read
disable-model-invocation: true
---

# kds-review

> Adapted from pstack (MIT, Copyright (c) 2026 Lauren Tan) and mattpocock/skills (MIT, Copyright (c) 2026 Matt Pocock); paths and notices in `NOTICE`.

Find what is wrong in the work and prove it. Change nothing in the project: no edit, no git command that writes, no install. Run its code only in the copies: even a test run leaves files. Answer in the user's language.

## 1. Scope

A commit or branch named → read [named.md](named.md) first.

1. From the repo's top folder: `git status --short -uall` and `git log --oneline "@{u}.."`. Scope: uncommitted work and unpushed commits; no upstream → uncommitted work only. Nothing in it → say so, ask what to review, stop.
2. New files that look like secrets (`.env`, keys, credentials) stay closed: never read or copy them; name them in the report.
3. Before step 2, write to the user the report's `Scope:` line.
4. Work out what the change should do: the user's words, docs, tests, callers.

## 2. Copy

Make two copies in a new temp folder outside the project: `review` for the reviewer, `check` for you. They hold tracked files as they are now and new ones; no deleted or ignored files, no history. In a POSIX shell, from the top folder, one `-x` per secret:

```sh
t=$(mktemp -d); mkdir "$t/review" "$t/check"; echo "$t"
base=$(git merge-base HEAD "@{u}" 2>/dev/null || git rev-parse HEAD)
git diff "$base" > "$t/change.diff"
git ls-files -z -co --exclude-standard -x '.env*' |
  while IFS= read -r -d '' f; do if [ -f "$f" ] || [ -L "$f" ]; then printf '%s\0' "$f"; fi; done |
  tar --null -T - -cf - | tee "$t/files.tar" | tar -xf - -C "$t/review"
tar -xf - -C "$t/check" < "$t/files.tar"
```

The diff lacks untracked files: list them for the reviewer.

## 3. Review

Another CLI or model named (`with agy`) → do [other-model.md](other-model.md) instead.

Start one subagent that has not seen this chat, and wait. Give it the paths of `review` and `change.diff`, the new files, what the change should do, and this brief, not your own suspicions:

> Find bugs this change brings in. Work only inside this copy, and put scripts and data there too. Prove each bug by running the real code: give the file and line, the exact command, what it printed, and what it should print with where that is written. No network, no live service, no installs, nothing outside the copy. Not proven → list it as a suspicion, with the reason. Leave out style, naming, structure, missing tests and what might matter later. No findings is a good answer.

No subagent tool → do it yourself in `review`, and report that it was not independent.

## 4. Prove it again

Run each claimed bug yourself in `check`, and read the output. Keep it only if:

- The output is wrong by something written: the user's words, docs, a test, a caller. Not by taste.
- The change causes it. In doubt → run it on `git archive <base>` too; wrong there too → drop it, unreported.

Join claims with one cause. Could not be run (missing dependency, live service) → "Not proven". Ran right → drop it.

Then delete the temp folder; `git status` must be as before.

## 5. Report

```markdown
Scope: <uncommitted work | and unpushed commits <hashes>>: <files> · left out: <secrets>
Reviewed by: <a subagent that had not seen this chat, its model if known | this chat itself, not independent> · every finding run again by me

1. **<what goes wrong>** `<file>:<line>`
   - run: `<the exact commands, from the project's folder, data in a temp folder>`
   - got: <as printed>
   - expected: <the output> (<where that is written>)

Not proven: <suspicion, and what stopped the proof>
```

- Worst first. None → "No findings", and what was run.
- "Not proven": short, gone when empty. No style, praise or advice.
- Findings → end with `kds-build fix <numbers, e.g. 1, 3>`. Then stop.
