"""Lesson io-05, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/io-05.py

Each number in this lesson comes from a run on the test Mac (Apple M2 Max, 12 cores, macOS 27.0.1,
OpenJDK 25.0.5, Vert.x 5.2.3 on Netty 4.2.20.Final). The runs are listed in brief/retrofit/io-05.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, compare, figure, iso

lab = "labs/nio/src"
P = "java/workbench/nio/l05"
K = "kotlin/workbench/nio/l05"
read = lambda p: (ROOT / p).read_text()
demo = lambda name: f"./gradlew -q :nio:demo -Pmain=workbench.nio.l05.{name} --offline"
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

# ------------------------------------------------------------------ part 1 (the video is on this part)
has(f"demo/{P}/OneAtATimeDemo.java", "int count;", "static int direct;", "fourThreads(() -> direct++);")
S0 = """Keep the data of a handler in plain fields, with no lock. Vert.x runs each handler of a context on one thread, one call at a time.

Vert.x is a toolkit for network programs. Vert.x 5.2.3, the version of this lab, runs on the event loops of Netty 4.2.20. An event loop is one thread that runs many small tasks, one after the other. Vert.x adds rules about the thread that runs your code. Three terms carry the rules:

- A handler is code of yours that Vert.x calls when a request arrives, a timer fires or a message comes.
- A context is the home of a handler. It decides the thread of each call.
- An event-loop context stays on one event loop for all its life.

When you register a handler, Vert.x keeps the context of that moment, and each call of the handler runs there. The documentation of Vert.x gives the promise: a handler is never executed concurrently. For an event-loop context, the same event loop calls it each time.

The example of this lesson is a post office with desks. A desk has drawers, and one clerk serves it. `OneAtATimeDemo` tests the promise with a plain `int`. Four threads add to the number, 250,000 times each: first directly, then with a message to one desk. On the test Mac, it printed:

```text
4 threads, 250,000 increments each, a plain int with no lock
direct from the 4 threads   -> count = 362,797 of 1,000,000
in a handler of one verticle -> count = 1,000,000 of 1,000,000, handler threads [vert.x-eventloop-thread-0]
```

The direct count lost 637,203 additions, because `direct++` on four threads is a race. In three runs, the count was 362,588 to 368,504. The handler lost none. One thread ran the 1,000,000 calls, one after the other.

The promise has a price. While a handler runs, its event loop does nothing else, so each other handler of that loop waits. How many event loops does Vert.x start? Two for each core: `ContextsDemo` printed `default event loops: 24 (cpus=12)` on the test Mac.

Next action: run the box below, and write the two counts that you expect before you look."""

def adders(wide):
    label = ("The same four threads with 250,000 additions each, and one plain int. Direct: the four threads write the int at the same time, and the count is 362,797, so 637,203 additions "
             "are lost. In a handler: the four threads send one message for each addition, one event-loop thread takes the messages one at a time, and the count is 1,000,000.")
    X = [34, 118, 202, 286]
    def draw(one):
        def d(s, x, y):
            s.text(x + 160, y + 10, "4 threads, 250,000 additions each", "cap sm mute")
            for i, c in enumerate(X):
                s.card(x + c - 32, y + 18, 64, 32, f"T{i + 1}", "stone")
            if one:
                for c in X:
                    s.line(x + c, y + 53, x + 160 + (c - 160) * .55, y + 82, "ln", True)
                s.card(x + 40, y + 88, 240, 46, "One event-loop thread", "acc", sub="takes one message at a time")
                s.line(x + 160, y + 137, x + 160, y + 166, "ln", True)
            else:
                for c in X:
                    s.line(x + c, y + 53, x + 160 + (c - 160) * .45, y + 166, "ln", True)
            s.card(x + 40, y + 172, 240, 48, f"count = {'1,000,000' if one else '362,797'}", "mint" if one else "lilac", sub="no addition is lost" if one else "637,203 additions are lost")
        return d
    return compare(label, 224, ("Direct", draw(False)), ("In a handler", draw(True)), wide)

FIG0 = figure("Four threads that write one int lose additions, and one handler thread loses none",
              "The way of 1,000,000 additions to a plain `int` with no lock, in the two versions of `OneAtATimeDemo`.",
              adders(True), adders(False),
              "One run on the test Mac. In three runs, the direct count was 362,588 to 368,504, and the count of the handler was 1,000,000 each time.")

# ------------------------------------------------------------------ part 2
DESK_J = """public class WeighingDesk extends VerticleBase {
    @Override
    public Future<?> start() {
        return vertx.eventBus().<JsonObject>consumer("desk.weigh", msg ->
                msg.reply(new JsonObject().put("status", "ACCEPTED"))
        ).completion();                                  // complete when the consumer is registered
    }
}

vertx.deployVerticle(WeighingDesk::new, new DeploymentOptions().setInstances(2));"""
DESK_K = """class WeighingDesk : VerticleBase() {
    override fun start(): Future<*> =
        vertx.eventBus().consumer<JsonObject>("desk.weigh") { msg ->
            msg.reply(JsonObject().put("status", "ACCEPTED"))
        }.completion()                                   // complete when the consumer is registered
}

vertx.deployVerticle(::WeighingDesk, DeploymentOptions().setInstances(2))"""
has(f"solution/{P}/WeighingDesk.java", "public class WeighingDesk extends VerticleBase {", "public Future<?> start() {", ".completion();")
has(f"test/{P}/VerticleTest.java", "vertx.deployVerticle(WeighingDesk::new, new DeploymentOptions().setInstances(2))")
has(f"demo/{K}/EventBusDemo.kt", "vertx.deployVerticle(::KtGreeter, DeploymentOptions().setInstances(2))")
S1 = f"""Put your code in a verticle, and deploy one instance for each core that the work needs. A verticle is a class that you deploy into Vert.x, and each deployed instance gets a context of its own. In the post office, an instance is a desk: it has its drawers (the fields), its handlers and its one clerk.

In Vert.x 5 you extend `VerticleBase`, and `start()` returns a `Future`. A future is an object that gets its result later. The deployment is complete when that future is complete. This is the first version of the weighing desk of the lab:

{pair(DESK_J, DESK_K)}

Read the last line first. Two instances need a factory, because each instance is an object of its own. In 5.2.3 the factory is a `Supplier`, and the documentation still says `Callable`. Each instance gets its own event-loop context. Inside one instance, no two threads run code at the same time, so its fields need no lock.

The threading model in `DeploymentOptions` selects the kind of context. `ContextsDemo` deploys one verticle of each kind. On the test Mac, it printed:

```text
default event loops: 24 (cpus=12), default worker pool: 20
[EVENT_LOOP] start() on vert.x-eventloop-thread-0 eventLoopCtx=true workerCtx=false
[WORKER] start() on vert.x-worker-thread-0 eventLoopCtx=false workerCtx=true
[VIRTUAL_THREAD] start() on vert.x-virtual-thread-0 (virtual) eventLoopCtx=false workerCtx=false
```

- `EVENT_LOOP` is the default. Its code must not block.
- `WORKER` runs on the worker pool: 20 threads that can block. The documentation says that different threads can run a worker verticle at different times, but never two at one time.
- `VIRTUAL_THREAD` runs on virtual threads. The documentation says that this model needs Java 21.

The desk picture breaks at the worker verticle. A real desk keeps its clerk all day. A worker desk can get a different clerk for each job.

Next action: run the box below, and write the thread name of each line before you look."""

ISO1 = iso("io-05", "desks")   # the scene is in brief/gen/iso/io-05.js
FIG1 = figure("Two instances of one verticle have two contexts, and each one has its own fields",
              "The post office after `setInstances(2)`. Each desk is one instance: the drawers are its fields, the bell is its handler, and the clerk is its one event-loop thread.",
              ISO1["svg"], ISO1["phone"],
              "`deployVerticle(WeighingDesk::new, ...)` makes the two objects. No link goes from one desk to the other: to talk, they send a message.", legend=ISO1["legend"])

# ------------------------------------------------------------------ part 3
has(f"demo/{P}/EventBusDemo.java", 'eb.publish("news", "release 1.0");', 'eb.<String>request("greet", "dev" + i)')
S2 = """Send a message to an address when one desk needs another desk. The event bus is the message system inside one `Vertx` object. An address is a string, for example `desk.weigh`. A consumer is a handler that you register for one address. In the post office, the event bus is the mail tubes between the desks, and each tube has a name.

Three methods send a message:

- `send(address, msg)` gives the message to one consumer of the address.
- `request(address, msg)` does the same, and it returns a `Future` of the reply.
- `publish(address, msg)` gives the message to each consumer of the address.

`EventBusDemo` deploys two instances of a `Greeter` verticle. It sends four requests, and then it publishes one message. On the test Mac, it printed:

```text
request greet #0 -> hello dev0 from instance#2 on vert.x-eventloop-thread-0
request greet #1 -> hello dev1 from instance#1 on vert.x-eventloop-thread-1
request greet #2 -> hello dev2 from instance#2 on vert.x-eventloop-thread-0
request greet #3 -> hello dev3 from instance#1 on vert.x-eventloop-thread-1
publish news:
   [news] instance#1 got 'release 1.0'
   [news] instance#2 got 'release 1.0'
```

The two instances answered in turn, each on its own event loop. So two instances of one verticle share the work of one address. The documentation calls the choice a non-strict round-robin. Do not build on an exact sequence. In six runs, the instances took turns each time, and the first answer came from instance 1 in two of the runs.

`publish` reached the two instances. The sequence of the two `[news]` lines changed between the runs.

The event bus is no message store. The documentation says that Vert.x does its best to deliver a message, and that a message can get lost if the event bus fails. It tells you to make each handler idempotent: a second delivery of the same message does no harm.

Which types can a message have? The documentation lists the basic types, strings, buffers and JSON objects. Each other type needs a codec that you register.

Next action: run the box below, and write the instance that answers each of the four requests."""

def bus(wide):
    label = ("The same two instances with two methods of the event bus. request on the address greet: dev0 goes only to instance 2, and the next message, dev1, goes only to instance 1. "
             "publish on the address news: the one message, release 1.0, goes to instance 1 and also to instance 2.")
    def draw(top, sub, a, b, ha, hb, out):
        def d(s, x, y):
            s.card(x, y, 320, 46, top, "sky", sub=sub)
            for c, t, hue, name in ((75, a, ha, "instance#1"), (245, b, hb, "instance#2")):
                s.line(x + c, y + 49, x + c, y + 64, "ln")
                s.card(x + c - 62, y + 66, 124, 30, t, hue)
                s.line(x + c, y + 98, x + c, y + 120, "ln", True)
                s.card(x + c - 75, y + 126, 150, 46, name, "mint", sub=out)
        return d
    return compare(label, 176, ("request: one consumer", draw('request("greet", ...)', "two messages, one for each instance", "then dev1", "first dev0", "peach", "peach", "answers it")),
                   ("publish: each consumer", draw('publish("news", ...)', "one message", "release 1.0", "release 1.0", "peach", "acc", "gets it")), wide)

FIG2 = figure("request gives a message to one consumer, and publish gives it to each consumer",
              "Two instances of `Greeter` in `EventBusDemo`, with a consumer each for the two addresses. The cards on the arrows are the messages.",
              bus(True), bus(False),
              "One run on the test Mac. In six runs, the two instances took turns for `request`. The documentation promises only a non-strict round-robin.")

# ------------------------------------------------------------------ part 4
has(f"demo/{P}/EventBusDemo.java", 'eb.request("silent", "x", new DeliveryOptions().setSendTimeout(timeoutMs))', 'm.fail(42, "boom from instance#" + id)')
has(f"demo/{K}/EventBusDemo.kt", 'eb.request<Any>("silent", "x", DeliveryOptions().setSendTimeout(timeoutMs))')
S3 = f"""Set a timeout on each request. A request that fails gives a `ReplyException`, and its `failureType()` says which of three things went wrong. `EventBusDemo` makes each one. On the test Mac, it printed:

```text
request nobody -> NO_HANDLERS code=-1 message=No handlers for address nobody, after 3 ms
request fail -> RECIPIENT_FAILURE code=42 message=boom from instance#1, after 1 ms
request silent (timeout 300 ms) -> TIMEOUT, after 308 ms
default request timeout: 30000 ms
```

- `NO_HANDLERS`: no consumer is registered for the address.
- `RECIPIENT_FAILURE`: the consumer called `msg.fail(42, ...)`. The requester gets the code and the text.
- `TIMEOUT`: no reply came in time.

The first two failures came in 3 ms and 1 ms. Look at the third line. The consumer of `silent` took the message and sent no reply. The requester learned this after 308 ms, because it set a timeout of 300 ms:

{pair('eb.request("silent", "x", new DeliveryOptions().setSendTimeout(timeoutMs))', 'eb.request<Any>("silent", "x", DeliveryOptions().setSendTimeout(timeoutMs))')}

With no option, the requester waits for the default, which is 30,000 ms. A handler that waits 30 seconds for a lost reply keeps its own caller for 30 seconds too. In three runs, the timeout came after 303 to 308 ms.

What does a timeout not tell you? It does not say that the consumer did no work. The consumer possibly did the work, and only the reply is late or lost. So send the request again only if the consumer is idempotent.

Next action: run the box below, and write the failure type that you expect for each of the three addresses."""

rows3 = [("NO_HANDLERS", 3, "3 ms", "stone"), ("RECIPIENT_FAILURE", 1, "1 ms", "stone"), ("TIMEOUT, set to 300 ms", 308, "308 ms", "sky")]
rows3p = [("NO_HANDLERS", 3, "3 ms", "stone"), ("RECIPIENT_FAILURE", 1, "1 ms", "stone"), ("TIMEOUT, set to 300 ms", 308, "308 ms", "sky")]
aria3 = ("Bars: the time until a request on the event bus failed, for three failure types. NO_HANDLERS, no consumer for the address: 3 ms. "
         "RECIPIENT_FAILURE, the consumer called fail: 1 ms. TIMEOUT with a timeout of 300 ms, the consumer sent no reply: 308 ms.")
FIG3 = figure("A consumer that sent no reply kept the requester for 308 ms, with a timeout of 300 ms",
              "The time until the `Future` of a request failed in `EventBusDemo`, in ms, for each of the three failure types.",
              bars(rows3, 308, aria3, accent=2), bars(rows3p, 308, aria3, accent=2, wide=False),
              "One run on the test Mac. In three runs: 0 to 3 ms, 1 ms, and 303 to 308 ms. With no `setSendTimeout`, the last bar is the default of 30,000 ms.")

# ------------------------------------------------------------------ part 5
src27 = read(f"{lab}/demo/{P}/BlockedThreadDemo.java").split("\n")[26]
assert "Thread.sleep(sleepMs);" in src27, src27   # the stack trace of the text names line 27
S4 = """Search the log of a slow Vert.x service for `has been blocked for`. Vert.x writes this warning when one task keeps an event loop for more than 2 seconds.

Vert.x calls its main rule the golden rule: do not block the event loop. The documentation gives examples of a block: `Thread.sleep()`, a wait for a lock, and a loop that spins. It also gives a budget. An event loop that handles 10,000 HTTP requests in a second has 0.1 ms for each request.

A thread with the name `vertx-blocked-thread-checker` looks at each event loop one time in a second. `BlockedThreadDemo` prints the three default numbers. Then one task sleeps for 6 seconds on an event loop. On the test Mac, it printed these lines (shortened):

```text
checker defaults: a check each 1000 ms, a warning above 2000 ms, a stack trace above 5000 ms
[handler] 1 task(s), Thread.sleep(6000) in each, on vert.x-eventloop-thread-0
[vertx-blocked-thread-checker] WARN io.vertx.core.impl.BlockedThreadChecker - Thread vert.x-eventloop-thread-0 has been blocked for 2407 ms, time limit is 2000 ms
... has been blocked for 3418 ms, time limit is 2000 ms
... has been blocked for 4428 ms, time limit is 2000 ms
... has been blocked for 5436 ms, time limit is 2000 ms
io.vertx.core.VertxException: Thread blocked
	at java.base/java.lang.Thread.sleep(Thread.java:540)
	at workbench.nio.l05.BlockedThreadDemo.lambda$main$0(BlockedThreadDemo.java:27)
	...
	at io.netty.channel.SingleThreadIoEventLoop.run(SingleThreadIoEventLoop.java:228)
[handler] the event loop was busy for 6005 ms
```

The first warning came at 2,407 ms and not at 2,000 ms, because the checker looks one time in a second. In three runs, it came at 2,407 to 2,612 ms. The fourth warning was above 5,000 ms, so it has a stack trace: the list of the method calls that the thread is in. The trace names your line, and it ends in the event loop class of Netty.

The checker only writes. The last line shows that the task ran its full 6 seconds. Nothing interrupted it.

The checker also measures one task at a time. With the arguments `300 10`, the demo runs ten tasks of 300 ms, one after the other, on one event loop. On the test Mac, the loop was busy for 3,053 ms, and the log had no warning. Short blocking calls do not show in the log.

Next action: run the box below, and write the time of the first warning that you expect."""

rows4 = [("Warning 1", 2407, "2,407 ms", "sky"), ("Warning 2", 3418, "3,418 ms", "stone"), ("Warning 3", 4428, "4,428 ms", "stone"),
         ("Warning 4, with the stack trace", 5436, "5,436 ms", "stone"), ("The task ends", 6005, "6,005 ms", "mint")]
rows4p = [("The limit of the checker", 2000, "2,000 ms", "stone"), ("Warning 1", 2407, "2,407 ms", "sky"), ("Warning 2", 3418, "3,418 ms", "stone"),
          ("Warning 3", 4428, "4,428 ms", "stone"), ("Warning 4, with the stack trace", 5436, "5,436 ms", "stone"), ("The task ends", 6005, "6,005 ms", "mint")]
aria4 = ("Bars: the time since the start of a task that sleeps for 6,000 ms on an event loop. The limit of the checker is 2,000 ms. "
         "Warning 1: 2,407 ms. Warning 2: 3,418 ms. Warning 3: 4,428 ms. Warning 4, with the stack trace: 5,436 ms. The task ends: 6,005 ms.")
FIG4 = figure("The first warning came 2,407 ms into a block of 6 seconds, and nothing stopped the task",
              "The time since the start of the task, in ms, for each warning of `BlockedThreadDemo` and for the end of the task.",
              bars(rows4, 6005, aria4, accent=0, ref=(2000, "limit: 2,000 ms")), bars(rows4p, 6005, aria4, accent=1, wide=False),
              "One run on the test Mac. In three runs, the first warning came at 2,407 to 2,612 ms. With ten tasks of 300 ms (3,053 ms in all), the log had no warning.")

# ------------------------------------------------------------------ part 6
has(f"demo/{P}/ExecuteBlockingDemo.java", "vertx.executeBlocking(slowLookup).onComplete(ar -> req.response().end(ar.result()));",
    "vertx.executeBlocking(slowLookup, false).onComplete(ar -> req.response().end(ar.result()));")
has(f"demo/{K}/ExecuteBlockingDemo.kt", "vertx.executeBlocking(slowLookup).onComplete { ar -> req.response().end(ar.result()) }",
    "vertx.executeBlocking(slowLookup, false).onComplete { ar -> req.response().end(ar.result()) }")
S5 = f"""Pass `false` as the second argument of `executeBlocking` when the jobs do not depend on each other. `executeBlocking` runs a `Callable` on the worker pool and returns a `Future`. The future completes on your context, so your own event loop writes the reply. In `ContextsDemo`, the callable ran on `vert.x-worker-thread-1`, and `onSuccess` ran on `vert.x-eventloop-thread-1`.

`ExecuteBlockingDemo` is an HTTP server with one event loop. Four requests arrive at the same moment, and each one needs a lookup of 500 ms. The demo has three versions of the handler. The last two are different in one argument:

{pair('''vertx.executeBlocking(slowLookup).onComplete(ar -> req.response().end(ar.result()));          // ordered
vertx.executeBlocking(slowLookup, false).onComplete(ar -> req.response().end(ar.result()));   // not ordered''',
'''vertx.executeBlocking(slowLookup).onComplete { ar -> req.response().end(ar.result()) }          // ordered
vertx.executeBlocking(slowLookup, false).onComplete { ar -> req.response().end(ar.result()) }   // not ordered''')}

On the test Mac, it printed:

```text
block-on-event-loop        4 requests x 500 ms -> 2145 ms, ran on [vert.x-eventloop-thread-0]
executeBlocking-ordered    4 requests x 500 ms -> 2026 ms, ran on [vert.x-worker-thread-0]
executeBlocking-unordered  4 requests x 500 ms ->  519 ms, ran on [vert.x-worker-thread-0, vert.x-worker-thread-1, vert.x-worker-thread-2, vert.x-worker-thread-3]
```

The first line is the block that the golden rule forbids. The second line is the surprise. The event loop was free, so the checker had nothing to report. But the four lookups took 2,026 ms, and one thread ran all of them. The pool has 20 threads, and 19 of them had no job.

Why? The documentation says that the calls of `executeBlocking` from the same context are executed serially. Each request to one HTTP server uses the context of that server. So the four jobs waited in one queue. With `false`, four workers took the four jobs in 519 ms.

When is the default correct? When the sequence of the jobs is important. `OrderedDemo` sends two jobs for one parcel from one context: `weighed` takes 200 ms, and `shipped` takes 50 ms. On the test Mac, it printed:

```text
ordered=true  -> the record of the parcel: [weighed, shipped]
ordered=false -> the record of the parcel: [shipped, weighed]
```

With `false`, the parcel was shipped before it was weighed.

Next action: run the box below, and write the three times that you expect."""

ISO5 = iso("io-05", "backoffice")   # the scene is in brief/gen/iso/io-05.js
FIG5 = figure("With the default, four jobs of one context waited on one rail, and one worker of 20 took them in turn",
              "The post office of `ExecuteBlockingDemo` with the one-argument `executeBlocking`: the desk, the rail of its jobs, the one worker with a job, and the bench.",
              ISO5["svg"], ISO5["phone"],
              "On the test Mac, the four jobs of 500 ms took 2,026 ms on `vert.x-worker-thread-0`. With `false`, four workers took them in 519 ms. In three runs: 2,025 to 2,031 ms, and 513 to 522 ms.",
              legend=ISO5["legend"])

# ------------------------------------------------------------------ compare, worked example, drill
PRICE_J = """public class PriceDesk extends VerticleBase {
    @Override
    public Future<?> start() {
        return vertx.eventBus().<String>consumer("desk.price", msg ->
                vertx.executeBlocking(() -> PriceBook.postageCents(msg.body()), false)
                        .onSuccess(msg::reply)                        // on the context of this desk
                        .onFailure(e -> msg.fail(500, e.getMessage()))
        ).completion();
    }
}

vertx.deployVerticle(PriceDesk::new, new DeploymentOptions().setInstances(2));"""
PRICE_K = """class PriceDesk : VerticleBase() {
    override fun start(): Future<*> =
        vertx.eventBus().consumer<String>("desk.price") { msg ->
            val lookup = Callable<Long> { PriceBook.postageCents(msg.body()) }
            vertx.executeBlocking(lookup, false)
                .onSuccess { cents: Long -> msg.reply(cents) }        // on the context of this desk
                .onFailure { e -> msg.fail(500, e.message) }
        }.completion()
}

vertx.deployVerticle(::PriceDesk, DeploymentOptions().setInstances(2))"""
has(f"solution/{P}/PriceDesk.java", "vertx.executeBlocking(() -> PriceBook.postageCents(msg.body()), false)", ".onSuccess(msg::reply)",
    ".onFailure(e -> msg.fail(500, e.getMessage()))")
has(f"demo/{P}/PriceDeskDemo.java", "vertx.executeBlocking(() -> lookup(msg.body())).onSuccess(msg::reply);",
    "vertx.executeBlocking(() -> lookup(msg.body()), false).onSuccess(msg::reply);", "msg.reply(lookup(msg.body()));",
    "new DeploymentOptions().setThreadingModel(ThreadingModel.WORKER).setInstances(4)")
has(f"demo/{K}/PriceDeskDemo.kt", "vertx.executeBlocking(job).onSuccess { name: String -> msg.reply(name) }",
    "vertx.executeBlocking(job, false).onSuccess { name: String -> msg.reply(name) }",
    "DeploymentOptions().setThreadingModel(ThreadingModel.WORKER).setInstances(4)")

# ------------------------------------------------------------------ the record
L = {
 "id": "io-05",
 "format": 2,
 "title": "Vert.x: event loops, verticles and the golden rule",
 "minutes": 65,
 "goal": "By the end, you can deploy verticles and say which thread runs each handler. You can send messages on the event bus and read the blocked-thread warning of Vert.x. You can move blocking work to the worker pool so that the jobs overlap.",
 "before": [
  {"id": "io-03", "idea": "An event loop is one thread that runs the events of its channels one at a time, so a handler must not block it."},
  {"id": "io-01", "idea": "A blocking call keeps its thread until the call returns."}
 ],
 "warmup": {
  "q": "A Vert.x HTTP handler puts its lookup of 500 ms in `vertx.executeBlocking(() -> db.lookup())`. Four requests arrive at the same moment, and the worker pool has 20 threads. How long until all four have a reply?",
  "options": ["About 500 ms: four workers take the four lookups", "About 2,000 ms: one worker takes the four lookups in turn",
              "About 125 ms: the pool divides each lookup", "It does not end: the one event loop waits for itself"],
  "answer": 1,
  "why": "`executeBlocking` runs the calls of one context one after the other, and each request to one HTTP server uses the context of that server. On the test Mac, `ExecuteBlockingDemo` measured 2,026 ms on one worker thread, and 519 ms with `executeBlocking(job, false)`."
 },
 "sections": [
  {"h": "A context runs its handlers one at a time", "body": S0, "figure": FIG0,
   "try": {"title": "Add to a field with no lock", "minutes": 3,
    "steps": ["Open `OneAtATimeDemo`, and find the two numbers that have no lock.",
              "Write the two counts that you expect. Run the command of the box from the `labs` folder.",
              "Find the name of the thread that ran the handler."],
    "code": jv("OneAtATimeDemo"),
    "expect": "The direct count is far below 1,000,000: 362,588 to 368,504 in three runs on the test Mac, and 342,088 in the Kotlin run. Your number is different in each run. The count of the handler is 1,000,000, and the handler threads are `[vert.x-eventloop-thread-0]`."}},
  {"h": "A verticle instance has a context of its own", "body": S1, "figure": FIG1,
   "refs": [{"title": "Vert.x 5.2.3 core documentation: verticles (source)", "url": "https://raw.githubusercontent.com/eclipse-vertx/vert.x/5.2.3/vertx-core/src/main/asciidoc/index.adoc", "kind": "docs"}],
   "try": {"title": "Find the thread of each verticle", "minutes": 3,
    "steps": ["Open `ContextsDemo`. It deploys one verticle for each threading model.",
              "Write the thread name that you expect in each of the three lines.",
              "Run the command of the box, and compare."],
    "code": jv("ContextsDemo"),
    "expect": "The first line gives two event loops for each core and a worker pool of 20: `default event loops: 24 (cpus=12)` on the test Mac. The three verticles start on `vert.x-eventloop-thread-0`, `vert.x-worker-thread-0` and `vert.x-virtual-thread-0 (virtual)`. The last line is for the part on `executeBlocking`."}},
  {"h": "The event bus sends a message to one consumer or to all", "body": S2, "figure": FIG2,
   "refs": [{"title": "Vert.x 5.2.3 event bus documentation (source)", "url": "https://raw.githubusercontent.com/eclipse-vertx/vert.x/5.2.3/vertx-core/src/main/asciidoc/eventbus.adoc", "kind": "docs"}],
   "try": {"title": "Send to one and to all", "minutes": 3,
    "steps": ["Open `EventBusDemo`, and find the consumers of `greet` and `news` in `Greeter`.",
              "Write the instance that answers each of the four requests, and the number of `[news]` lines.",
              "Run the command of the box, and read the first seven lines."],
    "code": jv("EventBusDemo"),
    "expect": "The two instances answer in turn, each on its own event loop: 2, 1, 2, 1 or 1, 2, 1, 2. `publish` prints two `[news]` lines, one for each instance, and their sequence can change. The last four lines are for the next part."}},
  {"h": "A request can fail in three ways, so set a timeout", "body": S3, "figure": FIG3,
   "try": {"title": "Make each failure", "minutes": 3,
    "steps": ["Open `EventBusDemo`, and find the consumers of `fail` and `silent`.",
              "Write the failure type that you expect for `nobody`, `fail` and `silent`. Run the command of the box.",
              "Add `-Pargs=1000` to the command, and run it again. The timeout of the last request is now 1,000 ms."],
    "code": jv("EventBusDemo"),
    "expect": "`NO_HANDLERS` with the code -1, `RECIPIENT_FAILURE` with the code 42, and `TIMEOUT`. On the test Mac, the first two came after 0 to 3 ms, and the timeout after 303 to 308 ms. With `-Pargs=1000`, the last line was `TIMEOUT, after 1002 ms`: the consumer still sends no reply."}},
  {"h": "The blocked-thread checker reports a long task", "body": S4, "figure": FIG4,
   "refs": [{"title": "Vert.x 5.2.3 core documentation: the golden rule (source)", "url": "https://raw.githubusercontent.com/eclipse-vertx/vert.x/5.2.3/vertx-core/src/main/asciidoc/index.adoc", "kind": "docs"}],
   "try": {"title": "Block an event loop", "minutes": 4,
    "steps": ["Write the time of the first warning and of the stack trace that you expect.",
              "Run the command of the box. It takes about 8 seconds.",
              "Add `-Pargs='2500'` to the command, and count the warnings.",
              "Change the arguments to `-Pargs='300 10'`, and count the warnings again."],
    "code": jv("BlockedThreadDemo"),
    "expect": "With 6,000 ms: four warnings, the first at 2,407 to 2,612 ms on the test Mac, and the stack trace with the fourth. With 2,500 ms: one warning, at 2,355 to 2,417 ms. With ten tasks of 300 ms: no warning, and the line `the event loop was busy for 3053 ms`. Your times are different."}},
  {"h": "An ordered executeBlocking runs the jobs of one context one at a time", "body": S5, "figure": FIG5,
   "try": {"title": "Three ways to make a slow call", "minutes": 4,
    "steps": ["Open `ExecuteBlockingDemo`. Write the total time and the threads that you expect for each of the three versions.",
              "Run the command of the box. It takes about 6 seconds.",
              "Run `OrderedDemo` with the same command and the class `workbench.nio.l05.OrderedDemo`. Read the two records."],
    "code": jv("ExecuteBlockingDemo"),
    "expect": "On the test Mac, the first version took 2,136 to 2,149 ms on the event loop thread. The second took 2,025 to 2,031 ms on `vert.x-worker-thread-0`, and the third took 513 to 522 ms on four worker threads. `OrderedDemo` prints `[weighed, shipped]` for `ordered=true` and `[shipped, weighed]` for `ordered=false`. Your times change with the load of your computer."}}
 ],
 "analogy": "In the post office, one clerk serves a desk and opens its drawers, one job at a time. Mail tubes with names carry notes between the desks. For a slow job, the clerk hangs a slip on the rail of the desk. One worker of the back office takes one slip at a time, and 19 workers sit on the bench. A floor manager walks past each clerk one time in a second, and notes a clerk who is busy for more than 2 seconds. The picture breaks at the worker desk: a worker verticle can get a different thread for each job.",
 "in_your_world": "You meet Vert.x directly, and also under Quarkus and other frameworks that run on its event loops. In a review of Vert.x code, search for `executeBlocking(` with one argument, and ask if the jobs depend on each other. Search the log of a slow service for `has been blocked for`. Give each `request` on the event bus a timeout. The worker pool has 20 threads by default, so compare that number with the connections of the database behind it.",
 "mistake": "The usual mistake is to put a slow call in `executeBlocking(job)` and to stop there. The warnings stop, because the event loop is free, and a test with one request passes. Under load, the jobs of one context run one at a time: 1,837 ms for six lookups of 300 ms in `PriceDeskDemo`. Pass `false` for jobs that do not depend on each other: 310 ms in the same demo.",
 "compare": {
  "title": "A desk that sends a blocking lookup to the worker pool",
  "java": {"title": "PriceDesk.java", "src": PRICE_J},
  "kotlin": {"title": "PriceDesk.kt", "src": PRICE_K},
  "note": "The two versions use the same API and the same threads.\n\nKotlin 2.4.21 gave two compile errors in the work on this lesson. `vertx.deployVerticle({ PriceDesk() }, options)` fails with `Overload resolution ambiguity`, because `Deployable` has one method too. Use a constructor reference (`::PriceDesk`) or `Supplier { PriceDesk() }`. A lambda with inferred types failed with `Type annotation class 'io.vertx.codegen.annotations.Nullable' of the inferred type is inaccessible`: some signatures of Vert.x 5 have an annotation of `vertx-codegen`, which is not on the classpath. Give the `Callable` and the lambda parameter explicit types, as above. "
 },
 "worked": {
  "title": "Unblock the price desk, step by step",
  "steps": [
   {"say": "The price desk gets the postage from the price book: a database call of 300 ms, on its event loop. Six requests arrive at the same moment. For each version of the desk, `PriceDeskDemo` measures the total time. It also measures the time that a small task waits for the one event loop. With the call on the event loop, the six lookups took 1,833 ms, and the small task waited 1,832 ms.",
    "code": "msg.reply(lookup(msg.body()));                                    // 300 ms on the event loop\n\non the event loop            6 lookups x 300 ms -> 1833 ms, a small task waited 1832 ms for the loop, lookups on [eventloop-thread-0]",
    "lang": "java", "alt_lang": "kotlin",
    "alt_code": "msg.reply(lookup(msg.body()))                                     // 300 ms on the event loop\n\non the event loop            6 lookups x 300 ms -> 1836 ms, a small task waited 1835 ms for the loop, lookups on [eventloop-thread-0]"},
   {"say": "First change: send the lookup to the worker pool with the one-argument `executeBlocking`. The event loop is free now: the small task waited 0 ms. But the six lookups still took 1,837 ms on one worker thread, because the six jobs come from the context of this consumer.",
    "code": "vertx.executeBlocking(() -> lookup(msg.body())).onSuccess(msg::reply);              // ordered: one at a time\n\nexecuteBlocking(job)         6 lookups x 300 ms -> 1837 ms, a small task waited    0 ms for the loop, lookups on [worker-thread-0]",
    "lang": "java", "alt_lang": "kotlin",
    "alt_code": "vertx.executeBlocking(job).onSuccess { name: String -> msg.reply(name) }           // ordered: one at a time\n\nexecuteBlocking(job)         6 lookups x 300 ms -> 1846 ms, a small task waited    0 ms for the loop, lookups on [worker-thread-0]"},
   {"say": "Second change: pass `false`. The six lookups overlap on six worker threads and take 310 ms. The replies still come back on the context of the consumer. The test of the lab checks the two numbers: a total below 1,000 ms, and an event loop lag below 150 ms.",
    "code": "vertx.executeBlocking(() -> lookup(msg.body()), false).onSuccess(msg::reply);       // the jobs can overlap\n\nexecuteBlocking(job, false)  6 lookups x 300 ms ->  310 ms, a small task waited    0 ms for the loop, lookups on [worker-thread-0, ..., worker-thread-5]",
    "lang": "java", "alt_lang": "kotlin",
    "alt_code": "vertx.executeBlocking(job, false).onSuccess { name: String -> msg.reply(name) }    // the jobs can overlap\n\nexecuteBlocking(job, false)  6 lookups x 300 ms ->  310 ms, a small task waited    0 ms for the loop, lookups on [worker-thread-0, ..., worker-thread-5]"},
   {"say": "A different design gives the limit a number. Make the desk a worker verticle, and deploy one instance for each lookup that can run at the same time. The desk then calls the lookup directly, because a worker verticle can block. With four instances, four lookups ran first and two after them: 620 ms. Make this number equal to the connections that the database gives you.",
    "code": "vertx.deployVerticle(() -> new Desk(version),\n        new DeploymentOptions().setThreadingModel(ThreadingModel.WORKER).setInstances(4));   // 4 lookups at the most\n\nworker verticle x 4          6 lookups x 300 ms ->  620 ms, a small task waited    0 ms for the loop, lookups on [worker-thread-4, ..., worker-thread-7]",
    "lang": "java", "alt_lang": "kotlin",
    "alt_code": "vertx.deployVerticle(Supplier { KtDesk(version) },\n    DeploymentOptions().setThreadingModel(ThreadingModel.WORKER).setInstances(4))            // 4 lookups at the most\n\nworker verticle x 4          6 lookups x 300 ms ->  614 ms, a small task waited    2 ms for the loop, lookups on [worker-thread-4, ..., worker-thread-7]"}
  ]
 },
 "lab": {
  "title": "Weigh parcels on the event bus, and unblock the price desk",
  "minutes": 15,
  "files": [f"{lab}/main/{P}/WeighingDesk.java", f"{lab}/main/{P}/PriceDesk.java", f"{lab}/main/{P}/PriceBook.java"],
  "run": "./gradlew :nio:test --tests 'workbench.nio.l05.*' --offline",
  "steps": [
   "Run the tests. All five fail with `UnsupportedOperationException`, because `WeighingDesk.start()` throws in each deployment.",
   "Write `WeighingDesk.start()`: a `JsonObject` consumer on `ADDRESS` that returns its `completion()`. Reply `{status, parcel, thread}` up to `LIMIT_KG`, and call `msg.fail(413, \"too heavy\")` above it.",
   "Run the tests. Four pass. Read the failure of `priceLookupsDoNotBlockTheLoop`: an event loop lag of about 1,800 ms.",
   "Change `PriceDesk` to the one-argument `vertx.executeBlocking(job)`, and run the tests. Read the new failure: a total of about 1,800 ms.",
   "Pass `false` as the second argument. Run the tests until all five pass."
  ],
  "hints": [
   "`msg.body().getDouble(\"kg\")` gives the weight, and `Thread.currentThread().getName()` gives the value of `thread`.",
   "`msg.fail(413, \"too heavy\")` reaches the requester as a `ReplyException` with the failure type `RECIPIENT_FAILURE` and the code 413.",
   "`.onSuccess(msg::reply)` compiles because `reply` takes an `Object`. Add `.onFailure(e -> msg.fail(500, e.getMessage()))` for a lookup that throws."
  ],
  "done_when": "All five tests in `VerticleTest` pass in two runs, and you saw the failure `[6 lookups of 300 ms, total ms]` of the one-argument version."
 },
 "drill": {
  "title": "Write a desk that sends a blocking call to the worker pool",
  "minutes": 5,
  "prompt": "Close this page. Write a `VerticleBase` that answers requests on `desk.price`. It runs the blocking `PriceBook.postageCents(parcel)` on the worker pool, so that the lookups of different requests overlap. After an error, it fails the message with the code 500. Then write the line that deploys two instances.",
  "answer": {"lang": "java", "src": PRICE_J, "alt": {"lang": "kotlin", "src": PRICE_K}}
 },
 "recap": [
  "A handler runs on its context, one call at a time, so its fields need no lock: 1,000,000 of 1,000,000 additions in `OneAtATimeDemo`.",
  "A verticle instance has a context of its own, and the threading model selects an event loop, the worker pool or virtual threads.",
  "The event bus has `send`, `request` and `publish` on string addresses, and delivery is best effort.",
  "A request fails with `NO_HANDLERS`, `RECIPIENT_FAILURE` or `TIMEOUT`, and the default timeout is 30,000 ms.",
  "The blocked-thread checker only writes a warning, after 2 seconds of one task, so ten tasks of 300 ms gave no warning.",
  "`executeBlocking` is ordered for each context: four jobs of 500 ms took 2,026 ms with the default and 519 ms with `false`."
 ],
 "quiz": [
  {"q": "You deploy the weighing desk with `setInstances(4)` and the default options. Its consumer adds one to a plain `int` field for each message. Is that safe?",
   "options": ["No: four threads change the same field", "Yes: each instance is an object with its own context, and a context runs one handler at a time",
               "Only if the field is `volatile`", "Only for a `WORKER` verticle, because workers run one at a time"],
   "answer": 1,
   "why": "The factory makes four objects, so the program has four fields, and only the context of its instance uses each one. In `OneAtATimeDemo`, a handler of one verticle counted 1,000,000 of 1,000,000 with no lock. `volatile` does not make `++` atomic."},
  {"q": "An HTTP handler puts each database call in `vertx.executeBlocking(() -> db.query(...))`. Under load, the latency grows, the database is idle, and the log has no blocked-thread warning. What is the most likely cause?",
   "options": ["`executeBlocking` runs the calls of the server context one after the other", "The worker pool has one thread by default",
               "The event loop is blocked, and the checker is off", "A database call cannot run on a worker thread"],
   "answer": 0,
   "why": "Each request to one HTTP server uses the context of that server, and the one-argument `executeBlocking` is ordered for each context. The event loop is free, so the checker writes nothing. The default pool has 20 threads. Pass `false`."},
  {"q": "A log line says `Thread vert.x-eventloop-thread-3 has been blocked for 2412 ms, time limit is 2000 ms`. What does Vert.x do to that thread?",
   "options": ["It interrupts the thread", "It starts a new event loop in its place", "It moves the handlers to a different event loop",
               "Nothing: it writes the warning, and a stack trace above 5 seconds"],
   "answer": 3,
   "why": "The checker only writes. In `BlockedThreadDemo`, a task that slept for 6,000 ms got four warnings and one stack trace, and it ran for 6,005 ms. The handlers stay on their event loop, so each of them waits."},
  {"q": "The event loops of Vert.x are the event loops of Netty. Which rule of Netty explains why a Vert.x handler needs no lock for its own fields?",
   "options": ["Netty copies each message before it delivers it", "A channel stays on one event loop, and that thread runs its events one at a time",
               "The event loops of Netty are virtual threads", "A `ByteBuf` has a reference count"],
   "answer": 1,
   "why": "Vert.x gives the rule of one channel and one loop to each context. Each handler of a context runs on its thread, one task after the other. Data that only one thread uses needs no lock.",
   "from": "io-03"},
  {"q": "The weighing desk must tell three other desks (tracking, statistics, text messages) about each parcel that it accepts. It needs no reply. Which call does it use?",
   "options": ["`eventBus().send(\"parcel.accepted\", parcel)`", "`eventBus().request(...)`, one for each desk",
               "`eventBus().publish(\"parcel.accepted\", parcel)`", "`vertx.executeBlocking(...)` around each note"],
   "answer": 2,
   "why": "`publish` gives the message to each consumer of the address: the two instances of `EventBusDemo` each printed the `[news]` line. `send` reaches only one consumer, and `request` waits for replies that nobody needs. Delivery is best effort, so a message that must not get lost needs a different tool."}
 ],
 "flashcards": [
  {"front": "How many event loops does a default `Vertx` object start?", "back": "Two for each core: `ContextsDemo` printed 24 for the 12 cores of the test Mac. The default worker pool has 20 threads."},
  {"front": "What is a Vert.x context?", "back": "The home of a handler: it decides the thread of each call. A handler of a context runs there, one call at a time."},
  {"front": "When does Vert.x write a blocked-thread warning, and when a stack trace (defaults)?", "back": "A warning when one task runs for more than 2,000 ms, with a check each 1,000 ms. A stack trace above 5,000 ms. It only writes."},
  {"front": "Why can `executeBlocking(job)` run your jobs one at a time?", "back": "It is ordered for each context: the jobs of one context wait in one queue. Use `executeBlocking(job, false)` for jobs that do not depend on each other."},
  {"front": "The three `failureType()` values of a request that failed?", "back": "`NO_HANDLERS` (no consumer for the address), `RECIPIENT_FAILURE` (the consumer called `fail`), `TIMEOUT` (no reply in time; the default is 30,000 ms)."},
  {"front": "`send`, `request` and `publish` on the event bus?", "back": "`send`: one consumer of the address. `request`: one consumer, and a `Future` of the reply. `publish`: each consumer of the address."},
  {"front": "How do you deploy four instances of a verticle in Vert.x 5?", "back": "`vertx.deployVerticle(MyVerticle::new, new DeploymentOptions().setInstances(4))`: a `Supplier`, so each instance is a new object."}
 ],
 "terms": [
  {"term": "Handler", "plain": "Code of yours that Vert.x calls when a request arrives, a timer fires or a message comes."},
  {"term": "Context", "plain": "The home of a handler: an event loop, the worker pool or a virtual thread, with one task at a time."},
  {"term": "Verticle", "plain": "A class that you deploy into Vert.x. Each deployed instance gets a context of its own."},
  {"term": "Future", "plain": "An object that gets its result later. Code that you attach to it runs when the result arrives."},
  {"term": "Threading model", "plain": "The kind of context of a verticle: `EVENT_LOOP`, `WORKER` or `VIRTUAL_THREAD`."},
  {"term": "Event bus", "plain": "The message system inside one `Vertx` object, with strings as addresses and best-effort delivery."},
  {"term": "Worker pool", "plain": "The pool of threads (20 by default) for `executeBlocking` and for worker verticles."},
  {"term": "Blocked-thread checker", "plain": "A thread of Vert.x that writes a warning when one task keeps an event loop for more than 2 seconds."}
 ],
 "explain_back": {
  "prompt": "A colleague put four slow database calls in `executeBlocking`. Four requests at the same moment still take four times as long as one. Explain what a context is, why the change did not help, and what to do.",
  "answer": "A context is the home of a handler in Vert.x: each call of the handler runs on the thread of its context, one call at a time. Each request to one HTTP server uses the context of that server. `executeBlocking` moves a job to the worker pool, so the event loop is free. But it is ordered for each context: the jobs of one context wait in one queue, and one worker runs them one after the other. If the jobs do not depend on each other, pass `false` as the second argument. A worker verticle with four instances is a second way, and it gives the limit a number."
 },
 "deeper": {
  "minutes": 10,
  "body": "Code for Vert.x 4 does not compile with Vert.x 5. Vert.x 4 had callbacks and futures. In Vert.x 5 each asynchronous method returns an `io.vertx.core.Future`. Add this line to `ContextsDemo`, and compile:\n\n```java\nvertx.createHttpServer().listen(8080, ar -> {});\n// error: incompatible types: String is not a functional interface\n```\n\n```kotlin\nvertx.createHttpServer().listen(8080) { ar -> }\n// Vert.x 5: listen(8080).onSuccess { server -> ... }\n```\n\nThe Java error does not name the cause. The only `listen` with two parameters is now `listen(int, String)`, so `javac` 25 tried to make a `String` from the lambda. The Kotlin line has no run in this lesson. `executeBlocking` changed in the same way: it takes a `Callable` and returns a `Future`.\n\nA test of Vert.x code has a trap of its own. A handler runs on an event loop after the test method returned. The documentation of [vertx-junit5](https://raw.githubusercontent.com/vert-x3/vertx-junit5/5.2.3/src/main/asciidoc/index.adoc) says that the JUnit runner cannot get an exception from such a handler. So put each assertion of a handler in `tc.verify(...)`, or use `tc.succeeding(...)` and `tc.failing(...)`. `VerticleTest` of the lab does this in each test.\n\nThese helpers can only make a test fail. The test passes when you call `tc.completeNow()`.\n\nThe same documentation says two more things that the lab uses. A `Vertx` that a `@BeforeEach` method gets is the same object in the test, and the extension closes it. The `Timeout` annotation of vertx-junit5 changes the timeout of the test context. The lab writes `@io.vertx.junit5.Timeout` in full, because JUnit has an annotation with the same short name."
 },
 "sources": [
  {"title": "Vert.x 5.2.3 core documentation (source)", "url": "https://raw.githubusercontent.com/eclipse-vertx/vert.x/5.2.3/vertx-core/src/main/asciidoc/index.adoc"},
  {"title": "Vert.x 5.2.3 event bus documentation (source)", "url": "https://raw.githubusercontent.com/eclipse-vertx/vert.x/5.2.3/vertx-core/src/main/asciidoc/eventbus.adoc"},
  {"title": "vertx-junit5 5.2.3 documentation (source)", "url": "https://raw.githubusercontent.com/vert-x3/vertx-junit5/5.2.3/src/main/asciidoc/index.adoc"}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/io05_stage.py)
from io05_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/io-05.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
