---
name: kds-plan
description: Turns an idea or an unclear task into a plan of vertical slices, asking only what changes the plan, and builds nothing. Use when the user runs kds-plan with what they want, or with one slice to break down.
argument-hint: "<what you want> | <a slice of the plan>"
disable-model-invocation: true
---

# kds-plan

> Adapted from mattpocock/skills (MIT, Copyright (c) 2026 Matt Pocock) and pstack (MIT, Copyright (c) 2026 Lauren Tan); paths and notices in `NOTICE`.

The result stays in this chat. Edit no file of the project, and no saved plan, also after the user's OK: building and saving are separate requests. Answer in the user's language.

The user named a slice of a plan → do only **Break down a slice**.

## 1. Look

Read the code, docs and history the task touches: facts are yours to find. Done when you can name what exists, what the task changes, and how the project checks its work.

## 2. Is a plan needed?

One result, done and checked in one go, no decision open for the user → say so in a line, name the check, and stop.

## 3. Check the goal

Say in a sentence what the user wants and why. A word that could mean two things, or a claim the code contradicts (quote both), is a question for step 4. None → go on.

## 4. Settle the decisions

Take the first line that fits each decision:

1. **Only an earlier slice or real use can tell** → **Not clear yet**, not a question.
2. **An experiment can tell how it behaves** → try it in a temporary folder outside the project. Cannot run there → say so, and go down the list.
3. **Hard to undo, or several slices rest on it** (stored data, a public interface) → sketch two different shapes, compare who owns each piece of state and how little callers must know, recommend one, ask.
4. **Only the user can know, and it changes the plan** (scope, behaviour, taste, risk) → ask.
5. **Anything else** → choose, and list it for the user to correct.

Ask in rounds: every question answerable now, none that waits on another. Number them, recommend an answer to each, and word them so "yes" accepts it. Then stop: no plan in that reply. No question left → go on.

## 5. Cut slices

A slice is one thin behaviour that works end to end, through every layer it needs, and fits one session. What can the user see working when it is done? "The tests pass" is no answer: cut again. Layers the user lists, even in order, are what each slice goes through, not the slices, unless one ships alone: recut, and say so under Decisions.

- Order: reshape existing code if needed, the thinnest path through everything, the riskiest unknown, the rest.
- A reshape keeps behaviour the same: pin it with a check first.
- A mechanical change is one slice. Too wide for one edit, or callers outside the project → a slice each, chained by `waits on`: add the new form, move the callers, remove the old.
- List every slice, no small steps.

## 6. Show the plan and stop

```markdown
# <Task>

Goal: <the goal>
Done when: <a check that can fail, on the real product>

## Decisions

- <choice>: <why> · <the user's | mine | tried: what it showed>
- Not doing: <what, and why>
- Not clear yet: <what, and what would make it clear>

## Steps

- [ ] 1. <what works when this is done>
  - waits on: <slice numbers, or nothing>
  - verify: <a check on the real product, not tests alone, and what passing looks like>
```

A settled shape goes under its decision as a short snippet. Not clear yet → the last step is "Plan the rest: <what>".

Ask for an OK or changes, nothing more. Only after the OK: name the first slice and, if there are several, say the plan is only in this chat and give `kds-vault save`, or `kds-vault save <folder>` if none was opened here.

## Break down a slice

1. Find the plan in this chat or the file the user names. None → ask for it.
2. Read the code as it is now and what the finished slices showed. The plan no longer fits, or a slice this one waits on is not done → say so, propose the change, and stop.
3. List this slice's small steps in order, each with its check, and stop.
