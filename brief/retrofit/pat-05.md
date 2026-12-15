## pat-05 Decorator and Proxy

**Changed.** Five parts in place of four. The old part 1 had two concepts, so it is now two parts: the order decides
the price (part 1, with the video), and the order decides what a log sees (part 2). Then: `by` and the forwarding
(part 3), the dynamic proxy (part 4), self-invocation (part 5). The opening, the closing and the aside are gone.
New: "Before you start" (pat-04, fp-03), a figure for each part, the analogy, "In your work", the mistake, two more
boxes. The read-only view of a collection and the Kotlin `List` moved to "Go deeper". The video stays at section index 0.

**Figures.**

| Part | Claim | Kind | Reason |
|---|---|---|---|
| 1 | The same four rules cost 8.00 or 11.00, and the outer layer decides | Compare, flat | Question 3: the same chain with the cap outside and inside. Not question 1: the reader follows the place of the cap, not the size of the numbers. |
| 2 | Inside, the log sees three calls, and outside it sees one | Compare, flat | Question 3: the same two wrappers in two orders. Two numbers only, so no chart. |
| 3 | The parent class calls your add, and an inner object does not | Compare, flat | Question 3: the same `addAll` with `extends` and with `by`. |
| 4 | The caller calls one time, and the proxy calls three times | Sequence, flat | Question 4: three parties talk in turns, and the order matters. |
| 5 | The proxy sees the call from outside, and it misses the two calls inside | System, isometric | Question 6: the proxy is in front of the object, and the inner call goes around it. The reader must know where the call goes, not what it says. |

Scene `reception` (`brief/gen/iso/pat-05.js`): a caller, a reception desk with a clerk, a manager, and the open door
of the next office. Shortest phone link: 46 units outside its mark.

**Lab code** (all in `labs/patterns/src/demo/.../l05/`; no file in `main`, `solution` or `test` changed).

- New, with Kotlin twins: `FeeLayers` (the prices and the value after each layer, which only the tests had),
  `DeskDecorator` (the comparison, which had no code in the labs), `SafeRetryDemo` (the worked example, which had no run).
- `:patterns:solutionTest` for `l05`: 12 of 12 pass. The stubs fail 12 of 12. With only `DeliveryFee` written (in a
  copy), 6 of 12 pass, as lab step 2 says.

**Measured** (test Mac: Apple M2 Max, 12 cores, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21, Gradle with
`--offline`; no output depends on time). The changes of the boxes ran in a copy of the lab module.

- `FeeLayers`: `[1000, 1200, 1500, 800]` and `[1000, 1200, 800, 1100]`; with the order of the box, `[1000, 1300, 800, 1000]`.
- `DecoratorStack`: 3 and 1 log lines; 4 with a log on each side.
- `CountingMapDemo`: 3 in Kotlin and 6 in Java for `addAll`; 0 and 3 without the count in `addAll`. `puts=1, size=3`,
  and `puts=3` with an override of `putAll`.
- `RetryingProxyDemo`: 3 target calls; `IllegalStateException` with 2 attempts; `UndeclaredThrowableException` with two
  causes without the unwrap; `is not an interface` for a class; `[pick, pick]` with the calls from outside.
- `DeskDecorator` with a fourth method: an error in Java, no message in Kotlin.
- `SafeRetryDemo`: two loaves, one loaf with an error, one loaf after 2 calls.
- The views of "Go deeper", and the stack of three output streams.

**Facts that changed.**

- The stubs do not fail with `UnsupportedOperationException`. One test fails with `ExceptionInInitializerError` and
  eleven with `NoClassDefFoundError`, because the test class makes a fee in a static field.
- Without the count in `addAll`, the Java set is correct (3) and the Kotlin set counts 0. The old lesson did not say it.

**From a source, and not from a run.** Self-invocation and the subclass proxy of Spring, and the default mode of
`@Transactional` (Spring documentation). The plugin `kotlin-spring` (Kotlin documentation). The call through `this`
in Quarkus, a non-standard feature (Quarkus documentation). The decorators of Resilience4j (its README). The sentence on
implementation inheritance (Kotlin documentation). `HashSet` takes `addAll` from `AbstractCollection` (JDK source).

**Removed.** *Effective Java*, item 18, and the kinds of proxy in *Design Patterns* (virtual, remote, protection): no
source that I can read. The timeout of 1.5 seconds in the worked example: no run; the demo loses the answer instead.
The names `$Proxy0` of proxy classes: not necessary here.

**Not tested.** The page was not built: the figures were checked with `figshot.cjs` (0 problems, light and dark).
The minutes (65) are an estimate.

**Video (`videos/captions/Pat05Decorator.vtt`): spoken lines that are now wrong.** None. The video shows each rule as a
default method (Java) or an extension function (Kotlin). The text shows a record, and the lab uses the form of the video.
