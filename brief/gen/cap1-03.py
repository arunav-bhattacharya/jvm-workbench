"""Lesson cap1-03, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/cap1-03.py

Each number in this lesson comes from a run of a demo in labs/ on the test Mac (Apple M2 Max, 12 cores,
macOS 27.0.1, OpenJDK 25.0.5; OpenJDK 21.0.13 where the text says JDK 21). The runs are listed in
brief/retrofit/cap1-03.md.
"""
import json, pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, compare, figure, iso

lab = "labs/ledger/src"
PK = "kotlin/workbench/ledger/l03"
DJ = "java/workbench/ledger/l03/demo"
DK = "kotlin/workbench/ledger/l03/demo"
read = lambda p: (ROOT / p).read_text()
demo = lambda name: f"./gradlew :ledger:demo -Pmain=workbench.ledger.l03.demo.{name}"
def kt(name):
    """The Kotlin twin of a Java demo: Foo.kt with a top-level main, class FooKt."""
    return {"lang": "kotlin", "title": f"{name}.kt", "src": read(f"{lab}/demo/{DK}/{name}.kt"),
            "run": demo(f"{name}Kt"), "file": f"{lab}/demo/{DK}/{name}.kt"}
def jv(name):
    """The Java demos of this lab have the name FooJava, and the Kotlin twins have the name Foo."""
    return {"lang": "java", "title": f"{name}Java.java", "src": read(f"{lab}/demo/{DJ}/{name}Java.java"),
            "run": demo(f"{name}Java"), "file": f"{lab}/demo/{DJ}/{name}Java.java", "alt": kt(name)}
def pair(java, kotlin):
    """A Java fence and its Kotlin twin, side by side, as the validator expects."""
    return f"```java\n{java}\n```\n\n```kotlin\n{kotlin}\n```"
def same_as(path, snippet):
    """A typed snippet must agree with the lab file: each of its code lines is a line of that file."""
    strip = lambda line: re.sub(r"\s+", " ", line.split("//")[0]).strip()
    have = {strip(l) for l in read(path).splitlines()}
    for line in snippet.splitlines():
        assert not strip(line) or strip(line) in have, f"not in {path}: {line}"
    return snippet

# ------------------------------------------------------------------ part 1: the limits (the video is here, index 0)
SERVE_JAVA = '''List<Reply> serveAll(List<Transfer> requests) throws Exception {
    try (ExecutorService perRequest = Executors.newVirtualThreadPerTaskExecutor()) {
        List<Future<Reply>> replies = new ArrayList<>();
        for (Transfer t : requests) replies.add(perRequest.submit(() -> handle(t)));   // 1. start each request
        List<Reply> out = new ArrayList<>();
        for (Future<Reply> f : replies) out.add(f.get());                             // 2. then wait, in order
        return out;
    }                                                                                  // 3. close() waits for all
}'''
SERVE_KT = same_as(f"{lab}/solution/{PK}/TransferServer.kt", '''fun serveAll(requests: List<Transfer>): List<Reply> =
    Executors.newVirtualThreadPerTaskExecutor().use { perRequest ->
        val replies = requests.map { t -> perRequest.submit(Callable { handle(t) }) }   // 1. start each request
        replies.map { it.get() }                                                       // 2. then wait, in order
    }                                                                                   // 3. close() waits for all''')

S0 = f"""Give each request its own virtual thread, and put a written limit on each resource that the request uses. A request to this bank waits for most of its time. A safety service outside the bank says if a transfer looks like theft. It answers in 20 ms on a normal day, and in 2 seconds on a bad day. A second check tests the daily limit of the account. Then the ledger pool writes the journal.

How many requests are in progress? The lesson on the thread-per-request wall gives the arithmetic: the arrival rate times the time of one request. At 2,000 requests a second and 150 ms each, 300 requests are in progress. With the 2 seconds of the bad day, 4,000 are. A virtual thread for each of them is cheap, because it releases its carrier thread while it waits.

{pair(SERVE_JAVA, SERVE_KT)}

1. Each request gets a new virtual thread, and no pool holds these threads.
2. The loop collects the replies in the order of the requests.
3. `close()` waits until each request has its reply.

The trap is the pool that this code removed. The lesson on the move of a blocking service to virtual threads showed it. An old pool of 200 threads also kept each service at 200 callers, and nobody wrote that limit down. With a thread for each request, all 4,000 requests call the safety service at the same moment.

So each resource gets its own limit:

- The safety service gets one shared `Semaphore` with 20 permits. A request holds a permit only for the call.
- The ledger keeps the pool of the lesson "Run it on a pool you can reason about". Its bounded queue and its rejection rule are the limit, and a full pool gives the reply `BUSY`.
- Each request gets one deadline of 300 ms for its two checks.

One wait has no deadline: `ledger.submit(t).get()`. After the pool accepts a transfer, the money can move. A time limit at that place ends only the wait, and the client gets a wrong answer.

Next action: do the box below on paper before you run a demo."""

ISO0 = iso("cap1-03", "limits")   # the scene is in brief/gen/iso/cap1-03.js
FIG0 = figure("The thread of a request has no limit, and each resource behind it has one",
              "The path of one request, from 1 to 3. An arrow goes from the caller to the thing that it calls.",
              ISO0["svg"], ISO0["phone"],
              "The lab has three limits. The safety service has 20 permits, the ledger pool has a bounded queue, and the two checks share one deadline of 300 ms.",
              legend=ISO0["legend"])

# ------------------------------------------------------------------ part 2: the bulkhead
BULK_JAVA = '''<T> T call(long waitNanos, Callable<T> block) throws Exception {
    if (!inFlight.tryAcquire(waitNanos, TimeUnit.NANOSECONDS))   // 1. wait, with a limit, before the try
        throw new TimeoutException("no permit in time");
    try {
        return block.call();                                      // 2. only the slow call holds the permit
    } finally {
        inFlight.release();                                       // 3. the permit comes back on each path
    }
}'''
BULK_KT = same_as(f"{lab}/solution/{PK}/Bulkhead.kt", '''fun <T> call(waitNanos: Long, block: () -> T): T {
    if (!inFlight.tryAcquire(waitNanos, TimeUnit.NANOSECONDS)) {   // 1. wait, with a limit, before the try
        throw TimeoutException("no permit within ${waitNanos / 1_000_000} ms")
    }
    try {
        return block()                  // 2. only the slow call holds the permit
    } finally {
        inFlight.release()              // 3. the permit comes back on each path
    }
}''')

S1 = f"""Put one `Semaphore` in front of the slow service, share it between all requests, and give the wait for a permit a limit. The lesson on the use of virtual threads built this limit for a database. A limit on one slow service has the name bulkhead. The lab class `Bulkhead` adds one thing: the caller says how long it can wait.

{pair(BULK_JAVA, BULK_KT)}

1. `tryAcquire` waits for a permit, and not longer than `waitNanos`. The call is before the `try`, so a thread with no permit never releases one.
2. Only the slow call runs with the permit.
3. The `finally` block gives the permit back after a result, after an exception and after an interrupt.

Make one `Bulkhead` for each service, and share it. A `Bulkhead` that each request makes for itself has 20 permits for one caller, so it limits nothing.

How many permits? One permit serves one call at a time. So 20 permits and calls of 20 ms pass 1,000 calls a second at most. The number is also a promise to the owner of the safety service: your code never sends more than 20 calls at the same moment.

`SafetyOutageDemoJava` sends 400 requests a second for 3 seconds, each on its own virtual thread. On the test Mac, a normal day and a bad day printed these lines:

```text
safety service takes 20 ms: {{approved=1200}}
most safety calls in flight: 12, slowest reply: 32 ms
safety service takes 2000 ms: {{let through=298, timed out=902}}
most safety calls in flight: 20, slowest reply: 309 ms
```

On the normal day, 12 calls at most were in progress, and each request was approved. On the bad day, the calls stopped at 20 in each run. With no bulkhead, 400 requests a second and a wait of 300 ms give 120 calls in progress.

A request that gets no permit waits, and not longer than its deadline. Then `call` throws a `TimeoutException`, and the request needs a rule for that case.

Next action: run the box below, and write the largest number of calls in progress that you expect."""

rows1 = [("Permits", 20, "20", "stone"), ("Normal day: most calls", 12, "12", "mint"), ("Bad day: most calls", 20, "20", "sky")]
aria1 = ("Bars: the bulkhead has 20 permits. On the normal day, 12 safety calls at most were in progress. "
         "On the bad day, 20 safety calls at most were in progress.")
FIG1 = figure("On the bad day, the calls in progress stopped at the 20 permits",
              "The largest number of safety calls in progress at the same moment, with 400 requests a second for 3 seconds.",
              bars(rows1, 20, aria1, accent=2), bars(rows1, 20, aria1, accent=2, wide=False),
              "Nine runs of `SafetyOutageDemoJava` on the normal day and nine on the bad day, on the test Mac. Each run printed 12, or 20 on the bad day.")

# ------------------------------------------------------------------ part 3: the deadline
DEAD_JAVA = same_as(f"{lab}/demo/{DJ}/SafetyOutageDemoJava.java", '''long deadline = System.nanoTime() + BUDGET_NANOS;        // 1. one deadline, computed one time
Future<Boolean> call = perCall.submit(() -> safetyCall(deadline));
try {
    return call.get(deadline - System.nanoTime(), TimeUnit.NANOSECONDS) ? "approved" : "declined";
} catch (TimeoutException e) {                          // 2. the deadline came first
    if (cancelAtDeadline) call.cancel(true);            // 3. interrupt the call: it holds a permit
    return fallback(cents);                             // 4. the rule for small amounts
}''')
DEAD_KT = same_as(f"{lab}/demo/{DK}/SafetyOutageDemo.kt", '''val deadline = System.nanoTime() + BUDGET_NANOS         // 1. one deadline, computed one time
val call = perCall.submit(Callable { safetyCall(deadline) })
return try {
    if (call.get(deadline - System.nanoTime(), TimeUnit.NANOSECONDS)) "approved" else "declined"
} catch (e: TimeoutException) {                         // 2. the deadline came first
    if (cancelAtDeadline) call.cancel(true)             // 3. interrupt the call: it holds a permit
    fallback(cents)                                     // 4. the rule for small amounts
}''')

S2 = f"""Compute one deadline for each request, and interrupt the call that you stop waiting for. The deadline is one number: `System.nanoTime()` plus the budget of 300 ms. Each wait in the request uses the time that is left, so two waits never add up to 600 ms. This is the core of the demo:

{pair(DEAD_JAVA, DEAD_KT)}

At the deadline the request has no answer, so a business rule decides. This bank lets a transfer of 50.00 or less go through, and it tells a larger one to try again. The place of that line is a decision about risk, and not about code.

On the bad day, the demo let 298 requests through, and 902 timed out. The slowest reply took 306 to 320 ms in three runs. In three runs on a busy computer, it took 326 to 366 ms.

A time limit ends the wait, and not the work. The lesson on cancellation showed it: after `get` gives up, the task runs on. The abandoned call still holds a permit. So line 3 interrupts the call, and the `finally` block of the bulkhead gives the permit back. The flag `cancelAtDeadline` is there for the box below.

Does the interrupt matter? With the argument `recover`, the safety service is slow only in the first second. On the test Mac, the two forms printed:

```text
safety service takes 2000 ms in the first second, then 20 ms: {{approved=1004, let through=44, timed out=152}}
safety calls that got a permit: 1,200 of 1,200
safety service takes 2000 ms in the first second, then 20 ms, no interrupt at the deadline: {{approved=680, let through=116, timed out=404}}
safety calls that got a permit: 708 of 1,200
```

With the interrupt, 972 to 1,004 requests were approved in three runs. With no interrupt, 664 to 680 were. The abandoned calls of the first second held the 20 permits for 2 seconds. In that time, new requests got no permit for a service that was healthy again.

Give the network client of the safety service a time limit of its own also. A call that ignores the interrupt then still ends.

Next action: run the box below, and write the number of approved requests that you expect for each form."""

def permit_panel(interrupt):
    """One permit from 0 to 2,000 ms, under the request that asked for it. 0.15 units for each ms."""
    def draw(s, x, y):
        x0, cut = x + 8, 45                                   # 300 ms is at 45 units, and 2,000 ms is at 300 units
        s.text(x0, y + 14, "the request", "cap mute", "start")
        s.rect(x0, y + 22, cut, 28, "bar sky", rx=3)
        s.text(x0 + cut + 10, y + 41, "leaves at 300 ms", "cap", "start")
        s.text(x0, y + 78, "the permit of its safety call", "cap mute", "start")
        s.rect(x0, y + 86, cut, 34, "bar butter", rx=3)
        s.rect(x0 + cut, y + 86, 255, 34, "bar mint" if interrupt else "bar acc", rx=3)
        s.text(x0 + cut + 128, y + 108, "free for a new request" if interrupt else "held by the abandoned call", "lbl" if interrupt else "lbl on-acc")
        s.line(x0, y + 132, x0 + 300, y + 132, "axis")
        s.text(x0, y + 148, "0", "cap sm mute", "start").text(x0 + cut, y + 148, "300 ms", "cap sm mute").text(x0 + 300, y + 148, "2,000 ms", "cap sm mute", "end")
        s.text(x + 160, y + 178, ("1,004" if interrupt else "680") + " of 1,200 requests approved", "cap")
    return draw

aria2 = ("Two panels with one permit on a time line from 0 to 2,000 milliseconds. Left, no interrupt: the request leaves at 300 milliseconds, "
         "and its abandoned safety call holds the permit until 2,000 milliseconds. 680 of 1,200 requests were approved. Right, an interrupt "
         "at the deadline: the permit is free for a new request at 300 milliseconds. 1,004 of 1,200 requests were approved.")
PERMIT = ("No interrupt", permit_panel(False)), ("Interrupt at the deadline", permit_panel(True))
FIG2 = figure("The interrupt gives the permit back at the deadline, and with no interrupt the abandoned call holds it",
              "One of the 20 permits, in the first second of the run, when the safety service takes 2 seconds.",
              compare(aria2, 186, *PERMIT), compare(aria2, 186, *PERMIT, wide=False),
              "One run of each form of `SafetyOutageDemoJava recover` on the test Mac. In three runs: 972 to 1,004 with the interrupt, and 664 to 680 with no interrupt.")

# ------------------------------------------------------------------ part 4: fail fast
FAST_JAVA = same_as(f"{lab}/demo/{DJ}/FailFastDemoJava.java", '''ExecutorService perTask = Executors.newVirtualThreadPerTaskExecutor();
try {
    CompletionService<Boolean> done = new ExecutorCompletionService<>(perTask);
    done.submit(FailFastDemoJava::safetyCheck);        // 1. start the two checks
    done.submit(FailFastDemoJava::limitsCheck);
    String verdict = "approved";
    for (int i = 0; i < 2; i++) {
        if (!done.take().get()) { verdict = "declined"; break; }   // 2. the order of completion
    }
} finally {
    perTask.shutdownNow();                     // 3. interrupt the check that still runs
    perTask.close();                           // 4. wait until its thread ends
}''')
FAST_KT = same_as(f"{lab}/demo/{DK}/FailFastDemo.kt", '''val perTask = Executors.newVirtualThreadPerTaskExecutor()
try {
    val done = ExecutorCompletionService<Boolean>(perTask)
    done.submit { safetyCheck() }                    // 1. start the two checks
    done.submit { limitsCheck() }
    var verdict = "approved"
    for (i in 1..2) {
        if (!done.take().get()) { verdict = "declined"; break }   // 2. the order of completion
    }
} finally {
    perTask.shutdownNow()                        // 3. interrupt the check that still runs
    perTask.close()                              // 4. wait until its thread ends
}''')

S3 = f"""Start the two checks at the same time, take their answers in the order of completion, and stop at the first no. Two checks that run together cost the time of the slower one, and not the sum. Work that starts some tasks together and collects their answers has the name fan-out.

The trap is the order of the two `get()` calls. The code `safety.get() && limits.get()` waits for the safety check first. `FailFastDemoJava` has a safety check that says yes after 500 ms, and a limits check that says no after 10 ms. On the test Mac, one run printed:

```text
in order: get() the safety check, then the limits check
   539 ms  safety check answered
   568 ms  verdict: declined
fail fast: take results as they finish, stop the rest at the first no
    12 ms  verdict: declined
    13 ms  safety check interrupted
```

The answer was ready after 10 ms, and the client got it after 568 ms. The second form gives it after 12 ms:

{pair(FAST_JAVA, FAST_KT)}

1. Each check runs on its own virtual thread.
2. `ExecutorCompletionService` gives each `Future` when its task ends, so the loop sees the first no at once. An exception from a check also ends the loop.
3. `shutdownNow()` interrupts the check that nobody needs. This is fail fast: stop all the work at the first failure.
4. `close()` waits until that thread ends, so no thread lives longer than its request.

In three runs, the first form gave its verdict after 568 to 587 ms, and the second form after 12 to 16 ms. These times change with the load of the computer.

The lesson on structured concurrency built the same owner of subtasks. The JDK class for it, `StructuredTaskScope`, is a preview API in JDK 25, so the lab uses an executor. The box "Go deeper" has the version with the JDK class.

One rule applies to each check: it must stop at an interrupt. `sleep`, locks, queues and semaphores do that. A check that calculates in a loop and never tests the interrupt flag runs on, and `close()` waits for it.

Next action: run the box below, and write the time of each verdict that you expect."""

def check_panel(fast):
    """Three lanes on one scale from 0 to 600 ms, 0.5 units for each ms: the two checks and the verdict."""
    def draw(s, x, y):
        x0, safety, verdict = x + 8, 13 if fast else 539, 12 if fast else 568
        s.text(x0, y + 14, "limits check: no at 10 ms", "cap", "start")
        s.rect(x0, y + 22, 5, 26, "bar mint", rx=2)
        if not fast:
            s.rect(x0 + 5, y + 22, (568 - 10) / 2, 26, "bar acc", rx=3)
            s.text(x0 + 145, y + 40, "the no waits", "lbl on-acc")
        s.text(x0, y + 72, "safety check: " + ("interrupted at 13 ms" if fast else "yes at 539 ms"), "cap", "start")
        s.rect(x0, y + 80, safety / 2, 26, "bar stone", rx=3 if not fast else 2)
        s.text(x0, y + 130, f"verdict: declined at {verdict} ms", "cap", "start")
        s.rect(x0 + verdict / 2 - 2.5, y + 138, 5, 26, "bar sky", rx=2)
        s.line(x0, y + 174, x0 + 300, y + 174, "axis")
        s.text(x0, y + 190, "0", "cap sm mute", "start").text(x0 + 150, y + 190, "300 ms", "cap sm mute").text(x0 + 300, y + 190, "600 ms", "cap sm mute", "end")
    return draw

aria3 = ("Two panels on one time scale from 0 to 600 milliseconds. Left, get() in submit order: the limits check says no at 10 milliseconds, "
         "the safety check says yes at 539 milliseconds, and the verdict comes at 568 milliseconds, so the no waits for all that time. "
         "Right, fail fast: the limits check says no at 10 milliseconds, the verdict comes at 12, and the safety check gets an interrupt at 13.")
CHECKS = ("In submit order", check_panel(False)), ("Fail fast", check_panel(True))
FIG3 = figure("The no was ready after 10 ms, and in submit order it waited for the yes",
              "The same two checks on one time scale. A bar is a check that runs, and a short mark is an event.",
              compare(aria3, 196, *CHECKS), compare(aria3, 196, *CHECKS, wide=False),
              "One run of `FailFastDemoJava` on the test Mac. In three runs, the verdict came after 568 to 587 ms in submit order, and after 12 to 16 ms with fail fast.")

# ------------------------------------------------------------------ part 5: the scope of the lock
LOCK_JAVA = same_as(f"{lab}/demo/{DJ}/LockScopeDemoJava.java", '''shopLock.lock();
try { journalWrite(); shopBalance += 100; } finally { shopLock.unlock(); }   // a wait of 20 ms in the lock''')
LOCK_KT = same_as(f"{lab}/demo/{DK}/LockScopeDemo.kt", '''runVariant("journal inside ReentrantLock  ") { shopLock.withLock { journalWrite(); shopBalance += 100 } }''')
FREE_JAVA = same_as(f"{lab}/demo/{DJ}/LockScopeDemoJava.java", '''journalWrite();                                              // the wait first, with no lock
shopLock.lock();
try { shopBalance += 100; } finally { shopLock.unlock(); }   // the lock for one addition''')
FREE_KT = same_as(f"{lab}/demo/{DK}/LockScopeDemo.kt", '''runVariant("journal first, then the lock  ") { journalWrite(); shopLock.withLock { shopBalance += 100 } }''')

S4 = f"""Keep the journal write, and each other wait, out of the account locks. A virtual thread that waits releases its carrier thread. The lesson on pinning showed the exception on JDK 21: a wait in a `synchronized` block kept the carrier. JDK 24 removed that case (JEP 491). The labs also run on JDK 21, so the ledger uses `ReentrantLock`: a wait in that lock never kept the carrier.

The lock type is the smaller part of the rule. This code makes "write the journal and credit the account" one step, and it looks safe:

{pair(LOCK_JAVA, LOCK_KT)}

`LockScopeDemoJava` runs it with one carrier thread. Twenty virtual threads pay into the account of one busy shop, and a journal write takes 20 ms. A ticker thread wants to wake each 10 ms, and it records its longest gap. A long gap shows that the carrier was not free. On the test Mac with JDK 25:

```text
JDK 25.0.5.0.3, 1 carrier thread
journal inside synchronized    20 transfers in  442 ms, longest gap between ticks:  15 ms
journal inside ReentrantLock   20 transfers in  421 ms, longest gap between ticks:  15 ms
journal first, then the lock   20 transfers in   23 ms, longest gap between ticks:  15 ms
```

Read the two columns one at a time:

- The gap is 15 ms in each row, so no row pinned the carrier on JDK 25. The same compiled class on JDK 21 gave a gap of 511 to 549 ms in the `synchronized` row.
- The first two rows took more than 400 ms with each lock type. The 20 payments wait in a line for one lock, and each one holds it for a write of 20 ms. Such a lock passes 50 payments a second at most.
- The third row took 23 ms. The 20 writes wait at the same time, and the lock covers one addition:

{pair(FREE_JAVA, FREE_KT)}

So the rule from the first lesson of this capstone applies in its strongest form. In an account lock, read and write the accounts, and do nothing else. The ledger pool follows it: a task writes the journal first, and `apply` takes the two locks after that.

To check a service that runs, record the JFR event `jdk.VirtualThreadPinned`. The lesson on pinning shows how to read it.

Next action: run the box below, and write the two columns that you expect for each row."""

rows4 = [("Write in synchronized", 442, "442 ms", "stone"), ("Write in ReentrantLock", 421, "421 ms", "stone"),
         ("Write first, then the lock", 23, "23 ms", "mint")]
aria4 = ("Bars: the time of 20 payments into one account, with a journal write of 20 milliseconds. With the write in a synchronized block: "
         "442 milliseconds. With the write in a ReentrantLock: 421 milliseconds. With the write first and the lock after it: 23 milliseconds.")
FIG4 = figure("With the journal write in the lock, 20 payments took 421 ms, and with the write first they took 23 ms",
              "The time of 20 payments into one account on JDK 25, in milliseconds. One journal write takes 20 ms.",
              bars(rows4, 450, aria4, accent=1), bars(rows4, 450, aria4, accent=1, wide=False),
              "One run of `LockScopeDemoJava` on the test Mac. In three runs: 438 to 442 ms, 421 to 443 ms, and 21 to 23 ms. The times change with the load of the computer.")

# ------------------------------------------------------------------ part 6: the JSON dump
ENTRY = '''{
  "tid": "23",
  "virtual": true,
  "name": "request-0",
  "state": "WAITING",
  "parkBlocker": { "object": "java.util.concurrent.CountDownLatch$Sync@3a8d3dff" },
  "stack": [
    "java.base/java.lang.VirtualThread.park(VirtualThread.java:745)",
    ...
    "java.base/java.util.concurrent.CountDownLatch.await(CountDownLatch.java:230)",
    "workbench.ledger.l03.demo.ParkedRequestsDemoJava.handle(ParkedRequestsDemoJava.java:23)",
    ...
  ]
}'''
JQ = r'''jq -r '.threadDump.threadContainers[] | "\(.threads | length) \(.container)"' /tmp/requests.json

jq -r '.threadDump.threadContainers[].threads[].stack
  | (map(startswith("workbench.")) | index(true)) as $i
  | select($i != null and $i > 0) | "\(.[$i-1]) <- \(.[$i])"' /tmp/requests.json | sort | uniq -c | sort -rn'''
JQ_OUT = '''8 <root>
0 java.util.concurrent.ThreadPoolExecutor@7e0babb1
0 ForkJoinPool.commonPool/jdk.internal.vm.SharedThreadContainer@6f2de38d
12 ForkJoinPool-1/jdk.internal.vm.SharedThreadContainer@6a64f670
10000 java.util.concurrent.ThreadPerTaskExecutor@77a636e9

9980 ...Semaphore.acquire(Semaphore.java:318) <- ...ParkedRequestsDemoJava.handle(ParkedRequestsDemoJava.java:21)
  20 ...CountDownLatch.await(CountDownLatch.java:230) <- ...ParkedRequestsDemoJava.handle(ParkedRequestsDemoJava.java:23)
   1 ...Thread.sleep(Thread.java:540) <- ...ParkedRequestsDemoJava.main(ParkedRequestsDemoJava.java:43)'''

S5 = f"""Group the stacks of a JSON dump by the frame where your code waits. The lesson on the pool found two stuck threads with `jcmd <pid> Thread.print`. That command does not list virtual threads. `ParkedRequestsDemoJava` parks 10,000 requests on virtual threads with the names `request-0` and up. On the test Mac, `Thread.print` listed 33 threads and no `request-` thread: `main`, 12 carrier threads, and threads of the JVM.

The command for virtual threads is `jcmd <pid> Thread.dump_to_file -format=json <file>`. This is one of its 10,000 entries on JDK 25. Each `...` is text that this page removed:

```text
{ENTRY}
```

The entry says that the thread is virtual, that it waits, and which object it waits for. The stack has the newest call first.

The dump puts the threads into thread containers. A container is the thing that started the threads, such as your executor. The first command below counts the threads of each container. The second one finds the first frame of your code in each stack, and counts the stacks for each wait:

```bash
{JQ}
```

`jq` is a free command-line tool for JSON. On the test Mac, the two commands printed these lines. The page shortened the class names:

```text
{JQ_OUT}
```

The first block shows the 10,000 requests in the container of the executor, and the 12 carrier threads in `ForkJoinPool-1`. The second block is the bad day in three lines. 9,980 requests wait for a permit, 20 are in the safety call, and `main` sleeps. So the bulkhead works, and the safety service is the fault.

The file had 14.9 MB for the 10,000 threads. Nobody reads it line by line, and the two commands make it short.

Next action: run the box below, and take the two dumps in a second terminal."""

ENTRY = [("virtual: true", "a virtual thread", "sky"), ("name: request-0", "which request", "sky"),
         ("state: WAITING", "it waits", "stone"), ("parkBlocker: CountDownLatch", "the object that it waits for", "butter"),
         ("stack: CountDownLatch.await", "the call that waits", "lilac"), ("handle, line 23", "the first frame of your code", "acc")]
def entry(wide):
    label = ("One entry of the dump as a card with six parts. " + " ".join(f"{a}: {b}." for a, b, _ in ENTRY))
    s = Svg(700, 296, label) if wide else Svg(340, 356, label)
    if wide:
        s.rect(64, 6, 320, 284, "card", rx=8)
        for i, (part, note, hue) in enumerate(ENTRY):
            y = 16 + i * 45
            s.card(76, y, 296, 38, part, hue)
            s.line(390, y + 19, 432, y + 19, "ln-b")
            s.text(442, y + 24, note, "lbl" if hue == "acc" else "cap", "start")
        return s.svg()
    for i, (part, note, hue) in enumerate(ENTRY):
        s.card(20, 4 + i * 59, 300, 50, part, hue, sub=note)
    return s.svg()

FIG5 = figure("One entry says who waits, for what, and in which line of your code",
              "The parts of the entry of `request-0`, in the order of the file, and what each part tells you.",
              entry(True), entry(False),
              "From one JSON dump on the test Mac with JDK 25. The accent is the frame that the second command of this part uses to group the stacks.")

# ------------------------------------------------------------------ code of the other blocks
HANDLE_JAVA = '''Reply handle(Transfer t) throws InterruptedException, ExecutionException {
    Verdict verdict = screening.screen(t);                       // 1. the two checks, one deadline
    if (verdict == Verdict.DECLINED) return new Reply(t.id(), Status.DECLINED, false);
    if (verdict == Verdict.TIMED_OUT) return new Reply(t.id(), Status.TIMED_OUT, false);
    Outcome outcome;
    try {
        outcome = ledger.submit(t).get();                        // 2. no time limit: the money can move
    } catch (RejectedExecutionException e) {
        return new Reply(t.id(), Status.BUSY, false);            // 3. the ledger pool is full
    }
    Status status = outcome == Outcome.APPLIED ? Status.APPLIED : Status.INSUFFICIENT_FUNDS;
    return new Reply(t.id(), status, verdict == Verdict.LET_THROUGH);
}'''
HANDLE_KT = same_as(f"{lab}/solution/{PK}/TransferServer.kt", '''fun handle(t: Transfer): Reply {
    val verdict = screening.screen(t)                        // 1. the two checks, one deadline
    if (verdict == Verdict.DECLINED) return Reply(t.id(), Status.DECLINED)
    if (verdict == Verdict.TIMED_OUT) return Reply(t.id(), Status.TIMED_OUT)
    val outcome = try {
        ledger.submit(t).get()                               // 2. no time limit: the money can move
    } catch (e: RejectedExecutionException) {
        return Reply(t.id(), Status.BUSY)                    // 3. the ledger pool is full
    }
    val status = if (outcome == Outcome.APPLIED) Status.APPLIED else Status.INSUFFICIENT_FUNDS
    return Reply(t.id(), status, letThrough = verdict == Verdict.LET_THROUGH)
}''')
BAD_JAVA = '''private final ExecutorService checkPool = Executors.newFixedThreadPool(20);   // "the bulkhead"

Verdict screen(Transfer t) throws Exception {
    Future<Boolean> safety = checkPool.submit(() -> safetyClient.passes(t));
    Future<Boolean> limits = checkPool.submit(() -> limitsClient.passes(t));
    try {
        return safety.get(300, TimeUnit.MILLISECONDS) && limits.get(300, TimeUnit.MILLISECONDS)
                ? Verdict.APPROVED : Verdict.DECLINED;
    } catch (TimeoutException e) {
        return Verdict.LET_THROUGH;
    }
}'''
BAD_KT = '''private val checkPool = Executors.newFixedThreadPool(20)          // "the bulkhead"

fun screen(t: Transfer): Verdict {
    val safety = checkPool.submit(Callable { safetyClient.passes(t) })
    val limits = checkPool.submit(Callable { limitsClient.passes(t) })
    return try {
        if (safety.get(300, TimeUnit.MILLISECONDS) && limits.get(300, TimeUnit.MILLISECONDS)) Verdict.APPROVED
        else Verdict.DECLINED
    } catch (e: TimeoutException) {
        Verdict.LET_THROUGH
    }
}'''
SCREEN_JAVA = '''Verdict screen(Transfer t) throws InterruptedException {
    long deadline = System.nanoTime() + budget.toNanos();                // 1. one deadline for the two checks
    ExecutorService perTask = Executors.newVirtualThreadPerTaskExecutor();
    try {
        CompletionService<Boolean> done = new ExecutorCompletionService<>(perTask);
        done.submit(() -> safetyBulkhead.call(deadline - System.nanoTime(), () -> safety.passes(t)));   // 2. start the two
        done.submit(() -> limits.passes(t));
        for (int i = 0; i < 2; i++) {
            Future<Boolean> next = done.poll(deadline - System.nanoTime(), TimeUnit.NANOSECONDS);
            if (next == null) return fallback(t);                        // 3. the deadline: the fallback
            try {
                if (!next.get()) return Verdict.DECLINED;                // 4. a check said no
            } catch (ExecutionException e) {
                if (e.getCause() instanceof TimeoutException) return fallback(t);   // no permit in time
                return Verdict.DECLINED;                                 // 4. a check failed
            }
        }
        return Verdict.APPROVED;
    } finally {
        perTask.shutdownNow();                                           // 5. interrupt the check that still runs
        perTask.close();                                                 //    and wait for its thread
    }
}'''
SCREEN_KT = same_as(f"{lab}/solution/{PK}/Screening.kt", '''fun screen(t: Transfer): Verdict {
    val deadline = System.nanoTime() + budget.toNanos()                 // 1. one deadline for the two checks
    val perTask = Executors.newVirtualThreadPerTaskExecutor()
    try {
        val done = ExecutorCompletionService<Boolean>(perTask)
        done.submit { safetyBulkhead.call(deadline - System.nanoTime()) { safety.passes(t) } }   // 2. start the two
        done.submit { limits.passes(t) }
        repeat(2) {
            val next = done.poll(deadline - System.nanoTime(), TimeUnit.NANOSECONDS)
                ?: return fallback(t)                                    // 3. the deadline: the fallback
            val passed = try {
                next.get()
            } catch (e: ExecutionException) {
                if (e.cause is TimeoutException) return fallback(t)      //    no permit in time
                return Verdict.DECLINED                                  // 4. a check failed
            }
            if (!passed) return Verdict.DECLINED                         // 4. a check said no
        }
        return Verdict.APPROVED
    } finally {
        perTask.shutdownNow()                                            // 5. interrupt the check that still runs
        perTask.close()                                                  //    and wait for its thread
    }
}''')
DRILL_JAVA = '''Boolean firstNoWins(List<Callable<Boolean>> checks, Duration budget) throws InterruptedException {
    long deadline = System.nanoTime() + budget.toNanos();            // 1. one deadline
    ExecutorService perTask = Executors.newVirtualThreadPerTaskExecutor();
    try {
        CompletionService<Boolean> done = new ExecutorCompletionService<>(perTask);
        for (Callable<Boolean> check : checks) done.submit(check);   // 2. start them all
        for (int i = 0; i < checks.size(); i++) {
            Future<Boolean> next = done.poll(deadline - System.nanoTime(), TimeUnit.NANOSECONDS);
            if (next == null) return null;                           // 3. the time is over
            boolean ok;
            try { ok = next.get(); } catch (ExecutionException e) { ok = false; }
            if (!ok) return false;                                   // 4. the first no decides
        }
        return true;
    } finally {
        perTask.shutdownNow();                                       // 5. stop the others
        perTask.close();                                             //    and wait for their threads
    }
}'''
DRILL_KT = '''fun firstNoWins(checks: List<() -> Boolean>, budget: Duration): Boolean? {
    val deadline = System.nanoTime() + budget.toNanos()            // 1. one deadline
    val perTask = Executors.newVirtualThreadPerTaskExecutor()
    try {
        val done = ExecutorCompletionService<Boolean>(perTask)
        checks.forEach { check -> done.submit { check() } }         // 2. start them all
        repeat(checks.size) {
            val next = done.poll(deadline - System.nanoTime(), TimeUnit.NANOSECONDS)
                ?: return null                                      // 3. the time is over
            val ok = try { next.get() } catch (e: ExecutionException) { false }
            if (!ok) return false                                   // 4. the first no decides
        }
        return true
    } finally {
        perTask.shutdownNow()                                       // 5. stop the others
        perTask.close()                                             //    and wait for their threads
    }
}'''
STS_JAVA = '''// JDK 25, preview: javac --release 25 --enable-preview, and java --enable-preview
Verdict screen(Transfer t) throws InterruptedException {
    try (var scope = StructuredTaskScope.open(Joiner.<Boolean>awaitAllSuccessfulOrThrow(),
            cf -> cf.withTimeout(budget))) {                    // 1. one deadline for the scope
        scope.fork(() -> {                                      // 2. a fork for each check
            if (!safetyBulkhead.call(budget.toNanos(), () -> safety.passes(t))) throw new Declined();
            return true;
        });
        scope.fork(() -> {
            if (!limits.passes(t)) throw new Declined();
            return true;
        });
        scope.join();                                           // 3. the first failure cancels the other fork
        return Verdict.APPROVED;
    } catch (StructuredTaskScope.TimeoutException e) {
        return fallback(t);                                     // 4. the scope cancelled the two forks
    } catch (StructuredTaskScope.FailedException e) {
        return e.getCause() instanceof TimeoutException ? fallback(t) : Verdict.DECLINED;
    }
}'''
STS_KT = '''// JDK 25, preview: run with java --enable-preview
fun screen(t: Transfer): Verdict = try {
    StructuredTaskScope.open(Joiner.awaitAllSuccessfulOrThrow<Boolean>()) { cf ->
        cf.withTimeout(budget)                                  // 1. one deadline for the scope
    }.use { scope ->
        scope.fork(Callable {                                   // 2. a fork for each check
            if (!safetyBulkhead.call(budget.toNanos()) { safety.passes(t) }) throw Declined()
            true
        })
        scope.fork(Callable {
            if (!limits.passes(t)) throw Declined()
            true
        })
        scope.join()                                            // 3. the first failure cancels the other fork
        Verdict.APPROVED
    }
} catch (e: StructuredTaskScope.TimeoutException) {
    fallback(t)                                                 // 4. the scope cancelled the two forks
} catch (e: StructuredTaskScope.FailedException) {
    if (e.cause is TimeoutException) fallback(t) else Verdict.DECLINED
}'''
DEEPER = f"""This ledger is one process with its state in memory. A version for production adds these things, in the order of their value:

- State that lasts. The balances and the journal go into a database. It has row locks in account id order, a `CHECK (balance >= 0)` rule, and a unique key on the transfer id.
- The same answer for a repeated request. Store the outcome of each transfer by its id. A client that tries again after `BUSY` then gets the first answer, and not a second transfer. This property has the name idempotence.
- A number for each limit. Record the permits in use, the wait for a permit, and the count of the fallback. Record the size and the rejections of the ledger queue, and the time of a journal write.
- A circuit breaker in front of the safety service. It stops the calls to a service that fails again and again, so a request goes to the fallback at once.
- Load tests with real response times, and a test where the safety service gives no answer.

A request id for the log lines can go into a scoped value, which the lesson on structured concurrency showed.

`StructuredTaskScope` is the class of the JDK for the job of `screen`. It is a preview API in JDK 25 (JEP 505), so the labs do not use it. This is the same screening with a scope:

{pair(STS_JAVA, STS_KT)}

A no is an exception here (`Declined` is a small class of your own). This joiner stops at the first failure, and not at a value. `close()` of the scope cancels each fork and waits for it, which the `finally` block of the lab does by hand. The two versions compiled and ran on JDK 25 with the lab classes, with the option `--enable-preview`."""

# ------------------------------------------------------------------ the record
L = {
 "id": "cap1-03",
 "format": 2,
 "title": "Serve it with virtual threads",
 "minutes": 80,
 "goal": "By the end, you can serve the ledger with one virtual thread for each request. You can put a limit and a deadline on a slow service. You can stop two checks at the first no, read a JSON dump of 10,000 parked threads, and defend the design in a review.",
 "before": [
  {"id": "vt-03", "idea": "One shared `Semaphore` limits the callers of one resource, and each task gets its own new virtual thread."},
  {"id": "vt-06", "idea": "An old thread pool also kept each service at a fixed number of callers, so a move to virtual threads must write that limit down."},
  {"id": "exec-04", "idea": "A time limit on `get()` ends the wait and not the task, and `cancel(true)` sends the task an interrupt."}
 ],
 "warmup": {
  "q": "A safety service is slow for 1 second and then healthy again. A bulkhead of 20 permits is in front of it, and each request gives up after 300 ms. The demo sends 1,200 requests in 3 seconds. In one form, a request interrupts its safety call when it gives up. In the second form, it only stops waiting. How many requests are approved in each form on the test Mac?",
  "options": ["About 800 in each form, because the service is slow for one third of the time",
              "About 1,000 with the interrupt, and about 670 with no interrupt",
              "About 670 with the interrupt, and about 1,000 with no interrupt",
              "All 1,200 in each form, because the time limit protects each request"],
  "answer": 1,
  "why": "On the test Mac, three runs of `SafetyOutageDemoJava recover` approved 972 to 1,004 requests with the interrupt, and 664 to 680 with no interrupt. A time limit ends the wait, and not the work. The abandoned calls of the first second held the 20 permits for 2 seconds, so later requests got no permit for a healthy service. Your numbers will be different."
 },
 "sections": [
  {"h": "One request, one virtual thread, and a limit on each resource", "body": S0, "figure": FIG0,
   "refs": [{"title": "JEP 444: Virtual Threads", "url": "https://openjdk.org/jeps/444", "kind": "docs"}],
   "try": {"title": "Do the arithmetic of the limits", "minutes": 2,
    "steps": ["A service gets 2,000 requests a second, and one request takes 150 ms. Write the number of requests in progress.",
              "A bulkhead has 20 permits, and a safety call takes 20 ms. Write the number of calls that it can pass in a second.",
              "Write the number of permits that 2,000 safety calls a second need."],
    "expect": "The first answer is 300 requests in progress, from 2,000 x 0.150 seconds. The second answer is 1,000 calls a second at most, from 20 permits / 0.020 seconds. The third answer is 40 permits, from 2,000 x 0.020 seconds. That number is good only if the safety service accepts 40 callers at the same moment."}},
  {"h": "One shared semaphore in front of the slow service", "body": S1, "figure": FIG1,
   "refs": [{"title": "Semaphore (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/concurrent/Semaphore.html", "kind": "docs"}],
   "try": {"title": "Give the safety service a bad day", "minutes": 4,
    "steps": ["Read `SafetyOutageDemoJava`, and write the largest number of safety calls in progress that you expect on a normal day.",
              "Run the command of the box from the `labs` folder.",
              "Add `-Pargs=outage` to the command, and run it again. Each safety call then takes 2 seconds."],
    "code": jv("SafetyOutageDemo"),
    "expect": "On a normal day, all 1,200 requests are approved, and the demo printed `most safety calls in flight: 12` in nine runs on the test Mac. Little's law gives a mean of 400 x 0.020 = 8. On the bad day, the line says 20, and no request is approved. In nine runs, 280 to 318 requests were let through, and the others timed out. The slowest reply took 306 to 366 ms. The Kotlin twin printed 12, and then 20 with 309 let through."}},
  {"h": "One deadline, a fallback, and an interrupt", "body": S2, "figure": FIG2,
   "try": {"title": "Leave out the interrupt, and count the approved requests", "minutes": 4,
    "steps": ["Add `-Pargs=recover` to the command of the box, and run it. The safety service is slow in the first second only.",
              "Write the number of approved requests that you expect with no interrupt at the deadline.",
              "Run it with `-Pargs='recover nocancel'`, and compare the first line and the last line of the two runs."],
    "code": jv("SafetyOutageDemo"),
    "expect": "On the test Mac, three runs with the interrupt approved 972 to 1,004 of 1,200 requests, and all 1,200 safety calls got a permit. With `nocancel`, three runs approved 664 to 680, and only 700 to 708 calls got a permit. The slowest reply stayed at 304 to 312 ms in the two forms, so a client does not see the fault as a slow answer. The Kotlin twin approved 972 and 679. Your counts will be different."}},
  {"h": "Two checks at the same time, and the first no decides", "body": S3, "figure": FIG3,
   "refs": [{"title": "ExecutorCompletionService (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/concurrent/ExecutorCompletionService.html", "kind": "docs"}],
   "try": {"title": "Collect in submit order, then fail fast", "minutes": 3,
    "steps": ["Read `FailFastDemoJava`. The safety check says yes after 500 ms, and the limits check says no after 10 ms.",
              "Write the time at which each half prints its verdict.",
              "Run the command of the box, and find the line `safety check interrupted`."],
    "code": jv("FailFastDemo"),
    "expect": "The first half prints its verdict after the safety check answers. On the test Mac, that was 568 to 587 ms in three runs, and 625 to 884 ms on a busy computer. The second half printed `declined` after 12 to 16 ms, and `safety check interrupted` 1 or 2 ms later. The Kotlin twin printed 600 ms and 16 ms. Your times will be different."}},
  {"h": "No slow work under an account lock", "body": S4, "figure": FIG4,
   "refs": [{"title": "JEP 491: Synchronize Virtual Threads without Pinning", "url": "https://openjdk.org/jeps/491", "kind": "docs"}],
   "try": {"title": "Move the journal write out of the lock", "minutes": 4,
    "steps": ["Read `LockScopeDemoJava`, and write the two columns that you expect for each of the three rows.",
              "Run the command of the box, and compare.",
              "Say why the second row is slow when no thread is pinned.",
              "If JDK 21 is on your computer, run the same class with it: `<jdk21>/bin/java -cp ledger/build/classes/java/demo workbench.ledger.l03.demo.LockScopeDemoJava`."],
    "code": jv("LockScopeDemo"),
    "expect": "On the test Mac with JDK 25, the first two rows took 421 to 443 ms in three runs. The third row took 21 to 23 ms. The gap was 15 ms in each row. In the second row, 20 payments wait for one lock, and each one holds it for 20 ms. On JDK 21, the first row had a gap of 511 to 549 ms. The Kotlin twin gave 441, 444 and 21 ms on JDK 25."}},
  {"h": "10,000 parked threads in one JSON dump", "body": S5, "figure": FIG5,
   "refs": [{"title": "The jcmd command (JDK 25): Thread.dump_to_file", "url": "https://docs.oracle.com/en/java/javase/25/docs/specs/man/jcmd.html", "kind": "docs"}],
   "try": {"title": "Dump 10,000 parked requests", "minutes": 6,
    "steps": ["Add `-Pargs=60` to the command of the box, and run it. The demo prints its process id, and the requests stay parked for 60 seconds.",
              "In a second terminal, run `jcmd <pid> Thread.print`, and search the output for `request-`.",
              "Run `jcmd <pid> Thread.dump_to_file -format=json /tmp/requests.json`.",
              "Run the two `jq` commands of this part. With no `jq`, run `grep -c 'Semaphore.acquire' /tmp/requests.json`."],
    "code": jv("ParkedRequestsDemo"),
    "expect": "`Thread.print` shows no `request-` thread: on the test Mac it listed 33 threads, with 12 carrier threads `ForkJoinPool-1-worker-1` to `-12`. The JSON file had 14.9 MB. The first `jq` command printed 10,000 threads for the `ThreadPerTaskExecutor`, 12 for `ForkJoinPool-1` and 8 for `<root>`. The second one printed 9,980 at `Semaphore.acquire`, 20 at `CountDownLatch.await` and 1 at `Thread.sleep`. The `grep` command printed 9980, and the Kotlin twin gave the same counts. Your number of carrier threads is the number of your cores."}}
 ],
 "analogy": "A clinic gives each patient a slip with a number, and slips cost nothing. The laboratory has 20 chairs, and the pharmacy has one counter with a short line. Each patient also has a card with one end time for all tests. So the limits are on the chairs and on the counter, and not on the slips. The picture breaks at the end time: a patient who gives up stands up, and the chair is free. A call that your code gives up stays on its chair until the code interrupts it.",
 "in_your_world": "In Spring Boot, the property `spring.threads.virtual.enabled` puts each request on a virtual thread. The [Spring Boot reference](https://docs.spring.io/spring-boot/appendix/application-properties/index.html) says that `server.tomcat.threads.max` then has no effect. So the limit of 200 request threads is gone, and each service behind your code can get all requests at the same moment. Before you set the property, list the resources that a request uses: the database, each service that you call, and each pool. Give each one a number of permits and a deadline.",
 "mistake": "The usual mistake is a time limit with no cancel. The code catches the `TimeoutException`, answers the client, and does nothing else. The abandoned call runs on, and it holds its permit. On the test Mac, the demo with this mistake approved 664 to 680 of 1,200 requests after a slow second of the safety service. With the interrupt, it approved 972 to 1,004. Search your code for `get(` with a time limit, and check what stops the work after the wait ends.",
 "compare": {
  "title": "The handler of one request, in Java and Kotlin",
  "java": {"title": "TransferServer.java", "src": HANDLE_JAVA},
  "kotlin": {"title": "TransferServer.kt", "src": HANDLE_KT},
  "note": "The lab file is Kotlin, and the ledger under it is the Java code of the lesson on the pool, in the same package. Kotlin has no checked exceptions, so `get()` needs no `throws` clause. A `try` is an expression in Kotlin, so `val outcome = try {{ ... }}` replaces the Java variable that the `try` block assigns. The default argument `letThrough = false` saves the third argument of the Java constructor. The accessor of a Java record, such as `t.id()`, is a usual method call in Kotlin. The Java version compiled and ran with the lab classes on the test Mac.".replace("{{", "{").replace("}}", "}")
 },
 "worked": {
  "title": "Review a screening that passes the test of a quiet day",
  "steps": [
   {"say": "A colleague wrote this first version of the screening. It passes a test where the two checks answer in 20 ms. Find the faults for a safety service that takes 2 seconds, and for a limits check that says no.",
    "code": BAD_JAVA, "lang": "java", "alt_lang": "kotlin", "alt_code": BAD_KT},
   {"say": "The code has five faults. The pool limits the full task, so limits checks wait in its queue behind stuck safety calls. Two time limits of 300 ms in sequence permit 600 ms. A fast no from the limits check waits for the safety answer. After a time limit nothing is cancelled, so the abandoned calls keep the 20 pool threads. Each time limit lets the transfer through, also a large one.", "code": "", "lang": ""},
   {"say": "The repair is `screen` of the lab, and each number in its comments answers one fault. One deadline (1). The safety call alone behind a shared bulkhead, with the time that is left (2). A fallback that lets only small amounts through (3). The order of completion and an early return (4). `shutdownNow()` and `close()`, so no thread lives longer than the request (5).",
    "code": SCREEN_JAVA, "lang": "java", "alt_lang": "kotlin", "alt_code": SCREEN_KT},
   {"say": "Check the repair with the lab tests. A no from one check declines at once and interrupts the other check. At the deadline, a small transfer is let through and a large one times out. A full bulkhead gives the fallback with no call to the safety service. The largest test sends 10,000 requests through a bulkhead of 50 permits, and it never counts more than 50 safety calls. On the test Mac, the solution passed all ten tests in two runs.", "code": "", "lang": ""}
  ]
 },
 "lab": {
  "title": "Serve the ledger: a virtual thread for each request, a bulkhead, a deadline",
  "minutes": 15,
  "files": [f"{lab}/main/{PK}/Bulkhead.kt", f"{lab}/main/{PK}/Screening.kt", f"{lab}/main/{PK}/TransferServer.kt",
            f"{lab}/main/java/workbench/ledger/l03/LedgerService.java"],
  "run": "./gradlew :ledger:test --tests 'workbench.ledger.l03.*'",
  "steps": [
   "Run the tests one time: on the test Mac, all ten failed before the work. This lab is in Kotlin, and the ledger under it is Java. Read `TransferServer.handle`, which is complete.",
   "Write `Bulkhead.call`: `tryAcquire` with the wait before the `try`, a `TimeoutException` when it returns `false`, and `release()` in `finally`.",
   "Write `Screening.screen` in the steps of its comment. It needs one deadline, an `ExecutorCompletionService` on a new virtual thread executor, and two calls of `poll`.",
   "End `screen` with `shutdownNow()` and `close()` in a `finally` block. Then write `TransferServer.serveAll`: submit each request before the first `get()`.",
   "Run the tests three times. The largest test sends 10,000 requests, and it replays each `APPLIED` reply on the opening balances."
  ],
  "hints": [
   "A `return` in `repeat { }` returns from `screen`, because `repeat` is an inline function. `?: return fallback(t)` after `poll` handles the deadline in one line.",
   "If a fail-fast test stops at its time limit, your code waits for the two checks. Take each `Future` from `poll`, and not from `submit`.",
   "If a test reports hundreds of new platform threads, your code uses a pool. `Executors.newVirtualThreadPerTaskExecutor()` starts one new virtual thread for each task."
  ],
  "done_when": "All ten tests in `TransferServerTest` pass in three runs in sequence."
 },
 "drill": {
  "title": "Write the fan-out that stops at the first no from memory",
  "minutes": 5,
  "prompt": "Close this page and the lab, and write `Boolean firstNoWins(List<Callable<Boolean>> checks, Duration budget)` in an empty file. In Kotlin, the signature is `fun firstNoWins(checks: List<() -> Boolean>, budget: Duration): Boolean?`. Each check runs on its own virtual thread. The method returns `false` at the first `false` or exception, `true` when all checks pass, and `null` when the budget ends first. No check runs after the method returns. Then compare your code with the answer.",
  "answer": {"lang": "java", "src": DRILL_JAVA, "alt": {"lang": "kotlin", "src": DRILL_KT}}
 },
 "recap": [
  "Give each request a new virtual thread, and put each limit on a resource: permits for a slow service, a bounded pool for the ledger.",
  "A bulkhead is one shared `Semaphore`. Its wait has a limit, and its `finally` block gives the permit back on each path.",
  "Compute one deadline for each request, and use the time that is left for each wait. A business rule decides at the deadline.",
  "A time limit ends the wait and not the work. Interrupt the call that you give up: the demo approved about 1,000 requests in place of about 670.",
  "Take the answers of checks in the order of completion, stop at the first no, and wait until each thread ends.",
  "Keep each wait out of an account lock, and read a JSON dump in groups: 9,980 at the permit, 20 in the call."
 ],
 "quiz": [
  {"q": "A colleague moves `val permits = Semaphore(20)` from the safety client into `handle()`, so each request makes its own semaphore. A burst of 5,000 requests arrives. How many calls does the safety service get at the same moment?",
   "options": ["20, because each semaphore has 20 permits",
               "Up to 5,000, because no two requests share a semaphore",
               "100,000, because 5,000 semaphores have 20 permits each",
               "None, because `acquire` blocks on a new semaphore"],
   "answer": 1,
   "why": "A semaphore limits only the threads that share it. Each request takes one permit of its own semaphore, and nothing makes it wait. The limit works when one object is in front of the resource and each request uses that object.",
   "from": "vt-03"},
  {"q": "`call.get(300, MILLISECONDS)` throws a `TimeoutException`. The request answers the client with the fallback, and the code does nothing else. What does the safety call do now?",
   "options": ["It ends, because `get` cancels a task after a time limit",
               "It ends when the virtual thread of the request ends",
               "It waits for a permit, which the request gave back",
               "It runs on, and it holds its permit until the service answers"],
   "answer": 3,
   "why": "A time limit on `get()` ends the wait of the caller, and the task runs on. In the demo on the test Mac, the calls with no interrupt held the 20 permits for 2 seconds. Only 664 to 680 of 1,200 requests were approved. `cancel(true)` sends the interrupt that ends the call.",
   "from": "exec-04"},
  {"q": "A server has 10,000 requests parked on virtual threads. You run `jcmd <pid> Thread.print`, and no request thread is in the output. Why?",
   "options": ["`Thread.print` lists platform threads, and not virtual threads",
               "The requests ended before the command ran, so the output has no thread of them",
               "A parked virtual thread has no stack, so no command can print it",
               "The option `-l` is necessary for threads that wait for a semaphore"],
   "answer": 0,
   "why": "On the test Mac, `Thread.print` listed 33 platform threads, with the 12 carrier threads, and no request. A parked virtual thread keeps its stack on the heap. `jcmd <pid> Thread.dump_to_file -format=json` listed all 10,000, with the object that each one waits for.",
   "from": "vt-02"},
  {"q": "On JDK 25, a payment takes the `ReentrantLock` of a shop account, writes the journal for 20 ms, and adds the amount. Twenty payments for one shop take more than 400 ms. No thread is pinned. What is the cause?",
   "options": ["The 20 virtual threads share one carrier thread, so they cannot run together",
               "`ReentrantLock` is slower than `synchronized` on JDK 25",
               "Each payment holds the lock for the 20 ms of the write, so they go one at a time",
               "The journal can do only one write at a time"],
   "answer": 2,
   "why": "The lock is held for the full write, so 20 payments need 20 x 20 ms. On the test Mac, this took 421 to 443 ms with each lock type. With the write before the lock, the 20 writes wait at the same time, and the demo took 21 to 23 ms."},
  {"q": "Why does `TransferServer.handle` call `ledger.submit(t).get()` with no time limit?",
   "options": ["A time limit there ends only the wait, and the transfer still moves the money",
               "The ledger pool is fast, so its queue never makes a request wait",
               "A virtual thread cannot use `get` with a time limit, because it has no carrier thread while it waits",
               "The deadline of the request already covers this wait, so a second limit adds nothing"],
   "answer": 0,
   "why": "After the pool accepts a transfer, a task writes the journal and applies it. A request that gives up tells its client \"timed out\" for a transfer that moved the money. The limit of this wait is the bounded queue of the pool: a full pool refuses the transfer at once, and the reply is `BUSY`.",
   "from": "cap1-02"}
 ],
 "flashcards": [
  {"front": "Threads are cheap with virtual threads. Where do the limits go?", "back": "On each resource that a request uses: permits for a slow service, a bounded pool for the ledger, and one deadline for the request."},
  {"front": "What are the three steps of `Bulkhead.call`?", "back": "`tryAcquire` with a wait limit, before the `try`. Run only the slow call with the permit. `release()` in `finally`."},
  {"front": "A request stops waiting at its deadline. What must it also do?", "back": "Interrupt the call with `cancel(true)`. With no interrupt, the call runs on and holds its permit."},
  {"front": "How do you collect two checks so that a no arrives at once?", "back": "With an `ExecutorCompletionService`: take each `Future` in the order of completion, return at the first no, then `shutdownNow()` and `close()`."},
  {"front": "What may code do while it holds an account lock?", "back": "Read and write the accounts, and nothing else. A wait in the lock makes each other payment for that account wait in a line."},
  {"front": "Which command lists parked virtual threads?", "back": "`jcmd <pid> Thread.dump_to_file -format=json <file>`. `Thread.print` lists only platform threads."},
  {"front": "Why does the ledger pool stay a pool of platform threads?", "back": "It is a limit, and not a way to save threads: it has a bounded queue and a rejection rule around the journal."}
 ],
 "terms": [
  {"term": "Virtual thread", "plain": "A thread that the JVM schedules. It releases its carrier thread while it waits, so a program can have thousands of them."},
  {"term": "Carrier thread", "plain": "A platform thread that runs virtual threads, one at a time. The test Mac has 12 of them."},
  {"term": "Bulkhead", "plain": "A limit on the calls that are in one slow service at the same moment. In the lab, a shared `Semaphore`."},
  {"term": "Deadline", "plain": "One moment at which a request stops waiting. Each wait in the request uses the time that is left."},
  {"term": "Fallback", "plain": "The rule for a request that got no answer in time. In this bank, a small amount goes through, and a large one gets \"try again\"."},
  {"term": "Fail fast", "plain": "Stop all the work of a request at the first failure, and do not wait for the other answers."},
  {"term": "Pinning", "plain": "A virtual thread that keeps its carrier thread while it waits, so no other virtual thread can use that carrier."},
  {"term": "Thread container", "plain": "A group of threads in a JSON thread dump, named after the thing that started them, such as an executor."}
 ],
 "explain_back": {
  "prompt": "Design review. A reviewer who doubts each choice read the three lessons of the ledger, and asks: \"Why virtual threads and a thread pool in one program? Why 20 safety permits, and not 200? What does the money do when the safety service is down, when the process stops, and when two copies of the process run?\" Defend the design, and say what it does not handle.",
  "answer": "A request waits for most of its time, so it gets a virtual thread: it is cheap, and the code stays simple. The ledger pool is a limit, and not a way to save threads. Its bounded queue and its rejection rule protect the journal. The 20 permits are what the safety service agreed to, and 20 calls of 20 ms pass 1,000 a second, which is enough for 400.\n\nWith the safety service down, each request answers near its deadline: 306 to 320 ms in the demo. A small amount goes through, and a large one gets \"try again\". Money moves only in `apply`, under the two locks, after the journal write. When the process stops, the pool finishes what it can in a fixed time, and it hands back the transfers that did not start. Two copies are not handled: each process has its own balances and locks. That needs a database with row locks and a unique transfer id."
 },
 "deeper": {"minutes": 10, "body": DEEPER},
 "sources": [
  {"title": "JEP 444: Virtual Threads", "url": "https://openjdk.org/jeps/444"},
  {"title": "JEP 491: Synchronize Virtual Threads without Pinning", "url": "https://openjdk.org/jeps/491"},
  {"title": "JEP 505: Structured Concurrency (Fifth Preview)", "url": "https://openjdk.org/jeps/505"},
  {"title": "Semaphore (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/concurrent/Semaphore.html"},
  {"title": "The jcmd command (JDK 25)", "url": "https://docs.oracle.com/en/java/javase/25/docs/specs/man/jcmd.html"}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/cap103_stage.py)
from cap103_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/cap1-03.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
