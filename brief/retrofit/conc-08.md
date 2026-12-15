## conc-08 Atomics and compare-and-set

**Changed.** Seven parts in place of five. The old first section is "An atomic variable makes one
update one step", now with a measure. The old section on compare-and-set is two parts: "Compare-and-set
writes only if the value did not change" (the largest payment, with the loop) and "A failed
compare-and-set costs one more try, not a wait" (`CasRetries`, lock-free). New part: "Two atomic calls
are two steps" (the withdrawal of 80 from 100, which the video shows and the old lesson had only in the
worked example). The worked example is new: one text message for each withdrawal (`getAndUpdate`, the
message after the call). The opening, the closing and the aside (`lock xadd`) are gone. New: "Before you
start", seven figures (the old lesson had one, drawn by hand), three demos, `analogy`,
`in_your_world`, `mistake`. The video stays at section index 1, and that part keeps its subject (the
largest payment, 500 / 900 / 700, the write with a check, the loop).

**Validator.** `validate.py`: OK, 0 errors. `figshot.cjs`: 7 figures, 0 problems; light and dark PNG
files looked at. One helper in the generator: `lanes` (two threads in time, cards in the order of time).

**Lab and demo code.**

- New demo `OneStep` (Java and Kotlin): eight threads add 1,000,000 deposits each to a `volatile long`
  with `+=`, a `synchronized` method and an `AtomicLong`. `main` reads the thread states each
  millisecond and counts the looks with a `BLOCKED` thread.
- New demo `MaxRace` (Java and Kotlin): 200,000 rounds; the maximum is 500, one thread reports 900
  and one reports 700; first a `volatile` field, then a compare-and-set loop.
- New demo `OverdrawDemo` (Java and Kotlin): 200,000 rounds; the balance is 100 and two threads
  withdraw 80; first `get()` and `addAndGet()`, then the check in a compare-and-set loop.
- `AdderVsAtomic` (Java and Kotlin): new argument for the number of threads (`-Pargs=1`), and a first
  line `threads: N`. The old box told the learner to edit the code.
- `CasRetries`, `UpdateTwice`, `AbaDemo`, `MaxTracker`, `TreiberStack` (stub and solution),
  `AtomicsTest`: not changed.
- Lab: the stub fails 4 of 5 (the test of `MaxTracker` on one thread passes; the test on eight threads
  reported 191,120 lost updates); `solutionTest` passes 5 of 5 in two runs with `--rerun-tasks`.

**Measured** (test Mac, JDK 25.0.5).

- `OneStep`, 3 runs: `volatile` kept 1,060,855, 1,417,883 and 969,468 of 8,000,000 (362 to 399 ms,
  0 looks with a `BLOCKED` thread); `synchronized` kept all (189, 126, 725 ms; `BLOCKED` in 127 of
  128, 71 of 77, 476 of 478 looks); `AtomicLong` kept all (344, 293, 369 ms; 0 looks). Kotlin:
  1,131,494; 836 ms and 560 of 561; 386 ms and 0.
- `MaxRace`, 3 runs: `volatile` field ended with 700 in 52,246, 72,631 and 113,759 of 200,000
  rounds; the loop in 0. Kotlin: 18,258 and 0.
- `CasRetries`, 3 runs: 1 thread 0 failures; 2 threads 520,783 to 1,011,868; 4 threads 2,271,726 to
  2,819,307; 8 threads 15,732,593 to 17,266,932 (1.97 to 2.16 for each increment); the counter exact
  each time. Kotlin: 16,099,125 for 8 threads. The old lesson gave 2,805,059 (0.35) and said that the
  rate stays below one; that sentence is gone.
- `UpdateTwice`, 6 runs: 1,772,314 to 2,159,690 calls for 1,000,000 updates. Kotlin: 2,130,734. The
  old lesson gave 1,294,839 to 1,991,780.
- `OverdrawDemo`, 3 runs: 96,071, 88,806 and 142,377 of 200,000 rounds ended at -60; with the CAS loop
  0. Kotlin: 124,222 and 0.
- `AdderVsAtomic`, 3 runs of 3 rounds, 8 threads: `AtomicLong` 344 to 511 ms, `LongAdder` 11 to 39 ms,
  16,000,000 each. 1 thread: 4 to 6 ms and 10 to 13 ms. Kotlin: 367 to 513 ms and 15 to 43 ms; 4 to 7
  and 10 to 12 ms. The old lesson gave 482 to 669 ms and 53 to 92 ms ("7 to 11 times").
- `AbaDemo`, Java and Kotlin: `compareAndSet(A, B) = true`, stack `B -> C`; with the stamp `false`,
  stamp 3.
- Scratch `Scratch8.java`, 3 runs: `5 7 7`; two `AtomicLong` balances with 200,000 transfers: a
  checker saw a wrong total in 8.5, 10.5 and 9.4 million of 9.5, 11.9 and 12.1 million reads; one
  `AtomicReference<Balances>`: 0 of 15.1, 12.2 and 14.8 million. CAS on an `AtomicReference<String>`
  with an equal but different `String`: `false`. `AtomicReference<Integer>`: `compareAndSet(1000,
  1001)` false, `(100, 101)` true. `VarHandle` CAS on a field: true, then false. `tryTake` with 5
  tokens and 8 threads: 5 times `true`. `getAndUpdate` withdrawal of 80 from 100 on 8 threads: 1 ok,
  balance 20.
- Scratch `Worked8.java`, 3 runs: the message in the function of `updateAndGet` sent 1,421,929,
  1,510,455 and 1,537,516 messages for 500,000 withdrawals; the message after `getAndUpdate`: 500,000.
- Kotlin snippets (scratch, Kotlin 2.4.21): compile and run. The class with
  `kotlin.concurrent.atomics` does not compile without `@OptIn(ExperimentalAtomicApi::class)`.
- Sources read: package summary of `java.util.concurrent.atomic` ("lock-free thread-safe programming
  on single variables"), `AtomicLong.updateAndGet` ("may be re-applied"), `LongAdder` (one or more
  variables, `sum()` is not an atomic snapshot), `AtomicStampedReference`, `Integer.valueOf` (cache
  of -128 to 127), Kotlin `kotlin.concurrent.atomics` (experimental).

**Removed (not measured).** The instruction names `lock xadd` and `lock cmpxchg` and the text on cache
lines (the test Mac has an ARM processor); "a core tends to finish a run of increments"; the question
on a thread that the operating system stops for 50 ms; the `UPDATE ... WHERE balance >= ?` advice;
`weakCompareAndSet`, lock-free against wait-free, `AtomicLongFieldUpdater`; the name and the year of
the Treiber stack; "Kotlin 2.1 added".

**Video lines now wrong** (`Conc08CasLoop.vtt`): "With eight, about 2.8 million failures" and "2.8
million noes" (now 15.7 to 17.3 million); "the function ran 1,294,839 times" and "nearly 300,000
extra texts" (now 1,772,314 to 2,159,690 calls).

**Not tested.** The cause of the slow `AtomicLong` under contention, and why the lock was faster in
two of three runs. `LongAdder.sum()` during updates (the lesson gives the sentence of the
documentation). ABA with real threads (the demo plays the steps on one thread). The lab was not done
by a learner; 70 minutes is an estimate (1,920 words in the parts, seven boxes of 3 to 4 minutes, lab
15, drill 4, six questions, video 6).

**Parts and figures.**

1. An atomic variable makes one update one step. "The volatile field kept 1,060,855 of 8,000,000
   deposits, and the AtomicLong kept all of them"
2. Compare-and-set writes only if the value did not change. "The second compare-and-set expects 500,
   finds 900, and writes nothing"
3. A failed compare-and-set costs one more try, not a wait. "Eight threads failed 17,266,932 times
   for 8,000,000 increments, and one thread failed 0 times"
4. A function in updateAndGet can run again. "The function ran 1,772,314 times for 1,000,000 updates"
5. Two atomic calls are two steps. "The two threads read 100 before the first withdrawal, and the
   balance ends at -60"
6. Count with a LongAdder, decide with an AtomicLong. "Eight threads counted 16,000,000 deposits in
   383 ms on an AtomicLong, and in 33 ms on a LongAdder"
7. AtomicReference swaps a full object, and ABA is its trap. "The top is A again, so the
   compare-and-set returns true and puts B on the stack"

## Figures, second pass

- Part 4, A function in updateAndGet can run again: chart to flow. One update goes through five stages, and the second call comes after the failed try.
- Part 6, LongAdder: chart to compare. One variable and separate variables are a difference of shape.
