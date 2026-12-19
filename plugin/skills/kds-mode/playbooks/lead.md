# Playbook: lead

## Purpose / When to use

Run a normal `kds` session from start to close: pick a task, write a checkable `done-when`, execute it carefully, verify with evidence, commit locally, and update state. Do not use this playbook to push, publish, delete, or alter permission settings without explicit user approval.

## Inputs

- Active adapter (from `kds-mode` step 1)
- State store (`<store>/state.md`, default `<repo>/.kds/state.md`)
- Optional task named directly in the user's first message

## Role tier

- Default: **Tier 0** for tiny, easily reversible edits (typos, minor docs/state tweaks) or **Tier 1** for non-trivial code, package/plugin files, manifests, scripts/CI/guards, or architecture docs (respecting `review_tier_default` and `reviewer` from config).
- Never silently downgrade a Tier 1 task. Until automated cross-tool review ships in P5, when review is required emit a self-contained manual review prompt (changed files/diff scope, `done-when`, rules including D13, numbered findings format, verdict) and stop unless the user explicitly opts out.
- Record any user decision to skip review in the daily log.

## Steps

### Start
1. Run `git pull` (if the adapter permits shell commands and a remote exists). If it fails, tell the user and stop — never force or reset.
2. Read `<store>/state.md` (and `docs/plan.md` or equivalent project plan if present).
3. If the user's first message did not already request a task, present the top `## Next` items and `## Waiting on the user`, then wait for a pick.

### Execute
4. Write a short, checkable `done-when` (command exit status, file state, or review verdict) before editing.
5. Make small, reversible changes. Make minor reversible choices without asking and note why for the log.
6. Verify each claim with concrete evidence: `read` (file/page read), `ran` (command/test output seen), or `live` (seen working in the real product). Anything not run is reported as `not tested`.
7. Check D13 (public repos): no secrets, tokens, IPs, host names, customer names, local paths, session IDs or private notes in any file.
8. **Tier 1 review (when required by tier/`review_tier_default`, unless the user explicitly opts out):** emit the self-contained manual review prompt and stop until findings are pasted back (log any explicit opt-out). Fix accepted findings and re-verify before closing.

### Close
9. Update `<store>/state.md`: only lines checked; current facts only (not history); keep ≤80 lines and preserve all five required headings.
10. Append to `<store>/log/<YYYY-MM-DD>.md`: what was done, evidence tags (`read`/`ran`/`live`), `not tested`, choices made, and what is left.
11. Commit locally when files changed (including updated `.kds/state.md` and `.kds/log/<YYYY-MM-DD>.md` when `store: repo`, so the working tree ends clean): single-line conventional commit (`type(scope): subject`, no body, no attribution lines, never skip hooks). Do **not** push unless the user asks in this turn (D14).
12. Report clearly in the user's language: outcome, evidence, commit hash(es), `not tested`, and next items.

## Done-when

- Task changes verified against the agreed `done-when` with evidence tags (and Tier 1 review passed or explicitly skipped and logged).
- `<store>/state.md` and `<store>/log/<YYYY-MM-DD>.md` updated.
- Local commit created (if files changed) with a clean working tree, or paused cleanly with a note.

## Stop triggers

In addition to `kds-mode` step 6 (D16):
- `git pull` fails or working tree has unexpected conflicting changes.
- A Tier 1 change needs review and no reviewer result has been provided (unless the user explicitly opts out).
- Any repo-specific release or pre-push rule in `AGENTS.md` (such as version bumps or changelog updates) has not been satisfied.

## Output / Hand-off

- Concise summary to the user: changes (clickable paths where supported), evidence tags, commit hash(es), `not tested`, and waiting/next items.
- Persistent state left in `<store>/state.md` and `<store>/log/<YYYY-MM-DD>.md`.
