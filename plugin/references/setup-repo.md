# Repo setup flow

Shared once-per-repo setup steps loaded by both `kds-setup` and `kds-mode` (when `.kds/` is missing). Respects D10: neither skill calls the other. Format details: [state-format.md](state-format.md).

Always follow **explore → propose draft → wait for user confirmation → write**. Never overwrite existing files silently.

## Steps

1. **Explore (read-only).** Check the repo root for:
   - `.kds/config`, `.kds/state.md`
   - `AGENTS.md`, `CLAUDE.md`
   - `guards/hooks/` (optional repo hooks)
   - `~/.config/kds/config` (existence only; do not print private contents)
   If `.kds/` already exists and is valid for its configured store, report current setup and stop (do not recreate or overwrite).

2. **Ask / propose draft.** Ask once and present the exact files to create or touch:
   - **Store choice:**
     - `repo` (default) — state stored in `<repo>/.kds/`
     - `vault:<relative-path>` — state stored in `<vault_root>/<relative-path>/` (no leading `/` or `..`; full vault pull/commit/push sync is planned for P7)
   - **Public or private repo?** (default: treat as public — apply D13 rules).
   - **Optional `reviewer` setting** (`auto` default, or `manual`).
   - Show exact file list before writing anything. Wait for user confirmation.

3. **Write (only after confirmation).**
   - If **`store: repo`**:
     - Create `.kds/state.md` using the 5-heading template in [state-format.md](state-format.md) (keep ≤80 lines).
     - Create `.kds/log/<YYYY-MM-DD>.md` with a short initial setup entry.
     - Create `.kds/config` only if a non-default key is set (or if the user wants `store: repo` stated explicitly).
   - If **`store: vault:<relative-path>`**:
     - Create **only** `.kds/config` containing `store: vault:<relative-path>` (and optional `reviewer:`). Do **not** create `.kds/state.md` or `.kds/log/` in the repo.
     - If `vault_root` is missing from `~/.config/kds/config` or the target folder does not exist, stop and ask (D8). Never fall back to `.kds/` and never edit `~/.config/kds/config` without explicit permission.
   - **Instruction file pointer (proposal only):**
     - If `AGENTS.md` is missing, offer to create a short one pointing sessions to read `.kds/state.md` (or the vault store) at start and update it + `log/<YYYY-MM-DD>.md` at close.
     - If `AGENTS.md` exists without that pointer, propose adding those lines without overwriting existing rules.
     - If `CLAUDE.md` is missing, offer to create it with `@AGENTS.md`. Do not overwrite an existing `CLAUDE.md`.

4. **Optional post-setup notes (do not block, do not auto-run).**
   - If `~/.config/kds/config` does not exist, print one optional line: defaults use `inherit` model/effort and alternate-tool review; `vault_root`, `budget`, or model/effort overrides can be set in `~/.config/kds/config`.
   - If `guards/hooks/` exists in the repo, recommend enabling `git config core.hooksPath guards/hooks` — **ask before running** (changing repo git settings, D16).

5. **Report.** List files created/updated, current store, and remind the user that nothing was committed or pushed yet (ask before committing if they want an immediate setup commit).
