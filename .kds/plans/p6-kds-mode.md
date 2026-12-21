# P6 `kds-mode` — plan

## Goal

Rewrite `kds-mode` from pstack `poteto-mode` (D15, D16, D19, D20, D22; `docs/design.md` §2–§4, §6).

Done when: one task per playbook worked to done-when on two tools, a diff reviewed by a panel seat on another tool, a planned task resumed from its plan in a new session (`docs/plan.md` P6).

## Decisions

- Test repo: a fresh throwaway repo in a temp folder for slices 1–6; a real repo only for the `live` run in slice 7 · 2026-12-21: the operator moved the `live` run to after the `0.3.0` release (the real repo was not ready); a problem it finds ships as a patch
- Release: one `0.3.0` at the end of P6; until then Claude Code uses the local install and `agy` is reinstalled from the clone
- Review: `agy:gemini-4-neon-high` reviews at the end of each slice, not once at the end
- Test models (from slice 3): E2E main chat `claude -p --model sonnet --effort medium` and `agy --model gemini-4-neon-low`; workers and panel from a temporary `~/.config/kds/config` (sonnet medium, panel seat `agy:gemini-4-neon-low`), removed after each test · reviews stay on `agy:gemini-4-neon-high` · slice 7 reruns E2E with the main chat on `opus` · a failure on a cheap model is rerun once on the default before blaming the skill
- Principles: pstack's `principle-*` skills become `plugin/references/principles/<name>.md` (D10: not skills), read on demand from the index in `kds-mode`

## Slices

- [x] 1. Entry, pickup and pause: `/kds:kds-mode` with no task shows `## Next` from the state; "pause" leaves a `wip:` commit and `resume.md`; a new session resumes from it
  - waits on: —
  - verify: test repo on Claude Code and `agy`
  - breakdown:
    - [x] a. principles: copy pstack `principle-*` bodies to `plugin/references/principles/`, each naming its source
    - [x] b. `kds-mode/SKILL.md` rewritten from `poteto-mode`: non-negotiables, principles index, autonomy (D16), routing (`docs/design.md` §3), close steps, reply rules · ≤120 lines
    - [x] c. `playbooks/session-pickup.md` and `playbooks/pause-safely.md` adapted: the trail is the state store and `git log`, not a transcript
    - [x] d. `lead.md` removed · `references/state-format.md` gets `plans/` · `NOTICE` lists the adapted files
    - [x] e. E2E in a throwaway repo: no task → `## Next`; "pause" → `wip:` commit + `resume.md`; new session → resumes · Claude Code and `agy`
    - [x] f. review by `agy:gemini-4-neon-high`, fix, re-review to `pass`
  - done: Claude Code headless (`ran`): no task → `## Next`; pause → `wip:` commit, `resume.md`, state and log committed, clean tree; new session → resumed from `next_step`, finished, deleted `resume.md` · `agy` headless (`ran`): same three, but no shell, so no commits and git state `not tested` (reported, not guessed); first turn still needs `continue` · review: 10 findings → 0, `pass` in round 2 · commits `3454cba`..`fix(kds-mode): apply slice 1 review round 1`
- [x] 2. Bug fix with a worker: a seeded bug in the test repo is fixed by a worker that read `worker.md` first, model from the `bug-fix` line; `verify:` passes; the main chat reviews the diff
  - waits on: 1
  - verify: the test repo's `verify:`
  - breakdown:
    - [x] a. `worker.md` from pstack `worker.md` + kickoff and result fields (`docs/design.md` §2) + kds rules (evidence, D13, local commits only, no shell)
    - [x] b. `kds-mode` **Workers** section from `poteto-mode` Subagents: kickoff line, model from the role line (fallbacks), the main chat reviews every diff, fresh worker per round, no-subagent fallback
    - [x] c. `playbooks/bug-fix.md` from pstack `bug-fix` + mattpocock `diagnosing-bugs` feedback loop; `NOTICE` gets mattpocock
    - [x] d. adapters: `spawn_subagent` says how to pass a model (and effort) to a worker
    - [x] e. E2E: a seeded bug in a throwaway repo, fixed by a worker that read `worker.md`; failing test before the fix in git; `verify:` green · Claude Code and `agy`
    - [x] f. review by `agy:gemini-4-neon-high` to `pass`
  - done: Claude Code headless (`ran`): a `general-purpose` worker with `model: opus` (the `bug-fix` default) read `worker.md` first, test commit before fix commit, tests pass, main chat reran the test itself · `agy` headless (`ran`): a `self` subagent read `worker.md` and fixed it, no commits (no shell, reported) · found and fixed: a worker used a search tool on `SKILL.md` and was denied · review: 11 findings → 0, `pass` in round 2
- [x] 3. Review panel (`interrogate`): the slice 2 diff is reviewed by an `agy` seat run headless; findings and verdict in the set format
  - waits on: 2
  - verify: a real review from the other tool
  - breakdown:
    - [x] a. `playbooks/interrogate.md` from pstack `interrogate`: frame (scope, intent), seats from `interrogate reviewers`, the adversary brief, verify each finding before keeping it, output with severity, D13 line and verdict (`docs/design.md` §2) · arena worktrees left out
    - [x] b. seats: same tool → read-only subagent; another tool → `run_other_tool` headless read-only, diff embedded in the prompt (no shell or `.git/` there); unreachable → one line; none → a prompt for the operator
    - [x] c. `kds-mode`: route "review", "interrogate", "challenge this" and contested designs to it; `bug-fix` offers it before close
    - [x] d. E2E on cheap models: interrogate the slice 2 fix (plus a planted flaw) with seats `claude:sonnet:medium, agy:gemini-4-neon-low`; both seats report; a finding is verified or dropped with a reason · Claude Code main chat; `agy` main chat with a Claude seat
    - [x] e. review by `agy:gemini-4-neon-high` to `pass`
  - done: Claude Code main chat on sonnet (`ran`, USD 0.47): a sonnet subagent seat and an `agy` neon-low seat run headless both found a planted bug, the main chat reran it; the long prompt on the command line was refused, now passed by file · `agy` main chat on neon-low (`ran`): skipped the Claude seat (no shell), its own seat found the bug · `claude -p` reads a prompt from stdin or an added dir (`ran`) · review: 12 findings (2 blockers: verdict rules, no-shell wording) → 2 nits → fixed, `pass`
- [x] 4. Plan playbook: a 3-slice task is grilled, planned in `plans/<task>.md`, approved, slice 1 done; a new session goes on with slice 2
  - waits on: 1
  - verify: the plan file and `git log`
  - breakdown:
    - [x] a. `playbooks/plan.md` from pstack `multi-phase-plan` + `figure-it-out` loop and mattpocock `grilling` + `to-tickets`: skip check, ground, grill rounds, the plan file, OK before any slice, then run slice by slice with a just-in-time breakdown
    - [x] b. `kds-mode` routes by the D22 rule (plan or not, said aloud); `session-pickup` hands a plan to the plan playbook's run section; `state-format.md` plan format matches
    - [x] c. E2E on cheap models in a throwaway repo: a 3-slice task → grill round → answers → plan file → OK → slice 1 done and ticked → a new session goes on with slice 2 · Claude Code; `agy` for pickup of the plan
    - [x] d. review by `agy:gemini-4-neon-high` to `pass`
  - done: Claude Code on sonnet medium (`ran`): a one-file task was not planned (rule) · "plan first" → one grill round of 8 questions → "all yes" → plan file, state pointer, stop for OK → "go" → slice 1 with a just-in-time breakdown, ticked, stopped → new session found slice 2 via `git log` and asked for the go → on go built slice 2 but did not tick it, since its shell check was denied (correct) · `agy` picked up the same plan at slice 2 (`ran`) · found: slices cut by layer; the rule was rewritten and a rerun gave vertical slices · review: 12 findings (2 blockers: no-shell and failed-verify handling, horizontal slices) → 1 nit → fixed, `pass`
- [x] 5. Task playbooks `feature`, `refactoring`, `investigation`: one task each worked to done-when in the test repo
  - waits on: 2, 3
  - verify: `verify:` and a panel review
  - breakdown:
    - [x] a. `playbooks/feature.md` from pstack `feature` + mattpocock `tdd` loop rules (red before green, one seam per cycle, test at public seams) · `architect` and `arena` are not in kds: name the shape and boundaries in the kickoff, an alternatives table when several shapes are valid
    - [x] b. `playbooks/refactoring.md` from pstack `refactoring` (pin the behaviour first, subtract before add, equivalence proof, reader-load check)
    - [x] c. `playbooks/investigation.md` from pstack `investigation` (read-only, cited answer or tradeoffs table, `git log`/`git blame` for "why")
    - [x] d. `kds-mode` route and playbook list; `NOTICE`
    - [x] e. E2E on cheap models in one throwaway repo: a feature via a worker on the `feature, refactoring` line, a refactoring held by a pin, an investigation that edits nothing · Claude Code; `agy` for the investigation
    - [x] f. review by `agy:gemini-4-neon-high` to `pass`
  - done: sonnet medium in one throwaway repo (`ran`): feature by a sonnet worker from the `feature, refactoring` line, red then green, main chat reran tests (USD 0.36) · refactoring with the pin committed first, behaviour kept, one edge case reported; main chat did the edit itself (delegation now stated up front) (USD 0.16) · investigation on Claude Code and `agy`: cited answer, no edits, HEAD unchanged (USD 0.13) · found: Claude Code's own commit trailer can win over the skill's rule (adapter quirk) · review: 13 findings → 1 nit → fixed, `pass`
- [x] 6. Long runs and hand-off: `autonomous-run`, `figure-it-out`, `decisions.md`, `opening-a-pr`; "run until done" works to the end and stops only for irreversible steps
  - waits on: 4, 5
  - verify: the decision log and commits
  - breakdown:
    - [x] a. `references/decision-log.md` from pstack `show-me-your-work`: `<store>/decisions.md` markdown table (`docs/design.md` §4), rows for decision points not every action, `start` row per run, append-only (supersede, never edit), evidence is a pointer, audit rows against `git log` before handing back, a trail review by a seat on another tool when one is set, `Attention` section in the reply · `state-format.md` points at it
    - [x] b. `playbooks/autonomous-run.md` from pstack `autonomous-run`: exit predicate before the first iteration, smallest change per iteration, commit if it advanced, revert if not, mid-run fixes are yours, one row per iteration, plateau is not a stop, never relax the predicate · Cursor `/loop` left out: an outside wait with nothing else to do → stop and report it · a task that needs a plan still waits for the plan's OK once (D22), then runs every slice
    - [x] c. `playbooks/figure-it-out.md` from pstack `figure-it-out`: frame (predicate, scope, rigor), design the phases as a plan file (plan playbook format), OK once, then the loop and the log · `architect`/`arena` left out (alternatives table, as in `feature`)
    - [x] d. `playbooks/opening-a-pr.md` from pstack `opening-a-pr`: only on the operator's ask (D14), branch off trunk, unrelated work out, title and body headings, D13 check, ask once before push and PR, no PR tool → hand title and body · `deslop` and worktrees left out
    - [x] e. `kds-mode` routes "run until done" / "figure it out" / "open a PR"; Non-negotiables point at the decision log; Close offers a PR on a non-trunk branch · `NOTICE`
    - [x] f. E2E on cheap models in a throwaway repo: an approved 3-slice plan + "run until done" → all slices ticked, rows in `decisions.md`, commits, and a push asked mid-run held for the report · "open a PR" with a local bare remote → asks first, then pushes, hands the body when no PR tool works · Claude Code; `agy` reads the trail
    - [x] g. review by `agy:gemini-4-neon-high` to `pass`
  - done: Claude Code on sonnet medium, throwaway repo with an approved 3-slice plan + "run until done, then push" (`ran`, USD 0.33–0.95 a run): run 1 finished every slice without stopping but skipped breakdowns, workers and live rows, and called the trail seat unavailable without trying → wording tightened · run 2 did every slice with breakdowns, `done:` lines, sonnet workers, a row per slice, commits per unit; the asked push and the `agy` trail seat were refused by the tool's permissions and logged `held` / `not reviewed` · after review round 1, a run from "continue" read autonomous-run, pickup, plan and decision-log, committed per slice, tried the seat, put the held push under `## Waiting on the user`, but skipped `feature.md` and workers (sonnet varies: run 2 used them; recheck on opus in slice 7) · open a PR: branch off main, tests, D13 scan, title and body, asked; on yes the push was refused, so it held and handed the commands (the no-PR-CLI fallback `not tested`) · `agy` neon low read the trail and found the stale `state.md` → Close fixed · review: 14 findings (6 blockers: routing between autonomous-run, figure-it-out and plan; plan steps dropped; no-shell trail review) → 1 nit → fixed, `pass`
- [x] 7. Release `0.3.0`: old tier and lead text gone, docs updated, P6 done-when met on two tools
  - waits on: 1–6
  - verify: E2E, a `live` run, review by `agy:gemini-4-neon-high`
  - breakdown:
    - [x] a. old text out: `README.md` (`lead` playbook), `docs/design.md` status line, `docs/plan.md` §5 layout (its done list and phase table move to g, when P6 is done), `AGENTS.md` commit example · "stay in the lead" → "stay in the main chat" in `bug-fix`, `feature`, `refactoring` · the retired-key list in `kds-setup` stays (migration)
    - [x] b. docs: `docs/prior-art.md`, `plugin/README.md`, `NOTICE` matches the adapted files · `docs/compat.md` 0.3.0 rows move to d (they need its results)
      - done: prior-art statuses → adapted; `plugin/README.md` already current (read); `NOTICE` lists every file with an "Adapted from" line (read, grep)
    - [x] c. reinstall `agy` from the clone · done: installed copy has the step a text (ran, grep)
    - [x] d. E2E (then the `docs/compat.md` 0.3.0 rows), main chat on `opus`, only the gaps: `agy` feature, refactoring, autonomous-run, opening-a-pr, figure-it-out; figure-it-out on Claude Code · recheck that autonomous-run reads `feature.md` and uses workers · `agy` headless in `accept-edits` has no shell: done = work finished and what it could not do reported, not guessed (as slices 1–6) · temporary `~/.config/kds/config`, removed after; the real one is written by `kds-setup` after this step
      - done: work machine, one throwaway repo per run, temporary user config (sonnet medium roles, panel `claude:sonnet:medium, agy:gemini-4-neon-low`), removed after (`ran`) · Claude Code main chat `opus` (`--permission-mode acceptEdits`, git, python and agy allowed): autonomous-run on an approved 2-slice plan ticked both slices with breakdowns, a sonnet worker per slice, test-first, pin commit before the rework, a decision row per step, no attribution trailers, and an `agy` trail seat that passed · figure-it-out designed a 2-phase workflow, settled edge cases by running them, asked one decision plus the OK, then on "OK, run it until done" built the baseline tests first, switched, compared old vs new, had a sonnet seat review (USD 3.2 for 2 turns) · `agy` `gemini-4-neon-low` (`accept-edits`, no shell; every first turn ended empty after the denied command and needed `continue`): feature by a `self` worker, tests pass when rerun here · refactoring stopped before editing because the pin could not run, asked, and applied on yes · opening-a-pr gave title, body, D13 check and the commands, `not tested` marked · figure-it-out stopped for the OK, then wrote baseline tests and the switch, unticked and uncommitted, tests pass when rerun here · autonomous-run did slice 1 with a worker and decision rows, then held slice 2 because slice 1 was unverified · found: with no shell, figure-it-out on neon low built past an unverified phase; rerun on `gemini-4-neon-high` held at it as `plan.md` step 10 says, so no text change (model, not skill)
    - [ ] e. `live` run in a real repo the operator picks, on a test branch the operator makes (no repo name in any file, D13) · moved to after the release, waits on the user (`not tested` at release)
    - [x] f. review by `agy:gemini-4-neon-high`, fix, re-review to `pass`
      - done: round 1 `fail`, 7 findings (4 blockers: a misplaced `done:` line, the done list, overstated `agy` plan coverage, no-shell stops) → fixed, except the no-shell text, which a neon-high rerun showed was already right · round 2 `pass` with 5 nits → applied
    - [x] g. `docs/plan.md`: P6 into the done list, its row out of the phase table · `chore(release): 0.3.0` in its own commit · `main` fast-forwards to `p6-wip` (`--ff-only`) · push only when the operator says so
      - done: `chore(release): 0.3.0` · `main` fast-forwarded to `p6-wip` locally, not pushed
