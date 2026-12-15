## pat-09 State and Chain of Responsibility

**Changed.** Six parts in place of four. State is parts 1 and 2. The chain is part 3, with the video, so the video stays at
section index 2. The old part "four ways a chain goes wrong" had three concepts, and it is now parts 4, 5 and 6: the order of
the list, one answer or one call of `next`, and exceptions. The opening and the closing are gone. New: "Before you start"
(pat-06, pat-05, pat-07), the analogy, "In your work", the mistake, a box for each part, five figures.

**Figures.**

| Part | Claim | Kind | Reason |
|---|---|---|---|
| 1 | An order can go to Cancelled from two states, and not from the road | Flow, flat | Question 5: one order changes state. No numbers, not one text, and the part is about one function, not two versions. |
| 2 | With a default, the new state gets a wrong label and no error | Compare, flat | Question 3: the same `label` with a case for each state and with a `default`. |
| 3 | The reply goes back through each handler that called next | Sequence, flat | Question 4: three parties in turns, and the order makes the point (the book writes last). Questions 1 to 3 are "no". |
| 4 | With the wrong order, her first visit uses up her one complaint | Compare, flat | Question 3: the same two checks and visits with two orders of the list. |
| 5 | A retry at the front of the chain sends a second teapot | Sequence, flat | Question 4: the retry, the next handler and head office talk in turns. |
| 6 | (no figure) | None | The difference is one `finally` in the code. The code block and two lines of output show it. |

No part has question 6 as its first "yes", so the lesson has no isometric scene.

**Lab code** (all in `labs/patterns/src/demo/.../l09/`; no file in `main`, `solution` or `test` changed).

- New, with Kotlin twins: `OrderLifeDemo` (the five clicks with one function), `DefaultLabelDemo`, `RetryDeskDemo`,
  `BookFinallyDemo`, `WaitingAtShopDemo` (the worked example, which had no code in the labs).
- `:patterns:solutionTest` for `l09`: 10 of 10 pass. The stubs fail 10 of 10. In a copy: 5 pass with only `transition`, and
  7 pass with `build` too, as lab steps 2 and 3 say.

**Measured** (test Mac: Apple M2 Max, 12 cores, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21, Gradle with `--offline`). No
output changes from run to run. The changes of the boxes ran in a copy of the lab module.

- `OrderButtonsDemo`: cancelled, and then delivered. `OrderLifeDemo` refuses the Cancel and the last Pack.
- `ReturnStateDemo` with `OnHold`: two errors in each language, and one error when `label` has a `default`.
- `DefaultLabelDemo`: `rt-33: binned` for a return on hold. A `null` state gives `NullPointerException`.
- `ComplaintDeskDemo`: 2 sorted; 1 sorted with the two checks exchanged; 3 lines in the book when it is after `receipt`.
- `null` in the assistant: `NullPointerException` in the book (Java); no compile (Kotlin).
- `RetryDeskDemo`: 2 teapots, and 1. `BookFinallyDemo`: no line, and one line. A `return` in `finally` hides the exception.
- `MatchException` (javac) and `NoWhenBranchMatchedException` (kotlinc 2.4.21) with a subtype from a later compile.

**Facts that changed.** The old "two teapots" had no code; `RetryDeskDemo` now shows it. The two run time exceptions now come
from a run. The cause of a lost line in the book is measured.

**From a source, and not from a run.** Guards in `when` are stable since Kotlin 2.2.0 (What's new in Kotlin 2.2.0). The
servlet `FilterChain.doFilter` and the OkHttp `Interceptor.Chain.proceed` (their source files).

**Removed.** The classes for each state and `setNext()` of the 1994 book: no source that I can read. The index walker of
OkHttp in "Java and Kotlin": no run, and I did not read that file. "JEP 441 is final in JDK 21": openjdk.org refused the page;
the labs compile for Java 21 with no preview option. Interceptors of frameworks with priority numbers: no source.

**Not tested.** The page was not built: the figures were checked with `figshot.cjs` (0 problems, light and dark). The minutes
(65) are an estimate.

**Video (`videos/captions/Pat09ChainState.vtt`): spoken lines that are now wrong.** None. The lesson no longer says "The 1994
book of design patterns links handlers with a setNext method", and the line stays correct as a fact of the video.
