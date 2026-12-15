"""Lesson rx-08, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/rx08.py

Each number and each output in this lesson comes from a run on the test Mac (Apple M2 Max, 12 cores,
macOS 27.0.1, OpenJDK 25.0.5, Reactor 3.8.8). The runs are listed in brief/retrofit/rx-08.md.
"""
import json, pathlib, sys, textwrap
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, figure, tw

lab = "labs/reactive/src"
P = "java/workbench/reactive/l08"
K = "kotlin/workbench/reactive/l08"
read = lambda p: (ROOT / p).read_text()
demo = lambda name: f"./gradlew :reactive:demo -Pmain=workbench.reactive.l08.{name}"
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
def cut(name, ext, first, last):
    """The lines of a demo file from the line with `first` to the text `last`, with no indent."""
    src = read(f"{lab}/demo/{P if ext == 'java' else K}/{name}.{ext}")
    a = src.index(first)
    a = src.rfind("\n", 0, a) + 1
    b = src.index(last, a) + len(last)
    return textwrap.dedent(src[a:b])
def has(name, ext, *lines):
    """Stop when a line that the text shows is not in the demo file."""
    src = read(f"{lab}/demo/{P if ext == 'java' else K}/{name}.{ext}")
    for line in lines:
        assert line in src, (name, line)

# One helper that the kit (fig2.py) does not have: rows of cards, one row for each chain.
def tgrid(wide, rows, label, cw, left=200, heads=None):
    """rows: (name, [(text, sub, hue)]). cw: (card width of the wide drawing, of the phone drawing).
    left: where the cards of the wide drawing start. A text can be a pair: (wide text, phone text)."""
    pick = lambda t: (t[0] if wide else t[1]) if isinstance(t, tuple) else t
    n = len(rows)
    if wide:
        w, gap, top = cw[0], 12, (24 if heads else 8)
        s = Svg(700, top + n * 54, label)
        for j, h in enumerate(heads or []):
            s.text(left + j * (w + gap) + w / 2, 15, h, "cap mute")
        for i, (name, cards) in enumerate(rows):
            y = top + i * 54
            s.text(10, y + 26.5, name, "lbl", "start")
            for j, (text, sub, hue) in enumerate(cards):
                s.card(left + j * (w + gap), y, w, 44, pick(text), hue, sub=pick(sub))
        return s.svg()
    w, gap = cw[1], 6
    s = Svg(340, 6 + n * 72, label)
    for i, (name, cards) in enumerate(rows):
        y = 6 + i * 72
        s.text(10, y + 14, name, "lbl", "start")
        for j, (text, sub, hue) in enumerate(cards):
            s.card(10 + j * (w + gap), y + 22, w, 42, pick(text), hue, sub=pick(sub))
    return s.svg()

# ------------------------------------------------------------------ part 1 (the video is on this part)
S0 = """Make a `Flux` hot when many subscribers need one connection. A cold `Flux` does its work again for each subscriber. A hot `Flux` has one connection, and a subscriber gets the items that come after it subscribed.

The oven of the bakery has a thermometer that sends five readings, one each 100 ms: 200 to 204. Screen A subscribes at once, and screen B subscribes 250 ms later. `HotColdDemo` counts the connections to the thermometer for five chains. On the test Mac, it printed:

```text
1. cold                      connections=2
     A=[200, 201, 202, 203, 204]
     B=[200, 201, 202, 203, 204]
2. share()                   connections=1
     A=[200, 201, 202, 203, 204]
     B=[202, 203, 204]
3. replay(1).refCount()      connections=1
     A=[200, 201, 202, 203, 204]
     B=[201, 202, 203, 204]
4. cache()                   connections=1
     A=[200, 201, 202, 203, 204]
     B=[200, 201, 202, 203, 204]
5. publish().autoConnect(2)  connections=1
     A=[200, 201, 202, 203, 204]
     B=[200, 201, 202, 203, 204]
```

The cold chain opened one connection for each screen. Each of the four operators makes one connection, and each gives a late subscriber a different start:

- `share()` connects for the first subscriber. B got only the new readings, from 202.
- `replay(1).refCount()` also keeps the last reading. B got 201, and then the new readings.
- `cache()` keeps each reading, so B got all five.
- `publish().autoConnect(2)` connects when the second subscriber arrives, so A and B got all five.

What happens when each subscriber leaves? `refCount` closes the connection, and the next subscriber opens a new one. `refCount(1, Duration.ofSeconds(5))` keeps the connection for 5 more seconds. `cache()` and `autoConnect` do not close it.

`cache()` has a cost. The Javadoc says that it keeps a number of items with no limit. For a source with no end, use `replay(n)`.

Next action: run the box below, and write the connections and the readings of screen B for each chain before you read the output."""

L0 = ("Five chains on one thermometer that sends the readings 200 to 204. Screen B subscribes 250 ms after screen A. "
      "Cold: 2 connections, and B got 200 to 204. share(): 1 connection, and B got 202, 203 and 204. "
      "replay(1).refCount(): 1 connection, and B got 201 to 204. cache(): 1 connection, and B got 200 to 204. "
      "publish().autoConnect(2): 1 connection, and B got 200 to 204.")
ROWS0 = [("Cold", [("2 connections", None, "stone"), ("200 to 204", "its own copy", "sky")]),
         ("share()", [("1 connection", None, "mint"), ("202, 203, 204", ("only the new readings", "only new readings"), "acc")]),
         ("replay(1).refCount()", [("1 connection", None, "mint"), ("201 to 204", ("the last reading first", "the last one first"), "sky")]),
         ("cache()", [("1 connection", None, "mint"), ("200 to 204", "each reading", "sky")]),
         ("publish().autoConnect(2)", [("1 connection", None, "mint"), ("200 to 204", ("it connected when B came", "when B came"), "sky")])]
FIG0 = figure("With share(), screen B got only the three readings that came after it subscribed",
              "One row for each chain of `HotColdDemo`. The first card is the number of connections to the thermometer. The second card is what screen B got.",
              tgrid(True, ROWS0, L0, (226, 157), left=224, heads=("connections", "screen B got")), tgrid(False, ROWS0, L0, (226, 157)),
              "`HotColdDemo` on the test Mac. Screen B subscribed 250 ms after screen A. Three runs in Java and one run in Kotlin printed the same lines.")

# ------------------------------------------------------------------ part 2
J_BELL = """Sinks.Many<OrderEvent> bell = Sinks.many().multicast().directBestEffort();
Flux<OrderEvent> live = bell.asFlux();                     // the kitchen screens subscribe to this
Sinks.EmitResult result = bell.tryEmitNext(event);         // a till calls this"""
K_BELL = """val bell: Sinks.Many<OrderEvent> = Sinks.many().multicast().directBestEffort()
val live: Flux<OrderEvent> = bell.asFlux()                 // the kitchen screens subscribe to this
val result: Sinks.EmitResult = bell.tryEmitNext(event)     // a till calls this"""
has("SinksDemo", "java", "results.add(sink.tryEmitNext(1));", "sink.asFlux().subscribe(", "Sinks.many().multicast().directBestEffort()")
has("SinksDemo", "kt", "results += sink.tryEmitNext(1)", "sink.asFlux().subscribe(", "Sinks.many().multicast().directBestEffort()")

S1 = """Use a sink when the values come from your own code and not from a publisher. A sink takes each value from a method call and gives it to its subscribers as a `Flux`.

In the bakery, each till rings a bell when a customer places an order. Each screen in the kitchen gets the event.

""" + pair(J_BELL, K_BELL) + """

`tryEmitNext` does not block, and it returns a result. The kind of sink decides which subscriber gets an item. `SinksDemo` runs one script on four kinds:

1. It sends item 1 with no subscriber.
2. A subscribes, and it sends item 2. B subscribes, and it sends item 3.
3. A and B leave. C subscribes, and it sends item 4.

On the test Mac, the first two kinds printed:

```text
1. multicast().onBackpressureBuffer()
   A, there before item 2:   [1, 2, 3]
   B, there before item 3:   [3]
   C, after A and B left:    [completed]
   the four results:         [OK, OK, OK, OK]
2. multicast().directBestEffort()
   A, there before item 2:   [2, 3]
   B, there before item 3:   [3]
   C, after A and B left:    [4]
   the four results:         [FAIL_ZERO_SUBSCRIBER, OK, OK, OK]
```

Read the four kinds from the output:

- `multicast().onBackpressureBuffer()` kept item 1 for its first subscriber. After A and B left, it completed C.
- `multicast().directBestEffort()` keeps no item. It refused item 1 with `FAIL_ZERO_SUBSCRIBER`, and it sent item 4 to C.
- `replay().limit(2)` gave a new subscriber the last two items. C got `[2, 3, 4]`.
- `unicast()` permits one subscriber. B and C got the error `sinks only allow a single Subscriber`.

A multicast sink is hot: B did not get the items that came before it. The first kind has a trap. Result 4 was `OK`, but C got only `completed`.

`Sinks.one()` is the sink for one value, and it gives a `Mono`.

Next action: run the box below, and write what A, B and C get from each kind before you read the output."""

L1 = ("What three subscribers got from four kinds of sink. A subscribed before item 2, B before item 3, and C after A and B left. "
      "Multicast with a buffer: A got 1, 2, 3; B got 3; C got only a completion. Multicast directBestEffort: A got 2, 3; B got 3; C got 4. "
      "Replay with a limit of 2: A got 1, 2, 3; B got 1, 2, 3; C got 2, 3, 4. Unicast: A got 1, 2, 3; B and C got an error.")
ROWS1 = [("Multicast, buffer", [("1, 2, 3", "to A", "sky"), ("3", "to B", "sky"), ("completed", "to C", "acc")]),
         ("Multicast, direct", [("2, 3", "to A", "sky"), ("3", "to B", "sky"), ("4", "to C", "mint")]),
         ("Replay, limit 2", [("1, 2, 3", "to A", "sky"), ("1, 2, 3", "to B", "sky"), ("2, 3, 4", "to C", "mint")]),
         ("Unicast", [("1, 2, 3", "to A", "sky"), ("error", "to B", "stone"), ("error", "to C", "stone")])]
FIG1 = figure("After A and B left, the multicast sink with a buffer only completed subscriber C",
              "One row for each kind of sink in `SinksDemo`. A subscribed before item 2, B before item 3, and C after A and B left.",
              tgrid(True, ROWS1, L1, (152, 102)), tgrid(False, ROWS1, L1, (152, 102)),
              "`SinksDemo` on the test Mac. \"Multicast, direct\" is `multicast().directBestEffort()`. One run in Java and one run in Kotlin printed the same lines.")

# ------------------------------------------------------------------ part 3
J_RING = "bell.emitNext(order, Sinks.EmitFailureHandler.busyLooping(Duration.ofSeconds(1)));"
K_RING = "bell.emitNext(order, Sinks.EmitFailureHandler.busyLooping(Duration.ofSeconds(1)))"
has("SinkRaceDemo", "java", J_RING)
has("SinkRaceDemo", "kt", K_RING)

S2 = """Call a sink from one thread at a time, or use `emitNext` with a handler that tries again. When two threads call `tryEmitNext` at the same moment, one call returns `FAIL_NON_SERIALIZED`. The item of that call does not arrive.

Why does the sink refuse a call? Rule 1.3 of Reactive Streams says that a subscriber gets its signals one after the other. The sink sees that a second call overlaps the first, and it obeys the rule.

`SinkRaceDemo` starts 8 threads for 8 tills. Each thread rings one bell 10,000 times. On the test Mac, one run printed:

```text
1. tryEmitNext                            6,304 of 80,000 orders arrived
   results: OK 6,304  FAIL_NON_SERIALIZED 73,696
2. emitNext with busyLooping             80,000 of 80,000 orders arrived
   results: OK 80,000
3. tryEmitNext in a synchronized block   80,000 of 80,000 orders arrived
   results: OK 80,000
4. emitNext with FAIL_FAST               10,264 of 80,000 orders arrived
   results: OK 10,264
   7 of 8 threads stopped with reactor.core.publisher.Sinks$EmissionException: Spec. Rule 1.3 - onSubscribe, onNext, onError and onComplete signaled to a Subscriber MUST be signaled serially.
```

In run 1, the sink refused 73,696 calls. A program that does not read the result loses those orders with no error and no log line. The number changes: in six runs, 6,193 to 13,170 orders arrived.

Runs 2 and 3 are the two fixes:

""" + pair(J_RING, K_RING) + """

- `busyLooping` tries the call again until the sink is free, for at most the given time. Its Javadoc says to make a new handler for each call.
- A lock around `tryEmitNext` lets one thread in at a time.

`FAIL_FAST` in run 4 is not a fix. `emitNext` threw an `EmissionException` in 7 of the 8 threads, and those threads stopped.

Next action: run the box below, and write the number of orders that arrive in each of the four runs before you read the output."""

ROWS2 = [("tryEmitNext", 6304, "6,304", "stone"), ("emitNext with busyLooping", 80000, "80,000", "mint"),
         ("tryEmitNext in a lock", 80000, "80,000", "mint"), ("emitNext with FAIL_FAST", 10264, "10,264", "stone")]
L2 = ("The number of orders that arrived of 80,000 that 8 threads sent to one sink. With tryEmitNext: 6,304. With emitNext and busyLooping: 80,000. "
      "With tryEmitNext in a synchronized block: 80,000. With emitNext and FAIL_FAST: 10,264.")
FIG2 = figure("With tryEmitNext from 8 threads, 6,304 of 80,000 orders arrived",
              "The orders that arrived at the subscriber, for each way to call the sink. Each of 8 threads sent 10,000 orders.",
              bars(ROWS2, 80000, L2, 0), bars(ROWS2, 80000, L2, 0, wide=False),
              "`SinkRaceDemo` on the test Mac, one run. In four runs in Java and two runs in Kotlin, run 1 gave 6,193 to 13,170 orders and run 4 gave 10,154 to 10,581. Your numbers will be different.")

# ------------------------------------------------------------------ part 4
J_SV = """StepVerifier.create(bake)                  // a Mono that gives "baked"
        .expectNext("baked")
        .expectComplete()
        .verify(Duration.ofSeconds(1));    // subscribe, check each signal, and wait at most 1 second"""
K_SV = """StepVerifier.create(bake)                  // a Mono that gives "baked"
    .expectNext("baked")
    .expectComplete()
    .verify(Duration.ofSeconds(1))         // subscribe, check each signal, and wait at most 1 second"""
has("StepVerifierDemo", "java", "StepVerifier.create(bake).expectNext(\"burnt\").expectComplete();", ".verify(Duration.ofSeconds(1));")
has("StepVerifierDemo", "kt", "StepVerifier.create(bake)", ".verify(Duration.ofSeconds(1))")

S3 = """End each `StepVerifier` with `verify()` and a time limit. `StepVerifier` is in the reactor-test library. It subscribes to a publisher, checks each signal in sequence, and fails at the first signal that is different.

""" + pair(J_SV, K_SV) + """

`StepVerifierDemo` has five small tests, and three of them break a rule. On the test Mac, it printed:

```text
1. no verify():     subscriptions=0, wrong expectation unnoticed
2. virtual time:    one day took 14 ms of real time
3. expectNoEvent first: expectation failed (expected no event: onSubscribe(reactor.core.publisher.MonoDelay$MonoDelayRunnable@c81cdd1))
4. built outside the supplier: VerifySubscriber timed out on reactor.core.publisher.MonoIgnoreThen$ThenIgnoreMain@281e3708
5. TestPublisher:   passed; the map requested some items
```

Four rules come from these lines:

1. No signal moves before `verify()`. Test 1 expected `burnt` from a `Mono` that gives `baked`. It made 0 subscriptions, so it did not fail.
2. Give `verify` a `Duration`. The Javadoc says that the default of `verify()` is no timeout.
3. `StepVerifier.withVirtualTime(supplier)` gives Reactor a clock that the test moves. Test 2 checked a delay of one day in 14 ms.
4. Make the publisher in the supplier. Test 4 made its `Mono.delay` before, so the delay used the real clock, and the test timed out.

Test 3 shows one more detail. The subscription is an event. Put `expectSubscription()` before `expectNoEvent(d)`.

`TestPublisher` is a source that the test controls. Test 5 sends two readings with `next(...)` and ends the stream with `complete()`.

Why not `block()` in a test? `block()` gives you one value. It cannot check the sequence of the signals, and it cannot move a clock.

Next action: run the box below, and write the result of each of the five tests before you read the output."""

L3 = ("Four tests of StepVerifierDemo. With no verify(): 0 subscriptions, so the wrong value was not seen. With virtual time: a delay of one day passed in 14 ms. "
      "With expectNoEvent as the first step: the test failed, because onSubscribe is an event. With a chain made before the supplier: the test timed out after 1 second.")
ROWS3 = [("No verify()", [("0 subscriptions", ("the test did not see the wrong value", "it did not see the wrong value"), "acc")]),
         ("Virtual time", [("one day in 14 ms", "passed", "mint")]),
         ("expectNoEvent first", [("failed", "onSubscribe is an event", "stone")]),
         ("Chain made too early", [("timed out after 1 second", "the delay used the real clock", "stone")])]
FIG3 = figure("With no verify(), the test made 0 subscriptions and did not see the wrong value",
              "One row for each of the first four tests of `StepVerifierDemo`. The card is the result of the test.",
              tgrid(True, ROWS3, L3, (480, 320)), tgrid(False, ROWS3, L3, (480, 320)),
              "`StepVerifierDemo` on the test Mac. Test 2 took 14 or 15 ms in three runs in Java and one run in Kotlin. Your time will be different.")

# ------------------------------------------------------------------ part 5
J_CP = """Mono<Integer> price = priceRow(cake).checkpoint("price-row");   // a name for this place
Flux<Integer> rows = Flux.range(1, 5).log("rows").take(2);      // print each signal at this place"""
K_CP = """val price: Mono<Int> = priceRow(cake).checkpoint("price-row")   // a name for this place
val rows: Flux<Int> = Flux.range(1, 5).log("rows").take(2)      // print each signal at this place"""
has("DebugDemo", "java", ".checkpoint(\"price-row\")", "Flux.range(1, 5).log(\"rows\").take(2)")
has("DebugDemo", "kt", ".checkpoint(\"price-row\")", "Flux.range(1, 5).log(\"rows\").take(2)")

S4 = """Put `checkpoint(name)` at the end of a chain that a method builds. When an error passes the checkpoint, Reactor adds the name to the error.

Why is the stack trace not enough? A method such as `priceRow(cake)` only builds the chain and returns. The error comes later, when the data moves, and then the method is not on the stack.

In `DebugDemo`, `priceRow` returns `Flux.just(2400, 2600).single()`. The cake has two price rows, and the code expects one. On the test Mac, the demo printed these lines (the lines that repeat are left out):

```text
1. no help
   java.lang.IndexOutOfBoundsException: Source emitted more than one item
   top frame: reactor.core.publisher.MonoSingle$SingleSubscriber.onNext(MonoSingle.java:135)
   any frame in priceRow(), where single() was written? false
2. checkpoint("price-row")
   Error has been observed at the following site(s):
   *__checkpoint -> price-row
3. checkpoint("price-row", true)
   Assembly trace from producer [reactor.core.publisher.MonoSingle], described as [price-row] :
   reactor.core.publisher.Mono.checkpoint(Mono.java:2319)
   workbench.reactive.l08.DebugDemo.main(DebugDemo.java:37)
```

- With no checkpoint, the top frame is a line of Reactor, and no frame is in `priceRow()`.
- `checkpoint("price-row")` adds the name. The Javadoc calls it a light checkpoint, because it records no stack trace.
- `checkpoint("price-row", true)` also records a stack trace when the chain is built. Here it gives line 37 of `DebugDemo`, the line of the checkpoint.

""" + pair(J_CP, K_CP) + """

`log("rows")` prints each signal that passes its place:

```text
[ INFO] (main) | onSubscribe([Synchronous Fuseable] FluxRange.RangeSubscription)
[ INFO] (main) | request(2)
[ INFO] (main) | onNext(1)
[ INFO] (main) | onNext(2)
[ INFO] (main) | cancel()
```

The lines show the thread (`main`), the request of `take(2)`, and the cancel after the second item.

Next action: run the box below, and find in each of the first three outputs the text that names a place in your code."""

L4 = ("What the error says about the place of the failed operator, for three chains of DebugDemo. With no checkpoint: MonoSingle.java:135, a line of Reactor. "
      "With checkpoint and a name: the name price-row. With checkpoint, a name and true: the name price-row and DebugDemo.java:37, the line of the checkpoint.")
ROWS4 = [("No checkpoint", [("MonoSingle.java:135", "a line of Reactor", "stone")]),
         ("checkpoint(name)", [("price-row", "the name that the code gave", "acc")]),
         ("checkpoint(name, true)", [("price-row, DebugDemo.java:37", "the name, and the line of the checkpoint", "sky")])]
FIG4 = figure("No stack frame named priceRow(), and checkpoint added the name price-row to the error",
              "One row for each of the first three chains of `DebugDemo`. The card is what the error says about the place.",
              tgrid(True, ROWS4, L4, (470, 320), left=210), tgrid(False, ROWS4, L4, (470, 320)),
              "`DebugDemo` on the test Mac, with Reactor 3.8.8. Three runs in Java printed the same lines. The Kotlin twin printed `DebugDemoKt.main(DebugDemo.kt:32)` for the line.")

# ------------------------------------------------------------------ part 6 (restored: the choice between Reactor and plain code)
SPRING = "https://docs.spring.io/spring-framework/reference/web/webflux/new-framework.html"
S5 = """Use plain code on virtual threads for one request and one reply. Use Reactor when the problem is a stream, or when the service is reactive from end to end.

The runs of this track give the reason. `WaitingCallsDemo` started 1,000 calls that each wait 120 ms. On the test Mac, blocking code on virtual threads took 134 to 140 ms, and Reactor took 168 to 174 ms. Reactor did not make the calls faster. Its gain is in the operators:

- Demand: with no limit in `flatMap`, the courier refused 180 of 200 bookings.
- A loss policy for a slow reader, such as `onBackpressureLatest`.
- A cancel signal that reaches the source, as with `switchMap`.
- A timeout, or a retry with backoff, in one line.

The [Spring reference](""" + SPRING + """) gives the same advice for a web service. A Spring MVC application that works needs no change. A service with blocking database calls, such as JDBC or JPA, fits Spring MVC best. For a large team, the reference names the steep learning curve. It tells you to start small and to measure the gain.

Choose with four questions:

1. Is the job one request and one reply, with clients that block? Use virtual threads.
2. Is the job a stream with readers of different speeds? Use Reactor.
3. Does the job join many calls with timeouts, retries and fan-out? Reactor fits. Coroutines are the alternative that reads from top to bottom.
4. Is the service reactive from end to end? Stay reactive, and keep each blocking call on `boundedElastic`.

In Kotlin, the library `kotlinx-coroutines-reactor` joins the two styles. `ReactorBridge.kt` in the coroutines lab uses its `mono { }` and `awaitSingle()`.

Two pages of the bakery show the difference. The first page reads one order from the database and shows it. One virtual thread waits for the one reply, and that wait is cheap. The second page sends the oven temperature to browsers that read at different speeds. Only demand or a loss policy stops the readings from growing in memory for a slow browser.

Next action: write the four questions for one service of your own, and name the tool for each endpoint."""

L5 = ("The tool that fits four kinds of job. One request and one reply: virtual threads, with plain code that blocks. A stream with slow readers: Reactor, "
      "with demand or a loss policy. Many calls that are joined: Reactor or coroutines. A service that is reactive from end to end: stay with Reactor.")
ROWS5 = [("One request, one reply", [("Virtual threads", "plain code that blocks", "sky")]),
         ("A stream, slow readers", [("Reactor", "demand or a loss policy", "acc")]),
         ("Many calls, joined", [("Reactor or coroutines", "timeouts, retries, fan-out", "sky")]),
         ("Reactive end to end", [("Stay with Reactor", ("blocking calls on boundedElastic", "blocking calls: boundedElastic"), "stone")])]
FIG5 = figure("Virtual threads fit one request and one reply, and Reactor fits a stream",
              "Four kinds of job, and the tool that fits each one.",
              tgrid(True, ROWS5, L5, (470, 320), left=210), tgrid(False, ROWS5, L5, (470, 320)),
              "Row 1 follows `WaitingCallsDemo` on the test Mac: 1,000 calls took 134 to 140 ms on virtual threads and 168 to 174 ms with Reactor. Rows 2 to 4 are advice, and no run of this lesson measured them.")


# ------------------------------------------------------------------ compare, worked, drill
CJ = ("// One connection to the thermometer for all screens, and a bell that 8 tills can ring\n"
      + cut("GraceDemo", "java", "static Flux<String> shared(", "\n    }") + "\n\n"
      + cut("SinkRaceDemo", "java", "static Sinks.EmitResult ringSafely(", "\n    }"))
CK = ("// One connection to the thermometer for all screens, and a bell that 8 tills can ring\n"
      + cut("GraceDemo", "kt", "private fun shared(", ".refCount(1, Duration.ofSeconds(5))") + "\n\n"
      + cut("SinkRaceDemo", "kt", "private fun ringSafely(", "\n}"))

W0J = cut("PollerTestDemo", "java", "static Mono<Status> awaitDone(", "\n    }")
W0K = cut("PollerTestDemo", "kt", "private fun awaitDone(", ".timeout(Duration.ofMinutes(5))")
W1J = cut("PollerTestDemo", "java", "FakeOven oven = new FakeOven(", "// a limit on the real clock")
W1K = cut("PollerTestDemo", "kt", "val oven = FakeOven(", "// a limit on the real clock")
W2J = cut("PollerTestDemo", "java", "FakeOven stuck = new FakeOven(", ".verify(Duration.ofSeconds(1));\n        System").rsplit("\n", 1)[0]
W2K = cut("PollerTestDemo", "kt", "val stuck = FakeOven(", ".verify(Duration.ofSeconds(1))\n    println").rsplit("\n", 1)[0]
W3 = """1. DONE at the third answer: passed in 73 ms of real time, with 3 calls to the oven
2. an oven that is never done: TimeoutException, passed in 0 ms of real time, with 9 calls to the oven"""
DJ = """StepVerifier.withVirtualTime(() -> Mono.delay(Duration.ofHours(1)).thenReturn("cooled"))
        .expectSubscription()                   // the subscription is an event
        .expectNoEvent(Duration.ofHours(1))     // no signal for one hour on the virtual clock
        .expectNext("cooled")
        .expectComplete()
        .verify(Duration.ofSeconds(1));         // a limit on the real clock"""
DK = """StepVerifier.withVirtualTime { Mono.delay(Duration.ofHours(1)).thenReturn("cooled") }
    .expectSubscription()                       // the subscription is an event
    .expectNoEvent(Duration.ofHours(1))         // no signal for one hour on the virtual clock
    .expectNext("cooled")
    .expectComplete()
    .verify(Duration.ofSeconds(1))              // a limit on the real clock"""

REF = "https://github.com/reactor/reactor-core/blob/3.8.x/"
FLUX = REF + "reactor-core/src/main/java/reactor/core/publisher/Flux.java"
SINKS = REF + "reactor-core/src/main/java/reactor/core/publisher/Sinks.java"
SV = REF + "reactor-test/src/main/java/reactor/test/StepVerifier.java"
HOTCOLD = REF + "docs/modules/ROOT/pages/advancedFeatures/reactor-hotCold.adoc"
TESTING = REF + "docs/modules/ROOT/pages/testing.adoc"

L = {
 "id": "rx-08",
 "format": 2,
 "title": "Hot and cold publishers, Sinks, and StepVerifier",
 "minutes": 65,
 "goal": "By the end, you can share one source between many subscribers and choose what a late subscriber gets. You can send values to a sink from many threads with no loss. You can test a chain that waits with `StepVerifier`, and find a failed operator with `checkpoint`.",
 "before": [
  {"id": "rx-02", "idea": "A cold publisher does its work again for each subscriber, and no work starts before a subscription."},
  {"id": "rx-05", "idea": "`timeout` and a retry with backoff wait on a clock, so a test of them needs a clock that the test controls."}
 ],
 "warmup": {
  "q": "A thermometer sends a reading each 100 ms. Screen A subscribes to `thermometer.share()` at 0 ms, and screen B subscribes at 250 ms. Which reading does B get first?",
  "options": ["The first reading, because `share()` starts again for each subscriber",
              "The reading of 200 ms, because `share()` keeps the last reading",
              "The reading of 300 ms",
              "No reading, because `share()` permits one subscriber"],
  "answer": 2,
  "why": "`share()` makes one connection, and a subscriber gets only the readings that come after it subscribed. On the test Mac, `HotColdDemo` printed `B=[202, 203, 204]` for `share()`: 202 is the reading of 300 ms. With `replay(1).refCount()`, B got 201 first."
 },
 "sections": [
  {"h": "A cold Flux connects again for each subscriber, and a hot Flux has one connection", "body": S0, "figure": FIG0,
   "refs": [{"title": "Reactor reference: hot and cold publishers (source, 3.8.x)", "url": HOTCOLD, "kind": "docs"},
            {"title": "Flux Javadoc source, reactor-core 3.8.x (share, replay, cache)", "url": FLUX, "kind": "docs"}],
   "try": {"title": "Share one thermometer in five ways", "minutes": 4,
    "steps": ["Read `HotColdDemo`. For each of its five chains, write the connections and the readings of screen B.",
              "Run the command of the box from the `labs` folder.",
              "In chain 3, change `replay(1)` to `replay(2)`, and run the demo again."],
    "code": jv("HotColdDemo"),
    "expect": "The cold chain prints `connections=2`, and the four other chains print `connections=1`. B gets all five readings in chains 1, 4 and 5, `[202, 203, 204]` with `share()`, and `[201, 202, 203, 204]` with `replay(1).refCount()`. With `replay(2)`, a copy of the demo on the test Mac printed `B=[200, 201, 202, 203, 204]`. The two readings before 250 ms are 200 and 201."}},
  {"h": "A sink sends values from your code to the subscribers that are there", "body": S1, "figure": FIG1,
   "refs": [{"title": "Sinks source, reactor-core 3.8.x", "url": SINKS, "kind": "docs"}],
   "try": {"title": "Run one script on four kinds of sink", "minutes": 4,
    "steps": ["Read `script` in `SinksDemo`. For each of the four kinds, write what A, B and C get.",
              "Run the command of the box from the `labs` folder.",
              "In kind 3, change `replay().limit(2)` to `replay().all()`, and run the demo again."],
    "code": jv("SinksDemo"),
    "expect": "Kind 1 prints `[1, 2, 3]`, `[3]` and `[completed]`. Kind 2 prints `[2, 3]`, `[3]` and `[4]`. Kind 3 prints `[1, 2, 3]`, `[1, 2, 3]` and `[2, 3, 4]`. In kind 4, B and C get an error, and the last result is `FAIL_CANCELLED`. With `replay().all()`, a copy of the demo on the test Mac printed `[1, 2, 3, 4]` for C."}},
  {"h": "A sink refuses a call that overlaps a call from a different thread", "body": S2, "figure": FIG2,
   "refs": [{"title": "Sinks source, reactor-core 3.8.x (EmitResult, EmitFailureHandler.busyLooping)", "url": SINKS, "kind": "docs"},
            {"title": "Reactive Streams specification for the JVM, rule 1.3", "url": "https://github.com/reactive-streams/reactive-streams-jvm/blob/master/README.md", "kind": "docs"}],
   "try": {"title": "Ring one bell from 8 threads", "minutes": 4,
    "steps": ["Read `SinkRaceDemo`, and write the number of orders that you expect in each of the four runs.",
              "Run the command of the box from the `labs` folder.",
              "Run the command again, and compare the two numbers of run 1."],
    "code": jv("SinkRaceDemo"),
    "expect": "Runs 2 and 3 print 80,000 of 80,000. On the test Mac, run 1 printed 6,193 to 13,170 orders in six runs, and each other call got `FAIL_NON_SERIALIZED`. Run 4 printed 10,154 to 10,581 orders, and 7 of 8 threads stopped with an `EmissionException`. Your numbers of runs 1 and 4 will be different in each run."}},
  {"h": "StepVerifier checks each signal, and virtual time moves the clock", "body": S3, "figure": FIG3,
   "refs": [{"title": "Reactor reference: testing (source, 3.8.x)", "url": TESTING, "kind": "docs"},
            {"title": "StepVerifier source, reactor-test 3.8.x", "url": SV, "kind": "docs"}],
   "try": {"title": "Break the rules of StepVerifier", "minutes": 5,
    "steps": ["Read `StepVerifierDemo`. For each of its five tests, write if it passes, fails or checks nothing.",
              "Run the command of the box from the `labs` folder.",
              "In test 1, add `.verify()` after `expectComplete()`, and run the demo again."],
    "code": jv("StepVerifierDemo"),
    "expect": "Line 1 prints `subscriptions=0`. Line 2 prints a small time: 14 or 15 ms on the test Mac. Line 3 prints `expected no event: onSubscribe(...)`, and line 4 prints `VerifySubscriber timed out`. Line 5 prints `passed`. With `.verify()` in test 1, a copy of the demo stopped with `AssertionError: expectation \"expectNext(burnt)\" failed (expected value: burnt; actual value: baked)`."}},
  {"h": "Name the place of an error with checkpoint, and print each signal with log", "body": S4, "figure": FIG4,
   "refs": [{"title": "Flux Javadoc source, reactor-core 3.8.x (checkpoint, log)", "url": FLUX, "kind": "docs"}],
   "try": {"title": "Find the operator that failed", "minutes": 4,
    "steps": ["Read `DebugDemo`, and write the requests and the last signal that `log(\"rows\")` prints.",
              "Run the command of the box from the `labs` folder.",
              "In chain 4, remove `.take(2)`, and run the demo again."],
    "code": jv("DebugDemo"),
    "expect": "The three errors print `Source emitted more than one item`, the top frame `MonoSingle.java:135` and `false` for a frame in `priceRow()`. Chain 2 adds `checkpoint -> price-row`, and chain 3 adds `DebugDemo.main(DebugDemo.java:37)`. The log prints `request(2)`, two `onNext` lines and `cancel()`. With no `take(2)`, a copy of the demo on the test Mac printed `request(unbounded)`, `onNext(1)` to `onNext(5)` and `onComplete()`."}},
  {"h": "Choose Reactor for a stream, and plain code on virtual threads for one request and one reply", "body": S5, "figure": FIG5,
   "refs": [{"title": "Spring Framework reference: WebFlux overview, Applicability", "url": SPRING, "kind": "docs"}]}
 ],
 "analogy": "A cold `Flux` is a recording of a radio show: each person who presses play gets it from the first word. A hot `Flux` is the live show: a person who comes late gets what comes after that moment. `replay(1)` is a show that repeats its last message for each new person.\n\nThe picture breaks at the empty room. A radio station sends its show to an empty room. With `refCount`, the show stops when the last subscriber leaves, and the next subscriber starts it again.",
 "in_your_world": "You meet this where many readers need one source: a live price, a status feed, a configuration that the program reads again after some minutes. Search your code for `.cache()` on a `Flux` with no end and for `tryEmitNext(` with a result that no code reads. Search your tests for a `StepVerifier` chain with no `verify`. For a method that builds a chain and returns it, add a `checkpoint` with a name.",
 "mistake": "The usual mistake is a call to `tryEmitNext` from many threads with a result that no code reads. No error comes, and the items go away. On the test Mac, 6,193 to 13,170 of 80,000 orders arrived. Use `emitNext` with a new `busyLooping` handler for each call, or put a lock around the call.",
 "compare": {
  "title": "A shared thermometer and a safe bell, in Java and Kotlin",
  "java": {"title": "GraceDemo.java and SinkRaceDemo.java", "src": CJ},
  "kotlin": {"title": "GraceDemo.kt and SinkRaceDemo.kt", "src": CK},
  "note": "The Reactor calls are the same in the two languages. `refCount(1, Duration.ofSeconds(5))` waits 5 seconds after the last subscriber left before it closes the connection. In `GraceDemo`, screen A left and screen B arrived 100 ms later. With `replay(1).refCount()`, the oven got 2 connections, and B started again at reading 200. With the 5 seconds, the oven got 1 connection, and B got `[202, 203, 204]`. `ringSafely` is run 2 of `SinkRaceDemo`: all 80,000 orders arrived."
 },
 "worked": {
  "title": "Test a poller of 5 minutes in milliseconds",
  "steps": [
   {"say": "After a cake goes in the oven, a poller asks the oven for the status each 30 seconds. It stops at the first `DONE`, and it stops with an error after 5 minutes. With the real clock, one test needs 90 seconds and the other test needs 5 minutes. Decide how to test this code before you read the next step.",
    "code": W0J, "lang": "java", "alt_code": W0K, "alt_lang": "kotlin"},
   {"say": "The first test uses an oven that answers `BAKING`, `BAKING` and `DONE`. `withVirtualTime` gets the chain from a supplier, so `Flux.interval` and `timeout` use the virtual clock. `expectSubscription()` comes first. Then the test checks that no signal comes in 89 seconds, moves the clock 1 more second, and expects `DONE`.",
    "code": W1J, "lang": "java", "alt_code": W1K, "alt_lang": "kotlin"},
   {"say": "The second test uses an oven that is never done. `thenAwait` moves the clock 5 minutes, and the test expects a `TimeoutException`. `verify(Duration.ofSeconds(1))` is a limit on the real clock. With it, a mistake in the test fails after 1 second and does not stop the build.",
    "code": W2J, "lang": "java", "alt_code": W2K, "alt_lang": "kotlin"},
   {"say": "Run `PollerTestDemo` to see the result. On the test Mac, the first test passed in 66 to 74 ms and the second test in 0 ms. The oven got 3 calls in the first test. In the second test it got 9 calls, at 30 to 270 seconds, and the timeout came at 300 seconds. A copy of the first test with `expectNoEvent(Duration.ofSeconds(90))` and no `thenAwait` also passed.",
    "code": W3, "lang": "text"}
  ]
 },
 "lab": {
  "title": "An order bell for the kitchen and two shared feeds",
  "minutes": 15,
  "files": [f"{lab}/main/{P}/OrderBell.java", f"{lab}/main/{P}/SharedFeeds.java", f"{lab}/main/{P}/OrderEvent.java"],
  "run": "./gradlew :reactive:test --tests 'workbench.reactive.l08.*'",
  "steps": [
   "Read the Javadoc in `OrderBell` and `SharedFeeds`, and run the tests. On the test Mac, all six tests failed with `UnsupportedOperationException` before the fix.",
   "Write `OrderBell`: choose the kind of sink from the Javadoc of `live()`, and make `ring` safe for 8 threads.",
   "Write `shareWithLatest`: one connection, the last reading for a late subscriber, and no connection after the last subscriber left.",
   "Write `cacheFor`: the price list loads one time in each `ttl`.",
   "Run the tests until all six pass, and then run them one more time."
  ],
  "hints": [
   "`but some elements were not expected: [OrderEvent[orderId=order-0, type=placed]]` means that the sink kept an event for its first subscriber. `[completions seen by the new screen] Expecting AtomicInteger(1)` means that the sink completed after its subscribers left.",
   "`[events received] Expecting AtomicInteger(3153) to have value: 16000` means that no code read the result of `tryEmitNext`. Your number will be different. `[till threads that died with an exception] Expecting AtomicInteger(7)` means `FAIL_FAST`.",
   "`[late subscriber, right after subscribing] Expecting actual: []` means `share()`. `[cancelled after the last subscriber left] Expecting value to be true but was false` means `cache()`, `autoConnect()` or a `refCount` with a time. `[after 6 minutes] expected: 2 but was: 1` means `Mono.cache()` with no time."
  ],
  "done_when": "All six tests in `HotPublishersTest` pass, two times."
 },
 "drill": {
  "title": "A test of one hour that takes milliseconds",
  "minutes": 4,
  "prompt": "Close this page. A cake cools for one hour before the baker ices it. Write a `StepVerifier` test for `Mono.delay(Duration.ofHours(1)).thenReturn(\"cooled\")`. The test must show that no signal comes before the hour is over, and then `cooled` and the completion. It must take milliseconds, and it must have a limit on the real clock.\n\nThen compare it with the answer. On the test Mac, the Java answer passed in 5 ms.",
  "answer": {"lang": "java", "src": DJ, "alt": {"lang": "kotlin", "src": DK}}
 },
 "recap": [
  "A cold `Flux` connects again for each subscriber. `share()`, `replay(n).refCount()` and `cache()` make one connection and decide what a late subscriber gets.",
  "A sink sends values from your code to subscribers, and its kind decides who gets an item: multicast, replay or unicast.",
  "A sink refuses a call that overlaps a call from a different thread. Use `emitNext` with `busyLooping`, or a lock.",
  "A `StepVerifier` checks nothing before `verify()`. `withVirtualTime` tests a long wait in milliseconds when the supplier makes the chain.",
  "`checkpoint(name)` adds a name of a place in your code to an error, and `log()` prints each signal at one place.",
  "Use plain code on virtual threads for one request and one reply. Use Reactor for a stream, or in a service that is reactive from end to end."
 ],
 "quiz": [
  {"q": "`thermometer()` returns a cold `Flux` that opens a connection to the oven. Six screens subscribe to it, with no operator between. How many connections does the oven get?",
   "options": ["1", "6", "2, because Reactor shares a connection between three subscribers", "0, because no screen calls `block()`"],
   "answer": 1,
   "why": "A cold publisher does its work again for each subscriber. On the test Mac, `HotColdDemo` printed `connections=2` for two screens on the cold chain, and `connections=1` with `share()`.",
   "from": "rx-02"},
  {"q": "Many screens share one connection to the thermometer. A screen that starts late must show the last reading at once. The connection must close when no screen is there. Which chain fits?",
   "options": ["`readings.share()`", "`readings.cache()`", "`readings.replay(1).refCount()`", "`readings.replay(1).autoConnect()`, because it closes the connection after the first screen left"],
   "answer": 2,
   "why": "In the task of this lesson, `share()` gave the late subscriber no reading at once: the test printed `Expecting actual: []`. `cache()` and `replay(1).autoConnect()` did not close the connection: `[cancelled after the last subscriber left] Expecting value to be true but was false`."},
  {"q": "Two till threads call `bell.tryEmitNext(event)` on one sink at the same moment. No code reads the result. What can happen?",
   "options": ["The two events arrive, in the sequence of the calls", "One call returns `FAIL_NON_SERIALIZED`, and its event does not arrive", "The sink keeps the second event in a buffer and sends it after the first event is done", "The second call throws a `ConcurrentModificationException`"],
   "answer": 1,
   "why": "The sink refuses a call that overlaps a call from a different thread. On the test Mac, `SinkRaceDemo` printed `OK 6,304  FAIL_NON_SERIALIZED 73,696` for 8 threads and 80,000 calls. `tryEmitNext` throws no exception: only `emitNext` with `FAIL_FAST` threw one."},
  {"q": "A test is `StepVerifier.create(orders.cancel(\"order-42\")).expectNext(\"CANCELLED\").expectComplete();`. The code of `cancel` has a bug, but the test passes. Why?",
   "options": ["`expectComplete()` does not look at the value", "No subscription starts before `verify()`, so the test checks nothing", "`StepVerifier` fails only on an error signal and not on a wrong value in a stream", "The value arrives on a different thread"],
   "answer": 1,
   "why": "On the test Mac, the test of `StepVerifierDemo` with no `verify()` printed `subscriptions=0`. With `.verify()` added, it failed with `expected value: burnt; actual value: baked`."},
  {"q": "`Mono<String> slow = Mono.delay(Duration.ofDays(1)).thenReturn(\"stale\");` is one line. The next line is `StepVerifier.withVirtualTime(() -> slow)`, with `thenAwait(Duration.ofDays(1))` and `verify(Duration.ofSeconds(1))`. What is the result?",
   "options": ["The test passes in milliseconds", "The test waits one day", "The test fails after 1 second with `VerifySubscriber timed out`", "The test fails at once, because a virtual clock permits no `thenAwait`"],
   "answer": 2,
   "why": "The delay was made before `withVirtualTime` put the virtual clock in place, so it uses the real clock. On the test Mac, test 4 of `StepVerifierDemo` printed `VerifySubscriber timed out`. With the delay made in the supplier, test 2 passed in 14 ms."}
 ],
 "flashcards": [
  {"front": "Cold or hot: which one does its work again for each subscriber?", "back": "Cold. Two screens on a cold thermometer made 2 connections."},
  {"front": "What does a late subscriber get from `share()`, `replay(1).refCount()` and `cache()`?", "back": "`share()`: only new items. `replay(1).refCount()`: the last item, and then new items. `cache()`: each item from the start."},
  {"front": "What does `refCount()` do when the last subscriber leaves?", "back": "It closes the connection. The next subscriber opens a new one. `refCount(1, Duration)` waits for the given time first."},
  {"front": "Two threads call `tryEmitNext` at the same moment. What does one of them get?", "back": "`FAIL_NON_SERIALIZED`, and its item does not arrive. Use `emitNext` with `busyLooping`, or a lock."},
  {"front": "A `StepVerifier` chain ends with `expectComplete()`. What does it check?", "back": "Nothing. No subscription starts before `verify()` or `verifyComplete()`."},
  {"front": "Where do you make the publisher for `StepVerifier.withVirtualTime`?", "back": "In the supplier. A `Mono.delay` that was made before uses the real clock, and the test times out."},
  {"front": "What does `checkpoint(\"price-row\")` add to an error?", "back": "The name `price-row`, as a place that the error passed. With `true` as the second argument, also the line of the checkpoint."}
 ],
 "terms": [
  {"term": "Cold publisher", "plain": "A publisher that does its work again for each subscriber, from the start."},
  {"term": "Hot publisher", "plain": "A publisher with one shared connection. A subscriber gets what comes after it subscribed."},
  {"term": "refCount", "plain": "The operator that connects for the first subscriber and closes the connection when the last subscriber leaves."},
  {"term": "Sink", "plain": "An object that takes values from method calls and gives them to subscribers as a `Flux` or a `Mono`."},
  {"term": "EmitResult", "plain": "The result of `tryEmitNext`: `OK`, or a reason such as `FAIL_NON_SERIALIZED` or `FAIL_ZERO_SUBSCRIBER`."},
  {"term": "Virtual time", "plain": "A clock that a test moves, in place of the real clock, for delays, intervals and timeouts."},
  {"term": "Checkpoint", "plain": "A named place in a chain. Reactor adds the name to an error that passes it."}
 ],
 "explain_back": {
  "prompt": "A teammate asks: \"Two screens subscribe to the same `Flux` of readings. Do they share one connection?\" Explain it, and say what you use for a screen that starts late.",
  "answer": "Not by default. A `Flux` is cold: each subscriber starts the work again, so two screens make two connections. An operator makes it hot. `share()` makes one connection, and a late screen gets only the readings that come after it subscribed. For a screen that must show a value at once, I use `replay(1).refCount()`: the late screen gets the last reading first. `refCount` closes the connection when the last screen leaves. I do not use `cache()` on a source with no end, because it keeps each item."
 },
 "deeper": {
  "minutes": 4,
  "body": "Four more results from scratch runs on the test Mac, with Reactor 3.8.8.\n\nA subscriber after the end. A chain with `share()` got a new subscriber after the source completed. The oven got a second connection, and the subscriber got all five readings. With `cache()`, the oven kept 1 connection, and the subscriber got the five readings in 2 ms.\n\nA cache with a time. `Mono.fromCallable(load).cache(Duration.ofMillis(200))` gave 1 and 1 to two subscribers. After 300 ms, the next subscriber got 2, and the load ran 2 times. This is the form for a price list that the program reads again after some minutes.\n\nAll items for a new subscriber. With `Sinks.many().replay().all()` in `SinksDemo`, subscriber C got `[1, 2, 3, 4]`.\n\nThe real clock. A `StepVerifier.create` test of `Mono.delay(Duration.ofSeconds(1))` took 1,006 ms. The same form of test for a delay of one hour took 5 ms with `withVirtualTime`."
 },
 "sources": [
  {"title": "Reactor reference: hot and cold publishers (source, 3.8.x)", "url": HOTCOLD},
  {"title": "Flux Javadoc source: share, replay, cache, checkpoint, log (reactor-core 3.8.x)", "url": FLUX},
  {"title": "Sinks source: the kinds of sink, EmitResult, EmitFailureHandler (reactor-core 3.8.x)", "url": SINKS},
  {"title": "StepVerifier source (reactor-test 3.8.x)", "url": SV},
  {"title": "Reactor reference: testing (source, 3.8.x)", "url": TESTING}
 ]
}
out = ROOT / "content/lessons/rx-08.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
