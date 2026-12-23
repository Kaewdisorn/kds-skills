# Vault store (P8)

Goal: a project's state works the same in a private vault as in `.kds/`, short enough to read in one look, so an agent on any machine continues from the right place (`docs/plan.md` D6–D8, D23–D25).
Done when: one real project is opened, closed and continued on a second machine through the vault, with no state left in its code repo.

## Now

- At: slice 6, unit a: two review rounds done, all findings fixed and tested, verdict of round 2 still `fix-and-re-review`
- Next: the operator picks: a third round, or go on to unit b
- Blocked by: that pick

## Decisions

- Board and cards (D25), in `.kds/` and the vault alike: easy for people to track, cheap for agents to read
- One store per project, a one-time move, no convert skill (D23) · no branch rules in the vault, pushed without asking at close and pause (D24)
- The vault's hooks and format check are never skipped
- Q1, claim at the start: the board line is pushed when work starts · a signal, not a lock
- Q3, team repos (slice 4): `.kds/config` stays on the machine through a `.kds/.gitignore` holding `*`, asked per repo at setup (agents may not write in `.git/`) · the operator's own repos commit it · public repos: recommend the same as team repos, the config names a vault folder (the operator, 2026-12-23)
- Setup in a new repo (slice 4): in `setup-repo.md` · `.kds/` stays the default · a repo already set to a vault folder that is missing → stop and ask, never create
- Q4, no code repo (slice 5): open the tool in the project's vault folder; a `state.md` there, under `vault_root`, makes it the store, with no `.kds/` at all · opened at the vault's top → ask which project
- With a vault store the repo's `.kds/` holds only `config` (which vault folder, `verify:`); where the vault is on this machine stays in `~/.config/kds/config`
- A vault push is a plain `git push`, never a variant: the user's own ask or deny rule applies to it, and a denied push is reported in the reply, not on the board (an early run passed the ask rule by adding a flag)
- The user's own unpushed vault commits are not pushed along without asking once
- The sync rules are in `plugin/references/vault-sync.md` · staged changes outside the project's folder block a merge: stop and name them, never unstage for the user
- Push tests run headless with `--setting-sources project`, throwaway repos only, with the operator's OK (2026-12-23)
- A pause never pushes the code (D14), so the card marks an unpushed branch and the reply gives the push command; the other machine stops and never rebuilds the work
- No pull of the vault, for any reason (no shell, denied, offline, diverged) → stop and ask before any edit to code or state; only the user's yes to that question goes on, and the reports then say the state may be old (the operator, 2026-12-23)
- The move (slice 5, the operator, 2026-12-23): in `move-to-vault.md` · only when asked for · the old files go only after the vault push · never merge two boards · no move back until someone needs it

## Steps

- [x] 1. Board and cards · done: Claude Code headless on throwaway repos (`ran`): plan, pause mid-slice, fresh resume without the log, finish and delete the card, old store continued, paused and converted; reviews by `agy:gemini-4-neon-high`, log 2026-12-22 · "track work on a board with one card per task" and the fixes after it
- [x] 2. Open and close from the vault · done: Claude Code headless on a throwaway repo and vault (`ran`): claim, run and close reach a fresh vault clone, a moved remote is merged and pushed, unrelated vault files and the code remote untouched, log 2026-12-23 · "open, claim and save state in a vault store" and the fixes after it
- [x] 3. Continue on another machine · done: Claude Code headless, two clones of a throwaway repo and vault (`ran`): B resumes at A's next step and finishes; vault not pulled → B stops before any edit; code not pushed → B stops and names the push; conflicting board lines at the open and at a save → it stops with both versions kept, and merges once the user picks, log 2026-12-23 · "say at a pause when unpushed code blocks other machines", "stop before any edit when the vault was not pulled"
- [x] 4. Set up a new project in the vault · done: Claude Code headless, throwaway repos and vaults (`ran`): no user config + fresh repo → working vault store, clean `git status`, vault path never printed; joining from a second clone, a declined folder, a missing folder and `.kds/` as before; `kds-setup` asks for the vault and keeps it, log 2026-12-23 · "set up a new project in the vault", "hide the local .kds folder with its own gitignore", "close repo setup gaps found in review"
- [x] 5. Move and repo-less work · done: Claude Code headless, throwaway repos and vaults (`ran`): `.kds/` moved with the same bytes and next items, only the config left; a rejected push, another board at the target, a repo behind its remote and a cut-off move with a lost line all stop; a task in a vault folder opens and closes with one commit, log 2026-12-23 · "move the state into the vault and work without a code repo"
- [ ] 6. Release `0.6.0`: help answers vault questions, docs match, the text is reviewed
  - waits on: 3, 5 · verify: slice 1 and 2 checks repeated on `agy` · review by `agy:gemini-4-neon-high` is `pass` · validate and `check.py --all` pass · the push waits on the operator
  - [ ] a. review by `agy:gemini-4-neon-high`, fix, again until `pass`, at most 2 rounds before asking
  - [ ] b. slice 1 and 2 checks on `agy`, vault stop included
  - [ ] c. help answers vault questions, docs match
  - [ ] d. version `0.6.0`, validate, `check.py --all`, then wait for the push
- [ ] 7. Real use: one small real project on both machines
  - waits on: 6 · verify: `live`, closed on one machine and continued on the other · the vault's format check must accept a `state.md` project first (separate work, in the vault) · the operator decides before it: approve each vault push, or change this machine's own ask rule for `git push`

Out of scope: changing the vault's notes, retiring the operator's older workflow.
