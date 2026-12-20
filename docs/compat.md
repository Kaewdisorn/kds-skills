# Compatibility

> Per tool: how the `kds` plugin installs, how its commands are named, how updates reach it, and what failed · evidence levels as defined in `AGENTS.md` · updated 2026-12-20, plugin 0.1.0

| Tool | Version | Install | Command name | Updates | Subagents & resume (headless) | Result |
| --- | --- | --- | --- | --- | --- | --- |
| Claude Code | 2.1.346 | `claude plugin marketplace add <owner/repo or path>` then `claude plugin install kds@kds-skills` (user scope) | `/kds:kds-help`, `/kds:kds-setup`, `/kds:kds-mode` | local path: read from the folder in place, edits apply at once · GitHub: copied to a cache folder per version (`…/plugins/cache/kds-skills/kds/<version>/`), so a change reaches users only with a new `version` | foreground and background `Explore` subagents work under `--permission-mode plan` · `--resume <session_id>` works (ran) | works: local and GitHub (`0.0.1→0.0.2` update tested); P4 E2E write+close verified headless under `acceptEdits` (ran) |
| Antigravity (`agy`) | 1.6.1 | `agy plugin install <dir or https://github.com/owner/repo>` reads the root `marketplace.json`, follows its source, converts the Claude Code plugin (source `claude-code`) · `owner/repo` alone is refused | `/kds:kds-help`, `/kds:kds-setup`, `/kds:kds-mode` · `/kds-help` does not expand | install copies the folder: reinstall (`uninstall` + `install`) after each change | `research` subagent works under `--mode plan` (confirmed in `stream-json`) · `--conversation <id>` and `--print-timeout` work (ran) | works: GitHub `0.1.0` copies all 14 files (`adapters/`, `references/`, 3 skills); `accept-edits` E2E works except `.git/config` and headless `git commit` denied (ran) |
| Codex | — | not installed on the first machine | — | — | not tested | not tested |

## Notes

### Claude Code

- `claude plugin validate .` checks the marketplace: passes · `claude plugin validate plugin --strict` passes (ran) · the only non-failing directory catalog warning is `ICON_MISSING` (`README_TRIVIAL` cleared in `0.1.0`).
- Headless (`claude -p`) from a folder outside the plugin: reading the plugin's own files needs permission. `allowed-tools: Read` in the skill frontmatter fixes it (ran). Other tools ignore the field.
- Update a GitHub install: `claude plugin marketplace update kds-skills` first, then `claude plugin update kds@kds-skills`, then restart. `plugin update` alone says "already at the latest version" because the marketplace copy is stale (ran, 0.0.1 → 0.0.2). Old versions stay in the cache folder.
- The tool's own version is not visible to the skill; it reports "unknown".
- The relative path `../../.claude-plugin/plugin.json` from the skill folder works, in place for a local install and in the version cache for a GitHub install (ran).
- Subagents in headless `-p` (`--permission-mode plan`): foreground `Explore` subagent ran and returned `0.0.2` (`permission_denials: []`); background `Explore` subagent with `--permission-prompts none` also completed — headless mode waited for its `task-notification` and emitted the final result (`result_index: 1`) (ran).
- `--output-format json` includes `session_id`, `subagent_stats` (`spawned`, `max_depth`, `spawned_by_subagents`, `refused`, `by_type`), `permission_denials`, `terminal_reason`, `total_cost_usd` and `num_turns` (ran).
- Session resume: `--resume <session_id>` kept context across headless `-p` turns (ran). Headless `claude -p` waits ~3s on stdin if not redirected; redirect stdin (`< /dev/null`) in scripts to skip the delay (ran).
- `--model haiku` reported `claude-sonnet-5-5` in `modelUsage` on this machine (ran); read `modelUsage` rather than assuming an alias maps literally.
- Headless write-mode E2E (`--permission-mode acceptEdits`, no bypass, fresh repo): `/kds:kds-setup` explored read-only (1 `Bash` denied, fell back to file tools), proposed 4 files, created them on `--resume` (`permission_denials: []`); `/kds:kds-mode` created `hello.txt`, updated `.kds/state.md` + `log/`, and committed `feat: add hello.txt and kds state` (clean tree) (`ran`).
- Models (P5 `list_models`): no command lists models · `--model` takes an alias (`fable`, `opus`, `sonnet`, `haiku`) or a full name; the subagent tool takes the same four aliases (`read`) · headless `-p --model <alias>` reported `opus` → `claude-opus-5-5`, `sonnet` → `claude-sonnet-5-5`, `haiku` → `claude-haiku-5-5` in `modelUsage`; `fable` failed with `is_error: true` ("requires usage credits") on this account (`ran`) · so an alias is confirmed only by a one-line headless call, not by the list · `--effort` takes `low`, `medium`, `high`, `xhigh`, `max` (`read`, `--help`)
- P5 `kds-setup` E2E (local plugin, headless `-p --permission-mode acceptEdits`, fresh test repo, no prior user config) (`ran`): model checks need the shell, so the test passed `--allowedTools "Bash(claude *) Bash(agy *) Bash(npm *) …"` and `--add-dir <home>/.config` (no bypass) · turn 1 confirmed `opus`, `sonnet` and `agy:gemini-4-neon-xhigh` with one-line calls and showed the budget table · `medium` lowered every effort one step (`gemini-4-neon-xhigh` → `gemini-4-neon-high`, checked again) · it asked before writing, wrote the file, then offered `verify: npm test`, ran `npm test` on request and wrote `.kds/config` with only that line · a rerun read the file, named `medium` as current, and wrote a byte-identical file (`diff`); it left the existing `verify:` alone · about USD 1.8 for 6 turns incl. nested model checks
- P5 retest after review fixes (`ran`): a seeded old config (`vault_root`, `reviewer`, `worker_model`, `budget: large`) → it asked the budget first, then ran 3 checks after mapping; `small` set each seat from its own default (`opus:high` → `opus:low`, `gemini-4-neon-xhigh` → `gemini-4-neon-medium`); it dropped and named `reviewer` and `worker_model`, kept `vault_root` without printing its value (0 hits in all replies), and left `verify:` alone · the `agy` check in `--mode plan` answered with a plan instead of `ok` but returned `status: SUCCESS`
- P5 retest 2 (`ran`): a file written at `medium` with a user-changed `swarm workers: claude:haiku:high` and a third panel seat `codex:gpt-5` → rerun at `medium` kept `claude:haiku:high` (not lowered again), left the Codex seat `unavailable` without remapping or checking it, offered keep or remove, and wrote a file identical to the seed (`diff`) · the `haiku` check reported `claude-sonnet-5-5` in `modelUsage` this time, and the skill flagged it
- CLI quirk: `--add-dir <directories...>` is variadic and swallows a prompt that follows it; put another flag after it (`ran`).
- Seen in `--help` (not tested): `--bg`/`--background` with `claude agents` (`attach`, `logs`, `stop`, `rm`, `--json`), `-w`/`--worktree`, `--max-budget-usd`, `--agents <json-or-file>`, `--forward-subagent-text`.

### Antigravity

- `agy plugin validate` looks for `plugin.json` at the root or in `.antigravity-plugin/` / `.gemini-plugin/`, not `.claude-plugin/` (ran before D18). `install` still works and writes its own root `plugin.json` into the installed copy.
- Install copies only `plugin/` (`.claude-plugin/`, `adapters/`, `references/`, `skills/`, `LICENSE`, `README.md`) (ran).
- Headless (`agy -p`) auto-denied shell tools in `1.5.30` (`ran`); skills intended to run headless must still rely on file-reading tools, not shell commands.
- P4 skills (`/kds:kds-help`, `/kds:kds-mode`) in `1.6.1` `--mode plan`: both read `adapters/index.md` + `agy.md` and reported state cleanly (`ran`); `/kds:kds-mode` also ran `git pull` on this machine (do not assume shell access on other machines/modes).
- In Git Bash, a leading `/` in an argument is rewritten to a Windows path: run with `MSYS_NO_PATHCONV=1` (ran).
- The relative path `../../.claude-plugin/plugin.json` from the skill folder works in the installed copy (ran).
- Subagents in headless `-p` (`--mode plan`): `invoke_subagent` spawned the built-in `research` subagent, confirmed via `--output-format stream-json` (`step_type: "subagent"`, `tool_name: "invoke_subagent"`, `type_name: "research"`, then a `system_message` wakeup and final answer `0.0.2`) (ran). `agy agents` returned empty with no custom agents configured (ran).
- CLI flag quirk: `-p` consumes the next argument as its prompt, so `-p --output-format json "..."` fails; put flags before `-p "..."` or use `-p="..."` (ran).
- Long runs / resume: `--output-format json` returns `conversation_id`, `status`, `response`, `duration_seconds`, `num_turns` and `usage` (ran). `--conversation <id>` kept context across headless turns (ran). `--print-timeout 1s` aborted cleanly with exit code `1` and JSON `status: "ERROR"`, `finished_reason: "print_timeout"` (`DEADLINE_EXCEEDED`); `--help` gives default `0s` (wait until turn completes) (ran).
- Headless write-mode E2E (`--mode accept-edits`, no bypass, fresh repo): `agy` GitHub `0.1.0` copies all 14 plugin files (`ran`). `/kds:kds-setup` read `adapters/`, `references/`, `README.md`, and checked `~/.config/kds/config`, then aborted with `denied_actions: ["read_file"]` specifically when attempting to read `.git/config` (`ran`, `stream-json`). Without reading `.git/config`, `/kds:kds-setup` created `.kds/state.md` + `log/` cleanly; `/kds:kds-mode` added `hello.txt` + updated `.kds/state.md` + `log/` before `git commit` was auto-denied (`denied_actions: ["command"]`) (`ran`).
- For the P5 rewrite (`plugin/adapters/agy.md`): tell `agy` not to read `.git/config` directly.
- Models (P5 `list_models`): `agy models` lists `<slug>\t<label>` lines, the effort is part of the slug (e.g. `gemini-4-neon-xhigh`, `gemini-4-carbon-high`, `claude-opus-5-5-high`, `claude-sonnet-5-5-medium`); it also offers Claude models (`ran`) · `agy --model gemini-4-neon-high -p "..."` worked; its JSON output has no model field, so the model used cannot be checked from the output (`ran`) · `--effort` takes `none`, `low`, `medium`, `high`, `xhigh`, `max` (`read`, `--help`)
- P5 `kds-setup` E2E (local plugin reinstalled from the clone, headless `--mode accept-edits`, fresh test repo) (`ran`): shell was denied (`denied_actions: command`), so it could not run `agy models` or the model checks; on `continue` it marked every model `unconfirmed` and asked for a budget and a pasted list · after the operator confirmed the defaults, it showed the table with `confirmed (by user)`, asked before writing, and wrote `~/.config/kds/config` (outside the workspace: allowed in `accept-edits`) matching the defaults block · it then offered and recorded `verify: npm test` without running it · the first headless turn stopped after the denied command and needed a `continue`
- Seen in `--help` (not tested): `--input-format stream-json`, `--json-schema`, `--sandbox`, `--dangerously-skip-permissions`, `--remote-agent`.

### Codex

- Not installed. Needed: install, command name, whether it reads `.claude-plugin/` (D3), update behaviour, whether it honours or ignores `allowed-tools` (D5), how it lists models.

## Not tested yet

- Codex.
- `auto` write mode, `--sandbox`, worktree/background runs (`--worktree`, `--bg`), custom subagents (`--agents`), `--effort` behaviour per model, interactive (TTY) `agy` `git commit`, and multi-turn/long autonomous worker runs (D16, P6).
- Codex `list_models`, and one tool running another headless as a review panel seat (`run_other_tool`, D20, P6).
