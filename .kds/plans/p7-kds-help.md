# P7 `kds-help` — plan

## Goal

Rewrite `kds-help` from pstack `poteto-help` (D10, D19; `docs/plan.md` P7): find what the operator wants, answer that part, hand back a prompt to type.

Done when: asked "which playbook for X" on Claude Code and `agy`, it names the right playbook and gives a prompt to type, and starts no work.

## Decisions

- Work requests: `kds-help` never does the work (D10: a user-invoked skill never calls another one); it hands back `/kds:kds-mode <task>` to type
- Status report: kept as one closing line (tool, plugin version, repo set up or not); `## In progress` / `## Next` items are dropped (`kds-mode` session-pickup shows them) · no `~/.config/kds/config` → suggest `/kds:kds-setup`
- Prompting: pstack `references/prompting.md` and `references/recipes.md` merge into one `kds-help/references/prompts.md`, kds commands and playbooks only · layout in `docs/plan.md` §5, `docs/design.md` §1 and `NOTICE` follow
- Routing source: read the Route section of `kds-mode/SKILL.md` and the playbook files at answer time; no copied playbook table · `SKILL.md` keeps only short close calls (`plan` vs `figure-it-out`, `investigation` vs `bug-fix`)
- Links: public GitHub copies (`…/kds-skills/blob/main/plugin/…`); `main` may be newer than the installed version
- Version: `0.4.0` (minor: new behaviour)
- Review: one `agy:gemini-4-neon-high` review after the skill text is done (slice 2), fixed to `pass`
- Cut as Cursor-only: Custom Modes, `/loop`, Bugbot, the rules file, verification skills · pstack skills kds lacks (`/how`, `/arena`, …) are not listed; adding them as `kds-mode` playbooks is a later task (`.kds/state.md` `## Next`)

## Slices

- [x] 1. Pick a playbook: "which playbook for X" names the playbook, gives one prompt to type, links the file, and starts no work
  - waits on: —
  - verify: Claude Code headless `/kds:kds-help` in a throwaway repo with 3 questions (a bug, a plan, a question about code) → right playbook each time, a `/kds:kds-mode …` prompt, no file changed
  - breakdown:
    - [x] a. `kds-help/references/prompts.md` from pstack `prompting.md` + `recipes.md`, kds commands only
    - [x] b. `kds-help/SKILL.md` rewritten from `poteto-help` (all sections, so slice 2 only tests and reviews): find the need, setup, start a task, pick a playbook (reads `kds-mode` Route), fix a run, reply with one status line · `NOTICE` lists both
    - [x] c. `claude plugin validate plugin --strict` and `guards/check.py --all`
    - [x] d. E2E Claude Code headless: 3 questions in a throwaway repo
  - done: Claude Code headless, opus (`ran`): bug → `bug-fix`, multi-day features → `plan` (with `figure-it-out` as the close call), "how does storage work, change nothing" → `investigation`; each gave one `/kds:kds-mode …` prompt, a public link and the status line; no file changed (`git status`) · round 1 tried `Grep`/`Glob` on plugin files and `~/.config/kds` and was denied → the read rule now says open whole files by path; round 2: no denials · validate and `check.py --all` pass · commit `feat(kds-help): rewrite from poteto-help`
- [x] 2. The rest of help: setup questions, a work request, a run that went wrong, and the one-line status; reviewed
  - waits on: 1
  - verify: Claude Code and `agy` headless (`/kds:kds-help`): slice 1's questions plus "how do I set up", "fix this bug for me" (prompt only, no edit), "kds-mode stopped asking/ignored my model" → right answers, no file changed · review `pass`
  - breakdown:
    - [x] a. E2E Claude Code headless: setup on a new machine, "fix this bug for me", new models had no effect
    - [x] b. `agy` reinstalled from the clone; E2E headless on all 6 questions
    - [x] c. review by `agy:gemini-4-neon-high` to `pass`, then rerun 2 questions per tool
  - done: Claude Code opus and `agy` `gemini-4-neon-low` headless (`ran`): all 6 questions gave the right playbook or command, one prompt, a public link and the status line; "fix this bug for me" got a `/kds:kds-mode` prompt and no edit; `agy` answered in one turn each; no file changed (`git status`); no permission denials · review: round 1 14 findings, round 2 7 (5 applied; "run the plan" kept: `plan.md` step 12 lists it), round 3 `pass` · after the fixes, 2 questions per tool rerun, same result · commit `fix(kds-help): apply slice 2 review`
- [x] 3. Release: docs say what `kds-help` does now, `0.4.0` ready to push
  - waits on: 2
  - verify: README, `docs/design.md`, `docs/prior-art.md`, `docs/compat.md`, `NOTICE` updated · `claude plugin validate plugin --strict` and `guards/check.py --all` pass · `chore(release): 0.4.0` committed, push waits on the operator
  - done: README, `plugin/README.md`, `docs/design.md`, `docs/plan.md` (layout, P7 done), `docs/prior-art.md`, `docs/compat.md` updated (`NOTICE` in slice 1) · `claude plugin validate plugin --strict`, `claude plugin validate .` and `guards/check.py --all` pass (`ran`) · commits `docs: describe kds-help 0.4.0`, `chore(release): 0.4.0` · push waits on the operator
