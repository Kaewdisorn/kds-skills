# kds-skills

`kds` is an agent-skills plugin for Claude Code, Codex and Antigravity (`agy`). It gives any repo a way of working with AI agents that survives across sessions, machines and tools: it works like [pstack](https://github.com/cursor/plugins/tree/main/pstack), with gaps filled from [mattpocock/skills](https://github.com/mattpocock/skills): one entry command that takes the task, playbooks by task type, verified work, and state kept as plain markdown.

> Status: `v0.6.0` · all three commands work in Claude Code, Codex and `agy`; limits per tool: [docs/compat.md](docs/compat.md) · state can live in a private notes vault (tested headless in Claude Code, not yet in long real use). See [docs/plan.md](docs/plan.md).

## Commands

| Command | What it does |
| --- | --- |
| `kds-setup` | once per user: budget and a model per role, like `setup-pstack`, and your notes vault if you have one; offers this repo's proof command |
| `kds-mode` | `kds-mode <task>`: matches a playbook (bug fix, feature, refactoring, investigation, plan, long runs, PR), works to a checkable done-when; with no task, picks up `## Next` |
| `kds-help` | `kds-help <question>`: which command, playbook or prompt fits, how to set up, how to fix a run; hands back a prompt to type and starts no work |

Commands carry the plugin prefix: `/kds:kds-help`, `/kds:kds-setup`, `/kds:kds-mode`.

Run `/kds:kds-mode <task>` once at the start of each piece of work. The rules stay in the conversation, so plain follow-up messages need no prefix. Run it again for a new task (it picks a new playbook), after `/clear` or in a new session, and when a long session starts to skip done-when or evidence. Nothing forces the model to keep following it (not tested on long sessions).

## Where the state lives

The first `kds-mode` run in a repo asks, and writes nothing before your OK:

- **`.kds/` in the repo** (default): the board and the task cards travel with the code.
- **A folder in your private notes vault**, best a git repo: the same state on every machine, nothing of it in the code repo. kds pulls the vault at the start, and commits and pushes only that project's folder. The repo keeps one file, `.kds/config`; in a team or public repo it stays out of git.

Move an existing `.kds/` with `/kds:kds-mode move the state to the vault`; there is no move back. For work with no code repo, open the tool in the project's folder inside the vault. A tool with no shell cannot pull the vault, so it stops and asks first; a permission rule that asks before `git push` applies to the vault too.

## Install

Install once per user; the commands then work in every repo. Tested results per tool: [docs/compat.md](docs/compat.md).

### Claude Code

From GitHub (tested):

```
claude plugin marketplace add Kaewdisorn/kds-skills
claude plugin install kds@kds-skills
```

From a local clone (tested):

```
git clone https://github.com/Kaewdisorn/kds-skills
claude plugin marketplace add ./kds-skills
claude plugin install kds@kds-skills
```

A GitHub install is cached per plugin version. To update it (tested), refresh the marketplace first, then restart Claude Code:

```
claude plugin marketplace update kds-skills
claude plugin update kds@kds-skills
```

A local install reads the clone in place, so `git pull` there updates it. Check with `claude plugin list`, then run `/kds:kds-help`. Remove with `claude plugin uninstall kds@kds-skills`.

### Antigravity (`agy`)

`agy` converts the Claude Code plugin itself. From GitHub (tested; the full URL is needed, `owner/repo` alone is refused):

```
agy plugin install https://github.com/Kaewdisorn/kds-skills
```

Or from a local clone: `agy plugin install ./kds-skills` (tested).

The install is a copy. To update, reinstall:

```
agy plugin uninstall kds
agy plugin install https://github.com/Kaewdisorn/kds-skills
```

`agy` reads the marketplace and installs only the `plugin/` folder (tested). Check with `agy plugin list`, then run `/kds:kds-help` (`/kds-help` does not work).

In Git Bash, set `MSYS_NO_PATHCONV=1` before passing a `/command` to `agy -p`, or the leading `/` turns into a Windows path.

### Codex

Codex reads the same marketplace (tested from a local clone, `0.179.0`):

```
codex plugin marketplace add ./kds-skills
codex plugin add kds@kds-skills
```

The skills are `kds:kds-help`, `kds:kds-mode` and `kds:kds-setup`: pick one from the `/skills` list, or name it in the prompt (`Use the kds:kds-mode skill. Task: …`); a typed `/kds:<skill>` is not offered. The install is a copy per version. Installing from GitHub and updating are not tested. Headless runs under `workspace-write` cannot `git commit`: `kds-mode` stops and hands you the commands; an interactive run asks for approval and commits (tested). Details: [docs/compat.md](docs/compat.md).

## Repo layout

The plugin that gets installed is [plugin/](plugin/). The rest (`docs/`, `.kds/`, `guards/`, `.github/`, `ref/`, `AGENTS.md`) is for developing it and is not installed. `ref/` holds unchanged MIT copies of pstack and mattpocock/skills ([ref/README.md](ref/README.md)).

## Checks and optional git hooks

CI runs `guards/check.py --all` and `claude plugin validate` on every push and PR to `main`. To catch D13 leaks, commit-message issues, missing version bumps, and force pushes to `main` before pushing, enable the optional hooks in this clone:

```
git config core.hooksPath guards/hooks
```

See [guards/README.md](guards/README.md) for details and how to disable them.

## License

MIT, see [LICENSE](LICENSE).
