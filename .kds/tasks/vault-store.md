# Vault store (P8)

Goal: a project's state works the same in a private vault as in `.kds/`, short enough to read in one look, so an agent on any machine continues from the right place (`docs/plan.md` D6–D8, D23–D25).
Done when: one real project is opened, closed and continued on a second machine through the vault, with no state left in its code repo.

## Now

- At: slice 1, unit a done: this repo's `.kds/` uses the new format
- Next: the operator looks at the format, then unit b
- Blocked by: that look, and Q1, Q3, Q4 below (needed from slice 2)

## Decisions

- Board and cards (D25), in `.kds/` and the vault alike: easy for people to track, cheap for agents to read
- One card = one plan; slices and breakdowns stay inside it · a finished slice shrinks to one `done:` line with evidence and commit
- Only the main chat edits a card, workers report back · two sessions at once → two cards
- Work done in one go needs no card, only its board line · paused midway → it gets a card
- A finished card: lasting facts move to `notes.md` or `knowledge/`, a short summary to the log, then the card is deleted; git keeps it
- `rules.md` and `notes.md` hold project rules and lasting facts; opened only when needed
- One store per project, a one-time move, no convert skill (D23) · no branch rules in the vault, pushed without asking at close and pause (D24)
- The vault never has to know about kds; its hooks and format check are never skipped

To confirm (recommended: yes to all):

- Q1: also push the board line when work starts, so other machines see who works on what
- Q3: in a team repo `.kds/config` stays on the machine through `.git/info/exclude`, asked per repo at setup
- Q4: work with no code repo runs in the project's vault folder; a `state.md` there, under `vault_root`, makes it the store

Sync rules to test:

- Start: pull, fast-forward only, before reading state · fails → stop and say so
- Commit only the project's folder; the vault's own commit message rules win
- Push refused because the remote moved → merge once and push again · conflict → abort the merge, stop · never force, reset or stash
- No shell → say the state may be old, edit the files, hand over the commands

## Steps

- [ ] 1. Board and cards: `kds-mode` starts, pauses and continues a task from the board and one card alone
  - waits on: — · verify: throwaway repo, Claude Code headless: a planned task is paused mid-slice, a new session names the same next step without opening the log · an old `plans/` + `resume.md` store is still picked up
  - [x] a. this repo's `.kds/` converted as the sample
  - [ ] b. the format in the plugin: state format, plan, pickup, pause and close
  - [ ] c. every other playbook, help text and check that names `plans/` or `resume.md`
  - [ ] d. run the verify line, review the diff
- [ ] 2. Open and close from the vault: next items come from the vault project, and the new state is on the vault's remote
  - waits on: 1 · verify: throwaway repo and vault with a bare remote: a second clone has the new state · no state in the code repo, nothing pushed there · an unrelated changed vault file is not committed
- [ ] 3. Continue on another machine: a task paused in one clone resumes in a second at the right step; a conflict stops
  - waits on: 2 · verify: clone B names clone A's next step · conflicting edits → it stops, both versions exist, no force push
- [ ] 4. Set up a new project in the vault: `kds-setup` asks for the vault folder, the first `kds-mode` run offers vault or repo
  - waits on: 2 · verify: no user config + fresh repo → a working vault store, clean `git status`, vault path never printed
- [ ] 5. Move and repo-less work: a `.kds/` moves into the vault once; kds runs in a vault folder with no code repo
  - waits on: 4 · verify: same files and next items after the move, only the config left in the repo · a task in a vault folder opens and closes with one commit
- [ ] 6. Release `0.5.0`: help answers vault questions, docs match, the text is reviewed
  - waits on: 3, 5 · verify: slice 1 and 2 checks repeated on `agy` · review by `agy:gemini-4-neon-high` is `pass` · validate and `check.py --all` pass · the push waits on the operator
- [ ] 7. Real use: one small real project on both machines
  - waits on: 6 · verify: `live`, closed on one machine and continued on the other · the vault's format check must accept a `state.md` project first (separate work, in the vault)

Out of scope: changing the vault's notes, retiring the operator's older workflow.
