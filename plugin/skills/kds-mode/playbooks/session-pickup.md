# Playbook: Session pickup

> Adapted from pstack `skills/poteto-mode/playbooks/session-pickup.md` (MIT, Copyright (c) 2026 Lauren Tan; full notice in the plugin's `NOTICE` file).

**You own the resume point. Read the prior trail, don't redo it.**

No shell → skip every git and `verify:` step below, never read inside `.git/`, and mark them `not tested` (kds-mode **Work** step 4).

The trail is the state store and git, never a chat transcript: `<store>/state.md`, `<store>/resume.md` (only while paused), `<store>/plans/`, the newest `<store>/log/` file, `git log` and `git status`.

1. Sync. With shell allowed and a remote set, run `git pull`. It fails → tell the user and stop; never force, reset or stash their work.
2. Locate the trail. Read `state.md`. `## In progress` points at `resume.md` or a plan → read it; a `resume.md` that names a plan → read that plan too. Read the last section of the newest log. Large trails go to a subagent; keep the reduced timeline here (`guard-the-context-window`).
3. Nothing in progress (no plan, no `resume.md`, `## In progress` empty) → show the top `## Next` items and `## Waiting on the user`, then wait for a pick. Steps 4–7 are only for resuming work.
4. Reconstruct operational state: the branch, what already landed (`git log` since the last state change), uncommitted changes, open items, decisions made. The trail is authoritative input. Resist re-deriving it.
5. Diff done against pending and name the resume point. A plan → the first unticked slice whose waits-on are all ticked, checked against `git log` (drift rules in `plan.md` step 7). A pause → `next_step` in `resume.md`, inside its plan slice when it names one. Do not rerun finished work or a prior repro.
6. Verify the inherited claims the next step depends on (the branch, the last check, a passing `verify:`) on the real artifact (`prove-it-works`). A prior self-report is not proof.
7. A plan → its **Run the plan** section (`plan.md` in this folder). Still waiting for the OK → show its slices and ask for the go. Approved, and the user said "continue" → that is the go: start the slice now. Approved, and no task in the message → show the resume point and ask for the go. Otherwise route the remaining work to the matching playbook, or say none exists yet and work it under kds-mode **Work**. This playbook ends here.

**Reply:** where the last session stopped, what you inherited versus redid (ideally nothing redone), the resume point, and the next action, or the `## Next` list and a question.
