# Keep your own context small

Read this with `SKILL.md` before you read anything long. Every call reads your whole context again, and most of a manager's context is what it read and ran itself, much of it before the first report. What workers send back is about 1%.

## Long reading

More than a few files, a long document, logs or a whole module → give it to a reader: a subagent of your own, also in Orca, on the model of the role reading, or its usual one when your tool cannot start that. Readers may run side by side. They change no code and do not count as workers.

- Give the questions to answer, not "summarise this", and the paths.
- The reader writes its notes in your work folder: each answer with file and line, and what it looked for and did not find. It sends back only the path and a few lines.
- Read the notes, then open the lines yourself where being wrong costs most, and every line that a spec or a question to the user rests on.
- You read yourself: the repo's rules, the project's notes and plan (the sections the prompt names, not the whole file), and each worker's diff.
- What a vendor must never see holds for its readers too.

## Your own output

- A command that prints much → send it to a file in your work folder, and print the last lines or a count.
- One script runs all checks of a state, and prints a summary and only what failed.
- A file you have read and nobody changed is not read again: look in your notes.
- Checks in a browser → a worker does them on a local build, and reports what it saw with the path of each picture. A real server stays yours.

## `/compact`

Only the user can run it. Give the line each time you end your turn to wait: after the workers have started, and after every job you have checked. The user is away → give it all the same, they may look in before the next report. Never in the middle of a check, and do not stop the round for it.

Bring `round.md` up to date first: jobs, branches, commits, what is checked, what was decided, open questions, paths of specs, cases and notes, the next step. Then give the line to paste, such as `/compact next: join the branches and review. First read <work folder>/round.md`.
