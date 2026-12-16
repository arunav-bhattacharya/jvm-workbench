"""Lesson cap3-03, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/cap3-03.py

Each result in this lesson comes from a run on the test Mac (Apple M2 Max, 12 cores, macOS 27.0.1,
OpenJDK 25.0.5, Kotlin 2.4.21). The runs are listed in brief/retrofit/cap3-03.md.
"""
import json, pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, compare, figure, flow, sequence

lab = "labs/events/src"
UNIT = "l03"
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


# the stage: the lesson in steps, at the top of the page (brief/gen/cap303_stage.py)
from cap303_stage import STAGE
def write(record):
    record["stage"] = STAGE
    out = ROOT / f"content/lessons/{record['id']}.json"
    out.write_text(json.dumps(record, indent=1, ensure_ascii=False) + "\n")
    print(out)


JMAIN = MAIN.replace("/kotlin/", "/java/")


def java_first(folder, name, twin=None):
    """A box with the Java code in front and its Kotlin twin behind it: here the Java caller is the subject."""
    run = lambda c: f"./gradlew :events:demo -Pmain=workbench.events.{UNIT}.demo.{folder}.{c}"
    K, J = (f"{lab}/demo/{l}/workbench/events/{UNIT}/demo/{folder}" for l in ("kotlin", "java"))
    twin = twin or name
    return {"lang": "java", "title": f"{name}.java", "src": read(f"{J}/{name}.java"), "run": run(name), "file": f"{J}/{name}.java",
            "alt": {"lang": "kotlin", "title": f"{twin}.kt", "src": read(f"{K}/{twin}.kt"), "run": run(f"{twin}Kt"), "file": f"{K}/{twin}.kt"}}


# ------------------------------------------------------------------ part 1: one block
S0 = """Write all subscriptions of a program in one block. The block subscribes everything at its end, or nothing.

Your bus works. Now a program wires ten handlers. That is ten calls of `subscribe` and ten handles. Between the third and the fourth call, the code reads a setting, and the setting is missing. It throws. Three handlers are live now, and nobody has their handles.

A DSL is a small language for one job, made of normal function calls. Here is the wiring in it:

```kotlin
val handle = bus.subscriptions(timings) {
    on<ParcelEvent> { tracking.add(it) }
    timed("load") {
        on<ParcelCollected> { loadBoard.add(it) }
        on<ParcelDelivered> { loadBoard.remove(it) }
    }
}
```

```java
Subscription handle = Events.subscriptions(bus, timings, b -> {
    b.on(ParcelEvent.class, e -> tracking.add(e));
    b.on(ParcelCollected.class, Handlers.timed(c -> loadBoard.add(c), "load", timings));
    b.on(ParcelDelivered.class, Handlers.timed(d -> loadBoard.remove(d), "load", timings));
});
```

In the block, the receiver is a `SubscriptionsBuilder`. So `on` is one of its functions. But `on` does not subscribe. It only writes the type and the handler into a list. The function `commit` runs after the block, and it subscribes each entry:

```kotlin
private fun commit(): Subscription {
    committed = true
    val handles = pending.map { it.subscribeTo(bus) }
    return Subscription { handles.asReversed().forEach(Subscription::close) }
}
```

```java
private Subscription commit() {
    committed = true;
    List<Subscription> handles = pending.stream().map(p -> p.subscribeTo(bus)).toList();
    return () -> handles.reversed().forEach(Subscription::close);      // reversed(): JDK 21
}
```

You get one handle. It closes all subscriptions, the last one first.

`DslDemo` also runs a block that throws after its first `on`. It ends with these lines:

```text
after close: 0 handlers
block failed (missing configuration: load limit); handlers: 0
```

Next action: run the box below, and then let `on` subscribe at once."""


def wire_panel(commit):
    def draw(s, x, y):
        s.card(x + 4, y, 140, 46, "on<...> { }", "sky", sub="first handler")
        s.card(x + 4, y + 76, 140, 46, "error(...)", "peach", sub="no setting")
        s.line(x + 74, y + 50, x + 74, y + 71, "ln", True).line(x + 148, y + 23, x + 177, y + 23, "ln", True)
        s.card(x + 182, y, 134, 46, "List" if commit else "The bus", "acc" if commit else "stone", sub="not live" if commit else "1 live handler")
        s.card(x + 182, y + 76, 134, 46, "The bus" if commit else "The handle", "mint" if commit else "stone", sub="0 handlers" if commit else "nobody has it")
    return draw


_a0 = ("Two panels with one block that fails after its first handler. Left, on subscribes at once: the bus has one live handler, and nobody has its handle. "
       "Right, on only writes into a list: the block fails, and the bus has no handlers.")
_A0, _B0 = ("on subscribes at once", wire_panel(False)), ("on writes into a list", wire_panel(True))
FIG0 = figure("With a list, a block that fails leaves no handler behind", "The same block, with an error after the first `on`.",
              compare(_a0, 130, _A0, _B0), compare(_a0, 130, _A0, _B0, wide=False), "Right: `DslDemo`. Left: the same demo after step 2 of the box below.")

# ------------------------------------------------------------------ part 2: the marker
S1 = """Mark the builder classes with a `@DslMarker` annotation. Then an inner block cannot use the outer builder by accident.

In `timed("load") { ... }`, there are two receivers: the `TimedGroup`, and the `SubscriptionsBuilder` around it. If a call names no receiver, Kotlin looks at the nearest one first and then at the outer one. Now read this block:

```kotlin
timed("load") {
    on<ParcelCollected> { loadBoard.add(it) }
    timed("deliveries") { on<ParcelDelivered> { loadBoard.remove(it) } }   // which builder?
}
```

```java
b.timed("load", g -> {
    g.on(ParcelCollected.class, c -> loadBoard.add(c));
    b.timed("deliveries", d -> {                                           // b is visible here
        d.on(ParcelDelivered.class, e -> loadBoard.remove(e));
        return Unit.INSTANCE;
    });
    return Unit.INSTANCE;
});
```

You want to measure the deliveries in the group `load` too. But `TimedGroup` has no function `timed`. So Kotlin takes the function of the outer builder, and the result is a second group next to the first one. `MarkerDemo` printed this with no marker:

```text
timed groups: {load=1, deliveries=1}
```

The group `load` counts one call, and you expect two. The code compiles, the handlers run, and only a number is wrong.

The marker makes it an error. You write one annotation, mark it with `@DslMarker`, and put it on the two builder classes:

```text
'fun timed(name: String, block: TimedGroup.() -> Unit): Unit' cannot be called in this context with an implicit receiver. Use an explicit receiver if necessary.
```

Do you want the second group? Then write the receiver: `this@subscriptions.timed("deliveries") { ... }`. Nobody writes that by accident.

Java does not need the marker. Each lambda gives its parameter a name, and `b.timed` is visible in a review.

The marker does not stop one case: an `on` in a handler. The handler runs later, when the block is complete. So the builder has a `check` in `on`, and it throws an `IllegalStateException` at the first event.

Next action: run the box below, and read the error before you delete the marker."""


def group_panel(got):
    def draw(s, x, y):
        s.rect(x + 4, y, 312, 152, "card stone")
        s.text(x + 160, y + 22, "subscriptions", "lbl")
        if got:
            s.rect(x + 18, y + 36, 136, 102, "card sky").rect(x + 166, y + 36, 136, 102, "card acc")
            s.text(x + 86, y + 60, "load: 1 call", "lbl").text(x + 234, y + 60, "deliveries: 1", "lbl on-acc")
            s.card(x + 28, y + 80, 116, 40, "collected", "mint").card(x + 176, y + 80, 116, 40, "delivered", "mint")
        else:
            s.rect(x + 18, y + 36, 284, 102, "card sky")
            s.text(x + 160, y + 58, "load: 2 calls", "lbl")
            s.card(x + 28, y + 80, 116, 40, "collected", "mint")
            s.card(x + 176, y + 80, 116, 40, "delivered", "mint")
    return draw


_a1 = ("Two panels. Left, what you want: the group load holds the handlers collected and delivered, and counts two calls. "
       "Right, what you get with no marker: the group deliveries is next to the group load, and each of them counts one call.")
_A1, _B1 = ("What you want", group_panel(False)), ("What you get with no marker", group_panel(True))
FIG1 = figure("With no marker, the inner group is next to load and not in it", "The block with `timed` in `timed`, and one event of each type.",
              compare(_a1, 158, _A1, _B1), compare(_a1, 158, _A1, _B1, wide=False), "Right: the output of `MarkerDemo` after step 3 of the box below.")

# ------------------------------------------------------------------ part 3: what Java sees
S2 = """Look at your library as `javac` sees it: only the class files, and no Kotlin source. Then add one annotation or one overload for each thing that Java cannot use.

The support team of Pedal Post writes Java. Four lines in `JavaViewDemo.java` look normal, and each of them works in Kotlin. None of them compiles in Java:

```java
new PlainBus("deliveries");                                        // no suitable constructor found
Registry.subscribe(e -> { });                                      // no suitable method found
new ParcelCollected(new ParcelId("PP-7781"), new Weight(2_500));   // cannot find symbol
Registry.INSTANCE.describe("PP-7781");                             // cannot find symbol
```

```kotlin
PlainBus("deliveries")                                             // a default value for the second parameter
Registry.subscribe<ParcelCollected> { }                            // a reified type
ParcelCollected(ParcelId("PP-7781"), Weight(2_500))                // value classes
Registry.describe(ParcelId("PP-7781"))                             // a parameter that is a value class
```

Why? `kotlinc` writes class files that keep the rules of the JVM. A JVM method has no default values, no `reified` types and no value classes. So the names and the methods are different from your source:

| In Kotlin | What Java sees | What you add |
|---|---|---|
| A `reified` function | Nothing | An overload with `Class<E>` |
| A constructor with default values | No parameters, or all of them | `@JvmOverloads` |
| A function of an `object` | `Registry.INSTANCE.publish(...)` | `@JvmStatic` |
| A `val` in a companion | `Ticker.Companion.getSYSTEM()` | `@JvmField` |
| A function of the file `Timing.kt` | `TimingKt.timed(...)` | `@file:JvmName("Handlers")` |
| A getter of a value class | `getWeight-r_icjgU()` | A facade |

A name such as `getWeight-r_icjgU` is not legal in Java source, because of the hyphen. `kotlinc` makes it from the type of the value, and the demo class has exactly this name.

The overload is one line. `type.kotlin` makes a `KClass` from the `Class`:

```kotlin
fun <E : ParcelEvent> subscribe(type: Class<E>, handler: Handler<E>): Subscription = subscribe(type.kotlin, handler)
```

```java
bus.subscribe(ParcelCollected.class, e -> loadBoard.add(Events.parcelId(e), Events.grams(e)));
```

Some things are already good. Java sees `Handler<? super E>`, because you wrote `in`. A Java `switch` over the sealed events needs no `default`.

Next action: remove the comment marks from the four lines in the box below, one line at a time."""

# ------------------------------------------------------------------ part 4: the facade
S3 = """Give Java a facade that takes a text and a number, and makes the value classes itself. Do not open the function of the value class to Java.

Java cannot call a function with a `Weight` parameter, because its name is not legal. There is a fast way around it: `@JvmName` gives the function a legal name. `DoorDemo` has this door and a second one:

```kotlin
object Prices {
    @JvmStatic
    @JvmName("priceOfWeight")
    fun price(weight: Weight): Long = 300 + weight.grams / 10      // in cents

    @JvmStatic
    fun price(grams: Long): Long = price(Weight(grams))            // the facade
}
```

```java
Prices.priceOfWeight(-5_000);       // a raw long goes in
Prices.price(-5_000);               // the facade
```

What does the first Java line return? For the JVM, the parameter is a plain `long`. So Java gives it a number, and no code makes a `Weight`:

```text
@JvmName:         -200 cents for -5,000 g
facade:           refused: weight must not be negative: -5000
```

The shop pays the customer 200 cents for a parcel that cannot exist. The `init` block of `Weight` did not run, because nobody called the constructor.

The facade calls the constructor. The check is still in one place, and the two languages use it. This is the facade of the lab:

```kotlin
object Events {
    @JvmStatic
    fun collected(parcelId: String, grams: Long): ParcelCollected =
        ParcelCollected(ParcelId(parcelId), Weight(grams))

    @JvmStatic
    fun grams(event: Handover): Long = event.weight.grams
}
```

```java
ParcelCollected c = Events.collected("PP-7781", 2_500);
long grams = Events.grams(c);
```

It works in two directions. `collected` makes the values, and `grams` takes the plain number out again, because the getter has no legal name.

Java also cannot go around the facade. The constructor of `ParcelCollected` is private for it:

```text
error: ParcelCollected(String,long) has private access in ParcelCollected
```

Next action: run the two tabs of the box below, and compare the second lines."""


def door_panel(facade):
    def draw(s, x, y):
        s.card(x + 70, y, 180, 46, "Java", "peach", sub="-5,000 as a long")
        s.line(x + 160, y + 50, x + 160, y + 67, "ln", True)
        s.card(x + 70, y + 72, 180, 46, "Facade" if facade else "@JvmName", "sky" if facade else "stone", sub="calls Weight(...)" if facade else "no Weight is made")
        s.line(x + 160, y + 122, x + 160, y + 139, "ln", True)
        s.card(x + 70, y + 144, 180, 46, "init of Weight" if facade else "The price", "acc" if facade else "stone", sub="refuses the number" if facade else "-200 cents")
    return draw


_a3 = ("Two panels. Java gives the number minus 5,000 to a Kotlin function. Left, the function has only a JvmName: no Weight is made, and the price is minus 200 cents. "
       "Right, the facade calls the constructor of Weight, and its init block refuses the number.")
_A3, _B3 = ("A legal name only", door_panel(False)), ("A facade", door_panel(True))
FIG3 = figure("Only the facade sends the number through the check", "Java calls the two doors with the same wrong weight.",
              compare(_a3, 196, _A3, _B3), compare(_a3, 196, _A3, _B3, wide=False), "The output of `DoorDemoJava`.")

# ------------------------------------------------------------------ part 5: two short forms
S4 = """Give each language its own short form, and keep the work in one function. In Kotlin, the short form is a `reified` function. In Java, it is a lambda with no `return`.

The core is `on(type, handler)`. The Kotlin form puts the class in for you:

```kotlin
inline fun <reified E : ParcelEvent> on(crossinline handler: (E) -> Unit) = on(E::class, Handler { handler(it) })

on<ParcelCollected> { loadBoard.add(it) }           // the caller
```

```java
b.on(ParcelCollected.class, c -> loadBoard.add(c));     // Java uses the Class overload of the core
```

What is `crossinline`? Without it, the compiler stops:

```text
Cannot inline 'handler: (E) -> Unit' here: it might contain non-local returns. Add 'crossinline' modifier to parameter declaration 'handler: (E) -> Unit'.
```

In a lambda of an `inline` function, you can write `return`, and it ends the function around the call. But this lambda runs later, in a `Handler` object. The function around it ended before. A `return` has no place to go. `crossinline` forbids it, and the compiler can still copy the body of the lambda into the `Handler`.

Now the Java form. A Kotlin block with a receiver, `TimedGroup.() -> Unit`, is a `Function1` for Java, and a `Function1` must return a value. So each Java block ends with a strange line:

```java
b.timed("load", g -> {
    g.on(ParcelCollected.class, c -> loadBoard.add(c));
    return Unit.INSTANCE;                                // without it: bad return type in lambda expression
});
```

```kotlin
timed("load") {
    on<ParcelCollected> { loadBoard.add(it) }
}
```

For the entry point, the library takes a `Consumer` of Java. Its method returns nothing, so the Java block needs no such line:

```kotlin
@JvmStatic
@JvmOverloads
fun subscriptions(bus: EventBus, timings: Timings = Timings(), block: Consumer<SubscriptionsBuilder>): Subscription =
    SubscriptionsBuilder.build(bus, timings) { block.accept(this) }
```

```java
Events.subscriptions(bus, b -> b.on(ParcelCollected.class, c -> loadBoard.add(c)));
```

The type `Handler` does the same for each handler. It is a `fun interface` with a method that returns nothing, so a Java lambda fits.

Next action: run the box below, and delete one `crossinline`."""

_l4 = ("A sequence with three parties: your function, on, and the handler object. Your function calls on with a lambda, on makes the handler object, on ends, and your function ends too. "
       "Later an event arrives at the handler, and a return in the lambda has no place to go.")
_p4 = [(("Your function", "Function"), "sky"), ("on()", "sky"), (("Handler object", "Handler"), "mint")]
_r4 = [("call", 0, 1, ("a lambda", "lambda")), ("call", 1, 2, ("makes it", "makes it")), ("reply", 1, 0, "ends"), ("note", 0, ("ends too", "ends too"), "stone"),
       ("note", 2, ("later: an event", "an event"), "peach"), ("note", 2, ("return: to what?", "return: ?"), "acc")]
FIG4 = figure("The lambda runs after your function ended, so a return has no place to go", "One call of `on<ParcelCollected> { ... }`, and the first event after it.",
              sequence(_l4, _p4, _r4), sequence(_l4, _p4, _r4, wide=False), "`crossinline` forbids the `return` when you compile.")

# ------------------------------------------------------------------ part 6: the review
S5 = """Defend each choice of the library with a reason, or say when you reverse it. A design that you cannot explain is only a habit.

In a design review, a colleague asks "why?" for each choice. There are two types of answers. Some choices are forced: a rule of the language decides. Others are a judgment: you pay one thing and get a different thing.

These choices are forced, if you want their result:

| Choice | The rule |
|---|---|
| No `else` in a `when` over events | With an `else`, the compiler does not report a new event |
| `Handler<in E>` | Without `in`, the handler of all events does not fit |
| An overload with `Class<E>` | Java cannot call a `reified` function |
| `crossinline` on the lambda of `on` | The lambda runs in a different object |

These choices are a judgment. For each of them, write the condition that reverses it:

| Choice | You reverse it when |
|---|---|
| Value classes and a facade | Most callers write Java. Then use records. |
| `publish` on the thread of the caller | One handler is slow |
| Events only in memory | An event must survive a restart |
| `DropDuplicates` remembers each event | Today: it has no limit |

The last row is an honest one. The set in `DropDuplicates` grows with each scan, for as long as the program runs. In a lab, that is fine. In a real program, keep only the last hour of events, or let each handler keep its own record.

What about the row before it? This bus forgets all events when the program stops. If a payment depends on an event, write the event to the database, together with the change that caused it. Then a separate job sends it.

Is the bus too much for your program? If one class calls one other class, use a method call. It is easy to find in an editor, and it can return a value. A bus is good when the sender must not know who listens.

Next action: choose the row with which you agree least, and write one sentence for the other side."""

KOT = """val bus = EventBus(listOf(DropDuplicates()))
val timings = Timings()

val tracking = Handler<ParcelEvent> { trackingPage += it.parcelId.value }

val handle = bus.subscriptions(timings) {
    on(ParcelEvent::class, tracking)
    timed("load") {
        on<ParcelCollected> { loadBoard.add(it.parcelId, it.weight) }
        on<ParcelDelivered> { loadBoard.remove(it.parcelId, it.weight) }
    }
}

bus.publish(ParcelCollected(ParcelId("PP-7781"), Weight(2_500)))
handle.close()"""
JAV = """EventBus bus = new EventBus(List.of(new DropDuplicates()));            // @JvmOverloads
Timings timings = new Timings();

Handler<ParcelEvent> tracking = e -> trackingPage.add(Events.parcelId(e));

Subscription handle = Events.subscriptions(bus, timings, b -> {          // a Consumer: no Unit.INSTANCE
    b.on(ParcelEvent.class, tracking);
    b.on(ParcelCollected.class,
         Handlers.timed(c -> loadBoard.add(Events.parcelId(c), Events.grams(c)), "load", timings));
    b.on(ParcelDelivered.class,
         Handlers.timed(d -> loadBoard.remove(Events.parcelId(d), Events.grams(d)), "load", timings));
});

bus.publish(Events.collected("PP-7781", 2_500));                       // validated by the value classes
handle.close();                                                         // close() throws nothing"""

write({
 "id": "cap3-03", "format": 2, "title": "An API for Kotlin and Java callers", "minutes": 66,
 "goal": "By the end, you can write a small language for subscriptions in Kotlin, and stop the usual mistake in its inner blocks. You can give Java callers a way in that still checks each value, and defend each choice of the library.",
 "before": [
  {"id": "kt-04", "idea": "A type-safe DSL is a block with a receiver: in the block, you call the functions of a builder with no name in front."},
  {"id": "kt-02", "idea": "For the JVM, a value class is mostly only its field, and functions that take it get a special name."},
  {"id": "gen-08", "idea": "A `reified` function is copied into its Kotlin caller, so it knows the class of its type parameter."}
 ],
 "warmup": {
  "q": "The Kotlin bus has `subscribe(type: KClass<E>, handler: Handler<E>)` and a `reified` `subscribe<E>(handler)`. A Java class wants a handler for `ParcelCollected`. Which call compiles in Java?",
  "options": ["`bus.subscribe(ParcelCollected.class, h)`", "`bus.<ParcelCollected>subscribe(h)`",
              "`bus.subscribe(JvmClassMappingKt.getKotlinClass(ParcelCollected.class), h)`", "No call, because Java cannot use these functions"],
  "answer": 2,
  "why": "A `Class` is not a `KClass`, so the first call does not fit. `javac` does not see a `reified` function, so the second one finds nothing. The third one works, and `JavaViewDemo` runs it. Nobody wants to write it, so you add an overload in this lesson."
 },
 "sections": [
  {"h": "Wire the program in one block", "body": S0, "figure": FIG0,
   "refs": [{"title": "Type-safe builders (Kotlin documentation)", "url": "https://kotlinlang.org/docs/type-safe-builders.html", "kind": "docs"}],
   "try": {"title": "Subscribe too early", "minutes": 5,
    "steps": ["Run `DslDemo`, and look at the last two lines.",
              "In `SubscriptionsBuilder`, change the body of the first `on` to `{ bus.subscribe(type, handler) }`. Write the two numbers that you expect now.",
              "Run it again, and compare. Then put the old body back."],
    "code": demo("dsl", "DslDemo"),
    "expect": "The first run ends with `after close: 0 handlers` and `handlers: 0`. After the change, it is `after close: 3 handlers` and `handlers: 4`. The handle has nothing to close, and the block that failed left one more handler."}},
  {"h": "Keep each inner block in its place", "body": S1, "figure": FIG1,
   "try": {"title": "Reach the outer builder by accident", "minutes": 5,
    "steps": ["In `MarkerDemo`, remove the comment marks from the first line with `timed(\"deliveries\")`. Run it, and read the error.",
              "Open `DslDemo.kt` and delete the line `@DslMarker`. Write the groups that you expect.",
              "Run `MarkerDemo` again. Then put the two files back.",
              "Remove the comment marks from the line with `this@subscriptions`, and run it one more time."],
    "code": demo("dsl", "MarkerDemo"),
    "expect": "With the marker, the compiler gives the error from the text. Without it, the output is `timed groups: {load=1, deliveries=1}`. The line with the label compiles with the marker and gives the same groups, but now you wrote it with intent."}},
  {"h": "Look at the library as Java sees it", "body": S2,
   "no_figure": "The part is a list of six translations, so it is a table. The video shows the errors one at a time.",
   "refs": [{"title": "Calling Kotlin from Java (Kotlin documentation)", "url": "https://kotlinlang.org/docs/java-to-kotlin-interop.html", "kind": "docs"}],
   "try": {"title": "Four errors of javac", "minutes": 5,
    "steps": ["Run `JavaViewDemo`, and then its Kotlin tab.",
              "Remove the comment marks from one of the four lines at the end. Say the row of the table that it belongs to, and run it.",
              "Put the marks back, and do the same for the three other lines.",
              "Run `javap -p -cp events/build/classes/kotlin/demo workbench.events.l03.demo.javaview.Registry` in `labs/`. Find `describe`."],
    "code": java_first("javaview", "JavaViewDemo"),
    "expect": "The errors are `no suitable constructor found for PlainBus(String)`, `no suitable method found for subscribe((e)->{ })`, and two times `cannot find symbol`. `javap` shows the name `describe-l8x0xus`. The Kotlin tab makes the same calls with no error."}},
  {"h": "Check each value that comes from Java", "body": S3, "figure": FIG3,
   "try": {"title": "A price for a negative weight", "minutes": 4,
    "steps": ["Read `DoorDemoJava`. Write the result of each of the three calls.",
              "Run it, and compare. Then run the Kotlin tab: is there a way around the check?",
              "In `DoorDemo.kt`, delete the line with `@JvmName`. Run the Java tab again, and read the error."],
    "code": java_first("door", "DoorDemoJava", "DoorDemo"),
    "expect": "Java prints 550 cents, then -200 cents, then the refusal. Kotlin refuses the two wrong values, because it must write `Weight(-5_000)`. Without `@JvmName`, `javac` says `cannot find symbol` for `priceOfWeight`: the loose door is closed."}},
  {"h": "Write a short form for each language", "body": S4, "figure": FIG4,
   "refs": [{"title": "Inline functions (Kotlin documentation)", "url": "https://kotlinlang.org/docs/inline-functions.html", "kind": "docs"}],
   "try": {"title": "Remove one word, and one line", "minutes": 4,
    "steps": ["Open `DslDemo.kt` from the box of the first part. Delete the first `crossinline`, run the demo, and read the error. Put the word back.",
              "Open `DslDemoJava.java`. Delete the line `return Unit.INSTANCE;`, and run it.",
              "Put the line back. Find the Java block in that file that needs no such line, and say why."],
    "expect": "Kotlin asks for `crossinline` in its message. `javac` says `bad return type in lambda expression` for the block of `b.timed`. The outer block needs no return, because `JavaDsl.subscriptions` takes a `Consumer`."}},
  {"h": "Defend each choice in a review", "body": S5,
   "no_figure": "The part is two lists of choices, each with a reason, so they are tables."}
 ],
 "analogy": "The depot has two doors. Riders come in at the front and speak in short words: \"PP-7781, collected, two and a half.\" Drivers of a partner use the side door. A clerk there has a printed form, and the driver fills it in. The clerk checks the number and writes the same record as at the front.\n\nThe picture breaks at this point: in a real depot, the clerk can have rules of their own. The facade has none. It calls the same constructors, so the two doors have exactly the same rules.",
 "in_your_world": "Gradle build files in Kotlin are a DSL of this type, and an inner block there also protects itself with a marker. Look in your Kotlin code for a public `reified` function. What does a Java caller use in its place? Then look for a function that takes a value class and has a `@JvmName`. Write a small Java test that gives it a value which the constructor refuses.",
 "mistake": "The usual mistake is to give Java a door with no check, because it is fast. A `@JvmName` on a function with a value class compiles at once, and Java can call it. In `DoorDemoJava`, that door gave a price of -200 cents for -5,000 grams. All Kotlin tests still pass, because Kotlin cannot make such a value. Write a facade that takes plain values and calls the constructors. Then write its test in Java.",
 "compare": {"title": "The same wiring from Java and from Kotlin", "java": {"title": "LoadBoardWiring.java", "src": JAV}, "kotlin": {"title": "LoadBoardWiring.kt", "src": KOT},
  "note": "The two programs use the same bus, make the same three subscriptions and get one handle.\n\nKotlin reads `it.parcelId` and `it.weight` as types of the model. Java gets a `String` and a `long` from the facade. Kotlin has a group with `timed`. Java wraps each handler with `Handlers.timed`, so it needs no `return Unit.INSTANCE`.\n\nOne thing is the same: the safety. Each event from Java goes through the same `init` blocks."},
 "worked": {"title": "Add a subscription for only one event", "steps": [
  {"say": "A new sender gets a welcome text at the first collection, and never again. Write the core first, with a `KClass`. `compareAndSet` lets only one thread win. But the event can arrive before the line `handle.set` is complete. So the code looks one more time at the end, and closes.",
   "code": """fun <E : ParcelEvent> subscribeOnce(type: KClass<E>, handler: Handler<E>): Subscription {
    val fired = AtomicBoolean()
    val handle = AtomicReference<Subscription>()
    handle.set(subscribe(type) { event ->
        if (fired.compareAndSet(false, true)) {          // only the first event wins
            try { handler.handle(event) } finally { handle.get()?.close() }
        }
    })
    if (fired.get()) handle.get().close()                // an event came before the handle was there
    return handle.get()
}""", "lang": "kotlin", "alt_lang": "java", "alt_code": """// The core, as Java can call it: the long way.
bus.subscribeOnce(JvmClassMappingKt.getKotlinClass(ParcelCollected.class), c -> sendWelcome(c));"""},
  {"say": "Now the short form for Kotlin. Does it need `crossinline`? No. Its parameter is a `Handler`, and that is an object and not a function type.",
   "code": "inline fun <reified E : ParcelEvent> subscribeOnce(handler: Handler<E>): Subscription = subscribeOnce(E::class, handler)\n\nbus.subscribeOnce<ParcelCollected> { sendWelcome(it) }", "lang": "kotlin", "alt_lang": "java",
   "alt_code": "// Java does not see this function."},
  {"say": "Then the way in for Java: an overload with a `Class`, in one line. Java sees `Handler<? super E>`, so a handler of all events fits too.",
   "code": "fun <E : ParcelEvent> subscribeOnce(type: Class<E>, handler: Handler<E>): Subscription = subscribeOnce(type.kotlin, handler)", "lang": "kotlin", "alt_lang": "java",
   "alt_code": "bus.subscribeOnce(ParcelCollected.class, c -> sendWelcome(Events.parcelId(c)));"},
  {"say": "Last, two tests. The Kotlin test publishes the same event from eight threads and expects one text. The Java test makes the Java call. On the test Mac, the two tests passed with 200 rounds of eight threads. Why a test in Java? Because only `javac` can tell you that a Java caller still compiles.",
   "code": "val sent = AtomicInteger()\nbus.subscribeOnce<ParcelCollected> { sent.incrementAndGet() }\n// eight threads call bus.publish(collection) at the same moment\ncheck(sent.get() == 1)", "lang": "kotlin", "alt_lang": "java",
   "alt_code": "AtomicInteger sent = new AtomicInteger();\nbus.subscribeOnce(ParcelCollected.class, c -> sent.incrementAndGet());\nbus.publish(Events.collected(\"PP-7781\", 2_500));\nbus.publish(Events.collected(\"PP-7781\", 2_500));\nassertThat(sent.get()).isEqualTo(1);"}
 ]},
 "lab": {"title": "Put a DSL and a way in for Java on the bus", "minutes": 20,
  "files": [f"{MAIN}/Bus.kt", f"{MAIN}/Dsl.kt", f"{MAIN}/JavaApi.kt", f"{JMAIN}/SupportDesk.java"],
  "run": "./gradlew :events:test --tests 'workbench.events.l03.*'",
  "steps": [
   "Run the tests: all thirteen fail. Do TODO 1 in `Bus.kt`, TODO 2 and 3 in `Dsl.kt`: the `Class` overload, the marker, `on` and `commit`. Two tests pass.",
   "In `Dsl.kt`, do TODO 4 and 5. Write the `reified` `on`, compile, and add the word that the error asks for. Six tests pass.",
   "In `JavaApi.kt`, do TODO 6: `collected`, `parcelId`, `grams` and `subscriptions`. Twelve tests pass.",
   "In `SupportDesk.java`, do TODO 7: one block with two calls of `b.on`. All thirteen pass.",
   "Delete `@JvmStatic` from `Events.collected`, and run the tests. Read what `javac` says about `FromJavaTest`, and put it back."
  ],
  "hints": [
   "In `commit`, `pending.map { it.subscribeTo(bus) }` gives you the list of handles.",
   "`Events.subscriptions` is `SubscriptionsBuilder.build(bus, timings) { block.accept(this) }`. In this block, `this` is the builder.",
   "In `SupportDesk`, `failedAttempts.merge(Events.parcelId(event), 1, Integer::sum)` adds one to the count of a parcel."
  ],
  "done_when": "All thirteen tests in `DslTest` and `FromJavaTest` pass, and `@JvmStatic` is back."},
 "drill": {"title": "Write the builder from memory", "minutes": 5,
  "prompt": "Close this page and the lab. Write the marker, the builder with `on`, its `reified` form and `commit`, and the entry function. Then write the Java call that subscribes one handler for deliveries. For each part of that line, name the overload or the annotation behind it.",
  "answer": {"lang": "kotlin", "src": """@DslMarker
@Target(AnnotationTarget.CLASS)
annotation class EventsDsl

@EventsDsl
class SubscriptionsBuilder private constructor(private val bus: EventBus) {
    private val pending = mutableListOf<Pending<*>>()

    fun <E : ParcelEvent> on(type: KClass<E>, handler: Handler<E>) { pending += Pending(type, handler) }
    fun <E : ParcelEvent> on(type: Class<E>, handler: Handler<E>) = on(type.kotlin, handler)
    inline fun <reified E : ParcelEvent> on(crossinline handler: (E) -> Unit) = on(E::class, Handler { handler(it) })

    private fun commit(): Subscription {
        val handles = pending.map { it.subscribeTo(bus) }
        return Subscription { handles.asReversed().forEach(Subscription::close) }
    }

    private class Pending<E : ParcelEvent>(val type: KClass<E>, val handler: Handler<E>) {
        fun subscribeTo(bus: EventBus) = bus.subscribe(type, handler)
    }

    companion object {
        fun build(bus: EventBus, block: SubscriptionsBuilder.() -> Unit) = SubscriptionsBuilder(bus).apply(block).commit()
    }
}

fun EventBus.subscriptions(block: SubscriptionsBuilder.() -> Unit): Subscription = SubscriptionsBuilder.build(this, block)""",
   "alt": {"lang": "java", "src": """Subscription handle = Events.subscriptions(bus, b ->        // @JvmStatic + a Consumer parameter
        b.on(ParcelDelivered.class,                          // the Class<E> overload
             d -> delivered.add(Events.grams(d))));           // the facade over Weight; Handler<? super E>
handle.close();                                               // Subscription.close() throws nothing"""}}},
 "recap": [
  "The block writes its handlers into a list, and `commit` subscribes them at the end. A block that fails leaves nothing behind.",
  "With `@DslMarker` on the builders, an inner block cannot call the outer builder by accident.",
  "Java sees class files. It needs a `Class<E>` overload, `@JvmOverloads`, `@JvmStatic`, `@JvmField` and better file names.",
  "A facade takes plain values and calls the constructors, so each check runs. A `@JvmName` on a value class parameter goes around the check.",
  "`crossinline` forbids a `return` in a lambda that runs later. A `Consumer` saves Java the `return Unit.INSTANCE`.",
  "In a review, say which choices a rule forces, and write for each judgment when you reverse it."
 ],
 "quiz": [
  {"q": "The two builders have the marker. In `timed(\"load\") { ... }` you write `timed(\"deliveries\") { ... }`. `TimedGroup` has no function `timed`. What occurs?",
   "options": ["It compiles and makes a second group next to `load`", "It compiles and puts the deliveries into `load`", "It does not compile", "It compiles and throws when the block runs"],
   "answer": 2, "why": "With the marker, only the nearest builder is an implicit receiver, and it has no `timed`. Without the marker, the first answer is correct. `MarkerDemo` then printed two groups with one call each.", "from": "kt-04"},
  {"q": "`inline fun <reified E : ParcelEvent> on(handler: (E) -> Unit) = on(E::class, Handler { handler(it) })` does not compile. What is the correct repair?",
   "options": ["Mark `handler` with `crossinline`", "Remove `inline`, and keep the other words as they are", "Give the function a `@JvmStatic`", "Write `handler as Handler<E>` in its place"],
   "answer": 0, "why": "The lambda runs later, in the `Handler` object, so a `return` in it has no place to go. `crossinline` forbids that `return`. If you remove `inline`, then `reified` is not possible.", "from": "kt-01"},
  {"q": "`ParcelCollected` has a `ParcelId` and a `Weight`, and the two are value classes. Java writes `new ParcelCollected(\"PP-7781\", 2_500L)`. What occurs?",
   "options": ["It compiles, and the two values are checked", "It compiles, and no `init` block runs", "It throws a `NoSuchMethodError` at run time", "`javac` refuses it, because the constructor is private"],
   "answer": 3, "why": "`kotlinc` makes this constructor private, so Java cannot make an event with values that nobody checked. The error on the test Mac was `has private access in ParcelCollected`. The way in is `Events.collected`.", "from": "kt-02"},
  {"q": "Why does the bus have `subscribe(type: Class<E>, ...)`, and not only the `reified` `subscribe<E>`?",
   "options": ["A `reified` function is slower than a function with a class", "`javac` cannot call a `reified` function, so it must give the class itself", "A `KClass` needs the library kotlin-reflect", "A `reified` function cannot be a member of a class"],
   "answer": 1, "why": "`kotlinc` copies a `reified` function into its Kotlin callers. `javac` cannot do this, and it does not see the function. In Java, the caller writes `ParcelCollected.class`.", "from": "gen-08"},
  {"q": "A Kotlin class has `class EventBus(middleware: List<Middleware> = emptyList(), onError: ErrorHandler = PRINT)`, with no annotation. Which calls compile in Java?",
   "options": ["Only `new EventBus(list, onError)`", "`new EventBus()`, `new EventBus(list)` and `new EventBus(list, onError)`", "`new EventBus()` and `new EventBus(list, onError)`", "None of them"],
   "answer": 2, "why": "If each parameter has a default value, `kotlinc` adds a constructor with no parameters. So Java gets that one and the full one. The one between them needs `@JvmOverloads`. `PlainBus` in the demo has the same form."}
 ],
 "flashcards": [
  {"front": "Why does `on` write into a list and not subscribe?", "back": "A block that throws then leaves no handler behind. And the caller gets one handle for all of them."},
  {"front": "What does `@DslMarker` stop?", "back": "A call of the outer builder from an inner block with no receiver. It does not stop a call in a handler that runs later."},
  {"front": "Java cannot call your `reified` function. What do you add?", "back": "An overload with a `Class<E>`. It calls the core with `type.kotlin`."},
  {"front": "What does Java get from a constructor with only default values?", "back": "A constructor with no parameters and the full one. `@JvmOverloads` adds the others."},
  {"front": "Why a facade and not `@JvmName` for a value class parameter?", "back": "The facade calls the constructor, so the check runs. With `@JvmName`, Java gives a raw value, and no check runs."},
  {"front": "Why is the lambda of `on` `crossinline`?", "back": "It runs later, in a `Handler` object. A `return` out of the function around it is not possible then."},
  {"front": "Why does the Java entry point take a `Consumer`?", "back": "Its method returns nothing. A Kotlin block is a `Function1`, and Java must end it with `return Unit.INSTANCE`."}
 ],
 "terms": [
  {"term": "DSL", "plain": "A small language for one job, made of normal function calls and blocks."},
  {"term": "Builder", "plain": "The object that collects what a block says, and then does the work in one step."},
  {"term": "@DslMarker", "plain": "An annotation for your own marker. In a block, only the nearest marked builder has no name in front."},
  {"term": "Facade", "plain": "A small object with simple functions in front of a part that is hard to call."},
  {"term": "crossinline", "plain": "A word for a lambda parameter that runs in a different object. It forbids a `return` out of the function around it."},
  {"term": "Design review", "plain": "A meeting in which you give the reason for each choice, and say when you reverse it."}
 ],
 "explain_back": {"prompt": "A colleague says: \"Give Java a `@JvmName` on each function, and delete the facade.\" Answer in your own words, with the example of the price.",
  "answer": "For the JVM, a `Weight` parameter is a plain `long`. With a legal name, Java can put each number into it, and no code makes a `Weight`. So the `init` block never runs. In the demo, -5,000 grams gave a price of -200 cents. The facade takes the same number, but it calls the constructor, and the constructor refuses. It is one small file, and the rule stays in one place for the two languages. The facade also gives Java the plain values back, because the getters of value classes have names that Java cannot write."},
 "deeper": {"minutes": 4, "body": "What does a real program add to this library? First, lanes for slow handlers. Each lane has one thread and a queue with a limit, and the events of one parcel stay in one lane.\n\nThen comes a place for refused scans. Keep each `Rejected` with its reason, and count them. A small tool sends them again when the bug is repaired.\n\nEvents that must survive a crash go into a table of the database, in the same transaction as the change. A separate job reads the table and sends them. Many teams call this table an outbox.\n\nOne more problem is hidden in the short forms. `on<E>` and `subscribe<E>` are public `inline` functions, so their bodies are copied into each caller. If you repair a bug in such a body, the old callers still have the old copy until someone compiles them again. So keep these bodies to one line that calls the core.\n\nWhat about a `@Subscribe` annotation on methods, which the bus finds with reflection? It saves the call of `subscribe`. But then no code shows who listens, and the compiler cannot check the types. A call that you can search for is the better choice for this library."},
 "sources": [
  {"title": "Calling Kotlin from Java (Kotlin documentation)", "url": "https://kotlinlang.org/docs/java-to-kotlin-interop.html"},
  {"title": "Type-safe builders (Kotlin documentation)", "url": "https://kotlinlang.org/docs/type-safe-builders.html"},
  {"title": "Inline functions (Kotlin documentation)", "url": "https://kotlinlang.org/docs/inline-functions.html"},
  {"title": "Inline value classes (Kotlin documentation)", "url": "https://kotlinlang.org/docs/inline-classes.html"}
 ]
})
