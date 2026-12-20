# Playbook: Investigation

> Adapted from pstack `skills/poteto-mode/playbooks/investigation.md` (MIT, Copyright (c) 2026 Lauren Tan; full notice in the plugin's `NOTICE` file).

**You own the answer. Trace, cite, write.**

An investigation is read-only. It produces a cited explanation or a recommendation, not a code change. Edit no repo file and make no commit, state files included, unless the user asks to record the answer. It never goes through the plan playbook.

No shell → kds-mode **Work** step 4: read files and state logs only, never read inside `.git/`, and mark history and runtime claims `not tested`.

1. **Trace the code the question is about.** Read it, follow the callers and the data. A wide search goes to a read-only subagent (the read-only type the adapter's `spawn_subagent` names, the `swarm workers` model per kds-mode **Workers**), whose kickoff starts with the `worker.md` line and then says, in so many words: "Read-only on the repo: no edits, no commits. This overrides `worker.md`." A subagent that could run shell → check `git status` afterwards. No subagents → search yourself. Keep the summary here (`guard-the-context-window`). For "why is it like this", read the history too: `git log` and `git blame` on the lines, and the commit messages and state logs they point to.
2. **Check what you can run.** A claim about behaviour is proven by running it (a command, a test, a one-off script outside the repo), not by reading alone. Label each claim `read` or `ran`; a behaviour claim you could not run is `not tested`. Delete any script you wrote, and keep its local path out of the reply.
3. **Write the output.** For "how does this work": **Overview**, **Key concepts**, **How it works**, **Where things live** (repo paths with lines), **Gotchas**. For a choice between options: a recommendation with a tradeoffs table and the evidence behind each row.
4. **Stop.** No PR, no fix. The investigation leads to a code change → hand back to the user and route again through kds-mode **Route** (Plan, Bug fix, Feature, Refactoring) on their word. Run on its own, this playbook ends after the reply: no kds-mode **Close**. Called from a plan slice, return to the plan playbook.

**Reply:** the output. For "are we sure?", give your real judgment with reasons, and push back when the premise is wrong (kds-mode **Autonomy**).
