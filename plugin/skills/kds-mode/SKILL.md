---
name: kds-mode
description: Single entry point for kds sessions: loads the tool adapter, resolves config and state store, sets up missing .kds/ after confirmation, and routes work to the active playbook. Use when the user runs kds-mode or asks to start or continue a kds session.
disable-model-invocation: true
allowed-tools: Read
---

# kds-mode

Answer in the user's language; write repo files in English (D12).

## Steps

1. **Adapter.** Read `../../adapters/index.md` (relative to the folder of this `SKILL.md`) via file-reading tools, match the active tool, and read the linked adapter file. If unknown or missing, report what was checked and fall back to manual mode (no silent guessing).
2. **Config & store (D6–D9).** Read `../../references/state-format.md` (relative to this `SKILL.md` folder). Read `<repo>/.kds/config` (if present) and check `~/.config/kds/config` (if present; do not print private contents). Resolve **repo config → user config → defaults**.
   - If `store: vault:<rel>` is configured and `<rel>` is invalid (leading `/` or `..`, D7), `vault_root` is unset, or `<vault_root>/<rel>` is missing, **stop and ask** (D8). Never fall back to `.kds/`.
   - Note: full vault pull/commit/push sync is planned for P8; for now report clearly and confirm with the user before writing to a vault path.
3. **Missing or incomplete `.kds/`.** If `store` resolves to `repo` and `.kds/state.md` is missing (whether or not `.kds/config` exists), read `../../references/setup-repo.md` (relative to this `SKILL.md` folder) and run it (explore → propose draft → **wait for confirmation** → write, preserving any existing `.kds/config`). If the user declines setup, stop without editing files. Do not call `kds-setup` (D10): it sets up the user's models, not the repo.
4. **Route to one playbook.** Match the user's request:
   - Session start, "continue", task pick, or session close → read `playbooks/lead.md` (relative to this `SKILL.md` folder).
   - Pause/handoff, standalone review, retro, or worker kickoff → planned for **P6** (not shipped yet). Report that clearly; for a Tier 1 review now, produce a manual review prompt (diff scope, `done-when`, rules, numbered findings, D13 check, verdict).
   - Task-type playbooks (`investigation`, `bug-fix`, `feature`, `refactoring`, `autonomous-run`, `opening-a-pr`) → planned for **P6** (not shipped yet). Handle the task via `playbooks/lead.md` and say so in one line.
   - Ambiguous → offer at most 3 options and ask once.
5. **Run the playbook.** Copy its checklist into the tool's todo list (or a plain-text checklist if the adapter skips todo lists); once a task is picked, set the role tier and write a checkable `done-when` before editing.
6. **Hard stops (D16).** Stop and ask only for:
   - `done-when` met (report with `read`/`ran`/`live` evidence and commit hashes),
   - irreversible actions (push, publish, delete, deploy, overwrite without backup, tool/permission settings),
   - preference calls no experiment settles,
   - dead ends or repeated review failures (2 failed cycles),
   - missing vault store (D8).
