"""Lesson rx-02, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/rx02.py

Each number and each output in this lesson comes from a run on the test Mac (Apple M2 Max, 12 cores,
macOS 27.0.1, OpenJDK 25.0.5, Reactor 3.8.8). The runs are listed in brief/retrofit/rx-02.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, compare, figure

lab = "labs/reactive/src"
P = "java/workbench/reactive/l02"
K = "kotlin/workbench/reactive/l02"
read = lambda p: (ROOT / p).read_text()
demo = lambda name: f"./gradlew :reactive:demo -Pmain=workbench.reactive.l02.{name}"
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

# ------------------------------------------------------------------ part 1
S0 = f"""Return a `Flux` for zero to many items, and a `Mono` for one item at most. The two are the publisher types of Reactor, a library that implements Reactive Streams. Reactor also has operators: methods that each add one step to a stream, such as `map`.

{pair('''Flux<String> loaves  = Flux.just("rye-1", "rye-2", "rye-3");
Flux<Integer> trays  = Flux.range(1, 3);
Mono<String> cake    = Mono.just("chocolate cake");
Mono<String> nothing = Mono.empty();
Mono<String> failed  = Mono.error(new IllegalStateException("out of flour"));''', '''val loaves: Flux<String>  = Flux.just("rye-1", "rye-2", "rye-3")
val trays: Flux<Int>      = Flux.range(1, 3)
val cake: Mono<String>    = Mono.just("chocolate cake")
val nothing: Mono<String> = Mono.empty()
val failed: Mono<String>  = Mono.error(IllegalStateException("out of flour"))''')}

- A `Flux<T>` sends zero to many items, and then `onComplete` or `onError`. A `Flux` with no terminal signal has no end. `Flux.interval` is one.
- A `Mono<T>` sends one item and `onComplete`, or only `onComplete`, or only `onError`.
- A `Mono<Void>` sends no item. It only tells you that a job ended.

Why two types? The type tells the reader how many items to expect. A method that returns `Mono<Cake>` gives one cake or none.

The shortest way to start a stream is `subscribe` with lambdas, one for each kind of signal:

{pair('''loaves.subscribe(
        l -> box(l),                              // onNext
        e -> log.error("the belt stopped", e),    // onError
        () -> log.info("all loaves boxed"));      // onComplete''', '''loaves.subscribe(
    {{ l -> box(l) }},                              // onNext
    {{ e -> log.error("the belt stopped", e) }},    // onError
    {{ log.info("all loaves boxed") }})             // onComplete''')}

`FirstFluxDemo` adds `log()` to the chain. This operator prints each signal that goes through it. On the test Mac, the demo printed:

```text
[ INFO] (main) | onSubscribe([Synchronous Fuseable] FluxArray.ArraySubscription)
[ INFO] (main) | request(unbounded)
[ INFO] (main) | onNext(rye-1)
got rye-1
...
[ INFO] (main) | onComplete()
done
```

The lines are the signals of Reactive Streams, in the order of the specification. `request(unbounded)` is demand of `Long.MAX_VALUE`. A subscriber that you make from lambdas asks for all items in one request.

Reactive Streams does not permit `null` as an item. On the test Mac, `Mono.just(null)` threw `NullPointerException`. A `map` with a function that returned `null` threw it too. Use `Mono.empty()` for "no value".

Next action: run the box below, and find the `request` line in the output."""

def types(wide):
    """Four streams on a time line: a square is an item, and the bar at the end is onComplete."""
    label = ("Four streams on a time line. A Flux sends three items and then onComplete. Flux.interval sends items and has no end. A Mono sends one item and "
             "onComplete. A Mono<Void> sends no item, only onComplete.")
    rows = [("Flux<T>", 3, True, "zero to many"), ("Flux.interval", 5, False, "no end"), ("Mono<T>", 1, True, "one at most"), ("Mono<Void>", 0, True, "no item")]
    s, a, b, rh = (Svg(700, 184, label), 164, 574, 44) if wide else (Svg(340, 232, label), 12, 324, 57)
    step = (b - a) / 6
    for i, (name, n, ends, text) in enumerate(rows):
        y = (26 if wide else 40) + i * rh
        if wide:
            s.text(24, y + 4.5, name, "lbl", "start").text(b + 18, y + 4.5, text, "cap", "start")
        else:
            s.text(a, y - 18, name, "lbl", "start").text(b, y - 18, text, "cap", "end")
        end = a + (n + 1) * step
        s.line(a, y, end if ends else b, y, "ln", not ends)
        for j in range(n):
            s.rect(a + (j + 1) * step - 11, y - 11, 22, 22, "bar acc" if n == 1 else "bar sky", rx=11)
        if ends:
            s.rect(end - 3, y - 13, 6, 26, "bar stone", rx=2)
    return s.svg()

FIG0 = figure("A Flux sends zero to many items, and a Mono sends one item at most",
              "Time goes from left to right. A square is an item, and the bar at the end is `onComplete`.",
              types(True), types(False),
              "From the Reactor reference. A stream can also end with `onError` in the place of `onComplete`, and a `Mono<T>` can end with no item.")

# ------------------------------------------------------------------ part 2
S1 = f"""Build a chain, and none of your code runs. The work starts when a subscriber subscribes.

{pair('''Flux<Integer> pricesInCents = Flux.range(1, 3)
        .map(euros -> euros * 100);              // nothing runs here
pricesInCents.subscribe(System.out::println);    // now range and map run''', '''val pricesInCents: Flux<Int> = Flux.range(1, 3)
    .map {{ euros -> euros * 100 }}                // nothing runs here
pricesInCents.subscribe {{ println(it) }}          // now range and map run''')}

A chain has three passes:

1. Assembly: you call the operators. Each call returns a new object that wraps the object before it. Reactor keeps your lambda and does not call it.
2. Subscription: you call `subscribe`. Each operator subscribes to the operator before it, up to the source. Then `request(n)` goes the same way.
3. Data: the source sends items. Each item comes down through the operators to your lambda.

`AssemblyDemo` counts the runs of the `map` lambda. On the test Mac, it printed:

```text
after assembly: map ran 0 times
price 100 cents
price 200 cents
price 300 cents
after subscribe: map ran 3 times
```

What did assembly make? On the test Mac, `Flux.range(1, 3).map(...)` was a `FluxMapFuseable` object that holds a `FluxRange` object.

`ThreePassesDemo` prints one line each time a pass reaches an operator. On the test Mac, its first lines were:

```text
assembly is done
subscribe reaches map
subscribe reaches range
request reaches map
request reaches range
item 1 leaves range
item 100 leaves map
subscriber got 100
```

The subscription and the request reach `map` first and `range` second: they go up. The item leaves `range` first: it comes down.

One result follows. The code in an operator runs for each subscription. With three subscriptions to a chain of three items, the `map` lambda ran nine times on the test Mac. With no subscriber, it never runs.

Next action: run the box below, and write the two counts before you read the output."""

def passes(wide):
    label = ("A chain with Flux.range, map and a subscriber, and three passes over it. Pass 1, assembly, goes from the source "
             "to the subscriber and runs no lambda. Pass 2, subscribe and then request, goes from the subscriber up to the source. "
             "Pass 3, data, comes down from the source to the subscriber.")
    if wide:
        s = Svg(700, 252, label)
        for x, t, hue in ((40, "Flux.range(1, 3)", "stone"), (260, "map(...)", "stone"), (480, "subscriber", "sky")):
            s.card(x, 8, 180, 38, t, hue)
        s.line(220, 27, 256, 27, "ln", head=True).line(440, 27, 476, 27, "ln", head=True)
        lanes = [("1. Assembly: each call wraps the call before it. No lambda runs.", "", "ln-b", True),
                 ("2. Subscribe, then request(n): up to the source", "acc", "ln", False),
                 ("3. Data: each item comes down to the subscriber", "", "ln-r", True)]
        for i, (t, hue, cls, right) in enumerate(lanes):
            y = 66 + i * 62
            s.card(60, y, 580, 30, t, hue)
            (s.line(40, y + 44, 656, y + 44, cls, head=True) if right else s.line(660, y + 44, 44, y + 44, cls, head=True))
        return s.svg()
    s = Svg(340, 244, label)
    for x, w, t, hue in ((10, 92, "range", "stone"), (112, 92, "map", "stone"), (214, 116, "subscriber", "sky")):
        s.card(x, 8, w, 36, t, hue)
    s.line(102, 26, 109, 26, "ln").line(204, 26, 211, 26, "ln")
    lanes = [("1. Assembly: no lambda runs", "", "ln-b", True), ("2. Subscribe, then request: up", "acc", "ln", False),
             ("3. Data: down to the subscriber", "", "ln-r", True)]
    for i, (t, hue, cls, right) in enumerate(lanes):
        y = 62 + i * 60
        s.card(10, y, 320, 30, t, hue)
        (s.line(10, y + 42, 326, y + 42, cls, head=True) if right else s.line(330, y + 42, 14, y + 42, cls, head=True))
    return s.svg()

FIG1 = figure("Subscribe and request go up to the source, and only then the items come down",
              "One chain at the top. Below it: the three passes over the chain, each with its direction.",
              passes(True), passes(False),
              "The order of the lines that `ThreePassesDemo` printed on the test Mac, with Reactor 3.8.8. In `AssemblyDemo`, `map` ran 0 times after assembly and 3 times after `subscribe`.")

# ------------------------------------------------------------------ part 3
S2 = f"""Subscribe to the object that the operator returns. An operator never changes the `Flux` that you call it on.

The second half of `AssemblyDemo` has this bug. A bakery wants to print only the orders of more than 10 loaves:

{pair('''Flux<Integer> orderSizes = Flux.just(5, 50, 500);
orderSizes.filter(loaves -> loaves > 10);        // wrong: nothing keeps the new Flux
orderSizes.subscribe(loaves -> System.out.println("big order: " + loaves + " loaves"));''', '''val orderSizes: Flux<Int> = Flux.just(5, 50, 500)
orderSizes.filter {{ loaves -> loaves > 10 }}      // wrong: nothing keeps the new Flux
orderSizes.subscribe {{ loaves -> println("big order: $loaves loaves") }}''')}

On the test Mac, it printed:

```text
big order: 5 loaves
big order: 50 loaves
big order: 500 loaves
```

All three orders came, also the order of 5 loaves. Why? `filter` made a new `Flux` with the filter in it, and the code did not keep that object. `orderSizes` is still the source with no filter. The compiler gives no error, and the program gives no warning.

The fix is to subscribe to the result of `filter`:

{pair('''orderSizes.filter(loaves -> loaves > 10)         // correct: one chain, from the source to subscribe
        .subscribe(loaves -> System.out.println("big order: " + loaves + " loaves"));''', '''orderSizes.filter {{ loaves -> loaves > 10 }}      // correct: one chain, from the source to subscribe
    .subscribe {{ loaves -> println("big order: $loaves loaves") }}''')}

With this change, the test Mac printed only the orders of 50 and 500 loaves.

The rule applies to each operator. On the test Mac, `range == range.map(...)` was `false`: the operator returned a second object. A `timeout` or a `retry` on a line by itself protects nothing, for the same reason.

How do you find the bug? Look for a line that calls an operator and does not use the result. In a review, read each chain as one expression, from the source to `subscribe` or to `return`.

Next action: do the box below, and fix the filter."""

def orphan(wide):
    label = ("The source orderSizes has two lines. One line goes to the subscriber, which gets 5, 50 and 500. "
             "The other line goes to the new Flux that filter made. That Flux has no subscriber, so the filter never runs.")
    if wide:
        s = Svg(700, 134, label)
        s.card(40, 44, 230, 46, "orderSizes", "stone", sub="Flux.just(5, 50, 500)")
        s.card(430, 8, 230, 46, "The subscriber", "sky", sub="gets 5, 50 and 500")
        s.card(430, 80, 230, 46, "The Flux from filter", "acc", sub="no subscriber: it never runs")
        s.line(270, 58, 426, 33, "ln", head=True)
        s.line(270, 76, 426, 101, "ln-b", head=True)
        return s.svg()
    s = Svg(340, 220, label)
    s.card(55, 8, 230, 46, "orderSizes", "stone", sub="Flux.just(5, 50, 500)")
    s.line(170, 54, 170, 80, "ln", head=True)
    s.card(55, 84, 230, 46, "The subscriber", "sky", sub="gets 5, 50 and 500")
    s.card(55, 166, 230, 46, "The Flux from filter", "acc", sub="no subscriber: it never runs")
    s.text(170, 152, "made from orderSizes, and not used", "cap sm mute")
    return s.svg()

FIG2 = figure("The filter is in a new Flux with no subscriber, so all three orders print",
              "The objects of the wrong code. The solid line is the subscription. The dotted line goes to the object that `filter` returned.",
              orphan(True), orphan(False),
              "One run of `AssemblyDemo` on the test Mac printed the orders of 5, 50 and 500 loaves. With the fix, it printed 50 and 500.")

# ------------------------------------------------------------------ part 4
S3 = f"""Subscribe one time to a `Mono` that does work. A cold publisher does its work again for each subscriber, and most Reactor sources are cold.

In `ColdDemo`, the work is a cake:

{pair('''Mono<String> cake = bake("order-42");                          // cold: no cake yet
cake.subscribe(c -> System.out.println("shop log: " + c));     // subscription 1
String handedOver = cake.block();                              // subscription 2''', '''val cake: Mono<String> = bake("order-42")                    // cold: no cake yet
cake.subscribe {{ c -> println("shop log: $c") }}                // subscription 1
val handedOver = cake.block()                                  // subscription 2''')}

`block()` is a subscription too. It subscribes, makes the calling thread wait, and returns the value. On the test Mac, the demo printed:

```text
  oven: baking the cake for order-42 (cake #1)
shop log: cake-1
  oven: baking the cake for order-42 (cake #2)
handed to the customer: cake-2
cakes baked: 2
```

One order gave two cakes. The shop log has cake-1, and the customer has cake-2.

When is a second run correct? `retry` needs it: `retry` subscribes again, and a cold source makes a new attempt. On the test Mac, a `fromCallable` that failed each time ran four times with `retry(3)`.

The second run is a bug when you do not intend it. Two usual cases:

- Code subscribes to a `Mono` to write a log, and then returns the same `Mono` to a framework that subscribes again.
- A test calls `block()` two times on one `Mono`.

The fix is one chain with the side effect in it. `doOnNext` runs a side effect for each item and passes the item on:

{pair('''String handedOver = bake("order-42")
        .doOnNext(c -> System.out.println("shop log: " + c))   // in the one chain
        .block();                                             // one subscription, one cake''', '''val handedOver = bake("order-42")
    .doOnNext {{ c -> println("shop log: $c") }}                // in the one chain
    .block()                                                  // one subscription, one cake''')}

With this chain, the test Mac printed one oven line, and the shop log and the customer got cake-1.

Where is `block()` correct? At the edges of reactive code: a `main` method, a test, or blocking code that calls a reactive client. If some parts of a program need one shared result, use `cache()`. The lesson on hot and cold publishers covers it.

Next action: run the box below, and write the number of cakes."""

def cold(wide):
    label = ("One cold Mono at the top, with two subscriptions below it. The subscribe call makes the oven bake cake number 1, "
             "and the shop log gets cake-1. The block call makes the oven bake cake number 2, and the customer gets cake-2.")
    if wide:
        s = Svg(700, 176, label)
        s.card(20, 8, 660, 34, "One cold Mono: bake(order-42)", "stone")
        rows = [("cake.subscribe(...)", "subscription 1", "Oven: bakes cake #1", "", "mint", "The shop log", "gets cake-1"),
                ("cake.block()", "subscription 2", "Oven: bakes cake #2", "", "acc", "The customer", "gets cake-2")]
        for i, (a, asub, b, _, hue, c, csub) in enumerate(rows):
            y = 60 + i * 60
            s.card(20, y, 200, 46, a, "sky", sub=asub)
            s.line(220, y + 23, 246, y + 23, "ln", head=True)
            s.card(250, y, 200, 46, b, hue)
            s.line(450, y + 23, 476, y + 23, "ln-r", head=True)
            s.card(480, y, 200, 46, c, "sky", sub=csub)
        return s.svg()
    s = Svg(340, 244, label)
    s.card(10, 8, 320, 34, "One cold Mono: bake(order-42)", "stone")
    cols = [(10, "subscribe(...)", "subscription 1", "Oven: cake #1", "mint", "The shop log", "gets cake-1"),
            (176, "block()", "subscription 2", "Oven: cake #2", "acc", "The customer", "gets cake-2")]
    for x, a, asub, b, hue, c, csub in cols:
        s.card(x, 58, 154, 46, a, "sky", sub=asub)
        s.line(x + 77, 104, x + 77, 122, "ln", head=True)
        s.card(x, 126, 154, 40, b, hue)
        s.line(x + 77, 166, x + 77, 184, "ln-r", head=True)
        s.card(x, 188, 154, 46, c, "sky", sub=csub)
    return s.svg()

FIG3 = figure("Two subscriptions to one cold Mono baked two cakes for one order",
              "Each row is one subscription to the same `Mono` of `ColdDemo`, from the call to the result.",
              cold(True), cold(False),
              "One run on the test Mac: `cakes baked: 2`. With the log in the chain and one `block()`, the demo baked one cake.")

# ------------------------------------------------------------------ part 5
S4 = f"""Give a value to `Mono.just`, and give a job to `Mono.fromCallable` or `Mono.defer`. `Mono.just(call())` runs `call()` at assembly, one time, before a subscriber exists:

{pair('''Mono<String> price = Mono.just(supplier.fetchFlourPrice());   // wrong: the call runs here''', '''val price: Mono<String> = Mono.just(supplier.fetchFlourPrice())   // wrong: the call runs here''')}

Java and Kotlin calculate an argument before they call the method. So the call to the supplier runs when the code builds the `Mono`, on the thread of the caller.

`LazyDemo` builds the same `Mono` in three ways and subscribes to each one two times. On the test Mac, it printed:

```text
just          calls at assembly: 1, after 2 subscriptions: 1
fromCallable  calls at assembly: 0, after 2 subscriptions: 2
defer         calls at assembly: 0, after 2 subscriptions: 2
```

`just` has three costs:

- Each subscriber gets the same old value.
- If the call throws, the exception leaves the method that builds the `Mono`. It does not come as `onError`.
- A `retry` cannot call the supplier again.

Which factory fits?

| You have | Use |
|---|---|
| A value | `Mono.just(value)` |
| Code that returns a value, frequently a blocking call | `Mono.fromCallable(() -> stock.countLoaves(kind))` |
| Code that returns a `Mono`, or reads state for each subscription | `Mono.defer(() -> kitchen.book(order, ovens.nextFreeSlot()))` |

In Kotlin, the two lazy calls are `Mono.fromCallable {{ ... }}` and `Mono.defer {{ ... }}`.

`fromCallable` also makes signals from two hard cases. On the test Mac, a callable that returned `null` gave an empty `Mono`, and `block()` returned `null`. A callable that threw gave `onError`.

Two more factories are eager. On the test Mac, `Mono.justOrEmpty(call())` and `Mono.fromFuture(future)` each made the call at assembly, one time.

Next action: run the box below, and write the six numbers before you run it."""

def calls(lazy):
    """Three moments from left to right, and the supplier below them. An arrow is one call to the supplier."""
    def draw(s, x, y):
        for i, name in enumerate(("build", "subscribe", "subscribe")):
            c = x + 54 + i * 106
            s.card(c - 49, y + 6, 98, 46, name, "acc" if not lazy and i == 0 else "mint" if lazy and i else "stone",
                   sub="no call" if lazy and i == 0 else "calls now" if lazy or not i else "same price")
            if (i > 0) == lazy:
                s.line(c, y + 56, c, y + 104, "ln", True)
        s.card(x + 5, y + 108, 310, 36, "the flour supplier", "sky")
        s.text(x + 160, y + 168, "2 calls, one for each subscriber" if lazy else "1 call, before a subscriber", "lbl")
    return draw

aria4 = ("Two panels with three moments: build, subscribe, and subscribe. With Mono.just, the only call to the supplier comes at the build, and the two subscribers "
         "get the same price. With fromCallable or defer, the build makes no call, and each subscribe makes one call.")
FIG4 = figure("Mono.just made its one call at assembly, and the two lazy factories made a call for each subscription",
              "Time goes from left to right. Each arrow is one call to `fetchFlourPrice`.",
              compare(aria4, 176, ("Mono.just(call())", calls(False)), ("fromCallable or defer", calls(True))),
              compare(aria4, 176, ("Mono.just(call())", calls(False)), ("fromCallable or defer", calls(True)), wide=False),
              "One run of `LazyDemo` on the test Mac. The Kotlin twin printed the same numbers.")

# ------------------------------------------------------------------ part 6
S5 = f"""Give `subscribe` an error lambda each time. With no error lambda, a failure becomes lines in the log, and your code continues.

`FirstFluxDemo` ends with a `Mono` that fails. Its subscriber has only the `onNext` lambda:

{pair('''Mono<String> cake = Mono.error(new IllegalStateException("out of flour"));
cake.subscribe(c -> System.out.println("got " + c));         // no error lambda
System.out.println("main carries on");''', '''val cake: Mono<String> = Mono.error(IllegalStateException("out of flour"))
cake.subscribe {{ c -> println("got $c") }}                    // no error lambda
println("main carries on")''')}

On the test Mac, this part of the demo printed:

```text
[ERROR] (main) Operator called default onErrorDropped - reactor.core.Exceptions$ErrorCallbackNotImplemented: java.lang.IllegalStateException: out of flour
...
main carries on
```

`subscribe` threw nothing, and `main` continued. A test that does not read the log passes.

Why does Reactor not throw? Rule 2.13 of Reactive Streams says that `onError` returns normally. So the subscriber that `subscribe` builds for you cannot throw the error to your code. It gives the error to a hook: a method that Reactor calls for an error with no handler. The default hook is `onErrorDropped`, and it writes the error to the log.

With an error lambda, the same failure reaches your code:

{pair('''cake.subscribe(
        c -> System.out.println("got " + c),
        e -> System.out.println("failed: " + e));            // the error lambda''', '''cake.subscribe(
    {{ c -> println("got $c") }},
    {{ e -> println("failed: $e") }})                          // the error lambda''')}

On the test Mac, the demo then printed `failed: java.lang.IllegalStateException: out of flour`, and the `[ERROR]` lines did not come.

`block()` is different, because it returns to your thread. On the test Mac, `block()` on the same `Mono` threw the `IllegalStateException` in `main`.

The limit of an error lambda: it is the last stop. It cannot replace the value or start a new attempt. The operators for that are the subject of the lesson on errors, retries and timeouts.

Next action: do the box below, and add the error lambda."""

def dropped(wide):
    label = ("Flow in four steps. A Mono fails with out of flour. The subscriber has no error lambda. "
             "Reactor gives the error to the default hook, onErrorDropped. The result is an ERROR line in the log, and main gets no exception.")
    cards = [("Mono.error", "out of flour", "stone"), ("subscribe", "no error lambda", "sky"),
             ("onErrorDropped", "the default hook", "stone"), ("ERROR log line", "main gets no error", "acc")]
    if wide:
        s = Svg(700, 62, label)
        for i, (t, sub, hue) in enumerate(cards):
            x = 8 + i * 176
            s.card(x, 8, 156, 46, t, hue, sub=sub)
            if i:
                s.line(x - 20, 31, x - 4, 31, "ln", head=True)
        return s.svg()
    s = Svg(340, 264, label)
    for i, (t, sub, hue) in enumerate(cards):
        y = 8 + i * 64
        s.card(50, y, 240, 46, t, hue, sub=sub)
        if i:
            s.line(170, y - 18, 170, y - 4, "ln", head=True)
    return s.svg()

FIG5 = figure("With no error lambda, the failure ends as an ERROR line in the log, and main gets no exception",
              "The path of the `out of flour` error in the last part of `FirstFluxDemo`, from the source to the log.",
              dropped(True), dropped(False),
              "One run on the test Mac with Reactor 3.8.8. With an error lambda, the demo printed `failed: java.lang.IllegalStateException: out of flour` and no `[ERROR]` line.")

# ------------------------------------------------------------------ compare, worked example and drill code
CJ = """// eager: fetchFlourPrice runs here, one time, before just() is called
Mono<String> eager = Mono.just(supplier.fetchFlourPrice());

// lazy: the lambda runs for each subscription
Mono<String> lazy = Mono.fromCallable(() -> supplier.fetchFlourPrice());

// lazy: build a full publisher for each subscription
Mono<Booking> booking = Mono.defer(() -> kitchen.book(order, ovens.nextFreeSlot()));"""
CK = """// eager: fetchFlourPrice runs here, one time, before just() is called
val eager: Mono<String> = Mono.just(supplier.fetchFlourPrice())

// lazy: the lambda runs for each subscription
val lazy: Mono<String> = Mono.fromCallable { supplier.fetchFlourPrice() }

// lazy: build a full publisher for each subscription
val booking: Mono<Booking> = Mono.defer { kitchen.book(order, ovens.nextFreeSlot()) }"""
W0J = """Mono<Booking> book(CakeOrder order) {
    Slot slot = ovens.nextFreeSlot();                    // reads the oven schedule now
    log.info("booking {} into {}", order.cake(), slot);
    return kitchen.book(order, slot);                    // a cold Mono: books on subscribe
}"""
W0K = """fun book(order: CakeOrder): Mono<Booking> {
    val slot = ovens.nextFreeSlot()                      // reads the oven schedule now
    log.info("booking {} into {}", order.cake, slot)
    return kitchen.book(order, slot)                     // a cold Mono: books on subscribe
}"""
W2J = """Mono<Booking> book(CakeOrder order) {
    return Mono.defer(() -> {
        Slot slot = ovens.nextFreeSlot();                // 1. for each attempt
        log.info("booking {} into {}", order.cake(), slot);   // 2. for each attempt
        return kitchen.book(order, slot);                // 3. the cold call
    });
}"""
W2K = """fun book(order: CakeOrder): Mono<Booking> =
    Mono.defer {
        val slot = ovens.nextFreeSlot()                  // 1. for each attempt
        log.info("booking {} into {}", order.cake, slot) // 2. for each attempt
        kitchen.book(order, slot)                        // 3. the cold call
    }"""
W3J = """Mono<Booking> m = bakery.book(order);
assertThat(ovens.lookups()).isZero();       // nothing at assembly
m.block();
m.block();
assertThat(ovens.lookups()).isEqualTo(2);   // one lookup for each subscription"""
W3K = """val m = bakery.book(order)
assertThat(ovens.lookups()).isZero()        // nothing at assembly
m.block()
m.block()
assertThat(ovens.lookups()).isEqualTo(2)    // one lookup for each subscription"""
DJ = """Mono<Integer> loavesLeft(String kind) {
    return Mono.fromCallable(() -> stock.countLoaves(kind));
}

// proof: a fake stock room that counts its calls
AtomicInteger calls = new AtomicInteger();
Stock stock = kind -> { calls.incrementAndGet(); return null; };
Mono<Integer> m = new Shelf(stock).loavesLeft("spelt");
assert calls.get() == 0;            // lazy
assert m.block() == null;           // empty Mono: block() returns null
assert calls.get() == 1;            // one call for each subscription"""
DK = """fun loavesLeft(kind: String): Mono<Int> =
    Mono.fromCallable { stock.countLoaves(kind) }      // a null result gives an empty Mono

// proof: a fake stock room that counts its calls (fun interface Stock { fun countLoaves(kind: String): Int? })
val calls = AtomicInteger()
val stock = Stock { calls.incrementAndGet(); null }
val m = Shelf(stock).loavesLeft("spelt")
check(calls.get() == 0)        // lazy
check(m.block() == null)       // empty Mono: block() returns null
check(calls.get() == 1)        // one call for each subscription"""

REF = "https://github.com/reactor/reactor-core/blob/3.8.x/docs/modules/ROOT/pages/"

# ------------------------------------------------------------------ the record
L = {
 "id": "rx-02",
 "format": 2,
 "title": "Mono and Flux: nothing happens until you subscribe",
 "minutes": 60,
 "goal": "By the end, you can tell what runs when you build a Reactor chain and what runs when you subscribe. You can predict how many times a cold `Mono` does its work, and choose between `Mono.just`, `fromCallable` and `defer`.",
 "before": [
  {"id": "rx-01", "idea": "A publisher sends an item only after the subscriber asks for it with `request(n)`."},
  {"id": "exec-06", "idea": "A `CompletableFuture` from `supplyAsync` starts its work at once, before you ask for the result."}
 ],
 "warmup": {
  "q": "How many times does this code call `fetchFlourPrice()`?\n\n```java\nMono<String> price = Mono.just(supplier.fetchFlourPrice());\nprice.block();\nprice.block();\n```",
  "options": ["Zero times: nothing runs before a subscriber asks", "One time, when the code builds the `Mono`", "Two times, one for each `block()`", "Three times: one to build and one for each `block()`"],
  "answer": 1,
  "why": "On the test Mac, `LazyDemo` counted 1 call at assembly and still 1 call after two subscriptions. Java calculates the argument `supplier.fetchFlourPrice()` before it calls `Mono.just`. `Mono.just` then gives that one value to each subscriber. \"Nothing happens before you subscribe\" is true for the code in an operator. It is not true for an argument."
 },
 "sections": [
  {"h": "Flux for many items, Mono for one or none", "body": S0, "figure": FIG0,
   "refs": [{"title": "Reactor reference: Flux, an asynchronous sequence of 0-N items (source)", "url": REF + "coreFeatures/flux.adoc", "kind": "docs"},
            {"title": "Reactor reference: Mono, an asynchronous 0-1 result (source)", "url": REF + "coreFeatures/mono.adoc", "kind": "docs"}],
   "try": {"title": "Read the signals of a Flux", "minutes": 3,
    "steps": ["Read `FirstFluxDemo`, and write the order of the lines that you expect from the first `subscribe`.",
              "Run the command of the box from the `labs` folder.",
              "Find the `request` line, and write what the subscriber asked for."],
    "code": jv("FirstFluxDemo"),
    "expect": "`log()` prints `onSubscribe`, then `request(unbounded)`, then each `onNext` with your `got ...` line after it, then `onComplete()` and `done`. On the test Mac, a `doOnRequest` in the same place printed 9223372036854775807, which is `Long.MAX_VALUE`. The last lines of the output are an `[ERROR]` log entry. The part on the error lambda explains it."}},
  {"h": "Assembly builds the chain, and subscribe starts the work", "body": S1, "figure": FIG1,
   "refs": [{"title": "Reactor reference: introduction to reactive programming (source)", "url": REF + "reactiveProgramming.adoc", "kind": "docs"}],
   "try": {"title": "Count what runs, and when", "minutes": 4,
    "steps": ["Read the first half of `AssemblyDemo`, and write the two counts that you expect.",
              "Run the command of the box from the `labs` folder.",
              "Run `ThreePassesDemo` with the same command and the new class name.",
              "Mark each line of its output with \"up\" or \"down\"."],
    "code": jv("AssemblyDemo"),
    "expect": "`AssemblyDemo` prints `after assembly: map ran 0 times`, three prices, and `after subscribe: map ran 3 times`. `ThreePassesDemo` prints `assembly is done` first. Then the two `subscribe reaches` lines and the two `request reaches` lines name `map` before `range`: up. Each `item` line names `range` before `map`: down."}},
  {"h": "An operator returns a new Flux", "body": S2, "figure": FIG2,
   "try": {"title": "Fix the filter", "minutes": 2,
    "steps": ["Open `AssemblyDemo` from the box above, and find the line with `filter`.",
              "Join that line and the `subscribe` line into one chain, as the second code pair shows.",
              "Run the demo again."],
    "expect": "Before the change, the demo prints three `big order` lines: 5, 50 and 500 loaves. After the change, the test Mac printed two lines: `big order: 50 loaves` and `big order: 500 loaves`."}},
  {"h": "A cold publisher does its work again for each subscriber", "body": S3, "figure": FIG3,
   "refs": [{"title": "Reactor reference: hot versus cold (source)", "url": REF + "advancedFeatures/reactor-hotCold.adoc", "kind": "docs"}],
   "try": {"title": "Bake one cake two times", "minutes": 4,
    "steps": ["Read `ColdDemo`, and write the number of cakes that you expect.",
              "Run the command of the box from the `labs` folder.",
              "Replace the `subscribe` line and the `block` line with one chain. Java: `String handedOver = cake.doOnNext(c -> System.out.println(\"shop log: \" + c)).block();`. Kotlin: `val handedOver = cake.doOnNext { println(\"shop log: $it\") }.block()`.",
              "Run the demo again."],
    "code": jv("ColdDemo"),
    "expect": "The first run prints two `oven: baking the cake for order-42` lines, and the last line is `cakes baked: 2`. The shop log has `cake-1`, and the customer gets `cake-2`. With one chain, the test Mac printed one oven line, `shop log: cake-1`, `handed to the customer: cake-1` and `cakes baked: 1`."}},
  {"h": "Mono.just takes a value, and fromCallable takes a job", "body": S4, "figure": FIG4,
   "try": {"title": "Count the calls of three factories", "minutes": 3,
    "steps": ["Read `LazyDemo`. For each of the three factories, write the calls at assembly and the calls after two subscriptions.",
              "Run the command of the box from the `labs` folder.",
              "In the `defer` line, change `Mono.just` to `Mono.justOrEmpty`, and run the demo again."],
    "code": jv("LazyDemo"),
    "expect": "`just`: 1 call at assembly, and still 1 after two subscriptions. `fromCallable` and `defer`: 0 at assembly, and 2 after two subscriptions. With `justOrEmpty` in the `defer`, the test Mac printed the same numbers: `defer` delays its full lambda. With no `defer` around it, `Mono.justOrEmpty(fetchFlourPrice())` made 1 call at assembly."}},
  {"h": "A subscribe with no error lambda only writes a log line", "body": S5, "figure": FIG5,
   "try": {"title": "Add the error lambda", "minutes": 3,
    "steps": ["Run `FirstFluxDemo` with the command of the box, and find the `[ERROR]` line.",
              "Add an error lambda to the second `subscribe`, as the second code pair of this part shows.",
              "Run the demo again."],
    "code": jv("FirstFluxDemo"),
    "expect": "The first run prints `[ERROR] (main) Operator called default onErrorDropped` with `ErrorCallbackNotImplemented` and `out of flour`, and it prints `main carries on`. No exception reaches `main`. After the change, the test Mac printed `failed: java.lang.IllegalStateException: out of flour` and then `main carries on`, with no `[ERROR]` line."}}
 ],
 "analogy": "At a bakery, you fill in an order form for a cake, and nobody bakes while you write. The bakery starts when you sign the form and hand it over. A Reactor chain is the form, and `subscribe` is the signature. The picture breaks at the second signature. A clerk who gets the same form two times asks a question. A cold `Mono` bakes a second cake.",
 "in_your_world": "You meet this each time a method returns a `Mono` or a `Flux`. Examples are a reactive HTTP client, a reactive database driver, and a controller method in Spring WebFlux. In such code, the framework calls `subscribe` for you, so your job is to return one chain. Search your code for `Mono.just(` with a method call in the parentheses. Search also for a `Mono` that the code subscribes to and then returns.",
 "mistake": "The usual mistake is `Mono.just(client.call())`, written to \"make the call reactive\". The call runs at assembly on the thread of the caller, and a `retry` after it starts no new call. It shows as a retry that never helps, or as a value that is old. Wrap the call in `Mono.fromCallable`, or in `Mono.defer` if the call returns a `Mono`. A test with a counter finds it: 0 calls after assembly, and 2 calls after two subscriptions.",
 "compare": {
  "title": "Eager and lazy Monos in Java and Kotlin",
  "java": {"title": "Prices.java", "src": CJ},
  "kotlin": {"title": "Prices.kt", "src": CK},
  "note": "The calls are the same Reactor API in the two languages. The trap is the same too, because it is the order of evaluation: Kotlin calculates `supplier.fetchFlourPrice()` before `Mono.just` runs, as Java does. On the test Mac, the Kotlin twin of `LazyDemo` printed the same six numbers. In Kotlin, a lambda after the call makes the lazy forms shorter: `Mono.fromCallable { ... }`."
 },
 "worked": {
  "title": "Make a booking method lazy",
  "steps": [
   {"say": "This method books a cake order into a slot of the oven schedule and sends the booking to the kitchen. It returns a `Mono`, so it looks lazy. Mark the lines that run when the code calls `book(order)`, and the lines that run on subscribe.",
    "code": W0J, "lang": "java", "alt_code": W0K, "alt_lang": "kotlin"},
   {"say": "The slot lookup and the log line run when the code calls the method, one time. Only the booking runs on subscribe. Now a caller adds `.retry(2)`. In this example, the first attempt fails because a second order took the slot. Each retry subscribes again to `kitchen.book(order, slot)` with the same slot, so all three attempts fail.", "code": "", "lang": ""},
   {"say": "Move the full body into `defer`. Now each subscription, and so each retry, gets a new slot, writes a log line and books again.",
    "code": W2J, "lang": "java", "alt_code": W2K, "alt_lang": "kotlin"},
   {"say": "Check the method with a counter, as the task does. Build the `Mono`, and check for zero slot lookups. Subscribe two times, and check for two lookups.",
    "code": W3J, "lang": "java", "alt_code": W3K, "alt_lang": "kotlin"}
  ]
 },
 "lab": {
  "title": "Make an eager lookup lazy, and count subscriptions",
  "minutes": 15,
  "files": [f"{lab}/main/{P}/OrderLookup.java", f"{lab}/main/{P}/OrderBook.java", f"{lab}/main/{P}/Subscriptions.java"],
  "run": "./gradlew :reactive:test --tests 'workbench.reactive.l02.*'",
  "steps": [
   "Read `OrderBook`, a slow client for the order book of the bakery. `fetchStatus` returns a status such as `\"READY\"`, or `null` for an unknown order. Do not change this file.",
   "Run the tests, and read the messages. On the test Mac, all six tests failed before the fix.",
   "Write `OrderLookup.status` again, so that each subscription calls the order book. Use the factory that also makes an empty `Mono` from `null`.",
   "Write `OrderLookup.statuses` again, so that it looks up an order only when the subscriber requests it. You need two operators.",
   "Write `Subscriptions.counted`: a `Mono` that adds 1 to the counter for each subscription and does not change the values. Run the tests until all six pass."
  ],
  "hints": [
   "`Mono.fromCallable(() -> book.fetchStatus(orderId))` does three jobs: it is lazy, it makes `onError` from an exception, and it makes an empty `Mono` from `null`.",
   "`Flux.fromIterable(ids)` sends the ids one at a time. `.map(book::fetchStatus)` then calls the order book for each id that the subscriber requests. `take(2)` requests only two.",
   "`doOnSubscribe` runs a side effect one time for each subscription. `Mono.defer(() -> { counter.incrementAndGet(); return source; })` is a second way."
  ],
  "done_when": "All six tests in `LazinessTest` pass."
 },
 "drill": {
  "title": "Wrap a blocking lookup from memory",
  "minutes": 4,
  "prompt": "Close this page. `stock.countLoaves(kind)` is a blocking call that returns an `Integer`, or `null` for a kind of bread that the bakery does not sell. Write `Mono<Integer> loavesLeft(String kind)`. It must be lazy, call the stock room one time for each subscription, and give an empty `Mono` for `null`. Then write three lines that prove it with an `AtomicInteger`.",
  "answer": {"lang": "java", "src": DJ, "alt": {"lang": "kotlin", "src": DK}}
 },
 "recap": [
  "A `Flux` sends zero to many items, and a `Mono` sends one item at most. Neither type can send `null`.",
  "Assembly only builds a chain of objects. Your lambdas run after `subscribe`, one time for each subscription.",
  "An operator returns a new object. A result that you do not use is a step that never runs.",
  "A cold publisher does its work again for each subscriber, and `block()` is a subscriber.",
  "`Mono.just(call())` runs the call at assembly, one time. Use `fromCallable` for a value and `defer` for code that returns a publisher.",
  "A `subscribe` with no error lambda writes a failure to the log, and the code continues."
 ],
 "quiz": [
  {"q": "What does this code print?\n\n```java\nFlux<String> f = Flux.just(\"rye\", \"spelt\")\n        .map(s -> { System.out.println(\"map \" + s); return s.toUpperCase(); });\nSystem.out.println(\"built\");\n```",
   "options": ["`map rye`, `map spelt`, and then `built`", "Only `built`", "`built`, and then `map rye` and `map spelt`", "Nothing, because no code subscribes"],
   "answer": 1,
   "why": "Assembly keeps the lambda and does not call it. No code subscribes to `f`, so `map` never runs. On the test Mac, the same code printed only `built`."},
  {"q": "`oven.bake(order)` returns a cold `Mono<Cake>` from `fromCallable`. A handler runs `Mono<Cake> c = oven.bake(order); c.subscribe(log::record); return c.block();`. How many cakes does the oven bake?",
   "options": ["Two, one for each subscription", "One, because the two calls use the same `Mono` object", "Zero, because `subscribe` and `block` cancel each other", "One or two, because the result depends on the thread order"],
   "answer": 0,
   "why": "A cold publisher runs one time for each subscriber, and `subscribe` and `block` are two subscriptions. On the test Mac, `ColdDemo` baked two cakes for one order. Put the log in the chain with `doOnNext`."},
  {"q": "`stock.countLoaves(kind)` is a blocking call that can return `null`. Which line gives a lazy `Mono` that makes the call for each subscription and is empty for `null`?",
   "options": ["`Mono.just(stock.countLoaves(kind))`", "`Mono.justOrEmpty(stock.countLoaves(kind))`", "`Mono.defer(() -> Mono.just(stock.countLoaves(kind)))`", "`Mono.fromCallable(() -> stock.countLoaves(kind))`"],
   "answer": 3,
   "why": "`fromCallable` calls the lambda for each subscription, and it makes an empty `Mono` from `null`. `justOrEmpty` accepts `null`, and its argument still runs at assembly. `Mono.just(null)` throws `NullPointerException`, also in a `defer`."},
  {"q": "You subscribe to `Mono.error(new IllegalStateException(\"out of flour\"))` with only an `onNext` lambda. What occurs?",
   "options": ["`subscribe` throws the exception to your code", "Nothing: Reactor ignores an error that has no handler in the chain", "Reactor writes an `[ERROR]` log line, and your code continues", "The JVM prints a stack trace and stops"],
   "answer": 2,
   "why": "With no error lambda, Reactor gives the error to its `onErrorDropped` hook, and the default hook writes it to the log. On the test Mac, `main` continued and printed `main carries on`."},
  {"q": "You call `flux.subscribe(item -> box(item))` with one lambda. What demand does that subscriber send to the source?",
   "options": ["`request(1)` before each item", "`request(Long.MAX_VALUE)`: no limit", "`request(256)`, and then more in batches", "No request before the first item arrives"],
   "answer": 1,
   "why": "A subscriber from lambdas requests all items, and `log()` shows it as `request(unbounded)`. In the terms of the specification, that is demand with no limit (rule 3.17): this subscriber gives no backpressure.",
   "from": "rx-01"}
 ],
 "flashcards": [
  {"front": "When does the lambda in `flux.map(...)` run?", "back": "After `subscribe`, one time for each item of each subscription. Never at assembly, and never if no code subscribes."},
  {"front": "The code subscribes three times to `Mono.just(fetch())`. How many times does `fetch()` run?", "back": "One time, at assembly, before `just` is called. All three subscribers get the same value."},
  {"front": "What does `Mono.fromCallable` do with an exception and with a `null` result?", "back": "The exception becomes `onError`. `null` gives an empty `Mono`: only `onComplete`."},
  {"front": "What is a cold publisher?", "back": "A publisher that does its work again, from the start, for each subscriber. Most Reactor sources are cold."},
  {"front": "`orderSizes.filter(n -> n > 10);` is a line by itself, and then `orderSizes.subscribe(...)`. Does the filter run?", "back": "No. An operator returns a new `Flux`. The code did not keep it, so `orderSizes` has no filter."},
  {"front": "When do you use `Mono.defer` and not `Mono.fromCallable`?", "back": "When the code returns a `Mono`, or must read state for each subscription, such as the next free slot or the clock."},
  {"front": "What occurs when a `Mono` fails and `subscribe` has no error lambda?", "back": "Reactor writes `ErrorCallbackNotImplemented` to the log at the ERROR level. No exception reaches your code."}
 ],
 "terms": [
  {"term": "Flux", "plain": "A Reactor publisher of zero to many items. It can end with `onComplete` or `onError`."},
  {"term": "Mono", "plain": "A Reactor publisher of one item at most. A `Mono<Void>` sends only `onComplete` or `onError`."},
  {"term": "Operator", "plain": "A method such as `map` or `filter`. It wraps a publisher and returns a new one with one more step."},
  {"term": "Assembly", "plain": "The time when you call operators to build the chain. Reactor makes objects, and none of your lambdas run."},
  {"term": "Subscription time", "plain": "The time when the code calls `subscribe` or `block`. The operators link up, the demand goes up, and the source starts."},
  {"term": "Cold publisher", "plain": "A publisher that does its work again for each subscriber."},
  {"term": "Hook", "plain": "A method that Reactor calls for a case with no handler, such as an error that no lambda takes."}
 ],
 "explain_back": {
  "prompt": "A teammate wrapped a call that fails sometimes as `Mono.just(supplier.fetchFlourPrice()).retry(3)`. The log shows only one attempt. Explain the cause and the fix.",
  "answer": "`supplier.fetchFlourPrice()` is an argument of `Mono.just`, so Java runs it one time, before a `Mono` exists. If it throws, the exception leaves the method before `retry` is in the chain. If it returns, `Mono.just` keeps that one value. `retry` subscribes again, and a new subscription to `just` runs no new call. `Mono.fromCallable(() -> supplier.fetchFlourPrice())` moves the call to subscription time, so each retry is a new attempt."
 },
 "deeper": {
  "minutes": 5,
  "body": "Two more factories have the eager trap of `Mono.just`. The results below are from the test Mac.\n\n`Flux.fromStream(stream)` takes a Java `Stream`, and a `Stream` works one time. The first subscriber got `[a, b]`. The second subscriber got `IllegalStateException: stream has already been operated upon or closed`. With a supplier, `Flux.fromStream(() -> orders.streamToday())`, each of two subscribers got `[a, b]`.\n\n`Mono.fromFuture(future)` takes a `CompletableFuture`, and that future runs before you give it to Reactor. The call ran one time at assembly, and two subscriptions started no new call. With a supplier, `Mono.fromFuture(() -> client.sendAsync(request))`, the call ran zero times at assembly and two times for two subscriptions."
 },
 "sources": [
  {"title": "Reactor reference: introduction to reactive programming (source)", "url": REF + "reactiveProgramming.adoc"},
  {"title": "Reactor reference: Flux, an asynchronous sequence of 0-N items (source)", "url": REF + "coreFeatures/flux.adoc"},
  {"title": "Reactor reference: Mono, an asynchronous 0-1 result (source)", "url": REF + "coreFeatures/mono.adoc"},
  {"title": "Reactor reference: hot versus cold (source)", "url": REF + "advancedFeatures/reactor-hotCold.adoc"},
  {"title": "Reactive Streams for the JVM: specification (rule 2.13)", "url": "https://github.com/reactive-streams/reactive-streams-jvm/blob/master/README.md"}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/rx02_stage.py)
from rx02_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/rx-02.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
