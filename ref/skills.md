# Skills in pstack and mattpocock-skills

This is our own list of the 102 skills in the two packs in this folder, with one line on what each of them does. It is not part of either pack. It was written on 2026-12-30 from pstack 0.15.51 and mattpocock-skills 1.3.2.

The full text of a skill is in its `SKILL.md`, under `pstack/skills/<name>/`, `pstack/automations/benny/skills/<name>/` or `mattpocock-skills/skills/<group>/<name>/`.

The last column says where `kds` already uses a skill, or where it could. "Suggested" and "could" mark ideas that are not decided.

## pstack: 63 skills

| Skill | What it does | In `kds` |
| --- | --- | --- |
| `how` | Explains how a part of the code works, and where new code should live | could feed `kds-explain` |
| `why` | Finds the reason the code is the way it is, from commits and pull requests | could feed `kds-explain` |
| `teach` | Runs `how` and `why`, then explains the result in plain words | could feed `kds-explain` |
| `bro` | Says the last message again in plain words, without jargon | could feed `kds-explain` |
| `ketchup` | Sums up what changed in the chat since your last message, and what waits for your decision | |
| `ketchup-video` | Does the same as `ketchup`, as a short video with subtitles | |
| `recall` | Rebuilds what you were working on from old chats, git and tickets | `kds-vault` does something close |
| `in-your-own-words` | Has the agent say back what it thinks your goal is | used in `kds-plan` |
| `sharpen` | Rewrites your prompt to go deeper, not wider | |
| `reframe` | Teaches the words experts use for what you are building, and rewrites your description with them | |
| `architect` | Sketches two shapes for the code before it is written, and picks one | used in `kds-plan` |
| `figure-it-out` | Designs the steps for a large task that no playbook fits | used in `kds-plan` |
| `tdd` | Fixes a bug with a failing test first, when a cheap local test is possible | used in `kds-build` |
| `create-verification-skill` | Writes a guide for one project on how to start the real app, use it and prove that a change works | suggested as `kds-verify` |
| `maintain-verification-skill` | Keeps that guide up to date when the app changes | could be part of `kds-verify` |
| `create-formal-verification-skill` | Proves a property of risky code with a tool such as TLA+ | |
| `maintain-formal-verification-skill` | Keeps that proof up to date when the code changes | |
| `statechart` | Checks a TLA+ model or a Lean 4 proof, and draws it as a diagram | |
| `benchmark-checklist` | Checks whether a measured speed can be trusted | used in `kds-debug` |
| `interrogate` | Has several models try to break a change, and keeps only the findings a run proves | used in `kds-review` |
| `blast-radius` | Finds what a change could break outside the diff | partly used in `kds-review` |
| `no-comments` | Removes comments the code does not need, with a separate agent | |
| `typescript-best-practices` | Gives rules for writing TypeScript | |
| `arena` | Has several agents do the same task, then merges the best parts | partly used in `kds-review` |
| `swarm` | Runs many agents side by side, on parts of the work or on the same task, and returns one report | |
| `show-me-your-work` | Logs each decision of a long run, so that a person can check it later | |
| `correct` | Finds the mistakes agents keep repeating in a repo, and makes them impossible | suggested as `kds-retro` |
| `reflect` | Turns lessons from a chat into edits of existing skills | could be part of `kds-retro` |
| `automate-me` | Writes a skill from your own working habits, by reading old chats and asking you | |
| `no-prose` | Replaces written rules with automatic checks, and cuts text that has no effect when tested | |
| `unslop` | Removes phrases that make a text sound written by AI | |
| `technical-writing` | Gives a standard for technical documents | |
| `poteto-mode` | Is the main mode: it matches a task to one of its 22 playbooks and follows it | 8 playbooks used |
| `poteto-help` | Helps you pick a skill in pstack | |
| `setup-pstack` | Sets which model each role uses | |
| `make-bot-ui` | Builds a web page whose buttons wake a Grok Bot | |
| `triage-issue-reports` | Judges a bug report from Slack, and opens a ticket when it is a clear new bug | |
| `reproduce-and-fix-issues` | Reproduces a bug reported in Slack, and opens a draft pull request once a fix is proven | |
| `setup-benny` | Sets up the two Slack skills above | |

### Principles

Of the 63 skills, 24 hold a single rule. Their names start with `principle-`, which is left out here. `kds-debug` already uses `fix-root-causes` and `attack-the-premise`.

| Principle | What it says |
| --- | --- |
| `prove-it-works` | Check the real thing, not only that it compiles |
| `fix-root-causes` | Fix a fault where it starts |
| `attack-the-premise` | After two failed fixes, test the idea they shared |
| `sequence-verifiable-units` | Split work into small pieces, and check each one before the next |
| `test-behavior-not-implementation` | Test what users of the code can see, not its insides |
| `explain-the-number` | Know what limits a measured number before you trust it |
| `laziness-protocol` | Make the smallest change that solves the problem |
| `subtract-before-you-add` | Remove what is not needed before you add something new |
| `foundational-thinking` | Get the shape of the data right before you write logic |
| `redesign-from-first-principles` | Fit a new requirement in as if it had been there from the start |
| `minimize-reader-load` | Leave the reader few layers and little hidden state to follow |
| `model-the-domain` | Put the rules in a data structure, not in conditions spread over the code |
| `boundary-discipline` | Validate data where it enters the system, and trust it inside |
| `type-system-discipline` | Let the types rule out states that must not exist |
| `make-operations-idempotent` | Make a second run, or a run after a crash, end in the same state |
| `migrate-callers-then-delete-legacy-apis` | Move every caller and delete the old interface in the same round |
| `separate-before-serializing-shared-state` | Give each writer its own file before you reach for a lock |
| `outcome-oriented-execution` | In a planned migration, aim for the end state and accept planned breakage on the way |
| `experience-first` | Choose what is good for the user over what is easy to build |
| `exhaust-the-design-space` | For a new kind of design, build two or three prototypes and compare them |
| `build-the-lever` | Build a script that does or proves the work, instead of working by hand |
| `encode-lessons-in-structure` | When you write the same rule a second time, turn it into an automatic check |
| `guard-the-context-window` | Give large outputs to a subagent, and keep only the summary |
| `never-block-on-the-human` | Go ahead with work that can be undone, and ask only when it cannot |

## mattpocock-skills: 39 skills

| Skill | What it does | In `kds` |
| --- | --- | --- |
| `ask-matt` | Helps you pick a skill in this pack | |
| `grilling` | Questions you in rounds until nothing in the plan is left open | used in `kds-plan` |
| `grill-me` | Starts `grilling` and writes nothing down | |
| `grill-with-docs` | Starts `grilling` and writes the terms and decisions into the repo | |
| `domain-modeling` | Makes the project's terms precise, and records them | used in `kds-plan` |
| `wayfinder` | Plans work too big for one session, one decision at a time | used in `kds-plan` |
| `to-tickets` | Splits a plan into tickets that each deliver something working, with what blocks them | used in `kds-plan` |
| `to-spec` | Turns the conversation into a spec in the issue tracker | |
| `prototype` | Builds throwaway code to answer a question about logic or a screen | |
| `research` | Sends an agent to primary sources, and saves the findings with citations | |
| `implement` | Builds what a spec or a ticket describes | used in `kds-build` |
| `implement-spec` | Builds a whole spec with several agents at once | |
| `tdd` | Writes the test before the code, one behaviour at a time | used in `kds-build` |
| `code-review` | Reviews changes against the repo's standards and against the spec | used in `kds-review` |
| `diagnosing-bugs` | Finds the cause of hard bugs and slow code | used in `kds-debug` |
| `pr` | Writes a pull request, with a summary, evidence and the risk of merging | could feed `kds-pr` |
| `retro` | Looks back over a session, and suggests checks and rules to add | suggested as `kds-retro` |
| `improve-codebase-architecture` | Finds places where the structure of the code could be better, and lets you pick one | suggested as a code health check |
| `codebase-design` | Gives terms and principles for designing modules | could go with the skill above |
| `triage` | Sorts issues and pull requests that other people sent in | |
| `wizard` | Writes a script that walks a person through steps an agent cannot do, such as setting up keys | |
| `setup-matt-pocock-skills` | Sets up the issue tracker, labels and docs that the other skills expect | |
| `handoff` | Writes a summary so that a new chat can take over | `kds-vault` covers this |
| `claude-handoff` | Writes that summary, and starts a background agent that goes on at once | |
| `wait-what` | Has the agent explain its last message again | could feed `kds-explain` |
| `to-questionnaire` | Writes a questionnaire for someone who knows the answer | |
| `teach` | Teaches you a subject over several sessions, with lessons | |
| `writing-for-agents` | Explains how to write documents and skills that agents read | |
| `ea` | Acts as an assistant that gives work to agents, and keeps its memory in a wiki | |
| `loop-me` | Questions you to specify routine work that a system could do for you | |
| `software-factory` | Gives terms for designing a system of agents that turns tickets into code | |
| `perfect-docs` | Gives a standard for the documentation site of a library | |
| `setup-ts-deep-modules` | Stops code from importing the internals of a TypeScript package | |
| `writing-fragments` | Collects raw ideas for an article | |
| `writing-beats` | Builds an article one beat at a time | |
| `writing-shape` | Builds an article one paragraph at a time | |
| `git-guardrails-claude-code` | Blocks dangerous git commands in Claude Code, every push included | |
| `migrate-to-shoehorn` | Moves TypeScript tests to the shoehorn library | |
| `scaffold-exercises` | Creates the folders and files for course exercises | |
