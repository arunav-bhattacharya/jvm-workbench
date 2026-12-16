"""Lesson flow-01, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/flow-01.py

Each number and each output in this lesson comes from a run of a lab demo on the test Mac (Apple M2 Max,
12 cores, macOS 27.0, OpenJDK 25.0.5, Kotlin 2.4.21, kotlinx.coroutines 1.11.0). The runs are listed in
brief/retrofit/flow-01.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, compare, figure, sequence

lab = "labs/flows/src"
P = "kotlin/workbench/flows/l01"
J = "java/workbench/flows/l01"
read = lambda p: (ROOT / p).read_text()
run = lambda cls: f"./gradlew :flows:demo -Pmain=workbench.flows.l01.{cls}"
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
def cols(heads, rows, label, wide, arrows=False, h=46):
    """Two columns with the same rows. rows: pairs of (text, small text or None, hue). arrows: each column is a sequence."""
    gap = 16 if arrows else 10
    n = len(rows)
    if wide:
        s = Svg(700, 24 + n * (h + gap) - gap + 6, label)
        for j, x in enumerate((50, 370)):
            s.text(x + 140, 15, heads[j], "cap sm mute")
            for i, row in enumerate(rows):
                text, sub, hue = row[j]
                y = 24 + i * (h + gap)
                s.card(x, y, 280, h, text, hue, sub=sub)
                if arrows and i < n - 1:
                    s.line(x + 140, y + h + 2, x + 140, y + h + gap - 3, "ln", head=True)
        return s.svg()
    block = 22 + n * (h + gap) - gap + 14
    s = Svg(340, 2 * block - 8, label)
    for j in (0, 1):
        top = j * block
        s.text(170, top + 14, heads[j], "cap sm mute")
        for i, row in enumerate(rows):
            text, sub, hue = row[j]
            y = top + 22 + i * (h + gap)
            s.card(20, y, 300, h, text, hue, sub=sub)
            if arrows and i < n - 1:
                s.line(170, y + h + 2, 170, y + h + gap - 3, "ln", head=True)
    return s.svg()

def lanes(rows, label, wide):
    """Two cases, one below the other: the cause, what the call does, and the result. From brief/gen/co05.py.
    rows: two lists of three (text, small text, hue). One card has the hue acc."""
    if wide:
        s = Svg(700, 136, label)
        for i, row in enumerate(rows):
            y = 10 + i * 66
            for (x, w), (text, sub, hue) in zip(((10, 206), (246, 208), (484, 206)), row):
                s.card(x, y, w, 50, text, hue, sub=sub)
            s.line(219, y + 25, 242, y + 25, "ln", head=True).line(457, y + 25, 480, y + 25, "ln", head=True)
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
K_DINNER = """val dinner = flow {
    for (dish in card) {                     // "soup", "salad", "roast"
        println("cook    $dish")
        emit(dish)
        println("emit($dish) returned")
    }
}
println("flow built")
dinner.collect { dish -> println("eat     $dish") }
println("collect returned")"""
J_DINNER = """// Java equivalent: Java has no Flow, so the cook calls the Consumer of the diner one time for each dish
static void cookDinner(List<String> card, Consumer<String> diner) {
    for (String dish : card) {
        System.out.println("cook    " + dish);
        diner.accept(dish);
        System.out.println("accept(" + dish + ") returned");
    }
}

cookDinner(card, dish -> System.out.println("eat     " + dish));"""

S0 = """`emit(dish)` returns after the collector is done with the dish. Read the code below, and write the order of its lines before you run it.

A flow is a stream of values that code gives out one at a time. `flow { }` builds a flow. Inside its block, `emit(dish)` gives one value to the code that collects. `collect { }` asks for the values: it runs the block, and its lambda gets each value.

The kitchen of this lesson has two persons. The cook is the producer: the code in `flow { }`. The diner is the collector: the code in `collect { }`.

""" + pair(K_DINNER, J_DINNER) + """

Two guesses are usual. In the first guess, the three `cook` lines come first, because `emit` puts each dish on a shelf. In the second guess, `emit(soup) returned` comes before `eat soup`, because the cook gives the bowl to the diner and goes back.

`DinnerOrder` printed this in each of three runs on the test Mac (Apple M2 Max, 12 cores, JDK 25, kotlinx.coroutines 1.11.0):

```text
flow built
cook    soup
eat     soup
emit(soup) returned
cook    salad
eat     salad
emit(salad) returned
cook    roast
eat     roast
emit(roast) returned
collect returned
```

`flow built` is the first line, so the build of the flow ran no line of the block. `eat soup` is before `emit(soup) returned`: the code of the diner ran while the call of `emit` was open. This kitchen has no shelf, so the cook cannot put a plate down.

The Java twin has no `Flow`. Its cook calls a `Consumer` one time for each dish, and `accept` returns when the diner is done. It printed the same order.

Next action: do the box below, and write your order of the 11 lines before you run the demo."""

def order(wide):
    label = ("Two orders of three lines for the soup. The guess, with a shelf: cook soup, then emit(soup) returned, then eat soup. "
             "The run of DinnerOrder: cook soup, then eat soup, then emit(soup) returned. The diner ate before emit returned.")
    rows = [(("cook soup", None, "ghost"), ("cook soup", None, "mint")),
            (("emit(soup) returned", None, "ghost"), ("eat soup", "the diner runs inside emit", "acc")),
            (("eat soup", None, "ghost"), ("emit(soup) returned", None, "mint"))]
    return cols(("The guess: emit puts the soup on a shelf", "The run: three lines of DinnerOrder"), rows, label, wide, arrows=True)

FIG0 = figure("The demo printed eat soup before emit(soup) returned: the diner ate inside the call",
              "The order of the three lines of the soup: the usual guess on the left, the output of `DinnerOrder` on the right.",
              order(True), order(False),
              "From `DinnerOrder` on the test Mac, the same output in three runs. The Java twin printed the same order with `accept(soup) returned`.")

# ------------------------------------------------------------------ part 2
K_TOY = """fun interface ToyCollector<in T> {
    suspend fun emit(value: T)
}

interface ToyFlow<out T> {
    suspend fun collect(collector: ToyCollector<T>)
}

fun <T> toyFlow(block: suspend ToyCollector<T>.() -> Unit): ToyFlow<T> =
    object : ToyFlow<T> {
        override suspend fun collect(collector: ToyCollector<T>) = collector.block()
    }"""
J_TOY = """// Java equivalent: the same two interfaces, with methods that block
interface ToyCollector<T> {
    void emit(T value);
}

interface ToyFlow<T> {
    void collect(ToyCollector<T> collector);    // one abstract method, so a lambda is a ToyFlow
}"""

S1 = """Write a flow in 12 lines: two interfaces with one suspend function each, and a builder that keeps a block.

""" + pair(K_TOY, J_TOY) + """

`ToyCollector` is the diner. It has one function, `emit`, which takes one value. `ToyFlow` is the recipe card. It has one function, `collect`, which takes a collector and gives each value to it. `in T` says that a collector only takes values. `out T` says that a flow only gives them.

The builder does one thing. `toyFlow { ... }` puts your block in an object, and returns the object. No line of the block runs. A call of `collect(collector)` runs the block with that collector as the receiver. So `emit(x)` in the block is `collector.emit(x)`: a call into the code of the diner.

`ToyFlow` builds one flow of three dishes, and collects it three times. On the test Mac, its first line was `built the flow, nothing ran yet`. Then each `collect` printed one `[producer] start` line and one `[producer] done` line: three runs of the block for three calls of `collect`.

That is the meaning of cold. A flow is a function that waits for a call, and `collect` is the call.

Each value printed the order of the dinner:

```text
  [producer] before emit(1)
  [collector] got 100
  [producer] after emit(1)
```

The Java twin has the same two interfaces with usual methods, and it printed the same lines. The difference is the wait. The Java `emit` holds its thread while the diner works. The Kotlin `emit` is a suspend call. If the diner waits in `delay`, the coroutine pauses and the thread is free, as the lesson on suspend functions measured.

Next action: do the box below, and count the `[producer] start` lines before you run the demo."""

def cold(wide):
    label = ("The object of toyFlow keeps the block, and it printed 0 lines. The first collect ran the block. The second collect ran the block "
             "again from the top, and the third collect did the same: three runs for three calls of collect.")
    kids = [("First collect: the block runs", "stone"), ("Second collect: from the top", "acc"), ("Third collect: from the top", "stone")]
    if wide:
        s = Svg(700, 152, label)
        s.card(30, 50, 270, 52, "toyFlow { ... }", "lilac", sub="keeps the block: 0 lines printed")
        for i, (text, hue) in enumerate(kids):
            y = 4 + i * 51
            s.card(400, y, 270, 42, text, hue)
            s.line(304, 76, 392, y + 21, "ln", head=True)
        return s.svg()
    s = Svg(340, 232, label)
    s.card(10, 4, 320, 52, "toyFlow { ... }", "lilac", sub="keeps the block: 0 lines printed")
    s.line(24, 60, 24, 205, "ln")
    for i, (text, hue) in enumerate(kids):
        y = 70 + i * 54
        s.card(44, y, 286, 42, text, hue)
        s.line(24, y + 21, 38, y + 21, "ln", head=True)
    return s.svg()

FIG1 = figure("The build of the flow printed nothing, and each of three collect calls ran the block from the top",
              "What `toyFlow { }` keeps, and what each call of `collect` does with it, in the demo `ToyFlow`.",
              cold(True), cold(False),
              "From `ToyFlow` on the test Mac: `built the flow, nothing ran yet` came first, and the output had three `[producer] start` lines. The same in three runs.")

# ------------------------------------------------------------------ part 3
K_STACK = """fun printStack(label: String) {
    println("$label, thread=${Thread.currentThread().name}")
    Thread.currentThread().stackTrace
        .drop(2)                                                   // getStackTrace and printStack
        .takeWhile { !it.className.startsWith("kotlinx.coroutines.DispatchedTask") }
        .forEach { println("    at ${it.className.removePrefix("workbench.flows.l01.")}.${it.methodName}") }
}

toyFlow { emit("soup") }.collect { printStack("collector got $it") }"""
J_STACK = """static void printStack(String label) {
    System.out.println(label + ", thread=" + Thread.currentThread().getName());
    StackTraceElement[] frames = Thread.currentThread().getStackTrace();
    for (int i = 2; i < frames.length; i++) {      // skip getStackTrace and printStack
        String cls = frames[i].getClassName().replace("workbench.flows.l01.", "");
        System.out.println("    at " + cls + "." + frames[i].getMethodName());
    }
}

ToyFlow<String> dinner = collector -> collector.emit("soup");
dinner.collect(value -> printStack("collector got " + value));"""

S2 = """Print the call stack inside the collector, and you see the collector on top of the producer. A call stack is the list of the calls that a thread is in, with the newest call first.

""" + pair(K_STACK, J_STACK) + """

For the toy flow, `StackDemo` printed this in each of three runs on the test Mac:

```text
collector got soup, thread=main
    at StackDemoKt$main$1$2.emit
    at StackDemoKt$main$1$2.emit
    at StackDemoKt$main$1$1.invokeSuspend
    at StackDemoKt$main$1$1.invoke
    at StackDemoKt$main$1$1.invoke
    at ToyFlowKt$toyFlow$1.collect
    at StackDemoKt$main$1.invokeSuspend
    at kotlin.coroutines.jvm.internal.BaseContinuationImpl.resumeWith
```

Read it from the bottom. `main` called `collect`. `collect` ran the block. The block called `emit`, and `emit` is your lambda. The thread is `main`, and no second thread is in the output.

What are these names? `$main$1$2` is a class that the compiler makes for a lambda. `invokeSuspend` holds the body of a suspend lambda.

The demo then prints the stack of `flow { emit("soup") }.map { it.uppercase() }` from the library. That stack has 15 lines, in the same order from the top:

1. The lambda of the collector: `StackDemoKt$main$1$5.emit`.
2. The collector of `map`: `$$inlined$map$1$2.emit`.
3. `SafeCollector.emit`.
4. The block of `flow { }`: `StackDemoKt$main$1$3.invokeSuspend`.
5. The `collect` frames, and then `main`.

Two names are new. `map` is an operator: a function that takes a flow and returns a new flow. It is an inline function, so its collector is a class in your file. `SafeCollector` is a checker that `flow { }` puts before your collector. The lesson on the three checks of `flow { }` opens it.

So a flow with no buffer is one call stack on one thread, and the collector runs inside `emit`.

The Java twin printed three frames: `lambda$main$1` is the collector, `lambda$main$0` is the body of the flow, and `main` is below them.

Next action: do the box below, and find the frame of your flow block in each of the two stacks."""

def stack(wide):
    label = ("The call stack inside the collector of the toy flow, newest call at the top. The collector lambda, the diner, is on top: "
             "StackDemoKt$main$1$2.emit. Below it is the block of toyFlow, the cook: StackDemoKt$main$1$1.invokeSuspend. Below that is "
             "ToyFlow.collect: ToyFlowKt$toyFlow$1.collect. At the bottom is main: StackDemoKt$main$1.invokeSuspend. All frames are on the thread main.")
    rows = [("The collector lambda: the diner", "StackDemoKt$main$1$2.emit", "acc"),
            ("The toyFlow block: the cook", "StackDemoKt$main$1$1.invokeSuspend", "mint"),
            ("collect of the toy flow", "ToyFlowKt$toyFlow$1.collect", "stone"),
            ("main", "StackDemoKt$main$1.invokeSuspend", "sky")]
    if wide:
        s = Svg(700, 212, label)
        for i, (text, frame, hue) in enumerate(rows):
            y = 6 + i * 52
            s.card(66, y, 290, 38, text, hue)
            s.text(376, y + 23, frame, "cap sm", "start")
            if i:
                s.line(211, y - 2, 211, y - 11, "ln", head=True)
        return s.svg()
    s = Svg(340, 260, label)
    for i, (text, frame, hue) in enumerate(rows):
        y = 4 + i * 64
        s.card(10, y, 320, 50, text, hue, sub=frame)
        if i:
            s.line(170, y - 2, 170, y - 11, "ln", head=True)
    return s.svg()

FIG2 = figure("The collector lambda was the top frame of the stack, above the flow block, on the thread main",
              "Four frames of the stack that `StackDemo` printed inside the collector of the toy flow. An arrow is a call. The newest call is at the top.",
              stack(True), stack(False),
              "From `StackDemo` on the test Mac, the same in three runs. The output has two lines for a suspend lambda (`emit` and `emit`, `invoke` and `invoke`): the figure shows one.")

# ------------------------------------------------------------------ part 4
S3 = """One fact gives the three rules of a flow: `emit` is a call into the collector.

1. A flow is cold. The block is the body of `collect`. With no `collect`, nothing runs, and two calls of `collect` are two runs.
2. A flow is sequential: one value at a time. `emit` cannot return before the code of the collector returns. So the cook cannot start the salad while the diner eats the soup.
3. A slow collector makes the producer slow. The name is backpressure: the values do not wait in memory, because the producer waits inside `emit`.

The documentation of `FlowCollector.emit` gives a limit for rule 2: the method "is not thread-safe". Do not call it from two coroutines at the same time.

How slow is the producer? `Backpressure` has a cook who needs 100 ms for each dish, and a diner who needs 300 ms. The demo runs in `runTest`, which uses virtual time: `delay` moves a test clock and does not wait. So the numbers are exact, and each run printed the same lines:

```text
  t= 100 emit 1
  t= 400 eaten  1
  t= 500 emit 2
  t= 800 eaten  2
  t= 900 emit 3
  t=1200 eaten  3
  total 1200 ms
```

The second `emit` is at 500 ms. From 100 to 400 ms, the cook was inside `emit(1)`. The toy flow and `flow { }` of the library printed the same seven lines.

Backpressure with no buffer costs time. Three dishes took 1,200 ms, because each dish costs the time of the cook plus the time of the diner. The diner alone needs 900 ms. A shelf between the two lets the cook work while the diner eats, and the lesson on `buffer` adds one.

The Java twin uses `Thread.sleep` in real time. On the test Mac, its second `emit` came at 517 to 532 ms, and the total was 1,230 to 1,246 ms in three runs. Real times change with the load of the computer.

Next action: do the box below, and write the time of `emit 3` before you run the demo."""

def clock(wide):
    label = ("A time scale from 0 to 1,200 milliseconds with two rows. The cook works from 0 to 100, from 400 to 500 and from 800 to 900. "
             "The diner eats dish 1 from 100 to 400, dish 2 from 500 to 800 and dish 3 from 900 to 1,200. While the diner eats, the cook is "
             "inside emit. The second emit is at 500 milliseconds.")
    ticks = [0, 100, 400, 500, 800, 900, 1200]
    if wide:
        s = Svg(700, 116, label)
        x = lambda ms: 74 + ms * 0.5
        s.text(x(500), 14, "the second emit: 500 ms", "cap sm mute")
        s.line(x(500), 19, x(500), 24, "ln")
        s.text(10, 42, "Cook", "lbl", "start")
        s.text(10, 74, "Diner", "lbl", "start")
        for a in (0, 400, 800):
            s.rect(x(a), 26, 50, 24, "bar mint", rx=3)
        for i, a in enumerate((100, 500, 900)):
            s.rect(x(a), 58, 150, 24, "bar " + ("acc" if i == 0 else "sky"), rx=3)
            s.text(x(a) + 75, 74.5, f"eats dish {i + 1}", "lbl" + (" on-acc" if i == 0 else ""))
        s.line(x(0), 88, x(1200), 88, "axis")
        for t in ticks:
            s.text(x(t), 106, f"{t:,}", "cap sm mute num")
        return s.svg()
    s = Svg(340, 152, label)
    x = lambda ms: 10 + ms * 320 / 1200
    s.text(10, 14, "Cook: 100 ms for each dish", "cap sm", "start")
    for a in (0, 400, 800):
        s.rect(x(a), 20, 320 / 12, 20, "bar mint", rx=3)
    s.text(10, 58, "Diner: 300 ms, inside emit", "cap sm", "start")
    for i, a in enumerate((100, 500, 900)):
        s.rect(x(a), 64, 80, 20, "bar " + ("acc" if i == 0 else "sky"), rx=3)
        s.text(x(a) + 40, 78.5, f"dish {i + 1}", "cap sm" + (" on-acc" if i == 0 else ""))
    s.line(10, 90, 330, 90, "axis")
    s.text(10, 106, "0", "cap sm mute num", "start")
    for t in ticks[1:-1]:   # two rows of numbers: 400 and 500 are 27 units apart
        s.text(x(t), 122 if t in (500, 900) else 106, str(t), "cap sm mute num")
    s.text(330, 106, "1,200", "cap sm mute num", "end")
    s.text(170, 144, "The second emit is at 500 ms.", "cap sm mute")
    return s.svg()

FIG3 = figure("The cook was inside emit(1) from 100 to 400 ms, so the second emit came at 500 ms",
              "Virtual time in milliseconds. The cook needs 100 ms for each dish, and the diner needs 300 ms to eat it.",
              clock(True), clock(False),
              "From `Backpressure` on the test Mac. The clock is the virtual clock of `runTest`, so each run gives these numbers. Three dishes took 1,200 ms.")

# ------------------------------------------------------------------ part 5
K_MAP = """fun <T, R> ToyFlow<T>.map(transform: suspend (T) -> R): ToyFlow<R> =
    toyFlow { this@map.collect { value -> emit(transform(value)) } }"""
J_MAP = """// a default method in the Java ToyFlow interface
default <R> ToyFlow<R> map(Function<T, R> transform) {
    return downstream -> this.collect(value -> downstream.emit(transform.apply(value)));
}"""

S4 = """Write `map` as a flow that collects the flow above it. Its collector calls the next `emit` with the changed value.

""" + pair(K_MAP, J_MAP) + """

Read `map` from the inside. It returns a new flow. A `collect` of that flow collects the flow above with a collector of its own. That collector calls `emit` of the collector below. `filter` is the same code with an `if` before the `emit`.

In the kitchen, the cook gives the plate to a helper. The helper adds the sauce, carries the plate to the table, and waits there. The cook waits for the helper.

The two sides of an operator have names. The upstream is all code above it, in the direction of the producer. The downstream is all code below it, in the direction of the collector.

`OperatorChain` runs a cook, a `map`, a `filter` and a diner. On the test Mac, it printed these lines for the first two values:

```text
cook    emit(1)
  map     1 -> 100
  filter  100
    diner   got 100
cook    emit(1) returned
cook    emit(2)
  map     2 -> 200
  filter  200
cook    emit(2) returned
```

Value 1 went through `map`, through `filter` and to the diner before `emit(1)` returned. Value 2 did not pass the `filter`. The diner got nothing, and `emit(2)` returned.

Each operator adds calls to the same stack. The demo counts the frames below the diner:

- The toy flow has 7 frames with no `map`, and 5 more for each `map`.
- `flow { }` of the library has 12 frames with no `map`, and 2 more for each `map`.

No queue is between two operators. A value goes down as a chain of calls, and it comes back as a chain of returns.

The Java twin printed the same order of events. Its stack had 3 frames with no `map`, and 2 more for each `map`.

Next action: do the box below, and write the lines for value 2 before you run the demo."""

def calls(wide):
    label = ("Three parties talk in turns: the cook, which is the block of flow, the helper, which is map, and the diner, which is the collector. "
             "The cook calls emit(1) on map. map changes 1 to 100, and calls emit(100) on the diner while the call of the cook is open. "
             "Then the calls return in the opposite order: first emit(100) returns to map, and then emit(1) returns to the cook.")
    return sequence(label, [(("The cook: flow { }", "flow { }"), "mint"), (("The helper: map", "map"), "sky"), (("The diner: collect", "collect"), "stone")],
                    [("call", 0, 1, "emit(1)"), ("note", 1, "1 -> 100", "lilac"), ("call*", 1, 2, "emit(100)"),
                     ("reply", 2, 1, ("emit(100) returned", "returned")), ("reply", 1, 0, ("emit(1) returned", "returned"))], wide)

FIG4 = figure("The cook's emit(1) returned only after map gave 100 to the diner",
              "The calls for value 1, from the top to the bottom. A solid line is a call, and a dashed line is its return. The cook is the upstream of `map`, and the diner is the downstream.",
              calls(True), calls(False),
              "From the first lines of `OperatorChain` on the test Mac: `cook emit(1)`, `map 1 -> 100`, `diner got 100`, and then `cook emit(1) returned`. The `filter` of the demo, between `map` and the diner, is not in the figure.")

# ------------------------------------------------------------------ part 6
K_STOP = """var eaten = 0
try {
    dinner.collect { dish ->
        println("eat     $dish")
        if (++eaten == 2) throw DinerIsFull()   // goes back through emit, into the loop of the cook
    }
} catch (e: DinerIsFull) {
    println("collect threw ${e::class.simpleName}: ${e.message}")
}"""
J_STOP = """try {
    dinner.collect(dish -> {
        System.out.println("eat     " + dish);
        if (++eaten == 2) throw new DinerIsFull();   // goes back through emit, into the loop of the cook
    });
} catch (DinerIsFull e) {
    System.out.println("collect threw " + e.getClass().getSimpleName() + ": " + e.getMessage());
}"""

S5 = """A collector that wants no more values has one tool: it throws an exception. It cannot leave the loop of the producer with `return` or `break`, because that loop is in a different function.

""" + pair(K_STOP, J_STOP) + """

`StopEarly` has a card of four dishes, and a diner who is full after two. The cook has a `finally` block around the loop. The toy flow printed this on the test Mac, the same in three runs:

```text
cook    soup
eat     soup
emit(soup) returned
cook    salad
eat     salad
cook    finally: the stove is off
collect threw DinerIsFull: no more dishes
```

The line `emit(salad) returned` is not in the output. The exception left the lambda of the diner and went back through `emit(salad)`. It ended the loop of the cook, and the `finally` block ran. Then `collect` threw the exception to its caller. The cook did not start the roast or the cake.

`take(2)` of the library uses the same path. The second block of the demo printed these last lines:

```text
cook    salad
eat     salad
cook    emit threw AbortFlowException
cook    finally: the stove is off
collect returned
```

`take` throws an `AbortFlowException` from its collector after the second value. It catches that exception around its own `collect` of the upstream. So the caller of `collect` gets a normal return. The lesson on the three checks of `flow { }` reads that code. In the lab of this lesson, you write `take` for the toy flow.

The rule for a producer: put the cleanup in `finally`, and let the exception go on. The `catch` in the demo is there only to print the name, and it throws the exception again.

The Java twin printed the same seven lines for the toy flow. A `Stream` of the JDK with `limit(2)` also took two dishes of four: its `peek` printed `cook soup` and `cook salad` only.

Next action: do the box below, and write the lines that you expect after `eat salad`."""

def stop(wide):
    label = ("Two cases of a diner who is full after two of four dishes. In the toy flow, the diner throws DinerIsFull, emit(salad) throws in the cook, "
             "the finally block runs, and collect throws DinerIsFull to its caller. With take(2) of the library, take throws AbortFlowException, "
             "emit(salad) throws in the cook, the finally block runs, and collect returns with no exception.")
    rows = [[("The diner throws", "DinerIsFull, after dish 2", "sky"), ("emit(salad) throws", "the finally block runs", "acc"),
             ("collect throws", "DinerIsFull", "stone")],
            [("take(2) throws", "AbortFlowException", "sky"), ("emit(salad) throws", "the finally block runs", "stone"),
             ("collect returns", "take caught its exception", "mint")]]
    return lanes(rows, label, wide)

FIG5 = figure("The exception of the diner went back through emit(salad): the cook stopped, and its finally block ran",
              "The path of the exception in `StopEarly`: the toy flow in the first row, and `take(2)` of the library in the second row.",
              stop(True), stop(False),
              "From `StopEarly` on the test Mac, the same in three runs. In the two blocks, `emit(salad) returned` did not print, and the cook did not start dish 3.")

# ------------------------------------------------------------------ part 7
K_REAL = """public interface Flow<out T> {
    public suspend fun collect(collector: FlowCollector<T>)
}

public fun interface FlowCollector<in T> {
    public suspend fun emit(value: T)
}"""
J_REAL = """// Java equivalent: java.util.concurrent.Flow, the Reactive Streams interfaces of the JDK (shortened)
interface Publisher<T>  { void subscribe(Subscriber<? super T> subscriber); }
interface Subscription  { void request(long n); void cancel(); }
interface Subscriber<T> {
    void onSubscribe(Subscription subscription);
    void onNext(T item);
    void onError(Throwable throwable);
    void onComplete();
}"""

S6 = """The two interfaces of the library have the form of the toy. This is their code in kotlinx.coroutines 1.11.0:

""" + pair(K_REAL, J_REAL) + """

Only `FlowCollector` is a `fun interface`: an interface with one abstract method, which a lambda can become. `flow.collect { v -> ... }` uses that, and the compiler makes a `FlowCollector` from your lambda.

`Flow` is a usual interface. With the Kotlin 2.4.21 compiler, the line `val f: Flow<Int> = Flow { it.emit(1) }` fails:

```text
error: interface 'interface Flow<out T> : Any' does not have constructors.
```

The documentation of `Flow` gives the reason. The interface "is not stable for inheritance in 3rd party libraries", because a later version can add methods. Build a flow with `flow { }`.

How near is the toy to the library? `RealFlow` puts a toy flow in an `object : Flow<T>` with one line of code. The `map` and the `toList` of the library ran on that object, and the output was `[SOUP, SALAD, ROAST]`.

But a `Flow` that you write as an object has no checks. `flow { }` puts a checker, `SafeCollector`, before your collector. `OperatorChain` shows it as frames: 12 frames below the diner for `flow { }`, and 7 for the toy. The lesson on the three checks of `flow { }` shows what the checker stops.

Java has `java.util.concurrent.Flow` in the JDK, and it works in the opposite direction. The subscriber asks: it calls `request(n)`, and the publisher sends at most `n` items.

In `RealFlowJava`, a publisher of three dishes cooked nothing after `subscribe`. `request(1)` cooked the soup, and `request(5)` cooked the two dishes that were left. A Kotlin flow needs no `request`, because the producer cannot go on while `emit` is open.

Next action: do the box below, and write the line that `RealFlowJava` prints directly after `subscribe`."""

def real(wide):
    label = ("The way of one value in the toy and in the library. The toy: emit of the block calls the collector of the diner directly, with 7 frames below the diner. The library: emit of the block calls SafeCollector, "
             "and SafeCollector calls the collector of the diner, with 12 frames below the diner.")
    def draw(lib):
        def d(s, x, y):
            s.card(x + 40, y, 240, 46, "flow { }" if lib else "toyFlow { }", "mint", sub="emit(value)")
            if lib:
                s.line(x + 160, y + 49, x + 160, y + 68, "ln", True)
                s.card(x + 40, y + 74, 240, 46, "SafeCollector", "acc", sub="makes the checks")
                s.line(x + 160, y + 123, x + 160, y + 142, "ln", True)
            else:
                s.line(x + 160, y + 49, x + 160, y + 142, "ln", True)
            s.card(x + 40, y + 148, 240, 46, "The diner", "sky", sub="the lambda of collect")
            n = 12 if lib else 7
            s.text(x + 16, y + 222, f"{n} frames below the diner", "cap", "start")
            for i in range(n):
                s.rect(x + 16 + i * 24, y + 232, 20, 16, "bar stone", rx=3)
        return d
    return compare(label, 252, ("The toy of this lesson", draw(False)), ("kotlinx.coroutines 1.11.0", draw(True)), wide)

FIG6 = figure("The library has the same two functions, and flow { } adds a checker: 12 frames below the diner, where the toy has 7",
              "The way of one value from `emit` to the collector. A small box at the bottom is one frame of the stack below the collector, with no operator.",
              real(True), real(False),
              "The frames are from the lines `0 map` of `OperatorChain` on the test Mac. The place of the checker is from the source of kotlinx.coroutines 1.11.0.")

# ------------------------------------------------------------------ the record
DOC_FLOW = "https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-core/kotlinx.coroutines.flow/-flow/"
DOC_COLLECTOR = "https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-core/kotlinx.coroutines.flow/-flow-collector/"
DOC_JDK = "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/concurrent/Flow.html"
L = {
 "id": "flow-01",
 "format": 2,
 "title": "A flow from scratch: two interfaces and a function call",
 "minutes": 75,
 "goal": "By the end, you can build a flow from two interfaces, and read the call stack of a collector. You can say from that stack why a flow is cold, gives one value at a time, and has the speed of its collector.",
 "before": [
  {"id": "co-07", "idea": "A flow from `flow { }` is cold: the build runs no code, and the body runs from the top for each collector."},
  {"id": "co-01", "idea": "`delay` pauses the coroutine and frees the thread, and `Thread.sleep` holds the thread."},
  {"id": "co-10", "idea": "`runTest` runs on a virtual clock, so a `delay` takes no real time and the times are exact."}
 ],
 "warmup": {
  "q": "A flow cooks one dish in 100 ms and then emits it. The collector needs 300 ms to eat each dish. The flow has no buffer. At which time is the second `emit` call?",
  "options": ["At 200 ms: the cook goes on while the diner eats", "At 300 ms: the two sides work at the same time", "At 400 ms: directly after the first dish is eaten", "At 500 ms: the first dish is eaten at 400 ms"],
  "answer": 3,
  "why": "`Backpressure` printed `emit 2` at 500 ms of virtual time, in each run on the test Mac. `emit(1)` starts at 100 ms and returns when the diner is done, at 400 ms. Then the cook needs 100 ms for the second dish. The answer 200 ms needs a queue behind `emit`, and a flow with no buffer has none."
 },
 "sections": [
  {"h": "Predict the order: `emit` returns after the diner is done", "body": S0, "figure": FIG0,
   "refs": [{"title": "Asynchronous Flow (Kotlin documentation)", "url": "https://kotlinlang.org/docs/coroutines-flow.html", "kind": "read"}],
   "try": {"title": "Predict, then serve the dinner", "minutes": 3,
    "steps": ["Write your order of the 11 lines on paper.",
              "Run the command of the box from the `labs` folder, and compare.",
              "Run the Java twin, and compare the two outputs line for line."],
    "code": demo("DinnerOrder"),
    "expect": "`flow built` is the first line. Then each dish prints `cook`, `eat` and `emit(...) returned`, in that order, and the last line is `collect returned`. The output was the same in three runs on the test Mac.\n\nThe Java twin starts with `cook ready`. Each dish prints `cook`, `eat` and `accept(...) returned`, and the last line is `cookDinner returned`."}},
  {"h": "A flow from scratch: two interfaces and a builder", "body": S1, "figure": FIG1,
   "refs": [{"title": "Flow (kotlinx.coroutines API)", "url": DOC_FLOW, "kind": "docs"}],
   "try": {"title": "Build a flow, and collect it three times", "minutes": 4,
    "steps": ["Read `ToyFlow.kt`: two interfaces, the builder, a toy `map` and a `main`. Write the number of `[producer] start` lines.",
              "Run the command of the box. Find the line `built the flow, nothing ran yet`.",
              "Read the third collect, which has two `map` calls. Check its three values in the output.",
              "Run the Java twin."],
    "code": demo("ToyFlow"),
    "expect": "The output has three `[producer] start` lines, one for each `collect`, and none before the line `built the flow, nothing ran yet`. The first collect prints `got 100`, `got 200` and `got 300`. The second prints 1, 2 and 3. The third prints 4, 6 and 8: each value goes through the two maps before the producer makes the next value. The Java twin printed the same lines. The output was the same in three runs on the test Mac."}},
  {"h": "The collector runs inside `emit`: read the stack", "body": S2, "figure": FIG2,
   "refs": [{"title": "FlowCollector (kotlinx.coroutines API)", "url": DOC_COLLECTOR, "kind": "docs"}],
   "try": {"title": "Print the stack inside the collector", "minutes": 4,
    "steps": ["Run the command of the box.",
              "In the first stack, find the frame of the flow block, and the frame where `main` called `collect`.",
              "In the second stack, find `SafeCollector.emit` and the two frames of `map`.",
              "Run the Java twin, and find the lambda that called `emit`."],
    "code": demo("StackDemo"),
    "expect": "Each stack starts with `thread=main`. The first stack has 8 lines below it. Your lambda (`StackDemoKt$main$1$2.emit`) is at the top, and the flow block (`$main$1$1.invokeSuspend`) is below it. Then come `ToyFlowKt$toyFlow$1.collect` and `StackDemoKt$main$1.invokeSuspend`. The second stack has 15 lines. `map` gives it two frames: `$$inlined$map$1$2.emit` near the top, and `$$inlined$map$1.collect` near the bottom.\n\nThe Java twin prints three frames: `lambda$main$1`, `lambda$main$0` and `main`. The output was the same in three runs on the test Mac. Other versions of Kotlin can give the lambda classes other numbers."}},
  {"h": "Cold, one at a time, slowed by the diner: three rules from one call", "body": S3, "figure": FIG3,
   "refs": [{"title": "FlowCollector.emit (kotlinx.coroutines API)", "url": DOC_COLLECTOR + "emit.html", "kind": "docs"}],
   "try": {"title": "Time the cook on a virtual clock", "minutes": 4,
    "steps": ["Read `Backpressure.kt`, and write the time of `emit 3`.",
              "Run the command of the box.",
              "Add `-Pargs='100 50'` to the command: a diner of 50 ms. Write the time of `emit 2` first, and then run it.",
              "Run the Java twin, which uses `Thread.sleep` in real time."],
    "code": demo("Backpressure"),
    "expect": "`emit 3` is at 900 ms, and the total is 1,200 ms, for the toy flow and for `flow { }`. With `100 50`, `emit 2` is at 250 ms (100 + 50 + 100), and the total is 450 ms. These numbers are virtual time, so they are the same in each run.\n\nThe Java twin runs in real time. On the test Mac, its `emit 2` came at 517 to 532 ms, and the total was 1,230 to 1,246 ms. With `100 50`: `emit 2` at 270 to 280 ms, and a total of 488 to 508 ms. Your times can be different."}},
  {"h": "An operator is a collector inside a collector", "body": S4, "figure": FIG4,
   "refs": [{"title": "map (kotlinx.coroutines API)", "url": "https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-core/kotlinx.coroutines.flow/map.html", "kind": "docs"}],
   "try": {"title": "Send three values through map and filter", "minutes": 4,
    "steps": ["Read the first block of `OperatorChain.kt`. Write the lines for value 2, which does not pass the `filter`.",
              "Run the command of the box, and compare.",
              "Read the two frame counts, and find the number of frames that one `map` adds.",
              "Run the Java twin."],
    "code": demo("OperatorChain"),
    "expect": "For value 2, the output has `cook emit(2)`, `map 2 -> 200`, `filter 200` and `cook emit(2) returned`, with no `diner` line. Values 1 and 3 reach the diner before their `emit` returns.\n\nOn the test Mac, the toy flow had 7, 12, 17 and 22 frames with 0 to 3 `map` calls. `flow { }` of the library had 12, 14, 16 and 18 frames. The Java twin had 3, 5, 7 and 9 frames. The output was the same in three runs. A different version of Kotlin or of the library can give other frame counts."}},
  {"h": "A collector stops the producer with an exception", "body": S5, "figure": FIG5,
   "refs": [{"title": "take (kotlinx.coroutines API)", "url": "https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-core/kotlinx.coroutines.flow/take.html", "kind": "docs"}],
   "try": {"title": "Stop the cook after two dishes", "minutes": 3,
    "steps": ["Read `StopEarly.kt`, and write the lines that you expect after `eat salad` in the first block.",
              "Run the command of the box, and compare.",
              "Compare the last line of each block: `collect threw` and `collect returned`.",
              "Run the Java twin, and read its block with `limit(2)`."],
    "code": demo("StopEarly"),
    "expect": "In the first block, `eat salad` is followed by `cook finally: the stove is off` and `collect threw DinerIsFull: no more dishes`. In the second block, it is followed by `cook emit threw AbortFlowException`, the `finally` line and `collect returned`. No block prints `emit(salad) returned`, `cook roast` or `cook cake`. The output was the same in three runs on the test Mac.\n\nThe Java twin prints the same first block. Its `limit(2)` block prints `cook` and `eat` for the soup and the salad, and then `forEach returned`."}},
  {"h": "The real `Flow` has the same two functions", "body": S6, "figure": FIG6,
   "refs": [{"title": "Flow.kt at the tag 1.11.0 (kotlinx.coroutines source)", "url": "https://github.com/Kotlin/kotlinx.coroutines/blob/1.11.0/kotlinx-coroutines-core/common/src/flow/Flow.kt", "kind": "read"},
            {"title": "java.util.concurrent.Flow (Java SE 25 API)", "url": DOC_JDK, "kind": "docs"}],
   "try": {"title": "Use the toy as a real flow", "minutes": 4,
    "steps": ["Read `RealFlow.kt`: a `FlowCollector` from a lambda, and the function `asFlow`.",
              "Run the command of the box.",
              "Run the Java twin, and find the line that follows `subscribe`.",
              "Optional: add `val f: Flow<Int> = Flow { it.emit(1) }` to `main`, run the demo, read the error, and remove the line."],
    "code": demo("RealFlow"),
    "expect": "The first block prints the order of the dinner: `cook`, `eat` and `emit(...) returned` for each dish. The second block prints `[SOUP, SALAD, ROAST]`.\n\nThe Java twin prints `subscribed, and no dish is cooked` first. After `request(1)`, it cooks and serves the soup. After `request(5)`, it cooks the salad and the roast, and prints `dinner is over`. The output was the same in three runs on the test Mac.\n\nThe optional line does not compile. The Kotlin 2.4.21 compiler prints `interface 'interface Flow<out T> : Any' does not have constructors`."}}
 ],
 "analogy": "A cook makes a dinner of three dishes from a recipe card. The card cooks nothing: the cook starts when a diner sits down. This kitchen has no counter and no shelf. So the cook carries each plate to the table, and stands there while the diner eats. When the plate is empty, the cook goes back and starts the next dish. A helper who adds a sauce stands between the two, carries the plate on, and also waits at the table.\n\nThe picture breaks at the wait. A real cook who stands at the table is lost to the kitchen. A coroutine that waits in `delay` holds no thread, so only this one dinner waits.",
 "in_your_world": "You meet this in each service that returns a `Flow`: a repository that reads rows, or a client that reads a stream of events. The code of your `collect` block runs inside the `emit` of that source. If your block writes each row to a slow store, the source reads the next row only after the write. A log line or a timer around `emit` then shows the time of your block, and not the time of the source. When a stack trace of a flow has 40 frames, read it from the bottom. Each operator is one `collect` frame there, and one `emit` frame near the top.",
 "mistake": "The usual mistake is the picture of a queue: `emit` puts the value somewhere, and the producer goes on. It shows when a person puts a timer around `emit`, reads 300 ms, and makes the producer faster. In `EmitTimer`, that timer showed 300 ms for a cook who needs 100 ms: it measured the diner. Measure the work of the producer before the `emit` call. If the producer must go on while the collector works, add a buffer with an operator, as the lesson on `buffer` shows.",
 "compare": {
  "title": "The toy flow in Java and in Kotlin",
  "java": {"title": "ToyFlowJava.java (shortened)", "src": "interface ToyCollector<T> {\n    void emit(T value);                      // blocks its thread while the collector works\n}\n\ninterface ToyFlow<T> {\n    void collect(ToyCollector<T> collector);\n\n    default <R> ToyFlow<R> map(Function<T, R> transform) {\n        return downstream -> this.collect(value -> downstream.emit(transform.apply(value)));\n    }\n}\n\nToyFlow<Integer> dishes = collector -> {     // a lambda is a ToyFlow\n    for (int id = 1; id <= 3; id++) collector.emit(id);\n};"},
  "kotlin": {"title": "ToyFlow.kt (shortened)", "src": "fun interface ToyCollector<in T> {\n    suspend fun emit(value: T)               // pauses the coroutine while the collector waits\n}\n\ninterface ToyFlow<out T> {\n    suspend fun collect(collector: ToyCollector<T>)\n}\n\nfun <T> toyFlow(block: suspend ToyCollector<T>.() -> Unit): ToyFlow<T> =\n    object : ToyFlow<T> {\n        override suspend fun collect(collector: ToyCollector<T>) = collector.block()\n    }\n\nfun <T, R> ToyFlow<T>.map(transform: suspend (T) -> R): ToyFlow<R> =\n    toyFlow { this@map.collect { value -> emit(transform(value)) } }"},
  "note": "The two versions have the same two interfaces and the same `map`, and `ToyFlow` and its Java twin printed the same lines.\n\nThe difference is below the calls. The Java `emit` holds a thread while the collector works: `BackpressureJava` used `Thread.sleep`, and its thread did nothing else for 1,230 to 1,246 ms. The Kotlin `emit` is a suspend function, so a collector in `delay` holds no thread.\n\nJava lets a lambda be each interface with one abstract method, so a lambda is a `ToyFlow`. Kotlin needs `fun interface` for that, and the real `Flow` does not have it. Kotlin also puts the variance on the interface (`out T`, `in T`). Java writes `? super T` at each use."
 },
 "worked": {
  "title": "Find what a timer around `emit` measures",
  "steps": [
   {"say": "The cook wants to know the time of each dish, and puts a timer around `emit`. The timer says 300 ms, and the cook plans to buy a faster stove. Before that, write a toy operator that measures the same thing. It has the form of `map`: it collects the flow above, and it wraps the call of the next `emit`.",
    "code": "fun <T> ToyFlow<T>.timeDownstream(clock: TimeSource, record: (value: T, took: Duration) -> Unit): ToyFlow<T> =\n    toyFlow {\n        this@timeDownstream.collect { value ->\n            val mark = clock.markNow()        // 1. start the clock\n            emit(value)                       // 2. each operator below, and the collector\n            record(value, mark.elapsedNow())  // 3. stop it when the downstream returns\n        }\n    }", "lang": "kotlin",
    "alt_code": "// a default method in the Java ToyFlow interface\ndefault ToyFlow<T> timeDownstream(BiConsumer<T, Long> record) {\n    return downstream -> this.collect(value -> {\n        long start = System.nanoTime();                                 // 1. start the clock\n        downstream.emit(value);                                         // 2. each operator below, and the collector\n        record.accept(value, (System.nanoTime() - start) / 1_000_000);  // 3. stop it, in ms\n    });\n}", "alt_lang": "java"},
   {"say": "Put it directly above a diner who needs 300 ms. The cook needs 100 ms for each dish, and a helper needs 50 ms for the sauce. On the virtual clock of `EmitTimer`, the timer printed `emit(dish-1) took 300 ms` for each dish. That is the time of the diner. The 100 ms of the cook are before `emit`, so they are not in the number.",
    "code": "val cook = toyFlow { for (i in 1..3) { delay(100); emit(\"dish-$i\") } }\n\ncook.map { delay(50); it }                       // the helper with the sauce\n    .timeDownstream(testTimeSource, log)         // the timer\n    .collect { delay(300) }                      // the diner\n// emit(dish-1) took 300 ms", "lang": "kotlin",
    "alt_code": "ToyFlow<String> cook = collector -> {\n    for (int i = 1; i <= 3; i++) { sleep(100); collector.emit(\"dish-\" + i); }\n};\n\ncook.map(EmitTimerJava::sauce)                   // the helper with the sauce: sleep(50)\n    .timeDownstream(log)                         // the timer\n    .collect(dish -> sleep(300));                // the diner\n// emit(dish-1) took 301 ms", "alt_lang": "java"},
   {"say": "The place of the timer sets what it measures. An operator sees, inside its `emit`, the time of all code below it. With the timer above the helper, `EmitTimer` printed 350 ms for each dish: the sauce plus the diner.",
    "code": "cook.timeDownstream(testTimeSource, log)         // the timer is above the helper\n    .map { delay(50); it }\n    .collect { delay(300) }\n// emit(dish-1) took 350 ms", "lang": "kotlin",
    "alt_code": "cook.timeDownstream(log)                         // the timer is above the helper\n    .map(EmitTimerJava::sauce)\n    .collect(dish -> sleep(300));\n// emit(dish-1) took 363 ms", "alt_lang": "java"},
   {"say": "Run the demo: `./gradlew :flows:demo -Pmain=workbench.flows.l01.EmitTimerKt`. The Kotlin numbers are virtual time, so each run gives 300 ms and 350 ms. The Java twin (`EmitTimerJava`) runs in real time. On the test Mac, it printed 300 to 310 ms and 356 to 367 ms in three runs. The stove was not the problem: no number has the 100 ms of the cook.", "code": "", "lang": ""}
  ]
 },
 "lab": {
  "title": "Build the toy flow, and make `take` stop the producer",
  "minutes": 15,
  "files": [f"{lab}/main/{P}/ToyFlow.kt"],
  "run": "./gradlew :flows:test --tests 'workbench.flows.l01.*'",
  "steps": [
   "Run the tests: on the test Mac, all eight failed with `NotImplementedError`. Read the names of the tests in `ToyFlowTest`.",
   "Write `toyFlow` and `toList`, and run the tests. Three tests pass.",
   "Write `map` and `filter` as collectors inside collectors, with no list. Run the tests: four pass.",
   "Write `take`: check `count` with `require`, and throw `ToyAbortException(marker)` after value number `count`. Catch it around the upstream `collect`.",
   "In that `catch`, throw the exception again if `e.owner !== marker`. Run the tests two times."
  ],
  "hints": [
   "`take` cannot use `return` to leave the loop of the producer. The exception goes back through the `emit` of the producer, so the `finally` block of the producer runs.",
   "Make the marker inside the flow: `val marker = Any()`. Compare with `!==`, which tests if two names point to one object.",
   "If one test fails with `[1, 99]`, your `take` catches each `ToyAbortException`. The inner `take(3)` caught the exception of the outer `take(1)`, and the outer block went on."
  ],
  "done_when": "All eight tests in `ToyFlowTest` pass in two runs in sequence."
 },
 "drill": {
  "title": "Write the two interfaces from memory",
  "minutes": 5,
  "prompt": "Close this page. In an empty file, write `ToyCollector`, `ToyFlow`, the builder `toyFlow` and `map`, with no import from `kotlinx.coroutines.flow`. Then write two lines that show that the flow is cold. Check the variance: which interface gets `out T`, and which gets `in T`?",
  "answer": {"lang": "kotlin", "src": "fun interface ToyCollector<in T> {          // takes values: in\n    suspend fun emit(value: T)\n}\n\ninterface ToyFlow<out T> {                  // gives values: out\n    suspend fun collect(collector: ToyCollector<T>)\n}\n\nfun <T> toyFlow(block: suspend ToyCollector<T>.() -> Unit): ToyFlow<T> =\n    object : ToyFlow<T> {\n        override suspend fun collect(collector: ToyCollector<T>) = collector.block()\n    }\n\nfun <T, R> ToyFlow<T>.map(transform: suspend (T) -> R): ToyFlow<R> =\n    toyFlow { this@map.collect { value -> emit(transform(value)) } }\n\n// cold: the block runs one time for each collect\nval dishes = toyFlow { println(\"cook\"); emit(1) }   // prints nothing\ndishes.collect { }; dishes.collect { }              // prints \"cook\" two times",
             "alt": {"lang": "java", "title": "Java equivalent", "src": "interface ToyCollector<T> {\n    void emit(T value);\n}\n\ninterface ToyFlow<T> {\n    void collect(ToyCollector<T> collector);\n\n    default <R> ToyFlow<R> map(Function<T, R> transform) {\n        return downstream -> this.collect(value -> downstream.emit(transform.apply(value)));\n    }\n}\n\n// cold: the body runs one time for each collect\nToyFlow<Integer> dishes = c -> { System.out.println(\"cook\"); c.emit(1); };   // prints nothing\ndishes.collect(v -> { }); dishes.collect(v -> { });                          // prints \"cook\" two times"}}
 },
 "recap": [
  "`emit` returns after the collector is done with the value: `DinnerOrder` printed `eat soup` before `emit(soup) returned`.",
  "A flow is two interfaces with one suspend function each. The builder keeps the block, and each `collect` runs it from the top.",
  "The collector runs inside `emit`, on the same stack and the same thread: the collector lambda is the top frame.",
  "So a flow is cold and sequential, and a slow collector makes the producer slow. With 100 ms and 300 ms, the second `emit` is at 500 ms.",
  "An operator such as `map` is a collector between the producer and the collector. A value goes through each operator before `emit` returns.",
  "A collector stops the producer with an exception that goes back through `emit`. `Flow` of the library has the two functions of the toy."
 ],
 "quiz": [
  {"q": "What does this line print?\n\n```kotlin\ntoyFlow { println(\"A\"); emit(1); println(\"B\") }.collect { println(\"C\") }\n```\n\n```java\n// Java equivalent, with the toy interfaces\nToyFlow<Integer> f = c -> { System.out.println(\"A\"); c.emit(1); System.out.println(\"B\"); };\nf.collect(v -> System.out.println(\"C\"));\n```",
   "options": ["A, then B, then C", "A, then C, then B", "C, then A, then B", "Nothing, because no code starts the flow"],
   "answer": 1,
   "why": "`emit(1)` is a call into the collector, so `C` prints inside it, before `emit` returns and `B` prints. `ToyFlow` printed `before emit(1)`, `got 100`, `after emit(1)` in that order. The order A, B, C needs a queue behind `emit`. `collect` starts the flow, so the line prints three letters."},
  {"q": "A flow cooks a dish in 50 ms, and the collector needs 200 ms for each dish. The flow has no buffer. How long do 4 dishes take?",
   "options": ["200 ms", "800 ms", "850 ms", "1,000 ms"],
   "answer": 3,
   "why": "Each dish costs 50 + 200 = 250 ms, because the producer waits inside `emit` while the collector works. `Backpressure` with the arguments `50 200 4` printed a total of 1,000 ms of virtual time. The answer 850 ms is 50 + 4 x 200: a producer that works while the collector eats. That needs a buffer."},
  {"q": "A producer wraps `emit(dish)` in a timer, and the timer says 300 ms for each dish. The producer needs 2 ms to make a dish. Which code used the other time?",
   "options": ["The JVM, which is slow for the first values", "A buffer that `flow { }` fills and empties", "Each operator below, and the collector", "A thread switch between producer and collector"],
   "answer": 2,
   "why": "`emit` returns when all code below it is done with the value, so the timer measures the downstream. In `EmitTimer`, a timer above a diner of 300 ms printed 300 ms, and the 100 ms of the cook were not in it. `StackDemo` printed one thread, `main`, so no thread switch and no buffer is on the path."},
  {"q": "Which line compiles with kotlinx.coroutines 1.11.0?",
   "options": ["`val f: Flow<Int> = Flow { it.emit(1) }`", "`val c = FlowCollector<Int> { println(it) }`", "The two lines compile", "No line of the two compiles"],
   "answer": 1,
   "why": "Only `FlowCollector` is a `fun interface`, so a lambda can become one: `RealFlow` has such a line. `Flow` is a usual interface, and the Kotlin 2.4.21 compiler says that it `does not have constructors`. Build a flow with `flow { }`."},
  {"q": "The lesson on Flow basics said that `take` stops the producer. A producer prints `emit($dish) returned` after each `emit`, and has a `finally` block. The code collects it with `take(2)`. What does the producer print after the second dish?",
   "options": ["`emit(salad) returned`, and then the `finally` line", "Only the `finally` line", "`emit(salad) returned`, and then the third dish", "Nothing more, also not the `finally` line"],
   "answer": 1,
   "why": "`take(2)` throws an exception from its collector after the second value. The exception goes back through `emit`, so the line after `emit` does not run, and the `finally` block runs. `StopEarly` printed `cook emit threw AbortFlowException`, then the `finally` line, and then `collect returned`.",
   "from": "co-07"}
 ],
 "flashcards": [
  {"front": "Which two interfaces make a Kotlin flow, and what is in each one?", "back": "`Flow<out T>` with `suspend fun collect(collector: FlowCollector<T>)`, and `FlowCollector<in T>` with `suspend fun emit(value: T)`."},
  {"front": "Which code runs when you call `flow { ... }` or `toyFlow { ... }`?", "back": "No line of the block. The builder keeps the block in an object, and each `collect` runs it from the top."},
  {"front": "Where does the lambda of `collect` run?", "back": "Inside `emit`, on the stack and the thread of the producer. `emit` returns when the lambda returns."},
  {"front": "The producer needs 100 ms for a value, the collector 300 ms, and the flow has no buffer. When is the second `emit`?", "back": "At 500 ms: 100 ms for value 1, 300 ms inside `emit(1)`, and 100 ms for value 2."},
  {"front": "How does `map` work on a flow?", "back": "It returns a new flow. Its `collect` collects the upstream with a collector that calls `emit(transform(value))` on the downstream."},
  {"front": "How does a collector stop a producer?", "back": "It throws an exception. The exception goes back through the `emit` of the producer, ends its loop, and its `finally` block runs."},
  {"front": "Which of `Flow` and `FlowCollector` is a `fun interface`?", "back": "Only `FlowCollector`. So `FlowCollector { }` compiles, and `Flow { }` does not."}
 ],
 "terms": [
  {"term": "Producer", "plain": "The code that makes the values: the block of `flow { }`. In the kitchen, the cook."},
  {"term": "Collector", "plain": "The code that gets the values: an object with one suspend function, `emit(value)`. In the kitchen, the diner."},
  {"term": "Cold flow", "plain": "A flow that runs its block only in a `collect` call, from the top, one time for each call."},
  {"term": "Backpressure", "plain": "A slow collector makes the producer slow, so the values do not wait in memory."},
  {"term": "Operator", "plain": "A function that takes a flow and returns a new flow, such as `map` or `filter`."},
  {"term": "Upstream and downstream", "plain": "The code above an operator, in the direction of the producer, and the code below it, in the direction of the collector."},
  {"term": "fun interface", "plain": "A Kotlin interface with one abstract method. A lambda can become an object of it."},
  {"term": "Virtual time", "plain": "The test clock of `runTest`. A `delay` moves the clock and does not wait, so the times are exact."}
 ],
 "explain_back": {
  "prompt": "A friend says: \"My flow cooks in the background, and keeps the dishes on a shelf until the diner is ready.\" Tell the friend what a flow with no buffer does, from the form of the call.",
  "answer": "A flow with no buffer has no background work and no shelf. `flow { }` only keeps the code of the cook, and `collect` runs that code in the coroutine of the collector. Each `emit(dish)` is a call into the code of the collector, so the diner eats while that call is open. When the collector returns, `emit` returns, and then the cook makes the next dish. So all code runs on one stack, and a slow diner makes the cook slow. For a cook who works while the diner eats, add an operator such as `buffer`, which the lesson on buffers explains."
 },
 "deeper": {
  "minutes": 8,
  "body": "`flow.collect { }` calls the member function `Flow.collect`, with your lambda as a `FlowCollector`. So in a stack, your lambda is the `emit` method of a class that the compiler made. An old inline extension `collect(action)` is still in the source of 1.11.0 ([Collect.kt](https://github.com/Kotlin/kotlinx.coroutines/blob/1.11.0/kotlinx-coroutines-core/common/src/flow/terminal/Collect.kt)). It has `@Deprecated(level = DeprecationLevel.HIDDEN)`, so your code cannot call it.\n\nThe library gives a second way to write a flow class: `AbstractFlow`, in [Flow.kt](https://github.com/Kotlin/kotlinx.coroutines/blob/1.11.0/kotlinx-coroutines-core/common/src/flow/Flow.kt). Its `collect` is final, and you write `collectSafely`. The class has `@ExperimentalCoroutinesApi`. `StackDemo` shows it in the stack of `flow { }`: the frames `SafeFlow.collectSafely` and `AbstractFlow.collect`.\n\nThe source of the library writes `map` almost as the toy does. In [Transform.kt](https://github.com/Kotlin/kotlinx.coroutines/blob/1.11.0/kotlinx-coroutines-core/common/src/flow/operators/Transform.kt), `map` is `transform { value -> return@transform emit(transform(value)) }`. `filter` has an `if` before the `emit`, and `onEach` calls your action before the `emit`.\n\n[`java.util.concurrent.Flow`](" + DOC_JDK + ") gives rules for a publisher that a Kotlin flow gets from the form of the call. A publisher sends only the number of items that a subscriber asked for. In a Kotlin flow with no buffer, the producer cannot send a second value while the first `emit` is open."
 },
 "sources": [
  {"title": "Flow (kotlinx.coroutines API)", "url": DOC_FLOW},
  {"title": "FlowCollector (kotlinx.coroutines API)", "url": DOC_COLLECTOR},
  {"title": "Flow.kt at the tag 1.11.0 (kotlinx.coroutines source)", "url": "https://github.com/Kotlin/kotlinx.coroutines/blob/1.11.0/kotlinx-coroutines-core/common/src/flow/Flow.kt"},
  {"title": "Asynchronous Flow (Kotlin documentation)", "url": "https://kotlinlang.org/docs/coroutines-flow.html"},
  {"title": "java.util.concurrent.Flow (Java SE 25 API)", "url": DOC_JDK}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/flow01_stage.py)
from flow01_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/flow-01.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
