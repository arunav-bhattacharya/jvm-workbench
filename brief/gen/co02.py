"""Lesson co-02, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/co02.py

Each number and each output in this lesson comes from a run on the test Mac (Apple M2 Max, 12 cores,
macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21, kotlinx.coroutines 1.11.0). The runs are listed in
brief/retrofit/co-02.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, figure, tw

lab = "labs/coroutines/src"
P = "kotlin/workbench/coroutines/l02"
J = "java/workbench/coroutines/l02"
read = lambda p: (ROOT / p).read_text()
run = lambda cls: f"./gradlew :coroutines:demo -Pmain=workbench.coroutines.l02.{cls}"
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
    mark is near the left edge, so this helper draws a short mark next to each bar only."""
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

def spans(rows, top, label, wide, ref):
    """A timeline: each bar starts and ends at its times. rows: (name, start, end, text, hue). ref: (time, text)
    draws a dashed mark. From brief/gen/conc05.py."""
    valw = max(tw(r[3], "lbl num") for r in rows)
    n = len(rows)
    if wide:
        left = 10 + max(tw(r[0]) for r in rows) + 6
        span = 700 - left - valw - 22
        s = Svg(700, 30 + n * 34 + 8, label)
        xr = left + span * ref[0] / top
        s.line(xr, 22, xr, 30 + n * 34, "ln-r")
        s.text(min(xr, 700 - tw(ref[1], "cap") / 2 - 4), 14, ref[1], "cap mute")
        s.line(left, 30, left, 30 + n * 34, "axis")
        for i, (name, a, b, txt, hue) in enumerate(rows):
            y = 35 + i * 34
            s.text(10, y + 16, name, "lbl", "start")
            s.rect(left + span * a / top, y, max(2, span * (b - a) / top), 24, "bar " + hue, rx=3)
            s.text(690, y + 16, txt, "lbl num", "end")
        return s.svg()
    span = 340 - 20 - valw - 12
    s = Svg(340, 26 + n * 46 + 4, label)
    xr = 10 + span * ref[0] / top
    s.text(min(max(tw(ref[1], "cap sm") / 2 + 4, xr), 340 - tw(ref[1], "cap sm") / 2 - 4), 13, ref[1], "cap sm mute")
    for i, (name, a, b, txt, hue) in enumerate(rows):
        y = 26 + i * 46
        s.text(10, y + 15, name, "lbl", "start")
        s.rect(10 + span * a / top, y + 20, max(2, span * (b - a) / top), 18, "bar " + hue, rx=3)
        s.line(xr, y + 19, xr, y + 42, "ln-r")
        s.text(330, y + 34, txt, "lbl num", "end")
    return s.svg()

# ------------------------------------------------------------------ part 1
K_LAUNCH = """val table: Job = launch { setTable() }   // returns at once
val sauce = makeSauce("onions")          // this line runs during the work of the job
table.join()                             // pause until the table is set"""
J_LAUNCH = """// Java equivalent: start a virtual thread, keep the handle, and join it later
Thread table = Thread.ofVirtual().start(() -> setTable());   // returns at once
String sauce = makeSauce("onions");                          // this line runs during the work of the thread
table.join();                                                // block until the table is set"""

S0 = f"""`launch` starts a coroutine and returns a `Job` at once. Use it for work that gives no result.

{pair(K_LAUNCH, J_LAUNCH)}

A coroutine builder is a function that starts a coroutine. This lesson has four builders: `launch`, `async`, `coroutineScope` and `runBlocking`. They differ in the thing that they return, and in what the caller does during the work.

A `Job` is a handle to one coroutine. It answers `isActive` and `isCompleted`, `join()` waits for the coroutine, and `cancel()` stops it. A `Job` holds no value.

Where can you call `launch`? Only on a scope. A scope is a `CoroutineScope` object: it keeps a record of the coroutines that start in it, and it is their parent. Inside `runBlocking`, inside `coroutineScope` and inside each coroutine, the scope is there as `this`.

When does the block of `launch` run? `launch` gives the block to the dispatcher, the part of the library that gives coroutines to threads, and returns. `runBlocking` runs all its coroutines on one thread. So the new coroutine runs only when the current coroutine pauses or ends.

`LaunchAndAsync` prints seven lines with the letters A to G, all on one thread. On the test Mac (Apple M2 Max, 12 cores, JDK 25, kotlinx.coroutines 1.11.0), three runs printed the same lines:

```text
A: before the builders
B: builders returned, table.isActive=true
C: table: start setting it
D: oven: checking the temperature
E: oven is at 180 degrees
F: table: set
G: table.isCompleted=true
```

B came before C. The two builders only put their blocks into a queue, and the thread still ran the body of `main`. C and D ran when `main` paused in `await`. At line B, the job said `isActive=true`, and its block was not started. A job is active from the moment of its creation until it ends.

Next action: do the box below, and write the order of the seven lines before you run the demo."""

def order(wide):
    label = ("Three rows with the seven printed lines in order, from left to right. The body of main printed A and B. "
             "Then the table job printed C and the oven printed D. Then main printed E, the table job printed F, and main printed G. "
             "B, the line after the two builders, came before C, the first line of the block of launch.")
    lanes = (("body of main", "ABEG"), ("table: launch", "CF"), ("oven: async", "D"))
    if wide:
        s = Svg(700, 166, label)
        for r, (name, letters) in enumerate(lanes):
            y = 14 + r * 44
            s.text(10, y + 21, name, "lbl", "start")
            s.line(170, y + 17, 690, y + 17, "axis")
            for ch in letters:
                i = "ABCDEFG".index(ch)
                s.card(176 + i * 74, y, 62, 34, ch, "acc" if ch == "B" else "sky" if r == 0 else "mint")
        s.text(430, 158, "the order of the printed lines, from left to right", "cap mute")
        return s.svg()
    s = Svg(340, 204, label)
    for r, (name, letters) in enumerate(lanes):
        y = 4 + r * 62
        s.text(10, y + 14, name, "cap mute", "start")
        s.line(10, y + 37, 330, y + 37, "axis")
        for ch in letters:
            i = "ABCDEFG".index(ch)
            s.card(10 + i * 46, y + 22, 40, 30, ch, "acc" if ch == "B" else "sky" if r == 0 else "mint")
    s.text(170, 196, "the order of the lines, left to right", "cap sm mute")
    return s.svg()

FIG0 = figure("Line B, after the two builders, came before line C, the first line of the block",
              "The seven lines of `LaunchAndAsync` in the order of the output. Each row is one coroutine.",
              order(True), order(False),
              "The same order in three runs on the test Mac. All three coroutines ran on the one thread of `runBlocking`.")

# ------------------------------------------------------------------ part 2
K_ALL = """suspend fun allPrices(item: String): List<Price> = coroutineScope {
    val pending = grocers.map { g -> async { g.price(item) } }   // 1. start all three questions
    pending.awaitAll()                                          // 2. then wait for the answers
}"""
J_ALL = """// Java equivalent: blocking calls on virtual threads, all started first, then joined
List<Price> allPrices(String item) {
    List<CompletableFuture<Price>> pending = grocers.stream()
        .map(g -> CompletableFuture.supplyAsync(() -> g.price(item), vthreads))   // 1. start all three questions
        .toList();
    return pending.stream().map(CompletableFuture::join).toList();               // 2. then wait for the answers
}"""
K_EARLY = """// Wrong: each await ends before the next async starts
val a = async { greengrocer.price(item) }.await()   // waits 300 ms here
val b = async { market.price(item) }.await()        // and starts only now"""
J_EARLY = """// Java equivalent of the same mistake: join directly after the start
Price a = CompletableFuture.supplyAsync(() -> greengrocer.price(item), vthreads).join();  // waits 300 ms here
Price b = CompletableFuture.supplyAsync(() -> market.price(item), vthreads).join();       // and starts only now"""

S1 = f"""Start each `async` before you await the first one. Then the waits overlap, and the total is the time of the slowest call.

`async` is `launch` with a result. It starts a coroutine and returns a `Deferred<T>` at once. A `Deferred` is a `Job` that holds a value later. `await()` pauses until the value is ready and returns it. If the coroutine failed, `await()` throws its exception.

A cook asks three grocers for the price of tomatoes. `price(item)` pauses until the grocer answers:

{pair(K_ALL, J_ALL)}

The greengrocer answers after 300 ms, the market after 120 ms, and the farm stand after 200 ms. In sequence, the three calls need 620 ms. `SequentialVsConcurrent` measures the two ways. One run on the test Mac printed:

```text
sequential: [greengrocer:300ms, market:120ms, farm-stand:200ms] in 645 ms
concurrent: [greengrocer:300ms, market:120ms, farm-stand:200ms] in 309 ms
```

Three runs took 637 to 645 ms in sequence, and 309 to 314 ms with `async`. The answers and their order were the same.

The usual mistake is an await that comes too early:

{pair(K_EARLY, J_EARLY)}

This code compiles, and it gives the correct answers. It is also fully sequential. In a test on the test Mac, `concurrent()` with `.await()` directly after each `async` took 641 to 644 ms in three runs.

The overlap is between the start of a `Deferred` and its `await`. `awaitAll()` waits for a list of `Deferred` values, and returns the results in the order of the list.

When do you use `launch` and not `async`? Use `launch` when no code needs the value. An `async` with no `await` hides the purpose of the code.

Next action: run the box below, and write the two times that you expect."""

rows1 = [("In sequence", 645, "645 ms", "stone"), ("All async, then await", 309, "309 ms", "mint"),
         ("await after each async", 641, "641 ms", "sky")]
aria1 = ("Bars: three calls of 300, 120 and 200 milliseconds took 645 milliseconds in sequence, 309 milliseconds when all "
         "three started before the first await, and 641 milliseconds with an await directly after each async.")
FIG1 = figure("With an await directly after each async, the three calls took 641 ms, and not 309 ms",
              "The time for three calls of 300, 120 and 200 ms, in milliseconds. The dashed mark is the slowest call: 300 ms.",
              bars(rows1, 700, aria1, accent=2, ref=(300, "the slowest call: 300 ms")),
              pbars(rows1, 700, aria1, 2, (300, "the slowest call: 300 ms")),
              "One run of each version on the test Mac. Three runs: 637 to 645 ms, 309 to 314 ms, and 641 to 644 ms. Your times will be different.")

# ------------------------------------------------------------------ part 3
K_SCOPE = """suspend fun callAhead() = coroutineScope {
    grocers.forEach { (g, ms) -> launch { ask(g, ms) } }
}   // returns after the slowest grocer answers"""
J_SCOPE = """// Java equivalent: close() of an executor waits for each task that it accepted (JDK 19 and later)
static void callAhead() {
    try (ExecutorService executor = Executors.newVirtualThreadPerTaskExecutor()) {
        GROCERS.forEach(g -> executor.submit(() -> ask(g.getKey(), g.getValue())));
    }   // returns after the slowest grocer answers
}"""

S2 = f"""`coroutineScope` gives a suspend function a scope for its children. It returns only after its block and each coroutine that started in the scope end.

`callAhead` tells each grocer that an order comes later, and it ignores the answers:

{pair(K_SCOPE, J_SCOPE)}

The block ends at once, after three calls of `launch`. `ScopeWaits` runs this function. One run on the test Mac printed:

```text
  market answered after 120 ms
  farm-stand answered after 200 ms
  greengrocer answered after 300 ms
callAhead returned after 313 ms
```

Three runs returned after 307 to 315 ms: the time of the slowest child. During the wait, `coroutineScope` paused, and it did not block. All three children ran on the one thread of `runBlocking` while `callAhead` waited.

What occurs with no `coroutineScope`? With the argument `outer`, the demo starts the same children in the scope of `main`. Then the function printed `callAhead returned after 1 ms`, and the three answers came after that line. The function returned, and its work was still in progress.

This is the promise of `coroutineScope` to each caller: when a suspend function returns, the work that it started is done.

A failure takes the same path. With the argument `fail`, the market throws an exception after 120 ms:

```text
  greengrocer: cancelled
  farm-stand: cancelled
callAhead threw after 142 ms: the market is closed
```

Three runs threw after 131 to 142 ms. The scope cancelled the two other children and waited for them. Then it threw the exception of the market to its caller. The lesson on structured concurrency explains this tree of parents and children.

The Java twin waits in the same way: 319 to 330 ms. It does not cancel. With `fail`, the two other tasks answered, and the method returned after 323 to 327 ms with no exception.

Next action: run the box below in its three modes, and write the time of each return."""

rows2 = [("market", 0, 120, "120 ms", "sky"), ("farm-stand", 0, 200, "200 ms", "sky"), ("greengrocer", 0, 300, "300 ms", "acc")]
aria2 = ("Timeline: the three children of callAhead start at zero. The market ends after 120 milliseconds, the farm stand after "
         "200 milliseconds, and the greengrocer after 300 milliseconds. callAhead returned after 313 milliseconds, after its slowest child.")
FIG2 = figure("callAhead returned after 313 ms, when its slowest child ended",
              "The three children of `callAhead` on one time scale, in milliseconds. The dashed mark is the return of `callAhead`.",
              spans(rows2, 340, aria2, True, (313, "callAhead returns: 313 ms")),
              spans(rows2, 340, aria2, False, (313, "callAhead returns: 313 ms")),
              "One run of `ScopeWaits` on the test Mac. The block of `callAhead` ended at once, and the scope waited for the three children.")

# ------------------------------------------------------------------ part 4
K_BUSY = """private suspend fun price(grocer: String, latencyMs: Long): String {
    val end = System.nanoTime() + latencyMs * 1_000_000
    while (System.nanoTime() < end) { }   // a calculation: it never pauses
    return "$grocer:${latencyMs}ms"
}"""
J_BUSY = """// Java equivalent: the same loop in a blocking method
static String price(String grocer, long latencyMs) {
    long end = System.nanoTime() + latencyMs * 1_000_000;
    while (System.nanoTime() < end) { }   // a calculation: it never blocks
    return grocer + ":" + latencyMs + "ms";
}"""

S3 = f"""`async` on one thread overlaps waits, and it does not overlap calculations. A calculation holds its thread, so three calculations on one thread take the sum of their times.

In a test on the test Mac, `price` in `SequentialVsConcurrent` got a loop in the place of `delay`. The loop calculates for the same number of milliseconds:

{pair(K_BUSY, J_BUSY)}

Three runs printed lines such as:

```text
sequential: [greengrocer:300ms, market:120ms, farm-stand:200ms] in 620 ms
concurrent: [greengrocer:300ms, market:120ms, farm-stand:200ms] in 627 ms
```

The version with `async` took 627 ms in each run: no gain. Why? `runBlocking` has one thread. The first child calculates for 300 ms and never pauses, so the second child cannot start before the first child ends.

A calculation needs a thread of its own. With `async(Dispatchers.Default)`, each child runs on a thread of the pool `Dispatchers.Default`. The same test then took 304 ms in each of three runs. The lesson on dispatchers explains this pool.

Two words help here:

- Concurrent: two pieces of work are in progress in the same period. One thread can do this, if the work pauses.
- Parallel: two pieces of work run at the same instant, on two cores. This needs two threads.

`async` makes work concurrent. Only a dispatcher with more than one thread makes it parallel.

How do you know which case you have? Ask what the call does during its time. A call that waits for a network or for a timer pauses, and `async` on one thread is enough. A call that calculates does not pause.

Next action: do the box below, and compare the two times before and after the dispatcher."""

rows3 = [("In sequence", 620, "620 ms", "stone"), ("async, one thread", 627, "627 ms", "sky"), ("async, Dispatchers.Default", 304, "304 ms", "mint")]
aria3 = ("Bars: three calculations of 300, 120 and 200 milliseconds took 620 milliseconds in sequence, 627 milliseconds with async "
         "on one thread, and 304 milliseconds with async on Dispatchers.Default.")
FIG3 = figure("Three calculations on one thread took 627 ms with async, the same as in sequence",
              "The time for three calculations of 300, 120 and 200 ms, in milliseconds. The dashed mark is the longest one: 300 ms.",
              bars(rows3, 700, aria3, accent=1, ref=(300, "the longest: 300 ms")),
              pbars(rows3, 700, aria3, 1, (300, "the longest: 300 ms")),
              "A copy of `SequentialVsConcurrent` with a loop in the place of `delay`, on the test Mac (12 cores). Three runs: 620 to 621 ms, 627 ms, and 304 ms.")

# ------------------------------------------------------------------ part 5
K_BAD = """suspend fun lookupGood(id: Int): Int {
    delay(200)                   // pauses: the thread runs other coroutines
    return id
}

suspend fun lookupBad(id: Int): Int {
    runBlocking { delay(200) }   // blocks the thread of the caller for 200 ms
    return id
}"""
J_BAD = """// Java equivalent: join() in a pool task blocks a pool thread, the same as runBlocking in suspend code
CompletableFuture<Integer> good = CompletableFuture.supplyAsync(() -> i, pool)
    .thenCompose(RunBlockingTrapJava::lookup);                                           // no thread waits

CompletableFuture<Integer> bad = CompletableFuture.supplyAsync(() -> lookup(i).join(), pool);   // a pool thread waits 200 ms"""

S4 = f"""`runBlocking` blocks its thread until its coroutine and all the children end. Use it in `main` and in tests only.

`runBlocking` is the bridge from usual code into coroutines. It starts a coroutine and runs it on the thread of the caller, in an event loop. An event loop is a queue of pieces of work that one thread runs one at a time.

Never call `runBlocking` in suspend code. `RunBlockingTrap` shows the cost. Eight lookups of 200 ms run on a thread pool with two threads:

{pair(K_BAD, J_BAD)}

On the test Mac, three runs of each version printed lines such as:

```text
8 lookups of 200 ms on 2 threads (delay): 227 ms
8 lookups of 200 ms on 2 threads (runBlocking inside): 859 ms
```

With `delay`, the eight waits overlap: 227 to 236 ms. With `runBlocking` inside, each lookup holds one of the two threads for 200 ms. Eight lookups on two threads need four rounds: 853 to 859 ms.

`runBlocking` has a second problem. It is no suspend function, so it gets no continuation and no context from its caller. It starts a new coroutine with no parent, and a cancel of the caller does not reach the work inside.

A test on the test Mac showed this. `withTimeoutOrNull(50)` returns `null` when its block takes more than 50 ms. Around `delay(200)`, it returned `null` after 53 to 59 ms. Around `runBlocking {{ delay(200) }}`, it returned the value of the block after 203 to 210 ms. The limit did nothing.

What do you write in the place of `runBlocking`? Call the suspend function directly. For more than one call at the same time, use `coroutineScope` with `async`. In a test, use `runTest` of the library kotlinx-coroutines-test. It runs `delay` on a virtual clock, and the task of this lesson uses it.

Next action: run the box below, and calculate the time of the `bad` version before you run it."""

rows4 = [("delay", 227, "227 ms", "mint"), ("runBlocking inside", 859, "859 ms", "sky")]
aria4 = ("Bars: eight lookups of 200 milliseconds on two threads took 227 milliseconds with delay, and 859 milliseconds with "
         "runBlocking inside the suspend function.")
FIG4 = figure("With runBlocking inside, eight lookups on two threads took 859 ms, and not 227 ms",
              "The time for eight lookups of 200 ms on a pool of two threads, in milliseconds. The dashed mark is one lookup: 200 ms.",
              bars(rows4, 900, aria4, accent=1, ref=(200, "one lookup: 200 ms")),
              pbars(rows4, 900, aria4, 1, (200, "one lookup: 200 ms")),
              "One run of each mode of `RunBlockingTrap` on the test Mac. Three runs: 227 to 236 ms, and 853 to 859 ms. Four rounds of 200 ms give 800 ms.")

# ------------------------------------------------------------------ the record
L = {
 "id": "co-02",
 "format": 2,
 "title": "Builders: launch, async, runBlocking, coroutineScope",
 "minutes": 60,
 "goal": "By the end, you can choose the builder for a job: `launch`, `async`, `coroutineScope` or `runBlocking`. You can split one job into calls that run at the same time and take the time of the slowest call.",
 "before": [
  {"id": "co-01", "idea": "`delay` pauses a coroutine and frees its thread, and a blocking call holds the thread."},
  {"id": "exec-06", "idea": "`supplyAsync` starts a task and returns a `CompletableFuture`, and `join()` waits for its result."}
 ],
 "warmup": {
  "q": "Three grocers answer after 300, 120 and 200 ms. The code starts three `async` blocks, one for each grocer, and then calls `awaitAll()`. About how long does it take?",
  "options": ["About 620 ms: the sum of the three", "About 310 ms: the slowest answer", "About 120 ms: the first answer", "About 0 ms, because `async` returns at once"],
  "answer": 1,
  "why": "On the test Mac, three runs of `SequentialVsConcurrent` took 309 to 314 ms with `async`, and 637 to 645 ms in sequence. All three questions are out before the first `await`, so the waits overlap. With `.await()` directly after each `async`, the same code took 641 to 644 ms. Your times will be different."
 },
 "sections": [
  {"h": "`launch` returns a Job at once", "body": S0, "figure": FIG0,
   "try": {"title": "Write the order of seven lines", "minutes": 4,
    "steps": ["Read `LaunchAndAsync.kt`. All its code runs on the one thread of `runBlocking`.",
              "Write the order of the seven lines A to G. The letters are no hint.",
              "Run the command of the box from the `labs` folder, and compare.",
              "For each line that you got wrong, find the suspension point that explains it."],
    "code": demo("LaunchAndAsync"),
    "expect": "A, B, C, D, E, F, G: the same order in three runs on the test Mac. B prints before C, because `launch` and `async` only put their blocks into a queue. C and D run when `main` pauses in `await`. The Java twin prints the same order on an executor with one thread. With no pause in Java, each wait is a callback: `thenAccept`, `thenCompose`."}},
  {"h": "`async` returns a Deferred: start all, then await", "body": S1, "figure": FIG1,
   "refs": [{"title": "Composing suspending functions (Kotlin documentation)", "url": "https://kotlinlang.org/docs/composing-suspending-functions.html", "kind": "docs"}],
   "try": {"title": "Sequential, concurrent, and sequential by mistake", "minutes": 4,
    "steps": ["Read `SequentialVsConcurrent.kt`, and write the two times that you expect.",
              "Run the command of the box.",
              "In `concurrent()`, change the body to `latencies.map { (g, ms) -> async { price(g, ms) }.await() }`. Run the demo again.",
              "Undo the change."],
    "code": demo("SequentialVsConcurrent"),
    "expect": "On the test Mac: 637 to 645 ms in sequence, and 309 to 314 ms with `async` and `awaitAll()`. After the change, `concurrent()` took 641 to 644 ms: each `await` ends before the next `async` starts. The Java twin took 653 to 658 ms and 306 to 316 ms. With `join()` directly after each `supplyAsync`, it took 645 to 649 ms. Your times will be different."}},
  {"h": "`coroutineScope` waits for each child", "body": S2, "figure": FIG2,
   "refs": [{"title": "coroutineScope (kotlinx.coroutines API)", "url": "https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-core/kotlinx.coroutines/coroutine-scope.html", "kind": "docs"}],
   "try": {"title": "See a scope wait, leak and fail", "minutes": 4,
    "steps": ["Read `ScopeWaits.kt`, and write the time at which `callAhead` returns.",
              "Run the command of the box.",
              "Add `-Pargs=outer` to the command, and run it. Find the line that prints first.",
              "Run it with `-Pargs=fail`, and write what the two other grocers print."],
    "code": demo("ScopeWaits"),
    "expect": "With no argument, `callAhead` returns after the slowest grocer: 307 to 315 ms on the test Mac. With `outer`, the line `callAhead returned after 1 ms` prints first, and the three answers come after it. With `fail`, the two other grocers print `cancelled`, and `callAhead` throws after 131 to 142 ms. The Java twin waits also (319 to 330 ms). With `fail`, it cancels nothing: the two other tasks answer, and the method returns after 323 to 327 ms."}},
  {"h": "`async` overlaps waits, and a calculation needs a thread", "body": S3, "figure": FIG3,
   "try": {"title": "Calculate in the place of the wait", "minutes": 5,
    "steps": ["In `price` of `SequentialVsConcurrent.kt`, replace the `delay` line with the two lines of the loop from the text.",
              "Run the demo, and compare the two times.",
              "Change `async {` to `async(Dispatchers.Default) {`, and import `kotlinx.coroutines.Dispatchers`. Run the demo again.",
              "Undo the changes."],
    "code": demo("SequentialVsConcurrent"),
    "expect": "With the loop, the two versions take the same time: 620 to 621 ms and 627 ms on the test Mac. One thread does one calculation at a time. With `Dispatchers.Default`, the version with `async` took 304 ms in each of three runs, because three threads calculated at the same time. A computer with one core gets no gain here."}},
  {"h": "`runBlocking` blocks its thread", "body": S4, "figure": FIG4,
   "refs": [{"title": "runBlocking (kotlinx.coroutines API)", "url": "https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-core/kotlinx.coroutines/run-blocking.html", "kind": "docs"}],
   "try": {"title": "Block a pool of two threads", "minutes": 4,
    "steps": ["Read `RunBlockingTrap.kt`. Eight lookups share a pool of two threads.",
              "Run the command of the box, and write the time.",
              "Calculate the time with `runBlocking` inside each lookup. Then run the command with `-Pargs=bad`."],
    "code": demo("RunBlockingTrap"),
    "expect": "With `delay`: 227 to 236 ms on the test Mac. With `runBlocking` inside: 853 to 859 ms, because eight lookups on two threads run in four rounds of 200 ms. The Java twin shows the same cost for `join()` in a pool task. It took 221 to 225 ms with `thenCompose`, and 830 to 843 ms with `join()`. Your times will be different."}}
 ],
 "analogy": "A cook sends a text message to three shops and asks for the price of tomatoes. If she sends all three messages first, she waits only for the slowest shop. If she sends one message and looks at her phone until the answer comes, the three waits add up. `async` sends a message, and `await` reads the answer. `coroutineScope` is a course of the dinner: the plates go out only when each dish of the course is ready.\n\nThe picture breaks at the work of the cook. A shop does its own work during the wait, but the cook has only two hands. Three dishes that she must chop take the sum of their times.",
 "in_your_world": "You meet this idea in each request handler that needs data from more than one place: a profile, a list of orders and a recommendation. Three calls in sequence add their latencies, and three `async` calls in a `coroutineScope` take the time of the slowest one. The scope also keeps the handler clean: when the handler returns or fails, no call is left in progress. `runBlocking` belongs in `main`, in tests, and in a callback of a library that needs a blocking function. For a calculation, such as the resize of an image, choose a dispatcher with threads for it.",
 "mistake": "The usual mistake is `async { ... }.await()` in one expression, or an `await` in the same `map` that starts the coroutines. The code has `async` in each line, so a reviewer thinks that it is concurrent. A test that checks only the answers passes. The bug shows as latency: the time is the sum of the calls. Keep the `Deferred` values in a list, and call `awaitAll()` after the last start.",
 "compare": {
  "title": "Three prices at the same time: CompletableFuture and async",
  "java": {"title": "PriceCheck.java", "src": "List<Price> allPrices(String item) {\n    List<CompletableFuture<Price>> futures = grocers.stream()\n        .map(g -> CompletableFuture.supplyAsync(() -> g.price(item), ioPool))\n        .toList();\n    return futures.stream()\n        .map(CompletableFuture::join)   // blocks until each one is done\n        .toList();\n}"},
  "kotlin": {"title": "PriceCheck.kt", "src": "suspend fun allPrices(item: String): List<Price> = coroutineScope {\n    grocers.map { g -> async { g.price(item) } }.awaitAll()\n}"},
  "note": "The two versions start three questions and collect the answers in order. In Java, each `supplyAsync` takes a thread of `ioPool` for the full call, and `join` blocks the thread of the caller. In Kotlin, the three children pause during the wait, and the caller pauses too.\n\nThe largest difference is a failure. In `ScopeWaitsJava`, the task of the market failed, the two other tasks ran to their end, and the caller got no exception. In Kotlin, `coroutineScope` cancelled the other children and threw the exception to the caller. Java has an API with the same rule, structured concurrency, and it is a preview API in JDK 25."
 },
 "worked": {
  "title": "Make the screen of a dinner planner concurrent",
  "steps": [
   {"say": "The \"tonight\" screen of a recipe app needs three things. The recipe takes 80 ms, the stock of the pantry 150 ms, and the allergies of the guests 60 ms. The code asks for them in sequence. No call needs the result of a different call, so the full time is a wait. In a test on the test Mac, this version took 305 to 317 ms.",
    "code": "suspend fun tonight(dinnerId: String): Tonight {\n    val recipe = recipes.load(dinnerId)          // 80 ms\n    val stock = pantry.stock(dinnerId)           // 150 ms\n    val allergies = guests.allergies(dinnerId)   // 60 ms\n    return Tonight(recipe, stock, allergies)\n}", "lang": "kotlin",
    "alt_code": "// Java equivalent: three blocking calls in sequence\nTonight tonight(String dinnerId) {\n    Recipe recipe = recipes.load(dinnerId);                 // 80 ms\n    Stock stock = pantry.stock(dinnerId);                   // 150 ms\n    List<Allergy> allergies = guests.allergies(dinnerId);   // 60 ms\n    return new Tonight(recipe, stock, allergies);\n}", "alt_lang": "java"},
   {"say": "Open a scope, start all three calls as children, and then await. The function now takes the time of the pantry call. In the same test, it took 153 to 159 ms.",
    "code": "suspend fun tonight(dinnerId: String): Tonight = coroutineScope {\n    // 1. start each independent call\n    val recipe = async { recipes.load(dinnerId) }\n    val stock = async { pantry.stock(dinnerId) }\n    val allergies = async { guests.allergies(dinnerId) }\n    // 2. collect the answers\n    Tonight(recipe.await(), stock.await(), allergies.await())\n}", "lang": "kotlin",
    "alt_code": "// Java equivalent: start all three on virtual threads, then join\nTonight tonight(String dinnerId) {\n    // 1. start each independent call\n    var recipe = CompletableFuture.supplyAsync(() -> recipes.load(dinnerId), vthreads);\n    var stock = CompletableFuture.supplyAsync(() -> pantry.stock(dinnerId), vthreads);\n    var allergies = CompletableFuture.supplyAsync(() -> guests.allergies(dinnerId), vthreads);\n    // 2. collect the answers\n    return new Tonight(recipe.join(), stock.join(), allergies.join());\n}", "alt_lang": "java"},
   {"say": "A new rule comes: the allergy check needs the ingredients of the recipe. Keep that one dependency inside its own child. The pantry call still runs at the same time as the two other calls. The test took 150 to 161 ms: 80 ms and 60 ms in sequence are less than the 150 ms of the pantry.",
    "code": "    val recipe = async { recipes.load(dinnerId) }\n    val stock = async { pantry.stock(dinnerId) }\n    // 3. a call that depends on a result waits for it inside its own child\n    val allergies = async { guests.allergies(dinnerId, recipe.await().ingredients) }", "lang": "kotlin",
    "alt_code": "    var recipe = CompletableFuture.supplyAsync(() -> recipes.load(dinnerId), vthreads);\n    var stock = CompletableFuture.supplyAsync(() -> pantry.stock(dinnerId), vthreads);\n    // 3. a call that depends on a result runs when the result is there\n    var allergies = recipe.thenApplyAsync(r -> guests.allergies(dinnerId, r.ingredients()), vthreads);", "alt_lang": "java"},
   {"say": "The last check is a failure. In the test, the pantry call threw an exception after 40 ms. `tonight` threw that exception after 58 ms, and the allergy child printed that it was cancelled. No call was left in progress.", "code": "", "lang": ""}
  ]
 },
 "lab": {
  "title": "Ask three grocers at the same time, on a virtual clock",
  "minutes": 15,
  "files": [f"{lab}/main/{P}/Prices.kt", f"{lab}/main/{P}/PriceCheck.kt"],
  "run": "./gradlew :coroutines:test --tests 'workbench.coroutines.l02.*'",
  "steps": [
   "Read `Prices.kt` and the comments of `PriceCheck`. `Grocer.price(item)` pauses for 100 to 300 ms and returns a `Price`.",
   "Run the tests, and read the messages. On the test Mac, four of five tests failed: `allPrices` took 620 ms on the virtual clock, and not 300 ms.",
   "Make `allPrices` concurrent with `coroutineScope`, one `async` for each grocer, and `awaitAll()`. Then write `cheapest` with a call to `allPrices`.",
   "Write `callAhead` with one `launch` for each grocer. Then write `priceList` with one `async` for each item.",
   "Run the tests two times, and write the result of each run."
  ],
  "hints": [
   "The tests run in `runTest`, so `delay` uses a virtual clock that jumps and does not wait. `currentTime` reads that clock. It is exactly 300 when the calls overlap.",
   "`coroutineScope` waits for the children of `launch` too. `callAhead` needs no `join`.",
   "In `priceList`, `async { item to allPrices(item) }` gives a pair for each item. `awaitAll().toMap()` makes the map."
  ],
  "done_when": "All five tests in `PriceCheckTest` pass in two runs in sequence."
 },
 "drill": {
  "title": "Split a job into concurrent calls from memory",
  "minutes": 4,
  "prompt": "Close this page. Write `suspend fun weighAll(items: List<String>, weigh: suspend (String) -> Int): Map<String, Int>`. It weighs all items at the same time and returns when all are done. Then write the one line that makes it sequential by mistake. Compare your code with the answer.",
  "answer": {"lang": "kotlin", "src": "suspend fun weighAll(items: List<String>, weigh: suspend (String) -> Int): Map<String, Int> =\n    coroutineScope {\n        items.map { item -> async { item to weigh(item) } }   // start all\n            .awaitAll()                                       // then wait\n            .toMap()\n    }\n\n// sequential by mistake: each await ends before the next async starts\n// items.map { item -> async { item to weigh(item) }.await() }.toMap()",
             "alt": {"lang": "java", "title": "Java equivalent", "src": "// Java equivalent: start each call on a virtual thread, then join them all\nstatic Map<String, Integer> weighAll(List<String> items, Function<String, Integer> weigh) {\n    try (var vthreads = Executors.newVirtualThreadPerTaskExecutor()) {\n        Map<String, CompletableFuture<Integer>> pending = new LinkedHashMap<>();\n        for (String item : items) {\n            pending.put(item, CompletableFuture.supplyAsync(() -> weigh.apply(item), vthreads));   // start all\n        }\n        Map<String, Integer> result = new LinkedHashMap<>();\n        pending.forEach((item, f) -> result.put(item, f.join()));                               // then wait\n        return result;\n    }\n}\n\n// sequential by mistake: CompletableFuture.supplyAsync(...).join() inside the for loop"}}
 },
 "recap": [
  "`launch` starts a coroutine and returns a `Job` at once. Its block runs when the thread is free.",
  "`async` returns a `Deferred`. Start each `async` first, and then await: the total is the time of the slowest call.",
  "`coroutineScope` returns only after each child ends. If one child fails, it cancels the others and throws the exception.",
  "`async` on one thread overlaps waits only. A calculation needs a dispatcher with more than one thread.",
  "`runBlocking` blocks its thread, and a cancel of the caller does not reach it. Keep it in `main` and in tests."
 ],
 "quiz": [
  {"q": "What does this code print?\n\n```kotlin\nrunBlocking {\n    launch { println(\"X\") }\n    println(\"Y\")\n}\n```",
   "options": ["X, then Y", "Y, then X", "A different order in each run", "Only Y, because the block of `launch` never runs"],
   "answer": 1,
   "why": "`launch` puts its block into the queue of the one thread of `runBlocking` and returns. The thread still runs the outer block, so `Y` prints first. On the test Mac, this code printed Y and then X. `runBlocking` waits for the child before it returns."},
  {"q": "About how long does this code take?\n\n```kotlin\ncoroutineScope {\n    val a = async { delay(300); 1 }\n    val b = async { delay(200); 2 }\n    a.await() + b.await()\n}\n```",
   "options": ["About 200 ms", "About 500 ms", "About 300 ms", "About 0 ms, because `async` returns at once"],
   "answer": 2,
   "why": "The two children start before the first `await`, so the two waits overlap. The total is the longer wait. On the test Mac, this code took 313 ms. 500 ms is the time of the sequential version."},
  {"q": "`askGreengrocer()` takes 300 ms, and `askMarket()` takes 200 ms. How long does this code take?\n\n```kotlin\nval a = async { askGreengrocer() }.await()\nval b = async { askMarket() }.await()\n```",
   "options": ["About 500 ms: each `await` ends before the next `async` starts", "About 300 ms: `async` runs the two calls at the same time", "About 200 ms: the faster call decides", "It does not compile: `await` needs a line of its own"],
   "answer": 0,
   "why": "`.await()` directly after `async` waits for that child before the next line runs. Nothing overlaps. On the test Mac, this form took 523 ms. Keep the two `Deferred` values, and await them after the second start."},
  {"q": "A suspend function must send a text message to two guests at the same time. It needs no answer, but it must return only after the two messages are out. Which code fits?",
   "options": ["`GlobalScope.launch { text(ana) }; GlobalScope.launch { text(ben) }`", "`runBlocking { launch { text(ana) }; launch { text(ben) } }`", "`text(ana); text(ben)`", "`coroutineScope { launch { text(ana) }; launch { text(ben) } }`"],
   "answer": 3,
   "why": "`coroutineScope` with two `launch` children runs the two messages at the same time, and returns only when the two children end. `GlobalScope` returns at once, and the work goes on with no owner. `runBlocking` blocks the thread of the caller. Two plain calls are correct, but they run in sequence."},
  {"q": "`CompletableFuture.allOf(a, b, c)`: `b` fails after 10 ms, and `a` and `c` need one second. When does the `allOf` future complete?",
   "options": ["After about 10 ms, when `b` fails", "After about one second, with the exception of `b`", "After about one second, with a normal result", "Never, because one future failed"],
   "answer": 1,
   "why": "`allOf` completes when all its futures are complete, and it completes with an exception if one of them failed. It cancels nothing. In a test on the test Mac, it completed with the exception of `b` after 1,008 ms. `coroutineScope` fails at once and cancels the other children.",
   "from": "exec-07"}
 ],
 "flashcards": [
  {"front": "What does `launch` return, and when does its block run?", "back": "A `Job`, at once, with no value. The block goes to the dispatcher. On one thread, it runs when the current coroutine pauses or ends."},
  {"front": "What does `async` return?", "back": "A `Deferred<T>`: a `Job` that holds a value later. `await()` pauses until the value is ready, and returns it or throws the failure."},
  {"front": "`val a = async { f() }.await(); val b = async { g() }.await()`: concurrent or sequential?", "back": "Sequential. Each `await` ends before the next `async` starts. Start the two first, and then await."},
  {"front": "When does `coroutineScope { ... }` return?", "back": "After its block and each child that started in it end. If a child fails, it cancels the other children and throws the exception."},
  {"front": "Three children of `async` calculate for 300, 120 and 200 ms on one thread. How long does it take?", "back": "About 620 ms: the sum. `async` overlaps waits only. A calculation needs a dispatcher with more threads, such as `Dispatchers.Default`."},
  {"front": "Where do you use `runBlocking`?", "back": "In `main`, in tests and in a callback that must block. Never in suspend code: it holds the thread, and a cancel of the caller does not reach it."}
 ],
 "terms": [
  {"term": "Coroutine builder", "plain": "A function that starts a coroutine, such as `launch`, `async`, `runBlocking` or `coroutineScope`."},
  {"term": "Job", "plain": "A handle to one coroutine: you can check it, join it and cancel it. It holds no value."},
  {"term": "Deferred", "plain": "A `Job` that holds a result later. `await()` returns the result or throws the failure."},
  {"term": "Scope", "plain": "A `CoroutineScope`: the object on which you call `launch` and `async`. It is the parent of the coroutines that start in it."},
  {"term": "Event loop", "plain": "A queue of pieces of work that one thread runs one at a time. `runBlocking` has one."},
  {"term": "Concurrent", "plain": "Two pieces of work are in progress in the same period. One thread is enough if the work pauses."},
  {"term": "Parallel", "plain": "Two pieces of work run at the same instant, on two cores."}
 ],
 "explain_back": {
  "prompt": "`allPrices` with three `async` calls and `awaitAll()` takes about 300 ms. The same code with `.await()` directly after each `async` takes about 620 ms. Explain the difference to a friend. Use the words \"start\" and \"wait\".",
  "answer": "`async` starts a child coroutine and returns a `Deferred` at once. If I start all three first, the three questions wait for their answers at the same time, and `awaitAll` waits for the slowest one: 300 ms. If I call `.await()` directly after each `async`, I wait for the first answer before I start the second question. Then the three waits run in sequence: 300, 120 and 200 ms give 620 ms. The overlap is only between the start of a `Deferred` and its `await`."
 },
 "deeper": {
  "minutes": 10,
  "body": "A `Job` has a small set of states, and the [documentation of `Job`](https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-core/kotlinx.coroutines/-job/) lists them. A usual job starts in the state Active. In a test on the test Mac, a job said `isActive=true` and `isCompleted=false` directly after `launch`, and `isActive=false` and `isCompleted=true` after `join()`.\n\nA job with `start = CoroutineStart.LAZY` starts in the state New, and runs only after `start()`, `join()` or `await()`. A lazy `async` starts no work until the first `await()`. Use it with care in `coroutineScope`. In a test, a scope with a lazy child that no code started did not return. The child said `isActive=false` and `isCompleted=false`, and a limit of 500 ms ended the wait. The scope waits for each child, also for a child in the state New.\n\nInside `coroutineScope`, `awaitAll()` and `map { it.await() }` fail at the same speed. In a test with children of 300, 50 and 200 ms, the child of 50 ms threw an exception. `awaitAll()` threw after 63 ms, and the `map` form threw after 56 ms. The scope cancels the coroutine that waits, so the place of the failed child in the list does not change the time.\n\nThe Kotlin documentation also warns about functions such as `fun priceAsync() = GlobalScope.async { ... }`. If the caller fails between the start and the `await`, the work goes on with no owner. Write a suspend function, and let the caller decide what runs at the same time."
 },
 "sources": [
  {"title": "Composing suspending functions (Kotlin documentation)", "url": "https://kotlinlang.org/docs/composing-suspending-functions.html"},
  {"title": "Coroutines basics (Kotlin documentation)", "url": "https://kotlinlang.org/docs/coroutines-basics.html"},
  {"title": "coroutineScope (kotlinx.coroutines API)", "url": "https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-core/kotlinx.coroutines/coroutine-scope.html"},
  {"title": "runBlocking (kotlinx.coroutines API)", "url": "https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-core/kotlinx.coroutines/run-blocking.html"},
  {"title": "Job (kotlinx.coroutines API)", "url": "https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-core/kotlinx.coroutines/-job/"}
 ]
}
# the stage: the lesson in five steps, at the top of the page (brief/gen/co02_stage.py)
from co02_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/co-02.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
