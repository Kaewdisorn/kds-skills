# Refactor into small skills

Goal: `kds` becomes a few small skills, each typed as a command when the situation calls for it, usable in any tool and simple to read. Written from scratch, not patched from `0.6.0`.
Done when: the 7 skills below each work alone in Claude Code, `agy` and Codex, and the branch is merged on the operator's yes.

## Now

- At: step 1, `kds-vault` and the minimal plugin (`0.0.0`) are written, manifests validate (`ran`), nothing tested
- Next: the operator reads `plugin/skills/kds-vault/SKILL.md`, then the tests in Claude Code
- Blocked by: the operator's reading
- Branch: `refactor/skills`, in its own worktree: Claude Code reads the installed plugin from the `main` clone, so switching branch there would change the `kds` in use

## Decisions

- Shape after mattpocock-skills (small skills, one per situation), content from pstack and its playbooks · replaces D10 (one entry, three skills) and the "Models and effort" task
- The 7 skills: `kds-vault` (create, continue and save a project's state) · `kds-plan` (think and plan) · `kds-build` (feature, refactoring, tdd) · `kds-debug` (find the cause, fix) · `kds-review` (review, also by another vendor's model) · `kds-explain` (how, why) · `kds-pr`
- Built one at a time in the order of the operator's own flow: `kds-vault` first, the operator picks each next one
- Every skill works alone: no config, state folder, subagent or other CLI needed
- About 4 KB per `SKILL.md` · extra files are read only at the step that needs them
- Only `kds-vault` touches the state · another skill that ends with work left says so in one line and names `kds-vault save`; it never saves by itself
- No tool names in skill text: "use a subagent if you have one, else do it yourself" · a skill that needs another one reads its file
- Another vendor's model needs that vendor's CLI on the machine, signed in, and a shell in this chat · check that the command runs, not that its folder exists · none → a subagent, else say that no independent review was done · code goes to another vendor only when the user chose that
- No budget and no model per role: the chat's model, unless the user names one · no config file at all
- Left out for now: automatic routing, unattended runs, `kds-help`, `kds-setup`
- Start with `ref/`, `LICENSE`, the agent instructions and `.kds/` only (the operator) · manifest, guards, docs, `NOTICE` and `README.md` are written when a step needs them; the old ones are on `main`
- Version starts again at `0.0.0` (the operator)
- The board on `main` is frozen until the merge: progress is written on the branch only

### `kds-vault`

- The user gives the path of the project's folder; nothing is remembered in the repo or on the machine (the operator) · replaces `kds-save`, `kds-continue`, `vault_root` and `store:`
- The path is given once per chat: `kds-vault <path>`, then `kds-vault save` · no path known in this chat → ask, never guess or search
- `<path>` with no board → create: show the full path, wait for the OK; the parent folder must exist
- `<path>` with a board → continue: pull, read the board and the card, say where the work stands
- `save` → update the board and the card, commit only the project's folder, push the vault without asking (as D24)
- Any folder works, one inside the code repo too, so no vault is needed · the push without asking is for a vault only: state inside a code repo is committed, never pushed
- The board names its repo: another repo open → warn before going on
- A failed pull, a conflict or a failing hook stops and says so · never force, never skip a hook, touch only the project's folder
- `SKILL.md` only picks create, continue or save · the board format and the sync rules are separate files, shortened from the tested ones on `main` without the config and the move
- `continue` changes no file, so there is no claim on a task: other machines see it at the first save (simpler than `0.6.0`)
- It never commits or pushes the code: `save` reports code that is not committed or pushed
- Moving an old `.kds/` into a vault is not in the first version

## Steps

- [ ] 1. `kds-vault`: settles the shape for the rest · with a minimal manifest, `0.0.0`, and `NOTICE` if text is adapted from `ref/`
  - verify: create, save, then continue in a fresh chat, on a throwaway repo and vault, in Claude Code · a wrong path, a failed pull and another repo's board each stop or warn · a board made by `0.6.0` still opens
  - later, not now (the operator): `agy`, near its quota, and Codex, not on this machine
  - the operator's real vault is not used: this machine's clone is behind, and its format check must accept a `state.md` project first
- [ ] 2. Guards for the new layout: secrets and local paths, commit message, manifest · before the first push of the branch, since the repo is public; until then scan by hand
- [ ] 3. The other skills, one step each, in the order the operator picks: `kds-plan`, `kds-build`, `kds-debug`, `kds-review`, `kds-explain`, `kds-pr`
  - verify for `kds-review`: finds a seeded bug in each tool · with no other CLI it still reviews and says which level it got
- [ ] 4. `README.md` and `docs/`, then the merge and the release
  - open: `0.0.0` is lower than the released `0.6.0`: the version check on `main` refuses it, and installed copies may not update by themselves (not tested) · decide before the merge
