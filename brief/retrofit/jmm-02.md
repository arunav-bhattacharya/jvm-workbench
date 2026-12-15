## jmm-02 Happens-before, the rules that matter

**Changed.** Five parts in place of four. The old last section had two concepts (the chain rule, and
the links of `java.util.concurrent`), so it is now "One link carries each write that came before it"
and "java.util.concurrent gives you ready links". The video stays at section index 1, with the same
subject (the same lock or the same volatile field). The opening, the closing and the aside are gone.
The lesson uses one word, "link", for the pair of a release and an acquire; the old text and the video
say "handover". New: "Before you start", one figure for each part (four new ones; the old chain figure
is redrawn with the kit and is now in part 1), a measured guess, a paper box for part 1, and a new demo
`PiggybackDemo` for the order "data first, flag last". The lab has five steps in place of six.

**Lab code.** New: `labs/jmm/src/demo/java/workbench/jmm/l02/PiggybackDemo.java` and
`labs/jmm/src/demo/kotlin/workbench/jmm/l02/PiggybackDemo.kt`. No other lab file changed.

**Measured** (the test Mac: Apple M2 Max, 12 cores, macOS 27.0.1, OpenJDK 25.0.5).

- `LockScopeDemo`, 3 runs: `reader still spinning 3 s later? true`. With `-Pargs=shared`, 3 runs: the
  reader printed `saw balance = 12000` and stopped. `LockScopeDemoKt`: the same, 1 run of each.
- Scratch copy of `LockScopeDemo` with a `volatile` balance and the reader with its own lock, 3 runs:
  the reader saw 12000.
- New evidence for "the JIT removes the lock": the reader with its own lock saw the balance with
  `-XX:-EliminateLocks` (2 runs), with `-XX:-DoEscapeAnalysis` (3 runs), with `-Xint` (1 run) and with
  `-XX:TieredStopAtLevel=1` (1 run). The lesson gives the first and the third.
- `SleepIsNotJoinDemo`, 3 runs: `total = 0`. `SleepIsNotJoinDemoKt`, 1 run: the same. Scratch copies,
  3 runs each: with `worker.join()`, 2,000,000; with `Thread.sleep(5_000)`, 2,000,000.
- The time of the worker (scratch, 10 runs): 259 to 280 ms. The old lesson said "two hundred".
- A write after `start()` (scratch): with a `loadSettings()` of 1 ms, the new thread read `null` in
  1,000 trials of 1,000, in 3 runs. With no delay, it read `null` in 0 to 3 trials of 10,000; the
  lesson gives only the first case.
- `PiggybackDemo` (new), 3 launches of 3 runs: with the data first, the reader got `null` in 0 of
  200,000 trials each time. With the flag first: 8, 17, 31, 440, 27, 0, 226, 1 and 5. `PiggybackDemoKt`,
  9 runs: 0 with the data first; 0 to 388 with the flag first.
- Worked example (scratch copy, 6 runs): the packer read `receivedAt = null` in 0 to 8 orders of
  100,000. The old lesson said "about one log line in a thousand"; that number is gone.
- Lab: the stubs fail 3 tests of 5 (the Gradle run took 12 s); `:jmm:solutionTest --tests
  'workbench.jmm.l02.*'` passes 5 of 5, in two runs.

**From a source, read for this redo.** The rules of happens-before: the JLS, sections 17.3, 17.4.4 and
17.4.5, and "Memory Consistency Properties" in `java.util.concurrent` (the JDK 25 source of the
package documentation). The 207,479 samples of about 4.1 billion in "Go deeper": the comment of the
jcstress sample `AdvancedJMM_01_SynchronizedBarriers`.

**Not tested.** The interrupt rule of the old lesson is out of the lesson. The machine code of the
reader with its own lock (no disassembler); the flags above are the evidence. The claim that a loop on
a flag "does not react to an interrupt" is a property of the code as written, not a measured result.
The minutes (60) are an estimate: 1,314 words of parts at 130 a minute, 19 minutes of boxes, 15 for
the lab, 6 questions, a 5-minute drill and a 5-minute video.

**Video lines that are now wrong or different** (`videos/jmm02_volatile_edge.py`,
`videos/captions/Jmm02VolatileEdge.vtt`, section index 1). No spoken line gives a number or a result
that the new lesson contradicts: 12,000, "three seconds later, it's still spinning" and "it sees
12,000 at once" agree with the runs. Two things differ:

- "In the last lesson, main set a stop flag": a reference to the order of the lessons, which the rules
  of format 2 do not permit in spoken text.
- The word "handover" (many lines) and the count "41 entries": the lesson says "link" and has no
  entry count.

### Figures, second pass

- Part 5 (index 4). Was: table of cards. Now: a table in the text, no figure. Reason: four pairs with a release side and an acquire side are four rows with two properties.
- Part 2 (index 1), round 2. Was: cards with words in rows and columns. Now: compare (question 3). Reason: a path goes through one lock, and no path goes through two locks; a grid of words is not a figure.
