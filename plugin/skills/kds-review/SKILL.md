---
name: kds-review
description: Reviews uncommitted/unpushed work, a commit, a branch or a plan; reports proven bugs, broken rules, missing plan parts or plan/code conflicts. Use on kds-review.
argument-hint: "[<commit> | <branch> | <plan file>] [by <plan file>] [with agy]"
allowed-tools: Read
disable-model-invocation: true
---

# kds-review

> Adapted from pstack and mattpocock/skills (MIT); copyright, paths and notices in `NOTICE`.

Find what is wrong and prove it. Change nothing in the project: no edit, no git command that writes, no install. Run its code only in the copies: even a test run leaves files. Answer in the user's language.

## 1. Scope

A plan file alone (without `by`) → [plan.md](plan.md). A commit or branch → [named.md](named.md).

1. From the repo's top folder: `git status --short -uall` and `git log --oneline "@{u}.."`. Scope: uncommitted work and unpushed commits; no upstream → uncommitted work only. Nothing in it → say so, ask what to review, stop.
2. New files that look like secrets (`.env`, keys, credentials) stay closed: never read or copy them; name them in the report.
3. Before step 2, write to the user the report's `Scope:` line.
4. Work out what the change should do: the user's words, docs, tests, callers. Repo rules (`AGENTS.md` and the like) or a plan (`by <file>`, or in this chat) → read [rules.md](rules.md).

## 2. Copy

Make two copies in a temp folder: `review` (reviewer) and `check` (you): tracked and new files, none deleted or ignored, no history. POSIX shell, from top folder, one `-x` per secret:

```sh
t=$(mktemp -d); mkdir "$t/review" "$t/check"; echo "$t"
base=$(git merge-base HEAD "@{u}" 2>/dev/null || git rev-parse HEAD)
git diff "$base" > "$t/change.diff"
git ls-files -z -co --exclude-standard -x '.env*' |
  while IFS= read -r -d '' f; do if [ -f "$f" ] || [ -L "$f" ]; then printf '%s\0' "$f"; fi; done |
  tar --null -T - -cf - | tee "$t/files.tar" | tar -xf - -C "$t/review"
tar -xf - -C "$t/check" < "$t/files.tar"
```

The diff lacks untracked files.

## 3. Review

Another CLI/model (`with agy`) → [other-model.md](other-model.md) instead.

Start one subagent that has not seen this chat, and wait. Give it the paths of `review` and `change.diff`, the untracked files, what the change should do, and this brief, nothing you suspect:

> Find bugs this change brings in. Work only inside this copy, and put scripts and data there too. Prove each bug by running the real code: give the file and line, the exact command, what it printed, and what it should print with where that is written. No network, no live service, no installs, nothing outside the copy. Not proven → a suspicion, with the reason. Leave out style, naming, structure, missing tests and what might matter later. No findings is a good answer.

No subagent tool → do it yourself in `review`, and report it as not independent.

## 4. Prove it again

Run each claimed bug yourself in `check`. Keep it only if:

- The output is wrong by something written: the user's words, docs, a test, a caller; not by taste.
- The change causes it. In doubt → run it on `git archive <base>` too; also wrong → drop it.

Join claims with one cause. Cannot run (missing dependency, live service) → "Not proven". Ran right → drop it.

Delete the temp folder; `git status` must be as before.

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

- Worst first. None → "No findings" and what was run.
- "Not proven": short, or gone. No style, praise, advice, or bug from outside the scope, not even as a note.
- Findings → end with `kds-build fix <e.g. 1, 3>`. Then stop.
