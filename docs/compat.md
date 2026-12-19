# Compatibility

> Per tool: how the `kds` plugin installs, how its commands are named, how updates reach it, and what failed · evidence levels as defined in `AGENTS.md` · updated 2026-12-20, plugin 0.0.2 (layout D18: plugin in `plugin/`)

| Tool | Version | Install | Command name | Updates | Result |
| --- | --- | --- | --- | --- | --- |
| Claude Code | 2.1.346 | `claude plugin marketplace add <owner/repo or path>` then `claude plugin install kds@kds-skills` (user scope) | `/kds:kds-help` | local path: read from the folder in place, edits apply at once · GitHub: copied to a cache folder per version (`…/plugins/cache/kds-skills/kds/<version>/`), so a change reaches users only with a new `version` | works: local and GitHub, 0.0.2 `plugin/` layout · update 0.0.1 → 0.0.2 works (ran) |
| Antigravity (`agy`) | 1.5.30 | `agy plugin install <dir or https://github.com/owner/repo>` reads the root `marketplace.json`, follows its source, converts the Claude Code plugin (source `claude-code`) · `owner/repo` alone is refused | `/kds:kds-help` · `/kds-help` does not expand | install copies the folder: reinstall (`uninstall` + `install`) after each change | works: local and GitHub URL, 0.0.2 `plugin/` layout (ran) |
| Codex | — | not installed on the first machine | — | — | not tested |

## Notes

### Claude Code

- `claude plugin validate .` checks the marketplace: passes · `claude plugin validate plugin --strict` passes (ran) · the only remaining note is "no icon", which matters only for a directory listing.
- Headless (`claude -p`) from a folder outside the plugin: reading the plugin's own files needs permission. `allowed-tools: Read` in the skill frontmatter fixes it (ran). Other tools ignore the field.
- Update a GitHub install: `claude plugin marketplace update kds-skills` first, then `claude plugin update kds@kds-skills`, then restart. `plugin update` alone says "already at the latest version" because the marketplace copy is stale (ran, 0.0.1 → 0.0.2). Old versions stay in the cache folder.
- The tool's own version is not visible to the skill; it reports "unknown".
- The relative path `../../.claude-plugin/plugin.json` from the skill folder works, in place for a local install and in the version cache for a GitHub install (ran).

### Antigravity

- `agy plugin validate` looks for `plugin.json` at the root or in `.antigravity-plugin/` / `.gemini-plugin/`, not `.claude-plugin/` (ran, root layout). `install` still works and writes its own root `plugin.json` into the installed copy.
- Install copies the plugin folder: with the root layout that was the whole repo (`.git/`, `.kds/`, `docs/`); with `plugin/` (D18) it is only `.claude-plugin/`, `skills/`, `LICENSE`, `README.md` (ran).
- Headless (`agy -p`) auto-denies shell tools; a skill that needs one gives no output. `kds-help` now says "use file-reading tools, run no shell command" and works (ran).
- In Git Bash, a leading `/` in an argument is rewritten to a Windows path: run with `MSYS_NO_PATHCONV=1` (ran).
- The relative path `../../.claude-plugin/plugin.json` from the skill folder works in the installed copy (ran).

### Codex

- Not installed. Needed: install, command name, whether it reads `.claude-plugin/` (D3), update behaviour, whether it honours or ignores `allowed-tools` (D5).

## Not tested yet

- Codex.
- Subagent support and long runs per tool (needed for D16, P5).
