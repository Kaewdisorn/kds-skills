---
name: kds-vault
description: Creates, continues or saves a project's state (a board and one card per task) in a folder the user names, so any agent on any machine can go on from it. Use when the user runs kds-vault with a folder path, or kds-vault save.
argument-hint: "<path of the project's folder> | save"
disable-model-invocation: true
allowed-tools: Read
---

# kds-vault

> Adapted from pstack `skills/poteto-mode/playbooks/session-pickup.md` and `pause-safely.md` (MIT, Copyright (c) 2026 Lauren Tan; full notice in the plugin's `NOTICE` file).

Keep a project's state in one folder: `state.md` is the board, `tasks/<task>.md` a card per task. The folder is usually in a private notes vault, but any folder works. Answer in the user's language; write the files in English unless the folder's own instructions say otherwise.

## Pick the action

| The user gave | Do |
| --- | --- |
| a path, and the folder has no `state.md` | **Create** |
| a path, and the folder has a `state.md` | **Continue** |
| `save` | **Save**, in the folder used earlier in this chat |

- No path in this message or earlier in this chat → ask for it. Never guess one, search for one, or remember one in a file.
- Write `~` or a relative path out in full. Neither the folder nor its parent exists → say so and stop.
- The folder, or its parent when it is new, is in a git repo → read [sync.md](sync.md) and do its **Open** before you look for `state.md`: the board may have come from another machine.
- **Save** runs only when the user gives `save`. A finished step or task is not that: say in one line that `kds-vault save` will record it, and write nothing.
- Touch nothing outside this folder. The code is not yours to change, commit or push here.

## Create

1. Show the full path, and what the folder already holds. It looks like the top of a vault or a folder of several projects → say so.
2. Ask for an OK, and wait for it.
3. Write `state.md` by [board-format.md](board-format.md). Work already going on in this chat → offer to **Save** it too.
4. In a git repo → **Save** in `sync.md`.

## Continue

This edits no file; only a pull may bring in newer ones.

1. Read `state.md`. Compare its `Repo:` with the name in the open repo's remote, not with the folder's name: clones and worktrees have other folder names. Another repo → say both names and ask before going on. The chat was opened inside the vault itself → nothing to compare: say that the code is not open here, and skip step 4.
2. Pick the task: the one the user named, else the only one under `## In progress`. Several → list them and ask. None → show `## Waiting on the user` and `## Next`, and wait for a pick.
3. Read that task's card, nothing else in the folder.
4. Check the card against the code: the branch, the last commit, uncommitted changes. The branch or commit is not on this machine → stop and say it was not pushed from the other one. Never redo that work.
5. Trust what the card says is done, but check what the next step depends on.

**Reply:** where the work stopped, what does not match the card, and the next action. Start on it only when the user's message asked for that.

## Save

1. Stop where you are. Start nothing new, and leave the code as it is.
2. Read `state.md` again: it may have changed since you read it.
3. Update by [board-format.md](board-format.md): the card (unfinished work only), the board line, and today's log. Write only what you checked. The card must be enough for an agent that never saw this chat.
4. In a git repo → **Save** in `sync.md`.

**Reply:** what was saved, whether it reached the remote, and the first action on resume. Code that is not committed or not pushed → say that other machines cannot go on until it is, and give the commands.
