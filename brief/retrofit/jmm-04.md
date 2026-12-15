## jmm-04 Safe publication, final fields and escaping this

**Changed.** Six parts in place of four. The video stays at section index 0, with the same subject (a
reader can get the reference before the fields). The old part 1 had two concepts, so the evidence is
now its own part: "A clean test run proves nothing: the count depends on the JIT compiler" (index 1).
The old part 3 had two concepts, so the limit of `final` fields is now "Final fields do not deliver the
reference" (index 4). The old lesson had no run of its own for a half-built object: it used only the
recorded results of jcstress. The lesson now has a demo that shows half-built objects on the test Mac.
The opening, the closing and the aside are gone (the `@PostConstruct` advice of the aside is now one
sentence of "in your world"). The text says "link" for a happens-before pair, as jmm-02 does; the word
"seal" is only in the analogy. The paragraph about the barrier of HotSpot at the end of a constructor
with `final` fields (free on x86, an instruction on ARM) is gone: no run and no source of this redo
supports it. New: "Before you start", six kit figures (one bar figure from runs, a sequence, a chain,
an anatomy, a grid, a timeline), a measured guess, a measured step in the worked example. The lab has
five steps in place of six.

**Lab code.** New demos, Java and Kotlin, in `labs/jmm/src/demo/{java,kotlin}/workbench/jmm/l04/`:

- `HalfBuiltDemo`: a loader publishes 2,097,152 cards in a round, and a request thread counts the cards
  with a field at its default value. Three ways: a plain reference, a `volatile` reference, and `final`
  fields behind a plain reference. Five rounds, about 2 s.
- `WaitForCardDemo`: a request thread loops on a plain reference to a record; with `-Pargs=volatile` it
  loops on a `volatile` reference.

No other lab file changed.

**Measured** (the test Mac: Apple M2 Max, 12 cores, macOS 27.0.1, OpenJDK 25.0.5).

- `HalfBuiltDemo`, default (Gradle), 3 launches of 5 rounds. Plain reference: 1, 0, 1, 0, 0; then 1, 0,
  3, 0, 0; then 1, 0, 0, 0, 0. So 7 half-built cards of 31,457,280. `volatile` reference: 0 in each
  round. `final` fields: 0 in each round. Cards seen: `currency=EUR visa=0 mc=135 amex=300`,
  `currency=null visa=120 mc=135 amex=300`, `currency=null visa=0 mc=135 amex=300`.
- `java -XX:TieredStopAtLevel=1 HalfBuiltDemo.java` (C1 only), 3 launches: 213, 254, 160, 94, 70; then
  336, 447, 427, 38, 52; then 154, 327, 355, 49, 1,183. The two other columns: 0 in each round.
- `java -XX:-TieredCompilation HalfBuiltDemo.java` (C2 only), 3 launches: 0 in 15 rounds.
  `java -Xint`, 1 launch: 0 in 5 rounds. **New fact: on this ARM Mac, the bug shows in C1 code and not
  in C2 code.** Scratch tests before the demo gave the same pattern: with default settings, only the
  first one or two rounds of a launch had half-built objects.
- `HalfBuiltDemoKt`, 3 launches: 1, 1 and 2 half-built cards (0 or 1 in a round); 0 in the two other
  columns.
- The request thread of `HalfBuiltDemo` loops on a plain field with `Thread.onSpinWait()` in the loop.
  It never hung in the runs above. The demo has a guard (a daemon thread and a `join` of 10 s).
- `WaitForCardDemo`, 3 runs: `request thread still waiting 3 s later? true`. With `-Pargs=volatile`, 3
  runs: the thread got the card after 3,096,006,169 to 3,117,725,123 spins. Kotlin twin, 1 run of each:
  the same (3,109,699,350 spins).
- `ThisEscapeDemo`, 3 runs, and `ThisEscapeDemoKt`, 1 run: `heartbeat thread sends to: null`. Scratch
  copies, 3 runs each: with a `start()` method that `main` calls after the constructor, and with a
  private constructor and a static factory, the heartbeat thread printed the address.
- `FinalFieldsDemo` and its Kotlin twin, with `javap -p`: `Quote` and `KQuote` have `private final`
  fields; `MutableQuote` and `KMutableQuote` have no `final`, and `KMutableQuote` has two setters.
- Scratch copy of the listener case (`BigSaleAlert` of the old text): with `register(this)` as the first
  line, `NullPointerException ... because "this.manager" is null`; as the last line, no exception. The
  lesson gives the `FraudMonitor` result of the lab and not this class.
- Worked example, scratch stress test (a helper that changes the settings with no pause, 10,000,000
  reads, 9 runs): a mixed pair in 9,735 to 33,457 reads with the change in place; 0 with a new record
  behind a `volatile` field.
- Lab: the stubs fail 6 tests of 6 (the Gradle run took 6 s); two fail with `NullPointerException:
  Cannot invoke "java.util.List.add(Object)" because "this.flagged" is null`, from the constructor of
  `FraudMonitor`. `:jmm:solutionTest --tests 'workbench.jmm.l04.*'` passes 6 of 6, in two runs.

**From a source, read for this redo.** JLS 17.5 (the promise for `final` fields, the usage model, the
freeze in 17.5.1) and JLS 12.4.2 (the initialization lock). The comment of the jcstress sample
`BasicJMM_08_Finals`: x86_64, 3,892 + 14,291 + 123 = 18,306 of 219,426,304 samples; AArch64, 10,345 of
599,670,016 samples in 15 mixes; with `final` fields, only "not seen" or "complete". The comment of
`PhaseMacroExpand::expand_initialize_membar` in `src/hotspot/share/opto/macro.cpp` at the tag
`jdk-25+36` (C2 adds a `MemBarStoreStore` after the initialization of an object that other threads can
reach); the lesson gives it as a probable cause of the 0 with C2. The tiered compilation paragraph of
"Java HotSpot Virtual Machine Performance Enhancements" (JDK 25). JEP 500 (delivered in JDK 26).

**Not tested.** The machine code of C1 and of C2 (no disassembler). An x86 computer. No jcstress run.
The four ways of *Java Concurrency in Practice*, section 3.5, are from the book and were not read again.
The `@PostConstruct` sentence is from the documentation of Spring and Jakarta EE; no framework ran. The
code pairs in the text of parts 3, 5 and 6 (the registry, the record with a `volatile` holder, the
Kotlin factory) were not compiled; the Java factory ran as a scratch file. The "opaque" variant of the
jcstress sample (the proof that the JIT moves the writes on x86) is out of the lesson. The minutes (70)
are an estimate: 1,762 words of parts at 130 a minute, 24 minutes of boxes, 15 for the lab, 6 questions,
a 5-minute drill and a 6-minute video.

**Video lines that are now wrong or different** (`videos/captions/Jmm04Publication.vtt`, section index 0).
No spoken number contradicts the lesson: "219 million tries", "18,306 times" and "not one half-built
object" with `final` fields agree with the source that the lesson links. These lines differ:

- "The JIT ... may move the store of the reference ahead of the constructor's stores" and "ARM
  processors do this more than Intel and AMD." The lesson no longer says which layer swaps the writes,
  and it gives no comparison of ARM with x86. On the test Mac (ARM), C2 code showed no half-built
  object in 15 rounds, and C1 code showed 38 to 1,183 in each round.
- "When it makes the JIT keep those writes in order, the half-built objects vanish on x86, and stay on
  ARM. ... On x86, the JIT moved the stores." The lesson no longer gives this test.
- "On ARM, the test saw almost every mix of zeros and real values." The lesson gives the count (10,345
  in about 600 million) and not the mixes.
- "About one in 12,000." The lesson does not give this ratio.
- "like the cashier's key from the bank", "In the office, x86 processors ...", "like the stop flag in
  the office": references to the pictures of other videos.
- The word "seal" (many lines): the lesson text says "link"; "seal" is only in the analogy.

Still correct: the letter and the courier, the three steps of `new`, "It can get null" and "a VISA fee
of 0" (the demo printed `currency=null visa=0 mc=135 amex=300`), the `volatile` fix, the promise for
`final` fields, "glue doesn't post letters" (measured with `WaitForCardDemo`), and the quick check.

### Figures, second pass

- Part 5 (index 4), round 2. Was: cards with words in rows and columns. Now: a table in the text, no figure. Reason: four mixes with the same two questions; a grid of words is not a figure.
