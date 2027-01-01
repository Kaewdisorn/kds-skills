---
name: kds-sharpen
description: Rewrites a request into a deeper prompt of the same scope, ready to copy, and does none of the work. Use on kds-sharpen.
argument-hint: "<the request to sharpen>"
allowed-tools: Read
disable-model-invocation: true
---

# kds-sharpen

> Adapted from pstack (MIT); copyright, paths and notices in `NOTICE`.

Make the request deeper, not bigger: the same result, reached the way a top professional would. Edit no file, and do not start the work, even when the answer looks close. Answer in the user's language.

No request → ask for it. `kds-parallel` will run it → read [parallel.md](parallel.md) too.

## 1. Look

In a repo → read its instructions, docs, and the code and data the request touches, with commands that write nothing. Open a file before you name it. Look only far enough to write the prompt: the finding is for whoever runs it.

## 2. Is a new prompt needed?

First line that fits → reply with only that, in two or three sentences, and stop: no four questions, no code block, no finding.

- **It is a bug**: a program does one thing and should do another, or got slow → a prompt cannot know the cause. Say to run `kds-debug` with the request as it is. Name a fact it lacks (the command, what came out, what should).
- **It is already clear**: one result, what to change and how to see it is right are all in it, and the answers below would add only what any careful worker does (keep the tests passing) → say it is clear enough to send as it is, and give `kds-build`, or a new chat for a question.

A broad wish such as "faster and nicer", or a "why" about results or people, is neither: go on.

## 3. Answer four questions

Show one or two sentences each, about this request:

1. What would a top professional do here that the user did not ask for? Only what makes this same result right, such as doubting a claim it rests on.
2. What is the rawest material to start from, instead of a summary someone already made?
3. Which methods and tools, by name?
4. What, other than the user or an AI, would show the result is right? Someone else's record, a measurement, the old output.

Then name what you did not check: a file partly read, a number not run.

## 4. Write the prompt

One code block, in the language of the request and the user's own voice ("me"), that works in a new chat. It asks for what the user asked, and builds in the four answers:

- Real paths and commands, each with what it holds. Something you did not check goes in as a thing to check, not as a fact.
- The claim in the request is tested first, if the result rests on it. Finding it wrong is a good result.
- A choice a run can settle (which way is faster) → try the candidates in a temp folder, with the unchanged version run the same way beside them, and recommend one from what was seen. Do not pick it here.
- A choice of taste or product (look, order, wording) → show me two or three options on real data and wait for my pick. Do not pick it here, not even as a default.
- The outside check from question 4, and what passing looks like.
- No feature, file, report section or advice the user did not ask for. A study before the result or a trial after it goes outside the block: one email needs the facts it uses, not a customer analysis.

**Size.** The user's words set it: "have a look" is one short sitting and at most five short steps. Much to read → the few parts where being wrong costs most, not all. The steps use only reading and free runs of a few minutes, and end with an answer to the request. What costs money or tokens, or takes longer, is never a step: the block ends by having the agent offer, after its answer, the one run most likely to change it, with a ceiling ("at most 6 runs"), and wait for my OK.

## 5. After the block

- **Outside the request**: what would make it bigger, one line each. None → leave out.
- Last line: the skill to give the prompt to. `kds-plan` for several results or open decisions, `kds-build` for one clear change and `kds-review` for work to check. A question, or none fits → a new chat, as it is.
