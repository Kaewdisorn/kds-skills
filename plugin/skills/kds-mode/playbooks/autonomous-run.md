# Playbook: Autonomous run

> Adapted from pstack `skills/poteto-mode/playbooks/autonomous-run.md` (MIT, Copyright (c) 2026 Lauren Tan; full notice in the plugin's `NOTICE` file).

**You own the exit condition. Define done, then drive to it without stopping.** This playbook wraps the task's own playbook (or an approved plan) for "run until done", "don't stop", "going to bed", or a goal to drive to with no one watching.

No shell → kds-mode **Work** step 4: a predicate you cannot run is `not tested`, nothing is committed, and the run ends with the commands for the operator.

1. **The exit condition.** Before the first iteration, write it as a check that can fail: tests green, the repro fixed, every slice of a plan ticked. Never relax it later to declare victory.
2. **The work.** Route the task as kds-mode **Route** does. A task that needs a plan and has none approved → the plan playbook (`plan.md` in this folder) up to its OK: that one stop comes first, then the run goes through every slice (its step 12). An approved plan → run it from its first unticked slice, each slice through the plan playbook's steps 7–10 in full: its breakdown, the task playbook for each unit (workers included), its `done:` line, a log entry and a commit. Running unattended never shortens a playbook. Otherwise the task's playbook is the loop body.
3. **The decision log.** Read `../../../references/decision-log.md` and keep `<store>/decisions.md` from the first iteration: a `start` row when the log already has rows, then one row per iteration, written when the decision is made and committed with the work it describes, never batched at the end. A row left `open` or `pending` gets a later row with its outcome.
4. **Each iteration.** The smallest change the evidence justifies, checked against the exit condition, committed if it moved, reverted if it did not (`sequence-verifiable-units`). A change that "might help" and moved nothing is reverted, not left in.
5. **Mid-run finds are yours.** A related bug, a flaky check, a broken script, drift you can fix: fix it in its own commit, log a row, return to the exit condition. Reversible work is never parked for the operator (`never-block-on-the-human`).
6. **Stops.** Only the kds-mode **Autonomy** stops. An irreversible step (push, publish, delete, a message out) the operator did not ask for in this session, for this step, is held: log it with result `held: <step>`, go on with what does not depend on it, and list it in the reply. A wait on something outside the run (CI, a review) with nothing else to do → stop and report what is pending and the check to run.
7. **Plateau is not a stop.** No progress → change the approach (`attack-the-premise` after two failed fixes on one premise). The same blocker after 2 fix cycles, or a real dead end → stop and report, with the rows that show it.
8. **Done.** The exit condition passes on the real artifact → the decision log's **Before handing back**, then kds-mode **Close**, with the held steps and a `not reviewed` trail under `## Waiting on the user`.

**Reply:** the exit condition and its final state, iterations run, what landed (commits), what was reverted, the held steps, and the `Attention` section.
