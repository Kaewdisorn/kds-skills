# Review a plan against the code

Read this with `SKILL.md`: it replaces steps 1 to 5 when the user names a plan file alone (without `by`). `by <plan file>` reviews code work against a plan (`rules.md`), not the plan itself. Read only: never edit, tick or move the plan, and change nothing in the project.

## Another vendor (`with agy`)

A plan may be private and is never sent to another vendor. If the user asks for `<plan file> with agy` (or another CLI/model) → do not call that CLI or send the plan; say that plans are not sent to another vendor, and ask how they want to proceed (for example, review it with a local subagent instead, or stop).

## 1. Scope

1. Check that the plan file exists. Missing or unreadable → say so and stop.
2. Files in the repo that look like secrets (`.env`, keys, credentials) stay closed: never read them.
3. Before step 2, write to the user: `Scope: plan <file>`.
4. Note any repo rule files (`AGENTS.md`, `CLAUDE.md`, contributing guide): a plan step or decision that breaks a written repo rule is also a finding.

## 2. Review

No temp copy is needed: no project code is run or edited.

Start one subagent that has not seen this chat, and wait. Give it the plan file path, the repo path, any repo rule files, and this brief, nothing you suspect:

> Find where this plan contradicts the current code or the repo's written rules. Read only: change no file and run no project code. Check every file, symbol, function, column, route, CLI flag, assumption and decision the plan relies on against the real files in the repo. For each contradiction, quote the plan line word for word with its file and line, and quote the code or rule line (or state what exists instead, with file and line). Something the plan explicitly proposes to create is not a contradiction; something it assumes already exists (to call, reuse, update or rely on) and does not is one. Leave out style, rewrites and speculative risks. No findings is a good answer.

No subagent tool → do it yourself, and report it as not independent.

## 3. Check every claim

Open both places yourself. Keep a finding only if:

- The plan line is there and says it plainly.
- The code or a written repo rule contradicts it (missing file, function, column or flag the plan assumes exists, wrong signature or behaviour, or a broken written rule).
- It is not something the plan itself says to add or create.

Join claims with one cause. If the subagent found nothing, check the plan's key code references yourself too. Confirm the plan file and `git status` are unchanged.

## 4. Report

```markdown
Scope: plan <file>
Reviewed by: <a subagent that had not seen this chat, its model if known | this chat itself, not independent> · every finding checked by me

1. **<what contradicts the code or rule>** `<plan file>:<line>`
   - plan: "<the line, word for word>" (`<plan file>:<line>`)
   - code: `<what is in the code or rule instead>` (`<file>:<line>`)
```

- Worst first. None → "No findings" and what was checked.
- No style, praise, advice or speculative concerns.
- Findings → end with `kds-plan <what to change in the plan>`. Then stop.
