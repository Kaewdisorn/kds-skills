# A prompt for `kds-parallel`

Read this with `SKILL.md` when the user says that `kds-parallel` will run the prompt. Do its steps 1 and 3, skip step 2, and use this in place of step 4 and of the last line of step 5.

Whoever gets the prompt has that skill, and it holds how to manage: branches and worktrees, specs, own checks, rounds of fixes, joining, how the review is done, the report, and asking before a merge or a push. The prompt holds only what is special to this round. Say nothing of the rest, not even as a reminder: a second wording makes it longer, and may say something else.

## Look for two more things

- **Each rule the user gives** for the work, such as what another vendor must never see or a server to leave alone: is it written in the project's notes (`AGENTS.md`, its docs)? Written → leave it out, and name that file under **Read first**. Not written → it goes in, and you say so after the block.
- **Each point that is open** and that only the user or someone they name can settle, in the plan or found by you.

## The block

In the language of the request. Leave out a part that is empty:

1. First line: this tool's command for the skill, with the jobs in a few words, such as `/kds:kds-parallel three jobs in docs/plan.md, from commit 1a2b3c4 on main`. The skill starts only when the prompt begins with it.
2. **Read first**: the project's notes, the plan, and other code or data the jobs need, by their full path when outside the repo. Name the section or lines that matter, not the whole file, and say what may only be read. The manager is a new chat: it knows nothing you have read.
3. **Jobs**, numbered. Each has its result, the check that shows it, and what step 3 found for this job only. A plan has the job → name the file and the step, and add only what it lacks. A job that needs another one says so.
4. **Models**: one for each job and one for the review, with the effort, by their real names.
   - The user named them → as they said.
   - Not named, and explaining the job costs more than doing it → write that the manager does it itself. A job with a model always goes to a worker.
   - Else → propose by the work: cheap for long reading, normal for plain code, expensive for tangled work, another vendor's for the review. Use names found in the request, the notes or the tool's own list. None found → leave it out: the manager asks.
5. **Decided**: what the user or the plan has settled, and the rules that are not in the notes. Your own choices are not decisions.
6. **Ask me first**: each open point, with what it changes and your advice, and which job waits on it. Do not settle it here.

Short comes from leaving out how to manage, never from dropping what is known about a job: a trap, a limit, a number, a case to try. What the plan already says is named, not copied. Much that the plan lacks → keep it here, and say after the block that it could move there.

## After the block

- **Not in the project's notes**: each such rule, with the file it should go in, so that the next prompt can leave it out. Do not write it there yourself.
- **My proposals**: the models you picked, if any.
- Last line: paste the block as it is into a new chat, which starts `kds-parallel`.
