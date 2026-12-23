# Repo setup flow

Once-per-repo setup, run by `kds-mode` when the repo's store is `repo` and `.kds/state.md` is missing. `kds-setup` does not use this file: it sets up the user's models (D21). Format details: [state-format.md](state-format.md).

Always follow **explore → propose draft → wait for user confirmation → write**. Never overwrite existing files silently.

## Steps

1. **Explore (read-only).** Check the repo root for:
   - `.kds/config`, `.kds/state.md`
   - `AGENTS.md`, `CLAUDE.md`
   - `guards/hooks/` (optional repo hooks)
   - `~/.config/kds/config` (if present, read `vault_root` only as needed to validate an existing vault store; do not print private contents)
   If `.kds/config` sets `store: vault:<rel>`, validate `<rel>` (no leading `/` or `..`, D7) and verify `vault_root` and `<vault_root>/<rel>` exist — if missing or invalid, **stop and ask** (D8); do not offer to reconfigure `.kds/`. If `.kds/` already exists and is complete for its configured store, report current setup and stop (do not recreate or overwrite). If `store` resolves to `repo` and `.kds/state.md` is missing (partly set up), offer to create only the missing state/log files while preserving any existing `.kds/config`.

2. **Ask / propose draft.** Ask once and present the exact files to create or touch:
   - **Store choice:**
     - `repo` (default) — state stored in `<repo>/.kds/`
     - `vault:<relative-path>` — state stored in `<vault_root>/<relative-path>/` (must not start with `/` or contain `..`; pulled, committed and pushed by [vault-sync.md](vault-sync.md))
   - **Public or private repo?** (default: treat as public — apply D13 rules).
   - **Instruction file pointer proposals** (only for files that need creating or updating — never overwrite existing content):
     - If `AGENTS.md` is missing: propose creating a short one pointing sessions to read `<store>/state.md` (the board) and the card of their task at start, and to update both and `log/<YYYY-MM-DD>.md` at close.
     - If `AGENTS.md` exists without that pointer: propose adding those lines.
     - If `CLAUDE.md` is missing: propose creating it with `@AGENTS.md`.
   - Show the exact file list before writing anything. Wait for user confirmation; if the user declines, stop without editing files.

3. **Write (only after confirmation).**
   - If **`store: repo`**:
     - Create `.kds/state.md` (if missing) using the 5-heading template in [state-format.md](state-format.md) (keep ≤80 lines).
     - Create `.kds/log/<YYYY-MM-DD>.md` (if missing) with a short initial setup entry.
     - Create `.kds/config` only if absent and a non-default key is set (or if the user wants `store: repo` stated explicitly); never overwrite an existing `.kds/config`.
   - If **`store: vault:<relative-path>`**:
     - First validate `<relative-path>` (reject leading `/` or `..`, D7) and verify `vault_root` in `~/.config/kds/config` and `<vault_root>/<relative-path>` exist. If invalid or missing, **stop and ask** (D8) without writing anything. Never fall back to `.kds/` and never edit `~/.config/kds/config` without explicit permission.
     - Once validated, add `store: vault:<relative-path>` to `.kds/config`, creating the file if it is missing and keeping every other line (such as `verify:`). Do **not** create `.kds/state.md` or `.kds/log/` in the repo.
   - Apply any confirmed `AGENTS.md` / `CLAUDE.md` pointer additions or creations.

4. **Optional post-setup notes (do not block, do not auto-run).**
   - If `~/.config/kds/config` does not exist, print one optional line: run `kds-setup` once to pick the budget and a model per role; until then the defaults apply.
   - If `guards/hooks/` exists in the repo, recommend enabling `git config core.hooksPath guards/hooks` — **ask before running** (changing repo git settings, D16).

5. **Report.** List files created/updated, current store, and remind the user that nothing was committed or pushed yet (ask before committing if they want an immediate setup commit).
