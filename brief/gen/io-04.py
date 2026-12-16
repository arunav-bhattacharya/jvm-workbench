"""Lesson io-04, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/io-04.py

Each number in this lesson comes from a run on the test Mac (Apple M2 Max, 12 cores, macOS 27.0.1,
OpenJDK 25.0.5, Netty 4.2.20.Final). The runs are listed in brief/retrofit/io-04.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, compare, figure

lab = "labs/nio/src"
P = "java/workbench/nio/l04"
K = "kotlin/workbench/nio/l04"
read = lambda p: (ROOT / p).read_text()
demo = lambda name: f"./gradlew :nio:demo -Pmain=workbench.nio.l04.{name}"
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

# ------------------------------------------------------------------ part 1 (the video is on this part)
has("CodecDemo", "java", "new LengthFieldBasedFrameDecoder(1024, 0, 4, 0, 4)")
has("CodecDemo", "kt", "LengthFieldBasedFrameDecoder(1024, 0, 4, 0, 4)")
S0 = """Put a frame decoder first in the pipeline, and give it a maximum. TCP gives a stream of bytes, so a read can hold half a message or two messages. Three terms help:

- A protocol is the set of rules that two programs use for their bytes.
- A frame is one complete message on the wire.
- Framing is the work to find where each frame starts and ends.

The example of this lesson is the letter link of the post office. Each letter has a type number and a text body. On the wire, the letter comes after its length:

```text
[ length: int32 ][ type: int8 ][ body: UTF-8 bytes ]      length = 1 + body bytes
```

A decoder is a handler that changes bytes to messages. An encoder does the opposite, and the two together are a codec. Netty has a frame decoder for a length field:

```text
new LengthFieldBasedFrameDecoder(1024, 0, 4, 0, 4)
```

Read the five numbers from left to right. A frame has 1,024 bytes at the most. The length field starts at byte 0 and has 4 bytes. The length needs no adjustment. The decoder removes the first 4 bytes, so the next handler gets `[type][body]`.

`CodecDemo` encodes two letters of 11 and 13 bytes. It gives the 24 bytes to a server pipeline in four pieces, cut at bytes 3, 9 and 14. The last handler sends each letter back in upper case, with the type plus one. On the test Mac, it printed:

```text
wire: 24 bytes, hex 00000007016e6f74652d31000000090770617263656c2d31
bytes [ 0, 3) -> replies []
bytes [ 3, 9) -> replies []
bytes [ 9,14) -> replies [type=2 NOTE-1]
bytes [14,24) -> replies [type=8 PARCEL-1]
length 5000 -> TooLongFrameException: Adjusted frame length exceeds 1024: 5004 - discarded
```

The decoder waited through a part of a length field and a part of a body. It gave an answer at the moment that a letter was complete. A real envelope arrives complete. On the wire, the length field itself arrived in two pieces.

The last line shows the maximum. A length of 5,000 was refused before its body arrived (5,004 is the length plus its 4 bytes). A length field of 4 bytes can claim 2,147,483,647 bytes. A decoder with no limit keeps each byte while it waits for the rest.

Next action: run the box below, and write which of the four pieces give a reply before you look."""

def wire(wide):
    label = ("One letter on the wire in three fields. The length field: 4 bytes, 00 00 00 07. The type: 1 byte, 01. The body: 6 bytes, "
             "the text note-1. The length 7 counts the type and the body. The frame decoder removes the length field, and the next "
             "handler gets the type and the body.")
    if wide:
        s = Svg(700, 150, label)
        s.text(140, 16, "length: 4 bytes", "cap sm mute")
        s.text(325, 16, "type: 1 byte", "cap sm mute")
        s.text(540, 16, "body: 6 bytes", "cap sm mute")
        s.card(40, 26, 200, 44, "00 00 00 07", "acc", "lbl num")
        s.card(260, 26, 130, 44, "01", "sky", "lbl num")
        s.card(410, 26, 260, 44, "6e 6f 74 65 2d 31", "mint", "lbl num", sub="note-1")
        s.line(325, 74, 325, 94, "ln", head=True)
        s.line(540, 74, 540, 94, "ln", head=True)
        s.card(260, 98, 130, 44, "01", "sky", "lbl num")
        s.card(410, 98, 260, 44, "6e 6f 74 65 2d 31", "mint", "lbl num", sub="note-1")
        s.text(140, 124, "removed by the decoder", "cap sm mute")
        return s.svg()
    s = Svg(340, 250, label)
    rows = [("length: 4 bytes", "00 00 00 07", "acc", None), ("type: 1 byte", "01", "sky", None),
            ("body: 6 bytes", "6e 6f 74 65 2d 31", "mint", "note-1")]
    for i, (cap, t, hue, sub) in enumerate(rows):
        y = 4 + i * 66
        s.text(170, y + 12, cap, "cap sm mute")
        s.card(60, y + 18, 220, 40, t, hue, "lbl num", sub=sub)
    s.text(170, 216, "The decoder removes the length field.", "cap sm mute")
    s.text(170, 236, "The next handler gets the type and the body.", "cap sm mute")
    return s.svg()

FIG0 = figure("A letter on the wire is a length of 4 bytes, a type of 1 byte, and the body",
              "The 11 bytes of the letter `note-1` with the type 1, as `CodecDemo` printed them. The lower row is the frame after the decoder.",
              wire(True), wire(False),
              "From the first line of `CodecDemo` on the test Mac. The length 7 counts the type byte and the 6 bytes of the body, and not its own 4 bytes.")

# ------------------------------------------------------------------ part 2
DEC_J = """class HandMadeFrameDecoder extends ByteToMessageDecoder {
    @Override
    protected void decode(ChannelHandlerContext ctx, ByteBuf in, List<Object> out) {
        if (in.readableBytes() < 4) return;              // 1. the length is not complete
        int length = in.getInt(in.readerIndex());        // 2. look at the length, do not consume it
        if (length > 1020) throw new TooLongFrameException("frame too long: " + length);
        if (in.readableBytes() < 4 + length) return;     // 3. the body is not complete
        in.skipBytes(4);
        out.add(in.readRetainedSlice(length));           // 4. one frame, with no copy
    }
}"""
DEC_K = """class HandMadeFrameDecoder : ByteToMessageDecoder() {
    override fun decode(ctx: ChannelHandlerContext, input: ByteBuf, out: MutableList<Any>) {
        if (input.readableBytes() < 4) return            // 1. the length is not complete
        val length = input.getInt(input.readerIndex())   // 2. look at the length, do not consume it
        if (length > 1020) throw TooLongFrameException("frame too long: $length")
        if (input.readableBytes() < 4 + length) return   // 3. the body is not complete
        input.skipBytes(4)
        out += input.readRetainedSlice(length)           // 4. one frame, with no copy
    }
}"""
has("HandMadeDecoderDemo", "java", "if (in.readableBytes() < 4) return;", "if (in.readableBytes() < 4 + length) return;",
    "out.add(in.readRetainedSlice(length));", "in.getInt(lengthAtZero ? 0 : in.readerIndex())")
has("HandMadeDecoderDemo", "kt", "if (input.readableBytes() < 4) return", "out += input.readRetainedSlice(length)")
S1 = f"""Read the length at the reader index when you write a frame decoder of your own. `ByteToMessageDecoder` is the base class. It keeps the bytes that arrived in one buffer, and it calls your `decode` each time more bytes arrive. Your code takes complete frames out and leaves the rest.

{pair(DEC_J, DEC_K)}

The Javadoc of `ByteToMessageDecoder` gives four rules for this code:

1. Return and consume nothing while a frame is not complete.
2. Use the reader index for methods such as `getInt(int)`. The buffer can hold used bytes before the reader index.
3. Pass a frame as a slice, a view of the same memory. `readBytes(int)` gives a new buffer, and that buffer is a leak if nobody releases it.
4. Do not put `@Sharable` on a decoder, because it keeps the bytes of one connection.

Rule 2 is easy to break, and a simple test does not show it. `HandMadeDecoderDemo` runs this decoder and a version with `getInt(0)`. On the test Mac, it printed:

```text
getInt(in.readerIndex())   cuts at [3, 9, 14, 24] -> [type=1 "note-1", type=7 "parcel-1"]
getInt(0)                  cuts at [11, 24]       -> [type=1 "note-1", type=7 "parcel-1"]
getInt(0)                  cuts at [3, 9, 14, 24] -> [type=1 "note-1", type=7 "parcel"]
```

With each letter in a read of its own, the wrong version gave correct letters. With a cut at byte 14, letter 2 started in the read that ended letter 1. Then index 0 of the buffer still held the length of letter 1, which is 7. The decoder cut 7 bytes in place of 9, and the body lost its last 2 bytes. It threw no exception.

So test a decoder with cuts in each possible place, not only with complete messages.

Next action: run the box below, and find the letter that the wrong version damaged."""

def cumul(wide):
    label = ("The buffer of the decoder at the moment of the error, in four fields from index 0. Index 0 to 3: the length 7 of letter 1, "
             "which the decoder used before. Index 4 to 10: letter 1, used. Index 11 to 14: the length 9 of letter 2, at the reader index. "
             "From index 15: letter 2. A read at index 0 gives 7, and a read at the reader index gives 9.")
    cells = [("length 7", "index 0: used", "stone"), ("letter 1", "used", "stone"),
             ("length 9", "reader index 11", "acc"), ("letter 2", "9 bytes", "sky")]
    if wide:
        s = Svg(700, 66, label)
        w, gap = 159.5, 20
        for i, (t, sub, hue) in enumerate(cells):
            s.card(1 + i * (w + gap), 10, w, 46, t, hue, sub=sub)
        return s.svg()
    s = Svg(340, 4 * 46 + 3 * 10 + 12, label)
    for i, (t, sub, hue) in enumerate(cells):
        s.card(70, 6 + i * 56, 200, 46, t, hue, sub=sub)
    return s.svg()

FIG1 = figure("Index 0 held the old length 7, and the reader index held the correct length 9",
              "The buffer of the decoder when letter 2 arrived in `HandMadeDecoderDemo`. The fields are in the sequence of the bytes, from index 0.",
              cumul(True), cumul(False),
              "On the test Mac, the version with `getInt(0)` gave `\"parcel\"` in place of `\"parcel-1\"`: it cut 7 bytes, and the letter has 9.")

# ------------------------------------------------------------------ part 3
has("RefCountDemo", "java", "b.writeInt(42).writeLong(7);", "b.readInt();", "b.retain();")
S2 = """Count the holders of a `ByteBuf`. Each `retain()` needs one `release()`, and the buffer starts with a count of 1.

`ByteBuf` is the buffer of Netty. It has two differences from the `ByteBuffer` of the JDK:

- It has a `readerIndex` and a `writerIndex`. A read moves the first, and a write moves the second, so it has no modes and no `flip()`.
- It is reference-counted: a number in the buffer says how many holders it has.

Why a count, when the JVM has a garbage collector? Netty takes its buffers from an allocator that uses the memory again. The wiki of Netty gives the reason: garbage collection does not tell fast enough that an object is no longer in use. With a count, the memory goes back at the moment of the last `release()`.

`RefCountDemo` shows each step. On the test Mac, it printed:

```text
default allocator: AdaptiveByteBufAllocator
buffer(16): AdaptiveByteBuf direct=true readerIndex=0 writerIndex=0 refCnt=1
after writeInt+writeLong: writerIndex=12 readableBytes=12
after readInt: readerIndex=4 readableBytes=8 (no flip)
retain(): refCnt=2
release() -> false, refCnt=1
release() -> true, refCnt=0 (memory goes back to the allocator)
readLong() after release -> IllegalReferenceCountException: refCnt: 0
```

After `readInt()`, only the reader index moved, and the 8 unread bytes stayed readable. `release()` returned `true` when the count became 0. A read after that threw `IllegalReferenceCountException`.

The two mistakes are not equal. One release too many is loud: the next use of the buffer throws. One release too few is silent: the count stays above 0, and the memory does not go back.

The last two lines of the demo make a `CompositeByteBuf` from two buffers with no copy. One `release()` of the composite released the two parts.

Next action: run the box below, and write `refCnt` after each line before you look."""

def idx(wide):
    label = ("A ByteBuf of 16 bytes in three fields after writeInt, writeLong and readInt. Bytes 0 to 3: read. Bytes 4 to 11: readable, "
             "8 bytes, between the reader index 4 and the writer index 12. Bytes 12 to 15: free for a write.")
    if wide:
        s = Svg(700, 92, label)
        s.card(40, 8, 155, 46, "read", "stone", sub="bytes 0 to 3")
        s.card(195, 8, 310, 46, "readable: 8 bytes", "acc", sub="bytes 4 to 11")
        s.card(505, 8, 155, 46, "free", "sky", sub="bytes 12 to 15")
        s.line(195, 58, 195, 68, "ln")
        s.line(505, 58, 505, 68, "ln")
        s.text(195, 84, "readerIndex = 4", "cap sm")
        s.text(505, 84, "writerIndex = 12", "cap sm")
        return s.svg()
    s = Svg(340, 3 * 46 + 2 * 34 + 12, label)
    s.card(70, 6, 200, 46, "read", "stone", sub="bytes 0 to 3")
    s.text(170, 72, "readerIndex = 4", "cap sm")
    s.card(70, 86, 200, 46, "readable: 8 bytes", "acc", sub="bytes 4 to 11")
    s.text(170, 152, "writerIndex = 12", "cap sm")
    s.card(70, 166, 200, 46, "free", "sky", sub="bytes 12 to 15")
    return s.svg()

FIG2 = figure("A ByteBuf has a reader index and a writer index, so it needs no flip()",
              "A `ByteBuf` of 16 bytes in `RefCountDemo`, after `writeInt`, `writeLong` and `readInt`.",
              idx(True), idx(False),
              "From the output of `RefCountDemo` on the test Mac: `readerIndex=4`, `writerIndex=12`, `readableBytes=8`.")

# ------------------------------------------------------------------ part 4
has("OwnershipDemo", "java", "ctx.fireChannelRead(msg);", "out.add(in.readInt());")
S3 = """Release a buffer in the last handler that uses it, and in no other handler. The wiki of Netty gives the rule: the party that accesses a reference-counted object last is responsible for its destruction.

`OwnershipDemo` sends one buffer into five small pipelines and prints its count afterward. The last line is a write on a real socket. On the test Mac, it printed:

```text
an adapter that drops the message              -> refCnt=1
an adapter that passes it on                   -> refCnt=1, and the next handler owns it
SimpleChannelInboundHandler                    -> refCnt=0
SimpleChannelInboundHandler that passes it on  -> refCnt=0, and the next handler got a released buffer: IllegalReferenceCountException
ByteToMessageDecoder that makes an Integer     -> refCnt=0
ctx.writeAndFlush(buf) on a socket             -> refCnt=1 before the write, refCnt=0 after it
```

Read the lines as four rules for a pipeline:

- A handler that passes a message on with `ctx.fireChannelRead(msg)` gives it to the next handler. It does not release.
- A handler that uses a message and does not pass it on releases it. `SimpleChannelInboundHandler` does that after `channelRead0` returns.
- A decoder that makes a different object releases its input. `ByteToMessageDecoder` does that for you.
- A message that you write is released by Netty after the bytes are sent.

The first line is the leak. A `ChannelInboundHandlerAdapter` releases nothing, so a message that it drops keeps the count 1.

The fourth line is the opposite mistake. A `SimpleChannelInboundHandler` passed its message on, and the base class released it after that. The next handler got a buffer with the count 0. To do the two things, call `ReferenceCountUtil.retain(msg)` before `fireChannelRead`, or use `ChannelInboundHandlerAdapter`.

Next action: run the box below, and write the count that you expect for each of the six lines."""

def owners(wide):
    label = ("Two paths of one buffer. First path: the buffer has the count 1. An adapter passes it on, and the count stays 1. SimpleChannelInboundHandler is the last handler that uses it, "
             "and it releases it: the count is 0. Second path: the buffer has the count 1. An adapter drops it, and the count stays 1. The buffer has no owner: a leak.")
    rows = [("The last handler releases the buffer", [("A buffer", "refCnt 1", "lilac"), ("An adapter passes it on", "refCnt 1", "sky"), ("SimpleChannelInboundHandler", "refCnt 0: the memory goes back", "mint")]),
            ("No handler releases the buffer", [("A buffer", "refCnt 1", "lilac"), ("An adapter drops it", "refCnt 1", "sky"), ("No owner: a leak", "refCnt 1, and nobody has it", "acc")])]
    if wide:
        s = Svg(700, 172, label)
        for r, (head, cards) in enumerate(rows):
            y = r * 88
            s.text(10, y + 15, head, "cap sm mute", "start")
            for (x, w), (t, sub, hue) in zip(((10, 116), (166, 220), (426, 264)), cards):
                s.card(x, y + 24, w, 48, t, hue, sub=sub)
            s.line(130, y + 48, 160, y + 48, "ln", True).line(390, y + 48, 420, y + 48, "ln", True)
        return s.svg()
    s = Svg(340, 448, label)
    for r, (head, cards) in enumerate(rows):
        y = r * 228
        s.text(170, y + 16, head, "cap sm mute")
        for i, (t, sub, hue) in enumerate(cards):
            s.card(30, y + 26 + i * 66, 280, 44, t, hue, sub=sub)
            if i:
                s.line(170, y + 26 + i * 66 - 19, 170, y + 26 + i * 66 - 4, "ln", True)
    return s.svg()

FIG3 = figure("The buffer goes on with the count 1, and the last handler that uses it makes the count 0",
              "Two paths of one buffer through a pipeline, with its reference count after each handler.",
              owners(True), owners(False),
              "`OwnershipDemo` on the test Mac, the same in the Java run and the Kotlin run. The count was also 0 after a `ByteToMessageDecoder` that makes an `Integer`, and after `ctx.writeAndFlush` on a socket.")

# ------------------------------------------------------------------ part 5
LOOP_J = """for (int i = 0; i < 40 && leaks.isEmpty(); i++) {
    System.gc();                                    // collect the buffer objects that leaked
    Thread.sleep(20);
    ByteBufAllocator.DEFAULT.buffer(8).release();   // the next allocation reports them
}
assertThat(leaks).isEmpty();"""
LOOP_K = """var i = 0
while (i++ < 40 && leaks.isEmpty()) {
    System.gc()                                     // collect the buffer objects that leaked
    Thread.sleep(20)
    ByteBufAllocator.DEFAULT.buffer(8).release()    // the next allocation reports them
}
assertThat(leaks).isEmpty()"""
has("LeakDemo", "java", "for (int i = 0; i < 40 && leaks.isEmpty(); i++) {", "System.gc();", "ByteBufAllocator.DEFAULT.buffer(8).release();")
has("LeakDemo", "kt", "while (i++ < 40 && leaks.isEmpty()) {", "ByteBufAllocator.DEFAULT.buffer(8).release()")
S4 = f"""Run each pipeline test with the leak detection level `PARANOID`. A buffer that leaks throws nothing, so Netty finds it later. The class `ResourceLeakDetector` tracks buffers. When the garbage collector removes a tracked buffer with a count above 0, the detector writes a report.

The source of the detector gives the levels:

- `SIMPLE` is the default. It tracks a sample of the buffers, with a sampling interval of 128.
- `ADVANCED` takes the same sample and also records where each buffer was used.
- `PARANOID` tracks each buffer with records. The source says that it is for tests only.

Set the level with `-Dio.netty.leakDetection.level=paranoid`, or call `ResourceLeakDetector.setLevel(Level.PARANOID)` in a test.

`LeakDemo` has a handler that drops ten buffers. On the test Mac, the report started with these lines:

```text
[main] ERROR io.netty.util.ResourceLeakDetector - LEAK: ByteBuf.release() was not called before it's garbage-collected. See https://netty.io/wiki/reference-counted-objects.html for more information.
Recent access records:
#1:
	Hint: 'LeakDemo$1#0' will handle the message from this point.
	...
Created at:
	io.netty.buffer.AdaptiveByteBufAllocator.newDirectBuffer(AdaptiveByteBufAllocator.java:67)
	...
10 buffers leaked; the listener saw 1 report(s): [ByteBuf]
```

Read the report from the end. `Created at` is the place of the allocation. The hint names the last handler that got the buffer. Ten buffers leaked and one report came, because the detector reports each different record text one time.

A test needs two more things. `ByteBufUtil.setLeakListener(...)` gives the test each report. The detector also needs a garbage collection and then one more allocation, because it looks for collected buffers when it tracks a new buffer:

{pair(LOOP_J, LOOP_K)}

The JVM decides when the garbage collector runs, so this check is not exact. Add a check that is exact: keep the buffer that you sent in, and assert `refCnt() == 0` after the pipeline ran. The lab does the two checks.

Next action: run the box below, and write the number of reports that you expect for ten leaked buffers."""

def leak(wide):
    label = ("Flow in four steps. Step 1: a handler drops a buffer with the count 1. Step 2: the garbage collector removes the buffer "
             "object. Step 3: the test allocates one more buffer. Step 4: the detector writes a LEAK report.")
    boxes = [("handler", "drops the buffer", "stone"), ("System.gc()", "removes the object", "stone"),
             ("buffer(8)", "a new allocation", "stone"), ("LEAK report", "with the hint", "acc")]
    if wide:
        s = Svg(700, 66, label)
        w, gap = 153.5, 28
        for i, (t, sub, hue) in enumerate(boxes):
            x = 1 + i * (w + gap)          # 1 unit for the outline
            s.card(x, 10, w, 46, t, hue, sub=sub)
            if i < 3:
                s.line(x + w + 2, 33, x + w + gap - 3, 33, "ln", head=True)
        return s.svg()
    s = Svg(340, 4 * 46 + 3 * 26 + 12, label)
    for i, (t, sub, hue) in enumerate(boxes):
        y = 6 + i * 72
        s.card(70, y, 200, 46, t, hue, sub=sub)
        if i < 3:
            s.line(170, y + 48, 170, y + 68, "ln", head=True)
    return s.svg()

FIG4 = figure("The detector reports a leak after a garbage collection and one more allocation",
              "The four events between a buffer that a handler dropped and the `LEAK` line in the log of `LeakDemo`.",
              leak(True), leak(False),
              "In `LeakDemo` on the test Mac, ten leaked buffers gave one report in four runs. With the argument `fixed`, the handler releases each buffer, and the listener saw 0 reports.")

# ------------------------------------------------------------------ part 6
BP_J = """@Override
public void channelRead(ChannelHandlerContext ctx, Object msg) {
    ctx.write(msg);                                                               // into the outbound buffer
    if (!ctx.channel().isWritable()) ctx.channel().config().setAutoRead(false);   // stop the reads
}

@Override
public void channelReadComplete(ChannelHandlerContext ctx) {
    ctx.flush();
}

@Override
public void channelWritabilityChanged(ChannelHandlerContext ctx) {
    if (ctx.channel().isWritable()) ctx.channel().config().setAutoRead(true);     // read again
    ctx.fireChannelWritabilityChanged();
}"""
BP_K = """override fun channelRead(ctx: ChannelHandlerContext, msg: Any) {
    ctx.write(msg)                                                                // into the outbound buffer
    if (!ctx.channel().isWritable) ctx.channel().config().isAutoRead = false      // stop the reads
}

override fun channelReadComplete(ctx: ChannelHandlerContext) {
    ctx.flush()
}

override fun channelWritabilityChanged(ctx: ChannelHandlerContext) {
    if (ctx.channel().isWritable) ctx.channel().config().isAutoRead = true        // read again
    ctx.fireChannelWritabilityChanged()
}"""
has("BackpressureDemo", "java", "ctx.channel().config().setAutoRead(false);", "ctx.channel().config().setAutoRead(true);", "ctx.fireChannelWritabilityChanged();")
has("BackpressureDemo", "kt", "ctx.channel().config().isAutoRead = false", "ctx.channel().config().isAutoRead = true")
S5 = f"""Stop the reads of a channel while `isWritable()` is false. `ctx.write(msg)` never blocks, and a slow client does not make it fail. Netty puts the message in the outbound buffer of the channel. This buffer is a queue in the memory of your program, and it has no limit.

Netty tells you when the queue is long. Each channel has two water marks, a low mark and a high mark. Above the high mark, `isWritable()` returns `false`, and Netty calls `channelWritabilityChanged`. Below the low mark, `isWritable()` returns `true` again, and Netty calls the method a second time.

Netty does not stop your writes. Your code must act, and for an echo server the action is to stop the reads. `setAutoRead(false)` tells the event loop to read no more from this channel:

{pair(BP_J, BP_K)}

`BackpressureDemo` echoes 8 MiB to a client that writes fast and reads slowly. It has three versions: no check, a check after each batch of reads (in `channelReadComplete`), and the check after each read above. On the test Mac, one run printed:

```text
default water marks: low 32,768 bytes, high 65,536 bytes
check=none  -> the largest number of bytes in the outbound buffer: 7,815,632
check=batch -> the largest number of bytes in the outbound buffer: 1,050,112
check=read  -> the largest number of bytes in the outbound buffer: 111,324
```

With no check, 7.8 MB of the 8.4 MB waited in the memory of the server. With the check after each read, the queue stayed near 110,000 bytes. In five runs, the three numbers were 7,797,956 to 7,815,632, then 721,380 to 1,050,112, then 100,640 to 111,920.

Why is the check after the batch weaker? Netty calls `channelReadComplete` only after a batch of reads. Here the queue grew to 1 MB before that check ran. The check after each read stops in the middle of a batch.

With the reads off, the bytes of the client wait in the buffers of the kernel, and then the client gets no room to write. This is backpressure from one end to the other.

Next action: run the box below, and write the three numbers that you expect, from the largest to the smallest."""

rows5 = [("No check", 7_815_632, "7,815,632 bytes", "sky"), ("Check after each batch", 1_050_112, "1,050,112 bytes", "stone"),
         ("Check after each read", 111_324, "111,324 bytes", "mint")]
rows5p = [("No check", 7_815_632, "7,815,632", "sky"), ("Check after each batch", 1_050_112, "1,050,112", "stone"),
          ("Check after each read", 111_324, "111,324", "mint")]
aria5 = ("Bars: the largest number of bytes in the outbound buffer of an echo server for 8,388,608 bytes and a client that reads slowly. "
         "With no check: 7,815,632. With a check of isWritable after each batch of reads: 1,050,112. With a check after each read: 111,324.")
FIG5 = figure("With no check of isWritable(), 7.8 MB of an echo of 8.4 MB waited in the memory of the server",
              "The largest number of bytes in the outbound buffer of the echo server of `BackpressureDemo`. The client reads slowly.",
              bars(rows5, 7_815_632, aria5, accent=0), bars(rows5p, 7_815_632, aria5, accent=0, wide=False),
              "One run on the test Mac. In five runs: 7,797,956 to 7,815,632, then 721,380 to 1,050,112, then 100,640 to 111,920. The high water mark is 65,536 bytes.")

# ------------------------------------------------------------------ part 7
has("CloseDemo", "java", "ctx.close();", ".addListener(ChannelFutureListener.CLOSE);")
has("CloseDemo", "kt", "ctx.close()", ".addListener(ChannelFutureListener.CLOSE)")
S6 = f"""Close a channel in a listener of its last write, and not directly after the flush. A flush starts the write. It does not wait for the client, so bytes can still wait in the outbound buffer when the next line runs.

{pair('''ctx.writeAndFlush(last);
ctx.close();                                                          // wrong: bytes still wait

ctx.writeAndFlush(last).addListener(ChannelFutureListener.CLOSE);     // correct: close after the write''', '''ctx.writeAndFlush(last)
ctx.close()                                                           // wrong: bytes still wait

ctx.writeAndFlush(last).addListener(ChannelFutureListener.CLOSE)      // correct: close after the write''')}

`writeAndFlush` returns a future. The future completes when all bytes of the message are sent or when the write fails. `ChannelFutureListener.CLOSE` is a listener that closes the channel at that moment.

`CloseDemo` sends 4 MiB to a client that reads slowly, in the two versions. On the test Mac, it printed:

```text
close() directly after the flush   -> the client got 327,212 of 4,194,304 bytes, and the write was failed with StacklessClosedChannelException
close() in a listener of the write -> the client got 4,194,304 of 4,194,304 bytes, and the write was complete
```

With the direct `close()`, the client got 327,212 bytes, which is 8% of the message. Netty failed the write, and the rest of the bytes were dropped. The server threw no exception: the failure was only in the future of the write. In three runs and the Kotlin run, the number was the same.

How do small messages hide this bug? A small reply fits in the send buffer of the kernel, so the flush sends all of it before the `close()` runs. The bug shows with a large reply or a slow client.

This is the half-close rule of the NIO lesson in a new form: close only when no bytes wait.

Next action: run the box below, and calculate the bytes that the client lost."""

def closing(wide):
    label = ("The same last message of 4,194,304 bytes with two moments of the close. Wrong: writeAndFlush starts the write, close runs while bytes still wait in the outbound buffer, and "
             "the client gets 327,212 bytes. Correct: writeAndFlush starts the write, all bytes are sent and the future completes, a listener then closes the channel, and the client gets 4,194,304 bytes.")
    def draw(cards):
        def d(s, x, y):
            for i, (t, sub, hue) in enumerate(cards):
                s.card(x + 20, y + i * 72, 280, 48, t, hue, sub=sub)
                if i:
                    s.line(x + 160, y + i * 72 - 21, x + 160, y + i * 72 - 4, "ln", True)
        return d
    first = ("writeAndFlush(last)", "starts the write", "sky")
    return compare(label, 196,
                   ("close() after the flush", draw([first, ("close() runs at once", "bytes wait in the outbound buffer", "acc"), ("The client got 327,212", "of 4,194,304 bytes", "stone")])),
                   ("close() in a listener", draw([first, ("All bytes are sent", "then the listener closes", "mint"), ("The client got 4,194,304", "of 4,194,304 bytes", "stone")])), wide)

FIG6 = figure("close() must come after the write is complete, and not after the flush starts",
              "The last message of a channel in `CloseDemo`, in the wrong version and the correct version.",
              closing(True), closing(False),
              "`CloseDemo` on the test Mac, the same numbers in three Java runs and one Kotlin run. The first write failed with `StacklessClosedChannelException`.")

CODEC_J = """class LetterFrameEncoder extends MessageToByteEncoder<Letter> {
    @Override
    protected void encode(ChannelHandlerContext ctx, Letter msg, ByteBuf out) {
        byte[] body = msg.body().getBytes(UTF_8);
        out.writeInt(1 + body.length).writeByte(msg.type()).writeBytes(body);
    }
}

class LetterFrameDecoder extends ByteToMessageDecoder {
    @Override
    protected void decode(ChannelHandlerContext ctx, ByteBuf in, List<Object> out) {
        int type = in.readByte();
        out.add(new Letter(type, in.readCharSequence(in.readableBytes(), UTF_8).toString()));
    }
}"""
CODEC_K = """class LetterFrameEncoder : MessageToByteEncoder<Letter>() {
    override fun encode(ctx: ChannelHandlerContext, msg: Letter, out: ByteBuf) {
        val body = msg.body.toByteArray(UTF_8)
        out.writeInt(1 + body.size).writeByte(msg.type).writeBytes(body)
    }
}

class LetterFrameDecoder : ByteToMessageDecoder() {
    override fun decode(ctx: ChannelHandlerContext, input: ByteBuf, out: MutableList<Any>) {
        val type = input.readByte().toInt()
        out += Letter(type, input.readCharSequence(input.readableBytes(), UTF_8).toString())
    }
}"""
DRILL_J = BP_J + "\n// isWritable() is false above the high water mark (default 65,536 bytes).\n// It is true again below the low water mark (default 32,768 bytes)."
DRILL_K = BP_K + "\n// isWritable is false above the high water mark (default 65,536 bytes).\n// It is true again below the low water mark (default 32,768 bytes)."

# ------------------------------------------------------------------ the record
L = {
 "id": "io-04",
 "format": 2,
 "title": "Netty in practice: codecs, flow control and leaks",
 "minutes": 65,
 "goal": "By the end, you can frame and decode a binary protocol with Netty codecs. You can say which handler releases each `ByteBuf`, find a leak in a test, and stop a slow client before it fills your memory.",
 "before": [
  {"id": "io-03", "idea": "A read goes through the handlers of a pipeline from the head to the tail, on the one thread of the event loop."},
  {"id": "io-02", "idea": "One read is not one message, and a server stops its reads when it cannot write."}
 ],
 "warmup": {
  "q": "A Netty echo handler calls `ctx.write(msg)` for each message. The client sends 8 MiB and reads its echo slowly. Where are the bytes that the server cannot send yet?",
  "options": ["`ctx.write` blocks until the client reads", "Netty drops them and writes a warning", "In the outbound buffer of the channel, in the memory of your program", "All of them are in the send buffer of the kernel"],
  "answer": 2,
  "why": "`write` does not block the event loop. Netty puts the message in the outbound buffer of the channel and sends it when the socket has room. On the test Mac, `BackpressureDemo` counted 7.8 MB in that buffer for an echo of 8 MiB with no check of `isWritable()`."
 },
 "sections": [
  {"h": "A frame decoder waits for a complete frame", "body": S0, "figure": FIG0,
   "try": {"title": "Cut the bytes at other places", "minutes": 3,
    "steps": ["Open `CodecDemo`. Write which of the four pieces give a reply, and which reply.",
              "Run the command of the box from the `labs` folder, and compare.",
              "Add `-Pargs='3 11 14'` to the command, to move the cut at byte 9 to byte 11. Write the piece that answers now, and run it."],
    "code": jv("CodecDemo"),
    "expect": "The pieces [0,3) and [3,9) give no reply. The piece [9,14) completes letter 1, and `type=2 NOTE-1` comes back. The piece [14,24) completes letter 2: `type=8 PARCEL-1`. With the cuts 3, 11 and 14, the piece [3,11) gives `NOTE-1`, because letter 1 has 11 bytes. The piece [11,14) gives no reply."}},
  {"h": "A decoder reads the length at the reader index", "body": S1, "figure": FIG1,
   "refs": [{"title": "ByteToMessageDecoder (Netty 4.2 source and Javadoc)", "url": "https://github.com/netty/netty/blob/netty-4.2.20.Final/codec-base/src/main/java/io/netty/handler/codec/ByteToMessageDecoder.java", "kind": "docs"}],
   "try": {"title": "Break rule 2", "minutes": 3,
    "steps": ["Open `HandMadeDecoderDemo`, and find the one line that is different between the two versions.",
              "Run the command of the box, and read the three lines.",
              "Find the letter that the wrong version damaged, and the cuts that showed it."],
    "code": jv("HandMadeDecoderDemo"),
    "expect": "The correct version gives `note-1` and `parcel-1` with the cuts 3, 9, 14. The version with `getInt(0)` gives the same letters with one cut at byte 11. With the cuts 3, 9, 14, it gives `\"parcel\"`: the last 2 bytes of the body are gone, and no exception shows it."}},
  {"h": "A ByteBuf has two indexes and a reference count", "body": S2, "figure": FIG2,
   "try": {"title": "Count the holders", "minutes": 3,
    "steps": ["Open `RefCountDemo`. Write `refCnt` after each line, and the result of each `release()`.",
              "Run the command of the box, and compare.",
              "Read the last two lines, and write the count of `body` after the composite is released."],
    "code": jv("RefCountDemo"),
    "expect": "`release()` returns `false` while the count is above 0, and `true` when it is 0. A read after that throws `IllegalReferenceCountException: refCnt: 0`. The composite prints `HDR:Letter`: it uses the memory of `body`, so the capital L shows with no copy. After `frame.release()`, the demo prints `header.refCnt=0 body.refCnt=0`."}},
  {"h": "The last handler that uses a buffer releases it", "body": S3, "figure": FIG3,
   "refs": [{"title": "Reference counted objects (Netty wiki)", "url": "https://github.com/netty/netty/wiki/Reference-counted-objects", "kind": "read"}],
   "try": {"title": "Find the owner in six cases", "minutes": 3,
    "steps": ["Open `OwnershipDemo`. For each of the six cases, write the count that you expect after the handler ran.",
              "Run the command of the box, and compare.",
              "Find the case where a handler got a buffer with the count 0."],
    "code": jv("OwnershipDemo"),
    "expect": "The counts are 1, 1, 0, 0, 0, and then 1 before the write and 0 after it. The first count of 1 is a leak. The second is correct: the next handler owns the buffer. In the fourth case, the handler passed the message on and the base class released it, so the next handler got `IllegalReferenceCountException`."}},
  {"h": "PARANOID leak detection finds a buffer with no release", "body": S4, "figure": FIG4,
   "refs": [{"title": "ResourceLeakDetector (Netty 4.2 source)", "url": "https://github.com/netty/netty/blob/netty-4.2.20.Final/common/src/main/java/io/netty/util/ResourceLeakDetector.java", "kind": "docs"}],
   "try": {"title": "Make a leak, and then correct it", "minutes": 4,
    "steps": ["Write the number of reports that you expect for ten leaked buffers.",
              "Run the command of the box. Find the `Hint:` line, and find its handler in the code.",
              "Add `-Pargs=fixed` to the command, and run it again. The handler now releases each message."],
    "code": jv("LeakDemo"),
    "expect": "The first run prints one `LEAK:` report and `10 buffers leaked; the listener saw 1 report(s): [ByteBuf]`. The hint names `LeakDemo$1#0` (in Kotlin: `LeakDemoKt$main$ch$1#0`), and `Created at` ends at the line with `buffer(32)`. With `fixed`, the last line is `10 buffers released; the listener saw 0 report(s): []`."}},
  {"h": "Stop the reads while the channel is not writable", "body": S5, "figure": FIG5,
   "refs": [{"title": "WriteBufferWaterMark (Netty 4.2 source)", "url": "https://github.com/netty/netty/blob/netty-4.2.20.Final/transport/src/main/java/io/netty/channel/WriteBufferWaterMark.java", "kind": "docs"}],
   "try": {"title": "Measure the queue", "minutes": 3,
    "steps": ["Open `BackpressureDemo`, and find the two places that call `isWritable()`.",
              "Write the three numbers that you expect, from the largest to the smallest.",
              "Run the command of the box. It takes about 10 seconds."],
    "code": jv("BackpressureDemo"),
    "expect": "The first line gives the default water marks: low 32,768 and high 65,536 bytes. On the test Mac, `check=none` printed 7.8 million bytes, `check=batch` printed 721,380 to 1,050,112, and `check=read` printed 100,640 to 111,920. Your numbers are different, because they change with the buffers of the kernel."}},
  {"h": "Close in a listener of the last write", "body": S6, "figure": FIG6,
   "try": {"title": "Close too early", "minutes": 2,
    "steps": ["Open `CloseDemo`, and find the two places that close the channel.",
              "Run the command of the box.",
              "Subtract the bytes that the client got from 4,194,304 in each version."],
    "code": jv("CloseDemo"),
    "expect": "On the test Mac, the client of the first version got 327,212 bytes and lost 3,867,092. The write failed with `StacklessClosedChannelException`. The client of the second version got all 4,194,304 bytes. Your first number can be different, because it changes with the buffers of the kernel."}}
 ],
 "analogy": "The sorting line of the post office has a busy morning. The letters arrive as a stream of pages, so each envelope has its page count on the front. The first station waits for all the pages. Each station takes trays from one stack, and each tray must go back when its letter is done. One customer collects replies slowly, so the tray behind that box fills. The picture breaks at the envelope: on the wire, the page count itself can arrive in two pieces.",
 "in_your_world": "You meet these three subjects in each service on Netty: a gRPC server, a Vert.x application, a database driver, a gateway. A custom binary protocol needs a frame decoder with a maximum. A handler that gets a `ByteBuf` and passes a different object on must release the buffer. A relay between a fast producer and a slow consumer needs the `isWritable()` check. In a review, search for `readBytes(`, for `.copy()` and for `ctx.close()` directly after a write.",
 "mistake": "The usual mistake is a handler that gets a `ByteBuf`, makes a copy or a string from it, and passes that on. Nobody releases the first buffer. No test fails, because a leak throws nothing, and the memory of the server grows for days. In the lab, `CountingTap` does this with `in.copy()`, and the test finds a count of 1 where it expects 0. Pass the same buffer on, or release it.",
 "compare": {
  "title": "The encoder and the decoder of a letter, in Java and Kotlin",
  "java": {"title": "LetterFrameCodec.java", "src": CODEC_J},
  "kotlin": {"title": "LetterFrameCodec.kt", "src": CODEC_K},
  "note": "The two versions do the same work with the same Netty classes. In Java, the parameter of the decoder has the name `in`, which is a keyword in Kotlin. So the Kotlin method uses the name `input`. `readByte()` returns a `Byte` in Kotlin, and Kotlin does not change it to an `Int` for you: write `.toInt()`. Kotlin reads the `out` list as `MutableList<Any>`, and it reads `isWritable()` and `setAutoRead` as properties. Reference counts are the same in the two languages: `ByteBuf` is not `AutoCloseable`, so `use {}` does not release it."
 },
 "worked": {
  "title": "Frame a link with a length field of 2 bytes",
  "steps": [
   {"say": "The parcel lockers get a protocol. Each message comes after a length of 2 bytes, and this length counts its own 2 bytes too. A message has 4,096 bytes at the most. Ask four questions: where is the length, how long is it, what does it count, and do you keep it? `LengthFieldDemo` printed this wire for the messages `OPEN 117` and `SHUT 117`.",
    "code": "wire: 20 bytes, hex 000a4f50454e20313137000a5348555420313137\n\n00 0a | 4f 50 45 4e 20 31 31 37      length 10, then \"OPEN 117\" (8 bytes)\noffset: 0        the length starts the frame\nlength: 2 bytes\ncounts: 2 + 8    its own 2 bytes and the body\nkeep:   no       remove the first 2 bytes",
    "lang": "text"},
   {"say": "The answers give the arguments. The decoder calculates the frame as the end of the length field, plus the length value, plus `lengthAdjustment`. The value 10 already includes the 2 bytes of the field, so the adjustment is -2. `LengthFieldPrepender(2, true)` is the encoder for the same rule: it writes the length before each outbound buffer.",
    "code": "ch.pipeline().addLast(\n        new LengthFieldBasedFrameDecoder(4096, 0, 2, -2, 2),   // 1. frame inbound: 10 - 2 = 8 body bytes\n        new LengthFieldPrepender(2, true),                     // 2. add the length outbound: 2 + body\n        new LockerHandler());",
    "lang": "java", "alt_lang": "kotlin",
    "alt_code": "ch.pipeline().addLast(\n    LengthFieldBasedFrameDecoder(4096, 0, 2, -2, 2),           // 1. frame inbound: 10 - 2 = 8 body bytes\n    LengthFieldPrepender(2, true),                             // 2. add the length outbound: 2 + body\n    LockerHandler())"},
   {"say": "Prove the arguments on an `EmbeddedChannel` before you connect to a real locker. `LengthFieldDemo` gives the wire to the decoder in two pieces, with the cut after the first byte. With the adjustment -2, the two messages come out. With the adjustment 0, the first frame takes the length field of the second message. Then the decoder reads the letters `SH` as a length.",
    "code": "lengthAdjustment -2 -> frames [\"OPEN 117\" (8 bytes), \"SHUT 117\" (8 bytes)]\nlengthAdjustment  0 -> frames [\"OPEN 117\\0\\n\" (10 bytes)], then TooLongFrameException: Adjusted frame length exceeds 4096: 21322 - discarded",
    "lang": "text"},
   {"say": "Read the failure. A wrong adjustment does not always throw: the first frame came out with 2 bytes too many and no error. The maximum of 4,096 bytes stopped the second frame. So test with two messages in sequence, and compare each frame with the message that you sent. `LockerHandler` is an example name and not a file of the lab.", "code": "", "lang": ""}
  ]
 },
 "lab": {
  "title": "Write the letter codec, and find a leak",
  "minutes": 15,
  "files": [f"{lab}/main/{P}/LetterFrameEncoder.java", f"{lab}/main/{P}/LetterFrameDecoder.java",
            f"{lab}/main/{P}/LetterCodec.java", f"{lab}/main/{P}/CountingTap.java", f"{lab}/main/{P}/Letter.java"],
  "run": "./gradlew :nio:test --tests 'workbench.nio.l04.*'",
  "steps": [
   "Run the tests. All five fail. Read `Letter.java` for the format on the wire.",
   "Write `LetterFrameEncoder.encode`: the length (1 + body bytes) as an `int`, the type as a byte, then the UTF-8 body.",
   "Write `LetterFrameDecoder.decode` with `readCharSequence`, and then `LetterCodec.handlers`. The first three tests pass now.",
   "Correct `CountingTap`: pass the buffer that arrived, not a copy. Run the tests until all five pass.",
   "Make a leak on purpose: read the body with `in.readBytes(in.readableBytes()).toString(UTF_8)`. Run the tests, find the one test that fails, and put the code back."
  ],
  "hints": [
   "The first test compares the bytes in hexadecimal: `00000007` is the length, `01` is the type, and `6e6f74652d31` is `note-1`.",
   "`in.readCharSequence(n, UTF_8)` decodes in the same buffer and moves the reader index. `in.readBytes(n)` makes a new `ByteBuf`, and nobody releases it.",
   "With the stub of `CountingTap`, the fourth test fails with `expected: 0 but was: 1`: a copy went on, so nobody released the buffer that arrived."
  ],
  "done_when": "All five tests in `LetterCodecTest` pass in two runs. In step 5, only the test with `PARANOID` failed, and its report named `LetterFrameDecoder.decode`."
 },
 "drill": {
  "title": "Write the backpressure methods from memory",
  "minutes": 5,
  "prompt": "Close this page. In a `ChannelInboundHandlerAdapter` for an echo server, write the three methods that stop the reads while the channel is not writable and start them again. Then give the two default water marks.",
  "answer": {"lang": "java", "src": DRILL_J, "alt": {"lang": "kotlin", "src": DRILL_K}}
 },
 "recap": [
  "Frame before you decode. `LengthFieldBasedFrameDecoder(max, offset, length, adjustment, strip)` gives complete frames and refuses a frame above `max`.",
  "In a decoder of your own, return while a frame is not complete, and read the length at `readerIndex()`. A read at index 0 damaged a letter in `HandMadeDecoderDemo`.",
  "A `ByteBuf` has a reader index, a writer index and a reference count. The last handler that uses it releases it.",
  "A leak throws nothing. Run tests at `PARANOID` with a leak listener and a loop with `System.gc()`, and assert `refCnt() == 0` too.",
  "`write` puts bytes in a queue with no limit. Check `isWritable()` after each read, and stop the reads with `setAutoRead(false)`.",
  "Close in a listener of the last write. A direct `close()` gave the client 327,212 of 4,194,304 bytes."
 ],
 "quiz": [
  {"q": "`LengthFieldBasedFrameDecoder(1024, 0, 4, 0, 4)` got the bytes `00 00 00 03 01 41`. What does it pass to the next handler?",
   "options": ["Nothing: the length says that 3 bytes follow, and only 2 arrived", "`01 41`", "All six bytes", "It throws, because the frame is shorter than 1024"],
   "answer": 0,
   "why": "The length field says 3 bytes, and only `01 41` are there. The decoder keeps them and waits for one more byte, as `CodecDemo` did for the piece [3,9). The number 1024 is a maximum and not a necessary size."},
  {"q": "A handler extends `SimpleChannelInboundHandler<ByteBuf>`. In `channelRead0`, it calls `ctx.fireChannelRead(msg)` to pass the buffer on. What is the result?",
   "options": ["It is correct: the next handler owns the buffer", "The base class releases the buffer after `channelRead0`, so the next handler holds a buffer with the count 0", "Netty copies the buffer for the next handler", "The buffer leaks"],
   "answer": 1,
   "why": "`SimpleChannelInboundHandler` releases the message after `channelRead0` returns. In `OwnershipDemo`, the next handler got `IllegalReferenceCountException` when it used the buffer. Call `ReferenceCountUtil.retain(msg)` before you pass it on, or extend `ChannelInboundHandlerAdapter`."},
  {"q": "Your pipeline tests run at `PARANOID` and report no leak. What do you know?",
   "options": ["The code has no leak", "The level `SIMPLE` finds more leaks", "The allocator is not pooled", "No tracked buffer of these tests was collected with a count above 0. A path that no test runs is not checked"],
   "answer": 3,
   "why": "The detector sees only buffers that the tests allocated and that the garbage collector removed in the run. A leak on an error path with no test gives no report. `PARANOID` tracks each buffer, and `SIMPLE` tracks a sample."},
  {"q": "A handler writes its replies from a pool of its own. On which thread does Netty call `channelWritabilityChanged` for that channel?",
   "options": ["On the event loop of the channel", "On a Netty IO thread from a second pool", "On the pool thread that called `write`", "On a thread that is free at that moment"],
   "answer": 0,
   "why": "A channel stays on one event loop, and each event of the channel runs on that thread. A write on a different thread becomes a task in the queue of that loop, so the outbound buffer changes only on the loop thread.",
   "from": "io-03"},
  {"q": "A relay reads messages from many parcel lockers and sends them to one slow central server on one Netty channel. `isWritable()` of that channel becomes false. What does the relay do?",
   "options": ["It continues to write: Netty keeps the bytes", "It closes the central channel and connects again", "It sets auto-read off on the locker channels until the central channel is writable again", "It calls `Thread.sleep` in the handler until the channel is writable"],
   "answer": 2,
   "why": "Stop the reads from the producers, so that the bytes wait in the kernel and not in your memory. More writes make the outbound buffer larger: 7.8 MB in `BackpressureDemo`. A sleep blocks the event loop for each other channel of that loop."}
 ],
 "flashcards": [
  {"front": "What do the arguments of `LengthFieldBasedFrameDecoder(1024, 0, 4, 0, 4)` mean?", "back": "A frame of 1,024 bytes at the most. The length field starts at byte 0 and has 4 bytes. Adjustment 0. Remove the first 4 bytes before the frame goes on."},
  {"front": "Why `in.getInt(in.readerIndex())` and not `in.getInt(0)` in a decoder?", "back": "The buffer of the decoder can hold used bytes before the reader index. With `getInt(0)`, `HandMadeDecoderDemo` read the length of the letter before and cut `parcel-1` to `parcel`."},
  {"front": "Which handler releases a `ByteBuf` in a pipeline?", "back": "The last one that uses it. A handler that passes it on with `fireChannelRead` or `write` gives it away. A handler that uses it and stops there releases it."},
  {"front": "`SimpleChannelInboundHandler` or `ChannelInboundHandlerAdapter`: which one releases?", "back": "`SimpleChannelInboundHandler` releases the message after `channelRead0` returns. `ChannelInboundHandlerAdapter` releases nothing."},
  {"front": "The leak detection levels of Netty, in one line each?", "back": "`SIMPLE` (default): a sample, with a sampling interval of 128. `ADVANCED`: the same sample with access records. `PARANOID`: each buffer with records, for tests."},
  {"front": "When does `isWritable()` become false, and when true again (defaults)?", "back": "False when the outbound buffer is above the high water mark of 65,536 bytes. True again when it is below the low water mark of 32,768 bytes."},
  {"front": "How do you close a Netty channel and lose no bytes?", "back": "Close in a listener of the last write: `ctx.writeAndFlush(last).addListener(ChannelFutureListener.CLOSE)`. A `close()` directly after the flush drops the bytes that still wait."}
 ],
 "terms": [
  {"term": "Framing", "plain": "The work to find where one message ends and the next message starts in a stream of bytes."},
  {"term": "Codec", "plain": "A decoder (bytes to messages) and an encoder (messages to bytes) for one protocol."},
  {"term": "Reference count", "plain": "A number in a `ByteBuf`: `retain()` adds one, `release()` takes one away, and at 0 the memory goes back to the allocator."},
  {"term": "Leak detector", "plain": "The class `ResourceLeakDetector` of Netty. It reports a buffer that the garbage collector removed before a release."},
  {"term": "Outbound buffer", "plain": "The queue in your program where a channel keeps written messages until the socket accepts them."},
  {"term": "Water marks", "plain": "The high limit and the low limit of the outbound buffer that change `isWritable()`."},
  {"term": "Auto-read", "plain": "A setting of a channel: the event loop reads from the channel only while it is on."}
 ],
 "explain_back": {
  "prompt": "Explain why a `ByteBuf` of Netty needs `release()` when the JVM has a garbage collector. Then say how you make sure that a pipeline does not leak.",
  "answer": "Netty takes its buffers from an allocator that uses the memory again, and it must get the memory back at the moment a message is done. The garbage collector frees an object at a later time that nobody knows. So each buffer has a reference count, and the last handler that uses the buffer releases it. A handler that passes a message on gives it away. `SimpleChannelInboundHandler` and `ByteToMessageDecoder` release their input, and Netty releases a message after it wrote the bytes. To find a leak, I run the pipeline tests at `PARANOID` with a leak listener, call `System.gc()` and allocate one more buffer, and assert that no report came. I also assert `refCnt() == 0` for the buffers that I sent in."
 },
 "deeper": {
  "minutes": 10,
  "body": "The source of `ByteToMessageDecoder` explains three things that you see in a profile.\n\nThe decoder has two ways to keep the bytes. The default, `MERGE_CUMULATOR`, copies new bytes into one buffer. `COMPOSITE_CUMULATOR` adds each read to a `CompositeByteBuf` and makes no copy where that is possible. The decoder also calls `discardSomeReadBytes()` after 16 reads (`setDiscardAfterReads`), so a long connection does not keep its used bytes.\n\n`setSingleDecode(true)` makes the decoder give one message for each `channelRead`. The Javadoc says that the default is `false` because the setting has an effect on performance.\n\nOne read can hold many frames. With auto-read off, a decoder still gives each frame of the last read to the next handler. The Javadoc of [FlowControlHandler](https://github.com/netty/netty/blob/netty-4.2.20.Final/handler/src/main/java/io/netty/handler/flow/FlowControlHandler.java) says that this handler sends only one message downstream for each `read()`. Put it after the decoders when a connection must have one request in work at a time.\n\nThe allocator has a property. The migration guide of Netty 4.2 says that the adaptive allocator is the default, and that `-Dio.netty.allocator.type=pooled` selects the pooled allocator of Netty 4.1.\n\nFor a server in production, keep the level `SIMPLE`. The source says that it has a small overhead, and it still tracks one sample in an interval of 128. The wiki recommends tests at `PARANOID` and at `SIMPLE`, and a first deployment to a small part of the servers. If a leak shows there, run that part at `ADVANCED` to get the access records.\n\nWater marks count bytes, not messages. The Javadoc of `WriteBufferWaterMark` says that the size of a message comes from the `MessageSizeEstimator` of the channel. A handler that writes objects before an encoder must know that."
 },
 "sources": [
  {"title": "Reference counted objects (Netty wiki)", "url": "https://github.com/netty/netty/wiki/Reference-counted-objects"},
  {"title": "ByteToMessageDecoder (Netty 4.2.20 source and Javadoc)", "url": "https://github.com/netty/netty/blob/netty-4.2.20.Final/codec-base/src/main/java/io/netty/handler/codec/ByteToMessageDecoder.java"},
  {"title": "ResourceLeakDetector (Netty 4.2.20 source)", "url": "https://github.com/netty/netty/blob/netty-4.2.20.Final/common/src/main/java/io/netty/util/ResourceLeakDetector.java"},
  {"title": "WriteBufferWaterMark (Netty 4.2.20 source)", "url": "https://github.com/netty/netty/blob/netty-4.2.20.Final/transport/src/main/java/io/netty/channel/WriteBufferWaterMark.java"},
  {"title": "FlowControlHandler (Netty 4.2.20 source and Javadoc)", "url": "https://github.com/netty/netty/blob/netty-4.2.20.Final/handler/src/main/java/io/netty/handler/flow/FlowControlHandler.java"}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/io04_stage.py)
from io04_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/io-04.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
