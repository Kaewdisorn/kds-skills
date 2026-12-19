# Compatibility

> Per tool: how the `kds` plugin installs, how its commands are named, how updates reach it, and what failed · evidence levels as defined in `AGENTS.md` · updated 2026-12-20, plugin 0.0.1

| Tool | Version | Install | Command name | Updates | Result |
| --- | --- | --- | --- | --- | --- |
| Claude Code | 2.1.346 | `claude plugin marketplace add <owner/repo or path>` then `claude plugin install kds@kds-skills` (user scope) | `/kds:kds-help` | local path: read from the folder in place, edits apply at once · GitHub: copied to a cache folder per version (`…/plugins/cache/kds-skills/kds/<version>/`), so a change reaches users only with a new `version` | works, local and GitHub (ran) |
| Antigravity (`agy`) | 1.5.30 | `agy plugin install <dir or https://github.com/owner/repo>` converts the Claude Code plugin (source `claude-code`) · `owner/repo` alone is refused | `/kds:kds-help` · `/kds-help` does not expand | install copies the folder: reinstall (`uninstall` + `install`) after each change | works, local and GitHub URL (ran) |
| Codex | — | not installed on the first machine | — | — | not tested |

## Notes

### Claude Code

- `claude plugin validate .` passes with two warnings: root `CLAUDE.md` is not loaded as plugin context; no icon · `--strict` fails on them (ran).
- Headless (`claude -p`) from a folder outside the plugin: reading the plugin's own files needs permission. `allowed-tools: Read` in the skill frontmatter fixes it (ran). Other tools ignore the field.
- The tool's own version is not visible to the skill; it reports "unknown".
- The relative path `../../.claude-plugin/plugin.json` from the skill folder works, in place for a local install and in the version cache for a GitHub install (ran).

### Antigravity

- `agy plugin validate .` fails: it looks for `plugin.json` at the root or in `.antigravity-plugin/` / `.gemini-plugin/`, not `.claude-plugin/` (ran). `install` still works and writes its own root `plugin.json` into the installed copy.
- Install copies the whole folder, `.git/`, `.kds/` and `docs/` included (ran). Open question in `docs/plan.md` §7.
- Headless (`agy -p`) auto-denies shell tools; a skill that needs one gives no output. `kds-help` now says "use file-reading tools, run no shell command" and works (ran).
- In Git Bash, a leading `/` in an argument is rewritten to a Windows path: run with `MSYS_NO_PATHCONV=1` (ran).
- The relative path `../../.claude-plugin/plugin.json` from the skill folder works in the installed copy (ran).

### Codex

- Not installed. Needed: install, command name, whether it reads `.claude-plugin/` (D3), update behaviour, whether it honours or ignores `allowed-tools` (D5).

## Not tested yet

- Codex.
- Subagent support and long runs per tool (needed for D16, P5).
