# P8 vault store — plan

## Goal

A project's state can live in a private vault and work exactly as it does in `.kds/`, so an agent on any machine continues from the right place (`docs/plan.md` D6–D8, D23, D24).

Done when: one real project is opened, closed and continued on a second machine through the vault, with no state left in its code repo.

## Decisions

Settled with the operator, 2026-12-22:

- The project's folder in the vault is its `.kds/`: same files, same format (`state.md`, `log/`, `plans/`, `resume.md`, `decisions.md`) · other notes in that folder are left alone
- One store per project · no convert skill; a one-time move instead (D23)
- No branch rules in the vault · kds pushes the vault without asking when it closes or pauses; code repos still ask every time (D24)
- The vault never has to know about kds · its own hooks and format check stay on and are never skipped

Recommended, to confirm with the OK on the slices:

- **Q1 - Claim at the start:** when work starts, also push the `## In progress` line, so a session on another machine sees it → yes
- **Q2 - Project rules and note lists:** `state.md` keeps its five headings; they go in `rules.md` and `notes.md` beside it, named by one line each under `## Status` → yes
- **Q3 - Team repos:** `.kds/config` stays on the machine through `.git/info/exclude`, not committed → yes, asked per repo at setup
- **Q4 - Work with no code repo:** open the tool in the project's vault folder; a `state.md` there, under `vault_root`, makes that folder the store → yes
- **Q5 - Finished plans:** delete a plan once its phase is released, git keeps it (today's rule keeps the file) → yes

Sync rules (the design to test):

- Start: pull with fast-forward only, before reading state · it fails → stop and tell the operator
- Commit only the project's folder, never other changed files in the vault · the vault's own commit message rules win
- Push refused because the remote moved → pull with a merge once and push again · a conflict → abort the merge, stop and tell the operator · never force, reset, stash or skip a hook
- No shell → say the state may be old, change the files, and hand over the commands

## Slices

- [ ] 1. Open and close from the vault: `kds-mode` in a repo whose config names a vault project shows that project's next items, does a small task, and the updated state is on the vault's remote
  - waits on: —
  - verify: a throwaway code repo and a throwaway vault with a bare remote, Claude Code headless: a second vault clone has the new state and log · the code repo has no state file and nothing pushed · an unrelated changed file in the vault is not in the commit
- [ ] 2. Continue on another machine: a task paused or planned in one clone resumes from a second clone at the right step; a conflict stops with a clear message
  - waits on: 1
  - verify: pause in clone A, "continue" in clone B names the same next step · a plan resumes at its first unticked slice · conflicting edits to `state.md` → it stops, both versions still exist, no force push
- [ ] 3. Set up a new project in the vault: `kds-setup` asks for the vault folder, and the first `kds-mode` run offers vault or repo, creates the project folder after an OK, and keeps the config out of a team repo's commits
  - waits on: 1
  - verify: a machine with no user config and a fresh repo ends with a working vault store · `git status` in the repo is clean · the vault path is never printed
- [ ] 4. Move and repo-less work: an existing `.kds/` moves into the vault once, and kds runs from a vault project folder with no code repo
  - waits on: 3
  - verify: after the move the vault has every file with the same content, the repo has only its config, and pickup shows the same next items · started in a vault folder, a task opens and closes with one commit there
- [ ] 5. Release `0.5.0`: help answers vault questions, docs match, the skill text is reviewed
  - waits on: 2, 4
  - verify: `kds-help` answers "how do I keep state in a vault" with the right steps · slice 1 repeated on `agy` (no shell: it hands over the commands) · review by `agy:gemini-4-neon-high` reaches `pass` · `claude plugin validate plugin --strict` and `guards/check.py --all` pass · the push waits on the operator
- [ ] 6. Real use: one small real project runs from the vault on both machines
  - waits on: 5
  - verify: `live`: closed on one machine, continued on the other at the right step · needs the operator, and the vault's own format check to accept a `state.md` project first (work in the vault, recorded there)

## Out of scope

- Changing the vault's notes or retiring the operator's older workflow: separate work in the vault, after slice 6
