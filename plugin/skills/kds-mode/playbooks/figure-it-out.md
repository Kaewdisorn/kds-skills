# Playbook: Figure it out

> Adapted from pstack `skills/figure-it-out/SKILL.md` (MIT, Copyright (c) 2026 Lauren Tan; full notice in the plugin's `NOTICE` file).

**When no playbook fits, design one.** For a large migration, an ambitious change in many parts, or work a human reviews after stepping away. The first deliverable is the workflow itself: phases that scale rigor to the task, run as experiments, and leave a trail a human can audit. Nothing is built before the operator's OK on it.

No shell → kds-mode **Work** step 4, as in the plan playbook.

## Frame

1. **Ground, then commit.** Read the code and the state store. Before any run, state:
   - done as a check that can fail (`prove-it-works`);
   - the scope in rough units and effort, and the blockers grounding found;
   - the rigor level, biased high: one-way doors and a wide blast radius get more gates and artifacts, reversible low-stakes steps get fewer. Rigor is gates and artifacts, not "try harder".

## Design the workflow

2. **Cut it into phases** that each land on their own, riskiest unknown first (`foundational-thinking`). The first phase builds the check and records its value on the unchanged code, so later phases read "old vs new". It is built after the OK, like every phase.
3. **One-way design decisions** → a short alternatives table with your pick and why; a contested pick → **Interrogate** (`interrogate.md` in this folder). Mechanical work whose shape is clear skips this (`laziness-protocol`).
4. **Fan out only across seams**, each worker on its own branch or files (`separate-before-serializing-shared-state`), under kds-mode **Workers**. A unit that runs under a task playbook takes that playbook's role line; otherwise code units use `feature, refactoring`, and checks and mechanical edits use `swarm workers`. Do not over-fan.
5. **Write the phases as a plan** with the plan playbook's steps 4–6 (`plan.md` in this folder): its file format, the state pointer and the OK. The phases are its slices and follow its slice rules, with one exception: the first phase may be the check and its baseline alone. The frame goes under `## Goal` and `## Decisions`, with the rigor level. The OK is this playbook's one checkpoint.

## Run the loop

6. **Run the plan** with its steps 7–12. Unattended (the operator said so) → also `autonomous-run.md` steps 3–7. Each unit is an experiment: the hypothesis, the smallest change, measured on the real artifact, kept if it advanced, reverted if not.
   - Check the artifact, never a self-report. A pass that comes too easily → suspect the check before the system.
   - Pair delegated work with a judge: you review every diff. A worker that games the check → a fresh worker with a harder contract. A wrong check → fix it in its own commit, never route around it.
   - A verdict is verified, not verified, or inconclusive. Inconclusive is not a pass. Never hide a negative.
7. **The trail.** Keep the decision log (`../../../references/decision-log.md`) from the first unit, a row as each unit lands.

## Hand back

8. Check the whole against the frame's done on the real product, not just the check you built. A correction you made twice → encode it as a test, a lint rule or a script (`encode-lessons-in-structure`). All phases ticked → clear the plan from `## In progress` and delete `<store>/resume.md` if present. Then the decision log's **Before handing back**, then kds-mode **Close**.

**Reply:** the workflow you designed, the rigor level and why, the plan and decision-log paths, what is verified against done, what is still open, and the `Attention` section.
