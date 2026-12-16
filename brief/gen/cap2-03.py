"""Lesson cap2-03, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/cap2-03.py

Each number in this lesson comes from a run on the test Mac (Apple M2 Max, 12 cores, macOS 27.0.1,
OpenJDK 25.0.5, Kotlin 2.4.21, kotlinx.coroutines 1.11.0). The runs are listed in brief/retrofit/cap2-03.md.
"""
import json, pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import bars, figure, flow, iso, sequence

lab = "labs/quotes/src"
J, K = "java/workbench/quotes/l03", "kotlin/workbench/quotes/l03"
read = lambda p: (ROOT / p).read_text()


def demo(name):
    """The code of a box: a Kotlin demo with its Java twin."""
    run = lambda c: f"./gradlew :quotes:demo -Pmain=workbench.quotes.l03.{c}"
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

# ------------------------------------------------------------------ part 1: a limit for each courier
S0 = f"""Put a limit in front of each courier, and take the number from its contract. Then one slow courier cannot take all the work of the service.

The service sends three calls for each request. With 1,000 requests at once, Northline gets 1,000 calls at once, and its contract allows 10. More calls than that are slow for everybody, or Northline refuses them.

A bulkhead is a limit on the calls that are open at the same time to one courier. A semaphore does this work. It is a box of permits: a call takes one before it starts, and gives it back at its end. If the box is empty, the call waits.

In the lab, `GuardedProvider` is a wrapper around one courier, and it has the semaphore:

{pair("""private val permits = Semaphore(maxConcurrent)                     // kotlinx.coroutines.sync

suspend fun once(destination: String): Quote =
    permits.withPermit { delegate.quote(destination) }             // waits if all permits are out""", """// Java equivalent on virtual threads: java.util.concurrent.Semaphore
private Quote once(String destination) throws IOException, InterruptedException {
    permits.acquire();                                             // waits if all permits are out
    try {
        return delegate.quote(destination);
    } finally {
        permits.release();
    }
}""")}

`withPermit` suspends, so a call that waits holds no thread. The deadline can also cancel the wait.

`BulkheadDemo` sends 40 requests at once to a courier that needs 50 ms. On virtual time, it printed:

```text
no limit  calls in flight at most: 40   all 40 answered after  50 ms
limit 4   calls in flight at most:  4   all 40 answered after 500 ms
```

The limit makes nothing faster. It makes the load on the courier a number that you select.

How many calls a second can a courier do? Little's law gives the number: calls at once, divided by the time of one call. Northline does 10 / 0.05 = 200 calls a second. More permits do not change this. They only move the queue to Northline.

Next action: run the box below with a limit of 8, and calculate the time before you run it."""
_gates = iso("cap2-03", "gates")
FIG0 = figure("Each courier has its own gate, as wide as its contract allows",
              "One request starts three calls. The number is the limit of calls at the same time.",
              _gates["svg"], _gates["phone"],
              "A call waits at the gate of its courier, and the two other couriers do not see that wait.", legend=_gates["legend"])

# ------------------------------------------------------------------ part 2: the retry
S1 = f"""Try a failed call again only when a second call does no harm. And give each retry a different wait.

A retry is a new call after a failure. It helps when the failure is short, for example a courier that says "busy, try again". But the courier cannot see that the second call is the same question.

Northline and Eastgate only look up a price, so two calls give the same result as one. Such a call is idempotent: a repeat changes nothing. Fjord is different. Its price is a booking, and each call holds a place in a van. Two calls hold two places.

So the courier itself says if a repeat is safe:

{pair("""val once: suspend () -> Quote = {{ permits.withPermit {{ delegate.quote(destination) }} }}   // 1. a permit for each call
if (!delegate.idempotent) return once()                                            // 2. a booking: one call
val attempt: suspend () -> Quote = if (hedgeAfter == null) once else ({{ hedged(hedgeAfter, once) }})
return retrying(backoff, random, attempt)                                          // 3. the others can try again""".replace("{{", "{").replace("}}", "}"), """// Java equivalent with Reactor: the same decision before the retry operator
Mono<Quote> once = Mono.defer(() -> delegate.quote(destination));
if (!delegate.idempotent()) return once;                       // a booking: one call
return once.retryWhen(Retry.backoff(2, Duration.ofMillis(50)).jitter(0.5)
        .filter(e -> e instanceof IOException));""")}

The wait before each retry is a backoff: 50 ms, then 100 ms. During the wait, the call holds no permit.

Why a different wait for each client? One bad moment of a courier fails many calls together. With equal waits, they all come back together. Jitter is a random change of the wait:

```kotlin
val factor = 1 + backoff.jitter * (random.nextDouble() * 2 - 1)   // 0.5 to 1.5 with a jitter of 0.5
delay(backoff.nominal(n) * factor)                                // the deadline can cancel this wait
```

```java
// Java equivalent on a virtual thread
double factor = 1 + jitter * (ThreadLocalRandom.current().nextDouble() * 2 - 1);
Thread.sleep((long) (nominal(n).toMillis() * factor));
```

`RetryJitterDemo` has 1,000 clients that fail together and try again after about 100 ms. With no jitter, all 1,000 retries came in one millisecond. With a jitter of 0.5, they came between 50 and 150 ms, and the busiest millisecond had 18.

Retry only an error that can go away. Here that is an `IOException`, and not a town that does not exist. Two retries are up to three calls, and each one needs a permit.

Next action: run the box below, and compare the two busiest milliseconds."""
def _jit(wide):
    return bars([("No jitter", 1000, "1,000", "mint"), ("Jitter 0.1", 58, "58", "mint"), ("Jitter 0.5", 18, "18", "mint")], 1000,
                "Three bars. The most retries in one millisecond: 1,000 with no jitter, 58 with a jitter of 0.1, and 18 with a jitter of 0.5.", 2, wide)
FIG1 = figure("With a jitter of 0.5, the busiest millisecond has 18 retries, and not 1,000",
              "1,000 clients fail together. The bar is the number of retries in the busiest millisecond.", _jit(True), _jit(False),
              "`RetryJitterDemo` on virtual time, with a fixed start value for the random numbers.")

# ------------------------------------------------------------------ part 3: the hedge (the video is here, index 2)
S2 = """When a call takes longer than usual, send the same call one more time, and take the first answer. This second call is a hedge.

Northline answers in 40 ms. But one call in twenty takes 600 ms. Nothing fails, so a retry does not help.

Two numbers describe this. The p50 is the time that half of the calls do not exceed. The p99 is the time that 99 calls in 100 do not exceed. The slowest few calls are the tail. For Northline, the p50 is 40 ms and the p99 is 600 ms.

```kotlin
suspend fun <T : Any> hedged(after: Duration, call: suspend () -> T): T = coroutineScope {
    val first = async { call() }                               // 1. the first call
    val early = withTimeoutOrNull(after) { first.await() }     // 2. this stops the wait, not the call
    if (early != null) return@coroutineScope early
    val second = async { call() }                              // 3. the hedge
    val winner = select { first.onAwait { it }; second.onAwait { it } }
    coroutineContext.cancelChildren()                          // 4. stop the other call
    winner
}
```

```java
// Java equivalent with Reactor: the first value wins, and the other source is cancelled
<T> Mono<T> hedged(Duration after, Mono<T> call) {
    return Mono.firstWithValue(call, Mono.delay(after).then(call));
}
```

`select` gives the result that comes first. Line 4 is necessary: with no cancel, `coroutineScope` waits for the slow call too. In the lab test, the time is then 1,000 ms and not 130.

`HedgeDemo` asks for 200 prices. On virtual time, it printed:

```text
no hedge        p50  40 ms   p99 600 ms   max 600 ms   calls to Northline: 200
hedge at 80 ms  p50  40 ms   p99 120 ms   max 120 ms   calls to Northline: 210
```

The p99 is now 120 ms: 80 ms of wait, and 40 ms for the hedge. The price is 10 more calls, or 5%.

Where do you use a hedge? Only where a repeat is safe, because a hedge of Fjord books two places. Use it only for a courier with a slow tail. Take the time from its measured calls, above its usual time. With a hedge at 30 ms, the demo made 400 calls: each request asked two times.

The hedge also needs its own permit. When Northline is full, the hedge waits, and it does not add load.

Next action: run the box below, then run it with a hedge at 30 ms."""
def _hedge(wide):
    return sequence("A sequence. The request sends call 1 to Northline at 0 milliseconds. After 80 milliseconds there is no answer, so it sends call 2. Call 2 answers at 120 milliseconds, and then the request cancels call 1, which needs 600 milliseconds.",
        [("Request", "sky"), ("Call 1", "stone"), ("Call 2", "mint")],
        [("call", 0, 1, ("0 ms: ask", "0 ms")), ("note", 0, ("80 ms: no answer", "80 ms"), "sky"), ("call*", 0, 2, ("80 ms: ask one more time", "80 ms: the hedge")),
         ("reply", 2, 0, ("120 ms: the price", "120 ms: the price")), ("call", 0, 1, ("120 ms: cancel", "cancel"))], wide)
FIG2 = figure("The hedge starts at 80 ms and answers at 120 ms, long before the slow call",
              "One slow request to Northline. Call 1 needs 600 ms, and call 2 needs 40 ms.", _hedge(True), _hedge(False),
              "The times of `HedgeDemo` for each slow call, on virtual time. With no hedge, the request takes 600 ms.")

# ------------------------------------------------------------------ part 4: the door
DOOR = same_as(f"{SOL}/QuoteService.kt", """override fun quote(destination: String): CompletableFuture<Quote> {
    if (!accepting) return CompletableFuture.failedFuture(ShuttingDownException())
    if (!admission.tryAcquire()) return CompletableFuture.failedFuture(BusyException())   // 1. refuse at once
    val reply = scope.future { best.quote(destination) }
    reply.whenComplete { _, _ -> admission.release() }         // 2. at each end of the request
    return reply
}""")
S3 = f"""Refuse a request at the door when the service cannot answer it in time. It fails in the two cases, but at the door it fails at once.

The limits protect the couriers. What protects the service? Northline takes 10 calls at a time, and each one needs 50 ms. In 300 ms, that is 60 calls at most. A burst of 500 requests does not fit.

To refuse work that you cannot finish is load shedding. `QuoteService` has a second semaphore for the full service, and the client gets `7 ERR busy`:

{pair(DOOR, """// Java equivalent: the same door with a java.util.concurrent.Semaphore
public CompletableFuture<Quote> quote(String destination) {
    if (!accepting) return CompletableFuture.failedFuture(new ShuttingDownException());
    if (!admission.tryAcquire()) return CompletableFuture.failedFuture(new BusyException());
    CompletableFuture<Quote> reply = best(destination).toFuture();
    reply.whenComplete((q, e) -> admission.release());
    return reply;
}""")}

`tryAcquire` never waits, so the event loop can call `quote`. `whenComplete` gives the permit back at each end: a price, an error or a cancel.

`ShedDemo` sends the burst of 500, with a deadline of 300 ms. On virtual time, it gave these results:

| The door admits | Live answers | Too late | Busy | Wait with no result |
|---|---|---|---|---|
| All 500 | 50 | 450 | 0 | 135,000 ms |
| 100 | 50 | 50 | 400 | 15,000 ms |
| 50 | 50 | 0 | 450 | 0 ms |

The number of good answers is 50 in each row. The sixth round of 10 calls ends exactly at the deadline, and the demo counts it as late. A wider door adds no answer. It only adds clients that wait 300 ms for nothing. With a door of 50, the 450 others know it at once, and they can ask a different service.

Next action: run the box below, then run it with a door of 100."""

# ------------------------------------------------------------------ part 5: the load test
S4 = """Test the service with more requests than it can answer. Only then do you see what the door does.

A burst ends. A steady overload does not. `LoadDemo` sends 400 requests a second for 5 seconds in real time. The courier can do 200 a second: 10 calls at once, 50 ms each. The client does not wait for an answer before it sends the next request.

On the test Mac, one run printed this:

```text
no door    live:  100 ( 20 a second)   late: 1900   busy:    0   live answers: p50 176 ms, p99 284 ms
door 50    live: 1030 (206 a second)   late:    0   busy:  970   live answers: p50 249 ms, p99 259 ms
door 20    live: 1000 (200 a second)   late:    0   busy: 1000   live answers: p50  97 ms, p99 101 ms
```

Look at the first line. The courier can do 200 calls a second, and only 20 clients a second got a price. The load was two times the limit, and the service lost 90% of its answers. Why?

A semaphore serves the oldest request first. In an overload, the oldest request is almost 300 ms old. It gets its permit a few ms before its deadline, and its call cannot end in time. So the courier works, and each result is too late. All 100 good answers came at the start, before the queue was long.

With a door, the queue stays short. Little's law gives the time again: 50 requests in the service and 200 a second make 250 ms. With 20 requests, it is 100 ms, and the number of answers is the same.

So a good door is small: calls at once, plus a short queue. Here a door of 20 gives the best result.

The test had these conditions: an Apple M2 Max with 12 cores, macOS 27.0.1, OpenJDK 25.0.5 and kotlinx.coroutines 1.11.0. The client, the service and an invented courier were in one program, with no network. Other programs used the computer. In three runs, the live answers were 100, 1,027 to 1,030 and 998 to 1,000.

Next action: run the box below, and compare the first line with the third."""
def _load(wide):
    return bars([("No door", 20, "20 a second", "mint"), ("Door of 50", 206, "206 a second", "mint"), ("Door of 20", 200, "200 a second", "mint")], 206,
                "Three bars. Live answers a second with 400 requests a second: 20 with no door, 206 with a door of 50, and 200 with a door of 20.", 0, wide)
FIG4 = figure("With no door, an overload leaves 20 good answers a second, and not 200",
              "400 requests a second for a courier that can do 200. The bar is the number of live answers a second.", _load(True), _load(False),
              "One of three runs of `LoadDemo` on the test Mac (Apple M2 Max, OpenJDK 25.0.5). Your numbers will be different.")

# ------------------------------------------------------------------ part 6: the shutdown
STOP = same_as(f"{SOL}/QuoteService.kt", """suspend fun shutdown(grace: Duration): Int {
    accepting = false                                           // 1. no new requests
    val job = scope.coroutineContext.job
    withTimeoutOrNull(grace) { job.children.toList().joinAll() }   // 2. let the open requests end
    val left = job.children.count()
    job.cancelAndJoin()                                         // 3. cancel the others, and wait for them
    return left
}""")
S5 = f"""Stop the service in a fixed order: close the door, let the open requests end, and then cancel the others. A stop with no order loses answers that are almost ready.

This is a graceful shutdown. The time that the open requests get is the grace period. `QuoteApp` does the first and the last step with the Netty server. The three steps between them are in `QuoteService`:

{pair(STOP, """// Java equivalent for a service with an ExecutorService
void shutdown(Duration grace) throws InterruptedException {
    accepting = false;                                          // 1. no new requests
    pool.shutdown();
    if (!pool.awaitTermination(grace.toMillis(), MILLISECONDS)) {   // 2. let the open requests end
        pool.shutdownNow();                                     // 3. interrupt the others
        pool.awaitTermination(5, SECONDS);                      //    and wait for them
    }
}""")}

`ShutdownDemo` has three open requests, of 100, 300 and 2,000 ms. At its end, each one needs 20 ms to give a connection back. On virtual time, the demo printed:

```text
cancel()              returns after   0 ms   answered: 0 of 3   coroutines that still run: 3
cancelAndJoin()       returns after  20 ms   answered: 0 of 3   coroutines that still run: 0
500 ms, then the same returns after 520 ms   answered: 2 of 3   coroutines that still run: 0
```

`cancel()` only sends the signal. When it returns, three coroutines still do their last work. If the program closes the connections now, that work fails. `cancelAndJoin()` waits until they end. With a grace period of 500 ms, two of the three clients also get their price.

The grace period has a limit, because one request can hang. Make it shorter than the time that your platform gives the program before it stops it by force.

After step 3, the server closes its connections and stops its event loops. The replies of the open requests left before that.

Next action: run the box below, and find the line where work continues after the call returns."""
_steps = [("Server", ("door closed", "no new clients"), "sky"), ("Service", ("no new work", "no new requests"), "sky"), ("Drain", ("grace period", "the grace period"), "acc"),
          ("Cancel", ("and wait", "cancel the others, and wait"), "stone"), ("Close", ("loops stop", "close connections, stop the loops"), "stone")]
_l5 = "Five steps from left to right: the server takes no new clients, the service takes no new work, the open requests drain in the grace period, the others are cancelled and the service waits for them, and the server closes."
FIG5 = figure("The open requests get a grace period before the cancel", "The five steps of a graceful shutdown.", flow(_l5, _steps), flow(_l5, _steps, wide=False),
              "In `ShutdownDemo`, the grace period of 500 ms saved two of three answers.")

# ------------------------------------------------------------------ part 7: the design review
S6 = """Select the thread model by the place where the work waits. Keep the limits in each model.

A reviewer asks: "Is one virtual thread for each connection not simpler?" A virtual thread is a thread that the JDK makes so light that a program can have many thousands. Its code can block: it waits in the call, and the code stays plain.

It is a good question. The two designs have the same limits:

| Subject | This service | One virtual thread for each connection |
|---|---|---|
| A connection with no work | A few loops watch all of them | One parked virtual thread each |
| A wait for a courier | A suspended coroutine | A blocked virtual thread |
| A cancel | Goes down the tree to each call | An interrupt: the client of the courier must react to it |
| The limit of a courier | A semaphore | A semaphore |
| The door and the shutdown | The same | The same |
| Frames and backpressure | Netty decoders and auto-read | Your own read loop |
| The code | Futures at the edge, coroutines inside | Plain Java |

Use virtual threads when the couriers have only clients that block, such as JDBC. This design then needs a pool of blocking threads behind the coroutines, and you pay for two models. Use them also when the team writes Java and the connections are some thousands.

Keep the event loop when the service already uses Netty, or when you need control of the protocol. Keep it also when the clients do not block and a cancel must arrive at each of them.

Does a move to virtual threads remove a limit? Yes, one: the pool. A pool of 200 threads was also a limit of 200 requests, and possibly nobody wrote it down. So write the semaphores before you remove the pool.

The Java twin of `BulkheadDemo` shows it. It starts 40 virtual threads, and the semaphore still lets only 4 calls through.

Next action: run that twin, and find the two lines that are the limit."""

whole = read(f"{SOL}/Resilience.kt")
def part_of(a, b):
    t = whole[whole.index(a):]
    return t[:t.index(b)].rstrip() if b else t.rstrip()
KOT = part_of("suspend fun <T> retrying", "/**\n * Runs [call]. If") + "\n\n" + part_of("class GuardedProvider(", None)
VT = """// Java on virtual threads: the same guards around a courier client that blocks
final class GuardedProvider {
    private final BlockingProvider delegate;
    private final Semaphore permits;
    private final Backoff backoff;

    GuardedProvider(BlockingProvider delegate, int maxConcurrent, Backoff backoff) {
        this.delegate = delegate;
        this.permits = new Semaphore(maxConcurrent);
        this.backoff = backoff;
    }

    Quote quote(String destination) throws IOException, InterruptedException {
        if (!delegate.idempotent()) return once(destination);        // 2. never repeat a booking
        for (int n = 1; ; n++) {
            try {
                return once(destination);
            } catch (IOException e) {
                if (n > backoff.retries()) throw e;                   // no more retries
                double factor = 1 + backoff.jitter() * (ThreadLocalRandom.current().nextDouble() * 2 - 1);
                Thread.sleep((long) (backoff.nominal(n).toMillis() * factor));   // an interrupt ends the wait
            }
        }
    }

    private Quote once(String destination) throws IOException, InterruptedException {
        permits.acquire();                                           // 1. each call holds a permit
        try {
            return delegate.quote(destination);
        } finally {
            permits.release();
        }
    }
}"""

L = {
 "id": "cap2-03",
 "format": 2,
 "title": "Hold up under load",
 "minutes": 66,
 "goal": "By the end, you can give each courier its own limit, retry with no harm, and cut a slow tail with a second call. You can refuse work at the door, prove it with a load test, and stop the service in order.",
 "before": [
  {"id": "cap2-02", "idea": "Each request asks three couriers at once. Each call has a deadline of 300 ms, and a late courier is no answer."},
  {"id": "vt-03", "idea": "A semaphore has a fixed number of permits. Calls at once = calls a second x seconds for one call."},
  {"id": "co-09", "idea": "`select` waits for more than one thing and takes the first that is ready."}
 ],
 "warmup": {
  "q": "Northline takes 10 calls at a time, and each call needs 50 ms. Each request has a deadline of 300 ms. A burst of 500 requests arrives, and the service puts them all in a queue. How many get a price from Northline?",
  "options": ["All 500, but the last ones get it later", "About 50 to 60: six rounds of ten fit in 300 ms", "About 10: only the first round", "None: the burst stops Northline"],
  "answer": 1,
  "why": "10 calls at once with 50 ms each make 200 calls a second, so 300 ms has room for 60. `ShedDemo` gave 50, because the sixth round ends exactly at the deadline. The 450 others waited 300 ms and got nothing. The queue did not give them a price. It only made their failure slow."
 },
 "sections": [
  {"h": "Give each courier its own limit", "body": S0, "figure": FIG0,
   "refs": [{"title": "Semaphore (kotlinx.coroutines API)", "url": "https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-core/kotlinx.coroutines.sync/-semaphore/", "kind": "docs"}],
   "try": {"title": "Forty requests, and a limit that you select", "minutes": 3,
    "steps": ["Run the command of the box, and read the two lines.",
              "Add `-Pargs=8` to the command. Write the time that you expect for 40 calls, 8 at once.",
              "Run it, and compare."],
    "code": demo("BulkheadDemo"),
    "expect": "With a limit of 8, the demo prints 8 calls at most and 250 ms: 5 rounds of 50 ms. The Java twin has the same peaks in real time. With a limit of 4, it took 577 to 598 ms in three runs on the test Mac. Your times will be different."}},
  {"h": "Retry only what is safe to repeat", "body": S1, "figure": FIG1,
   "refs": [{"title": "Retry (Reactor Core API)", "url": "https://projectreactor.io/docs/core/release/api/reactor/util/retry/Retry.html", "kind": "docs"}],
   "try": {"title": "A thousand retries in one millisecond", "minutes": 3,
    "steps": ["Run the command of the box, and find the busiest millisecond of each form.",
              "Add `-Pargs=0.1`. Write the range of the retries that you expect.",
              "Run it, and compare the busiest millisecond with the first run."],
    "code": demo("RetryJitterDemo"),
    "expect": "With no jitter, all 1,000 retries are in one millisecond. With 0.5, the busiest millisecond has 18 (17 in the Java twin, which has other random numbers). With 0.1, the retries come between 90 and 110 ms, and the busiest millisecond has 58. Less jitter gives less space."}},
  {"h": "Send a second call when the first is slow", "body": S2, "figure": FIG2,
   "refs": [{"title": "Select expression (Kotlin documentation)", "url": "https://kotlinlang.org/docs/select-expression.html", "kind": "docs"}],
   "try": {"title": "Cut the tail of Northline", "minutes": 3,
    "steps": ["Run the command of the box, and compare the p99 and the number of calls.",
              "Add `-Pargs=30`. That is below the usual 40 ms. Write the number of calls that you expect.",
              "Run it, and say who pays for this hedge."],
    "code": demo("HedgeDemo"),
    "expect": "With a hedge at 80 ms: p99 120 ms and 210 calls. At 30 ms: p99 40 ms, but 400 calls. Northline pays, because its load is two times higher. The Java twin runs in real time, all requests at once. In three runs on the test Mac, its p99 went from 605 to 610 ms down to 132 to 134 ms."}},
  {"h": "Refuse at the door what you cannot finish", "body": S3,
   "no_figure": "The results are three rows with the same five numbers, so they are a table. The part on the load test draws the result that matters most.",
   "try": {"title": "A burst of 500 at the door", "minutes": 3,
    "steps": ["Run the command of the box, and find the number of live answers in each line.",
              "Add `-Pargs=100`. Write the number of late requests that you expect.",
              "Run it, and compare with the table."],
    "code": demo("ShedDemo"),
    "expect": "The live answers stay at 50. With a door of 100, 50 requests are late and 400 are busy. The Java twin has the same counts in real time. In three runs on the test Mac, its wait with no result was 141,921 to 144,089 ms."}},
  {"h": "Test it with too much load", "body": S4, "figure": FIG4,
   "try": {"title": "Twice the load that the courier can do", "minutes": 4,
    "steps": ["Run the command of the box. It takes about 20 seconds, and its first line is only a warm-up.",
              "Add `-Pargs=150`. That is below the limit of 200 a second. Write what the door changes now.",
              "Run it, and compare the three lines."],
    "code": demo("LoadDemo"),
    "expect": "With 150 requests a second, the three lines are equal: 750 live answers, p50 51 ms, nothing late and nothing busy. The door costs nothing until the overload comes. In the Java twin, the live answers were 100, 910 to 930 and 892 to 908 in three runs on the test Mac. Your numbers will be different."}},
  {"h": "Stop the service in order", "body": S5, "figure": FIG5,
   "refs": [{"title": "cancelAndJoin (kotlinx.coroutines API)", "url": "https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-core/kotlinx.coroutines/cancel-and-join.html", "kind": "docs"}],
   "try": {"title": "Stop three open requests", "minutes": 3,
    "steps": ["Read `ShutdownDemo`. Write the number of answers that you expect for each of the three stops.",
              "Run the command of the box.",
              "Run the Java twin, and compare `shutdownNow()` with `cancel()`."],
    "code": demo("ShutdownDemo"),
    "expect": "The answers are 0, 0 and 2 of 3. Only `cancel()` leaves 3 coroutines that still run. In the Java twin, `shutdownNow()` also returns after 0 to 1 ms with 3 tasks that still run. The stop with the grace period took 535 to 540 ms in three runs on the test Mac."}},
  {"h": "Is one virtual thread for each connection simpler?", "body": S6,
   "no_figure": "Two designs with the same seven properties are a table, and the text has it.",
   "refs": [{"title": "JEP 444: Virtual Threads", "url": "https://openjdk.org/jeps/444", "kind": "docs"}],
   "try": {"title": "The limit stays", "minutes": 2,
    "steps": ["Open `BulkheadDemoJava` in the first box of this page. Find `acquire` and `release`.",
              "Run `./gradlew :quotes:demo -Pmain=workbench.quotes.l03.BulkheadDemoJava`.",
              "Write what the courier sees if a colleague removes the two lines."],
    "expect": "The first line of the output is the answer: `calls in flight at most: 40`. A virtual thread for each request has no limit of its own. With the semaphore, the peak is 4."}}
 ],
 "analogy": "Three delivery companies serve a small post office. At the gate of each company, only a fixed number of vans can wait. The clerk asks a company one more time only if the question costs nothing. If a company is slow today, the clerk calls its second phone line and takes the first answer. When the hall is full, a sign at the door says \"full\", and people go to a different office at once. In the evening, the door closes first, the people in the hall get their answer, and then the lights go off.\n\nThe picture breaks at this point: the second phone line has its own clerk. A hedge goes to the same courier, so it uses one of the same ten places.",
 "in_your_world": "Look at one service that calls other services. For each call, write four things: the limit of calls at once, the deadline, the number of retries, and whether a repeat is safe. A retry around a payment or a booking is the first one to repair. Then look for retries in more than one layer. With two retries in each of three layers, one request makes 3 x 3 x 3 = 27 calls in a bad moment.",
 "mistake": "The usual mistake is a long queue in front of a full service, \"so that we lose no request\". In the load test, that queue was the cause of the loss. With 400 requests a second and no door, 1,900 of 2,000 requests were late, and only 20 a second got a price. With a door of 20, the same service gave 200 a second. A queue helps with a short burst. In a steady overload, it only makes each request old before its work starts.",
 "compare": {
  "title": "The guards of a courier on virtual threads and with coroutines",
  "java": {"title": "GuardedProvider.java (virtual threads)", "src": VT},
  "kotlin": {"title": "Resilience.kt", "src": KOT},
  "note": "The rules are the same: a permit for each call, one call for a booking, and retries with jitter only for an `IOException`.\n\nThe difference is the wait and the cancel. In Kotlin, `withPermit` and `delay` suspend, and a cancel goes down the tree of jobs. On virtual threads, `acquire` and `sleep` block, and a virtual thread makes that cheap. A cancel is an interrupt. It ends the two waits, but the courier client must also react to it.\n\nThe Java version has no hedge. With threads, a hedge needs an `ExecutorCompletionService` and an interrupt for the other call. This class ran in a scratch test on the test Mac: three calls for a courier that fails, and one call for a booking."
 },
 "worked": {
  "title": "Follow one request through each guard",
  "steps": [
   {"say": "The service has 49 open requests, and its door admits 50. A request for Lisbon arrives and takes the last permit. The client after it gets `ERR busy`.",
    "code": """if (!admission.tryAcquire()) return CompletableFuture.failedFuture(BusyException())   // 49 -> 50: admitted
val reply = scope.future { best.quote(destination) }    // a deadline of 300 ms for each call
reply.whenComplete { _, _ -> admission.release() }
return reply""", "lang": "kotlin",
    "alt_code": """// Java equivalent: the same door in front of a Reactor fan-out
if (!admission.tryAcquire()) return CompletableFuture.failedFuture(new BusyException());   // 49 -> 50: admitted
CompletableFuture<Quote> reply = best(destination).toFuture();       // a deadline of 300 ms for each call
reply.whenComplete((q, e) -> admission.release());
return reply;""", "alt_lang": "java"},
   {"say": "The three calls start at 0 ms. This call to Northline is a slow one, so the hedge starts at 80 ms with its own permit. Fjord gets one call and no hedge, because its price is a booking.",
    "code": "  0 ms  northline  call 1 starts, permit 1 of 10\n 80 ms  northline  no answer: call 2 starts, permit 2 of 10\n120 ms  northline  call 2 answers 12.45, and call 1 is cancelled\n  0 ms  fjord      one call, permit 1 of 5\n200 ms  fjord      answers 12.43", "lang": "text"},
   {"say": "Eastgate fails at 30 ms. Its permit goes back during the wait. The wait is 50 ms x 1.3 = 65 ms, so call 2 starts at 95 ms. At 200 ms, all three couriers have an answer, and the lowest price wins.",
    "code": "  0 ms  eastgate   call 1 starts\n 30 ms  eastgate   IOException, the permit goes back, wait 65 ms\n 95 ms  eastgate   call 2 starts\n145 ms  eastgate   answers 12.41\n200 ms  the reply  12.41 from eastgate, and the permit of the door goes back", "lang": "text"},
   {"say": "Now the same request, but the client hangs up at 100 ms. Which calls are open then, and what stops them? Four calls are open: two to Northline, call 2 to Eastgate, and the one call to Fjord. The handler cancels the future, the coroutine is cancelled, and all four calls stop at 100 ms. The future is complete, so the permit of the door goes back too. A test on virtual time with these numbers gave exactly this list.", "code": "", "lang": ""}
  ]
 },
 "lab": {
  "title": "Limits, retries, a hedge, a door and a shutdown",
  "minutes": 20,
  "files": [f"{lab}/main/{K}/Resilience.kt", f"{lab}/main/{K}/QuoteService.kt", f"{lab}/main/{K}/QuoteApp.kt", f"{lab}/main/{K}/Provider.kt"],
  "run": "./gradlew :quotes:test --tests 'workbench.quotes.l03.*'",
  "steps": [
   "Run the tests: all 13 fail. The package `l03` has the solutions of the two lessons before it.",
   "Write `GuardedProvider.quote` with the points 1 to 3 of its comment. Four tests pass.",
   "Add the jitter to `retrying`: one line for the factor, and the `delay` that uses it. Five tests pass.",
   "Write `hedged` as its comment says. Eight tests pass.",
   "In `QuoteService`, write the door and `shutdown`. All 13 tests pass, also the two with a real connection."
  ],
  "hints": [
   "The test \"the limit counts hedges too\" sees 2 calls: put the permit into the function that you give to `hedged`.",
   "The hedge test shows 1,000 and not 130: `coroutineContext.cancelChildren()` is missing after `select`.",
   "In `shutdown`, wait for `job.children.toList().joinAll()` in `withTimeoutOrNull(grace)`, count the children, and then call `cancelAndJoin()`."
  ],
  "done_when": "All 13 tests in `UnderLoadTest` pass in three runs. You can say for each guard which failure it stops."
 },
 "drill": {
  "title": "Write the hedge from memory",
  "minutes": 4,
  "prompt": "Close this page and the lab. Write `suspend fun <T : Any> hedged(after: Duration, call: suspend () -> T): T`. Start the call. If there is no answer after `after`, start one more. Return the first answer, and stop the other call. Which line makes the hedge useless if it is missing?",
  "answer": {"lang": "kotlin", "src": """suspend fun <T : Any> hedged(after: Duration, call: suspend () -> T): T = coroutineScope {
    val first = async { call() }
    val early = withTimeoutOrNull(after) { first.await() }   // stops the wait, not the call
    if (early != null) return@coroutineScope early
    val second = async { call() }
    val winner = select { first.onAwait { it }; second.onAwait { it } }
    coroutineContext.cancelChildren()                         // this line: the scope waits for each child
    winner
}""",
   "alt": {"lang": "java", "src": """// Java equivalent with Reactor
<T> Mono<T> hedged(Duration after, Mono<T> call) {
    return Mono.firstWithValue(call, Mono.delay(after).then(call));   // the other source is cancelled
}"""}}
 },
 "recap": [
  "Each courier has a semaphore with the number of its contract, and each call takes a permit. A hedge takes one too.",
  "Retry only calls that are safe to repeat, and give each retry a different wait. A booking gets one call.",
  "A hedge after the usual time cut the p99 from 600 to 120 ms for 5% more calls.",
  "A request that cannot make its deadline gets `ERR busy` at the door. `tryAcquire` never waits.",
  "In a steady overload with no door, the service gave 20 answers a second in place of 200.",
  "Stop in order: no new clients, no new requests, a grace period, `cancelAndJoin()`, then close. With virtual threads, all these limits stay."
 ],
 "quiz": [
  {"q": "In `hedged`, the second call answers at 110 ms, and the first one needs 600 ms. The author forgot `cancelChildren()`. When does `hedged` return?",
   "options": ["At 110 ms, because `select` cancels the other call", "At 600 ms, because the scope waits for each child", "At 110 ms, and the slow call continues in the background", "Never, because the two calls wait for one permit"],
   "answer": 1,
   "why": "`select` only takes the first result. It stops nothing. The first call is still a child of the `coroutineScope`, and a scope returns only after all its children end. In the lab test, the time was 1,000 ms in place of 130.",
   "from": "co-09"},
  {"q": "With `Retry.backoff(2, Duration.ofMillis(50))`, a call fails each time with an `IOException`. How many calls does the courier get?",
   "options": ["2", "4", "It depends on the jitter", "3"],
   "answer": 3,
   "why": "The first call and two retries make three calls. Jitter changes the moment of a retry and not the number. A scratch test on the test Mac counted 3. Think of this number when you set the limit of the courier, because each call needs a permit.",
   "from": "rx-05"},
  {"q": "A courier allows 10 calls at once, and each call takes 50 ms. How many calls a second can it do, and how many permits do you give it?",
   "options": ["200 a second, and 10 permits", "500 a second, and 50 permits", "10 a second, and 10 permits", "200 a second, and 200 permits to be safe"],
   "answer": 0,
   "why": "Little's law: 10 calls at once / 0.05 s = 200 calls a second. The permits are the number of the contract. More permits do not make the courier faster. They only move the queue to the courier.",
   "from": "vt-03"},
  {"q": "`shutdown` must leave no coroutine. Which line makes sure of that?",
   "options": ["`scope.cancel()`, which stops each coroutine before it returns", "`accepting = false`, because no new request can start", "`job.cancelAndJoin()`, which waits for each child", "`withTimeoutOrNull(grace)` around the wait for the children"],
   "answer": 2,
   "why": "`cancel()` only sends the signal. In `ShutdownDemo`, 3 coroutines still ran when it returned. `cancelAndJoin()` waits until each child ends. The grace period lets requests end, but it stops none of them.",
   "from": "co-03"},
  {"q": "The couriers have only Java clients that block. The service has about 2,000 connections, and the team writes Java. What is the best reason to use one virtual thread for each connection?",
   "options": ["Each request becomes faster on a virtual thread", "With clients that block, this design needs a thread pool too, and then you pay for two models", "The limits for the couriers are not necessary any more", "Netty cannot hold 2,000 connections"],
   "answer": 1,
   "why": "The place of the wait selects the model. A client that blocks waits on a thread, so the event loop helps little here. A virtual thread is not faster. It only makes the wait cheap. The limits stay, because 40 virtual threads with no semaphore made 40 calls at once.",
   "from": "io-08"}
 ],
 "flashcards": [
  {"front": "Where does the permit of a bulkhead go?", "back": "Around each single call. The wait before a retry holds no permit, and a hedge takes its own."},
  {"front": "How do you find the limit for a courier?", "back": "It is the number of calls at once in its contract. That number / the time of one call = calls a second."},
  {"front": "Which calls can you retry or hedge?", "back": "Only calls that are safe to repeat. A price that is a booking gets one call."},
  {"front": "Why does a retry need jitter?", "back": "Clients that failed together come back together. In the demo, 0.5 changed the busiest millisecond from 1,000 retries to 18."},
  {"front": "When does a hedge start, and what does it cost?", "back": "After the usual time of the courier. In the demo: at 80 ms, 5% more calls, and a p99 of 120 ms in place of 600."},
  {"front": "Why is a long queue bad in a steady overload?", "back": "Each request is almost at its deadline when its work starts. The courier works, and the answers are late."},
  {"front": "What is the order of a graceful shutdown?", "back": "No new clients, no new requests, the grace period, `cancelAndJoin()` for the others, then close the connections and the loops."}
 ],
 "terms": [
  {"term": "Bulkhead", "plain": "A limit on the calls that are open at the same time to one other service."},
  {"term": "Idempotent call", "plain": "A call that you can repeat, and the result is the same as with one call."},
  {"term": "Jitter", "plain": "A random change of each wait, so that clients do not come back together."},
  {"term": "Tail", "plain": "The slowest few calls. The p99 is the time that 99 calls in 100 do not exceed."},
  {"term": "Hedge", "plain": "A second, equal call when the first is slow. The first answer wins, and the other call is cancelled."},
  {"term": "Load shedding", "plain": "To refuse work at once when the service cannot finish it in time."},
  {"term": "Grace period", "plain": "The time that open requests get to end before a shutdown cancels them."}
 ],
 "explain_back": {
  "prompt": "A reviewer says: \"Semaphores, retries, hedges, a door. This is too much. One virtual thread for each connection is simpler.\" Defend your design: say what each guard stops, and which guards stay with virtual threads.",
  "answer": "Each guard stops a failure that we measured. The semaphore of a courier keeps our calls at the number of its contract. Jitter stops 1,000 retries in one millisecond, and a booking is never repeated. The hedge cuts the p99 of Northline from 600 to 120 ms for 5% more calls. The door keeps the queue short: with no door and two times the load, we gave 20 answers a second in place of 200. The shutdown in order saves the answers that are almost ready. With virtual threads, all of them stay, because a virtual thread has no limit of its own. I change the model when the courier clients block, because this design then needs a thread pool too."
 },
 "deeper": {
  "minutes": 4,
  "body": "The lab stops at fixed limits. Three more guards come after them in production. The lab does not have them, so this text is a plan and not a measurement.\n\n**A circuit breaker.** A retry helps with a short failure. When a courier is down for an hour, retries only add load. A circuit breaker counts the failures. After too many, it stops the calls for a fixed time, and then it lets a few test calls through. Put it outside of the retry loop, so that an open breaker fails at once.\n\n**A budget for retries.** Permit retries only up to a share of all calls, for example 10%. In a long failure, the budget is empty, and the service does not multiply its own load.\n\nThe third guard is measurement. For each courier, record the time of the calls, the permits in use, the retries and the hedges. The time of the hedge and the size of the door come from these numbers. With no measurement, the 80 ms and the door of 20 in this lesson are only guesses for your service.\n\nThe door also needs care when one client sends most of the load. One limit for all clients lets that client take all places. Then give each client its own small limit."
 },
 "sources": [
  {"title": "Semaphore (kotlinx.coroutines API)", "url": "https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-core/kotlinx.coroutines.sync/-semaphore/"},
  {"title": "Select expression (Kotlin documentation)", "url": "https://kotlinlang.org/docs/select-expression.html"},
  {"title": "Cancellation and timeouts (Kotlin documentation)", "url": "https://kotlinlang.org/docs/cancellation-and-timeouts.html"},
  {"title": "Retry (Reactor Core API)", "url": "https://projectreactor.io/docs/core/release/api/reactor/util/retry/Retry.html"},
  {"title": "JEP 444: Virtual Threads", "url": "https://openjdk.org/jeps/444"}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/cap203_stage.py)
from cap203_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/cap2-03.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
