"""Lesson cap3-02, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/cap3-02.py

Each result in this lesson comes from a run on the test Mac (Apple M2 Max, 12 cores, macOS 27.0.1,
OpenJDK 25.0.5, Kotlin 2.4.21). The runs are listed in brief/retrofit/cap3-02.md.
"""
import json, pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, compare, figure, flow, sequence

lab = "labs/events/src"
UNIT = "l02"
SOL = f"{lab}/solution/kotlin/workbench/events/{UNIT}"
MAIN = f"{lab}/main/kotlin/workbench/events/{UNIT}"
read = lambda p: (ROOT / p).read_text()


def demo(folder, name):
    """The code of a box: a Kotlin demo with its Java twin."""
    run = lambda c: f"./gradlew :events:demo -Pmain=workbench.events.{UNIT}.demo.{folder}.{c}"
    K, J = (f"{lab}/demo/{l}/workbench/events/{UNIT}/demo/{folder}" for l in ("kotlin", "java"))
    return {"lang": "kotlin", "title": f"{name}.kt", "src": read(f"{K}/{name}.kt"), "run": run(f"{name}Kt"), "file": f"{K}/{name}.kt",
            "alt": {"lang": "java", "title": f"{name}Java.java", "src": read(f"{J}/{name}Java.java"), "run": run(f"{name}Java"),
                    "file": f"{J}/{name}Java.java"}}


def pair(kotlin, java):
    """A Kotlin fence and its Java twin, side by side, as the validator expects."""
    return f"```kotlin\n{kotlin}\n```\n\n```java\n{java}\n```"


def same_as(path, snippet):
    """A typed snippet must agree with the lab file: each of its code lines is a line of that file."""
    strip = lambda line: re.sub(r"\s+", " ", line.split("//")[0]).strip()
    have = {strip(l) for l in read(path).splitlines()}
    for line in snippet.splitlines():
        assert not strip(line) or strip(line) in have, f"not in {path}: {line}"
    return snippet


# the stage: the lesson in steps, at the top of the page (brief/gen/cap302_stage.py)
from cap302_stage import STAGE
def write(record):
    record["stage"] = STAGE
    out = ROOT / f"content/lessons/{record['id']}.json"
    out.write_text(json.dumps(record, indent=1, ensure_ascii=False) + "\n")
    print(out)


# ------------------------------------------------------------------ part 1: dispatch
S0 = """Deliver each event to the handlers of its class, and then to the handlers of each wider type. A bus that looks only at the class forgets most of them.

A bus is the object between the code that has an event and the handlers that want it. One side calls `publish(event)`. The other side calls `subscribe(type, handler)` before that. Neither side knows the other.

At Pedal Post, three handlers subscribe. The load board wants each `ParcelCollected`. The log of the insurance wants each `Handover`. The tracking page wants each `ParcelEvent`. Then a rider scans PP-7781 as collected.

The simple bus keeps a map from a class to a list of handlers, and it looks up `event::class`. On the test Mac, `DispatchDemo` printed this:

```text
exact class only:      [load]
walking supertypes:    [load, handovers, tracking]
```

In the first line, two handlers hear nothing. Why? No object has the class `ParcelEvent`, because it is an interface. So the list under that key is never used. Nothing fails, and the tracking page stays empty.

The second bus makes a list of keys for each event class. The first key is the class itself. Then come its supertypes that are events, the nearest first:

```kotlin
for (key in dispatchKeys(event.javaClass)) {       // ParcelCollected, Handover, ParcelEvent
    for (handler in registry[key] ?: continue) handler.handle(event)
}
```

```java
for (Class<?> key : dispatchKeys(event.getClass())) {       // ParcelCollected, Handover, ParcelEvent
    for (Handler<ParcelEvent> handler : registry.getOrDefault(key, List.of())) handler.handle(event);
}
```

These are the dispatch keys. They depend only on the class, and a class does not change. So the bus finds them one time for each class and keeps them in a map.

The order is now a rule of the bus. The most specific handlers run first. Two handlers under the same key run in the order in which they subscribed.

Next action: run the box below, and write the keys of a `ParcelDelivered` before you look."""


def keys_panel(walk):
    def draw(s, x, y):
        s.card(x + 70, y, 180, 46, "publish()", "peach", sub="a ParcelCollected")
        rows = (("ParcelCollected", "load"), ("Handover", "handovers"), ("ParcelEvent", "tracking"))
        for i, (k, h) in enumerate(rows):
            yy = y + 78 + i * 62
            hit = walk or i == 0
            if i == 0 or walk:
                s.line(x + 84, yy - 26 if i == 0 else yy - 12, x + 84, yy - 5, "ln", True)
            s.card(x + 4, yy, 160, 46, k, ("acc" if i == 1 and walk else "sky") if hit else "stone", sub=f"key {i + 1}" if hit else "no lookup")
            if hit:
                s.line(x + 168, yy + 23, x + 197, yy + 23, "ln", True)
            s.card(x + 202, yy, 114, 46, h, "mint" if hit else "stone", sub="runs" if hit else "silent")
    return draw


_a0 = ("Two panels with one published ParcelCollected and three handlers. Left, the bus looks up only the class ParcelCollected, and only the handler load runs. "
       "Right, the bus looks up ParcelCollected, then Handover, then ParcelEvent, and the handlers load, handovers and tracking run in this order.")
_A0, _B0 = ("Exact class only", keys_panel(False)), ("Class, then supertypes", keys_panel(True))
FIG0 = figure("With the supertypes as keys, all three handlers hear the scan", "One event of the class `ParcelCollected`, and one handler under each type.",
              compare(_a0, 256, _A0, _B0), compare(_a0, 256, _A0, _B0, wide=False),
              "Left: the first line of `DispatchDemo`. Right: the second line, and the bus of the lab.")

# ------------------------------------------------------------------ part 2: in
S1 = f"""Declare the handler type with `in`. Then a handler of all events fits each subscription.

The tracking page has one handler, and it can take any event:

{pair('val tracking = Handler<ParcelEvent> { println("tracking ${it.parcelId} (${it::class.simpleName})") }',
      'Handler<ParcelEvent> tracking = e -> System.out.println("tracking " + e.parcelId() + " (" + e.getClass().getSimpleName() + ")");')}

Can you subscribe it under `ParcelCollected`? It can take any event, so it can take a collection. But the compiler must know that this is safe. The word `in` tells it:

{pair('''fun interface Handler<in E : ParcelEvent> {
    fun handle(event: E)
}''', '''@FunctionalInterface
interface Handler<E extends ParcelEvent> {
    void handle(E event);
}''')}

`in` is a promise: the type `E` goes only into the handler, and never out of it. With this promise, `Handler<ParcelEvent>` is a subtype of `Handler<ParcelCollected>`. Without the word, the same line is an error:

```text
Argument type mismatch: actual type is 'Handler<ParcelEvent>', but 'Handler<ParcelCollected>' was expected.
```

The rule has a direction. These are the results of the compiler:

| You have | The bus wants | Result |
|---|---|---|
| A handler of `ParcelEvent` | A handler of `ParcelCollected` | Compiles |
| A handler of `ParcelCollected` | A handler of `ParcelEvent` | Error |

The second row must fail. The load board reads `grams`, and a `DeliveryFailed` has no grams.

Java has no `in` at the declaration. There, each method writes `Handler<? super E>` in its parameter. `kotlinc` does that for you. `VarianceDemo` prints the Java signature of the Kotlin `subscribe`, and its last parameter is a `Handler<? super E>`.

How does the bus store handlers of different types in one list? It puts an adapter around each of them: a `Handler<ParcelEvent>` that casts the event and passes it on.

{pair("val adapter = Handler<ParcelEvent> { event -> handler.handle(type.cast(event)) }",
      "Handler<ParcelEvent> adapter = event -> handler.handle(type.cast(event));")}

The cast cannot fail while the keys are correct. If the keys have a bug, it fails at once, in the bus.

Next action: do the steps of the box below. Say the reason for each error before you read it."""

# ------------------------------------------------------------------ part 3: the handle
S2 = """Return a handle from `subscribe`, and close it when the handler is not necessary. If nobody closes it, the bus calls dead handlers for each event.

Riders log in and log out. Each login makes a `RiderScreen`, and the screen subscribes in its constructor. At logout, the app drops the screen. Is it gone?

No. The bus has a list, the list has the handler, and the handler has the screen. So the garbage collector cannot remove it. `LapsedDemo` lets 1,000 riders log in and out. Then one rider logs in, and one event arrives:

```text
no screen closed:      one event calls 1,001 handlers
each screen closed:    one event calls     1 handlers
```

The first line is a bug with a name: the lapsed listener. The memory grows with each login. The work of each event grows too, and 1,000 screens that nobody can see count their lines.

The cure is an object that removes exactly one handler:

```kotlin
fun interface Subscription : AutoCloseable {
    override fun close()
}

// the end of subscribe:
handlers += adapter
return Subscription { handlers.remove(adapter) }
```

```java
interface Subscription extends AutoCloseable {
    @Override void close();                           // no checked exception
}

// the end of subscribe:
handlers.add(adapter);
return () -> handlers.remove(adapter);
```

Why a handle, and not a method `unsubscribe(handler)`? The bus stores the adapter, and the caller does not have it. The handle has it. It is also an `AutoCloseable`, so `use` in Kotlin and `try` in Java can close it.

To close it two times is safe. The second `remove` finds nothing and returns `false`.

Who closes the handle? The object that subscribed. `RiderScreen` keeps its handle in a field, and its own `close()` closes it. A handler that lives as long as the program needs no close.

Next action: run the box below, and then close only some of the screens."""

# ------------------------------------------------------------------ part 4: isolation
S3 = """Put a `try` around each handler call, not around the full loop. Then one bad handler does not stop the others.

The load board is down, and its handler throws. After it in the list is the handler that sends a text to the sender. Does the text go out?

```kotlin
for (handler in registry[key] ?: continue) {
    called++
    try {
        handler.handle(event)
    } catch (e: Exception) {
        onError.onError(event, e)              // report it, and continue with the next handler
    }
}
```

```java
for (Handler<ParcelEvent> handler : registry.getOrDefault(key, List.of())) {
    called++;
    try {
        handler.handle(event);
    } catch (Exception e) {
        onError.onError(event, e);             // report it, and continue with the next handler
    }
}
```

`IsolationDemo` sends two scans through a bus with no `try`, and through this one:

```text
CopyOnWriteArrayList, no isolation:
  welcome text, once
  publish threw java.lang.IllegalStateException: load board is down
CopyOnWriteArrayList, isolated:
  welcome text, once
  (error handler: load board is down)
  text to sender: PP-7781 is on its way
  (error handler: load board is down)
  text to sender: PP-7782 is on its way
```

With no `try`, the exception goes through `publish` to the code that read the scan. That code did nothing wrong, and it cannot repair the load board. The text did not go out, and the second scan was never published.

With the `try`, the failure goes to one place: the `ErrorHandler` of the bus. The program decides there what a failure means. It can count it, write it, or keep the event for a second attempt.

Do not leave this block empty. A caught exception that nobody reports is worse than a crash, because you do not see it.

Why `Exception` and not `Throwable`? An `OutOfMemoryError` is not a problem of one handler. It goes up, and the program can stop.

Next action: run the box below, and look for the line `text to sender` in each of the three parts."""


def iso_panel(isolated):
    def draw(s, x, y):
        s.card(x + 4, y, 130, 46, "Welcome", "mint", sub="runs")
        s.card(x + 4, y + 68, 130, 46, "Load board", "peach", sub="throws")
        s.card(x + 4, y + 136, 130, 46, "Text", "mint" if isolated else "stone", sub="runs" if isolated else "never called")
        s.line(x + 69, y + 50, x + 69, y + 63, "ln", True)
        if isolated:
            s.line(x + 69, y + 118, x + 69, y + 131, "ln", True)
        s.line(x + 138, y + 91, x + 177, y + 91, "ln", True)
        s.card(x + 182, y + 68, 134, 46, "onError" if isolated else "The caller", "acc" if isolated else "stone", sub="gets the report" if isolated else "gets the error")
    return draw


_a3 = ("Two panels with three handlers in a column. Left, no try: the welcome handler runs, the load board throws, the error goes to the caller, and the text handler is never called. "
       "Right, a try for each handler: the load board throws, onError gets the report, and the text handler runs.")
_A3, _B3 = ("No try in the loop", iso_panel(False)), ("A try for each handler", iso_panel(True))
FIG3 = figure("With a try for each handler, the text goes out after the failure", "One scan and three handlers. The second handler throws.",
              compare(_a3, 190, _A3, _B3), compare(_a3, 190, _A3, _B3, wide=False), "The second and the third part of `IsolationDemo`.")

# ------------------------------------------------------------------ part 5: snapshot
S4 = """Keep the handlers in a `CopyOnWriteArrayList`. Then a handler can remove itself while the bus is in the loop.

Pedal Post sends a welcome text one time, at the first scan. So that handler closes its own subscription when it runs. Now the list changes, and the bus still walks over it.

The first part of `IsolationDemo` uses an `ArrayList`. It ended with this:

```text
ArrayList, no isolation:
  welcome text, once
  publish threw java.util.ConcurrentModificationException
```

There is only one thread here. The name of the exception is about two things at the same time: a loop and a change. The iterator of an `ArrayList` sees that the list changed, and it stops.

A `CopyOnWriteArrayList` never changes its array. Each `add` and each `remove` makes a new array, and the list then points to the new one. A loop that started before keeps the old array. It walks over a snapshot.

This gives three results:

1. A handler can close its own subscription, or the subscription of a different handler.
2. Eight threads can publish with no lock, because they only read.
3. A handler that you close during a delivery can still get that one event. It was in the snapshot.

The third result is not a bug of the list, but your handler must accept it. If it uses a closed file after its `close()`, it fails.

What does it cost? Each `subscribe` copies the array. A program publishes thousands of times and subscribes a few times, so the cost is at the correct place. For a list that changes as frequently as you read it, choose a different structure.

The map around the lists is a `ConcurrentHashMap`. Its `computeIfAbsent` makes the list of a key one time, also if two threads subscribe at the same moment.

Next action: in the lab file `Bus.kt`, find the line with `CopyOnWriteArrayList`, and say who reads the list and who changes it."""


def snap_panel(cow):
    def draw(s, x, y):
        s.card(x + 60, y, 200, 46, "The loop of publish", "peach", sub="at the first handler")
        s.line(x + 160, y + 50, x + 160, y + 67, "ln", True)
        if cow:
            s.rect(x + 2, y + 72, 316, 48, "card acc")
        for i, n in enumerate(("welcome", "load", "text")):
            s.card(x + 10 + i * 102, y + 78, 96, 36, n, "sky" if cow else "stone")
        s.text(x + 160, y + 138, "the old array, not changed" if cow else "one array: the remove changes it", "cap")
        if cow:
            for i, n in enumerate(("load", "text")):
                s.card(x + 57 + i * 106, y + 152, 100, 36, n, "mint")
            s.text(x + 160, y + 208, "the new array, for the publish after this", "cap")
        else:
            s.card(x + 40, y + 148, 240, 46, "The iterator stops", "stone", sub="it throws an exception")
    return draw


_a4 = ("Two panels with the loop of publish and an array of three handlers. Left, an ArrayList: the first handler removes itself from the one array, and the iterator throws an exception. "
       "Right, a CopyOnWriteArrayList: the loop keeps the old array with three handlers, and a new array has the two handlers that are left.")
_A4, _B4 = ("ArrayList", snap_panel(False)), ("CopyOnWriteArrayList", snap_panel(True))
FIG4 = figure("The loop keeps the old array, and the change goes into a new one", "The welcome handler removes itself while the loop is at its place.",
              compare(_a4, 216, _A4, _B4), compare(_a4, 216, _A4, _B4, wide=False), "Left: the first part of `IsolationDemo`. Right: the two other parts.")

# ------------------------------------------------------------------ part 6: the chain
S5 = """Put the work that each event needs one time into a chain around the delivery. The first link of the list is the outer one, so the order is part of the behavior.

Some work is not for one handler. Write each event to the log. Drop a scan that the scanner sent two times. A link of the chain is a middleware. It gets the event and the rest of the chain:

```kotlin
fun interface Middleware { fun intercept(event: ParcelEvent, next: Next): Int }

// in DropDuplicates:
if (seen.add(event)) next.proceed(event) else 0       // 0: no handler was called
```

```java
@FunctionalInterface interface Middleware { int intercept(ParcelEvent event, Next next); }

// in DropDuplicates:
return seen.add(event) ? next.proceed(event) : 0;     // 0: no handler was called
```

A link has three choices. It calls `next`, it returns 0 and stops the event, or it does work before and after the call.

The bus builds the chain one time, in its constructor. `foldRight` starts with the delivery and puts the last link around it, then the link before that:

```kotlin
private val pipeline: Next = middleware.toList()
    .foldRight(Next(::deliver)) { m, next -> Next { event -> m.intercept(event, next) } }
```

```java
Next next = this::deliver;
for (Middleware m : List.copyOf(middleware).reversed()) {   // reversed(): JDK 21
    Next rest = next;
    next = event -> m.intercept(event, rest);
}
this.pipeline = next;
```

`ChainDemo` has the links outer log, drop, inner log. It publishes the same scan two times. The second time, it printed only this:

```text
outer > PP-7781
outer < PP-7781: 0 handler(s)
```

The outer log is in front of the drop, so it sees the repeat. The inner log is behind it and sees nothing. Do you want to count the repeats? Put the log first. Do you want a quiet log? Put the drop first.

Why does the code use `add` and not `contains` followed by `add`? Two threads can have the same scan. Both can ask `contains` before one of them adds. On a concurrent set, `add` is one step, and only one thread gets `true`.

Next action: run the box below, and then change the order of the first two links."""

_l5 = ("A sequence with four parties: publish, outer log, drop duplicates and deliver. First scan: publish calls the outer log, the log calls the drop, the drop calls deliver, and the number 1 comes back through all. "
       "The same scan again: the drop returns 0, and deliver is not called.")
_p5 = [("publish", "peach"), ("Log", "sky"), ("Drop", "sky"), ("Deliver", "mint")]
_r5 = [("note", 0, ("first scan", "scan 1"), "stone"), ("call", 0, 1, "event"), ("call", 1, 2, "event"), ("call", 2, 3, "event"), ("reply", 3, 2, "1"), ("reply", 2, 1, "1"), ("reply", 1, 0, "1"),
       ("note", 0, ("same scan again", "scan 2"), "stone"), ("call", 0, 1, "event"), ("call", 1, 2, "event"), ("reply*", 2, 1, "0"), ("reply", 1, 0, "0")]
FIG5 = figure("The second link answers 0, so the repeat never gets to the delivery", "One scan, published two times. Each link calls the link to its right.",
              sequence(_l5, _p5, _r5), sequence(_l5, _p5, _r5, wide=False),
              "A number is the count of the called handlers. The log is the outer log of `ChainDemo`, which also has an inner log between the drop and the delivery.")

# ------------------------------------------------------------------ part 7: the decorator
S6 = """Put work for one handler into a wrapper around that handler. The chain sees only the full delivery.

Publishing is slow today. Which handler is the cause? A link of the chain can measure, but it measures all handlers together. `TimingDemo` has a load board that needs 2 ms and a text handler that needs 300 ms:

```text
a link of the chain:
  publish    302 ms
a wrapper around each handler:
  load         2 ms
  texts      300 ms
  publish    302 ms
```

The wrapper is a decorator. It has the same interface as the handler, so the bus sees no difference:

```kotlin
fun <E : ParcelEvent> Handler<E>.timed(name: String): Handler<E> {
    val inner = this
    return Handler { event ->
        val start = clock
        try { inner.handle(event) } finally { println("  %-10s %3d ms".format(name, clock - start)) }
    }
}
```

```java
static <E> Handler<E> timed(Handler<E> inner, String name) {
    return event -> {
        long start = clock;
        try { inner.handle(event); } finally { System.out.printf("  %-10s %3d ms%n", name, clock - start); }
    };
}
```

The `finally` is important. A handler that throws also needed time. The exception still goes to the bus, and the bus reports it.

The times are not from a real clock. The demo has a clock that only moves when `work` moves it. So the output is the same on each computer. The lab does this too: its `Ticker` is an interface, and the tests give a false one.

Choose the place with one question: is the work for each event, or for one handler?

| Work | Place |
|---|---|
| Write each event to the log | Chain |
| Drop a repeated scan | Chain |
| Measure the text handler | Wrapper |
| Try the text handler again after a failure | Wrapper |

The sum of 302 ms shows one more fact. This bus is synchronous: `publish` calls the handlers one after another, on the thread of the caller. So one slow handler makes each `publish` slow. "Go deeper" has the way out.

Next action: run the box below, and then wrap only the load board."""


def place_panel(wrapper):
    def draw(s, x, y):
        s.rect(x + 4, y, 312, 136, "card stone")
        s.text(x + 160, y + 24, "publish: 302 ms", "lbl")
        for i, (n, t) in enumerate((("load", "2 ms"), ("texts", "300 ms"))):
            cx = x + 20 + i * 146
            if wrapper:
                s.rect(cx, y + 40, 134, 84, "card acc" if i else "card sky")
                s.text(cx + 67, y + 60, t, "lbl on-acc" if i else "lbl")
                s.card(cx + 14, y + 72, 106, 40, n, "mint")
            else:
                s.card(cx + 14, y + 62, 106, 40, n, "mint")
    return draw


_a6 = ("Two panels. Left, one frame around the two handlers load and texts, with one time: 302 ms. "
       "Right, a wrapper around each handler: load has 2 ms and texts has 300 ms.")
_A6, _B6 = ("A link of the chain", place_panel(False)), ("A wrapper for each handler", place_panel(True))
FIG6 = figure("Only the wrapper shows which handler is slow", "The same two handlers, measured at two places.",
              compare(_a6, 142, _A6, _B6), compare(_a6, 142, _A6, _B6, wide=False), "The times are from `TimingDemo`, on its test clock.")

KOT = """fun interface Handler<in E : ParcelEvent> { fun handle(event: E) }
fun interface Next { fun proceed(event: ParcelEvent): Int }
fun interface Middleware { fun intercept(event: ParcelEvent, next: Next): Int }

class EventBus(
    middleware: List<Middleware> = emptyList(),
    private val onError: ErrorHandler = ErrorHandler.PRINT,
) {
    private val registry = ConcurrentHashMap<KClass<*>, CopyOnWriteArrayList<Handler<ParcelEvent>>>()
    private val keyCache = ConcurrentHashMap<Class<*>, List<KClass<*>>>()
    private val pipeline: Next = middleware.toList()
        .foldRight(Next(::deliver)) { m, next -> Next { event -> m.intercept(event, next) } }

    fun <E : ParcelEvent> subscribe(type: KClass<E>, handler: Handler<E>): Subscription {
        val adapter = Handler<ParcelEvent> { event -> handler.handle(type.cast(event)) }
        val handlers = registry.computeIfAbsent(type) { CopyOnWriteArrayList() }
        handlers += adapter
        return Subscription { handlers.remove(adapter) }
    }

    inline fun <reified E : ParcelEvent> subscribe(handler: Handler<E>): Subscription = subscribe(E::class, handler)

    fun publish(event: ParcelEvent): Int = pipeline.proceed(event)

    private fun deliver(event: ParcelEvent): Int {
        var called = 0
        for (key in dispatchKeys(event.javaClass)) {
            for (handler in registry[key] ?: continue) {
                called++
                try { handler.handle(event) } catch (e: Exception) { onError.onError(event, e) }
            }
        }
        return called
    }

    private fun dispatchKeys(type: Class<*>): List<KClass<*>> = keyCache.computeIfAbsent(type) { /* the class, then its wider types */ }
}"""
JAV = """@FunctionalInterface interface Handler<E extends ParcelEvent> { void handle(E event); }
@FunctionalInterface interface ErrorHandler { void onError(ParcelEvent event, Exception error); }
@FunctionalInterface interface Next { int proceed(ParcelEvent event); }
@FunctionalInterface interface Middleware { int intercept(ParcelEvent event, Next next); }

interface Subscription extends AutoCloseable { @Override void close(); }

final class EventBus {
    private final Map<Class<?>, List<Handler<ParcelEvent>>> registry = new ConcurrentHashMap<>();
    private final Map<Class<?>, List<Class<?>>> keyCache = new ConcurrentHashMap<>();
    private final ErrorHandler onError;
    private final Next pipeline;

    EventBus(List<Middleware> middleware, ErrorHandler onError) {
        this.onError = onError;
        Next next = this::deliver;
        for (Middleware m : List.copyOf(middleware).reversed()) {   // reversed(): JDK 21
            Next rest = next;
            next = event -> m.intercept(event, rest);
        }
        this.pipeline = next;
    }

    <E extends ParcelEvent> Subscription subscribe(Class<E> type, Handler<? super E> handler) {
        Handler<ParcelEvent> adapter = event -> handler.handle(type.cast(event));
        List<Handler<ParcelEvent>> handlers = registry.computeIfAbsent(type, t -> new CopyOnWriteArrayList<>());
        handlers.add(adapter);
        return () -> handlers.remove(adapter);
    }

    int publish(ParcelEvent event) { return pipeline.proceed(event); }

    private int deliver(ParcelEvent event) {
        int called = 0;
        for (Class<?> key : keyCache.computeIfAbsent(event.getClass(), EventBus::dispatchKeys)) {
            for (Handler<ParcelEvent> h : registry.getOrDefault(key, List.of())) {
                called++;
                try { h.handle(event); } catch (Exception e) { onError.onError(event, e); }
            }
        }
        return called;
    }

    private static List<Class<?>> dispatchKeys(Class<?> type) { /* the class, then its wider types */ }
}"""

write({
 "id": "cap3-02", "format": 2, "title": "A typed event bus", "minutes": 70,
 "goal": "By the end, you can build a bus that gives each event to the handlers of its class and of each wider type. You can keep a bad handler away from the others, and choose between a chain and a wrapper for extra work.",
 "before": [
  {"id": "gen-05", "idea": "`in` says that a type only takes values of `E`. Then a handler of a wide type fits where a handler of a narrow type is necessary."},
  {"id": "pat-08", "idea": "An observer subscribes, and the subject calls it. A handle removes it again."},
  {"id": "pat-09", "idea": "In a chain of responsibility, each link passes the request on or stops it."}
 ],
 "warmup": {
  "q": "A bus keeps its handlers in a map, and it looks up `event::class`. You subscribe a tracking handler under `ParcelEvent::class` and publish a `ParcelCollected`. How many times does the handler run?",
  "options": ["One time, because a collection is a parcel event", "Never, because no object has the class `ParcelEvent`",
              "It does not compile, because `ParcelEvent` is an interface", "Two times, for the class and for the interface"],
  "answer": 1,
  "why": "The lookup uses the exact class of the object, and that is `ParcelCollected`. The subscription itself compiles, because `ParcelEvent::class` is a correct `KClass<ParcelEvent>`. `DispatchDemo` prints `[load]` for this bus, so the tracking handler heard nothing."
 },
 "sections": [
  {"h": "Deliver to the class, then to the wider types", "body": S0, "figure": FIG0,
   "try": {"title": "Find the keys of an event", "minutes": 4,
    "steps": ["Run `DispatchDemo`. Compare the two lists, and read the two lines with the keys.",
              "In `main`, put `bus.subscribe(Handover::class) { ran += \"insurance\" }` before the line with `publish`. Write the new order, and run it again.",
              "Change the published event to `ParcelDelivered`. Who runs now?"],
    "code": demo("dispatch", "DispatchDemo"),
    "expect": "After step 2, the list is `[load, handovers, insurance, tracking]`. The new handler is last in its key, but before the wider key. After step 3, `load` is not in the list, and the bus with the exact class prints `[]`."}},
  {"h": "Let a wide handler fit a narrow place", "body": S1,
   "no_figure": "The part is about what the compiler accepts: two rows with a yes or a no. The text has them as a table.",
   "refs": [{"title": "Calling Kotlin from Java: variant generics (Kotlin documentation)", "url": "https://kotlinlang.org/docs/java-to-kotlin-interop.html#variant-generics", "kind": "docs"}],
   "try": {"title": "Remove the word in", "minutes": 5,
    "steps": ["Run `VarianceDemo`, and look at the end of the last line.",
              "Delete the word `in`, and run it again. Count the errors. Put the word back.",
              "Remove the comment marks from the line with `tooWide`, and run it. Then put them back.",
              "In the Java twin, change `Handler<? super E>` to `Handler<E>` in `subscribe`, and run it."],
    "code": demo("variance", "VarianceDemo"),
    "expect": "Without `in`, there are two errors: one for `subscribe`, one for `forCollections`. `tooWide` gives one error, in the other direction. `javac` says that `subscribe` `cannot be applied to given types`."}},
  {"h": "Give each subscription a handle", "body": S2,
   "no_figure": "The proof is two numbers, 1,001 and 1, and the text has them as the output of a run.",
   "try": {"title": "Leave some screens open", "minutes": 4,
    "steps": ["Run `LapsedDemo`.",
              "Change `if (close)` to `if (close && it % 10 != 0)`. Now one screen of ten stays open.",
              "Write the number that you expect in the second line, and run it again."],
    "code": demo("lapsed", "LapsedDemo"),
    "expect": "The second line changes from 1 to 101: the rider of now and 100 screens that nobody closed. A leak with 10% of the screens looks small, and it still grows each day. In the Java twin, the variable is `i` and not `it`."}},
  {"h": "Keep one failure away from the others", "body": S3, "figure": FIG3,
   "try": {"title": "Make the catch too narrow", "minutes": 4,
    "steps": ["Run `IsolationDemo`. For each of the three parts, write how many texts to the sender went out.",
              "In `publish`, change `catch (e: Exception)` to `catch (e: IllegalArgumentException)`.",
              "Run it again, and look at the third part. Then put `Exception` back."],
    "code": demo("isolation", "IsolationDemo"),
    "expect": "The texts are 0, 0 and 2. With the narrow catch, the third part ends with `publish threw java.lang.IllegalStateException: load board is down`, and no text goes out. You do not know which exceptions a handler of a different team throws."}},
  {"h": "Let a handler leave during the loop", "body": S4, "figure": FIG4,
   "refs": [{"title": "CopyOnWriteArrayList (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/concurrent/CopyOnWriteArrayList.html", "kind": "docs"}]},
  {"h": "Put work for each event into a chain", "body": S5, "figure": FIG5,
   "try": {"title": "Change the order of the links", "minutes": 4,
    "steps": ["Run `ChainDemo`, and follow the first scan in and out.",
              "Put `dropDuplicates()` in front of `logging(\"outer\")`. Write what the second scan prints now.",
              "Run it again, and compare."],
    "code": demo("chain", "ChainDemo"),
    "expect": "After the change, the second scan prints nothing. The drop is the outer link, and it returns 0 before a log runs. The lines of the first scan are the same as before."}},
  {"h": "Put work for one handler into a wrapper", "body": S6, "figure": FIG6,
   "try": {"title": "Find the slow handler", "minutes": 3,
    "steps": ["Run `TimingDemo`. Read the three lines of the second part.",
              "Remove `.timed(\"texts\")` and keep the wrapper of the load board. Say which lines stay.",
              "Run it again. How do you find the time of the text handler now?"],
    "code": demo("timing", "TimingDemo"),
    "expect": "The lines `load 2 ms` and `publish 302 ms` stay. You can only subtract, and that works only with two handlers. In the Java twin, remove the call of `timed` around `texts`."}}
 ],
 "analogy": "A depot has a board with bells. Each bell has a label: \"collected\", \"all handovers\", \"all events\". A person puts their name on the list of a bell. For one collected parcel, the clerk rings the bell \"collected\", then \"all handovers\", then \"all events\". If one person on a list falls, the clerk writes it down and goes to the next name.\n\nThe picture breaks at this point: people hear a bell at the same time. This bus calls one handler, waits for it, and then calls the next one.",
 "in_your_world": "Spring has `ApplicationEventPublisher`, and a web page has `addEventListener`. Each of them answers the questions of this lesson. Which types does a listener get? What occurs when a listener throws? Who removes it?\n\nLook for a call of `addListener` or `subscribe` in your code whose result nobody uses. Then look for a loop over listeners with no `try` in it.",
 "mistake": "The usual mistake is one `try` around the full loop. The code looks safe, because `publish` does not throw. But the loop ends at the first failure, and each handler after it gets nothing. Which handlers these are depends on the order of the subscriptions. Put the `try` in the loop, around one call. Then report the exception to the `ErrorHandler`, with the event.",
 "compare": {"title": "The bus in Java and in Kotlin", "java": {"title": "EventBus.java (Java 21)", "src": JAV}, "kotlin": {"title": "EventBus.kt", "src": KOT},
  "note": "The two versions have the same map, the same keys, the same adapter, the same chain and the same `try`.\n\nThree things are different. Java writes `Handler<? super E>` in the method, and Kotlin writes `in` one time in the interface. Kotlin has default values for the constructor. And Kotlin has a second `subscribe` with a `reified` type, so a Kotlin caller writes `bus.subscribe<ParcelCollected> { ... }` with no class. The lesson \"An API for Kotlin and Java callers\" gives Java callers the same comfort."},
 "worked": {"title": "Send a text for each delivery", "steps": [
  {"say": "The receiver gets a text when the parcel is at the door. That is one handler for one type. Which key do you choose? `ParcelDelivered`, the most specific one. So the handler never sees a collection. Keep the handle.",
   "code": "val texts = Handler<ParcelDelivered> { sms.send(it.parcelId, \"your parcel is at your door\") }\nval textsSubscription = bus.subscribe<ParcelDelivered>(texts)", "lang": "kotlin", "alt_lang": "java",
   "alt_code": "Handler<ParcelDelivered> texts = e -> sms.send(e.parcelId(), \"your parcel is at your door\");\nSubscription textsSubscription = bus.subscribe(ParcelDelivered.class, texts);"},
  {"say": "The text service fails sometimes. The bus keeps the failure away from the load board. But what does a failure mean for this program? Here, the error handler counts it and keeps the event for a second attempt.",
   "code": "val bus = EventBus(\n    middleware = listOf(DropDuplicates()),\n    onError = ErrorHandler { event, error ->\n        failures.incrementAndGet()\n        tryAgainLater += event to error.toString()\n    },\n)", "lang": "kotlin", "alt_lang": "java",
   "alt_code": "ErrorHandler onError = (event, error) -> {\n    failures.incrementAndGet();\n    tryAgainLater.add(Map.entry(event, error.toString()));\n};\nEventBus bus = new EventBus(List.of(new DropDuplicates()), onError);"},
  {"say": "A scanner with a weak signal sends a scan two times. Nobody wants two texts. Is the drop a wrapper around `texts`? No. The load board also counts the weight two times. The work is for each event, so it goes into the chain, in front of the log.",
   "code": "middleware = listOf(DropDuplicates(), logging)     // the log never sees a repeat", "lang": "kotlin", "alt_lang": "java",
   "alt_code": "List<Middleware> middleware = List.of(new DropDuplicates(), logging);   // the log never sees a repeat"},
  {"say": "How long does a text take? That is a question about one handler, so it is a wrapper. Wrap the handler when you subscribe it. The bus, the chain and the other handlers do not change.",
   "code": "bus.subscribe<ParcelDelivered>(texts.timed(\"texts\", timings))", "lang": "kotlin", "alt_lang": "java",
   "alt_code": "bus.subscribe(ParcelDelivered.class, timed(texts, \"texts\", timings));"}
 ]},
 "lab": {"title": "Build the bus, its chain and its wrapper", "minutes": 20,
  "files": [f"{MAIN}/Bus.kt", f"{MAIN}/Middlewares.kt", f"{MAIN}/Timing.kt"],
  "run": "./gradlew :events:test --tests 'workbench.events.l02.*'",
  "steps": [
   "Run the tests: all sixteen fail. In `Bus.kt`, do TODO 1: add one word to `Handler`. Two tests pass.",
   "Do TODO 2 and 3: `subscribe` stores an adapter and returns its handle, and `deliver` calls, counts and reports. Ten tests pass.",
   "Do TODO 4 and 5: build the chain with `foldRight`, and write the `reified` `subscribe` in one line. Twelve tests pass. Do not change `Callers.kt`, because the tests use it.",
   "Do TODO 6 in `Middlewares.kt` and TODO 7 in `Timing.kt`. All sixteen pass.",
   "Run the tests two more times. Three of them use eight threads, and a race does not show itself in each run."
  ],
  "hints": [
   "`registry.computeIfAbsent(type) { CopyOnWriteArrayList() }` gives you the list of a key. Keep it in a variable for the handle.",
   "`for (handler in registry[key] ?: continue)` skips a key with no handlers.",
   "In `timed`, write `val inner = this` before the `Handler { ... }`. Call `inner.handle(event)` in a `try`, and record the time in `finally`."
  ],
  "done_when": "All sixteen tests in `BusTest` pass, three runs in a row."},
 "drill": {"title": "Write the delivery from memory", "minutes": 5,
  "prompt": "Close this page and the lab. Write `deliver(event)`: the keys, the handlers in order, a count, and one `try` for each call. Then write the chain. Last, answer this question: with the links log, drop, does the log show a repeated scan?",
  "answer": {"lang": "kotlin", "src": """private fun deliver(event: ParcelEvent): Int {
    var called = 0
    for (key in dispatchKeys(event.javaClass)) {
        for (handler in registry[key] ?: continue) {        // a snapshot
            called++
            try {
                handler.handle(event)
            } catch (e: Exception) {
                onError.onError(event, e)
            }
        }
    }
    return called
}

private val pipeline: Next = middleware.toList()
    .foldRight(Next(::deliver)) { m, next -> Next { event -> m.intercept(event, next) } }

// Yes: the log is the outer link, so it runs before the drop.""",
   "alt": {"lang": "java", "src": """private int deliver(ParcelEvent event) {
    int called = 0;
    for (Class<?> key : dispatchKeys(event.getClass())) {
        for (Handler<ParcelEvent> handler : registry.getOrDefault(key, List.of())) {
            called++;
            try {
                handler.handle(event);
            } catch (Exception e) {
                onError.onError(event, e);
            }
        }
    }
    return called;
}

Next next = this::deliver;
for (int i = middleware.size() - 1; i >= 0; i--) {
    Middleware m = middleware.get(i);
    Next rest = next;
    next = event -> m.intercept(event, rest);
}
this.pipeline = next;

// Yes: the log is the outer link, so it runs before the drop."""}}},
 "recap": [
  "The dispatch keys of an event are its class and then its wider types, the nearest first.",
  "A handler only takes events, so it is `Handler<in E>`. A handler of all events then fits each subscription.",
  "`subscribe` returns a handle. If nobody closes it, the bus keeps the handler and calls it for each event.",
  "One `try` for each call keeps a failure away from the other handlers, and the `ErrorHandler` gets the report.",
  "A `CopyOnWriteArrayList` gives each loop a snapshot, so a handler can remove itself.",
  "Work for each event goes into the chain, where the order counts. Work for one handler goes into a wrapper."
 ],
 "quiz": [
  {"q": "`Handler` is declared with `in`. You have `tracking: Handler<ParcelEvent>` and `load: Handler<ParcelCollected>`. Which line compiles?",
   "options": ["`val h: Handler<ParcelEvent> = load`", "`val h: Handler<Handover> = load`", "`val h: Handler<ParcelCollected> = tracking`", "`val h: Handler<ParcelDelivered> = load`"],
   "answer": 2, "why": "A handler that takes any event can take a collection. The three other lines give `load` an event that it cannot read, so the compiler refuses them.", "from": "gen-05"},
  {"q": "A `RiderScreen` subscribes in its constructor, and nobody closes its handle. What is true after 1,000 logins and logouts?",
   "options": ["The garbage collector removed the old screens", "Each event still calls all old screens, and they stay in memory", "The bus throws, because its list is full", "Only the newest screen gets the events"],
   "answer": 1, "why": "The bus holds the handler, and the handler holds the screen. So the garbage collector can reach each of them and keeps them. `LapsedDemo` counted 1,001 handlers for one event.", "from": "pat-08"},
  {"q": "The links of the chain are `dropDuplicates()` and then `logging(\"log\")`. The scanner sends the same scan again. What does the log show for the repeat?",
   "options": ["Nothing", "One line with 0 handlers", "One line with 1 handler", "Two lines, one for each scan"],
   "answer": 0, "why": "The first link of the list is the outer one. It returns 0 and does not call `next`, so no link behind it runs. With the log first, you see a line that ends in 0.", "from": "pat-09"},
  {"q": "`inline fun <reified E : ParcelEvent> subscribe(handler: Handler<E>)` stores the handler in a list. Why does it compile with no `noinline`?",
   "options": ["`reified` makes each parameter `noinline`", "The compiler never makes a member of a class inline", "The compiler adds `noinline` when the code stores a lambda", "`Handler` is an interface and not a function type"],
   "answer": 3, "why": "`inline` puts the body of a lambda into the caller only for a parameter with a function type, such as `(E) -> Unit`. A `Handler` is an object, and code can store an object.", "from": "kt-01"},
  {"q": "The subscriptions are, in this order: tracking under `ParcelEvent`, handovers under `Handover`, load under `ParcelCollected`. You publish a `ParcelDelivered`. Who runs, and in which order?",
   "options": ["Tracking, handovers", "Handovers, tracking", "Tracking, handovers, load", "Only handovers"],
   "answer": 1, "why": "The keys are `ParcelDelivered`, `Handover`, `ParcelEvent`. The first key has no handler. The order of the subscriptions counts only in one key. `load` is under a different class, so it never hears a delivery."}
 ],
 "flashcards": [
  {"front": "Why does a bus with the key `event::class` never call a handler of `ParcelEvent`?", "back": "No object has an interface as its class. The bus must also look up each wider type."},
  {"front": "In which order does this bus call the handlers?", "back": "The class of the event first, then each wider type, the nearest first. In one key, in the order of the subscriptions."},
  {"front": "What does `in` do for `Handler<in E>`?", "back": "It makes `Handler<ParcelEvent>` a subtype of `Handler<ParcelCollected>`. Java sees `Handler<? super E>`."},
  {"front": "What is a lapsed listener?", "back": "A handler that nobody removed. The bus keeps it in memory and calls it for each event."},
  {"front": "Why is the list of handlers a `CopyOnWriteArrayList`?", "back": "A loop walks over a snapshot. So a handler can remove itself, and threads can publish with no lock."},
  {"front": "Chain or wrapper: measure one handler?", "back": "Wrapper. A link of the chain measures all handlers of the event together."},
  {"front": "Why `seen.add(event)` and not `contains` and then `add`?", "back": "`add` on a concurrent set is one step. With two steps, two threads can pass the same event."}
 ],
 "terms": [
  {"term": "Event bus", "plain": "The object that takes each published event and calls the handlers that subscribed."},
  {"term": "Dispatch keys", "plain": "The types that the bus looks up for one event: its class, and then its wider types."},
  {"term": "Adapter", "plain": "A small object around a handler, so that handlers of different types fit into one list."},
  {"term": "Lapsed listener", "plain": "A handler that nobody removed, so the bus still keeps it and calls it."},
  {"term": "Middleware", "plain": "One link of the chain around the delivery. It passes the event on or stops it."},
  {"term": "Decorator", "plain": "An object around one handler, with the same interface and some extra work."}
 ],
 "explain_back": {"prompt": "A rider collects a parcel, and the program calls `publish`. Tell a colleague each step until the number comes back.",
  "answer": "The event goes into the chain. The first link drops it if the scanner sent it before, and returns 0. The last link calls the delivery. The delivery gets the keys of the class: `ParcelCollected`, `Handover`, `ParcelEvent`. For each key, it walks over a snapshot of the list, so a handler can remove itself. Each call has its own `try`. If a handler throws, the error handler gets the report, and the next handler runs. The number of calls goes back through the chain to the caller. All this occurs on the thread of the caller."},
 "deeper": {"minutes": 4, "body": "What do you do about a slow handler? Give its work to a different thread. The bus can have an `Executor`, and `deliver` submits each call and does not wait.\n\nTwo things change then. The caller gets no answer about failures, so the `ErrorHandler` is the only place that sees them. And the order is gone. Two scans of one parcel can run on two threads at the same time, and the delivery can be before the collection.\n\nFor the load board, the order of one parcel is important. A usual solution is a fixed number of lanes, each with one thread. The hash of the parcel id chooses the lane, so all events of a parcel are in one lane. Give each lane a queue with a limit. With no limit, a slow handler fills the memory.\n\nSome buses hold their handlers with weak references, so the garbage collector can remove a forgotten handler. Is that better than a handle? No. The old handler runs until the collector comes, and nobody knows when. A handle that the owner must close is clear.\n\nThis bus uses a `KClass` as the key. That is correct, because no event has a type parameter. An `Envelope<ParcelCollected>` and an `Envelope<ParcelBooked>` have the same class, so they get the same key. The lesson \"KClass, Class and type tokens\" has the way to keep the full type."},
 "sources": [
  {"title": "Generics: in, out, where (Kotlin documentation)", "url": "https://kotlinlang.org/docs/generics.html"},
  {"title": "Calling Kotlin from Java (Kotlin documentation)", "url": "https://kotlinlang.org/docs/java-to-kotlin-interop.html"},
  {"title": "Functional (SAM) interfaces (Kotlin documentation)", "url": "https://kotlinlang.org/docs/fun-interfaces.html"},
  {"title": "CopyOnWriteArrayList (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/concurrent/CopyOnWriteArrayList.html"}
 ]
})
