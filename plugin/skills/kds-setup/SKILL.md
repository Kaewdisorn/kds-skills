---
name: kds-setup
description: Sets up the current repository for kds once by creating .kds/ state files (or .kds/config for a vault store) after user confirmation. Use when the user runs kds-setup or asks to initialize kds in a repo.
disable-model-invocation: true
allowed-tools: Read
---

# kds-setup

Answer in the user's language; write repo files in English (D12).

## Steps

1. **Adapter.** Read `../../adapters/index.md` (relative to the folder of this `SKILL.md`) via file-reading tools, match the running tool, and read the linked adapter file. If unknown or missing, note it and continue with file-reading/writing basics (ask before any shell command).
2. **Shared spec.** Read `../../references/state-format.md` and `../../references/setup-repo.md` (relative to this `SKILL.md` folder).
3. **Run setup.** Follow `../../references/setup-repo.md` strictly:
   - explore read-only first,
   - present the proposed store, public/private assumption (D13), and exact file list,
   - **wait for user confirmation before writing any file**,
   - never overwrite existing files silently, never edit `~/.config/kds/config` without explicit permission, and ask before enabling git hooks.
4. **Report.** Show what was created/updated, the active store, and ask whether to commit locally (never push without explicit user OK).
