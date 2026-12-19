# kds-skills

`kds` is an agent-skills plugin for Claude Code, Codex and Antigravity (`agy`). It gives any repo a way of working with AI agents that survives across sessions, machines and tools: one entry command, a lead / worker / reviewer flow, engineering playbooks, and state kept as plain markdown.

> Status: early draft. Only `kds-help` exists so far. See [docs/plan.md](docs/plan.md).

## Commands

| Command | What it does | Status |
| --- | --- | --- |
| `kds-help` | Shows the loaded tool, plugin version, this repo's kds setup and the commands | available |
| `kds-setup` | Sets up a repo for kds once (writes `.kds/`) | planned |
| `kds-mode` | The entry: start a session, pick a task, work it to done | planned |

Commands carry the plugin prefix: type `/kds:kds-help` (Claude Code and Antigravity).

## Install

Install once per user; the commands then work in every repo. Tested results per tool: [docs/compat.md](docs/compat.md).

### Claude Code

From GitHub (not tested yet):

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

A local install reads the clone in place: `git pull` there updates it. Check with `claude plugin list`, then run `/kds:kds-help`. Remove with `claude plugin uninstall kds@kds-skills`.

### Antigravity (`agy`)

`agy` installs from a folder and converts the Claude Code plugin itself (tested):

```
git clone https://github.com/Kaewdisorn/kds-skills
agy plugin install ./kds-skills
```

The install is a copy. To update, pull the clone, then reinstall:

```
agy plugin uninstall kds
agy plugin install ./kds-skills
```

Check with `agy plugin list`, then run `/kds:kds-help` (`/kds-help` does not work). `agy plugin validate` reports an error for this layout; `install` still works.

In Git Bash, set `MSYS_NO_PATHCONV=1` before passing a `/command` to `agy -p`, or the leading `/` turns into a Windows path.

### Codex

Not tested yet: Codex is expected to read `.claude-plugin/`, but no install has been tried.

## License

MIT, see [LICENSE](LICENSE).
