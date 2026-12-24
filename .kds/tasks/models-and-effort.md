# Models and effort

Goal: `kds` spends fewer tokens: no model calls at setup unless asked, and high effort only where the work needs it.
Done when: `kds-setup` writes the new defaults with no model call unless the user asks for one, a Claude Code worker runs at its role's effort, and `check.py --all` passes.

## Now

- At: plan agreed with the operator on 2026-12-24, nothing edited yet
- Next: step 1, on the operator's go
- Blocked by: nothing

## Decisions

- Trust each tool's model list, like pstack; the one-line call becomes a choice, off by default: the calls cost tokens · changes D21
- `fable` and Codex models can be listed and still fail (credits, account type; `read`, adapters): warn when one is picked and offer to call only that one
- New defaults, `large`: `feature, refactoring`, `bug-fix` and `judgment and prose` `claude:opus:high` · `swarm workers` `claude:sonnet:medium` · `interrogate reviewers` `claude:opus:high, agy:gemini-4-neon-high` · an estimate, not measured
- `bug-fix` needs no `xhigh`: the main chat finds the cause, the worker gets it with its evidence and only writes the fix
- Keep `judgment and prose` though no playbook names it today: later playbooks will use it · it gets a rule now, so that setting it has an effect
- pstack's other roles (`arena`, `perf-issue`, `hillclimb`) come with their playbooks, not before
- The AI may move effort both ways, as in pstack, on clearer triggers (step 4)
- The main chat's model and effort stay the user's own pick in the tool

## Steps

- [ ] 1. Finding models (`kds-setup`): a listed model is accepted as `listed`; ask once whether to call them, with the number of calls, default no; look at every tool that has an adapter, so an installed Codex is offered too
  - verify: a run with no config makes no model call unless asked · a reviewer seat whose call fails is skipped with one line, as a worker's rejected model falls back
- [ ] 2. New defaults (`kds-setup`, `kds-mode` **Workers**, `state-format.md` if needed): the values above, `# defaults: 2`, and the rule "prose or judgment work given to a worker uses `judgment and prose`, unless the playbook names another role"
  - budget labels must change: `large` no longer means `xhigh`, and `medium` and `small` land lower than before
  - verify: rerun on an old config: old defaults replaced, also those lowered by a budget; the user's own values kept
- [ ] 3. Effort reaches Claude Code workers (`adapters/claude.md`): it says the `Agent` tool takes no effort, but the tool now shows an `effort` field, `low` to `max` (`read`, the tool's definition on 2026-12-24)
  - verify: one small worker started with an effort, `ran` · it fails → say so in the adapter; step 4 then has no effect on Claude Code
- [ ] 4. Effort during work (`kds-mode` **Workers**)
  - waits on: 3 · up one step: a worker's fix failed its check once, or high-risk work (permissions, data loss, concurrency) · down one step: work on an existing pattern with tests · reviewers never move · never above `xhigh` · say each change and why
- [ ] 5. Finding a bug's cause (`playbooks/bug-fix.md` step 3): the main chat still decides and confirms the cause; read-only subagents (`swarm workers`) gather evidence for long logs or wide searches, for hypotheses that can be checked apart, and as a fresh look after two failed fixes · show the ranked hypotheses to the user without waiting
- [ ] 6. Bring D21 in `docs/plan.md` in line, check help and docs, then the release, likely `0.7.0`; push only on the operator's yes
  - waits on: 1–5
