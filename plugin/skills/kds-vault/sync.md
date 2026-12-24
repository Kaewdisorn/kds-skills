# Sync

For a folder in a git repo. `<repo>` is that repo's top, `<dir>` the project's folder in it. The state files are `state.md`, `backlog.md`, `notes.md`, `tasks/` and `log/` in `<dir>`.

Run each command as `git -C "<repo>" …`, one per call, with the paths written out. The state files are all you stage or commit; any other file in `<dir>` is the user's: name it once and leave it.

Never: force, reset, rebase, stash, switch branch, `git add -f`, `git add` without the files' names, or skip a hook.

## Vault or code repo

- **`<repo>` is not the repo open in this chat** → a vault.
- **It is** (another worktree of it counts) → the `Repo:` line of `state.md` decides. It names `<repo>` itself → the code's repo. It names another repo, or `none` → a vault, and this chat was opened inside it. No `state.md` yet → ask which of the two it is, together with the OK in **Create**.

A vault is pulled and pushed without asking. The code's repo is only committed to, never pulled or pushed: `git fetch`, and when the branch is behind, say so and ask.

## Open

1. `git status -uno`. A detached `HEAD`, or a merge, rebase or cherry-pick not finished → stop and ask the user to finish it.
2. `git rev-parse --abbrev-ref "@{u}"`. No upstream → no pull: go to step 4, and say once that other machines do not see this state. A remote is set → `git ls-remote --heads <remote> <branch>` first: the branch is already there → stop, the state may be newer there, and give `git branch -u <remote>/<branch>`.
3. `git pull --no-rebase --ff-only`. Both sides have commits → **Both sides changed**. It did not run or failed for another reason → stop before any edit, to the state or the code. Say why, give the command, and ask whether to go on with state that may be old. After a yes, say so in every report until a pull succeeds.
4. `git status --short --ignored -- "<dir>"`. Changed state files are the user's or a cut-off session's: say so and read them as the current state. `state.md`, or the folder, is marked `!!` → git ignores it, so it would never leave this machine: stop and ask.

## Save

1. `git status -uno`, with the stops of **Open** step 1.
2. `git add -- <the state files this save changed>`, then `git commit -m "<message>" -- <the same files>`. Nothing changed → go to step 4. Follow the repo's own rules for messages; none → `chore(kds): <create | save | close> <task>`.
3. A hook refuses the message → reword it once. Any other failure → stop, show what it said, and leave the files as they are.
4. The code's repo → stop here. No upstream → stop here too, and give the first push for the user to run: `git push -u <remote> <branch>`, or say that no remote is set.
5. `git log --name-only --format=%h "@{u}.."` shows what a push would send. Files outside `<dir>` are the user's: ask once before sending them. A no → do not push.
6. `git push`, with no flags. The remote moved → `git pull --no-rebase --ff --no-edit` once, read the board again, push once more. A conflict → `git merge --abort`, then **Both sides changed**. Staged files outside `<dir>` block the merge → stop and name them.
7. The push is denied or fails → do not try another form of it. Say that the state is committed but not pushed, and give the command.

## Both sides changed

This machine and the remote each have saves the other lacks. Nothing is lost: both are in git.

1. Compare them: `git log --oneline "@{u}.."` and `git log --oneline "..@{u}"`, then `git diff "...@{u}" -- "<dir>"`. Say in a few lines what each side saved, and ask whether to join them. Wait for a yes.
2. `git pull --no-rebase --ff --no-edit`. No conflict → read the board again and go on.
3. A conflict in a file outside `<dir>` → `git merge --abort`, stop, and name it.
4. A conflict in state files → join them: the log keeps both sections, a card keeps the decisions and finished steps of both, and `## Now` and the board line follow the code as it is. The two contradict each other → that choice is the user's. Show the joined board line and `## Now`, and ask for an OK. A no → `git merge --abort`.
5. After the OK: `git add -- <those files>`, `git commit -m "chore(kds): join two saves of <task>"`, then **Save** from step 5.

## No shell

**Open** stops at step 1: say that the state could not be pulled and ask whether to go on. After a yes, edit the files and end with the commands of **Save** for the user to run.
