"""Lesson co-04, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/co04.py

Each number and each output in this lesson comes from a run of a lab demo on the test Mac (Apple M2 Max,
12 cores, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21, kotlinx.coroutines 1.11.0). The runs are listed in
brief/retrofit/co-04.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, figure, tw

lab = "labs/coroutines/src"
P = "kotlin/workbench/coroutines/l04"
J = "java/workbench/coroutines/l04"
read = lambda p: (ROOT / p).read_text()
run = lambda cls: f"./gradlew :coroutines:demo -Pmain=workbench.coroutines.l04.{cls}"
def demo(name):
    """A Kotlin demo Foo.kt (class FooKt) and its Java twin FooJava.java, read from the lab files."""
    return {"lang": "kotlin", "title": f"{name}.kt", "src": read(f"{lab}/demo/{P}/{name}.kt"), "run": run(name + "Kt"),
            "file": f"{lab}/demo/{P}/{name}.kt",
            "alt": {"lang": "java", "title": f"{name}Java.java", "src": read(f"{lab}/demo/{J}/{name}Java.java"),
                    "run": run(name + "Java"), "file": f"{lab}/demo/{J}/{name}Java.java"}}
def pair(kotlin, java):
    """A Kotlin fence and its Java twin, side by side, as the validator expects."""
    return f"```kotlin\n{kotlin}\n```\n\n```java\n{java}\n```"

# A helper that the kit (fig2.py) does not have.
def pbars(rows, top, label, accent, ref=None):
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

# ------------------------------------------------------------------ part 1
K_CARD = """suspend fun printCard(dish: String): ByteArray {
    val steps = withContext(Dispatchers.IO) { book.loadSteps(dish) }   // a blocking database call
    return withContext(Dispatchers.Default) { printer.render(steps) }  // a long calculation
}"""
J_CARD = """// Java equivalent: CompletableFuture stages, each with its own executor
CompletableFuture<byte[]> printCard(String dish) {
    return CompletableFuture.supplyAsync(() -> book.loadSteps(dish), ioPool)  // a blocking database call
        .thenApplyAsync(printer::render, cpuPool);                            // a long calculation
}"""

S0 = """The dispatcher in the context of a coroutine chooses the thread that runs it. `withContext` moves one block to a different dispatcher, and then gives the result to the caller.

The library has four dispatchers:

- `Dispatchers.Default` is a pool with one thread for each core, and two threads at minimum. `launch` and `async` use it when the context has no dispatcher.
- `Dispatchers.IO` is for calls that block a thread, such as a database driver. Its limit is 64 calls at the same time.
- `Dispatchers.Main` is the thread that draws the screen of a desktop app or an Android app.
- `Dispatchers.Unconfined` has no thread. The coroutine starts on the thread of the caller, and the documentation tells you not to use it in usual code.

`runBlocking` is different: it runs its coroutine on the thread that called it.

A recipe card needs two steps. The first step reads the recipe from a database with a driver that blocks. The second step is a long calculation:

""" + pair(K_CARD, J_CARD) + """

`withContext` pauses the caller, and runs the block on the other dispatcher. Then the caller goes on, on its own dispatcher, with the result of the block. The code still reads from top to bottom. `withContext` is also a scope: it waits for the children that start in its block.

`WhereDoesItRun` prints the thread for each dispatcher. It sets the debug mode of the library, which adds the name of the coroutine to the name of the thread. One run on the test Mac (Apple M2 Max, 12 cores, JDK 25, kotlinx.coroutines 1.11.0) printed these first lines:

```text
runBlocking           Thread[#3,main @dinner#1,5,main]
Default               Thread[#22,DefaultDispatcher-worker-1 @dinner#1,5,main]
IO                    Thread[#22,DefaultDispatcher-worker-1 @dinner#1,5,main]
Unconfined, before    Thread[#3,main @dinner#1,5,main]
Unconfined, after     Thread[#24,kotlinx.coroutines.DefaultExecutor @dinner#1,5,main]
Main                  IllegalStateException: Dispatchers.Main was accessed when [...]
```

Default and IO printed the same thread. In ten runs, IO printed the thread of Default six times, and `DefaultDispatcher-worker-2` four times. The two dispatchers share one pool of threads, and the next part explains the reason.

Unconfined started on `main`. After its `delay`, it went on with the thread that ended the `delay`. That was the timer thread `DefaultExecutor` in eight of ten runs, and `main` in two. A lab program has no screen, so `Dispatchers.Main` threw an exception.

Next action: do the box below, and write the thread that you expect for each line."""

def threads(wide):
    label = ("Which thread ran each line of the demo. runBlocking ran on the thread main. Unconfined ran on main before its delay, "
             "and on the timer thread DefaultExecutor after it. Default and IO ran on the same thread, DefaultDispatcher-worker-1.")
    if wide:
        s = Svg(700, 222, label)
        left = (("runBlocking", None), ("Unconfined", "before and after delay"), ("Default", None), ("IO", None))
        for i, (name, sub) in enumerate(left):
            s.card(10, 8 + i * 54, 200, 40, name, "sky", sub=sub)
        s.card(440, 35, 250, 40, "main", "stone")
        s.card(440, 89, 250, 40, "DefaultExecutor", "stone", sub="the timer thread")
        s.card(440, 156, 250, 40, "DefaultDispatcher-worker-1", "acc")
        for (y1, y2, cls) in ((28, 50, "ln"), (78, 60, "ln"), (86, 109, "ln-r"), (136, 170, "ln"), (190, 182, "ln")):
            s.line(210, y1, 434, y2, cls, head=True)
        return s.svg()
    s = Svg(340, 178, label)
    s.card(10, 6, 320, 48, "main", "stone", sub="runBlocking, Unconfined before the delay")
    s.card(10, 64, 320, 48, "DefaultExecutor", "stone", sub="Unconfined after the delay")
    s.card(10, 122, 320, 48, "DefaultDispatcher-worker-1", "acc", sub="Default and IO")
    return s.svg()

FIG0 = figure("Default and IO ran on the same thread of one pool, and Unconfined changed its thread",
              "The dispatcher of each line of `WhereDoesItRun`, and the thread that the line printed. A dashed arrow is the line after the `delay`.",
              threads(True), threads(False),
              "One run on the test Mac. In ten runs, IO printed the thread of Default six times, and a second thread of the same pool four times.")

# ------------------------------------------------------------------ part 2
K_BLOCK = """repeat(32) { launch(Dispatchers.Default) { Thread.sleep(200) } }   // wrong: 32 blocking calls on Default
val heartbeat = async(Dispatchers.Default) { System.nanoTime() }   // one microsecond of calculation

repeat(32) { launch(Dispatchers.IO) { Thread.sleep(200) } }        // correct: blocking calls on IO"""
J_BLOCK = """// Java equivalent: blocking calls on a pool with one thread for each core, and then on their own pool
for (int i = 0; i < 32; i++) cpuPool.submit(() -> sleep(200));     // wrong: the CPU pool is full
Future<Long> heartbeat = cpuPool.submit(System::nanoTime);         // waits for a free thread

for (int i = 0; i < 32; i++) ioPool.submit(() -> sleep(200));      // correct: a pool of 64 threads for blocking calls"""

S1 = """Never block a thread of `Dispatchers.Default`. Put each blocking call on `Dispatchers.IO`, and keep Default for calculations.

Default has one thread for each core: 12 on the test Mac. A blocking call of 200 ms holds one of these threads for 200 ms, and the thread does no work. `BlockingOnDefault` starts 32 such calls. Then it asks Default for a task of one microsecond:

""" + pair(K_BLOCK, J_BLOCK) + """

One run on the test Mac printed:

```text
32 blocking calls on Dispatchers.Default (12 cores): 634 ms
a tiny CPU task on Default waited 389 ms to start
```

The 32 calls ran 12 at a time, in three rounds. The small task was number 33 in the queue, and it waited 383 to 389 ms in three runs. With the argument `io`, the same calls go to `Dispatchers.IO`:

```text
32 blocking calls on Dispatchers.IO (12 cores): 224 ms
a tiny CPU task on Default waited 1 ms to start
```

All 32 calls ran at the same time, and the small task waited 0 to 1 ms. The times change with the number of cores and with the load of the computer.

Why are 64 threads on 12 cores no problem? A thread in a blocking call waits for a disk or for a different computer, so it uses no core. The limit of IO is 64, or the number of cores if that number is larger.

IO and Default share one pool of threads, and each has its own limit. The documentation says that a switch from Default to IO "typically does not lead to an actual switching to another thread". The library counts that thread against the limit of IO, and Default gets a thread back.

Three rules follow:

1. Put `withContext(Dispatchers.IO)` around each blocking call, inside the class that makes the call.
2. Put a long calculation on Default. A calculation of some microseconds needs no switch.
3. Do not put `withContext(Dispatchers.IO)` around a call that pauses, such as `delay`. It holds no thread.

No keyword marks a blocking call, so the correct dispatcher is your decision.

Java has the same problem. The twin of the demo fills a pool with one thread for each core, and its small task waited 385 to 388 ms. The common `ForkJoinPool` also has a size for calculations, so keep blocking calls away from it.

Next action: do the box below, and calculate the wait of the small task for your number of cores."""

rows1 = [("32 calls on Default", 389, "389 ms", "sky"), ("32 calls on IO", 1, "1 ms", "mint")]
aria1 = ("Bars: with 32 blocking calls on Dispatchers.Default, a task of one microsecond waited 389 milliseconds to start. "
         "With the same calls on Dispatchers.IO, it waited 1 millisecond.")
FIG1 = figure("With 32 blocking calls on Default, a task of one microsecond waited 389 ms to start",
              "The wait of one small task on `Dispatchers.Default`, in milliseconds. The dashed mark is the time of one blocking call: 200 ms.",
              bars(rows1, 450, aria1, accent=0, ref=(200, "one blocking call: 200 ms")),
              pbars(rows1, 450, aria1, 0, (200, "one blocking call: 200 ms")),
              "One run of each mode of `BlockingOnDefault` on the test Mac (12 cores). Three runs: 383 to 389 ms, and 0 to 1 ms. With 4 cores, the wait is longer.")

# ------------------------------------------------------------------ part 3
K_VIEW = """val bakery = Dispatchers.IO.limitedParallelism(20, "bakery")        // at most 20 bakery calls at the same time
val copier = Dispatchers.IO.limitedParallelism(100, "recipe-copy")  // a copy job with its own limit"""
J_VIEW = """// Java equivalent: a pool for each resource (a bulkhead)
ExecutorService bakery = Executors.newFixedThreadPool(20, Thread.ofPlatform().name("bakery-", 0).factory());
ExecutorService copier = Executors.newFixedThreadPool(100, Thread.ofPlatform().name("recipe-copy-", 0).factory());"""

S2 = """Give a slow resource its own limit with `limitedParallelism`. Then its calls cannot take all the threads of `Dispatchers.IO`.

The limit of IO, 64, is one limit for all the blocking calls of the JVM. A bakery has an old client that blocks, and the bakery has 20 phone lines. When the bakery is slow, 64 coroutines can be in bakery calls. Each other blocking call of the program, such as a call of the recipe book, waits behind them.

`limitedParallelism` makes a view of a dispatcher, with a limit of its own:

""" + pair(K_VIEW, J_VIEW) + """

A view owns no threads, and you do not close it. At most 20 coroutines of the bakery view run at the same time. The others wait in the queue of the view, and they hold no thread. The name is optional, and `toString()` returns it.

`BakeryBudget` measures the problem. It starts 100 bakery calls of 400 ms on IO. After 50 ms, one call of the recipe book asks for a thread of IO. One run on the test Mac printed:

```text
the recipe book waited 325 ms for a thread of Dispatchers.IO
bakery calls on Dispatchers.IO: peak 64 at once, all 100 done after 845 ms
```

The recipe book waited 325 to 346 ms in three runs, until the first bakery calls ended. With the argument `view`, the bakery calls run on the view of 20:

```text
the recipe book waited 2 ms for a thread of Dispatchers.IO
bakery calls on bakery: peak 20 at once, all 100 done after 2056 ms
```

The recipe book waited 0 to 2 ms. The cost is on the side of the bakery: 100 calls in five rounds of 20 took 2,041 to 2,056 ms. That is correct for a shop with 20 phone lines, because call number 21 can only wait.

Which number do you give to the view? The limit of the resource: the phone lines of the shop, or the connections of the database pool.

Next action: run the box below in its two modes, and compare the wait of the recipe book."""

rows2 = [("Bakery on Dispatchers.IO", 325, "325 ms", "sky"), ("Bakery on a view of 20", 2, "2 ms", "mint")]
aria2 = ("Bars: with 100 slow bakery calls on Dispatchers.IO, one call of the recipe book waited 325 milliseconds for a thread. "
         "With the bakery calls on a view of 20, it waited 2 milliseconds.")
FIG2 = figure("With the bakery on a view of 20, the recipe book waited 2 ms for a thread, and not 325 ms",
              "The wait of one call of the recipe book for a thread of `Dispatchers.IO`, in milliseconds. The dashed mark is the time of one bakery call.",
              bars(rows2, 450, aria2, accent=0, ref=(400, "one bakery call: 400 ms")),
              pbars(rows2, 450, aria2, 0, (400, "one bakery call: 400 ms")),
              "One run of each mode of `BakeryBudget` on the test Mac. Three runs: 325 to 346 ms, and 0 to 2 ms. The recipe book asks 50 ms after the bakery calls start.")

# ------------------------------------------------------------------ part 4
K_ELASTIC = """launch(Dispatchers.IO) { blockingCall() }                              // shares the 64 of IO
launch(Dispatchers.IO.limitedParallelism(400)) { blockingCall() }      // 400 more, added to the 64
launch(Dispatchers.Default.limitedParallelism(400)) { blockingCall() } // still one for each core"""
J_ELASTIC = """// Java equivalent: each pool has its own threads, so the limits add up
ExecutorService fixed = Executors.newFixedThreadPool(64);              // 64 threads
ExecutorService cached = Executors.newCachedThreadPool();              // grows with the number of calls
ExecutorService virtual = Executors.newVirtualThreadPerTaskExecutor(); // one virtual thread for each call"""

S3 = """A view over `Dispatchers.IO` does not take a part of the 64. It adds its own limit. A view over `Dispatchers.Default` cannot go above the number of cores.

""" + pair(K_ELASTIC, J_ELASTIC) + """

The documentation of `Dispatchers.IO` gives an example with a view of 100 for one database and a view of 60 for a second database. The program can then run 64 + 100 + 60 blocking calls at peak. So a view protects in two directions. The bakery cannot take more than its 20 threads, and other blocking work cannot take threads from the bakery.

`BlockingBudgets` runs 400 blocking calls of 200 ms in three ways. One run on the test Mac printed:

```text
Dispatchers.IO                    1452 ms, peak  64 calls at once
IO.limitedParallelism(400)         251 ms, peak 400 calls at once
virtual-thread executor            217 ms, peak 400 calls at once
```

IO stopped at 64 calls, so 400 calls needed seven rounds: 1,447 to 1,453 ms in three runs. The view of 400 ran all 400 calls at the same time, in 246 to 251 ms.

With the argument `default`, the demo uses a view of 400 over Default:

```text
cores: 12
Default.limitedParallelism(400)   6976 ms, peak  12 calls at once
```

The peak was 12 in each of three runs, and the 400 calls took about seven seconds. A view never gets more threads than its parent has.

The third line of the first output uses an executor of the JDK. `executor.asCoroutineDispatcher()` makes a dispatcher from an executor, here from `Executors.newVirtualThreadPerTaskExecutor()`. It ran 400 calls at the same time, in 217 to 224 ms. Such a dispatcher is yours to close: `close()` stops the executor.

A view with `limitedParallelism(1)` runs one task at a time. That is not the same as a lock, and the lesson on shared state explains the difference.

Next action: run the box below, and write the peak that you expect for each line."""

rows3 = [("Dispatchers.IO", 64, "64", "sky"), ("View of 400 over IO", 400, "400", "mint"),
         ("View of 400 over Default", 12, "12", "stone"), ("Virtual-thread executor", 400, "400", "lilac")]
aria3 = ("Bars: the largest number of blocking calls at the same time, of 400 calls. Dispatchers.IO: 64. A view of 400 over IO: 400. "
         "A view of 400 over Dispatchers.Default: 12, the number of cores. A virtual-thread executor: 400.")
FIG3 = figure("A view of 400 over IO ran 400 calls at the same time, and the same view over Default ran 12",
              "The peak number of blocking calls in progress, of 400 calls. The dashed mark is the limit of `Dispatchers.IO`: 64.",
              bars(rows3, 420, aria3, accent=2, ref=(64, "the limit of IO: 64")),
              pbars(rows3, 420, aria3, 2, (64, "the limit of IO: 64")),
              "From `BlockingBudgets` on the test Mac (12 cores), the same peaks in three runs. The times: 1,452 ms, 251 ms, 6,976 ms and 217 ms.")

# ------------------------------------------------------------------ part 5
K_CTX = """val ctx = Dispatchers.IO + CoroutineName("soup")
val renamed = ctx + CoroutineName("salad")
renamed[CoroutineName]             // CoroutineName(salad): the right side won
renamed[ContinuationInterceptor]   // Dispatchers.IO: no change"""
J_CTX = """// Java equivalent: no context goes with a task, so an immutable record does the same work by hand
record TaskContext(Executor executor, String name) {
    TaskContext withName(String newName) { return new TaskContext(executor, newName); }   // a new object
}
TaskContext ctx = new TaskContext(ioPool, "soup");
TaskContext renamed = ctx.withName("salad");   // ctx still has the name soup"""

S4 = """The context of a coroutine is a set of elements, with one element at most for each key. `+` joins two contexts, and the right side wins when the two have the same key.

You know most of the elements. The `Job` is the place of the coroutine in the tree. The dispatcher chooses the thread. `CoroutineName` gives a name, and `CoroutineExceptionHandler` is a subject of the lesson on exceptions.

""" + pair(K_CTX, J_CTX) + """

A context cannot change. `+` makes a new context each time, and the old one stays as it was.

How does a new coroutine get its context? In three steps:

1. It starts from the context of its scope.
2. The argument of the builder replaces the elements with the same key.
3. It gets a new `Job`, which is a child of the job of the scope.

`ContextElements` shows the steps. Inside `withContext(Dispatchers.IO + CoroutineName("soup"))`, it calls `launch(CoroutineName("salad"))`. The child printed these lines, the same in three runs on the test Mac:

```text
child: name            = CoroutineName(salad)
child: dispatcher      = Dispatchers.IO
child: has its own Job = true
child: Job is a child of the Job of the block = true
```

So a child gets the dispatcher, the name and each other element of its scope, and its own job. `withContext(ctx)` makes the context of its block in the same way.

In a suspend function, read an element with `currentCoroutineContext()[Key]`. The key is usually the companion object of the element class, so `ctx[CoroutineName]` is correct code. For the dispatcher, the key is `ContinuationInterceptor`, as in the code above.

You can write an element of your own: a class that extends `AbstractCoroutineContextElement`, with a companion object as its key. The task of this lesson has one, `ForGuest`. It tells each coroutine of a dish which guest the dish is for.

Next action: run the box below, and write the three names that you expect in the first four lines."""

def ctxfig(wide):
    """One card, the context of the child, with one row for each key: the key, the element, and where the element comes from."""
    label = ("One card with three rows: the context of the child. The dispatcher is Dispatchers.IO, from the scope. The CoroutineName is salad: the "
             "argument of launch replaced the name soup. The Job is a new one, and it is a child of the Job of the block.")
    rows = (("dispatcher", "Dispatchers.IO", "from the scope", "stone"), ("CoroutineName", "salad", "launch replaced soup", "acc"),
            ("Job", "a new Job", "child of the block\u2019s Job", "stone"))
    if wide:
        s = Svg(700, 190, label)
        for x, t, a in ((198, "The key of the element", "end"), (350, "The context of the child", "middle"), (502, "Where it comes from", "start")):
            s.text(x, 18, t, "lbl" if x == 350 else "cap mute", a)
        for i, (key, value, source, hue) in enumerate(rows):
            y = 30 + i * 50
            s.card(210, y, 280, 50, value, hue)
            s.text(198, y + 29.5, key, "lbl", "end").text(502, y + 29.5, source, "cap", "start")
        return s.svg()
    s = Svg(340, 238, label)
    s.text(170, 16, "The context of the child", "lbl")
    for i, (key, value, source, hue) in enumerate(rows):
        y = 28 + i * 70
        s.text(10, y + 16, key, "cap sm", "start").text(330, y + 16, source, "cap sm mute", "end")
        s.card(10, y + 24, 320, 38, value, hue)
    return s.svg()

FIG4 = figure("The child got the dispatcher of its scope, the name from its builder, and a new Job",
              "The context of the coroutine that `launch(CoroutineName(\"salad\"))` started, with one row for each key. The block has `Dispatchers.IO` and the name soup.",
              ctxfig(True), ctxfig(False),
              "From the output of `ContextElements` on the test Mac, the same in three runs.")

# ------------------------------------------------------------------ part 6
K_TL = """guest.set("ana")
withContext(Dispatchers.Default) { guest.get() }                            // null: a different thread
withContext(Dispatchers.Default + guest.asContextElement()) { guest.get() } // ana"""
J_TL = """// Java equivalent: copy the value of the ThreadLocal into the task by hand
String captured = GUEST.get();
pool.submit(() -> {
    GUEST.set(captured);
    try { work(); } finally { GUEST.remove(); }
});"""

S5 = """A `ThreadLocal` does not go with a coroutine to a different thread. Put its value into the context with `asContextElement()`.

A `ThreadLocal` is a variable with one value for each thread. A coroutine that goes on with a different thread reads the value of that thread:

""" + pair(K_TL, J_TL) + """

`ContextElements` sets the value `ana` on the thread `main`. Its last three lines were the same in three runs on the test Mac:

```text
main thread sees              ana
on Default, plain ThreadLocal  null
on Default, asContextElement  ana
```

The block on Default ran on a thread that had no value, so it read `null`. No exception showed the problem.

`asContextElement()` makes a context element from a `ThreadLocal`. The library then sets the value on each thread that runs the coroutine. When the coroutine leaves the thread, the library puts the old value back.

Where does this problem show in real programs? In logs. Many logging libraries keep the id of the current request in a `ThreadLocal`, and each log line prints it. After a switch of the dispatcher, the log lines of the request lose that id. For the library SLF4J, the module `kotlinx-coroutines-slf4j` has an element for this purpose, `MDCContext`. The lab does not have this module.

The names of coroutines help in the same place. `CoroutineName` shows in the names of the threads when the JVM runs with `-Dkotlinx.coroutines.debug`. The option `-ea`, which turns on assertions, does the same. A thread dump then shows which coroutine each thread runs.

The Java twin copies the value by hand around each task. JDK 25 has a different tool for this job, `ScopedValue`, and the lesson on structured concurrency and scoped values explains it.

Next action: run the box below, and compare the last three lines with the Java twin."""

def tlfig(wide):
    label = ("Three reads of the same ThreadLocal. On the thread main, it reads ana. On a thread of Dispatchers.Default with no context element, "
             "it reads null. On a thread of Dispatchers.Default with asContextElement, it reads ana.")
    rows = (("the thread main", "guest.set(\"ana\")", "ana", "stone"),
            ("a thread of Default", "plain ThreadLocal", "null", "acc"),
            ("a thread of Default", "with asContextElement()", "ana", "mint"))
    if wide:
        s = Svg(700, 96, label)
        for i, (thread, how, value, hue) in enumerate(rows):
            x = 10 + i * 233
            s.card(x, 8, 214, 50, thread, hue, sub=how)
            s.text(x + 107, 82, "reads " + value, "lbl")
        return s.svg()
    s = Svg(340, 190, label)
    for i, (thread, how, value, hue) in enumerate(rows):
        y = 6 + i * 62
        s.card(24, y, 200, 50, thread, hue, sub=how)
        s.text(284, y + 30, "reads " + value, "lbl")
    return s.svg()

FIG5 = figure("On a thread of Default, the plain ThreadLocal read null, and with asContextElement it read ana",
              "Three reads of one `ThreadLocal` in `ContextElements`. The code sets the value on the thread `main` only.",
              tlfig(True), tlfig(False),
              "From the output of `ContextElements` on the test Mac, the same in three runs. The Java twin printed the same three values.")

# ------------------------------------------------------------------ the record
L = {
 "id": "co-04",
 "format": 2,
 "title": "Dispatchers and the coroutine context",
 "minutes": 70,
 "goal": "By the end, you can say which thread runs a coroutine, and why. You can move a blocking call and a long calculation to the correct dispatcher. You can give a slow resource its own limit, and join context elements with `+`.",
 "before": [
  {"id": "co-01", "idea": "Only a call that pauses frees its thread. A blocking call holds the thread."},
  {"id": "co-03", "idea": "The context of a coroutine holds its job, and a child gets the context of its scope."},
  {"id": "exec-03", "idea": "A pool for calculations has one thread for each core, and a pool for blocking calls is larger."}
 ],
 "warmup": {
  "q": "A computer has 12 cores. A program starts 32 blocking calls of 200 ms on `Dispatchers.Default`. Then it asks Default for a task of one microsecond. About how long does that task wait to start?",
  "options": ["About 0 ms: a coroutine frees its thread during the wait", "About 200 ms: after the first round of calls", "About 400 ms: after two rounds of 12 calls", "About 6,400 ms: after all 32 calls in sequence"],
  "answer": 2,
  "why": "On the test Mac, `BlockingOnDefault` printed a wait of 383 to 389 ms in three runs. Default has one thread for each core, so 12 calls run at a time. The small task is number 33 in the queue: 24 calls end before it gets a thread. A blocking call holds its thread, and no part of the library moves the call to `Dispatchers.IO`. On IO, the same task waited 0 to 1 ms."
 },
 "sections": [
  {"h": "A dispatcher picks the thread, and `withContext` moves one step", "body": S0, "figure": FIG0,
   "refs": [{"title": "Coroutine context and dispatchers (Kotlin documentation)", "url": "https://kotlinlang.org/docs/coroutine-context-and-dispatchers.html", "kind": "read"}],
   "try": {"title": "Print the thread of each step", "minutes": 4,
    "steps": ["Read `WhereDoesItRun.kt`, and write the thread that you expect for each line.",
              "Run the command of the box from the `labs` folder.",
              "Run it three more times, and compare the lines `Default` and `IO` in each run.",
              "Run the Java twin, and find the Kotlin line for each of its lines."],
    "code": demo("WhereDoesItRun"),
    "expect": "`runBlocking` prints `main @dinner#1`. Default and IO print threads with the name `DefaultDispatcher-worker-N`: the same thread in six of ten runs on the test Mac. Unconfined starts on `main`, and goes on with `kotlinx.coroutines.DefaultExecutor` in most runs. `Main` throws `IllegalStateException`.\n\nThe executor with one thread prints `oven @roast#1`, with the new name. The two lines of the virtual-thread executor print two different virtual threads, #27 and #30 in each run. In the Java twin, the `thenAccept` stage runs on the thread that completed the stage before it."}},
  {"h": "A blocking call on Default stops the CPU work", "body": S1, "figure": FIG1,
   "refs": [{"title": "Dispatchers.IO (kotlinx.coroutines API)", "url": "https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-core/kotlinx.coroutines/-dispatchers/-i-o.html", "kind": "docs"}],
   "try": {"title": "Fill Default with blocking calls", "minutes": 4,
    "steps": ["Read `BlockingOnDefault.kt`, and calculate the wait of the small task for your number of cores.",
              "Run the command of the box.",
              "Add `-Pargs=io` to the command, and write the two numbers that you expect. Then run it.",
              "Run the Java twin in the two modes."],
    "code": demo("BlockingOnDefault"),
    "expect": "On the test Mac (12 cores), the 32 calls took 624 to 634 ms on Default: three rounds. The small task waited 383 to 389 ms. With `io`, the calls took 217 to 224 ms, and the small task waited 0 to 1 ms. With fewer cores, Default needs more rounds, and the wait is longer.\n\nThe Java twin shows the same result with a pool of one thread for each core. The calls took 634 to 648 ms, and the wait was 385 to 388 ms. With a pool of 64 threads, the wait was 4 to 6 ms."}},
  {"h": "A `limitedParallelism` view gives one slow resource its own limit", "body": S2, "figure": FIG2,
   "refs": [{"title": "limitedParallelism (kotlinx.coroutines API)", "url": "https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-core/kotlinx.coroutines/-coroutine-dispatcher/limited-parallelism.html", "kind": "docs"}],
   "try": {"title": "Protect the recipe book from a slow bakery", "minutes": 4,
    "steps": ["Read `BakeryBudget.kt`, and write how long the recipe book waits for a thread.",
              "Run the command of the box.",
              "Run it with `-Pargs=view`, and compare the wait and the peak.",
              "Run the Java twin in the two modes."],
    "code": demo("BakeryBudget"),
    "expect": "With the bakery on `Dispatchers.IO`, the peak is 64 bakery calls, and the recipe book waited 325 to 346 ms on the test Mac. With `view`, the peak is 20, and the recipe book waited 0 to 2 ms. The 100 bakery calls then took about 2,050 ms, and not about 830 ms.\n\nThe Java twin shows the same two results. The wait was 347 to 353 ms on one pool of 64 threads. With a pool of 20 for the bakery, it was 3 to 6 ms."}},
  {"h": "A view over IO adds to the 64, and a view over Default does not", "body": S3, "figure": FIG3,
   "refs": [{"title": "Dispatchers.IO: elasticity for limited parallelism (kotlinx.coroutines API)", "url": "https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-core/kotlinx.coroutines/-dispatchers/-i-o.html", "kind": "docs"}],
   "try": {"title": "Run 400 blocking calls with four limits", "minutes": 5,
    "steps": ["Read `BlockingBudgets.kt`, and write the time and the peak that you expect for each of its three lines.",
              "Run the command of the box.",
              "Run it with `-Pargs=default`. This run takes about seven seconds on 12 cores.",
              "Run the Java twin."],
    "code": demo("BlockingBudgets"),
    "expect": "On the test Mac, `Dispatchers.IO` had a peak of 64 and took 1,447 to 1,453 ms. The view of 400 over IO had a peak of 400 and took 246 to 251 ms. The virtual-thread executor had a peak of 400 and took 217 to 224 ms. With `default`, the peak was 12, the number of cores, and the run took 6,976 to 7,013 ms.\n\nThe Java twin: a fixed pool of 64 took 1,454 to 1,486 ms. A cached pool and a virtual thread for each task had a peak of 400, in 230 to 277 ms and 215 to 238 ms. On a computer with more load, the pools make threads more slowly, and a peak can be below 400."}},
  {"h": "The context is a set of elements, and `+` joins them", "body": S4, "figure": FIG4,
   "refs": [{"title": "CoroutineContext (Kotlin API)", "url": "https://kotlinlang.org/api/core/kotlin-stdlib/kotlin.coroutines/-coroutine-context/", "kind": "docs"}],
   "try": {"title": "Join contexts, and read the context of a child", "minutes": 4,
    "steps": ["Read block 1 and block 2 of `ContextElements.kt`, and write the eight lines that you expect.",
              "Run the command of the box, and compare the first eight lines.",
              "For each of the four child lines, find the step of the text that explains it."],
    "code": demo("ContextElements"),
    "expect": "The name lines print `CoroutineName(soup)`, then `CoroutineName(salad)`, and the dispatcher line prints `Dispatchers.IO`. With one more name on the right, the name is `CoroutineName(late)`. The child prints the name `salad`, the dispatcher `Dispatchers.IO`, and `true` for the two lines about its job. The name comes from the argument of the builder, the dispatcher comes from the scope, and the job is new."}},
  {"h": "A `ThreadLocal` stays with its thread", "body": S5, "figure": FIG5,
   "refs": [{"title": "asContextElement (kotlinx.coroutines API)", "url": "https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-core/kotlinx.coroutines/as-context-element.html", "kind": "docs"}],
   "try": {"title": "Lose a ThreadLocal, and carry it", "minutes": 3,
    "steps": ["Read block 3 and block 4 of `ContextElements.kt`, and write the three lines about `guest`.",
              "Run the command of the box, and read the last three lines.",
              "Run the Java twin. It copies the value by hand around the task."],
    "code": demo("ContextElements"),
    "expect": "The thread `main` reads `ana`. The plain `ThreadLocal` on Default reads `null`, and the version with `asContextElement()` reads `ana`. The Java twin prints the same three values: `ana` on `main`, `null` on a pool thread, and `ana` with the copy by hand."}}
 ],
 "analogy": "On a large evening, friends help in the kitchen. The counter has one cutting board for each person who can chop. A bench is next to the front door, for a helper who waits for a delivery. A helper who stands at a cutting board and looks at the door blocks the board. That is a blocking call on `Dispatchers.Default`.\n\n`Dispatchers.IO` is the bench, and `withContext` sends one step to the bench and brings the answer back. The context is a note on each dish, with its name and its station. The picture breaks at the bench. A helper there can chop between two deliveries, but a blocked thread can do no other work.",
 "in_your_world": "You meet this in each service that uses a blocking library from coroutines: a JDBC driver, a file API, an old HTTP client. On Default, such a call makes unrelated requests slow, and no error shows the cause. A view with `limitedParallelism` is the usual tool to give one database or one partner service its own limit. The context is the place for the id of a request. With `asContextElement()` or `MDCContext`, each log line of the request shows the same id after a switch of the thread.",
 "mistake": "The usual mistake is a blocking call in a coroutine with no dispatcher, such as `scope.launch { repository.find(id) }` with a blocking driver. The code is correct in a test with one request. Under load, each slow query holds a thread of Default, and the full program waits. Put `withContext(Dispatchers.IO)` around the blocking call inside the repository class, so no caller can forget it. The opposite mistake is `withContext(Dispatchers.IO)` around a suspend call, which adds a switch and frees no thread.",
 "compare": {
  "title": "One job with two types of work: executors and dispatchers",
  "java": {"title": "RecipeCardService.java", "src": "class RecipeCardService {\n    private final ExecutorService io;     // for blocking database calls\n    private final ExecutorService cpu;    // one thread for each core\n\n    RecipeCardService(ExecutorService io, ExecutorService cpu) { this.io = io; this.cpu = cpu; }\n\n    CompletableFuture<byte[]> printCard(String dish) {\n        return CompletableFuture\n            .supplyAsync(() -> book.loadSteps(dish), io)   // 1. block on an IO thread\n            .thenApplyAsync(printer::render, cpu);         // 2. calculate on a CPU thread\n        // the caller gets a future; the next stage of the caller runs on a cpu thread\n    }\n}"},
  "kotlin": {"title": "RecipeCardService.kt", "src": "class RecipeCardService(\n    private val io: CoroutineDispatcher = Dispatchers.IO,\n    private val cpu: CoroutineDispatcher = Dispatchers.Default,\n) {\n    suspend fun printCard(dish: String): ByteArray {\n        val steps = withContext(io) { book.loadSteps(dish) }   // 1. block on an IO thread\n        return withContext(cpu) { printer.render(steps) }      // 2. calculate on a CPU thread\n    }   // the caller goes on, on its own dispatcher, with the bytes\n}"},
  "note": "The two versions keep the blocking call away from the CPU threads. The two get their pools as constructor arguments, so a test can give its own.\n\nThe difference is the place where the caller goes on. With `CompletableFuture`, the result comes on the thread of the last stage. In the Java twin of `WhereDoesItRun`, the `thenAccept` stage ran on the thread that completed the stage before it. With `withContext`, the caller pauses, and then goes on with its own dispatcher. The lab test `printCard hands the result back on the caller's thread` checks this.\n\nYou also own less. `Dispatchers.IO` and `Dispatchers.Default` live as long as the program, and you never close them. The Java version needs two executors that some code must shut down."
 },
 "worked": {
  "title": "Give the blocking client of a bakery its own limit",
  "steps": [
   {"say": "An app orders bread with the old client of the bakery, inside `launch` on Default. The client blocks. When the bakery is slow, each order holds a thread of Default, and unrelated work in the app waits. `BlockingOnDefault` measured this effect: a small task waited 383 to 389 ms behind 32 blocking calls.",
    "code": "class BreadOrders(private val bakery: BlockingBakeryClient, private val scope: CoroutineScope) {\n    fun onOrder(order: BreadOrder) {\n        scope.launch {                                  // the scope uses Dispatchers.Default\n            val ticket = bakery.order(order)            // blocks a thread of Default\n            pantry.expect(ticket)\n        }\n    }\n}", "lang": "kotlin",
    "alt_code": "// Java equivalent of the bug: blocking calls on the common pool, which has one thread for each core\nclass BreadOrders {\n    void onOrder(BreadOrder order) {\n        CompletableFuture.supplyAsync(() -> bakery.order(order))   // no executor: ForkJoinPool.commonPool()\n            .thenAccept(pantry::expect);\n    }\n}", "alt_lang": "java"},
   {"say": "Move the blocking call away from Default. Put the switch in a small suspend class around the client, so no caller can forget it.",
    "code": "class SuspendingBakery(private val client: BlockingBakeryClient) {\n    // 1. the only place that knows that this client blocks\n    suspend fun order(order: BreadOrder): Ticket =\n        withContext(Dispatchers.IO) { client.order(order) }\n}", "lang": "kotlin",
    "alt_code": "// Java equivalent: the class chooses the executor, so no caller can forget it\nclass AsyncBakery {\n    private final ExecutorService io = Executors.newCachedThreadPool();\n    // 1. the only place that knows that this client blocks\n    CompletableFuture<Ticket> order(BreadOrder order) {\n        return CompletableFuture.supplyAsync(() -> client.order(order), io);\n    }\n}", "alt_lang": "java"},
   {"say": "IO permits 64 calls, but the bakery has 20 phone lines. A slow bakery can fill IO, and other blocking calls wait. In `BakeryBudget`, the recipe book waited 325 to 346 ms for a thread. Give the bakery a view with the number of its lines. The dispatcher is a parameter, so a test can give a test dispatcher.",
    "code": "class SuspendingBakery(\n    private val client: BlockingBakeryClient,\n    // 2. a limit of 20 for the bakery, added to the 64 of IO\n    private val dispatcher: CoroutineDispatcher = Dispatchers.IO.limitedParallelism(20, \"bakery\"),\n) {\n    suspend fun order(order: BreadOrder): Ticket =\n        withContext(dispatcher) { client.order(order) }\n}", "lang": "kotlin",
    "alt_code": "// Java equivalent: a pool of 20 threads for the bakery only\nclass AsyncBakery implements AutoCloseable {\n    // 2. a limit of 20 for the bakery\n    private final ExecutorService bakeryPool =\n        Executors.newFixedThreadPool(20, Thread.ofPlatform().name(\"bakery-\", 0).factory());\n\n    CompletableFuture<Ticket> order(BreadOrder order) {\n        return CompletableFuture.supplyAsync(() -> client.order(order), bakeryPool);\n    }\n\n    @Override public void close() { bakeryPool.shutdown(); }\n}", "alt_lang": "java"},
   {"say": "The code of the app does not change its dispatcher. The bakery call pauses the coroutine and holds no thread of Default. With the view, the recipe book in `BakeryBudget` waited 0 to 2 ms.",
    "code": "fun onOrder(order: BreadOrder) {\n    scope.launch {\n        val ticket = bakery.order(order)   // 3. pauses here; no thread of Default waits\n        pantry.expect(ticket)              // on Default again\n    }\n}", "lang": "kotlin",
    "alt_code": "void onOrder(BreadOrder order) {\n    bakery.order(order)                 // 3. runs on the bakery pool\n        .thenAccept(pantry::expect);    //    this stage also runs there, if you give no executor\n}", "alt_lang": "java"},
   {"say": "Why not `Executors.newFixedThreadPool(20).asCoroutineDispatcher()` in the place of the view? It gives the same limit. But it is a pool that your code must close, and its 20 threads stay when the bakery has no orders. The view owns no threads and needs no close.", "code": "", "lang": ""}
  ]
 },
 "lab": {
  "title": "Put each call on the correct dispatcher",
  "minutes": 15,
  "files": [f"{lab}/main/{P}/RecipeCardService.kt", f"{lab}/main/{P}/BakeryDispatcher.kt", f"{lab}/main/{P}/GuestContext.kt",
            f"{lab}/main/{P}/KitchenModel.kt"],
  "run": "./gradlew :coroutines:test --tests 'workbench.coroutines.l04.*'",
  "steps": [
   "Read `KitchenModel.kt`: `loadSteps` blocks, `render` is a calculation, and `ForGuest` is a context element. Run the tests: on the test Mac, all eight failed.",
   "In `RecipeCardService.printCard`, call `loadSteps` in `withContext(io)` and `render` in `withContext(cpu)`.",
   "Write `bakeryDispatcher()`: a view over `Dispatchers.IO` with a limit of 20 and the name `bakery`. Make no thread pool.",
   "Write `withGuest` with `withContext` and two elements. Then write `currentGuest()`, which reads `ForGuest` from the current context.",
   "Run the tests two times, and write the result of each run."
  ],
  "hints": [
   "`withContext(io) { book.loadSteps(dish) }` returns the steps. You need no `async`, because the second step needs the result of the first step.",
   "`limitedParallelism` has an optional second argument, the name of the view. `toString()` returns that name.",
   "`withContext(ForGuest(guest) + CoroutineName(\"for-$guest\"), block)` runs the block with the two elements. `currentCoroutineContext()[ForGuest]?.name` reads the guest."
  ],
  "done_when": "All eight tests in `DispatchersTest` pass in two runs in sequence."
 },
 "drill": {
  "title": "Write two dispatchers and a limit from memory",
  "minutes": 4,
  "prompt": "Close this page. Write `suspend fun weeklyMenu(family: String): Menu`. It loads recipes with a blocking `repo.load(family)`, and it plans the week with a long calculation, `planner.plan(recipes)`. Put each call on the correct dispatcher.\n\nThen declare a dispatcher for the blocking client of a butcher with 8 phone lines. Make no thread pool. Compare your code with the answer.",
  "answer": {"lang": "kotlin", "src": "suspend fun weeklyMenu(family: String): Menu {\n    val recipes = withContext(Dispatchers.IO) { repo.load(family) }      // blocks: IO\n    return withContext(Dispatchers.Default) { planner.plan(recipes) }   // calculates: Default\n}\n\nval butcher: CoroutineDispatcher = Dispatchers.IO.limitedParallelism(8, \"butcher\")",
             "alt": {"lang": "java", "title": "Java equivalent", "src": "// Java equivalent: one executor for each type of work, and a pool of 8 for the butcher\nCompletableFuture<Menu> weeklyMenu(String family) {\n    return CompletableFuture.supplyAsync(() -> repo.load(family), ioPool)  // blocks: the IO pool\n        .thenApplyAsync(planner::plan, cpuPool);                          // calculates: the CPU pool\n}\n\nExecutorService butcher = Executors.newFixedThreadPool(8, Thread.ofPlatform().name(\"butcher-\", 0).factory());"}}
 },
 "recap": [
  "The dispatcher in the context chooses the thread. With no dispatcher, `launch` and `async` use `Dispatchers.Default`: one thread for each core.",
  "A blocking call goes on `Dispatchers.IO`, in `withContext`, inside the class that blocks. A long calculation goes on Default.",
  "`withContext` runs one block on a different dispatcher, and the caller then goes on with its own dispatcher.",
  "`Dispatchers.IO.limitedParallelism(n, name)` is a limit for one resource. A view over IO adds to the 64, and a view over Default stays at the number of cores.",
  "A context has one element for each key. `+` joins contexts, the right side wins, and a child gets all elements but the `Job`.",
  "A `ThreadLocal` stays with its thread. `asContextElement()` puts its value into the context."
 ],
 "quiz": [
  {"q": "On a computer with 4 cores, four coroutines on `Dispatchers.Default` each make a blocking database call of 300 ms. A fifth coroutine on Default needs 1 ms of calculation. When does it start?",
   "options": ["At once, because Default and IO are two separate thread pools", "After about 300 ms, when the first blocking call returns", "At once, because the library moves a blocking call to IO", "Never: Default throws `IllegalStateException` when a thread blocks"],
   "answer": 1,
   "why": "All four threads of Default are in blocking calls, so the fifth task waits in the queue until one call returns. No part of the library moves or stops a blocking call. `BlockingOnDefault` showed the same effect on 12 cores: a small task waited 383 to 389 ms. With the calls on `Dispatchers.IO`, it waited 0 to 1 ms."},
  {"q": "A copy job makes 300 blocking calls to a backup database with a pool of 100 connections. It must not slow down the other blocking calls of the program. Which dispatcher fits?",
   "options": ["`Dispatchers.IO`", "`Dispatchers.Default.limitedParallelism(100)`", "`Dispatchers.IO.limitedParallelism(100, \"recipe-copy\")`", "`Dispatchers.Unconfined`"],
   "answer": 2,
   "why": "A view over IO stops the copy at 100 calls, and it adds to the 64 of IO. On plain IO, the copy can take all 64 threads: in `BakeryBudget`, a different call then waited 325 to 346 ms. A view over Default stays at the number of cores: 12 of 400 calls at a time in `BlockingBudgets`."},
  {"q": "What does this code print?\n\n```kotlin\nval ctx = CoroutineName(\"a\") + Dispatchers.IO + CoroutineName(\"b\")\nprintln(ctx[CoroutineName]?.name)\n```",
   "options": ["`b`", "`a`", "`a, b`", "`null`, because the dispatcher replaced the name"],
   "answer": 0,
   "why": "A context has one element at most for each key, and the right side of `+` wins. `CoroutineName(\"b\")` replaces `a`. The dispatcher has a different key, so it does not change the name. `ContextElements` printed `CoroutineName(late)` for the name that came last."},
  {"q": "Inside `withContext(Dispatchers.IO + CoroutineName(\"soup\")) { ... }`, the code calls `launch(CoroutineName(\"salad\")) { ... }`. Which context does the child have?",
   "options": ["Default and `salad`, because `launch` uses Default", "IO and `soup`, because the context of the parent wins", "IO and `salad`, and the same `Job` as the block", "IO and `salad`, and a new `Job` that is a child of the job of the block"],
   "answer": 3,
   "why": "A child starts from the context of its scope, IO and `soup`. The argument of the builder replaces the name with `salad`. Then the child gets a new `Job`, a child of the job of the scope. `ContextElements` printed these four facts. `launch` uses Default only when the context has no dispatcher."},
  {"q": "Each bakery call holds one of the 20 phone lines of the bakery. The bakery calls get a pool of 64 threads. How many bakery calls can make progress at the same time?",
   "options": ["64", "20", "84", "One for each core"],
   "answer": 1,
   "why": "The smallest limit on the path decides. The other 44 threads only wait for a phone line. That is why the bakery dispatcher of this lesson is a view of 20, and not of 64.",
   "from": "exec-03"}
 ],
 "flashcards": [
  {"front": "How many threads does `Dispatchers.Default` have?", "back": "One for each core, and two at minimum. The test Mac has 12."},
  {"front": "What is the limit of `Dispatchers.IO`?", "back": "64 blocking calls at the same time, or the number of cores if that is larger. The property `kotlinx.coroutines.io.parallelism` changes it."},
  {"front": "Does `Dispatchers.IO.limitedParallelism(100)` take 100 of the 64 threads of IO?", "back": "No. A view over IO adds its limit: IO and the view together can run 64 + 100 blocking calls."},
  {"front": "What does `withContext(Dispatchers.IO) { load() }` do with the caller?", "back": "It pauses the caller, runs `load()` on IO, and then the caller goes on with its own dispatcher and the result."},
  {"front": "`ctx` has `CoroutineName(\"a\")`. Which name does `ctx + CoroutineName(\"b\")` have?", "back": "`b`. One element for each key, and the right side of `+` wins."},
  {"front": "Why does a `ThreadLocal` read `null` after `withContext(Dispatchers.Default)`?", "back": "The block runs on a different thread, which has its own value. Add `threadLocal.asContextElement()` to the context."},
  {"front": "Which key reads the dispatcher from a context?", "back": "`ContinuationInterceptor`: `ctx[ContinuationInterceptor]`."}
 ],
 "terms": [
  {"term": "Dispatcher", "plain": "The context element that chooses the thread for a coroutine, each time the coroutine starts or goes on."},
  {"term": "Dispatchers.Default", "plain": "The pool for calculations: one thread for each core, and two at minimum."},
  {"term": "Dispatchers.IO", "plain": "The dispatcher for blocking calls: 64 at the same time, on the threads of the same pool as Default."},
  {"term": "View (limitedParallelism)", "plain": "A dispatcher on top of a different dispatcher. It lets n of its tasks run at the same time, and it owns no threads."},
  {"term": "withContext", "plain": "Runs one block with a changed context, usually a different dispatcher, and returns the result to the caller."},
  {"term": "Coroutine context", "plain": "The set of elements that go with a coroutine: job, dispatcher, name, exception handler and your own elements."},
  {"term": "Context element", "plain": "One entry of a context. Code finds it by its key, usually the companion object of the element class."},
  {"term": "ThreadLocal", "plain": "A variable with one value for each thread."}
 ],
 "explain_back": {
  "prompt": "The recipe app of a friend is slow when many persons use it, also on screens with no database call. You find `repo.findRecipe(id)`, a blocking database call, in a coroutine on Default. Tell the friend the cause, and the two changes that you make.",
  "answer": "Default has one thread for each core. The database call does not pause, it blocks, so each slow query holds a thread of Default for its full time. Some slow queries take each thread of Default, and all the calculations of the program wait in the queue, also for other screens. First, I put `withContext(Dispatchers.IO)` around the call inside the repository, so no caller must remember it. Second, I give the database its own limit, such as `Dispatchers.IO.limitedParallelism(20, \"recipes\")` for a pool of 20 connections. Then a slow database cannot take the IO threads that other blocking calls need. The view adds to the 64 of IO, and it needs no close."
 },
 "deeper": {
  "minutes": 10,
  "body": "Default and IO are two sides of one scheduler. The documentation of [`Dispatchers.IO`](https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-core/kotlinx.coroutines/-dispatchers/-i-o.html) says that the two share threads. It also says that IO is itself a view of 64 over a pool with no limit. That is the reason why more views over IO can add to it.\n\nThe documentation of [`limitedParallelism`](https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-core/kotlinx.coroutines/-coroutine-dispatcher/limited-parallelism.html) names it as the replacement for the older function `newFixedThreadPoolContext(n)`. The old function makes n threads of its own, and your code must close them.\n\n`Dispatchers.Unconfined` has one correct use: code that must react at once, on the thread that brought an event. Its [documentation](https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-core/kotlinx.coroutines/-dispatchers/-unconfined.html) says that nested unconfined coroutines make an event loop, which changes the order of the work. It is a tool for persons who write libraries.\n\nA virtual-thread dispatcher gives each task a virtual thread and not an IO thread. It has costs. In `WhereDoesItRun`, the code after a `delay` ran on a new virtual thread: #27 before the pause, and #30 after it, in each run. So the coroutine does not stay on one thread.\n\nA cancel of a coroutine that blocks there still needs `runInterruptible`, which the lesson on cancellation explains. On JDK 21 to 23, a virtual thread in a `synchronized` block also held its carrier thread. [JEP 491](https://openjdk.org/jeps/491) removed most of that in JDK 24."
 },
 "sources": [
  {"title": "Coroutine context and dispatchers (Kotlin documentation)", "url": "https://kotlinlang.org/docs/coroutine-context-and-dispatchers.html"},
  {"title": "Dispatchers.IO (kotlinx.coroutines API)", "url": "https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-core/kotlinx.coroutines/-dispatchers/-i-o.html"},
  {"title": "CoroutineDispatcher.limitedParallelism (kotlinx.coroutines API)", "url": "https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-core/kotlinx.coroutines/-coroutine-dispatcher/limited-parallelism.html"},
  {"title": "withContext (kotlinx.coroutines API)", "url": "https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-core/kotlinx.coroutines/with-context.html"},
  {"title": "asContextElement (kotlinx.coroutines API)", "url": "https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-core/kotlinx.coroutines/as-context-element.html"}
 ]
}
# the stage: the lesson in six steps, at the top of the page (brief/gen/co04_stage.py)
from co04_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/co-04.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
