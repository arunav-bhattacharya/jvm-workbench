## conc-11 Don't share: immutability, confinement, ThreadLocal

**Changed.** Seven parts in place of four. The old first section had the two ingredients, the
snapshot and the rules of an immutable object: it is now "Swap one immutable map, and no read sees
half of a change" (with the video, section index 0) and "An immutable object has no method that
changes it". The record section keeps one part ("A record with a list is only shallow"). The old
confinement section is now "Confinement: state that one thread owns" and "Hand an object over
through a queue, and do not use it again". The old `ThreadLocal` section is now "A pool thread keeps
its ThreadLocal value" and "Clear the value in finally, or use a scoped value" (this last part has
no box). The opening, the closing and the aside ("is a new object for every change slow?") are gone;
the aside is now one measured number in part 1. New: "Before you start", seven figures (the old
lesson had one), two demos, `analogy`, `in_your_world`, `mistake`. The mutable `Money` of the old
worked example is now the demo of part 2, and the worked example is new (the settings of the shop,
the old "explain it back" case). The lab has five steps in place of six.

**Validator.** `validate.py`: OK, 0 errors. `figshot.cjs`: 7 figures, 0 problems; light and dark PNG
files looked at, with the Origin styles. The generator has one helper copied from `conc02.py`:
`bars_phone`.

**Lab and demo code.**

- `SnapshotSwap` (Java and Kotlin): the output is four lines, and the last line is new: the number
  of immutable maps that the refresher built and published in the second.
- New demo `FeeConstant` (Java and Kotlin): a `static final` fee of 300 cents and three orders, with
  a mutable class and with a record (Kotlin: a data class).
- New demo `LocalBuilder` (Java and Kotlin): eight threads make 800,000 receipt lines with one
  shared `StringBuilder`, and then with a local one.
- `ThreadLocalBleed` (Java and Kotlin): each line has the name of the pool thread, the two halves
  have a title, and two new lines compare `set(null)` and `remove()` on a
  `ThreadLocal.withInitial(() -> "guest")`.
- `ShallowRecord`, `HandOff`, `FxQuote`, `TenantScope` (stub and solution), `DontShareTest`: not
  changed.

**Measured** (3 runs of each Java demo, 1 run of each Kotlin twin).

- `SnapshotSwap`: 4,960,119 reads with 716,563 mixed; 3,884,905 with 501,545; 7,257,479 with
  834,477 (14%, 13%, 11%). The immutable map: 0 each time. New maps in one second: 787,637 to
  1,354,200. The old lesson gave 4,702,038 reads with 981,129 mixed ("about one read in five").
  Kotlin: 3,253,662 reads, 577,652 mixed, 0, and 700,933 maps.
- `FeeConstant`: mutable class 1,300, 2,300, 3,300 with the fee at 3,300; record 1,300 three times
  with the fee at 300. The same in 3 runs and in Kotlin.
- `ShallowRecord`: the three lines of the lesson, the same in 3 runs. Kotlin: a fourth line,
  `shallow after a cast:  [..., added through a cast]`.
- `LocalBuilder`: the shared builder gave 49,937, 39,317 and 45,884 wrong lines of 800,000, with 0
  exceptions; the local builder 0. Kotlin: 19,389 and 0.
- `HandOff`: 0 damaged in 3 runs. With `reuse`, six runs: 1,704, 2,204, 1,810, 1,833, 2,578, 1,131
  of 5,000 (the old lesson: 447, and "10 to over 3,000"). Kotlin: 0 and 1,397.
- `ThreadLocalBleed`: alice, alice, bob, bob, bob, carol with no `remove()`; alice, null, bob, null,
  null, carol with `remove()`; `after set(null): null`, `after remove():  guest`. The same in 3 runs
  and in Kotlin.
- Lab: the stub fails 6 tests of 6 (`Expected size: 2 but was: 3`, `Expecting code to raise a
  throwable`, `[0, 0, 7]`, `expected: "none" but was: "acme-retail"`, `"initech,initech"`,
  `"globex"`), and `:concurrency:solutionTest --tests 'workbench.concurrency.l11.*'` passes 6 of 6
  in two runs.
- Sources read in `src.zip` of the JDK 25 of the test Mac: `ScopedValue.java` (`@since 25`, no
  preview annotation), the comment of `ThreadLocal.ThreadLocalMap` (weak keys; "stale entries are
  guaranteed to be removed only when the table starts running out of space"), `ThreadLocal.remove`,
  `InheritableThreadLocal`, the memory consistency sentence of `BlockingQueue`, `List.copyOf` and
  `Collections.unmodifiableList` ("unmodifiable view").
- Scratch only, and not a number of the lesson: the Java and Kotlin code of the worked example, the
  compare block, the drill and the code blocks of the parts compiled and ran on JDK 25, with the
  `ScopedValue` sample (`in the call: alice`, and not bound after the call).

**Removed** (subjects of the old lesson that the new lesson does not have).

- The reasons in the old aside: that the JVM makes a small object cheaply and that the JIT compiler
  can remove it. The lesson gives the measured number of maps in one second.
- The hotel room picture for a pool thread, and the mail-room helper as the example of thread
  confinement (now: one writer thread with a queue).
- "With 200 pool threads it happens rarely and at random": the lesson says only that a larger pool
  hides the bug, with no number.
- A copy for each thread and virtual threads; "on JDK 21 to 24 the API is a preview".
- In "Go deeper": the class loader leak in servers that load and unload applications, and
  structured concurrency with scoped values.
- The quiz question "which of these can be shared with no synchronization", and the two sources
  `ThreadLocal.java` on GitHub and the book reference.

**Video lines that are now wrong** (`videos/captions/Conc11Confine.vtt`, slug `conc11-confine`).

- "About 4.7 million reads, and 981,129 of them saw two versions." The lesson gives 4,960,119 reads
  and 716,563.
- "One read in five saw a price list that never existed." The lesson gives about one read in seven
  (11% to 14% in three runs).
- "of 5,000 tickets, 447 arrived damaged." The lesson gives 1,833 (1,131 to 2,578 in six runs).
- "is like a hotel room." and "The next guest finds whatever the last guest left behind." The lesson
  no longer has this picture.
- Still correct: zero mixed reads with the snapshot, `10 or more at 0.01`, the six requests (alice,
  then bob two times), `remove` in a `finally` block, scoped values on JDK 25.

**Not tested.** The statement that a larger pool hides the `ThreadLocal` bug comes from reasoning,
not from a run. The guarantee for `final` fields comes from the Java Language Specification, section
17.5; the page and JEP 506 were not fetched in this task. The sentences on logging libraries, on
toolkits for user interfaces and on `SimpleDateFormat` and `DateTimeFormatter` come from general
knowledge. No labs file uses `ScopedValue`, because the labs compile for JDK 21. The minutes (65)
are an estimate: 15 minutes to read, 19 for the boxes, 15 for the task, 6 for the questions, 4 for
the drill and 5 for the video.

**Parts and figures.**

1. Swap one immutable map, and no read sees half of a change: figure "716,563 reads saw two versions in the shared map, and 0 reads with the immutable map".
2. An immutable object has no method that changes it: figure "Three orders changed a static final fee from 300 cents to 3,300".
3. A record with a list is only shallow: figure "The caller added a tier to its own list, and the record with no copy got that tier".
4. Confinement: state that one thread owns: figure "One shared StringBuilder gave 49,937 wrong lines, and a local builder gave 0".
5. Hand an object over through a queue, and do not use it again: figure "After put(), the ticket belongs to the cook thread".
6. A pool thread keeps its ThreadLocal value: figure "The request with no user ran as alice, the user of the request before it".
7. Clear the value in finally, or use a scoped value: figure "With no remove(), 3 of 3 requests with no user ran as an earlier user".

## Figures, second pass

- Part 2, An immutable object: chart to compare. The field keeps its reference, and the object changes or does not change.
- Part 4, Confinement: chart to compare. The figure shows which threads reach a builder.
- Part 7, Clear the value in finally: chart to flow. The value of one pool thread at each stage.
- Part 3, A record with a list: grid to compare. Two references go to one list, or each goes to its own list. The array is in the caption.
