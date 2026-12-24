# Board format

Plain markdown, no links or syntax of one tool. A session reads the board and one card, so both stay short.

## `state.md`: the board (about 2 KB)

One line per task. The heading above it is its status, written nowhere else: moving a task means moving its line.

```markdown
# <project> — state

> Repo: <name> · one line per task, its heading is its status · details in `tasks/<task>.md`

## In progress

- (none)

## Waiting on the user

- (none)

## Next

- (none)

## Status

- (none)

## Log

- `log/<YYYY-MM-DD>.md`, history only
```

- **A line:** `` - [tiny | mid | hard] <task> · <where it is> → `tasks/<task>.md` `` · no card → no arrow.
- **In progress:** where it is, and when it was saved: `step 2/6 · saved 2026-05-24 12:10`. Read the local time from the shell's clock at each save; it cannot be read → the date only, never a guessed time.
- **Waiting on the user:** what is needed from them.
- **Next:** at most 7 lines, in order. The rest goes in `backlog.md`.
- **Status:** checked facts that belong to no task. Never what a card already says.
- **Repo:** the code repo's name from its remote, without `.git`: `owner/name`, or only the last part when the remote is a local path. No remote → the folder's name. No code repo → `none`. An older board has no `Repo:` line: its title is the repo's name. Add the line at the next save.

## `tasks/<task>.md`: a card (about 6 KB)

For work that will not finish in this chat. Named in kebab case.

```markdown
# <Task>

Goal: <the goal>
Done when: <a check that can fail>

## Now

- At: <what is done>
- Next: <the first action on resume>
- Blocked by: <what, or nothing>
- Code: <branch> · <last commit> · <pushed or not, uncommitted files>
- Checked: <what, and how>
- Not checked: <what>

## Decisions

- <choice>: <why>

## Steps

- [x] 1. <title> · done: <evidence>
- [ ] 2. <title>
  - verify: <the check, and what passing looks like>
```

- `## Now` is overwritten, never added to.
- A finished step shrinks to its one `done:` line.
- Still too long → move the decisions that only finished steps needed to `notes.md`, and name that file on the card. Too long after that → the task is too big: split it into two cards.

## `log/<YYYY-MM-DD>.md`: history

Add a short section per save: what was done, with its evidence, what was not tested, choices and why. Nobody needs it to go on.

## A finished task

Add a summary to the log, move lasting facts to `notes.md`, then remove the board line and delete the card. A card that git does not hold yet is not deleted: say so and leave it.

## Private data

No passwords, keys or tokens in any file. The folder is in a public repo → also no host names, IPs, customer names, local paths or private notes.
