---
name: kds-sharpen
description: Rewrites a request into a deeper prompt of the same scope, ready to copy, and does none of the work. Use on kds-sharpen.
argument-hint: "<the request to sharpen>"
allowed-tools: Read
disable-model-invocation: true
---

# kds-sharpen

> Adapted from pstack (MIT, Copyright (c) 2026 Lauren Tan); paths and notices in `NOTICE`.

Make the request deeper, not bigger: the same result, reached the way a top professional would. The reply is all you make: edit no file, and do not start the work, even when the answer looks close. Answer in the user's language.

No request → ask for it.

## 1. Look

In a repo → read its instructions, its docs and the code and data the request touches, with commands that write nothing. Open a file before you name it. Look only far enough to write the prompt: the finding is for whoever runs it.

## 2. Is a new prompt needed?

First line that fits → reply with only that, in two or three sentences, and stop: no four questions, no code block, no finding.

- **It is a bug**: a program does one thing and should do another, or got slow → a prompt cannot know the cause. Say to run `kds-debug` with the request as it is. Name a fact it lacks (the command, what came out, what should).
- **It is already clear**: one result, what to change and how to see it is right are all in it, and the four answers below would add only what any careful worker does (keep the tests passing, touch nothing else) → say it is clear enough to send as it is, and give `kds-build`, or a new chat for a question.

A broad wish such as "faster and nicer", or a "why" about results or people, is neither: go on.

## 3. Answer four questions

Show the answers, one or two sentences each, about this request and not in general:

1. What would a top professional do here that the user did not ask for? Only what makes this same result right, such as doubting a claim it rests on.
2. What is the rawest material to start from, instead of a summary someone already made?
3. Which methods and tools, by name?
4. What, other than the user or an AI, would show the result is right? A record made by someone else, a measurement, the old output on real input.

Then name what you did not check: a file only partly read, a number not run, a source you cannot reach.

## 4. Write the prompt

One code block, in the language the request is written in, that works in a new chat which has not seen this one. It asks for what the user asked, and builds in the four answers:

- Real paths and commands, each with what it holds. Something you did not check goes in as a thing to check, not as a fact.
- The claim in the request is tested first, if the result rests on it. It may be wrong, and saying so is a good result.
- A choice a run can settle (which way is faster, which one fits the data) → try the candidates in a temp folder, compare them on the raw material, and recommend one from what was seen. Do not pick it here.
- A choice of taste or product (look, order, wording, what to leave out) → show the user two or three options on real data and wait for their pick. Do not pick it here either, not even as a default.
- The outside check from question 4, and what passing looks like.
- No new feature, file, report section or advice the user did not ask for.
- Its size fits the request: a step stays only if the result asked for would be wrong or weaker without it. A study before it, or a trial after it that the user would have to run, goes outside the block: one email needs the facts it uses, not a customer analysis or a control group.

## 5. After the block

- **Outside the request**: what would make it bigger, one line each, for the user to add or not. None → leave this out.
- Last line: the skill to give the prompt to. `kds-plan` for several results or open decisions, `kds-build` for one clear change and `kds-review` for work to check. None fits, such as a question to answer → say to send it in a new chat as it is.
