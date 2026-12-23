# Move the state into the vault

Moves a repo's `.kds/` into a folder of the user's private vault, once. Run by `kds-mode` only when the user asks for it (never offer it), or to finish a move that was cut off. A project has one store (D23): the old files go as soon as, and only when, the vault holds them. There is no move back.

Needs a shell and the vault's git; without them, say so and stop. Never print `vault_root`.

## 1. Check, nothing written

1. **The code repo.** `git fetch`, then `git status --short --branch`. Behind its remote → stop: the state may be newer there. Uncommitted changes under `.kds/` → ask to commit them first. Work under `## In progress` that another session holds (not paused, from about the last hour) → ask.
2. **The vault.** No `vault_root` → **Vault folder on this machine** in [setup-repo.md](setup-repo.md). Then **Open** steps 1 and 2 of [vault-sync.md](vault-sync.md), with their stops.
3. **The target `<rel>`,** found as in setup-repo.md step 2. It has a `state.md` → compare it with `.kds/` (step 3.2 below). The same → a move that was cut off: go on from step 3.3. Different → stop: show its title and task lines, and ask. Never merge two boards and never overwrite one on your own.
4. **Who reads the old files.** `git ls-files .kds`, the other branches and worktrees (`git branch -a`, `git worktree list`), and every file that points at `.kds/` (`git grep -n "\.kds/"`).

## 2. Propose, and wait for the OK

- The files to copy: all of `.kds/` but `config` and `.gitignore`. The folder `<rel>`, and that it is committed and pushed to the vault.
- What goes from the repo: those same files, in one local commit. Is `.kds/config` committed or hidden → setup-repo.md step 3, by whose repo it is; ask when it is not known.
- The lines in `AGENTS.md` or elsewhere that point at `.kds/`: config committed → they say the board is `state.md` in the vault folder that `.kds/config` names; config hidden → they are removed, and never name the vault.
- What the user should know, when true: a team's repo → teammates lose the board. The files were pushed before → they stay in the repo's git history, for anyone who can read the repo; kds does not rewrite history. Until the repo's commit is pushed, and in other branches and worktrees until they have it, the old `.kds/` is still there and an agent would go on from it.

## 3. Move

1. Copy the files with the shell (`cp`), never by writing them out again.
2. Compare: `git diff --no-index --stat -- .kds "<vault_root>/<rel>"`. Only `config` and `.gitignore` may differ. Anything else → fix the copy, or stop.
3. **Save** in the vault. The push did not succeed, for any reason → stop here: the repo is untouched, `.kds/` stays the store, and the copy waits in the vault. Give the push command and say to ask for the move again after it. Neither a "yes" nor "don't stop" skips this. The vault has no remote → the proposal said that no other machine will see the state; the user's OK to that stands in for the push.
4. Only now the repo. First `store: vault:<rel>` in `.kds/config`, keeping its other lines (hidden → `.kds/.gitignore` with `*` before it). Then `git rm` the old files, naming each path, and remove untracked ones only if step 2 found them the same in the vault. Then the pointer lines.
5. One commit in the repo with exactly that (`chore(kds): move state out of the repo`, or the repo's own style; no vault folder name in the message). `git status --short` is clean, and `.kds/` holds only `config`, and `.gitignore` when hidden.
6. In the vault: take the public-file note off the board, add a log entry, **Save**.

## 4. Cut off after the config

`.kds/config` names the vault and `.kds/state.md` is still there → the vault is the store. Compare as in step 3.2. The vault has everything, the same or newer → say so, and finish steps 3.4 to 3.6 after the user's OK. `.kds/` has something the vault lacks → stop, show it, and ask.

## Reply

Where the state is now, the files moved and how they were compared, the commits, and the next items on the board, the same as before. End by asking whether to push the repo's commit: until then the other machines still have the old `.kds/`.
