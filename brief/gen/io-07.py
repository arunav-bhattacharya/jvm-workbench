"""Lesson io-07, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/io-07.py

Each number in this lesson comes from a run on the test Mac (Apple M2 Max, 12 cores, macOS 27.0.1,
OpenJDK 25.0.5, Jetty 12.1.14). The runs are listed in brief/retrofit/io-07.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, figure, iso

lab = "labs/nio/src"
P = "java/workbench/nio/l07"
K = "kotlin/workbench/nio/l07"
read = lambda p: (ROOT / p).read_text()
demo = lambda name: f"./gradlew -q :nio:demo -Pmain=workbench.nio.l07.{name} --offline"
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
def has(path, *lines):
    """Stop when a line that the text shows is not in the lab file."""
    src = read(f"{lab}/{path}")
    for line in lines:
        assert line in src, (path, line)
def cut(path, first):
    """The block of a lab file from the line that starts with `first` to the `}` at the same indent, with no indent."""
    lines = read(f"{lab}/{path}").split("\n")
    i = next(n for n, l in enumerate(lines) if l.strip().startswith(first))
    pad = len(lines[i]) - len(lines[i].lstrip())
    j = next(n for n in range(i + 1, len(lines)) if lines[n] == " " * pad + "}")
    return "\n".join(l[pad:] for l in lines[i:j + 1])

DOCS = "https://raw.githubusercontent.com/jetty/jetty.project/jetty-12.1.14/documentation/jetty/modules/programming-guide/pages"
THREADS, HTTP, IO, MIG = f"{DOCS}/arch/threads.adoc", f"{DOCS}/server/http.adoc", f"{DOCS}/arch/io.adoc", f"{DOCS}/migration/11-to-12.adoc"
SRC = "https://raw.githubusercontent.com/jetty/jetty.project/jetty-12.1.14/jetty-core"
AES = f"{SRC}/jetty-util/src/main/java/org/eclipse/jetty/util/thread/strategy/AdaptiveExecutionStrategy.java"
SEL = f"{SRC}/jetty-io/src/main/java/org/eclipse/jetty/io/SelectorManager.java"

# ------------------------------------------------------------------ part 1
START_J = """Server server = new Server(pool);                  // one pool for acceptors, selectors and requests
ServerConnector connector = new ServerConnector(server);   // default acceptors and selectors
connector.setHost("127.0.0.1");
connector.setPort(0);
server.addConnector(connector);
server.setHandler(handler);
server.start();"""
START_K = """val server = Server(pool)                           // one pool for acceptors, selectors and requests
val connector = ServerConnector(server).apply { host = "127.0.0.1"; port = 0 }
server.addConnector(connector)
server.handler = desk
server.start()"""
has(f"solution/{P}/BranchServer.java", *START_J.split("\n"))
has(f"demo/{K}/JettyLoadDemo.kt", "    val server = Server(pool)", '    val connector = ServerConnector(server).apply { host = "127.0.0.1"; port = 0 }',
    "    server.addConnector(connector)", "    server.handler = desk", "    server.start()")
S0 = f"""Count the threads that a Jetty server takes before the first request arrives. They come out of the same pool that runs your handlers.

Jetty is a Java web server that programs often start inside their own process. The lab has Jetty 12.1.14. Jetty has its own select loops on `java.nio`, with no Netty below it. Its documentation describes three parts:

- A `Server` links a collection of connectors and a collection of handlers.
- A connector accepts connections and reads requests from them.
- A handler is your code. Threads from one `ThreadPool` do all the work.

This is the server of the lab, with one connector and one handler:

{pair(START_J, START_K)}

A `ServerConnector` uses two kinds of threads. An acceptor is a thread that accepts new TCP connections. A selector is a thread with a `java.nio` `Selector`: the select loop of lesson io-02. For each connection, an `EndPoint` reads and writes the bytes, and a `Connection` turns the bytes into requests.

`JettyThreadsDemo` starts a server with the default pool, and then with two smaller pools. On the test Mac (an Apple M2 Max with 12 cores, macOS and JDK 25), the first four lines were:

```text
cpus=12
QueuedThreadPool min=8 max=200 -> acceptors=1 selectors=6, threads started=8, leased=7
QueuedThreadPool min=8 max=64  -> acceptors=1 selectors=4, threads started=8, leased=5
QueuedThreadPool min=8 max=12  -> acceptors=1 selectors=1, threads started=8, leased=2
```

The default pool is a `QueuedThreadPool` with 8 to 200 threads. The connector leases one thread for the acceptor and one for each selector. A leased thread does not run handlers. The source of Jetty gives the number of selectors as `max(1, min(cpus / 2, maxThreads / 16))`, and the three lines fit: 6, 4 and 1.

The documentation gives three rules for the pool:

- Set `maxThreads` to the leased threads plus a generous number of threads for the handlers.
- Keep the queue of the pool unbounded. Jetty runs its own tasks there, and a rejected task can stop the server.
- To limit the load, use the `QoSHandler`. It limits the number of requests that run at the same moment.

Next action: run the box below, and write the number of selectors that you expect for each pool."""

ISO0 = iso("io-07", "branch")   # the scene is in brief/gen/iso/io-07.js
FIG0 = figure("A default Jetty server on 12 cores leased 7 threads of its pool: 1 acceptor and 6 selectors",
              "The post office of this lesson: the door, the wall of boxes with its watcher, the price desk and the staff room.",
              ISO0["svg"], ISO0["phone"],
              "`JettyThreadsDemo` on the test Mac printed `acceptors=1 selectors=6` and `leased=7` for the default pool of 8 to 200 threads. A pool of 12 threads gave 1 selector and 2 leased threads.",
              legend=ISO0["legend"])

# ------------------------------------------------------------------ part 2
ECHO_J = cut(f"demo/{P}/HandlerContractDemo.java", "static class Echo extends Handler.Abstract.NonBlocking {")
ECHO_K = cut(f"demo/{K}/HandlerContractDemo.kt", "private class KtEcho : Handler.Abstract.NonBlocking() {")
has(f"solution/{P}/EchoHandler.java", "Content.Source.asStringAsync(request,", "Response.writeError(request, response, callback, failure);")
S1 = f"""Complete the callback on each path of a handler that returns `true`. The return value and the callback are the contract of a Jetty 12 handler.

The method is `boolean handle(Request request, Response response, Callback callback)`. The migration guide of Jetty says that the `handle` of Jetty 11 was a blocking method with Servlet types. The method of Jetty 12 is asynchronous: it can return before the response is done. The contract has two parts:

- Return `true` to take the request. Then you must complete the callback: succeed it or fail it, in `handle` or later.
- Return `false` to refuse the request. If no handler takes it, Jetty sends the status 404.

A callback is the object that tells Jetty that the response is done. `Content.Sink.write(response, true, text, callback)` writes the last piece of the body and completes the callback. `HandlerContractDemo` has five handlers, and its client waits 1 second for each response. On the test Mac, it printed:

```text
true, callback complete in handle          -> 200 "written in handle on qtp-47", after 71 ms
false                                      -> 404, after 5 ms
true, callback complete 200 ms later       -> 200 "handle on qtp-59, written on ForkJoinPool.commonPool-worker-1", after 208 ms
true, callback never complete              -> no response: HttpTimeoutException, after 1,000 ms
true, body of a POST read with no block    -> 200 "echo: letter-42", after 3 ms
```

Look at the third line. `handle` returned at once on a pool thread, and a different thread wrote the response 200 ms later. No thread waited in between. The fourth handler returned `true` and did nothing more. Jetty sent no response, and the client stopped after its own limit of 1,000 ms.

The fifth handler reads the body of a request with no blocking call:

{pair(ECHO_J, ECHO_K)}

`asStringAsync` returns a future of the full body. `handle` returns `true` before the body is there. When the future completes, the code writes the answer or the error, and each of the two completes the callback.

The request is a `Content.Source`, and you can also read it in chunks. The documentation gives the rule: release each chunk that `read()` returns, and read to the last chunk or fail the source. A source that you leave half read can leak. A helper such as `asStringAsync` does this work.

Next action: run the box below, and write the five results that you expect."""

rows1 = [("true, callback complete in handle: status 200", 71, "71 ms", "mint"), ("false: status 404", 5, "5 ms", "stone"),
         ("true, callback complete 200 ms later: status 200", 208, "208 ms", "mint"), ("true, callback never complete: no response", 1000, "1,000 ms", "sky")]
rows1p = [("true, callback in handle: 200", 71, "71 ms", "mint"), ("false: 404", 5, "5 ms", "stone"),
          ("true, callback 200 ms later: 200", 208, "208 ms", "mint"), ("true, no callback: no response", 1000, "1,000 ms", "sky")]
aria1 = ("Bars: the time until the client had an answer, for four handlers. A handler that returns true and completes the callback in handle: "
         "status 200 after 71 ms. A handler that returns false: status 404 after 5 ms. A handler that returns true and completes the callback "
         "200 ms later: status 200 after 208 ms. A handler that returns true and never completes the callback: no response, and the client "
         "stopped after its limit of 1,000 ms.")
FIG1 = figure("A handler that returned true and never completed the callback gave no response in 1,000 ms",
              "The time until the client of `HandlerContractDemo` had an answer, in ms. The client waits 1,000 ms at the most.",
              bars(rows1, 1000, aria1, accent=3), bars(rows1p, 1000, aria1, accent=3, wide=False),
              "One run on the test Mac. In three runs: 56 to 79 ms, 3 to 5 ms, 208 to 213 ms, and 1,000 to 1,005 ms. The first bar is also the first request of the run. A fifth handler in the same run answered in 3 to 6 ms.")

# ------------------------------------------------------------------ part 3 (the video is on this part)
S2 = """Extend `Handler.Abstract` for code that can wait, and `Handler.Abstract.NonBlocking` only for code that never waits. Jetty reads this label, and it selects the thread from it.

When a selector finds a connection with data, it produces a task: read the request and call the handler. Which thread runs the task? The `AdaptiveExecutionStrategy` of Jetty decides for each task. The documentation names three modes:

- Produce-Consume (PC): the thread that produced the task runs it. No other thread is necessary, and the data is still in the cache of that CPU. But the next task waits until this one is done.
- Produce-Execute-Consume (PEC): the task goes to a different thread of the pool. No task waits behind it, but the documentation names a queue, more latency and a cold cache.
- Execute-Produce-Consume (EPC): the thread that produced the task runs it, and a second thread continues to produce. This needs a thread that is free at once. Jetty keeps reserved threads for that.

The label of the handler is its invocation type. A handler that extends `Handler.Abstract` has the type `BLOCKING`, and `Handler.Abstract.NonBlocking` gives `NON_BLOCKING`. The documentation gives the rule:

- A `NON_BLOCKING` task runs in PC mode.
- A `BLOCKING` task runs in EPC mode when a reserved thread is free, and in PEC mode when none is.

`StrategyDemo` lets each handler read the mode from its own stack trace, in five setups. On the test Mac, it printed:

```text
default pool, BLOCKING          -> qtp2131670196-36 :: AdaptiveExecutionStrategy.epcRunTask
default pool, NON_BLOCKING      -> qtp2106165633-48 :: AdaptiveExecutionStrategy.pcRunTask
reservedThreads=0, BLOCKING     -> qtp1052212904-64 :: no strategy frame: dispatched to the pool
reservedThreads=0, NON_BLOCKING -> qtp1201466784-67 :: AdaptiveExecutionStrategy.pcRunTask
virtual threads, BLOCKING       -> jetty-vt-1 :: VirtualThread.run
```

A `qtp` thread is a thread of the `QueuedThreadPool`. The blocking handler ran in EPC mode, and the non-blocking handler in PC mode. With no reserved thread, the blocking task went to the pool, so its stack has no frame of the strategy. The non-blocking task needed no reserved thread. The last line is for the last part of this lesson.

The documentation compares PC mode with the event loop of Netty. So Jetty is an event loop for a handler with the label `NON_BLOCKING`, and a thread pool for a handler with the label `BLOCKING`. A handler that contains other handlers usually gets its label from them.

Next action: run the box below, and write the mode of each of the five setups before you look."""

def modes(wide):
    label = ("The label of a handler and the mode that Jetty selects. NON_BLOCKING: Produce-Consume, the thread that found the task runs it. "
             "BLOCKING with a reserved thread free: Execute-Produce-Consume, the same thread runs it, and a reserved thread selects. "
             "BLOCKING with no reserved thread: Produce-Execute-Consume, a pool thread or a virtual thread runs it.")
    if wide:
        rows = [("NON_BLOCKING", "Produce-Consume", "the thread that found the task", "", "sky"),
                ("BLOCKING, a reserved thread is free", "Execute-Produce-Consume", "the same thread, a reserved one selects", "", "acc"),
                ("BLOCKING, no reserved thread", "Produce-Execute-Consume", "a pool thread or a virtual thread", "", "mint")]
        s = Svg(700, 3 * 50 + 2 * 12 + 8, label)
        for i, (lab_, mode, sub, hue, to) in enumerate(rows):
            y = 4 + i * 62
            s.card(10, y, 320, 50, lab_, hue)
            s.line(336, y + 25, 364, y + 25, "ln", head=True)
            s.card(370, y, 320, 50, mode, to, sub=sub)
        return s.svg()
    rows = [("NON_BLOCKING", "PC: the thread that found the task", "sky"), ("BLOCKING, a reserved thread is free", "EPC: the same thread runs the task", "acc"),
            ("BLOCKING, no reserved thread", "PEC: a pool thread or a virtual thread", "mint")]
    s = Svg(340, 3 * 50 + 2 * 12 + 8, label)
    for i, (lab_, sub, hue) in enumerate(rows):
        s.card(10, 4 + i * 62, 320, 50, lab_, hue, sub=sub)
    return s.svg()

FIG2 = figure("A blocking handler ran in EPC mode while a reserved thread was free, and in PEC mode with none",
              "The rule of the `AdaptiveExecutionStrategy`: the label of the handler, and the mode that runs its task.",
              modes(True), modes(False),
              "In `StrategyDemo` on the test Mac, the stack of the handler had `pcRunTask` for row 1 and `epcRunTask` for row 2. For row 3 it had no frame of the strategy, or the virtual thread `jetty-vt-1`.")

# ------------------------------------------------------------------ part 4
LABEL_J = """static class Honest extends Handler.Abstract {                 // the label BLOCKING
static class Wrong extends Handler.Abstract.NonBlocking {      // the label NON_BLOCKING, and the body still sleeps"""
LABEL_K = """private class KtHonest : Handler.Abstract() {                      // the label BLOCKING
private class KtWrong : Handler.Abstract.NonBlocking() {           // the label NON_BLOCKING, and the body still sleeps"""
has(f"demo/{P}/WrongLabelDemo.java", *LABEL_J.split("\n"))
has(f"demo/{K}/WrongLabelDemo.kt", *LABEL_K.split("\n"))
has(f"demo/{P}/WrongLabelDemo.java", "new ServerConnector(server, 1, 1);")
S3 = f"""Search your handlers for `Handler.Abstract.NonBlocking`, and check that none of them waits. Jetty trusts the label and never tests it.

What happens when the label is wrong? `WrongLabelDemo` gives one body two labels. The body is a price lookup that sleeps for 300 ms. The server has one selector, and four price requests arrive at the same moment, each on its own connection. After 50 ms, a request to `/status` arrives, and that request does not sleep. On the test Mac, the demo printed:

```text
Handler.Abstract             4 x 300 ms ->   372 ms on 4 thread(s), /status waited    10 ms
Handler.Abstract.NonBlocking 4 x 300 ms -> 1,223 ms on 1 thread(s), /status waited 1,168 ms
```

With the honest label, four threads ran the four lookups, and the status request waited 10 ms. With the label `NON_BLOCKING`, Jetty used PC mode. The selector thread ran the four lookups one after the other: 1,223 ms. The status request did no slow work, and it waited 1,168 ms for the selector.

The two handlers are different in one line:

{pair(LABEL_J, LABEL_K)}

The documentation says that the code of a non-blocking handler must truly be non-blocking. It names the risk: a lock-up of the server, or requests that wait. The post office picture breaks here. A real watcher sees that a job is long and calls for help. Jetty does not look at the job.

This is the trap of lesson io-06 again, with a different label. In Quarkus, the label was the return type `Uni`. In Jetty, it is the superclass.

Next action: run the box below with eight requests, and write the two times of the second line before you look."""

rows3 = [("BLOCKING: four price lookups", 372, "372 ms", "mint"), ("BLOCKING: the /status request", 10, "10 ms", "mint"),
         ("NON_BLOCKING: four price lookups", 1223, "1,223 ms", "stone"), ("NON_BLOCKING: the /status request", 1168, "1,168 ms", "sky")]
aria3 = ("Bars: the time for four price lookups of 300 ms and for one status request, on a server with one selector, for two labels of the "
         "same handler. With the label BLOCKING: 372 ms for the four lookups, and the status request waited 10 ms. With the label "
         "NON_BLOCKING: 1,223 ms for the four lookups, and the status request waited 1,168 ms.")
FIG3 = figure("With the label NON_BLOCKING on a lookup of 300 ms, a status request waited 1,168 ms for the selector",
              "The times of `WrongLabelDemo`, in ms: four price lookups at the same moment, and one `/status` request that does no slow work.",
              bars(rows3, 1223, aria3, accent=3), bars(rows3, 1223, aria3, accent=3, wide=False),
              "One run on the test Mac. In three runs: 368 to 372 ms and 8 to 10 ms with `BLOCKING`, 1,211 to 1,234 ms and 1,152 to 1,183 ms with `NON_BLOCKING`.")

# ------------------------------------------------------------------ part 5
VT_J = """QueuedThreadPool withVirtual = new QueuedThreadPool(12);
withVirtual.setVirtualThreadsExecutor(VirtualThreads.getNamedVirtualThreadsExecutor("jetty-vt-"));"""
VT_K = """val withVirtual = QueuedThreadPool(12)
withVirtual.virtualThreadsExecutor = VirtualThreads.getNamedVirtualThreadsExecutor("jetty-vt-")"""
has(f"demo/{P}/JettyLoadDemo.java", *VT_J.split("\n"))
has(f"demo/{K}/JettyLoadDemo.kt", *VT_K.split("\n"))
S4 = f"""Give the `QueuedThreadPool` a virtual threads executor when your handlers wait in blocking code. Jetty then runs each blocking handler on a new virtual thread.

Jetty 12 has two ways to use virtual threads. The first way keeps the pool:

{pair(VT_J, VT_K)}

The documentation says what changes. A task that the strategy runs in PEC mode now goes to the virtual threads executor, and the reserved threads are zero by default. So each blocking task takes that way. The acceptor, the selectors and the non-blocking tasks stay on platform threads. On the test Mac, the last four lines of `JettyThreadsDemo` were:

```text
[platform pool]          BLOCKING handler     -> qtp519492428-71 virtual=false
[platform pool]          NON_BLOCKING handler -> qtp807328355-73 virtual=false
[pool + virtual threads] BLOCKING handler     -> jetty-vt-0 virtual=true
[pool + virtual threads] NON_BLOCKING handler -> qtp914942811-94 virtual=false
```

The second way is `VirtualThreadPool`, which replaces the pool. The documentation says that it does not pool virtual threads. It starts a virtual thread for each task, and a semaphore limits the number of tasks at the same moment.

`JettyLoadDemo` sends 40 requests at the same moment to a handler that blocks for 300 ms. On the test Mac, it printed:

```text
QueuedThreadPool(12)               selectors=1, 40 x 300 ms -> 1,608 ms, at most 10 in the handler at once
QueuedThreadPool(12) + virtual     selectors=1, 40 x 300 ms ->   323 ms, at most 40 in the handler at once
VirtualThreadPool(8)               selectors=6, 40 x 300 ms -> 2,488 ms, at most  7 in the handler at once
```

The pool of 12 threads leased 2, so at most 10 handlers ran at the same moment. With the executor, all 40 handlers waited at the same moment: one round of 300 ms. The `VirtualThreadPool` with 8 permits was the slowest, and its time changed from 2,488 to 3,690 ms between three runs. Its limit is for all tasks of the server, and the demo printed 6 selectors for it.

Two warnings stay. The documentation says that up to Java 23, a selector on a virtual thread pins its carrier thread. The first way keeps the selectors on platform threads. And 40 handlers at the same moment are 40 calls to the database at the same moment, so put a limit before the database.

Next action: run the box below with 64 permits, and write the time of the third line before you look."""

rows4 = [("QueuedThreadPool(12): 10 handlers at once", 1608, "1,608 ms", "stone"), ("QueuedThreadPool(12) and virtual threads: 40 at once", 323, "323 ms", "sky"),
         ("VirtualThreadPool(8): 7 at once", 2488, "2,488 ms", "mint")]
rows4p = [("QueuedThreadPool(12): 10 at once", 1608, "1,608 ms", "stone"), ("With a virtual executor: 40 at once", 323, "323 ms", "sky"),
          ("VirtualThreadPool(8): 7 at once", 2488, "2,488 ms", "mint")]
aria4 = ("Bars: the time for 40 requests at the same moment to a handler that blocks for 300 ms, on three thread pools. QueuedThreadPool "
         "with 12 threads: 1,608 ms, at most 10 handlers at the same moment. The same pool with a virtual threads executor: 323 ms, 40 "
         "handlers at the same moment. VirtualThreadPool with 8 permits: 2,488 ms, at most 7 handlers at the same moment.")
FIG4 = figure("With a virtual threads executor, 40 blocking requests took 323 ms, and 1,608 ms on a pool of 12 threads",
              "The time until 40 requests of 300 ms had a response in `JettyLoadDemo`, in ms, and the most handlers that ran at the same moment.",
              bars(rows4, 2488, aria4, accent=1), bars(rows4p, 2488, aria4, accent=1, wide=False),
              "One run on the test Mac. In three runs: 1,604 to 1,612 ms, 319 to 327 ms, and 2,488 to 3,690 ms. With `VirtualThreadPool(64)`, the third bar was 309 to 322 ms.")

# ------------------------------------------------------------------ the worked example
has(f"demo/{P}/JettyLoadDemo.java", 'run("QueuedThreadPool(12)", new QueuedThreadPool(12));', 'run("QueuedThreadPool(12) + virtual", withVirtual);')
has(f"demo/{K}/JettyLoadDemo.kt", 'runLoad("QueuedThreadPool(12)", QueuedThreadPool(12))', 'runLoad("QueuedThreadPool(12) + virtual", withVirtual)')
W1_J = """run("QueuedThreadPool(12)", new QueuedThreadPool(12));

QueuedThreadPool(12)               selectors=1, 40 x 300 ms -> 1,608 ms, at most 10 in the handler at once"""
W1_K = """runLoad("QueuedThreadPool(12)", QueuedThreadPool(12))

QueuedThreadPool(12)               selectors=1, 40 x 300 ms -> 1,598 ms, at most 10 in the handler at once"""
W2_J = VT_J + """
run("QueuedThreadPool(12) + virtual", withVirtual);

QueuedThreadPool(12) + virtual     selectors=1, 40 x 300 ms ->   323 ms, at most 40 in the handler at once"""
W2_K = VT_K + """
runLoad("QueuedThreadPool(12) + virtual", withVirtual)

QueuedThreadPool(12) + virtual     selectors=1, 40 x 300 ms ->   326 ms, at most 40 in the handler at once"""
W3_J = """private final Semaphore dbSlots = new Semaphore(20);          // the database gives 20 connections

String lookup(String parcel) throws Exception {
    if (!dbSlots.tryAcquire(500, TimeUnit.MILLISECONDS)) {     // wait for a permit, with a time limit
        throw new IllegalStateException("price book busy");
    }
    try {
        return priceBook.find(parcel);                          // blocks: the virtual thread waits
    } finally {
        dbSlots.release();                                      // give the permit back on each path
    }
}"""
W3_K = """private val dbSlots = Semaphore(20)                           // the database gives 20 connections

fun lookup(parcel: String): String {
    if (!dbSlots.tryAcquire(500, TimeUnit.MILLISECONDS)) {     // wait for a permit, with a time limit
        throw IllegalStateException("price book busy")
    }
    try {
        return priceBook.find(parcel)                           // blocks: the virtual thread waits
    } finally {
        dbSlots.release()                                       // give the permit back on each path
    }
}"""
W4_J = """public class StatusHandler extends Handler.Abstract.NonBlocking {   // a promise to Jetty: this never blocks

[pool + virtual threads] NON_BLOCKING handler -> qtp914942811-94 virtual=false"""
W4_K = """class StatusHandler : Handler.Abstract.NonBlocking() {              // a promise to Jetty: this never blocks

[pool + virtual threads] NON_BLOCKING handler -> qtp1830190936-94 virtual=false"""
has(f"solution/{P}/StatusHandler.java", "public class StatusHandler extends Handler.Abstract.NonBlocking {   // a promise to Jetty: this never blocks")

NOTE = "\n// The superclass is Handler.Abstract.NonBlocking: this code never blocks.\n// handle returns true at once. Content.Sink.write or Response.writeError completes the callback later."

# ------------------------------------------------------------------ the record
L = {
 "id": "io-07",
 "format": 2,
 "title": "Jetty 12: acceptors, selectors and thread pools",
 "minutes": 60,
 "goal": "By the end, you can say which threads a Jetty 12 server starts and which of them run handlers. You can write a blocking and a non-blocking core handler, and say which thread the execution strategy selects for each. You can move blocking handlers to virtual threads.",
 "before": [
  {"id": "io-02", "idea": "A selector tells one thread which connections are ready, and that thread runs the select loop."},
  {"id": "io-06", "idea": "A framework selects the thread of your code from a label, and it does not look at the body."}
 ],
 "warmup": {
  "q": "A Jetty 12 server has its default pool. A handler extends `Handler.Abstract`, so its label is `BLOCKING`, and it makes a database call of 300 ms. Which thread runs it in the usual case?",
  "options": ["A thread that takes the task from the queue of the pool, as in a server with one thread for each request",
              "The thread that found the request, while a reserved thread continues to select",
              "A virtual thread, because Jetty 12 uses them by default", "The acceptor thread that accepted the connection"],
  "answer": 1,
  "why": "For a blocking task, the strategy of Jetty uses Execute-Produce-Consume when a reserved thread is free. In `StrategyDemo`, the stack of the handler had the frame `epcRunTask`. With `setReservedThreads(0)`, the task went to the pool. Virtual threads are off until you set an executor."
 },
 "sections": [
  {"h": "A Jetty server is connectors, handlers and one thread pool", "body": S0, "figure": FIG0,
   "refs": [{"title": "Jetty 12.1.14 programming guide: HTTP server (source)", "url": HTTP, "kind": "docs"},
            {"title": "SelectorManager at Jetty 12.1.14: the default number of selectors (source)", "url": SEL, "kind": "read"}],
   "try": {"title": "Count the threads of a server", "minutes": 3,
    "steps": ["Find the number of CPUs of your computer. Use the formula of the text for a pool of 200, 64 and 12 threads.",
              "Write the three numbers of selectors that you expect.",
              "Run the command of the box from the `labs` folder, and read the first four lines."],
    "code": jv("JettyThreadsDemo"),
    "expect": "On the 12 cores of the test Mac: 6, 4 and 1 selectors, and 7, 5 and 2 leased threads. Each pool started 8 threads. The output was the same in three Java runs and one Kotlin run. On 8 cores, the formula gives 4, 4 and 1. The last four lines are for the last part."}},
  {"h": "Return true, and complete the callback one time", "body": S1, "figure": FIG1,
   "refs": [{"title": "Jetty 11 to 12 migration guide (source)", "url": MIG, "kind": "docs"},
            {"title": "Jetty 12.1.14 programming guide: I/O architecture, Content.Source (source)", "url": IO, "kind": "docs"}],
   "try": {"title": "Keep and break the contract", "minutes": 3,
    "steps": ["Open `HandlerContractDemo`, and read the five handlers.",
              "Write the status and the time that you expect for each handler.",
              "Run the command of the box. It takes about 4 seconds."],
    "code": jv("HandlerContractDemo"),
    "expect": "Status 200, status 404, status 200 after about 200 ms, no response after 1,000 ms, and `echo: letter-42`. On the test Mac: 56 to 79 ms, 3 to 5 ms, 208 to 213 ms, 1,000 to 1,005 ms and 3 to 6 ms. Your times are different."}},
  {"h": "The label of a handler selects the thread that runs it", "body": S2, "figure": FIG2,
   "refs": [{"title": "Jetty 12.1.14 programming guide: threading architecture (source)", "url": THREADS, "kind": "docs"}],
   "try": {"title": "Read the mode from the stack", "minutes": 4,
    "steps": ["Open `StrategyDemo`, and read the five setups in `main`.",
              "Write the mode that you expect for each setup: PC, EPC, PEC or a virtual thread.",
              "Run the command of the box.",
              "Say why line 4 needs no reserved thread."],
    "code": jv("StrategyDemo"),
    "expect": "`epcRunTask`, `pcRunTask`, no strategy frame, `pcRunTask`, and `jetty-vt-1 :: VirtualThread.run`. The five lines were the same in three Java runs and one Kotlin run, apart from the numbers in the thread names. A non-blocking task runs on the thread that produced it, so no second thread is necessary."}},
  {"h": "A wrong label stops a selector", "body": S3, "figure": FIG3,
   "try": {"title": "Give one body two labels", "minutes": 3,
    "steps": ["Write the two times that you expect for each label, with four price requests.",
              "Run the command of the box.",
              "Add `-Pargs=8` to the command, and run it again with eight price requests."],
    "code": jv("WrongLabelDemo"),
    "expect": "With four requests on the test Mac, `Handler.Abstract` gave 368 to 372 ms and 8 to 10 ms. `NonBlocking` gave 1,211 to 1,234 ms and 1,152 to 1,183 ms. With eight requests, the second line was 2,443 to 2,469 ms, and the status request waited 1,778 to 2,408 ms. Your times are different."}},
  {"h": "A virtual threads executor runs each blocking handler on a virtual thread", "body": S4, "figure": FIG4,
   "refs": [{"title": "Jetty 12.1.14 programming guide: virtual threads (source)", "url": THREADS, "kind": "docs"}],
   "try": {"title": "Three pools and one load", "minutes": 3,
    "steps": ["Write the time and the most handlers at the same moment that you expect for each pool.",
              "Run the command of the box. It takes about 6 seconds.",
              "Add `-Pargs=64` to the command. The `VirtualThreadPool` then has 64 permits."],
    "code": jv("JettyLoadDemo"),
    "expect": "On the test Mac, line 1 was 1,604 to 1,612 ms with at most 10, and line 2 was 319 to 327 ms with 40. Line 3 was 2,488 to 3,690 ms with at most 6 or 7. With 64 permits, the third line was 309 to 322 ms with 40 handlers at the same moment. Your times are different, and the third line changes most."}}
 ],
 "analogy": "The busiest post office has a doorman, who lets each customer in. A watcher looks at a wall of boxes with lights, and a light shows a customer with a job. The watcher reads the label of the job: a quick job, he does at once. For a long job, a standby clerk takes the wall, and the watcher does the job. With no standby, the job goes to the staff room. The picture breaks at the label: a real watcher sees that a job is long, and Jetty does not.",
 "in_your_world": "You meet Jetty as a server of its own and inside other programs. In a review, search for `Handler.Abstract.NonBlocking`, and read each body for a database call, a lock or a slow service. Compare `maxThreads` with the leased threads: `JettyThreadsDemo` shows how to count them. Check that nobody gave the pool a bounded queue. Before you add a virtual threads executor, find the limit of the service behind the handlers.",
 "mistake": "The usual mistake is to give a slow handler the superclass `Handler.Abstract.NonBlocking`, because the name sounds fast. A test with one request passes. Under load, the selector thread runs each slow call. In `WrongLabelDemo`, four lookups of 300 ms took 1,223 ms, and a status request waited 1,168 ms. Extend `Handler.Abstract`: 372 ms and 10 ms in the same demo.",
 "compare": {
  "title": "A handler that reads the body with no blocking call",
  "java": {"title": "HandlerContractDemo.java", "src": ECHO_J},
  "kotlin": {"title": "HandlerContractDemo.kt", "src": ECHO_K},
  "note": "The two versions are the same handler. Java leaves the lambda with an early `return`, and Kotlin uses `if` and `else`. Kotlin writes the setters of Jetty as properties, for example `server.handler = desk`.\n\n`javac` 25 gives a warning for this code: `asStringAsync` is deprecated and marked for removal in Jetty 12.1.14. The class file of `Content.Source` has the same mark on its other methods that return a `CompletableFuture`. `Content.Source.asString(source, charset, promise)` has no mark. The lab uses `asStringAsync`, and its tests pass."
 },
 "worked": {
  "title": "Move a blocking price desk to virtual threads",
  "steps": [
   {"say": "The price desk blocks for 300 ms, and its server has a pool of 12 threads. 40 requests arrive at the same moment. `JettyLoadDemo` measured 1,608 ms, with at most 10 requests in the handler. The pool leased 2 threads, for the acceptor and the one selector.",
    "code": W1_J, "lang": "java", "alt_lang": "kotlin", "alt_code": W1_K},
   {"say": "Keep the handler, and give the pool a virtual threads executor. Each blocking request gets a new virtual thread, so no request waits for a thread: 323 ms, with 40 requests in the handler. The acceptor and the selector stay on platform threads.",
    "code": W2_J, "lang": "java", "alt_lang": "kotlin", "alt_code": W2_K},
   {"say": "The wait is at the database now. Put a semaphore before it, with as many permits as the database has connections. In `VirtualVsWorkerDemo` of lesson io-06, a semaphore of 20 permits kept 200 virtual threads at 20 calls. The time limit of `tryAcquire` makes a full database a fast error. This code has no run in the lab.",
    "code": W3_J, "lang": "java", "alt_lang": "kotlin", "alt_code": W3_K},
   {"say": "Check the status handler. It extends `Handler.Abstract.NonBlocking`, so it stays on a platform thread: the last line of `JettyThreadsDemo`. The last test of the lab checks the same thing. If somebody adds a database call to it, change its superclass in the same change. The Kotlin class is an example with no file in the lab.",
    "code": W4_J, "lang": "java", "alt_lang": "kotlin", "alt_code": W4_K}
  ]
 },
 "lab": {
  "title": "Write Jetty core handlers, and give the blocking handlers virtual threads",
  "minutes": 15,
  "files": [f"{lab}/main/{P}/BranchServer.java", f"{lab}/main/{P}/PriceHandler.java", f"{lab}/main/{P}/StatusHandler.java", f"{lab}/main/{P}/EchoHandler.java"],
  "run": "./gradlew :nio:test --tests 'workbench.nio.l07.*' --offline",
  "steps": [
   "Run the tests. All five fail: four with `UnsupportedOperationException`, and one with `expected: NON_BLOCKING but was: BLOCKING`.",
   "Change the superclass of `StatusHandler` to `Handler.Abstract.NonBlocking`. Run the tests. One passes.",
   "Write `PriceHandler.serve` and `BranchServer.start`. Run the tests. Two pass, and the echo test gets the status 500.",
   "Write `EchoHandler.handle` with `Content.Source.asStringAsync`, and return `true` at once. Three tests pass.",
   "Write `BranchServer.virtualQueuedThreadPool`. Run the tests until all five pass."
  ],
  "hints": [
   "`Thread.currentThread().isVirtual()` gives the `virtual=` part of the body of the price desk. `Content.Sink.write(response, true, body, callback)` completes the callback.",
   "If the echo test fails with `asyncEcho() timed out after 30 seconds`, one path of `handle` does not complete the callback. Use `Content.Sink.write` on one path and `Response.writeError` on the other.",
   "If the last test shows `UP thread=price-vt-1 virtual=true`, `StatusHandler` still extends `Handler.Abstract`. Jetty then gives it a virtual thread."
  ],
  "done_when": "All five tests in `JettyTest` pass in two runs, and you saw the status 500 of the echo test in step 3."
 },
 "drill": {
  "title": "Write an asynchronous handler from memory",
  "minutes": 4,
  "prompt": "Close this page. Write a Jetty 12 core handler that reads the full body of a request with no blocking call and answers `echo: <body>`. Then answer three questions. Which superclass does it have? What does `handle` return? Which code completes the callback?",
  "answer": {"lang": "java", "src": ECHO_J + NOTE, "alt": {"lang": "kotlin", "src": ECHO_K + NOTE}}
 },
 "recap": [
  "A Jetty server leases one pool thread for the acceptor and one for each selector: 7 threads on the 12 cores of the test Mac.",
  "A handler that returns `true` must complete the callback, and one that did not gave the client no response in 1,000 ms.",
  "The strategy runs a `NON_BLOCKING` task in PC mode, and a `BLOCKING` task in EPC mode or, with no reserved thread, in PEC mode.",
  "A slow handler with the label `NON_BLOCKING` kept the selector for 1,223 ms, and a status request waited 1,168 ms.",
  "A virtual threads executor ran 40 blocking handlers at the same moment in 323 ms, where a pool of 12 threads needed 1,608 ms."
 ],
 "quiz": [
  {"q": "A Jetty 12 handler extends `Handler.Abstract.NonBlocking`, and it calls a slow web service that takes 200 ms, with a blocking client. What happens under load?",
   "options": ["Jetty moves the handler to a pool thread, because it sees that the call blocks",
               "The selector thread runs it in PC mode, so each other connection of that selector waits",
               "Jetty throws an exception, because a non-blocking handler cannot block", "It runs on a virtual thread, so the wait is cheap"],
   "answer": 1,
   "why": "Jetty trusts the label, and a `NON_BLOCKING` task runs on the thread that produced it. In `WrongLabelDemo`, four lookups of 300 ms took 1,223 ms on one thread, and a status request waited 1,168 ms. Only blocking tasks go to a virtual threads executor."},
  {"q": "A team gives the `QueuedThreadPool` of Jetty a bounded queue of 1,000 tasks, so that it rejects work under load. What does the Jetty documentation say?",
   "options": ["That is correct: a bounded queue protects the heap, and the pool then rejects only the tasks of slow handlers",
               "It is correct if the bound is above `maxThreads`",
               "The queue must be unbounded, and the `QoSHandler` is the tool that limits the load",
               "Only a connector for HTTP/1.1 can use a bounded queue"],
   "answer": 2,
   "why": "Jetty runs its own tasks on the same pool. The documentation says that the queue must be unbounded, because a rejected task can make the server stop. The `QoSHandler` limits the requests that run at the same moment."},
  {"q": "A computer has 12 CPUs. A server uses `new QueuedThreadPool(64)` and one default `ServerConnector`. How many selector threads does it start?",
   "options": ["1", "4", "6: half of the CPUs", "12: one for each CPU"],
   "answer": 1,
   "why": "The source gives `max(1, min(cpus / 2, maxThreads / 16))`, which is `max(1, min(6, 4))`. `JettyThreadsDemo` printed `selectors=4` and `leased=5` for this pool on the test Mac."},
  {"q": "A Netty event loop runs each handler of its channels on one thread, one after the other. Which mode of the Jetty strategy is the same model?",
   "options": ["Produce-Execute-Consume: the task goes to a pool thread, and the selector thread continues to select",
               "Execute-Produce-Consume", "Produce-Consume", "The `VirtualThreadPool`"],
   "answer": 2,
   "why": "In Produce-Consume mode, the thread that produced the task runs it, and the next task waits. The Jetty documentation compares this mode with the event loop of Netty. Jetty uses it only for a task with the label `NON_BLOCKING`.",
   "from": "io-03"},
  {"q": "You call `setVirtualThreadsExecutor(...)` on a `QueuedThreadPool`. Which of these then runs on a virtual thread?",
   "options": ["The acceptor", "The selector loops, one virtual thread for each selector of the connector", "A `Handler.Abstract.NonBlocking` status check",
               "A `Handler.Abstract` handler that calls a database"],
   "answer": 3,
   "why": "Only a task that the strategy runs in PEC mode goes to the executor, and that is a blocking task. In `JettyThreadsDemo`, the blocking handler ran on `jetty-vt-0`, and the non-blocking handler ran on a `qtp` thread with `virtual=false`."}
 ],
 "flashcards": [
  {"front": "Which threads does a Jetty 12 `ServerConnector` use?", "back": "Acceptors, which accept new connections (1 by default), and selectors, each with a `java.nio` select loop. The pool leases one thread to each."},
  {"front": "The default number of selectors of a `ServerConnector`?", "back": "`max(1, min(cpus / 2, maxThreads / 16))`: 6 on 12 CPUs with the default pool of 200, and 1 with a pool of 12."},
  {"front": "The contract of a Jetty 12 core handler?", "back": "`boolean handle(Request, Response, Callback)`. `true` takes the request, and you must then complete the callback, in `handle` or later. `false` refuses it, and Jetty sends 404 if no handler takes it."},
  {"front": "PC, EPC and PEC in one line each?", "back": "PC: the thread that produced the task runs it. EPC: the same thread runs it, and a reserved thread continues to produce. PEC: a different thread of the pool, or a virtual thread, runs it."},
  {"front": "Which mode does Jetty use for a `BLOCKING` task?", "back": "EPC when a reserved thread is free (`epcRunTask` in the stack), and PEC when none is. A `NON_BLOCKING` task runs in PC mode each time."},
  {"front": "`setVirtualThreadsExecutor` and `VirtualThreadPool`: the difference?", "back": "The executor sends only blocking tasks to virtual threads, and the selectors stay on platform threads. `VirtualThreadPool` runs each task on a new virtual thread, with a semaphore as the limit."},
  {"front": "Why must the queue of the Jetty thread pool be unbounded?", "back": "Jetty runs its own tasks on the pool, and a rejected task can make the server stop. Limit the load with the `QoSHandler`."}
 ],
 "terms": [
  {"term": "Connector", "plain": "The part of Jetty that accepts connections and reads requests from them."},
  {"term": "Acceptor", "plain": "A thread that accepts new TCP connections and gives each one to a selector."},
  {"term": "Selector", "plain": "A thread with a `java.nio` `Selector` that finds the connections with data."},
  {"term": "Leased thread", "plain": "A thread of the pool that the connector keeps for an acceptor or a selector. It runs no handler."},
  {"term": "Invocation type", "plain": "The label of a task or a handler: `BLOCKING`, `NON_BLOCKING` or `EITHER`."},
  {"term": "Reserved thread", "plain": "A thread of the pool that waits with no task, so that it can continue to select at once."},
  {"term": "AdaptiveExecutionStrategy", "plain": "The part of Jetty that decides, for each task, which thread runs it."},
  {"term": "Callback", "plain": "The object that a handler completes, with success or failure, when its response is done."}
 ],
 "explain_back": {
  "prompt": "A colleague says that Jetty is a server that runs each request on a thread from its pool. Explain what Jetty 12 does between a connection with data and the call of a handler, and why the superclass of a handler is important.",
  "answer": "A Jetty connector has an acceptor thread for new connections and selector threads, each with a select loop. When a selector finds a connection with data, it produces a task that reads the request and calls the handler. The execution strategy then selects the thread from the label of the handler. A handler that extends `Handler.Abstract.NonBlocking` runs on the thread that produced the task, as on an event loop. A handler that extends `Handler.Abstract` also runs there if a reserved thread can continue to select, and it goes to the pool or to a virtual thread if none can. So a slow handler with the label `NON_BLOCKING` stops its selector, and each connection of that selector waits."
 },
 "deeper": {
  "minutes": 8,
  "body": "Four details of the documents and the source of Jetty 12.1.14.\n\nThe strategy has a fourth mode. The [source](" + AES + ") names Produce-Invoke-Consume for a task with the invocation type `EITHER`: the producer runs it with `Invocable.invokeNonBlocking`. The same file says that the old name of the strategy was EatWhatYouKill. A hunter eats what it killed, and a thread runs the task that it produced. In PEC mode, the method `pecRunTask` gives the task to the executor. That explains the missing frame in the third line of `StrategyDemo`.\n\nThe documentation gives numbers for the size of a server. One selector can manage 1,000 to 5,000 sockets, and the number changes much with the application. A platform thread usually takes 1 MiB of native memory. The example of the documentation has 6 leased threads, so its `maxThreads` must be 7 or more.\n\nThe `QoSHandler` limits the requests that run at the same moment, for the full server or for the requests that match a condition. Jetty rejects a request above the limit after a timeout that you can set.\n\nUp to Java 23, a selector on a virtual thread pins its carrier thread. The documentation says that the number of selectors must be less than the number of carrier threads, or the system can lock up. It names the system property `jdk.virtualThreadScheduler.parallelism` for the number of carrier threads. The test Mac runs JDK 25, so this lesson did not see pinning. For a pool with no fixed size, the source gives `max(1, cpus / 2)` selectors. That is the 6 that `JettyLoadDemo` printed for the `VirtualThreadPool`."
 },
 "sources": [
  {"title": "Jetty 12.1.14 programming guide: threading architecture (source)", "url": THREADS},
  {"title": "Jetty 12.1.14 programming guide: HTTP server (source)", "url": HTTP},
  {"title": "Jetty 12.1.14 programming guide: I/O architecture (source)", "url": IO},
  {"title": "Jetty 11 to 12 migration guide (source)", "url": MIG},
  {"title": "AdaptiveExecutionStrategy at Jetty 12.1.14", "url": AES}
 ]
}
out = ROOT / "content/lessons/io-07.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
