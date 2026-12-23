# Vault store (P8)

Goal: a project's state works the same in a private vault as in `.kds/`, short enough to read in one look, so an agent on any machine continues from the right place (`docs/plan.md` D6–D8, D23–D25).
Done when: one real project is opened, closed and continued on a second machine through the vault, with no state left in its code repo.

## Now

- At: slice 4 started, slices 1–3 on `main`, not pushed
- Next: unit 4a
- Blocked by: nothing

## Decisions

- Board and cards (D25), in `.kds/` and the vault alike: easy for people to track, cheap for agents to read
- One card = one plan; slices and breakdowns stay inside it · a finished slice shrinks to one `done:` line with evidence and commit
- Only the main chat edits a card, workers report back · two sessions at once → two cards
- Work done in one go needs no card, only its board line · paused midway → it gets a card
- A finished card: lasting facts move to `notes.md` or `knowledge/`, a short summary to the log, then the card is deleted; git keeps it
- `rules.md` and `notes.md` hold project rules and lasting facts; opened only when needed
- One store per project, a one-time move, no convert skill (D23) · no branch rules in the vault, pushed without asking at close and pause (D24)
- The vault never has to know about kds; its hooks and format check are never skipped
- Q1, claim at the start (slice 2): the board line is pushed when work starts, so other machines see who works on what · a signal, not a lock
- Q3, team repos (slice 4): `.kds/config` stays on the machine through `.git/info/exclude`, asked per repo at setup · the operator's own repos commit it · public repos: recommend the same as team repos, the config names a vault folder (the operator, 2026-12-23)
- Setup in a new repo (slice 4, the operator, 2026-12-23): `.kds/` stays the default · vault picked and its project folder missing → offer to create it, after an OK · no `vault_root` on this machine → `kds-mode` asks for that one value and goes on · a repo already set to a vault folder that is missing → still stop and ask, never create
- Q4, no code repo (slice 5): open the tool in the project's vault folder; a `state.md` there, under `vault_root`, makes it the store, with no `.kds/` at all · opened at the vault's top → ask which project
- With a vault store the repo's `.kds/` holds only `config` (which vault folder, `verify:`); where the vault is on this machine stays in `~/.config/kds/config`
- A vault push is a plain `git push`, never a variant: the user's own ask or deny rule applies to it, and a denied push is reported in the reply, not on the board (an early run passed the ask rule by adding a flag)
- Only a task with a board line is claimed; a small task without one is not
- A finished card is deleted in the vault too: its git keeps it
- The user's own unpushed vault commits are not pushed along without asking once
- The sync rules are in `plugin/references/vault-sync.md` · staged changes outside the project's folder block a merge: stop and name them, never unstage for the user
- Push tests run headless with `--setting-sources project`, throwaway repos only, with the operator's OK (2026-12-23)
- A pause never pushes the code (D14), so the card marks an unpushed branch and the reply gives the push command; the other machine stops and never rebuilds the work
- No pull of the vault, for any reason (no shell, denied, offline, diverged) → stop and ask before any edit to code or state; only the user's yes to that question goes on, and the reports then say the state may be old (the operator, 2026-12-23)

## Steps

- [x] 1. Board and cards · done: Claude Code headless on throwaway repos (`ran`): plan, pause mid-slice, fresh resume without the log, finish and delete the card, old store continued, paused and converted; reviews by `agy:gemini-4-neon-high`, log 2026-12-22 · "track work on a board with one card per task" and the fixes after it
- [x] 2. Open and close from the vault · done: Claude Code headless on a throwaway repo and vault (`ran`): claim, run and close reach a fresh vault clone, a moved remote is merged and pushed, unrelated vault files and the code remote untouched, log 2026-12-23 · "open, claim and save state in a vault store" and the fixes after it
- [x] 3. Continue on another machine · done: Claude Code headless, two clones of a throwaway repo and vault (`ran`): B resumes at A's next step and finishes; vault not pulled → B stops before any edit; code not pushed → B stops and names the push; conflicting board lines at the open and at a save → it stops with both versions kept, and merges once the user picks, log 2026-12-23 · "say at a pause when unpushed code blocks other machines", "stop before any edit when the vault was not pulled"
- [ ] 4. Set up a new project in the vault: `kds-setup` asks for the vault folder, the first `kds-mode` run offers vault or repo
  - waits on: 2 · verify: no user config + fresh repo → a working vault store, clean `git status`, vault path never printed
  - [ ] a. `kds-mode` in a new repo: asks repo or vault, asks for a missing `vault_root`, creates the project folder after the OK, commits or excludes `.kds/config`
  - [ ] b. `kds-setup` asks for the vault folder, keeps it on a rerun
  - [ ] c. help and docs say the same
  - [ ] d. headless runs: vault picked with no user config · team repo · second clone joins the existing folder · repo picked · configured folder missing
- [ ] 5. Move and repo-less work: a `.kds/` moves into the vault once; kds runs in a vault folder with no code repo
  - waits on: 4 · verify: same files and next items after the move, only the config left in the repo · a task in a vault folder opens and closes with one commit
- [ ] 6. Release `0.6.0`: help answers vault questions, docs match, the text is reviewed
  - waits on: 3, 5 · verify: slice 1 and 2 checks repeated on `agy` · review by `agy:gemini-4-neon-high` is `pass` · validate and `check.py --all` pass · the push waits on the operator
- [ ] 7. Real use: one small real project on both machines
  - waits on: 6 · verify: `live`, closed on one machine and continued on the other · the vault's format check must accept a `state.md` project first (separate work, in the vault) · the operator decides before it: approve each vault push, or change this machine's own ask rule for `git push`

Out of scope: changing the vault's notes, retiring the operator's older workflow.
