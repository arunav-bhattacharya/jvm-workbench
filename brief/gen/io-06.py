"""Lesson io-06, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/io-06.py

Each number in this lesson comes from a run on the test Mac (Apple M2 Max, 12 cores, macOS 27.0.1,
OpenJDK 25.0.5, Vert.x 5.2.3 on Netty 4.2.20.Final). The runs are listed in brief/retrofit/io-06.md.
The lab has no Quarkus library: each rule of Quarkus comes from a document or a source file at 3.40.1,
and the demos apply the rules on plain Vert.x.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, figure

lab = "labs/nio/src"
P = "java/workbench/nio/l06"
K = "kotlin/workbench/nio/l06"
read = lambda p: (ROOT / p).read_text()
demo = lambda name: f"./gradlew -q :nio:demo -Pmain=workbench.nio.l06.{name} --offline"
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
def cut(path, first, last):
    """The lines of a lab file from the line that starts with `first` to the next line that is `last`, with no indent."""
    lines = read(f"{lab}/{path}").split("\n")
    i = next(n for n, l in enumerate(lines) if l.strip().startswith(first))
    j = next(n for n in range(i, len(lines)) if lines[n].strip() == last)
    pad = len(lines[i]) - len(lines[i].lstrip())
    return "\n".join(l[pad:] for l in lines[i:j + 1])

RULES_J = cut(f"demo/{P}/DispatchDemo.java", "static Target target(Endpoint e) {", "}")
RULES_K = cut(f"demo/{K}/DispatchDemo.kt", "private fun target(e: Endpoint): Target = when {", "}")

# ------------------------------------------------------------------ part 1 (the video is on this part)
RES_J = """@Path("/prices")
public class PriceResource {
    @GET @Path("/{parcel}")
    public Price price(String parcel) {          // a plain value: a worker thread
        return priceBook.find(parcel);           // a blocking call is correct here
    }

    @GET @Path("/{parcel}/live")
    public Uni<Price> live(String parcel) {      // Uni: the IO thread
        return liveFeed.latest(parcel);          // must not block
    }
}"""
RES_K = """@Path("/prices")
class PriceResource {
    @GET @Path("/{parcel}")
    fun price(parcel: String): Price =           // a plain value: a worker thread
        priceBook.find(parcel)                   // a blocking call is correct here

    @GET @Path("/{parcel}/live")
    fun live(parcel: String): Uni<Price> =       // Uni: the IO thread
        liveFeed.latest(parcel)                  // must not block
}"""
has(f"demo/{P}/DispatchDemo.java", 'new Endpoint("Price price(String parcel)", Returns.PLAIN)', 'new Endpoint("Uni<Price> live(String parcel)", Returns.UNI)')
S0 = f"""Read the return type of an endpoint first. In Quarkus REST, the return type selects the thread that runs the body.

Quarkus is a Java framework for web services, and it runs on Vert.x. An endpoint is a method that answers one kind of HTTP request, for example the price of a parcel. Each request arrives on an event loop of Vert.x. The Quarkus guide calls an event-loop thread an IO thread.

The lab has no Quarkus library, because Gradle runs offline. So the rules of this lesson come from the Quarkus REST guide at version 3.40.1, and each demo applies them on plain Vert.x. The guide gives two rules for an endpoint with no annotation:

- A method that returns `Uni`, `Multi`, `CompletionStage` or `Publisher` runs on the IO thread. A Kotlin `suspend` function does too.
- A method that returns a plain value runs on a worker thread.

A `Uni` is the type of the Mutiny library for one result that comes later. This is the price desk as Quarkus code. It has no run in this lab:

{pair(RES_J, RES_K)}

`DispatchDemo` applies the rules to eight signatures. The request arrives on the IO thread, and the body prints the name of its thread. On the test Mac (an Apple M2 Max with 12 cores, macOS and JDK 25), the first four lines were:

```text
Price price(String parcel)                     -> WORKER         the body ran on vert.x-worker-thread-0
Uni<Price> live(String parcel)                 -> IO_THREAD      the body ran on vert.x-eventloop-thread-0
CompletionStage<Label> label(String id)        -> IO_THREAD      the body ran on vert.x-eventloop-thread-0
suspend fun track(id: String): Status          -> IO_THREAD      the body ran on vert.x-eventloop-thread-0
```

Read the return type as a promise. `Uni` says that the method does not block, so Quarkus saves the change of thread. Does Quarkus look inside the method? No. The guide calls the rule a best guess, and only the signature goes into it.

How large is the worker pool? The source of Quarkus 3.40.1 sizes it to the greater of 8 threads for each processor and 200. For the 12 cores of the test Mac, that is 200 threads.

Next action: run the box below, and write the thread of the first four signatures before you look."""

def choose(wide):
    label = ("A request arrives on the IO thread. Then one question selects the thread of the body: what is the return type? A plain value, such as Price, goes to a worker thread: "
             "vert.x-worker-thread-0. Uni, CompletionStage or a suspend function stays on the IO thread: vert.x-eventloop-thread-0.")
    if wide:
        s = Svg(700, 164, label)
        s.card(8, 56, 144, 50, "A request", "peach", sub="on the IO thread")
        s.line(155, 81, 181, 81, "ln", True)
        s.card(188, 56, 130, 50, "Return type?", "acc")
        s.line(321, 81, 340, 81, "ln").line(340, 33, 340, 129, "ln").line(340, 33, 470, 33, "ln", True).line(340, 129, 470, 129, "ln", True)
        s.text(402, 25, "a plain value", "cap").text(402, 121, "Uni, suspend", "cap").text(405, 148, "CompletionStage", "cap")
        s.card(477, 8, 215, 50, "A worker thread", "mint", sub="vert.x-worker-thread-0")
        s.card(477, 104, 215, 50, "The IO thread", "sky", sub="vert.x-eventloop-thread-0")
        return s.svg()
    s = Svg(340, 258, label)
    s.card(70, 4, 200, 48, "A request", "peach", sub="on the IO thread")
    s.line(170, 55, 170, 72, "ln", True)
    s.card(70, 78, 200, 42, "Return type?", "acc")
    s.line(170, 123, 170, 134, "ln").line(85, 134, 255, 134, "ln").line(85, 134, 85, 144, "ln").line(255, 134, 255, 144, "ln")
    s.text(85, 160, "a plain value", "cap sm").text(255, 160, "Uni, suspend", "cap sm").text(255, 176, "CompletionStage", "cap sm")
    s.line(85, 166, 85, 194, "ln", True).line(255, 181, 255, 194, "ln", True)
    s.card(6, 200, 158, 50, "A worker thread", "mint", sub="worker-thread-0").card(176, 200, 158, 50, "The IO thread", "sky", sub="eventloop-thread-0")
    return s.svg()

FIG0 = figure("The return type of an endpoint selects the thread that runs its body",
              "The way of one request to an endpoint with no annotation. Quarkus reads only the signature, and not the code of the body.",
              choose(True), choose(False),
              "The rule is from the Quarkus REST guide at 3.40.1. The thread names are from `DispatchDemo` on the test Mac, which applies the rule on plain Vert.x.")

# ------------------------------------------------------------------ part 2
S1 = f"""Put `@Blocking` on an endpoint that returns `Uni` and calls blocking code. An annotation wins over the return type.

The Quarkus REST guide gives two annotations that change the thread:

- `@Blocking` sends the method to a worker thread, also when it returns `Uni`.
- `@NonBlocking` keeps the method on the IO thread, also when it returns a plain value.

You can put them on a method, on a class, or on the `jakarta.ws.rs.core.Application` class of the service. On the `Application` class, the annotation is the default for each method that has none. A third annotation, `@RunOnVirtualThread`, runs the method on a new virtual thread. The last part of this lesson measures it.

On the test Mac, the last four lines of `DispatchDemo` were:

```text
@Blocking Uni<Price> archived(String parcel)   -> WORKER         the body ran on vert.x-worker-thread-1
@NonBlocking Price cached(String parcel)       -> IO_THREAD      the body ran on vert.x-eventloop-thread-0
@Transactional Uni<Void> record(Parcel p)      -> WORKER         the body ran on vert.x-worker-thread-2
@RunOnVirtualThread Report customs(String day) -> VIRTUAL_THREAD the body ran on vt-endpoint-0 (virtual)
```

The model of the lab applies its rules from the top, and the first rule that matches selects the thread:

{pair(RULES_J, RULES_K)}

Look at the line for `@Transactional`. The annotation starts a JTA transaction, and JTA blocks. Two versions of the guide disagree about it. The guide at the tag 3.40.1 says that a method with `jakarta.transaction.Transactional` is treated as blocking. The guide on the main branch says that this stopped with Quarkus 3.35. The demo follows the text at 3.40.1, and this lesson did not test a Quarkus service.

So do not depend on that rule. Put `@Blocking` on an endpoint that returns `Uni` and uses a JTA transaction. Then the two versions of the guide give the same thread.

Next action: run the box below, and see the thread of line 7 change when you remove one rule."""

def rules(wide):
    label = ("The five rules of the lab model, from the top. The first rule that matches selects the thread. 1: RunOnVirtualThread, a new virtual "
             "thread. 2: Blocking, a worker thread. 3: NonBlocking, the IO thread. 4: Transactional, a worker thread, by the guide at 3.40.1. "
             "5: the return type, the IO thread or a worker thread.")
    rows = [("1  @RunOnVirtualThread", "a new virtual thread", "", "stone"), ("2  @Blocking", "a worker thread", "", "mint"),
            ("3  @NonBlocking", "the IO thread", "", "sky"), ("4  @Transactional", "a worker thread (guide at 3.40.1)", "", "mint"),
            ("5  The return type", "the IO thread or a worker thread", "acc", "")]
    if wide:
        s = Svg(700, 5 * 40 + 4 * 10 + 8, label)
        for i, (rule, thread, hue, to) in enumerate(rows):
            y = 4 + i * 50
            s.card(30, y, 250, 40, rule, hue)
            s.line(286, y + 20, 344, y + 20, "ln", head=True)
            s.card(350, y, 320, 40, thread, to)
        return s.svg()
    s = Svg(340, 5 * 48 + 4 * 10 + 8, label)
    for i, (rule, thread, hue, to) in enumerate(rows):
        s.card(30, 4 + i * 58, 280, 48, rule, hue or to, sub=thread)
    return s.svg()

FIG1 = figure("The first rule that matches selects the thread, and the return type is the last rule",
              "The rules of `target` in `DispatchDemo`, from the top. The model of the lab reads an endpoint against them in this sequence.",
              rules(True), rules(False),
              "Rules 2, 3 and 5 are from the Quarkus REST guide at 3.40.1, and rule 1 is from the virtual threads guide. Rule 4 is in the guide at 3.40.1 and not in the guide on the main branch.")

# ------------------------------------------------------------------ part 3
TRAP_J = """@GET @Path("/{parcel}/archived")
public Uni<Price> archived(String parcel) {
    return Uni.createFrom().item(priceBook.find(parcel));   // find blocks, on the IO thread
}"""
TRAP_K = """@GET @Path("/{parcel}/archived")
fun archived(parcel: String): Uni<Price> =
    Uni.createFrom().item(priceBook.find(parcel))           // find blocks, on the IO thread"""
has(f"demo/{P}/LabelTrapDemo.java", 'if (guard && Context.isOnEventLoopThread()) throw new IllegalStateException("Attempting a blocking lookup on an IO thread");',
    "Thread.sleep(300);")
has(f"demo/{K}/LabelTrapDemo.kt", 'if (guard && Context.isOnEventLoopThread()) throw IllegalStateException("Attempting a blocking lookup on an IO thread")')
S2 = f"""Search your endpoints for a `Uni` return type with a blocking call in the body. Each one blocks an IO thread.

This is the usual form of the mistake. Somebody changes an endpoint to `Uni` and keeps the blocking call. The code has no run in this lab:

{pair(TRAP_J, TRAP_K)}

Which thread makes the database call? The IO thread. Java evaluates an argument before it calls the method. So `find` runs first, on the thread of the endpoint, and `item` then gets a value that is ready. The `Uni` wraps a result. It does not move the work.

`LabelTrapDemo` gives one body three labels. The body is a blocking lookup of 300 ms, and four requests arrive at the same moment. The demo also measures how long a small task waits for the IO thread. On the test Mac, it printed:

```text
4 requests at the same moment, and the body of each endpoint is a blocking lookup of 300 ms
Price price(...)                 -> WORKER      312 ms on 4 thread(s), a small task waited     5 ms for the IO thread
Uni<Price> price(...)            -> IO_THREAD 1,226 ms on 1 thread(s), a small task waited 1,226 ms for the IO thread
@Blocking Uni<Price> price(...)  -> WORKER      310 ms on 4 thread(s), a small task waited     1 ms for the IO thread
with a guard before the lookup:
Uni<Price> price(...)            -> IllegalStateException: Attempting a blocking lookup on an IO thread, after 0 ms
@Blocking Uni<Price> price(...)  -> ok on vert.x-worker-thread-8, after 311 ms
```

With the label `Uni`, the four lookups ran one after the other on the IO thread: 1,226 ms. The small task waited the same 1,226 ms. In a service, that small task is each other connection of that event loop. With `@Blocking`, the same body took 310 ms on four worker threads.

The last two lines show a second defence. Some code of Quarkus refuses to block an IO thread. The JTA interceptor of Quarkus 3.40.1 throws a `BlockingOperationNotAllowedException` when blocking is not allowed. For Vert.x, the source of Quarkus finds an IO thread with `Context.isOnEventLoopThread()`. The guard of the demo makes the same check, and it failed in 0 ms. A fast error in a test is better than a slow service under load.

The post office picture breaks here. A real clerk notices a job of forty minutes with the label "quick". Quarkus reads only the label.

Next action: run the box below with eight requests, and write the time of the second line before you look."""

rows2 = [("Price price(...): worker threads", 312, "312 ms", "mint"), ("Uni<Price> price(...): the IO thread", 1226, "1,226 ms", "sky"),
         ("@Blocking Uni<Price> price(...): worker threads", 310, "310 ms", "mint")]
rows2p = [("Price", 312, "312 ms", "mint"), ("Uni<Price>", 1226, "1,226 ms", "sky"), ("@Blocking Uni<Price>", 310, "310 ms", "mint")]
aria2 = ("Bars: the time for four requests at the same moment, each with a blocking lookup of 300 ms, for three signatures of one endpoint. "
         "A plain return value, on four worker threads: 312 ms. A Uni return type, on the one IO thread: 1,226 ms. "
         "Blocking and a Uni return type, on four worker threads: 310 ms.")
FIG2 = figure("With the label Uni, four lookups of 300 ms took 1,226 ms on the one IO thread",
              "The time until four requests had a reply in `LabelTrapDemo`, in ms. The body is the same blocking lookup of 300 ms for each signature.",
              bars(rows2, 1226, aria2, accent=1), bars(rows2p, 1226, aria2, accent=1, wide=False),
              "One run on the test Mac. In four runs: 312 to 323 ms, 1,217 to 1,234 ms, and 307 to 310 ms. With eight requests, the `Uni` bar was 2,443 to 2,453 ms.")

# ------------------------------------------------------------------ part 4
src36 = read(f"{lab}/demo/{P}/QuarkusLikeLoopDemo.java").split("\n")[35]
assert "Thread.sleep(sleepMs);" in src36, src36   # the stack trace of the text names line 36
S3 = """Search the log of a slow Quarkus service for `has been blocked for`. Quarkus keeps the blocked-thread checker of Vert.x, with its own numbers.

The source of Quarkus 3.40.1 sets up its Vert.x in the class `VertxCoreRecorder`. Three settings are different from plain Vert.x:

- Event loops: one for each CPU, at least 2, and at most one for each 10 MB of heap. Plain Vert.x starts two for each CPU.
- `quarkus.vertx.warning-exception-time`: 2 seconds. A warning above this time has a stack trace. Plain Vert.x uses 5 seconds.
- The interval of the checker: the same 2 seconds. Plain Vert.x checks each second.

The limit for one task stays at 2 seconds (`quarkus.vertx.max-event-loop-execute-time`). `QuarkusLikeLoopDemo` gives these settings to a plain Vert.x. Then one task sleeps for 5 seconds on an event loop. On the test Mac, it printed these lines (shortened):

```text
event loops: plain Vert.x 24, Quarkus rule max(2, min(8192 MB / 10, 12 cpus)) = 12
checker: a check each 2000 ms, a warning above 2000 ms, a stack trace above 2000 ms
[endpoint] Thread.sleep(5000) on vert.x-eventloop-thread-0, Context.isOnEventLoopThread()=true
[vertx-blocked-thread-checker] WARN io.vertx.core.impl.BlockedThreadChecker - Thread vert.x-eventloop-thread-0 has been blocked for 3411 ms, time limit is 2000 ms
io.vertx.core.VertxException: Thread blocked
	at java.base/java.lang.Thread.sleep(Thread.java:540)
	at workbench.nio.l06.QuarkusLikeLoopDemo.lambda$main$0(QuarkusLikeLoopDemo.java:36)
	...
[endpoint] the IO thread was busy for 5016 ms
```

The first warning has the stack trace, and the trace names your line. That is the gain of the 2 seconds. But the warning came at 3,411 ms, because the checker looks only each 2 seconds. In three runs, it came at 3,256 to 3,411 ms.

The long interval has a cost. With a task of 3 seconds, the log had no warning in three runs. The first check saw a task younger than 2 seconds, and the second check came after the end of the task. So a clean log does not prove that no endpoint blocks.

The checker only writes, as in plain Vert.x. The last line shows that the task ran its full 5 seconds.

Next action: run the box below, and write the time of the first warning that you expect."""

rows3 = [("Plain Vert.x: warning 1, with no stack trace", 2407, "2,407 ms", "stone"),
         ("Settings of Quarkus: warning 1, with the stack trace", 3411, "3,411 ms", "sky"), ("The task ends", 5016, "5,016 ms", "mint")]
rows3p = [("The limit for one task", 2000, "2,000 ms", "stone"), ("Vert.x: warning 1, no trace", 2407, "2,407 ms", "stone"),
          ("Quarkus: warning 1, with trace", 3411, "3,411 ms", "sky"), ("The task ends", 5016, "5,016 ms", "mint")]
aria3 = ("Bars: the time since the start of a task that blocks an event loop. The limit for one task is 2,000 ms. With the defaults of plain "
         "Vert.x, the first warning came at 2,407 ms, with no stack trace. With the settings of Quarkus, the first warning came at 3,411 ms, "
         "with the stack trace. The task of 5 seconds ended at 5,016 ms.")
FIG3 = figure("With the settings of Quarkus, the first warning came at 3,411 ms, and it had the stack trace",
              "The time from the start of the task to the first warning, in ms. One bar has the defaults of Vert.x, and one has the settings of Quarkus 3.40.1.",
              bars(rows3, 5016, aria3, accent=1, ref=(2000, "limit: 2,000 ms")), bars(rows3p, 5016, aria3, accent=2, wide=False),
              "One run of `QuarkusLikeLoopDemo` on the test Mac. In three runs: 3,256 to 3,411 ms. The bar of plain Vert.x is from `BlockedThreadDemo` of lesson io-05, with a task of 6 seconds.")

# ------------------------------------------------------------------ part 5
has(f"demo/{P}/VirtualVsWorkerDemo.java", "Semaphore permits = new Semaphore(20);", "virtualThreads.start(blockingCall);",
    "vertx.executeBlocking(() -> { blockingCall.run(); return null; }, false);")
has(f"demo/{K}/VirtualVsWorkerDemo.kt", "val permits = Semaphore(20)", "virtualThreads.start(blockingCall)")
S4 = """Use `@RunOnVirtualThread` for an endpoint that waits in blocking code, and put your own limit before a service that has one. The annotation removes the limit of the worker pool.

The virtual threads guide of Quarkus says what the annotation does. Quarkus calls the method on a new virtual thread, and not on an event loop or a worker thread. A virtual thread is a cheap thread of the JDK. While it waits in a blocking call, the JDK takes it off its carrier, which is the platform thread that runs it. The guide asks for Java 21 or later, and it tells you not to pool virtual threads.

`VirtualVsWorkerDemo` sends 200 requests to one IO context, and each one makes a blocking call of 100 ms. On the test Mac, it printed:

```text
worker pool (20 threads)       200 calls x 100 ms -> 1,085 ms on  20 threads,  20 calls at the same moment at the most
virtual thread for each call   200 calls x 100 ms ->   114 ms on 200 threads, 200 calls at the same moment at the most
virtual threads, Semaphore(20) 200 calls x 100 ms -> 1,067 ms on 200 threads,  20 calls at the same moment at the most
```

The first line is arithmetic: 200 calls on 20 threads are 10 rounds of 100 ms. The second line is one round, because each call has a thread of its own. Is that free? Look at the last number of the second line. The service behind the call got 200 calls at the same moment. The pool was slow, but it was also a limit.

The third line puts the limit back with a `Semaphore` of 20 permits. The time is that of the pool again: 1,067 ms. So a virtual thread does not make a slow service fast. It makes a call that waits cheap.

The guide names three costs of virtual threads:

- Pinning: the virtual thread keeps its carrier while it waits. On Java 21 to 23, a blocking call inside `synchronized` does this. From Java 24, only native code does.
- Monopolization: work that only computes keeps its carrier, because the scheduler does not interrupt it.
- Object pools: libraries such as Jackson and Netty keep objects for each thread, and they expect a small number of threads.

The guide gives one example of pinning: the PostgreSQL JDBC driver before 42.6.0, on Java 21 to 23. The test Mac runs JDK 25, and this lesson did not measure pinning.

Next action: run the box below with a pool of 40 threads, and write the time of the first line before you look."""

rows4 = [("Worker pool of 20 threads", 1085, "1,085 ms", "stone"), ("A virtual thread for each call", 114, "114 ms", "sky"),
         ("Virtual threads and Semaphore(20)", 1067, "1,067 ms", "mint")]
aria4 = ("Bars: the time for 200 blocking calls of 100 ms that arrive at the same moment. On a worker pool of 20 threads: 1,085 ms, with 20 "
         "calls at the same moment. With a new virtual thread for each call: 114 ms, with 200 calls at the same moment. With virtual threads "
         "and a semaphore of 20 permits: 1,067 ms, with 20 calls at the same moment.")
FIG4 = figure("200 calls of 100 ms took 1,085 ms on 20 workers and 114 ms on 200 virtual threads",
              "The time until 200 blocking calls of 100 ms were done in `VirtualVsWorkerDemo`, in ms, for the three versions.",
              bars(rows4, 1085, aria4, accent=1), bars(rows4, 1085, aria4, accent=1, wide=False),
              "One run on the test Mac. In three runs: 1,076 to 1,097 ms, 109 to 119 ms, and 1,057 to 1,074 ms. The short bar sent 200 calls at the same moment to the service behind it.")

# ------------------------------------------------------------------ the worked example
W1_J = """@GET @Path("/parcels/{id}")
public Parcel byId(String id) {                  // a plain value: a worker thread
    return parcels.findById(id);                 // a blocking database call
}

Price price(String parcel)                     -> WORKER         the body ran on vert.x-worker-thread-0"""
W1_K = """@GET @Path("/parcels/{id}")
fun byId(id: String): Parcel =                   // a plain value: a worker thread
    parcels.findById(id)                         // a blocking database call

Price price(String parcel)                     -> WORKER         the body ran on vert.x-worker-thread-0"""
W2_J = """@Blocking
@Transactional
@POST @Path("/parcels/{id}/label")
public Uni<Label> printLabel(String id) {
    return Uni.createFrom().item(labels.print(id));    // writes to the database in a JTA transaction
}

@Blocking Uni<Price> archived(String parcel)   -> WORKER         the body ran on vert.x-worker-thread-1"""
W2_K = """@Blocking
@Transactional
@POST @Path("/parcels/{id}/label")
fun printLabel(id: String): Uni<Label> =
    Uni.createFrom().item(labels.print(id))            // writes to the database in a JTA transaction

@Blocking Uni<Price> archived(String parcel)   -> WORKER         the body ran on vert.x-worker-thread-1"""
W3_J = """@GET @Path("/scans")
public Multi<Scan> scans() {                     // Multi: the IO thread
    return scanFeed.subscribe();                 // a source that does not block
}

Uni<Price> live(String parcel)                 -> IO_THREAD      the body ran on vert.x-eventloop-thread-0"""
W3_K = """@GET @Path("/scans")
fun scans(): Multi<Scan> =                       // Multi: the IO thread
    scanFeed.subscribe()                         // a source that does not block

Uni<Price> live(String parcel)                 -> IO_THREAD      the body ran on vert.x-eventloop-thread-0"""
W4_J = """private final Semaphore customsSlots = new Semaphore(20);

@RunOnVirtualThread
@GET @Path("/reports/customs/{day}")
public Report customs(String day) throws InterruptedException {
    customsSlots.acquire();                      // the limit of the service
    try {
        return customsClient.reportFor(day);     // blocks: the virtual thread waits
    } finally {
        customsSlots.release();
    }
}

virtual threads, Semaphore(20) 200 calls x 100 ms -> 1,067 ms on 200 threads,  20 calls at the same moment at the most"""
W4_K = """private val customsSlots = Semaphore(20)

@RunOnVirtualThread
@GET @Path("/reports/customs/{day}")
fun customs(day: String): Report {
    customsSlots.acquire()                       // the limit of the service
    try {
        return customsClient.reportFor(day)      // blocks: the virtual thread waits
    } finally {
        customsSlots.release()
    }
}

virtual threads, Semaphore(20) 200 calls x 100 ms -> 1,091 ms on 200 threads,  20 calls at the same moment at the most"""

DRILL_K = RULES_K + "\n// Add @Blocking to a JTA endpoint that returns Uni or is a suspend function:\n// the guide at 3.40.1 and the guide on the main branch disagree about the TRANSACTIONAL rule."
DRILL_J = RULES_J + "\n// Add @Blocking to a JTA endpoint that returns Uni:\n// the guide at 3.40.1 and the guide on the main branch disagree about the TRANSACTIONAL rule."

REST = "https://raw.githubusercontent.com/quarkusio/quarkus/3.40.1/docs/src/main/asciidoc/rest.adoc"
REST_MAIN = "https://raw.githubusercontent.com/quarkusio/quarkus/main/docs/src/main/asciidoc/rest.adoc"
VT = "https://raw.githubusercontent.com/quarkusio/quarkus/main/docs/src/main/asciidoc/virtual-threads.adoc"
REC = "https://raw.githubusercontent.com/quarkusio/quarkus/3.40.1/extensions/vertx/runtime/src/main/java/io/quarkus/vertx/core/runtime/VertxCoreRecorder.java"
CONF = "https://raw.githubusercontent.com/quarkusio/quarkus/3.40.1/extensions/vertx/runtime/src/main/java/io/quarkus/vertx/core/runtime/config/VertxConfiguration.java"
POOL = "https://raw.githubusercontent.com/quarkusio/quarkus/3.40.1/core/runtime/src/main/java/io/quarkus/runtime/ThreadPoolConfig.java"
JTA = "https://raw.githubusercontent.com/quarkusio/quarkus/3.40.1/extensions/narayana-jta/runtime/src/main/java/io/quarkus/narayana/jta/runtime/interceptor/TransactionalInterceptorBase.java"

# ------------------------------------------------------------------ the record
L = {
 "id": "io-06",
 "format": 2,
 "title": "Quarkus on Vert.x: IO threads, workers and virtual threads",
 "minutes": 60,
 "goal": "By the end, you can say which thread runs a Quarkus REST endpoint from its signature and its annotations. You can find an endpoint that blocks an IO thread and repair its label. You can decide between a worker thread and `@RunOnVirtualThread` for an endpoint that waits.",
 "before": [
  {"id": "io-05", "idea": "Vert.x runs each handler on an event loop, and a blocking call on that thread makes each other handler wait."},
  {"id": "vt-03", "idea": "A virtual thread makes a blocking call cheap, and a semaphore gives back the limit that a pool had."}
 ],
 "warmup": {
  "q": "A Quarkus endpoint has the body `return Uni.createFrom().item(repository.findById(id));`. `findById` is a blocking database call of 300 ms. Which thread makes the call?",
  "options": ["A worker thread, because the call blocks", "The IO thread, because the method returns `Uni`", "A new virtual thread, one for each request",
              "The thread that later subscribes to the `Uni` and reads its result"],
  "answer": 1,
  "why": "Quarkus REST selects the thread from the signature, and `Uni` selects the IO thread. Java evaluates `findById` before `item` gets its value. In `LabelTrapDemo`, four lookups of 300 ms with this label took 1,226 ms on one event loop."
 },
 "sections": [
  {"h": "The return type selects the thread of an endpoint", "body": S0, "figure": FIG0,
   "refs": [{"title": "Quarkus REST guide at 3.40.1: execution model (source)", "url": REST, "kind": "docs"},
            {"title": "ThreadPoolConfig at Quarkus 3.40.1: the size of the worker pool (source)", "url": POOL, "kind": "read"}],
   "try": {"title": "Predict the thread of four endpoints", "minutes": 3,
    "steps": ["Open `DispatchDemo`, and read the eight signatures in `main`.",
              "Write the thread that you expect for the first four signatures.",
              "Run the command of the box from the `labs` folder, and compare."],
    "code": jv("DispatchDemo"),
    "expect": "`price` runs on `vert.x-worker-thread-0`. `live`, `label` and `track` run on `vert.x-eventloop-thread-0`. On the test Mac, the output was the same in three Java runs and in the Kotlin runs. The last four lines are for the next part."}},
  {"h": "An annotation wins over the return type", "body": S1, "figure": FIG1,
   "refs": [{"title": "Quarkus REST guide on the main branch: execution model (source)", "url": REST_MAIN, "kind": "docs"}],
   "try": {"title": "Remove one rule", "minutes": 3,
    "steps": ["Run the command of the box, and read line 7: the `@Transactional` signature.",
              "In `target`, put `//` before the line with `Marker.TRANSACTIONAL`. That is the rule of the main branch.",
              "Run the command again, and read line 7.",
              "Remove the `//`."],
    "code": jv("DispatchDemo"),
    "expect": "With the rule, line 7 gives `WORKER` and `vert.x-worker-thread-2`. Without it, the return type decides, and line 7 gives `IO_THREAD` and `vert.x-eventloop-thread-0`. The other seven lines do not change."}},
  {"h": "A wrong label blocks the IO thread", "body": S2, "figure": FIG2,
   "refs": [{"title": "TransactionalInterceptorBase at Quarkus 3.40.1 (source)", "url": JTA, "kind": "read"}],
   "try": {"title": "Give one body three labels", "minutes": 3,
    "steps": ["Write the time that you expect for each of the three labels, with four requests.",
              "Run the command of the box.",
              "Add `-Pargs=8` to the command, and run it again with eight requests."],
    "code": jv("LabelTrapDemo"),
    "expect": "With four requests on the test Mac: 312 to 323 ms, 1,217 to 1,234 ms and 307 to 310 ms. With eight requests, the `Uni` line took 2,443 to 2,453 ms, and the two worker lines stayed at 308 to 315 ms. The guard failed after 0 to 5 ms. Your times are different."}},
  {"h": "Quarkus gives Vert.x one event loop for each CPU and a check each 2 seconds", "body": S3, "figure": FIG3,
   "refs": [{"title": "VertxCoreRecorder at Quarkus 3.40.1 (source)", "url": REC, "kind": "read"}],
   "try": {"title": "Block an IO thread with the settings of Quarkus", "minutes": 3,
    "steps": ["Write the time of the first warning that you expect, for a block of 5 seconds.",
              "Run the command of the box. It takes about 7 seconds.",
              "Add `-Pargs=3000` to the command, and count the warnings."],
    "code": jv("QuarkusLikeLoopDemo"),
    "expect": "With 5,000 ms: one warning with a stack trace, at 3,256 to 3,411 ms on the test Mac. The Kotlin run gave 3,319 ms. With 3,000 ms: no warning in three runs, and the line `the IO thread was busy for 3015 ms`. The first line gives 12 event loops for 12 CPUs and a heap of 8,192 MB. Your numbers are different."}},
  {"h": "A virtual thread for each call removes the limit of the pool", "body": S4, "figure": FIG4,
   "refs": [{"title": "Quarkus virtual threads guide (source)", "url": VT, "kind": "docs"}],
   "try": {"title": "Compare a pool with virtual threads", "minutes": 3,
    "steps": ["Write the three times that you expect, for 200 calls of 100 ms.",
              "Run the command of the box.",
              "Add `-Pargs=40` to the command, and run it again with a pool of 40 threads."],
    "code": jv("VirtualVsWorkerDemo"),
    "expect": "On the test Mac: 1,076 to 1,097 ms on 20 threads, and 109 to 119 ms on 200 threads. With the semaphore: 1,057 to 1,074 ms. With a pool of 40 threads, the first line was 550 to 555 ms: five rounds of 100 ms. The other two lines do not use the pool. Your times are different."}}
 ],
 "analogy": "A company runs post offices, and each office has one rule board for jobs. Each job comes in through the door to the counter clerk, and the board reads only its label. A job with the label quick stays with the clerk, and a job with no label goes to the back office. A job with the stamp helper gets a temporary helper for that one job. A floor manager walks past each clerk one time in 2 seconds. The picture breaks at the label: a real clerk notices a slow job with the label quick, and Quarkus does not.",
 "in_your_world": "You meet these rules in each Quarkus REST service. In a review, read the return type and the annotations of each endpoint before the body. Search for `Uni` or `suspend` together with a repository, a JDBC call or a blocking client. Search the log for `has been blocked for`, and know that a block of 3 seconds can pass with no warning. Before you add `@RunOnVirtualThread`, find the limit of the service behind the call.",
 "mistake": "The usual mistake is to return `Uni` from an endpoint to make it reactive, and to keep the blocking call in the body. The code compiles, and a test with one request passes. Under load, each call blocks an event loop: 1,226 ms for four lookups of 300 ms in `LabelTrapDemo`. Return a plain value, or add `@Blocking`: 310 ms in the same demo.",
 "compare": {
  "title": "The rules of the lab model in Java and in Kotlin",
  "java": {"title": "DispatchDemo.java", "src": RULES_J},
  "kotlin": {"title": "DispatchDemo.kt", "src": RULES_K},
  "note": "The two versions apply the same rules from the top. Java uses early returns, and Kotlin uses a `when` with no subject.\n\nThe difference that matters is in Quarkus. Java has no `suspend`, so a Java endpoint is non-blocking only by its return type. A Kotlin `suspend` function with a plain return type runs on the IO thread too. `suspend` frees the thread only where the code suspends, and a blocking database call does not suspend."
 },
 "worked": {
  "title": "Select the thread for four endpoints of the post office",
  "steps": [
   {"say": "A tracking lookup reads the parcel from a database with a blocking driver. Return a plain value. The rule sends the method to a worker thread, and nothing more is necessary. The Quarkus code of this example has no run in the lab. `DispatchDemo` ran the same kind of signature on `vert.x-worker-thread-0`.",
    "code": W1_J, "lang": "java", "alt_lang": "kotlin", "alt_code": W1_K},
   {"say": "An endpoint records a label in a JTA transaction, and a client library needs a `Uni`. The two versions of the guide disagree about `@Transactional`. Add `@Blocking`, and each version gives a worker thread. Without it, the trap of part 3 is possible: 1,226 ms for four lookups of 300 ms.",
    "code": W2_J, "lang": "java", "alt_lang": "kotlin", "alt_code": W2_K},
   {"say": "A feed of parcel scans comes from a client that does not block. `Multi` is the type of Mutiny for many results, and the rule treats it as `Uni`. The method stays on the IO thread, with no change of thread. `DispatchDemo` ran the `Uni` signature on `vert.x-eventloop-thread-0`.",
    "code": W3_J, "lang": "java", "alt_lang": "kotlin", "alt_code": W3_K},
   {"say": "A customs report calls a slow web service that accepts 20 calls at the same moment, and 200 requests arrive in one burst. Give each request a virtual thread, and put the limit of the service back with a semaphore. In `VirtualVsWorkerDemo`, 200 calls of 100 ms then took 1,067 ms, with 20 calls at the same moment at the most.",
    "code": W4_J, "lang": "java", "alt_lang": "kotlin", "alt_code": W4_K}
  ]
 },
 "lab": {
  "title": "Model the rule board of Quarkus on plain Vert.x",
  "minutes": 15,
  "files": [f"{lab}/main/{K}/Dispatcher.kt", f"{lab}/main/{K}/Endpoint.kt"],
  "run": "./gradlew :nio:test --tests 'workbench.nio.l06.*' --offline",
  "steps": [
   "Run the tests. All seven fail with `NotImplementedError`. Read `Endpoint.kt` for the types of an endpoint.",
   "Write `DispatchRules.target` as a `when` with the four rules of its KDoc, from the top. Run the tests. Four pass.",
   "Write `BlockingGuard.check`. Write `Dispatcher.invoke` with `server.runOnContext`, and use the one-argument `vertx.executeBlocking(task)` for a worker.",
   "Run the tests. Six pass. Read the failure of the overlap test: a total of about 1,200 ms.",
   "Pass `false` as the second argument of `executeBlocking`. Run the tests until all seven pass."
  ],
  "hints": [
   "`Marker.BLOCKING in endpoint.markers` tests one annotation. `Context.isOnEventLoopThread()` is the check of the guard.",
   "Make a promise with `Promise.promise<T>()`. Complete it with `complete(value)` or `fail(e)`, and return its `future()`. For a worker, `.onComplete(promise)` passes the result on.",
   "Give the `Callable` an explicit type: `val task: Callable<T> = Callable { body() }`. Each request uses the one `server` context, so an ordered `executeBlocking` puts the four calls in one queue."
  ],
  "done_when": "All seven tests in `DispatcherTest` pass in two runs, and you saw the failure `[4 x 300 ms on the worker pool, total ms]` of the one-argument version."
 },
 "drill": {
  "title": "Write the rules from memory",
  "minutes": 4,
  "prompt": "Close this page. Write a function that takes the return kind and the annotations of an endpoint. It returns `IO_THREAD`, `WORKER` or `VIRTUAL_THREAD`, by the rules of the Quarkus REST guide at 3.40.1. Then name the annotation that you add to a JTA endpoint that returns `Uni`, and say why.",
  "answer": {"lang": "kotlin", "src": DRILL_K, "alt": {"lang": "java", "src": DRILL_J}}
 },
 "recap": [
  "A plain return value sends an endpoint to a worker thread, and `Uni`, `Multi`, `CompletionStage`, `Publisher` or `suspend` keeps it on the IO thread.",
  "`@Blocking` and `@NonBlocking` win over the return type, and `@Blocking` is the safe label for a JTA endpoint that returns `Uni`.",
  "A blocking call in a `Uni` endpoint runs on the IO thread: four lookups of 300 ms took 1,226 ms, and 310 ms with `@Blocking`.",
  "With the settings of Quarkus, the first warning has the stack trace, but a block of 3 seconds gave no warning.",
  "A virtual thread for each call took 114 ms for 200 calls of 100 ms, and it sent 200 calls at the same moment."
 ],
 "quiz": [
  {"q": "A Quarkus 3.40 endpoint has no annotation. Which signature runs on the IO thread?",
   "options": ["`public Parcel get(String id)`", "`public List<Parcel> recent()`", "`public Uni<Parcel> get(String id)`",
               "`public Response cancel(String id, String reason)`"],
   "answer": 2,
   "why": "Only `Uni` is in the list of the guide: `Uni`, `Multi`, `CompletionStage`, `Publisher` and Kotlin `suspend`. The other three return a plain value, so they run on a worker thread. `DispatchDemo` ran the `Uni` signature on `vert.x-eventloop-thread-0`."},
  {"q": "A Kotlin endpoint is `suspend fun track(id: String): Status = repository.track(id)`. The repository uses a blocking database driver. What happens under load?",
   "options": ["Nothing: a `suspend` function never blocks a thread", "It runs on the IO thread, and each database call blocks an event loop",
               "Quarkus sees the database call in the body and moves the method to a worker thread", "It runs on a new virtual thread, so the call is cheap"],
   "answer": 1,
   "why": "The guide treats a `suspend` function as `Uni`: it runs on the IO thread. `suspend` frees the thread only where the code suspends, and a blocking call does not. Quarkus reads only the signature. Use a plain function, `@Blocking` or a non-blocking client."},
  {"q": "A Quarkus log has one blocked-thread warning for a block of 5 seconds. It came at 3,300 ms, and it has a stack trace. Plain Vert.x warns near 2,400 ms with no trace. Why the difference?",
   "options": ["Quarkus sets the stack-trace time and the check interval to 2 seconds", "Quarkus raises the limit for one task to 3 seconds",
               "Quarkus starts half as many event loops, so each loop needs more time to see a block", "The stack trace shows that Quarkus stopped the thread"],
   "answer": 0,
   "why": "Quarkus 3.40.1 sets `warning-exception-time` to 2 seconds, and its recorder copies that value into the check interval. So the first warning has the trace, and it comes at the first check after 2 seconds: 3,256 to 3,411 ms in `QuarkusLikeLoopDemo`. The checker only writes."},
  {"q": "A Vert.x consumer calls `vertx.executeBlocking(job)` with one argument for each message. Six messages arrive at the same moment, and each job blocks for 300 ms. How long until all six have a reply?",
   "options": ["About 300 ms", "About 1,800 ms", "About 600 ms", "It does not end: the event loop waits for itself"],
   "answer": 1,
   "why": "The one-argument `executeBlocking` is ordered for each context, so the six jobs wait in one queue. `PriceDeskDemo` measured 1,837 ms, and 310 ms with `false`. The `Dispatcher` of this lab passes `false` for the same reason.",
   "from": "io-05"},
  {"q": "A customs report endpoint calls a blocking web service that takes 2 seconds and accepts 50 calls at the same moment. Bursts of 500 requests arrive. Which design fits?",
   "options": ["Return `Uni`, and call the service in the body", "A plain return value, with `quarkus.thread-pool.max-threads` set to 500 threads",
               "`@NonBlocking`, so that it uses no worker thread", "`@RunOnVirtualThread`, with a semaphore of 50 permits before the call"],
   "answer": 3,
   "why": "The call blocks, so `Uni` and `@NonBlocking` put it on the IO thread. A virtual thread makes each call that waits cheap, and the semaphore keeps the limit of the service. In `VirtualVsWorkerDemo`, 200 virtual threads with 20 permits made 20 calls at the most. A pool of 500 threads sends 500 calls to a service that accepts 50."}
 ],
 "flashcards": [
  {"front": "Which return types keep a Quarkus REST endpoint on the IO thread?", "back": "`Uni`, `Multi`, `CompletionStage`, `Publisher`, and a Kotlin `suspend` function. A plain value goes to a worker thread."},
  {"front": "Where can you put `@Blocking` and `@NonBlocking`?", "back": "On a method, on a class, or on the `jakarta.ws.rs.core.Application` class. There it is the default for each method with no annotation."},
  {"front": "Does `@Transactional` make a Quarkus REST method blocking?", "back": "The guide at 3.40.1 says yes. The guide on the main branch says no, from 3.35. Put `@Blocking` on a JTA endpoint that returns `Uni`."},
  {"front": "How many event loops does Quarkus 3.40.1 start by default?", "back": "`max(2, min(heap MB / 10, CPUs))`: 12 on the test Mac, where plain Vert.x starts 24."},
  {"front": "Why does the first blocked-thread warning of Quarkus have a stack trace?", "back": "`quarkus.vertx.warning-exception-time` is 2 seconds, the same as the limit. The checker also looks only each 2 seconds, so a block of 3 seconds gave no warning."},
  {"front": "Why does `Uni.createFrom().item(repo.find(id))` block the IO thread?", "back": "Java evaluates `repo.find(id)` before it calls `item`, on the thread of the endpoint. `Uni` selects the IO thread for that endpoint."},
  {"front": "Three costs of virtual threads in the Quarkus guide?", "back": "Pinning (native code, and `synchronized` on Java 21 to 23), monopolization by work that only computes, and object pools that libraries keep for each thread."}
 ],
 "terms": [
  {"term": "IO thread", "plain": "The name of Quarkus for an event-loop thread of Vert.x. Each request arrives on one."},
  {"term": "Worker thread", "plain": "A thread of the pool of Quarkus that can block. It runs endpoints with a plain return value or `@Blocking`."},
  {"term": "Endpoint", "plain": "A method that answers one kind of HTTP request, for example `GET /prices/P-17`."},
  {"term": "Uni", "plain": "The type of the Mutiny library for one result that comes later. `Multi` is the type for many results."},
  {"term": "@Blocking and @NonBlocking", "plain": "Annotations that select a worker thread or the IO thread, whatever the return type is."},
  {"term": "@RunOnVirtualThread", "plain": "An annotation that runs the endpoint on a new virtual thread, with no pool and no limit."},
  {"term": "Pinning", "plain": "A virtual thread that keeps its carrier thread while it waits."},
  {"term": "Monopolization", "plain": "Work on a virtual thread that only computes and never waits, so it keeps its carrier."}
 ],
 "explain_back": {
  "prompt": "A colleague changed a database endpoint to return `Uni`, to make it reactive. Under load, the latency went up. Explain what Quarkus does with that endpoint and what the colleague can do.",
  "answer": "Quarkus REST selects the thread from the signature, as a rule board that reads only the label of a job. `Uni` is a promise that the method does not block, so Quarkus runs it on the IO thread, an event loop of Vert.x. The blocking call in the body then runs on that event loop, and each other connection of the loop waits. Before the change, the plain return value put the call on a worker thread. The colleague can return a plain value again, add `@Blocking`, or use a non-blocking database client. If the limit of the worker pool was the reason, `@RunOnVirtualThread` with a limit before the database is a fourth way."
 },
 "deeper": {
  "minutes": 8,
  "body": "Three details of the Quarkus documents help when you look for the thread of a piece of code.\n\nA request filter runs on the thread of its endpoint. The REST guide at 3.40.1 says that the filters of a `@Blocking` endpoint run on the worker thread. The other filters run on the event-loop thread. So a filter with a blocking lookup blocks the IO thread for each non-blocking endpoint. `@ServerRequestFilter(nonBlocking = true)` puts a filter on the IO thread, and a pre-matching filter runs there each time.\n\nThe settings of Vert.x are under `quarkus.vertx`. The [source at 3.40.1](" + CONF + ") has `event-loops-pool-size`, `max-event-loop-execute-time` (2 seconds), `warning-exception-time` (2 seconds) and `max-worker-execute-time` (60 seconds). It marks `worker-pool-size` as deprecated, and it names `quarkus.thread-pool.max-threads` in its place. The source has no setting for the interval of the checker: the recorder copies `warning-exception-time` into it.\n\nTo find the thread of your own code, print `Thread.currentThread().getName()`, as the demos of this lesson do. An event-loop thread of Vert.x has the name `vert.x-eventloop-thread-N`. For the `@Transactional` rule of your Quarkus version, only a test of a real service gives the answer. This lesson has no such test."
 },
 "sources": [
  {"title": "Quarkus REST guide at 3.40.1 (source)", "url": REST},
  {"title": "Quarkus REST guide on the main branch (source)", "url": REST_MAIN},
  {"title": "Quarkus virtual threads guide (source)", "url": VT},
  {"title": "VertxCoreRecorder at Quarkus 3.40.1: event loops and the checker", "url": REC},
  {"title": "TransactionalInterceptorBase at Quarkus 3.40.1", "url": JTA}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/io06_stage.py)
from io06_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/io-06.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
