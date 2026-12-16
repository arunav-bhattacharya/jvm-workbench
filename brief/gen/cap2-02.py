"""Lesson cap2-02, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/cap2-02.py

Each number in this lesson comes from a run on the test Mac (Apple M2 Max, 12 cores, macOS 27.0.1,
OpenJDK 25.0.5, Kotlin 2.4.21, kotlinx.coroutines 1.11.0). The runs are listed in brief/retrofit/cap2-02.md.
"""
import json, pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, compare, figure

lab = "labs/quotes/src"
J, K = "java/workbench/quotes/l02", "kotlin/workbench/quotes/l02"
read = lambda p: (ROOT / p).read_text()


def demo(name):
    """The code of a box: a Kotlin demo with its Java twin."""
    run = lambda c: f"./gradlew :quotes:demo -Pmain=workbench.quotes.l02.{c}"
    return {"lang": "kotlin", "title": f"{name}.kt", "src": read(f"{lab}/demo/{K}/{name}.kt"), "run": run(f"{name}Kt"),
            "file": f"{lab}/demo/{K}/{name}.kt",
            "alt": {"lang": "java", "title": f"{name}Java.java", "src": read(f"{lab}/demo/{J}/{name}Java.java"), "run": run(f"{name}Java"),
                    "file": f"{lab}/demo/{J}/{name}Java.java"}}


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


SOL = f"{lab}/solution/{K}"
NAMES = ["Northline", "Eastgate", "Fjord"]

# ------------------------------------------------------------------ part 1: the fan-out (the video is here, index 0)
S0 = f"""Start the three calls together, and wait for all of them after that. Then the request takes the time of the slowest courier, and not the sum of the three.

This lesson writes the source of the prices. For each request, it asks Northline, Eastgate and Fjord, and it keeps the lowest price. To start many calls at once and to collect their results is a fan-out.

In the lab, each courier is a `Provider`: a name, and the suspend function `quote(destination)`. A suspend function can wait and give its thread back during the wait.

{pair('''suspend fun allPrices(destination: String): List<Quote> = coroutineScope {
    providers.map { p -> async { p.quote(destination) } }   // 1. start the three calls
        .awaitAll()                                         // 2. then wait for the three results
}''', '''// Java equivalent with Reactor: Mono.zip subscribes to the three sources at once
Mono<List<Quote>> allPrices(String destination) {
    return Mono.zip(northline.quote(destination), eastgate.quote(destination), fjord.quote(destination))
            .map(t -> List.of(t.getT1(), t.getT2(), t.getT3()));
}''')}

`async` starts a coroutine and returns a `Deferred` at once. A `Deferred` is a result that comes later. `coroutineScope` is the parent of the three calls. It waits for each of them, so no call continues after the function returns.

`FanOutDemo` uses three invented couriers that need 120, 300 and 200 ms. On the test Mac, it printed:

```text
one after another:        620 ms  [northline 12.45, eastgate 12.41, fjord 12.43]
async, all at once:       300 ms  [northline 12.45, eastgate 12.41, fjord 12.43]
```

The prices are the same, and the second form needs half the time. The Kotlin demo runs on virtual time: a test clock that skips each `delay` and counts it. So its times are exact. The Java twin runs in real time. In three runs, it took 666 to 679 ms and 303 to 308 ms.

Now the slowest courier decides the time of the request. What if it needs 2 seconds? The part on the deadline gives the answer.

Next action: run the box below, and compare the first two lines."""


def turn_panel(together):
    """Three calls as bars in time. One unit of length is the same in the two panels."""
    def draw(s, x, y):
        x0, k, at = x + 84, 232 / 620, 0
        for i, (n, ms) in enumerate(zip(NAMES, (120, 300, 200))):
            yy = y + i * 34
            s.text(x, yy + 17, n, "cap", "start")
            s.rect(x0 + (0 if together else at * k), yy, ms * k, 24, "bar " + ("acc" if together and i == 1 else "mint"), rx=3)
            at += ms
        s.line(x0, y + 112, x + 318, y + 112, "ln", True)
        s.text(x, y + 116, "time", "cap mute", "start")
        s.text(x + 160, y + 142, f"three prices after {300 if together else 620} ms", "cap")
    return draw


aria0 = ("Two panels with three calls as bars in time: Northline 120 milliseconds, Eastgate 300 and Fjord 200. Left, one after another: the bars make a stair, and the three prices "
         "are there after 620 milliseconds. Right, all at once: the bars start together, and the longest bar, Eastgate, ends at 300 milliseconds.")
A0, B0 = ("One after another", turn_panel(False)), ("All at once", turn_panel(True))
FIG0 = figure("When the calls start together, the slowest courier decides the time, and not the sum",
              "The three calls of one request. The length of a bar is the time of the courier.",
              compare(aria0, 150, A0, B0), compare(aria0, 150, A0, B0, wide=False),
              "The couriers of `FanOutDemo` need 120, 300 and 200 ms. The times are on virtual time, so they are exact.")

# ------------------------------------------------------------------ part 2: the deadline
S1 = f"""Give each call its own timer, and not one timer for the full request. Then a late courier loses only its own answer.

A deadline is the moment when the request must have an answer. `withTimeoutOrNull` is a timer for a block of code. At the deadline it cancels the block and returns `null`:

{pair('''providers.map { p ->
    async { withTimeoutOrNull(deadline) { p.quote(destination) } }   // null if this courier is late
}''', '''// Java equivalent with Reactor: a timeout for each source, and then "no answer"
Mono<Optional<Quote>> inTime(Mono<Quote> call) {
    return call.timeout(DEADLINE)
            .map(Optional::of)
            .onErrorResume(TimeoutException.class, e -> Mono.just(Optional.empty()));
}''')}

Why not one timer around all three calls? `FanOutDemo` runs the two forms with a deadline of 250 ms. Eastgate needs 300 ms, so it is late:

```text
one 250 ms timer for all: 250 ms  null
a 250 ms timer for each:  250 ms  [northline 12.45, null, fjord 12.43]
```

The two forms end at the same moment. With one timer, the cancel goes to the full block, and the prices of Northline and Fjord are lost. They were there at 120 and 200 ms. With a timer for each call, only the price of Eastgate is missing, and the client gets 12.43 from Fjord.

Is the request still inside its deadline? Yes. The three calls start together, so the three timers end together.

The price of Eastgate was lower: 12.41. The client does not get it. That is the decision of a deadline: a price in time is better than the lowest price too late.

A cancel does not stop each kind of work. A coroutine stops at its next suspension point: a place where it can wait, such as `delay`. A courier client that blocks its thread continues until its call returns.

Next action: run the box below with a deadline of 100 ms, and write the last line that you expect."""


def timer_panel(each):
    def draw(s, x, y):
        x0, k = x + 84, 0.6
        cut = x0 + 250 * k
        s.text(cut, y + 10, "timer: 250 ms", "cap")
        for i, (n, ms, price) in enumerate(zip(NAMES, (120, 250, 200), ("12.45", "no answer", "12.43"))):
            yy = y + 24 + i * 34
            s.text(x, yy + 17, n, "cap", "start")
            s.rect(x0, yy, ms * k - 3, 24, "bar " + ("acc" if each and i == 1 else "mint"), rx=3)
            s.text(cut + 12, yy + 17, price if each else "lost", "cap", "start")
        s.line(cut, y + 18, cut, y + 130, "ln-r")
        s.text(x + 160, y + 154, "the client gets 12.43" if each else "the client gets no price", "cap")
    return draw


aria1 = ("Two panels with the three calls and a timer at 250 milliseconds. Left, one timer for all: Northline answered at 120 and Fjord at 200, but all three results are lost, and the client gets no price. "
         "Right, a timer for each call: only Eastgate has no answer, and the client gets 12.43 from Fjord.")
A1, B1 = ("One timer for all three", timer_panel(False)), ("A timer for each call", timer_panel(True))
FIG1 = figure("One timer for all three loses two good prices, and a timer for each call loses only the late one",
              "The three calls of one request, with a deadline of 250 ms. Eastgate needs 300 ms.",
              compare(aria1, 162, A1, B1), compare(aria1, 162, A1, B1, wide=False),
              "The results of `FanOutDemo` on virtual time. The two forms end at 250 ms.")

# ------------------------------------------------------------------ part 3: a supervisor
S2 = """Use `supervisorScope` when one answer is sufficient. In a `coroutineScope`, one courier that fails stops the two others.

A coroutine scope treats its children as one piece of work. When a child throws, the scope cancels the other children and throws the exception again. That is correct when a request needs each result. A price needs only one courier.

In a `supervisorScope`, each child fails alone. The exception of a failed `async` stays in its `Deferred`. `await()` throws it, and you catch it there. A failed courier then counts as "no answer".

```kotlin
val answers = supervisorScope {
    providers
        .map { p -> async { withTimeoutOrNull(deadline) { p.quote(destination) } } }
        .map { it.awaitOrNull() }        // a courier that failed gives null too
}.filterNotNull()
```

```java
// Java equivalent with Reactor: each source handles its own error, so the zip never sees one
Mono<Optional<Quote>> alone(Mono<Quote> call) {
    return call.map(Optional::of)
            .onErrorResume(e -> Mono.just(Optional.empty()));
}
```

`FailAloneDemo` runs the same three calls in the two scopes. Northline fails at 50 ms. Fjord gives up at 100 ms, because its own client has a timer. Eastgate answers at 300 ms. Two of its three lines are:

```text
coroutineScope, awaitAll                 at  50 ms  failed: IOException: northline 503
supervisorScope, rethrow only our cancel at 300 ms  answers [null, null, eastgate 12.41]
```

In the first scope, one bad courier cost the request two others. In the second scope, the client gets a price.

Cancellation still goes down. If you cancel a `supervisorScope`, it cancels each child. Only the way up is different: the failure of a child does not go to the parent.

In Reactor, `Mono.zip` has the same problem as `coroutineScope`. In the Java twin, one source with an error failed the zip after 61 to 69 ms. With `onErrorResume` on each source, the zip gave the price of Eastgate after 306 to 311 ms.

Next action: run the box below, and compare the first line with the third."""


def tree_panel(supervisor):
    def draw(s, x, y):
        cx = [x + 49, x + 160, x + 271]
        s.card(x + 60, y, 200, 48, "supervisorScope" if supervisor else "coroutineScope", "sky" if supervisor else "acc",
               sub="cancels no other call" if supervisor else "cancels the others")
        subs = ("fails", "12.41", "no answer") if supervisor else ("fails", "cancelled", "cancelled")
        for i, (n, t) in enumerate(zip(NAMES, subs)):
            top, sx = y + 52, x + 160 + (i - 1) * 62
            if i == 0 and not supervisor:
                s.line(cx[0], y + 112, sx, top + 4, "ln", True)
            elif supervisor:
                s.line(sx, top, cx[i], y + 112, "ln-b")
            else:
                s.line(sx, top, cx[i], y + 110, "ln", True)
            s.card(cx[i] - 49, y + 116, 98, 48, n, "mint" if supervisor and i == 1 else "stone", sub=t)
    return draw


aria2 = ("Two panels with a scope at the top and three calls under it. Left, coroutineScope: Northline fails, the failure goes up to the scope, and the scope cancels Eastgate and Fjord. "
         "Right, supervisorScope: Northline fails alone, Eastgate answers 12.41, and Fjord has no answer because of its own timer.")
A2, B2 = ("The failure goes up", tree_panel(False)), ("The failure stays in the call", tree_panel(True))
FIG2 = figure("In a coroutineScope, one courier that fails stops the two others",
              "The scope and its three calls. A solid arrow is a failure or a cancel, and a dotted line is \"belongs to\".",
              compare(aria2, 172, A2, B2), compare(aria2, 172, A2, B2, wide=False),
              "The calls of `FailAloneDemo`. On virtual time, the left form failed at 50 ms, and the right form answered at 300 ms.")

# ------------------------------------------------------------------ part 4: whose cancel is it?
AWAIT_K = same_as(f"{SOL}/BestQuote.kt", """private suspend fun Deferred<Quote?>.awaitOrNull(): Quote? =
    try {
        await()
    } catch (e: CancellationException) {
        currentCoroutineContext().ensureActive()   // 1. is this request cancelled? then throw
        null                                        // 2. no: only the call of the courier ended
    } catch (e: Exception) {
        null                                        // 3. the courier failed
    }""")
S3 = f"""When you catch a `CancellationException`, ask first if your own coroutine is cancelled. If it is not, the cancel came from somewhere else.

A `CancellationException` is the signal of a cancel. The usual rule is to throw it again, because the parent must see that the work stopped. Here the usual rule breaks the request. A timer also uses this exception: `withTimeout` throws a `TimeoutCancellationException`, and that is a `CancellationException`.

The client of Fjord has such a timer of 100 ms. So `await()` can throw this exception for two reasons:

- Your request was cancelled, because the customer hung up. Stop the work.
- Only the call of the courier ended. Continue with the two others.

`ensureActive()` tells them apart. It throws if the current coroutine is cancelled, and it does nothing if not:

{pair(AWAIT_K, '''// Java equivalent with Reactor: a cancel is not an error there, so each error can become "no answer"
Mono<Optional<Quote>> awaitOrNull(Mono<Quote> call) {
    return call.map(Optional::of)
            .onErrorResume(e -> Mono.just(Optional.empty()))
            .defaultIfEmpty(Optional.empty());
}''')}

The second line of `FailAloneDemo` shows the bug. This version throws each `CancellationException` again:

```text
supervisorScope, rethrow every cancel    at 100 ms  failed: TimeoutCancellationException: Timed out after 100ms
```

The request had a supervisor, and it still failed at 100 ms. The timer of one courier ended the full request, and the price of Eastgate was lost.

Does Reactor have this trap? No. In Reactor, a cancel is not an error signal. But a source that completes with no value ends a `Mono.zip` with no value. In a test on the test Mac, `Mono.zip` returned an empty result at once and cancelled the two other calls. `defaultIfEmpty` gives that case a value.

Next action: run the box below, and find the time when the second version fails."""


def whose(wide):
    label = ("A decision. A CancellationException arrives at await. ensureActive decides. It throws when the request itself is cancelled, and then the work stops. "
             "It returns when only the call of the courier ended, and then the courier has no answer.")
    if wide:
        s = Svg(700, 148, label)
        s.card(10, 50, 200, 48, "CancellationException", "peach", sub="from await()")
        s.card(262, 50, 150, 48, "ensureActive()", "acc")
        s.card(470, 8, 220, 48, "It throws", "stone", sub="the request is cancelled")
        s.card(470, 92, 220, 48, "It returns", "mint", sub="the courier has no answer")
        s.line(214, 74, 256, 74, "ln", True)
        s.line(416, 62, 464, 36, "ln", True).line(416, 86, 464, 112, "ln", True)
        return s.svg()
    s = Svg(340, 214, label)
    s.card(60, 6, 220, 46, "CancellationException", "peach", sub="from await()")
    s.card(90, 82, 160, 40, "ensureActive()", "acc")
    s.card(8, 158, 158, 48, "It throws", "stone", sub="request cancelled")
    s.card(174, 158, 158, 48, "It returns", "mint", sub="no answer")
    s.line(170, 56, 170, 77, "ln", True)
    s.line(140, 126, 96, 153, "ln", True).line(200, 126, 244, 153, "ln", True)
    return s.svg()


FIG3 = figure("ensureActive() throws only when your own request is cancelled",
              "The way of one `CancellationException` through the first `catch` block of `awaitOrNull`.",
              whose(True), whose(False),
              "With no check, the timer of Fjord ended the full request at 100 ms in `FailAloneDemo`. With the check, the request answered at 300 ms.")

# ------------------------------------------------------------------ part 5: the stale price
CACHE_K = same_as(f"{SOL}/BestQuote.kt", """val best = answers.minByOrNull { it.price }
if (best != null) {
    cache.remember(best)                       // 1. only a live price goes into the cache
    return best
}
return cache.lastGood(destination)?.asStale() ?: throw NoQuoteException(destination)   // 2. an old price, or an error""")
S4 = f"""When no courier answers in time, serve the last live price and mark it as old. A longer wait breaks the deadline, and an error does not help the customer.

`BestQuote` keeps a cache: a store with the last live price of each town. A price from the cache is stale. That means old, and marked as old:

{pair(CACHE_K, '''// Java equivalent with Reactor: an empty Optional switches to the cache
.flatMap(best -> best.map(Mono::just).orElseGet(() -> fromCache(destination)))
.doOnNext(q -> { if (!q.stale()) cache.remember(q); });   // only a live price goes into the cache''')}

`StaleDemo` sends four requests with a deadline of 300 ms. On virtual time, it printed:

```text
a good day             250 ms  OK LISBON 12.41 eastgate           cache: 12.41
nobody answers         300 ms  STALE LISBON 12.41 eastgate        cache: 12.41
nobody, and no cache   300 ms  ERR no quote for ATHENS            cache: empty
the couriers are back  250 ms  OK LISBON 12.39 eastgate           cache: 12.39
```

Each request has one of three results, and each result has its own word in the reply:

| Who answered? | Reply | The cache |
|---|---|---|
| One courier or more, in time | `OK` with the lowest price | Gets this price |
| No courier, and the town is in the cache | `STALE` with the old price | Does not change |
| No courier, and no old price | `ERR no quote for ATHENS` | Stays empty |

The word `STALE` makes this fair. The customer, or the program of the customer, sees that the price is old and decides. The mark is a field of the `Quote`, so no code can lose it on the way.

Only a live price goes into the cache. If a stale price goes in, it looks new again, and one old price can live with no end.

The cache of the lab has no age limit. A cache in production needs one, so that a price of last month is an error and not an answer.

Next action: run the box below, and write the fourth line before you look at it."""

# ------------------------------------------------------------------ part 6: the future that cancels
SERVICE_K = same_as(f"{SOL}/QuoteService.kt", """class QuoteService(context: CoroutineContext, private val best: BestQuote) : QuoteSource, AutoCloseable {
    private val scope = CoroutineScope(context + SupervisorJob())

    override fun quote(destination: String): CompletableFuture<Quote> =
        scope.future { best.quote(destination) }                     // returns at once, and cancel() comes back here

    override fun close() = scope.cancel()
}""")
S5 = f"""Start the coroutine of a request with `scope.future {{ }}`. It returns a `CompletableFuture` at once, so the event loop does not wait. And a cancel of that future also cancels the coroutine.

The Netty handler of the lesson "A Netty server that never blocks its loop" is Java. It wants a future, and it cancels the future when the client hangs up. `QuoteService` is the bridge:

{pair(SERVICE_K, '''// Java equivalent with Reactor: a cancel of this future cancels the subscription
final class ReactorQuoteSource implements QuoteSource {
    @Override
    public CompletableFuture<Quote> quote(String destination) {
        return best(destination).toFuture();
    }
}''')}

The link has two directions. When the coroutine ends, the future completes. When someone cancels the future, the coroutine is cancelled. From there, the cancel goes down to the `supervisorScope` and to its three calls.

`HangUpDemo` starts one request with three calls of 300, 400 and 500 ms. The client hangs up after about 150 ms. On the test Mac, one run printed:

```text
client hangs up at 151 ms: the handler calls request.cancel(true)
  eastgate cancelled at 155 ms
  fjord cancelled at 155 ms
  northline cancelled at 155 ms
at 765 ms: coroutines still running in the scope: 0
```

The three calls stopped 4 ms after the cancel. The Java twin builds the same request from three `supplyAsync` calls and `allOf`:

```text
request cancelled: true, calls cancelled: 0 of 3
  northline answered at 326 ms, and nobody is listening
```

Here the cancel stopped only the future that the client had. The three couriers did their work to the end, and nobody read the answer.

On a busy day, that difference is load. A client that hangs up and tries again makes six calls in place of three.

Next action: run the two programs of the box below, and count the calls that end early."""


def hang_panel(linked):
    def draw(s, x, y):
        cx = [x + 49, x + 160, x + 271]
        s.card(x + 60, y, 200, 46, "CompletableFuture", "peach", sub="cancelled")
        if linked:
            s.line(x + 160, y + 50, x + 160, y + 71, "ln", True)
            s.card(x + 60, y + 76, 200, 46, "Coroutine", "acc", sub="cancelled")
            for i, c in enumerate(cx):
                s.line(x + 160 + (i - 1) * 62, y + 126, c, y + 151, "ln", True)
        else:
            s.text(x + 160, y + 104, "no way down", "cap")
        for i, c in enumerate(cx):
            s.card(c - 49, y + 156, 98, 46, NAMES[i], "stone" if linked else "mint", sub="cancelled" if linked else "runs on")
    return draw


aria5 = ("Two panels with a CompletableFuture at the top and the three courier calls at the bottom. Left, three supplyAsync calls: the future is cancelled, there is no way down, and the three calls run on. "
         "Right, scope.future: the cancel goes from the future to the coroutine and from there to the three calls, and all are cancelled.")
A5, B5 = ("Three supplyAsync calls", hang_panel(False)), ("scope.future { }", hang_panel(True))
FIG5 = figure("With scope.future, the cancel of a client arrives at the three courier calls",
              "The client hangs up, and the handler cancels the future at the top. An arrow is a cancel.",
              compare(aria5, 210, A5, B5), compare(aria5, 210, A5, B5, wide=False),
              "`HangUpDemo` on the test Mac: with `scope.future`, the three calls stopped 3 to 4 ms after the cancel in four runs. With `supplyAsync`, 0 of 3 stopped.")

# ------------------------------------------------------------------ part 7: the scope of the service
S6 = """Give the scope of a service a `SupervisorJob`, and take its dispatcher as a parameter. The scope starts each request, so a mistake here stops all of them.

Why a `SupervisorJob`? A plain `Job` is a parent that fails when a child fails. One request with no price throws `NoQuoteException`, and the parent then cancels each other request. `OneFailureDemo` has 41 requests in one scope, and one of them fails. On the test Mac, it printed:

```text
Job:
  the request that failed: failed: no quote for ATHENS
  the 40 other requests:   {cancelled=40}
  a request after that:    cancelled
SupervisorJob:
  the request that failed: failed: no quote for ATHENS
  the 40 other requests:   {ok=40}
  a request after that:    ok
```

With the plain `Job`, one failure cancelled 40 good requests. The last line is worse: each later request is cancelled too, because a scope with a cancelled job starts nothing. The server runs, and it answers no one.

It is the same rule as for the three couriers, one level higher. The calls of one request are in a `supervisorScope`, and the requests of one service have a `SupervisorJob`.

Why is the dispatcher a parameter? The dispatcher decides which threads run the coroutines. The server passes `Dispatchers.Default`. The tests pass a `StandardTestDispatcher`, and then each `delay` and each deadline runs on virtual time:

```kotlin
val service = QuoteService(StandardTestDispatcher(testScheduler), best)   // in a test, in runTest
val server = QuoteService(Dispatchers.Default, best)                      // in the server
```

```java
// Java equivalent with Reactor: the virtual clock replaces the timers, so the code takes no parameter
StepVerifier.withVirtualTime(() -> best("LISBON"))
```

A test of a deadline of 300 ms then checks `currentTime == 300`, and the test ends at once. With `Dispatchers.Default` in `runTest`, `currentTime` stayed at 0 in a test on the test Mac: the coroutines ran on real threads and in real time.

Next action: run the box below, and write what occurs to the 40 other requests in each form."""

# ------------------------------------------------------------------ the compare block
REACTOR = """// Reactor: an error, a timeout and an empty source become a value at each source, then Mono.zip
Mono<Quote> best(String destination) {
    return Mono.zip(inTime(northline.quote(destination)), inTime(eastgate.quote(destination)), inTime(fjord.quote(destination)))
            .map(t -> Stream.of(t.getT1(), t.getT2(), t.getT3())
                    .flatMap(Optional::stream)
                    .min(Comparator.comparing(Quote::price)))
            .flatMap(best -> best.map(Mono::just).orElseGet(() -> fromCache(destination)))
            .doOnNext(q -> { if (!q.stale()) cache.remember(q); });
}

Mono<Optional<Quote>> inTime(Mono<Quote> call) {
    return call.timeout(DEADLINE)
            .map(Optional::of)
            .onErrorResume(e -> Mono.just(Optional.empty()))   // a failure or a timeout: no answer
            .defaultIfEmpty(Optional.empty());                 // an empty source ends the zip
}

Mono<Quote> fromCache(String destination) {
    Quote last = cache.lastGood(destination);
    return last != null ? Mono.just(last.asStale()) : Mono.error(new NoQuoteException(destination));
}"""
whole = read(f"{SOL}/BestQuote.kt")
BEST_K = whole[whole.index("class BestQuote("):].rstrip()

L = {
 "id": "cap2-02",
 "format": 2,
 "title": "Fan out with coroutines, inside a deadline",
 "minutes": 68,
 "goal": "By the end, you can ask three couriers at the same time with `async`, inside one deadline, and keep each answer that arrives in time. You can serve an old price with a mark when nobody answers, and stop the calls when the client hangs up.",
 "before": [
  {"id": "cap2-01", "idea": "The Netty handler asks a `QuoteSource` for a `CompletableFuture`, and it cancels that future when the client hangs up."},
  {"id": "co-05", "idea": "A cancel reaches a coroutine at its next suspension point, as a `CancellationException`."},
  {"id": "co-06", "idea": "In a `coroutineScope`, a child that fails cancels the other children. In a `supervisorScope`, it fails alone."}
 ],
 "warmup": {
  "q": "Three `async` calls in a `coroutineScope` ask three couriers for a price. One courier throws an `IOException` after 50 ms. The two others can answer after 120 and 300 ms. What does the request get?",
  "options": ["The lower of the two prices that arrived, after 300 ms",
              "The `IOException` after about 50 ms, and the two other calls are cancelled",
              "The `IOException` after 300 ms, when the two other calls are complete",
              "Two prices, and a `null` for the courier that failed"],
  "answer": 1,
  "why": "A `coroutineScope` treats its children as one piece of work. A child that fails cancels the others, and the scope throws the exception. `FailAloneDemo` shows it on virtual time: the request failed at 50 ms with `IOException: northline 503`. For a price, one answer is sufficient, so this scope is the wrong one."
 },
 "sections": [
  {"h": "Ask the three couriers at the same time", "body": S0, "figure": FIG0,
   "refs": [{"title": "Composing suspending functions (Kotlin documentation)", "url": "https://kotlinlang.org/docs/composing-suspending-functions.html", "kind": "docs"}],
   "try": {"title": "Four ways to ask three couriers", "minutes": 4,
    "steps": ["Read `FanOutDemo`, and write the time that you expect for each of the four forms.",
              "Run the command of the box from the `labs` folder.",
              "Run the Java twin, and compare its times in real time."],
    "code": demo("FanOutDemo"),
    "expect": "Kotlin prints 620 ms for one after another and 300 ms for all at once. The two forms with a timer print 250 ms each. The times are exact, because the demo runs on virtual time. On the test Mac, the Java twin took 666 to 679, 303 to 308, 258 to 264 and 257 to 258 ms in three runs. Your real times will be different."}},
  {"h": "Give each call its own deadline", "body": S1, "figure": FIG1,
   "refs": [{"title": "withTimeoutOrNull (kotlinx.coroutines API)", "url": "https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-core/kotlinx.coroutines/with-timeout-or-null.html", "kind": "docs"}],
   "try": {"title": "A deadline that nobody meets", "minutes": 2,
    "steps": ["Add `-Pargs=100` to the command of `FanOutDemo`. The deadline is then 100 ms.",
              "Write the last line that you expect. The fastest courier needs 120 ms.",
              "Run it, and say what the server must send to the client now."],
    "expect": "The last line is `a 100 ms timer for each:  100 ms  [null, null, null]`. Nobody was in time. The server has no live price, so it needs an old one. The part on the stale price does that."}},
  {"h": "Let one courier fail alone", "body": S2, "figure": FIG2,
   "refs": [{"title": "Coroutine exceptions handling (Kotlin documentation)", "url": "https://kotlinlang.org/docs/exception-handling.html", "kind": "docs"}],
   "try": {"title": "One failure, one timer, three scopes", "minutes": 4,
    "steps": ["Read `FailAloneDemo`. Write the time and the result that you expect for each of the three lines.",
              "Run the command of the box.",
              "Compare the first line with the third, and name the one word that makes the difference."],
    "code": demo("FailAloneDemo"),
    "expect": "`coroutineScope` fails at 50 ms with the `IOException`. The careful `supervisorScope` answers `[null, null, eastgate 12.41]` at 300 ms. The second line fails at 100 ms, and the part on the caught cancel explains it. The Java twin shows the same two cases for `Mono.zip`: on the test Mac, 61 to 69 ms and 306 to 311 ms."}},
  {"h": "Ask whose cancel you caught", "body": S3, "figure": FIG3,
   "refs": [{"title": "ensureActive (kotlinx.coroutines API)", "url": "https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-core/kotlinx.coroutines/ensure-active.html", "kind": "docs"}],
   "try": {"title": "Move the courier with the timer", "minutes": 3,
    "steps": ["Find the functions `naive()` and `careful()` in `FailAloneDemo`. Write the one call that is different.",
              "Add `-Pargs=last` to the command. Fjord is then the last call that the code waits for.",
              "Write the time of the second line that you expect, and run it."],
    "expect": "The second line now fails at 300 ms, not at 100 ms. The code waits for Eastgate first, gets its price, and then waits for Fjord. The exception of Fjord still ends the request, and the good price is lost. The third line answers `[null, eastgate 12.41, null]` at 300 ms."}},
  {"h": "Serve the last good price, and mark it", "body": S4,
   "no_figure": "Three results with the same properties (who answered, the reply, the cache) are a table, and the text has it.",
   "try": {"title": "A bad day in four requests", "minutes": 3,
    "steps": ["Read the function `reply` of `StaleDemo`. Find the one line that writes to the cache.",
              "Write the four replies that you expect. In the last request, Eastgate has a new price: 12.39.",
              "Run the command of the box, and compare."],
    "code": demo("StaleDemo"),
    "expect": "The four replies are `OK`, `STALE`, `ERR` and `OK`. The last one is `OK LISBON 12.39 eastgate`, and the cache holds 12.39 after it. The two requests of the bad day take the full deadline of 300 ms. The Java twin gives the same replies in real time: 260 to 374 ms on the test Mac."}},
  {"h": "Let a hang-up stop the calls", "body": S5, "figure": FIG5,
   "refs": [{"title": "Future.kt: the future builder (kotlinx.coroutines source)", "url": "https://github.com/Kotlin/kotlinx.coroutines/blob/master/kotlinx-coroutines-core/jvm/src/future/Future.kt", "kind": "docs"}],
   "try": {"title": "Hang up on a request", "minutes": 4,
    "steps": ["Read `HangUpDemo`. Write the calls that print `answered` and the calls that print `cancelled`.",
              "Run the command of the box.",
              "Run the Java twin, and look at the line `calls cancelled`."],
    "code": demo("HangUpDemo"),
    "expect": "In Kotlin, the three calls print `cancelled` 3 to 4 ms after the hang-up, and 0 coroutines stay in the scope. In Java, the line is `calls cancelled: 0 of 3`. The three couriers answer at about 326, 426 and 526 ms, and nobody reads the answers. Your times will be different."}},
  {"h": "One scope for all requests, with a SupervisorJob", "body": S6,
   "no_figure": "The tree of the part \"Let one courier fail alone\" shows this rule, one level lower. A second drawing has nothing new.",
   "refs": [{"title": "SupervisorJob (kotlinx.coroutines API)", "url": "https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-core/kotlinx.coroutines/-supervisor-job.html", "kind": "docs"}],
   "try": {"title": "One bad request of 41", "minutes": 3,
    "steps": ["Read `OneFailureDemo`, and find the place where the two forms are different.",
              "Write the state of the 40 other requests for each form.",
              "Run the command of the box."],
    "code": demo("OneFailureDemo"),
    "expect": "With `Job`, the output has `{cancelled=40}`, and a later request is `cancelled`. With `SupervisorJob`, it has `{ok=40}`, and a later request is `ok`. The Java twin uses plain futures. They have no parent, so it prints `{ok=40}` too."}}
 ],
 "analogy": "A cook needs tomatoes, and three shops can have them. The cook sends one message to each shop at the same time, and sets a kitchen timer for each. The cheapest answer that arrives in time wins. One shop that is closed does not stop the two others. If the guests cancel the dinner, the cook sends \"never mind\" to all three shops.\n\nThe picture breaks at this point: a shop reads \"never mind\" at once. A coroutine sees a cancel only at its next suspension point. A courier client that blocks its thread does not see it.",
 "in_your_world": "You meet this shape in each service that calls other services for one answer: prices, search results, the parts of a page. For each such call, ask three questions. Is one answer sufficient, or do you need all of them? What is the deadline of the request, and does each call have it? What occurs to the calls when the client goes away? Then test the third question: hang up in the middle of a request, and count the calls that end early.",
 "mistake": "The usual mistake is `catch (e: CancellationException) { throw e }` around an `await()`. It looks correct, because the rule says never to swallow a cancel. But the timer of a library inside the call throws the same exception. On virtual time, the timer of one courier ended the full request at 100 ms, although a second courier had a price. Call `currentCoroutineContext().ensureActive()` in the `catch` block, and then return `null`.",
 "compare": {
  "title": "The fan-out with Mono.zip and with coroutines",
  "java": {"title": "BestQuoteReactor.java", "src": REACTOR},
  "kotlin": {"title": "BestQuote.kt", "src": BEST_K},
  "note": "The two versions have one policy: the calls start together, each has a deadline, a failure is \"no answer\", and the lowest price wins.\n\nIn Reactor, each result is a value at its source: an error, a timeout and an empty source. If you forget the empty source, `Mono.zip` completes with no value and no error. Nothing runs before a subscriber comes, and a cancel of the subscription cancels the calls.\n\nIn Kotlin, the policy is ordinary code: `try`, `catch` and `minByOrNull`. The scope makes sure that no call runs after `quote` returns. The price is the rule for `CancellationException`, which Reactor does not have. The Reactor version ran in a scratch test on the test Mac. The lab file is Kotlin."
 },
 "worked": {
  "title": "Test the deadline and the hang-up on virtual time",
  "steps": [
   {"say": "Make a courier that the test controls. `delay` in `runTest` uses virtual time, so a courier of 1,000 ms costs no real time. The fake also writes its name to a list when it is cancelled.",
    "code": """class FakeProvider(
    override val name: String,
    private val price: String,
    private val latency: Duration,
    private val cancelled: MutableList<String>,
) : Provider {
    override suspend fun quote(destination: String): Quote {
        try {
            delay(latency)                     // 1. virtual time in runTest
        } catch (e: CancellationException) {
            cancelled += name                  // 2. write down who was cancelled
            throw e
        }
        return Quote.live(destination, price, name)
    }
}""", "lang": "kotlin",
    "alt_code": """// Java equivalent with Reactor: the virtual clock of StepVerifier also replaces the timer of Mono.delay
Mono<Quote> fake(String name, String price, Duration latency, List<String> cancelled) {
    return Mono.delay(latency)                                        // 1. virtual time in StepVerifier
            .map(x -> Quote.live("LISBON", price, name))
            .doOnCancel(() -> cancelled.add(name));                   // 2. write down who was cancelled
}""", "alt_lang": "java"},
   {"say": "Test the deadline. `currentTime` is the virtual clock, so the check is exact: 300, and not \"less than 400\". A busy computer does not change it.",
    "code": """@Test
fun `a provider slower than the deadline is cancelled at the deadline`() = runTest {
    val best = BestQuote(listOf(northline(120), eastgate(1_000), fjord(200)), deadline = 300.milliseconds)
    val quote = best.quote("LISBON")
    assertThat(quote.provider).isEqualTo("fjord")
    assertThat(currentTime).isEqualTo(300)            // 3. exact, and with no wait
    assertThat(cancelled).containsExactly("eastgate")
}""", "lang": "kotlin",
    "alt_code": """// Java equivalent with Reactor: StepVerifier on virtual time
StepVerifier.withVirtualTime(() -> best("LISBON"))           // make the Mono in the supplier
        .expectSubscription()
        .expectNoEvent(Duration.ofMillis(299))
        .thenAwait(Duration.ofMillis(1))                      // 3. exactly at the deadline
        .expectNextMatches(q -> q.provider().equals("fjord"))
        .verifyComplete();
assertThat(cancelled).containsExactly("eastgate");""", "alt_lang": "java"},
   {"say": "Test the hang-up through `QuoteService`. With `StandardTestDispatcher(testScheduler)`, the scope of the service uses the test clock too. `runCurrent()` runs the work that is ready now, and the clock does not move.",
    "code": """@Test
fun `cancelling the future cancels all three provider calls`() = runTest {
    val service = QuoteService(StandardTestDispatcher(testScheduler), slowBest)   // 4. give it the test clock
    val future = service.quote("LISBON")
    runCurrent()                                     // the three calls started
    future.cancel(true)                              // the handler does this in channelInactive
    runCurrent()
    assertThat(cancelled).containsExactlyInAnyOrder("northline", "eastgate", "fjord")
    assertThat(service.inFlight).isEqualTo(0)
}""", "lang": "kotlin",
    "alt_code": """// Java equivalent with Reactor: a cancel of toFuture() cancels the subscription at once
CompletableFuture<Quote> future = source.quote("LISBON");
future.cancel(true);                                 // the handler does this in channelInactive
assertThat(cancelled).containsExactlyInAnyOrder("northline", "eastgate", "fjord");""", "alt_lang": "java"},
   {"say": "Know where virtual time stops. Two tests of the lab use a real server and `Dispatchers.Default`, so they use no clock. They count with latches: 6 calls started, and 6 calls stopped after the hang-up. What does `currentTime` give in `runTest` for a service with `Dispatchers.Default`? It gives 0, because the virtual clock never moved.", "code": "", "lang": ""}
  ]
 },
 "lab": {
  "title": "Ask three couriers, and stop on a hang-up",
  "minutes": 20,
  "files": [f"{lab}/main/{K}/BestQuote.kt", f"{lab}/main/{K}/QuoteService.kt", f"{lab}/main/{K}/Provider.kt", f"{lab}/main/{K}/QuoteCache.kt", f"{lab}/main/{J}/QuoteSource.java"],
  "run": "./gradlew :quotes:test --tests 'workbench.quotes.l02.*'",
  "steps": [
   "Run the tests: ten of eleven fail. The Java files of `l02` are the complete server of the first capstone lesson.",
   "In `BestQuote`, do the points 1 to 3 of its comment: `supervisorScope`, `withTimeoutOrNull` in each `async`, and a careful `await`. Four tests pass.",
   "Do point 4: remember a live price, serve the old one as stale, or throw `NoQuoteException`. Six tests pass.",
   "Write `QuoteService`: a scope with a `SupervisorJob`, `quote` with `scope.future { }`, `inFlight` and `close`.",
   "Run the tests two times: all eleven pass, also the two tests with a real connection."
  ],
  "hints": [
   "`TimeoutCancellationException: Timed out after 300ms of _virtual_ time` in a test: you still use `withTimeout`, or you throw each `CancellationException` again.",
   "`supervisorScope` returns the result of its block. Call `awaitOrNull()` in the block, and `filterNotNull()` after it.",
   "`scope.future { }` is in the package `kotlinx.coroutines.future`. `inFlight` is `scope.coroutineContext.job.children.count()`."
  ],
  "done_when": "All eleven tests in `FanOutTest` pass in two runs. With `Job()` in place of `SupervisorJob()`, the test \"a failed quote fails only its own future\" fails."
 },
 "drill": {
  "title": "Write the fan-out from memory",
  "minutes": 5,
  "prompt": "Close this page and the lab. Write `quote(destination)`: ask all couriers at once, with the same deadline for each. A late or failed courier is no answer. Your own cancel still ends the request. The lowest price wins. With no answer, serve the old price as stale, or throw `NoQuoteException`.\n\nWhich line keeps the request alive when the client of one courier has its own timer?",
  "answer": {"lang": "kotlin", "src": """suspend fun quote(destination: String): Quote {
    val answers = supervisorScope {
        providers
            .map { p -> async { withTimeoutOrNull(deadline) { p.quote(destination) } } }
            .map { d ->
                try { d.await() }
                catch (e: CancellationException) { currentCoroutineContext().ensureActive(); null }   // this line
                catch (e: Exception) { null }
            }
    }.filterNotNull()
    val best = answers.minByOrNull { it.price }
    if (best != null) return best.also { cache.remember(it) }
    return cache.lastGood(destination)?.asStale() ?: throw NoQuoteException(destination)
}""",
   "alt": {"lang": "java", "src": REACTOR}}
 },
 "recap": [
  "Start the calls with `async`, and wait after that: 300 ms in place of 620 ms for three couriers.",
  "Each call has its own timer with `withTimeoutOrNull`. One timer for all loses the answers that arrived.",
  "In a `supervisorScope`, a courier that fails does not stop the others.",
  "A caught `CancellationException` can come from a timer of a courier. `ensureActive()` tells you if your own request is cancelled.",
  "With no live price, the reply is the last live price with the word `STALE`, or an error. Only a live price goes into the cache.",
  "`scope.future { }` connects the future of the handler and the coroutine, so a hang-up stops the calls. A `SupervisorJob` keeps the requests apart."
 ],
 "quiz": [
  {"q": "In a `supervisorScope`, one `async` call throws an `IOException` at 50 ms. Its two siblings run until 300 ms. No code called `await()` yet. What occurs at 50 ms?",
   "options": ["The scope is cancelled and throws the `IOException`", "Nothing that you can see: the exception waits in its `Deferred`",
               "The exception goes to the log, and the siblings are cancelled", "The siblings are cancelled, and the scope continues"],
   "answer": 1,
   "why": "In a supervisor, a failed child does not cancel the scope or its siblings. A failed `async` keeps its exception, and `await()` throws it when you ask for the result. In a `coroutineScope`, the scope is cancelled at 50 ms.",
   "from": "co-06"},
  {"q": "Each call is `async { withTimeout(300) { c.quote(d) } }` in a `supervisorScope`. The code that waits has `catch (e: CancellationException) { throw e }`. One courier needs 1 second. What does the request get?",
   "options": ["The lowest price of the two others, after 300 ms", "The price of the slow courier, after 1 second",
               "An `IOException` from the slow courier", "A `TimeoutCancellationException`, and no price"],
   "answer": 3,
   "why": "`withTimeout` throws a `TimeoutCancellationException`, and that is a `CancellationException`. The `catch` block throws it again, so one late courier ends the request. Use `withTimeoutOrNull` for your own deadline, and call `ensureActive()` before you throw a cancel again.",
   "from": "co-05"},
  {"q": "In the Reactor version, the `Mono` of one courier completes with no value and no error. What does `Mono.zip` of the three do, if this source has no `defaultIfEmpty`?",
   "options": ["It gives a tuple with an empty place", "It fails with a `NoSuchElementException`",
               "It completes with no value, and cancels the two others", "It waits for the two others and gives their pair"],
   "answer": 2,
   "why": "`Mono.zip` needs one value from each source. With one empty source, no tuple is possible, so the zip completes at once with no value. On the test Mac, a small test printed `Optional.empty`, and the two other calls were cancelled. The request then has no price and no error.",
   "from": "rx-04"},
  {"q": "`QuoteService.quote` returned `scope.future { best.quote(destination) }`. The client hangs up, and the handler calls `cancel(true)` on the future. What occurs to the three courier calls?",
   "options": ["They are cancelled at their next suspension point", "Nothing, because a `CompletableFuture` never stops its work",
               "Their threads get an interrupt", "They run to the end, and their prices go into the cache"],
   "answer": 0,
   "why": "The `future` builder links the future and the coroutine in two directions. The cancel goes to the coroutine, then to its scope, then to the three calls. In `HangUpDemo`, they stopped after 3 to 4 ms. A future from `supplyAsync` has no such link: 0 of 3 calls stopped.",
   "from": "co-11"},
  {"q": "A colleague builds the scope of the service with `Job()` in place of `SupervisorJob()`. One request fails with `NoQuoteException`, and 40 others wait for a price. What occurs?",
   "options": ["Only the future of that one request fails", "The 40 others are cancelled, and each later request too",
               "The 40 others end correctly, and later requests fail", "Only the requests for the same town are cancelled"],
   "answer": 1,
   "why": "A child that fails cancels a plain `Job`, and the job cancels all its children. A scope with a cancelled job starts no new coroutine. `OneFailureDemo` printed `{cancelled=40}`, and the request after that was `cancelled`. With `SupervisorJob`, it printed `{ok=40}`.",
   "from": "co-03"}
 ],
 "flashcards": [
  {"front": "Three calls need 120, 300 and 200 ms. How long does a fan-out with `async` take?", "back": "300 ms: the slowest call decides. One after another, the calls take 620 ms."},
  {"front": "Where does the timer of a fan-out go?", "back": "On each call, with `withTimeoutOrNull`. One timer for all calls loses the answers that arrived in time."},
  {"front": "When do you use `supervisorScope` for a fan-out?", "back": "When one answer is sufficient. A `coroutineScope` is for a request that needs each result."},
  {"front": "You catch a `CancellationException` from `await()`. What is the first line of the `catch` block?", "back": "`currentCoroutineContext().ensureActive()`. It throws only if your own coroutine is cancelled."},
  {"front": "Why does a stale price not go into the cache?", "back": "It looks new after that. One old price can then live in the cache with no end."},
  {"front": "What does `scope.future { }` give you?", "back": "A `CompletableFuture` at once, with a coroutine behind it. A cancel of the future cancels the coroutine."},
  {"front": "Why does the scope of a service have a `SupervisorJob`?", "back": "With a plain `Job`, one request that fails cancels all other requests, and each later one too."}
 ],
 "terms": [
  {"term": "Fan-out", "plain": "To start many independent calls at once and to collect their results."},
  {"term": "Deferred", "plain": "The result of an `async` call, which comes later. `await()` gives it or throws the exception of the call."},
  {"term": "Deadline", "plain": "The moment when a request must have an answer."},
  {"term": "Supervisor scope", "plain": "A scope whose children fail alone. A cancel of the scope still cancels them all."},
  {"term": "Stale price", "plain": "The last live price of a town, with a mark that says it is old."},
  {"term": "future builder", "plain": "`scope.future { }`: it starts a coroutine and returns a `CompletableFuture` with a link to it."},
  {"term": "Virtual time", "plain": "A test clock that skips each `delay` and counts it."}
 ],
 "explain_back": {
  "prompt": "A colleague reads `BestQuote` and asks: \"Why `supervisorScope`, a timer on each call, and this strange `ensureActive()`? And who stops the calls when the client hangs up?\" Answer in your own words.",
  "answer": "One price is sufficient, so a courier that fails must not stop the two others. A `coroutineScope` cancels them, and a `supervisorScope` does not. The timer is on each call, so a late courier loses only its own answer. All calls start together, so the request still ends at the deadline. The timer of a courier client throws a `CancellationException` too. If we throw each one again, one slow courier ends the request. `ensureActive()` throws only if our own request is cancelled. On a hang-up, the handler cancels the future. `scope.future` gives that cancel to the coroutine, and it goes down to the three calls."
 },
 "deeper": {
  "minutes": 4,
  "body": "Three changes make this fan-out ready for production.\n\n**Send the time that is left.** The service knows that a request has 180 ms left, and the courier does not know it. Send that number with the call, so that the courier can stop too. In your own code, calculate the time from the start of the request, and give it to `withTimeoutOrNull`.\n\n**Give the cache an age limit.** Store the time with each price, and refuse a price that is too old. A long failure then ends in a clear error.\n\nThe third change is a habit. `await()` on a `Deferred` that other code cancelled throws a `CancellationException` in your coroutine, and your coroutine is still active. A small test on the test Mac confirmed it. So use the check with `ensureActive()` at each place where you wait for work that you did not start.\n\nThe service of this lesson still sends three calls for each request, with no limit. One thousand requests make one thousand calls to each courier. The lesson \"Hold up under load\" sets that limit."
 },
 "sources": [
  {"title": "Coroutine exceptions handling (Kotlin documentation)", "url": "https://kotlinlang.org/docs/exception-handling.html"},
  {"title": "supervisorScope (kotlinx.coroutines API)", "url": "https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-core/kotlinx.coroutines/supervisor-scope.html"},
  {"title": "withTimeoutOrNull (kotlinx.coroutines API)", "url": "https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-core/kotlinx.coroutines/with-timeout-or-null.html"},
  {"title": "Future.kt: the future builder (kotlinx.coroutines source)", "url": "https://github.com/Kotlin/kotlinx.coroutines/blob/master/kotlinx-coroutines-core/jvm/src/future/Future.kt"},
  {"title": "Mono (Reactor Core API)", "url": "https://projectreactor.io/docs/core/release/api/reactor/core/publisher/Mono.html"}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/cap202_stage.py)
from cap202_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/cap2-02.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
