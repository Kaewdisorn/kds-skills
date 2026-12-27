# Build the next slice of a plan

Read this with `SKILL.md`: its steps hold, except "Stop before any edit" below replaces step 1.3. One run builds one slice. The plan and its card are read, never edited, ticked, moved or committed: only `kds-vault` writes them.

## Find the slice

1. The plan is the file the user names, else the card opened in this chat, else the plan written in this chat. Several fit → ask which. None → ask for it, never search for one. Read a card again from its file: it may have changed.
2. The slice is the one the user names, else the first that is not ticked. None left → say all are done and stop. A plan that is only in the chat has nobody to tick it: what this chat built and checked on the real product, or the user called done, counts as ticked.
3. Read the card's `## Now`, the plan's decisions, what the slice waits on and its `verify`, then the code it touches and the commits since the plan. Decisions marked as the user's (or unmarked) are not yours to change.

## Stop before any edit

Look at all four before you change a file. One is true → edit nothing, not even a part that looks safe, say what you saw, and stop:

- **It is already built (or partly built)**: the code or a commit has this slice, or one it waits on, and the card does not tick it → name the commit or changes, and say to run `kds-vault save` first; if the changes are uncommitted or only part of the slice, ask whether to finish, commit or drop them. Do not start a later slice.
- **It waits on something not done**: a slice, a point under "Not clear yet", `Blocked by` in `## Now`, or the card's branch or commit is not on this machine → name it, and offer `kds-build <that slice>` or what settles it. Do not build both or redo unpushed work.
- **The code no longer fits the plan**: something the slice or a decision rests on is gone or works another way → quote the plan and the code, propose the change, and give `kds-plan <the change>`. A moved file or a new name with the same behaviour is no misfit: go on, and say so in the reply.
- **A step is hard to undo**: it deletes, cuts or rewrites data already stored, or breaks an interface others use → say what would be lost and for whom, propose a safe way such as a backup, and ask. The plan asking for it is not the OK; an answer in this chat to that question is. Adding a column or a table is not such a step.

## Build it

1. Break the slice into small steps, each with its check. Write a short note to the user naming those steps in order before your first edit (even if the slice was discussed earlier), then go on without an OK.
2. Build this slice only. What a later slice adds stays out, also when it would be one more line.
3. The slice's `verify` is part of the check on the real product: do what it says, and compare.
4. A stop above turns up while you build → stop there, commit nothing, and say what is changed so far.

**Reply** adds: the slice, by number and title · its `verify` and what you saw · the next slice, not started · `kds-vault save` to record this one — if the plan is only in this chat, say so and give `kds-vault save <folder>` instead.
