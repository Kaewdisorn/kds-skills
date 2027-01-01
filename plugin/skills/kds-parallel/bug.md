# A job that is a bug

Read this with `SKILL.md` when a job is a bug, or a fix left one. It says which skill the spec names.

- **The cause is known** → `kds-build`, like any other job.
- **The cause is not known**, and one of these is true → `kds-debug`:
  - a fix was made and the same symptom is still there
  - it comes and goes
  - it used to work, or used to be fast
- Any other bug → `kds-build`: most are found while fixing them.

`kds-debug` runs once per bug, by a new worker on the model of the role hard. That is another model than the job had → tell the user in one line, and go on. Its spec has the exact symptom (what was run, what came out, what should), and what was tried and seen so far.

It finds no cause → stop that job and ask the user, with what was ruled out. The other jobs go on.
