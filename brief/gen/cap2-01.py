"""Lesson cap2-01, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/cap2-01.py

Each number in this lesson comes from a run on the test Mac (Apple M2 Max, 12 cores, macOS 27.0.1,
OpenJDK 25.0.5, Netty 4.2.20). The runs are listed in brief/retrofit/cap2-01.md.
"""
import json, pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import bars, compare, figure, flow, sequence

lab = "labs/quotes/src"
J, K = "java/workbench/quotes/l01", "kotlin/workbench/quotes/l01"
read = lambda p: (ROOT / p).read_text()


def demo(name):
    """The code of a box: a Java demo with its Kotlin twin."""
    run = lambda c: f"./gradlew :quotes:demo -Pmain=workbench.quotes.l01.{c}"
    return {"lang": "java", "title": f"{name}.java", "src": read(f"{lab}/demo/{J}/{name}.java"), "run": run(name),
            "file": f"{lab}/demo/{J}/{name}.java",
            "alt": {"lang": "kotlin", "title": f"{name}.kt", "src": read(f"{lab}/demo/{K}/{name}.kt"), "run": run(f"{name}Kt"),
                    "file": f"{lab}/demo/{K}/{name}.kt"}}


def pair(java, kotlin):
    """A Java fence and its Kotlin twin, side by side, as the validator expects."""
    return f"```java\n{java}\n```\n\n```kotlin\n{kotlin}\n```"


def same_as(path, snippet):
    """A typed Java snippet must agree with the lab file: each of its code lines is a line of that file."""
    strip = lambda line: re.sub(r"\s+", " ", line.split("//")[0]).strip()
    have = {strip(l) for l in read(path).splitlines()}
    for line in snippet.splitlines():
        assert not strip(line) or strip(line) in have, f"not in {path}: {line}"
    return snippet


SOL = f"{lab}/solution/{J}"

# ------------------------------------------------------------------ part 1: the protocol and the rule (the video is here, index 0)
S0 = """Put a number on each request, and repeat it on the reply. Then the server can answer in any order, and the client still finds its answer.

The program of this capstone is a quote service. It gives the price of a parcel before anyone sends the parcel. You build it in three lessons:

1. This lesson builds the server on Netty.
2. "Fan out with coroutines, inside a deadline" asks three couriers for a price: Northline, Eastgate and Fjord. The three names are invented.
3. "Hold up under load" adds the limits for a busy day.

A client opens a TCP connection and sends one line of text. The server answers with one line:

```text
client: 7 LISBON
server: 7 OK LISBON 12.42 northline
```

The `7` is the request id. The client chooses it. The rest of the reply is the result, the town, the lowest price, and the courier that gave it.

Why does the client need the id? A reply leaves when its price arrives, so a fast courier can overtake a slow one. `ProtocolDemo` sends `7 LISBON`, then `8 DUBLIN`, and the price of Dublin comes back first. On the test Mac (Apple M2 Max, JDK 25, Netty 4.2.20), it printed:

```text
DUBLIN answers first     -> out [8 OK DUBLIN 9.80 fjord]
LISBON answers           -> out [7 OK LISBON 12.42 northline]
```

One rule decides the rest of the design: the event loop never waits. An event loop is one thread that serves many connections in turn. A courier needs about 100 ms for a price. If the loop waits for that price, each connection of the loop waits too. The other parts of this lesson build a server that keeps this rule.

Next action: run the box below, and write the order of the replies that you expect."""

aria0 = ("A sequence with a client, the event loop and the couriers. The client sends 7 LISBON and 8 DUBLIN, and the loop asks for each price at once. "
         "The price of Dublin comes back first, so the reply for request 8 leaves first. The reply for request 7 leaves later.")
P0 = [("Client", "peach"), ("Event loop", "sky"), ("Couriers", "mint")]
R0 = [("call", 0, 1, "7 LISBON"), ("call", 1, 2, ("price for Lisbon?", "Lisbon?")), ("call", 0, 1, "8 DUBLIN"), ("call", 1, 2, ("price for Dublin?", "Dublin?")),
      ("reply", 2, 1, "9.80"), ("reply*", 1, 0, ("8 OK DUBLIN 9.80", "8 OK DUBLIN")), ("reply", 2, 1, "12.42"), ("reply", 1, 0, ("7 OK LISBON 12.42", "7 OK LISBON"))]
FIG0 = figure("The reply for request 8 leaves first, because its price arrived first",
              "Two requests on one connection, from the top to the bottom in time. A dashed arrow is an answer.",
              sequence(aria0, P0, R0), sequence(aria0, P0, R0, wide=False),
              "The order of `ProtocolDemo` on the test Mac. The demo completes the two prices by hand, Dublin first.")

# ------------------------------------------------------------------ part 2: the pipeline
PIPE_J = same_as(f"{SOL}/QuotePipeline.java", """public static ChannelHandler[] handlers(QuoteSource source) {
    return new ChannelHandler[] {
        new LineBasedFrameDecoder(QuoteProtocol.MAX_LINE),   // 1. bytes in, one line out, 64 bytes at most
        new StringDecoder(UTF_8),                            // 2. the bytes of a line to a String
        new StringEncoder(UTF_8),                            // 3. replies: a String to bytes
        new FlowControlHandler(),                            // 4. holds lines while the server does not read
        new QuoteHandler(source),                            // 5. answers the request
    };
}""")
PIPE_K = """fun handlers(source: QuoteSource): Array<ChannelHandler> = arrayOf(
    LineBasedFrameDecoder(QuoteProtocol.MAX_LINE),           // 1. bytes in, one line out, 64 bytes at most
    StringDecoder(UTF_8),                                    // 2. the bytes of a line to a String
    StringEncoder(UTF_8),                                    // 3. replies: a String to bytes
    FlowControlHandler(),                                    // 4. holds lines while the server does not read
    QuoteHandler(source),                                    // 5. answers the request
)"""
S1 = f"""Put the frame decoder first, and give it a limit of 64 bytes. TCP gives a stream of bytes with no marks, so one read can hold half a line or two lines. The frame decoder cuts the stream into lines. Each later handler then gets one complete message.

This is the full pipeline of one connection:

{pair(PIPE_J, PIPE_K)}

The server makes five new handlers for each connection. `QuoteHandler` keeps the state of its own connection, so two connections never share one.

A reply goes the other way. It starts at `QuoteHandler`, and the encoder changes the text to bytes.

Why the limit? A client can send bytes and never a newline. With no limit, the decoder keeps all of them and waits for the end of the line. With the limit, the decoder throws `TooLongFrameException`, and the server sends an error and closes. `ProtocolDemo` sends a line of 100 bytes:

```text
in a 100-byte line       -> out [ERR line too long]
channel open: false
```

The order of handler 4 has a reason too. It comes after the decoders and before `QuoteHandler`. The part on `FlowControlHandler` shows what goes wrong with no handler at that place.

Next action: run the box below with a limit of 6 bytes, and write the first line that fails."""

aria1 = ("Four stages from left to right. The bytes of a request arrive in two pieces, 7 LIS and BON. The frame decoder makes one line of 64 bytes at most. "
         "The string decoder makes the text 7 LISBON. QuoteHandler asks for a price.")
ST1 = [("Bytes", "7 LIS, then BON", "peach"), ("One line", "64 bytes at most", "acc"), ("String", "7 LISBON", "sky"), ("QuoteHandler", "asks for a price", "sky")]
FIG1 = figure("The frame decoder is first, so a line that is too long never arrives at QuoteHandler",
              "One request on its way through the handlers. The encoder and `FlowControlHandler` are not in the drawing.",
              flow(aria1, ST1), flow(aria1, ST1, wide=False),
              "The two pieces are the pieces that `ProtocolDemo` sends. A line of 100 bytes stops at the second stage.")

# ------------------------------------------------------------------ part 3: the loop never waits
WAIT_J = same_as(f"{lab}/main/{J}/QuoteHandler.java", """Quote q = source.quote(r.destination()).join();               // the loop waits here
ctx.writeAndFlush(QuoteProtocol.ok(r.id(), q));""")
WAIT_K = """val q = source.quote(r.destination).join()                    // the loop waits here
ctx.writeAndFlush(QuoteProtocol.ok(r.id, q))"""
S2 = f"""Never call `join()` on an event loop. Ask for the price, return, and write the reply when the price arrives.

The handler gets its prices from a `QuoteSource`. Its method `quote(destination)` returns a `CompletableFuture<Quote>` at once, and completes it later. The first draft of the handler waits for that future:

{pair(WAIT_J, WAIT_K)}

The draft is correct for one client, so a test with one client passes. `BlockedLoopDemo` has one event loop and ten clients, and the courier needs 100 ms for a price. On the test Mac, one run printed:

```text
join   10 replies after 1,112 ms; quotes waiting at the same time:  1
async  10 replies after   112 ms; quotes waiting at the same time: 10
```

With `join()`, the loop waits for the first price before it reads the second request. The courier never has more than one question. With the second handler, the loop reads all ten requests, and the ten prices come together. In three runs, `join` took 1,112 to 1,151 ms, and `async` took 108 to 112 ms.

Do more loops fix this? With two loops, `join` took 560 to 581 ms. Each loop served five clients, one after the other. More loops divide the wait, and they do not remove it.

How does a test prove that the loop is free? It counts, and it does not use a clock. The test of the lab holds 100 prices back and counts the calls that arrived at the source. With the draft, the test printed `expected: 100 but was: 1` on the test Mac. A slow computer does not change these two numbers.

The worked example builds this test.

Next action: run the box below, and write the two times that you expect."""


def loop_panel(join):
    """Four of the ten requests as bars in time, and the work of the loop under them."""
    def draw(s, x, y):
        x0, w, step = x + 80, 52, 60
        for i in range(4):
            yy = y + i * 30
            s.text(x, yy + 16, f"price {i + 1}", "cap", "start")
            s.rect(x0 + (i * step if join else 0), yy, w, 22, "bar mint", rx=3)
        s.text(x, y + 145, "the loop", "cap", "start")
        if join:
            s.card(x0, y + 124, 232, 32, "waits for each price", "acc")
        else:
            s.card(x0, y + 124, 232, 32, "free for other work", "sky")
        s.line(x0, y + 172, x + 316, y + 172, "ln", True)
        s.text(x, y + 176, "time", "cap mute", "start")
        s.text(x + 160, y + 202, "10 replies after 1,112 ms" if join else "10 replies after 112 ms", "cap")
    return draw


aria2 = ("Two panels with the first four of ten prices as bars in time. Left, with join: the prices come one after the other like a stair, and the loop waits for each one. "
         "The ten replies took 1,112 milliseconds. Right, with a callback: the prices come at the same time, and the loop is free. The ten replies took 112 milliseconds.")
A2, B2 = ("With join()", loop_panel(True)), ("With a callback", loop_panel(False))
FIG2 = figure("With join(), the ten prices come one after the other, and with a callback they come together",
              "The first four of the ten prices. A bar is the 100 ms that the courier needs for one price.",
              compare(aria2, 210, A2, B2), compare(aria2, 210, A2, B2, wide=False),
              "One run of `BlockedLoopDemo` on the test Mac, with one event loop. The bars show the order, and the times are for all ten replies.")

# ------------------------------------------------------------------ part 4: the callback runs on the loop
ASYNC_J = same_as(f"{SOL}/QuoteHandler.java", """CompletableFuture<Quote> quote = source.quote(r.destination());   // 1. returns at once
inFlight.add(quote);
updateReading(ctx);
quote.whenCompleteAsync((q, e) -> {                           // 2. later, on this channel's loop
    inFlight.remove(quote);
    if (ctx.channel().isActive()) {
        ctx.writeAndFlush(e == null ? QuoteProtocol.ok(r.id(), q) : QuoteProtocol.error(r.id(), e));
    }
    updateReading(ctx);
}, ctx.executor());                                           // 3. the thread of the callback""".replace("}, ctx.executor());                                           // 3. the thread of the callback", "}, ctx.executor());   // 3. the thread of the callback"))
ASYNC_K = """val quote = source.quote(r.destination)                       // 1. returns at once
inFlight += quote
updateReading(ctx)
quote.whenCompleteAsync({ q: Quote?, e: Throwable? ->         // 2. later, on this channel's loop
    inFlight -= quote
    if (ctx.channel().isActive) {
        ctx.writeAndFlush(if (e == null) QuoteProtocol.ok(r.id, q) else QuoteProtocol.error(r.id, e))
    }
    updateReading(ctx)
}, ctx.executor())   // 3. the thread of the callback"""
S3 = f"""Give `ctx.executor()` as the last argument of `whenCompleteAsync`. Then the callback runs on the event loop of this channel. A callback is code that you give away now and that runs later.

{pair(ASYNC_J, ASYNC_K)}

`inFlight` is the set of the requests that wait for a price. It is a plain `HashSet` with no lock. The loop adds each request to it, and the callback removes the request.

Which thread runs the callback? With plain `whenComplete`, the thread that completes the future also runs the callback. That is a thread of the courier. Then two threads change one `HashSet`, and updates are lost. With `whenCompleteAsync` and `ctx.executor()`, only the loop changes the set.

`CallbackThreadDemo` runs 200,000 requests in each form. After the last answer, the set must be empty. On the test Mac, one run printed:

```text
whenComplete       callback on [the courier thread]         size of the set after 200,000 answers: 10,622
whenCompleteAsync  callback on [the event loop]             size of the set after 200,000 answers: 0
```

In three runs, `whenComplete` left 5,646 to 18,712 in the set, and no run printed an error. For the server, each request that stays in the set takes one of its places with no end. The part on auto-read gives each connection only 16 places.

`ctx.writeAndFlush` is safe from each thread, because Netty gives a write from a different thread to the loop. So the replies look correct, and the bug stays hidden. Only the set is wrong.

The design rule is short: all state of a connection belongs to its loop. Then the handler needs no lock.

Next action: run the box below, and write the size of the set that you expect in each line."""


def set_panel(wrong):
    def draw(s, x, y):
        s.card(x, y, 140, 46, "Event loop", "sky").card(x + 180, y, 140, 46, "Courier thread", "mint")
        s.line(x + 70, y + 50, x + 70, y + 112, "ln", True)
        if wrong:
            s.text(x + 80, y + 85, "adds", "cap", "start")
            s.line(x + 250, y + 50, x + 250, y + 112, "ln", True)
            s.text(x + 240, y + 85, "removes", "cap", "end")
        else:
            s.text(x + 80, y + 85, "adds and removes", "cap", "start")
            s.line(x + 176, y + 34, x + 146, y + 34, "ln", True)
            s.text(x + 160, y + 22, "task", "cap")
        s.card(x, y + 118, 320, 48, "HashSet: inFlight", "acc" if wrong else "lilac", sub="10,622 stay in it" if wrong else "0 stay in it")
    return draw


aria3 = ("Two panels with the event loop, the courier thread and one HashSet. Left, with whenComplete: the loop adds to the set and the courier thread removes from it, "
         "and 10,622 requests stay in the set. Right, with whenCompleteAsync: the courier thread gives a task to the loop, only the loop changes the set, and 0 stay in it.")
A3, B3 = ("whenComplete", set_panel(True)), ("whenCompleteAsync on the loop", set_panel(False))
FIG3 = figure("With whenComplete, two threads change one HashSet, and 10,622 requests stay in it",
              "The threads that change the set of the waiting requests. An arrow shows who does the change.",
              compare(aria3, 174, A3, B3), compare(aria3, 174, A3, B3, wide=False),
              "One run of `CallbackThreadDemo` on the test Mac, with 200,000 requests in each form. In three runs, 5,646 to 18,712 stayed in the set.")

# ------------------------------------------------------------------ part 5: auto-read
RULE_J = same_as(f"{SOL}/QuoteHandler.java", """private void updateReading(ChannelHandlerContext ctx) {
    boolean read = ctx.channel().isWritable() && inFlight.size() < QuoteProtocol.MAX_IN_FLIGHT;
    ctx.channel().config().setAutoRead(read);
}""")
RULE_K = """private fun updateReading(ctx: ChannelHandlerContext) {
    val read = ctx.channel().isWritable && inFlight.size < QuoteProtocol.MAX_IN_FLIGHT
    ctx.channel().config().isAutoRead = read
}"""
S4 = f"""Read from a client only while its replies can leave and fewer than 16 of its requests wait. A client can send thousands of requests and read no reply. Two things then grow in the memory of the server:

- The requests that wait for a price, in the set `inFlight`.
- The replies that the client did not read, in the outbound buffer of the channel. `writeAndFlush` never waits, so this buffer has no limit.

Netty gives you one control for the two: auto-read. With auto-read on, the loop reads the socket each time bytes arrive. With auto-read off, the loop reads nothing from this channel. The buffers of the operating system become full, and TCP makes the client wait. That is backpressure: a slow receiver makes a fast sender wait.

The rule of this server is one line:

{pair(RULE_J, RULE_K)}

`isWritable()` is the signal for the replies. It is `false` after the outbound buffer goes above the high water mark, and `true` again below the low mark. In Netty 4.2.20, the defaults are 64 KiB and 32 KiB. The limit of 16 is the signal for the requests.

The handler calls `updateReading` at three moments: after it adds a request, after it writes a reply, and in `channelWritabilityChanged`. The third one starts the reads again after the client reads. In a copy of `BackpressureDemo` with no call there, the second line never came: the channel stayed stopped.

Where do the requests wait now? They wait in the buffers of TCP and in the client. The client that sends too much pays for its own queue.

This limit is for one connection. It does not help against ten thousand polite clients with one request each. "Hold up under load" adds a limit for the full service.

Next action: do the box below on paper, and write the value of auto-read after each line."""


def tanks(on):
    """Where the requests and the replies wait: three stores, filled to a level."""
    def draw(s, x, y):
        names = ("Client", "TCP", "Server")
        level = (0.12, 0.3, 0.94) if on else (0.8, 0.94, 0.14)
        for i, n in enumerate(names):
            tx, h = x + 6 + i * 112, 110
            s.rect(tx, y, 84, h, "card", rx=4)
            fill = h * level[i]
            s.rect(tx + 3, y + h - fill + 0, 78, fill - 3, "bar " + ("acc" if on and i == 2 else ("peach", "stone", "mint")[i]), rx=2)
            s.text(tx + 42, y + h + 20, n, "lbl")
            if i < 2:
                s.line(tx + 88, y + 55, tx + 106, y + 55, "ln", True)
        s.text(x + 160, y + 160, "the server takes everything" if on else "the server takes a part", "cap")
    return draw


aria4 = ("Two panels with three stores in a row: the client, the buffers of TCP, and the memory of the server. Left, auto-read is always on: the memory of the server is full. "
         "Right, auto-read follows the rule: the client and TCP are full, and the memory of the server is almost empty.")
A4, B4 = ("Auto-read is always on", tanks(True)), ("Auto-read follows the rule", tanks(False))
FIG4 = figure("With the rule, the work waits in the client and in TCP, and not in the memory of the server",
              "The place where the requests of one fast client wait. The fill shows how full each place is.",
              compare(aria4, 168, A4, B4), compare(aria4, 168, A4, B4, wide=False),
              "The fill levels are an example, and not a measure. The part on `FlowControlHandler` gives the measured sizes.")

# ------------------------------------------------------------------ part 6: FlowControlHandler
S5 = """Put a `FlowControlHandler` between the decoders and your handler. Auto-read stops the next read of the socket. It does not stop the lines that the decoder already has.

One read can bring 64 KB, and that is thousands of short lines. `LineBasedFrameDecoder` gives all of them to the next handler, one after the other. Your handler sets auto-read to off at line 16, and the lines continue to come.

`FlowControlHandler` is a queue that obeys auto-read. While auto-read is off, it keeps the lines that arrive. When auto-read is on again, it gives the lines to your handler, one at a time.

`BackpressureDemo` measures the three versions. The client sends 20,000 requests and reads nothing for 500 ms. On the test Mac, one run printed these lines, shortened here:

```text
NONE                        taken: 20,000   peak outbound: 2,512,460 bytes
AUTO_READ                   taken: 13,615   peak outbound:   659,638 bytes
AUTO_READ_AND_FLOW_CONTROL  taken:  4,065   peak outbound:    67,584 bytes
```

Read the last column first. With no rule, 2.5 MB of replies waited in the server for one client. With the rule alone, it was 660 KB, because one read brought thousands of lines. With the handler, the peak stayed 2 KB above the high water mark of 64 KiB. The numbers were almost equal in three runs, and each client got all 20,000 replies at the end.

Why 4,065 and not 16? The replies of this demo are ready at once, so a place is free again at once. The server continues until the replies cannot leave: first the buffers of TCP become full, then the outbound buffer. In the lab, a test holds the prices back, and then the limit of 16 shows. In a copy of the solution with no `FlowControlHandler`, that test printed `expected: 16 but was: 40`.

The peak counts 96 bytes of overhead for each reply, because Netty counts them too.

Next action: run the box below, and compare the last column of the three lines."""

rows5 = [("No rule", 2_512_460, "2,512,460", "stone"), ("The auto-read rule", 659_638, "659,638", "sky"), ("Rule + handler", 67_584, "67,584", "mint")]
aria5 = "Bars: the peak of the outbound buffer was 2,512,460 bytes with no rule, 659,638 bytes with the auto-read rule, and 67,584 bytes with the rule and FlowControlHandler."
FIG5 = figure("Only the rule with FlowControlHandler keeps the queue near the high water mark",
              "The largest size of the outbound buffer for one client that reads nothing for 500 ms, in bytes.",
              bars(rows5, 2_512_460, aria5, accent=2), bars(rows5, 2_512_460, aria5, accent=2, wide=False),
              "One run of `BackpressureDemo` on the test Mac. The high water mark is 65,536 bytes. In two more runs, the middle number was 659,638 and 659,511, and the two others were the same.")

# ------------------------------------------------------------------ part 7: the end of a connection
CLOSE_J = same_as(f"{SOL}/QuoteServer.java", """public void close() {
    stopAccepting();                                    // 1. no new connections
    connections.close().syncUninterruptibly();          // 2. close each open connection
    group.shutdownGracefully(0, 2, TimeUnit.SECONDS)    // 3. then stop the loop threads
            .syncUninterruptibly();
}""")
CLOSE_K = """override fun close() {
    stopAccepting()                                     // 1. no new connections
    connections.close().syncUninterruptibly()           // 2. close each open connection
    group.shutdownGracefully(0, 2, TimeUnit.SECONDS)    // 3. then stop the loop threads
        .syncUninterruptibly()
}"""
S6 = f"""Write code for each way that a connection can end. This server has four:

| The end | What the handler does | Where |
|---|---|---|
| The client sends `QUIT` | Writes `BYE`, and closes in a listener of that write | `channelRead0` |
| A line is too long | Writes `ERR line too long`, and closes in the same way | `exceptionCaught` |
| The client hangs up | Cancels each future in `inFlight` | `channelInactive` |
| The server stops | Closes each connection in order | `QuoteServer.close()` |

The first two rows close in a listener, because a close directly after a flush can drop bytes. The lesson "Netty in practice: codecs, flow control and leaks" measures that loss.

The third row saves work, because nobody is there to read the answer. But the cancel of a `CompletableFuture` only completes the future. It does not stop the thread that does the work. In a small test, a call that was cancelled after 50 ms still ran to its end. "Fan out with coroutines, inside a deadline" makes a cancel that also stops the calls.

The fourth row has an order:

{pair(CLOSE_J, CLOSE_K)}

`connections` is a `ChannelGroup`: a set of open channels that removes a channel when it closes. The server adds each new channel to it.

Is step 2 necessary? `shutdownGracefully` also stops the loops. In a copy of the solution with no step 2, the lab test for `close()` failed in 6 runs of 10 on the test Mac. The loop threads ended, and the client still had an open connection. Its read stopped only at the time limit of the test: `SocketTimeoutException: Read timed out`. No run of this lesson found the cause, so keep step 2.

Next action: start the lab below, and run its tests one time before you change a file."""

aria6 = ("Three stages of a server that stops. First it closes the listening socket, so no new client comes in. Then it closes each open connection, and the handlers cancel their work. "
         "Then it stops the loop threads.")
ST6 = [("Close the door", "no new connections", "stone"), ("Close connections", "handlers cancel work", "acc"), ("Stop the loops", "the threads end", "stone")]
FIG6 = figure("Close the connections before the loops stop, or a client can wait on a connection that nobody serves",
              "The three steps of `QuoteServer.close()`. Each step waits for the one before it.",
              flow(aria6, ST6), flow(aria6, ST6, wide=False),
              "With no second step, the test for `close()` failed in 6 runs of 10 on the test Mac.")

# ------------------------------------------------------------------ the worked example: the test that counts
W1J = """final class FakeSource implements QuoteSource {
    private final List<CompletableFuture<Quote>> pending = new ArrayList<>();   // guarded by this
    private int calls;

    @Override
    public synchronized CompletableFuture<Quote> quote(String destination) {
        calls++;                                   // 1. count each call that arrives at the source
        CompletableFuture<Quote> f = new CompletableFuture<>();
        pending.add(f);                            // 2. hold it: a loop that waits continues to wait
        notifyAll();
        return f;
    }
}"""
W1K = """class FakeSource : QuoteSource {
    private val pending = mutableListOf<CompletableFuture<Quote>>()   // guarded by this
    private var calls = 0

    @Synchronized
    override fun quote(destination: String): CompletableFuture<Quote> {
        calls++                                    // 1. count each call that arrives at the source
        val f = CompletableFuture<Quote>()
        pending += f                               // 2. hold it: a loop that waits continues to wait
        (this as Object).notifyAll()
        return f
    }
}"""
W2J = same_as(f"{lab}/test/{J}/QuoteServerTest.java", """private static int probe(EventLoopGroup group, int tasks) throws InterruptedException {
    CountDownLatch ran = new CountDownLatch(tasks);
    for (int i = 0; i < tasks; i++) group.next().execute(ran::countDown);   // 3. empty tasks
    ran.await(5, TimeUnit.SECONDS);              // a limit for the failure, and not the check
    return tasks - (int) ran.getCount();         // 4. the check is on this count
}""")
W2K = """fun probe(group: EventLoopGroup, tasks: Int): Int {
    val ran = CountDownLatch(tasks)
    repeat(tasks) { group.next().execute(ran::countDown) }   // 3. empty tasks
    ran.await(5, TimeUnit.SECONDS)               // a limit for the failure, and not the check
    return tasks - ran.count.toInt()             // 4. the check is on this count
}"""
W3J = """for (int c = 0; c < 10; c++) {                               // 10 connections with 10 requests each
    Client client = new Client(server.port());
    clients.add(client);
    client.send(requests(c * 10, 10));
}
assertThat(source.awaitCalls(100)).isEqualTo(100);           // 5. the loop asked for all 100
assertThat(probe(server.group(), 50)).isEqualTo(50);         // 6. and it ran other work
source.releaseAll();
for (int c = 0; c < 10; c++) assertThat(clients.get(c).readIds(10)).isEqualTo(ids(c * 10, 10));"""
W3K = """val clients = List(10) { c ->                                // 10 connections with 10 requests each
    Client(server.port()).also { it.send(*requests(c * 10, 10)) }
}
assertThat(source.awaitCalls(100)).isEqualTo(100)            // 5. the loop asked for all 100
assertThat(probe(server.group(), 50)).isEqualTo(50)          // 6. and it ran other work
source.releaseAll()
clients.forEachIndexed { c, client -> assertThat(client.readIds(10)).isEqualTo(ids(c * 10, 10)) }"""

COMPARE_J = same_as(f"{SOL}/QuoteHandler.java", """@Override
protected void channelRead0(ChannelHandlerContext ctx, String line) {
    // QUIT and a bad request: see the lab file
    QuoteProtocol.Request r = QuoteProtocol.parse(line);
    CompletableFuture<Quote> quote = source.quote(r.destination());
    inFlight.add(quote);
    updateReading(ctx);
    quote.whenCompleteAsync((q, e) -> {
        inFlight.remove(quote);
        if (ctx.channel().isActive()) {
            ctx.writeAndFlush(e == null ? QuoteProtocol.ok(r.id(), q) : QuoteProtocol.error(r.id(), e));
        }
        updateReading(ctx);
    }, ctx.executor());
}

@Override
public void channelInactive(ChannelHandlerContext ctx) {
    for (CompletableFuture<Quote> f : List.copyOf(inFlight)) {
        f.cancel(true);
    }
    inFlight.clear();
    ctx.fireChannelInactive();
}""")
COMPARE_K = """override fun channelRead0(ctx: ChannelHandlerContext, line: String) {
    // QUIT and a bad request: see the lab file
    val r = QuoteProtocol.parse(line)
    val quote = source.quote(r.destination)
    inFlight += quote
    updateReading(ctx)
    quote.whenCompleteAsync({ q: Quote?, e: Throwable? ->
        inFlight -= quote
        if (ctx.channel().isActive) {
            ctx.writeAndFlush(if (e == null) QuoteProtocol.ok(r.id, q) else QuoteProtocol.error(r.id, e))
        }
        updateReading(ctx)
    }, ctx.executor())
}

override fun channelInactive(ctx: ChannelHandlerContext) {
    inFlight.toList().forEach { it.cancel(true) }
    inFlight.clear()
    ctx.fireChannelInactive()
}"""

# ------------------------------------------------------------------ the record
L = {
 "id": "cap2-01",
 "format": 2,
 "title": "A Netty server that never blocks its loop",
 "minutes": 65,
 "goal": "By the end, you can build a quote server on Netty 4.2 whose event loop never waits for a price. You can stop a client that does not read, close each connection in order, and prove with a test that the loop is free.",
 "before": [
  {"id": "io-03", "idea": "An event loop is one thread that serves many channels, so a handler that waits stops each channel of its loop."},
  {"id": "io-04", "idea": "`writeAndFlush` never waits. The bytes that a slow client does not read stay in the outbound buffer, in the memory of the server."},
  {"id": "exec-06", "idea": "A `CompletableFuture` is an answer that comes later. `whenCompleteAsync` runs your code at that moment, on the executor that you give."}
 ],
 "warmup": {
  "q": "A server has one event loop. Its handler calls `source.quote(destination).join()`, and the courier needs 100 ms for each price. Ten clients send one request each at the same moment. When are all ten replies back?",
  "options": ["After about 100 ms, because the ten prices come at the same time",
              "After about 1,100 ms, because the loop waits for each price in turn",
              "After about 200 ms, because Netty starts a second loop for the rest",
              "Never, because Netty throws an exception when a handler calls `join()`"],
  "answer": 1,
  "why": "The loop is one thread, and `join()` holds it for the full 100 ms. It reads the next request only after the price is there. On the test Mac, `BlockedLoopDemo` took 1,112 to 1,151 ms in three runs. Netty does not add a loop, and it does not report the wait. With a callback, the same demo took 108 to 112 ms."
 },
 "sections": [
  {"h": "One line in, one line out, and an id on each", "body": S0, "figure": FIG0,
   "try": {"title": "Let the second request answer first", "minutes": 3,
    "steps": ["Open `ProtocolDemo`. It gives bytes to a pipeline with no socket, and it completes the two prices by hand.",
              "Write what comes out after each of the five steps.",
              "Run the command of the box from the `labs` folder, and compare."],
    "code": demo("ProtocolDemo"),
    "expect": "Half a line gives nothing. The second write completes the two requests, and still nothing comes out, because no price is there. Then `8 OK DUBLIN 9.80 fjord` leaves before `7 OK LISBON 12.42 northline`. The line of 100 bytes gives `ERR line too long`, and the last line is `channel open: false`."}},
  {"h": "Five handlers, and the frame decoder is first", "body": S1, "figure": FIG1,
   "refs": [{"title": "LineBasedFrameDecoder (source, Netty 4.2)", "url": "https://github.com/netty/netty/blob/4.2/codec-base/src/main/java/io/netty/handler/codec/LineBasedFrameDecoder.java", "kind": "docs"}],
   "try": {"title": "Make the limit too small", "minutes": 2,
    "steps": ["Count the bytes of `7 LISBON`. The newline does not count.",
              "Add `-Pargs=6` to the command of `ProtocolDemo`. The limit is then 6 bytes.",
              "Run it, and find the first step that gives an error."],
    "expect": "`7 LISBON` has 8 bytes, so the second write fails: `in \"BON\\n8 DUBLIN\\n\" -> out [ERR line too long]`. The server closes the channel at that moment. Each later step gives `(nothing)`, and the last line is `channel open: false`."}},
  {"h": "Give the future back, and do not wait on the loop", "body": S2, "figure": FIG2,
   "try": {"title": "Ten clients, one loop, two handlers", "minutes": 4,
    "steps": ["Read `BlockedLoopDemo`, and write the two times that you expect.",
              "Run the command of the box, and compare the number of quotes that wait at the same time.",
              "Add `-Pargs=2` to the command, and run it again with two event loops."],
    "code": demo("BlockedLoopDemo"),
    "expect": "With one loop, `join` took 1,112 to 1,151 ms on the test Mac, with 1 quote at a time. `async` took 108 to 112 ms, with 10 quotes at the same time. With two loops, `join` took 560 to 581 ms, with 2 quotes at a time. The Kotlin twin gave 1,103 and 112 ms. Your times will be different."}},
  {"h": "The callback runs on the loop, so the state needs no lock", "body": S3, "figure": FIG3,
   "refs": [{"title": "CompletableFuture (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/concurrent/CompletableFuture.html", "kind": "docs"}],
   "try": {"title": "Lose requests in a HashSet", "minutes": 3,
    "steps": ["Read `CallbackThreadDemo`, and find the one argument that is different between the two forms.",
              "Write the size of the set that you expect after the last answer.",
              "Run the command of the box two times."],
    "code": demo("CallbackThreadDemo"),
    "expect": "`whenComplete` runs the callback on the courier thread. On the test Mac, 5,646 to 18,712 requests stayed in the set in three runs, and the Kotlin twin left 18,136. `whenCompleteAsync` with the loop as its executor left 0 in each run. Your first number will be different in each run."}},
  {"h": "Auto-read stops a client that does not read", "body": S4, "figure": FIG4,
   "refs": [{"title": "ChannelConfig.setAutoRead (source, Netty 4.2)", "url": "https://github.com/netty/netty/blob/4.2/transport/src/main/java/io/netty/channel/ChannelConfig.java", "kind": "docs"}],
   "try": {"title": "Follow the rule by hand", "minutes": 3,
    "steps": ["The channel is writable and 15 requests wait. One more request arrives. Write the value of auto-read.",
              "One price arrives, and the reply leaves. Write the value again.",
              "Now 3 requests wait, and the outbound buffer goes above 64 KiB. Write the value.",
              "The client reads, and the buffer goes to 40 KiB, then to 30 KiB. Write the two values."],
    "expect": "Off: 16 requests wait, and the rule needs fewer than 16. On: 15 wait, and the channel is writable. Off: `isWritable()` is `false` above the high water mark. Off at 40 KiB, because the buffer is not below the low mark of 32 KiB. On at 30 KiB."}},
  {"h": "FlowControlHandler holds the lines that one read brought", "body": S5, "figure": FIG5,
   "refs": [{"title": "FlowControlHandler (source, Netty 4.2)", "url": "https://github.com/netty/netty/blob/4.2/handler/src/main/java/io/netty/handler/flow/FlowControlHandler.java", "kind": "docs"}],
   "try": {"title": "Send 20,000 requests and read nothing", "minutes": 4,
    "steps": ["Read the method `update` of `BackpressureDemo`. It is the rule of the lesson.",
              "Run the command of the box, and compare the three lines.",
              "Add `-Pargs=1` to the command. One request at a time can now wait. Run it again."],
    "code": demo("BackpressureDemo"),
    "expect": "On the test Mac, the three peaks were 2,512,460, about 659,600 and 67,584 bytes. With a limit of 1, the third line changed only a little: 3,993 requests and 65,664 bytes. The replies that cannot leave stop the reads, and not the limit. The client got all 20,000 replies in each line. The Kotlin twin gave the same numbers."}},
  {"h": "Four ends of a connection, and one order to stop", "body": S6, "figure": FIG6,
   "refs": [{"title": "ChannelGroup (source, Netty 4.2)", "url": "https://github.com/netty/netty/blob/4.2/transport/src/main/java/io/netty/channel/group/ChannelGroup.java", "kind": "docs"}]}
 ],
 "analogy": "A clerk works at the counter of a post office. Ten customers ask for the price of a parcel, and only a courier knows the price. The clerk does not hold the phone for each customer. The clerk gives each question a number, sends the ten questions out, and calls a number when its price comes in. When a customer does not pick up the answers, the clerk takes no new question from that customer.\n\nThe picture breaks at this point: a manager sees a long line and opens a second counter. Netty does not add a loop, and it does not tell you that a loop waits.",
 "in_your_world": "You meet this rule in each service that runs on event loops. The handlers of Vert.x run on the loops of Netty, and so do the endpoints of Quarkus that return a reactive type. A `join()`, a `get()` or a `block()` there stops each request of that loop. Vert.x writes a warning for a blocked loop only after 2 seconds, so a wait of 100 ms shows nowhere. Search your code for these three calls, and look at the thread that runs each of them. The limit for each connection has the same use in a public API: one client cannot fill your memory.",
 "mistake": "The usual mistake is a test with one client. The draft with `join()` answers one client correctly, and each test with one connection passes. The wait shows only when two clients share a loop. Write the test that holds 100 prices back and counts the calls. With the draft, it printed `expected: 100 but was: 1` on the test Mac. A test with a time limit is the second mistake: a busy build computer can fail a correct server.",
 "compare": {
  "title": "The handler in Java and Kotlin",
  "java": {"title": "QuoteHandler.java (the center)", "src": COMPARE_J},
  "kotlin": {"title": "QuoteHandler.kt (the center)", "src": COMPARE_K},
  "note": "The two versions do the same work. In Kotlin, write the types `Quote?` and `Throwable?` in the lambda. `whenCompleteAsync` is a Java method, so Kotlin does not know that `q` is `null` after a failure. With the types, the compiler makes you check it.\n\nKotlin has one more way to break the rule: `runBlocking { }` in `channelRead0`. It holds the loop in the same way as `join()`. \"Fan out with coroutines, inside a deadline\" uses `scope.future { }`, which returns at once. The Kotlin version compiled in a scratch file. The lab file is Java."
 },
 "worked": {
  "title": "Write the test that proves the loop is free",
  "steps": [
   {"say": "Decide what to count. The fake source holds each price back, so a loop that waits for one price waits for the full test. It counts the calls that arrive. A free loop makes 100 calls, and a loop that waits makes 1.",
    "code": W1J, "lang": "java", "alt_code": W1K, "alt_lang": "kotlin"},
   {"say": "Add a probe. It gives the loop empty tasks and counts the tasks that ran. The wait of 5 seconds is only a limit for a failure. The check is on the count, so a slow computer does not fail a correct loop.",
    "code": W2J, "lang": "java", "alt_code": W2K, "alt_lang": "kotlin"},
   {"say": "Send 100 requests on 10 connections. One connection can hold only 16 requests, so 100 requests on one connection test the limit, and not the loop. Check the two counts. Then release the prices, and check that each id came back on its own connection.",
    "code": W3J, "lang": "java", "alt_code": W3K, "alt_lang": "kotlin"},
   {"say": "Release the prices in a `finally` block too. A draft that waits in `join()` continues only when its price is there, and then the server can close. Which check fails for the draft, and with which number? The first one: `expected: 100 but was: 1`.", "code": "", "lang": ""}
  ]
 },
 "lab": {
  "title": "Build the server, and keep its loop free",
  "minutes": 20,
  "files": [f"{lab}/main/{J}/{f}.java" for f in ("QuotePipeline", "QuoteHandler", "QuoteServer", "QuoteProtocol", "QuoteSource", "Quote")],
  "run": "./gradlew :quotes:test --tests 'workbench.quotes.l01.*'",
  "steps": [
   "Run the tests: all eight fail. Then write `QuotePipeline.handlers`, with the five handlers in the order of its Javadoc. Two tests pass.",
   "In `QuoteHandler`, add the set `inFlight`. Replace `join()` with `whenCompleteAsync(..., ctx.executor())`. Three tests pass.",
   "Write `updateReading`. Call it after you add a future, after each reply, and in `channelWritabilityChanged`. Five tests pass.",
   "Cancel the futures in `channelInactive`, and answer a line that is too long in `exceptionCaught`. Seven tests pass.",
   "Write `QuoteServer.close()` in the order of its Javadoc. Run the tests three times: all eight pass."
  ],
  "hints": [
   "`expected: 100 but was: 1` means that `channelRead0` still waits. Look for `join()` or `get()`.",
   "More than 16 calls in the test of the limit: put `FlowControlHandler` between the decoders and `QuoteHandler`. Call `updateReading` directly after you add the future.",
   "`QUIT` shows how to close after a write: `ctx.writeAndFlush(...).addListener(ChannelFutureListener.CLOSE)`."
  ],
  "done_when": "All eight tests in `QuoteServerTest` pass in three runs, and `QuoteHandler` has no call that waits."
 },
 "drill": {
  "title": "Write the reply with no wait, from memory",
  "minutes": 4,
  "prompt": "Close this page and the lab. You have a `QuoteSource source` and a `Set` with the name `inFlight`. Write `channelRead0`: it asks for the price, keeps the future, and writes the reply on the loop of the channel. Then write the rule of auto-read as one line. Which argument decides the thread of the callback?",
  "answer": {"lang": "java", "src": """@Override
protected void channelRead0(ChannelHandlerContext ctx, String line) {
    Request r = QuoteProtocol.parse(line);
    CompletableFuture<Quote> quote = source.quote(r.destination());   // returns at once
    inFlight.add(quote);
    updateReading(ctx);
    quote.whenCompleteAsync((q, e) -> {
        inFlight.remove(quote);
        if (ctx.channel().isActive()) ctx.writeAndFlush(e == null ? ok(r.id(), q) : error(r.id(), e));
        updateReading(ctx);
    }, ctx.executor());                                               // this argument decides the thread
}

// the rule: setAutoRead(ctx.channel().isWritable() && inFlight.size() < MAX_IN_FLIGHT)""",
   "alt": {"lang": "kotlin", "src": """override fun channelRead0(ctx: ChannelHandlerContext, line: String) {
    val r = QuoteProtocol.parse(line)
    val quote = source.quote(r.destination)                           // returns at once
    inFlight += quote
    updateReading(ctx)
    quote.whenCompleteAsync({ q: Quote?, e: Throwable? ->
        inFlight -= quote
        if (ctx.channel().isActive) ctx.writeAndFlush(if (e == null) ok(r.id, q) else error(r.id, e))
        updateReading(ctx)
    }, ctx.executor())                                                // this argument decides the thread
}

// the rule: isAutoRead = ctx.channel().isWritable && inFlight.size < MAX_IN_FLIGHT"""}}
 },
 "recap": [
  "Each request has an id, so a fast price can overtake a slow one, and the client still finds its reply.",
  "The frame decoder comes first, and its limit of 64 bytes stops a line that has no end.",
  "The event loop never waits: with `join()`, ten clients waited 1,112 ms, and with a callback 112 ms.",
  "The callback runs on `ctx.executor()`, so one thread changes the state of a connection, and it needs no lock.",
  "Auto-read is on only while the replies can leave and fewer than 16 requests wait. `FlowControlHandler` holds the lines of the last read.",
  "A server stops in order: no new connections, then each open connection, then the loop threads."
 ],
 "quiz": [
  {"q": "A server runs 8 event loops with 800 connections. Its handler calls `source.quote(d).join()`. One courier needs 2 seconds for one request. Who waits?",
   "options": ["Only the client that asked for this price", "All 800 clients, because Netty has one queue for all loops",
               "About 100 clients: the connections on the same loop", "Nobody, because Netty moves the channels to a free loop"],
   "answer": 2,
   "why": "Netty gives the channels to the 8 loops in turn, and a channel stays on its loop. So each loop has about 100 channels. The loop in `join()` cannot read or write for any of them for 2 seconds. The 7 other loops continue.",
   "from": "io-03"},
  {"q": "A handler writes each reply with `ctx.writeAndFlush` and never looks at `isWritable()`. A client sends thousands of requests and reads slowly. Where do the replies wait?",
   "options": ["In the receive buffer of the client, which grows", "Nowhere, because `writeAndFlush` waits for the client",
               "In the send buffer of the kernel, with no limit", "In the outbound buffer, in the memory of the server"],
   "answer": 3,
   "why": "`writeAndFlush` never waits. The buffers of the kernel are small, and they become full first. Then Netty keeps the bytes in the outbound buffer of the channel. On the test Mac, one client made it 2,512,460 bytes long. Only fewer reads from this client stop the growth.",
   "from": "io-04"},
  {"q": "A colleague replaces `whenCompleteAsync(callback, ctx.executor())` with `whenComplete(callback)`. All replies still arrive. What is now wrong?",
   "options": ["The thread of the courier changes the `HashSet` at the same time as the loop", "`writeAndFlush` throws an exception, because it is not on the loop",
               "Nothing: the two methods do the same work", "The callback can run two times for one price"],
   "answer": 0,
   "why": "`whenComplete` runs the callback on the thread that completes the future. Two threads then change one plain `HashSet`. On the test Mac, 5,646 to 18,712 of 200,000 requests stayed in the set. `writeAndFlush` is safe from each thread, so the replies hide the bug."},
  {"q": "In Reactive Streams, a subscriber calls `request(n)` to say how many items it can take. Which part of this server does that job for one client?",
   "options": ["The limit of 64 bytes for a line", "Auto-read, with the rule of the handler",
               "The buffers of TCP, with no code in the server", "The high water mark of 64 KiB"],
   "answer": 1,
   "why": "With auto-read, the server says if it can take more. TCP then makes the client wait. TCP alone does not help while the server continues to read, because the bytes go into the memory of the server. The water mark is only a signal: your handler must act on it.",
   "from": "rx-01"},
  {"q": "A client hangs up. `channelInactive` calls `cancel(true)` on a `CompletableFuture` from `supplyAsync`, and its task waits for a courier. What occurs in the task?",
   "options": ["It gets an interrupt and stops", "Its pool thread ends", "It runs to its end, and nobody uses the result", "The cancel fails, because the task already started"],
   "answer": 2,
   "why": "`cancel` completes the future with a `CancellationException`. It does not stop the thread that does the work. In a run on the test Mac, `cancel(true)` returned `true`, and the task still printed its last line. To stop the work, the source must react to the cancel.",
   "from": "exec-07"}
 ],
 "flashcards": [
  {"front": "What does `join()` in a Netty handler cost?", "back": "Each channel of that event loop waits until the future is complete, and not only the channel that asked."},
  {"front": "Why `whenCompleteAsync(callback, ctx.executor())`?", "back": "The callback runs on the loop of the channel. One thread changes the state of the handler, so it needs no lock."},
  {"front": "When does the quote server read from a connection?", "back": "While the channel is writable and fewer than 16 of its requests wait for a price."},
  {"front": "What does `FlowControlHandler` add to auto-read?", "back": "Auto-read stops the next read of the socket. The handler holds the lines that the decoder already has."},
  {"front": "Why does the test of the loop count, and not measure a time?", "back": "A busy computer can fail a time limit with a correct server. A loop that waits makes 1 call of 100 on each computer."},
  {"front": "Why does each request have an id?", "back": "A reply leaves when its price arrives, so replies can change their order. The client finds its request with the id."},
  {"front": "In which order does the server stop?", "back": "Close the listening socket, close each open connection, then stop the loop threads."}
 ],
 "terms": [
  {"term": "Quote service", "plain": "A program that gives a price before anyone buys. Here, it is the price of a parcel."},
  {"term": "Event loop", "plain": "One thread that reads, decodes and writes for many channels, and runs the tasks of its queue."},
  {"term": "Request id", "plain": "A number that the client puts on a request and the server repeats on the reply."},
  {"term": "In flight", "plain": "A request that the server read and did not answer yet."},
  {"term": "Auto-read", "plain": "The setting of a channel that says if the loop reads its socket."},
  {"term": "Backpressure", "plain": "A slow receiver makes a fast sender wait."},
  {"term": "Water marks", "plain": "Two sizes of the outbound buffer. Above the high mark, the channel is not writable. Below the low mark, it is writable again."},
  {"term": "ChannelGroup", "plain": "A set of open channels. A channel leaves the set when it closes."}
 ],
 "explain_back": {
  "prompt": "A colleague reviews your handler: \"Why so much code? A courier answers in 5 ms, so use `join()`. And Netty buffers the replies for us.\" Say what `join()` costs, why the callback runs on `ctx.executor()`, and why the server needs the rule for auto-read.",
  "answer": "An event loop is one thread for many connections. So `join()` costs 5 ms for each client of the loop, for each request, and not for one client. A courier that needs 2 seconds stops them all for 2 seconds. The callback runs on `ctx.executor()`, so only the loop changes the set of waiting requests, and the set needs no lock. Netty buffers the replies with no limit. A client that sends and does not read fills our memory: 2.5 MB for one client on the test Mac. With the rule and `FlowControlHandler`, it was 67,584 bytes."
 },
 "deeper": {
  "minutes": 5,
  "body": "Two more things belong in a server for production.\n\n**An idle limit.** A client that connects and sends nothing holds a channel with no end. Put an `IdleStateHandler` in the pipeline, and close the channel when its event arrives in `userEventTriggered`. In a scratch program on the test Mac, an idle limit of 1 second closed a silent client after 1,012 ms.\n\n**A number for each loop.** Each loop is a `SingleThreadEventExecutor`, and its method `pendingTasks()` gives the length of its task queue. In a scratch program, a loop that waited had 100 pending tasks, and 0 after it was free. Report this number in your metrics. A queue that only grows is a loop with too much work.\n\nThe callback has a cost: each reply goes through the task queue of the loop, also when the price is already there. That is the price for a handler with no lock."
 },
 "sources": [
  {"title": "Netty 4.2 Migration Guide (Netty wiki)", "url": "https://github.com/netty/netty/wiki/Netty-4.2-Migration-Guide"},
  {"title": "FlowControlHandler (source and Javadoc, Netty 4.2)", "url": "https://github.com/netty/netty/blob/4.2/handler/src/main/java/io/netty/handler/flow/FlowControlHandler.java"},
  {"title": "WriteBufferWaterMark (source, Netty 4.2)", "url": "https://github.com/netty/netty/blob/4.2/transport/src/main/java/io/netty/channel/WriteBufferWaterMark.java"},
  {"title": "CompletableFuture (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/concurrent/CompletableFuture.html"}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/cap201_stage.py)
from cap201_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/cap2-01.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
