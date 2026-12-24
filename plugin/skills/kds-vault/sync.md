# Sync

For a folder in a git repo. `<repo>` is that repo's top, `<dir>` the project's folder in it.

Run each command as `git -C "<repo>" …`, one per call, with the paths written out. `<dir>` is the only path you stage or commit.

Never: force, reset, rebase, stash, switch branch, `git add -f`, `git add` without `-- "<dir>"`, or skip a hook.

## Which repo

- **Another repo than the code open in this chat:** a vault. Pull and push it without asking.
- **The same repo as the code** (another worktree of it counts): commit only, never push. Skip the pull: `git fetch`, and when the branch is behind, say so and ask.

## Open

1. `git status -uno`. A detached `HEAD`, or a merge, rebase or cherry-pick not finished → stop and ask the user to finish it.
2. `git pull --no-rebase --ff-only`. It did not run or did not succeed, whatever the reason → stop before any edit, to the state or the code. Say why, give the command, and ask whether to go on with state that may be old. After a yes, say so in every report until a pull succeeds.
3. `git status --short --ignored -- "<dir>"`. Changed files there are the user's or a cut-off session's: say so and read them as the current state. `state.md`, or the folder, is marked `!!` → git ignores it, so it would never leave this machine: stop and ask.

No remote for this branch → say once that other machines will not see this state, and skip the pull and the push.

## Save

1. `git status -uno`, with the stops of **Open** step 1.
2. `git add -- "<dir>"`, then `git commit -m "<message>" -- "<dir>"`. Nothing changed → go to step 4. Follow the repo's own rules for messages; none → `chore(kds): <create | save | close> <task>`.
3. A hook refuses the message → reword it once. Any other failure → stop, show what it said, and leave the files as they are.
4. The code's own repo → stop here. A vault → `git log --name-only --format=%h "@{u}.."` shows what a push would send. Files outside `<dir>` are the user's: ask once before sending them. A no → do not push.
5. `git push`, with no flags. The remote moved → `git pull --no-rebase --ff --no-edit` once, read the board again, push once more. A conflict → `git merge --abort`, stop, and name the files. Staged files outside `<dir>` block the merge → stop and name them.
6. The push is denied or fails → do not try another form of it. Say that the state is committed but not pushed, and give the command.

## No shell

**Open** step 2 stops first. After the user's yes, edit the files and end with the commands of **Save** for the user to run.
