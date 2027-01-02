# Workers in Orca

Read this with `SKILL.md`. How to start, message and end a worker is in Orca's own guide: run `orca skills get orchestration`, and load its `parallel-start` reference to start several. Here is only what it leaves out, or what this skill does another way. The user started this skill, so these win over the guide.

## Starting

- At most 3 workers at once, not 4.
- A new worktree starts from the project's default branch, not from yours: pass `--base-branch` with the start commit, or with the checked branch of the job it builds on. Then compare `git rev-parse HEAD` in that worktree with the commit you meant, as the receipt names only the ref.
- Pass the prompt's `--model` and `--effort`, and compare both with the receipt. What the receipt does not show is "not seen": say so, do not assume it.

## Checks and fixes

- The guide reruns checks only for a gap or a contradiction. Here every report gets the whole of step 3 in `SKILL.md`.
- The guide sends fixes to the worker that did the job. Here a round of fixes is an explicit fresh start: `worker-start --worktree <selector of that job's worktree>` with a new spec file, and no `--name` or `--base-branch`. The first worker must have ended its turn, so that two never write in one worktree. `send` is for the same-worker cases in `fixes.md` and for answers.
- A worker that stands still at a usage limit is not a failed one: Orca goes on with it. Start no second worker for its job.

## Joining, review and the end

- The joined branch needs a worktree of its own too: start no worker for it, use `orca worktree create` with `--base-branch`.
- The review is `kds-review` with its own copies, run by you: a worker in a worktree would see the whole history, also what that vendor must never see.
- Leave the workers' worktrees until the user has answered about the merge. Then remove only those you started, with `orca worktree rm --worktree <selector> --delete-branch`: it keeps a branch that is not proven merged. Never add `--force`; a refusal goes in the report.
