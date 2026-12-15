"""Lesson vt-06, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/vt06.py

Each number in this lesson comes from a run on the test Mac (Apple M2 Max, 12 cores, macOS 27.0.1,
OpenJDK 25.0.5, and OpenJDK 21.0.13 where the text names JDK 21). The runs are listed in
brief/retrofit/vt-06.md. The facts about Spring Boot, Quarkus and HikariCP come from the linked pages.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, figure

lab = "labs/vthreads/src"
P = "java/workbench/vthreads/l06"
K = "kotlin/workbench/vthreads/l06"
read = lambda p: (ROOT / p).read_text()
demo = lambda name: f"./gradlew :vthreads:demo -Pmain=workbench.vthreads.l06.{name}"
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

HIKARI = "https://github.com/brettwooldridge/HikariCP/wiki/About-Pool-Sizing"
QUARKUS = "https://quarkus.io/guides/virtual-threads"

# ------------------------------------------------------------------ part 1
OLD = pair("""public final class QuoteService implements AutoCloseable {
    // 10 platform threads, because the database pool has 10 connections
    private final ExecutorService workers = Executors.newFixedThreadPool(10);

    public Quote quote(QuoteRequest request) throws Exception {
        String tier = db.tier(request.customerId());    // 5 ms on a borrowed connection
        BigDecimal rate = fx.rate(request.pair());      // 100 ms: the exchange-rate service
        return new Quote(request.customerId(), request.pair(), rate, fee(tier, request.amount()));
    }
}""",
"""class QuoteService(private val db: CustomerDb, private val fx: FxApi) : AutoCloseable {
    // 10 platform threads, because the database pool has 10 connections
    private val workers = Executors.newFixedThreadPool(10)

    fun quote(request: QuoteRequest): Quote {
        val tier = db.tier(request.customerId)    // 5 ms on a borrowed connection
        val rate = fx.rate(request.pair)          // 100 ms: the exchange-rate service
        return Quote(request.customerId, request.pair, rate, fee(tier, request.amount))
    }
}""")

S0 = f"""A fixed pool of 10 threads does two jobs. It runs the requests, and it lets only 10 requests reach the database at the same time. A swap to virtual threads removes the second job.

The service of this lesson is `QuoteService`. A quote is a price offer. For each request, the service makes two calls:

1. It reads the level of the customer from the database. The query takes 5 ms on a borrowed connection.
2. It asks an exchange-rate service for the rate of the day. That call takes 100 ms.

The database is behind a connection pool: 10 open connections that requests borrow and give back. A request that finds no free connection waits in the pool for 30 ms at most. Then the pool throws an exception.

{OLD}

The move to virtual threads looks like one line: replace `newFixedThreadPool(10)` with `newVirtualThreadPerTaskExecutor()`. `MigrationDemo` sends 300 requests at the same time to each version. On the test Mac, it printed:

```text
A: fixed pool of 10                 3,414 ms   ok 300   failed   0   rate calls in flight at peak  10
B: virtual threads                    146 ms   ok  50   failed 250   rate calls in flight at peak  50
```

In nine runs, version B lost 238 to 250 of the 300 requests. Each one failed with `connection pool: no connection after 30 ms`.

Why? With the pool of 10 threads, only 10 requests ran, so only 10 asked for a connection. With one virtual thread for each request, all 300 asked in the same millisecond. The connection pool served about 50 of them in 30 ms, and refused the others.

A test with a low load does not show the problem. With a burst of 40 requests, version B lost 0 requests in three runs. With 60 requests it lost 10, and with 100 requests it lost 49 or 50.

Next action: run the box below, and guess line B first."""

rows0 = [("10 at the same time", 0, "0 failed", "sky"), ("40 at the same time", 0, "0 failed", "sky"),
         ("60 at the same time", 10, "10 failed", "sky"), ("100 at the same time", 50, "50 failed", "sky"),
         ("300 at the same time", 250, "250 failed", "sky")]
aria0 = ("Bars: the requests that failed after the plain swap to virtual threads, for five sizes of a burst. 10 requests: 0 "
         "failed. 40 requests: 0 failed. 60 requests: 10 failed. 100 requests: 50 failed. 300 requests: 250 failed.")
FIG0 = figure("After the plain swap, a burst of 40 requests passes, and a burst of 300 loses 250",
              "Requests that failed in version B of `MigrationDemo`: one virtual thread for each request, and no limit in front of the 10 connections.",
              bars(rows0, 250, aria0, accent=4), bars(rows0, 250, aria0, accent=4, wide=False),
              "One run for each size on the test Mac. In three runs with 100 requests, 49 or 50 failed. In nine runs with 300 requests, 238 to 250 failed.")

# ------------------------------------------------------------------ part 2
SEM = pair("""private final Semaphore dbPermits = new Semaphore(db.poolSize(), true);   // one permit for each connection

public Quote quote(QuoteRequest request) throws Exception {
    String tier;
    dbPermits.acquire();                                // before the try
    try {
        tier = db.tier(request.customerId());           // only the database call holds a permit
    } finally {
        dbPermits.release();
    }
    BigDecimal rate = fx.rate(request.pair());          // no limit on the rate calls
    return new Quote(request.customerId(), request.pair(), rate, fee(tier, request.amount()));
}""",
"""private val dbPermits = Semaphore(db.poolSize, true)          // one permit for each connection

fun quote(request: QuoteRequest): Quote {
    val tier = withDbPermit { db.tier(request.customerId) }   // only the database call holds a permit
    val rate = fx.rate(request.pair)                          // no limit on the rate calls
    return Quote(request.customerId, request.pair, rate, fee(tier, request.amount))
}""")

S1 = f"""Put one shared `Semaphore` around the database call, with one permit for each connection. A semaphore is a counter of permits: a thread takes a permit before the call, and gives it back after the call.

{SEM}

Three details are important:

- The semaphore is one object in a field, and all requests share it.
- `acquire()` is before the `try`. Then an interrupted wait releases no permit.
- Only the database call holds the permit. The rate call runs with no limit.

The Kotlin code puts `acquire`, `try` and `release` in a small `inline` function, `withDbPermit`. You write it in the lab.

Version C of `MigrationDemo` is this code. On the test Mac, it printed:

```text
C: virtual threads + Semaphore(10)    312 ms   ok 300   failed   0   rate calls in flight at peak 160
```

Three runs took 309 to 313 ms, with no failure. The pool of version A took 3,414 to 3,437 ms, which is 11 times as long.

The 300 requests still used the database 10 at a time. But they waited at the semaphore, and that wait has no limit of 30 ms. The rate calls needed no limit, so 160 of them ran at the same time, and not 10.

The second argument `true` makes the semaphore fair: the thread that waited longest gets the next permit.

The number of permits is the limit, so take it from the resource. With 3 permits, version C took 755 to 770 ms. With 300 permits, 249 or 250 requests failed again, as in version B.

[JEP 444](https://openjdk.org/jeps/444) gives the same advice: do not pool virtual threads to limit concurrency, and use a semaphore.

Next action: run the box below, and guess the time with 3 permits first."""

rows1 = [("A: fixed pool of 10 threads", 3414, "3,414 ms", "sky"), ("C: Semaphore of 10 permits", 312, "312 ms", "sky"),
         ("C: Semaphore of 3 permits", 770, "770 ms", "sky")]
aria1 = ("Bars: the time for 300 requests with no failure. Version A, a fixed pool of 10 threads: 3,414 milliseconds. Version C, "
         "virtual threads and a semaphore of 10 permits: 312 milliseconds. Version C with 3 permits: 770 milliseconds.")
FIG1 = figure("With the semaphore, the 300 requests took 312 ms, and the pool of 10 threads took 3,414 ms",
              "Time for the burst of 300 requests in `MigrationDemo`. No request failed in these three versions.",
              bars(rows1, 3414, aria1, accent=1), bars(rows1, 3414, aria1, accent=1, wide=False),
              "One run for each row on the test Mac. Three runs gave 3,414 to 3,437 ms, 309 to 313 ms and 755 to 770 ms.")

# ------------------------------------------------------------------ part 3
DEADLINE = pair("""if (!dbPermits.tryAcquire(200, TimeUnit.MILLISECONDS)) {     // waits 200 ms at most
    throw new ShopBusyException("database busy, try again");   // a fast answer
}
try {
    tier = db.tier(request.customerId());
} finally {
    dbPermits.release();
}""",
"""if (!dbPermits.tryAcquire(200, TimeUnit.MILLISECONDS)) {     // waits 200 ms at most
    throw ShopBusyException("database busy, try again")        // a fast answer
}
val tier = try {
    db.tier(request.customerId)
} finally {
    dbPermits.release()
}""")

S2 = f"""Do not make the connection pool as large as the number of virtual threads. Let requests wait in your service, in front of the pool, and give that wait a deadline.

Why not 300 connections? The [wiki of the HikariCP connection pool]({HIKARI}) says that a database processes only a small number of queries at the same time. That number is rarely much more than two for each CPU core. Each copy of your service also has its own pool. So four copies with 20 connections each are 80 connections on one database.

A wait at the semaphore is cheap, and that is its risk. A virtual thread that waits uses little memory, so nothing stops the line. On a slow day of the database, the line grows, and each request in it is a caller who waits.

`DeadlineDemo` shows that day. A query takes 50 ms, and 300 requests arrive at the same time. The demo runs the burst with `acquire()`, and then with this code:

{DEADLINE}

```text
acquire()              ok 300, slowest 1,730 ms   busy   0, slowest    0 ms
tryAcquire(200 ms)     ok  40, slowest   333 ms   busy 260, slowest  230 ms
```

With `acquire()`, each request got a quote, and the last quote came after 1,730 ms. With the deadline, 40 requests got a quote after 333 ms at most. The other 260 got the answer "busy" after 230 ms at most. Three runs gave 40 or 41 quotes.

To refuse work early is load shedding. Take the deadline from the time that your callers accept.

The deadline also limits the line. Little's law gives the number: requests that wait = arrival rate × wait time. At 1,000 requests a second, a deadline of 200 ms lets 200 requests wait at most.

Next action: run the box below, and guess the number of quotes for a deadline of 1 second."""

rows2 = [("acquire(): 300 quotes", 1730, "1,730 ms", "sky"), ("Deadline: 40 quotes", 333, "333 ms", "sky"),
         ("Deadline: 260 busy answers", 230, "230 ms", "sky")]
aria2 = ("Bars: the slowest answer in a burst of 300 requests on a slow database. With acquire and no deadline, 300 quotes, the "
         "slowest after 1,730 milliseconds. With a deadline of 200 milliseconds, 40 quotes, the slowest after 333 milliseconds, "
         "and 260 busy answers, the slowest after 230 milliseconds.")
FIG2 = figure("With a deadline of 200 ms, the slowest answer came after 333 ms, and 260 requests got the answer busy",
              "The slowest answer of each kind in `DeadlineDemo`: 300 requests at the same time, 10 permits, and a query of 50 ms.",
              bars(rows2, 1730, aria2, accent=1), bars(rows2, 1730, aria2, accent=1, wide=False),
              "One run on the test Mac. Three runs gave 1,730 to 1,747 ms, 331 to 386 ms and 217 to 230 ms.")

# ------------------------------------------------------------------ part 4
S3 = f"""Do the move in five changes, in this order:

1. Run JDK 24 or later, where a wait in `synchronized` does not hold the carrier thread.
2. Replace each pool that runs blocking requests with `newVirtualThreadPerTaskExecutor()`.
3. For each resource that the pool protected, add one shared `Semaphore` with a deadline.
4. Replace each `ThreadLocal` cache with a shared object, and pass request data as arguments.
5. Keep work that only calculates on a pool of platform threads with a fixed size.

Each change has a measured reason from the test Mac.

Change 1 is first, because the other changes put more code on virtual threads. On JDK 21, three sleeps in `synchronized` stopped the other virtual threads for 327 to 338 ms. On JDK 25, the same test gave 57 to 60 ms. [JEP 491](https://openjdk.org/jeps/491) made this change in JDK 24. The [Quarkus guide]({QUARKUS}) names a real case: versions of the PostgreSQL JDBC driver before 42.6.0 pin on Java 21 to 23.

Change 3 is the one that people skip, because the tests with a low load pass. The burst of 40 requests lost nothing, and the burst of 300 lost 250. Look also for a resource with no limit at all, such as a service of a different team.

Change 4: with one virtual thread for each task, a `ThreadLocal` cache built 100,000 formatters for 100,000 tasks.

Change 5: 64 calculations took 68 ms on a pool of 12 platform threads, and 70 ms on virtual threads. Twelve long calculations on virtual threads made a small request wait 970 ms.

Three searches find the first candidates for changes 1, 2 and 4. In the lab code, they found one pool, one `ThreadLocal` and two `synchronized` methods.

Next action: run the three searches of the box below on the lab code."""

CH = (("1. JDK 24+", "no monitor pin", "no pin in synchronized", "sky"), ("2. Executor", "one per task", "one thread per task", "sky"),
      ("3. Limits", "one Semaphore", "one Semaphore each", "acc"), ("4. ThreadLocal", "no cache", "no cache per thread", "sky"),
      ("5. Calculations", "on a pool", "stay on a pool", "sky"))
def changes(wide):
    label = ("Five changes in order. 1: JDK 24 or later, so a wait in synchronized does not pin. 2: an executor that starts one "
             "virtual thread for each task. 3: one semaphore for each resource that the pool protected; this is the change "
             "that tests with a low load do not check. 4: no ThreadLocal cache. 5: calculations stay on a pool of platform threads.")
    if wide:
        s = Svg(700, 76, label)
        for i, (name, sub, _, hue) in enumerate(CH):
            x = 2 + i * 140
            s.card(x, 14, 132, 46, name, hue, cls="lbl sm", sub=sub)
            if i < 4:
                s.line(x + 133, 37, x + 139, 37, "ln")
        return s.svg()
    s = Svg(340, 270, label)
    for i, (name, _, sub, hue) in enumerate(CH):
        y = 6 + i * 52
        s.card(50, y, 240, 46, name, hue, sub=sub)
        if i < 4:
            s.line(170, y + 47, 170, y + 51, "ln")
    return s.svg()

FIG3 = figure("Tests with a low load pass without the third change, so it is the one that people skip",
              "The five changes of the move, in order. The orange card is the limit that the old pool gave with no line of code.",
              changes(True), changes(False),
              "The order comes from this lesson. On the test Mac, a burst of 40 requests lost 0 requests without the semaphore, and a burst of 300 lost 250.")

# ------------------------------------------------------------------ part 5
S4 = """After the move, do not read the thread count. Count the requests in flight, and the requests that wait at each semaphore.

A gauge is a number that goes up and down with the present state, such as the fuel gauge of a car. Two gauges show where requests wait:

- the requests in flight: started, and not yet answered
- the queue length of each semaphore, from `getQueueLength()`

Little's law connects the first gauge with two numbers that you know: requests in flight = throughput × time in the system. Throughput is the number of requests that finish in one second.

Use the law to predict. `MeasureDemo` sends 400 requests a second, one virtual thread each. A request holds one of 10 database permits for 20 ms, and then calls the rate service for 100 ms. So about 400 × 0.12 s = 48 requests are in flight. On the test Mac, the demo printed one line each 250 ms (two of them are here) and a summary:

```text
t=  509 ms   in flight   48   waiting for a db permit    0
t=1,006 ms   in flight   48   waiting for a db permit    0
throughput 377/s, mean time in system 121 ms
Little's law: throughput x time = 45.5; measured average in flight = 45.5
```

The gauge showed 48 or 49 on most lines, as the law predicts. The last line is the law with the measured numbers: 377 × 0.121 s = 45.5, and the average of the gauge was 45.5. The two numbers are below 48, because the averages include the start and the end of the run.

In two of three runs, no request waited for a permit. In one run, the queue gauge showed up to 11 in the first second, when other programs used the computer.

At 200 requests a second, the law gives 24, and the gauge showed 22 to 25.

Use the law in the other direction too. If the gauge shows 96 requests in flight at 400 requests a second, each request takes 240 ms.

Next action: run the box below, and calculate the requests in flight for 200 requests a second first."""

rows4 = [("Prediction: 400/s x 0.12 s", 48, "48", "sky"), ("Measured: 377/s x 0.121 s", 45.5, "45.5", "sky"),
         ("Average of the gauge", 45.5, "45.5", "sky")]
aria4 = ("Bars: requests in flight in MeasureDemo at 400 requests a second. The prediction from Little's law, 400 times 0.12 "
         "seconds: 48. The law with the measured throughput and time, 377 times 0.121 seconds: 45.5. The average of the gauge: 45.5.")
FIG4 = figure("Little's law gave 45.5 requests in flight, and the gauge measured 45.5",
              "Requests in flight in `MeasureDemo` at 400 requests a second: the prediction, the law with measured numbers, and the gauge.",
              bars(rows4, 48, aria4, accent=2), bars(rows4, 48, aria4, accent=2, wide=False),
              "One run on the test Mac. Three runs gave 45.4 to 50.6 from the law and 45.4 to 50.7 from the gauge.")

# ------------------------------------------------------------------ part 6
S5 = """To find the limit of a resource, divide its permits by the time that one request holds a permit. Ten permits, each held for 20 ms, serve 10 / 0.02 s = 500 requests a second at most.

What do the gauges show above that limit? `MeasureDemo` with 600 requests a second printed these lines on the test Mac (four of eight are here):

```text
t=  510 ms   in flight  156   waiting for a db permit  106
t=1,000 ms   in flight  259   waiting for a db permit  209
t=1,501 ms   in flight  361   waiting for a db permit  311
t=2,012 ms   in flight  470   waiting for a db permit  420
throughput 375/s, mean time in system 671 ms
```

The line at the semaphore grew on each sample, by about 100 requests each half second. The mean time in the system went from 121 ms to 671 ms. In six runs, the throughput was 375 to 426 requests a second, and the mean time was 470 to 671 ms.

That is the sign of a full resource: its queue grows, and the throughput stays flat. The thread count does not show it. The queue gauge names the database.

The real limit was below 500. On the test Mac, a `Thread.sleep(20)` took 20 to 30 ms, so the 10 permits served about 400 requests a second. At 450 requests a second, the queue was there in each of three runs, with 21 to 120 requests at its peak. So calculate the limit, and then measure it.

Use the gauges for the move too:

1. Run a load test on the old service, and write its throughput, its times and its error rate.
2. Move one copy of the service, and send it real traffic.
3. Compare its numbers and its queue gauges with the copies on the old pool.

Next action: run the box below, and guess what the queue gauge does at 450 requests a second."""

rows5 = [("After 0.5 s", 106, "106", "sky"), ("After 1.0 s", 209, "209", "sky"), ("After 1.5 s", 311, "311", "sky"),
         ("After 2.0 s", 420, "420", "sky")]
aria5 = ("Bars: the requests that waited for a database permit in MeasureDemo at 600 requests a second. After 0.5 seconds: 106. "
         "After 1 second: 209. After 1.5 seconds: 311. After 2 seconds: 420.")
FIG5 = figure("At 600 requests a second, the line at the semaphore grew to 420 requests in 2 seconds",
              "Requests that waited for one of the 10 database permits in `MeasureDemo`. The 10 permits serve 500 requests a second at most.",
              bars(rows5, 420, aria5, accent=3), bars(rows5, 420, aria5, accent=3, wide=False),
              "One run on the test Mac. In six runs, the queue after 2 seconds was 290 to 429 requests, and the throughput was 375 to 426 requests a second.")

# ------------------------------------------------------------------ the record
L = {
 "id": "vt-06",
 "format": 2,
 "title": "Moving a blocking service to virtual threads",
 "minutes": 70,
 "goal": "By the end, you can move a blocking service from a fixed pool to one virtual thread for each request. You can keep the resources behind it safe. You can do the five changes of the move in order, and use Little's law to check the result.",
 "before": [
  {"id": "vt-03", "idea": "One shared `Semaphore` limits the calls to a resource, and `tryAcquire` with a timeout refuses work."},
  {"id": "vt-01", "idea": "Little's law: requests in flight = arrival rate × time for one request."},
  {"id": "vt-04", "idea": "On JDK 21, a wait in `synchronized` pins the carrier, and a `ThreadLocal` cache builds one object for each virtual thread."}
 ],
 "warmup": {
  "q": "A service runs each request on a fixed pool of 10 threads. A request holds a database connection for 5 ms. The connection pool has 10 connections, and it throws after a wait of 30 ms. You replace the thread pool with one virtual thread for each request. Then 300 requests arrive at the same time. How many fail?",
  "options": ["None: the connection pool still limits the database",
              "About 50",
              "About 250",
              "All 300"],
  "answer": 2,
  "why": "On the test Mac, 238 to 250 of the 300 requests failed in nine runs. All 300 requests asked for a connection in the same millisecond. The pool served about 50 of them in 30 ms, and threw `no connection after 30 ms` for the others. The old pool of 10 threads kept the callers of the database at 10, and no line of code said so."
 },
 "sections": [
  {"h": "The old pool has a second job: it keeps the database at 10 callers", "body": S0, "figure": FIG0,
   "try": {"title": "Make the swap, and count the failures", "minutes": 4,
    "steps": ["Read `MigrationDemo`. Guess the time and the failed requests of line A and of line B.",
              "Run the command of the box from the `labs` folder.",
              "Guess line B for a burst of 40 requests. Then run the command again with `-Pargs='40'`."],
    "code": jv("MigrationDemo"),
    "expect": "Line A takes about 3.4 s with no failure, and its rate calls peak at 10. On the test Mac, it took 3,414 to 3,437 ms. Line B takes about 150 ms, and most requests fail: 238 to 250 of 300 in nine runs. With 40 requests, line B took 134 to 136 ms and lost no request. Your numbers change with the load of your computer."}},
  {"h": "A Semaphore writes the limit back, around the database call only", "body": S1, "figure": FIG1,
   "try": {"title": "Change the number of permits", "minutes": 4,
    "steps": ["Read version C in `MigrationDemo`. The second argument of the program is the number of permits.",
              "Guess the time of line C with 3 permits. Then run the command with `-Pargs='300 3'`.",
              "Guess line C with 300 permits. Then run the command with `-Pargs='300 300'`."],
    "code": {"lang": "bash", "title": "MigrationDemo with 3 permits", "src": demo("MigrationDemo") + " -Pargs='300 3'\n"},
    "expect": "With 3 permits, no request fails, and line C takes about 760 ms. On the test Mac, it took 755 to 770 ms, and the rate calls peaked at 51. With 300 permits, the limit is gone: line C lost 249 or 250 requests, as line B did. The database part sets the time, and the number of permits is where you choose it."}},
  {"h": "Keep the connection pool small, and give each wait a deadline", "body": S2, "figure": FIG2,
   "refs": [{"title": "About Pool Sizing (the wiki of the HikariCP connection pool)", "url": HIKARI, "kind": "read"}],
   "try": {"title": "Choose a deadline", "minutes": 4,
    "steps": ["Read `DeadlineDemo`, and guess its two lines.",
              "Run the command of the box from the `labs` folder.",
              "Guess the number of quotes for a deadline of 1,000 ms. Then run the command with `-Pargs='300 1000'`."],
    "code": jv("DeadlineDemo"),
    "expect": "With `acquire()`, all 300 requests get a quote, and the slowest one takes about 1.7 s. With the deadline of 200 ms, about 40 requests get a quote. On the test Mac, the slowest quote took 331 to 386 ms, and the slowest \"busy\" answer took 217 to 230 ms. With 1,000 ms, 190 requests got a quote in each of three runs, and the slowest quote took 1,125 to 1,135 ms."}},
  {"h": "Five changes, in the order to do them", "body": S3, "figure": FIG3,
   "refs": [{"title": "JEP 491: Synchronize Virtual Threads without Pinning", "url": "https://openjdk.org/jeps/491", "kind": "read"}],
   "try": {"title": "Search a codebase for the candidates", "minutes": 4,
    "steps": ["From the `labs` folder, run the three searches of the box.",
              "For each line that a search prints, name the change of the list.",
              "Run the same searches on a program of your work, with its path."],
    "code": {"lang": "bash", "title": "three searches", "src": "# change 2: pools that run blocking work\ngrep -rnE \"newFixedThreadPool|newCachedThreadPool|new ThreadPoolExecutor\" --include='*.java' --include='*.kt' vthreads/src/main\n# change 4: ThreadLocal caches and request data\ngrep -rnE \"ThreadLocal\" --include='*.java' --include='*.kt' vthreads/src/main\n# change 1: synchronized around a slow call (JDK 21 to 23)\ngrep -rnE \"synchronized\" --include='*.java' --include='*.kt' vthreads/src/main\n"},
    "expect": "On the test Mac, the first search printed the `newFixedThreadPool(10)` of `QuoteService.kt` and one comment. The second search printed the `ThreadLocal<SimpleDateFormat>` of `ReceiptStamp.java` and one comment. The third search printed two `synchronized` methods of `FxRateCache.java` and one comment. If you did the labs of this track, you see fewer lines."}},
  {"h": "Little's law gives the number of requests in flight", "body": S4, "figure": FIG4,
   "try": {"title": "Predict a gauge", "minutes": 4,
    "steps": ["Read `MeasureDemo`. Its arguments are the requests in one second and the seconds of the run.",
              "Calculate the requests in flight for 200 requests a second. Each request takes about 120 ms.",
              "Run the command of the box from the `labs` folder, and compare."],
    "code": {"lang": "bash", "title": "MeasureDemo at 200 requests a second", "src": demo("MeasureDemo") + " -Pargs='200 2'\n"},
    "expect": "Little's law gives 200 × 0.12 s = 24. On the test Mac, the gauge showed 22 to 25, and no request waited for a permit. The summary gave `throughput x time = 22.8` and an average of 22.8 or 22.9 in three runs."}},
  {"h": "A queue that grows while the throughput stays flat names the full resource", "body": S5, "figure": FIG5,
   "try": {"title": "Fill the database", "minutes": 5,
    "steps": ["Calculate the limit of 10 permits that each request holds for 20 ms.",
              "Run the command of the box from the `labs` folder, and read the queue gauge line by line.",
              "Guess the queue gauge at 450 requests a second. Then run the command with `-Pargs='450 2'`."],
    "code": dict(jv("MeasureDemo"), run=demo("MeasureDemo") + " -Pargs='600 2'",
                 alt=dict(kt("MeasureDemo"), run=demo("MeasureDemoKt") + " -Pargs='600 2'")),
    "expect": "The limit is 10 / 0.02 s = 500 requests a second. At 600, the queue gauge grows on each line while requests arrive. On the test Mac, it reached 290 to 429 after 2 seconds, and the throughput was 375 to 426 requests a second. At 450, the queue was there too, with a peak of 21 to 120. The sleeps of the demo took longer than 20 ms, so the real limit was about 400."}}
 ],
 "analogy": "A small restaurant has 10 waiters, and its kitchen has 10 burners. Each waiter stays with one table until its meal is done, so only 10 orders reach the burners at the same time. Then the owner changes to order slips, one for each table, and 300 slips reach the kitchen in one rush. The waiters are the threads of the pool, the burners are the connections, and the slips are the virtual threads. The fix is 10 tokens next to the burners: a slip waits on the board until a token is free. The picture breaks at the cost: a waiter costs wages, so nobody hires 300 by accident, and a virtual thread costs almost nothing.",
 "in_your_world": f"In a web framework, the swap is a setting. Spring Boot has the property `spring.threads.virtual.enabled`, and its [list of properties](https://docs.spring.io/spring-boot/appendix/application-properties/index.html) gives the default `false`. With `true` on Java 21 or later, the [task executor of Spring Boot](https://docs.spring.io/spring-boot/reference/features/task-execution-and-scheduling.html) uses virtual threads. Quarkus has the annotation `@RunOnVirtualThread`: the [Quarkus guide]({QUARKUS}) says that it runs the annotated method on a new virtual thread. Those pages name no limit for your database, so the semaphore stays your work. Before you change the setting, search your configuration for a thread pool with the same size as a connection pool.",
 "mistake": "The usual mistake is to think that the new executor is the whole move. The tests pass, because a test sends 10 or 40 requests, and the plain swap lost no request at that load. The mistake shows at the first rush, as connection timeouts: 250 of 300 requests failed in `MigrationDemo`. Before you remove a pool, write down each resource that its size protected, and give each one a semaphore.",
 "compare": {
  "title": "The moved QuoteService in Java and in Kotlin",
  "java": {"title": "QuoteService.java",
           "src": "public final class QuoteService implements AutoCloseable {\n    private final CustomerDb db;\n    private final FxApi fx;\n    // 1. one new virtual thread for each request: no size\n    private final ExecutorService requests = Executors.newVirtualThreadPerTaskExecutor();\n    // 2. the limit that the old pool gave with no line of code\n    private final Semaphore dbPermits;\n\n    public QuoteService(CustomerDb db, FxApi fx) {\n        this.db = db;\n        this.fx = fx;\n        this.dbPermits = new Semaphore(db.poolSize(), true);   // one permit for each connection\n    }\n\n    public Quote quote(QuoteRequest r) throws Exception {\n        String tier;\n        dbPermits.acquire();                                    // before the try\n        try {\n            tier = db.tier(r.customerId());                     // only the database call holds a permit\n        } finally {\n            dbPermits.release();\n        }\n        BigDecimal rate = fx.rate(r.pair());                    // no limit on the rate calls\n        return new Quote(r.customerId(), r.pair(), rate, fee(tier, r.amount()));\n    }\n\n    // 3. a gauge\n    public int dbWaiting() {\n        return dbPermits.getQueueLength();\n    }\n\n    @Override\n    public void close() {\n        requests.close();                                       // 4. waits for the requests in flight\n    }\n}"},
  "kotlin": {"title": "QuoteService.kt (the lab solution)",
             "src": "class QuoteService(private val db: CustomerDb, private val fx: FxApi) : AutoCloseable {\n    // 1. one new virtual thread for each request: no size\n    private val requests = Executors.newVirtualThreadPerTaskExecutor()\n    // 2. the limit that the old pool gave with no line of code\n    private val dbPermits = Semaphore(db.poolSize, true)       // one permit for each connection\n\n    fun quote(r: QuoteRequest): Quote {\n        val tier = withDbPermit { db.tier(r.customerId) }      // only the database call holds a permit\n        val rate = fx.rate(r.pair)                             // no limit on the rate calls\n        return Quote(r.customerId, r.pair, rate, fee(tier, r.amount))\n    }\n\n    // 3. a gauge\n    fun dbWaiting(): Int = dbPermits.queueLength\n\n    override fun close() = requests.close()                    // 4. waits for the requests in flight\n\n    private inline fun <T> withDbPermit(block: () -> T): T {\n        dbPermits.acquire()                                    // before the try\n        try {\n            return block()\n        } finally {\n            dbPermits.release()\n        }\n    }\n}"},
  "note": "The move is the same in the two languages: the executor changes, and the limit becomes a semaphore around one call. In Kotlin, a small `inline` function with a lambda holds the `acquire`, the `try` and the `release`. In Java, the `try` and the `finally` are in the method.\n\nKotlin has two traps. The library kotlinx.coroutines has its own `Semaphore` with a function [`withPermit`](https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-core/kotlinx.coroutines.sync/with-permit.html). That one suspends a coroutine, and it is not the `java.util.concurrent.Semaphore` that threads need. Also, Kotlin has no checked exceptions, so the compiler does not tell you that `acquire()` can throw `InterruptedException`.\n\nIn a test on the test Mac, an `acquire()` inside the `try` was interrupted, and the `finally` released a permit that the thread never got. The semaphore of 1 permit then had 2."
 },
 "worked": {
  "title": "Calculate each limit with Little's law before the swap",
  "steps": [
   {"say": "In this example, a checkout service runs as 4 copies, and each copy gets 200 checkouts a second at the peak hour. A checkout takes 200 ms. It needs 40 ms for the stock service, 120 ms for the bank, 35 ms on a database connection and 5 ms of calculation. The bank allows 150 calls in flight for all copies together. Each copy has a fixed pool of 30 threads and 10 connections. Is the thread pool the limit today?",
    "code": "time in the service     40 + 120 + 35 + 5 ms   = 200 ms\nthreads necessary       200/s x 0.2 s          = 40\nlimit of the pool       30 threads / 0.2 s     = 150 checkouts/s\n=> at the peak hour, checkouts wait for a thread", "lang": "text"},
   {"say": "Yes. The pool serves 150 checkouts a second, and 200 arrive. Virtual threads remove that limit. So calculate each resource with the same law, because the pool does not protect it after the move.",
    "code": "database connections   200/s x 0.035 s = 7     pool of 10: sufficient\nbank calls in flight   200/s x 0.120 s = 24    limit 150 / 4 copies = 37 for each copy\nstock calls in flight  200/s x 0.040 s = 8     no known limit: ask the stock team", "lang": "text"},
   {"say": "Write the limits in code: one shared semaphore for each resource, with the number for one copy. Each call to the resource holds a permit, and no other code does.",
    "code": "final class Limits {\n    // 1. the bank: 150 calls in flight for the shop, and 4 copies share them\n    final Semaphore bank = new Semaphore(150 / 4, true);\n    // 2. the database: one permit for each connection of the pool\n    final Semaphore db = new Semaphore(10, true);\n    // 3. the stock service: no limit until its team gives a number\n}", "lang": "java",
    "alt_lang": "kotlin", "alt_code": "class Limits {\n    // 1. the bank: 150 calls in flight for the shop, and 4 copies share them\n    val bank = Semaphore(150 / 4, true)\n    // 2. the database: one permit for each connection of the pool\n    val db = Semaphore(10, true)\n    // 3. the stock service: no limit until its team gives a number\n}"},
   {"say": "Find the rate where each limit fills: divide the permits by the time that one checkout holds a permit. The database fills first, at about 285 checkouts a second. So the first alert is the queue length of the database semaphore. One copy can now serve about 285 checkouts a second, and not 150.",
    "code": "bank       37 permits / 0.120 s = 308 checkouts/s for each copy\ndatabase   10 permits / 0.035 s = 285 checkouts/s for each copy\nif one copy stops: 800/s / 3 copies = 267/s for each copy, below the two limits", "lang": "text"}
  ]
 },
 "lab": {
  "title": "Move the quote service",
  "minutes": 15,
  "files": [f"{lab}/main/{K}/QuoteService.kt", f"{lab}/main/{K}/QuoteModel.kt"],
  "run": "./gradlew :vthreads:test --tests 'workbench.vthreads.l06.*'",
  "steps": [
   "Run the tests. This lab is in Kotlin. On the test Mac, four of five tests failed, and the burst test passed.",
   "TODO 1: replace `Executors.newFixedThreadPool(10)` with `Executors.newVirtualThreadPerTaskExecutor()`. Run the tests again. On the test Mac, all five failed.",
   "TODO 2: add `private val dbPermits = Semaphore(db.poolSize, true)`. Hold a permit around the `db.tier(...)` call only.",
   "TODO 3 and 4: `dbWaiting()` returns `dbPermits.queueLength`, and `close()` calls `close()` on the new executor.",
   "Run the tests three times, and write the result of each run."
  ],
  "hints": [
   "After TODO 1, four tests fail with `connection pool: no connection after 30 ms`. That is the limit that you removed.",
   "Call `acquire()` before the `try`, and `release()` in the `finally`. Keep the rate call outside: with the permit around the whole request, the test of the rate calls failed with a peak of 10.",
   "Take the permits from `db.poolSize`. With `Semaphore(10, true)`, two tests failed on the test Mac: the test with a pool of 3 connections, and the gauge test."
  ],
  "done_when": "All five tests in `QuoteServiceTest` pass in three runs in sequence."
 },
 "drill": {
  "title": "Write a client with a limit from memory",
  "minutes": 4,
  "prompt": "Close the lab. Write an `OrderStore` with a method `save(order)` that many virtual threads call. Only `connections` threads can be inside `db.insert(order)` at the same time. A caller that gets no permit in 200 ms gets a `ShopBusyException`, which is your own exception class. Then name the one number that you put on a chart.",
  "answer": {"lang": "java", "src": "final class OrderStore {\n    private final OrderDb db;\n    private final Semaphore permits;                       // one for each connection, shared by all callers\n\n    OrderStore(OrderDb db, int connections) {\n        this.db = db;\n        this.permits = new Semaphore(connections, true);\n    }\n\n    void save(Order order) throws InterruptedException {\n        if (!permits.tryAcquire(200, TimeUnit.MILLISECONDS)) {   // waits 200 ms at most\n            throw new ShopBusyException(\"no database permit in 200 ms\");\n        }\n        try {\n            db.insert(order);                              // only this call holds a permit\n        } finally {\n            permits.release();\n        }\n    }\n\n    int waiting() {                                        // the number: callers in the queue\n        return permits.getQueueLength();\n    }\n}",
             "alt": {"lang": "kotlin", "src": "class OrderStore(private val db: OrderDb, connections: Int) {\n    private val permits = Semaphore(connections, true)     // one for each connection, shared by all callers\n\n    fun save(order: Order) {\n        if (!permits.tryAcquire(200, TimeUnit.MILLISECONDS)) {   // waits 200 ms at most\n            throw ShopBusyException(\"no database permit in 200 ms\")\n        }\n        try {\n            db.insert(order)                               // only this call holds a permit\n        } finally {\n            permits.release()\n        }\n    }\n\n    fun waiting(): Int = permits.queueLength               // the number: callers in the queue\n}"}}
 },
 "recap": [
  "A fixed thread pool limits each resource that its threads call. The swap to virtual threads removes that limit together with the pool.",
  "Write each limit back as one shared `Semaphore`, with permits from the resource, around the calls to that resource only.",
  "Keep the connection pool small, let requests wait in front of it, and give the wait a deadline with `tryAcquire`.",
  "The five changes: JDK 24 or later, one virtual thread for each task, a semaphore for each resource, no `ThreadLocal` cache, calculations on a pool.",
  "Little's law gives the requests in flight: throughput × time in the system. Count requests, and not threads.",
  "Permits divided by the hold time give the limit of a resource. A queue that grows while the throughput stays flat names the full resource."
 ],
 "quiz": [
  {"q": "After the swap to virtual threads, the slowest requests take two times as long at the peak hour, and the throughput stays flat. Which number tells you that the database is the limit?",
   "options": ["The number of live virtual threads",
               "The queue length of the database semaphore, if it grows at the peak hour",
               "The CPU use of the carrier threads",
               "The number of worker threads in the `ForkJoinPool` of the scheduler"],
   "answer": 1,
   "why": "A full resource shows as a queue that grows while the throughput stays flat. In `MeasureDemo` at 600 requests a second, the queue of the semaphore grew to 420 in 2 seconds. The throughput stayed at 375 to 426. The count of virtual threads grows with each slow call, and it does not say where the time goes."},
  {"q": "One copy of a service gets 300 requests a second. Each request holds a database connection for 25 ms. About how many connections are in use?",
   "options": ["About 8", "About 25", "About 75", "About 300"],
   "answer": 0,
   "why": "Little's law: connections in use = arrival rate × hold time = 300/s × 0.025 s = 7.5. A pool of 10 connections fills at 10 / 0.025 s = 400 requests a second. The demo of this lesson showed the same law: 400/s × 0.12 s gave 48 requests in flight."},
  {"q": "A `Semaphore(10, true)` is in front of a database with 10 connections and a borrow timeout of 30 ms. To make the service faster, a person in your team changes it to 300 permits. What occurs in a burst of 300 requests?",
   "options": ["The burst is faster, because 300 requests use the database at the same time",
               "Nothing changes, because the number of permits is only a hint",
               "Most requests fail in the connection pool again",
               "The constructor throws, because 300 is more than the 10 connections"],
   "answer": 2,
   "why": "The number of permits is the limit. With 300 permits, all 300 callers reach the pool of 10 connections. In `MigrationDemo` with 300 permits, 249 or 250 of 300 requests failed on the test Mac, as with no semaphore. The JVM does not know what a permit is for, so it accepts each number."},
  {"q": "After the plain swap to virtual threads, a test sends 40 requests at the same time to the service of `MigrationDemo`, and all pass. What does the test prove?",
   "options": ["The swap is safe for each load",
               "The connection pool is too large",
               "Virtual threads need no limit for a database",
               "Only that a burst of 40 is below the limit"],
   "answer": 3,
   "why": "On the test Mac, a burst of 40 requests lost 0 requests and a burst of 60 lost 10. A burst of 300 lost 238 to 250. The pool of 10 connections serves about 50 requests in its timeout of 30 ms. A test with a low load does not find a limit that is not there."},
  {"q": "A service runs on JDK 21. Its database driver holds a `synchronized` lock while it reads from the network. You move the requests to virtual threads. What is the risk, and what is the fix?",
   "options": ["Pinning: a slow query holds its carrier thread. Move to JDK 24 or later, or to a driver version with no such lock",
               "Data races, because a virtual thread ignores `synchronized`. Put your own lock around each call",
               "A `ThreadLocal` leak in the driver. Call `remove()` after each query",
               "No risk, because a driver never waits while it holds a lock"],
   "answer": 0,
   "from": "vt-04",
   "why": "On JDK 21, a wait inside `synchronized` pins the carrier. In a test on the test Mac with JDK 21, three such sleeps stopped the other virtual threads for 327 to 338 ms. With JDK 25, the time was 57 to 60 ms. JEP 491 made the change in JDK 24. `synchronized` still lets only one thread in, so no new data race is there."}
 ],
 "flashcards": [
  {"front": "Which limit does a fixed thread pool give with no line of code?", "back": "Only N requests reach each resource at the same time. The swap to virtual threads removes it."},
  {"front": "Where does the semaphore go after the swap to virtual threads?", "back": "Around the one call that needs the limit. It is one shared object, with permits from that resource."},
  {"front": "Why not make the connection pool as large as the number of virtual threads?", "back": "The database sets the number of connections that help, and each copy of the service has its own pool. Let requests wait in front of the pool."},
  {"front": "Why give the wait at a semaphore a deadline?", "back": "A waiting virtual thread is cheap, so nothing stops the line. `tryAcquire` with a timeout gives a fast \"busy\" answer."},
  {"front": "10 permits, each held for 20 ms. How many requests a second do they serve at most?", "back": "500 (10 / 0.02 s). Above that rate, the queue of the semaphore grows and the throughput stays flat."},
  {"front": "Little's law, in one line?", "back": "Requests in flight = throughput × time in the system."},
  {"front": "Which gauge shows a full resource after the move?", "back": "The queue length of its semaphore: it grows while the throughput stays flat."}
 ],
 "terms": [
  {"term": "Connection pool", "plain": "A fixed set of open database connections that callers borrow and give back. A caller waits, or gets a timeout, when all are in use."},
  {"term": "Hidden limit", "plain": "A limit that no line of code states, such as the size of a thread pool that protects a database."},
  {"term": "Fair semaphore", "plain": "A semaphore that gives its permits in the order of arrival: `new Semaphore(n, true)`."},
  {"term": "Deadline", "plain": "The time after which a request stops its wait and gives an answer."},
  {"term": "Load shedding", "plain": "To refuse work fast with a \"busy\" answer when a limit is full."},
  {"term": "Throughput", "plain": "The number of requests that finish in one second."},
  {"term": "Gauge", "plain": "A number that goes up and down with the present state, such as the length of a queue."}
 ],
 "explain_back": {
  "prompt": "A manager asks why the team cannot set the switch for virtual threads now. Explain what the switch changes, what breaks, and how you make the move and measure it.",
  "answer": "The switch gives each request its own virtual thread, so a call that waits does not hold one of a small number of pool threads. That is the gain, and it is also the risk. The old pool also limited the requests that reached the database, and no line of code said so. In the demo of this lesson, the plain swap lost 250 of 300 requests in one burst, and a semaphore of 10 permits lost none. So the move has five changes: JDK 24 or later, the new executor, one semaphore with a deadline for each resource, no `ThreadLocal` cache, and calculations on a pool. I measure the old service first, move one copy, and compare. I read the queue length of each semaphore, and I use Little's law to calculate the rate where each resource fills."
 },
 "deeper": {
  "minutes": 8,
  "body": "The semaphore of the lab is in the middle of the request. A service with many resources can decide at its door. It has one semaphore for requests in progress, with a number from Little's law and a short `tryAcquire`. Then the service does not call the bank for a request that later gets no database permit.\n\nKeep the timeout of the connection pool also after the move. The deadline at the semaphore refuses a request before it does work. The timeout of the pool is the second line, for a bug in your own limits.\n\nThe [API documentation of `Semaphore`](https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/concurrent/Semaphore.html) describes the two modes. A fair semaphore gives permits in the order of arrival. A semaphore that is not fair lets a new thread take a permit before the threads that wait.\n\nNot each service gains from the move. In a test on the test Mac, 64 calculations took 68 ms on a pool of 12 platform threads and 70 ms on virtual threads. The gain is largest for a service that waits on the network and that has too few pool threads today. Little's law tells you which one you have: compare rate × time with the size of the pool.\n\nThis lesson ran no web framework, no real database and no real connection pool. The pool of the demos is a `Semaphore` with a timeout of 30 ms, and each call is a `Thread.sleep`."
 },
 "sources": [
  {"title": "JEP 444: Virtual Threads", "url": "https://openjdk.org/jeps/444"},
  {"title": "JEP 491: Synchronize Virtual Threads without Pinning", "url": "https://openjdk.org/jeps/491"},
  {"title": "Semaphore (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/concurrent/Semaphore.html"},
  {"title": "About Pool Sizing (HikariCP wiki)", "url": HIKARI},
  {"title": "Virtual thread support reference (Quarkus guide)", "url": QUARKUS}
 ]
}
out = ROOT / "content/lessons/vt-06.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
