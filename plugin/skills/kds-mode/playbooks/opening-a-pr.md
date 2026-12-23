# Playbook: Opening a PR

> Adapted from pstack `skills/poteto-mode/playbooks/opening-a-pr.md` (MIT, Copyright (c) 2026 Lauren Tan; full notice in the plugin's `NOTICE` file).

**Only when the operator asks for a pull request in this session.** Pushing and opening a PR are irreversible and outward-facing: they wait for the operator's yes, every time.

Vault folder with no code repo → no pull request and no branch: say that a **Save** goes straight to the vault's branch, and stop.

No shell → write the title and body below, give the operator the branch, push and PR commands, and stop.

1. **The branch.** Work on a branch off the base branch (the repo's trunk unless the operator names one), never on the base itself. Work on the base → create the branch at the current commit and say so. Unrelated work stays out: move it to its own branch.
2. **The commits.** Small units that each land on their own, one-line conventional subjects. The working tree is clean before the next step. Clean up local history only for commits never pushed; never force push.
3. **Checks.** Run `verify:` (when set; else the repo's tests). Red → fix first, or stop and report. Green → do kds-mode **Close** steps 1–3 for this work (board, card, log); a task that ends with this PR is finished. Store `repo` → commit them; vault → hold these **Close** steps until the branch is pushed (step 7), so a declined or failed PR leaves the task open.
4. **Title:** `type(scope): subject`, naming a real symbol when one carries the change. **Body:** a one-minute brief under 40 lines with these `##` headings in order, empty ones dropped: `## Why`, `## What changed`, `## Scope`, `## Tradeoffs` (only rejected alternatives a reviewer would ask about), `## Blast radius`, `## Verification` (each check with its evidence tag). The repo's own rules on attribution apply; kds adds none.
5. **D13.** Public repo → the title, body and diff hold no secrets, IPs, host names, customer names, local paths or private notes. A hit → fix it before going on.
6. **Ask once.** Show the branch, the base, the remote, the title and the body, and ask to push and open the PR. Wait for a clear yes.
7. **On yes:** push the branch (never force).
   - No remote, or the push fails or is refused → stop before any PR command. Give the operator the push command, the title and the body. Never route around a refusal.
   - Pushed → with a vault store, do the held **Close** steps 1–3 and **Save** (`../../../references/vault-sync.md`) now. Then open the PR ready for review, not as a draft, with the host's CLI when present (GitHub: `gh pr create`, no `--draft`). No such CLI, or it fails → give the operator the title, the body and the host's compare page for the pushed branch.
8. Opening a PR ends here: no kds-mode **Close** (the state went in with step 3, or step 7 for a vault), and no watching CI or reviews unless asked.

**Reply:** the branch and base, the commits, the checks with evidence, the PR link or the reason there is none, and the title and body when the operator must open it.
