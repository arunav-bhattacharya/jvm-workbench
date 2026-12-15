## cls-07 Java agents and instrumentation

**Changed.** Six parts in place of four. The old part 1 is part 1, with the video. The old part 2 is now the new body (part 2)
and the limit (part 3). The old part 3 is part 4. The old part 4 is now the advice (part 5) and the choice of the tool (part
6). The opening, the closing, the aside and the bold rules are gone. New: "Before you start" (cls-05, cls-06, cls-01), five
figures, "In your work", the mistake, and a new worked example. The lab has five steps. The minutes: 70.

**Figures.** No isometric scene: in no part is question 6 the first "yes".

| Part | Claim | Kind | Reason |
|---|---|---|---|
| 1 | The agent gets the bytes of a class before the program can use it | sequence, 3 parties | agent, JVM and program talk in turns (question 4) |
| 2 | The object and the class stay, and the method gets a new body | compare, two panels | the same object before and after (question 3) |
| 3 | Only the bodies of the methods can change after the class is loaded | anatomy | one class and its parts (question 2) |
| 4 | none | `no_figure` | four starts with a flag and a result are a table |
| 5 | The code of the advice is in the method itself | compare, two panels | the same method before and after (question 3) |
| 6 | The agent sees all four calls, and a proxy that forwards sees one | chart, bars | the claim is a number for each tool (question 1) |

**Lab code** (`labs/bytecode/src/demo/.../l07/`; no stub, solution or test changed). New, each in Java and Kotlin:
`ShapeRulesDemo`, `ActiveCallDemo`, `LateTransformerDemo`, `AdviceBytesDemo`, `FourWaysDemo`. In `LiveRetransformDemo` (both),
one comment changed. `AdviceBytesDemo` writes to `labs/bytecode/build/advice`.
Solutions: 6 of 6 pass. Stubs: 6 of 6 fail with `NotImplementedError`. With only `instrumentation()`, 5 fail, as lab step 2 says.

**Measured** (Apple M2 Max, macOS 27.0.1, OpenJDK 25.0.5 and 21.0.13, kotlinc 2.4.21, Byte Buddy 1.18.17).

- `StartupAgentDemo`: 875 classes before `premain`, 30 definitions. Kotlin: 1,005 and 11.
- `LiveRetransformDemo` and its twin, with `allowed` and `blocked`, and on JDK 21: no lines about `Unsafe` there. The advice
  took 2,917 to 15,917 ns in seven runs; the text shows one run.
- The same demo with no annotations: no advice and no error. With a listener: `No advice defined by class`.
- The same demo with `--sun-misc-unsafe-memory-access=deny`: no warning, no error.
- `ShapeRulesDemo`, also with `NewClock` loaded first: `[]`. `ActiveCallDemo`, `LateTransformerDemo`, and the twins.
- `AdviceBytesDemo` with `javap -c` for the two classes.
- `FourWaysDemo`: 1, 1, 4, 4, and 3 for the agent with only `play`. The agent needed 293 to 464 ms in five runs (Kotlin: 371
  to 1,012 ms in four runs).

**From a source, and not from a run.** The full list of changes that the JVM refuses, the lines of the manifest, the order of
more than one agent, and the first bytes for a retransformation (documentation of `java.lang.instrument` and
`Instrumentation`, Java SE 25). The plan to refuse a late agent (JEP 451). The warning for `Unsafe` since JDK 24 (JEP 498).

**Facts that changed.** "Byte Buddy quietly ignores an advice with no annotation" is now measured: it throws, and
`AgentBuilder` hides the exception. The time of the advice and the count of classes are new. The reason of the limit (an
object has a fixed place for each field) is an explanation, and not a measurement.

**Removed.** `Launcher-Agent-Class`: a start for an application in one jar, with no demo. JEP 500 and the flag for final
fields: JDK 26, not on the test Mac. Runs on JDK 26 and 27: not on the test Mac. The default of the flag in the source of
HotSpot: the run shows it. The worked example "a transformer that never sees its class" is now `LateTransformerDemo` in part 2.

**Not tested.** Linux. An agent from a second process, such as a profiler: the demos load it into their own JVM. The worked
example has no demo of its own. Two agents at the same time. "In your work" is advice. The minutes (70) are an estimate. The
page was not built.

**Video (`videos/captions/Cls07Agents.vtt`, section 0): no spoken line is wrong as a rule.** Three numbers are from another
run: "890 JDK classes" (now 875), "14176 nanoseconds" (now 5750), and "four warning lines" (JDK 25 prints four more, about
`Unsafe`). The video stays at part 1.
