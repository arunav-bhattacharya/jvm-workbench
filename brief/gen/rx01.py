"""Lesson rx-01, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/rx01.py

Each number in this lesson comes from a run on the test Mac (Apple M2 Max, 12 cores, macOS 27.0.1,
OpenJDK 25.0.5, Reactor 3.8.8). The runs are listed in brief/retrofit/rx-01.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, figure, tw

lab = "labs/reactive/src"
P = "java/workbench/reactive/l01"
K = "kotlin/workbench/reactive/l01"
read = lambda p: (ROOT / p).read_text()
demo = lambda name: f"./gradlew :reactive:demo -Pmain=workbench.reactive.l01.{name}"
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

# ------------------------------------------------------------------ figure helpers (not in the kit)
def seq(wide, left, right, rows, label):
    """A sequence between two parties. rows: ("call", text) goes left to right as a solid line,
    ("signal", text) goes right to left as a dashed line, ("note", text) is the one accent card."""
    W = 700 if wide else 340
    xl, xr, hw = (150, 550, 210) if wide else (66, 274, 122)
    H = 52 + sum(54 if k == "note" else 30 for k, _ in rows) + 10
    s = Svg(W, H, label)
    s.line(xl, 46, xl, H - 4, "axis").line(xr, 46, xr, H - 4, "axis")
    s.card(xl - hw / 2, 8, hw, 38, left, "sky").card(xr - hw / 2, 8, hw, 38, right, "mint")
    y = 52
    for kind, text in rows:
        if kind == "note":
            w = tw(text) + 26
            s.card(W / 2 - w / 2, y + 14, w, 30, text, "acc")
            y += 54
            continue
        y += 30
        s.text(W / 2, y - 7, text, "cap")
        if kind == "call":
            s.line(xl, y, xr - 4, y, "ln", head=True)
        else:
            s.line(xr, y, xl + 4, y, "ln-r", head=True)
    return s.svg()

# ------------------------------------------------------------------ part 1
S0 = f"""Run `DrowningDemo`, and the oven finishes in about 10 ms while more than 99,000 loaves wait in memory. The demo is a bakery line. The oven is the producer: the code that makes items. The packer is the consumer: the code that uses them. The oven bakes 100,000 loaves, and the packer needs 10 microseconds for each loaf.

The first half of the demo is plain push. The producer hands over each item at once, and the consumer cannot say "slower":

{pair('''ExecutorService packer = Executors.newSingleThreadExecutor();
for (int i = 0; i < LOAVES; i++) {
    packer.execute(() -> packLoaf());   // returns at once; the loaf waits in the queue
}''', '''val packer = Executors.newSingleThreadExecutor()
repeat(LOAVES) {
    packer.execute { packLoaf() }       // returns at once; the loaf waits in the queue
}''')}

`execute` puts the task in the queue of the executor and returns, so the oven never waits. This queue has no limit. On the test Mac (Apple M2 Max, 12 cores, JDK 25), one run printed:

```text
plain push:  oven done in    11 ms, packer boxed     946, 99,054 loaves waiting in memory
```

Each loaf that waits is an object in the heap, the memory where the JVM keeps objects. The demo stops at 100,000 loaves. A real producer does not stop. With a heap of 64 MB, a copy of the loop with no end stopped with `OutOfMemoryError` in three runs of three.

The fix is backpressure: the consumer tells the producer how many items it can take, and the producer sends no more. The second half of the demo does this with `SubmissionPublisher`, a publisher of the JDK. The packer asks for one loaf at a time:

```text
with demand: oven done in 1,179 ms, packer boxed  99,743, never more than 257 waiting
```

Is 1,179 ms a loss? No. 100,000 loaves at 10 microseconds each are 1,000 ms of work in the two halves. Plain push hid that work in the memory. With demand, the oven works at the speed of the packer.

Pull is the third way: the consumer asks for the next item, as `Iterator.next()` does. Its thread waits if no item is ready. Demand mixes pull and push. An item that is ready goes at once, and a later item comes when it exists.

Next action: run the box below, and write the number of loaves that wait in each half."""

rows0 = [("Plain push", 99_054, "99,054", "sky"), ("With demand", 257, "257", "mint")]
aria0 = ("Bars: when the oven finished, 99,054 of 100,000 loaves waited in memory with plain push, "
         "and 257 loaves waited with demand.")
FIG0 = figure("With plain push, 99,054 of 100,000 loaves waited in memory, and with demand 257",
              "Loaves that waited in memory at the moment when the oven finished, for each half of `DrowningDemo`.",
              bars(rows0, 100_000, aria0, accent=0), bars(rows0, 100_000, aria0, accent=0, wide=False),
              "One run on the test Mac (Apple M2 Max, 12 cores, JDK 25). In three runs, plain push left 99,054 to 99,105 loaves, and demand left 257 each time. Your numbers will be different.")

# ------------------------------------------------------------------ part 2
S1 = f"""A publisher sends an item only after the subscriber asks for it with `request(n)`. Reactive Streams is the specification that says so: a written contract that libraries follow. It has four interfaces and seven methods:

{pair('''public interface Publisher<T>    { void subscribe(Subscriber<? super T> s); }
public interface Subscriber<T>   { void onSubscribe(Subscription s);
                                   void onNext(T item);
                                   void onError(Throwable t);
                                   void onComplete(); }
public interface Subscription    { void request(long n); void cancel(); }
public interface Processor<T, R> extends Subscriber<T>, Publisher<R> { }''', '''// the same four interfaces, as Kotlin declarations
interface Publisher<T>    { fun subscribe(s: Subscriber<in T>) }
interface Subscriber<T>   { fun onSubscribe(s: Subscription)
                            fun onNext(item: T)
                            fun onError(t: Throwable)
                            fun onComplete() }
interface Subscription    { fun request(n: Long); fun cancel() }
interface Processor<T, R> : Subscriber<T>, Publisher<R>''')}

- A publisher is the source of the items: the oven.
- A subscriber gets the items: the packer.
- A subscription is the link between one publisher and one subscriber. It carries `request(n)` and `cancel()` to the publisher.
- A processor is a subscriber and a publisher in one object.

Each method returns `void` (`Unit` in Kotlin), so each call is a one-way message. Such a message is a signal.

`DemandDemo` prints one conversation. The oven is a Reactor `Flux` with three loaves ready. On the test Mac, the demo printed:

```text
packer: subscribe
oven:   onSubscribe
        (3 loaves are ready, and no loaf moves)
packer: request(2)
oven:   onNext(loaf-1)
oven:   onNext(loaf-2)
        (loaf-3 is ready, and it does not come)
packer: request(2)
oven:   onNext(loaf-3)
oven:   onComplete
```

Why does loaf-3 wait? Rule 1.1 of the specification gives the answer. The total of `onNext` signals is never more than the total that the subscriber requested. A loaf that is ready gives the publisher no permission. Only demand does: the number of items that the subscriber requested and did not get yet.

The second `request(2)` got one loaf and then `onComplete`. A publisher can send fewer items than the demand, and then it ends the stream.

The specification writes the order of the signals as `onSubscribe onNext* (onError | onComplete)?`. Read it as one `onSubscribe`, then zero or more `onNext`, then at most one end. `onError` and `onComplete` are terminal signals: after one of them, no signal comes.

You will not write these interfaces often. Reactor and RxJava implement them, and the rules let a subscriber of one library use a publisher of a second library.

Next action: run the box below, and mark each line that the packer wrote."""

SEQ = [("call", "subscribe(packer)"), ("signal", "onSubscribe(subscription)"), ("call", "request(2)"),
       ("signal", "onNext(loaf-1)"), ("signal", "onNext(loaf-2)"), ("note", "loaf-3 is ready, and it waits for demand"),
       ("call", "request(2)"), ("signal", "onNext(loaf-3)"), ("signal", "onComplete()")]
SEQ_PHONE = [("call", "subscribe"), ("signal", "onSubscribe"), ("call", "request(2)"),
             ("signal", "onNext(loaf-1)"), ("signal", "onNext(loaf-2)"), ("note", "loaf-3 waits"),
             ("call", "request(2)"), ("signal", "onNext(loaf-3)"), ("signal", "onComplete()")]
aria1 = ("Sequence between the packer, a subscriber, and the oven, a publisher with three loaves ready. The packer subscribes, "
         "and the oven answers with onSubscribe. The packer requests 2, and the oven sends loaf-1 and loaf-2. Loaf-3 is ready, "
         "and it waits for demand. The packer requests 2 again, and the oven sends loaf-3 and then onComplete.")
FIG1 = figure("The oven has three loaves ready, and it sends only the two that the packer requested",
              "The signals of one run of `DemandDemo`, from top to bottom. A solid line is a call of the subscriber. A dashed line is a signal of the publisher.",
              seq(True, "Subscriber: the packer", "Publisher: the oven", SEQ, aria1),
              seq(False, "The packer", "The oven", SEQ_PHONE, aria1),
              "The order of the lines that `DemandDemo` printed on the test Mac, with Reactor 3.8.8. Rule 1.1: never more `onNext` signals than the subscriber requested.")

# ------------------------------------------------------------------ part 3
S2 = """A stream that stops with no error frequently has a subscriber that requested nothing. Demand never times out. If the subscriber sends no `request(n)`, the publisher waits with no end.

`RequestZeroDemo` shows it. Rule 3.9 says that `request(n)` with `n <= 0` must give `onError(IllegalArgumentException)`. The subscriber of the demo breaks the rule: it calls `request(0)` on two publishers. On the test Mac, the demo printed:

```text
JDK SubmissionPublisher: onError java.lang.IllegalArgumentException: non-positive subscription request
Reactor Flux.range: no signal at all, the stream just stalls
```

The JDK publisher follows the rule. Reactor sent no signal. In this demo, the subscriber reaches Reactor through `JdkFlowAdapter`, the JDK adapter of Reactor. The bytecode of Reactor 3.8.8 shows the cause: `Operators.validate` writes "Negative request" to the log at the DEBUG level and returns.

Is Reactor always silent? No. In a second test, a plain `org.reactivestreams.Subscriber` called `request(0)` on `Flux.range`. It got `onError` with the message `§3.9 violated`. Reactor puts a strict wrapper around a subscriber that is not one of its own types. A `BaseSubscriber`, the subscriber class of Reactor, got no signal.

Learn these four rules first:

- Rule 2.13: a subscriber method returns normally. To stop the stream, call `cancel()`. Do not throw.
- Rule 2.8: after `cancel()`, `onNext` can still come for items that the subscriber requested before.
- Rule 1.3: the signals to one subscriber come one at a time, so the fields of the subscriber need no lock.
- Rule 3.17: demand of `Long.MAX_VALUE` means no limit. A subscriber that requests it turns backpressure off.

What occurs if `onNext` throws? The exception lands in the delivery code of the publisher, on a thread of the publisher. The tests of the task show the result. With the unfinished class, three tests wait 3 seconds for a stream that never ends.

Next action: run the box below, and change `request(0)` to `request(2)`."""

def zero(wide):
    label = ("Three rows, each with a publisher path and its answer to request(0). The JDK SubmissionPublisher sends onError. "
             "Reactor with a plain Subscriber sends onError. Reactor through the JDK adapter sends no signal, and the stream stalls.")
    if wide:
        s = Svg(700, 184, label)
        w, xl, xr = 270, 40, 390
        rows = [("JDK SubmissionPublisher", "Flow.Subscriber", "onError", "IllegalArgumentException", "stone"),
                ("Reactor Flux.range", "plain Subscriber", "onError", "IllegalArgumentException", "stone"),
                ("Reactor Flux.range", "through JdkFlowAdapter", "no signal", "the stream stalls", "acc")]
    else:
        s = Svg(340, 184, label)
        w, xl, xr = 148, 10, 182
        rows = [("JDK publisher", "Flow.Subscriber", "onError", "IllegalArgument", "stone"),
                ("Reactor", "plain Subscriber", "onError", "IllegalArgument", "stone"),
                ("Reactor", "JDK adapter", "no signal", "it stalls", "acc")]
    for i, (a, asub, b, bsub, hue) in enumerate(rows):
        y = 8 + i * 58
        s.card(xl, y, w, 46, a, "sky", sub=asub)
        s.line(xl + w, y + 23, xr - 4, y + 23, "ln-r", head=True)
        s.card(xr, y, w, 46, b, hue, sub=bsub)
    return s.svg()

FIG2 = figure("For request(0), the JDK publisher sends onError, and one path of Reactor sends no signal",
              "On the left: the publisher and the subscriber that calls `request(0)`. On the right: the signal that came back.",
              zero(True), zero(False),
              "Measured on the test Mac with JDK 25 and Reactor 3.8.8. A `BaseSubscriber` of Reactor also got no signal. Rule 3.9 asks for `onError`.")

# ------------------------------------------------------------------ part 4
S3 = f"""Use `submit` when the producer can wait, and use `offer` when the producer must not wait. The two are methods of `SubmissionPublisher`, the one ready publisher of the JDK.

Java 9 put a copy of the four interfaces into the JDK, as nested types of `java.util.concurrent.Flow`. The methods and the rules are the same, and the package is different. Reactor uses the `org.reactivestreams` types, and `JdkFlowAdapter` converts between the two sets.

{pair('''try (var oven = new SubmissionPublisher<Loaf>()) {
    oven.subscribe(new BatchingSubscriber<>(32, packer::box));   // asks for 32 at a time
    for (Loaf loaf : loavesOfToday) {
        oven.submit(loaf);       // waits while the buffer of this packer is full
    }
}   // close(): each subscriber gets onComplete after the loaves that wait''', '''SubmissionPublisher<Loaf>().use { oven ->
    oven.subscribe(BatchingSubscriber(32, packer::box))         // asks for 32 at a time
    for (loaf in loavesOfToday) {
        oven.submit(loaf)        // waits while the buffer of this packer is full
    }
}   // close(): each subscriber gets onComplete after the loaves that wait''')}

`SubmissionPublisher` keeps a buffer for each subscriber: a place where items wait for delivery. On the test Mac, `Flow.defaultBufferSize()` printed 256. That buffer is the reason for the 257 loaves of the first demo.

- `submit(item)` blocks the thread of the producer while the buffer of a subscriber is full.
- `offer(item, onDrop)` does not block. If a buffer is full, it calls your drop handler and returns a negative number.
- `close()` sends `onComplete` to each subscriber, after the items that wait.

`SaturationDemo` has a buffer of 2 slots and a packer that never calls `request`. It offers 10 loaves. On the test Mac, it printed:

```text
offer(1) -> 1
offer(2) -> 2
offer(3) -> -1
...
offer(10) -> -1
dropped 8 of 10, lag 2
```

The first two offers fill the buffer, and `offer` returns the lag: the number of items that wait. The publisher dropped the other 8 loaves. The packer got no loaf. Its `onNext` prints a `got` line, and no such line came.

If a consumer is too slow, a program has four choices: slow the producer, buffer up to a limit, drop items, or fail. `submit` is the first choice, and `offer` is the third. A queue with no limit is none of the four. It only moves the failure to a later time.

The limit of `SubmissionPublisher`: it has no operators, the methods that change a stream, such as `map`. Reactor has them.

Next action: run the box below, and write the result of each `offer`."""

def belt(wide):
    label = ("Flow: the oven offers 10 loaves to a buffer of 2 slots. Loaf 1 and loaf 2 wait in the buffer. "
             "The publisher drops 8 loaves. The packer sent no request, so it gets no loaf.")
    if wide:
        s = Svg(700, 142, label)
        s.card(20, 10, 200, 46, "Oven: offer", "peach", sub="10 loaves")
        s.line(220, 33, 246, 33, "ln", head=True)
        s.card(250, 10, 200, 46, "Buffer: 2 slots", "butter", sub="loaf 1 and loaf 2 wait")
        s.card(480, 10, 200, 46, "Packer: no request", "sky", sub="got 0 loaves")
        s.line(350, 56, 350, 82, "ln", head=True)
        s.card(250, 86, 200, 46, "Dropped", "acc", sub="8 loaves")
        return s.svg()
    s = Svg(340, 264, label)
    s.card(40, 8, 260, 46, "Oven: offer", "peach", sub="10 loaves")
    s.line(170, 54, 170, 72, "ln", head=True)
    s.card(40, 76, 260, 46, "Buffer: 2 slots", "butter", sub="loaf 1 and loaf 2 wait")
    s.line(170, 122, 170, 140, "ln", head=True)
    s.card(40, 144, 260, 46, "Dropped", "acc", sub="8 loaves")
    s.card(40, 210, 260, 46, "Packer: no request", "sky", sub="got 0 loaves")
    return s.svg()

FIG3 = figure("With no request, a buffer of 2 kept 2 of 10 loaves, dropped 8 and delivered none",
              "The path of the 10 loaves of `SaturationDemo`. No line goes to the packer, because no loaf went there.",
              belt(True), belt(False),
              "One run on the test Mac. `offer` returned 1, 2 and then -1 eight times. With `submit` in the place of `offer`, the program waited at loaf 3.")

# ------------------------------------------------------------------ part 5
S4 = """Use reactive code for a stream, and use virtual threads for a plain request and reply. Non-blocking code does not make one call faster. It lets a small number of threads keep many slow calls in flight.

`WaitingCallsDemo` starts 1,000 calls. Each call waits 120 ms, as a call to a slow service does. The demo runs the calls in three ways. On the test Mac, one run printed:

```text
200 platform threads, each call blocks:             656 ms
1 virtual thread for each call, each call blocks:   140 ms
Reactor Mono.delay, no call blocks:                 173 ms (the timers ran on 12 threads)
```

Why 656 ms for the pool? A thread that blocks does no other work, so 200 threads hold 200 calls at one time. 1,000 calls need five rounds of 120 ms. Little's law gives the same limit: 200 threads divided by 0.12 s is about 1,667 calls in one second.

In the Reactor line, no thread waits for a call. Non-blocking I/O works this way: the thread gives the request to the operating system and continues with other work. A callback runs when the answer arrives. `Mono.delay` is a timer that takes the place of such a call. Twelve threads ran all 1,000 timers.

The virtual threads were as fast, with blocking code. A virtual thread that blocks leaves its carrier thread, so the carrier runs other virtual threads. Three runs gave 134 to 140 ms for virtual threads and 168 to 174 ms for Reactor. This difference is small, and it proves nothing about your service.

Reactive code has a strict rule. An event loop is one thread that serves many connections and never waits. No code on an event-loop thread can block: one blocking call there stops each request of that thread.

The [Spring reference](https://docs.spring.io/spring-framework/reference/web/webflux/new-framework.html) agrees: "Reactive and non-blocking generally do not make applications run faster." It names the gain as scale with a small, fixed number of threads.

Where does reactive code fit? It fits a problem that is a stream. Such a problem needs backpressure, a cancel signal that reaches the source, retries or timeouts.

Next action: run the box below, and compare the three times."""

rows4 = [("200 pool threads", 656, "656 ms", "stone"), ("1,000 virtual threads", 140, "140 ms", "sky"), ("Reactor: 12 threads", 173, "173 ms", "mint")]
aria4 = ("Bars: 1,000 calls that each wait 120 milliseconds took 656 milliseconds on a pool of 200 platform threads, "
         "140 milliseconds on 1,000 virtual threads, and 173 milliseconds with Reactor timers on 12 threads.")
FIG4 = figure("1,000 calls of 120 ms took 656 ms on 200 pool threads, and 173 ms on 12 Reactor threads",
              "The time to finish 1,000 calls that each wait 120 ms, in milliseconds, for each way to run them.",
              bars(rows4, 700, aria4, accent=2), bars(rows4, 700, aria4, accent=2, wide=False),
              "One run of `WaitingCallsDemo` on the test Mac. Three runs gave 649 to 656 ms, 134 to 140 ms and 168 to 174 ms. The times change with the load of the computer.")

# ------------------------------------------------------------------ worked example, compare and drill code
W0J = """class ReportSubscriber implements Flow.Subscriber<Order> {
    private Flow.Subscription s;

    public void onSubscribe(Flow.Subscription s) {
        this.s = s;
        s.request(Long.MAX_VALUE);
    }
    public void onNext(Order order) {
        if (order.total() == null) throw new IllegalStateException("bad order " + order.id());
        file.append(order.toLine());
    }
    public void onError(Throwable t) { s.request(1); }   // "try again"
    public void onComplete() { file.close(); }
}"""
W0K = """class ReportSubscriber : Flow.Subscriber<Order> {
    private lateinit var s: Flow.Subscription

    override fun onSubscribe(s: Flow.Subscription) {
        this.s = s
        s.request(Long.MAX_VALUE)
    }
    override fun onNext(order: Order) {
        if (order.total == null) throw IllegalStateException("bad order ${order.id}")
        file.append(order.toLine())
    }
    override fun onError(t: Throwable) = s.request(1)   // "try again"
    override fun onComplete() = file.close()
}"""
W2J = """class ReportSubscriber implements Flow.Subscriber<Order> {
    private Flow.Subscription s;
    private boolean stopped;
    volatile Throwable failure;

    public void onSubscribe(Flow.Subscription s) {
        this.s = s;
        s.request(1);                          // 1. demand with a limit
    }
    public void onNext(Order order) {
        if (stopped) return;                   // 2. rule 2.8: late items can still come
        if (order.total() == null) {
            stopped = true;
            failure = new IllegalStateException("bad order " + order.id());
            s.cancel();                        // 3. stop with cancel, never with throw
            return;
        }
        file.append(order.toLine());
        s.request(1);                          // 4. ask for the next order after the work
    }
    public void onError(Throwable t) { failure = t; file.close(); }   // 5. terminal: only clean up
    public void onComplete() { file.close(); }
}"""
W2K = """class ReportSubscriber : Flow.Subscriber<Order> {
    private lateinit var s: Flow.Subscription
    private var stopped = false
    @Volatile var failure: Throwable? = null

    override fun onSubscribe(s: Flow.Subscription) {
        this.s = s
        s.request(1)                               // 1. demand with a limit
    }
    override fun onNext(order: Order) {
        if (stopped) return                        // 2. rule 2.8: late items can still come
        if (order.total == null) {
            stopped = true
            failure = IllegalStateException("bad order ${order.id}")
            s.cancel()                             // 3. stop with cancel, never with throw
            return
        }
        file.append(order.toLine())
        s.request(1)                               // 4. ask for the next order after the work
    }
    override fun onError(t: Throwable) { failure = t; file.close() }   // 5. terminal: only clean up
    override fun onComplete() = file.close()
}"""
DJ = """class StopAtBurnt implements Flow.Subscriber<String> {
    private Flow.Subscription s;
    private boolean stopped;

    public void onSubscribe(Flow.Subscription s) {
        this.s = s;
        s.request(1);
    }
    public void onNext(String loaf) {
        if (stopped) return;                 // rule 2.8
        if (loaf.startsWith("burnt")) {
            stopped = true;
            s.cancel();                      // rule 2.13: cancel, do not throw
            return;
        }
        System.out.println("boxed " + loaf);
        s.request(1);
    }
    public void onError(Throwable t) { t.printStackTrace(); }
    public void onComplete() { System.out.println("done"); }
}"""
DK = """class StopAtBurnt : Flow.Subscriber<String> {
    private lateinit var s: Flow.Subscription
    private var stopped = false

    override fun onSubscribe(s: Flow.Subscription) {
        this.s = s
        s.request(1)
    }
    override fun onNext(loaf: String) {
        if (stopped) return                        // rule 2.8
        if (loaf.startsWith("burnt")) {
            stopped = true
            s.cancel()                             // rule 2.13: cancel, do not throw
            return
        }
        println("boxed $loaf")
        s.request(1)
    }
    override fun onError(t: Throwable) = t.printStackTrace()
    override fun onComplete() = println("done")
}"""
CJ = """oven.subscribe(new Flow.Subscriber<Loaf>() {
    private Flow.Subscription s;

    public void onSubscribe(Flow.Subscription s) {
        this.s = s;
        s.request(1);                    // the first request: one loaf
    }
    public void onNext(Loaf loaf) {
        packer.box(loaf);                // slow work
        s.request(1);                    // only now ask for the next loaf
    }
    public void onError(Throwable t) { log.error("the oven stopped", t); }
    public void onComplete() { log.info("all loaves boxed"); }
});"""
CK = """oven.subscribe(object : Flow.Subscriber<Loaf> {
    private lateinit var s: Flow.Subscription

    override fun onSubscribe(s: Flow.Subscription) {
        this.s = s
        s.request(1)                     // the first request: one loaf
    }
    override fun onNext(loaf: Loaf) {
        packer.box(loaf)                 // slow work
        s.request(1)                     // only now ask for the next loaf
    }
    override fun onError(t: Throwable) = log.error("the oven stopped", t)
    override fun onComplete() = log.info("all loaves boxed")
})"""

SPEC = "https://github.com/reactive-streams/reactive-streams-jvm/blob/master/README.md"
FLOW = "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/concurrent/Flow.html"
SUBP = "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/concurrent/SubmissionPublisher.html"
SPRING = "https://docs.spring.io/spring-framework/reference/web/webflux/new-framework.html"

# ------------------------------------------------------------------ the record
L = {
 "id": "rx-01",
 "format": 2,
 "title": "Why reactive: push, pull and backpressure",
 "minutes": 60,
 "goal": "By the end, you can explain how `request(n)` stops a fast producer that fills the memory of a slow consumer. You can write a `Flow.Subscriber` that follows the rules and asks for items in batches.",
 "before": [
  {"id": "exec-02", "idea": "A thread pool keeps each task that it cannot run yet in a queue, and a queue with no limit never refuses a task."},
  {"id": "exec-03", "idea": "Little's law: the calls in flight are the calls in one second times the seconds that one call takes."},
  {"id": "vt-02", "idea": "A virtual thread that blocks leaves its carrier thread, and the carrier runs other virtual threads."}
 ],
 "warmup": {
  "q": "An oven thread gives 100,000 loaves to `Executors.newSingleThreadExecutor()`, one `execute` call for each loaf. The packer thread needs 10 microseconds for each loaf. When the loop of the oven ends, how many loaves are in boxes?",
  "options": ["All 100,000, because `execute` waits for its task", "About half of the loaves", "Fewer than 1,000", "None, because the packer starts after the loop"],
  "answer": 2,
  "why": "On the test Mac, the loop ended after 10 to 11 ms in three runs, and the packer had 895 to 946 loaves in boxes. More than 99,000 loaves waited in the queue of the executor. `execute` puts the task in the queue and returns. Your numbers will be different."
 },
 "sections": [
  {"h": "A fast oven fills the memory of a slow packer", "body": S0, "figure": FIG0,
   "refs": [{"title": "Reactor reference: from imperative to reactive programming (push and pull)", "url": "https://github.com/reactor/reactor-core/blob/3.8.x/docs/modules/ROOT/pages/reactiveProgramming.adoc", "kind": "read"}],
   "try": {"title": "Fill the memory, then use demand", "minutes": 4,
    "steps": ["Read `DrowningDemo`, and write the time that you expect for the oven in each half.",
              "Run the command of the box from the `labs` folder.",
              "In `packLoaf`, change `10_000` to `20_000`, and run the demo again."],
    "code": jv("DrowningDemo"),
    "expect": "With plain push, the oven finishes in about 10 ms, and almost all loaves wait. On the test Mac, three runs left 99,054 to 99,105 loaves. With demand, the oven took 1,158 to 1,179 ms, and never more than 257 loaves waited. With 20,000 ns for each loaf, the oven with demand took 2,176 to 2,320 ms, and the 257 did not change. The times change with the load of the computer."}},
  {"h": "Reactive Streams: a publisher sends only what request(n) permits", "body": S1, "figure": FIG1,
   "refs": [{"title": "Reactive Streams for the JVM: the specification and its rules", "url": SPEC, "kind": "docs"}],
   "try": {"title": "Read one conversation of signals", "minutes": 3,
    "steps": ["Read `DemandDemo`, and write the lines that you expect after the first `request(2)`.",
              "Run the command of the box from the `labs` folder.",
              "Change the two `packer.ask(2)` calls to `packer.ask(1)`, and run the demo again."],
    "code": jv("DemandDemo"),
    "expect": "The first run prints the ten lines of the text: two loaves after the first request, then loaf-3 and `onComplete` after the second request. With `ask(1)`, the test Mac printed `onNext(loaf-1)` and `onNext(loaf-2)`. Loaf-3 and `onComplete` did not come, because the demand was 0. The program still ends, because no thread waits for the stream."}},
  {"h": "A stream that stalls: request(0) and four rules", "body": S2, "figure": FIG2,
   "refs": [{"title": "Reactive Streams for the JVM: the specification and its rules", "url": SPEC, "kind": "docs"}],
   "try": {"title": "Break rule 3.9", "minutes": 3,
    "steps": ["Read the `Rude` subscriber in `RequestZeroDemo`, and write the signal that you expect from each publisher.",
              "Run the command of the box from the `labs` folder.",
              "Change `request(0)` to `request(2)`, and run the demo again."],
    "code": jv("RequestZeroDemo"),
    "expect": "With `request(0)`, the JDK publisher prints `onError java.lang.IllegalArgumentException: non-positive subscription request`, and Reactor sends no signal. With `request(2)`, the test Mac printed `onNext 1` and `onComplete` for the JDK publisher, which has one item. Reactor printed `onNext 1` and `onNext 2`, and no `onComplete`: item 3 waits for demand."}},
  {"h": "Flow and SubmissionPublisher: submit waits, and offer drops", "body": S3, "figure": FIG3,
   "refs": [{"title": "Flow (Java SE 25 API)", "url": FLOW, "kind": "docs"},
            {"title": "SubmissionPublisher (Java SE 25 API)", "url": SUBP, "kind": "docs"}],
   "try": {"title": "Fill a buffer of two slots", "minutes": 4,
    "steps": ["Read `SaturationDemo`, and write the number that you expect from each `offer`.",
              "Run the command of the box from the `labs` folder.",
              "Replace the full `offer(...)` call with `publisher.submit(i)`, and run the demo again.",
              "Stop the program with Ctrl+C."],
    "code": jv("SaturationDemo"),
    "expect": "The first two offers return 1 and 2. Offers 3 to 10 return -1, and the last line is `dropped 8 of 10, lag 2`. With `submit`, the test Mac printed the lines for loaf 1 and loaf 2, and then the program waited at loaf 3. After 6 seconds, it still waited. That wait is backpressure on your thread."}},
  {"h": "Non-blocking: fewer threads, and no faster call", "body": S4, "figure": FIG4,
   "refs": [{"title": "Spring Framework reference: WebFlux overview (applicability and performance)", "url": SPRING, "kind": "read"}],
   "try": {"title": "Run 1,000 slow calls in three ways", "minutes": 3,
    "steps": ["Read `WaitingCallsDemo`, and write the time that you expect for each of the three ways.",
              "Run the command of the box from the `labs` folder.",
              "Change `POOL` from 200 to 500, and run the demo again."],
    "code": jv("WaitingCallsDemo"),
    "expect": "On the test Mac, three runs gave 649 to 656 ms for the pool of 200 threads. The virtual threads took 134 to 140 ms, and Reactor took 168 to 174 ms on 12 threads. With a pool of 500 threads, the first line gave 272 to 275 ms: 1,000 calls are two rounds of 120 ms. The times change with the load of the computer."}}
 ],
 "analogy": "A bakery leaves one loaf at your door each morning. Nobody waits, and the bakery decides how many loaves come. After two weeks away, 14 loaves are at your door. A note on the door is the fix: \"two loaves, then wait for my next note\". `request(n)` is that note. The picture breaks at time: a baker sees that a customer writes no note, and a publisher waits with no end.",
 "in_your_world": "You meet this problem each time a fast source feeds a slow receiver. Examples are a message consumer that writes to a database, a file export, and a client on a slow network. Search your code for `newFixedThreadPool`, `newSingleThreadExecutor` and a `LinkedBlockingQueue` with no size. Each one is a queue with no limit. For each one, decide what occurs when the receiver is slow: the producer waits, the program drops items, or the program fails.",
 "mistake": "The usual mistake is `request(Long.MAX_VALUE)` in `onSubscribe`, because it is the shortest code that gets all items. It turns backpressure off, so a slow handler lets the items collect in memory. The second mistake is an exception that leaves `onNext`. The publisher cannot give it back to your code, and the stream stops with no message. Request a batch, and stop the stream with `cancel()`.",
 "compare": {
  "title": "A Flow.Subscriber that takes one loaf at a time, in Java and Kotlin",
  "java": {"title": "OneAtATime.java", "src": CJ},
  "kotlin": {"title": "OneAtATime.kt", "src": CK},
  "note": "The protocol code is the same in the two languages. In Kotlin, `lateinit var s` replaces a field that can be null, and `object : Flow.Subscriber<Loaf>` is the anonymous class. Neither language stops the usual mistake: `request(Long.MAX_VALUE)` in `onSubscribe`. A second name can confuse: `kotlinx.coroutines.flow.Flow` is a different type from `java.util.concurrent.Flow`, and it has no `request(n)`."
 },
 "worked": {
  "title": "Find the broken rules in a subscriber",
  "steps": [
   {"say": "A teammate wrote this subscriber. It gets the cake orders of the day and writes one line for each order to a report file. Find the broken rules before you read the next step.",
    "code": W0J, "lang": "java", "alt_code": W0K, "alt_lang": "kotlin"},
   {"say": "The subscriber breaks three rules. `request(Long.MAX_VALUE)` turns backpressure off (rule 3.17), so a slow disk lets the orders collect in memory. The `throw` in `onNext` breaks rule 2.13. The `request` call in `onError` breaks rule 2.3: after a terminal signal, a subscriber must not call the subscription.", "code": "", "lang": ""},
   {"say": "Fix one rule at a time. Ask for one order at a time. For a bad order, cancel the subscription and keep the error in a field. In `onError`, only clean up.",
    "code": W2J, "lang": "java", "alt_code": W2K, "alt_lang": "kotlin"},
   {"say": "This version is correct, and it makes one `request(1)` call for each order. Each call goes into the publisher. The task asks for the same rules with demand in batches: one `request` call for each full batch.", "code": "", "lang": ""}
  ]
 },
 "lab": {
  "title": "A Flow.Subscriber that asks in batches",
  "minutes": 15,
  "files": [f"{lab}/main/{P}/BatchingSubscriber.java"],
  "run": "./gradlew :reactive:test --tests 'workbench.reactive.l01.*'",
  "steps": [
   "Run the tests, and read the messages. On the test Mac, all five tests failed before the fix, and three of them waited 3 seconds.",
   "Write `onSubscribe`: keep the subscription, and call `request(batchSize)`. If a subscription is active, cancel the new one and return.",
   "Write `onNext`: reject `null`, give the item to the handler, and count it. After a full batch, call `request(batchSize)` again.",
   "Make a handler that throws safe. Catch the exception, cancel the subscription, keep the error, and count down `done`. Ignore each later `onNext`.",
   "Write `onError` and `onComplete` so that `await` returns. Run the tests until all five pass."
  ],
  "hints": [
   "You need two more fields: an `int` that counts the items of the current batch, and a `boolean` that says \"cancelled\". Signals come one at a time (rule 1.3), so plain fields are safe.",
   "For 10 items in batches of 4, the test expects the requests `[4, 4, 4]`. Eleven requests mean one request for each item. Only `[4]` means that the counter never goes back to 0.",
   "`Objects.requireNonNull(item)` is all that rule 2.13 asks for a `null` item."
  ],
  "done_when": "All five tests in `BatchingSubscriberTest` pass."
 },
 "drill": {
  "title": "Write a subscriber for one item at a time from memory",
  "minutes": 5,
  "prompt": "Close this page. Write a `Flow.Subscriber<String>` that requests one loaf at a time and prints each loaf. At the first loaf with a name that starts with `\"burnt\"`, it cancels the subscription and does not throw. Then compare your code with the answer, and check the guard for loaves that come after the cancel.",
  "answer": {"lang": "java", "src": DJ, "alt": {"lang": "kotlin", "src": DK}}
 },
 "recap": [
  "Plain push into a queue with no limit hides a slow consumer in memory. Backpressure gives the producer the speed of the consumer.",
  "A publisher sends at most the number of items that the subscriber requested with `request(n)` (rule 1.1).",
  "A subscriber stops a stream with `cancel()` and never with an exception. A stream with no demand stalls with no error.",
  "`SubmissionPublisher.submit` blocks while a buffer is full, and `offer` drops the item and returns a negative number.",
  "Non-blocking code keeps many slow calls in flight on few threads. It does not make one call faster."
 ],
 "quiz": [
  {"q": "A subscriber calls `request(3)` in `onSubscribe` and never calls `request` again. The publisher has 10 items ready. What does the subscriber get?",
   "options": ["All 10 items, because they are ready", "3 items, and then `onComplete`", "3 items, and then no signal", "1 item, because each `onNext` needs its own request"],
   "answer": 2,
   "why": "Rule 1.1 limits the `onNext` signals to the total that the subscriber requested. The publisher still has items, so it does not send `onComplete`. In `DemandDemo` on the test Mac, a subscriber that requested 2 of 3 loaves got 2 loaves and no `onComplete`."},
  {"q": "In `onNext`, your handler fails on a bad order. What must the subscriber do?",
   "options": ["Throw the exception, so that the publisher calls `onError`", "Call `cancel()`, keep the error, and return normally", "Call `request(0)` as a sign of a problem", "Ignore the failure, and call `request(1)` for the next order"],
   "answer": 1,
   "why": "Rule 2.13 says that a subscriber method returns normally. `cancel()` is the legal way for a subscriber to stop the stream. `request(0)` breaks rule 3.9."},
  {"q": "An oven thread calls `SubmissionPublisher.submit(loaf)` in a loop. One subscriber is slow, and its buffer of 256 is full. What occurs?",
   "options": ["`submit` blocks until that subscriber has room", "`submit` drops the loaf and returns -1", "`submit` throws `IllegalStateException`", "The loaf goes only to the subscribers that have room"],
   "answer": 0,
   "why": "`submit` blocks while the buffer of a subscriber is full, so the producer gets the speed of the slowest subscriber. `offer` is the method that drops the item and returns a negative number."},
  {"q": "A team wants to move a service to reactive code. Which reason is the strongest?",
   "options": ["Each request to the service will finish faster", "The code will be easier to debug", "The service will need no timeouts", "Few threads can hold many slow calls"],
   "answer": 3,
   "why": "The Spring reference says that reactive code generally does not make an application faster. The gain is scale with a small number of threads. On the test Mac, 12 Reactor threads ran 1,000 waits of 120 ms in 168 to 174 ms."},
  {"q": "A virtual thread calls a slow service through a socket and waits 120 ms for the answer. What does its carrier thread do in that time?",
   "options": ["It blocks for 120 ms, as a platform thread does", "The JVM starts a new carrier for each wait", "It runs other virtual threads", "The call throws, because a virtual thread cannot block"],
   "answer": 2,
   "why": "A virtual thread that blocks on a socket read leaves its carrier, and the carrier runs other virtual threads. For this reason, blocking code on virtual threads scales with no reactive code. On the test Mac, 1,000 virtual threads finished 1,000 waits of 120 ms in 134 to 140 ms.",
   "from": "vt-02"}
 ],
 "flashcards": [
  {"front": "What does `request(n)` permit?", "back": "The publisher can send at most `n` more `onNext` signals (rule 1.1). It can send fewer and then complete or fail."},
  {"front": "In what order can a subscriber get signals?", "back": "`onSubscribe onNext* (onError | onComplete)?`: one `onSubscribe`, zero or more `onNext`, then at most one terminal signal."},
  {"front": "How does a subscriber stop a stream when its handler fails?", "back": "It calls `subscription.cancel()` and returns normally. An exception from `onNext` breaks rule 2.13."},
  {"front": "What does `SubmissionPublisher.submit` do when the buffer of a subscriber is full?", "back": "It blocks the calling thread until the buffer has room. `offer` drops the item and calls your drop handler."},
  {"front": "A subscriber calls `request(0)` on a Reactor `Flux` through `JdkFlowAdapter`. What comes back?", "back": "No signal: the stream stalls. Rule 3.9 asks for `onError(IllegalArgumentException)`, and the JDK `SubmissionPublisher` sends it."},
  {"front": "What does `request(Long.MAX_VALUE)` mean?", "back": "Demand with no limit: \"send all items\". It turns backpressure off (rule 3.17)."}
 ],
 "terms": [
  {"term": "Backpressure", "plain": "The consumer tells the producer how many items it can take, and the producer sends no more."},
  {"term": "Demand", "plain": "The number of items that a subscriber requested with `request(n)` and did not get yet."},
  {"term": "Publisher", "plain": "The source of a stream. It sends items to a subscriber, and never more than the demand."},
  {"term": "Subscriber", "plain": "The receiver of a stream. It gets `onSubscribe`, then `onNext` for each item, then `onError` or `onComplete`."},
  {"term": "Subscription", "plain": "The link between one publisher and one subscriber. It carries `request(n)` and `cancel()` to the publisher."},
  {"term": "Terminal signal", "plain": "`onError` or `onComplete`. After one of them, no signal comes."},
  {"term": "Non-blocking I/O", "plain": "The thread gives a request to the operating system and continues, and a callback runs when the answer arrives."}
 ],
 "explain_back": {
  "prompt": "A teammate says: \"We do not need `request(n)`. A queue between the producer and the consumer does the same job.\" Explain what demand gives you, and when a queue is good.",
  "answer": "A queue with no limit lets the producer run at its own speed. If the consumer is slower, the queue grows until the memory is full, and the producer never knows. With `request(n)`, the publisher sends at most the number of items that the consumer requested, so the producer gets the speed of the consumer. A queue is good if it has a size and you decided what occurs when it is full: the producer waits, or the queue refuses the item."
 },
 "deeper": {
  "minutes": 5,
  "body": f"Two facts from the documentation. This lesson did not measure them.\n\nDemand adds up. [Rule 3.8 of the specification]({SPEC}) says that each `request(n)` adds `n` to the demand. After `request(5)` and `request(10)`, the publisher can send 15 items. This is the reason that `request` takes a `long`.\n\nKotlin has a second type with the name `Flow`. [`kotlinx.coroutines.flow.Flow`](https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-core/kotlinx.coroutines.flow/-flow/) is a coroutine stream with no `request(n)`. Its `emit` suspends until the collector is ready, so the producer cannot run ahead. The track on Kotlin Flow covers it."
 },
 "sources": [
  {"title": "Reactive Streams for the JVM: specification (README with all rules)", "url": SPEC},
  {"title": "java.util.concurrent.Flow (Java SE 25 API)", "url": FLOW},
  {"title": "SubmissionPublisher (Java SE 25 API)", "url": SUBP},
  {"title": "Reactor reference guide: introduction to reactive programming (source)", "url": "https://github.com/reactor/reactor-core/blob/3.8.x/docs/modules/ROOT/pages/reactiveProgramming.adoc"},
  {"title": "Spring Framework reference: WebFlux overview", "url": SPRING}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/rx01_stage.py)
from rx01_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/rx-01.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
