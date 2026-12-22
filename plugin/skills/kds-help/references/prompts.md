# Prompts for `kds-mode`

> Adapted from pstack `skills/poteto-help/references/prompting.md` and `references/recipes.md` (MIT, Copyright (c) 2026 Lauren Tan; full notice in the plugin's `NOTICE` file).

A prompt states the intent and the check for done. The playbook supplies the steps, so a few plain sentences beat a spec. Swap in the real paths and checks; informal wording works. Commands are written with the `/kds:` plugin prefix; a tool without one uses `/kds-mode`.

## Put in

- The goal: what is wrong, or what the user wants.
- The done check: it can pass or fail. "Make it better" and a duration are not checks.
- The proof to show: the real command output, the stored value, a before and after number.
- What the user already knows: a symptom, a repro step, a log, a link.
- The real constraints: "repro first", "don't change any code yet", "zero behaviour change", "let me review before proceeding".

## Leave out

- The how. Say what to achieve and leave room for a better way.
- A list of steps or playbooks. A hand-written order drops or reorders steps the playbook keeps. Name a playbook only to override the pick.
- The user's theory of the cause, until the agent has restated the problem. A stated guess narrows the search.

## Copy

Understand:

- `/kds:kds-mode read <issue or log>. restate the underlying issue in your own words, in plain english. don't change any code yet.`
- `/kds:kds-mode investigate why <symptom>. give me what we know, what data you used, and your best hypotheses. don't change any code yet.`
- `/kds:kds-mode how does <subsystem> work, and why is it built this way?`

Build:

- Bug: `/kds:kds-mode <symptom>. repro first, then fix and verify.`
- Feature: `/kds:kds-mode add <behaviour>. <current output> stays the same. verify both.`
- Refactor: `/kds:kds-mode move <code> into one module, zero behaviour change. record the current output first and prove it is unchanged after.`

Plan:

- `/kds:kds-mode plan first: <feature>. small slices, each with its own check. let me review before you build.`
- `/kds:kds-mode figure it out: migrate <library> to <target>. the result must match the original output exactly.`

Review and ship:

- `/kds:kds-mode interrogate this branch. don't change anything yet. only real bugs or regressions.`
- `/kds:kds-mode open a pr. small ordered commits, evidence in the description.`

Away and back:

- `/kds:kds-mode im going to bed. figure it out: <goal> on a new branch off <base>. done means <checks>. keep a decision log. if you're truly stuck, stop and write up why.` A plain multi-step goal writes a plan and waits for your OK; "figure it out" runs without it, and an approved plan runs on with "run the plan".
- `/kds:kds-mode continue` resumes from the state store; read the decision log first when there is one.
- `/kds:kds-mode pause` leaves a `wip:` commit and the next step in the task's card.

## Follow up short

- "do it", "continue" and "run until done" are whole prompts once the chat holds the task.
- Start with "new task" when the subject changes; otherwise it is taken as the next step.

## Before stepping away

- Say "im going to bed" so the agent stops asking about reversible work.
- Write done as checks it can run, not a duration.
- Pre-answer the product or preference calls it would stop for, such as "keep the current output format". Pushes, deletes and a new plan's OK still wait for you.
- Ask for a decision log to read afterwards.

## Steer in one line

- Restate the goal: "i said the goal is to repro. i did not ask for a fix yet."
- Name the principle: "apply prove-it-works. show me the real output, not the build log."
