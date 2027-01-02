# Faults in a job, and a job that failed twice

Read this with `SKILL.md` when your check finds faults, or a worker reports that it failed twice.

## Who fixes

- A new worker in the same worktree, with the spec, the last report and the list of fixes.
- The same worker only for a small fix right after its report, or when it holds work that is hard to move.
- **A third round on one job** → before it starts, tell the user what is left and why.

## Failed twice on one problem

1. Both tries may share a wrong assumption. Find it in their two reports, and test it yourself before anyone tries again.
2. Then a new worker on the model of the role hard, with the spec, both reports and what your test showed. Tell the user in one line. Do not finish the job yourself: your context is the largest, and nobody would check your code.
3. That one fails too → stop this job and ask the user, with what was ruled out. The other jobs go on.
