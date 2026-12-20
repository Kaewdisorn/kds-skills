# Playbook: Refactoring

> Adapted from pstack `skills/poteto-mode/playbooks/refactoring.md` (MIT, Copyright (c) 2026 Lauren Tan; full notice in the plugin's `NOTICE` file).

**You own the contract. The structure changes. The behaviour does not.** Distinct from Feature, which adds behaviour, and Bug fix, which corrects it.

If the cleanup reveals a missing feature or a real bug, split it out and ship the structural change first against the pinned contract. A redesign is allowed, but name it and route to Feature (`feature.md` in this folder). Large or cross-cutting structural work goes to the plan playbook (`plan.md`). This playbook is the focused-to-medium change.

No shell → kds-mode **Work** step 4: the pin cannot run, so say so and stop before moving structure, unless the user accepts a read-only proposal.

1. **Pin the behaviour contract first.** Trace the affected subsystem to learn the contract, then write a characterization test, snapshot or equivalence harness that captures current behaviour before any structure moves, and see it pass. No coverage in the area → write the pin before touching structure. Type check and lint are not a pin. Commit the pin on its own.
2. **Name the structure the code is missing** (`model-the-domain`). Boring code stays when the shape is already clear and local. The reshape must delete branches or invalid states, not add indirection.
3. **Name the target shape:** the module layout, types and call graph as if built today (`foundational-thinking`, `redesign-from-first-principles`). A target that crosses a function boundary → write the shape down, and run **Interrogate** (`interrogate.md`) on it when it is contested.
4. **Subtract before you add.** Delete dead code, collapse one-caller wrappers, drop redundant validators and orphan references before introducing the new shape (`subtract-before-you-add`). The smallest change that reaches the target ships (`laziness-protocol`). A speculative cleanup that "might help" gets reverted.
5. **Move in small behaviour-preserving steps,** each keeping the pin green. For an API reshape, migrate every caller and delete the old API in the same wave (`migrate-callers-then-delete-legacy-apis`): no compatibility shims, no parallel old and new paths. Spot-check every rename against the actual files; renames miss usages in strings, prose and back-references. Delegate the mechanical edits to a worker (kds-mode **Workers**, role `feature, refactoring`; trivial mechanical edits use `swarm workers`) with a specific scope: the file paths, the names being moved, the behaviour to hold, the pin to keep green. Delegation is the default even for a small move: the gain is review separation. No subagents → do it yourself and review the diff as a separate step, and say so.
6. **Prove the behaviour is unchanged** on the real artifact, not "it compiles" (`prove-it-works`). Review the worker's diff yourself and rerun the pin. For a larger reshape, an equivalence check: a script that diffs old and new outputs, a recorded baseline replayed against the new code, or a smoke run on the real surface.
7. **Confirm it is worth keeping.** The measure is reduced reader load (`minimize-reader-load`): fewer layers, branches or hidden state. No reduction anywhere → revert it.
8. **Order the commits:** the pin, then a subtraction commit, then the reshape, then any follow-on cleanup, each green (`sequence-verifiable-units`). Then kds-mode **Close**, or return to the plan playbook when a slice called this one. Push or open a PR only when the user asks.

**Reply:** the structure that changed, the pin you held it against, the equivalence proof, the reader-load change, what shipped and what got reverted. No new behaviour.
