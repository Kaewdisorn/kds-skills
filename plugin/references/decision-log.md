# Decision log

> Adapted from pstack `skills/show-me-your-work/SKILL.md` (MIT, Copyright (c) 2026 Lauren Tan; full notice in the plugin's `NOTICE` file).

A trail a human can audit after stepping away: one row per decision in `<store>/decisions.md`. Keep it for autonomous runs, `figure-it-out` and any long or unattended work.

## Format

A markdown table, created with this header on first use:

```markdown
# Decisions

| ts | task | decision | why | evidence | result |
| --- | --- | --- | --- | --- | --- |
```

- **ts.** ISO 8601 UTC time (`2026-05-24T09:02Z`), from the shell's clock; no shell → the date.
- **task.** The plan or task in kebab case, with the slice or phase (`csv-export/2`).
- **decision.** What was chosen or done, one line.
- **why.** The reason in plain words. A principle that drove it → say it plainly, not as a tag.
- **evidence.** A pointer, never prose: a commit hash, `file:line`, a command and its exit status, a plan line.
- **result.** The outcome or the predicate's state: `tests green`, `reverted`, `held: push`, `inconclusive`, `open`.

Cells stay on one line: no line breaks, `|` written as `\|`. Public repo → no private data in any cell (D13).

## Writing rows

- Log decision points, not every action: a fork chosen, a unit done with its check, a pivot or revert and what triggered it, a blocker, an irreversible step held for the operator, a check that could not run. In a loop, one row per iteration.
- Write each row as you would tell a teammate what you did. Skip the trivial and the self-evident.
- **Append-only.** A wrong call gets a new row that supersedes it ("supersedes 09:40: …"). Never edit or delete a row.
- **Runs.** A run is one session. A run that adds to a log that already has rows starts with a row whose `decision` is `start`, naming the time range of earlier rows it did not write. Read the last rows first to see whether another run wrote since.
- Store `repo` → commit the log with the work it describes, so the tree ends clean.

## Before handing back

1. **Audit.** Walk this run's rows against what happened: every row maps to a real decision or action, every evidence pointer resolves (`git log`, the file, the plan), and a fork, pivot or dropped approach that shaped the work but has no row is a gap: add it. Correct the log with new rows, never the story.
2. **Trail review.** Take the first seat of `interrogate reviewers` (kds-mode **Start** config) on another tool or another model than this chat, and run it over the log and the diff, with the seat rules of `../skills/kds-mode/playbooks/interrogate.md` step 3 (read-only, the log and the diff in the prompt). It flags rows with weak or missing evidence, checks claimed without proof, risky choices, and gaps a skim would miss. Not a redo of the work. Start it; do not judge it unreachable without trying. No such seat in the config, or the attempt fails → `not reviewed:` with the reason and the error you saw.
3. **Reply.** End with an `Attention` section: `reviewed by <tool:model>` (or `not reviewed: <why>`) on its own line, then each flag with the row it points at. "No flags" is a valid value.
