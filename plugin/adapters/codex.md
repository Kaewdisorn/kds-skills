# Adapter: Codex

## 1. Identity & install notes

- Tool: Codex CLI (latest tested: `0.179.0`, Windows, ChatGPT login, `ran`).
- Install / update details: see `docs/compat.md` in `https://github.com/Kaewdisorn/kds-skills`.
- Command prefix: skills show as `kds:kds-help`, `kds:kds-mode`, `kds:kds-setup` (`ran`). Interactive: pick one from the `/skills` list (`live`); typing `/kds:<skill>` does not appear as a command (`live`). Headless or typed: name the skill in the prompt ("Use the kds:kds-mode skill. Task: …").
- Manifest: Codex reads `.claude-plugin/` and the `skills` array, and the plugin's `adapters/` and `references/` folders are in the install (`ran`, D3, D4).

## 2. Capability mapping

| Action | Mechanism / fallback |
| --- | --- |
| `read_files` | No dedicated read tool: files are read through the shell (`Get-Content`) or a Node REPL tool, even where a skill says to use a file-reading tool (`ran`). A skill must not depend on the shell being absent. |
| `edit_files` | Shell or Node REPL writes. Under `--sandbox read-only` a write is denied; under `workspace-write` it works inside the working folder (`ran`). |
| `run_shell` | Works in headless `exec` (PowerShell on Windows). `&&` is rejected there: chain with `;` (`ran`). Writing inside `.git/` is denied even under `workspace-write` (see §4). |
| `todo_list` | `not tested` (fallback: plain-text markdown checklist) |
| `ask_user` | Interactive runs ask the user (`live`, tool used not recorded); headless `exec` cannot ask: the prompt must carry the answers (the run did not ask when told so, `ran`). Never ask inside a spawned worker. |
| `spawn_subagent` | `codex exec --subagents`: the model calls `spawn_agent` and `wait`, and the subagent returns its result (`ran`, one read-only subagent). Choosing a model for a subagent is `not tested`. |
| `background_or_worktree` | `--worktree` runs the session in a managed worktree under `~/.codex/worktrees/<id>/<repo>` on a detached HEAD (`ran`). It leaves a worktree registered in the repo: remove it with `git worktree remove` (`ran`). Background runs are `not tested`. |
| `list_models` | `codex debug models` prints the model catalog as JSON: `slug`, `visibility` (`list` or `hide`) and the supported reasoning levels (`ran`). A model counts only after a one-line call succeeds (see §3). |
| `run_other_tool` | `codex exec` with stdin closed (see §3): a read-only review or a one-line model check (`ran`). |

## 3. Headless invocation templates

One-line model check (`ran`): a model the account cannot use ends with `turn.failed` and a message such as `The '<model>' model is not supported when using Codex with a ChatGPT account` · feed empty stdin, or `exec` waits on it ("Reading additional input from stdin"):

```sh
codex exec --skip-git-repo-check --json -m <model> -c 'model_reasoning_effort="low"' "Reply with the single word ok." < /dev/null
```

Read-only review (`ran`): `-s read-only` denies every write, so the reviewer cannot change the repo. Put a long prompt in a file the short prompt tells it to read:

```sh
codex exec -s read-only --json -m <model> "Read <prompt file> and follow it. Reply only in its output format." < /dev/null
```

- Output: `--json` prints one JSON event per line: `thread.started` (has `thread_id`), `item.completed` (`agent_message`, `command_execution`, `collab_tool_call`), `turn.completed` (has `usage`), `turn.failed`. The first lines include a warning about under-development features: read the line that has `agent_message` (`ran`).
- Resume: `codex exec resume <thread_id> "<prompt>"` kept context across turns (`ran`).
- Model from a role line `codex:<model>[:<effort>]` in `~/.config/kds/config`: `-m <model>` and `-c 'model_reasoning_effort="<effort>"'` (`ran`). Efforts in the catalog: `low`, `medium`, `high`, `xhigh`, `max` · what an effort changes is `not tested` (a one-word answer used no reasoning tokens at any level, `ran`).
- Outside a git repo add `--skip-git-repo-check`.
- Called from Claude Code (`ran`): the caller must run in a mode that executes shell commands (`acceptEdits` with `Bash(codex *)` allowed); under `plan` mode the call is not run. In Git Bash use `< /dev/null` and a prompt file inside the working folder. The seat returned a correct `FAIL` on a seeded bug.
- Timeout flag: none seen in `exec --help` (`read`); wrap the call in the shell's own timeout.

## 4. Permission & safety limits

- Never pass `--dangerously-bypass-approvals-and-sandbox` by default.
- Under `workspace-write`, `git add` and `git commit` fail with `Unable to create '.git/index.lock': Permission denied`, and `--approve-for-me` did not lift it (`ran`). A skill that commits headless on Codex must report the blocked commit and give the commands to run by hand: `kds-mode` did exactly that (`ran`). Interactive session: `git commit` raises an approval prompt and succeeds once approved (`live`, `kds-mode` task "add a file and commit it"). So a commit on Codex needs an interactive run; a headless run hands the commands over.
- `allowed-tools` frontmatter is not enforced: the skill ran and read files through the shell (`ran`).
- Reading `.git/config` or the user's `~/.config/git/ignore` may print a permission warning: harmless (`ran`).

## 5. Untested / gaps

- Install from the GitHub URL (`codex plugin marketplace add owner/repo`) and the update path to a new version (a local-path install of `0.4.0` ran).
- Codex calling `claude` or `agy` as a seat.
- Interactive `todo_list` and which tool asks questions (`kds-setup` and `kds-mode` did ask, `live`), background runs.
- `kds-setup` model checks: the first `live` run showed every model `unconfirmed`. Likely cause (`read`, not retested): the installed copy was `0.4.0` from before this adapter, whose Codex page said `not tested`, so it had no model-check command: reinstall and rerun. The same run left the `agy` panel seat at `xhigh` under budget `small` (an earlier `live` run on Claude Code lowered it to `medium`): recheck.
- What an effort level changes; a model for a subagent.
