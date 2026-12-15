"""Lesson io-03, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/io-03.py

Each number in this lesson comes from a run on the test Mac (Apple M2 Max, 12 cores, macOS 27.0.1,
OpenJDK 25.0.5, Netty 4.2.20.Final). The runs are listed in brief/retrofit/io-03.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, compare, figure

lab = "labs/nio/src"
P = "java/workbench/nio/l03"
K = "kotlin/workbench/nio/l03"
read = lambda p: (ROOT / p).read_text()
demo = lambda name: f"./gradlew :nio:demo -Pmain=workbench.nio.l03.{name}"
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
def has(name, ext, *lines):
    """Stop when a line that the text shows is not in the demo file."""
    src = read(f"{lab}/demo/{P if ext == 'java' else K}/{name}.{ext}")
    for line in lines:
        assert line in src, (name, line)

BOOT_J = """EventLoopGroup boss = new MultiThreadIoEventLoopGroup(1, NioIoHandler.newFactory());     // accepts
EventLoopGroup workers = new MultiThreadIoEventLoopGroup(2, NioIoHandler.newFactory());  // serves
Channel server = new ServerBootstrap()
        .group(boss, workers)
        .channel(NioServerSocketChannel.class)
        .childHandler(new ChannelInitializer<SocketChannel>() {
            @Override
            protected void initChannel(SocketChannel ch) {
                ch.pipeline().addLast(new LineBasedFrameDecoder(64), new StringDecoder(UTF_8),
                        new StringEncoder(UTF_8), new QuoteHandler());
            }
        })
        .bind(8080).sync().channel();"""
BOOT_K = """val boss = MultiThreadIoEventLoopGroup(1, NioIoHandler.newFactory())      // accepts
val workers = MultiThreadIoEventLoopGroup(2, NioIoHandler.newFactory())   // serves
val server = ServerBootstrap()
    .group(boss, workers)
    .channel(NioServerSocketChannel::class.java)
    .childHandler(object : ChannelInitializer<SocketChannel>() {
        override fun initChannel(ch: SocketChannel) {
            ch.pipeline().addLast(LineBasedFrameDecoder(64), StringDecoder(UTF_8),
                StringEncoder(UTF_8), QuoteHandler())
        }
    })
    .bind(8080).sync().channel()"""

# ------------------------------------------------------------------ part 1
has("EventLoopDemo", "java", "EventLoopGroup boss = new MultiThreadIoEventLoopGroup(1, NioIoHandler.newFactory());",
    ".group(boss, workers)", ".channel(NioServerSocketChannel.class)")
has("EventLoopDemo", "kt", "val boss = MultiThreadIoEventLoopGroup(1, NioIoHandler.newFactory())", ".group(boss, workers)")
S0 = f"""Give each connection to one event loop, and expect only that one thread in its handlers. Netty is a Java library for network servers and clients. It keeps the select loop of `java.nio` and gives each piece a name:

- An event loop (`EventLoop`) is one thread with a selector and a queue of tasks.
- An event loop group (`EventLoopGroup`) is a set of event loops.
- A channel (`Channel`) is the object for one connection.
- A handler is a small object that reacts to the events of one channel.
- A `ByteBuf` is the buffer of Netty. It has an index for reads and an index for writes, so it needs no `flip()`.

In Netty 4.2, you make a group from an IO handler factory. The IO handler is the part of a loop that talks to the operating system.

{pair(BOOT_J, BOOT_K)}

The group `boss` only accepts connections, and the group `workers` serves them. `ServerBootstrap` connects the groups, the channel class and a `ChannelInitializer`. The initializer adds the handlers of each new connection. A small server can pass one group to `.group(group)`. Then the same loops accept and serve, as in the lab.

`EventLoopDemo` connects four clients, one after the other, to two worker loops. On the test Mac, it printed these lines (the lines with `bytes from` are left out):

```text
default loop count: 24 (availableProcessors=12)
client port 56174 registered on multiThreadIoEventLoopGroup-4-1, inEventLoop=true
client port 56175 registered on multiThreadIoEventLoopGroup-4-2, inEventLoop=true
client port 56176 registered on multiThreadIoEventLoopGroup-4-1, inEventLoop=true
client port 56177 registered on multiThreadIoEventLoopGroup-4-2, inEventLoop=true
```

A group with no thread count gets two loops for each core: 24 on the 12 cores of the test Mac. The group gave the clients to its two loops in turn, and each client stayed on its loop. So the handlers of one channel never run at the same time, and they seldom need a lock.

Next action: run the box below, and write the thread name of the third client before you look."""

def lanes(wide):
    label = ("Two event loops and four clients. Loop 4-1 owns client 1 and client 3. Loop 4-2 owns client 2 and client 4. "
             "The third client went to the first loop again.")
    if wide:
        s = Svg(700, 124, label)
        for r, (loop, a, b) in enumerate([("loop 4-1", "client 1", "client 3"), ("loop 4-2", "client 2", "client 4")]):
            y = 8 + r * 60
            s.card(85, y, 160, 46, loop, "sky", sub="one thread")
            s.line(247, y + 23, 293, y + 23, "ln", head=True)
            s.card(295, y, 150, 46, a, "stone", sub="port 5617" + a[-1:].translate(str.maketrans("12", "45")))
            s.card(465, y, 150, 46, b, "acc" if b == "client 3" else "stone", sub="port 5617" + ("6" if b == "client 3" else "7"))
        return s.svg()
    s = Svg(340, 196, label)
    for r, (loop, a, b) in enumerate([("loop 4-1", "client 1", "client 3"), ("loop 4-2", "client 2", "client 4")]):
        y = 6 + r * 98
        s.card(90, y, 160, 38, loop, "sky")
        s.line(170, y + 40, 170, y + 50, "ln", head=True)
        s.card(20, y + 52, 145, 38, a, "stone")
        s.card(175, y + 52, 145, 38, b, "acc" if b == "client 3" else "stone")
    return s.svg()

FIG0 = figure("Two loops took four clients in turn, and each client stayed on its loop",
              "The channels of `EventLoopDemo`, by the event loop that owns them. The clients connected in the sequence 1, 2, 3, 4.",
              lanes(True), lanes(False),
              "From the output of `EventLoopDemo` on the test Mac, the same in three runs. The third client went to the first loop again.")

# ------------------------------------------------------------------ part 2 (the video is on this part)
S1 = """Add the handlers in the order that a read passes them, and expect a write to pass them in the opposite order. Each channel has a `ChannelPipeline`: a list of handlers between a head, next to the socket, and a tail.

Two kinds of traffic move through the list:

- Inbound events start at the head and go toward the tail. Examples are `channelActive`, `channelRead` and `exceptionCaught`.
- Outbound operations (`write`, `flush`, `close`) start where you call them and go toward the head.

Each handler gets a `ChannelHandlerContext`, in short `ctx`. It is the place of the handler in the list. With `ctx`, a handler passes an event to the next handler or starts a write.

The price desk of this lesson answers each line of text with one line. Its pipeline has four handlers:

1. `LineBasedFrameDecoder` cuts the bytes into one `ByteBuf` for each line.
2. `StringDecoder` changes that `ByteBuf` to a `String`.
3. `StringEncoder` changes an outbound `String` to bytes.
4. The business handler makes the answer.

`PipelineDemo` puts two taps in this pipeline. A tap is a handler that prints each message that passes. The demo sends two lines in three pieces, and its business handler answers in upper case. On the test Mac, it printed:

```text
order of addLast: framer, tap, decoder, tap, encoder, business
writeInbound("hel")
writeInbound("lo\\nwor")
   in,  after framing : ByteBuf "hello"
   in,  business sees : String "hello"
   out, the tap sees  : ByteBuf "HELLO\\n"
writeInbound("ld\\n")
   in,  after framing : ByteBuf "world"
   in,  business sees : String "world"
   out, the tap sees  : ByteBuf "WORLD\\n"
```

The first piece gave no output: the frame decoder kept `hel` and waited for the end of the line. The business handler got only complete lines, as `String` objects. Its answer went back toward the head and passed the encoder first, so the tap near the head saw bytes.

The post office picture breaks here. A real sorting line has one worker at each station. In Netty, one thread takes a message through all the handlers before it takes the next message.

Next action: run the box below with the argument `moved`, and write what the tap prints before you look."""

def pipe(wide):
    label = ("A pipeline of five boxes from the head to the business handler: head at the socket, frame decoder, string decoder, "
             "string encoder, business handler. An arrow for inbound reads goes from the head to the business handler. "
             "An arrow for outbound writes goes from the business handler back to the head, through the encoder.")
    boxes = [("head", "socket", "stone"), ("framing", "in: one line", "sky"), ("decoder", "in: a String", "sky"),
             ("encoder", "out: bytes", "acc"), ("business", "the answer", "sky")]
    if wide:
        s = Svg(700, 150, label)
        w, gap = 131.6, 10
        s.text(350, 16, "inbound: a read goes from the head to the tail", "cap sm mute")
        s.line(40, 28, 660, 28, "ln", head=True)
        for i, (t, sub, hue) in enumerate(boxes):
            s.card(1 + i * (w + gap), 44, w, 50, t, hue, sub=sub)
        s.line(660, 112, 40, 112, "ln", head=True)
        s.text(350, 136, "outbound: a write goes back to the head", "cap sm mute")
        return s.svg()
    s = Svg(340, 5 * 50 + 4 * 10 + 30, label)
    s.text(42, 14, "in", "cap sm mute")
    s.text(298, 14, "out", "cap sm mute")
    for i, (t, sub, hue) in enumerate(boxes):
        s.card(85, 24 + i * 60, 170, 50, t, hue, sub=sub)
    s.line(42, 26, 42, 310, "ln", head=True)
    s.line(298, 310, 298, 26, "ln", head=True)
    return s.svg()

FIG1 = figure("A read goes from the head to the tail, and a write goes back through the encoder",
              "The pipeline of the price desk, in the order of `addLast`. The upper arrow is a line that arrives. The lower arrow is the answer.",
              pipe(True), pipe(False),
              "In `PipelineDemo` on the test Mac, the business handler saw `String \"hello\"`, and a tap between the head and the encoder saw `ByteBuf \"HELLO\\n\"`.")

# ------------------------------------------------------------------ part 3
has("WriteStartDemo", "java", "ctx.channel().writeAndFlush(reply) : ctx.writeAndFlush(reply)")
has("WriteStartDemo", "kt", "ctx.channel().writeAndFlush(reply) else ctx.writeAndFlush(reply)")
S2 = """Use `ctx.writeAndFlush` in a handler, and know which handlers that write skips. A write from `ctx` starts at the current handler and goes toward the head. A write from `ctx.channel()` starts at the tail and passes each outbound handler.

`WriteStartDemo` shows the difference. Its pipeline has a tap near the head, the encoder, the business handler, and a logger after the business handler. On the test Mac, it printed:

```text
ctx.writeAndFlush            passed: [tap near the head (ByteBuf)]
ctx.channel().writeAndFlush  passed: [logger after the handler (String), tap near the head (ByteBuf)]
```

The write from `ctx` never arrived at the logger, because the logger is on the tail side of the business handler. So put a handler that must see each write nearer the head than the handlers that write.

The same rule can make a write fail. The second half of the demo adds `StringEncoder` after the business handler, on a real socket:

```text
StringEncoder added after the business handler, on a socket:
   ctx.writeAndFlush            failed, UnsupportedOperationException: unsupported message type: String (expected: ByteBuf, FileRegion)
   ctx.channel().writeAndFlush  sent, the client read "HELLO"
```

The write from `ctx` did not pass the encoder, so a `String` arrived at the head. The head of a socket channel accepts only bytes. The client got nothing.

Where does the error show? The demo found it in the future that `writeAndFlush` returns, because it added a listener there. The handler itself continued with no exception.

Why not use `ctx.channel()` each time? A write from `ctx` does not go through the handlers on the tail side, so it does less work. Use `ctx.channel()` when a handler nearer the tail must see the write.

Next action: run the box below, and name the handlers that each write passes before you look."""

def paths(wide):
    label = ("Two writes from the business handler, across four handlers: tap near the head, encoder, business handler, logger. "
             "The write from ctx passes the encoder and the tap, and it skips the logger. "
             "The write from ctx.channel passes the logger, the encoder and the tap.")
    heads = ("tap", "encoder", "business", "logger")
    rows = [("ctx.writeAndFlush", ("passes", "passes", "starts", "skipped")),
            ("ctx.channel().writeAndFlush", ("passes", "passes", "inbound", "passes"))]
    hue = {"passes": "mint", "starts": "sky", "skipped": "acc", "inbound": "stone"}
    if wide:
        s = Svg(700, 124, label)
        x0, w, gap = 250, 104, 8
        for i, h in enumerate(heads):
            s.text(x0 + i * (w + gap) + w / 2, 16, h, "cap sm mute")
        for r, (name, cells) in enumerate(rows):
            y = 28 + r * 52
            s.text(10, y + 25, name, "lbl", "start")
            for i, c in enumerate(cells):
                s.card(x0 + i * (w + gap), y, w, 40, c, hue[c])
        return s.svg()
    s = Svg(340, 196, label)
    x0, w, gap = 5, 78, 6
    for r, (name, cells) in enumerate(rows):
        y = 6 + r * 94
        s.text(10, y + 12, name, "lbl", "start")
        for i, h in enumerate(heads):
            s.text(x0 + i * (w + gap) + w / 2, y + 32, h, "cap sm mute")
        for i, c in enumerate(cells):
            s.card(x0 + i * (w + gap), y + 40, w, 38, c, hue[c])
    return s.svg()

FIG2 = figure("A write from ctx skipped the logger, and a write from the channel passed it",
              "The handlers that each write passed in `WriteStartDemo`. The columns are in the order of `addLast`, with the head on the left.",
              paths(True), paths(False),
              "From the first two lines of `WriteStartDemo` on the test Mac. The logger is on the tail side of the business handler. The business handler is an inbound handler, so no write passes through it.")

# ------------------------------------------------------------------ part 4
has("FrameLimitDemo", "java", "int held() { return actualReadableBytes(); }")
has("FrameLimitDemo", "kt", "fun held(): Int = actualReadableBytes()")
S3 = """Test a pipeline on an `EmbeddedChannel`, and give each frame decoder a limit. An `EmbeddedChannel` is a channel with no socket and no thread of its own. It has three methods for a test:

- `writeInbound` puts a message in at the head.
- `readOutbound` returns a message that arrived at the head on its way out.
- `finish()` tells if a message is left.

`PipelineDemo` runs on such a channel, and so do two of the lab tests. `FrameLimitDemo` tests the line pipeline of the price desk in the same way. On the test Mac, it printed:

```text
2 lines in 1 write             -> 2 replies
a line of 100 bytes, limit 64  -> TooLongFrameException: frame length (100) exceeds the allowed maximum (64)
replies after the long line    -> 0, finish() = false
1,000,000 bytes, no newline, limit        64 -> the decoder holds 0 bytes, 0 exceptions
   then a newline -> TooLongFrameException: frame length (1000000) exceeds the allowed maximum (64)
1,000,000 bytes, no newline, limit 2,000,000 -> the decoder holds 1,000,000 bytes, 0 exceptions
   then a newline -> 1 reply
```

Read three results:

- Two lines in one write gave two replies. The decoder makes one frame for each line, not one for each read.
- A line of 100 bytes failed, because `LineBasedFrameDecoder(64)` accepts 64 bytes at the most.
- A client sent 1,000,000 bytes with no newline. With the limit of 64, the decoder held 0 bytes. With the limit of 2,000,000, it held all the bytes.

The last result is the reason for the limit. A frame decoder keeps the bytes of a frame that is not complete. With no useful limit, one client that never sends a newline fills the memory of the server. With the limit, the decoder discards the bytes, and it reports the error when the line ends.

Next action: run the box below, and write the number of replies for two lines in one write before you look."""

def held(wide):
    label = ("The same client sends 1,000,000 bytes and no newline to two line decoders. With a limit of 64 bytes, the decoder discards the bytes, and the memory of the server "
             "holds 0 of them. With a limit of 2,000,000 bytes, the decoder keeps them, and the memory of the server holds 1,000,000 bytes.")
    def draw(limit, sub, keep):
        def d(s, x, y):
            s.card(x, y, 320, 44, "The client", "peach", sub="1,000,000 bytes, no newline")
            s.line(x + 90, y + 47, x + 90, y + 66, "ln", True)
            s.card(x, y + 72, 180, 48, limit, "sky", sub=sub)
            s.text(x, y + 168, "Held in the memory of the server", "cap sm mute", "start")
            if keep:
                s.line(x + 90, y + 123, x + 90, y + 148, "ln", True)
                s.rect(x, y + 176, 320, 34, "bar acc", rx=3).text(x + 160, y + 198, "1,000,000 bytes", "lbl num on-acc")
            else:
                s.line(x + 184, y + 96, x + 212, y + 96, "ln", True)
                s.card(x + 218, y + 76, 102, 40, "discarded", "stone")
                s.rect(x, y + 176, 320, 34, "card ghost", rx=3).text(x + 160, y + 198, "0 bytes", "lbl num")
        return d
    return compare(label, 214, ("With a small limit", draw("Limit 64", "the decoder discards", False)), ("With no useful limit", draw("Limit 2,000,000", "the decoder keeps", True)), wide)

FIG3 = figure("With a limit, the decoder discards a line that has no end",
              "The same client and two `LineBasedFrameDecoder` limits. The bar at the bottom is the bytes that the decoder holds.",
              held(True), held(False),
              "`FrameLimitDemo` on the test Mac, the same in two runs and in the Kotlin run. With the limit of 64, the error came when the newline arrived.")

# ------------------------------------------------------------------ part 5
has("BlockingLoopDemo", "java", 'if (line.equals("SLOW")) Thread.sleep(1_000);', "blockingPool.execute(() -> {", 'ctx.writeAndFlush(reply + "\\n");')
S4 = """Never wait in a handler. A handler runs on the thread of its event loop, and that thread serves each channel of the loop. A sleep, a lock or a blocking database call in one handler stops them all.

`BlockingLoopDemo` breaks this rule on purpose. It has one event loop and two clients. Client A sends `SLOW`, and the handler sleeps 1 s for it, in the place of a slow call. Client B sends `FAST` 50 ms later, and `FAST` needs no work. On the test Mac, one run printed:

```text
[blocking in the handler]
   event-loop lag probe: 984 ms
   FAST reply after 985 ms: FAST on multiThreadIoEventLoopGroup-2-1
   SLOW reply: SLOW on multiThreadIoEventLoopGroup-2-1
[dispatch to the back office]
   event-loop lag probe: 0 ms
   FAST reply after 1 ms: FAST on back-office
   SLOW reply: SLOW on back-office
```

In the first half, `FAST` waited 985 ms for a reply that needs no work. The loop thread was in the sleep for client A. In the second half, a pool with the name `back-office` did the sleep, and `FAST` got its reply after 1 ms. In four runs, the first time was 975 to 986 ms, and the second time was 1 to 2 ms.

Keep the lag probe as a tool. Give the loop an empty task, and measure the time until the task runs. On a free loop, the time is near 0 ms. Here it was 984 ms.

How many clients does one blocked handler stop? All the channels of its loop. A server with 24 loops and 2,400 connections has about 100 channels on each loop. This number is a calculation, not a run.

Next action: run the box below, and write the two reply times of `FAST` that you expect."""

def blocked(wide):
    label = ("Client A, the event loop and client B. Client A sends SLOW, and the event loop sleeps for 1 second in the handler. Client B sends FAST 50 milliseconds after SLOW, and "
             "the loop does not read it, because it sleeps. After the sleep, the loop sends the reply to client A. Then client B gets its reply, after 985 milliseconds.")
    W, w = (700, 209) if wide else (340, 106)
    s, X = Svg(W, 226, label), [W / 6, W / 2, W * 5 / 6]
    for x, (a, b) in zip(X, ((46, 218),) * 3):
        s.line(x, a, x, b, "axis")
    for x, name, hue in zip(X, ("Client A", "Event loop", "Client B"), ("stone", "sky", "peach")):
        s.card(x - w / 2, 8, w, 38, name, hue, "lbl" if wide else "lbl sm")
    half = 80 if wide else 47            # half of the width of the sleep: it is open while FAST arrives
    s.text((X[0] + X[1]) / 2 - (0 if wide else 22), 68, "SLOW", "cap").line(X[0] + 3, 75, X[1] - half - 5, 75, "ln", True)
    s.rect(X[1] - half, 62, 2 * half, 88, "card acc")
    s.text(X[1], 94, "sleeps 1 s", "lbl on-acc").text(X[1], 111, "in the handler" if wide else "in handler", "cap sm on-acc")
    s.text((X[1] + X[2]) / 2 + (30 if wide else 24), 120, "FAST, 50 ms later" if wide else "FAST", "cap").line(X[2] - 3, 127, X[1] + half + 5, 127, "ln", True)
    s.text((X[0] + X[1]) / 2, 172, "the reply to SLOW" if wide else "reply", "cap").line(X[1] - 3, 179, X[0] + 4, 179, "ln-r", True)
    s.text((X[1] + X[2]) / 2, 200, "the reply, after 985 ms" if wide else "985 ms", "cap").line(X[1] + 3, 207, X[2] - 4, 207, "ln-r", True)
    return s.svg()

FIG4 = figure("One sleep in a handler makes the other client of the loop wait",
              "Two clients of one event loop in `BlockingLoopDemo`, from the top to the bottom. `FAST` needs no work, and it arrives while the loop sleeps.",
              blocked(True), blocked(False),
              "One run on the test Mac. In four runs, the reply to `FAST` came after 975 to 986 ms. With the sleep in a pool, it came after 1 to 2 ms.")

# ------------------------------------------------------------------ part 6
has("HopBackDemo", "java", "ctx.executor().execute(() -> {", "served++;")
has("HopBackDemo", "kt", "ctx.executor().execute {", "served++")
S5 = f"""Give the slow call to a pool of your own, and write the reply from the pool thread. Netty 4.1 had a shortcut: `pipeline.addLast(executorGroup, name, handler)` ran one handler on other threads. Netty 4.2 deprecated it. The commit message says that it is much better to dispatch the work manually.

{pair('''@Override
protected void channelRead0(ChannelHandlerContext ctx, String line) {
    blockingPool.execute(() -> {             // 1. leave the event loop
        String reply = work(line);           // 2. wait here: a database, a slow service
        ctx.writeAndFlush(reply + "\\n");     // 3. safe on a pool thread
    });
}''', '''override fun channelRead0(ctx: ChannelHandlerContext, line: String) {
    blockingPool.execute {                   // 1. leave the event loop
        val reply = work(line)               // 2. wait here: a database, a slow service
        ctx.writeAndFlush("$reply\\n")        // 3. safe on a pool thread
    }
}''')}

Why is step 3 safe on a pool thread? Each write asks `inEventLoop()`. On a different thread, Netty puts the write in the task queue of the loop of that channel. So the handlers still run on one thread.

The state of the handler needs more care. `HopBackDemo` counts the requests of one connection in a field, `served`, with no lock. A pool of 4 threads does the work. In the version `pool`, the pool thread changes the field. In the version `hop-back`, the pool thread gives the change to the loop with `ctx.executor().execute(...)`. On the test Mac, one run printed:

```text
pool    : served = 99,350 after 100,000 requests (650 lost), 12,840 replies came after a later reply
hop-back: served = 100,000 after 100,000 requests (0 lost), 624 replies came after a later reply
```

Four pool threads changed one field, and 650 counts were lost. In four runs, the version `pool` lost 650 to 1,848 counts, and the version `hop-back` lost 0. So do the wait in the pool, and change the state on the loop.

The two versions lost the order of the replies. Four threads finish in any sequence, so 624 to 12,840 replies came after a later reply. If the order is important, give each request a number. A second solution is one request in work for each connection.

Next action: run the box below, and write the lost counts that you expect for each version."""

def hop(wide):
    label = ("Flow in three steps. Step 1, on the event loop: channelRead0 gives the request to the pool. Step 2, on a pool thread: "
             "the slow lookup. Step 3, on the event loop again: the handler changes its state and writes the reply.")
    boxes = [("event loop", "channelRead0", "sky"), ("pool thread", "the slow lookup", "stone"), ("event loop", "state, then write", "acc")]
    if wide:
        s = Svg(700, 66, label)
        w, gap = 199.3, 50
        for i, (t, sub, hue) in enumerate(boxes):
            x = 1 + i * (w + gap)          # 1 unit for the outline
            s.card(x, 10, w, 46, t, hue, sub=sub)
            if i < 2:
                s.line(x + w + 2, 33, x + w + gap - 3, 33, "ln", head=True)
        return s.svg()
    s = Svg(340, 3 * 46 + 2 * 26 + 12, label)
    for i, (t, sub, hue) in enumerate(boxes):
        y = 6 + i * 72
        s.card(70, y, 200, 46, t, hue, sub=sub)
        if i < 2:
            s.line(170, y + 48, 170, y + 68, "ln", head=True)
    return s.svg()

FIG5 = figure("The wait runs on a pool thread, and the state changes on the event loop",
              "The path of one request in the version `hop-back` of `HopBackDemo`. The first arrow is `pool.execute`, and the second is `ctx.executor().execute`.",
              hop(True), hop(False),
              "On the test Mac, this version counted 100,000 of 100,000 requests in four runs. The version that changed the field on the pool threads lost 650 to 1,848 counts.")

# ------------------------------------------------------------------ part 7
S6 = """Check old Netty code for the names that Netty 4.2 changed. `Netty42Demo` asks the library itself. On the test Mac, it printed these lines (four `WARNING` lines of the JVM about a native library are left out):

```text
Netty 4.2.20.Final
default allocator: AdaptiveByteBufAllocator, buffer(16) -> AdaptiveByteBuf, isDirect=true
NioEventLoopGroup is deprecated: true
addLast(EventExecutorGroup, String, ChannelHandler) is deprecated: true
NIO handler + NIO channel class       -> bound, loop thread multiThreadIoEventLoopGroup-2-1 (virtual=false)
kqueue handler + kqueue channel class -> bound, loop thread multiThreadIoEventLoopGroup-3-1 (virtual=false)
kqueue handler + NIO channel class    -> IllegalStateException: incompatible event loop type: io.netty.channel.SingleThreadIoEventLoop
```

Read the output as four facts:

- `NioEventLoopGroup` is deprecated. Use `MultiThreadIoEventLoopGroup` with a factory such as `NioIoHandler.newFactory()`.
- The channel class must agree with the factory. A kqueue factory with the NIO channel class failed at the bind.
- The default allocator is the adaptive allocator. The property `-Dio.netty.allocator.type=pooled` selects the old one.
- A loop is a platform thread (`virtual=false`), so a blocking call still holds it.

The migration guide of Netty 4.2 lists more changes. Three of them give errors that are hard to read:

- A TLS client now checks that the certificate agrees with the host name.
- The module `netty-codec` is split into smaller modules.
- Netty 4.1 and Netty 4.2 cannot be on one classpath.

The last change has an effect on this course. Vert.x 5.2.3 uses Netty 4.2.20.Final, so a library that brings Netty 4.1 files is a conflict.

The io_uring transport moved from the incubator to the package `io.netty.channel.uring`, and its class names start with `IoUring`. It is for Linux, and this lesson has no run of it.

The rules for threads did not change. A channel has one loop, its handlers run on that loop, and a handler must not wait.

Next action: run the box below, and find the line that fails."""

def names(wide):
    label = ("Three names in Netty 4.1 and in Netty 4.2. The event loop group: NioEventLoopGroup in 4.1, MultiThreadIoEventLoopGroup "
             "with an IO handler factory in 4.2. The default allocator: pooled in 4.1, adaptive in 4.2. A slow handler: addLast with "
             "an executor group in 4.1, your own pool in 4.2.")
    rows = [("the group", "NioEventLoopGroup", "MultiThreadIoEventLoopGroup", "acc"),
            ("the allocator", "pooled", "adaptive", "mint"),
            ("a slow handler", "addLast(group, ...)", "your own pool", "mint")]
    if wide:
        s = Svg(700, 180, label)
        s.text(100, 18, "The subject", "cap mute")
        s.text(315, 18, "Netty 4.1", "cap mute")
        s.text(555, 18, "Netty 4.2", "cap mute")
        for i, (job, old, new, hue) in enumerate(rows):
            y = 30 + i * 50
            s.card(15, y, 170, 38, job, "stone")
            s.card(215, y, 200, 38, old, "stone", "lbl num")
            s.card(425, y, 260, 38, new, hue, "lbl num")
        return s.svg()
    s = Svg(340, 3 * 118, label)
    for i, (job, old, new, hue) in enumerate(rows):
        y = i * 118
        s.text(10, y + 16, job + ": 4.1, then 4.2", "cap sm mute", "start")
        s.card(10, y + 24, 320, 36, old, "stone", "lbl num")
        s.card(10, y + 66, 320, 36, new, hue, "lbl num")
    return s.svg()

FIG6 = figure("Netty 4.2 has a new name for the group, a new default allocator and no executor for one handler",
              "Three subjects, with the Netty 4.1 name and the Netty 4.2 name. `Netty42Demo` printed the 4.2 column from the library.",
              names(True), names(False),
              "On the test Mac with Netty 4.2.20.Final: `NioEventLoopGroup` is deprecated, the default allocator is `AdaptiveByteBufAllocator`, and `addLast` with an executor group is deprecated.")

QH_J = """final class QuoteHandler extends SimpleChannelInboundHandler<String> {
    private final Executor backOffice;
    private final Function<String, String> lookup;

    QuoteHandler(Executor backOffice, Function<String, String> lookup) {
        this.backOffice = backOffice;
        this.lookup = lookup;
    }

    @Override
    protected void channelRead0(ChannelHandlerContext ctx, String line) {
        backOffice.execute(() -> ctx.writeAndFlush(lookup.apply(line) + "\\n"));
    }
}"""
QH_K = """class QuoteHandler(
    private val backOffice: Executor,
    private val lookup: (String) -> String,
) : SimpleChannelInboundHandler<String>() {
    override fun channelRead0(ctx: ChannelHandlerContext, line: String) {
        backOffice.execute { ctx.writeAndFlush(lookup(line) + "\\n") }
    }
}"""
DRILL_J = """EventLoopGroup boss = new MultiThreadIoEventLoopGroup(1, NioIoHandler.newFactory());
EventLoopGroup workers = new MultiThreadIoEventLoopGroup(NioIoHandler.newFactory());
Channel server = new ServerBootstrap()
        .group(boss, workers)
        .channel(NioServerSocketChannel.class)
        .childHandler(new ChannelInitializer<SocketChannel>() {
            @Override
            protected void initChannel(SocketChannel ch) {
                ch.pipeline().addLast(new ChannelInboundHandlerAdapter() {
                    @Override
                    public void channelRead(ChannelHandlerContext ctx, Object msg) {
                        ctx.writeAndFlush(msg);   // echo
                    }
                });
            }
        })
        .bind(9000).sync().channel();
// MultiThreadIoEventLoopGroup with NioIoHandler.newFactory() replaces NioEventLoopGroup.
// The channel class NioServerSocketChannel agrees with the NIO factory."""
DRILL_K = """val boss = MultiThreadIoEventLoopGroup(1, NioIoHandler.newFactory())
val workers = MultiThreadIoEventLoopGroup(NioIoHandler.newFactory())
val server = ServerBootstrap()
    .group(boss, workers)
    .channel(NioServerSocketChannel::class.java)
    .childHandler(object : ChannelInitializer<SocketChannel>() {
        override fun initChannel(ch: SocketChannel) {
            ch.pipeline().addLast(object : ChannelInboundHandlerAdapter() {
                override fun channelRead(ctx: ChannelHandlerContext, msg: Any) {
                    ctx.writeAndFlush(msg)   // echo
                }
            })
        }
    })
    .bind(9000).sync().channel()
// MultiThreadIoEventLoopGroup with NioIoHandler.newFactory() replaces NioEventLoopGroup.
// The channel class NioServerSocketChannel agrees with the NIO factory."""
has("EventLoopDemo", "java", "ctx.writeAndFlush(msg);")

# ------------------------------------------------------------------ the record
L = {
 "id": "io-03",
 "format": 2,
 "title": "Netty: the event loop and the channel pipeline",
 "minutes": 65,
 "goal": "By the end, you can start a Netty 4.2 server and say which thread runs each handler, and in which order. You can test a pipeline with `EmbeddedChannel` and move a blocking call off the event loop.",
 "before": [
  {"id": "io-02", "idea": "One thread asks a selector which channels are ready, and it asks for `OP_WRITE` only while bytes wait."},
  {"id": "io-01", "idea": "An event loop serves many sockets on one thread, so it must never block."}
 ],
 "warmup": {
  "q": "A Netty server has 2 worker event loops, and six clients connect one after the other. The handler of client 3 makes a blocking database call of 500 ms. Which clients wait?",
  "options": ["Only client 3", "Clients 1, 3 and 5: the clients on the loop of client 3", "All six clients", "No client: each read gets a new thread"],
  "answer": 1,
  "why": "A group gives its new channels to its loops in turn, and a channel stays on its loop. On the test Mac, `EventLoopDemo` with 2 loops and 6 clients put clients 1, 3 and 5 on the first loop. Each handler of those channels runs on that one thread, so clients 1 and 5 wait behind client 3."
 },
 "sections": [
  {"h": "An event loop owns its channels for life", "body": S0, "figure": FIG0,
   "try": {"title": "See which loop owns each connection", "minutes": 3,
    "steps": ["Open `EventLoopDemo`. Write the thread name that you expect for the third client.",
              "Run the command of the box from the `labs` folder, and compare.",
              "Add `-Pargs=1` to the command, and run it again. The argument is the number of worker loops."],
    "code": jv("EventLoopDemo"),
    "expect": "On the test Mac, the default group has 24 loops for 12 processors. The four clients go to `multiThreadIoEventLoopGroup-4-1` and `-4-2` in turn, and the bytes of each client are handled on the thread that registered it. With `-Pargs=1`, all four clients are on `-4-1`. Your port numbers and your loop count are different."}},
  {"h": "Reads go from head to tail, and writes go back", "body": S1, "figure": FIG1,
   "try": {"title": "Move the tap to the tail side of the encoder", "minutes": 3,
    "steps": ["Run the command of the box, and find each printed line in the figure.",
              "The argument `moved` puts the outbound tap after `StringEncoder`. Write what the tap prints then.",
              "Add `-Pargs=moved` to the command, and run it again."],
    "code": jv("PipelineDemo"),
    "expect": "With no argument, the tap prints `ByteBuf \"HELLO\\n\"`: the write passed the encoder first. With `moved`, the first line is `order of addLast: framer, tap, decoder, encoder, tap, business`, and the tap prints `String \"HELLO\\n\"`. The write goes from the business handler toward the head, so it passes the tap before the encoder."}},
  {"h": "A write from ctx starts at the current handler", "body": S2, "figure": FIG2,
   "try": {"title": "Start a write at two places", "minutes": 3,
    "steps": ["Open `WriteStartDemo`, and find the one line that is different between the two writes.",
              "Write which of the two taps each write passes.",
              "Run the command of the box, and read the five lines."],
    "code": jv("WriteStartDemo"),
    "expect": "The write from `ctx` passes only the tap near the head. The write from `ctx.channel()` passes the logger as a `String` and then the tap as a `ByteBuf`. With the encoder after the business handler, the write from `ctx` fails with `UnsupportedOperationException: unsupported message type: String (expected: ByteBuf, FileRegion)`."}},
  {"h": "Test with EmbeddedChannel, and set a frame limit", "body": S3, "figure": FIG3,
   "refs": [{"title": "ChannelPipeline (Netty 4.2 source and Javadoc)", "url": "https://github.com/netty/netty/blob/netty-4.2.20.Final/transport/src/main/java/io/netty/channel/ChannelPipeline.java", "kind": "docs"}],
   "try": {"title": "Send a line that never ends", "minutes": 3,
    "steps": ["Open `FrameLimitDemo`. Write the number of replies for two lines in one `writeInbound`.",
              "Write how many bytes the decoder holds after 1,000,000 bytes with no newline, for each limit.",
              "Run the command of the box, and compare."],
    "code": jv("FrameLimitDemo"),
    "expect": "Two lines give 2 replies. The line of 100 bytes fails with `TooLongFrameException: frame length (100) exceeds the allowed maximum (64)`. With the limit of 64, the decoder holds 0 bytes, and the exception comes with the newline. With the limit of 2,000,000, it holds 1,000,000 bytes."}},
  {"h": "A handler that waits stops each channel of its loop", "body": S4, "figure": FIG4,
   "try": {"title": "Block the loop, and then free it", "minutes": 3,
    "steps": ["Open `BlockingLoopDemo`. Write the reply time of `FAST` that you expect in each half.",
              "Run the command of the box.",
              "Find the thread that made the `SLOW` reply in each half, and the line of code that decides it."],
    "code": jv("BlockingLoopDemo"),
    "expect": "On the test Mac, the first half printed a lag of 974 to 985 ms and a `FAST` reply after 975 to 986 ms. The reply came from the thread `multiThreadIoEventLoopGroup-2-1`. The second half printed a lag of 0 ms and a `FAST` reply after 1 to 2 ms, from the thread `back-office`. The line `blockingPool.execute` decides the thread."}},
  {"h": "Give the wait to a pool, and change state on the loop", "body": S5, "figure": FIG5,
   "refs": [{"title": "Netty commit d64340b: deprecate ChannelPipeline.add*(EventExecutorGroup, ...)", "url": "https://github.com/netty/netty/commit/d64340b", "kind": "read"}],
   "try": {"title": "Lose counts on the pool threads", "minutes": 3,
    "steps": ["Open `HopBackDemo`, and find the two places with `served++`.",
              "Write the number of lost counts that you expect for each version.",
              "Run the command of the box three times."],
    "code": jv("HopBackDemo"),
    "expect": "The version `hop-back` prints `served = 100,000` and `0 lost` in each run. The version `pool` loses counts, and the number changes: 650 to 1,848 in four runs on the test Mac. In the two versions, hundreds or thousands of replies come after a later reply."}},
  {"h": "Netty 4.2 changed the group and the allocator", "body": S6, "figure": FIG6,
   "refs": [{"title": "Netty 4.2 Migration Guide", "url": "https://github.com/netty/netty/wiki/Netty-4.2-Migration-Guide", "kind": "docs"}],
   "try": {"title": "Ask the library what changed", "minutes": 3,
    "steps": ["Run the first command of the box, and find the line that fails.",
              "Run the second command. It lists each `netty-common` in the dependencies of the lab.",
              "Check that each line has the same version."],
    "code": {"lang": "bash", "title": "terminal", "src": "./gradlew :nio:demo -Pmain=workbench.nio.l03.Netty42Demo\n./gradlew :nio:dependencies --configuration runtimeClasspath | grep netty-common\n"},
    "expect": "On macOS, the last line of the demo fails with `IllegalStateException: incompatible event loop type`: the kqueue factory does not agree with the NIO channel class. On a computer with no kqueue, the demo prints that the kqueue transport is not available. In the second output on the test Mac, each `netty-common` line has the version `4.2.20.Final`, also below `vertx-core:5.2.3`."}}
 ],
 "analogy": "A post office hires a team of clerks. Each clerk gets a row of boxes in the wall and keeps that row. A letter from a box passes a line of stations: one cuts the pages into letters, one reads the text, one writes the answer. The house rule is that a clerk never stops for a phone call, because each box of the row waits. The picture breaks at the stations: in Netty, one clerk takes a letter through all the stations.",
 "in_your_world": "Netty is below Vert.x, gRPC for Java, Reactor Netty in Spring WebFlux, and many database drivers. You seldom write a bootstrap there. You often write code that runs on an event loop: a Vert.x handler, a WebFlux operator, a gRPC interceptor. The same rule applies in each of them. Search these callbacks for a call that waits: a JDBC query, `Thread.sleep`, `future.get()`.",
 "mistake": "The usual mistake is a blocking call in a handler, because the call takes only some milliseconds in a test. With one test client, nothing waits behind it. In production, each other channel of that loop waits. In `BlockingLoopDemo`, a sleep of 1 s for one client delayed a second client by 985 ms. Give the call to a pool of your own, and measure the loop with a lag probe.",
 "compare": {
  "title": "A slow lookup from a Netty handler, in Java and Kotlin",
  "java": {"title": "QuoteHandler.java", "src": QH_J},
  "kotlin": {"title": "QuoteHandler.kt", "src": QH_K},
  "note": "Netty sees the same class in the two versions: a `SimpleChannelInboundHandler<String>`. Kotlin puts the constructor in the class header, and it takes a function type where Java needs `Function<String, String>`. One Kotlin trap: `runBlocking { }` in `channelRead0`, to call a suspend function. The API page says that `runBlocking` blocks the current thread until the block completes, and the current thread here is the event loop. Start a coroutine on a dispatcher of your own, and call `ctx.writeAndFlush` in it."
 },
 "worked": {
  "title": "Move a slow lookup off the loop and keep a correct count",
  "steps": [
   {"say": "A handler counts the requests of its connection and gets each price from a price book that takes 120 ms. The code blocks the loop. The field `served` is safe, because only the loop thread changes it.",
    "code": "final class PriceHandler extends SimpleChannelInboundHandler<String> {\n    private int served;                                 // state of one connection\n\n    @Override\n    protected void channelRead0(ChannelHandlerContext ctx, String req) {\n        String price = priceBook.lookup(req);           // 120 ms, on the event loop\n        served++;\n        ctx.writeAndFlush(price + \" #\" + served + \"\\n\");\n    }\n}",
    "lang": "java", "alt_lang": "kotlin",
    "alt_code": "class PriceHandler : SimpleChannelInboundHandler<String>() {\n    private var served = 0                              // state of one connection\n\n    override fun channelRead0(ctx: ChannelHandlerContext, req: String) {\n        val price = priceBook.lookup(req)               // 120 ms, on the event loop\n        served++\n        ctx.writeAndFlush(\"$price #$served\\n\")\n    }\n}"},
   {"say": "The first idea is to move all the lines into the pool. The loop is free, and the count is wrong: two requests of one connection run on two pool threads. `HopBackDemo` lost 650 to 1,848 counts of 100,000 in this way.",
    "code": "backOffice.execute(() -> {\n    String price = priceBook.lookup(req);\n    served++;                                           // pool threads change one field: lost counts\n    ctx.writeAndFlush(price + \" #\" + served + \"\\n\");\n});",
    "lang": "java", "alt_lang": "kotlin",
    "alt_code": "backOffice.execute {\n    val price = priceBook.lookup(req)\n    served++                                            // pool threads change one field: lost counts\n    ctx.writeAndFlush(\"$price #$served\\n\")\n}"},
   {"say": "Do only the slow call in the pool. Then go back to the loop of the channel for each line that uses the state of the handler. `HopBackDemo` lost 0 counts in this way.",
    "code": "@Override\nprotected void channelRead0(ChannelHandlerContext ctx, String req) {\n    backOffice.execute(() -> {\n        String price = priceBook.lookup(req);           // 1. wait off the loop\n        ctx.executor().execute(() -> {                  // 2. back on the loop of the channel\n            served++;                                   // 3. one thread, no lock\n            ctx.writeAndFlush(price + \" #\" + served + \"\\n\");\n        });\n    });\n}",
    "lang": "java", "alt_lang": "kotlin",
    "alt_code": "override fun channelRead0(ctx: ChannelHandlerContext, req: String) {\n    backOffice.execute {\n        val price = priceBook.lookup(req)               // 1. wait off the loop\n        ctx.executor().execute {                        // 2. back on the loop of the channel\n            served++                                    // 3. one thread, no lock\n            ctx.writeAndFlush(\"$price #$served\\n\")\n        }\n    }\n}"},
   {"say": "The loop no longer gives you the order. Two requests of one connection can finish in each sequence, so a reply can come before the reply to an earlier request. Give each request a number, or keep one request in work for each connection. The names `PriceHandler` and `priceBook` are an example and not a file of the lab.", "code": "", "lang": ""}
  ]
 },
 "lab": {
  "title": "Make the price desk on Netty 4.2, and keep its loop free",
  "minutes": 15,
  "files": [f"{lab}/main/{K}/QuoteServer.kt"],
  "run": "./gradlew :nio:test --tests 'workbench.nio.l03.*'",
  "steps": [
   "Run the tests. All four fail with `NotImplementedError`. `QuoteServer` answers each line with `lookup(line)`, and `lookup` can be slow.",
   "Write `QuotePipeline.handlers`: `LineBasedFrameDecoder(MAX_LINE)`, `StringDecoder(UTF_8)`, `StringEncoder(UTF_8)`, then `business`. Write `UpperCaseHandler.channelRead0`. The two `EmbeddedChannel` tests pass now.",
   "Make `QuoteServer` as its KDoc says: one loop with `NioIoHandler.newFactory()`, a `ServerBootstrap`, and a `ChannelInitializer`. Run the tests: three pass. The test with the slow lookup fails with a lag near 1 s.",
   "Correct `QuoteHandler`: run `lookup` on the executor `blocking`, and call `ctx.writeAndFlush` there. Run the tests until all four pass."
  ],
  "hints": [
   "`ch.pipeline().addLast(*QuotePipeline.handlers(...))` passes the array as separate arguments. Make a new `QuoteHandler` in `initChannel` for each channel.",
   "`bind(InetAddress.getLoopbackAddress(), 0)` selects a free port, and `port()` reads it from the channel.",
   "The lag probe of the test is `server.group.next().submit(Callable { ... })`. With one loop in the group, `next()` is that loop."
  ],
  "done_when": "All four tests in `QuoteServerTest` pass in two runs in sequence."
 },
 "drill": {
  "title": "Write a Netty 4.2 bootstrap from memory",
  "minutes": 5,
  "prompt": "Close the lab. Write the code that starts a Netty 4.2 echo server on port 9000. It has one loop that accepts, the default number of worker loops, and a handler that sends each message back. Then say which class replaces `NioEventLoopGroup`, and which two names must agree.",
  "answer": {"lang": "java", "src": DRILL_J, "alt": {"lang": "kotlin", "src": DRILL_K}}
 },
 "recap": [
  "An event loop is one thread with a selector and a task queue. A channel stays on one loop, so its handlers never run at the same time.",
  "Netty 4.2 makes a group with `MultiThreadIoEventLoopGroup` and an IO handler factory. With no count, the test Mac got 24 loops for 12 cores.",
  "Inbound events go from the head to the tail. A write goes toward the head, and a write from `ctx` starts at the current handler.",
  "`EmbeddedChannel` runs a pipeline with no socket. A frame decoder needs a limit, or it holds each byte of a line that never ends.",
  "A handler that waits stops each channel of its loop: 985 ms of delay for a second client in `BlockingLoopDemo`.",
  "Give the wait to your own pool, write the reply from there, and change handler state on the loop with `ctx.executor().execute`."
 ],
 "quiz": [
  {"q": "A worker group has 2 loops, and 6 clients connect one after the other. The handler of client 3 calls `Thread.sleep(500)`. Which clients have a delay?",
   "options": ["Only client 3", "Clients 1, 3 and 5, which are on one event loop", "All 6 clients", "No client: Netty gives each read a thread of its own"],
   "answer": 1,
   "why": "The group gives the channels to its loops in turn, and a channel stays on its loop. `EventLoopDemo` with `-Pargs='2 6'` put clients 1, 3 and 5 on the first loop. While the handler of client 3 sleeps, the other two wait. Clients 2, 4 and 6 are on the second loop."},
  {"q": "A pipeline has `addLast(frameDecoder, stringDecoder, handlerA, stringEncoder, handlerB)`. `handlerA` calls `ctx.writeAndFlush(\"ok\\n\")` with a `String`. What is the result on a socket channel?",
   "options": ["The encoder changes the string to bytes, and the client gets it", "The future of the write fails: the write goes from handlerA toward the head and does not pass the encoder", "Netty moves each encoder to the tail, so the write passes it", "handlerB gets the string as an inbound message"],
   "answer": 1,
   "why": "A write from `ctx` starts at handlerA and goes toward the head. The encoder is on the tail side of handlerA. In `WriteStartDemo`, this write failed with `UnsupportedOperationException: unsupported message type: String`. A write from `ctx.channel()` starts at the tail and passes the encoder."},
  {"q": "A Netty 4.2 handler must run a blocking JDBC query. Which solution is correct?",
   "options": ["`pipeline.addLast(new DefaultEventExecutorGroup(16), \"jdbc\", handler)`", "Call the query in the handler: the loops of Netty 4.2 are virtual threads", "Give the query to a pool of your own, and call `ctx.writeAndFlush` with the result there", "Put the call in a `synchronized` block, so that only one loop blocks"],
   "answer": 2,
   "why": "Netty 4.2 deprecated `addLast` with an executor group, and its commit message recommends manual dispatch. `Netty42Demo` printed `virtual=false` for a loop thread. A `synchronized` block still blocks the thread that runs it."},
  {"q": "The NIO transport of Netty asks the selector for `OP_WRITE` only after a write that did not send all its bytes. Why?",
   "options": ["A socket with room in its send buffer is writable, so a permanent `OP_WRITE` makes each `select()` return at once", "A write with `OP_WRITE` is slower than a read with `OP_READ`", "An edge-triggered selector loses the event", "The JDK does not permit `OP_WRITE` together with `OP_READ`"],
   "answer": 0,
   "why": "The selector of the JDK is level-triggered, and an idle socket is writable. `SpinDemo` counted more than 580,000 wakeups in 300 ms for one idle connection with `OP_WRITE`. In `AbstractNioByteChannel`, Netty sets the write interest after a write that is not complete, and clears it later.",
   "from": "io-02"},
  {"q": "A test writes `\"parcel 1kg\\nparcel 2kg\\n\"` with one `writeInbound` into an `EmbeddedChannel`. The pipeline has `LineBasedFrameDecoder`, `StringDecoder`, `StringEncoder` and a handler that answers each line. How many messages does `readOutbound()` give?",
   "options": ["1", "0 before a call of `finish()`", "The number changes with the network", "2"],
   "answer": 3,
   "why": "The frame decoder makes one frame for each line, also when two lines arrive in one buffer. `FrameLimitDemo` printed `2 lines in 1 write -> 2 replies`. An `EmbeddedChannel` has no network, so the answer is 2 each time."}
 ],
 "flashcards": [
  {"front": "What replaces `new NioEventLoopGroup()` in Netty 4.2?", "back": "`new MultiThreadIoEventLoopGroup(NioIoHandler.newFactory())`, with a thread count if you want one. The channel class must agree with the factory."},
  {"front": "How many event loops does a group get with no thread count?", "back": "Two for each available processor (property `io.netty.eventLoopThreads`): 24 on the 12 cores of the test Mac."},
  {"front": "How long does a channel stay on its event loop?", "back": "For its life. Each event of the channel runs on that one thread, one after the other."},
  {"front": "`ctx.writeAndFlush(msg)` or `ctx.channel().writeAndFlush(msg)`?", "back": "A write from `ctx` starts at the current handler and goes toward the head. A write from the channel starts at the tail and passes each outbound handler."},
  {"front": "Is `ctx.writeAndFlush` safe on a thread that is not the event loop?", "back": "Yes. Netty finds that `inEventLoop()` is false and puts the write in the task queue of the loop of the channel."},
  {"front": "Why does a frame decoder need a limit?", "back": "It keeps the bytes of a frame that is not complete. With a limit of 2,000,000, `LineBasedFrameDecoder` held all 1,000,000 bytes of a line with no newline. With a limit of 64, it held 0."},
  {"front": "What is a lag probe of an event loop?", "back": "An empty task that you give to the loop, with the time until it runs. Near 0 ms on a free loop, and 984 ms while a handler slept for 1 s."}
 ],
 "terms": [
  {"term": "Channel (Netty)", "plain": "The Netty object for one connection: its socket, its pipeline and its event loop."},
  {"term": "EventLoop", "plain": "One thread that runs a selector for its channels and a queue of tasks."},
  {"term": "EventLoopGroup", "plain": "A set of event loops. New channels go to the loops in turn."},
  {"term": "IoHandler", "plain": "The part of a Netty 4.2 loop that talks to the operating system: NIO, epoll, kqueue or io_uring."},
  {"term": "ChannelPipeline", "plain": "The list of handlers that each event and each write of a channel passes."},
  {"term": "Inbound handler", "plain": "A handler for events that come from the socket, such as `channelRead`."},
  {"term": "Outbound handler", "plain": "A handler for operations that go to the socket, such as `write` and `flush`."},
  {"term": "EmbeddedChannel", "plain": "A channel with no socket, to test a pipeline on the thread of the test."}
 ],
 "explain_back": {
  "prompt": "Explain why a Netty handler with a database query of 200 ms makes clients slow that never send that query. Then say how you correct it in Netty 4.2.",
  "answer": "A channel stays on one event loop, and a loop is one thread that runs the handlers of all its channels, one event at a time. While the handler waits 200 ms for the database, that thread reads and writes for no other channel of the loop. Their requests wait behind the query. In Netty 4.2, the handler gives the query to a pool of your own, or to virtual threads, and calls `ctx.writeAndFlush` with the result in the pool. Netty puts the write in the queue of the loop of the channel. Code that uses the state of the handler goes back first with `ctx.executor().execute`."
 },
 "deeper": {
  "minutes": 10,
  "body": "Three details from the source of Netty 4.2.20 explain the rules of this lesson.\n\nA group has two loops for each core, because [MultithreadEventLoopGroup](https://github.com/netty/netty/blob/netty-4.2.20.Final/transport/src/main/java/io/netty/channel/MultithreadEventLoopGroup.java) reads the property `io.netty.eventLoopThreads`. Its default is `NettyRuntime.availableProcessors() * 2`. To register a channel, the group calls `next().register(channel)`: the next loop in turn.\n\nEach outbound call checks its thread. The method `write` of `AbstractChannelHandlerContext` finds the next outbound handler and asks `executor.inEventLoop()`. On the loop, it calls that handler. On a different thread, it makes a `WriteTask` and gives it to the executor of the loop. So a write from your pool is safe, and it costs one task for each write.\n\nA loop does IO and tasks in turn. The `run()` method of `SingleThreadIoEventLoop` calls `runIo()` and then `runAllTasks(...)` with a time budget, in a loop. The writes from your pool, the tasks of `ctx.executor().execute` and the IO share the one thread. The migration guide says that a subclass of the loop can measure the time of the IO and the time of the tasks.\n\nNetty also keeps the `OP_WRITE` rule for you. In [AbstractNioByteChannel](https://github.com/netty/netty/blob/netty-4.2.20.Final/transport/src/main/java/io/netty/channel/nio/AbstractNioByteChannel.java), the method `incompleteWrite` sets the write interest after a write that did not send all bytes, and `clearOpWrite` removes it.\n\nA pool behind a loop needs a limit too. If the requests arrive faster than the pool works, its queue grows. Size the pool with Little's law and with the limits of the service that it calls.\n\nTo find a blocking call in a test, Netty has an integration for the BlockHound library: the class `Hidden.NettyBlockHoundIntegration` in `netty-common`. It tells BlockHound that the threads of Netty must not block. BlockHound is a separate library, and this lesson has no run of it."
 },
 "sources": [
  {"title": "Netty 4.2 Migration Guide (Netty wiki)", "url": "https://github.com/netty/netty/wiki/Netty-4.2-Migration-Guide"},
  {"title": "ChannelPipeline (Netty 4.2.20 source and Javadoc)", "url": "https://github.com/netty/netty/blob/netty-4.2.20.Final/transport/src/main/java/io/netty/channel/ChannelPipeline.java"},
  {"title": "MultithreadEventLoopGroup (Netty 4.2.20 source)", "url": "https://github.com/netty/netty/blob/netty-4.2.20.Final/transport/src/main/java/io/netty/channel/MultithreadEventLoopGroup.java"},
  {"title": "Netty commit d64340b: deprecate ChannelPipeline.add*(EventExecutorGroup, ...)", "url": "https://github.com/netty/netty/commit/d64340b"},
  {"title": "runBlocking (kotlinx.coroutines API)", "url": "https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-core/kotlinx.coroutines/run-blocking.html"}
 ]
}
out = ROOT / "content/lessons/io-03.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
