# Playbook: Bug fix

> Adapted from pstack `skills/poteto-mode/playbooks/bug-fix.md` (MIT, Copyright (c) 2026 Lauren Tan) and mattpocock/skills `skills/engineering/diagnosing-bugs/SKILL.md` (MIT, Copyright (c) 2026 Matt Pocock); full notices in the plugin's `NOTICE` file.

**You own this task. Plan, review, verify.** Delegate the fix to a worker (kds-mode **Workers**, role `bug-fix`) and stay in the main chat.

No shell → the loop, `git` and `verify:` cannot run: say so, find the cause by reading the code, tell the worker up front, mark every runtime check `not tested`, never read inside `.git/`, and end with the commands for the user to run (kds-mode **Work** step 4). Runtime evidence the fix truly needs → stop and ask for a shell instead.

Be scientific. Every shipped line traces to runtime evidence. Belt-and-suspenders that "might help" is a hypothesis, not a fix. It does not ship. When evidence refutes a hypothesis, revert what it motivated. The smallest change the evidence justifies ships, nothing more.

1. **Build a feedback loop.** One command that goes red on the user's exact symptom: a failing test at the seam that reaches the bug, a CLI call with a fixture, an HTTP script, a replayed input. Run it and show the redacted output. It must be red-capable (it catches this bug, not "it ran"), deterministic, fast and runnable without a person. Reproduce it yourself; ask the user only with a specific reason the loop cannot reach the bug, after driving it as far as it goes. No loop after a real try → stop, list what you tried, and ask for access, a captured artifact or permission to instrument. No loop, no hypotheses.
2. **Minimise.** Cut inputs, callers, config and steps one at a time, rerunning the loop after each cut, until every remaining part is needed for it to go red.
3. **Find the cause.** Write 3–5 ranked, falsifiable hypotheses ("if X is the cause, changing Y makes it go away"), then rule them out with runtime evidence, taking the split that cuts the most each pass. `git log` and `git blame` on the area seed the list. Program state unclear → add tagged debug output (one unique prefix, so cleanup is one search) and read it as the code runs. Don't guess. Confirm the surviving mechanism before planning the fix (`fix-root-causes`; two failed fixes on one premise → `attack-the-premise`).
4. **Plan and delegate the fix.** Remove every tagged debug line first. Kick off a worker with a specific scope: the files, the root cause with its evidence, the loop command, the commit order (step 6: the failing test at its seam, seen red, committed first, then the fix on top; or no test, with the reason), and done-when = the loop passes and `verify:` passes (when set; else the repo's test suite). A fix that crosses a function boundary → name the data shape and the boundary in the kickoff.
5. **Verify on the same surface.** Review the worker's diff yourself. Rerun the original loop: it now passes. Run `verify:` (when set; else the repo's test suite). "Inconclusive" or the wrong surface is not a pass; say so. Unit tests show branch behaviour, not bug absence. Search the diff for the debug tag: none left.
6. **Check the commit order.** With a cheap local test at a correct seam, the failing test lands first and the fix on top (`sequence-verifiable-units`): check it in `git log`. Skip the test when it would be expensive, integration-heavy or would test the wrong seam, and say why.
7. **Interrogate** when the fix touches shared code, a boundary or more than one caller (`interrogate.md` in this folder); a one-line local fix with a red-then-green loop may skip it, saying why. Verified findings → a fresh worker fixes them, rerun step 5, then interrogate again. A `stop` verdict or no reachable seat → ask the user.
8. **Close** (kds-mode **Close**). Push or open a PR only when the user asks.

**Reply:** what was broken, the root cause, the fix, how you verified it. Paste the redacted failing-then-passing loop output verbatim.
