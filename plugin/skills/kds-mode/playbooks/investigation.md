# Playbook: Investigation

> Adapted from pstack `skills/poteto-mode/playbooks/investigation.md` (MIT, Copyright (c) 2026 Lauren Tan; full notice in the plugin's `NOTICE` file).

**You own the answer. Trace, cite, write.**

An investigation is read-only. It produces a cited explanation or a recommendation, not a code change. Edit no repo file and make no commit, state files included, unless the user asks to record the answer.

1. **Trace the code the question is about.** Read it, follow the callers and the data. A wide search goes to a read-only subagent; keep the summary here (`guard-the-context-window`). For "why is it like this", read the history too: `git log` and `git blame` on the lines, and the commit messages and state logs they point to. No shell → the files and state logs only; say the history is `not tested`.
2. **Check what you can run.** A claim about behaviour is proven by running it (a command, a test, a one-off script outside the repo), not by reading alone. Label each claim `read` or `ran`.
3. **Write the output.** For "how does this work": **Overview**, **Key concepts**, **How it works**, **Where things live** (paths with lines), **Gotchas**. For a choice between options: a recommendation with a tradeoffs table and the evidence behind each row.
4. **Stop.** No PR, no fix. The investigation leads to a code change → hand back to the user and route again (Bug fix, Feature, Refactoring) on their word. Run on its own, this playbook ends after the reply: no kds-mode **Close**.

**Reply:** the output. For "are we sure?", give your real judgment with reasons, and push back when the premise is wrong (kds-mode **Autonomy**).
