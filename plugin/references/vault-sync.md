# Vault sync

For `store: vault:<rel>` only: how the state in `<vault_root>/<rel>/` stays the same on every machine (D24). kds brings no rules to the vault: it works on the branch the vault is on, follows the vault's own commit rules, and touches only `<rel>`.

Run every git command below as `git -C "<vault_root>" …`, apart from the code repo's git. One command per call, with the path written out: a chain or a shell variable is often refused as a whole. `<rel>` is the only path ever staged or committed. Never print `vault_root` in a reply or write it, or anything read from the vault, into the code repo or its commit messages. The push in **Save** needs no asking: it is the vault's, never the code repo's.

Never: force, reset, rebase, stash, switch branch, `git add` without `-- "<rel>"`, `--no-verify`.

## Open: before the board is read

1. `git pull --ff-only`. It fails (diverged, offline, a local change in the way) → say why and stop; do not work from state that may be old, unless the user says to.
2. `git status --short -- "<rel>"`. Changes already there come from the user or a cut-off session: read them as the current state, say so, and let the next **Save** take them. `git log -5 --format=%s` shows the vault's commit style.
3. No `state.md` in the folder → ask before creating the board from [state-format.md](state-format.md).

Not a git repo, or a branch with no upstream → say once that other machines will not see this state, and skip the pull (and, in **Save**, what cannot run).

## Claim: when work starts on a task with a board line

Move its line under `## In progress` with the tool and the time, then **Save** before the first change to the code. It is a signal to other machines, not a lock. The line already shows another session, not paused → ask first. A small task with no board line needs no claim.

## Save: wherever a playbook commits the state, and at every pause, stop and close

1. `git add -- "<rel>"`, then `git commit -m "<message>" -- "<rel>"`. The path at the end keeps out whatever else is staged. Message: the style seen in **Open** and the vault's instruction file; neither says → `chore(kds): <start | pause | close | update> <task>`.
2. A hook refuses the message → reword it to the rule it names and commit once more. A hook fails on anything else → stop, show what it said and leave the files as they are.
3. `git push`, alone and with no flags, so the user's own permission rule for it applies. The remote moved → `git pull --no-rebase --no-edit` once, read the board again, then push once more. The merge does not start (staged changes outside `<rel>` block it) → stop, name those files, and leave them to the user. It conflicts or fails → `git merge --abort`, stop, and name the files: both versions still exist, one in the local commit and one on the remote. The tool denies it, or it fails another way → go on with the work, never try another form of the command, and say in the reply that the state is committed but not pushed, with the command to run. That goes in the reply only: a board line about it would need a push of its own.
4. Check: `git status -sb -- "<rel>"` shows no change and, after a push, no `ahead`.

The code repo gets its own commits, with the work only: no state file, and no push unless the user asked (kds-mode **Work** step 3).

## No shell

Say that the state may be old, edit the files, and end with the commands of **Save** for the user to run.
