"""Lesson exec-07, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/exec-07.py

Each number in this lesson comes from a run on the test Mac (Apple M2 Max, 12 cores, macOS 27.0.1,
OpenJDK 25.0.5). The runs are listed in brief/retrofit/exec-07.md.
"""
import json, pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import fig2
from fig2 import Svg, compare, figure, tw

lab = "labs/executors/src"
P = "java/workbench/executors/l07"
K = "kotlin/workbench/executors/l07"
read = lambda p: (ROOT / p).read_text()
demo = lambda name: f"./gradlew :executors:demo -Pmain=workbench.executors.l07.{name}"
def kt(name):
    """The Kotlin twin of a Java demo: Foo.kt with a top-level main, class FooKt."""
    return {"lang": "kotlin", "title": f"{name}.kt", "src": read(f"{lab}/demo/{K}/{name}.kt"),
            "run": demo(f"{name}Kt"), "file": f"{lab}/demo/{K}/{name}.kt"}
def jv(name):
    return {"lang": "java", "title": f"{name}.java", "src": read(f"{lab}/demo/{P}/{name}.java"),
            "run": demo(name), "file": f"{lab}/demo/{P}/{name}.java", "alt": kt(name)}
def pair(java, kotlin):
    """A Java fence and its Kotlin twin, side by side, as the validator expects."""
    return f"```java\n{java}\n```\n\n```kotlin\n{kotlin}\n```"
def body(text, **pairs):
    """Put each code pair in its place: the text has a line @NAME@ for the pair NAME."""
    for k, v in pairs.items():
        assert f"@{k}@" in text, k
        text = text.replace(f"@{k}@", v)
    assert not re.search(r"@[A-Z]+@", text), "a pair has no place"
    return text

def spans(wide, label, rows, top, ticks):
    """Bars on a time axis. rows: (name, from, to, hue, text at the right edge). top: the value at the right
    end of the axis. Each bar starts and ends at its two times."""
    valw = max(tw(r[4], "lbl num") for r in rows)
    n = len(rows)
    if wide:
        left = 10 + max(tw(r[0]) for r in rows) + 14
        span = 700 - left - valw - 24
        s = Svg(700, 16 + n * 34 + 26, label)
        for v in ticks:
            x = left + span * v / top
            s.line(x, 10, x, 16 + n * 34, "axis")
            s.text(x, 16 + n * 34 + 18, f"{v:,} ms", "cap sm mute")
        for i, (name, lo, hi, hue, txt) in enumerate(rows):
            y = 16 + i * 34
            s.text(10, y + 17, name, "lbl", "start")
            s.rect(left + span * lo / top, y, max(2, span * (hi - lo) / top), 24, "bar " + hue, rx=3)
            s.text(690, y + 17, txt, "lbl num", "end")
        return s.svg()
    left, span = 10, 340 - 20 - valw - 12
    s = Svg(340, n * 46 + 28, label)
    base = n * 46 + 4
    s.line(left, base, left + span, base, "axis")
    for v in ticks:
        x = left + span * v / top
        s.line(x, base, x, base + 5, "axis")
        s.text(max(x, 22), base + 19, f"{v:,} ms", "cap sm mute")
    for i, (name, lo, hi, hue, txt) in enumerate(rows):
        y = i * 46
        s.text(left, y + 15, name, "lbl", "start")
        s.rect(left + span * lo / top, y + 20, max(2, span * (hi - lo) / top), 18, "bar " + hue, rx=3)
        s.text(330, y + 34, txt, "lbl num", "end")
    return s.svg()

# ------------------------------------------------------------------ part 1 (the video is here)
S0 = body("""When a step throws, each plain step after it does not run. The failure goes down the pipeline to the first handler, and the steps after the handler run again.

A kitchen cooks a steak for table 4. `ErrorPathDemo` has a grill, three steps and two handlers:

@PIPE@

`grill` always throws an `IllegalStateException` with the text `the steak burned`. `step` prints its text and returns its value. Which numbered lines print? On the test Mac (Apple M2 Max, 12 cores, JDK 25), three runs printed the same three lines:

```text
whenComplete sees: java.util.concurrent.CompletionException: java.lang.IllegalStateException: the steak burned
exceptionally sees: java.util.concurrent.CompletionException: java.lang.IllegalStateException: the steak burned
result: table 4 got an apology and the menu
```

No numbered line printed. The future of the grill completed with an exception. A `thenApply` after such a future does not call its function, and its own future fails with the same cause. In a test on the test Mac, `thenCompose`, `thenCombine` and `thenAccept` did the same: none of the three steps ran.

A handler is a step that also runs after a failure. `exceptionally` is a handler: it gets the exception, and it returns a value that replaces the failure. Here it stands at the end, after three steps that did not run. So the best that it can give is an apology.

Move the handler up. With `-Pargs=early`, `exceptionally` stands directly after the grill, and it returns a spare steak:

```text
exceptionally sees: java.util.concurrent.CompletionException: java.lang.IllegalStateException: the steak burned
1. pour the sauce on the spare steak
2. plate the spare steak with pepper sauce
3. carry it to table 4
whenComplete sees: table 4 got a plate of the spare steak with pepper sauce
```

After the handler, each step sees a success, and all three steps ran. So put the handler directly after the step that can fail, if a good replacement exists there.

Next action: run the box below in the two modes, and count the numbered lines of each run.""",
 PIPE=pair('''CompletableFuture<String> result = CompletableFuture.supplyAsync(ErrorPathDemo::grill, kitchen)
        .thenApply(s -> step("1. pour the sauce on " + s, s + " with pepper sauce"))
        .thenApply(s -> step("2. plate " + s, "a plate of " + s))
        .thenApply(s -> step("3. carry it to table 4", "table 4 got " + s))
        .whenComplete((v, ex) -> System.out.println("whenComplete sees: " + (ex == null ? v : ex)))
        .exceptionally(ex -> {                              // a handler, at the end
            System.out.println("exceptionally sees: " + ex);
            return "table 4 got an apology and the menu";
        });''',
           '''val result = CompletableFuture.supplyAsync(::grill, kitchen)
    .thenApply { s -> step("1. pour the sauce on $s", "$s with pepper sauce") }
    .thenApply { s -> step("2. plate $s", "a plate of $s") }
    .thenApply { s -> step("3. carry it to table 4", "table 4 got $s") }
    .whenComplete { v, ex -> println("whenComplete sees: ${ex ?: v}") }
    .exceptionally { ex ->                                  // a handler, at the end
        println("exceptionally sees: $ex")
        "table 4 got an apology and the menu"
    }'''))

def fig_skip(wide):
    label = ("Two pipelines. In the first one, the grill throws, the three steps after it do not run, and the handler exceptionally at the "
             "end returns an apology. In the second one, the handler stands directly after the grill and returns a spare steak, "
             "and all three steps run.")
    if wide:
        s = Svg(700, 170, label)
        for r, (title, y) in enumerate((("The handler at the end", 26), ("The handler directly after the grill", 114))):
            s.text(350, y - 10, title, "cap mute")
            s.card(5, y, 110, 48, "grill", "stone", sub="throws")
            if r == 0:
                s.card(145, y, 170, 48, "3 steps", "acc", sub="did not run")
                s.card(345, y, 150, 48, "exceptionally", "sky", sub="returns a value")
                s.card(525, y, 170, 48, "an apology", "stone", sub="for table 4")
                xs = ((115, 145), (315, 345), (495, 525))
            else:
                s.card(145, y, 150, 48, "exceptionally", "sky", sub="returns a value")
                s.card(325, y, 170, 48, "3 steps", "mint", sub="all 3 ran")
                s.card(525, y, 170, 48, "the spare steak", "stone", sub="for table 4")
                xs = ((115, 145), (295, 325), (495, 525))
            for a, b in xs:
                s.line(a + 4, y + 24, b - 4, y + 24, "ln", head=True)
        return s.svg()
    s = Svg(340, 280, label)
    cols = ((10, "At the end", (("grill", "stone", "throws"), ("3 steps", "acc", "did not run"),
                                ("exceptionally", "sky", "returns a value"), ("an apology", "stone", "for table 4"))),
            (180, "After the grill", (("grill", "stone", "throws"), ("exceptionally", "sky", "returns a value"),
                                      ("3 steps", "mint", "all 3 ran"), ("the spare steak", "stone", "for table 4"))))
    for x, title, cards in cols:
        s.text(x + 75, 16, title, "cap sm mute")
        for i, (t, hue, sub) in enumerate(cards):
            y = 26 + i * 64
            s.card(x, y, 150, 46, t, hue, sub=sub)
            if i < 3:
                s.line(x + 75, y + 50, x + 75, y + 60, "ln", head=True)
    return s.svg()

FIG0 = figure("With the handler at the end, none of the 3 steps ran; with the handler after the grill, all 3 ran",
              "Two runs of `ErrorPathDemo`, with the handler `exceptionally` in two places. Each card is one part of the pipeline, in its order.",
              fig_skip(True), fig_skip(False),
              "The same output in three runs of each mode on the test Mac. The grill throws in each run.")

# ------------------------------------------------------------------ part 2
S1 = body("""Use `exceptionally` or `handle` to replace a failure with a value. Use `whenComplete` to look at a result and pass it on. Use `exceptionallyCompose` to replace a failure with a second call.

`HandlersDemo` adds each of the four handlers to a grill that succeeds, and to a grill that fails. On the test Mac, three runs printed the same lines:

```text
exceptionally         after a success: did not run,  the next step gets "steak"
exceptionally         after a failure: ran,          the next step gets "spare steak"
handle                after a success: ran,          the next step gets "steak, plated"
handle                after a failure: ran,          the next step gets "an apology"
whenComplete          after a success: ran,          the next step gets "steak"
whenComplete          after a failure: ran,          the next step fails: the steak burned
exceptionallyCompose  after a success: did not run,  the next step gets "steak"
exceptionallyCompose  after a failure: ran,          the next step gets "steak from grill 2"
```

Read the lines in pairs:

- `exceptionally(ex -> value)` runs only after a failure. The next step gets the value of the handler.
- `handle((value, ex) -> result)` runs in the two cases, and one of its two parameters is `null`. The next step gets the result of the handler.
- `whenComplete((value, ex) -> ...)` also runs in the two cases, and it returns nothing. The next step gets the old value or the old failure.
- `exceptionallyCompose(ex -> future)` runs only after a failure. Its function returns a future, and the next step gets the result of that future.

So `whenComplete` is the handler for a log line or a counter. It sees each result, and it changes none. Keep its code safe. In a test on the test Mac, the code of a `whenComplete` threw after a success, and the next step failed with that exception.

`exceptionallyCompose` is to `exceptionally` what `thenCompose` is to `thenApply`. Use it when the replacement is a call that returns a future, such as a second grill or a backup supplier:

@EC@

The JDK has `exceptionallyCompose` from version 12.

Next action: run the box below, and find the one line where the next step fails.""",
 EC=pair('''CompletableFuture<String> steak = grill.cookAsync(order)
        .exceptionallyCompose(ex -> spareGrill.cookAsync(order));   // the replacement is a second call''',
         '''val steak: CompletableFuture<String> = grill.cookAsync(order)
    .exceptionallyCompose { spareGrill.cookAsync(order) }          // the replacement is a second call'''))

# ------------------------------------------------------------------ part 3
S2 = body("""Take the cause before you test the type of an exception in a handler. A handler frequently gets a `CompletionException`, and your exception is its cause.

`CompletionException` is an unchecked exception that `CompletableFuture` puts around a failure. Two rules decide what a handler gets:

- A step threw the exception: a `supplyAsync` task or a `thenApply` function. Then the future keeps it in a `CompletionException`.
- Code completed the future with `completeExceptionally(ex)`. Then the future keeps `ex` as it is, and a handler directly on that future gets `ex`.

One stage later, the second case also gives a `CompletionException`. `orTimeout`, which the next part explains, completes its future in the second way.

`WrapDemo` prints each case. On the test Mac, three runs printed the same six lines:

```text
1. handle() on the supplyAsync future      CompletionException <- IllegalStateException
2. handle() on completeExceptionally       IllegalStateException
3. handle() one stage later                CompletionException <- IllegalStateException
4. handle() after orTimeout                TimeoutException
5. get() throws                            ExecutionException <- IllegalStateException
6. join() throws                           CompletionException <- IllegalStateException
```

Lines 2 and 4 show the exception as it is. Lines 5 and 6 are the two methods that wait: `get()` throws `ExecutionException`, and `join()` throws `CompletionException`.

So `ex instanceof TimeoutException` is correct in one place and wrong one stage later. In a test on the test Mac, it was `true` directly on a future with `orTimeout`, and `false` one stage later. Take the cause first:

@UNWRAP@

The last line passes on a failure that this handler does not know. When a handler throws, the next step fails with that exception. In the test, a later handler got the `IllegalStateException` of the task as the cause.

The `unwrap` method of the lab does the same in a loop, and it also removes an `ExecutionException`. On a future that failed, `exceptionNow()` (JDK 19) returns the exception with no `CompletionException` around it. In a test, it returned the `IllegalStateException` on the future of the task and one stage later.

Next action: do the box below, and write your six lines before you run the demo.""",
 UNWRAP=pair('''.exceptionally(ex -> {
    Throwable cause = (ex instanceof CompletionException && ex.getCause() != null) ? ex.getCause() : ex;
    if (cause instanceof TimeoutException) return lastPrice;
    throw new CompletionException(cause);       // not known here: pass it on
})''',
             '''.exceptionally { ex ->
    val cause = if (ex is CompletionException && ex.cause != null) ex.cause!! else ex
    if (cause is TimeoutException) lastPrice
    else throw CompletionException(cause)       // not known here: pass it on
}'''))

def fig_wrap(wide):
    label = ("Flow in three stages. orTimeout completes the future with a TimeoutException. This future keeps it as it is, so a handler here gets "
             "the TimeoutException. The next stage puts it in a CompletionException, so a handler here gets a CompletionException, and its "
             "cause is the TimeoutException.")
    stages = (("orTimeout", "completes the future"), ("this future", "keeps it as it is"),
              ("the next stage", "adds a wrapper"))
    s = Svg(700, 190, label) if wide else Svg(340, 330, label)
    for i, (t, sub) in enumerate(stages):
        hue = "acc" if i == 2 else "stone"
        if wide:
            x = 10 + i * 240
            s.card(x, 6, 200, 52, t, hue, sub=sub)
            s.text(x + 100, 84 if i == 2 else 118, "the failure" if i == 0 else "a handler here gets", "cap mute")
            if i:
                s.line(x - 34, 32, x - 7, 32, "ln", True)
            ex, ey, ew = x, 98, 200
        else:
            y = 6 + i * 104
            s.card(4, y, 148, 50, t, hue, sub=sub if i else "completes it")
            s.text(250, y + 12, "the failure" if i == 0 else "a handler here gets", "cap sm mute")
            if i:
                s.line(78, y - 48, 78, y - 7, "ln", True)
            ex, ey, ew = 164, y + 20, 172
        if i == 2:
            s.rect(ex, ey, ew, 84, "card lilac", rx=7)
            s.text(ex + ew / 2, ey + 22, "CompletionException", "cap")
            s.card(ex + 8, ey + 34, ew - 16, 40, "TimeoutException", "peach", cls="cap")
        else:
            s.card(ex + 8, ey + (34 if wide else 0), ew - 16, 40, "TimeoutException", "peach", cls="cap")
    return s.svg()

FIG2 = figure("A handler directly on the future gets the exception as it is, and one stage later it gets a `CompletionException`",
              "One failure goes from a future with `orTimeout` to the next stage.",
              fig_wrap(True), fig_wrap(False),
              "Lines 2 to 4 of `WrapDemo` on the test Mac, the same in three runs. A failure that a step threw has the wrapper from the start.")

# ------------------------------------------------------------------ part 4
S3 = body("""Use `orTimeout` to limit the time that the caller waits. It does not stop the call: the call holds its thread until it returns.

The restaurant buys flour, and each supplier has a web service that gives the price of the day. A pool thread makes the call, and the thread waits for the answer. Two methods (JDK 9) put a time limit on a future:

@TIMERS@

Each method changes the future that you call it on, and returns that future. If the future is not complete when the time is over, a timer thread of the JDK completes it. `orTimeout` completes it with a `TimeoutException`, and `completeOnTimeout` completes it with the value that you gave.

`KeepsRunningDemo` gives a call of 600 ms a time limit of 200 ms. On the test Mac, one run printed:

```text
   0 ms  main                                   starts the call
 211 ms  ForkJoinPool.commonPool-delayScheduler the future completed with TimeoutException
 611 ms  io-1                                   the supplier answered, and nobody waits for the answer
 627 ms  main                                   the pool closed
```

The future failed at 211 ms. The call returned at 611 ms, and `io-1` did no other work in that time. In three runs, the future failed at 208 to 214 ms, and the call returned at 608 to 611 ms. The times change with the load of the computer.

Can `cancel(true)` stop the call? With `-Pargs=cancel`, `cancel(true)` returned `true`, and the future completed with a `CancellationException`. The line `interrupted` did not print in three runs, and the call returned at 601 to 611 ms. The API page of `CompletableFuture` gives the reason: the parameter of `cancel` has no effect, because the class does not use interrupts. A `Future` from `submit` knows its thread. A `CompletableFuture` does not.

The handler of the second line ran on the timer thread. On JDK 25, its name is `ForkJoinPool.commonPool-delayScheduler`. JDK 21.0.13 on the same Mac printed `CompletableFutureDelayScheduler`. A plain step after a time limit runs on that thread, so keep the step short.

Next action: run the box below, and find the time between the `TimeoutException` and the answer of the supplier.""",
 TIMERS=pair('''price.orTimeout(300, TimeUnit.MILLISECONDS);                       // fails with TimeoutException
price.completeOnTimeout(lastPrice, 300, TimeUnit.MILLISECONDS);    // completes with a value''',
             '''price.orTimeout(300, TimeUnit.MILLISECONDS)                        // fails with TimeoutException
price.completeOnTimeout(lastPrice, 300, TimeUnit.MILLISECONDS)     // completes with a value'''))

rows3 = [("The caller waits for the future", 0, 211, "sky", "to 211 ms"), ("The call holds the thread io-1", 0, 611, "acc", "to 611 ms")]
rows3p = [("The caller waits", 0, 211, "sky", "to 211 ms"), ("The call holds io-1", 0, 611, "acc", "to 611 ms")]
aria3 = ("Two bars on a time axis. The caller waits for the future from 0 to 211 milliseconds, and then the future fails with a "
         "TimeoutException. The call holds the thread io-1 from 0 to 611 milliseconds.")
FIG3 = figure("The future failed at 211 ms, and the call held the thread `io-1` until 611 ms",
              "A call of 600 ms with `orTimeout(200 ms)`. Each bar starts at the start of the call.",
              spans(True, aria3, rows3, 700, (0, 200, 400, 600)), spans(False, aria3, rows3p, 700, (0, 300, 600)),
              "One run of `KeepsRunningDemo` on the test Mac. Three runs gave 208 to 214 ms for the future, and 608 to 611 ms for the call.")

# ------------------------------------------------------------------ part 5
S4 = body("""Give the call its own time limit, in the client that makes the call. That limit ends the call, and the thread is free for the next task.

`ThreadBackDemo` has a pool of two threads and two suppliers. The suppliers are HTTP servers on your computer: the slow one answers after 1,500 ms, and the fast one answers at once. Each future has `orTimeout(200 ms)`. Two calls go to the slow supplier. After 300 ms, one call goes to the fast supplier. On the test Mac, one run printed:

```text
    0 ms  main                                   starts two calls to the slow supplier
  208 ms  ForkJoinPool.commonPool-delayScheduler slow 1: the future failed with TimeoutException
  208 ms  ForkJoinPool.commonPool-delayScheduler slow 2: the future failed with TimeoutException
  310 ms  main                                   starts one call to the fast supplier
  525 ms  ForkJoinPool.commonPool-delayScheduler fast: the future failed with TimeoutException
 1512 ms  io-2                                   slow 2: the call returned 19.80, the thread is free
 1512 ms  io-1                                   slow 1: the call returned 19.80, the thread is free
 1514 ms  main                                   the pool closed
```

The call to the fast supplier failed with a `TimeoutException`, and nobody asked the fast supplier. The two slow calls held the two threads until 1,512 ms. The third task waited in the queue of the pool, and its time limit ended there. Three runs gave the same lines, with the threads free at 1,509 to 1,515 ms.

One slow supplier can stop a service in this way. Each caller gets its `TimeoutException` in time, and each thread of the pool waits for the slow supplier.

The HTTP client of the JDK takes a time limit on the request:

@HTTP@

With `-Pargs=client`, each request of the demo has a time limit of 150 ms. These are five of its lines:

```text
    0 ms  main                                   starts two calls to the slow supplier
  154 ms  io-1                                   slow 1: the call ended with HttpTimeoutException, the thread is free
  155 ms  io-2                                   slow 2: the call ended with HttpTimeoutException, the thread is free
  310 ms  main                                   starts one call to the fast supplier
  317 ms  io-1                                   fast: the call returned 21.50, the thread is free
```

In three runs, the slow calls ended at 153 to 155 ms, and the fast call returned 4 to 7 ms after its start.

So a call to a different computer needs two time limits. The limit on the future is for the caller. The limit in the client is for the thread. Make the limit of the client the shorter one, as the demo does.

Next action: run the box below in the two modes, and compare the line of the fast supplier.""",
 HTTP=pair('''HttpRequest request = HttpRequest.newBuilder(uri)
        .timeout(Duration.ofMillis(150))    // the call ends after 150 ms, and the thread is free
        .build();''',
           '''val request = HttpRequest.newBuilder(uri)
    .timeout(Duration.ofMillis(150))        // the call ends after 150 ms, and the thread is free
    .build()'''))

def fig_threads(wide):
    """Two groups on one scale in ms. A lane for each pool thread, and a lane for the queue of the pool."""
    label = ("Timeline with two groups of three lanes: io-1, io-2 and the queue. Only orTimeout: slow 1 holds io-1 and slow 2 holds io-2 from 0 to "
             "1,512 milliseconds. The fast call waits in the queue from 310 milliseconds, and fails at 525. With a limit in the client: the slow "
             "calls end at 154 and 155 milliseconds. The fast call starts on io-1 at 310 milliseconds and returns at 317, and the queue is empty.")
    W, k, x0 = (700, 0.385, 72) if wide else (340, 0.174, 56)
    s = Svg(W, 320, label)
    X = lambda t: x0 + t * k
    for g, name in enumerate(("Only orTimeout", "Also a limit in the client")):
        y = g * 146
        s.text(10, y + 16, name, "lbl", "start")
        for i, lane in enumerate(("io-1", "io-2", "queue")):
            s.text(10, y + 45 + i * 36, lane, "cap", "start")
            s.line(X(0), y + 56 + i * 36, X(1600), y + 56 + i * 36, "axis")
        for i in range(2):
            yy = y + 27 + i * 36
            if g:
                s.rect(X(0), yy, (154 + i) * k, 26, "bar stone", rx=3)
            else:
                s.card(X(0), yy, 1512 * k, 26, f"slow {i + 1}, until 1,512 ms", "stone")
        if g:
            s.rect(X(310), y + 27, 6, 26, "bar mint", rx=2)
            s.text(X(310) + 14, y + 45, "fast call returns at 317 ms" if wide else "fast: back at 317 ms", "cap", "start")
            s.text(X(155) + 10, y + 81, "slow calls end at 154 and 155 ms" if wide else "slow: 154 and 155 ms", "cap", "start")
            s.text(X(310) + 14, y + 117, "empty", "cap mute", "start")
        else:
            s.rect(X(310), y + 99, 215 * k, 26, "bar acc", rx=3)
            s.text(X(525) + 10, y + 117, "fast call fails at 525 ms" if wide else "fast: fails at 525 ms", "lbl" if wide else "cap", "start")
    for t in (0, 500, 1000, 1500) if wide else (0, 500, 1000):
        s.text(X(t), 306, f"{t:,} ms" if t else "0", "cap sm mute", "middle" if t else "start")
    return s.svg()

FIG4 = figure("With only `orTimeout`, two slow calls held the two threads, and the fast call failed in the queue",
              "The two threads of the pool and its queue, in milliseconds. The slow supplier answers after 1,500 ms, and the fast one at once.",
              fig_threads(True), fig_threads(False),
              "One run of `ThreadBackDemo` in each mode on the test Mac. Three runs gave 1,509 to 1,515 ms, and 153 to 155 ms with the limit of 150 ms.")

# ------------------------------------------------------------------ part 6
S5 = body("""`allOf` fails when one of its futures fails, and `anyOf` gives the first result, also when that result is a failure. So neither is enough for calls that can fail.

A fan-out sends a number of calls at the same time, and then it collects the answers. The manager wants the price of flour from three suppliers, and buys from the cheapest one. In `FanOutDemo`, the corner shop fails after 50 ms. The market answers 21.50 after 100 ms, and the mill answers 19.80 after 300 ms.

@BOTH@

`allOf` returns a `CompletableFuture<Void>` that completes when all three futures are complete. It carries no result. You read each result from your own future with `join()`, which returns at once then. With `-Pargs=all`, one run on the test Mac printed:

```text
   0 ms  main asks three suppliers
  60 ms  corner fails
 113 ms  market answers 21.50
 308 ms  mill answers 19.80
 310 ms  all: failed with java.lang.IllegalStateException: corner is closed today
```

Two good prices came back, and the request failed. It also failed late. `allOf` waited for the slowest call, and it gave the failure at 309 to 310 ms in three runs.

`anyOf` completes when the first of its futures completes, with the result of that future. With `-Pargs=any`:

```text
   0 ms  main asks three suppliers
  56 ms  corner fails
  59 ms  any: failed with java.lang.IllegalStateException: corner is closed today
 103 ms  market answers 21.50
 312 ms  mill answers 19.80
```

The corner shop was first, with a failure, and `anyOf` gave that failure at 59 to 64 ms in three runs. The other two calls ran to their end, and nobody read their answers. `anyOf` gives the first result, and that is not always the first success. "Go deeper" has a helper for the first success.

Next action: run the box below with `all` and with `any`, and write the time of the result line.""",
 BOTH=pair('''CompletableFuture<Void> all = CompletableFuture.allOf(corner, market, mill);     // complete when all three are
CompletableFuture<Object> any = CompletableFuture.anyOf(corner, market, mill);   // complete when the first one is''',
           '''val all: CompletableFuture<Void> = CompletableFuture.allOf(corner, market, mill)    // complete when all three are
val any: CompletableFuture<Any> = CompletableFuture.anyOf(corner, market, mill)     // complete when the first one is'''))

rows5 = [("Corner shop", 0, 60, "stone", "fails at 60 ms"), ("Market", 0, 113, "sky", "21.50 at 113 ms"),
         ("Mill", 0, 308, "sky", "19.80 at 308 ms"), ("allOf", 0, 310, "acc", "fails at 310 ms")]
aria5 = ("Bars on a time axis. The call to the corner shop fails at 60 milliseconds. The market answers 21.50 at 113 milliseconds. "
         "The mill answers 19.80 at 308 milliseconds. allOf completes at 310 milliseconds, with the failure of the corner shop.")
FIG5 = figure("`allOf` gave the failure of the corner shop only at 310 ms, after the slowest call",
              "Three calls that start together, and the future of `allOf`. Each bar ends when its future completes.",
              spans(True, aria5, rows5, 350, (0, 100, 200, 300)), spans(False, aria5, rows5, 350, (0, 150, 300)),
              "One run of `FanOutDemo` with `all` on the test Mac. Three runs gave 309 to 310 ms. With `any`, the failure came at 59 to 64 ms.")

# ------------------------------------------------------------------ part 7
S6 = body("""Give each call its own time limit, and a `handle` that turns a failure into no answer. Then `allOf` cannot fail, and the next step takes the best of the answers.

@SAFE@

`handle` runs after a success and after a failure. It returns an `Optional` with the price, or an empty `Optional`. With `-Pargs=safe`, the demo uses `safe` with no time limit. On the test Mac, one run printed:

```text
   0 ms  main asks three suppliers
  55 ms  corner fails
 106 ms  market answers 21.50
 310 ms  mill answers 19.80
 315 ms  safe: result 19.80
```

The failure of the corner shop became an empty `Optional`. The result was the lowest price, 19.80 from the mill, at 312 to 316 ms in three runs.

Where does the time limit go? `-Pargs=limit` puts `orTimeout(200 ms)` on each call, before the `handle`. These are its last three lines:

```text
 111 ms  market answers 21.50
 217 ms  limit: result 21.50
 312 ms  mill answers 19.80
```

The mill was too slow, so its call became no answer. The result came at 214 to 217 ms in three runs, with the price of the market. `-Pargs=onelimit` puts one `orTimeout(200 ms)` on the combined future, and the run has these two lines:

```text
 112 ms  market answers 21.50
 208 ms  onelimit: failed with java.util.concurrent.TimeoutException
```

One slow supplier made the full request fail, and the price of the market was lost. So the time limit belongs on each call.

A time limit has a price. With 200 ms, the request got 21.50, and the mill had 19.80. The call to the mill also ran on to 312 ms, because `orTimeout` does not stop a call.

The lab builds this pattern. `QuoteAggregator` asks each supplier, reports each supplier that it skips with the real cause, and returns the lowest price.

Next action: run the box below with `safe`, `limit` and `onelimit`, and write the result line of each run.""",
 SAFE=pair('''/** One call that cannot fail: a failure becomes an empty Optional. */
static CompletableFuture<Optional<BigDecimal>> safe(CompletableFuture<BigDecimal> call) {
    return call.handle((price, ex) -> ex == null ? Optional.of(price) : Optional.<BigDecimal>empty());
}

// each call: its own time limit, and then no failure
lowest(asks.stream().map(f -> safe(f.orTimeout(200, TimeUnit.MILLISECONDS))).toList());''',
           '''/** One call that cannot fail: a failure becomes an empty Optional. */
private fun safe(call: CompletableFuture<BigDecimal>): CompletableFuture<Optional<BigDecimal>> =
    call.handle { price, ex -> if (ex == null) Optional.of(price) else Optional.empty() }

// each call: its own time limit, and then no failure
lowest(asks.map { f -> safe(f.orTimeout(200, TimeUnit.MILLISECONDS)) })'''))

def fan(each):
    """The two suppliers that answer and the request, on one scale in ms. each: the limit is on each call, and not on the request."""
    def draw(s, x, y):
        X = lambda t: x + 64 + t * 0.8
        for i, lane in enumerate(("market", "mill", "request")):
            s.text(x, y + 38 + i * 36, lane, "cap", "start")
            s.line(X(0), y + 49 + i * 36, X(316), y + 49 + i * 36, "axis")
        s.card(X(0), y + 20, 80, 26, "21.50", "sky")
        if each:
            s.rect(X(0), y + 56, 160, 26, "bar stone", rx=3)
            s.rect(X(200), y + 56, 80, 26, "ghost", rx=3)
            s.text(X(100), y + 73, "no answer yet", "cap sm")
        else:
            s.card(X(0), y + 56, 240, 26, "19.80", "stone")
        s.card(X(0), y + 92, (217 if each else 208) * 0.8, 26, "21.50 at 217 ms" if each else "fails at 208 ms", "mint" if each else "acc")
        a, b = (16, 84) if each else (88, 124)
        s.line(X(200), y + a, X(200), y + b, "ln")
        s.text(X(200), y + (10 if each else 139), "limit, 200 ms", "cap sm")
        for t in (0, 100, 200, 300):
            s.text(X(t), y + 160, str(t), "cap sm mute")
    return draw

def fig_fan(wide):
    label = ("Two panels with a lane for the market, the mill and the request, on one scale in milliseconds. The market answers 21.50 after 100, and the mill "
             "19.80 after 300. A limit on each call: the limit of 200 cuts the call to the mill, and the request gives 21.50 at 217. One limit on allOf: "
             "the limit of 200 cuts the request, which fails at 208 with no price.")
    return compare(label, 166, ("A limit on each call", fan(True)), ("One limit on allOf", fan(False)), wide)

FIG6 = figure("A limit on each call cuts only the slow mill, and one limit on `allOf` cuts the full request",
              "Time in milliseconds. In the dashed part, the call to the mill runs on. The corner shop fails in the two versions, and the drawing leaves it out.",
              fig_fan(True), fig_fan(False),
              "The result times are from one run of `FanOutDemo` with `limit` and one with `onelimit`, on the test Mac. Three runs gave 214 to 217 ms and 207 to 214 ms.")

# ------------------------------------------------------------------ the record
L = {
 "id": "exec-07",
 "format": 2,
 "title": "CompletableFuture: errors, timeouts and fan-out",
 "minutes": 70,
 "goal": "By the end, you can handle a failure at the correct step of a `CompletableFuture` pipeline, and find its real cause. You can give each call its time limits, and combine many calls so that one bad call does not fail the request.",
 "before": [
  {"id": "exec-06", "idea": "A `CompletableFuture` takes a next step, and each `then` method returns a new future for the result of that step."},
  {"id": "exec-06", "idea": "A plain step runs on the thread that completes the stage before it."},
  {"id": "exec-04", "idea": "`cancel(true)` on a `Future` from `submit` interrupts the thread that runs the task."}
 ],
 "warmup": {
  "q": "A pool has one thread. A call to a slow supplier takes 600 ms, and the code puts `orTimeout(200, MILLISECONDS)` on its `CompletableFuture`. When is the pool thread free for the next task?",
  "options": ["After about 200 ms: `orTimeout` interrupts the call",
              "After about 200 ms: the pool gives the next task to a new thread",
              "After about 600 ms",
              "Never: a call with a time limit keeps its thread until the pool closes"],
  "answer": 2,
  "why": "In three runs of `KeepsRunningDemo` on the test Mac, the future failed with a `TimeoutException` at 208 to 214 ms. The call returned at 608 to 611 ms, and the thread did no other work in that time. `orTimeout` completes the future, and it does nothing to the call."
 },
 "sections": [
  {"h": "A failure skips each step until a handler", "body": S0, "figure": FIG0,
   "refs": [{"title": "CompletionStage (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/concurrent/CompletionStage.html", "kind": "docs"}],
   "try": {"title": "Move the handler", "minutes": 3,
    "steps": ["Read `ErrorPathDemo`, and write the numbered lines that you expect.",
              "Run the command of the box from the `labs` folder.",
              "Add `-Pargs=early` to the command, and run it again."],
    "code": jv("ErrorPathDemo"),
    "expect": "The first run prints no numbered line, and the result is the apology. With `early`, lines 1, 2 and 3 print, and the result is `table 4 got a plate of the spare steak with pepper sauce`. On the test Mac, three runs of each mode printed the same lines."}},
  {"h": "Four handlers: replace the failure, or only look", "body": S1,
   "no_figure": "Four handlers with the same two properties are a list, and the list and the output block already give them.",
   "try": {"title": "Predict eight lines", "minutes": 3,
    "steps": ["Read `HandlersDemo`. For each handler, write if its function runs after a success.",
              "Run the command of the box, and compare.",
              "Find the one line where the next step fails."],
    "code": jv("HandlersDemo"),
    "expect": "`exceptionally` and `exceptionallyCompose` print `did not run` after a success. `handle` and `whenComplete` run in the two cases. Only the line `whenComplete after a failure` ends with `the next step fails: the steak burned`. Three runs on the test Mac printed the same eight lines."}},
  {"h": "A handler gets a CompletionException, with your exception as its cause", "body": S2, "figure": FIG2,
   "refs": [{"title": "CompletionException (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/concurrent/CompletionException.html", "kind": "docs"}],
   "try": {"title": "Predict six exceptions", "minutes": 4,
    "steps": ["Read `WrapDemo`, and write the exception that you expect for each of its six lines.",
              "Run the command of the box, and compare.",
              "For each wrong line, find who completed the future: a step that threw, or a call of `completeExceptionally`."],
    "code": jv("WrapDemo"),
    "expect": "The six lines of the text. Lines 2 and 4 show the exception as it is, because `completeExceptionally` and `orTimeout` keep it so. Each other handler gets a `CompletionException`. On the test Mac, three runs printed the same lines."}},
  {"h": "A time limit with orTimeout ends the wait, and the call runs on", "body": S3, "figure": FIG3,
   "try": {"title": "See the call run on", "minutes": 3,
    "steps": ["Run `KeepsRunningDemo` with the command of the box, and read the thread of each line.",
              "Write if you expect an interrupt from `cancel(true)`.",
              "Add `-Pargs=cancel` to the command, and run it again."],
    "code": jv("KeepsRunningDemo"),
    "expect": "The future fails after about 210 ms, on the timer thread. The supplier answers after about 610 ms, and the pool closes after that. With `cancel`, `cancel(true)` returns `true`, and the line `interrupted` does not print. On the test Mac, three runs gave 208 to 214 ms and 608 to 611 ms."}},
  {"h": "A time limit in the client gives the thread back", "body": S4, "figure": FIG4,
   "refs": [{"title": "HttpRequest.Builder.timeout (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.net.http/java/net/http/HttpRequest.Builder.html", "kind": "docs"}],
   "try": {"title": "Get the threads back", "minutes": 4,
    "steps": ["Run `ThreadBackDemo` with the command of the box. The run takes about 2 seconds.",
              "Find the line of the fast supplier, and write why it failed.",
              "Add `-Pargs=client` to the command, and run it again."],
    "code": jv("ThreadBackDemo"),
    "expect": "In the first run, the future of the fast call fails with a `TimeoutException` after about 520 ms. The threads are free after about 1,510 ms. With `client`, the slow calls end with `HttpTimeoutException` after about 155 ms, and the fast call returns `21.50`. On the test Mac, three runs gave 1,509 to 1,515 ms, and 153 to 155 ms."}},
  {"h": "One failure decides the result of allOf and anyOf", "body": S5, "figure": FIG5,
   "try": {"title": "One failure of three calls", "minutes": 3,
    "steps": ["Read `FanOutDemo`, and write the result that you expect from `allOf` and from `anyOf`.",
              "Run the command of the box with `-Pargs=all`.",
              "Run it again with `-Pargs=any`, and compare the time of the result line."],
    "code": jv("FanOutDemo"),
    "expect": "With `all`, the result line comes after about 310 ms: `failed with java.lang.IllegalStateException: corner is closed today`. With `any`, the same failure comes after about 60 ms, and the market and the mill still answer after it. On the test Mac, three runs gave 309 to 310 ms and 59 to 64 ms."}},
  {"h": "Make each call unable to fail, then combine", "body": S6, "figure": FIG6,
   "try": {"title": "Where the time limit goes", "minutes": 4,
    "steps": ["Run `FanOutDemo` with `-Pargs=safe`, and write the result.",
              "Run it with `-Pargs=limit`, and then with `-Pargs=onelimit`.",
              "Write which run lost the price of the market."],
    "code": jv("FanOutDemo"),
    "expect": "`safe` gives `result 19.80` after about 315 ms. `limit` gives `result 21.50` after about 215 ms, and the mill answers after it. `onelimit` fails with `TimeoutException` after about 210 ms, so it lost the price of the market. On the test Mac, three runs gave 312 to 316 ms, 214 to 217 ms and 207 to 214 ms."}}
 ],
 "analogy": "A ticket for table 4 goes from station to station in a kitchen. When the grill burns the steak, the cook writes a note on the ticket. Each later station reads the note and passes the ticket on, with no work. At the pass, the counter where the dishes leave the kitchen, a person reads the note and decides what table 4 gets.\n\nThe picture breaks at the time limit. A real manager can walk to a cook who waits on the phone, and tell the cook to stop. A `CompletableFuture` has no way to the thread that makes the call.",
 "in_your_world": "You meet these rules in each service that calls other services for one request. Examples are a price from three suppliers, and a page that needs four back ends. Each such call needs a handler near it, a time limit on its future and a time limit in its client. The HTTP client of the JDK has `HttpRequest.Builder.timeout`. Look for the same setting in each client that you use, such as a database driver or a message client. Then one slow back end cannot take each thread of your pool.",
 "mistake": "The usual mistake is `orTimeout` on the future and no time limit in the client. Each test passes, because the supplier of the test answers fast. When a real supplier is slow, each caller gets its `TimeoutException` in time, and each pool thread waits for that supplier. Then calls to healthy suppliers fail too. Search your code for `orTimeout(`, and check that the call below it has its own time limit.",
 "compare": {
  "title": "A call that cannot fail, in Java and Kotlin",
  "java": {"title": "FanOutDemo.java (the two helpers)", "src": "static CompletableFuture<Optional<BigDecimal>> safe(CompletableFuture<BigDecimal> call) {\n    return call.handle((price, ex) -> ex == null ? Optional.of(price) : Optional.<BigDecimal>empty());\n}\n\nstatic CompletableFuture<BigDecimal> lowest(List<CompletableFuture<Optional<BigDecimal>>> calls) {\n    return CompletableFuture.allOf(calls.toArray(CompletableFuture[]::new))\n            .thenApply(done -> calls.stream().map(CompletableFuture::join).flatMap(Optional::stream)\n                    .min(Comparator.naturalOrder()).orElseThrow());\n}\n"},
  "kotlin": {"title": "FanOutDemo.kt (the two helpers)", "src": "private fun safe(call: CompletableFuture<BigDecimal>): CompletableFuture<Optional<BigDecimal>> =\n    call.handle { price, ex -> if (ex == null) Optional.of(price) else Optional.empty() }\n\nprivate fun lowest(calls: List<CompletableFuture<Optional<BigDecimal>>>): CompletableFuture<BigDecimal> =\n    CompletableFuture.allOf(*calls.toTypedArray())\n        .thenApply { calls.mapNotNull { it.join().orElse(null) }.min() }\n"},
  "note": "The two versions ran on the test Mac. With `safe`, the Java version gave 19.80 after 312 to 316 ms in three runs, and the Kotlin version after 321 ms in one run. The class and its rules are the same from the two languages.\n\nThree details are different in Kotlin. `allOf` takes a Java array, so the list goes in with the spread operator: `*calls.toTypedArray()`. Java needs the type in `Optional.<BigDecimal>empty()`, and Kotlin finds it from the return type of `safe`. And `mapNotNull` with `orElse(null)` takes the place of `flatMap(Optional::stream)`."
 },
 "worked": {
  "title": "Give the price of flour a time limit and a fallback",
  "steps": [
   {"say": "The kitchen gets the price of flour from its main supplier, through a client that returns a `CompletableFuture`. In a test on the test Mac, the supplier did not answer, and a `get` with a limit of one second gave no price. Before you read on, decide what the caller must get after 300 ms.",
    "code": "CompletableFuture<BigDecimal> price(String item) {\n    return supplier.priceAsync(item);     // no time limit\n}", "lang": "java",
    "alt_lang": "kotlin", "alt_code": "fun price(item: String): CompletableFuture<BigDecimal> =\n    supplier.priceAsync(item)             // no time limit"},
   {"say": "Give the call a time limit of 300 ms. Count each failure with `whenComplete`, which changes nothing. Then fall back to a second supplier with `exceptionallyCompose`, because its client also returns a future. The fallback is a new call, so it gets its own time limit.",
    "code": "CompletableFuture<BigDecimal> price(String item) {\n    return supplier.priceAsync(item)\n            .orTimeout(300, TimeUnit.MILLISECONDS)                    // 1. the main call gets 300 ms\n            .whenComplete((p, ex) -> {                                // 2. count, and change nothing\n                if (ex != null) metrics.count(\"price.failed\", unwrap(ex).getClass().getSimpleName());\n            })\n            .exceptionallyCompose(ex -> backup.priceAsync(item)      // 3. a second call as the replacement\n                    .orTimeout(100, TimeUnit.MILLISECONDS));          // 4. its own time limit\n}", "lang": "java",
    "alt_lang": "kotlin", "alt_code": "fun price(item: String): CompletableFuture<BigDecimal> =\n    supplier.priceAsync(item)\n        .orTimeout(300, TimeUnit.MILLISECONDS)                        // 1. the main call gets 300 ms\n        .whenComplete { _, ex ->                                      // 2. count, and change nothing\n            if (ex != null) metrics.count(\"price.failed\", unwrap(ex).javaClass.simpleName)\n        }\n        .exceptionallyCompose {                                       // 3. a second call as the replacement\n            backup.priceAsync(item).orTimeout(100, TimeUnit.MILLISECONDS)   // 4. its own time limit\n        }"},
   {"say": "Why `unwrap` in the counter? `orTimeout` keeps a `TimeoutException` as it is, and a client that throws in a step gives a `CompletionException`. In the test, the counter had the name `TimeoutException` for a supplier that did not answer. It had `IllegalStateException` for a supplier that threw in a `supplyAsync` task. Without `unwrap`, the second name is `CompletionException`, and that name says nothing.", "code": "", "lang": ""},
   {"say": "In the test, the backup answered after 50 ms, and the price came after 362 to 370 ms in three runs. When the backup also did not answer, the caller got a `TimeoutException` after 417 ms. One gap stays: after 300 ms, the first call still holds its connection. Give the request of the client its own time limit.",
    "code": "HttpRequest request = HttpRequest.newBuilder(uri)\n        .timeout(Duration.ofMillis(300))    // 5. the call ends after 300 ms\n        .build();", "lang": "java",
    "alt_lang": "kotlin", "alt_code": "val request = HttpRequest.newBuilder(uri)\n    .timeout(Duration.ofMillis(300))        // 5. the call ends after 300 ms\n    .build()"}
  ]
 },
 "lab": {
  "title": "A price check that skips bad suppliers",
  "minutes": 15,
  "files": [f"{lab}/main/{P}/QuoteAggregator.java", f"{lab}/main/{P}/QuoteProvider.java", f"{lab}/main/{P}/NoQuoteException.java"],
  "run": "./gradlew :executors:test --tests 'workbench.executors.l07.*'",
  "steps": [
   "Run the tests, and read the Javadoc of `QuoteAggregator`. On the test Mac, all seven tests failed before the work.",
   "Write `unwrap` as a loop. It goes to the cause while the exception is a `CompletionException` or an `ExecutionException` with a cause.",
   "Add a private method `ask(QuoteProvider p, String item)` with `supplyAsync` on `io`, then `orTimeout`, then `handle`. After a failure, the `handle` calls `onSkip.accept(p.name(), unwrap(ex))` and returns `Optional.empty()`.",
   "In `best`, call `ask` for each supplier, and give the futures to `allOf`. In a `thenApply` after it, return the lowest `Quote`, or throw `NoQuoteException`.",
   "Run the tests three times, and write the result of each run."
  ],
  "hints": [
   "`orTimeout` takes a `long` and a unit: `orTimeout(timeout.toMillis(), TimeUnit.MILLISECONDS)`. `allOf` takes an array: `asks.toArray(CompletableFuture[]::new)`.",
   "If `skipsFailingProvider` reports a `CompletionException`, `onSkip` got `ex` and not `unwrap(ex)`. If `skipsSlowProvider` fails, the time limit is on the combined future and not on each call.",
   "A `throw new NoQuoteException(item)` in the `thenApply` is enough. The future that `best` returns then fails with it as the cause."
  ],
  "done_when": "All seven tests in `QuoteAggregatorTest` pass in three runs in sequence."
 },
 "drill": {
  "title": "The answers that came in time",
  "minutes": 5,
  "prompt": "Close this page. Write `CompletableFuture<List<String>> allThatAnswered(List<CompletableFuture<String>> calls, long ms)`. Each call gets its own time limit of `ms` milliseconds. The result has the answer of each call that was in time, and it never fails. No thread waits. Then compare your code with the answer.",
  "answer": {"lang": "java", "title": "Answers.java", "src": "static CompletableFuture<List<String>> allThatAnswered(List<CompletableFuture<String>> calls, long ms) {\n    List<CompletableFuture<Optional<String>>> safe = calls.stream()\n            .map(c -> c.orTimeout(ms, TimeUnit.MILLISECONDS)                                      // its own time limit\n                    .handle((v, ex) -> ex == null ? Optional.of(v) : Optional.<String>empty()))   // cannot fail\n            .toList();\n    return CompletableFuture.allOf(safe.toArray(CompletableFuture[]::new))\n            .thenApply(done -> safe.stream().map(CompletableFuture::join).flatMap(Optional::stream).toList());\n}",
   "alt": {"lang": "kotlin", "title": "Answers.kt", "src": "fun allThatAnswered(calls: List<CompletableFuture<String>>, ms: Long): CompletableFuture<List<String>> {\n    val safe = calls.map { c ->\n        c.orTimeout(ms, TimeUnit.MILLISECONDS)                                          // its own time limit\n            .handle { v, ex -> if (ex == null) Optional.of(v) else Optional.empty() }   // cannot fail\n    }\n    return CompletableFuture.allOf(*safe.toTypedArray())\n        .thenApply { safe.mapNotNull { it.join().orElse(null) } }\n}"}}
 },
 "recap": [
  "A failure skips each plain step until a handler, and the steps after the handler run. Put the handler directly after the step that can fail.",
  "`exceptionally` and `handle` replace a failure with a value, `exceptionallyCompose` replaces it with a second call, and `whenComplete` only looks.",
  "A handler frequently gets a `CompletionException`. Take the cause before you test the type.",
  "`orTimeout` and `cancel(true)` end only the wait of the caller. The call holds its thread, so give the client its own time limit.",
  "`allOf` fails when one future fails, and only after the slowest one. `anyOf` gives the first result, also when it is a failure.",
  "For a fan-out, give each call its own time limit and a `handle` that turns a failure into an empty `Optional`. Then combine."
 ],
 "quiz": [
  {"q": "Each step prints its letter: `supplyAsync(task, io).thenApply(A).whenComplete(B).exceptionally(C).thenAccept(D)`. The task throws. Which letters print?",
   "options": ["A, B, C and D", "B, C and D", "Only C and D", "B and C, and then the pipeline fails"],
   "answer": 1,
   "why": "In a test on the test Mac, the run printed B, C and D. `A` did not run, because the stage before it failed. `whenComplete` ran and passed the failure on. `exceptionally` replaced the failure with a value, so `D` ran."},
  {"q": "A price client returns a future with `orTimeout(300, MILLISECONDS)`. Your code adds `.thenApply(this::addTax).exceptionally(ex -> ex instanceof TimeoutException ? lastPrice : fail(ex))`. The supplier does not answer. What does the caller get?",
   "options": ["`lastPrice`, because the handler sees the `TimeoutException` of the time limit",
               "`null`, because a `thenApply` that did not run gives no value to the handler",
               "The result of `fail(ex)`: `ex` is a `CompletionException`",
               "Nothing: `exceptionally` does not run for a failure that comes from a time limit"],
   "answer": 2,
   "why": "One stage after the future with the time limit, the handler gets a `CompletionException` with the `TimeoutException` as its cause. In a test on the test Mac, `ex instanceof TimeoutException` was `true` directly on the future, and `false` one stage later. Take `ex.getCause()` first."},
  {"q": "Supplier calls run on a fixed pool of 2 threads, each with `orTimeout(200, MILLISECONDS)` and no time limit in the HTTP client. Two calls go to a supplier that answers after 1,500 ms. After 300 ms, one call goes to a healthy supplier. What does that third call give?",
   "options": ["The price after about 5 ms, because its future has its own time limit",
               "The price after about 1,500 ms, when one of the two threads is free again",
               "A `TimeoutException`, and nobody asks the healthy supplier",
               "A `RejectedExecutionException`, because the two threads of the pool are busy"],
   "answer": 2,
   "why": "`orTimeout` completes a future and does nothing to the call, so each slow call held its thread for 1,500 ms. In `ThreadBackDemo`, the third task waited in the queue, and its future failed at 512 to 525 ms. The task never started. A time limit in the client gives the threads back."},
  {"q": "Three price calls start at the same time. One fails after 50 ms, one answers after 100 ms, and one answers after 300 ms. When does `allOf` of the three complete, and how?",
   "options": ["After about 300 ms, with the failure", "After about 50 ms, with the failure", "After about 300 ms, with the two prices", "After about 100 ms, with the first price"],
   "answer": 0,
   "why": "`allOf` waits for each of its futures, and it fails if one of them failed. `FanOutDemo` with `all` gave the failure at 309 to 310 ms in three runs. Turn each failure into an empty `Optional` before `allOf`."},
  {"q": "One task sleeps in `Thread.sleep`. It runs one time through `pool.submit(task)` and one time through `CompletableFuture.supplyAsync(task, pool)`. You call `cancel(true)` on the two futures. Which task gets an interrupt?",
   "options": ["The two tasks", "Only the task of `supplyAsync`", "Neither: `cancel` stops only a task that waits in the queue", "Only the task of `submit`"],
   "answer": 3,
   "why": "The `Future` from `submit` knows its thread, and `cancel(true)` interrupts it. `CompletableFuture.cancel` only completes the future with a `CancellationException`. In a test on the test Mac, the task of `submit` got the interrupt, and the task of `supplyAsync` ran to its end. `isCancelled()` was `true` for the two.",
   "from": "exec-04"}
 ],
 "flashcards": [
  {"front": "A step of a pipeline throws. What occurs with the steps after it?", "back": "Each plain step is skipped, and its future fails with the same cause, until a handler. The steps after the handler run."},
  {"front": "Which handler sees a failure and cannot replace it?", "back": "`whenComplete`. It passes the old result or the old failure on. `exceptionally` and `handle` replace a failure with a value."},
  {"front": "A handler on a failed `supplyAsync` future: which exception does it get?", "back": "A `CompletionException`, with the exception of the task as `getCause()`."},
  {"front": "Does `orTimeout` stop the task?", "back": "No. It completes the future with a `TimeoutException`. The task runs on and holds its thread."},
  {"front": "One of three futures fails after 50 ms, and the slowest takes 300 ms. When does `allOf` complete?", "back": "After about 300 ms, with the failure. `allOf` waits for all of its futures."},
  {"front": "What does `anyOf` give when the fastest future fails?", "back": "The failure. `anyOf` completes with the result of the first future that completes."},
  {"front": "When do you use `exceptionallyCompose`?", "back": "When the replacement is a call that returns a future, such as a call to a backup supplier (JDK 12)."}
 ],
 "terms": [
  {"term": "Handler", "plain": "A step that also runs after a failure: `exceptionally`, `handle`, `whenComplete` or `exceptionallyCompose`."},
  {"term": "CompletionException", "plain": "The unchecked exception that `CompletableFuture` puts around the exception of a step."},
  {"term": "orTimeout", "plain": "Completes the future with a `TimeoutException` after a time. The call runs on."},
  {"term": "completeOnTimeout", "plain": "Completes the future with a value that you give after a time. The call runs on."},
  {"term": "Fan-out", "plain": "A number of calls that start at the same time, and one step that collects their answers."},
  {"term": "allOf", "plain": "A future that completes when all of its futures are complete, and fails if one of them failed."},
  {"term": "anyOf", "plain": "A future that completes with the result of the first of its futures, also when that is a failure."}
 ],
 "explain_back": {
  "prompt": "A teammate wrote `allOf(askCorner, askMarket, askMill).orTimeout(500, MILLISECONDS)`, and then the code takes the lowest price. Explain why the request fails when one supplier is closed or slow, and what you change.",
  "answer": "`allOf` fails when one of its futures fails. So one closed supplier fails the request, and only after the slowest supplier answered. The one `orTimeout` on the combined future fails the request when one supplier is slow, and the prices that came are lost. I put `orTimeout` on each call, and then a `handle` that turns a failure into an empty `Optional`. Then `allOf` cannot fail, and the next step takes the lowest price that is present. I also give each HTTP request its own time limit, because `orTimeout` does not stop the call."
 },
 "deeper": {
  "minutes": 8,
  "body": "`anyOf` gives the first result, and you frequently want the first success. Complete a future of your own from each success, and fail it only when each call failed. `complete` returns `false` for each caller after the first one, so the first success decides with no lock:\n\n```java\nstatic <T> CompletableFuture<T> firstSuccess(List<CompletableFuture<T>> calls) {   // calls must not be empty\n    CompletableFuture<T> first = new CompletableFuture<>();\n    AtomicInteger failed = new AtomicInteger();\n    for (CompletableFuture<T> call : calls) {\n        call.whenComplete((value, ex) -> {\n            if (ex == null) first.complete(value);                                   // only the first one counts\n            else if (failed.incrementAndGet() == calls.size()) first.completeExceptionally(ex);\n        });\n    }\n    return first;\n}\n```\n\n```kotlin\nfun <T> firstSuccess(calls: List<CompletableFuture<T>>): CompletableFuture<T> {     // calls must not be empty\n    val first = CompletableFuture<T>()\n    val failed = AtomicInteger()\n    for (call in calls) {\n        call.whenComplete { value, ex ->\n            if (ex == null) first.complete(value)                                    // only the first one counts\n            else if (failed.incrementAndGet() == calls.size) first.completeExceptionally(ex)\n        }\n    }\n    return first\n}\n```\n\nIn a test on the test Mac with the three suppliers of `FanOutDemo`, `firstSuccess` gave 21.50 after 102 to 110 ms in three runs. `anyOf` gave the failure of the corner shop after 55 ms. With two calls that failed, `firstSuccess` failed after the second one, at 108 ms.\n\n`orTimeout` and `completeOnTimeout` change the future that you call them on. If a library gives one cached future to two callers, the time limit of one caller fails the future for the two. In a test, caller A put `orTimeout(100 ms)` on a shared future of 300 ms, and caller B got the `TimeoutException`. With `shared.copy().orTimeout(...)` (JDK 9), only the copy of caller A failed, and caller B got the value.\n\nA task that waits in the queue of the pool does not run after its future is complete. In `ThreadBackDemo`, the third task never called the fast supplier. The source of `CompletableFuture` shows the reason: the task of `supplyAsync` tests if its future still has no result before it calls your code.\n\nAfter a failure, an exception from the code of a `whenComplete` does not replace the failure. In a test, the next step still got the first exception."
 },
 "sources": [
  {"title": "CompletableFuture (Java SE 25 API): orTimeout, completeOnTimeout, cancel, allOf, anyOf", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/concurrent/CompletableFuture.html"},
  {"title": "CompletionStage (Java SE 25 API): exceptionally, handle, whenComplete, exceptionallyCompose", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/concurrent/CompletionStage.html"},
  {"title": "CompletionException (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/concurrent/CompletionException.html"},
  {"title": "HttpRequest.Builder (Java SE 25 API): timeout", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.net.http/java/net/http/HttpRequest.Builder.html"}
 ]
}
# the stage: the lesson in seven steps, at the top of the page (brief/gen/exec07_stage.py)
from exec07_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/exec-07.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
