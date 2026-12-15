## jmm-06 VarHandles and memory ordering modes

**Changed.** Six parts in place of four. The video stays at section index 1, with the same subject (the
four access modes as a ladder, and release with acquire as a weaker mode than volatile). The old part 2
had two concepts, so it is now two parts: "A loop needs opaque, or a stronger mode, to see a write"
(index 2, `HandoffDemo`) and "Release and acquire deliver the data with the flag" (index 3, a new demo).
The old part 3 is also two parts: "A test on one computer cannot prove a mode" (index 4) and "Use an
access mode only after a measurement, and almost never" (index 5). The old lesson gave the numbers of
an x86 run (97,635 / 94,344 / 92,854 / 0 for the two zeros; a plain slot stuck after 3 handoffs) and
x86 cost claims (a release write is a plain store, a volatile write drains the store buffer). The
lesson now gives the runs of the ARM test Mac, and they differ: release with acquire showed the two
zeros in 1 to 168 trials and not in 92,854, the opaque flag showed the flag before the data, and the
release write was slower than the volatile write. The optional box that builds a jcstress project with
Maven is gone (it was not run); the deeper block links the README. The opening, the closing and the
aside are gone. The text says "access mode" and "link"; the word "label" is only in the analogy. Gone,
with no run or source in this redo: "the JIT treats a static final as a constant", "`lazySet` is
`setRelease`", "a `long` arrives in two halves", `ConcurrentLinkedQueue` as an example. New: "Before you
start", six kit figures (an anatomy, a ladder with measured faults, three bar figures from runs, one
comparison of two JVM settings), a measured guess, two measured steps in the worked example. The lab
has five steps in place of six.

**Lab code.** New demos, Java and Kotlin, in `labs/jmm/src/demo/{java,kotlin}/workbench/jmm/l06/`:

- `PlainGetDemo`: a worker loops on a `volatile` field that it reads with `VarHandle.get` (`-Pargs=plain`),
  with `getOpaque` (`opaque`) or with an ordinary read (`field`).
- `ReadyFlagDemo`: a writer sets `total` with a plain write and then a flag; a reader reads the flag and
  then `total`. One run for each mode of the flag, 1,048,576 trials, and a count of "flag seen, total
  still 0".
- `WriteCostDemo`: one thread, 100,000,000 writes of one field with `setOpaque`, `setRelease` and
  `setVolatile`, five runs.

No other lab file changed (`ModesDemo`, `HandoffDemo`, the stubs, the test and the solution are as they
were; the solution was changed for one test and restored, see below).

**Measured** (the test Mac: Apple M2 Max, 12 cores, macOS 27.0.1, OpenJDK 25.0.5).

- `ModesDemo`, 3 launches of 3 runs, "both read 0" of 262,144: plain 1,122 to 134,390; opaque 9,092 to
  88,026; release/acquire 1 to 168; volatile 0. `ModesDemoKt`, 9 runs: plain 2,872 to 139,686; opaque
  3,731 to 21,367; release/acquire 5 to 76; volatile 0.
- `ReadyFlagDemo`, 9 runs, "flag before data" of 1,048,576: plain 556 to 4,991; opaque 646 to 2,420;
  release/acquire 0; volatile 0. `ReadyFlagDemoKt`, 9 runs: plain 336 to 3,609; opaque 761 to 3,239; 0;
  0.
- **With only C1** (`java -XX:TieredStopAtLevel=1 File.java`), 9 runs of each demo: opaque 0 and
  release/acquire 0 in the two demos; plain 842 to 2,381 (flag) and 1,894 to 6,835 (two zeros). With
  only C2 (`-XX:-TieredCompilation`), 3 runs: opaque 585 to 1,463 (flag) and 3,011 to 14,564 (two
  zeros), release/acquire 0 (flag) and 15 to 138 (two zeros). So on this Mac the weak modes differ from
  volatile only in C2 code.
- `HandoffDemo`, 3 runs of each slot: plain `stuck after` 52,816, 42,840, 58,550 handoffs; opaque
  24,912,530, 18,847,434, 27,943,438 transfers, 0 with wrong fields; release 33,118,189, 32,676,899,
  29,835,818 (and 31,782,730 with no argument), 0 with wrong fields. `HandoffDemoKt`: the plain slot did
  **not** stop in 4 runs (24.8 to 37.4 million); opaque 30,146,828; release 22,305,206. With only C1, 3
  runs of each Java slot: no slot stopped (17.9 to 23.7 million), 0 wrong. With only C2, 1 run: plain
  stuck after 6,802; opaque and release about 25 million.
- `PlainGetDemo`, 3 runs of each: `plain` printed `worker still in its loop 3 s after the write? true`;
  `opaque` and `field` saw the write after 3,084,065,619 to 3,116,422,832 spins. With no argument, and
  in the Kotlin twin (1 run of each): the same.
- `WriteCostDemo`, 3 launches of 5 runs: `setOpaque` 20 to 45 ms (37 to 38 in runs 3 to 5), `setRelease`
  60 to 65 ms, `setVolatile` 30 to 33 ms. Kotlin twin, 15 runs: 20 to 48, 60 to 66, 30 to 40. With only
  C1, 5 runs: each mode 128 to 136 ms. **New fact: on this Mac the release write is the slow one.**
- Scratch: `setRelease(slot, 42)` on a handle for a `String` field threw `WrongMethodTypeException:
  cannot convert MethodHandle(VarHandle,Slot,String)void to (VarHandle,Slot,int)void`; a cast of the
  result to a wrong type threw `ClassCastException`; a lookup with a wrong type or name threw
  `NoSuchFieldException`.
- Worked example, scratch (100,000,000 increments, one thread, 15 runs): `incrementAndGet` 198 to 204
  ms; `getPlain` + `setOpaque` 61 to 68 ms. Two writers with the opaque version, 10,000,000 each, 9 runs:
  the count ended at 10,022,177 to 10,543,252.
- Lab: the stubs fail 7 tests of 7 (five with `UnsupportedOperationException: TODO`, one `expected: 1
  but was: 0`, one with no VarHandle). `:jmm:solutionTest --tests 'workbench.jmm.l06.*'` passes 7 of 7,
  in two runs. With `getOpaque`/`setOpaque` in place of `getAcquire`/`setRelease` in the solution of
  `SettlementSlot` (a change for this test only, then restored and checked with `diff`): 7 of 7 pass, in
  three runs.

**From a source, read in this redo.**

- VarHandle Javadoc (Java SE 25): the definitions of the four modes; the access mode overrides the
  declaration ("even if that field is declared volatile"); arguments are checked when the call runs;
  the fences; `arrayElementVarHandle`; `weakCompareAndSetPlain` "may fail spuriously";
  `memory_order_seq_cst` and `memory_order_acquire`. AtomicInteger Javadoc: `getPlain`, `getOpaque`,
  `getAcquire`, `setRelease`, since 9.
- jcstress `BasicJMM_06_Causality` (comment): opaque, "1, 0" in 14,042,443 samples, 0.68%, on AArch64,
  and 0 on x86_64; 0 for volatile and for acquire/release. `BasicJMM_07_Consensus` (comment):
  acquire/release, "0, 0" in 256,068,354 samples, 6.18% (the comment names no processor for this
  block); plain 6.29% on x86_64; volatile 0.
- JDK source, tag jdk-25+36: `jdk.internal.misc.Unsafe` (`getIntAcquire`, `putIntRelease`,
  `getIntOpaque`, `putIntOpaque` call the volatile method in their Java bodies); `FutureTask`
  (`STATE.compareAndSet`, `STATE.setRelease`).
- JEP 193 (JDK 9), JEP 471 (JDK 23), JEP 498 (JDK 24): status and summary.

**Not tested.** No machine code was read: "C1 runs the weak modes as volatile" and "the JIT reads the
plain field one time" are probable causes, and the text says so. No x86 computer, so each x86 statement
is from the jcstress comments. jcstress was not run, and the old Maven steps were not run. The cause of
the slow release write was not looked for. The code pairs of the text, the compare block and the drill
were not compiled as they stand (the demos and the lab solution, which have the same calls, ran). The
guide of Doug Lea was linked and not read again.

**Video lines** (`videos/captions/Jmm06Varhandles.vtt`). Lines that the runs on the test Mac do not
support:

- "Plain: 97,635 tries where both read 0. Opaque: 94,344. Release and acquire: 92,854. Volatile: 0.":
  an x86 run. The test Mac gave 1,122 to 134,390, 9,092 to 88,026, 1 to 168 and 0. The conclusion of the
  video (release with acquire still permits the two zeros) holds; the size of the count does not.
- "On Intel and AMD, plain, opaque, release and acquire all become ordinary reads and writes ... Only
  the volatile write adds an instruction ... Three labels at one price, and a surcharge for the fourth."
  and "every volatile write waits for its outbox tray ... that wait adds up": x86 statements with no
  run in this redo. On the test Mac, 100 million release writes took 60 to 65 ms and volatile writes 30
  to 33 ms.
- "Each label costs the courier time" and "Real labels cost more as they get stronger": the lesson
  gives a measurement that goes the other way on the test Mac.
- "A long or a double can even arrive in two halves.": not in the lesson now (the Javadoc limits this
  to 32-bit platforms).
- "like the worker reading stop from its notepad", "like the cashier's key", "the store buffer from the
  office", "Back to the test from the office": references to other videos. The word "edge": the lesson
  says "link".

"On ARM, a stress test caught that in 0.68 percent of tries" agrees with the jcstress file.

### Figures, second pass

- Part 2 (index 1). Was: table of cards. Now: a table in the text, no figure. Reason: four modes with the same three properties are a table. It takes the place of the list of the modes, and the names of the methods are in a sentence after it.
