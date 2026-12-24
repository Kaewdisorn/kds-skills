# Refactor into small skills

Goal: `kds` becomes a few small skills, each typed as a command when the situation calls for it, usable in any tool and simple to read. Written from scratch, not patched from `0.6.0`.
Done when: the 8 skills below each work alone in Claude Code, `agy` and Codex, and the branch is merged on the operator's yes.

## Now

- At: plan agreed with the operator on 2026-12-25, branch created, no skill written yet
- Next: step 1, `kds-review`
- Blocked by: nothing
- Branch: `refactor/skills`, in its own worktree: Claude Code reads the installed plugin from the `main` clone, so switching branch there would change the `kds` in use

## Decisions

- Shape after mattpocock-skills (small skills, one per situation), content from pstack and its playbooks · replaces D10 (one entry, three skills) and the "Models and effort" task
- The 8 skills: `kds-plan` (think and plan) · `kds-build` (feature, refactoring, tdd) · `kds-debug` (find the cause, fix) · `kds-review` (review, also by another vendor's model) · `kds-explain` (how, why) · `kds-pr` · `kds-save` (save, pause) · `kds-continue`
- Every skill works alone: no config, board, subagent or other CLI needed
- About 4 KB per `SKILL.md` · extra files are read only at the step that needs them
- Only `kds-save` and `kds-continue` touch the board
- No tool names in skill text: "use a subagent if you have one, else do it yourself" · a skill that needs another one reads its file
- Another vendor's model needs that vendor's CLI on the machine, signed in, and a shell in this chat · check that the command runs, not that its folder exists · none → a subagent, else say that no independent review was done · code goes to another vendor only when the user chose that
- No budget and no model per role: the chat's model, unless the user names one · config keeps at most the chosen reviewer and the vault folder
- The board format and the vault sync are carried over from `main`, not rewritten: they were tested across machines
- Left out for now: automatic routing, unattended runs, `kds-help`, `kds-setup`
- Start with `ref/`, `LICENSE`, the agent instructions and `.kds/` only (the operator) · manifest, guards, docs, `NOTICE` and `README.md` are written when a step needs them; the old ones are on `main`
- Version starts again at `0.0.0` (the operator)
- The board on `main` is frozen until the merge: progress is written on the branch only

## Steps

- [ ] 1. `kds-review`: settles the shape for the rest · with `NOTICE` (the MIT notice comes with the first adapted text) and a minimal manifest, `0.0.0`
  - verify: finds a seeded bug in Claude Code, `agy` and Codex · with no other CLI it still reviews and says which level it got
- [ ] 2. Guards for the new layout: secrets and local paths, commit message, manifest · before the first push of the branch, since the repo is public; until then scan by hand
- [ ] 3. `kds-debug`, `kds-plan`, `kds-build`
- [ ] 4. `kds-save`, `kds-continue`, with the board format and the vault sync · boards made by `0.6.0` still open
- [ ] 5. `kds-explain`, `kds-pr`
- [ ] 6. `README.md` and `docs/`, then the merge and the release
  - open: `0.0.0` is lower than the released `0.6.0`: the version check on `main` refuses it, and installed copies may not update by themselves (not tested) · decide before the merge
