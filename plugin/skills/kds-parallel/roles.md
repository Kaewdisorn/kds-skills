# A model for each role

Read this with `SKILL.md` when a role that this round needs has no model.

| Role | For |
| --- | --- |
| reading | searching code, long documents and logs |
| coding | features, tests, plain refactoring |
| hard | tangled code, the cause of a bug, analysis, a job that failed twice |
| review | the joined work, by another vendor's model |

Deciding is no role: you advise, the user decides. The user may add a role, or name a model for one job.

## Which model

The first that is there: the model named for the job, the role's in the prompt, the role's in the project's notes. A job with no role → give it one by the table, and say so. Yours are only jobs of a few lines that need no test of their own: doing the others yourself to save the question fills your context, and nobody else checks the code.

## None is there

1. Propose one: the cheapest that reads well for reading, the normal one for coding, the strongest for hard, the strongest general one of another vendor for review. Only models that are there, by the tool's own list (`orca agent models`, `agy models`, what your subagents can take), never from memory, and written as the list has them.
2. Show all four roles in one table: role, what it will do in this round, model with effort, and where that comes from (prompt, notes, or your proposal). Send it with your other early questions. Only the proposals need an answer, and "as proposed" is enough.
3. Jobs that have their model start at once. Only what has none waits: a job for its own, the review or a hard job when its time comes. No reader → read it yourself until the answer.

Every role has a model → ask nothing. The answer holds for this round. The user wants it each time → they can put the table in the project's notes: say so once, and do not write it there.
