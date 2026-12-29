# Slow code

> Adapted from pstack (MIT, Copyright (c) 2026 Lauren Tan) and mattpocock/skills (MIT, Copyright (c) 2026 Matt Pocock); paths and notices in `NOTICE`.

Read this with `SKILL.md`: its steps hold, but the symptom is a time, so numbers take the place of right and wrong output.

## Measure first

1. Time the user's whole command on their data (a copy, if it writes), set up as they run it: at least 5 runs, after one that does not count. Note the median, the fastest and the slowest, and keep the output to compare.
2. Not slow here → "It does not show" in `SKILL.md`. Ask for their time, the size of their data and the machine.
3. It gets worse with more data → time two or three sizes: that shows what grows.

## Find where the time goes

1. Run a profiler, or time the parts, in a run of its own: it slows the code down. Never pick the slow place by reading: a loop that looks bad may cost nothing.
2. Give the share of the whole. A part that takes 10% of the time can win at most 10%: leave it, and name it in the reply if it grows with the data.
3. The cause is the work that need not be done, not only the function where the time shows: who calls it, how often, with what?

## Make it faster

First line that is enough, then stop: do not do the work · do it once · do it less often · do it later · do it side by side · do it cheaper.

- Keeping a result → say when it can get old. It can change while the program runs → keep it for one run or one request only.
- The output stays the same. Tests do not cover it → add one that passes on the old code too.
- A test may count the work (files opened, queries sent) and fail first. It never checks seconds: that breaks on a busy machine.

## Prove it

1. Time old and new in turns (old from a temp copy), at least 5 runs each, same data, nothing else running that you started.
2. Compare the outputs in full: a fast wrong answer is no gain.
3. The slowest new run is not faster than the fastest old run → no proven gain: take the change out, or measure more runs and say so.

**Reply** adds these two lines in these words, for the whole command, then the slow part with its share, and that the output is the same:

`before: median <time> s (<fastest>-<slowest>, <n> runs)`
`after: median <time> s (<fastest>-<slowest>, <n> runs)`
