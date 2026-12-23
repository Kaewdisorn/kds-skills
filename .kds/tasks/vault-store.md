# Vault store (P8)

Goal: a project's state works the same in a private vault as in `.kds/`, short enough to read in one look, so an agent on any machine continues from the right place (`docs/plan.md` D6–D8, D23–D25).
Done when: one real project is opened, closed and continued on a second machine through the vault, with no state left in its code repo.

## Now

- At: slice 2, units a and b built on branch `feat/vault-open-close` (2 commits, not merged)
- Next: run a close with the final text where the push is allowed, then the "remote moved" run; both pass → tick slice 2 and merge
- Blocked by: this machine's own permission rule asks before every `git push`, and a headless run cannot answer · the operator picks: test without the user settings (throwaway repos only), or approve the push in an interactive session
- Verified (`ran`): claim before the code, commits hold only the project's folder, no state in the code repo and nothing pushed there, a failing hook and a missing vault stop · Unverified: the push with the final text, the merge when the remote moved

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
- Q3, team repos (slice 4): `.kds/config` stays on the machine through `.git/info/exclude`, asked per repo at setup · the operator's own repos commit it
- Q4, no code repo (slice 5): open the tool in the project's vault folder; a `state.md` there, under `vault_root`, makes it the store, with no `.kds/` at all · opened at the vault's top → ask which project
- With a vault store the repo's `.kds/` holds only `config` (which vault folder, `verify:`); where the vault is on this machine stays in `~/.config/kds/config`
- A vault push is a plain `git push`, never a variant: the user's own ask or deny rule applies to it, and a denied push is reported in the reply, not on the board (an early run passed the ask rule by adding a flag)
- Only a task with a board line is claimed; a small task without one is not
- A finished card is deleted in the vault too: its git keeps it

Sync rules to test:

- Start: pull, fast-forward only, before reading state · fails → stop and say so
- Commit only the project's folder; the vault's own commit message rules win
- Push refused because the remote moved → merge once and push again · conflict → abort the merge, stop · never force, reset or stash
- No shell → say the state may be old, edit the files, hand over the commands

## Steps

- [x] 1. Board and cards · done: Claude Code headless on throwaway repos (`ran`): plan, pause mid-slice, fresh resume without the log, finish and delete the card, old store continued, paused and converted; reviews by `agy:gemini-4-neon-high`, log 2026-12-22 · "track work on a board with one card per task" and the fixes after it
- [ ] 2. Open and close from the vault: next items come from the vault project, and the new state is on the vault's remote
  - waits on: 1 · verify: throwaway repo and vault with a bare remote: a second clone has the new state · no state in the code repo, nothing pushed there · an unrelated changed vault file is not committed
  - [x] a. The sync steps (open, claim, save) in one reference, and every place that commits state points at them
  - [ ] b. Throwaway repo and vault with bare remotes: a task closes, a planned task is claimed and closed, headless
  - [ ] c. Edge runs: the remote moved, a failing vault hook, a missing vault
- [ ] 3. Continue on another machine: a task paused in one clone resumes in a second at the right step; a conflict stops
  - waits on: 2 · verify: clone B names clone A's next step · conflicting edits → it stops, both versions exist, no force push
- [ ] 4. Set up a new project in the vault: `kds-setup` asks for the vault folder, the first `kds-mode` run offers vault or repo
  - waits on: 2 · verify: no user config + fresh repo → a working vault store, clean `git status`, vault path never printed
- [ ] 5. Move and repo-less work: a `.kds/` moves into the vault once; kds runs in a vault folder with no code repo
  - waits on: 4 · verify: same files and next items after the move, only the config left in the repo · a task in a vault folder opens and closes with one commit
- [ ] 6. Release `0.6.0`: help answers vault questions, docs match, the text is reviewed
  - waits on: 3, 5 · verify: slice 1 and 2 checks repeated on `agy` · review by `agy:gemini-4-neon-high` is `pass` · validate and `check.py --all` pass · the push waits on the operator
- [ ] 7. Real use: one small real project on both machines
  - waits on: 6 · verify: `live`, closed on one machine and continued on the other · the vault's format check must accept a `state.md` project first (separate work, in the vault)

Out of scope: changing the vault's notes, retiring the operator's older workflow.
