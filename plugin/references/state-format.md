# State and config format

Shared contract loaded by `kds-mode` (and followed by `kds-setup` and `kds-help`). Plain markdown only — no wikilinks or tool-specific syntax (D12).

## Store locations (D6–D8)

- **Repo config (always inside the git repo):** `<repo>/.kds/config` (optional for `store: repo`; required for `store: vault:…`). Never place absolute paths here (D7).
- **State store (`<store>`):**
  - `store: repo` (default) → `<repo>/.kds/`
  - `store: vault:<relative-path>` → `<vault_root>/<relative-path>/` (where `<relative-path>` must not start with `/` or contain `..`)
- **No code repo:** the tool is open in a project's folder inside the vault → that folder is the store, with no `.kds/` ([vault-sync.md](vault-sync.md), **No code repo**). An existing `.kds/` moves into the vault once, when the user asks: [move-to-vault.md](move-to-vault.md).
- **User config (machine-local, never committed):** `~/.config/kds/config`.

If repo config sets `store: vault:<rel>` and `vault_root` is unset, ask for it ([setup-repo.md](setup-repo.md)). If `<vault_root>/<rel>` does not exist after the vault was pulled, **stop and ask**. Never fall back to `.kds/`, and never create that folder or a vault (D8); only the setup of a new repo creates a project folder, after an OK. A vault that could not be pulled, for any reason, also stops and asks before anything is edited. Pulling, committing and pushing a vault store: [vault-sync.md](vault-sync.md).

## Files inside `<store>/`

A board and cards: `state.md` shows every task on one page, `tasks/<task>.md` holds all that is needed to go on with one task. A session reads the board and one card. Nothing else in the store is read at the start.

### `state.md`: the board (about 2 KB, never over 80 lines)

One line per task. The heading it sits under is its status, and that status is written nowhere else: moving a task means moving its line. Keep these five headings:

```markdown
# <repo-name> — state

> The board: one line per task, its heading is its status · details in `tasks/<task>.md` · public file: no private data (D13)

## In progress

- (none)

## Waiting on the user

- (none)

## Next

- [tiny | mid | hard] <task> → `tasks/<task>.md`

## Status

- <current verified facts that belong to no task>

## Log

- `log/<YYYY-MM-DD>.md`, history only
```

- **A line:** `` - [size] <task> · <where it is> → `tasks/<task>.md` ``. No card → no arrow.
- **`## In progress`:** where it is, then who and since when: `slice 2/6 · <tool> · 2026-05-24 11:30`, or `slice 2/6 · paused 2026-05-24 12:10`. Local time from the shell's clock; no shell → the date.
- **`## Waiting on the user`:** what is needed from them (`OK on the plan`, `pick a name`). A task that cannot go on without the user sits here, not under `## In progress`.
- **`## Next`:** at most 7 lines, in order. The rest goes in `backlog.md`.
- Remove the D13 note when the store is a vault, or when the user confirms the repo is private.

### `tasks/<task>.md`: a card (about 6 KB)

One card per planned or paused task, named in kebab case. A plan is its card: slices never get cards of their own. Work finished in one go needs no card.

```markdown
# <Task>

Goal: <the goal>
Done when: <a check that can fail>

## Now

- At: <slice and unit, or what is done>
- Next: <the first action on resume>
- Blocked by: <what, or nothing>

## Decisions

- <choice>: <why, with its evidence>

## Steps

- [x] 1. <title> · done: <evidence>, <commit subjects>
- [ ] 2. <title>: <what it demos>
  - waits on: 1 · verify: <the check, and what passing looks like>
  - [ ] a. <unit, written only when the slice starts>
```

- **`## Now`** is overwritten, never appended to. It must be enough for a cold start without the log.
- **A finished slice** shrinks to its one `done:` line; its units and `verify:` go.
- **Over 6 KB** after that → the task is too big: split it into two cards.
- **One writer.** Only the main chat edits the board and the cards; workers report back. Two sessions at once → two cards.
- **A finished task:** facts worth keeping go to `notes.md` or `knowledge/`, a short summary to the log, and the card is committed in its final form, then deleted in the closing commit with its board line, so git keeps it. A card git does not hold (no shell, no commit) is never deleted: say so and leave it.

### `log/<YYYY-MM-DD>.md` (append-only, history)

Append a short section per session or milestone, headed `## <task or session>`: actions with evidence tags (`read`, `ran`, `live`), items `not tested`, reversible choices and why, what is left. Never needed to go on; open it to look back.

### Optional files (created on demand, opened only when needed)

- **`backlog.md`** — tasks for later, one line each.
- **`rules.md`** — rules of this project that belong in no repo instruction file. Name it under `## Status`: a session that changes anything reads it.
- **`notes.md`, `knowledge/`** — lasting facts.
- **`decisions.md`** — append-only decision log for autonomous, `figure-it-out` and other long runs: `| ts | task | decision | why | evidence | result |`; rules in [decision-log.md](decision-log.md).

### Older stores (`plans/`, `resume.md`)

Stores written before the cards keep a plan in `plans/<task>.md` and a pause note in `resume.md`. Read them, offer once to convert, and give new tasks cards. Until the user says yes, a task that has these files keeps them, and this section wins over what a playbook says about its card:

- The plan file holds its goal, decisions and slices, `resume.md` its `## Now`. A pause writes `resume.md`; no second card is made. Its board line keeps pointing at `plans/<task>.md` or `resume.md`, never at a card, and those files are committed where a playbook commits the card.
- The task is done → its board line goes, the plan file stays. `resume.md` is deleted once git holds it, else left, and say so.

Converting, only after an OK and only where the change can be committed (no shell → leave the files): each open plan moves to `tasks/<task>.md` in the card format, `resume.md` becomes the `## Now` of its task's card (a task with no plan gets a new card), then `resume.md` is deleted, the board lines point at the cards, and that is one commit. Finished plans stay unless the user says to delete them.

## Config format and keys (D9)

Simple `key: value` lines (`#` comments allowed) so file-reading tools can parse them with no shell command.

Resolution order: **repo `.kds/config` → user `~/.config/kds/config` → defaults below**.

| Key | Scope | Values | Default |
| --- | --- | --- | --- |
| `store` | repo | `repo` \| `vault:<relative-path>` | `repo` |
| `vault_root` | user only | directory path (required only when `store: vault:…`) | unset |
| `verify` | repo | the command (or short how-to) that proves this repo's behaviour; offered by `kds-setup` | unset |
| `budget` | user only | `large` \| `medium` \| `small` (role default efforts lowered 0 / 1 / 2 steps on `xhigh > high > medium > low`) | `large` |
| role lines | user only | `feature, refactoring`, `bug-fix`, `judgment and prose`, `swarm workers`, `interrogate reviewers`: `<tool>:<model>[:<effort>]`, a comma list for the panel, or `inherit-parent` | the defaults in `kds-setup` |

`kds-setup` writes the user keys; the setup of a repo may add `vault_root`. The main chat has no line: it runs on the model the user picked in the tool.

## Public-repo rule (D13)

When `store: repo` in a public repo, state and log files must contain **no** secrets, tokens, IPs, host names, customer names, local paths, session IDs or private notes.
