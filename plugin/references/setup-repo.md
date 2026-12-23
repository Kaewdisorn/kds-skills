# Repo setup flow

Run by `kds-mode` when the repo's store is `repo` and `.kds/state.md` is missing, once per repo (once per machine where `.kds/config` stays out of git). `kds-mode` also uses its **Vault folder on this machine** when a repo names a vault and the machine has no `vault_root`. Format details: [state-format.md](state-format.md).

Always **look → ask → propose → wait for the OK → write**. Never overwrite an existing file; add to it. Never print the value of `vault_root`, also when the user just typed it: say "the vault".

## 1. Look (read-only)

`.kds/config`, `AGENTS.md`, `CLAUDE.md`, `guards/hooks/`, the remote, and whether `~/.config/kds/config` has a `vault_root`. `.kds/` already has cards or logs but no `state.md` → propose only what is missing, keep the rest, and skip the store question.

## 2. Ask

One message, only what the user has not already said, each question with your recommendation:

- **Where does the state live?** `repo` (default): `.kds/` in this repo. `vault`: a folder in the user's private notes vault, the same on every machine and never in this repo. Recommend the vault for private or team work, or a public repo with private notes, when the user has one.
- **Whose repo is it?** The user's own and private, a team's, or public. Not known → treat it as public.

With `repo` recommended, show the step 3 draft for it in the same message, so one "yes" settles everything.

**The user picks the vault:**

1. No `vault_root` → **Vault folder on this machine**, below. Ask for it in the same message when you can.
2. Run **Open** steps 1 and 2 of [vault-sync.md](vault-sync.md), with their stops: the project's folder may already be there from another machine.
3. Find the project's folder `<rel>`. The user named one → that. Otherwise look at how the vault lays out its projects (its `AGENTS.md` or `README.md`, the folders at its top) and suggest `<where projects sit>/<repo name>`. It must not start with `/` or contain `..`.
   - It has a `state.md` → the project is already set up from elsewhere: join it, create nothing there. Its title names another project → ask.
   - It is there without a `state.md` → propose the board beside what is in it, and say what is in it.
   - It is not there → propose to create it.

## 3. Propose, and wait

List every file to create or touch, and the commits:

- **Store `repo`:** `.kds/state.md` (the template in state-format.md) and `.kds/log/<YYYY-MM-DD>.md` with a short setup entry. `.kds/config` only for a key that is not a default.
- **Store `vault`:** the same two files in `<rel>`, unless it is joined, without the template's public-file note. In the repo only `.kds/config` gets the line `store: vault:<rel>`; no other file under `.kds/`. Name `<rel>`, and say that the new vault files are committed and pushed to the vault.
- **Store `vault`, is `.kds/config` committed?** The user's own private repo → yes, so their other machines find the vault folder. A team's or a public repo → recommend no: it names a folder in a private vault. It then stays on this machine through git's exclude file, and each other machine runs this setup once and joins the folder.
- **Agent instructions**, only when `.kds/config` or `.kds/state.md` is committed: no `AGENTS.md`, or one that does not point at the state → propose lines that say to read the board and the card of the task at the start, and to update both and the log at the close (store `vault` → "the board is `state.md` in the vault folder that `.kds/config` names"). No `CLAUDE.md` → propose one with `@AGENTS.md`.
- **Commit in the repo:** the files above and nothing else, one commit, not pushed.

The user says no to creating the vault folder → offer `repo`, or stop. The user declines the whole setup → stop, nothing written. Never switch to `.kds/` on your own.

## 4. Write

1. Store `vault`: create the files in `<rel>`, then **Save** ([vault-sync.md](vault-sync.md)). A push that was denied does not stop the setup.
2. Add `store: vault:<rel>` to `.kds/config`, keeping its other lines. It stays out of git → before that, get the exclude file's path with `git rev-parse --git-path info/exclude` and append the line `/.kds/config` to it if it is not there. The tool may ask the user first or refuse, since the file is inside `.git/`. Refused → try no other way: write `.kds/config` all the same, and give the user the command to run in the repo, `echo '/.kds/config' >> "$(git rev-parse --git-path info/exclude)"`. Say that the file shows as untracked until then and must not be added. That goes in the reply only, never on the board: it is about this machine. A `.kds/config` git already tracks cannot be hidden this way: say so and ask.
3. Store `repo`: create its files.
4. Add the agreed lines to `AGENTS.md` and `CLAUDE.md`.
5. Commit in the repo what was proposed, in the repo's own message style (`chore(kds): set up state` when it has none). No shell → list the files and the command.
6. `git status --short` shows nothing that this setup made.

## 5. Report and go on

The store, the files, the commits, what was not pushed. `~/.config/kds/config` has no role lines → one line: `kds-setup` picks a model per role; until then the defaults apply. `guards/hooks/` exists and is not on → offer `git config core.hooksPath guards/hooks`, and ask before running it (D16). Then go on with the task the user came with.

## Vault folder on this machine

`vault_root` is the vault's folder on this machine, kept in `~/.config/kds/config` and nowhere else.

1. Ask for the folder's full path. Never search the disk for it or guess.
2. Check that it is there with a read-only look. Missing → say so and ask again; never create a vault. The path is inside a project folder of the vault rather than its top → ask which is meant.
3. The user giving the path for this is the OK to save it: add the line `vault_root: <absolute path>` to `~/.config/kds/config`, creating the file with only that line when it is missing and keeping every other line. `~` is written out in full. No other key is touched here.
4. Say that it is saved, without the value.
