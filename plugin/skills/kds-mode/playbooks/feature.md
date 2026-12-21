# Playbook: Feature

> Adapted from pstack `skills/poteto-mode/playbooks/feature.md` (MIT, Copyright (c) 2026 Lauren Tan) and mattpocock/skills `skills/engineering/tdd/SKILL.md` (MIT, Copyright (c) 2026 Matt Pocock); full notices in the plugin's `NOTICE` file.

**You own the design. Plan, review, verify.** Delegate implementation (kds-mode **Workers**, role `feature, refactoring`) and stay in the main chat.

No shell → kds-mode **Work** step 4: never read inside `.git/`, the red-then-green run and the real surface are `not tested`, no commits, and the worker is told up front.

1. **Trace the affected subsystem.** Read the code the feature touches and its callers. Facts first, questions only for decisions.
2. **Name the shape.** The data shape and its organizing structure (`model-the-domain`: a state machine over scattered booleans, a table over branching, a typed model over repeated shape assumptions), the boundaries it crosses (`boundary-discipline`), and the public seams the tests will use. Several valid shapes (error handling, abstraction layer, test structure) → a short alternatives table with your pick and why; a contested pick → **Interrogate** (`interrogate.md` in this folder) on the design before building.
3. **Write the throughput checkpoint** as four todo items. A dimension that does not apply keeps its item with `n/a: <reason>`:
   - **Blocking first steps.** What must land before anything fans out.
   - **Independent workstreams.** Disjoint files or layers can go to separate workers; shared writes go to one.
   - **Shared mutable state.** Split the target first (`separate-before-serializing-shared-state`); serialize only for a real invariant.
   - **Smallest safe decomposition.** One worker is best → say why.
4. **Delegate the code.** Kick off a worker with a specific scope: the files, the named data shape, the seams, the test loop below, the throughput checkpoint, the commit order (small units in sequence, each green, a commit as each passes), and done-when = the new tests and `verify:` pass (when set; else the repo's tests). Delegation is mandatory, and `laziness-protocol` does not override it: the gain is review separation, not lines saved. No subagents → do it yourself and review the diff as a separate step (kds-mode **Workers**). Surgical edits. A shared helper improved → port it to every caller and check each.
   - **Test loop** (give it to the worker): red before green. One seam, one failing test, the least code that passes it, then the next. Tests go through public interfaces only; never mock internal collaborators or assert a value computed the way the code computes it; take expected values from the spec or a worked example (`test-behavior-not-implementation`). A mock at a boundary behaves as the real dependency does: take it from a recorded response, its docs or its types. No bulk of tests first and code after.
5. **Verify on the matching surface.** Review the worker's diff yourself. Run `verify:` (when set; else the repo's tests) and drive the real surface: the CLI, the page, the endpoint. "Inconclusive" or the wrong surface is not a pass; say so.
6. **Check the commit order** in `git log`: small units in sequence, each green (`sequence-verifiable-units`).
7. **Contested design or a risky diff** → **Interrogate** before close. Verified findings → a fresh worker fixes them, rerun step 5, then interrogate again. A `stop` verdict or no reachable seat → ask the user.
8. **Close** (kds-mode **Close**), or return to the plan playbook when a slice called this one. Push or open a PR only when the user asks.

One feature that couples its code goes to a single worker, with the checkpoint in its kickoff. Fan out from the main chat, after the blocking steps land, only for workstreams with independent outputs; you own every worker. Rewrite the checkpoint at phase boundaries, and start a fresh worker rather than chaining fixes onto one.

**Reply:** what you built, what you chose and why, the throughput checkpoint, the verification evidence, open decisions. Tables for design alternatives.
