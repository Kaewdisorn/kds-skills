# Vault sync

For `store: vault:<rel>` only: how the state in `<vault_root>/<rel>/` stays the same on every machine (D24). kds brings no rules to the vault: it works on the branch the vault is on, follows the vault's own commit rules, and touches only `<rel>`.

Run every git command below as `git -C "<vault_root>" …`, apart from the code repo's git. One command per call, with the path written out: a chain or a shell variable is often refused as a whole. `<rel>` is the only path ever staged or committed. Never print `vault_root` in a reply (a command for the user to run keeps the literal `<vault_root>`) or write it, or anything read from the vault, into the code repo or its commit messages. The push in **Save** needs no asking: it is the vault's, never the code repo's.

Never: force, reset, rebase, stash, switch branch, `git add` without `-- "<rel>"`, `--no-verify`.

## Open: before the board is read

1. `git status -uno`. A detached `HEAD`, or a merge, rebase or cherry-pick in progress → stop and ask the user to finish it; nothing is committed in that state, whatever the user says about old state.
2. `git pull --no-rebase --ff-only`. It did not run and succeed, whatever the reason (no shell, a denied command, here or in step 1; offline, diverged, a local change in the way) → stop before any edit, to the state or the code, **Claim** included. Say why and that the state may be old, give the pull command, and ask whether to go on without it. Only a yes to that question goes on: "continue" or "don't stop" in the first message is not one. After the yes, every report until a pull succeeds, the last one included, says in these words that the work started from vault state that may be old. A question that changes nothing may be answered, marked as from state that may be old.
3. `git status --short --ignored -- "<rel>"`. Changes already there come from the user or a cut-off session: read them as the current state, say so, and let the next **Save** take them. A state file or folder marked `!!` is ignored and would never leave this machine → stop and ask the user to change the ignore rule; never `git add -f`. `git log -5 --format=%s` shows the vault's commit style.
4. No `state.md` in the folder → ask before creating the board from [state-format.md](state-format.md).

Not a git repo, or a branch with no upstream → say once that other machines will not see this state, and skip the pull (and, in **Save**, what cannot run). That takes a git answer: a check that could not run is step 2's stop.

## Claim: when work starts on a task with a board line

Move its line under `## In progress` with the tool and the time, then **Save** before the first change to the code. It is a signal to other machines, not a lock. The line already shows another session, not paused → from about the last hour: ask first; older: take it over and say so. A small task with no board line needs no claim.

## Save: wherever a playbook commits the state, and at every pause, stop and close

1. `git status -uno`, with the stops of **Open** step 1. Then `git status --short --ignored -- "<rel>"`. Nothing changed → no commit, go to step 4. A state file marked `!!` → as in **Open**.
2. `git add -- "<rel>"`, then `git commit -m "<message>" -- "<rel>"`. The path at the end keeps out whatever else is staged. Message: the style seen in **Open** and the vault's instruction file; neither says → `chore(kds): <start | pause | close | update> <task>`.
3. A hook refuses the message → reword it to the rule it names and commit once more. The commit fails for anything else (another hook) → stop, show what it said and leave the files as they are.
4. `git log --name-only --format=%h "@{u}.."` lists what a push would send. Nothing, or no file in `<rel>` → done. Files in `<rel>` and also outside it → the ones outside are the user's: ask once whether the push may take them; a no, or no one to ask → keep the state local and say so as in step 6.
5. `git push`, alone and with no flags, so the user's own permission rule for it applies. The remote moved → `git pull --no-rebase --ff --no-edit` once, read the board again, then push once more. The merge does not start (staged changes outside `<rel>` block it) → stop, name those files, and leave them to the user. It starts and then conflicts or fails → `git merge --abort`, stop, and name the files: both versions still exist, one in the local commit and one on the remote.
6. The tool denies the push, or it fails another way → go on with the work, never try another form of the command, and say in the reply that the state is committed but not pushed, with the command to run. That goes in the reply only: a board line about it would need a push of its own.

The code repo gets its own commits, with the work only: no state file, and no push unless the user asked (kds-mode **Work** step 3).

## No code repo

The tool is open inside the vault. `<rel>` is the project's folder that kds-mode **Start** step 3 found, never the folder the tool happens to be open in, a folder that holds several projects, or the vault's top. The work and the state both live in it, and there is no `.kds/`.

**This section wins over kds-mode and every playbook:** they assume a code repo, and here the only git repo is the user's vault.

- **Commits.** **Open**, **Claim** and **Save** work as above, and a **Save** is the only commit: it takes the work and the state together. A small task is one commit at its close, longer work is saved as each step passes. Where a playbook says commit, `wip:` commit or commit the state, that is a **Save**; where it says run `git pull`, **Open** has done it.
- **No branches,** throwaway ones included, no worktrees and no pull request. An experiment goes in the session's temporary folder. The user asks for a branch or a pull request → before any edit, say that a **Save** goes straight to the vault's branch, and ask whether that is fine.
- **Undoing** means editing back what you changed in `<rel>`, never `git reset`, `git checkout` or `git restore`: the file may also hold the user's own edits.
- **Work only inside `<rel>`,** and read `git log`, `git status` and `git diff` with `-- "<rel>"`. A task that needs another file of the vault → name the file and ask; after the yes, add its path beside `"<rel>"` in the commands of that **Save** only.
- **Workers** get no branch, make no commit and stay inside `<rel>`; say so in the kickoff.
- **The user's own drafts.** Run **Open** step 3 on `<rel>` before the first edit, board or not. State files with changes are the current state, as there. Any other changed file is the user's: name it, and ask before a **Save** takes it. Until the yes, a **Save** names its own files after `--` in place of `"<rel>"`.
- **No board yet,** a small task: at the close write no board and no log. **Save** the work, and offer the board in the report.
- The vault's own instruction file wins over kds on how notes are written.
- No `verify:` line here: the done-when is a check on the files themselves.

## No shell

**Open** step 2 stops first: no pull, no edit without the user's yes. After the yes, or when the shell is lost later in the session: edit the files, and end with the commands of **Save** for the user to run.
