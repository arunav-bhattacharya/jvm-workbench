## perf-08 Reading thread dumps: stuck, blocked and hot threads

**Changed.** Seven parts in place of four. The lesson has no video. The old part 3 is now the owner of a lock (part 3), the repair (part 4)
and the deadlock (part 5): the last two had no demo before. The old part 4 is now three dumps (part 6) and virtual threads (part 7). A
new demo takes the dumps, so each command of the text works as it is written, with no process number to copy. New: "Before you start"
(conc-02, perf-06), the analogy, the mistake. The minutes: 68.

**Figures.** No isometric scene: question 6 is not the first "yes" for a part.

| Part | Claim | Kind | Reason |
|---|---|---|---|
| 1 | The last of the four lines says what the thread waits for | anatomy | one thread of a dump and its parts (question 2) |
| 2 | Both threads are `RUNNABLE`, and only one of them works | chart, bars | two amounts of processor time (question 1) |
| 3 | The reports wait for `catalog-refresh`, and it waits for the store | flow | one chain from the sign to the cause (question 5) |
| 4 | With the slow call outside of the lock, the reports go on | compare, two panels | two versions of one refresh (question 3) |
| 5 | The way from `merge-A` comes back to `merge-A`, so nobody can go on | flow, a circle | one chain that comes back (question 5) |
| 6 | none | `no_figure` | three questions with yes or no are a table |
| 7 | none | `no_figure` | two groups with a count are two lines |

**Lab code** (`labs/performance/src/demo/.../l08/`; no stub, solution or test changed). New, each in Java and in Kotlin:

- `TakeDumps`: starts the frozen service, takes three dumps and one dump with virtual threads, and stops the service.
- `DeadlockDemo`: two threads, two locks, and the last part of the dump.
- `RefreshDemo`: the reports during one slow refresh, with the store call inside and outside of the lock.
- Solutions: 11 of 11 pass. Stubs: 10 of 11 fail, as lab step 2 says.

**Measured** (Apple M2 Max, 12 cores, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21; other work ran on the Mac, load 34 to 64).

- `TakeDumps`, two runs for each language: the same states, owners and groups. `index-rebuild` 4,719 ms in 5,390 ms, `catalog-refresh` 0.
- `-Xlog:safepoint`, five dumps: 5.5 to 18.7 ms for 38 threads on JDK 25.0.5; 0.7 to 8.8 ms on JDK 21.0.13.
- `kill -3` on JDK 21 and 25: a dump in the output of the program, and it goes on.
- A dump without `-l`: the address of the `ReentrantLock` is there one time only.
- `Thread.dump_to_file` on JDK 21 (no state, no lock line) and 25; the JSON file of JDK 25 has the owner.
- `RefreshDemo`, four runs: 0, and 231 to 244. `DeadlockDemo`, also with the repair of the "try" steps. `HotThreadsJava`: 439 to 512 ms of 500.

**From a source, and not from a run.** `top -H` (Linux). The hexadecimal `nid` of JDK 17 (the change JDK-8268425). "Some or all virtual
threads" (`HotSpotDiagnosticMXBean`). `setSoTimeout` (API of `Socket`). `ThreadMXBean` does not support virtual threads (its API).

**Facts that changed.** The pause for a dump: 36 to 74 ms is now 5 to 19 ms. The hot thread had 88% of a processor, and not 39%.

**Removed.** `jhsdb jstack`, `Thread.print -e`, the thread containers of the JSON file and `jq`: no run in this lesson. The output of
`top -H` from the old Linux computer.

**Not tested.** Linux, JDK 17. The minutes are an estimate. The page was not built.

**Video.** None.
