"""Lesson co-11, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/co11.py

Each number and each output in this lesson comes from a run of a lab demo on the test Mac (Apple M2 Max,
12 cores, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21, kotlinx.coroutines 1.11.0, Reactor 3.8.8). The runs
are listed in brief/retrofit/co-11.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, compare, sequence, figure, tw

lab = "labs/coroutines/src"
P = "kotlin/workbench/coroutines/l11"
J = "java/workbench/coroutines/l11"
read = lambda p: (ROOT / p).read_text()
run = lambda cls: f"./gradlew :coroutines:demo -Pmain=workbench.coroutines.l11.{cls}"
def demo(name, java_first=False):
    """A Kotlin demo Foo.kt (class FooKt) and its Java twin FooJava.java, read from the lab files."""
    k = {"lang": "kotlin", "title": f"{name}.kt", "src": read(f"{lab}/demo/{P}/{name}.kt"), "run": run(name + "Kt"),
         "file": f"{lab}/demo/{P}/{name}.kt"}
    j = {"lang": "java", "title": f"{name}Java.java", "src": read(f"{lab}/demo/{J}/{name}Java.java"),
         "run": run(name + "Java"), "file": f"{lab}/demo/{J}/{name}Java.java"}
    first, second = (j, k) if java_first else (k, j)
    return {**first, "alt": second}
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

def table(head, rows, accent, label, wide):
    """A small table of cards: one column of names, and one or two columns of results. accent = (row, column)."""
    if wide:
        cols = len(head)
        cw = 440 // cols
        s = Svg(700, 30 + len(rows) * 54, label)
        for c, h in enumerate(head):
            s.text(240 + c * (cw + 10) + cw / 2, 18, h, "lbl")
        for r, (name, cells, hues) in enumerate(rows):
            y = 30 + r * 54
            s.text(10, y + 26, name, "lbl", "start")
            for c, cell in enumerate(cells):
                s.card(240 + c * (cw + 10), y, cw, 42, cell, "acc" if (r, c) == accent else hues[c])
        return s.svg()
    s = Svg(340, 6 + len(rows) * 62, label)
    for r, (name, cells, hues) in enumerate(rows):
        s.card(10, 6 + r * 62, 320, 50, name, "acc" if r == accent[0] else hues[-1], sub=", ".join(cells))
    return s.svg()

# ------------------------------------------------------------------ part 1
K_AWAIT = """// Wrong: a thread of Dispatchers.IO waits in get(), and a cancel does not go to the future
withContext(Dispatchers.IO) { bakery.loavesLeft("rye").get() }

// Correct: pauses until the future is complete, and a cancel of this coroutine cancels the future
bakery.loavesLeft("rye").await()"""
J_AWAIT = """// Java equivalent: block a thread at the future, or add a step to it
int loaves = bakery.loavesLeft("rye").join();                                          // blocks the caller
CompletableFuture<String> note = bakery.loavesLeft("rye").thenApply(n -> n + " left");   // runs later"""

S0 = """Wait for a Java future with `await()`. It pauses the coroutine, so no thread waits, and it takes a cancel to the future.

A future is an object for a result that is not ready. Much Java code gives a `CompletableFuture`. In the lab, the Java library of a bakery has `loavesLeft(bread)`. It returns a future at once, and the future gets the number of loaves later.

""" + pair(K_AWAIT, J_AWAIT) + """

The first version is in the start code of the lab. It does not block the caller, so it looks correct. But `get()` blocks one thread of `Dispatchers.IO` for the full wait. And `get()` does not see a cancel.

`await()` is an extension function of the core library. If the future fails, `await()` throws the exception of the future, not a wrapper.

`FutureBridge` asks a neighbour for a pie. The pie is a future that is complete after 500 ms. A coroutine waits for it, and the demo cancels the coroutine after 100 ms. One run on the test Mac (Apple M2 Max, 12 cores, JDK 25, kotlinx.coroutines 1.11.0) printed:

```text
1. await() on a Java future, then cancel the coroutine:
  future cancelled: true
2. asDeferred().await(), then cancel the coroutine:
  future cancelled: false  (it still completes: apple pie ready)
4. get() on Dispatchers.IO, then cancel the coroutine:
  future cancelled: false, and the coroutine ended after 511 ms
```

The lines were the same in three runs:

1. With `await()`, the cancel of the coroutine cancelled the future.
2. `asDeferred().await()` only waits. Use it for a future that more than one caller uses, or for work that must end.
3. With `get()`, the future was not cancelled. The coroutine ended after 504 to 511 ms, when the pie was ready. The cancel came at 100 ms, and it had no effect for 400 ms.

A cancel of a plain Java future only marks the future. The code that made the future decides if the work stops.

Next action: do the box below, and write the three lines `future cancelled` that you expect."""

rows0 = [("await()", ["cancelled"], ["mint"]), ("asDeferred().await()", ["not cancelled, pie ready"], ["sky"]), ("get() on Dispatchers.IO", ["not cancelled, 511 ms"], ["stone"])]
aria0 = ("A table: what a cancel of the coroutine at 100 milliseconds did to the Java future. With await, the future was cancelled. With asDeferred and await, "
         "the future was not cancelled, and it gave the pie. With get on Dispatchers.IO, the future was not cancelled, and the coroutine ended after 511 milliseconds.")
FIG0 = figure("The cancel went to the future through await(), and it stopped at get()",
              "The state of the Java future after a cancel of the coroutine that waits for it. The cancel came 100 ms after the start, and the pie needs 500 ms.",
              table(["The future after the cancel"], rows0, (2, 0), aria0, True), table([], rows0, (2, 0), aria0, False),
              "From cases 1, 2 and 4 of `FutureBridge` on the test Mac. Three runs: the same lines, and 504 to 511 ms for the coroutine with `get()`.")

# ------------------------------------------------------------------ part 2
K_DOOR = """class KitchenDoor(private val cook: suspend (Order) -> Outcome) : AutoCloseable {
    private val scope = CoroutineScope(SupervisorJob() + Dispatchers.Default)   // the door owns its scope

    fun cookAsync(order: Order): CompletableFuture<Outcome> = scope.future { cook(order) }

    override fun close() = scope.cancel()    // stops each order that still cooks
}"""
J_DOOR = """// Java equivalent: the side of the Java caller, which is plain CompletableFuture code
CompletableFuture<String> reply = door.cookAsync(new Order("soup", 4))
    .orTimeout(800, TimeUnit.MILLISECONDS)          // the limit also cancels the coroutine
    .thenApply(outcome -> "soup: " + outcome);"""

S1 = """Give a Java caller a future with `future { }`. A cancel of that future cancels the coroutine.

`future { }` is a builder like `async`. It starts a coroutine in a scope, and returns the result as a `CompletableFuture`. This is `KitchenDoor`, the class that you repair in the lab:

""" + pair(K_DOOR, J_DOOR) + """

The link goes in two directions. The coroutine completes the future. And the KDoc of `future` says that the coroutine is cancelled when the future is cancelled or completed in a different way.

Case 3 of `FutureBridge` shows it. A kitchen cooks leek soup for 200 ms, and the caller cancels the future after 50 ms. The lines were the same in three runs on the test Mac:

```text
3. future { } for a Java caller, who cancels it:
  [kotlin] cooking leek was cancelled
  future cancelled: true
```

The Java twin is plain Java that calls the same Kotlin class. It printed:

```text
1. compose two Kotlin calls like any futures:
  bowls in total: 70
2. a Java timeout cancels the Kotlin coroutine:
  java caller got: java.util.concurrent.TimeoutException
  [kotlin] cooking onion was cancelled
3. cancel(true) on the future the kitchen returned:
  [kotlin] cooking pea was cancelled
  future cancelled: true
```

Block 2 has `orTimeout(50, ...)` on a soup of 200 ms. The limit failed the future, and the coroutine got a cancel. With a limit of 500 ms (`-Pargs=500`), the same block printed `java caller got: 35 bowls`.

The door owns its scope, as each class that starts coroutines does. `close()` cancels the scope, and that cancels each order that still cooks. The lab has a test for it.

Next action: run the Java twin in the box below, with the limit of 50 ms and then with `-Pargs=500`."""

LABEL1 = ("Three parties: the Java caller, the CompletableFuture, and the coroutine that cooks leek soup for 200 milliseconds. The caller calls cookAsync "
          "for leek, and gets the future at once. After 50 milliseconds the caller cancels the future. The future cancels the coroutine, and the "
          "coroutine prints that cooking leek was cancelled.")
PARTIES1 = [(("Java caller", "Caller"), "sky"), (("CompletableFuture", "Future"), "lilac"), (("Coroutine: 200 ms", "Coroutine"), "mint")]
ROWS1 = [("call", 0, 2, ("cookAsync(\u201cleek\u201d)", "cookAsync(\u201cleek\u201d)")),
         ("reply", 1, 0, ("the future, at once", "at once")),
         ("call", 0, 1, ("cancel(true) after 50 ms", "cancel: 50 ms")),
         ("call*", 1, 2, "cancel"),
         ("note", 2, ("cooking leek was cancelled", "stops"), "stone")]
FIG1 = figure("The Java caller cancelled its future after 50 ms, and the Kotlin coroutine stopped",
              "The caller cancels the future, and the future takes that cancel to the coroutine. The coroutine cooks leek soup for 200 ms.",
              sequence(LABEL1, PARTIES1, ROWS1), sequence(LABEL1, PARTIES1, ROWS1, wide=False),
              "From case 3 of `FutureBridge` on the test Mac: `[kotlin] cooking leek was cancelled`, and `future cancelled: true`, in three runs.")

# ------------------------------------------------------------------ part 3
K_MONO = """fun recipeMono(book: RecipeBook, dish: String): Mono<Recipe> = mono { book.recipe(dish) }   // suspend code as a Mono
suspend fun recipeNow(dish: String): Recipe = recipeFromReactor(dish).awaitSingle()         // a Mono in suspend code
fun plates(): Flow<String> = plateFlux().asFlow()                                           // a Flux as a Flow
fun temperatureFlux(): Flux<Int> = temperatures().asFlux()                                  // a Flow as a Flux"""
J_MONO = """// Java equivalent: the Reactor side sees plain Mono and Flux values
Mono<Recipe> soup = RecipeMonoKt.recipeMono(book, "soup");             // made by mono { } in Kotlin
Mono<String> both = Mono.zip(soup, RecipeMonoKt.recipeMono(book, "bread")).map(t -> t.getT1() + " | " + t.getT2());
Flux<Integer> temps = ReactorBridgeKt.temperatureFlux();               // a Kotlin Flow through asFlux()"""

S2 = """Use the module `kotlinx-coroutines-reactor` between suspend code and Reactor. `mono { }` gives a cold `Mono`: each subscriber starts the coroutine again.

In Reactor, a `Mono` gives one value at most, and a `Flux` gives many. Neither does work before a subscriber comes. The module has a bridge for each direction:

""" + pair(K_MONO, J_MONO) + """

`ReactorBridge` makes a `Mono` that looks up a recipe, and waits for it two times. Then it asks for a dish that the book does not have. The output was the same in three runs on the test Mac:

```text
1. mono { } is cold:
  built the Mono; nothing looked up yet
  [kotlin] looking up soup
  awaitSingle() -> soup: 40 minutes
  [kotlin] looking up soup
  awaitSingle() again -> soup: 40 minutes
2. an empty Mono:
  [kotlin] looking up dragon stew
  awaitSingle() threw NoSuchElementException
  [kotlin] looking up dragon stew
  awaitSingleOrNull() -> null
3. a Flux consumed as a Flow (cancelling the flow cancels the subscription):
  [reactor] subscription cancelled
  [plate-0, plate-1, plate-2]
4. a Flow handed to Reactor as a Flux:
  [180 C, 185 C, 190 C, 195 C, 200 C]
```

Each block shows one rule:

1. `mono { }` did no lookup when the code made it. Each `awaitSingle()` is a subscriber, and each one ran the coroutine.
2. A block that returns `null` gives an empty `Mono`. `awaitSingle()` throws for it, and `awaitSingleOrNull()` returns `null`.
3. `asFlow()` collects a `Flux` as a `Flow`. `take(3)` stopped the collector, and that cancelled the subscription.
4. `asFlux()` gives a `Flow` to Reactor code.

The start code of the lab has `Mono.justOrEmpty(runBlocking { ... })`. It does the lookup at once, on the thread of the caller, and only one time. A subscriber that goes away cannot cancel it.

The Java twin calls the same Kotlin functions from Reactor code. It printed the same two lookups for two `block()` calls, and `no recipe: make toast` from `defaultIfEmpty`.

Next action: run the box below, and count the lines `looking up soup` before you read the output."""

rows2 = [("The code made the Mono", 0, "0 lookups", "stone"), ("After the first awaitSingle()", 1, "1 lookup", "mint"), ("After the second awaitSingle()", 2, "2 lookups", "mint")]
aria2 = ("Bars: the number of recipe lookups. After the code made the Mono: 0. After the first awaitSingle: 1. After the second awaitSingle: 2.")
FIG2 = figure("The Mono did no lookup when the code made it, and one lookup for each awaitSingle()",
              "The number of lines `[kotlin] looking up soup` at three points of block 1 of `ReactorBridge`.",
              bars(rows2, 2.4, aria2, accent=2), pbars(rows2, 2.4, aria2, 2),
              "From block 1 of `ReactorBridge` on the test Mac, the same in three runs. The Java twin had the same two lookups for two `block()` calls.")

# ------------------------------------------------------------------ part 4
K_SEE = """class RoastKitchen {
    suspend fun cook(dish: String): String { /* the real code */ }

    // the blocking door: the thread of the caller waits, with a limit
    @JvmOverloads
    fun cookBlocking(dish: String, limitMs: Long = 2_000): String =
        runBlocking { withTimeout(limitMs) { cook(dish) } }

    // the future door
    fun cookAsync(dish: String): CompletableFuture<String> = scope.future { cook(dish) }
}"""
J_SEE = """// Java equivalent: what the Java caller writes
String soup = kitchen.cookBlocking("soup");                    // waits on this thread, 2 s at most
CompletableFuture<String> pie = kitchen.cookAsync("pie");      // returns at once

// and the suspend function itself, as Java sees it: no use to a caller
// public final Object cook(String dish, Continuation<? super String> $completion)"""

S3 = """Keep one suspend function with the real code, and give Java thin doors to it. Java cannot call a suspend function in a useful way.

The compiler adds a parameter to each suspend function. `BlockingDoor` prints the method of `cook` as Java sees it:

```text
public final java.lang.Object workbench.coroutines.l11.RoastKitchen.cook(java.lang.String,kotlin.coroutines.Continuation<? super java.lang.String>)
```

The result type is `Object`, and the last parameter is a `Continuation`: the state of the coroutine. So give the Java caller one of three doors:

- A future door with `future { }`, for Java code that works with futures.
- A `Mono` door with `mono { }`, for code that already uses Reactor.
- A blocking door with `runBlocking { }`, for a caller that blocks: a command-line tool, a test, or code on a virtual thread.

""" + pair(K_SEE, J_SEE) + """

Give each door its own name, such as `cookAsync` and `cookBlocking`. `@JvmOverloads` makes a Java method for each default argument: the Java twin calls `cookBlocking("soup")` with one argument.

Java stops a thread with an interrupt. What does an interrupt do at each door? A dish needs 1 second, and the demo interrupts the caller after 100 ms. One run on the test Mac printed:

```text
2. an interrupt of a caller at the blocking door:
  [kotlin] the roast was cancelled
  cookBlocking() ended with InterruptedException after 129 ms
3. an interrupt of a caller at get() of the future door:
  get() ended with InterruptedException after 106 ms
  [kotlin] the pie is ready
  the future gave later: pie served
4. the limit of the blocking door:
  [kotlin] the stew was cancelled
  TimeoutCancellationException after 306 ms
```

The lines were the same in three runs of the demo and of its Java twin. At the blocking door, the interrupt cancelled the coroutine, and `runBlocking` threw `InterruptedException` after 104 to 129 ms.

At the future door, the interrupt only ended `get()`. The future was not cancelled, so the coroutine cooked the pie. To stop it, cancel the future or close the door.

Block 4 is the limit of the blocking door: 300 ms for a dish of 1 second. The caller got `TimeoutCancellationException` after 305 to 312 ms.

Next action: run the box below, and say which of the two dishes is ready at the end."""

def levels(s, x, y, cards, links):
    """Cards from the top to the bottom in a panel of 320 units. cards: (text, second line, hue).
    links, between two cards: "go" is an arrow, "stop" is a line that ends at a bar, None is no link."""
    for i, (t, sub, hue) in enumerate(cards):
        s.card(x + 25, y + i * 72, 270, 46, t, hue, sub=sub)
        if i and links[i - 1] == "go":
            s.line(x + 160, y + i * 72 - 23, x + 160, y + i * 72 - 5, "ln", True)
        elif i and links[i - 1] == "stop":
            s.line(x + 160, y + i * 72 - 23, x + 160, y + i * 72 - 12, "ln").line(x + 148, y + i * 72 - 12, x + 172, y + i * 72 - 12, "ln")


def doors(wide):
    label = ("The way of an interrupt at two doors. At the blocking door: the interrupt ends the wait of the Java caller with an InterruptedException, runBlocking passes it on as a cancel, and the coroutine is cancelled. "
             "At the future door: the interrupt ends get() of the caller with an InterruptedException, and it stops there. The future is not cancelled, and the coroutine cooks the pie.")
    top = ("An interrupt", "100 ms after the call", "peach")
    a = [top, ("The caller", "InterruptedException", "stone"), ("cookBlocking()", "cancels the coroutine", "sky"), ("The coroutine", "the roast was cancelled", "stone")]
    b = [top, ("The caller", "InterruptedException", "stone"), ("The future", "is not cancelled", "sky"), ("The coroutine", "the pie is ready", "acc")]
    return compare(label, 264, ("The blocking door", lambda s, x, y: levels(s, x, y, a, ["go"] * 3)), ("The future door", lambda s, x, y: levels(s, x, y, b, ["go", "stop", None])), wide)

FIG3 = figure("An interrupt at get() ended the wait of the caller, and the coroutine cooked the pie",
              "The way of an interrupt of the Java thread, from the caller to the Kotlin coroutine. A dish needs 1 second. The line stops where the interrupt stops.",
              doors(True), doors(False),
              "From blocks 2 and 3 of `BlockingDoor` and its Java twin on the test Mac, the same in three runs. The exceptions came after 104 to 129 ms.")

# ------------------------------------------------------------------ part 5
K_DL = """suspend fun dinner(): List<String>? = withTimeoutOrNull(250) {    // one limit for the three dishes
    coroutineScope {
        val soup = async { cook("soup", 100) }
        val roast = async { cook("roast", 300) }
        val salad = async { cook("salad", 200) }
        listOf(soup.await(), roast.await(), salad.await())
    }   // at the limit, each dish that is not done gets a cancel
}"""
J_DL = """// Java equivalent with virtual threads: the calls block, and the code cancels by hand
List<String> dinner() throws Exception {
    try (ExecutorService vt = Executors.newVirtualThreadPerTaskExecutor()) {
        List<Future<String>> dishes = List.of(
            vt.submit(() -> cook("soup", 100)), vt.submit(() -> cook("roast", 300)), vt.submit(() -> cook("salad", 200)));
        long end = System.nanoTime() + TimeUnit.MILLISECONDS.toNanos(250);
        try {
            List<String> done = new ArrayList<>();
            for (Future<String> dish : dishes) done.add(dish.get(end - System.nanoTime(), TimeUnit.NANOSECONDS));
            return done;
        } catch (TimeoutException e) {
            dishes.forEach(dish -> dish.cancel(true));     // interrupts each thread that still cooks
            return null;
        }
    }
}"""

S4 = """Choose between virtual threads, coroutines and Reactor by the form of your code. The speed does not decide.

All three solve one problem: a program with many requests waits most of its time, and a platform thread for each wait costs too much. A virtual thread is a thread that costs little while it waits. A coroutine pauses at a `suspend` call. Reactor makes a chain of operators.

`ThreeWays` cooks one dinner in each way. The dinner is a soup of 100 ms, a roast of 300 ms and a salad of 200 ms, all three at the same time. One run on the test Mac printed:

```text
coroutines:                       [soup, roast, salad]
  took 306 ms on main
blocking code on virtual threads: [soup, roast, salad]
  took 314 ms
blocking code on Dispatchers.IO: [soup, roast, salad]
  took 314 ms
  [limit] the roast was cancelled
coroutines with a limit of 250 ms: null
  took 263 ms
```

Each version took the time of the roast. In three runs, the three Kotlin versions took 306 to 320 ms. The Java twin took 307 to 315 ms with virtual threads, and 308 to 310 ms with `Mono.zip`.

So the difference is in the code:

| | Virtual threads | Coroutines | Reactor |
|---|---|---|---|
| The code | plain calls that block | `suspend` functions | chains of operators |
| A library that blocks | fits | `withContext(Dispatchers.IO)` | a scheduler for such calls |
| One limit for some calls | by hand | `withTimeout` and a scope | `Mono.zip` and `timeout` |
| A cancel | an interrupt | goes to each child | goes up the chain |
| A stream with backpressure | not in the JDK | `Flow` | `Flux` |

The last lines of the output show the third row for coroutines. With a limit of 250 ms, the dinner returned `null` after 255 to 263 ms, and the roast got a cancel:

""" + pair(K_DL, J_DL) + """

My rule for a new service with a database driver that blocks:

1. Start with virtual threads for requests that are mostly calls that block.
2. Use coroutines in Kotlin code that needs one limit for some calls, a cancel for each child, or `Flow`.
3. Keep Reactor where the program already has it.

Use one model in each part of the program, and change the model only at the edge of a part. Each bridge in a call path is one more place where a cancel can stop.

Next action: run the box below and its Java twin, and write the five times that you expect."""

rows4 = [("Coroutines", 306, "306 ms", "mint"), ("Blocking code, virtual threads", 314, "314 ms", "sky"), ("Blocking code, Dispatchers.IO", 314, "314 ms", "sky"),
         ("Java, virtual threads", 311, "311 ms", "stone"), ("Java, Reactor Mono.zip", 310, "310 ms", "stone")]
aria4 = ("Bars: the time of one dinner of three dishes at the same time, in five versions. Coroutines: 306 milliseconds. Blocking code on virtual threads: 314. "
         "Blocking code on Dispatchers.IO: 314. Java with virtual threads: 311. Java with Reactor Mono.zip: 310. The slowest dish needs 300 milliseconds.")
FIG4 = figure("Five versions of one dinner took 306 to 314 ms: the time of the slowest dish",
              "The time of one dinner, in milliseconds. A soup of 100 ms, a roast of 300 ms and a salad of 200 ms cook at the same time. The dashed mark is the roast.",
              bars(rows4, 340, aria4, accent=0, ref=(300, "the roast: 300 ms")), pbars(rows4, 340, aria4, 0, (300, "the roast: 300 ms")),
              "One run of `ThreeWays` and of its Java twin on the test Mac. Three runs: 306 to 307, 314 to 320, 308 to 316, 307 to 315, and 308 to 310 ms.")

# ------------------------------------------------------------------ worked example
W_K1 = """class KitchenService(private val pantry: Pantry) {
    suspend fun cook(order: Order): Outcome {            // the one real implementation
        // checks, a retry, and the limit of each step are here
    }
}"""
W_J1 = """// the two Java callers that need this function
// 1. a screen with a Cancel button, written with CompletableFuture
// 2. a command-line tool that waits for the result
Outcome outcome = /* how? Java cannot call cook(order, continuation) in a useful way */;"""
W_K2 = """class KitchenDoors(private val service: KitchenService) : AutoCloseable {
    private val scope = CoroutineScope(SupervisorJob() + Dispatchers.Default)

    fun cookAsync(order: Order): CompletableFuture<Outcome> = scope.future { service.cook(order) }

    fun cookBlocking(order: Order): Outcome = runBlocking { withTimeout(2_000) { service.cook(order) } }

    override fun close() = scope.cancel()
}"""
W_J2 = """// Java equivalent: the two callers
CompletableFuture<Outcome> ticket = doors.cookAsync(order);    // the screen
Outcome outcome = doors.cookBlocking(order);                   // the command-line tool"""
W_K3 = """// The Cancel button of the screen is one line. The cancel goes through future { } to the coroutine.
fun onCancelClicked(ticket: CompletableFuture<Outcome>) {
    ticket.cancel(true)
}"""
W_J3 = """// Java equivalent
void onCancelClicked(CompletableFuture<Outcome> ticket) {
    ticket.cancel(true);      // FutureBridge printed: [kotlin] cooking leek was cancelled
}"""
W_K4 = """// A door for a caller with Reactor, from the same function
fun cookMono(order: Order): Mono<Outcome> = mono { service.cook(order) }"""
W_J4 = """// Java equivalent: the Reactor caller
Mono<String> reply = doors.cookMono(order)
    .timeout(Duration.ofMillis(800))
    .map(outcome -> "soup: " + outcome);"""
W_K5 = """// The start code of the lab: do not write the door in this way
fun cookAsync(order: Order): CompletableFuture<Outcome> =
    CompletableFuture.supplyAsync({ runBlocking { cook(order) } }, dispatcher.asExecutor())"""
W_J5 = """// Java equivalent of the same mistake
CompletableFuture<Outcome> cookAsync(Order order) {
    return CompletableFuture.supplyAsync(() -> service.cookBlocking(order), pool);   // a cancel of this future stops no work
}"""

# ------------------------------------------------------------------ the record
L = {
 "id": "co-11",
 "format": 2,
 "title": "Coroutines meet Java: futures, Reactor, virtual threads",
 "minutes": 60,
 "goal": "By the end, you can wait for a Java future in suspend code, and give Java callers a future, a `Mono` or a blocking call. You can say where a cancel goes at each bridge, and choose a model for a new program.",
 "before": [
  {"id": "co-02", "idea": "`async` starts a coroutine and returns its result later, and `runBlocking` blocks its thread."},
  {"id": "co-05", "idea": "A cancel stops a coroutine at its next suspension point."},
  {"id": "rx-02", "idea": "A `Mono` and a `Flux` do no work before a subscriber comes."}
 ],
 "warmup": {
  "q": "A coroutine runs `withContext(Dispatchers.IO) { future.get() }`. The future is complete after 500 ms. The code cancels the coroutine after 100 ms. When does the coroutine end, and what is the state of the future?",
  "options": ["After about 100 ms, and the future is cancelled", "After about 100 ms, and the future goes on", "After about 500 ms, and the future is cancelled", "After about 500 ms, and the future is not cancelled"],
  "answer": 3,
  "why": "Case 4 of `FutureBridge` printed `future cancelled: false, and the coroutine ended after 511 ms`, with 504 to 511 ms in three runs on the test Mac. `get()` blocks its thread and does not see the cancel. With `await()` in its place, case 1 printed `future cancelled: true`."
 },
 "sections": [
  {"h": "`await()` waits for a Java future, and takes a cancel to it", "body": S0, "figure": FIG0,
   "refs": [{"title": "await for CompletionStage (kotlinx.coroutines API)", "url": "https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-core/kotlinx.coroutines.future/await.html", "kind": "docs"}],
   "try": {"title": "Cancel a coroutine that waits for a future", "minutes": 3,
    "steps": ["Read `FutureBridge.kt`, and write the line `future cancelled` that you expect for cases 1, 2 and 4.",
              "Run the command of the box from the `labs` folder.",
              "Compare case 4 with case 1: which coroutine ended at the cancel?"],
    "code": demo("FutureBridge"),
    "expect": "Case 1 prints `future cancelled: true`. Case 2 prints `false`, and the future still gives `apple pie ready`. Case 3 is the subject of the next part. Case 4 prints `false`, and the coroutine ended after 504 to 511 ms on the test Mac. Your time differs by some milliseconds."}},
  {"h": "`future { }` gives Java a future that cancels the coroutine", "body": S1, "figure": FIG1,
   "refs": [{"title": "future (kotlinx.coroutines API)", "url": "https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-core/kotlinx.coroutines.future/future.html", "kind": "docs"}],
   "try": {"title": "Cancel Kotlin work from Java", "minutes": 4,
    "steps": ["Read `FutureBridgeJava.java`: it is plain Java that calls the Kotlin class `SoupKitchen`.",
              "Run the command of the box, and find the two lines that start with `[kotlin]`.",
              "Run it with `-Pargs=500`. Write first what block 2 prints.",
              "Read case 3 of the Kotlin twin, which does the same cancel."],
    "code": demo("FutureBridge", java_first=True),
    "expect": "The two soups give 70 bowls. In block 2, the limit of 50 ms gives a `TimeoutException`, and then `[kotlin] cooking onion was cancelled`. In block 3, `cancel(true)` gives `[kotlin] cooking pea was cancelled` and `future cancelled: true`. The same in three runs on the test Mac.\n\nWith `-Pargs=500`, the soup of 200 ms is done before the limit. Block 2 prints `java caller got: 35 bowls`, and no cancel line."}},
  {"h": "`mono { }` is cold: each subscriber runs the coroutine", "body": S2, "figure": FIG2,
   "refs": [{"title": "kotlinx-coroutines-reactor (module documentation)", "url": "https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-reactor/", "kind": "docs"}],
   "try": {"title": "Give a coroutine to Reactor, and take a Flux back", "minutes": 4,
    "steps": ["Read `ReactorBridge.kt`, and write the number of `looking up soup` lines that you expect in block 1.",
              "Run the command of the box, and compare.",
              "Run the Java twin, which calls the same Kotlin functions from Reactor code."],
    "code": demo("ReactorBridge"),
    "expect": "Block 1 prints `looking up soup` two times, one time for each `awaitSingle()`, and not when the code makes the `Mono`. Block 2 prints `NoSuchElementException`, and then `awaitSingleOrNull() -> null`. Block 3 prints `[reactor] subscription cancelled` and three plates. Block 4 prints five temperatures from 180 C to 200 C.\n\nThe Java twin prints two lookups for two `block()` calls, `no recipe: make toast`, one `zip` of two lookups, and the same five temperatures."}},
  {"h": "A suspend function needs a door for Java", "body": S3, "figure": FIG3,
   "refs": [{"title": "Calling Kotlin from Java (Kotlin documentation)", "url": "https://kotlinlang.org/docs/java-to-kotlin-interop.html", "kind": "read"}],
   "try": {"title": "Interrupt a caller at two doors", "minutes": 4,
    "steps": ["Read `BlockingDoor.kt`, and write which of the two dishes the interrupt stops.",
              "Run the command of the box, and compare blocks 2 and 3.",
              "Run the Java twin. It calls `cookBlocking(\"soup\")` with one argument."],
    "code": demo("BlockingDoor"),
    "expect": "Block 1 prints the method `cook` with a `Continuation` parameter and the result type `Object`. In block 2, the roast is cancelled, and `cookBlocking()` ends with `InterruptedException` after 104 to 129 ms on the test Mac. In block 3, `get()` ends with `InterruptedException` after 106 to 110 ms, and the pie is ready later. Block 4 ends with `TimeoutCancellationException` after 305 to 312 ms.\n\nThe Java twin prints `soup served` after 1,022 to 1,030 ms, and then the same three blocks."}},
  {"h": "Virtual threads, coroutines or Reactor: the code decides, not the speed", "body": S4, "figure": FIG4,
   "refs": [{"title": "JEP 444: Virtual Threads", "url": "https://openjdk.org/jeps/444", "kind": "read"}],
   "try": {"title": "Cook one dinner in five ways", "minutes": 3,
    "steps": ["Read `ThreeWays.kt` and its Java twin, and write the time that you expect for each version.",
              "Run the command of the box, and then the Java twin.",
              "Find the dish that the limit of 250 ms cancels."],
    "code": demo("ThreeWays"),
    "expect": "On the test Mac, the coroutines took 306 to 307 ms. The blocking code took 314 to 320 ms on virtual threads, and 308 to 316 ms on `Dispatchers.IO`. With the limit of 250 ms, the roast is cancelled, and the result is `null` after 255 to 263 ms.\n\nThe Java twin: 307 to 315 ms with virtual threads, and 308 to 310 ms with Reactor. Your times differ by some milliseconds."}}
 ],
 "analogy": "A neighbour cooks in a different way. Ask her for a pie, and she gives you a ticket: come back with it, and the pie is ready. The ticket is a `CompletableFuture`. A helper who stands at her fence with the ticket is `get()`: one person waits and does no other work. A cook who puts a mark in the recipe and goes back to the pots is `await()`. When the guests cancel the dinner, this cook also tells the neighbour.\n\nThe picture breaks at the note. A real neighbour can read your note or not. A future from `future { }` stops its coroutine each time.",
 "in_your_world": "You meet these bridges in each Kotlin service with a Java library. Examples are an SDK that returns `CompletableFuture`, a web framework with Reactor, and a Java team that calls your Kotlin module. In a review, search for `.get()` and `.join()` on a future in suspend code. Search also for `runBlocking` in a function that returns a future or a `Mono`. Each one holds a thread, and a cancel stops there.",
 "mistake": "The usual mistake is `withContext(Dispatchers.IO) { future.get() }`. The caller is not blocked, so the code passes each test of its result. But one thread waits for each call, and a cancel of the coroutine does not go to the future. In `FutureBridge`, such a coroutine ended 400 ms after its cancel, and the future went on. Write `future.await()`. For a future that must go on after a cancel, write `future.asDeferred().await()`.",
 "compare": {
  "title": "The door and its Java caller",
  "java": {"title": "Neighbour.java", "src": "// The Java caller writes plain CompletableFuture code. It sees no coroutine.\nString askForSoup(KitchenDoor door) throws Exception {\n    CompletableFuture<String> reply = door.cookAsync(new Order(\"soup\", 4))    // 1. returns at once\n        .orTimeout(800, TimeUnit.MILLISECONDS)                                // 2. a limit of the caller\n        .thenApply(outcome -> \"soup: \" + outcome);                            // 3. a next step\n    return reply.get();\n}"},
  "kotlin": {"title": "KitchenDoor.kt", "src": "class KitchenDoor(private val cook: suspend (Order) -> Outcome) : AutoCloseable {\n    private val scope = CoroutineScope(SupervisorJob() + Dispatchers.Default)\n\n    // 1. returns at once, and the coroutine runs in the scope of the door\n    fun cookAsync(order: Order): CompletableFuture<Outcome> = scope.future { cook(order) }\n\n    // 2. the limit of the caller completes the future, and that cancels the coroutine\n    override fun close() = scope.cancel()\n}"},
  "note": "The Kotlin side is one line for each door. The Java side has no Kotlin type but the data classes. The test `JavaCallerTest.java` of the lab is such a caller.\n\nThe link is the future of `future { }`. The Java twin of `FutureBridge` put a limit of 50 ms on the future. The caller got a `TimeoutException`, and the Kotlin side printed its cancel line. A future from `supplyAsync` with `runBlocking` in it has no such link."
 },
 "worked": {
  "title": "One suspend function, and three doors for Java",
  "steps": [
   {"say": "A kitchen has its real code in one Kotlin suspend function, `KitchenService.cook(order)`. Two Java programs must call it: a screen with a Cancel button, and a command-line tool. Java cannot use the function directly, as part 4 showed.",
    "code": W_K1, "lang": "kotlin", "alt_code": W_J1, "alt_lang": "java"},
   {"say": "Add the doors in a small Kotlin class with its own scope. One returns a future. One blocks, with a limit of its own, for a caller that blocks.",
    "code": W_K2, "lang": "kotlin", "alt_code": W_J2, "alt_lang": "java"},
   {"say": "The screen uses the future door, so its Cancel button can stop the Kotlin work. `FutureBridge` measured this link: the Kotlin side printed its cancel line after `cancel(true)` from Java.",
    "code": W_K3, "lang": "kotlin", "alt_code": W_J3, "alt_lang": "java"},
   {"say": "A caller with Reactor gets a third door from the same function. The rules for a retry and for the limits stay in one place: `KitchenService.cook`.",
    "code": W_K4, "lang": "kotlin", "alt_code": W_J4, "alt_lang": "java"},
   {"say": "Why not `supplyAsync` with `runBlocking` in it? This is the start code of the lab. It blocks one thread of the pool for each order. The future has no link to the coroutine, so a cancel stops no work, and `close()` has no scope to cancel. Three tests of the lab fail for these reasons.",
    "code": W_K5, "lang": "kotlin", "alt_code": W_J5, "alt_lang": "java"}
  ]
 },
 "lab": {
  "title": "Three bridges between Kotlin and Java",
  "minutes": 15,
  "files": [f"{lab}/main/{P}/InteropModel.kt", f"{lab}/main/{P}/KitchenDoor.kt", f"{lab}/main/{P}/LoavesLeft.kt", f"{lab}/main/{P}/RecipeMono.kt"],
  "run": "./gradlew :coroutines:test --tests 'workbench.coroutines.l11.*'",
  "steps": [
   "Read `InteropModel.kt` and the three other files. Each one has a call that blocks. Run the tests: on the test Mac, five of the ten failed.",
   "In `KitchenDoor.kt`, give the class a `CoroutineScope(SupervisorJob() + dispatcher)`. Return `scope.future { cook(order) }` from `cookAsync`, and cancel the scope in `close`.",
   "In `LoavesLeft.kt`, replace the `get()` on `Dispatchers.IO` with `loavesLeft(bread).await()`.",
   "In `RecipeMono.kt`, return `mono { book.recipe(dish) }`.",
   "Run the tests two times, and write the result of each run."
  ],
  "hints": [
   "`future` is an extension of `CoroutineScope` in the package `kotlinx.coroutines.future`, and `await` is in the same package. The two are in the core library.",
   "`mono` is in the package `kotlinx.coroutines.reactor`. A block that returns `null` gives an empty `Mono`, so the test with no recipe needs no special code.",
   "One of the ten tests is in Java: `JavaCallerTest.java`. It shows the code of a Java caller of the door."
  ],
  "done_when": "All ten tests in `JavaInteropTest` and `JavaCallerTest` pass in two runs in sequence."
 },
 "drill": {
  "title": "Write two doors and one bridge from memory",
  "minutes": 5,
  "prompt": "Close this page. `Pantry` has `suspend fun stock(item: String): Int`. Write `class PantryDoor(private val pantry: Pantry)` with `stockAsync(item)` for Java, `stockMono(item)` for Reactor, and `close()`. A cancel from the caller must stop the coroutine.\n\nThen write `suspend fun JavaButcher.cutAwait(order: String): Cut`. The Java library has `cut(order)`, which returns `CompletableFuture<Cut>`. Compare your code with the answer.",
  "answer": {"lang": "kotlin", "src": "class PantryDoor(private val pantry: Pantry) : AutoCloseable {\n    private val scope = CoroutineScope(SupervisorJob() + Dispatchers.Default)\n\n    fun stockAsync(item: String): CompletableFuture<Int> = scope.future { pantry.stock(item) }\n\n    fun stockMono(item: String): Mono<Int> = mono { pantry.stock(item) }   // cold: runs for each subscriber\n\n    override fun close() = scope.cancel()\n}\n\nsuspend fun JavaButcher.cutAwait(order: String): Cut = cut(order).await()   // a cancel goes to the future",
             "alt": {"lang": "java", "title": "Java equivalent", "src": "// Java equivalent: the callers of the two doors, and the same library call with a blocked thread\nCompletableFuture<Integer> eggs = door.stockAsync(\"eggs\");\neggs.cancel(true);                                 // stops the Kotlin coroutine\n\nMono<Integer> flour = door.stockMono(\"flour\");\nDisposable d = flour.subscribe(System.out::println);\nd.dispose();                                       // stops the Kotlin coroutine\n\nCut cut = butcher.cut(\"two steaks\").join();        // Java: blocks this thread"}}
 },
 "recap": [
  "`future.await()` pauses the coroutine with no blocked thread, and a cancel of the coroutine cancels the future.",
  "`get()` on `Dispatchers.IO` holds a thread, and a cancel does not go to the future. `asDeferred().await()` waits and does not cancel.",
  "`scope.future { }` gives Java a `CompletableFuture`. A cancel or a limit on that future cancels the coroutine.",
  "`mono { }` is cold: each subscriber runs the coroutine. `awaitSingle()`, `asFlow()` and `asFlux()` are the other bridges to Reactor.",
  "Java cannot use a suspend function. Give it a future door, a `Mono` door, or a blocking door with a limit.",
  "Virtual threads, coroutines and Reactor took the same time for the same work. Choose by the form of the code, and change the model only at an edge."
 ],
 "quiz": [
  {"q": "A Java caller has `f = door.cookAsync(order)`, and `cookAsync` is `scope.future { cook(order) }`. The caller runs `f.cancel(true)`. What occurs on the Kotlin side?",
   "options": ["Nothing: a cancel of a Java future only marks the future", "The coroutine goes on, and the future drops its result", "The coroutine is cancelled at its next suspension point", "The scope of the door is cancelled, with each other order"],
   "answer": 2,
   "why": "A future from `future { }` has a link to its coroutine. Case 3 of `FutureBridge` printed `[kotlin] cooking leek was cancelled` after the cancel from the caller. The scope has a `SupervisorJob`, and only this one coroutine gets the cancel."},
  {"q": "A coroutine runs `val n = bakery.loavesLeft(\"rye\").await()`, and a cancel comes while it waits. What occurs with the Java future?",
   "options": ["`await()` cancels the future", "The future goes on, and `await()` returns its result later", "The future fails with `IllegalStateException`", "The future goes on, because only `asDeferred()` has a link to it"],
   "answer": 0,
   "why": "`await()` takes the cancel to the future. Case 1 of `FutureBridge` printed `future cancelled: true`. Case 2, with `asDeferred().await()`, printed `false`: that form only waits."},
  {"q": "The code makes `val r: Mono<Recipe> = mono { book.recipe(\"soup\") }`. Then two callers subscribe to `r`. How many times does `book.recipe` run?",
   "options": ["One time, when the code makes the `Mono`", "One time, at the first subscriber", "Three times: one for the `Mono`, and one for each subscriber", "Two times: one for each subscriber"],
   "answer": 3,
   "why": "`mono { }` is cold. `ReactorBridge` printed no lookup when the code made the `Mono`, and one `looking up soup` line for each `awaitSingle()`. To use one lookup for all subscribers, add `.cache()` in the Reactor code."},
  {"q": "A Java thread calls `door.cookAsync(order).get()`. A different thread interrupts it while the dish cooks. What occurs?",
   "options": ["`get()` throws `InterruptedException`, and the coroutine goes on", "`get()` throws `InterruptedException`, and the coroutine is cancelled", "The interrupt has no effect before the future is complete", "The future is cancelled, and `get()` throws `CancellationException`"],
   "answer": 0,
   "why": "The interrupt only ends the wait of that thread. Block 3 of `BlockingDoor` printed `InterruptedException` after 106 ms, and then `[kotlin] the pie is ready`. At the blocking door with `runBlocking`, the same interrupt cancelled the coroutine."},
  {"q": "A program runs on JDK 21. A virtual thread waits in a `synchronized` block. What occurs with its carrier thread?",
   "options": ["The carrier is free, as with each other wait", "The carrier is pinned, and it waits too", "The JVM throws `IllegalStateException`", "The virtual thread moves to a new carrier"],
   "answer": 1,
   "why": "On JDK 21 to 23, a wait in `synchronized` pins the carrier. On JDK 24 and later it does not. The lesson on pinning measured the two cases with one carrier. The gap was 327 to 338 ms on JDK 21, and 57 to 60 ms on JDK 25.",
   "from": "vt-04"}
 ],
 "flashcards": [
  {"front": "How does suspend code wait for a `CompletableFuture`?", "back": "With `future.await()`. It pauses, blocks no thread, and a cancel of the coroutine cancels the future."},
  {"front": "When do you use `future.asDeferred().await()`?", "back": "When the future must go on after a cancel of the coroutine: it only waits."},
  {"front": "What does `scope.future { }` return, and what does a cancel of it do?", "back": "A `CompletableFuture` for a Java caller. A cancel of the future cancels the coroutine."},
  {"front": "What does \"`mono { }` is cold\" mean?", "back": "The coroutine starts when a subscriber comes, one time for each subscriber."},
  {"front": "What does `awaitSingle()` do for an empty `Mono`?", "back": "It throws `NoSuchElementException`. `awaitSingleOrNull()` returns `null`."},
  {"front": "Which three doors can a Kotlin class give a Java caller?", "back": "A future door with `future { }`, a `Mono` door with `mono { }`, and a blocking door with `runBlocking` and a limit."},
  {"front": "A thread waits in `cookAsync(order).get()` and gets an interrupt. Does the coroutine stop?", "back": "No. Only `get()` ends. Cancel the future, or close the door."}
 ],
 "terms": [
  {"term": "Future", "plain": "An object for a result that is not ready. In Java: `CompletableFuture`."},
  {"term": "await()", "plain": "Pauses a coroutine until a future is complete, and takes a cancel to the future."},
  {"term": "future { }", "plain": "A builder that starts a coroutine and returns its result as a `CompletableFuture`."},
  {"term": "mono { }", "plain": "A builder that makes a cold Reactor `Mono` from suspend code."},
  {"term": "Cold", "plain": "Does no work before a subscriber comes, and starts again for each subscriber."},
  {"term": "Continuation", "plain": "The state of a paused coroutine. The compiler adds it as the last parameter of a suspend function."},
  {"term": "Interrupt", "plain": "The request of Java to a thread to stop its wait."},
  {"term": "Virtual thread", "plain": "A thread of the JDK that costs little while it waits."}
 ],
 "explain_back": {
  "prompt": "A friend wrote `withContext(Dispatchers.IO) { client.fetch(id).get() }` for a Java client that returns `CompletableFuture`. \"It does not block my coroutine, so it is fine.\" Tell the friend the two costs of this line, and the line to write.",
  "answer": "The line does not block the caller, but it blocks one thread of `Dispatchers.IO` for the full wait of each call. With many calls, those threads are all in use. The second cost is the cancel. `get()` does not see a cancel of the coroutine, so the coroutine ends only when the future is complete, and the client does work that no caller needs. In `FutureBridge`, such a coroutine ended 400 ms after its cancel, and the future was not cancelled. The line to write is `client.fetch(id).await()`. It pauses with no thread, it throws the exception of the future, and a cancel of the coroutine cancels the future. For a future that must go on, I write `asDeferred().await()`."
 },
 "deeper": {
  "minutes": 10,
  "body": "The documentation of [`await`](https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-core/kotlinx.coroutines.future/await.html) gives one more detail: the cancel of the future is `cancel(false)`. A plain `CompletableFuture` does not interrupt a thread in the two cases, so the argument makes no difference for it.\n\nThe Reactor module has more bridges. `flux { }` makes a `Flux` from suspend code, with `send` in its block. The context of Reactor, which a web framework uses for values such as a request id, is in the coroutine as the element `ReactorContext`. A value in a thread-local variable does not come with the coroutine, because a coroutine can go on with a different thread.\n\n`asFlow()` asks the `Flux` for more values only when the collector is ready, with the `request(n)` call of the Reactive Streams rules. The lesson on backpressure in the reactive track measures such requests.\n\nVirtual threads and coroutines also work together. `Executors.newVirtualThreadPerTaskExecutor().asCoroutineDispatcher()` is a dispatcher with a new virtual thread for each task. `ThreeWays` uses it for code that blocks: 314 to 320 ms for the dinner. On a virtual thread, `runBlocking` blocks only that virtual thread, so a blocking door is a fair choice there.\n\n`StructuredTaskScope` of the JDK gives virtual threads a scope with one limit and a cancel for each task. In JDK 25 it is a preview API, so the Java code of this lesson cancels by hand."
 },
 "sources": [
  {"title": "kotlinx.coroutines.future (API reference)", "url": "https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-core/kotlinx.coroutines.future/"},
  {"title": "kotlinx-coroutines-reactor (module documentation)", "url": "https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-reactor/"},
  {"title": "Calling Kotlin from Java (Kotlin documentation)", "url": "https://kotlinlang.org/docs/java-to-kotlin-interop.html"},
  {"title": "JEP 444: Virtual Threads", "url": "https://openjdk.org/jeps/444"},
  {"title": "JEP 491: Synchronize Virtual Threads without Pinning", "url": "https://openjdk.org/jeps/491"}
 ]
}
# the stage: the lesson in five steps, at the top of the page (brief/gen/co11_stage.py)
from co11_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/co-11.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
