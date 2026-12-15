"""Lesson vt-03, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/vt03.py

Each number in this lesson comes from a run on the test Mac (Apple M2 Max, 12 cores, macOS 27.0.1,
OpenJDK 25.0.5). The runs are listed in brief/retrofit/vt-03.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, figure

lab = "labs/vthreads/src"
P = "java/workbench/vthreads/l03"
K = "kotlin/workbench/vthreads/l03"
read = lambda p: (ROOT / p).read_text()
demo = lambda name: f"./gradlew :vthreads:demo -Pmain=workbench.vthreads.l03.{name}"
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
def sh(title, name, args):
    return {"lang": "bash", "title": title, "src": f"{demo(name)} -Pargs='{args}'\n"}

# ------------------------------------------------------------------ part 1
WAYS = pair("""// 1. one thread, started now, with no name
Thread a = Thread.startVirtualThread(() -> checkout(basket));

// 2. a builder, for a name that shows in a thread dump
Thread b = Thread.ofVirtual().name("checkout-", 0).start(() -> checkout(basket));   // checkout-0

// 3. made now, started later
Thread c = Thread.ofVirtual().unstarted(() -> checkout(basket));
c.start();

// 4. a ThreadFactory, for a library that asks for one
ThreadFactory receipts = Thread.ofVirtual().name("receipt-", 0).factory();
ExecutorService named = Executors.newThreadPerTaskExecutor(receipts);

// 5. for most code: one new virtual thread for each task
ExecutorService perTask = Executors.newVirtualThreadPerTaskExecutor();""",
"""// 1. one thread, started now, with no name
val a = Thread.startVirtualThread { checkout(basket) }

// 2. a builder, for a name that shows in a thread dump
val b = Thread.ofVirtual().name("checkout-", 0).start { checkout(basket) }   // checkout-0

// 3. made now, started later
val c = Thread.ofVirtual().unstarted { checkout(basket) }
c.start()

// 4. a ThreadFactory, for a library that asks for one
val receipts = Thread.ofVirtual().name("receipt-", 0).factory()
val named = Executors.newThreadPerTaskExecutor(receipts)

// 5. for most code: one new virtual thread for each task
val perTask = Executors.newVirtualThreadPerTaskExecutor()""")

S0 = f"""Use `Executors.newVirtualThreadPerTaskExecutor()` for most code. It starts one new virtual thread for each task, and it returns a `Future` for each result.

JDK 21 has no `new VirtualThread()`. You start a virtual thread with a `Thread.Builder` or with an executor. These are the five ways:

{WAYS}

Which one do you use?

- Ways 1 to 3 start one thread. Use way 2 for a thread that lives long: its name shows in a thread dump.
- Way 4 gives a `ThreadFactory`, an object that makes threads on request. Some libraries ask for one.
- Way 5 is for tasks. Each `submit` starts a new thread and returns a `Future`, a handle for the result of the task.

The call `name("checkout-", 0)` gives numbers to the threads: the first is `checkout-0`, and the next is `checkout-1`. The [API documentation](https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/lang/Thread.Builder.html) says that a builder is not thread safe, and that its factory is. So set up the builder in one place, and share the factory.

`BuildersDemo` starts one thread of each type, and each thread prints its own data. On the test Mac, it printed:

```text
Thread.startVirtualThread          name=''           virtual=true  daemon=true
Thread.ofVirtual().name().start    name='checkout-7' virtual=true  daemon=true
Thread.ofVirtual().unstarted       name=''           virtual=true  daemon=true
newThreadPerTaskExecutor(factory)  name='receipt-1'  virtual=true  daemon=true
newThreadPerTaskExecutor(factory)  name='receipt-0'  virtual=true  daemon=true
newVirtualThreadPerTaskExecutor    name=''           virtual=true  daemon=true
future result: saved
```

A virtual thread has no name unless the builder gives one. Each line says `daemon=true`: the JVM does not wait for a virtual thread when `main` ends. The two `receipt` lines can come in either order.

All five ways give a normal `Thread` object, so `join`, `interrupt` and `isAlive` work as usual.

Next action: run the box below, and guess which lines show a name."""

NEEDS = (("One thread with a name", "Thread.ofVirtual().name(..).start(..)", "ofVirtual().name(..).start(..)"),
         ("A ThreadFactory for a library", "Thread.ofVirtual().factory()", "ofVirtual().factory()"),
         ("One thread for each task", "newVirtualThreadPerTaskExecutor()", "newVirtualThreadPerTaskExecutor()"))
def ways(wide):
    label = ("Three needs and the call for each. For one thread with a name, use Thread.ofVirtual, name and start. "
             "For a library that wants a ThreadFactory, use Thread.ofVirtual and factory. For one thread for each task, "
             "use Executors.newVirtualThreadPerTaskExecutor: this is the call for most code.")
    if wide:
        s = Svg(700, 186, label)
        s.text(155, 18, "What you need", "cap mute").text(510, 18, "The call", "cap mute")
        for i, (need, call, _) in enumerate(NEEDS):
            y = 30 + i * 52
            s.card(20, y, 270, 40, need, "sky")
            s.card(340, y, 340, 40, call, "acc" if i == 2 else "stone", cls="code")
            s.line(294, y + 20, 335, y + 20, "ln", head=True)
        return s.svg()
    s = Svg(340, 322, label)
    for i, (need, _, call) in enumerate(NEEDS):
        y = 8 + i * 110                      # 18 units between a pair, 28 between two pairs
        s.card(10, y, 320, 32, need, "sky")
        s.line(170, y + 32, 170, y + 46, "ln", head=True)
        s.card(10, y + 50, 320, 32, call, "acc" if i == 2 else "stone", cls="code")
    return s.svg()

FIG0 = figure("For tasks, use the executor that starts one virtual thread for each task",
              "Three needs, and the call for each one. The last row is the call for most code.",
              ways(True), ways(False),
              "The calls are from the `Thread` and `Executors` API of JDK 21. `BuildersDemo` runs each of them.")

# ------------------------------------------------------------------ part 2
SAVEALL = pair("""List<Receipt> saveAll(List<Order> orders) throws InterruptedException, ExecutionException {
    try (ExecutorService perTask = Executors.newVirtualThreadPerTaskExecutor()) {
        // 1. fork: start every save before waiting for any
        List<Future<Receipt>> futures = new ArrayList<>();
        for (Order order : orders) futures.add(perTask.submit(() -> database.save(order)));
        // 2. join: collect the answers in input order
        List<Receipt> receipts = new ArrayList<>();
        for (Future<Receipt> f : futures) receipts.add(f.get());
        return receipts;
    }   // 3. close() waits for any task that still runs
}""",
"""fun saveAll(orders: List<Order>): List<Receipt> =
    Executors.newVirtualThreadPerTaskExecutor().use { perTask ->
        // 1. fork: start every save before waiting for any
        val futures = orders.map { order -> perTask.submit(Callable { database.save(order) }) }
        // 2. join: collect the answers in input order
        futures.map { it.get() }
    }   // 3. close() waits for any task that still runs""")

S1 = f"""Open the executor in a `try` block, submit all tasks, and then read the results. When the block ends, no task of that block still runs.

A fan-out starts many calls at the same time, and then collects all results. This fan-out saves each order on its own virtual thread:

{SAVEALL}

The comments number three steps:

1. Fork. The code submits each order first, so all saves start before the code waits for one.
2. Join. The code calls `get()` on each `Future` in the order of the submits. The receipts then have the order of the orders.
3. Close. `ExecutorService` is `AutoCloseable` since JDK 19, and [`close()`](https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/concurrent/ExecutorService.html) waits until all tasks end.

What occurs when one save fails? `get()` throws an `ExecutionException`, and its cause is the real exception. The other tasks continue, and `close()` waits for them. In a test on the test Mac, `get()` threw after 3 ms. The block ended after 314 ms, when a second task of 300 ms ended.

This block has no limit. The [API documentation](https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/concurrent/Executors.html) of the executor says that the number of threads is unbounded. `NoLimitDemo` sends 5,000 orders through the block. Each save takes 10 ms in a fake database that counts the saves inside it. On the test Mac, one run printed:

```text
5,000 orders saved in 59 ms, first saved:order-0, last saved:order-4999
most saves inside the database at one time: 4,676 (the database accepts 20)
```

Three runs gave 3,848 to 4,676 saves at one time, and they took 59 to 73 ms. A real database accepts a fixed number of connections, for example 20. A connection is one open line to the database.

The executor did its work: one thread for each task, and no limit. The limit must be in a different place.

Next action: run the box below, and guess how many saves are in the database at one time."""

rows1 = [("No limit", 4676, "4,676", "sky"), ("The database accepts", 20, "20", "sky")]
aria1 = ("Bars: with no limit, 4,676 of 5,000 saves were inside the fake database at one time. The real database accepts 20.")
FIG1 = figure("With no limit, 4,676 of 5,000 saves were in the database at one time",
              "The most saves inside the fake database at one time, and the number of connections that the real database accepts.",
              bars(rows1, 5000, aria1, accent=0), bars(rows1, 5000, aria1, accent=0, wide=False),
              "One run of `NoLimitDemo` on the test Mac: 5,000 orders, 10 ms for each save. Three runs gave 3,848 to 4,676.")

# ------------------------------------------------------------------ part 3
NAIVE = pair("""// wrong for virtual threads: the pool limits the database, and all other work too
ExecutorService pool = Executors.newFixedThreadPool(20, Thread.ofVirtual().factory());
pool.execute(() -> {
    Stock stock = warehouse.check(order);    // 60 ms, needs no limit, waits for a pool thread
    database.save(order, stock);             // 10 ms, the only call that needs the limit
});""",
"""// wrong for virtual threads: the pool limits the database, and all other work too
val pool = Executors.newFixedThreadPool(20, Thread.ofVirtual().factory())
pool.execute {
    val stock = warehouse.check(order)       // 60 ms, needs no limit, waits for a pool thread
    database.save(order, stock)              // 10 ms, the only call that needs the limit
}""")

S2 = f"""Do not use a pool of virtual threads as a limit. A pool limits each line of the task, and only one call needs the limit.

A pool of platform threads has two purposes. It uses each thread again, because a platform thread is expensive to start. Its fixed size also limits the work that runs at one time. A virtual thread is cheap to start, so the first purpose is gone. The second purpose is the trap:

{NAIVE}

This code compiles and runs. Each order asks the stock service for 60 ms, and that call needs no limit. Then it saves the order for 10 ms, and the database accepts 20 saves at one time.

Calculate the cost first. Each task holds a pool thread for 70 ms. So 1,000 orders take 1,000 / 20 × 70 ms = 3.5 s. `PoolVsSemaphoreDemo` runs 1,000 such orders. On the test Mac, its first line was:

```text
pool of 20 virtual threads:        4,038 ms
```

Three runs took 4,038 to 4,079 ms. Why more than 3.5 s? On the test Mac, `Thread.sleep(60)` took about 68 ms, and `Thread.sleep(10)` took about 13 ms. So one task took about 81 ms, and 50 rounds of 81 ms are 4.05 s.

The database never got more than 20 saves, and nothing failed. But the 1,000 stock checks waited in the queue of the pool for no reason. With no pool, 1,000 virtual threads did the two sleeps in 82 to 91 ms in a test.

[JEP 444](https://openjdk.org/jeps/444) gives the rule: never pool virtual threads, and start a new one for each task. To limit concurrency, it names the semaphore.

A pool is still the correct tool for platform threads that calculate. `newFixedThreadPool(cores)` keeps that work at one thread for each core.

Next action: run the box below, and calculate the time of each line first."""

def hold(wide):
    label = ("One order on a pool thread. The stock check takes 60 milliseconds and needs no limit. The save takes 10 milliseconds "
             "and needs the limit. The order holds one of the 20 pool threads for all 70 milliseconds.")
    if wide:
        s = Svg(700, 144, label)
        s.card(50, 40, 510, 52, "Stock check: 60 ms", "stone", sub="needs no limit")
        s.card(564, 40, 86, 52, "Save", "acc", sub="10 ms")
        s.text(607, 28, "needs the limit", "cap mute")
        s.line(50, 102, 50, 114, "ln").line(650, 102, 650, 114, "ln").line(50, 108, 650, 108, "ln")
        s.text(350, 132, "the order holds one of the 20 pool threads for 70 ms", "cap mute")
        return s.svg()
    s = Svg(340, 140, label)
    s.card(10, 40, 262, 50, "Stock check: 60 ms", "stone", sub="needs no limit")
    s.card(276, 40, 54, 50, "Save", "acc", sub="10 ms")
    s.text(330, 28, "needs the limit", "cap sm mute", anchor="end")
    s.line(10, 100, 10, 112, "ln").line(330, 100, 330, 112, "ln").line(10, 106, 330, 106, "ln")
    s.text(170, 130, "one of 20 pool threads, held for 70 ms", "cap sm mute")
    return s.svg()

FIG2 = figure("Each order holds a pool thread for 70 ms, and only 10 ms need the limit",
              "The time of one order on a pool thread, to scale. The orange part is the save in the database.",
              hold(True), hold(False),
              "The times are the sleeps of `PoolVsSemaphoreDemo`. On the test Mac, the two sleeps took about 81 ms together, so 1,000 orders took 4,038 to 4,079 ms.")

# ------------------------------------------------------------------ part 4
STORE = pair("""final class OrderStore {
    private final Semaphore connections = new Semaphore(20);   // 1. one for the resource, shared by all callers
    private final Database database;

    OrderStore(Database database) { this.database = database; }

    Receipt save(Order order) throws InterruptedException {
        connections.acquire();                               // 2. acquire on the line before the try
        try {
            return database.save(order);                     // only the call that needs the limit
        } finally {
            connections.release();                           // 3. always give the permit back
        }
    }
}""",
"""class OrderStore(private val database: Database) {
    private val connections = Semaphore(20)                  // 1. one for the resource, shared by all callers

    fun save(order: Order): Receipt {
        connections.acquire()                                // 2. acquire on the line before the try
        try {
            return database.save(order)                      // only the call that needs the limit
        } finally {
            connections.release()                            // 3. always give the permit back
        }
    }
}""")

S3 = f"""Put the limit on the database: one `Semaphore` with 20 permits, and each order holds a permit only for the save.

A `Semaphore` holds a count of permits. `acquire()` takes one permit, and it waits if none is free. `release()` gives one back, and one waiting thread goes on.

Is the wait expensive? A virtual thread that waits in `acquire()` is unmounted: its frames wait on the heap, and it holds no carrier. In a test on the test Mac, 4,940 virtual threads waited at a `Semaphore(20)`. The JVM had 20 platform threads during the wait, the same number as before.

The pattern has three rules, with numbers in the code:

{STORE}

1. One semaphore for each resource, in a field that all callers share.
2. `acquire()` is on the line before the `try`.
3. `release()` is in the `finally`, so a save that throws gives its permit back.

The second line of `PoolVsSemaphoreDemo` runs the same 1,000 orders in this way. Each order has its own virtual thread, and a `Semaphore(20)` is around the save only. On the test Mac, one run printed:

```text
pool of 20 virtual threads:        4,038 ms
virtual thread per task + Semaphore(20):   731 ms
```

Three runs of the semaphore version took 720 to 747 ms. The database limit is the same, and the time is about one fifth.

The arithmetic agrees. All 1,000 stock checks overlap, so they take the time of one: about 68 ms. Then the saves go through the database in 50 rounds of about 13 ms. That gives 68 + 650 = 718 ms.

Next action: run the box below, and calculate the two times for a limit of 50."""

rows3 = [("Pool of 20 virtual threads", 4038, "4,038 ms", "peach"), ("Semaphore(20) around the save", 731, "731 ms", "peach")]
aria3 = ("Bars: 1,000 orders took 4,038 milliseconds with a pool of 20 virtual threads, and 731 milliseconds with one virtual "
         "thread for each order and a semaphore of 20 permits around the save.")
FIG3 = figure("With the same limit of 20, the semaphore version took 731 ms and the pool took 4,038 ms",
              "Time for 1,000 orders. Each order has a stock check of 60 ms and a save of 10 ms, and the database accepts 20 saves.",
              bars(rows3, 4038, aria3, accent=1), bars(rows3, 4038, aria3, accent=1, wide=False),
              "One run of `PoolVsSemaphoreDemo` on the test Mac. Three runs gave 4,038 to 4,079 ms for the pool and 720 to 747 ms for the semaphore. The times change with the load of the computer.")

# ------------------------------------------------------------------ part 5
WRONG = pair("""// mistake 1: a new semaphore for each call
Receipt save(Order order) throws InterruptedException {
    Semaphore limit = new Semaphore(20);   // each order has its own 20 permits
    limit.acquire();
    try { return database.save(order); } finally { limit.release(); }
}

// mistake 2: acquire() inside the try
try {
    limit.acquire();                       // an interrupt here gives no permit
    return database.save(order);
} finally {
    limit.release();                       // and this line adds a permit
}""",
"""// mistake 1: a new semaphore for each call
fun save(order: Order): Receipt {
    val limit = Semaphore(20)              // each order has its own 20 permits
    limit.acquire()
    try { return database.save(order) } finally { limit.release() }
}

// mistake 2: acquire() inside the try
try {
    limit.acquire()                        // an interrupt here gives no permit
    return database.save(order)
} finally {
    limit.release()                        // and this line adds a permit
}""")

S4 = f"""Keep one semaphore for all callers, and keep `acquire()` out of the `try`. Each of these two mistakes removes the limit, and no exception tells you:

{WRONG}

`LimitMistakesDemo` runs the correct code and the two mistakes. On the test Mac, it printed the same lines in three runs:

```text
one shared Semaphore(20):          most saves at one time: 20
new Semaphore(20) for each order:  most saves at one time: 1,000
acquire() inside the try:          permits after 5 interrupts: 25 (started with 20)
```

Mistake 1 breaks rule 1. Each order makes its own semaphore with 20 permits, and it takes one of them. No order waits, so all 1,000 saves were in the database at one time.

Mistake 2 breaks rule 2. A semaphore is only a count. The [API documentation](https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/concurrent/Semaphore.html) says that a thread can release a permit that it did not acquire. The semaphore does not record which thread took a permit.

Follow one thread of the demo through mistake 2:

1. All 20 permits are out, so the thread waits in `acquire()`.
2. A different thread interrupts it, for example because the request timed out.
3. `acquire()` throws `InterruptedException`. The thread got no permit.
4. The `finally` runs, and `release()` adds one permit to the count.

After 5 such interrupts, the semaphore had 25 permits. The limit of the database is now 25, and it grows with each timeout.

With `acquire()` before the `try`, step 4 does not occur: the exception leaves the method before the `try` starts.

Next action: run the box below, and guess the three numbers first."""

rows4 = [("One shared semaphore", 20, "20", "mint"), ("A new semaphore for each order", 1000, "1,000", "mint")]
aria4 = ("Bars: with one shared semaphore of 20 permits, at most 20 saves were in the database at one time. "
         "With a new semaphore of 20 permits for each order, 1,000 saves were in the database at one time.")
FIG4 = figure("A new Semaphore(20) for each order let all 1,000 saves into the database at one time",
              "The most saves inside the fake database at one time, for 1,000 orders.",
              bars(rows4, 1000, aria4, accent=1), bars(rows4, 1000, aria4, accent=1, wide=False),
              "`LimitMistakesDemo` on the test Mac, the same result in three runs. The two versions call `acquire()` and `release()` correctly; only the place of the semaphore is different.")

# ------------------------------------------------------------------ part 6
S5 = """Take the number of permits from the resource, for example the connection count of the database. Then calculate the throughput, and decide how long a request can wait.

The lesson "The thread-per-request wall" gave Little's law: requests inside = arrival rate × time inside. Turn it around for a semaphore:

```text
most calls in one second = permits / time of one call
```

With 20 permits and a call of 50 ms, the limit is 20 / 0.05 s = 400 calls in one second. So 1,000 orders need 2.5 s or more, with any number of threads. `FanOutKotlin`, in the compare block, does this. On the test Mac, three runs took 2,890 to 3,418 ms, because `Thread.sleep(50)` took about 57 ms.

What if orders arrive faster than 400 in one second? The queue at the semaphore grows, and each new order waits longer than the one before.

`tryAcquire(200, MILLISECONDS)` puts a limit on the wait. It returns `false` if no permit came in 200 ms, and the code can then answer "busy" at once. This is load shedding: the program refuses work early when the work is more than its capacity.

`ShedLoadDemo` sends 1,000 requests at one time through a `Semaphore(20)` around a call of 50 ms. Each request waits 200 ms at most. On the test Mac, one run printed:

```text
permits=20 call=50 ms max wait=200 ms: served 81, shed 919, in 348 ms
```

Three runs served 80 to 82 requests and refused 918 to 920, in 288 to 363 ms.

The arithmetic: the first 20 requests get a permit at once. In the 200 ms of the wait, each permit serves 3 more calls of about 57 ms. That gives 4 rounds of 20, which is 80 requests. With calls of exactly 50 ms, the result is 5 rounds, which is 100 requests.

Next action: run the box below, and calculate the served requests for each setting first."""

rows5 = [("Served", 81, "81", "lilac"), ("Refused in 200 ms", 919, "919", "lilac")]
aria5 = ("Bars: of 1,000 requests that arrived at one time, 81 were served and 919 were refused after a wait of 200 milliseconds.")
FIG5 = figure("With a wait of 200 ms at most, 81 of 1,000 requests were served and 919 got a fast refusal",
              "1,000 requests arrive at one time at a `Semaphore(20)` around a call of 50 ms. Each request waits 200 ms at most for a permit.",
              bars(rows5, 1000, aria5, accent=1), bars(rows5, 1000, aria5, accent=1, wide=False),
              "One run of `ShedLoadDemo` on the test Mac; all 1,000 requests had an answer after 348 ms. Three runs served 80 to 82 requests.")

# ------------------------------------------------------------------ the record
L = {
 "id": "vt-03",
 "format": 2,
 "title": "Using virtual threads: one per task, limits with semaphores",
 "minutes": 65,
 "goal": "By the end, you can start one virtual thread for each task and fan out thousands of blocking calls. You can limit a resource with one shared `Semaphore`, and you can say why a pool is the wrong limit.",
 "before": [
  {"id": "conc-10", "idea": "A `Semaphore` holds a count of permits: `acquire()` takes one or waits, and `release()` gives one back."},
  {"id": "exec-01", "idea": "An `ExecutorService` runs tasks, and `submit` returns a `Future` for the result of a task."},
  {"id": "vt-02", "idea": "A virtual thread that waits leaves its carrier, and its frames wait on the heap."}
 ],
 "warmup": {
  "q": "1,000 orders each do a stock check of 60 ms and a save of 10 ms. The database accepts 20 saves at one time. Version A runs the orders on a pool of 20 virtual threads. Version B gives each order its own virtual thread, with a `Semaphore(20)` around the save. How do the times compare?",
  "options": ["The times are the same, because the limit is 20 in each version",
              "A takes about 5 times as long as B",
              "B takes longer, because 1,000 threads cost more than 20 threads",
              "A takes about 50 times as long as B"],
  "answer": 1,
  "why": "On the test Mac, the pool took 4,038 to 4,079 ms, and the semaphore version took 720 to 747 ms. In the pool, each order holds one of 20 threads for the stock check too. With the semaphore, all 1,000 stock checks overlap, and only the saves wait."
 },
 "sections": [
  {"h": "Five ways to start a virtual thread, and the one for most code", "body": S0, "figure": FIG0,
   "try": {"title": "Start one thread of each type", "minutes": 3,
    "steps": ["Guess which lines show a name, and what `daemon` says in each line.",
              "Run the command of the box from the `labs` folder.",
              "In the Java file, add `.daemon(false)` before `.start(` in the line with `checkout-7`, and run again.",
              "Remove the change."],
    "code": jv("BuildersDemo"),
    "expect": "Only `checkout-7`, `receipt-0` and `receipt-1` have a name. Each line says `virtual=true` and `daemon=true`. With `.daemon(false)`, the compiler stops with `cannot find symbol`, `method daemon(boolean)`, `location: interface OfVirtual`. The builder of a virtual thread has no such method, because a virtual thread is always a daemon thread."}},
  {"h": "One order, one virtual thread: a fan-out in one try block", "body": S1, "figure": FIG1,
   "try": {"title": "Count the saves in the database", "minutes": 3,
    "steps": ["Guess how many of 5,000 saves are in the database at one time.",
              "Run the command of the box from the `labs` folder.",
              "Add `-Pargs='5000 100'` for saves of 100 ms, and run again."],
    "code": jv("NoLimitDemo"),
    "expect": "On the test Mac, 3,848 to 4,676 saves were in the database at one time, and the run took 59 to 73 ms. The number is below 5,000 because the first saves end before the last ones start. With saves of 100 ms, all 5,000 were inside at one time, in 141 to 153 ms. The first receipt is `saved:order-0` and the last is `saved:order-4999`."}},
  {"h": "A pool of 20 virtual threads limits the whole task", "body": S2, "figure": FIG2,
   "refs": [{"title": "JEP 444: Virtual Threads (do not pool virtual threads)", "url": "https://openjdk.org/jeps/444", "kind": "read"}],
   "try": {"title": "A pool and a semaphore with the same limit", "minutes": 4,
    "steps": ["Read `PoolVsSemaphoreDemo`: each order sleeps 60 ms and then 10 ms, and the limit is 20.",
              "Calculate the time of the pool: 1,000 / 20 × 70 ms.",
              "Run the command of the box from the `labs` folder, and compare the first line with your number."],
    "code": jv("PoolVsSemaphoreDemo"),
    "expect": "The calculation gives 3.5 s for the pool. On the test Mac, three runs took 4,038 to 4,079 ms, because the two sleeps took about 81 ms together. The second line, the semaphore version, took 720 to 747 ms. Your times can be different, and they change with the load of the computer."}},
  {"h": "One shared Semaphore in front of the database", "body": S3, "figure": FIG3,
   "try": {"title": "Change the limit to 50", "minutes": 4,
    "steps": ["Calculate the time of each version for a limit of 50.",
              "Run the command of the box from the `labs` folder.",
              "Say which version gained more time from the higher limit."],
    "code": sh("PoolVsSemaphoreDemo with a limit of 50", "PoolVsSemaphoreDemo", "50"),
    "expect": "The calculation gives 1,000 / 50 × 70 ms = 1.4 s for the pool, and 60 ms + 20 rounds of 10 ms = 260 ms for the semaphore. On the test Mac, three runs took 1,622 to 1,638 ms and 332 to 351 ms. The pool gained about 2.4 s, and it is still about 5 times slower."}},
  {"h": "Two mistakes remove the limit, and no error tells you", "body": S4, "figure": FIG4,
   "try": {"title": "Remove the limit in two ways", "minutes": 4,
    "steps": ["Read `LimitMistakesDemo`, and guess the number in each of its three lines.",
              "Run the command of the box from the `labs` folder.",
              "Add `-Pargs=50` for 50 interrupts, and predict the permits before you run it."],
    "code": jv("LimitMistakesDemo"),
    "expect": "The shared semaphore lets 20 saves in at one time, and the semaphore for each order lets all 1,000 in. After 5 interrupts, the third semaphore has 25 permits. With 50 interrupts, it has 70 permits. These numbers were the same in each run on the test Mac."}},
  {"h": "The number of permits sets the throughput, and tryAcquire refuses work", "body": S5, "figure": FIG5,
   "try": {"title": "Refuse work that cannot get a permit", "minutes": 4,
    "steps": ["Calculate how many of 1,000 requests get a permit in 200 ms.",
              "Run the command of the box from the `labs` folder.",
              "Run it with `-Pargs='20 50 2000'`, and then with `-Pargs='100 50 200'`."],
    "code": jv("ShedLoadDemo"),
    "expect": "On the test Mac, the default served 80 to 82 requests and refused the others in 288 to 363 ms. A wait of 2,000 ms served 700 to 721 requests. With 100 permits and a wait of 200 ms, 400 or 401 were served. The rule: served requests = permits × rounds, and a call of about 57 ms gives 4 rounds in 200 ms."}}
 ],
 "analogy": "A restaurant kitchen has a grill with room for 20 pans, so a hook next to the grill holds 20 metal tokens. An order takes a token before it goes on the grill, and it puts the token back after. An order that finds no token waits on the board, and no waiter waits with it. The salad bar needs no token: the hook is the semaphore, the tokens are the permits, and the grill is the database. The picture breaks at one point: a token is a thing in your hand, and a permit is only a count. A thread that took no permit can release one, and then the hook has 21 tokens.",
 "in_your_world": "Search your code for two lines. The first is `Thread.ofVirtual().factory()` in a call of `newFixedThreadPool`: that is a pool that does the work of a semaphore. The second is `new Semaphore(` in a method that runs for each request: that semaphore limits nothing. Then find the limits that you have: a connection pool with a maximum size is a limit of the same type as a semaphore. Write down the number of each one, and calculate permits / call time for it.",
 "mistake": "The usual mistake is to call `get()` in the same loop that submits the tasks. The loop then waits for each save before it starts the next one, so only one call is in flight. In a test on the test Mac, 200 saves of 10 ms took 2,688 to 2,803 ms in this way. With all submits first, they took 11 to 17 ms. Submit all tasks in one loop, and read the results in a second loop.",
 "compare": {
  "title": "A fan-out with a shared limit in Java and Kotlin",
  "java": {"title": "FanOut.java and Bulkhead.java (the lab solution, shortened)",
           "src": "public final class Bulkhead {\n    private final Semaphore permits;\n\n    public Bulkhead(int maxConcurrent) { permits = new Semaphore(maxConcurrent); }\n\n    public <T> T call(Callable<T> work) throws Exception {\n        permits.acquire();\n        try { return work.call(); }\n        finally { permits.release(); }\n    }\n}\n\nstatic final Bulkhead DATABASE = new Bulkhead(20);\n\nList<String> saveAll(List<String> ids) throws Exception {\n    try (ExecutorService perTask = Executors.newVirtualThreadPerTaskExecutor()) {\n        List<Future<String>> fs = new ArrayList<>();\n        for (String id : ids) fs.add(perTask.submit(() -> DATABASE.call(() -> saveOrder(id))));\n        List<String> out = new ArrayList<>();\n        for (Future<String> f : fs) out.add(f.get());\n        return out;\n    }\n}"},
  "kotlin": {"title": "FanOutKotlin.kt", "src": read(f"{lab}/demo/{K}/FanOutKotlin.kt")},
  "note": "The Kotlin version has the same design. `use {}` closes the executor at the end of the block, as the `try` block does in Java. An `inline` extension function gives `Semaphore` a `withPermit` block, so the `try` and the `finally` are in one place. `Callable { ... }` selects the `submit` that returns a value.\n\nRun the Kotlin file with `./gradlew :vthreads:demo -Pmain=workbench.vthreads.l03.FanOutKotlinKt`. On the test Mac, 1,000 orders through 20 permits took 2,890 to 3,418 ms in three runs.\n\nOne name can confuse: kotlinx.coroutines has its own [`Semaphore`](https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-core/kotlinx.coroutines.sync/-semaphore/) for coroutines, with a `suspend` function `acquire()`. On virtual threads, use the `Semaphore` of the JDK, as this lesson does."
 },
 "worked": {
  "title": "Send the orders of one night to the delivery company, 20 at a time",
  "steps": [
   {"say": "A shop sends 3,000 orders to a delivery company each night. The web service of the company allows 20 calls at one time for each shop, and one call takes about 150 ms. These numbers are an example. Start with the limit: a field on the client that all callers share.",
    "code": "final class DeliveryClient {\n    // one limit for the whole program, from the rules of the delivery company\n    private final Semaphore inFlight = new Semaphore(20);\n}", "lang": "java",
    "alt_lang": "kotlin",
    "alt_code": "class DeliveryClient {\n    // one limit for the whole program, from the rules of the delivery company\n    private val inFlight = Semaphore(20)\n}"},
   {"say": "Put the permit around the delivery call only. Each order also needs an address from the data of the shop, and that call has no limit. It is before `acquire()`, so the 3,000 address calls overlap.",
    "code": "Booking send(Order order) throws Exception {\n    Address to = addresses.lookup(order.customerId());   // 1. the work with no limit is first\n    inFlight.acquire();                                   // 2. wait for a permit\n    try {\n        return delivery.book(order, to);                  // 3. the only call with a limit\n    } finally {\n        inFlight.release();                               // 4. always give the permit back\n    }\n}", "lang": "java",
    "alt_lang": "kotlin",
    "alt_code": "fun send(order: Order): Booking {\n    val to = addresses.lookup(order.customerId)   // 1. the work with no limit is first\n    inFlight.acquire()                            // 2. wait for a permit\n    try {\n        return delivery.book(order, to)           // 3. the only call with a limit\n    } finally {\n        inFlight.release()                        // 4. always give the permit back\n    }\n}"},
   {"say": "Fan out with one virtual thread for each order, and collect the results in order. When the method returns, no order is still on its way.",
    "code": "List<Booking> sendAll(List<Order> orders) throws Exception {\n    try (ExecutorService perTask = Executors.newVirtualThreadPerTaskExecutor()) {\n        List<Future<Booking>> fs = new ArrayList<>();\n        for (Order o : orders) fs.add(perTask.submit(() -> send(o)));   // 5. fork all\n        List<Booking> bookings = new ArrayList<>();\n        for (Future<Booking> f : fs) bookings.add(f.get());             // 6. join in order\n        return bookings;\n    }\n}", "lang": "java",
    "alt_lang": "kotlin",
    "alt_code": "fun sendAll(orders: List<Order>): List<Booking> =\n    Executors.newVirtualThreadPerTaskExecutor().use { perTask ->\n        val fs = orders.map { o -> perTask.submit(Callable { send(o) }) }   // 5. fork all\n        fs.map { it.get() }                                                 // 6. join in order\n    }"},
   {"say": "Calculate the time before you use the code. The limit is 20 / 0.15 s = 133 orders in one second. So 3,000 orders take about 22.5 s, with any number of threads. A shorter time needs a higher limit from the delivery company."}
  ]
 },
 "lab": {
  "title": "Fan out 5,000 calls with no more than 20 in the database",
  "minutes": 15,
  "files": [f"{lab}/main/{P}/FanOut.java", f"{lab}/main/{P}/Bulkhead.java", f"{lab}/main/{P}/BlockingCall.java"],
  "run": "./gradlew :vthreads:test --tests 'workbench.vthreads.l03.*'",
  "steps": [
   "Run the tests, and read the messages. On the test Mac, all six tests failed with `UnsupportedOperationException`.",
   "Write `FanOut.callAll`. Open `Executors.newVirtualThreadPerTaskExecutor()` in a `try` block, and submit one task for each input. Then call `get()` on each future in order.",
   "Write `Bulkhead`, a shared limit for one resource, with a `Semaphore` field. In `call`, put `acquire()` before the `try` and `release()` in the `finally`.",
   "Run the tests two times. The bulkhead test sends 5,000 calls through `Bulkhead(20)`, and a fake database records the most calls inside it at one time.",
   "Read the test `limitIsShared`: two fan-outs run at the same time through one `Bulkhead`. Say what the database gets if each fan-out makes its own `Bulkhead`."
  ],
  "hints": [
   "A lambda can use the variable of a `for (I input : inputs)` loop directly, because that variable does not change.",
   "`Future.get()` throws `ExecutionException` with the exception of the task as its cause. The failure test expects exactly that, so you wrap nothing.",
   "If the test with 5,000 calls takes minutes, the code calls `get()` directly after each `submit`. Submit all tasks first."
  ],
  "done_when": "All six tests in `FanOutTest` pass in two runs in sequence."
 },
 "drill": {
  "title": "The shared limit, from memory",
  "minutes": 4,
  "prompt": "Close this page. Write a class `StockClient` with a method `check(Order order)`. No more than 50 calls reach `http.check(order)` at one time in the whole program. The method throws `RejectedExecutionException` if no permit is free in 100 ms. Then compare with the answer: where is the acquire, before the `try` or in it?",
  "answer": {"lang": "java", "src": "final class StockClient {\n    private final Semaphore inFlight = new Semaphore(50);   // shared by all callers\n    private final StockHttp http;\n\n    StockClient(StockHttp http) { this.http = http; }\n\n    Stock check(Order order) throws InterruptedException {\n        if (!inFlight.tryAcquire(100, TimeUnit.MILLISECONDS)) {\n            throw new RejectedExecutionException(\"stock service busy\");   // refuse at once\n        }\n        try {\n            return http.check(order);\n        } finally {\n            inFlight.release();   // the code comes here only with a permit\n        }\n    }\n}",
             "alt": {"lang": "kotlin", "src": "class StockClient(private val http: StockHttp) {\n    private val inFlight = Semaphore(50)   // shared by all callers\n\n    fun check(order: Order): Stock {\n        if (!inFlight.tryAcquire(100, TimeUnit.MILLISECONDS)) {\n            throw RejectedExecutionException(\"stock service busy\")   // refuse at once\n        }\n        try {\n            return http.check(order)\n        } finally {\n            inFlight.release()   // the code comes here only with a permit\n        }\n    }\n}"}}
 },
 "recap": [
  "Start virtual threads with `Thread.ofVirtual()` or a factory, and for tasks with `Executors.newVirtualThreadPerTaskExecutor()`.",
  "A fan-out in a `try` block: submit all tasks, call `get()` in order, and `close()` waits for the tasks. The executor has no limit.",
  "A pool of virtual threads limits the whole task. On the test Mac, 1,000 orders took about 4 s, and the stock checks waited for no reason.",
  "One shared `Semaphore` around the save keeps the limit of 20, and the same orders took about 0.7 s.",
  "A semaphore for each request, or `acquire()` inside the `try`, removes the limit with no error.",
  "Permits / call time is the most calls in one second. `tryAcquire` with a timeout refuses the work that is above it."
 ],
 "quiz": [
  {"q": "10,000 checkouts at one time each call a stock service that allows 50 calls at one time. Which design is correct?",
   "options": ["`newFixedThreadPool(50)` of platform threads for the whole checkout",
               "`newFixedThreadPool(50, Thread.ofVirtual().factory())` for the whole checkout",
               "A virtual thread for each checkout, and one shared `Semaphore(50)` around the stock call",
               "A virtual thread for each checkout, and a `new Semaphore(50)` in the handler of each checkout"],
   "answer": 2,
   "why": "The limit is a property of the stock service, so one semaphore on its client is correct. The two pools limit the whole checkout, and not only the stock call. A semaphore for each checkout gives each one its own 50 permits, so it limits nothing."},
  {"q": "A `try` block opens `Executors.newVirtualThreadPerTaskExecutor()` and submits 3 tasks. Each task prints `Thread.currentThread().getName().isEmpty()`. The line after the block prints `done`. What is the output?",
   "options": ["`true` three times, and then `done`",
               "`done`, and then `true` three times",
               "`false` three times, and then `done`, because each thread has a name such as `pool-1-thread-1`",
               "Only `done`: the block cancels the tasks when it ends"],
   "answer": 0,
   "why": "A virtual thread from this executor has no name, so `getName()` is empty. `close()` at the end of the block waits for the three tasks, so `done` is last. A run on the test Mac printed exactly these four lines."},
  {"q": "A `Semaphore(20)` is around a call of 50 ms. 1,000 virtual threads call `acquire()` at the same time. About how long is it before the last thread gets a permit?",
   "options": ["About 50 ms", "About 2.5 s", "About 50 s", "It gets none: 980 threads get an exception"],
   "answer": 1,
   "why": "With 20 permits and a call of 50 ms, 400 calls end in one second, so 1,000 calls need about 2.5 s. `acquire()` waits and throws nothing. On the test Mac, the run took 2,890 to 3,418 ms, because each sleep of 50 ms took about 57 ms."},
  {"q": "You submit 1,000,000 tasks to `Executors.newVirtualThreadPerTaskExecutor()`. How many threads can it start?",
   "options": ["One for each core", "256, the maximum of the scheduler", "A number that the JVM calculates from the load", "1,000,000: one for each task"],
   "answer": 3,
   "why": "The API documentation says that the number of threads is unbounded. The core count and the number 256 are about carrier threads. They do not limit the number of virtual threads."},
  {"q": "A method has `try { sem.acquire(); call(); } finally { sem.release(); }`. A thread is interrupted while it waits in `acquire()`. What occurs with the semaphore?",
   "options": ["Nothing: `release()` ignores a thread that holds no permit",
               "It gets one more permit, so the limit grows by one",
               "`acquire()` tries again after the interrupt",
               "`release()` throws `IllegalMonitorStateException`"],
   "answer": 1,
   "why": "A `Semaphore` does not record which thread holds a permit, and `release()` always adds one. On the test Mac, 5 such interrupts changed 20 permits to 25. Put `acquire()` on the line before the `try`.",
   "from": "conc-10"}
 ],
 "flashcards": [
  {"front": "Which executor gives each task its own new virtual thread?", "back": "`Executors.newVirtualThreadPerTaskExecutor()`. It has no pool, no queue and no limit."},
  {"front": "What does `close()` do on an `ExecutorService` (JDK 19 and later)?", "back": "It calls `shutdown()`, and then it waits until all submitted tasks end."},
  {"front": "Why is a pool of virtual threads the wrong limit for a database?", "back": "The pool limits the whole task. Work that needs no limit waits for a pool thread too."},
  {"front": "Where do you put the `Semaphore` that protects a database?", "back": "One for the resource, in a field that all callers share. A semaphore for each request limits nothing."},
  {"front": "A `Semaphore(20)` is around a call of 100 ms. What is the most calls in one second?", "back": "200: 20 permits / 0.1 s."},
  {"front": "Why is `acquire()` before the `try`, and `release()` in the `finally`?", "back": "A thread that got no permit then releases none. A call that throws always gives its permit back."},
  {"front": "How do you put a limit on the wait for a permit?", "back": "`tryAcquire(timeout, unit)` returns `false` if no permit came in that time. The code can then refuse the request."}
 ],
 "terms": [
  {"term": "Thread.Builder", "plain": "The API of JDK 21 that makes threads: `Thread.ofVirtual()` and `Thread.ofPlatform()`."},
  {"term": "Thread-per-task executor", "plain": "An executor that starts a new thread for each task and never uses a thread again."},
  {"term": "Fan-out", "plain": "To start many calls at the same time, and then collect all results."},
  {"term": "In flight", "plain": "A call is in flight when it started and did not end yet."},
  {"term": "Semaphore", "plain": "A count of permits. `acquire` takes one or waits, and `release` gives one back."},
  {"term": "Permit", "plain": "One unit of the count of a semaphore: the right of one thread to be in the protected code."},
  {"term": "Bulkhead", "plain": "A limit on the calls that are inside one slow service at one time."},
  {"term": "Load shedding", "plain": "To refuse work early when the work is more than the capacity."}
 ],
 "explain_back": {
  "prompt": "A person in your team wants `Executors.newFixedThreadPool(20, Thread.ofVirtual().factory())` for the order batch of each night, \"to protect the database, which has 20 connections\". Explain what you do in its place, and why.",
  "answer": "A pool of 20 limits the whole task, and not only the database call. Each order also checks the stock, and that work waits for one of the 20 pool threads too. On the test Mac, 1,000 such orders took about 4 s in the pool. I use `newVirtualThreadPerTaskExecutor()` in a `try` block, with one virtual thread for each order. One shared `Semaphore(20)` is around the save, with `acquire()` before the `try` and `release()` in the `finally`. The database still gets 20 saves at most, the other work overlaps, and the same orders took about 0.7 s."
 },
 "deeper": {
  "minutes": 5,
  "body": "A limit on the calls at one time and a limit on the calls in one second are different. A semaphore limits the calls in flight. Many web services publish a rate, for example 300 requests in one second. The two limits agree only while the time of one call stays the same.\n\nWith 20 permits and calls of 100 ms, the rate is 200 calls in one second. If the service slows to 400 ms, the same 20 permits give 50 calls in one second. For a rule about a rate, use a rate limiter. For a rule about connections, use a semaphore.\n\n`new Semaphore(20)` is not fair. The [API documentation](https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/concurrent/Semaphore.html) says that a thread that calls `acquire()` can get a permit before a thread that waited longer. `new Semaphore(20, true)` gives the permits in the order of arrival.\n\nThe `try` block of the fan-out does not stop the other tasks when one task fails. The lesson \"Structured concurrency and scoped values\" shows how to do that."
 },
 "sources": [
  {"title": "JEP 444: Virtual Threads", "url": "https://openjdk.org/jeps/444"},
  {"title": "Executors (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/concurrent/Executors.html"},
  {"title": "ExecutorService (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/concurrent/ExecutorService.html"},
  {"title": "Thread.Builder (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/lang/Thread.Builder.html"},
  {"title": "Semaphore (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/concurrent/Semaphore.html"}
 ]
}
out = ROOT / "content/lessons/vt-03.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
