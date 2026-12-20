# Playbook: Interrogate

> Adapted from pstack `skills/interrogate/SKILL.md` (MIT, Copyright (c) 2026 Lauren Tan; full notice in the plugin's `NOTICE` file).

**Adversaries try to break a change or a design. A finding survives only when you confirm it.** Report the findings. Do not apply fixes in this playbook, and edit no repo file.

## Frame

1. The scope is what the user names. Otherwise it is the branch diff from its merge base with the base branch, through the working tree. No shell → the user names the files, or the change you just made, and the seats get those files in place of a diff.
2. State the intent in your own words from the user's message, the commits and the done-when. Ask the user only when the intent is unclear.

## Seats

3. Read the `interrogate reviewers` line from `~/.config/kds/config`, else the default `claude:opus:high, agy:gemini-4-neon-xhigh`. One adversary per entry. Start them together where the tool allows, in the background.
   - **Same tool as this chat, or `inherit-parent`** → a subagent of the read-only type the adapter's `spawn_subagent` names, with the model rules of kds-mode **Workers**. Its kickoff starts with the `worker.md` line and then says, in so many words: "Read-only on the repo: no edits to repo files, no commits. End with the brief's output format, not `worker.md`'s Result block. This overrides `worker.md`." Add "No shell here" when this chat has none. No subagents here → skip the seat with one line; never review your own change in its place.
   - **Another tool** → this chat needs a shell to start it; none → skip the seat with one line. Otherwise use that tool's adapter, `run_other_tool`: its read-only headless command with the seat's model, and its effort where the adapter takes one. Write one prompt file in the system temp folder holding the scope, the intent, the brief and the full diff text (or the files' paths and contents). Keep private config values, local paths and session ids out of it. Pass it the way the adapter says. When that tool has no shell, its prompt says plainly: shell commands are unavailable, do not try them, and do not read inside `.git/`. Check the result's status, error, reported-model and denial fields as the adapter names them.
   - A seat that cannot be reached (tool missing, signed out, timed out, an error) → skip it with one line. No seat reachable → print one self-contained review prompt (scope, diff or files, intent, brief, output format) for the user to run elsewhere, delete any prompt file you wrote, and stop.

## Brief

4. Give each adversary the scope, the intent, and this brief:

> Break this change. Prove each finding with a run against the real code: a failing test, a repro script, or command output that shows the wrong behaviour. Write repros outside the repo, never edit its files, never commit, never push. With a shell, leave out any code finding you did not run. Without one, or for a design or plan, cite the exact file and line and the input that breaks it, and mark it `not run`. Always leave out style, naming, structure and risks that need a future change to matter. Report each finding as `N. [blocker | should-fix | nit] <path>:<line> — <issue>. Proof: <command and output, or the cited lines>. Fix: <change>.` Also check the change for secrets, IPs, host names, customer names, local paths, session ids or private notes: a `D13:` line, `clean` or the findings. End with `Verdict: pass | fix-and-re-review | stop`. No findings is a valid result.

## Verify

5. Check every finding yourself before keeping it, `D13:` findings included. With a shell, rerun its command, or run a repro for the breaking input a seat without a shell gave. Without one, or for a design, read the cited lines and trace the input, and mark it `not tested`. Keep it when the failure is real and breaks the intent. Drop the rest, with the reason. Merge findings that share a root cause, naming every seat that found it. A seat that could run commands → check `git status` afterwards: the repo must be untouched.
6. Seats find different failures, so the verdict keeps every verified finding, not one seat's list. A verified D13 finding is a `blocker`. The verdict:
   - `pass` — no verified `blocker` or `should-fix` survives.
   - `fix-and-re-review` — at least one does, and a fix within the intent can remove it.
   - `stop` — the premise or approach is broken, the only fix is irreversible, or the same blocker survived 2 fix and review cycles.
7. Delete the prompt file and any repro files you wrote. Keep local temp paths and session or conversation ids out of the output and the state files.

## Output

- **Intent:** the restatement.
- **Seats:** each seat's requested model, the model the tool reported (or "not reported by the tool"), and its status (reported, skipped and why).
- **Findings:** numbered, in the brief's format, with the seats that found each and how you verified it. "No verified findings" when none survive.
- **Dropped:** per seat, the count dropped and why.
- **D13:** `clean` or the verified findings.
- **Verdict:** `pass` | `fix-and-re-review` | `stop`.

Run on its own, this playbook ends after the output: no edits, no commits, no kds-mode **Close**. Called from another playbook, return to it. That playbook fixes the findings with a fresh worker, reruns its own checks, then runs this playbook again on the new diff; a `stop` verdict, or no seat reachable, goes to the user.
