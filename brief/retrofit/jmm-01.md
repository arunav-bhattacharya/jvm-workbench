## jmm-01 Why your loop never stops: caches and reordering

**Changed.** Six parts in place of four. The old first section had two concepts (the hang, and the
proof that the JIT is the cause), so it is now "A plain stop flag never reaches the loop" and "The JIT
compiler reads the flag one time". The old third section had two concepts, so it is now "Where the
old value lives: caches, store buffers and registers" (index 2, the video stays there) and "Two threads
each read 0: the store buffer test". The opening, the closing and the aside are gone. New: "Before you
start", one figure for each part (six new ones; the old cores figure is redrawn with the kit), a box
that finds the compiler (`-Xint`, then `-XX:TieredStopAtLevel=1`), a box that names the place of the
old value, and a new demo `WriteOrderDemo` (Java and Kotlin) for the order of two writes. The lab has
five steps as before; the step "make only `rates` volatile first" is now a hint with a measured result.

**Lab code.** New: `labs/jmm/src/demo/java/workbench/jmm/l01/WriteOrderDemo.java` and
`labs/jmm/src/demo/kotlin/workbench/jmm/l01/WriteOrderDemo.kt` (copies of `ReorderDemo` with thread A
`x = 1; y = 1` and thread B `r1 = y; r2 = x`). No other lab file changed.

**Measured** (the test Mac: Apple M2 Max, 12 cores, macOS 27.0.1, OpenJDK 25.0.5).

- `StopFlagDemo`, 3 launches: `worker still running 3 s later? true` each time. `StopFlagDemoKt`, 1
  launch: the same.
- `java -Xint StopFlagDemo.java`, 3 runs: the worker stopped after 228,704,684 to 246,217,186 passes.
  The old lesson gave 113,153,939 from another computer; that number is gone.
- `java -XX:TieredStopAtLevel=1 StopFlagDemo.java` (C1 only), 3 runs: the worker stopped after
  2,456,814,765 to 2,698,529,330 passes. New fact: the loop hangs only with C2.
- Scratch copies of `StopFlagDemo`, 3 runs each. `volatile`: stopped, 3,004,844,682 to 3,135,867,307
  passes (the old aside said about 2.1 billion). `Thread.yield()` in the loop: stopped, 7,984,556 to
  8,142,192 passes (the old lesson said 3,603,541). `Thread.sleep(1)`: stopped, 671 to 677 passes.
  `Thread.onSpinWait()`: stopped, 3,109,929,231 to 3,143,705,054 passes.
- `javap -c -p` on `StopFlagDemo.class`: the loop body has `getstatic stop`, `ifne`, and `goto` back to
  the `getstatic`. `javap -p` on `StopFlagDemoKt`: `private static boolean stop`.
- `ReorderDemo`, 3 launches of 3 runs: both threads read 0 in 9,837 to 108,576 of 524,288 trials with
  plain fields, and in 0 with volatile fields. The old lesson gave 171,281 to 240,989 from a 4-core
  x86 computer. `ReorderDemoKt`, 9 runs: 8,129 to 184,170, and 0 with `@Volatile`.
- `java -Xint ReorderDemo.java`, 12 runs: the plain count was 0 each time. **The old lesson said
  44,000 to 110,000 and used it as the proof that the store buffer is the cause. That did not occur
  here.** The lesson now says that the test does not tell which layer swapped the lines. With C1 only,
  9 runs gave 6,617 to 29,461.
- `WriteOrderDemo` (new), 3 launches of 3 runs: thread B read the new `y` with the old `x` in 57 to 819
  of 524,288 trials with plain fields, and in 0 with volatile fields. `WriteOrderDemoKt`, 9 runs: 295
  to 986. With `-Xint`: 0 in 3 runs. This is a result of an ARM processor or of the JIT; the lesson
  does not say which.
- Scratch test of the delay: with a `volatile` flag, the worker left the loop 709 to 29,375 ns after
  the write of `main`, in 3 launches of 5 runs.
- Worked example, a scratch copy of `BackupPrinter` with plain flags, 3 runs: 0 receipts in the second
  after `takeOver()`, and still in the loop 3 s after `stop()`.
- Lab: the stubs fail 2 tests of 3 ("still spinning", "still waiting"; the Gradle run took 15 s);
  `:jmm:solutionTest --tests 'workbench.jmm.l01.*'` passes 3 of 3, in two runs. A scratch copy of
  `FxRateBoard` with only `rates` volatile: the reader still waited after 3 s in 3 rounds of 3.

**From a source, not measured.** Hoisting by the compiler and the "stuck" result: the comment of the
jcstress sample `BasicJMM_04_Progress` (read for this redo), and the JLS, section 17.3 (read for this
redo). x86 keeps the order of its writes, and ARM gave 0.68%: the comment of `BasicJMM_06_Causality`
(read). Cache coherence and store buffers: the MESI article of Wikipedia (linked, not read again).

**Not tested.** The machine code of C2 (no disassembler on the test Mac): hoisting is the explanation
of the sources, and the lesson says that the evidence is the three runs. The cause of the stop with a
call in the loop is given as probable. An x86 computer. The minutes (65) are an estimate: 1,777 words
of parts at 130 a minute, 21 minutes of boxes, 15 for the lab, 6 questions, a 4-minute drill and a
6-minute video.

**Video lines that are now wrong** (`videos/jmm01_stop_loop.py`, `videos/captions/Jmm01StopLoop.vtt`,
section index 2). The lesson no longer gives these numbers or facts:

- "It stopped at once, after about 113 million laps." The test Mac gave 229 to 246 million.
- "Run one: 240,989. Run two: 225,261. Run three: 171,281." The test Mac gave 108,576, 9,837 and 15,649.
- "With the JIT off, it still happens: 44,000 to 110,000 times. So this one really is the hardware."
  On the test Mac, the count with `-Xint` was 0 in 12 runs, so the conclusion has no support here.
- "On x86 chips, Java empties the tray after each volatile write." The lesson does not give this
  mechanism; it says only that the JMM forbids the result for volatile fields.
- "Processors do this in hardware, in nanoseconds", "the tray always empties within nanoseconds",
  "agrees in nanoseconds", "delivers in nanoseconds". The lesson gives no time for the hardware. Its
  only measured time is 709 to 29,375 ns from the write to the end of a loop on a volatile flag.
- "After many thousands of laps, it compiled the loop." The lesson gives no count of passes before the
  compile.
- The on-screen text "worker saw stop after 113,153,939 spins" and the row "plain fields, JIT off
  (-Xint): 44,000 to 110,000".

Still correct: the office picture (whiteboard, photocopy, outbox, notepad), the answer "notepad", the
x86 and ARM warning, and the `volatile` fix.

### Figures, second pass

- Part 5 (index 4). Was: table of cards. Now: a table in the text, no figure. Reason: four loop bodies with the same two properties are four rows, and the text had a list with the same numbers.
- Part 2 (index 1), round 2. Was: cards with words in rows and columns. Now: compare (question 3). Reason: the read is in the loop or before it. The passes of the three runs are in the text and in the box; a grid of words is not a figure.
