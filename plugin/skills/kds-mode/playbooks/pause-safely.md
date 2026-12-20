# Playbook: Pause safely

> Adapted from pstack `skills/poteto-mode/playbooks/pause-safely.md` (MIT, Copyright (c) 2026 Lauren Tan; full notice in the plugin's `NOTICE` file).

**You own a clean stop. Leave a checkpoint a cold-start agent can resume from.** Explicit only: on "keep going", "going to bed, keep going" or "don't stop", do not pause.

1. Stop at a safe boundary. Finish the current atomic step or back out of it. Start nothing new, and stop any subagent you started.
2. Take no irreversible action to pause. No push and no PR; every commit stays local.
3. Make the work durable. Commit uncommitted edits as one `wip: <task>` commit on the current branch so nothing is lost. A broken tree → say so in the subject, for example `wip: <task> (tests failing)`. No shell → kds-mode **Work** step 4.
4. Write `<store>/resume.md` with these lines: `task`, `branch`, `last_commit` (the step 3 commit, or `HEAD` when there was nothing to commit; `unknown` with no shell), `done_when`, `verified` (with evidence tags), `unverified`, `next_step`, `blockers`, `key files`. A plan exists → point at its slice instead of copying it.
5. Point `## In progress` in `<store>/state.md` at `resume.md`, add a log entry, and commit `resume.md`, `state.md` and the log together as `chore(kds): pause <task>` (store `repo`) so the tree ends clean.

**Reply:** where you are in the work, what is on disk versus only in this chat (paths, no diff dumps), the commits made and whether the tree is clean, and the first action on resume. This is a pause, not a final report: stop after this reply and do not run kds-mode **Close**.
