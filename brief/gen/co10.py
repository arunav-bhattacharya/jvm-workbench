"""Lesson co-10, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/co10.py

Each number and each output in this lesson comes from a run of a lab demo on the test Mac (Apple M2 Max,
12 cores, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21, kotlinx.coroutines 1.11.0). The runs are listed in
brief/retrofit/co-10.md. The isometric scene of part 2 is in brief/gen/iso/co-10.js.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, figure, iso, tw

lab = "labs/coroutines/src"
P = "kotlin/workbench/coroutines/l10"
J = "java/workbench/coroutines/l10"
read = lambda p: (ROOT / p).read_text()
run = lambda cls: f"./gradlew :coroutines:demo -Pmain=workbench.coroutines.l10.{cls}"
def demo(name):
    """A Kotlin demo Foo.kt (class FooKt) and its Java twin FooJava.java, read from the lab files."""
    return {"lang": "kotlin", "title": f"{name}.kt", "src": read(f"{lab}/demo/{P}/{name}.kt"), "run": run(name + "Kt"),
            "file": f"{lab}/demo/{P}/{name}.kt",
            "alt": {"lang": "java", "title": f"{name}Java.java", "src": read(f"{lab}/demo/{J}/{name}Java.java"),
                    "run": run(name + "Java"), "file": f"{lab}/demo/{J}/{name}Java.java"}}
def pair(kotlin, java):
    """A Kotlin fence and its Java twin, side by side, as the validator expects."""
    return f"```kotlin\n{kotlin}\n```\n\n```java\n{java}\n```"

def pbars(rows, top, label, accent, ref=None):
    """Phone bars with a short mark next to each bar. From brief/gen/co04.py."""
    valw = max(tw(r[2], "lbl num") for r in rows)
    span = 340 - 20 - valw - 12
    top_y = 26 if ref else 6
    s = Svg(340, top_y + len(rows) * 46 + 4, label)
    if ref:
        xr = 10 + span * ref[0] / top
        s.text(min(max(tw(ref[1], "cap sm") / 2 + 4, xr), 340 - tw(ref[1], "cap sm") / 2 - 4), 13, ref[1], "cap sm mute")
    for i, (name, val, txt, hue) in enumerate(rows):
        y = top_y + i * 46
        s.text(10, y + 15, name, "lbl", "start")
        s.rect(10, y + 20, max(2, span * val / top), 18, "bar " + ("acc" if i == accent else hue), rx=3)
        if ref:
            s.line(xr, y + 19, xr, y + 42, "ln-r")
        s.text(330, y + 34, txt, "lbl num", "end")
    return s.svg()

# ------------------------------------------------------------------ part 1
K_ATOM = """val peas = AtomicLong()

repeat(100) {
    launch(Dispatchers.Default) {
        repeat(10_000) { peas.incrementAndGet() }   // read, add and write as one step
    }
}"""
J_ATOM = """// Java equivalent: the same class, with threads of a pool
AtomicLong peas = new AtomicLong();

try (ExecutorService pool = Executors.newFixedThreadPool(8)) {
    for (int t = 0; t < 100; t++) {
        pool.submit(() -> { for (int i = 0; i < 10_000; i++) peas.incrementAndGet(); });
    }
}"""

S0 = """Guard a variable that more than one coroutine changes. Coroutines on `Dispatchers.Default` run on more than one thread, so they race as threads do.

`SharedCounter` starts 100 helpers. Each helper is a coroutine, and each one counts 10,000 peas into the same pot. One run on the test Mac (Apple M2 Max, 12 cores, JDK 25, kotlinx.coroutines 1.11.0) printed:

```text
plain var                      378,793 of 1,000,000 in   41 ms
@Volatile var                  323,180 of 1,000,000 in   53 ms
AtomicLong                   1,000,000 of 1,000,000 in   38 ms
Mutex.withLock               1,000,000 of 1,000,000 in  260 ms
withContext(limited(1))      1,000,000 of 1,000,000 in  580 ms
```

The plain variable lost more than 600,000 peas. `count++` is three steps: read, add and write. Two coroutines on two threads read 41, and the two write 42. A variable that more than one coroutine changes has a name: shared mutable state.

`@Volatile` did not help. It makes each write visible to each thread, but the three steps stay three steps. In three runs, the plain variable counted 215,532 to 378,793 peas, and the volatile one 150,972 to 323,180. Your numbers differ in each run.

The three last lines counted each pea, in each run. The fastest tool is an atomic: a variable whose read, add and write are one step.

""" + pair(K_ATOM, J_ATOM) + """

Choose the tool by the form of the change:

- One value that changes in one step: an atomic, such as `AtomicLong`. `MutableStateFlow.update { }` does the same for a state.
- Some steps that belong together, such as a read of the list and a write of a new total: a `Mutex`.
- State that one coroutine owns: confinement. Only that coroutine touches the state, and the others send it requests through a channel.

The two last lines of the output are a lock and a view with one thread. Each one costs time for each pea: 215 to 260 ms and 445 to 580 ms, against 36 to 51 ms for the atomic.

The Java twin has the same result with 8 threads. Its plain field counted 121,316 to 336,043 peas, and its `AtomicLong` counted each one.

Next action: run the box below two times, and compare the first line of the two runs."""

rows0 = [("plain var", 378793, "378,793 peas", "stone"), ("@Volatile var", 323180, "323,180 peas", "stone"), ("AtomicLong", 1000000, "1,000,000 peas", "mint")]
aria0 = ("Bars: the number of peas that each counter had after 100 coroutines counted 10,000 peas each. A plain variable: 378,793. "
         "A volatile variable: 323,180. An AtomicLong: 1,000,000, which is the correct total.")
FIG0 = figure("A plain variable counted 378,793 of 1,000,000 peas, and an AtomicLong counted each one",
              "The peas in the pot after 100 coroutines on `Dispatchers.Default` counted 10,000 peas each. The dashed mark is the correct total.",
              bars(rows0, 1050000, aria0, accent=0, ref=(1000000, "the correct total: 1,000,000")),
              pbars(rows0, 1050000, aria0, 0, (1000000, "the correct total: 1,000,000")),
              "One run of `SharedCounter` on the test Mac. Three runs: 215,532 to 378,793, and 150,972 to 323,180. The atomic counted 1,000,000 in each run.")

# ------------------------------------------------------------------ part 2
K_VIEW = """withContext(oneAtATime) {
    val before = grams[item] ?: 0L
    val more = units.toGrams(amount, unit)     // pauses: the view runs the next helper
    grams[item] = before + more                // writes over the addition of that helper
}"""
J_VIEW = """// Java equivalent: one thread, and an async step in the middle
CompletableFuture.supplyAsync(() -> grams.getOrDefault(item, 0L), oneThread)
    .thenCombine(units.toGramsAsync(amount, unit), Long::sum)          // the thread is free here
    .thenAcceptAsync(after -> grams.put(item, after), oneThread);      // writes over the other addition"""

S1 = """Do not use a view with one thread as a lock for code that pauses. The view runs one coroutine at a time only between two suspension points.

A view is a part of a dispatcher with a limit. `Dispatchers.Default.limitedParallelism(1)` runs at most one of its coroutines at a time. A suspension point is a call where a coroutine can pause, such as `delay` or a call to a different suspend function.

Between two suspension points, the view is safe. For this reason it counted each pea: `count++` has no pause in it. But a coroutine that pauses frees the thread of the view, and the next coroutine runs. This is `ShoppingList.add` in the start code of the lab:

""" + pair(K_VIEW, J_VIEW) + """

`toGrams` asks the recipe app, so it pauses. A second helper reads the same old amount in that time. The documentation of `limitedParallelism` has a heading for this: "It is not a mutex!"

`NotAMutex` runs three helpers on a view with one thread. Each helper prints a line, pauses for 20 ms, and prints a second line. The first part of the output was the same in three runs on the test Mac:

```text
limitedParallelism(1):
  helper 0: read the list
  helper 1: read the list
  helper 2: read the list
  helper 0: write the list
  helper 1: write the list
  helper 2: write the list
```

All three helpers read before the first one wrote. Each one then writes its own total, so two of the three additions are lost.

How bad is it with 100 helpers? `FlourList` adds 100 scoops of 100 g with this code. Its first line was `flour = 100 g of 10,000`, in each of three runs. The list kept one addition, and 99 were lost.

Code that needs the state for itself from its first line to its last line is a critical section. In a coroutine, each suspension point opens that section to a different coroutine. This includes a suspension point inside a function that you call.

The Java twin shows the same order. One thread runs the tasks, and an async step between the read and the write lets the next task in.

Next action: use the simulator below, and then run the box."""

ISO1 = iso("co-10", "pen")   # the scene is in brief/gen/iso/co-10.js
FIG1 = figure("Helper A paused at the recipe book, so helper B read the same 200 g",
              "Two helpers and one shopping list on a view with one thread. The numbers give the order of the events, and 200 g is an example.",
              ISO1["svg"], ISO1["phone"],
              "The order is from `NotAMutex`: each helper read before the first one wrote, in three runs on the test Mac. With 100 helpers, `FlourList` printed 100 g of 10,000 g.",
              legend=ISO1["legend"])

def helper(name):
    return {"name": name, "steps": [
        {"op": "read", "var": "flour", "reg": "before", "code": "val before = grams[\"flour\"] ?: 0L"},
        {"op": "note", "code": "val more = units.toGrams(1, \"scoop\")   // pauses: the thread is free"},
        {"op": "add", "reg": "before", "n": 100, "code": "val after = before + more   // 100 g"},
        {"op": "write", "var": "flour", "reg": "before", "code": "grams[\"flour\"] = after"},
    ]}

SIM = {
 "title": "Two helpers on limitedParallelism(1)",
 "intro": "The two helpers run on a view with one thread, so only one runs at a time. But each one frees the thread when it pauses in units.toGrams. You are the scheduler: click a helper to run its next line. Find an order that ends with flour = 100 after two additions of 100 g.",
 "vars": {"flour": 0},
 "threads": [helper("helper A"), helper("helper B")],
 "goal": {"var": "flour", "eq": 100, "say": "A lost addition. The two helpers read 0 before the first one wrote. One coroutine at a time between suspension points is not one addition at a time."},
}

# ------------------------------------------------------------------ part 3
K_LOCK = """private val mutex = Mutex()

suspend fun add(item: String, amount: Long, unit: String) {
    val more = units.toGrams(amount, unit)        // 1. the slow call, before the lock
    mutex.withLock {                              // 2. waits with no thread
        grams[item] = (grams[item] ?: 0L) + more  // 3. read and write, with no pause between them
    }
}"""
J_LOCK = """// Java equivalent: a ReentrantLock around the same read and write
private final ReentrantLock lock = new ReentrantLock();

void add(String item, long amount, String unit) {
    long more = units.toGrams(amount, unit);      // 1. the slow call, before the lock
    lock.lock();                                  // 2. blocks the thread while it waits
    try { grams.merge(item, more, Long::sum); }   // 3. read and write
    finally { lock.unlock(); }
}"""

S2 = """Use a `Mutex` for steps that belong together, and keep each slow call out of it. A `Mutex` is the lock for coroutines.

`mutex.withLock { }` takes the lock, runs the block, and frees the lock in a `finally`. A coroutine that waits for the lock pauses, so it holds no thread. The holder keeps the lock while it pauses. This is the difference from the view.

`FlourList` runs the 100 helpers four times, with a lookup of 20 ms. One run on the test Mac printed:

```text
view, lookup in the middle   flour =    100 g of 10,000 in   34 ms
view, lookup first           flour = 10,000 g of 10,000 in   32 ms
Mutex, lookup in the middle  flour = 10,000 g of 10,000 in 2613 ms
Mutex, lookup first          flour = 10,000 g of 10,000 in   26 ms
```

The grams were the same in three runs. Line 3 is correct and slow: each helper holds the lock for its lookup, so the 100 lookups run one after the other. It took 2,613 to 2,650 ms. Line 4 does the lookup first. The 100 lookups run at the same time, and the lock is only around the read and the write: 26 to 33 ms.

""" + pair(K_LOCK, J_LOCK) + """

This is the solution of the lab. Line 2 of the output shows that the view is also correct when no pause is between its read and its write. Keep the lookup in the lock only when the answer must not become old before the write.

A `Mutex` has two limits:

1. It is not reentrant. A coroutine that holds the lock and calls `withLock` again waits for itself. `NotAMutex` printed `nested withLock -> timed out after 500 ms: it waits for itself`. Take the lock one time, at the top.
2. It has a price. In `SharedCounter`, a lock around each increment took 215 to 260 ms, and the atomic took 36 to 51 ms. Lock around a full piece of work, and use an atomic for one number.

The documentation of `Mutex` gives two more facts. The lock is fair: the coroutines get it in the order in which they asked. And it has the memory rules of a `synchronized` block.

The Java twin uses a `ReentrantLock`, with the same grams: 2,623 to 2,653 ms and 26 to 33 ms. A thread that waits for this lock blocks, and the same thread can take the lock two times.

Next action: run the box below, and write the time that you expect for line 3."""

rows2 = [("Mutex, lookup in the lock", 2613, "2,613 ms", "stone"), ("Mutex, lookup first", 26, "26 ms", "mint")]
aria2 = ("Bars: the time for 100 additions with a lookup of 20 milliseconds each. With the lookup inside the Mutex: 2,613 milliseconds. "
         "With the lookup before the Mutex: 26 milliseconds. The two versions gave 10,000 grams of 10,000.")
FIG2 = figure("With the lookup before the lock, 100 additions took 26 ms in place of 2,613 ms",
              "The time for 100 additions with a lookup of 20 ms each, in milliseconds. The two versions gave the correct 10,000 g.",
              bars(rows2, 2800, aria2, accent=1), pbars(rows2, 2800, aria2, 1),
              "One run of `FlourList` on the test Mac. Three runs: 2,613 to 2,650 ms, and 26 to 33 ms. The view with the lookup in the middle took 33 to 35 ms and kept 100 g.")

# ------------------------------------------------------------------ part 4
K_VT = """@Test
fun `the roast is ready after 3,500 ms`() = runTest {
    val roast = async {
        delay(3_000)                               // skipped: the clock jumps
        delay(500)
        "roast rested"
    }
    assertThat(roast.await()).isEqualTo("roast rested")
    assertThat(currentTime).isEqualTo(3_500)       // virtual milliseconds
}"""
J_VT = """// Java equivalent: the JDK has no test clock, so the test gives the code a clock that jumps
@Test
void theRoastIsReadyAfter3500Ms() {
    VirtualClock clock = new VirtualClock();       // a queue of tasks, in the order of their time
    List<String> log = new ArrayList<>();
    clock.after(3_000, () -> clock.after(500, () -> log.add("roast rested")));
    clock.advanceUntilIdle();
    assertThat(log).containsExactly("roast rested");
    assertThat(clock.now()).isEqualTo(3_500);
}"""

S3 = """Test code that waits with `runTest`. It skips each `delay`, and a virtual clock keeps the order of the events.

A test with real waits is slow, and its time changes with the load of the computer. `runTest` is a function of the library `kotlinx-coroutines-test`. It runs the test on a test dispatcher with a virtual clock: a clock that jumps to the next `delay` in place of a wait.

""" + pair(K_VT, J_VT) + """

`currentTime` is the virtual clock in milliseconds. The test compares it with an exact number, because the virtual time does not change with the load.

`VirtualTime` calls `runTest` from a plain `main`. One coroutine cooks soup for 1,000 ms, adds salt for 200 ms and bakes bread for 2,000 ms. A second one cooks the roast for 3,000 ms, and lets it rest for 500 ms. One run on the test Mac printed:

```text
virtual  1000 ms (real   91 ms)  soup simmered
virtual  1200 ms (real  102 ms)  soup seasoned
virtual  3000 ms (real  102 ms)  roast cooked
virtual  3200 ms (real  102 ms)  bread baked
virtual  3500 ms (real  102 ms)  roast rested
virtual  3500 ms (real  103 ms)  await returned
round 1: 3500 virtual ms took 104 ms of real time
round 2: 3500 virtual ms took 0 ms of real time
```

The virtual times were the same in three runs, and the order is the order of a real dinner. Round 1 took 96 to 129 ms, which includes the start of the test library. Round 2 took less than 1 ms.

You can also move the clock by hand:

- `advanceTimeBy(ms)` runs the work that is due before that time.
- `runCurrent()` runs the work that is due now.
- `advanceUntilIdle()` runs the work until the queue is empty.

At its end, `runTest` waits for each child coroutine of the test. A test cannot pass while its work is not done.

The JDK has no such clock. The Java twin has a small one: a queue of tasks in the order of their time. It printed the same five virtual times.

Next action: do the box below, and write the virtual time of each line before the run."""

rows3 = [("The dinner on the virtual clock", 3500, "3,500 virtual ms", "sky"), ("Round 1, real time", 104, "104 real ms", "stone"), ("Round 2, real time", 0, "0 real ms", "mint")]
aria3 = ("Bars: the dinner took 3,500 milliseconds on the virtual clock. The first round of runTest took 104 milliseconds of real time, "
         "which includes the start of the test library. The second round took less than 1 millisecond of real time.")
FIG3 = figure("A dinner of 3,500 virtual ms took less than 1 ms of real time in round 2",
              "The time of one dinner in `runTest`, in milliseconds: on the virtual clock, and on the real clock in two rounds.",
              bars(rows3, 3700, aria3, accent=2), pbars(rows3, 3700, aria3, 2),
              "One run of `VirtualTime` on the test Mac. Three runs: 96 to 129 ms in round 1, which includes the start of the library, and 0 ms in round 2.")

# ------------------------------------------------------------------ part 5
K_INJ = """class Bakery(private val io: CoroutineDispatcher = Dispatchers.IO) {
    suspend fun order(bread: String): String = withContext(io) {
        delay(1_000)
        "ticket for $bread"
    }
}

// in the test
val bakery = Bakery(io = StandardTestDispatcher(testScheduler))"""
J_INJ = """// Java equivalent: the timer is a parameter, and the test gives a clock that jumps
record Bakery(Timer timer) {
    CompletableFuture<String> order(String bread) {
        CompletableFuture<String> ticket = new CompletableFuture<>();
        timer.after(1_000, () -> ticket.complete("ticket for " + bread));
        return ticket;
    }
}

// in the test
Bakery bakery = new Bakery(clock);"""

S4 = """Make each dispatcher a parameter. `runTest` skips only the delays on its own test dispatcher.

Code that moves to `Dispatchers.IO` or `Dispatchers.Default` leaves the test dispatcher. Its `delay` is then a real wait, and the virtual clock does not see it. The fix is a parameter with the real dispatcher as the default:

""" + pair(K_INJ, J_INJ) + """

`testScheduler` is the clock of the test. A `StandardTestDispatcher(testScheduler)` is a dispatcher on that clock. `InjectedClock` orders bread three times. One run on the test Mac printed:

```text
Dispatchers.IO:          ticket for rye, virtual    0 ms, real 1017 ms
StandardTestDispatcher:  ticket for rye, virtual 1000 ms, real    0 ms
withTimeoutOrNull(5_000) and Dispatchers.IO: null, virtual 5000 ms, real    0 ms
```

The lines were the same in three runs, with real times of 1,012 to 1,022 ms and 0 to 1 ms:

1. With `Dispatchers.IO`, the test waited one real second, and `currentTime` stayed at 0.
2. With the injected test dispatcher, the clock jumped to 1,000 ms, and the test took less than 1 ms.
3. A `withTimeout` in `runTest` uses the virtual clock. The real work on `Dispatchers.IO` was not done, and the test dispatcher had no other work. So the clock jumped to 5,000 ms, and the limit ended the order at once.

Line 3 is a test that fails for a wrong reason. The bakery needs 1 second, the limit is 5 seconds, and the result is `null`. The fix is the same: inject the dispatcher, so that the work and the limit use one clock.

`runTest` has a limit of its own, on the real clock. The source of the library gives 60 seconds as the default. Change it with `runTest(timeout = 10.seconds)`.

The Java twin gives the bakery a timer. With a real timer, the order took 1,011 to 1,016 ms. With the clock that jumps, it took less than 1 ms.

Next action: run the box below, and find the line where the real time is 1 second."""

rows4 = [("Dispatchers.IO in the class", 1017, "1,017 real ms", "stone"), ("An injected test dispatcher", 0, "0 real ms", "mint")]
aria4 = ("Bars: the real time of one test that orders bread with a delay of 1,000 milliseconds. With Dispatchers.IO in the class: 1,017 "
         "milliseconds, and the virtual clock stayed at 0. With an injected test dispatcher: less than 1 millisecond, and the virtual clock showed 1,000.")
FIG4 = figure("With Dispatchers.IO in the class, the test waited 1,017 real ms for a delay of 1,000 ms",
              "The real time of one test of `Bakery.order`, in milliseconds. The dashed mark is the `delay` in the bakery.",
              bars(rows4, 1100, aria4, accent=0, ref=(1000, "the delay: 1,000 ms")),
              pbars(rows4, 1100, aria4, 0, (1000, "the delay: 1,000 ms")),
              "One run of `InjectedClock` on the test Mac. Three runs: 1,012 to 1,022 ms with a virtual time of 0 ms, and 0 ms with a virtual time of 1,000 ms.")

# ------------------------------------------------------------------ part 6
K_UNC = """val seen = mutableListOf<String>()
backgroundScope.launch(UnconfinedTestDispatcher(testScheduler)) {
    orders.collect { seen += it }      // the collector waits at collect before the next line runs
}
orders.emit("soup")"""
J_UNC = """// Java equivalent: a direct executor runs the task in execute(), so the listener is there before emit
List<String> seen = new ArrayList<>();
Executor direct = Runnable::run;
direct.execute(() -> orders.listen(seen::add));
orders.emit("soup");"""

S5 = """Know when a new coroutine starts in a test. With the default dispatcher of `runTest`, `launch` only puts the coroutine in a queue.

The default is a `StandardTestDispatcher`. A new coroutine starts when the test body pauses or moves the clock. So you decide when each child runs. `UnconfinedTestDispatcher(testScheduler)` is the second choice: it starts a new coroutine at once, and runs it to its first pause.

`TestDispatchers` shows the two. Its output was the same in three runs on the test Mac:

```text
StandardTestDispatcher:   [after launch, child ran]
UnconfinedTestDispatcher: [child ran, after launch]
a collector on the standard dispatcher got:   []
a collector on the unconfined dispatcher got: [soup]
```

Lines 3 and 4 show why the difference matters. A `SharedFlow` with no replay gives a value only to the collectors that wait at that time. The demo starts a collector with `launch`, and emits `soup` in the next line.

On the standard dispatcher, the collector was still in the queue, so it got no value. On the unconfined dispatcher, the collector waited at `collect` before the next line ran:

""" + pair(K_UNC, J_UNC) + """

A second fix keeps the standard dispatcher: call `runCurrent()` between the `launch` and the `emit`.

One rule for a test with more than one dispatcher: give each one the same `testScheduler`. Two schedulers are two clocks.

The Java twin uses two executors. An executor with a queue keeps a task until the test runs the queue, and its listener got no event. A direct executor runs the task in `execute`, and its listener got `soup`.

Next action: run the box below, and write the four lists that you expect."""

def dispfig(wide):
    label = ("A comparison of two test dispatchers. On the standard test dispatcher, launch puts the collector in a queue, the emit of soup comes "
             "first, and the collector got no value. On the unconfined test dispatcher, the collector starts in launch, and it got soup.")
    if wide:
        s = Svg(700, 142, label)
        s.text(335, 18, "StandardTestDispatcher", "lbl").text(575, 18, "UnconfinedTestDispatcher", "lbl")
        s.text(10, 56, "After launch, the collector", "lbl", "start").text(10, 110, "The collector got", "lbl", "start")
        s.card(230, 30, 210, 42, "waits in the queue", "stone").card(470, 30, 210, 42, "waits at collect", "mint")
        s.card(230, 84, 210, 42, "[ ]", "acc").card(470, 84, 210, 42, "[soup]", "mint")
        return s.svg()
    s = Svg(340, 124, label)
    s.card(10, 6, 320, 50, "StandardTestDispatcher", "acc", sub="collector in the queue: it got [ ]")
    s.card(10, 68, 320, 50, "UnconfinedTestDispatcher", "mint", sub="collector at collect: it got [soup]")
    return s.svg()

FIG5 = figure("On the standard test dispatcher, the collector was still in the queue and got no value",
              "The state of a collector that the test starts with `launch`, and the values that it got from a `SharedFlow` with no replay.",
              dispfig(True), dispfig(False),
              "From the last two lines of `TestDispatchers` on the test Mac, the same in three runs.")

# ------------------------------------------------------------------ part 7
K_BG = """@Test
fun `the probe polls each second`() = runTest {
    var polls = 0
    backgroundScope.launch { while (true) { delay(1_000); polls++ } }   // cancelled at the end of the test
    advanceTimeBy(5_500)
    assertThat(polls).isEqualTo(5)
}"""
J_BG = """// Java equivalent: the test keeps a handle, and cancels the task by hand
@Test
void theProbePollsEachSecond() {
    AtomicLong polls = new AtomicLong();
    AtomicBoolean cancelled = clock.every(1_000, polls::incrementAndGet);
    clock.advanceTimeBy(5_500);
    assertThat(polls.get()).isEqualTo(5);
    cancelled.set(true);                   // the work that backgroundScope does in Kotlin
}"""

S6 = """Start a coroutine that never ends in `backgroundScope`. `runTest` cancels the coroutines of that scope when the test body ends.

Some coroutines have no end: a loop that reads the oven probe each second, or a collector of a `StateFlow`. `runTest` waits for each child of the test. A child with no end keeps the test open until the real limit.

""" + pair(K_BG, J_BG) + """

`BackgroundPoller` starts such a loop two times: in `backgroundScope`, and as a plain child with a limit of 2 seconds. One run on the test Mac printed:

```text
backgroundScope: 5 polls after advanceTimeBy(5_500)
backgroundScope: 5 polls after advanceUntilIdle(), virtual 5500 ms
backgroundScope: runTest returned after 72 real ms
test body:       5 polls after advanceTimeBy(5_500)
test body:       UncompletedCoroutinesError after 2045 real ms, and 9,638,338 polls
                 After waiting for 2s, there were active child jobs
```

The first three lines were the same in three runs, with 70 to 78 ms. Two facts are in them:

1. `advanceTimeBy` moves the work of `backgroundScope`: 5 polls in 5,500 virtual ms.
2. `advanceUntilIdle()` does not wait for that work. The clock stayed at 5,500 ms.

The last three lines are the loop as a plain child. The test body ended, and `runTest` waited for the loop. The loop ran more than 9 million times on the virtual clock, until the real limit of 2 seconds. The error is `UncompletedCoroutinesError`, and its message names `backgroundScope`. With the default limit, this test takes 60 seconds.

The Java twin has no such scope. Its test clock gives a handle for the task, and the test must cancel it. Without the cancel, the queue of the clock was not empty after 1,000,000 polls.

Next action: run the box below, and find the line with the error."""

rows6 = [("The loop in backgroundScope", 72, "72 real ms: the test passes", "mint"), ("The loop as a child of the test", 2045, "2,045 real ms: an error", "stone")]
aria6 = ("Bars: the real time of runTest with a loop that never ends. With the loop in backgroundScope, runTest returned after 72 milliseconds. "
         "With the loop as a child of the test, runTest threw UncompletedCoroutinesError after 2,045 milliseconds. The limit of the demo is 2,000 milliseconds.")
FIG6 = figure("With the loop as a child of the test, runTest failed at its limit of 2 seconds",
              "The real time until `runTest` returned or failed, in milliseconds, for a loop that never ends. The dashed mark is the limit of the demo.",
              bars(rows6, 2300, aria6, accent=1, ref=(2000, "the limit: 2,000 ms")),
              pbars(rows6, 2300, aria6, 1, (2000, "the limit: 2,000 ms")),
              "One run of `BackgroundPoller` on the test Mac. Three runs: 70 to 78 ms, and 2,041 to 2,046 ms. The default limit of `runTest` is 60 seconds.")

# ------------------------------------------------------------------ worked example
W_K1 = """suspend fun orderWithRetry(call: suspend () -> String): String {
    var wait = 200L
    repeat(4) {
        try {
            return call()
        } catch (e: IOException) {
            delay(wait)        // a cancel in this wait ends the loop
            wait *= 2
        }
    }
    return call()
}"""
W_J1 = """// Java equivalent: the retry gets its timer as a parameter
static CompletableFuture<String> orderWithRetry(Timer timer, Callable<String> call) {
    CompletableFuture<String> result = new CompletableFuture<>();
    attempt(timer, call, result, 1, 200);
    return result;
}

private static void attempt(Timer timer, Callable<String> call, CompletableFuture<String> result, int n, long wait) {
    if (result.isCancelled()) return;
    try {
        result.complete(call.call());
    } catch (IOException e) {
        if (n == 5) result.completeExceptionally(e);
        else timer.after(wait, () -> attempt(timer, call, result, n + 1, wait * 2));
    } catch (Exception e) {
        result.completeExceptionally(e);
    }
}"""
W_K2 = """val realAt = mutableListOf<Long>()
runBlocking {
    orderWithRetry {
        realAt += realSince(t0)
        if (realAt.size < 4) throw IOException("busy") else "ticket 42"
    }
}
// realAt = [0, 209, 616, 1418]: a test must compare with a window, not with a number"""
W_J2 = """List<Long> realAt = new ArrayList<>();
orderWithRetry(real, () -> {                       // real: a timer on the real clock
    realAt.add((System.nanoTime() - t0) / 1_000_000);
    if (realAt.size() < 4) throw new IOException("busy");
    return "ticket 42";
}).join();
// realAt = [3, 211, 621, 1428]"""
W_K3 = """val virtualAt = mutableListOf<Long>()
runTest {
    orderWithRetry {
        virtualAt += currentTime                   // virtual milliseconds
        if (virtualAt.size < 4) throw IOException("busy") else "ticket 42"
    }
}
// virtualAt = [0, 200, 600, 1400], in each run"""
W_J3 = """VirtualClock clock = new VirtualClock();
List<Long> virtualAt = new ArrayList<>();
CompletableFuture<String> order = orderWithRetry(clock, () -> {
    virtualAt.add(clock.now());
    if (virtualAt.size() < 4) throw new IOException("busy");
    return "ticket 42";
});
clock.advanceUntilIdle();
// virtualAt = [0, 200, 600, 1400]"""
W_K4 = """runTest {
    var calls = 0
    val job = launch { orderWithRetry { calls++; throw IOException("busy") } }
    advanceTimeBy(300)     // attempts at 0 and 200 ms; the loop now waits until 600 ms
    job.cancel()
    advanceUntilIdle()
    // calls = 2
}"""
W_J4 = """VirtualClock clock = new VirtualClock();
int[] calls = {0};
CompletableFuture<String> busy = orderWithRetry(clock, () -> { calls[0]++; throw new IOException("busy"); });
clock.advanceTimeBy(300);
busy.cancel(false);
clock.advanceUntilIdle();
// calls[0] = 2"""
W_K5 = """suspend fun orderWithRunCatching(call: suspend () -> String): String {
    var wait = 200L
    repeat(4) {
        runCatching { return call() }.onFailure { runCatching { delay(wait) } }   // also catches the cancel
        wait *= 2
    }
    return call()
}"""
W_J5 = """// Java equivalent of the mistake: a retry that does not look at the cancel
private static void attempt(Timer timer, Callable<String> call, CompletableFuture<String> result, int n, long wait) {
    // no check of result.isCancelled(): each timer task makes one more attempt
    try {
        result.complete(call.call());
    } catch (Exception e) {
        if (n == 5) result.completeExceptionally(e);
        else timer.after(wait, () -> attempt(timer, call, result, n + 1, wait * 2));
    }
}"""

# ------------------------------------------------------------------ the record
L = {
 "id": "co-10",
 "format": 2,
 "title": "Shared state and testing coroutines",
 "minutes": 70,
 "goal": "By the end, you can guard shared state between coroutines with an atomic or a `Mutex`, and say why `limitedParallelism(1)` is not a lock. You can test code that waits on a virtual clock with `runTest`.",
 "before": [
  {"id": "conc-03", "idea": "`count++` is three steps, and two threads can lose an update between them."},
  {"id": "co-04", "idea": "A dispatcher gives a coroutine its thread, and `withContext` moves a block to a different dispatcher."},
  {"id": "co-05", "idea": "A cancel comes to a coroutine as a `CancellationException` at a suspension point."}
 ],
 "warmup": {
  "q": "100 coroutines run on `Dispatchers.Default.limitedParallelism(1)`. Each one reads `grams[\"flour\"]`, calls a suspend function that returns 100 after 20 ms, and writes the old value plus 100. The start value is 0. What is the value at the end?",
  "options": ["10,000, because only one coroutine runs at a time on the view", "A different number below 10,000 in each run, as with threads", "100, because each coroutine reads 0 before the first one writes", "The code throws, because a view with one thread accepts only one coroutine"],
  "answer": 2,
  "why": "`FlourList` printed `flour = 100 g of 10,000` for this code, in each of three runs on the test Mac. The view runs one coroutine at a time only between suspension points. Each coroutine pauses in the suspend call, so the next one runs and reads 0 too. After 20 ms, each one writes 0 + 100."
 },
 "sections": [
  {"h": "Coroutines on `Dispatchers.Default` race like threads", "body": S0, "figure": FIG0,
   "refs": [{"title": "Shared mutable state and concurrency (Kotlin documentation)", "url": "https://kotlinlang.org/docs/shared-mutable-state-and-concurrency.html", "kind": "read"}],
   "try": {"title": "Count a million peas in five ways", "minutes": 3,
    "steps": ["Read `SharedCounter.kt`, and write which of the five counters get to 1,000,000.",
              "Run the command of the box from the `labs` folder, two times.",
              "Run the Java twin, which has 8 threads and a `ReentrantLock`."],
    "code": demo("SharedCounter"),
    "expect": "The plain and the `@Volatile` counter end below 1,000,000, with a different number in each run. On the test Mac they counted 215,532 to 378,793 and 150,972 to 323,180. `AtomicLong`, `Mutex.withLock` and the view counted 1,000,000 each time, in 36 to 51 ms, 215 to 260 ms, and 445 to 580 ms.\n\nThe Java twin: 121,316 to 336,043 for the plain field, and 171,559 to 204,065 for the volatile field. Its `AtomicLong` took 36 to 39 ms, and its `ReentrantLock` 16 to 20 ms. Your numbers differ."}},
  {"h": "A view with one thread is not a lock", "body": S1, "figure": FIG1, "sim": SIM,
   "refs": [{"title": "limitedParallelism (kotlinx.coroutines API)", "url": "https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-core/kotlinx.coroutines/-coroutine-dispatcher/limited-parallelism.html", "kind": "docs"}],
   "try": {"title": "Let three helpers read before one writes", "minutes": 3,
    "steps": ["Read `NotAMutex.kt`, and write the order of the six lines that you expect for the view.",
              "Run the command of the box, and compare the part `limitedParallelism(1)`.",
              "Compare it with the part `Mutex.withLock`.",
              "Run the Java twin, and read its last line."],
    "code": demo("NotAMutex"),
    "expect": "On the view, the three `read the list` lines come before the first `write the list`. With the `Mutex`, each helper reads and writes before the next one starts. Then come two lines: the nested `withLock` ends after 500 ms with no result, and the nested `withLock(owner)` throws `IllegalStateException: This mutex is already locked`. The same in three runs on the test Mac.\n\nThe Java twin: the three reads come first on its one thread. With the `ReentrantLock`, each helper reads and writes in one piece. Its last line is `nested lock -> inner (hold count 2)`."}},
  {"h": "A `Mutex` keeps the lock while its holder pauses", "body": S2, "figure": FIG2,
   "refs": [{"title": "Mutex (kotlinx.coroutines API)", "url": "https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-core/kotlinx.coroutines.sync/-mutex/", "kind": "docs"}],
   "try": {"title": "Add 100 scoops in four ways", "minutes": 3,
    "steps": ["Read `FlourList.kt`, and write the grams and the time that you expect for each of the four lines.",
              "Run the command of the box.",
              "Run the Java twin, and compare its two lines with a lock."],
    "code": demo("FlourList"),
    "expect": "On the test Mac, the view with the lookup in the middle kept 100 g, in 33 to 35 ms. The three other lines gave 10,000 g. The view with the lookup first took 24 to 33 ms. The `Mutex` with the lookup in the middle took 2,613 to 2,650 ms, and with the lookup first 26 to 33 ms.\n\nThe Java twin: 100 g in 42 to 48 ms on one thread. With the `ReentrantLock`, 10,000 g in 2,623 to 2,653 ms, and in 25 to 33 ms with the lookup first."}},
  {"h": "`runTest` skips each delay on a virtual clock", "body": S3, "figure": FIG3,
   "refs": [{"title": "runTest (kotlinx-coroutines-test API)", "url": "https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-test/kotlinx.coroutines.test/run-test.html", "kind": "docs"}],
   "try": {"title": "Cook a dinner of 3,500 ms in no time", "minutes": 3,
    "steps": ["Read `VirtualTime.kt`, and write the virtual time of each of the six lines.",
              "Run the command of the box, and compare.",
              "Run the Java twin, and read its class `VirtualClock`."],
    "code": demo("VirtualTime"),
    "expect": "The lines come at 1,000, 1,200, 3,000, 3,200 and 3,500 virtual ms, and `await returned` at 3,500. On the test Mac, round 1 took 96 to 129 ms of real time, and round 2 took 0 ms. Your real times differ.\n\nThe Java twin prints the same five virtual times. Its round 1 took 31 to 39 ms, and its round 2 took 0 ms."}},
  {"h": "Only a delay on the test dispatcher is virtual", "body": S4, "figure": FIG4,
   "refs": [{"title": "kotlinx-coroutines-test (API reference)", "url": "https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-test/", "kind": "docs"}],
   "try": {"title": "Order bread on two clocks", "minutes": 3,
    "steps": ["Read `InjectedClock.kt`, and write the virtual and the real time that you expect for each line.",
              "Run the command of the box, and compare.",
              "Run the Java twin, and find the parameter that makes the difference."],
    "code": demo("InjectedClock"),
    "expect": "On the test Mac: `Dispatchers.IO` gave a virtual time of 0 ms and a real time of 1,012 to 1,022 ms. The test dispatcher gave 1,000 virtual ms and 0 real ms. The line with `withTimeoutOrNull` gave `null`, with 5,000 virtual ms and 0 to 1 real ms.\n\nThe Java twin: 1,011 to 1,016 real ms with the real timer, and 1,000 virtual ms in 0 real ms with the clock."}},
  {"h": "The standard test dispatcher puts a new coroutine in a queue", "body": S5, "figure": FIG5,
   "refs": [{"title": "UnconfinedTestDispatcher (kotlinx-coroutines-test API)", "url": "https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-test/kotlinx.coroutines.test/-unconfined-test-dispatcher.html", "kind": "docs"}],
   "try": {"title": "Start a collector too late", "minutes": 3,
    "steps": ["Read `TestDispatchers.kt`, and write the four lists that you expect.",
              "Run the command of the box, and compare.",
              "Run the Java twin, and compare its two executors with the two dispatchers."],
    "code": demo("TestDispatchers"),
    "expect": "`[after launch, child ran]` for the standard dispatcher, and `[child ran, after launch]` for the unconfined one. The collector on the standard dispatcher got `[]`, and the collector on the unconfined dispatcher got `[soup]`. The same in three runs on the test Mac.\n\nThe Java twin prints the same four lists: `[after execute, task ran]`, `[task ran, after execute]`, `[]` and `[soup]`."}},
  {"h": "`backgroundScope` is for a coroutine that never ends", "body": S6, "figure": FIG6,
   "refs": [{"title": "TestScope and backgroundScope (kotlinx-coroutines-test API)", "url": "https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-test/kotlinx.coroutines.test/-test-scope/", "kind": "docs"}],
   "try": {"title": "Keep a test open for two seconds", "minutes": 3,
    "steps": ["Read `BackgroundPoller.kt`, and write which of the two `runTest` calls fails.",
              "Run the command of the box. It takes 2 seconds.",
              "Run the Java twin, and read its last two lines."],
    "code": demo("BackgroundPoller"),
    "expect": "The first `runTest` prints 5 polls two times, and returns after 70 to 78 real ms on the test Mac. The second one prints 5 polls, and then fails with `UncompletedCoroutinesError` after 2,041 to 2,046 real ms. The loop ran more than 9 million times before that.\n\nThe Java twin prints 5 polls. Without a cancel, its clock was not idle after 1,000,005 polls. After the cancel, it was idle."}}
 ],
 "analogy": "A shopping list hangs on a board in the kitchen, with one pen on a string. Each helper who sees an empty jar adds to the list. Helper A reads \"flour: 200 g\", puts the pen down, and goes to the recipe book to look up one scoop. Helper B takes the free pen, and reads 200 g too. Each one then writes 300 g. The house rule \"one person with the pen\" held, and one scoop is lost.\n\nA `Mutex` is a helper who keeps the pen in the hand at the recipe book. The picture breaks at the wait. A real helper who waits for the pen stands in the kitchen. A coroutine that waits for a `Mutex` holds no thread.",
 "in_your_world": "You meet shared state in each service with a cache, a counter or a map of open sessions. You meet `runTest` in each test of a retry, a limit or a poll loop. In a review, search for `limitedParallelism(1)` that guards a variable, and look for a suspend call in the guarded block. Look also for a class that names `Dispatchers.IO` in its body: its test waits in real time.",
 "mistake": "The usual mistake is a view with one thread as a lock. `withContext(oneThread) { read; suspend call; write }` looks safe, because only one coroutine runs at a time. But the coroutine frees the thread at the suspend call, and the next one reads the same old value. `FlourList` kept 100 g of 10,000 g with this code. Do the suspend call first, and then read and write with no pause between them. When the call must be in the middle, hold a `Mutex` around all three steps.",
 "compare": {
  "title": "A dinner budget: ReentrantLock and Mutex",
  "java": {"title": "DinnerBudget.java", "src": "class DinnerBudget {\n    private final long limitCents;\n    private long spentCents = 0;\n    private final ReentrantLock lock = new ReentrantLock();\n\n    DinnerBudget(long limitCents) { this.limitCents = limitCents; }\n\n    boolean buy(String item) {\n        long price = shop.priceOf(item);                  // 1. the slow call, before the lock (blocks a thread)\n        lock.lock();                                      // 2. blocks the thread while it waits\n        try {\n            if (spentCents + price > limitCents) return false;\n            spentCents += price;                          // 3. the check and the change together\n            return true;\n        } finally {\n            lock.unlock();\n        }\n    }\n}"},
  "kotlin": {"title": "DinnerBudget.kt", "src": "class DinnerBudget(private val limitCents: Long) {\n    private var spentCents = 0L\n    private val mutex = Mutex()\n\n    suspend fun buy(item: String): Boolean {\n        val price = shop.priceOf(item)                    // 1. the slow call, before the lock (pauses)\n        return mutex.withLock {                           // 2. pauses while it waits, and holds no thread\n            if (spentCents + price > limitCents) return@withLock false\n            spentCents += price                           // 3. the check and the change together\n            true\n        }\n    }\n}"},
  "note": "The form is the same: ask the shop for the price first, and then do the check and the change in one lock. `FlourList` and its twin measured this form: 26 to 33 ms for 100 additions in the two languages.\n\nTwo things differ. A thread that waits for a `ReentrantLock` blocks, and a coroutine that waits for a `Mutex` pauses. And the Java lock is reentrant: the twin of `NotAMutex` printed a hold count of 2. The nested `withLock` of Kotlin got no lock in 500 ms.\n\nThe Kotlin version has one more trap. Replace the `Mutex` with a view of one thread, and move the call to the shop into the block. The code compiles, and it loses updates."
 },
 "worked": {
  "title": "Test a retry and do not wait for it",
  "steps": [
   {"say": "A helper orders bread by phone. When the line is busy, the call throws an `IOException`, and the helper tries again. The limit is 5 attempts, with waits of 200, 400, 800 and 1,600 ms. This is the function of the demo `RetryOnVirtualTime`. Its `catch` names `IOException` only, so a cancel in the `delay` leaves the loop.",
    "code": W_K1, "lang": "kotlin", "alt_code": W_J1, "alt_lang": "java"},
   {"say": "First, a test on real time. The bakery answers at attempt 4, so the waits are 200 + 400 + 800 = 1,400 ms. One run on the test Mac gave attempts at 0, 209, 616 and 1,418 ms. The test took 1,411 to 1,419 ms in three runs, and the times were different in each run.",
    "code": W_K2, "lang": "kotlin", "alt_code": W_J2, "alt_lang": "java"},
   {"say": "Now the same test in `runTest`. Each `delay` is on the test dispatcher, so the clock jumps. The attempts came at exactly 0, 200, 600 and 1,400 virtual ms in three runs. The test took 1 to 2 ms of real time. The test can compare with exact numbers.",
    "code": W_K3, "lang": "kotlin", "alt_code": W_J3, "alt_lang": "java"},
   {"say": "A test that real time cannot do well: a cancel in a wait must stop the retries. On the virtual clock, the test stops between attempt 2 and attempt 3. The demo printed `2 attempts` in each run.",
    "code": W_K4, "lang": "kotlin", "alt_code": W_J4, "alt_lang": "java"},
   {"say": "The same test finds a known mistake. This version has `runCatching` around the attempt and around the wait. `runCatching` catches each exception, and the `CancellationException` of the cancel is one of them. The demo printed `5 attempts` for it: after the cancel, each `delay` threw at once, and the loop made all its attempts. Catch only the exceptions that a new attempt can repair.",
    "code": W_K5, "lang": "kotlin", "alt_code": W_J5, "alt_lang": "java"}
  ]
 },
 "lab": {
  "title": "Repair a shared shopping list, and write a retry with backoff",
  "minutes": 15,
  "files": [f"{lab}/main/{P}/ShoppingList.kt", f"{lab}/main/{P}/Retry.kt"],
  "run": "./gradlew :coroutines:test --tests 'workbench.coroutines.l10.*'",
  "steps": [
   "Read `SharedStateAndTestingTest.kt`: each test runs on the virtual clock. Run the tests: on the test Mac, all seven failed.",
   "In `ShoppingList.add`, call `units.toGrams` first, before a lock. Then do the read and the write in `mutex.withLock { }`.",
   "Use the `Mutex` in `total` too, and delete the view with one thread.",
   "Write `retryWithBackoff` in `Retry.kt`: a loop with `try` and `catch`, a `delay` between two attempts, and a wait that grows.",
   "Run the tests two times, and write the result of each run."
  ],
  "hints": [
   "With the start code, the test `100 helpers adding at once all land` gets 100 where it expects 10,000. The second test gets 0 virtual ms where it expects 50: the lookups ran on a real thread of `Dispatchers.Default`.",
   "A `Duration` times a `Double` is a `Duration`: `wait = (wait * factor).coerceAtMost(maxDelay)`. Make the last attempt after the loop, so that its exception goes to the caller.",
   "Catch `CancellationException` before `Exception`, and throw it again. Put the `delay` after the `try` block, not in it: a cancel in the wait then ends the loop."
  ],
  "done_when": "All seven tests in `SharedStateAndTestingTest` pass in two runs in sequence."
 },
 "drill": {
  "title": "Write a safe count and a test on the virtual clock from memory",
  "minutes": 5,
  "prompt": "Close this page. Write `class PlateCounts` with `suspend fun serve(dish: String)`. It calls the suspend function `kitchen.plateUp(dish)` first, and then adds one to the count of that dish. Many coroutines on `Dispatchers.Default` call it.\n\nThen write a `runTest` test. A loop polls each second and never ends. The test checks that the loop polled 3 times after 3,500 virtual ms. Compare your code with the answer.",
  "answer": {"lang": "kotlin", "src": "class PlateCounts(private val kitchen: Kitchen) {\n    private val counts = HashMap<String, Int>()\n    private val mutex = Mutex()\n\n    suspend fun serve(dish: String) {\n        kitchen.plateUp(dish)                      // pauses: keep it out of the lock\n        mutex.withLock { counts[dish] = (counts[dish] ?: 0) + 1 }\n    }\n}\n\n@Test\nfun `polls each second`() = runTest {\n    var polls = 0\n    backgroundScope.launch { while (true) { delay(1_000); polls++ } }   // never ends\n    advanceTimeBy(3_500)\n    assertThat(polls).isEqualTo(3)\n}",
             "alt": {"lang": "java", "title": "Java equivalent", "src": "// Java equivalent: a map with an atomic step, and a test clock with a handle for the task\nclass PlateCounts {\n    private final ConcurrentHashMap<String, Integer> counts = new ConcurrentHashMap<>();\n\n    void serve(String dish) {\n        kitchen.plateUp(dish);                     // blocks: keep it out of a lock\n        counts.merge(dish, 1, Integer::sum);       // one atomic step\n    }\n}\n\n@Test\nvoid pollsEachSecond() {\n    AtomicLong polls = new AtomicLong();\n    AtomicBoolean cancelled = clock.every(1_000, polls::incrementAndGet);\n    clock.advanceTimeBy(3_500);\n    assertThat(polls.get()).isEqualTo(3);\n    cancelled.set(true);\n}"}}
 },
 "recap": [
  "Coroutines on `Dispatchers.Default` race like threads. `@Volatile` does not make `count++` safe. An atomic does, for one value.",
  "`limitedParallelism(1)` runs one coroutine at a time only between suspension points. A read, a suspend call and a write on it lose updates.",
  "A `Mutex` keeps the lock while its holder pauses. It is fair and not reentrant. Do the slow call before the lock.",
  "`runTest` skips each `delay` on a virtual clock, and `currentTime` reads that clock.",
  "A delay on a real dispatcher stays real. Make each dispatcher a parameter, and give the test a `StandardTestDispatcher(testScheduler)`.",
  "The standard test dispatcher puts a new coroutine in a queue. A coroutine that never ends goes in `backgroundScope`."
 ],
 "quiz": [
  {"q": "A function runs `mutex.withLock { if (spent + price <= limit) spend(price) }`. The function `spend` calls `mutex.withLock { spent += price }` on the same `Mutex`. What occurs at the first call?",
   "options": ["It works, because a coroutine can take a lock that it holds", "The `Mutex` throws `IllegalStateException` at the second `withLock`", "The inner `withLock` waits with no end", "The inner `withLock` does not run its block, so `spent` stays the same"],
   "answer": 2,
   "why": "A `Mutex` is not reentrant. The inner `withLock` pauses until the lock is free, and the holder of the lock is the code that waits. `NotAMutex` printed `timed out after 500 ms: it waits for itself` for this case. The exception comes only when you give the two calls the same owner."},
  {"q": "Many coroutines on `Dispatchers.Default` count the plates of each dish. Each update is \"add one\". Which tool fits?",
   "options": ["An atomic for each dish", "A view from `limitedParallelism(1)` around the full kitchen", "A `Mutex` that a coroutine holds while it cooks the dish", "`@Volatile` on the field that holds the map"],
   "answer": 0,
   "why": "Each update is one step on one value, so an atomic is correct and fast. In `SharedCounter`, a million increments took 36 to 51 ms with an atomic, and 215 to 260 ms with a `Mutex`. A lock around the cooking makes each dish wait for each other dish. `@Volatile` lost peas in the same demo."},
  {"q": "In `runTest`, the code under test calls `withContext(Dispatchers.IO) { delay(2_000) }`. What does the test see?",
   "options": ["`currentTime` jumps to 2,000, and the test ends at once", "The test fails at once, because `runTest` does not accept `Dispatchers.IO`", "`currentTime` jumps to 2,000, but only after `advanceUntilIdle()`", "The test waits 2 real seconds, and `currentTime` stays at 0"],
   "answer": 3,
   "why": "Only a delay on the test dispatcher is virtual. `InjectedClock` printed a virtual time of 0 ms and a real time of 1,017 ms for a delay of 1,000 ms on `Dispatchers.IO`. Make the dispatcher a parameter, and give the test a `StandardTestDispatcher(testScheduler)`."},
  {"q": "A test body runs `launch { while (true) { delay(1_000); poll() } }`, checks the polls after `advanceTimeBy(3_500)`, and ends. What occurs?",
   "options": ["The test passes, because `runTest` cancels the loop when the body ends", "The test fails at the real limit of `runTest`", "The loop never runs, because `launch` only puts it in a queue", "`advanceTimeBy` throws, because the loop has no end"],
   "answer": 1,
   "why": "`runTest` waits for each child of the test, and this one has no end. `BackgroundPoller` got `UncompletedCoroutinesError` after its limit of 2 seconds, and the default limit is 60 seconds. Start such a loop in `backgroundScope`."},
  {"q": "A retry function has `runCatching { block() }` around each attempt, and it tries again after each failure. A cancel comes while an attempt waits in a call to the bakery. What occurs?",
   "options": ["The cancel counts as a failed attempt, and the loop goes on", "The retries stop at once, because `runCatching` does not catch a `CancellationException`", "The coroutine ends at once, and no `finally` block runs", "The function waits for the answer of the bakery, and then stops"],
   "answer": 0,
   "why": "`runCatching` catches each `Throwable`, and a cancel comes as a `CancellationException`. `RetryOnVirtualTime` printed `5 attempts` for a loop with `runCatching`, and `2 attempts` for a loop that catches only `IOException`. Throw a `CancellationException` again before you count a failure.",
   "from": "co-05"}
 ],
 "flashcards": [
  {"front": "Does `@Volatile` make `count++` safe between coroutines on `Dispatchers.Default`?", "back": "No. Each read and write is visible, but `count++` is still three steps. Use an atomic or a `Mutex`."},
  {"front": "What does `Mutex.withLock` do while a different coroutine holds the lock?", "back": "It pauses the caller, with no blocked thread, until the lock is free. The lock is fair."},
  {"front": "A coroutine holds a `Mutex`, and calls `withLock` on it again. What occurs?", "back": "It waits with no end: a `Mutex` is not reentrant."},
  {"front": "Why is `limitedParallelism(1)` not a lock?", "back": "It runs one coroutine at a time only between suspension points. At a pause, the next coroutine runs."},
  {"front": "What does `runTest` do with `delay(1_000)`?", "back": "It skips the wait. The virtual clock, `currentTime`, jumps by 1,000 ms."},
  {"front": "What is the difference between `StandardTestDispatcher` and `UnconfinedTestDispatcher` for `launch`?", "back": "Standard puts the coroutine in a queue. Unconfined starts it at once, and runs it to its first pause."},
  {"front": "Where does a coroutine that never ends go in a `runTest` test?", "back": "In `backgroundScope`. `runTest` cancels it when the test body ends."}
 ],
 "terms": [
  {"term": "Shared mutable state", "plain": "A variable that more than one coroutine or thread changes."},
  {"term": "Atomic", "plain": "A variable whose read, change and write are one step."},
  {"term": "Mutex", "plain": "The lock for coroutines. A coroutine that waits for it pauses, and blocks no thread."},
  {"term": "Suspension point", "plain": "A call where a coroutine can pause, such as `delay` or a call to a suspend function."},
  {"term": "Critical section", "plain": "Code that needs the state for itself from its first line to its last line."},
  {"term": "Confinement", "plain": "Only one coroutine or thread touches the state, so the state needs no lock."},
  {"term": "Virtual clock", "plain": "The clock of a test. It jumps to the next `delay` in place of a wait."},
  {"term": "backgroundScope", "plain": "A scope in `runTest` for work with no end. `runTest` cancels it when the test body ends."}
 ],
 "explain_back": {
  "prompt": "A friend replaced a `Mutex` with `Dispatchers.Default.limitedParallelism(1)` in a dinner budget, \"because only one coroutine runs at a time\". Each purchase asks the shop for the price between the read and the write of the spent amount. Tell the friend what goes wrong, and how to test it with no real wait.",
  "answer": "The view runs one coroutine at a time only between suspension points. The call to the shop pauses, so the thread runs the next purchase, and that one reads the same spent amount. The two purchases pass the check, and the dinner goes over the budget. In `FlourList`, this form kept 100 g of 10,000 g. The fix is to ask the shop first, and then do the check and the change in `mutex.withLock`, with no pause in it. For the test, I use `runTest` and a shop that calls `delay(50)`. I start 100 purchases, and compare the spent amount with an exact number. The class takes its dispatcher as a parameter, so each delay runs on the virtual clock, and the test takes milliseconds."
 },
 "deeper": {
  "minutes": 10,
  "body": "A `Mutex` can know its holder. `withLock(owner)` takes a token, and a second lock with the same token throws at once. `NotAMutex` printed `IllegalStateException: This mutex is already locked` for it, where the plain nested `withLock` waited. Use an owner in code where a helper function can run with the lock already held.\n\n`Semaphore(permits)` of the package `kotlinx.coroutines.sync` is the lock with a count. `withPermit { }` lets at most n coroutines in at the same time, and a coroutine that waits pauses. It does the work of the team of three in the drill of the lesson on channels.\n\nThe [test library](https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-test/) has more tools. More than one `StandardTestDispatcher(testScheduler)` can use one scheduler, so a class with two dispatcher parameters gets two test dispatchers on one clock. `Dispatchers.setMain` replaces the main dispatcher for code of a user interface.\n\nThe source of 1.11.0 gives the limit of `runTest`: 60 seconds, or the value of the system property `kotlinx.coroutines.test.default_timeout`. The old parameter `dispatchTimeoutMs` is deprecated with the level `ERROR`.\n\nA virtual clock is not a load test. It shows that the order and the waits are correct. It does not show the time of the real recipe app, or how a `Mutex` does with 5,000 coroutines that wait. Keep some tests on real time for that, with wide limits."
 },
 "sources": [
  {"title": "Shared mutable state and concurrency (Kotlin documentation)", "url": "https://kotlinlang.org/docs/shared-mutable-state-and-concurrency.html"},
  {"title": "Mutex (kotlinx.coroutines API)", "url": "https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-core/kotlinx.coroutines.sync/-mutex/"},
  {"title": "limitedParallelism (kotlinx.coroutines API)", "url": "https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-core/kotlinx.coroutines/-coroutine-dispatcher/limited-parallelism.html"},
  {"title": "kotlinx-coroutines-test (API reference)", "url": "https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-test/"},
  {"title": "runTest (kotlinx-coroutines-test API)", "url": "https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-test/kotlinx.coroutines.test/run-test.html"}
 ]
}
out = ROOT / "content/lessons/co-10.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
