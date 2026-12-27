# Review a named commit or branch

Read this with `SKILL.md`: it replaces step 1.1 and the commands of step 2; all other steps hold. Only what was named is reviewed. Never check it out, and read the code in the copies: the project's own files may be of another commit.

## Scope

Find `target`, the commit to review, and `base`, the commit it is compared with:

| The user named | `target` | `base` |
| --- | --- | --- |
| a commit | that commit | its first parent · the first commit has none: `git hash-object -t tree /dev/null` |
| a range `a..b` | `b` | `git merge-base a b` |
| a branch | its last commit | `git merge-base <main branch> <branch>`, main being `origin/HEAD`, else `main` or `master` |

- The name fits nothing, or both a commit and something else → say so and ask. Do not fetch or guess.
- The branch is the main one, or has nothing the main one lacks → ask which commits.
- Write to the user: `Scope: commit <short hash> "<subject>": <files>`, or `Scope: branch <name>, <n> commits since <base>: <files>`. The same line opens the report. Uncommitted work exists → say that it is not in it.

## Copy

```sh
t=$(mktemp -d); mkdir "$t/review" "$t/check"; echo "$t"
git diff "$base" "$target" > "$t/change.diff"
git archive "$target" > "$t/files.tar"
tar -xf "$t/files.tar" -C "$t/review"; tar -xf "$t/files.tar" -C "$t/check"
```

- The diff holds new files too: none to list for the reviewer.
- A file of the change looks like a secret → name it by `git diff --name-only`, leave it out of the diff with `-- . ':(exclude)<file>'`, and delete it from both copies unread.
