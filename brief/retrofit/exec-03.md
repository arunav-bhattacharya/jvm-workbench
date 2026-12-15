## exec-03 Sizing a pool: CPU-bound, IO-bound and Little's law

**Changed.** Six parts in place of four. The old third section had two concepts (the law, and the
test of the law on a pool), and the old fourth had two (the smallest limit, and the bulkhead). Each is
now one part. The opening, the closing and the aside are gone. New: "Before you start", one figure
for each part (six new ones; the old flow figure is drawn again with the kit), a box for each part,
and `analogy`, `in_your_world` and `mistake` as fields. The parts on work that waits and on the
bulkhead now have a measured demo; before, they had only a story. The compare block shows the
payment task of `BulkheadDemo` in Java and Kotlin (the two ran); the old coroutine version did not
run in this repo and is gone. The video stays at section index 2, with the same subject (Little's
law). The generator is `brief/gen/exec-03.py`.

**Lab code** (`labs/executors/src/demo/.../l03/`, Java and Kotlin for each).

- `CpuBoundDemo`: 96 tasks in place of 32, and pool sizes from the cores (1, 2, 4, cores, 2 x cores,
  4 x cores) in place of 1, 2, 4, 8, 16. On 12 cores the old sizes did not show where the gain stops.
- `LittlesLawDemo`: it now measures the time that a request holds a thread, and predicts from that
  time and not from the 50 ms of the code. New output columns.
- `IoBoundDemo` (new): tasks that compute for about 20 ms and wait 180 ms, on 1, 5, 10 and 20 threads
  for each core; prints tasks in a second, cores busy and the time of the compute part.
- `BulkheadDemo` (new): history pages and slow payments on one pool of 8 threads, with no limit and
  with a `Semaphore` of 4 permits.
- The stubs, the solution and `SizingTest` did not change.

**Measured** (the test Mac, three runs each if not said).

- `CpuBoundDemo`, 12 cores (8 fast, 4 slow, from `sysctl hw.perflevel*.physicalcpu`): 1 thread 631 to
  636 ms, 2 threads 310 to 316, 4 threads 158 to 159, 12 threads 70 to 79, 24 threads 68 to 72,
  48 threads 77 to 89. The old demo (32 tasks) gave 209, 104, 52, 28 and 22 to 26 ms for 1, 2, 4, 8
  and 16 threads. The old lesson had 359, 171, 92, 96, 98 ms on 4 cores.
- `IoBoundDemo`: 12 threads 55 to 57 tasks in a second, 1.2 to 1.5 cores busy; 60 threads 261 to 268,
  5.6 to 6.0 cores, compute part 23 to 25 ms; 120 threads 415 to 423, 9.2 to 9.4 cores, compute part
  69 to 74 ms; 240 threads 453 to 465, 10.1 to 10.5 cores, compute part 268 to 277 ms. One run took
  14 seconds.
- `LittlesLawDemo`: 87 to 88, 174, 339 to 345 and 664 to 676 requests in a second for 5, 10, 20 and
  40 threads; time on a thread 56 to 57 ms (the code sleeps 50 ms). The old lesson had 96, 181, 389,
  689 against a prediction of 100, 200, 400, 800.
- `LittlesLawDemo db`: 86 to 88, 171 to 174, 172 to 175, 174 to 175; time on a thread 110 to 112 ms
  for 20 threads and 207 to 210 ms for 40 threads. The old lesson had "about 200".
- `BulkheadDemo`: no limit: 18 of 100 history pages under 50 ms, slowest 1,297 to 1,322 ms, 40 paid.
  4 permits: 100 of 100, slowest 16 to 22 ms, 12 paid, 28 refused. Scratch copies: 8 permits gave the
  same as no limit; 7 permits gave 100 of 100, 21 paid, 19 refused.
- `java -XX:ActiveProcessorCount=2`: `availableProcessors() = 2` (one run).
- Lab: the stubs fail 9 tests of 9; `:executors:solutionTest` passes 9 of 9 for `l03`, two runs.
- The Kotlin twins, one run each, gave numbers in the same ranges.
- **A hint of the old lab that the arithmetic did not confirm.** The old hint said that
  `ioBound(3, 0.5, 10 ms, 30 ms)` gives 2.0000000000000004. In IEEE double arithmetic, in the order of
  the solution, the result is 2.0. The new hint says only what the solution does (it subtracts `1e-9`).
- Read, not run: JEP 444 (Little's law), the `java` command page of JDK 25 (`ActiveProcessorCount`,
  container support on Linux), HikariCP wiki (the formula) and README (`maximumPoolSize` default 10),
  Spring Boot properties (`server.tomcat.threads.max` default 200), Wikipedia (M/M/1 response time).

**Video lines now wrong or no longer in the lesson** (`videos/captions/Exec03Sizing.vtt`, cue numbers).

- 17 to 24: "32 checksums ... on 4 cores", "359 ... 171 ... 92 ... 96 ... 98". The demo has 96 tasks,
  and the lesson gives 631, 316, 159, 78, 68, 77 ms for 1, 2, 4, 12, 24, 48 threads on 12 cores.
- 63: "That's last lesson's rail with no end". The lesson names no lesson by its place.
- 66 to 69: "The law predicts 100, 200, 400 and 800", "Measured: 96, 181, 389 and 689", "within about
  10 percent". The demo now predicts from the measured time; the lesson gives 87, 174, 339, 664.
- 73: "the rows go flat at about 200 a second". The lesson gives 171 to 175.
- 40: "8 cores at 80 percent ... 64 threads". Not wrong (a lab test has it); the text no longer has it.

**Not tested.** The CPU limit of a Linux container. The formula of *Java Concurrency in Practice*
comes from the book; the book was not open in this task. The worked example and the drill are
calculations. The cause that the lesson gives for the 4 to 7 percent gap at 40 threads is marked as
probable. The minutes (65) are an estimate: 15 to read, 20 for the boxes, 15 for the lab, 6 for the
questions, 4 for the drill, 6 for the video.

### Figures, second pass

- Part 6 (index 5). Was: chart. Now: compare (question 3). Reason: the wall is the idea: which work holds the 8 threads.
