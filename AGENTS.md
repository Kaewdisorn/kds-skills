# kds-skills

A portable agent-skills plugin (`kds`) for Claude Code, Codex and Antigravity: lead / worker / reviewer roles, plain-markdown state, optional guards.

## Start of every session

1. `git pull` · fails → tell the user, never force or reset
2. Read `.kds/state.md` (what is in progress, next, waiting on the user) and `docs/plan.md` (what this repo is, decisions D1–D16, phases)
3. Tell the user the top `## Next` items and `## Waiting on the user`, then wait for a pick
4. Close: update `.kds/state.md` (only lines you checked) and add to `.kds/log/<YYYY-MM-DD>.md` (what was done, evidence `read` / `ran` / `live`, what is left)

## Rules

- Replies to the user: Thai · files: English
- Public repo: no secrets, IPs, host names, customer names, local paths or private notes in any file (`docs/plan.md` D13)
- Commit locally when a step is done · push only when the user says so, each time (D14) · never force push, never skip hooks
- Commit message: one line, conventional commits (`type(scope): subject`, e.g. `feat(kds-mode): add lead playbook`) · no body, no `Co-Authored-By:` or other attribution lines
- A claim needs evidence (`read` / `ran` / `live`); not run → say "not tested"
- Ask before irreversible actions: delete, overwrite with no backup, push, publish, changing tool or permission settings
