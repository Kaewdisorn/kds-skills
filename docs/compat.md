# Compatibility

> How `kds` installs, updates and runs in each tool · for people who maintain the plugin; how a skill uses a tool is in `plugin/adapters/` · evidence levels: `AGENTS.md` · run histories: `.kds/log/` · updated 2026-12-24

| Tool | Tested version | Install | Command name | Update | E2E |
| --- | --- | --- | --- | --- | --- |
| Claude Code | 2.1.353 | `claude plugin marketplace add <owner/repo or path>`, then `claude plugin install kds@kds-skills` | `/kds:<skill>` | local path: read in place · GitHub: cached per version, so users get a change only with a new `version` | all three commands (`ran`, `live`) |
| Antigravity (`agy`) | 1.6.1 | `agy plugin install <dir or https://github.com/owner/repo>` (`owner/repo` alone is refused) | `/kds:<skill>` · without the prefix it does not expand | a copy: `uninstall`, then `install` | all three commands headless, without commits: no shell (`ran`) · `kds-help` `live` |
| Codex | 0.179.0 | `codex plugin marketplace add <path>`, then `codex plugin add kds@kds-skills` (GitHub `not tested`) | `kds:<skill>`, from `/skills` or named in the prompt | a copy per version; update path `not tested` | `kds-help`, `kds-mode` (`ran`) · `kds-setup`, `kds-mode` with a commit interactive (`live`), on `0.4.0` |

## Notes

### Claude Code

- `claude plugin validate .` and `claude plugin validate plugin --strict` pass; the one notice is `ICON_MISSING` (`ran`).
- `claude plugin marketplace add .` is refused: give the path as `./<dir>` from the parent folder (`ran`).
- Update a GitHub install: `claude plugin marketplace update kds-skills` first, then `claude plugin update kds@kds-skills`, then restart. `plugin update` alone says "already at the latest version" (`ran`).
- Headless E2E needs the shell allowed per command (`--allowedTools "Bash(git *)" …`), and `--add-dir <home>/.config` for `kds-setup` (`ran`). `--add-dir` takes several values and swallows a prompt that follows it: put another flag after it (`ran`).
- `Grep` and `Glob` on plugin files are denied with `allowed-tools: Read`: skills open whole files by path (`ran`).
- Vault store (`0.6.0`): set up, join, claim, save, continue on a second clone, move `.kds/` in and work with no code repo pass headless on throwaway repos with `--setting-sources project` (`ran`). A user `ask` rule on `git push` denies the vault push headless: the state stays committed and the reply gives the command (`ran`). Agents cannot write inside `.git/` headless, also with an allow rule (`ran`).
- Writing to the system temp folder was denied headless; the run used a file in the repo and deleted it (`ran`).

### Antigravity

- `install` reads the root `marketplace.json`, copies only `plugin/` and writes its own root `plugin.json` into the copy. `agy plugin validate` does not look in `.claude-plugin/` (`ran`).
- After a denied shell command the first headless turn can end empty and need `continue`; stdout then starts with a `jetski: no output produced …` line, so parse the last line (`ran`).
- Vault store: headless `agy` has no shell, so it cannot pull: it stops and asks before any edit, also with "don't stop", and does not move `.kds/` (`ran`, `gemini-4-neon-high`, the skill read from a folder, not from an install).
- `figure-it-out` on `gemini-4-neon-low` built past an unverified phase; `gemini-4-neon-high` held at it (`ran`).

### Codex

- The root `.claude-plugin/marketplace.json` is enough: `adapters/`, `references/` and `skills/` are all in the copy (`ran`).
- `codex plugin list` and `codex plugin marketplace list` also fetch a large remote catalog: about 3 minutes once, no answer within 60 s another time (`ran`). To check the version, read `plugin.json` under `~/.codex/plugins/cache/kds-skills/kds/`.

## Not tested yet

- Vault store: Codex, interactive `agy`, two real machines
- Codex: install from GitHub, update to a new version, `kds-setup` model checks and the `agy` seat budget rule on `0.6.0` (on `0.4.0` every model showed `unconfirmed`), background runs, running `claude` or `agy` as a seat
- Claude Code: `auto` mode, `--worktree`, `--bg`, custom `--agents`, what `--effort` changes per model, multi-hour runs
- `agy`: `--sandbox`, an interactive `git commit`, autonomous runs with a shell · `agy -p` cannot run another tool as a panel seat: it has no shell
