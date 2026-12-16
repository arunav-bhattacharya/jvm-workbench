"""Lesson flow-02, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/flow-02.py

Each number and each output in this lesson comes from a run of a lab demo on the test Mac (Apple M2 Max,
12 cores, macOS 27.0, OpenJDK 25.0.5, Kotlin 2.4.21, kotlinx.coroutines 1.11.0, Reactor 3.8.8). The runs are
listed in brief/retrofit/flow-02.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, figure

lab = "labs/flows/src"
P = "kotlin/workbench/flows/l02"
J = "java/workbench/flows/l02"
read = lambda p: (ROOT / p).read_text()
run = lambda cls: f"./gradlew :flows:demo -Pmain=workbench.flows.l02.{cls}"
def demo(name):
    """A Kotlin demo Foo.kt (class FooKt) and its Java twin FooJava.java, read from the lab files."""
    return {"lang": "kotlin", "title": f"{name}.kt", "src": read(f"{lab}/demo/{P}/{name}.kt"), "run": run(name + "Kt"),
            "file": f"{lab}/demo/{P}/{name}.kt",
            "alt": {"lang": "java", "title": f"{name}Java.java", "src": read(f"{lab}/demo/{J}/{name}Java.java"),
                    "run": run(name + "Java"), "file": f"{lab}/demo/{J}/{name}Java.java"}}
def pair(kotlin, java):
    """A Kotlin fence and its Java twin, side by side, as the validator expects."""
    return f"```kotlin\n{kotlin}\n```\n\n```java\n{java}\n```"

# Helpers that the kit (fig2.py) does not have.
def cols(heads, rows, label, wide, h=46):
    """Two columns with the same rows. rows: pairs of (text, small text or None, hue). From brief/gen/flow-01.py."""
    gap, n = 10, len(rows)
    if wide:
        s = Svg(700, 24 + n * (h + gap) - gap + 6, label)
        for j, x in enumerate((50, 370)):
            s.text(x + 140, 15, heads[j], "cap sm mute")
            for i, row in enumerate(rows):
                text, sub, hue = row[j]
                s.card(x, 24 + i * (h + gap), 280, h, text, hue, sub=sub)
        return s.svg()
    block = 22 + n * (h + gap) - gap + 14
    s = Svg(340, 2 * block - 8, label)
    for j in (0, 1):
        top = j * block
        s.text(170, top + 14, heads[j], "cap sm mute")
        for i, row in enumerate(rows):
            text, sub, hue = row[j]
            s.card(20, top + 22 + i * (h + gap), 300, h, text, hue, sub=sub)
    return s.svg()

def chain(rows, label, wide):
    """A sequence of events from the top to the bottom. rows: (text, small text, hue). An arrow is "and then"."""
    x, w = (140, 420) if wide else (10, 320)
    s = Svg(700 if wide else 340, 4 + len(rows) * 62 - 12, label)
    for i, (text, sub, hue) in enumerate(rows):
        y = 4 + i * 62
        s.card(x, y, w, 46, text, hue, sub=sub)
        if i:
            s.line(x + w / 2, y - 14, x + w / 2, y - 3, "ln", head=True)
    return s.svg()

# ------------------------------------------------------------------ part 1
K_TRAP = """val plates = flow {
    for (dish in dinner) {                    // "soup", "salad", "roast"
        try {
            emit(dish)
        } catch (e: Exception) {
            println("SORRY $dish came back, serving the next dish. ${e::class.simpleName}: ${e.message}")
        }
    }
}
val eaten = mutableListOf<String>()
plates.collect { dish -> eat(eaten, dish) }   // eat throws SentBackException for the salad
println("collect returned normally. eaten=$eaten")"""
J_TRAP = """// Java equivalent: Java has no Flow, so the cook calls the Consumer of the diner, with the same try and catch
static void plates(Consumer<String> diner) {
    for (String dish : DINNER) {
        try {
            diner.accept(dish);
        } catch (RuntimeException e) {
            System.out.println("SORRY " + dish + " came back, serving the next dish. " + e.getMessage());
        }
    }
}"""

S0 = """A `try` and `catch` around `emit` catches the exceptions of the collector. With `flow { }`, it also loses each value that follows. Read the code below, and write the dishes that the diner eats before you run it.

The diner sends a dish back with an exception: `eat` throws a `SentBackException` for the salad. The cook wants the dinner to go on, so each `emit` is in a `try` block.

""" + pair(K_TRAP, J_TRAP) + """

The usual guess is soup and roast, with one `SORRY` line for the salad. The collector runs inside `emit`, as the lesson on a flow from scratch showed. So the `catch` gets the exception of the diner, and the loop goes on.

`TransparencyTrap` printed this in each of three runs on the test Mac (Apple M2 Max, 12 cores, JDK 25, kotlinx.coroutines 1.11.0):

```text
SORRY salad came back, serving the next dish. SentBackException: too salty: salad
SORRY roast came back, serving the next dish. IllegalStateException: Flow exception transparency is violated:
    Previous 'emit' call has thrown exception workbench.flows.l02.SentBackException: too salty: salad, but then emission attempt of value 'roast' has been detected.
    Emissions from 'catch' blocks are prohibited in order to avoid unspecified behaviour, 'Flow.catch' operator can be used instead.
    For a more detailed explanation, please refer to Flow documentation.
collect returned normally. eaten=[soup]
```

The diner ate only the soup, and `collect` returned with no exception. The second `SORRY` line is for the roast. The diner did not see the roast: `emit` threw an `IllegalStateException`, and the same `catch` took it.

The demo runs the same loop on the toy flow of the lesson on a flow from scratch. That flow has no checks, and it printed `eaten=[soup, roast]`. The Java twin is a loop that calls a `Consumer`, and it printed the same list.

So `flow { }` has code between your block and the collector. That code kept the first exception, and it refused the next value. In a service, the result is a job that reports success after it lost a part of its data.

Next action: do the box below, and write the list `eaten` for each of the two flows before you run the demo."""

def trap(wide):
    label = ("The same loop with a catch around emit, on two flows. The toy flow: the soup is eaten, the salad is sent back and the catch prints SORRY, "
             "and the roast is eaten. flow of the library: the soup is eaten, the salad is sent back and the catch prints SORRY, and the roast is "
             "refused by emit, so the catch prints SORRY again and the diner does not get the roast.")
    rows = [(("soup: eaten", None, "mint"), ("soup: eaten", None, "mint")),
            (("salad: sent back", "the catch prints SORRY", "stone"), ("salad: sent back", "the catch prints SORRY", "stone")),
            (("roast: eaten", None, "mint"), ("roast: refused by emit", "the catch prints SORRY again", "acc"))]
    return cols(("The toy flow: eaten=[soup, roast]", "flow { }: eaten=[soup]"), rows, label, wide)

FIG0 = figure("With the same catch around emit, the toy flow served the roast, and flow { } refused it",
              "Three dishes on two flows in `TransparencyTrap`: the toy flow with no checks on the left, `flow { }` of the library on the right.",
              trap(True), trap(False),
              "From `TransparencyTrap` on the test Mac, the same output in three runs. The two flows returned from `collect` with no exception.")

# ------------------------------------------------------------------ part 2
K_SAFE = """// kotlinx.coroutines 1.11.0, shortened: Builders.kt and Flow.kt
public fun <T> flow(block: suspend FlowCollector<T>.() -> Unit): Flow<T> = SafeFlow(block)

private class SafeFlow<T>(private val block: suspend FlowCollector<T>.() -> Unit) : AbstractFlow<T>() {
    override suspend fun collectSafely(collector: FlowCollector<T>) { collector.block() }
}

// in AbstractFlow
public final override suspend fun collect(collector: FlowCollector<T>) {
    val safeCollector = SafeCollector(collector, coroutineContext)
    try { collectSafely(safeCollector) } finally { safeCollector.releaseIntercepted() }
}"""

S1 = """`flow { }` gives your block a `SafeCollector` in place of your collector. Each `emit` of the block goes to that object first, and it makes three checks.

```kotlin solo
""" + K_SAFE + """
```

This is the toy builder with one change. `collect` makes a `SafeCollector` from your collector and from the context of the coroutine that collects. The context is the set of elements that a coroutine carries: its dispatcher, its name and its `Job`. Then `collect` runs your block with the `SafeCollector` as the receiver. `collect` is `final`, so a subclass cannot remove that step.

The source of `SafeCollector.emit` makes the checks in this order:

1. Is the coroutine active? `ensureActive()` throws a `CancellationException` if the coroutine of the collector is cancelled.
2. Did an earlier `emit` throw? Then this `emit` throws `Flow exception transparency is violated`.
3. Is the context of this `emit` the context of `collect`? If not, `emit` throws `Flow invariant is violated`.

After the checks, it calls `emit` of your collector. If that call throws, `SafeCollector` keeps the exception for check 2, and throws it again.

Think of an inspector in the kitchen door: each plate goes past the inspector. The inspector does not taste the food: no check reads the value.

`ThreeChecks` breaks one rule in each block. It printed this on the test Mac, the same in three runs:

```text
=== check 1: the collector is cancelled
  eat soup
  emit(salad) threw JobCancellationException: StandaloneCoroutine was cancelled
=== check 2: an earlier emit threw
  caught IllegalArgumentException: too salty: soup
  collect threw IllegalStateException: Flow exception transparency is violated:
=== check 3: the context of emit is not the context of collect
  eat soup on thread main
  inside withContext on thread main
  collect threw IllegalStateException: Flow invariant is violated:
```

In the third block, the thread did not change. The block called `emit` inside `withContext(CoroutineName("tasting"))`, and the name is an element of the context.

The last block of the demo breaks rules 2 and 3 in one `emit`. It printed the message of check 2, which agrees with the order in the source.

Java has no such class. The Java twin is a checker written by hand for the toy flow, with the same three checks on threads.

Next action: do the box below, and write the exception class of each block before you run the demo."""

def gates(label, rows, wide):
    """A path with questions, from the top to the bottom. rows: (text, small text or None, hue, way out or None).
    A way out is (answer that leaves, text, small text, hue, answer that goes down). Each text can be a pair (wide, phone)."""
    pick = lambda t: t if t is None or isinstance(t, str) else t[0 if wide else 1]
    n = len(rows)
    if wide:
        h, gap = 44, 28
        s = Svg(700, n * (h + gap) - gap + 8, label)
        for i, (t, sub, hue, out) in enumerate(rows):
            y = 4 + i * (h + gap)
            s.card(14, y, 310, h, pick(t), hue, sub=pick(sub))
            if i < n - 1:
                s.line(169, y + h + 3, 169, y + h + gap - 4, "ln", True)
                if out:
                    s.text(181, y + h + 18, out[4], "cap sm", "start")
            if out:
                s.line(328, y + h / 2, 402, y + h / 2, "ln", True)
                s.text(363, y + h / 2 - 7, out[0], "cap sm")
                s.card(408, y, 278, h, pick(out[1]), out[3], sub=pick(out[2]))
        return s.svg()
    s = Svg(340, sum(106 if r[3] else 66 for r in rows) - 22 + 8, label)
    y = 4
    for i, (t, sub, hue, out) in enumerate(rows):
        s.card(10, y, 320, 44, pick(t), hue, sub=pick(sub))
        step = 106 if out else 66
        if out:
            s.line(76, y + 47, 76, y + 74, "ln").line(76, y + 74, 90, y + 74, "ln", True)
            s.card(96, y + 54, 234, 40, f"{out[0]}: {pick(out[1])}", out[3], "lbl sm", sub=pick(out[2]))
            s.text(42, y + 90, out[4], "cap sm", "start")
        if i < n - 1:
            s.line(36, y + 47, 36, y + step - 4, "ln", True)
        y += step
    return s.svg()

def checks(wide):
    label = ("The path of one emit through SafeCollector, from the top to the bottom. Check 1: is the coroutine active? If not, emit throws a "
             "CancellationException. Check 2: did an earlier emit throw? If yes, emit throws: Flow exception transparency is violated. "
             "Check 3: is this the context of collect? If not, emit throws: Flow invariant is violated. A value that goes through the three checks gets to your collector.")
    rows = [("emit(value)", None, "mint", None),
            (("1  Is the coroutine active?", "1  Coroutine active?"), None, "stone", ("no", "CancellationException", None, "", "yes")),
            (("2  Did an earlier emit throw?", "2  Did an earlier emit throw?"), None, "acc",
             ("yes", "IllegalStateException", ("exception transparency is violated", "transparency is violated"), "", "no")),
            (("3  Is this the context of collect?", "3  The context of collect?"), None, "stone",
             ("no", "IllegalStateException", "Flow invariant is violated", "", "yes")),
            ("Your collector gets the value", None, "sky", None)]
    return gates(label, rows, wide)

FIG1 = figure("Each emit goes through three checks before it gets to your collector",
              "The order of the checks in `SafeCollector.emit`. A way to the right is the exception that `emit` throws, and then the value does not get to the collector.",
              checks(True), checks(False),
              "The order is from the source of kotlinx.coroutines 1.11.0, and `ThreeChecks` printed each of the three exceptions. Check 2 refused the roast in `TransparencyTrap`: the diner threw for the salad before it.")

# ------------------------------------------------------------------ part 3
K_INV = """suspend fun attempt(name: String, f: Flow<Int>) {
    try {
        f.collect { println("  [$name] collected $it") }
        println("[$name] OK")
    } catch (e: Throwable) {
        println("[$name] ${e::class.qualifiedName}:\\n${e.message}\\n")
    }
}

attempt("withContext(IO)", flow { withContext(Dispatchers.IO) { emit(1) } })
attempt("withContext(CoroutineName)", flow { withContext(CoroutineName("other")) { emit(1) } })
attempt("withContext(Empty)", flow { withContext(EmptyCoroutineContext) { emit(1) } })
attempt("coroutineScope", flow { coroutineScope { emit(1) } })
attempt("launch", flow { coroutineScope { launch { emit(1) } } })"""
J_INV = """// Java equivalent with Reactor, which has no rule for the context: the value comes from a different thread
ExecutorService io = Executors.newSingleThreadExecutor(r -> new Thread(r, "kitchen-io"));
Flux<String> pushedFromIo = Flux.create(sink -> io.execute(() -> {
    sink.next("from another thread");
    sink.complete();
}));
pushedFromIo
    .doOnNext(v -> System.out.println("subscriber got '" + v + "' on " + Thread.currentThread().getName()))
    .blockLast();"""

S2 = """Check 3 is not a check of the thread. It compares each element of the context except the `Job`. The element in the context of `emit` and the element in the context of `collect` must be the same object.

""" + pair(K_INV, J_INV) + """

`Invariants` collects these five flows in `runBlocking(CoroutineName("collector"))`. On the test Mac, the result was the same in three runs:

- `withContext(Dispatchers.IO)` failed: the dispatcher is a different object.
- `withContext(CoroutineName("other"))` failed: the name is a different object.
- `withContext(EmptyCoroutineContext)` passed, and the collector got 1.
- `coroutineScope` passed, and the collector got 1.
- `launch` failed with a different message.

The message shows the two contexts. This is the message for the name:

```text
Flow invariant is violated:
		Flow was collected in [CoroutineName(collector), BlockingCoroutine{Active}@74767e1b, BlockingEventLoop@29fde1c5],
		but emission happened in [CoroutineName(other), kotlinx.coroutines.UndispatchedMarker@6950e31, UndispatchedCoroutine{Active}@b7dd107, BlockingEventLoop@29fde1c5].
		Please refer to 'flow' documentation or use 'flowOn' instead
```

The dispatcher is the same object in the two lists: `BlockingEventLoop@29fde1c5`. The name is not, and that is sufficient for the check.

The `Job` has a rule of its own. `coroutineScope` makes a new `Job`, but that `Job` is a scope in the coroutine of the collector, so it passed. `launch` starts a different coroutine. Its message says `Emission from another coroutine is detected`, and it names the builder `channelFlow`. The lesson on `flowOn` and `channelFlow` uses that builder.

Why is the rule this strict? The first line of the demo shows a flow with no check. It is an `object : Flow<String>` that calls `emit` inside `withContext(Dispatchers.IO)`, and it printed:

```text
printer got 'from a raw Flow' on DefaultDispatcher-worker-1
```

The caller of `collect` was on `main`, and its lambda ran on a thread of a pool. The caller did not ask for that. With `flow { }`, the code of a collector runs in the context of the collector. The name of this rule is context preservation.

Reactor has no such rule. In the Java twin, the code of the subscriber printed the thread `kitchen-io`.

Next action: do the box below, and write `OK` or `fails` for each of the five rows before you run the demo."""

def context(wide):
    label = ("The context of collect and the context of emit, element by element. The name is different: CoroutineName(collector) and CoroutineName(other), "
             "so the check fails. The dispatcher is the same object in the two contexts: BlockingEventLoop@29fde1c5. The Job is not compared in this way: "
             "it has a rule of its own.")
    heads = ("The context of collect", "The context of emit")
    rows = [(("CoroutineName(collector)", "collector"), ("CoroutineName(other)", "other"), "different: it fails", "the name: different, so it fails", "lilac", "acc"),
            (("BlockingEventLoop@29fde1c5", "Loop@29fde1c5"), ("BlockingEventLoop@29fde1c5", "Loop@29fde1c5"), "the same object", "the dispatcher: the same object", "lilac", "lilac"),
            (("Job", "Job"), ("Job", "Job"), "a rule of its own", "the Job: a rule of its own", "ghost", "ghost")]
    if wide:
        s = Svg(700, 30 + 3 * 56, label)
        s.text(133, 18, heads[0], "lbl").text(567, 18, heads[1], "lbl")
        for i, (a, b, word, _, ha, hb) in enumerate(rows):
            y = 30 + i * 56
            s.card(6, y, 254, 44, a[0], ha).card(440, y, 254, 44, b[0], hb)
            s.text(350, y + 18, word, "cap")
            s.line(268, y + 28, 432, y + 28, "ln-b")
        return s.svg()
    s = Svg(340, 24 + 3 * 68, label)
    s.text(86, 16, "In collect", "lbl").text(254, 16, "In emit", "lbl")
    for i, (a, b, _, word, ha, hb) in enumerate(rows):
        y = 24 + i * 68
        s.text(170, y + 15, word, "cap sm")
        s.card(10, y + 22, 152, 36, a[1], ha).card(178, y + 22, 152, 36, b[1], hb)
    return s.svg()

FIG2 = figure("withContext(CoroutineName) failed on the same thread, because one element of the context is different",
              "The two contexts that check 3 compares for `withContext(CoroutineName(\"other\"))`, with one row for each element.",
              context(True), context(False),
              "From the message of `Invariants` on the test Mac. Its context of `emit` also has an `UndispatchedMarker`, which `withContext` adds. The collector ran in `runBlocking(CoroutineName(\"collector\"))`.")

# ------------------------------------------------------------------ part 4
K_UNSAFE = """// kotlinx.coroutines 1.11.0: SafeCollector.common.kt
internal inline fun <T> unsafeFlow(crossinline block: suspend FlowCollector<T>.() -> Unit): Flow<T> {
    return object : Flow<T> {
        override suspend fun collect(collector: FlowCollector<T>) {
            collector.block()
        }
    }
}"""
K_CANCELLABLE = """fun batchIds(ids: List<String>): Flow<String> = ids.asFlow().cancellable()"""
J_CANCELLABLE = """// Java equivalent: a loop stops only at the place where it reads the interrupt flag
for (int i = 1; i <= 5; i++) {
    if (checked && Thread.currentThread().isInterrupted()) return;   // as ensureActive()
    collector.accept(i);
}"""

S3 = """Not each flow has a `SafeCollector`. The operators of the library use a builder with no checks:

```kotlin solo
""" + K_UNSAFE + """
```

This is the toy builder of the lesson on a flow from scratch. The files `Transform.kt`, `Limit.kt` and `Builders.kt` import it with the line `import kotlinx.coroutines.flow.internal.unsafeFlow as flow`. So `map`, `filter`, `take`, `flowOf` and `asFlow()` have no checker.

The library can trust `map`: your lambda gets a value and not the collector, so it cannot call `emit`. `transform { }` gives your code the collector. A comment in its source says: "safe flow is used here, because collector is exposed to transform on each operation".

`CancelTable` printed the class of each flow on the test Mac:

```text
  flow { }      -> kotlinx.coroutines.flow.SafeFlow
  flowOf(1, 2)  -> kotlinx.coroutines.flow.FlowKt__BuildersKt$flowOf$$inlined$unsafeFlow$1
  asFlow()      -> kotlinx.coroutines.flow.FlowKt__BuildersKt$asFlow$$inlined$unsafeFlow$9
  transform { } -> kotlinx.coroutines.flow.SafeFlow
  take(1)       -> kotlinx.coroutines.flow.FlowKt__LimitKt$take$$inlined$unsafeFlow$1
```

A flow with no checker has no check 1. The demo has a collector that cancels its own coroutine at the value 3, and does not suspend after that. The figure shows the values that each of six flows gave to it. `asFlow()`, `flowOf` and `asFlow().map { }` gave all five values.

`cancellable()` puts check 1 back:

""" + pair(K_CANCELLABLE, J_CANCELLABLE) + """

It returns a flow that calls `ensureActive()` before each `emit`. On a flow from `flow { }`, it returns the same object: the demo printed `flow { }.cancellable() is the same object: true`.

When do you need it? Only for a collector that does not suspend. With the argument `yield`, the collector of the demo calls `yield()` after each value. Then each of the six flows stopped at `[1, 2, 3]`, because a suspension point reads the cancel.

The Java twin has a thread that interrupts itself at 3. The loop that reads the flag gave `[1, 2, 3]`, and the loop with no check gave `[1, 2, 3, 4, 5]`.

Next action: do the box below, and write the list for each of the six rows before you run the demo."""

def cancel(wide):
    label = ("The number of values that a collector got from six flows. The collector cancelled its coroutine at the value 3 and did not suspend. "
             "flow with a loop: 3 values. asFlow: 5 values. flowOf: 5 values. asFlow with cancellable: 3 values. asFlow with map: 5 values. "
             "asFlow with transform: 3 values.")
    rows = [("flow { emit in a loop }" if wide else "flow { }", 3, "3", "mint"), ("asFlow()", 5, "5", "sky"), ("flowOf(1, 2, 3, 4, 5)" if wide else "flowOf(...)", 5, "5", "sky"),
            ("asFlow().cancellable()", 3, "3", "mint"), ("asFlow().map { }", 5, "5", "sky"), ("asFlow().transform { }", 3, "3", "mint")]
    return bars(rows, 5, label, accent=1, wide=wide, ref=(3, "the cancel: at the value 3"))

FIG3 = figure("asFlow(), flowOf and map gave 5 values to a collector that cancelled at 3",
              "The number of values that the collector of `CancelTable` got from each flow. It cancelled its own coroutine at the value 3, and did not suspend.",
              cancel(True), cancel(False),
              "From `CancelTable` on the test Mac, the same lists in three runs. With the argument `yield`, each of the six rows gave 3 values.")

# ------------------------------------------------------------------ part 5
K_TAKE = """// kotlinx.coroutines 1.11.0: Limit.kt, with its comments removed. In that file, flow is unsafeFlow.
public fun <T> Flow<T>.take(count: Int): Flow<T> {
    require(count > 0) { "Requested element count $count should be positive" }
    return flow {
        val ownershipMarker = Any()
        var consumed = 0
        try {
            collect { value ->
                if (++consumed < count) {
                    return@collect emit(value)
                } else {
                    return@collect emitAbort(value, ownershipMarker)   // emit(value), then throw AbortFlowException
                }
            }
        } catch (e: AbortFlowException) {
            e.checkOwnership(owner = ownershipMarker)                  // throws e again if the owner is different
        }
    }
}"""
J_TAKE = """// Java equivalent with Reactor: take(2) calls cancel() on the Subscription, and no exception goes through the source
Flux.range(1, 5)
    .doOnNext(i -> System.out.println("  [take] emit " + i))
    .doFinally(signal -> System.out.println("  [take] finally " + signal))   // prints: [take] finally cancel
    .take(2)
    .doOnNext(v -> System.out.println("  got " + v))
    .blockLast();"""

S4 = """`take(2)` has no call that stops the producer. Its collector throws an exception after the second value, and `take` catches that exception around its own `collect`.

""" + pair(K_TAKE, J_TAKE) + """

`AbortFlowException` is a `CancellationException` of the library. `TakeFirst` has a producer of five values that prints each `emit`, each exception and its `finally` block. On the test Mac, `take(2)` printed this in three runs:

```text
  [take] emit 1
  got 1
  [take] emit 2
  got 2
  [take] emit threw kotlinx.coroutines.flow.internal.AbortFlowException: Flow was aborted, no more elements needed
  [take] finally
  [take] onCompletion cause=kotlinx.coroutines.flow.internal.AbortFlowException: Flow was aborted, no more elements needed
```

The exception went back through `emit(2)` of the producer, so the `finally` block ran. The `onCompletion` above `take` got it as the cause. The line `emit 3` is not in the output, and `collect` returned with no exception.

The marker is the owner of the exception. `checkOwnership` throws the exception again if its owner is a different object. The demo has a `take(3)` inside a block, and a `take(1)` around that block. It printed `got 1`, and the block did not go on after the inner `take`. So the inner `take` did not keep the exception of the outer one.

Other operators stop the producer on the same path:

- `first()` stopped it after `emit 1`.
- `first { it > 2 }` stopped it after `emit 3`.
- `single()` threw `IllegalArgumentException: Flow has more than one element` in `emit 2`.

For a flow with no value, `first()` threw `NoSuchElementException: Expected at least one element`. `single()` threw the same class with the message `Flow is empty`.

Reactor has a path back to the source. In the Java twin, `take(2)` calls `cancel()` on the `Subscription`. `doFinally` printed `finally cancel`, and no exception went through the source.

Next action: do the box below, and write the line that follows `got 2` before you run the demo."""

def abort(wide):
    label = ("Four events of take(2) in the demo TakeFirst, in the order of time. First, take gives value 2 to the collector, which prints got 2. "
             "Then the collector of take throws AbortFlowException with its owner marker. Then emit(2) throws in the producer: the finally block runs, "
             "and emit 3 does not. Last, take catches its own exception, and collect returns with no exception.")
    rows = [("take(2) gives value 2 to the collector", "the output: got 2", "sky"),
            ("The collector of take throws", "AbortFlowException, with the marker of this take", "stone"),
            ("emit(2) throws in the producer", "the finally block runs, and emit 3 does not", "acc"),
            ("take catches its own exception", "collect returns with no exception", "mint")] if wide else [
            ("take(2) gives value 2", "the output: got 2", "sky"),
            ("The collector of take throws", "AbortFlowException, with its marker", "stone"),
            ("emit(2) throws in the producer", "finally runs, and emit 3 does not", "acc"),
            ("take catches its own exception", "collect returns with no exception", "mint")]
    return chain(rows, label, wide)

FIG4 = figure("After got 2, emit(2) threw AbortFlowException in the producer, and collect returned with no exception",
              "Four events of `take(2)` in `TakeFirst`, in the order of time. An arrow is \"and then\".",
              abort(True), abort(False),
              "From `TakeFirst` on the test Mac, the same output in three runs. The producer has five values, and `emit 3` did not print.")

# ------------------------------------------------------------------ part 6
K_LOOP = """flow {
    for (dish in 1..1_000) {
        try {
            emitCalls++
            emit(dish)
        } catch (e: Exception) {
            warnings += "${e::class.simpleName}: ${e.message?.lineSequence()?.first()}"
        }
    }
}.take(1).collect { got += it }"""
J_LOOP = """// Java equivalent with Reactor: take(1) stops the source with cancel(), so the catch gets no exception
Flux<Integer> dishes = Flux.create(sink -> {
    for (int dish = 1; dish <= 1_000; dish++) {
        try {
            if (sink.isCancelled()) afterCancel.incrementAndGet();
            nextCalls.incrementAndGet();
            sink.next(dish);
        } catch (RuntimeException e) {
            warnings.incrementAndGet();
        }
    }
    sink.complete();
});
var got = dishes.take(1).collectList().block();"""

S5 = """A `catch` around `emit` also catches the exception of `take`. Then the loop of the producer does not stop.

""" + pair(K_LOOP, J_LOOP) + """

`PoliteLoop` has 1,000 dishes, a diner who wants one, and a cook with a `catch` around `emit`. It printed this on the test Mac, the same in three runs:

```text
=== catch (e: Exception) around emit, then take(1)
collect returned. got=[1], emit calls=1000, warnings=1000
warning 1:    AbortFlowException: Flow was aborted, no more elements needed
warning 2:    IllegalStateException: Flow exception transparency is violated:
=== try and finally around the loop, then take(1)
collect returned. got=[1], emit calls=1, finally ran 1 time
```

Warning 1 is the stop of `take`. The `catch` took it, and the loop went on. `SafeCollector` then refused each of the 999 values that followed, and the `catch` took each refusal. The diner got one dish, and the cook made 1,000 `emit` calls.

The second block has `try` and `finally` around the loop, with no `catch`. The loop stopped after one `emit` call, and the `finally` block ran one time. So the rule is short.

**Do not put a `catch` around `emit`. Put the `catch` at the place of the failure.**

A `finally` block is correct, because it lets the exception go on. If the work of the producer can fail, catch around that work, before `emit`. If the collector can fail and the flow must go on, catch inside the collector. The worked example below does the two steps.

For an exception from the steps above, the library has the operator `catch`. The message of check 2 names it, and the lesson on errors, completion and retries opens it.

The Java twin printed `warnings=0`, because `cancel()` is a call and not an exception. But its loop also made 1,000 `next` calls: 999 came after the cancel, and the sink dropped those values. A Reactor source that loops reads `sink.isCancelled()` to stop.

Next action: do the box below, and write the number of `emit` calls for each block before you run the demo."""

def loop(wide):
    label = ("The number of emit calls of a producer with 1,000 dishes, collected with take(1). With a catch around emit: 1,000 emit calls. "
             "With try and finally around the loop: 1 emit call.")
    rows = [("A catch around emit", 1000, "1,000", "sky"), ("try and finally, no catch", 1, "1", "mint")]
    return bars(rows, 1000, label, accent=0, wide=wide)

FIG5 = figure("With a catch around emit, take(1) got 1 value, and the loop made 1,000 emit calls",
              "The number of `emit` calls of a producer with 1,000 dishes, collected with `take(1)`, in `PoliteLoop`.",
              loop(True), loop(False),
              "From `PoliteLoop` on the test Mac, the same numbers in three runs. The first block also has 1,000 warnings: one `AbortFlowException` and 999 refusals of `SafeCollector`.")

# ------------------------------------------------------------------ the record
SRC = "https://github.com/Kotlin/kotlinx.coroutines/blob/1.11.0/kotlinx-coroutines-core/"
DOC = "https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-core/kotlinx.coroutines.flow/"
L = {
 "id": "flow-02",
 "format": 2,
 "title": "Inside flow { }: the three checks, and how operators are built",
 "minutes": 70,
 "goal": "By the end, you can name the three checks that `flow { }` makes for each `emit`, and the exception of each check. You can say which flows of the library have no checks, and how `take` stops a producer.",
 "before": [
  {"id": "flow-01", "idea": "The collector runs inside `emit`. So an exception of the collector comes out of the `emit` call of the producer."},
  {"id": "co-05", "idea": "A cancel sets a flag. A coroutine stops at a suspension point, or at a check such as `ensureActive()`."},
  {"id": "co-04", "idea": "The context of a coroutine is a set of elements: the dispatcher, the name and the `Job`."}
 ],
 "warmup": {
  "q": "A `flow { }` has a `try` and `catch (e: Exception)` around each `emit`, and the `catch` prints `sorry`. The collector throws for the second of three dishes. What does the program do?",
  "options": ["The collector gets dishes 1 and 3, and `sorry` prints one time",
              "`collect` throws the exception of the collector",
              "The collector gets only dish 1, `sorry` prints two times, and `collect` returns",
              "`collect` throws an `IllegalStateException`, and nothing prints"],
  "answer": 2,
  "why": "`TransparencyTrap` printed two `SORRY` lines and `eaten=[soup]`, in each run on the test Mac. The `catch` takes the exception of the collector for dish 2. Then `flow { }` refuses the `emit` of dish 3 with an `IllegalStateException`, and the same `catch` takes that also. The first answer is the result of a flow with no checks: the toy flow printed `eaten=[soup, roast]`."
 },
 "sections": [
  {"h": "Predict the dinner: a `catch` around `emit` loses the roast", "body": S0, "figure": FIG0,
   "refs": [{"title": "Exception transparency (Kotlin documentation)", "url": "https://kotlinlang.org/docs/flow.html#exception-transparency", "kind": "read"}],
   "try": {"title": "Serve the dinner on two flows", "minutes": 4,
    "steps": ["Read the first block of `TransparencyTrap.kt`, and write the list `eaten` on paper.",
              "Run the command of the box from the `labs` folder, and compare.",
              "Read the third block of the output: find `cause` and `suppressed` of the exception that `collect` threw.",
              "Run the Java twin."],
    "code": demo("TransparencyTrap"),
    "expect": "With `flow { }`, the output has two `SORRY` lines, and then `collect returned normally. eaten=[soup]`. The toy flow has one `SORRY` line and `eaten=[soup, roast]`. The Java twin prints `plates returned normally. eaten=[soup, roast]`.\n\nIn the third block, `emit` is in a `catch` block with no `try` around it. `collect` throws an `IllegalStateException` with `cause=null` and `suppressed=[]`. The exception of the diner is only text in the message. The output was the same in three runs on the test Mac."}},
  {"h": "`flow { }` puts a checker before your collector: three checks for each `emit`", "body": S1, "figure": FIG1,
   "refs": [{"title": "SafeCollector.kt at the tag 1.11.0 (kotlinx.coroutines source)", "url": SRC + "jvm/src/flow/internal/SafeCollector.kt", "kind": "read"}],
   "try": {"title": "Break each rule one time", "minutes": 5,
    "steps": ["Read the three blocks of `ThreeChecks.kt`. For each block, write the class of the exception.",
              "Run the command of the box, and compare.",
              "Read the last block, which breaks two rules. Write which message you expect, and compare.",
              "Run the Java twin, and read the class `CheckedCollector`."],
    "code": demo("ThreeChecks"),
    "expect": "Check 1: `emit(salad) threw JobCancellationException: StandaloneCoroutine was cancelled`. Check 2: `collect threw IllegalStateException: Flow exception transparency is violated:`. Check 3: `collect threw IllegalStateException: Flow invariant is violated:`, and the two lines before it show the thread `main`. The last block prints the message of check 2.\n\nThe Java twin prints one refusal for each check: `the collector was interrupted`, `an earlier emit threw ...`, and `collected on main, but emitted on tasting`. The output was the same in three runs on the test Mac."}},
  {"h": "The context check compares each element, and not only the thread", "body": S2, "figure": FIG2,
   "refs": [{"title": "flow, with the rule on the context (kotlinx.coroutines API)", "url": DOC + "flow.html", "kind": "docs"}],
   "try": {"title": "Find the flows that fail the context check", "minutes": 4,
    "steps": ["Read `Invariants.kt`, and write `OK` or `fails` for each of the five `attempt` lines.",
              "Run the command of the box, and compare.",
              "Read the first line of the output: find the thread of the printer.",
              "In the message of `launch`, find the name of the builder that it tells you to use.",
              "Run the Java twin."],
    "code": demo("Invariants"),
    "expect": "The first line is `printer got 'from a raw Flow' on DefaultDispatcher-worker-1`. `withContext(IO)` and `withContext(CoroutineName)` print `Flow invariant is violated` with the two contexts. `withContext(Empty)` and `coroutineScope` print `collected 1` and `OK`. `launch` prints `Emission from another coroutine is detected`, and names `channelFlow`.\n\nThe Java twin prints `subscriber got 'from another thread' on kitchen-io`. The result was the same in three runs on the test Mac. The numbers after `@` change from run to run."}},
  {"h": "The operators of the library skip the checker: `unsafeFlow` and `cancellable()`", "body": S3, "figure": FIG3,
   "refs": [{"title": "cancellable (kotlinx.coroutines API)", "url": DOC + "cancellable.html", "kind": "docs"}],
   "try": {"title": "Find the flows that stop at 3", "minutes": 5,
    "steps": ["Read `stopAtThree` in `CancelTable.kt`. Write the list for each of the six rows.",
              "Run the command of the box, and compare.",
              "Add `-Pargs=yield` to the command. Write the six lists first, and then run it.",
              "Run the Java twin."],
    "code": demo("CancelTable"),
    "expect": "`flow { }`, `asFlow().cancellable()` and `asFlow().transform { }` print `[1, 2, 3]`. `asFlow()`, `flowOf` and `asFlow().map { }` print `[1, 2, 3, 4, 5]`. The class names show `SafeFlow` for `flow { }` and `transform { }`, and a name with `unsafeFlow` for `flowOf`, `asFlow()` and `take(1)`. The last line is `flow { }.cancellable() is the same object: true`.\n\nWith `yield`, each of the six rows prints `[1, 2, 3]`. The Java twin prints `[1, 2, 3]` for the loop that reads the flag, and `[1, 2, 3, 4, 5]` for the loop with no check. The output was the same in three runs on the test Mac."}},
  {"h": "`take` stops the producer with an exception that has an owner", "body": S4, "figure": FIG4,
   "refs": [{"title": "Limit.kt at the tag 1.11.0: take and emitAbort (kotlinx.coroutines source)", "url": SRC + "common/src/flow/operators/Limit.kt", "kind": "read"}],
   "try": {"title": "Follow the exception of take", "minutes": 5,
    "steps": ["Read `source` and the first block of `main` in `TakeFirst.kt`. Write the line that follows `got 2`.",
              "Run the command of the box, and compare.",
              "Compare `first()` and `first { it > 2 }`: find the `emit` that threw in each block.",
              "Read the block with two `take` calls: check that the line `the block went on` is not in the output.",
              "Run the Java twin."],
    "code": demo("TakeFirst"),
    "expect": "After `got 2`, the output has `[take] emit threw ...AbortFlowException: Flow was aborted, no more elements needed`, then `[take] finally`, and then the `onCompletion` line with the same exception as the cause. `first()` throws in `emit 1`, and `first { it > 2 }` in `emit 3`. `single()` throws `IllegalArgumentException: Flow has more than one element` in `emit 2`. The block with two `take` calls prints `got 1` and no line with `went on`.\n\nIn the Java twin, each block prints `finally cancel`, and `single()` throws `IndexOutOfBoundsException: Source emitted more than one item`. The output was the same in three runs on the test Mac."}},
  {"h": "A `catch` around `emit` also catches the stop of `take`: 1,000 `emit` calls", "body": S5, "figure": FIG5,
   "refs": [{"title": "catch (kotlinx.coroutines API)", "url": DOC + "catch.html", "kind": "docs"}],
   "try": {"title": "Count the emit calls for one dish", "minutes": 4,
    "steps": ["Read the two blocks of `PoliteLoop.kt`. Write the number of `emit` calls for each block.",
              "Run the command of the box, and compare.",
              "Read warning 1 and warning 2: name the code that threw each one.",
              "Run the Java twin, and read the number of `next` calls after the cancel."],
    "code": demo("PoliteLoop"),
    "expect": "The first block prints `got=[1], emit calls=1000, warnings=1000`. Warning 1 is the `AbortFlowException` of `take`. Warning 2 is `IllegalStateException: Flow exception transparency is violated:`, from `SafeCollector`. The second block prints `got=[1], emit calls=1, finally ran 1 time`.\n\nThe Java twin prints `got=[1], next calls=1000, warnings=0`, and then `next calls after the cancel: 999`. The output was the same in three runs on the test Mac."}}
 ],
 "analogy": "A cook carries each plate from the stove to the table. An inspector stands in the kitchen door, and each plate goes past the inspector. The inspector asks three questions. Is the dinner still on? Did the diner send the plate before this one back? Is this the cook and the kitchen that started the dinner?\n\nThe inspector does not taste the food. The helpers of the house, which are the operators of the library, use a side door with no inspector.\n\nThe picture breaks at the diner who wants no more food. A real diner can call that across the room. A flow has no path back to the cook except the open `emit` call, so `take` throws an exception through that call.",
 "in_your_world": "You meet this in a repository or a client that returns a `Flow`. The author puts `try` and `catch` around `emit` to log a bad row and go on. That flow then hides each failure of your `collect` block, and it does not stop for `take` or `first`. Search your code for a `try` block with an `emit` inside. The second place is a `flow { }` that calls `withContext(Dispatchers.IO)` around a query and its `emit`: it throws `Flow invariant is violated` on the first value.",
 "mistake": "The usual mistake is a `catch (e: Exception)` around `emit`, with the idea that it only guards the code of the producer. The collector runs inside `emit`, so the `catch` also gets each exception of the collector, and the stop of `take`. In `TransparencyTrap`, the diner lost the roast and `collect` returned with no exception. In `PoliteLoop`, the producer made 1,000 `emit` calls for one value. Catch around the work of the producer, before `emit`, or inside the collector.",
 "compare": {
  "title": "Stop a producer early: Reactor and Flow",
  "java": {"title": "PoliteLoopJava.java (Reactor, shortened)", "src": "Flux<Integer> dishes = Flux.create(sink -> {\n    for (int dish = 1; dish <= 1_000; dish++) {\n        try {\n            sink.next(dish);                 // after the cancel, the sink drops the value\n        } catch (RuntimeException e) {\n            warnings.incrementAndGet();      // did not run: 0 warnings\n        }\n    }\n    sink.complete();\n});\n\ndishes.take(1).collectList().block();        // take calls cancel() on the Subscription\n// got=[1], next calls=1000, warnings=0"},
  "kotlin": {"title": "PoliteLoop.kt (Flow, shortened)", "src": "val dishes = flow {\n    for (dish in 1..1_000) {\n        try {\n            emit(dish)                       // take throws AbortFlowException through this call\n        } catch (e: Exception) {\n            warnings += e.toString()         // ran 1,000 times\n        }\n    }\n}\n\ndishes.take(1).collect { got += it }         // take throws from its collector\n// got=[1], emit calls=1000, warnings=1000"},
  "note": "The two programs gave one value to the collector, and the two loops made 1,000 calls. The signal goes on a different path.\n\nReactor has a path back to the source: the subscriber holds a `Subscription`, and `take` calls `cancel()` on it. No exception goes through the code of the source, so `PoliteLoopJava` printed `warnings=0`. Its loop went on because it did not read `sink.isCancelled()`.\n\nA Kotlin flow has only the call stack of `emit`. `take` throws through that stack, so a `catch` of the producer can take the stop signal: `PoliteLoop` printed `warnings=1000`. With no `catch`, the Kotlin loop stopped after one `emit` call, with no code for it in the producer."
 },
 "worked": {
  "title": "Move each `catch` to the place of its failure",
  "steps": [
   {"say": "Start from the dinner that lost the roast. The `try` is around `emit`, so the `catch` gets the exception of the diner. After that, it gets each refusal of `SafeCollector`. Two different failures are possible in this dinner: the diner sends a plate back, or the cook has no ingredient.",
    "code": "val plates = flow {\n    for (dish in card) {\n        try {\n            emit(cook(dish))                    // the downstream runs inside this call\n        } catch (e: Exception) {\n            println(\"SORRY $dish came back: ${e.message}\")\n        }\n    }\n}", "lang": "kotlin",
    "alt_code": "// Java equivalent: the push flow written by hand\nfor (String dish : CARD) {\n    try {\n        diner.accept(cook(dish));               // the downstream runs inside this call\n    } catch (RuntimeException e) {\n        System.out.println(\"SORRY \" + dish + \" came back: \" + e.getMessage());\n    }\n}", "alt_lang": "java"},
   {"say": "Move the first `catch` to the work of the cook. `cook(dish)` throws a `MissingIngredientException` for the fish. Catch only that class, around that call. The `emit` is after the `try` block, so no `catch` is around it.",
    "code": "val plates = flow {\n    for (dish in card) {\n        val plate = try {\n            cook(dish)                              // 1. the work of the producer\n        } catch (e: MissingIngredientException) {\n            skipped++\n            println(\"SKIPPED $dish: ${e.message}\")\n            continue\n        }\n        emit(plate)                                 // 2. no try around emit\n    }\n}", "lang": "kotlin",
    "alt_code": "for (String dish : CARD) {\n    String plate;\n    try {\n        plate = cook(dish);                       // 1. the work of the producer\n    } catch (MissingIngredientException e) {\n        skipped++;\n        System.out.println(\"SKIPPED \" + dish + \": \" + e.getMessage());\n        continue;\n    }\n    diner.accept(plate);                          // 2. no try around the call of the diner\n}", "alt_lang": "java"},
   {"say": "Move the second `catch` into the collector, around the call that can send a plate back. Catch only `SentBackException`. A different exception of the diner then leaves `collect`, and the caller sees it.",
    "code": "plates.collect { plate ->\n    try {\n        eat(eaten, plate.removePrefix(\"a plate of \"))   // 3. the call that can send a plate back\n    } catch (e: SentBackException) {\n        sentBack++\n        println(\"SORRY $plate came back. ${e.message}\")\n    }\n}", "lang": "kotlin",
    "alt_code": "plates(plate -> {\n    try {\n        if (plate.endsWith(\"salad\")) throw new SentBackException(\"too salty: salad\");   // 3. the diner sends it back\n        eaten.add(plate.replace(\"a plate of \", \"\"));\n    } catch (SentBackException e) {\n        sentBack++;\n        System.out.println(\"SORRY \" + plate + \" came back. \" + e.getMessage());\n    }\n});", "alt_lang": "java"},
   {"say": "Count, so that a lost plate cannot hide. The plates that were eaten, sent back and skipped must add up to the card. Run `./gradlew :flows:demo -Pmain=workbench.flows.l02.CatchWhereItFailsKt`. On the test Mac, the card of four dishes printed `eaten=[soup, roast], sent back=1, skipped=1`, and then `no plate is lost`. The Java twin (`CatchWhereItFailsJava`) printed the same numbers.",
    "code": "println(\"collect returned normally. eaten=$eaten, sent back=$sentBack, skipped=$skipped\")\ncheck(eaten.size + sentBack + skipped == card.size) { \"lost plates\" }", "lang": "kotlin",
    "alt_code": "System.out.println(\"plates returned normally. eaten=\" + eaten + \", sent back=\" + sentBack + \", skipped=\" + skipped);\nif (eaten.size() + sentBack + skipped != CARD.size()) throw new IllegalStateException(\"lost plates\");", "alt_lang": "java"}
  ]
 },
 "lab": {
  "title": "Write the checker, and predict which flows stop",
  "minutes": 15,
  "files": [f"{lab}/main/{P}/SafeToy.kt", f"{lab}/main/{P}/Cancellation.kt"],
  "run": "./gradlew :flows:test --tests 'workbench.flows.l02.*'",
  "steps": [
   "Run the tests: on the test Mac, all 14 failed. Then open `Cancellation.kt`, and write your six predictions with no run.",
   "Add `.cancellable()` in `batchIds`, and run the tests. With correct predictions, the seven tests of `CancellationTest` pass.",
   "In `SafeToy.kt`, write `safeToyFlow`: its `collect` runs the block on `SafeToyCollector(collector, currentCoroutineContext())`.",
   "Write `SafeToyCollector.emit` with the four steps of its comment. Keep the exception of `downstream.emit` in a `private var`.",
   "Run the tests two times. For each wrong prediction, name the check that the flow does not have."
  ],
  "hints": [
   "`currentCoroutineContext()` inside `emit` gives the context of the coroutine that emits. Inside `withContext(other) { emit(1) }`, that context has the element `other`.",
   "For the context check, use `fold` on the context of `emit`. Skip the element with the key `Job`, because `coroutineScope` makes a new `Job`. Compare each other element with `collectContext[element.key]` by `===`.",
   "If one test shows `[\"soup\", \"roast\"]`, check 2 is not there, or it runs after `downstream.emit`. On the test Mac, a collector with no check 2 failed two tests."
  ],
  "done_when": "All 14 tests in `SafeToyCollectorTest` and `CancellationTest` pass in two runs in sequence."
 },
 "drill": {
  "title": "The three checks from memory",
  "minutes": 5,
  "prompt": "Close this page. Write the three checks that `SafeCollector` makes for each `emit`, in the order of the source, with the exception of each check. Then write a dinner of three dishes that says sorry for a plate that comes back, and serves the next dish.",
  "answer": {"lang": "kotlin", "src": "// 1. ensureActive(): CancellationException, if the coroutine of the collector is cancelled\n// 2. an earlier emit threw: IllegalStateException, \"Flow exception transparency is violated\"\n// 3. the context of emit is not the context of collect: IllegalStateException, \"Flow invariant is violated\"\n\nval plates = flow {\n    for (dish in dinner) emit(dish)              // no try around emit\n}\n\nplates.collect { dish ->\n    try {\n        eat(eaten, dish)                         // the call that can send a plate back\n    } catch (e: SentBackException) {\n        println(\"SORRY $dish came back. ${e.message}\")\n    }\n}",
             "alt": {"lang": "java", "title": "Java equivalent", "src": "// Java has no SafeCollector. The push flow written by hand has no checks, so the same rule is yours to keep:\n// catch inside the code of the diner, and not around the call of the diner.\nstatic void plates(Consumer<String> diner) {\n    for (String dish : DINNER) diner.accept(dish);   // no try around the call\n}\n\nplates(dish -> {\n    try {\n        eat(eaten, dish);                            // the call that can send a plate back\n    } catch (SentBackException e) {\n        System.out.println(\"SORRY \" + dish + \" came back. \" + e.getMessage());\n    }\n});"}}
 },
 "recap": [
  "`flow { }` gives your block a `SafeCollector`, which stands before your collector and checks each `emit`.",
  "The checks, in the order of the source: the coroutine is active, no earlier `emit` threw, and the context is the context of `collect`.",
  "The context check compares each element except the `Job`: `withContext(CoroutineName(\"other\"))` failed on the same thread.",
  "`map`, `filter`, `take`, `flowOf` and `asFlow()` use `unsafeFlow`, with no checks. `cancellable()` puts the cancel check back.",
  "`take` and `first` stop the producer with an `AbortFlowException` that goes back through `emit`. Only its owner catches it.",
  "A `catch` around `emit` takes the exceptions of the collector and the stop of `take`: 1,000 `emit` calls for one value."
 ],
 "quiz": [
  {"q": "A collector collects `flow { emit(1); withContext(CoroutineName(\"tasting\")) { emit(2) } }`. No thread changes. What does the collector get?",
   "options": ["1 and 2, because the check is only about the dispatcher", "1, and then `collect` throws `Flow invariant is violated`", "Nothing, because the check runs before the first `emit`", "1 and 2, and then `collect` throws"],
   "answer": 1,
   "why": "The context check compares each element except the `Job`, and the name is an element. The third block of `ThreeChecks` printed `eat soup on thread main`, then `inside withContext on thread main`, and then `collect threw IllegalStateException: Flow invariant is violated:`. The first `emit` was in the context of the collector, so it passed."},
  {"q": "A collector cancels its own coroutine at the value 3, and does not suspend. Which flow gives it 4 and 5 also?",
   "options": ["`flow { for (i in 1..5) emit(i) }`", "`(1..5).asFlow().cancellable()`", "`(1..5).asFlow().map { it }`", "`(1..5).asFlow().transform { emit(it) }`"],
   "answer": 2,
   "why": "`asFlow()` and `map` use `unsafeFlow`, so no code calls `ensureActive()` between two values. `CancelTable` printed `[1, 2, 3, 4, 5]` for that row. `flow { }` and `transform { }` have a `SafeCollector`, and `cancellable()` adds the check: those three rows printed `[1, 2, 3]`."},
  {"q": "A producer loops over 1,000 values with `try { emit(x) } catch (e: Exception) { log(e) }`. The code collects it with `take(1)`. How many `emit` calls does the producer make?",
   "options": ["1", "2", "1,000", "The loop does not end"],
   "answer": 2,
   "why": "`take(1)` throws an `AbortFlowException` through the first `emit`, and the `catch` takes it. `SafeCollector` then refuses each of the next 999 calls, and the `catch` takes each refusal. `PoliteLoop` printed `emit calls=1000, warnings=1000`. With `try` and `finally` and no `catch`, it printed `emit calls=1`."},
  {"q": "A `flow { }` calls `emit(\"roast\")` in a `catch` block, after the collector threw a `SentBackException` for the salad. `collect` throws an exception. Which one?",
   "options": ["The `SentBackException` of the collector", "An `IllegalStateException` with the `SentBackException` as its `cause`", "An `IllegalStateException` with `cause=null`: the first exception is only text in the message", "A `CancellationException`"],
   "answer": 2,
   "why": "The third block of `TransparencyTrap` printed `collect threw IllegalStateException. cause=null suppressed=[]`. The message has the text of the first exception, `SentBackException: too salty: salad`, but the object is lost. So a `catch (e: SentBackException)` at the caller does not get it."},
  {"q": "The lesson on a flow from scratch built a toy flow with no checks. The loop with `try` and `catch` around `emit` runs on that toy flow, and the diner throws for the salad. Which dishes does the diner eat?",
   "options": ["Only the soup", "The soup and the roast", "The soup, the salad and the roast", "No dish, because `collect` throws"],
   "answer": 1,
   "why": "The toy builder runs the block with your collector as the receiver, and nothing keeps the first exception. The second block of `TransparencyTrap` printed `eaten=[soup, roast]` with one `SORRY` line. `Only the soup` is the result of `flow { }`, where `SafeCollector` refuses the `emit` after an exception.",
   "from": "flow-01"}
 ],
 "flashcards": [
  {"front": "Which object does the block of `flow { }` get as its receiver?", "back": "A `SafeCollector` that holds your collector and the context of the coroutine that collects."},
  {"front": "Which three checks does `SafeCollector.emit` make, in the order of the source?", "back": "The coroutine is active (`ensureActive()`). No earlier `emit` threw. The context of `emit` is the context of `collect`."},
  {"front": "Which message do you get for `emit` after an exception of the collector?", "back": "`IllegalStateException: Flow exception transparency is violated`, with `cause=null`."},
  {"front": "Does `withContext(CoroutineName(\"x\")) { emit(1) }` pass in `flow { }`?", "back": "No. It throws `Flow invariant is violated`: the check compares each element of the context except the `Job`."},
  {"front": "Which builder do `map`, `take`, `flowOf` and `asFlow()` use?", "back": "The internal `unsafeFlow`, with no `SafeCollector`. So they do not call `ensureActive()` between two values."},
  {"front": "What does `cancellable()` do?", "back": "It calls `ensureActive()` before each `emit`. On a flow from `flow { }`, it returns the same object."},
  {"front": "How does `take(2)` stop the producer?", "back": "Its collector throws an `AbortFlowException` after value 2. The exception goes back through `emit`, and `take` catches it by its owner marker."}
 ],
 "terms": [
  {"term": "SafeCollector", "plain": "The checker that `flow { }` puts before your collector. Each `emit` of the block goes through it."},
  {"term": "Exception transparency", "plain": "The rule that a flow does not hide an exception of the downstream, and does not emit after one."},
  {"term": "Context preservation", "plain": "The rule that `emit` runs in the context of the coroutine that collects."},
  {"term": "Coroutine context", "plain": "The set of elements that a coroutine carries: the dispatcher, the name and the `Job`."},
  {"term": "unsafeFlow", "plain": "The internal builder of the library with no checks. `map`, `take`, `flowOf` and `asFlow()` use it."},
  {"term": "cancellable()", "plain": "An operator that calls `ensureActive()` before each `emit`."},
  {"term": "AbortFlowException", "plain": "The `CancellationException` that `take` and `first` throw to stop the producer. It holds its owner."}
 ],
 "explain_back": {
  "prompt": "A colleague says: \"I put a try and catch around emit, so one bad element cannot stop my flow.\" Tell the colleague what that `catch` takes, and where to put it.",
  "answer": "The collector runs inside `emit`, so that `catch` takes each exception of the collector, and not only the errors of your code. After the first one, `SafeCollector` refuses each `emit` that follows, and your `catch` takes each refusal. So the collector gets no more values, and `collect` returns with no exception. The `catch` also takes the `AbortFlowException` of `take` and `first`, and then your loop does not stop. Put a `catch` around the work that can fail, before `emit`. If the collector can fail and the flow must go on, put the `catch` inside the collector. A `finally` block around `emit` is correct."
 },
 "deeper": {
  "minutes": 8,
  "body": "Three details of [`SafeCollector`](" + SRC + "jvm/src/flow/internal/SafeCollector.kt) show why the checks cost little.\n\nThe class keeps the context of the last `emit`. It compares the contexts only if the context object is not the object of the last `emit`. A comment at that line says that the check runs one time for each flow when nothing fails.\n\nCheck 2 uses the same field. If the downstream throws, the class puts a `DownstreamExceptionContext` with the exception in that field. The next `emit` sees a different object, finds that class, and throws the transparency error. This is why `ThreeChecks` printed the message of check 2 for an `emit` that broke two rules.\n\nOn the JVM, `SafeCollector` extends `ContinuationImpl`. Its documentation gives the reason: \"to pretend it *is* a state-machine of its own `emit` method\". The same text calls the path of `emit` \"effectively garbage-free\".\n\nThe rule for the `Job` is in [`SafeCollector.common.kt`](" + SRC + "common/src/flow/internal/SafeCollector.common.kt). The function `transitiveCoroutineParent` goes from the `Job` of `emit` up through scope coroutines. If it does not arrive at the `Job` of `collect`, `emit` throws `Emission from another coroutine is detected`. `Invariants` showed the two sides: `coroutineScope` passed, and `launch` failed.\n\n`onStart`, `onCompletion` and `onEmpty` are in [`Emitters.kt`](" + SRC + "common/src/flow/operators/Emitters.kt). They use `unsafeFlow`, but they run your action with a new `SafeCollector`, because your action gets a collector. `first` is in [`Reduce.kt`](" + SRC + "common/src/flow/terminal/Reduce.kt): it uses `collectWhile`, which throws an `AbortFlowException` with its collector as the owner."
 },
 "sources": [
  {"title": "flow (kotlinx.coroutines API)", "url": DOC + "flow.html"},
  {"title": "cancellable (kotlinx.coroutines API)", "url": DOC + "cancellable.html"},
  {"title": "SafeCollector.common.kt at the tag 1.11.0 (kotlinx.coroutines source)", "url": SRC + "common/src/flow/internal/SafeCollector.common.kt"},
  {"title": "Limit.kt at the tag 1.11.0 (kotlinx.coroutines source)", "url": SRC + "common/src/flow/operators/Limit.kt"},
  {"title": "Asynchronous Flow: exception transparency (Kotlin documentation)", "url": "https://kotlinlang.org/docs/flow.html#exception-transparency"}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/flow02_stage.py)
from flow02_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/flow-02.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
