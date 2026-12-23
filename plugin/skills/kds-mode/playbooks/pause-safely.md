# Playbook: Pause safely

> Adapted from pstack `skills/poteto-mode/playbooks/pause-safely.md` (MIT, Copyright (c) 2026 Lauren Tan; full notice in the plugin's `NOTICE` file).

**You own a clean stop. Leave a checkpoint a cold-start agent can resume from.** Explicit only: on "keep going", "going to bed, keep going" or "don't stop", do not pause.

1. Stop at a safe boundary. Finish the current atomic step or back out of it. Start nothing new, and stop any subagent you started.
2. Take no irreversible action to pause. No push and no PR; every commit stays local (a vault store's **Save** still pushes the vault).
3. Make the work durable. (Vault folder with no code repo → skip this step and the branch lines below: the **Save** at the end takes the work and the state.) Commit uncommitted edits as one `wip: <task>` commit on the current branch so nothing is lost. A broken tree → say so in the subject, for example `wip: <task> (tests failing)`. No shell → kds-mode **Work** step 4.
4. Bring the task's card up to date so a cold start needs nothing else: add new decisions to `## Decisions`, tick what is done under `## Steps`, and overwrite `## Now` with `At`, `Next` (the first action on resume), `Blocked by`, then `Branch` (with `not pushed` when the remote lacks its commits), `Last commit` (the step 3 commit, or `HEAD` when there was nothing to commit; `unknown` with no shell), `Verified` (with evidence tags), `Unverified`, `Key files`. No card yet → create one in the format of `../../../references/state-format.md`, with the goal, the done-when, the decisions made and the remaining steps.
5. The task has exactly one board line, with the arrow to its card: under `## In progress` with `paused <date> <time>`, or under `## Waiting on the user` when only the user can unblock it. Add or move it, and remove an older line for the task. Add a log entry, and commit the card, the board and the log together as `chore(kds): pause <task>` so the tree ends clean (vault store → **Save**, `../../../references/vault-sync.md`).

**Reply:** where you are in the work, what is on disk versus only in this chat (paths, no diff dumps), the commits made and whether the tree is clean, and the first action on resume. Vault store and code commits not on the remote → say that other machines see the card but cannot go on until the code is pushed, and give the exact push command. This is a pause, not a final report: stop after this reply and do not run kds-mode **Close**.
