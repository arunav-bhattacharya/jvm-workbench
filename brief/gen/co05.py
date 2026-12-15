"""Lesson co-05, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/co05.py

Each number and each output in this lesson comes from a run of a lab demo on the test Mac (Apple M2 Max,
12 cores, macOS 27.0, OpenJDK 25.0.5, Kotlin 2.4.21, kotlinx.coroutines 1.11.0). The runs are listed in
brief/retrofit/co-05.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, sequence, figure, tw

lab = "labs/coroutines/src"
P = "kotlin/workbench/coroutines/l05"
J = "java/workbench/coroutines/l05"
read = lambda p: (ROOT / p).read_text()
run = lambda cls: f"./gradlew :coroutines:demo -Pmain=workbench.coroutines.l05.{cls}"
def demo(name):
    """A Kotlin demo Foo.kt (class FooKt) and its Java twin FooJava.java, read from the lab files."""
    return {"lang": "kotlin", "title": f"{name}.kt", "src": read(f"{lab}/demo/{P}/{name}.kt"), "run": run(name + "Kt"),
            "file": f"{lab}/demo/{P}/{name}.kt",
            "alt": {"lang": "java", "title": f"{name}Java.java", "src": read(f"{lab}/demo/{J}/{name}Java.java"),
                    "run": run(name + "Java"), "file": f"{lab}/demo/{J}/{name}Java.java"}}
def pair(kotlin, java):
    """A Kotlin fence and its Java twin, side by side, as the validator expects."""
    return f"```kotlin\n{kotlin}\n```\n\n```java\n{java}\n```"

# Two helpers that the kit (fig2.py) does not have.
def pbars(rows, top, label, accent, ref):
    """Phone bars with a mark. The kit draws the mark as one line through the names of the rows when the
    mark is near the left edge, so this helper draws a short mark next to each bar only. From brief/gen/co04.py."""
    valw = max(tw(r[2], "lbl num") for r in rows)
    span = 340 - 20 - valw - 12
    s = Svg(340, 26 + len(rows) * 46 + 4, label)
    xr = 10 + span * ref[0] / top
    s.text(max(tw(ref[1], "cap sm") / 2 + 4, xr), 13, ref[1], "cap sm mute")
    for i, (name, val, txt, hue) in enumerate(rows):
        y = 26 + i * 46
        s.text(10, y + 15, name, "lbl", "start")
        s.rect(10, y + 20, max(2, span * val / top), 18, "bar " + ("acc" if i == accent else hue), rx=3)
        s.line(xr, y + 19, xr, y + 42, "ln-r")
        s.text(330, y + 34, txt, "lbl num", "end")
    return s.svg()

def lanes(rows, label, wide):
    """Two cases, one below the other: the code, what its first pause does, and the result.
    rows: two lists of three (text, small text, hue). One card has the hue acc."""
    if wide:
        s = Svg(700, 136, label)
        for i, row in enumerate(rows):
            y = 10 + i * 66
            for (x, w), (text, sub, hue) in zip(((10, 250), (290, 190), (510, 180)), row):
                s.card(x, y, w, 50, text, hue, sub=sub)
            s.line(260, y + 25, 284, y + 25, "ln", head=True).line(480, y + 25, 504, y + 25, "ln", head=True)
        return s.svg()
    s = Svg(340, 430, label)
    for i, row in enumerate(rows):
        for j, (text, sub, hue) in enumerate(row):
            y = 6 + i * 218 + j * 70
            s.card(10, y, 320, 48, text, hue, sub=sub)
            if j < 2:
                s.line(170, y + 48, 170, y + 64, "ln", head=True)
    return s.svg()

# ------------------------------------------------------------------ part 1
S0 = """`job.cancel()` only sets a mark on the job. The coroutine stops when it reads that mark, at its next suspension point or check.

A suspension point is a call of a suspend function of the library, such as `delay`, `await`, `join` or `withContext`. Each of these calls reads the job first. If the job has the mark, the call throws `CancellationException`. The exception goes up through the code, each `finally` block runs, and the job ends as cancelled.

`cancel()` does not stop a thread, and it does not wait for the coroutine.

`HearACancel` shows the steps. A cook waits 10 seconds for a soup, in `delay(10_000)`. After 100 ms, the dinner is off, and the main code cancels the cook. The output was the same in three runs on the test Mac (Apple M2 Max, 12 cores, JDK 25, kotlinx.coroutines 1.11.0):

```text
before cancel(): isActive = true, isCancelled = false, isCompleted = false
after cancel():  isActive = false, isCancelled = true, isCompleted = false
cook: delay threw JobCancellationException
cook: it is an IllegalStateException = true
cook: finally runs
after join():    isActive = false, isCancelled = true, isCompleted = true
```

After `cancel()`, the job is cancelled, but it is not completed: the `finally` block did not run yet. `join()` waits for the end of the coroutine. `cancelAndJoin()` makes the two calls in one.

`JobCancellationException` is the subclass of `CancellationException` that the library throws. The fourth line shows that it is an `IllegalStateException`. So a `catch (e: Exception)` catches a cancel, and a later part shows the result.

How fast is the stop? In `CancelABusyLoop`, a coroutine in `delay` stopped 1 to 2 ms after `cancel()`. A loop with no suspension point ran 911 to 1,005 ms more, to its end.

The figure shows the order: `cancel()` sets the mark first, and the coroutine stops when `delay` reads it. A timer of `withTimeout` sets the same mark, and the part on timeouts uses it.

Java has the same idea with a different mark. `Future.cancel(true)` sets the interrupt flag of a thread, and `Thread.sleep` reads that flag and throws `InterruptedException`. A cancel is a mark on a job. An interrupt is a flag on a thread, and `delay` does not read it.

Next action: do the box below, and write the three values of the line `after cancel()` before you run it."""

LABEL0 = ("Three parties: the main code, the job, and the cook in delay. The main code calls cancel(), and the job has isCancelled true and "
          "isCompleted false. The delay of the cook reads the mark on the job, and it gets a CancellationException. The finally block of the cook "
          "runs, and the job has isCompleted true. Then join() returns to the main code.")
PARTIES0 = [("Main code", "sky"), ("The job", "lilac"), (("Cook in delay(10_000)", "Cook: delay"), "mint")]
ROWS0 = [("call", 0, 1, "cancel()"),
         ("note", 1, ("isCancelled = true", "cancelled"), "lilac", ("isCompleted = false", "not completed")),
         ("call*", 2, 1, ("delay reads the mark", "reads the mark")),
         ("reply", 1, 2, ("CancellationException", "exception")),
         ("call", 2, 1, ("finally ran", "finally ran")),
         ("note", 1, ("isCompleted = true", "completed"), "lilac"),
         ("reply", 1, 0, "join() returns")]
FIG0 = figure("cancel() only sets a mark on the job, and the coroutine stops when delay reads the mark",
              "The steps of `HearACancel`, from the top to the bottom. The main code calls `cancel()` after 100 ms.",
              sequence(LABEL0, PARTIES0, ROWS0), sequence(LABEL0, PARTIES0, ROWS0, wide=False),
              "From the output of `HearACancel` on the test Mac, the same in three runs. In `CancelABusyLoop`, the coroutine in `delay` stopped 1 to 2 ms after `cancel()`.")

# ------------------------------------------------------------------ part 2
K_NAIVE = """// wrong: the loop never reads its job
suspend fun countStones(lentils: LongArray, isStone: (Long) -> Boolean): Int {
    var stones = 0
    for (lentil in lentils) if (isStone(lentil)) stones++
    return stones
}"""
J_NAIVE = """// Java equivalent: a loop that never reads the interrupt flag
int countStones(long[] lentils, LongPredicate isStone) {
    int stones = 0;
    for (long lentil : lentils) if (isStone.test(lentil)) stones++;
    return stones;
}"""
K_FIXED = """// correct: one check for each 1,000 lentils
suspend fun countStones(lentils: LongArray, isStone: (Long) -> Boolean): Int {
    val context = currentCoroutineContext()
    var stones = 0
    for ((i, lentil) in lentils.withIndex()) {
        if (i % 1_000 == 0) context.ensureActive()   // throws CancellationException after a cancel
        if (isStone(lentil)) stones++
    }
    return stones
}"""
J_FIXED = """// Java equivalent: read the interrupt flag in the loop
int countStones(long[] lentils, LongPredicate isStone) {
    int stones = 0;
    for (int i = 0; i < lentils.length; i++) {
        if (i % 1_000 == 0 && Thread.currentThread().isInterrupted()) throw new CancellationException();
        if (isStone.test(lentils[i])) stones++;
    }
    return stones;
}"""

S1 = """A loop with no suspension point never reads the mark. Put a check in the loop: `ensureActive()`, `isActive` or `yield()`.

A helper sorts a sack of lentils and counts the small stones in it. The loop is a calculation, and no line of it can pause:

""" + pair(K_NAIVE, J_NAIVE) + """

`CancelABusyLoop` runs loops of this type over 60 million lentils on `Dispatchers.Default`. It cancels each loop 100 ms after the start. One run on the test Mac printed:

```text
waits in delay(10 s)             stopped     1 ms after cancel()
loop with no check               stopped   911 ms after cancel()
while (isActive)                 stopped     0 ms after cancel()
ensureActive() every 1,000       stopped     0 ms after cancel()
ensureActive() every 10,000,000  stopped    69 ms after cancel()
yield() every 1,000              stopped     0 ms after cancel()
```

The loop with no check did not stop. It ended when the sack was empty, 911 to 1,005 ms after the cancel in three runs. Each loop with a check for each 1,000 lentils stopped in 0 ms.

How frequent must the check be? With one check for each 10 million lentils, the loop stopped at its next check, after 67 to 97 ms. The times change with the load of the computer.

The three checks do different things:

- `ensureActive()` throws `CancellationException` if the job has the mark.
- `isActive` is a Boolean, for a loop that ends with no exception: `while (isActive)`.
- `yield()` is a suspension point. It also lets a different coroutine use the thread.

""" + pair(K_FIXED, J_FIXED) + """

Which job does a check read? Inside `launch { }`, `isActive` and `ensureActive()` read the job of that coroutine. A suspend function such as `countStones` has no scope. It reads its context with `currentCoroutineContext()`, one time before the loop.

Java has the same rule. `Future.cancel(true)` sets the interrupt flag, and a loop that does not read the flag goes on. With no check, the Java twin of the demo ran 911 to 1,074 ms after `cancel(true)`. With a check for each 1,000 lentils, it stopped in 0 ms.

Next action: do the box below, and write the time that you expect for each of the six lines."""

rows1 = [("No check", 911, "911 ms", "sky"), ("A check for each 10,000,000", 69, "69 ms", "stone"), ("A check for each 1,000", 0, "0 ms", "mint")]
aria1 = ("Bars: how long a loop over 60 million lentils ran after cancel. With no check: 911 milliseconds, to the end of the loop. "
         "With one check for each 10 million lentils: 69 milliseconds. With one check for each 1,000 lentils: 0 milliseconds.")
FIG1 = figure("The loop with no check ran 911 ms after the cancel, and a check for each 1,000 lentils stopped it in 0 ms",
              "The time from `cancel()` to the end of the coroutine, in milliseconds. Each loop has 60 million steps.",
              bars(rows1, 1000, aria1, accent=0), bars(rows1, 1000, aria1, accent=0, wide=False),
              "One run of `CancelABusyLoop` on the test Mac. Three runs: 911 to 1,005 ms, 67 to 97 ms, and 0 ms. The cancel came 100 ms after the start of each loop.")

# ------------------------------------------------------------------ part 3
K_SWALLOW = """// wrong: runCatching also catches the cancel
repeat(20) {
    runCatching { phoneButcher(); delay(100) }
        .onFailure { e -> println("the call failed: $e") }
}"""
J_SWALLOW = """// Java equivalent: a catch of InterruptedException, and the loop goes on
for (int i = 0; i < 20; i++) {
    try { phoneButcher(); Thread.sleep(100); }
    catch (InterruptedException e) { System.out.println("the call failed: " + e); }
}"""
K_RETHROW = """// correct: the cancel goes on, and a real failure stays in the log
runCatching { phoneButcher(); delay(100) }
    .onFailure { e ->
        if (e is CancellationException) throw e
        println("the call failed: $e")
    }"""
J_RETHROW = """// Java equivalent: set the flag again, and leave the loop
try { phoneButcher(); Thread.sleep(100); }
catch (InterruptedException e) {
    Thread.currentThread().interrupt();
    return;
}"""

S2 = """Do not catch a `CancellationException` and go on. The job keeps its mark, so each later suspension point throws again.

The cook phones the butcher 20 times, one call for each 100 ms, to ask for the order. One failed call must not stop the round, so the code has `runCatching` around each call:

""" + pair(K_SWALLOW, J_SWALLOW) + """

`runCatching` catches each `Throwable`. A `catch (e: Exception)` does the same to a cancel, because `CancellationException` is an `IllegalStateException`.

`SwallowedCancellation` cancels the round after 250 ms, in the third call. One run on the test Mac printed:

```text
runCatching, swallowing:
  calls before cancel: 3, after cancel: 17, cancelAndJoin took 2 ms
```

The round made 17 more calls in 2 ms. Each `delay` threw at once, `runCatching` caught the exception, and the loop went to the next call. In a real log, these are 17 failed calls of a butcher who did nothing wrong.

Why did the `catch` not end the cancel? A cancel is a mark on the job, and a `catch` does not remove a mark.

With the argument `fixed`, the code throws the exception again:

```text
runCatching + rethrow:
  calls before cancel: 3, after cancel: 0, cancelAndJoin took 1 ms
```

""" + pair(K_RETHROW, J_RETHROW) + """

With `try`, put `catch (e: CancellationException) { throw e }` before the general clause. A better fix is a `catch` for the exceptions that you expect, such as `IOException`. Then a cancel never goes into the clause.

The Java twin fails in a different way. `Thread.sleep` clears the interrupt flag when it throws `InterruptedException`. So the next `sleep` waits its full 100 ms. The twin also made 17 more calls, but its shutdown took 1,800 to 1,815 ms. A caught interrupt is gone. A caught cancel stays.

Next action: run the box below in its two modes, and compare the number of calls after the cancel."""

rows2 = [("runCatching with no rethrow", 17, "17 calls", "sky"), ("runCatching with a rethrow", 0, "0 calls", "mint")]
aria2 = ("Bars: calls to the butcher after the cancel of a round of 20 calls. With runCatching and no rethrow: 17 calls. "
         "With runCatching and a rethrow of CancellationException: 0 calls.")
FIG2 = figure("With runCatching, the cancelled round made 17 more calls, and with a rethrow it made none",
              "Calls of the butcher after the cancel, in a round of 20 calls. The cancel came in call 3.",
              bars(rows2, 20, aria2, accent=0, ref=(17, "the calls that were left: 17")),
              pbars(rows2, 20, aria2, 0, (17, "the calls that were left: 17")),
              "From `SwallowedCancellation` on the test Mac, the same counts in three runs. The 17 calls took 2 ms. The Java twin made 17 calls in 1,800 to 1,815 ms.")

# ------------------------------------------------------------------ part 4
K_KEEP = """val ticket = desk.lend("jam-pan")
try {
    waitForTheJam()             // the cancel comes here
} finally {
    desk.giveBack(ticket)       // wrong: a suspend call, so it throws at once
}"""
J_KEEP = """// Java equivalent: with the interrupt flag set, a blocking cleanup call throws at once
String ticket = desk.lend("jam-pan");
try {
    waitForTheJam();
} catch (InterruptedException e) {
    Thread.currentThread().interrupt();   // keep the request for the caller
} finally {
    desk.giveBack(ticket);                // wrong: it blocks, reads the flag and throws
}"""
K_GIVE = """} finally {
    withContext(NonCancellable) { desk.giveBack(ticket) }   // correct: this block ignores the mark
}"""
J_GIVE = """} finally {
    boolean interrupted = Thread.interrupted();           // correct: clear the flag for the cleanup
    try { desk.giveBack(ticket); }
    finally { if (interrupted) Thread.currentThread().interrupt(); }   // and set it again
}"""

S3 = """Put a suspend call of a `finally` block in `withContext(NonCancellable)`. In a cancelled coroutine, each other suspension point throws at once.

The cook makes jam in a large pan from the community kitchen, and the pan must go back in each case. `giveBack` is a phone call of 50 ms to the lending desk, so it is a suspend function:

""" + pair(K_KEEP, J_KEEP) + """

`CleanupAfterCancel` cancels the jam after 100 ms. One run on the test Mac printed:

```text
  borrowed the jam pan on ticket-7
cancel, plain suspend call in finally:
  giving back failed, 1 ms after the cancel: JobCancellationException
  jam job finished, cancelled = true
```

The `finally` block ran. But `giveBack` threw at its first `delay`, and the pan did not go back. With the argument `fixed`, the call is in the wrapper:

""" + pair(K_GIVE, J_GIVE) + """

```text
cancel, giveBack inside withContext(NonCancellable):
  gave back the pan on ticket-7, 60 ms after the cancel
  jam job finished, cancelled = true
```

`NonCancellable` is a job that is always active. Inside the block, a suspension point reads that job, so it does not throw. The call ended 59 to 62 ms after the cancel in three runs. The coroutine stays cancelled: the last line is `cancelled = true` in the two modes.

Three rules for this wrapper:

1. Use it in this form only: in a `finally` block, around the cleanup call. The documentation tells you not to write `launch(NonCancellable)`. Such a coroutine has no parent that waits for it.
2. Keep the cleanup short. Nothing can cancel it, so give a slow call its own timeout.
3. Cleanup that does not pause needs no wrapper. A usual call, such as `close()` on a file, reads no job.

The Java twin has the same problem with the interrupt flag. The blocking `giveBack` threw `InterruptedException` 0 to 1 ms after the interrupt. With the flag cleared for the cleanup, the pan went back after 52 to 59 ms.

Next action: run the box below in its two modes, and find the line about the pan in each output."""

def cleanup(wide):
    label = ("Two cases after a cancel. A plain call of giveBack in finally: its delay throws 1 millisecond after the cancel, and the pan stays. "
             "The same call inside withContext(NonCancellable): its delay waits 50 milliseconds, and the pan is back 60 milliseconds after the cancel. "
             "In the two cases, the job ends as cancelled.")
    rows = [[("A plain call in finally", "desk.giveBack(ticket)", "sky"), ("delay throws at once", "1 ms after the cancel", "stone"),
             ("The pan stays", "the job: cancelled", "stone")],
            [("withContext(NonCancellable)", "around desk.giveBack(ticket)", "acc"), ("delay waits 50 ms", "no exception", "stone"),
             ("The pan is back", "after 60 ms", "mint")]]
    return lanes(rows, label, wide)

FIG3 = figure("In the cancelled coroutine, giveBack threw after 1 ms, and inside NonCancellable it gave the pan back",
              "The cleanup call of the `finally` block, in the two modes of `CleanupAfterCancel`. `giveBack` has one `delay(50)`.",
              cleanup(True), cleanup(False),
              "One run of each mode on the test Mac. Three runs: the plain call failed after 1 ms, and the call in the wrapper ended after 59 to 62 ms.")

# ------------------------------------------------------------------ part 5
K_ORNULL = """val answer = withTimeoutOrNull(300.milliseconds) { bakery.ask("sourdough") }
    ?: "no answer: we bake our own bread\""""
J_ORNULL = """// Java equivalent: a different value when the future is late
String answer = bakery.askAsync("sourdough")
    .completeOnTimeout("no answer: we bake our own bread", 300, TimeUnit.MILLISECONDS)
    .join();"""
K_ERROR = """launch {
    withTimeoutOrNull(100) { bakery.ask("sourdough") }
        ?: error("the bakery did not answer")   // an IllegalStateException: the scope fails
}"""
J_ERROR = """// Java equivalent: join the future, and the timeout comes to the caller as an exception
bakery.askAsync("sourdough")
    .orTimeout(100, TimeUnit.MILLISECONDS)
    .join();   // throws CompletionException with a TimeoutException"""

S4 = """`withTimeout(time) { ... }` starts a timer. When the time ends, the timer cancels the block, and the block stops at its next suspension point.

The two functions give the result in different ways:

- `withTimeout` throws `TimeoutCancellationException`.
- `withTimeoutOrNull` returns `null`.

""" + pair(K_ORNULL, J_ORNULL) + """

The bakery needs 1.5 seconds for an answer, and the cook waits 300 ms. The first two lines of `TimeoutsAndBlocking` use `delay` for the call. One run on the test Mac printed:

```text
withTimeout { delay }                              threw TimeoutCancellationException   after   311 ms
withTimeoutOrNull { delay }                        returned null                        after   309 ms
```

The two calls ended after 302 to 314 ms in three runs.

Use `withTimeoutOrNull` when a timeout is a result that you expect. The reason is the type of the exception: `TimeoutCancellationException` is a `CancellationException`. Inside `launch`, a timeout is then a cancel of that child, and a cancel is not a failure.

`QuietTimeout` shows the effect. A bread order with `withTimeout(100)` runs in `launch`, inside `coroutineScope`, next to a soup of 300 ms:

```text
the soup is ready at 320 ms
coroutineScope returned with no exception at 324 ms
```

The scope did not fail. No line told the caller that the bakery did not answer. To make a failure from a timeout, make an error from the `null`:

""" + pair(K_ERROR, J_ERROR) + """

With the argument `error`, the demo uses this code:

```text
coroutineScope threw IllegalStateException at 119 ms: the bakery did not answer
```

The scope failed after 115 to 121 ms in three runs, and the soup did not print its line. The failed child cancelled the scope, as the lesson on structured concurrency explains.

Next action: run the box below in its two modes, and write which lines you expect."""

def quiet(wide):
    label = ("Two cases of a timeout of 100 milliseconds in a child of coroutineScope. With withTimeout in launch, the child is cancelled, and "
             "the scope returns with no exception at 324 milliseconds. With withTimeoutOrNull and an error for the null, the child fails, and "
             "the scope throws IllegalStateException at 119 milliseconds.")
    rows = [[("withTimeout(100) in launch", "a TimeoutCancellationException", "sky"), ("A cancelled child", "a cancel is no failure", "stone"),
             ("The scope returns", "no exception, 324 ms", "acc")],
            [("withTimeoutOrNull(100)", "?: error(\"...\") in launch", "sky"), ("A failed child", "IllegalStateException", "stone"),
             ("The scope throws", "at 119 ms", "mint")]]
    return lanes(rows, label, wide)

FIG4 = figure("A timeout in launch did not fail its scope: coroutineScope returned with no exception at 324 ms",
              "A bread order with a timeout of 100 ms, as a child of `coroutineScope`, in the two modes of `QuietTimeout`.",
              quiet(True), quiet(False),
              "One run of each mode on the test Mac. Three runs: the scope returned at 310 to 324 ms, after the soup of 300 ms. With `error`, it threw at 115 to 121 ms.")

# ------------------------------------------------------------------ part 6
K_INTERRUPT = """withTimeoutOrNull(300.milliseconds) {
    runInterruptible(Dispatchers.IO) { hotline.ask("sourdough") }   // a cancel interrupts the thread
}"""
J_INTERRUPT = """// Java equivalent: stop the wait after the timeout, and interrupt the worker thread
Future<String> f = io.submit(() -> hotline.ask("sourdough"));
try { return f.get(300, TimeUnit.MILLISECONDS); }
catch (TimeoutException e) { f.cancel(true); return null; }   // interrupts the blocked thread"""

S5 = """A thread in a blocking call is at no suspension point, so a timeout cannot stop it. Put the call in `runInterruptible`, which makes an interrupt from the cancel.

The bakery has an old phone line. Its `ask` blocks the thread until a person answers. The last three lines of `TimeoutsAndBlocking` use `Thread.sleep(1_500)` for that call, with a timeout of 300 ms:

```text
withTimeout { withContext(IO) { sleep } }          threw TimeoutCancellationException   after  1505 ms
withTimeoutOrNull { runInterruptible { sleep } }   returned null                        after   306 ms
withTimeout { sleep }                              returned bread ready                 after  1509 ms
```

In the first line, the timer cancelled the block after 300 ms. But the thread of `Dispatchers.IO` stayed in `sleep`. `withContext` threw only when the call ended, after 1,505 to 1,516 ms in three runs. The caller waited five times its timeout.

The third line has no suspension point at all. The block never read the mark, and `withTimeout` returned its result after 1,501 to 1,509 ms, with no exception.

The second line is the fix. `runInterruptible(dispatcher) { ... }` runs blocking code. When the coroutine is cancelled, the function interrupts the thread, and the caller gets a `CancellationException`:

""" + pair(K_INTERRUPT, J_INTERRUPT) + """

`sleep` threw `InterruptedException`, and the caller had its `null` after 300 to 308 ms.

`runInterruptible` can only interrupt. That helps only if the blocking call listens to an interrupt. `Thread.sleep` listens. A read from a `java.net.Socket` does not.

In `SocketIgnoresInterrupt`, the same code with a socket read returned `null` after 1,522 to 1,550 ms. The read ended at the timeout of the socket itself, which was 1,500 ms. So give a blocking client its own timeout too.

The Java twin shows the same two results. `orTimeout` gave the caller a `TimeoutException` after 316 to 319 ms, but the bakery call ran to its end at 1,510 to 1,517 ms. `Future.get` with a timeout and `cancel(true)` interrupted the call after 301 to 311 ms.

Next action: do the box below, and write the result and the time that you expect for each of the five lines."""

rows5 = [("withContext(IO) { sleep }", 1505, "1,505 ms", "sky"), ("runInterruptible { sleep }", 306, "306 ms", "mint"),
         ("runInterruptible { socket read }", 1529, "1,529 ms", "stone")]
aria5 = ("Bars: how long the caller waited with a timeout of 300 milliseconds and a blocking call of 1,500 milliseconds. "
         "With withContext on Dispatchers.IO around a sleep: 1,505 milliseconds. With runInterruptible around a sleep: 306 milliseconds. "
         "With runInterruptible around a socket read: 1,529 milliseconds.")
FIG5 = figure("With a timeout of 300 ms, the caller of withContext(IO) waited 1,505 ms, and the caller of runInterruptible 306 ms",
              "The time until the caller went on, in milliseconds. The blocking call needs 1,500 ms. The dashed mark is the timeout.",
              bars(rows5, 1600, aria5, accent=0, ref=(300, "the timeout: 300 ms")),
              pbars(rows5, 1600, aria5, 0, (300, "the timeout: 300 ms")),
              "One run of `TimeoutsAndBlocking` and of `SocketIgnoresInterrupt` on the test Mac. Three runs: 1,505 to 1,516 ms, 300 to 308 ms, and 1,522 to 1,550 ms.")

# ------------------------------------------------------------------ the record
L = {
 "id": "co-05",
 "format": 2,
 "title": "Cancellation and timeouts",
 "minutes": 65,
 "goal": "By the end, you can make a loop and a blocking call stop after a cancel, and keep a `catch` away from the `CancellationException`. You can run cleanup that pauses after a cancel, and choose between `withTimeout` and `withTimeoutOrNull`.",
 "before": [
  {"id": "co-03", "idea": "Each coroutine has a job, and a cancel of a job goes down to each of its children."},
  {"id": "co-04", "idea": "A blocking call holds its thread, and `Dispatchers.IO` is the dispatcher for such calls."},
  {"id": "exec-04", "idea": "`Future.cancel(true)` interrupts the thread of a task, and the task must react to the interrupt."}
 ],
 "warmup": {
  "q": "A coroutine on `Dispatchers.Default` runs a loop of 60 million steps, with no suspend call in the loop. The full loop takes about 1 second. A different coroutine calls `cancel()` after 100 ms. When does the loop stop?",
  "options": ["At once: `cancel()` stops the thread of the coroutine", "At the next step: the compiler adds a check to each loop", "After about 900 ms more: at the end of the loop", "Never: the loop then runs with no end"],
  "answer": 2,
  "why": "On the test Mac, the loop with no check in `CancelABusyLoop` stopped 911 to 1,005 ms after `cancel()` in three runs: at its end. `cancel()` only sets a mark on the job. A coroutine reads the mark at a suspension point or a check, and this loop has none. A loop with `ensureActive()` for each 1,000 steps stopped in 0 ms."
 },
 "sections": [
  {"h": "A cancel is a request: a coroutine hears it at a suspension point or a check", "body": S0, "figure": FIG0,
   "refs": [{"title": "Cancellation and timeouts (Kotlin documentation)", "url": "https://kotlinlang.org/docs/cancellation-and-timeouts.html", "kind": "read"}],
   "try": {"title": "Cancel a coroutine that waits", "minutes": 3,
    "steps": ["Read `HearACancel.kt`, and write the three values of the line `after cancel()`.",
              "Run the command of the box from the `labs` folder.",
              "Find the line that shows why `catch (e: Exception)` catches a cancel.",
              "Run the Java twin, and compare `isDone` after `cancel(true)` with `isCompleted`."],
    "code": demo("HearACancel"),
    "expect": "After `cancel()`, the job prints `isActive = false, isCancelled = true, isCompleted = false`. Then `delay` throws `JobCancellationException`, which is an `IllegalStateException`, and the `finally` block runs. After `join()`, `isCompleted` is `true`. The output was the same in three runs on the test Mac.\n\nIn the Java twin, `sleep` throws `InterruptedException`. The `Future` prints `isCancelled = true, isDone = true` directly after `cancel(true)`, also when the task is not at its end. The order of the cook lines and that line changed between runs."}},
  {"h": "A loop with no check runs to its end", "body": S1, "figure": FIG1,
   "refs": [{"title": "ensureActive (kotlinx.coroutines API)", "url": "https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-core/kotlinx.coroutines/ensure-active.html", "kind": "docs"},
            {"title": "yield (kotlinx.coroutines API)", "url": "https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-core/kotlinx.coroutines/yield.html", "kind": "docs"}],
   "try": {"title": "Cancel six coroutines", "minutes": 4,
    "steps": ["Read `CancelABusyLoop.kt`, and write the time that you expect for each of its six lines.",
              "Run the command of the box. The run takes about 2 seconds.",
              "Run it two more times, and compare the line with a check for each 10,000,000 lentils.",
              "Run the Java twin, which uses `Future.cancel(true)` and the interrupt flag."],
    "code": demo("CancelABusyLoop"),
    "expect": "On the test Mac, the coroutine in `delay` stopped after 1 to 2 ms. The loop with no check stopped after 911 to 1,005 ms, at its end. The three loops with a check for each 1,000 lentils stopped after 0 ms. The loop with a check for each 10,000,000 lentils stopped after 67 to 97 ms. Your times can be different: a slow computer needs more time for the full loop.\n\nThe Java twin: 1 to 2 ms in `sleep`, and 911 to 1,074 ms with no check. With `isInterrupted()` for each 1,000 lentils: 0 ms. For each 10,000,000 lentils: 67 to 92 ms."}},
  {"h": "A `catch` that takes the `CancellationException` does not end the cancel", "body": S2, "figure": FIG2,
   "refs": [{"title": "Cancellation is cooperative (Kotlin documentation)", "url": "https://kotlinlang.org/docs/cancellation-and-timeouts.html#cancellation-is-cooperative", "kind": "read"}],
   "try": {"title": "Catch a cancel, and count the calls", "minutes": 4,
    "steps": ["Read `SwallowedCancellation.kt`. Write the number of calls after the cancel, and the time of `cancelAndJoin`.",
              "Run the command of the box.",
              "Add `-Pargs=fixed` to the command, and run it. This mode throws the `CancellationException` again.",
              "Run the Java twin in the two modes, and compare the time of the shutdown."],
    "code": demo("SwallowedCancellation"),
    "expect": "With no rethrow: 3 calls before the cancel and 17 after it, and `cancelAndJoin` took 2 ms on the test Mac. With `fixed`: 0 calls after the cancel, in 1 to 2 ms.\n\nThe Java twin with no fix also made 17 more calls, but its shutdown took 1,800 to 1,815 ms. The `catch` cleared the interrupt flag, so each later `sleep` waited 100 ms. With `fixed`, the twin sets the flag again and returns: 0 calls, in 0 to 2 ms."}},
  {"h": "Cleanup that pauses needs `withContext(NonCancellable)`", "body": S3, "figure": FIG3,
   "refs": [{"title": "NonCancellable (kotlinx.coroutines API)", "url": "https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-core/kotlinx.coroutines/-non-cancellable/", "kind": "docs"}],
   "try": {"title": "Keep the pan, then give it back", "minutes": 3,
    "steps": ["Read `CleanupAfterCancel.kt`, and write if the line `gave back the pan` prints.",
              "Run the command of the box.",
              "Run it with `-Pargs=fixed`, and compare the line about the pan.",
              "Run the Java twin in the two modes."],
    "code": demo("CleanupAfterCancel"),
    "expect": "With no wrapper, the output has `giving back failed, 1 ms after the cancel: JobCancellationException`, and the pan does not go back. With `fixed`, it has `gave back the pan on ticket-7, 60 ms after the cancel`: 59 to 62 ms in three runs on the test Mac. The last line is `jam job finished, cancelled = true` in the two modes.\n\nThe Java twin: `giving back failed, 0 ms after the interrupt: InterruptedException`. With `fixed`, the pan went back after 52 to 59 ms."}},
  {"h": "A timeout is a cancel from a timer", "body": S4, "figure": FIG4,
   "refs": [{"title": "withTimeout (kotlinx.coroutines API)", "url": "https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-core/kotlinx.coroutines/with-timeout.html", "kind": "docs"}],
   "try": {"title": "Lose a timeout, and make it a failure", "minutes": 3,
    "steps": ["Read `QuietTimeout.kt`, and write the lines that you expect with no argument.",
              "Run the command of the box.",
              "Run it with `-Pargs=error`, and write what is different for the soup.",
              "Run the Java twin in the two modes."],
    "code": demo("QuietTimeout"),
    "expect": "With no argument, the soup prints its line at 308 to 320 ms. Then the demo prints `coroutineScope returned with no exception`, at 310 to 324 ms on the test Mac. With `error`, the only line is `coroutineScope threw IllegalStateException at 119 ms: the bakery did not answer` (115 to 121 ms), and the soup prints nothing.\n\nThe Java twin: with no argument, `the caller got no exception`, and `the bread future failed = true`. With `error`, the caller got `TimeoutException` after 118 to 132 ms. In the two modes, the soup printed its line, and the pool closed after about 1,020 ms, because nothing stopped the bakery task."}},
  {"h": "A blocking call does not hear a cancel: use `runInterruptible`", "body": S5, "figure": FIG5,
   "refs": [{"title": "runInterruptible (kotlinx.coroutines API)", "url": "https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-core/kotlinx.coroutines/run-interruptible.html", "kind": "docs"}],
   "try": {"title": "Set a timeout on the bakery in five ways", "minutes": 5,
    "steps": ["Read `TimeoutsAndBlocking.kt`, and write the result and the time that you expect for each line.",
              "Run the command of the box. The run takes about 4 seconds.",
              "Run the Java twin, and compare `orTimeout` with `get` and `cancel(true)`.",
              "Run `./gradlew :coroutines:demo -Pmain=workbench.coroutines.l05.SocketIgnoresInterruptKt`, and read the two times."],
    "code": demo("TimeoutsAndBlocking"),
    "expect": "On the test Mac, the two `delay` lines ended after 302 to 314 ms: one threw, and one returned `null`. The `withContext(IO)` line threw after 1,505 to 1,516 ms. The `runInterruptible` line returned `null` after 300 to 308 ms. The line with only `sleep` returned `bread ready` after 1,501 to 1,509 ms.\n\nIn the Java twin, the caller of `orTimeout` got `TimeoutException` after 316 to 319 ms, and the bakery call ended at 1,510 to 1,517 ms. With `cancel(true)`, the call was interrupted after 301 to 311 ms. `SocketIgnoresInterrupt` printed that the read ended with `SocketTimeoutException` at 1,517 to 1,545 ms, and that the caller got `null` after 1,522 to 1,550 ms."}}
 ],
 "analogy": "A dinner is off. The host does not go to each person in the kitchen. The host leaves a note on the kitchen table: that is `cancel()`. The cook looks at the table between two steps of a recipe, so the cook stops at the next step. A helper sorts a sack of lentils and never looks up. The helper sorts the full sack.\n\nA kitchen timer can leave the same note: that is `withTimeout`. The picture breaks at the phone. A helper who waits on a phone line can put the phone down at each moment. A thread in a blocking call cannot, and `runInterruptible` helps only when the call listens to an interrupt.",
 "in_your_world": "You meet this in each service that stops work: a client closes the connection, a request has a deadline, or the service shuts down. The framework cancels the coroutine of the request. A long calculation with no check then uses a core to its end, for a result that no one reads. A `runCatching` around a suspend call writes failed calls to the log that did not fail. A JDBC call or an old HTTP client under `withTimeout` holds its thread after the timeout, so the client also needs its own timeout.",
 "mistake": "The usual mistake is `runCatching { ... }` or `catch (e: Exception)` around a suspend call, with no rethrow of `CancellationException`. The code is correct until the first cancel. Then the loop goes on in a cancelled coroutine, and each later call fails at once. In `SwallowedCancellation`, that made 17 false failures in 2 ms. Throw the `CancellationException` again, or catch only the exceptions that you expect. The second mistake is a suspend call in `finally` with no `withContext(NonCancellable)`: the cleanup does not run after a cancel.",
 "compare": {
  "title": "Stop a calculation: `Future.cancel(true)` and `Job.cancel()`",
  "java": {"title": "LentilSort.java", "src": "Future<Integer> f = pool.submit(() -> {\n    int stones = 0;\n    for (int i = 0; i < lentils.length; i++) {\n        if (i % 1_000 == 0 && Thread.currentThread().isInterrupted()) {\n            throw new CancellationException(\"stopped at \" + i);   // 1. read the flag\n        }\n        if (isStone(lentils[i])) stones++;\n    }\n    return stones;\n});\n\nf.cancel(true);   // 2. sets the interrupt flag of the worker thread"},
  "kotlin": {"title": "LentilSort.kt", "src": "val job = scope.async(Dispatchers.Default) {\n    var stones = 0\n    for ((i, lentil) in lentils.withIndex()) {\n        if (i % 1_000 == 0) ensureActive()   // 1. throws CancellationException after a cancel\n        if (isStone(lentil)) stones++\n    }\n    stones\n}\n\njob.cancel()   // 2. sets the mark on the job"},
  "note": "The two loops need the same check, one time for each 1,000 lentils. In `CancelABusyLoop` and its Java twin, the two loops with that check stopped in 0 ms. The two loops with no check ran about 900 ms more.\n\nThe difference is the place of the mark. The interrupt of Java is a flag on one thread, and a `catch` of `InterruptedException` clears it. In the Java twin of `SwallowedCancellation`, the loop then ran 1,800 ms more. The cancel of a coroutine is a mark on its job. It goes to each child of the job, and no `catch` removes it. Each suspension point of the library reads it, so most coroutine code needs no check of its own."
 },
 "worked": {
  "title": "Make an oven watcher stop after a cancel",
  "steps": [
   {"say": "The community kitchen shares its ovens. This function books one oven, and then it asks each 5 seconds if the bread is done. After a cancel, the function does not stop, and the oven stays booked. Find the two causes before you read on.",
    "code": "suspend fun waitForBread(loaf: String): Bread {\n    val booking = ovens.book(loaf)\n    try {\n        while (true) {\n            try {\n                val bread = ovens.check(loaf)\n                if (bread.isDone) return bread\n                delay(5.seconds)\n            } catch (e: Exception) {\n                log.warn(\"oven check failed for $loaf\", e)\n            }\n        }\n    } finally {\n        ovens.release(booking)   // a suspend call: a phone call to the community kitchen\n    }\n}", "lang": "kotlin",
    "alt_code": "// Java equivalent, with the same two mistakes\nBread waitForBread(String loaf) {\n    Booking booking = ovens.book(loaf);\n    try {\n        while (true) {\n            try {\n                Bread bread = ovens.check(loaf);\n                if (bread.isDone()) return bread;\n                Thread.sleep(5_000);\n            } catch (Exception e) {              // also catches InterruptedException\n                log.warn(\"oven check failed for {}\", loaf, e);\n            }\n        }\n    } finally {\n        ovens.release(booking);                 // a blocking call\n    }\n}", "alt_lang": "java"},
   {"say": "Cause 1: `catch (e: Exception)` catches the `CancellationException` of `delay`, and the loop goes on. `SwallowedCancellation` measured this effect: 17 more calls after the cancel. Catch only the exception of the oven, and put `delay` after the `try` block.",
    "code": "        while (true) {\n            try {\n                val bread = ovens.check(loaf)\n                if (bread.isDone) return bread\n            } catch (e: OvenException) {        // 1. only the exception that the call can throw\n                log.warn(\"oven check failed for $loaf\", e)\n            }\n            delay(5.seconds)                    //    after the try block: a cancel ends the loop\n        }", "lang": "kotlin",
    "alt_code": "        while (true) {\n            try {\n                Bread bread = ovens.check(loaf);\n                if (bread.isDone()) return bread;\n            } catch (OvenException e) {           // 1. only the exception that the call can throw\n                log.warn(\"oven check failed for {}\", loaf, e);\n            }\n            Thread.sleep(5_000);                  //    the InterruptedException goes to the caller\n        }", "alt_lang": "java"},
   {"say": "Cause 2: `release` is a suspend call in a cancelled coroutine, so it throws at its first pause. In `CleanupAfterCancel`, such a call failed 1 ms after the cancel. Put it in `withContext(NonCancellable)`, with its own timeout, because nothing can cancel this block.",
    "code": "    } finally {\n        // 2. cleanup that pauses: NonCancellable, and a timeout of its own\n        withContext(NonCancellable) {\n            withTimeoutOrNull(2.seconds) { ovens.release(booking) }\n        }\n    }", "lang": "kotlin",
    "alt_code": "    } finally {\n        // 2. clear the flag for the cleanup, and set it again\n        boolean interrupted = Thread.interrupted();\n        try { ovens.release(booking); }\n        finally { if (interrupted) Thread.currentThread().interrupt(); }\n    }", "alt_lang": "java"},
   {"say": "Nothing limits the full wait. The caller gives the limit, and a timeout is a result that the caller expects, so the caller uses `withTimeoutOrNull`.",
    "code": "// 3. the caller sets the time limit\nval bread: Bread? = withTimeoutOrNull(10.minutes) { waitForBread(\"rye\") }\nif (bread == null) bakeFlatbread()", "lang": "kotlin",
    "alt_code": "// 3. the caller sets the time limit\nFuture<Bread> f = pool.submit(() -> waitForBread(\"rye\"));\ntry { serve(f.get(10, TimeUnit.MINUTES)); }\ncatch (TimeoutException e) { f.cancel(true); bakeFlatbread(); }", "alt_lang": "java"},
   {"say": "Check the result: the timeout of step 3 cancels `waitForBread` in `delay`. `delay` throws `TimeoutCancellationException`, which is after the `try` block of the oven check. The `finally` block releases the oven in `NonCancellable`. Then `withTimeoutOrNull` returns `null`.", "code": "", "lang": ""}
  ]
 },
 "lab": {
  "title": "Repair four functions that do not stop after a cancel",
  "minutes": 15,
  "files": [f"{lab}/main/{P}/SortLentils.kt", f"{lab}/main/{P}/SupplierCalls.kt", f"{lab}/main/{P}/BorrowedPot.kt", f"{lab}/main/{P}/BakeryHotline.kt"],
  "run": "./gradlew :coroutines:test --tests 'workbench.coroutines.l05.*'",
  "steps": [
   "Read the four files: each one has one function with a mistake, and a comment that names it. Run the tests: on the test Mac, four of eight failed.",
   "In `SortLentils.kt`, make `countStones` read its job one time for each 1,000 lentils.",
   "In `SupplierCalls.kt`, keep `runCatching`, and throw a `CancellationException` again before the log line.",
   "In `BorrowedPot.kt`, put the `giveBack` call of the `finally` block in `withContext(NonCancellable)`.",
   "In `BakeryHotline.kt`, return `null` after the timeout, and run `ask` in `runInterruptible`. Then run the tests two times."
  ],
  "hints": [
   "`countStones` has no scope. Read the context one time before the loop: `val context = currentCoroutineContext()`, and call `context.ensureActive()` in the loop.",
   "Import `CancellationException` from `kotlin.coroutines.cancellation`. In `onFailure`, the first line is `if (e is CancellationException) throw e`.",
   "`withTimeoutOrNull(timeout) { runInterruptible(Dispatchers.IO) { hotline.ask(bread) } }` returns `null` after the timeout, and it interrupts the thread."
  ],
  "done_when": "All eight tests in `CancellationTest` pass in two runs in sequence."
 },
 "drill": {
  "title": "Write a job that stops and cleans up, from memory",
  "minutes": 5,
  "prompt": "Close this page. Write `suspend fun labelJars(jars: List<Jar>, loan: Loan)`. It runs on `Dispatchers.Default`, and it reads its job one time for each 500 jars. It calls `label(jar)`, which can throw `LabelException`: write that to the log, and go to the next jar. In each case, also after a cancel, it calls the suspend function `loan.giveBack()` for the label printer. Compare your code with the answer.",
  "answer": {"lang": "kotlin", "src": "suspend fun labelJars(jars: List<Jar>, loan: Loan) {\n    try {\n        withContext(Dispatchers.Default) {\n            for ((i, jar) in jars.withIndex()) {\n                if (i % 500 == 0) ensureActive()            // read the job\n                try {\n                    label(jar)\n                } catch (e: LabelException) {               // only the exception that label can throw\n                    log.warn(\"no label for ${jar.id}\", e)\n                }\n            }\n        }\n    } finally {\n        withContext(NonCancellable) { loan.giveBack() }    // cleanup that pauses\n    }\n}",
             "alt": {"lang": "java", "title": "Java equivalent", "src": "// Java equivalent: read the interrupt flag, and clear it for the cleanup\nvoid labelJars(List<Jar> jars, Loan loan) {\n    try {\n        for (int i = 0; i < jars.size(); i++) {\n            if (i % 500 == 0 && Thread.currentThread().isInterrupted()) return;   // read the flag\n            try {\n                label(jars.get(i));\n            } catch (LabelException e) {                                      // only the exception that label can throw\n                log.warn(\"no label for {}\", jars.get(i).id(), e);\n            }\n        }\n    } finally {\n        boolean interrupted = Thread.interrupted();\n        try { loan.giveBack(); }                                              // blocking cleanup\n        finally { if (interrupted) Thread.currentThread().interrupt(); }\n    }\n}"}}
 },
 "recap": [
  "`cancel()` sets a mark on the job. The coroutine reads it at its next suspension point, which throws `CancellationException`, and each `finally` block runs.",
  "A loop with no suspension point runs to its end. Put `ensureActive()`, `isActive` or `yield()` in it, for example one time for each 1,000 steps.",
  "A `catch` does not remove the mark. Throw a `CancellationException` again, or catch only the exceptions that you expect.",
  "In a cancelled coroutine, a suspend call in `finally` throws at once. Put cleanup that pauses in `withContext(NonCancellable)`.",
  "`withTimeout` throws `TimeoutCancellationException`, and `withTimeoutOrNull` returns `null`. In `launch`, a timeout does not fail the scope.",
  "A blocking call does not read the mark. `runInterruptible` interrupts its thread, and that helps only if the call listens to an interrupt."
 ],
 "quiz": [
  {"q": "A report job on `Dispatchers.Default` adds the weights of 60 million jars in a loop of plain function calls. The loop needs about 1 second. After 100 ms, the caller runs `job.cancelAndJoin()`. When does that call return?",
   "options": ["At once, because `cancel()` stops the coroutine", "After the current step of the loop", "After about 900 ms, when the loop ends", "It throws `CancellationException` in the caller"],
   "answer": 2,
   "why": "No line of the loop reads the job, so the loop runs to its end, and `cancelAndJoin` waits for it. In `CancelABusyLoop`, the loop with no check stopped 911 to 1,005 ms after the cancel. With `ensureActive()` for each 1,000 steps, it stopped in 0 ms."},
  {"q": "A coroutine was cancelled in `delay`. Its `finally` block must call the suspend function `desk.giveBack(ticket)`. Which line gives the pan back?",
   "options": ["`try { desk.giveBack(ticket) } catch (e: CancellationException) { }`", "`withContext(NonCancellable) { desk.giveBack(ticket) }`", "`launch(NonCancellable) { desk.giveBack(ticket) }`", "`GlobalScope.launch { desk.giveBack(ticket) }`"],
   "answer": 1,
   "why": "Inside `withContext(NonCancellable)`, a suspension point does not throw, so `giveBack` runs to its end. In `CleanupAfterCancel`, the plain call threw 1 ms after the cancel, and a `catch` around it only hides that. The documentation of `NonCancellable` tells you not to use it with `launch`. A coroutine in `GlobalScope` has no parent that waits for it."},
  {"q": "What does this code print?\n\n```kotlin\ncoroutineScope {\n    launch { withTimeout(100) { delay(1_000) } }\n}\nprintln(\"done\")\n```",
   "options": ["`done`: the scope ends with no exception", "Nothing: `coroutineScope` throws `TimeoutCancellationException`", "`done`, but only after the full 1,000 ms of the `delay`", "Nothing: the program does not end"],
   "answer": 0,
   "why": "`TimeoutCancellationException` is a `CancellationException`, so the child ends as cancelled, and a cancel is not a failure. In `QuietTimeout`, the scope returned with no exception. To make the scope fail, write `withTimeoutOrNull(100) { ... } ?: error(\"timeout\")`: the demo then threw `IllegalStateException` after 115 to 121 ms."},
  {"q": "A service calls a blocking driver: `withTimeout(500) { withContext(Dispatchers.IO) { driver.query(sql) } }`. The query needs 3 seconds, and the driver does not listen to an interrupt. What does the caller get?",
   "options": ["`TimeoutCancellationException` after about 500 ms", "`null` after about 500 ms", "The result of the query after about 3 seconds", "`TimeoutCancellationException` after about 3 seconds"],
   "answer": 3,
   "why": "The timer cancels the block after 500 ms, but the thread stays in the blocking call. `withContext` throws when the call ends. In `TimeoutsAndBlocking`, a timeout of 300 ms around a call of 1,500 ms threw after 1,505 to 1,516 ms. `runInterruptible` helps only for a call that listens to an interrupt, so this driver needs its own timeout."},
  {"q": "A task of an executor waits in `Thread.sleep(5_000)`. A different thread calls `future.cancel(true)`. What occurs in the task?",
   "options": ["Nothing until the sleep ends, and then the task goes on", "`sleep` throws `InterruptedException` at once", "The JVM stops the thread, and no `finally` block runs", "The task ends and returns `null` to the caller"],
   "answer": 1,
   "why": "`cancel(true)` interrupts the worker thread, and `sleep` listens to an interrupt. In the Java twin of `CancelABusyLoop`, a task in `sleep` stopped 1 to 2 ms after `cancel(true)`. The code of the task decides the next step. `runInterruptible` uses the same tool for a coroutine.",
   "from": "exec-04"}
 ],
 "flashcards": [
  {"front": "What does `job.cancel()` do?", "back": "It sets a mark on the job, and returns. The coroutine stops when it reads the mark, at a suspension point or a check."},
  {"front": "What does `delay` do in a cancelled coroutine?", "back": "It throws `CancellationException` at once, and does not wait."},
  {"front": "Which three checks can a loop with no suspend call use?", "back": "`ensureActive()` throws, `isActive` is a Boolean, and `yield()` is a suspension point."},
  {"front": "Why is `runCatching { suspendCall() }` a risk in a loop?", "back": "It catches the `CancellationException`, and the loop goes on in a cancelled coroutine. Throw that exception again."},
  {"front": "How do you call a suspend function in `finally` after a cancel?", "back": "`withContext(NonCancellable) { giveBack() }`"},
  {"front": "What do `withTimeout` and `withTimeoutOrNull` do after the timeout?", "back": "`withTimeout` throws `TimeoutCancellationException`, a `CancellationException`. `withTimeoutOrNull` returns `null`."},
  {"front": "Can `withTimeout` stop a `Thread.sleep(10_000)` in its block?", "back": "No. Put the blocking call in `runInterruptible(Dispatchers.IO) { ... }`, which interrupts the thread."}
 ],
 "terms": [
  {"term": "Cancel", "plain": "A request to stop a coroutine. It is a mark on the job, and the code must read it."},
  {"term": "Suspension point", "plain": "A call of a suspend function, such as `delay`, `await` or `withContext`. The functions of the library read the job there."},
  {"term": "CancellationException", "plain": "The exception that a suspension point throws in a cancelled coroutine. It is an `IllegalStateException`."},
  {"term": "ensureActive()", "plain": "A check for a loop: it throws `CancellationException` if the job is cancelled."},
  {"term": "NonCancellable", "plain": "A job that is always active. `withContext(NonCancellable)` lets cleanup pause after a cancel."},
  {"term": "TimeoutCancellationException", "plain": "The exception of `withTimeout`. It is a `CancellationException`, so a parent sees a cancel and no failure."},
  {"term": "runInterruptible", "plain": "Runs blocking code, and interrupts its thread when the coroutine is cancelled."}
 ],
 "explain_back": {
  "prompt": "A friend put `runCatching` around each call of a round of supplier calls, so that one failed call does not stop the round. After a cancel of the round, the log had 17 failed calls that did not fail. Tell the friend the cause, and the change that you make.",
  "answer": "The cancel set a mark on the job of the round. The call in progress was in a suspension point, which threw `CancellationException`. `runCatching` catches each `Throwable`, so it caught the cancel and wrote a failed call to the log. The `catch` did not remove the mark. So each later call threw at its first suspension point, and the log got one more line for each of them. I keep the error handler for each call, but its first line throws a `CancellationException` again. A better version catches only the exceptions that a phone call can throw. Then a cancel ends the round at the call in progress."
 },
 "deeper": {
  "minutes": 10,
  "body": "`await()` can throw `CancellationException` in two cases, and its [documentation](https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-core/kotlinx.coroutines/-deferred/await.html) names them. In the first case, your coroutine is cancelled. In the second case, the `Deferred` itself ended with a `CancellationException`, and your coroutine is active. The documentation gives a test for a `catch` block: call `currentCoroutineContext().ensureActive()`. It throws only if your coroutine is cancelled. After that line, the exception is the result of the `Deferred`.\n\nThe library also has a prompt cancellation guarantee. The documentation of [`withContext`](https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-core/kotlinx.coroutines/with-context.html) says that a cancel of the caller discards the result of the block. So `val pan = withContext(io) { desk.lendBlocking() }` can lose a pan. Lend and give back inside one block.\n\nA timeout has the same risk. The documentation of [`withTimeout`](https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-core/kotlinx.coroutines/with-timeout.html) says that the cancel can come \"even after the block finishes executing but before the caller gets resumed with the result\". Do not return a resource from the block. Give it back in a `finally` block inside the block.\n\nA flow has the same rule about checks. The documentation of [`cancellable()`](https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-core/kotlinx.coroutines.flow/cancellable.html) says that the `flow { }` builder checks for a cancel at each emission. For other flows, the operator adds that check."
 },
 "sources": [
  {"title": "Cancellation and timeouts (Kotlin documentation)", "url": "https://kotlinlang.org/docs/cancellation-and-timeouts.html"},
  {"title": "withTimeout (kotlinx.coroutines API)", "url": "https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-core/kotlinx.coroutines/with-timeout.html"},
  {"title": "runInterruptible (kotlinx.coroutines API)", "url": "https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-core/kotlinx.coroutines/run-interruptible.html"},
  {"title": "NonCancellable (kotlinx.coroutines API)", "url": "https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-core/kotlinx.coroutines/-non-cancellable/"},
  {"title": "Thread.sleep (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/lang/Thread.html#sleep(long)"}
 ]
}
# the stage: the lesson in six steps, at the top of the page (brief/gen/co05_stage.py)
from co05_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/co-05.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
