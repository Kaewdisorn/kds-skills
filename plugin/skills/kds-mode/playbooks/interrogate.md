# Playbook: Interrogate

> Adapted from pstack `skills/interrogate/SKILL.md` (MIT, Copyright (c) 2026 Lauren Tan; full notice in the plugin's `NOTICE` file).

**Adversaries try to break a change or a design. A finding survives only when you confirm it.** Report the findings. Do not apply fixes in this playbook.

## Frame

1. The scope is what the user names. Otherwise it is the branch diff from its merge base with the base branch, through the working tree. No shell → the user names the files, or the change you just made.
2. State the intent in your own words from the user's message, the commits and the done-when. Ask the user only when the intent is unclear.

## Seats

3. Read the `interrogate reviewers` line from `~/.config/kds/config`, else the default `claude:opus:high, agy:gemini-4-neon-xhigh`. One adversary per entry. Start them together where the tool allows, in the background.
   - **Same tool as this chat** → a subagent (kds-mode **Workers** for the model rules). Its kickoff starts with the `worker.md` line and then says, in so many words: read-only, no edits, no commits; this overrides `worker.md`.
   - **Another tool** → that tool's adapter, `run_other_tool`: its read-only headless command with the seat's model. The other tool may have no shell and no access to `.git/`, so write the intent, the brief and the full diff text to one prompt file outside the repo (the system temp folder), and pass a short prompt that says shell commands may be unavailable and to read that file. A long prompt on the command line can be refused. Check the result's status fields as its adapter says.
   - A seat that cannot be reached (tool missing, signed out, timed out, an error) → skip it with one line in the output. No seat reachable → print one self-contained review prompt (scope, diff, intent, brief, output format) for the user to run elsewhere, and stop.

## Brief

4. Give each adversary the scope, the intent, and this brief:

> Break this change. Prove each finding with a run against the real code where you can: a failing test, a repro script, or command output that shows the wrong behaviour. Write repros outside the repo, never edit its files, and never push. For a design or plan, probe the current tree. No run possible (no shell) → cite the exact file and line and the input that breaks it. Report each finding as `N. [blocker | should-fix | nit] <path>:<line> — <issue>. Proof: <command and output, or the cited lines>. Fix: <change>.` Leave out style, naming and risks that need a future change to matter. Also check for secrets, IPs, host names, customer names, local paths or private notes in the change: a `D13:` line, `clean` or the findings. End with `Verdict: pass | fix-and-re-review | stop`. No findings is a valid result.

## Verify

5. Check every finding yourself before keeping it: rerun its command, or read the cited lines and trace the input. Keep it when the failure is real and breaks the intent. Drop the rest, with the reason. Merge findings that share a root cause, naming every seat that found it.
6. Seats find different failures, so the verdict keeps every verified finding, not one seat's list. Any verified `blocker` or `should-fix` → `fix-and-re-review`.

## Output

- **Intent:** the restatement.
- **Seats:** each seat's model and status (reported, skipped and why).
- **Findings:** numbered, in the brief's format, with the seats that found each and how you verified it. "No verified findings" when none survive.
- **Dropped:** per seat, the count dropped and why.
- **D13:** `clean` or the verified findings.
- **Verdict:** `pass` | `fix-and-re-review` | `stop`.

After a `fix-and-re-review` inside another playbook, that playbook fixes the findings with a fresh worker and runs this playbook again on the new diff. The same blocker failing 2 fix and review cycles → stop and ask the user.
