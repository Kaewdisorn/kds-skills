# Playbook: Session pickup

> Adapted from pstack `skills/poteto-mode/playbooks/session-pickup.md` (MIT, Copyright (c) 2026 Lauren Tan; full notice in the plugin's `NOTICE` file).

**You own the resume point. Read the prior trail, don't redo it.**

No shell → skip every git and `verify:` step below, never read inside `.git/`, and mark them `not tested` (kds-mode **Work** step 4).

The trail is the board (`<store>/state.md`), one card (`<store>/tasks/<task>.md`), `git log` and `git status`, never a chat transcript. Do not open `log/`, `backlog.md` or other cards to resume; open one only when the card leaves a question it could answer, and say so. A `resume.md` or a `plans/` file → **Older stores** in `../../../references/state-format.md`.

1. Sync. (Vault folder with no code repo → already done by **Open**; skip.) With shell allowed and a remote set, run `git pull`. It fails → tell the user and stop; never force, reset or stash their work.
2. Read the board. The user named a task → its line; it has no card and no older-store file → it is new work: back to kds-mode **Route**, past this playbook. It sits under `## Waiting on the user` and the message does not answer what it waits on → read the card, ask for that, and stop. Otherwise the one line under `## In progress`; several → list them and ask which. Then read that task's card, and `rules.md` when `## Status` names it. The line shows another session, not paused, from about the last hour → ask whether it is still running; older → take it over and say so.
3. No task picked in step 2 (none named, nothing under `## In progress`) → "continue" and exactly one `## Waiting on the user` line with a card: read that card, and ask for what it waits on. Otherwise show `## Waiting on the user` and the top `## Next` items, then wait for a pick. Steps 4–7 are only for resuming work.
4. Reconstruct operational state: the branch, what already landed (`git log` since the last state change), uncommitted changes. The card is authoritative input. Resist re-deriving it.
5. Name the resume point: `Next` in the card's `## Now`, checked against its first unticked slice and unit whose waits-on are all ticked, and against `git log` (drift rules in `plan.md` step 7). Do not rerun finished work or a prior repro. The board stays as it is until step 7 gives the go.
6. Verify the inherited claims the next step depends on (the branch, the last check, a passing `verify:`) on the real artifact (`prove-it-works`). A prior self-report is not proof.
7. On the go, and not before: the task's line sits under `## In progress` with your tool and the time (vault store → **Claim**, `../../../references/vault-sync.md`). A card with slices → the **Run the plan** section of `plan.md` in this folder. Its OK is still missing and this message does not give it → show its slices and ask for the go. The message gives the OK → step 6 of `plan.md`, then slice 1. Approved, and the user said "continue" or named the task → that is the go: start the slice now. Approved, and no task in the message → show the resume point and ask for the go. A card without slices → route the remaining work to the matching playbook, or say none fits and work it under kds-mode **Work**. This playbook ends here.

**Reply:** where the last session stopped, what you inherited versus redid (ideally nothing redone), the resume point, and the next action, or the board's waiting and next lines and a question.
