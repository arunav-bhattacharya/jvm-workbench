## cls-04 Dynamic proxies with java.lang.reflect.Proxy

**Changed.** Seven parts in place of four. The old part 1 is now the stand-in by hand (part 1, with the video) and the
generated class (part 2). The old part 2 had two concepts: `equals` (part 3) and exceptions (part 4). The old part 3 is now
`this` in a default method (part 5) and the retry (part 6). The price is part 7. The opening, the closing and the bold rules
are gone. New: "Before you start" (pat-05, cls-02, cls-03), one figure for each part, the analogy, "In your work", the
mistake. The lab has five steps. The minutes went from 40 to 75.

**Figures.** No isometric scene: in no part is question 6 the first "yes".

| Part | Claim | Kind | Reason |
|---|---|---|---|
| 1 | Each call of the proxy becomes one `invoke` of your handler | sequence, 3 parties | caller, proxy and handler talk in turns (question 4) |
| 2 | The class has one `Method` field for each method, and one handler for all | anatomy | one class and its parts (question 2) |
| 3 | A handler that forwards `equals` gets the answer of the wrong object | compare, two panels | the same question, forwarded and answered (question 3) |
| 4 | Only your handler can take the wrapper off again | flow | one exception goes through four places (question 5) |
| 5 | With `invokeDefault`, the calls inside the body go through your handler | compare, two panels | the same body with two values of `this` (question 3) |
| 6 | A retry of the full method holds a second seat | compare, two panels | the same failure with two retry rules: the frame is at another place (question 3) |
| 7 | A call through a proxy costs about 5 nanoseconds | chart, bars | four numbers (question 1) |

**Lab code** (`labs/bytecode/src/demo/.../l04/`; no stub, solution or test changed). New, each in Java and Kotlin:
`HandProxyDemo`, `WrapperDemo`, `RetryDemo`, `ProxyCostDemo`, `FakeDeskDemo` (the worked example), `ProxyRulesDemo` ("Go
deeper"). `DefaultMethodsDemo` (two languages) has one more line: a target with its own `total`.
Solutions: 7 of 7 pass. Stubs: 7 of 7 fail, as lab step 1 says.

**Measured** (Apple M2 Max, macOS 27.0.1, OpenJDK 25.0.5, kotlinc 2.4.21; each command of the text one time).

- `ProxyCostDemo`, three times in each language, with other work on the Mac (load 12 to 38). Java: direct 0.4 ns, proxy 4.9
  to 5.1, `invoke` with a `static final` method 5.9 to 6.9, with a local variable 12.3 to 13.2. Kotlin: proxy 3.1 to 4.5.
  Memory: 0, 0, 16 and 32 bytes for each call. The first class 12.4 to 14.5 ms, a second one 0.9 to 1.9 ms.
- `saveGeneratedFiles`: the `NullPointerException` with JDK 25.0.5, three files and no error with JDK 21.0.13.
- The bytecode of `$Proxy0` with `javap`. Each output of the other demos, and each change of a try box.
- `*args` with `null` in Kotlin: `NullPointerException`.

**From a source, and not from a run.** What the documentation of `Proxy` promises. `invokeDefault` since JDK 16 (API page).
A `static final` `Method` is a constant for the JIT compiler (JEP 416; the demo shows the effect). The line `return null;` in
`ProxyGenerator.java` of JDK 24 and 25, and its place in JDK 21 (source read now).

**Facts that changed.** "`Constructor.newInstance` on a proxy class in a dynamic module throws `IllegalAccessException`":
the documentation says it, but JDK 25.0.5 made the object. The times (one JMH run on another machine before). New:
`invokeDefault` ignores an override of the target.

**Removed.** The Byte Buddy row of the time table: a subject of cls-05. ASM and the ClassFile API in the JDK: cls-06. The
list of all reasons for an `IllegalArgumentException`, the 65,535 interfaces and the caches behind `isProxyClass` and
`invokeDefault`: the demo gives the three that a learner meets. `IllegalAccessException` from `invokeDefault`: no run.

**Not tested.** Linux. "In your work" is advice. The minutes (75) are an estimate. The page was not built.

**Video (`videos/captions/Cls04Proxy.vtt`, section 0): no spoken line is wrong.** "From two lessons ago" for the cue cards is
cls-02. The video stays at part 1.
