"""Lesson io-02, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/io-02.py

Each number in this lesson comes from a run on the test Mac (Apple M2 Max, 12 cores, macOS 27.0.1,
OpenJDK 25.0.5). The runs are listed in brief/retrofit/io-02.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, compare, figure, sequence

lab = "labs/nio/src"
P = "java/workbench/nio/l02"
K = "kotlin/workbench/nio/l02"
read = lambda p: (ROOT / p).read_text()
demo = lambda name: f"./gradlew :nio:demo -Pmain=workbench.nio.l02.{name}"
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

serve_java = """private void serve(SelectionKey key) throws IOException {
    SocketChannel ch = (SocketChannel) key.channel();
    Conn conn = (Conn) key.attachment();
    if (key.isReadable() && ch.read(conn.buf) < 0) conn.eof = true;
    conn.buf.flip();
    if (conn.buf.hasRemaining()) ch.write(conn.buf);
    conn.buf.compact();
    boolean pending = conn.buf.position() > 0;
    if (conn.eof && !pending) { ch.close(); return; }
    int ops = 0;
    if (!conn.eof && conn.buf.hasRemaining()) ops |= SelectionKey.OP_READ;
    if (pending) ops |= SelectionKey.OP_WRITE;
    key.interestOps(ops);
}"""
serve_kotlin = """private fun serve(key: SelectionKey) {
    val ch = key.channel() as SocketChannel
    val conn = key.attachment() as Conn
    if (key.isReadable && ch.read(conn.buf) < 0) conn.eof = true
    conn.buf.flip()
    if (conn.buf.hasRemaining()) ch.write(conn.buf)
    conn.buf.compact()
    val pending = conn.buf.position() > 0
    if (conn.eof && !pending) { ch.close(); return }
    var ops = 0
    if (!conn.eof && conn.buf.hasRemaining()) ops = ops or SelectionKey.OP_READ
    if (pending) ops = ops or SelectionKey.OP_WRITE
    key.interestOps(ops)
}"""

# ------------------------------------------------------------------ part 1
has("BufferDemo", "java", "b.flip();", "b.compact();", "c.clear();")
has("BufferDemo", "kt", "b.flip()", "b.compact()", "c.clear()")
S0 = """Call `flip()` before you read from a `ByteBuffer`, and call `compact()` before you write more into it. The package `java.nio` moves each byte through a `ByteBuffer`: a block of memory of a fixed size, with three numbers.

- `capacity` is the size of the block.
- `position` is the index of the next `put` or `get`.
- `limit` is the index where a `put` or a `get` must stop.

A new buffer is in write mode: `position` is 0, and `limit` is the capacity. `BufferDemo` takes a buffer of 16 bytes through one cycle. On the test Mac, it printed:

```text
allocate(16)         pos=0  lim=16 cap=16 remaining=16
put("hello")         pos=5  lim=16 cap=16 remaining=11
flip()               pos=0  lim=5  cap=16 remaining=5
get(2) -> "he"       pos=2  lim=5  cap=16 remaining=3
compact()            pos=3  lim=16 cap=16 remaining=13
put("XY")            pos=5  lim=16 cap=16 remaining=11
flip()               pos=0  lim=5  cap=16 remaining=5
readable content: "lloXY"
```

`flip()` changes the buffer to read mode: `limit` gets the value of `position`, and `position` gets 0. A `get` then reads only the bytes that you put.

After `get(2)` took `he`, where do new bytes go? `compact()` moves the unread bytes `llo` to the front and sets `position` after them. So the content at the end is `lloXY`.

`clear()` is different. It sets the two numbers back, and it forgets the unread bytes. The demo runs the same steps with `clear()`:

```text
clear(), not compact pos=0  lim=16 cap=16 remaining=16
readable content: "XY"
```

The bytes `llo` are gone, and no call reported an error. A missing `flip()` is as silent: the demo prints `no flip(): remaining()=6, so a write sends the 6 empty bytes after your 2 bytes`. The mode of a buffer is two numbers, and the compiler does not check them.

Next action: run the box below, and write `pos` and `lim` after `compact()` before you look at the output."""

def cells(wide):
    """Three moments of one buffer of 16 bytes. One accent: the three unread bytes that compact() kept."""
    label = ("A buffer of 16 bytes at three moments. After put hello: the bytes h, e, l, l, o are in cells 0 to 4, the position is 5 "
             "and the limit is 16. After flip: the position is 0 and the limit is 5. After get 2 and compact: the unread bytes "
             "l, l, o are in cells 0 to 2, the position is 3 and the limit is 16.")
    cw, x0, W = (30, 190, 700) if wide else (20, 10, 340)
    rh = 78 if wide else 96
    s = Svg(W, 3 * rh + 4, label)
    rows = [('put("hello")', "hello", 5, 16, False), ("flip()", "hello", 0, 5, False), ("get(2), compact()", "llo", 3, 16, True)]
    for r, (name, data, pos, lim, acc) in enumerate(rows):
        y = r * rh + (8 if wide else 26)
        if wide:
            s.text(10, y + 21, name, "lbl", "start")
        else:
            s.text(10, y - 8, name, "lbl", "start")
        if acc:
            s.rect(x0, y, cw * len(data), 30, "card acc", rx=3)
        for i in range(16):
            if not (acc and i < len(data)):
                s.rect(x0 + i * cw, y, cw, 30, "card sky" if i < len(data) else "card stone", rx=3)
            if i < len(data):
                s.text(x0 + i * cw + cw / 2, y + 20, data[i], "lbl on-acc" if acc else "lbl")
        for word, idx in (("pos", pos), ("lim", lim)):
            x = x0 + idx * cw
            s.line(x, y + 32, x, y + 40, "ln")
            t = f"{word} = {idx}"
            anchor = "start" if idx == 0 else "end" if idx == 16 else "middle"
            s.text(x, y + 55, t, "cap sm", anchor)
    return s.svg()

FIG0 = figure("compact() keeps the unread bytes llo at the front, and the position moves to 3",
              "One buffer of 16 bytes at three moments of `BufferDemo`. The marks show the position and the limit.",
              cells(True), cells(False),
              "The values of `pos` and `lim` are from the output of `BufferDemo` on the test Mac. With `clear()` in the place of `compact()`, the position is 0 and the bytes `llo` are lost.")

# ------------------------------------------------------------------ part 2
has("PartialDemo", "java", "ch.configureBlocking(false);", "client.shutdownOutput();")
has("PartialDemo", "kt", "ch.configureBlocking(false)", "client.shutdownOutput()")
S1 = """Do not expect that one call moves all your bytes. A non-blocking `read` or `write` moves only the bytes that the kernel buffers allow now, and then it returns.

A channel is the `java.nio` handle for a thing that bytes move through, for example a socket. `configureBlocking(false)` puts a `SocketChannel` in non-blocking mode. The kernel keeps two buffers for each socket. The receive buffer holds the bytes that arrived, and the send buffer holds the bytes that wait to go out. A `read` and a `write` only copy between your `ByteBuffer` and these two buffers.

`PartialDemo` shows each case on one connection. On the test Mac, three runs printed the same lines:

```text
read, and the client sent nothing     -> 0
the client sent 2 lines in 2 writes   -> one read of 18 bytes
the client sent 1 line in 3 writes    -> three reads of 4 4 3 bytes
write of 1,048,576 bytes            -> sent 8,192
16 more writes, the client reads nothing -> sent 122,880, and the last write sent 0
bytes that stay in your buffer        -> 917,504
write after the client read 65,536    -> sent 8,192
read after the client closed its side -> -1
```

Read the output as four rules:

- A `read` with no bytes returns 0. It does not wait.
- One `read` is not one message. Two lines came in one read, and one line came in three reads.
- A `write` can send a part of the buffer, or nothing. Of 1,048,576 bytes, the kernel took 131,072, and then a write returned 0.
- A `read` returns -1 after the client closed its side.

A write that sends only a part of the buffer is a partial write. The Javadoc of `WritableByteChannel` gives the reason. In non-blocking mode, a socket channel writes no more bytes than the free space in the output buffer of the socket.

Two things follow for a server. It needs a buffer for each connection, for the bytes that did not go out. It also needs framing: a rule that says where a message ends, such as a newline or a length before the message. The lessons on Netty use framing.

Next action: run the box below, and find the write that sent 0 bytes."""

rows1 = [("The first write sent", 8_192, "8,192", "mint"), ("16 more writes sent", 122_880, "122,880", "mint"),
         ("Stay in your buffer", 917_504, "917,504", "sky")]
aria1 = ("Bars: one buffer of 1,048,576 bytes and a client that does not read. The first write sent 8,192 bytes. "
         "16 more writes sent 122,880 bytes. 917,504 bytes stay in the buffer of the program.")
FIG1 = figure("Of 1,048,576 bytes, the kernel took 131,072, and 917,504 stayed in the buffer of the program",
              "Bytes of one buffer of 1,048,576 bytes that a server writes to a client that does not read.",
              bars(rows1, 1_048_576, aria1, accent=2), bars(rows1, 1_048_576, aria1, accent=2, wide=False),
              "`PartialDemo` on the test Mac, the same numbers in three runs. The server socket has a send buffer of 8 KiB, and the last write returned 0.")

# ------------------------------------------------------------------ part 3 (the video is on this part)
LOOP_J = '''while (true) {
    selector.select();                                  // waits until a channel is ready
    Iterator<SelectionKey> it = selector.selectedKeys().iterator();
    while (it.hasNext()) {
        SelectionKey key = it.next();
        it.remove();                                    // the selector does not remove a handled key
        if (key.isAcceptable()) {
            SocketChannel ch = server.accept();
            ch.configureBlocking(false);
            ch.register(selector, SelectionKey.OP_READ, new Conn());
        } else {
            serve(key);                                 // read, write, set the interest set
        }
    }
}'''
LOOP_K = '''while (true) {
    selector.select()                                   // waits until a channel is ready
    val it = selector.selectedKeys().iterator()
    while (it.hasNext()) {
        val key = it.next()
        it.remove()                                     // the selector does not remove a handled key
        if (key.isAcceptable) {
            val ch = server.accept()
            ch.configureBlocking(false)
            ch.register(selector, SelectionKey.OP_READ, Conn())
        } else {
            serve(key)                                  // read, write, set the interest set
        }
    }
}'''
has("EchoLoopDemo", "java", "it.remove();", "ch.register(selector, SelectionKey.OP_READ, new Conn());", "serve(key);")
has("EchoLoopDemo", "kt", "it.remove()", "ch.register(selector, SelectionKey.OP_READ, Conn())", "serve(key)")
S2 = f"""Let one thread ask a `Selector` which channels are ready, and remove each key that you handle. The selector does not remove a key for you.

A `Selector` watches many channels. You register a channel with an interest set, the events that you want:

- `OP_ACCEPT`: a new client waits.
- `OP_READ`: bytes arrived.
- `OP_WRITE`: the send buffer has room.

Each registration is a `SelectionKey`. The key holds the interest set, the ready set that the selector fills, and an attachment. The attachment is one object of yours, for the state of the connection. This is the loop of the thread:

{pair(LOOP_J, LOOP_K)}

`select()` waits until one channel or more is ready. `selectedKeys()` is the set of the keys that are ready. An accept key means a new client: accept the channel, make it non-blocking, and register it with a new `Conn` object. For each other key, `serve` reads and writes.

Why `it.remove()`? The Javadoc of `Selector` says that a selection operation adds keys to the selected-key set. Only your code removes them. `StaleKeyDemo` sends one message of 6 bytes and runs the loop for 300 ms. On the test Mac, three runs printed:

```text
remove handled keys=true  loops=7, handled as readable 1 times, bytes read 6
remove handled keys=false loops=7, handled as readable 7 times, bytes read 6
accept key not removed: isAcceptable()=true, first accept() -> a channel, second accept() -> null
```

With no `remove`, the loop handled the one message in each of its 7 passes, and 6 reads found no bytes. For an accept key the result is worse: the second `accept()` returned `null`, and the loop above then calls `configureBlocking` on `null`.

One thread owns a selector. The Javadoc says that a selector is safe for use by many threads, and that its selected-key set is not. So the thread of the loop does all the work for its channels. Netty names this thread an event loop.

Next action: run the box below, and write the two counts that you expect before the run."""

def keys(wide):
    label = ("Three parties talk in turns: the event loop, the Selector and the channel. The event loop calls select and waits. 6 bytes arrive at the channel. The Selector adds "
             "the key of the channel to the selected-key set, and select returns. The event loop reads the 6 bytes from the channel. Then the event loop calls it.remove: only "
             "your code removes the key from the set.")
    return sequence(label, [("Event loop", "sky"), ("Selector", "lilac"), ("Channel", "stone")],
                    [("call", 0, 1, ("select() waits", "select()")), ("call", 2, 1, ("6 bytes arrive", "6 bytes")), ("note", 1, "adds the key", "lilac"),
                     ("reply", 1, 0, ("select() returns", "returns")), ("call", 0, 2, ("read: 6 bytes", "read: 6 bytes")), ("call*", 0, 1, "it.remove()")], wide)

FIG2 = figure("The selector adds a key, and only your code removes it",
              "One message of 6 bytes in the loop of `StaleKeyDemo`, from the top to the bottom. A solid line is a call or an arrival, and the dashed line is the return of `select()`.",
              keys(True), keys(False),
              "Three runs on the test Mac. With `it.remove()`, the loop handled the key 1 time. With no `it.remove()`, it handled the key in each of its 7 passes, and 6 reads found no bytes.")

# ------------------------------------------------------------------ part 4
S3 = f"""Ask for `OP_WRITE` only while you have bytes to send. A socket is writable while its send buffer has room, and that is almost always.

A selector reports a channel in each `select()` while the channel is ready. This is level-triggered readiness: the selector reports a state and not a change. For a read, that is safe, because bytes that you did not read are reported again. For a write, it is a trap. An idle socket is writable, so a loop with `OP_WRITE` in each interest set never waits.

`SpinDemo` counts the returns of `select()` on one idle connection for 300 ms. On the test Mac, one run printed:

```text
Selector implementation: sun.nio.ch.KQueueSelectorImpl
idle 300 ms, interest OP_READ           : 0 wakeups, 0 ms of processor time
idle 300 ms, interest OP_READ | OP_WRITE: 867,090 wakeups, 299 ms of processor time
```

No client sent a byte. With `OP_WRITE`, the loop used 299 ms of processor time in 300 ms, which is one full core. In six runs, the count was 583,497 to 869,556 wakeups, and the processor time was 230 to 299 ms. These numbers change with the load of the computer.

On a server, this bug shows as one busy core with no traffic.

The fix has two steps. Register a new channel for `OP_READ` only. Then set the interest set again after each write:

{pair('''boolean pending = conn.buf.position() > 0;   // after compact(): bytes that did not go out
key.interestOps(pending ? SelectionKey.OP_READ | SelectionKey.OP_WRITE : SelectionKey.OP_READ);''', '''val pending = conn.buf.position() > 0        // after compact(): bytes that did not go out
key.interestOps(if (pending) SelectionKey.OP_READ or SelectionKey.OP_WRITE else SelectionKey.OP_READ)''')}

`OP_WRITE` is on only between a partial write and the write that sends the rest.

Next action: run the box below, and write the two wakeup counts that you expect before the run."""

def spin(wide):
    label = ("The same loop on the same idle socket with two interest sets. With OP_READ: no bytes came, so select waits for the full 300 milliseconds, in turns of 50 milliseconds, and the loop has 0 wakeups. "
             "With OP_READ and OP_WRITE: the send buffer has room, so select returns at once. The loop has nothing to send and calls select again at once: 867,090 wakeups "
             "in 300 milliseconds.")
    def draw(cards, back):
        def d(s, x, y):
            for i, (t, sub, hue) in enumerate(cards):
                s.card(x, y + i * 72, 214, 48, t, hue, sub=sub)
            if back:
                s.line(x + 107, y + 51, x + 107, y + 68, "ln", True).line(x + 107, y + 123, x + 107, y + 140, "ln", True)
                s.line(x + 217, y + 168, x + 267, y + 168, "ln").line(x + 267, y + 168, x + 267, y + 150, "ln")
                s.line(x + 267, y + 114, x + 267, y + 96, "ln").line(x + 267, y + 96, x + 219, y + 96, "ln", True)
                s.card(x + 222, y + 117, 90, 30, "at once", "acc")
            else:
                s.card(x + 222, y + 117, 98, 30, "no event", "ghost")
        return d
    a = [("An idle socket", "no bytes came", "stone"), ("select()", "waits 300 ms", "mint"), ("The loop", "0 wakeups", "sky")]
    b = [("An idle socket", "the send buffer has room", "stone"), ("select()", "returns, and does not wait", "stone"), ("The loop", "867,090 wakeups", "sky")]
    return compare(label, 194, ("OP_READ", draw(a, False)), ("OP_READ | OP_WRITE", draw(b, True)), wide)

FIG3 = figure("With OP_WRITE on an idle socket, select() never waits",
              "The same loop and the same idle socket for 300 ms, with two interest sets. An arrow is the next step of the loop.",
              spin(True), spin(False),
              "One run of `SpinDemo` on the test Mac: 0 ms of processor time with `OP_READ`, and 299 ms with `OP_WRITE`. The demo calls `select(50)`, so the wait of 300 ms is in turns of 50 ms. In six runs, the second count was 583,497 to 869,556.")

# ------------------------------------------------------------------ part 5
has("EchoLoopDemo", "java", "conn.buf.flip();", "else conn.buf.compact();", "boolean pending = conn.buf.position() > 0;")
has("EchoLoopDemo", "kt", "conn.buf.flip()", "else conn.buf.compact()", "val pending = conn.buf.position() > 0")
S4 = f"""Call `compact()` after each write, so that the bytes that did not go out stay in the buffer. This is the middle of `serve` for one ready key:

{pair('''int n = ch.read(buf);    // 1. add the new bytes; n can be 0, and -1 is the end
buf.flip();              // 2. read mode: the bytes that we hold
ch.write(buf);           // 3. send the bytes that the kernel accepts
buf.compact();           // 4. the rest moves to the front; write mode again''', '''val n = ch.read(buf)     // 1. add the new bytes; n can be 0, and -1 is the end
buf.flip()               // 2. read mode: the bytes that we hold
ch.write(buf)            // 3. send the bytes that the kernel accepts
buf.compact()            // 4. the rest moves to the front; write mode again''')}

After step 4, `buf.position()` is the number of bytes that wait. If it is above 0, the interest set gets `OP_WRITE`, and the selector reports the key when the send buffer has room again.

`EchoLoopDemo` is an echo server with this step and with counters. A client sends 4 MiB (4,194,304 bytes) and reads the echo. On the test Mac, the correct version and a version with `clear()` in step 4 printed:

```text
correct     : 4,194,304 of 4,194,304 bytes came back. 1,011 selects, 1,009 partial writes, OP_WRITE on after 1,009 passes, OP_READ off after 497 passes
clear       : 81,060 of 4,194,304 bytes came back (not the same bytes). 261 selects, 258 partial writes, OP_WRITE on after 0 passes, OP_READ off after 0 passes
```

Almost each write was a partial write: 1,009 in 1,011 passes. With `compact()`, each byte came back. With `clear()`, 81,060 bytes came back, and the server threw no exception. In seven runs with `clear()`, 65,536 to 90,112 bytes came back.

Why do so many writes stay partial? The demo gives the server socket a send buffer of 8 KiB, and one read can bring 16 KiB. A real server has larger buffers and fewer partial writes. It still has them when a client reads slowly, so the code must be the same.

Next action: run the box below, and compare the bytes that came back for each version."""

def turn(wide):
    """One buffer in five stages. The filled part is the bytes that the buffer holds."""
    label = ("One buffer in five stages. 1: read adds bytes. 2: flip changes the buffer to read mode, with the same bytes. 3: write sends the front part, and the rest stays. "
             "4: compact moves the rest to the front. 5: the position is above 0, so the interest set gets OP_WRITE, and select brings the loop back for the rest.")
    steps = [("1 read", "adds bytes", 0, .8, "stone"), ("2 flip()", "read mode", 0, .8, "stone"), ("3 write", "sends a part", .5, .8, "stone"),
             ("4 compact()", "rest to the front", 0, .3, "acc"), ("5 OP_WRITE on", "the rest waits", 0, .3, "stone")]
    if wide:
        s, w = Svg(700, 142, label), 127
        for i, (t, sub, a, b, hue) in enumerate(steps):
            x = 5 + i * 140.75
            s.card(x, 4, w, 34, t, hue)
            s.rect(x, 48, w, 26, "card ghost", rx=3).rect(x + w * a, 48, w * (b - a), 26, "bar lilac", rx=3)
            s.text(x + w / 2, 94, sub, "cap sm")
            if i:
                s.line(x - 12, 21, x - 2, 21, "ln", True)
        s.line(632, 102, 632, 124, "ln").line(632, 124, 466, 124, "ln").line(234, 124, 68, 124, "ln").line(68, 124, 68, 102, "ln", True)
        s.text(350, 128, "select() reports room: the next pass", "cap sm mute")
        return s.svg()
    s = Svg(340, 5 * 62 + 22, label)
    for i, (t, sub, a, b, hue) in enumerate(steps):
        y = 4 + i * 62
        s.card(34, y, 136, 40, t, hue)
        s.rect(186, y, 144, 20, "card ghost", rx=3).rect(186 + 144 * a, y, 144 * (b - a), 20, "bar lilac", rx=3)
        s.text(258, y + 37, sub, "cap sm")
        if i:
            s.line(102, y - 19, 102, y - 4, "ln", True)
    s.line(31, 272, 14, 272, "ln").line(14, 272, 14, 24, "ln").line(14, 24, 30, 24, "ln", True)
    s.text(170, 322, "select() reports room: the next pass", "cap sm mute")
    return s.svg()

FIG4 = figure("compact() keeps the bytes that a write did not send, and OP_WRITE brings the loop back for them",
              "One buffer in one pass of the loop. The filled part is the bytes that the buffer holds.",
              turn(True), turn(False),
              "`EchoLoopDemo` on the test Mac: 1,009 of 1,011 passes had a partial write. With `clear()` in step 4, 81,060 of 4,194,304 bytes came back, and 65,536 to 90,112 in seven runs.")

# ------------------------------------------------------------------ part 6
has("EchoLoopDemo", "java", "if (!conn.eof && conn.buf.hasRemaining()) ops |= SelectionKey.OP_READ;")
has("EchoLoopDemo", "kt", "if (!conn.eof && conn.buf.hasRemaining()) ops = ops or SelectionKey.OP_READ")
S5 = f"""When your buffer is full, take `OP_READ` out of the interest set. Then the server reads no bytes that it cannot keep.

{pair('''int ops = 0;
if (!conn.eof && conn.buf.hasRemaining()) ops |= SelectionKey.OP_READ;   // room in the buffer: read
if (pending) ops |= SelectionKey.OP_WRITE;                                // bytes wait: write
key.interestOps(ops);''', '''var ops = 0
if (!conn.eof && conn.buf.hasRemaining()) ops = ops or SelectionKey.OP_READ   // room in the buffer: read
if (pending) ops = ops or SelectionKey.OP_WRITE                                // bytes wait: write
key.interestOps(ops)''')}

Why is the first `if` necessary? The buffer of a connection in `EchoLoopDemo` has 16 KiB. The bytes come in faster than they go out, so the buffer fills. A full buffer with `OP_READ` on gives a second spin: the socket is readable, the read has no room, and `select()` returns again at once.

With `OP_READ` off, the bytes of the sender stay in the receive buffer of the kernel. When that buffer is full too, the sender gets no room for its next write. `PartialDemo` showed this from the side of the writer: a write returned 0. The chain has a name, backpressure: a slow receiver makes the sender slow.

In the run of `EchoLoopDemo` above, the server took `OP_READ` off after 497 of its 1,011 passes, and each byte came back. In seven runs, the count was 398 to 504 passes.

Backpressure protects the memory of the server: each connection has one buffer of a fixed size. It does not make a slow client faster. The data waits at the sender.

Next action: do the box below, and write the count that you expect for a client that does not sleep."""

def chain(wide):
    label = ("Flow of bytes through five boxes, from the sender to a slow client. The sender: its write gets no room. "
             "The receive buffer of the kernel: full. Your buffer of 16 KiB: full, so the server takes OP_READ off. "
             "The send buffer of the kernel: full. The client: it reads slowly.")
    boxes = [("sender", "write gets 0", "peach"), ("kernel", "receive: full", "stone"),
             ("your buffer", "OP_READ off", "acc"), ("kernel", "send: full", "stone"), ("client", "reads slowly", "peach")]
    if wide:
        s = Svg(700, 66, label)
        w, gap = 123.6, 20
        for i, (t, sub, hue) in enumerate(boxes):
            x = 1 + i * (w + gap)          # 1 unit for the outline
            s.card(x, 10, w, 46, t, hue, sub=sub)
            if i < 4:
                s.line(x + w + 1, 33, x + w + gap - 2, 33, "ln", head=True)
        return s.svg()
    s = Svg(340, 5 * 46 + 4 * 26 + 12, label)
    for i, (t, sub, hue) in enumerate(boxes):
        y = 6 + i * 72
        s.card(80, y, 180, 46, t, hue, sub=sub)
        if i < 4:
            s.line(170, y + 48, 170, y + 68, "ln", head=True)
    return s.svg()

FIG5 = figure("A full buffer with OP_READ off holds the bytes back to the sender",
              "The path of the bytes of one connection, from the sender to a client that reads slowly. Each arrow is the direction of the bytes.",
              chain(True), chain(False),
              "In one run of `EchoLoopDemo` on the test Mac, the server took `OP_READ` off after 497 of 1,011 passes, and all 4,194,304 bytes came back.")

# ------------------------------------------------------------------ part 7
has("EchoLoopDemo", "java", "if (key.isReadable() && ch.read(conn.buf) < 0) conn.eof = true;", "ch.close();")
has("EchoLoopDemo", "kt", "if (key.isReadable && ch.read(conn.buf) < 0) conn.eof = true", "ch.close()")
S6 = f"""Close a channel only after `read` returned -1 and the buffer is empty. A client can close only its sending side with `shutdownOutput()`. This is a half-close: the client sends no more bytes, and it still reads.

The server then gets -1 from `read`. The value -1 is the end of the stream, in short EOF. The client still waits for the rest of its echo, so the server must not close at that moment:

{pair('''if (key.isReadable() && ch.read(conn.buf) < 0) conn.eof = true;   // record the EOF
// ... flip, write, compact ...
if (conn.eof && !pending) { ch.close(); return; }                 // close when no bytes wait''', '''if (key.isReadable && ch.read(conn.buf) < 0) conn.eof = true      // record the EOF
// ... flip, write, compact ...
if (conn.eof && !pending) { ch.close(); return }                  // close when no bytes wait''')}

After the EOF, the interest set has no `OP_READ`. The server only writes until `pending` is false, and then it closes.

The third version of `EchoLoopDemo` closes at the EOF, with bytes in the buffer. On the test Mac, it printed:

```text
close-at-eof: 4,186,112 of 4,194,304 bytes came back. 1,023 selects, 1,022 partial writes, OP_WRITE on after 1,021 passes, OP_READ off after 510 passes
```

The client lost the last 8,192 bytes. Ten runs of ten lost the same number of bytes, and the server reported no error in any run.

This bug is hard to find in a test with small messages: a small echo is out of the buffer before the EOF arrives. The lab test `flushesBeforeClosing` sends 1 MiB and reads slowly to make the case occur.

Next action: run the box below, and calculate the bytes that the client lost."""

def half(wide):
    label = ("The client and the server talk in turns. The client calls shutdownOutput. The server reads minus 1, the EOF: a close at this point loses the last 8,192 bytes. "
             "The server sends the bytes that wait in its buffer. The buffer is empty. Only then the server closes the channel.")
    return sequence(label, [("The client", "stone"), ("The server", "sky")],
                    [("call", 0, 1, "shutdownOutput()"), ("note", 1, "read() returns -1", "bad", ("a close here loses 8,192 bytes", "a close here: 8,192 lost")),
                     ("call", 1, 0, "the bytes that wait"), ("note", 1, "the buffer is empty", "mint"), ("call*", 1, 0, "close()")], wide)

FIG6 = figure("After the EOF, the server sends the last bytes, and only then it closes",
              "The end of one connection, from the top to the bottom. The client closed its sending side, and it still reads.",
              half(True), half(False),
              "`EchoLoopDemo` on the test Mac, with 4,194,304 bytes. The version `close-at-eof` lost the last 8,192 bytes in ten runs of ten. The version `correct` lost 0.")

# ------------------------------------------------------------------ the record
L = {
 "id": "io-02",
 "format": 2,
 "title": "NIO: buffers, channels and selectors",
 "minutes": 65,
 "goal": "By the end, you can write an NIO server on one thread that keeps the bytes of a partial write. The server closes a channel only when its buffer is empty. You can explain why `OP_WRITE` on an idle connection makes the loop spin.",
 "before": [
  {"id": "io-01", "idea": "An event loop is one thread that asks the kernel which sockets are ready, and it must never block."},
  {"id": "conc-01", "idea": "A thread is one path of work in a program."}
 ],
 "warmup": {
  "q": "An NIO server registers each connection for `OP_READ | OP_WRITE`. One client connects and sends nothing. How many times does `select()` return in the next 300 ms?",
  "options": ["0 times: no byte arrived", "1 time: the socket became writable one time", "About 6 times: one time for each time limit of 50 ms", "Hundreds of thousands of times"],
  "answer": 3,
  "why": "On the test Mac, `SpinDemo` counted 0 wakeups with `OP_READ` and 583,497 to 869,556 wakeups in 300 ms with `OP_WRITE` added. A socket with room in its send buffer is writable, and the selector reports a ready channel in each `select()`. Your count will be different."
 },
 "sections": [
  {"h": "A ByteBuffer has a position and a limit", "body": S0, "figure": FIG0,
   "try": {"title": "Follow the position and the limit", "minutes": 3,
    "steps": ["Open `BufferDemo` in the labs project. Write `pos` and `lim` after `compact()` on paper.",
              "Run the command of the box from the `labs` folder, and compare.",
              "Find the two lines for `clear()` in the output, and write which bytes are lost."],
    "code": jv("BufferDemo"),
    "expect": "After `compact()`, the demo prints `pos=3  lim=16`, and the content at the end is `lloXY`. After `clear()`, it prints `pos=0  lim=16`, and the content is `XY`: the unread bytes `llo` are lost. The last two lines show a heap buffer and a direct buffer. \"Go deeper\" explains the difference."}},
  {"h": "A non-blocking call moves only the bytes that fit", "body": S1, "figure": FIG1,
   "refs": [{"title": "WritableByteChannel (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/nio/channels/WritableByteChannel.html", "kind": "docs"}],
   "try": {"title": "Find the write that sent nothing", "minutes": 3,
    "steps": ["Read `PartialDemo`, and write what you expect from a read on a socket with no bytes.",
              "Run the command of the box, and compare the first line.",
              "Add the bytes of the first write and of the 16 more writes."],
    "code": jv("PartialDemo"),
    "expect": "The first read returns 0. On the test Mac, the first write sent 8,192 bytes and the 16 more writes sent 122,880 bytes. That is 131,072 bytes in total, and 917,504 stayed in the buffer. Then a write sent 0. Your byte counts can be different, because the buffers of the kernel have other sizes on another computer."}},
  {"h": "A Selector tells one thread which channels are ready", "body": S2, "figure": FIG2,
   "refs": [{"title": "Selector (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/nio/channels/Selector.html", "kind": "docs"}],
   "try": {"title": "Leave a handled key in the set", "minutes": 3,
    "steps": ["Open `StaleKeyDemo`. A client sends one message of 6 bytes, and the loop runs for 300 ms.",
              "Write how many times each version handles the channel as readable.",
              "Run the command of the box, and read the three lines."],
    "code": jv("StaleKeyDemo"),
    "expect": "With `it.remove()`: handled 1 time, 6 bytes read. With no `it.remove()`: handled 7 times in 7 passes, and still 6 bytes in total. The key stayed in the selected set, and `isReadable()` gave the old answer. The third line shows the accept key: the second `accept()` returned `null`."}},
  {"h": "OP_WRITE on an idle socket makes the loop spin", "body": S3, "figure": FIG3,
   "try": {"title": "Count the wakeups of an idle connection", "minutes": 3,
    "steps": ["Write the wakeup count that you expect for each of the two interest sets.",
              "Run the command of the box, and read the three lines.",
              "Run it two more times, and write the range of the second count."],
    "code": jv("SpinDemo"),
    "expect": "The first count is 0, with 0 or 1 ms of processor time. On the test Mac, the second count was 583,497 to 869,556 in six runs, with 230 to 299 ms of processor time. On Linux, the first line names an epoll selector. This lesson has no run on Linux."}},
  {"h": "Keep the bytes that a write did not send", "body": S4, "figure": FIG4,
   "try": {"title": "Lose bytes with clear()", "minutes": 4,
    "steps": ["Open `EchoLoopDemo`, and find the line with `clear()` in `serve`.",
              "Run the command of the box. It runs the three versions in sequence.",
              "Add `-Pargs=clear` to the command, and run it three times."],
    "code": jv("EchoLoopDemo"),
    "expect": "The version `correct` returns 4,194,304 of 4,194,304 bytes. The version `clear` returns a small part, and the number changes between runs: 65,536 to 90,112 bytes in seven runs on the test Mac. The third version is for the last part of this lesson."}},
  {"h": "A full buffer stops the reads", "body": S5, "figure": FIG5,
   "try": {"title": "Make the client fast", "minutes": 3,
    "steps": ["In the output of the last box, find `OP_READ off after` for the version `correct`.",
              "The client sleeps 1 ms after each read. Write the count that you expect with no sleep.",
              "Run the command of the box. The argument `fast` removes the sleep."],
    "code": {"lang": "bash", "title": "terminal", "src": "./gradlew :nio:demo -Pmain=workbench.nio.l02.EchoLoopDemo -Pargs='correct fast'\n"},
    "expect": "The count stays in the same range. On the test Mac, three runs with `fast` printed `OP_READ off after` 454, 495 and 498 passes. Seven runs with the sleep printed 398 to 504. A probable cause: the send buffer of 8 KiB limits each write, so the buffer of 16 KiB fills with a fast client too."}},
  {"h": "Close only when the buffer is empty", "body": S6, "figure": FIG6,
   "try": {"title": "Close too early", "minutes": 2,
    "steps": ["Run the command of the box three times.",
              "For each run, subtract the bytes that came back from 4,194,304."],
    "code": {"lang": "bash", "title": "terminal", "src": "./gradlew :nio:demo -Pmain=workbench.nio.l02.EchoLoopDemo -Pargs=close-at-eof\n"},
    "expect": "On the test Mac, each run printed `4,186,112 of 4,194,304 bytes came back`: the client lost 8,192 bytes. The server closed the channel at the EOF, and its buffer still held bytes."}}
 ],
 "analogy": "A post office has a wall of boxes with a light on each box, and one clerk. The selector is the wall: the clerk asks which lights are on and serves only those boxes. A `ByteBuffer` is the tray behind a box, with a mark for the next free slot. The selected-key set is the list of boxes with a light, and nobody removes a box from that list for the clerk. The picture breaks at the letters: a letter arrives complete, and the bytes of a socket arrive in the pieces that the network made.",
 "in_your_world": "You meet these rules below each event-loop server: Netty, Vert.x, Jetty, and the HTTP client of the JDK. You do not write `flip()` and `interestOps` there, and the library keeps the same rules for you. You meet the rules directly in a custom protocol server, a proxy, or an old code base on `java.nio`. In a review of such code, search for `OP_WRITE` and for `clear()`, and find the line that turns `OP_WRITE` off.",
 "mistake": "The usual mistake is to register each channel for `OP_READ | OP_WRITE`, so that the server can write at any time. The server passes each test, and in production one core is busy with no traffic. On the test Mac, one idle connection woke the loop more than 580,000 times in 300 ms. Register `OP_READ` only. Add `OP_WRITE` after a partial write, and remove it when the buffer is empty.",
 "compare": {
  "title": "The serve step in Java and Kotlin",
  "java": {"title": "serve, Java", "src": serve_java},
  "kotlin": {"title": "serve, Kotlin", "src": serve_kotlin},
  "note": "The two versions call the same JDK classes, so they have the same partial writes and the same selector. Kotlin has no `|=` for bit flags: write `ops = ops or SelectionKey.OP_READ`. Kotlin reads `isReadable()` as a property (`key.isReadable`), and the attachment has the type `Any?`, so you cast it with `as Conn`. The mode of a buffer is two numbers at run time. Neither compiler stops a write from a buffer that is in write mode."
 },
 "worked": {
  "title": "Follow one connection through a partial write",
  "steps": [
   {"say": "This example uses numbers by hand, not a run. The client sends 20 KiB and reads slowly. The buffer of the connection has 16 KiB. First `select()`: the key is readable. The server reads 16 KiB and flips, and the kernel accepts only 6 KiB of the write. Calculate `pos` after `compact()` before you read the block.",
    "code": "read 16384      -> pos=16384 lim=16384   (the buffer is full)\nflip()          -> pos=0     lim=16384\nwrite -> 6144   -> pos=6144  lim=16384   (10240 bytes did not go)\ncompact()       -> pos=10240 lim=16384   (pending: 10240, room: 6144)\ninterest        =  OP_READ | OP_WRITE",
    "lang": "text"},
   {"say": "Second `select()`: the key is readable (the other 4 KiB arrived) and writable (the client read some bytes). The server adds 4 KiB after the pending bytes. Then it sends all the bytes that it holds.",
    "code": "read 4096       -> pos=14336 lim=16384\nflip()          -> pos=0     lim=14336\nwrite -> 14336  -> pos=14336 lim=14336   (all sent)\ncompact()       -> pos=0     lim=16384   (pending: 0)\ninterest        =  OP_READ               (no OP_WRITE: no bytes wait)",
    "lang": "text"},
   {"say": "Now the client closes its sending side while the server still holds bytes. `read` returns -1, so the server stops the reads and keeps `OP_WRITE` until the buffer is empty. It closes in the pass where `pending` is false.",
    "code": "// 1. record the EOF, and do not close\nif (key.isReadable() && ch.read(conn.buf) < 0) conn.eof = true;\n// 2. send the bytes that the kernel accepts, keep the rest\nconn.buf.flip();\nif (conn.buf.hasRemaining()) ch.write(conn.buf);\nconn.buf.compact();\n// 3. close when the buffer is empty; if not, ask for the events that you need\nboolean pending = conn.buf.position() > 0;\nif (conn.eof && !pending) { ch.close(); return; }\nkey.interestOps((conn.eof ? 0 : SelectionKey.OP_READ) | (pending ? SelectionKey.OP_WRITE : 0));",
    "lang": "java", "alt_lang": "kotlin",
    "alt_code": "// 1. record the EOF, and do not close\nif (key.isReadable && ch.read(conn.buf) < 0) conn.eof = true\n// 2. send the bytes that the kernel accepts, keep the rest\nconn.buf.flip()\nif (conn.buf.hasRemaining()) ch.write(conn.buf)\nconn.buf.compact()\n// 3. close when the buffer is empty; if not, ask for the events that you need\nval pending = conn.buf.position() > 0\nif (conn.eof && !pending) { ch.close(); return }\nkey.interestOps((if (conn.eof) 0 else SelectionKey.OP_READ) or (if (pending) SelectionKey.OP_WRITE else 0))"},
   {"say": "The version of the lab adds one condition: no `OP_READ` while the buffer has no room. In step 1 of this example, the buffer had room for 6,144 bytes after `compact()`, so `OP_READ` stayed on.", "code": "", "lang": ""}
  ]
 },
 "lab": {
  "title": "Fix an NIO echo server that loses bytes and spins",
  "minutes": 15,
  "files": [f"{lab}/main/{P}/NioEchoServer.java"],
  "run": "./gradlew :nio:test --tests 'workbench.nio.l02.*'",
  "steps": [
   "Run the tests, and read the three failures. On the test Mac, 81,920 to 90,112 of 4,194,304 bytes came back, and the idle test counted 937,420 wakeups.",
   "In `accept()`, register the new channel for `OP_READ` only.",
   "In `serve()`, replace `clear()` with `compact()`. Call `write` only when the flipped buffer `hasRemaining()`.",
   "Close the channel only when `conn.eof` is true and `buf.position()` is 0 after `compact()`.",
   "At the end of `serve()`, set the interest set: `OP_READ` with no EOF and room in the buffer, `OP_WRITE` with pending bytes. Run the tests three times."
  ],
  "hints": [
   "After `compact()`, `position()` is the number of bytes that still wait for a write.",
   "The client of the tests has a receive buffer of 4 KiB, and each server socket has a send buffer of 8 KiB. So partial writes come early. The test client writes on a second thread while it reads.",
   "If `idleConnectionDoesNotSpin` still fails, find a path through `serve()` that returns with `OP_WRITE` on and an empty buffer."
  ],
  "done_when": "All three tests in `NioEchoServerTest` pass in three runs in sequence."
 },
 "drill": {
  "title": "Write the serve step from memory",
  "minutes": 5,
  "prompt": "Close this page and the lab. Write `serve(SelectionKey key)` for an echo server. The state of a connection is a `ByteBuffer buf` and a `boolean eof`. The method reads, flips, writes, compacts, closes when the EOF came and the buffer is empty, and sets the interest set. Then mark the line that stops the spin and the line that gives backpressure.",
  "answer": {"lang": "java", "src": serve_java + "\n// the spin stops: OP_WRITE only with pending bytes\n// backpressure: OP_READ only with room in the buffer",
             "alt": {"lang": "kotlin", "src": serve_kotlin + "\n// the spin stops: OP_WRITE only with pending bytes\n// backpressure: OP_READ only with room in the buffer"}}
 },
 "recap": [
  "A `ByteBuffer` has a position and a limit. `flip()` changes to read mode, `compact()` keeps the unread bytes, and `clear()` forgets them.",
  "A non-blocking `read` returns the bytes that are there, and a `write` can send a part of the buffer or nothing.",
  "A selector tells one thread which channels are ready. Remove each key that you handle from `selectedKeys()`.",
  "An idle socket is writable, so `OP_WRITE` in each interest set makes the loop spin. Ask for it only with pending bytes.",
  "Call `compact()` after each write. With `clear()`, the echo server returned 81,060 of 4,194,304 bytes.",
  "Take `OP_READ` off while the buffer is full, and close only after the EOF came and the buffer is empty."
 ],
 "quiz": [
  {"q": "A buffer with a capacity of 16 holds `hello` after five `put` calls. You call `flip()`, then `get()` two times, then `compact()`. What are `position` and `limit`?",
   "options": ["position 0, limit 3", "position 3, limit 16", "position 2, limit 5", "position 5, limit 16"],
   "answer": 1,
   "why": "`compact()` moves the 3 unread bytes `llo` to the front. It sets `position` after them (3) and `limit` to the capacity (16), so the buffer is in write mode again. Position 2 and limit 5 is the state before `compact()`."},
  {"q": "A non-blocking `ch.write(buf)` returns 4,096. Before the call, `buf.remaining()` was 16,384. What does the server do next?",
   "options": ["It calls `write` in a loop until all bytes are sent", "It throws an `IOException`, because the client is broken", "It keeps the 12,288 bytes with `compact()` and adds `OP_WRITE`", "It calls `clear()` and reads the next message"],
   "answer": 2,
   "why": "The send buffer of the kernel is full. A loop of writes spins and stops all other connections of this thread. Keep the bytes, ask the selector for `OP_WRITE`, and go back to `select()`."},
  {"q": "An NIO server uses one core fully with no traffic. A profile shows the loop thread in `select` again and again. What is the probable cause?",
   "options": ["`OP_WRITE` stays in the interest set of idle connections", "The `ByteBuffer` is a heap buffer and not a direct buffer", "One selector has too many connections", "The JIT compiler made slow code for the loop"],
   "answer": 0,
   "why": "A level-triggered selector reports a writable socket in each call, and an idle socket is writable. A heap buffer costs one copy for each read or write. It does not make a loop spin."},
  {"q": "5,000 parcel lockers keep a connection open, and each locker sends a request of 100 ms each 10 s. How many threads wait in a blocking `read()` on an NIO server with one selector, and on a thread-per-connection server?",
   "options": ["0 on the NIO server, about 5,000 on the other server", "About 5,000 on each server", "50 on each server, by Little's law", "1 on the NIO server, 50 on the other server"],
   "answer": 0,
   "why": "An NIO read does not block: the one loop thread waits in `select()`. Thread-per-connection holds one thread for each open socket. Little's law gives 50 requests in service, and that number is the thread count only for thread-per-request.",
   "from": "io-01"},
  {"q": "A handler calls `ch.read(buf)` one time and then parses one message from `buf`. With many clients, the parser sometimes fails on half a message. What is wrong?",
   "options": ["The selector lost an event", "The code expects one message for each read", "The buffer must be a direct buffer", "The read needs `OP_WRITE` in the interest set"],
   "answer": 1,
   "why": "TCP gives a stream of bytes. One read can hold a part of a message or more than one message: `PartialDemo` got one line in three reads. Use framing, keep the bytes, and wait for the next read."}
 ],
 "flashcards": [
  {"front": "What does `flip()` do to a ByteBuffer?", "back": "It sets `limit` to the position and `position` to 0. The buffer changes from write mode to read mode."},
  {"front": "`compact()` or `clear()`?", "back": "`compact()` moves the unread bytes to the front, and the next `put` goes after them. `clear()` sets the two numbers back and forgets the unread bytes."},
  {"front": "A non-blocking `write(buf)` sent fewer bytes than `buf.remaining()`. Why, and what is next?", "back": "The send buffer of the socket had less room. Keep the rest with `compact()`, add `OP_WRITE`, and write again when the selector reports the key."},
  {"front": "What occurs if you never remove a key from `selectedKeys()`?", "back": "The key stays in the set with its old ready set, so the loop handles the same event in each pass. `StaleKeyDemo` handled one message 7 times in 300 ms."},
  {"front": "Why does `OP_WRITE` in each interest set make a selector loop spin?", "back": "A socket with room in its send buffer is writable, and the selector reports a ready channel in each `select()`. So `select()` never waits."},
  {"front": "How does an NIO server slow a sender that is faster than the receiver?", "back": "It takes `OP_READ` off while its buffer is full. The bytes fill the receive buffer of the kernel, and then the sender gets no room to write."},
  {"front": "When does an echo server close a channel after a half-close?", "back": "When `read` returned -1 and the buffer is empty. A server that closed at the EOF lost 8,192 bytes of 4,194,304 in `EchoLoopDemo`."}
 ],
 "terms": [
  {"term": "ByteBuffer", "plain": "A block of memory of a fixed size with a position, a limit and a capacity."},
  {"term": "Channel", "plain": "The `java.nio` handle for a thing that bytes move through, such as a socket."},
  {"term": "Selector", "plain": "An object that tells one thread which of its registered channels are ready."},
  {"term": "SelectionKey", "plain": "The registration of one channel with a selector: an interest set, a ready set and an attachment."},
  {"term": "Interest set", "plain": "The events that you ask the selector to report for a channel: accept, read, write."},
  {"term": "Level-triggered", "plain": "The selector reports a channel in each call while the channel is ready, not only when its state changes."},
  {"term": "Partial write", "plain": "A non-blocking write that sends only a part of the buffer, because the send buffer of the kernel is full."},
  {"term": "Backpressure", "plain": "A slow receiver makes the sender slow, so that no buffer grows with no limit."}
 ],
 "explain_back": {
  "prompt": "Explain to a teammate why an NIO echo server must not keep `OP_WRITE` in the interest set all the time. Then say what the server does after a write that sent only a part of its buffer.",
  "answer": "The selector is level-triggered: it reports a channel in each `select()` while the channel is ready. A socket is writable while its send buffer has room, so with `OP_WRITE` on, each `select()` returns at once and the loop uses a full core. After a partial write, the server calls `compact()` to keep the bytes that did not go, adds `OP_WRITE`, and goes back to `select()`. When a later write empties the buffer, the server removes `OP_WRITE` again."
 },
 "deeper": {
  "minutes": 10,
  "body": "A heap buffer or a direct buffer? `ByteBuffer.allocate` gives a heap buffer on a `byte[]`, and `allocateDirect` gives memory outside the Java heap. `BufferDemo` prints the two classes: `java.nio.HeapByteBuffer` and `java.nio.DirectByteBuffer`. For a channel read or write with a heap buffer, the class `sun.nio.ch.IOUtil` of the JDK copies the bytes through a temporary direct buffer. The [Javadoc of ByteBuffer](https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/nio/ByteBuffer.html) recommends direct buffers mainly for large buffers with a long life. So make one direct buffer for a connection, and use it again.\n\nLevel-triggered or edge-triggered? On macOS, [KQueueSelectorImpl](https://github.com/openjdk/jdk/blob/jdk-25-ga/src/java.base/macosx/classes/sun/nio/ch/KQueueSelectorImpl.java), the selector of the JDK, registers a socket with kqueue with the flag `EV_ADD` and no other flag. The manual page of kqueue describes the flag `EV_CLEAR`, which sets the state of an event back after the program got it. The selector does not use `EV_CLEAR`, so kqueue reports a ready socket in each call. The poller of the JDK for virtual threads uses `EV_ADD|EV_ONESHOT`: one report, and then the registration is gone. On Linux, [EPollSelectorImpl](https://github.com/openjdk/jdk/blob/jdk-25-ga/src/java.base/linux/classes/sun/nio/ch/EPollSelectorImpl.java) uses neither `EPOLLET` nor `EPOLLONESHOT`, so the selector is level-triggered there too.\n\nOne call does not return each ready key. `KQueueSelectorImpl` asks for 256 events at the most in one call, and `EPollSelectorImpl` asks for 1,024 at the most. A selector with 10,000 ready sockets needs more than one call.\n\nNetty has a guard against a selector that returns early with no ready key. Its [NioIoHandler](https://github.com/netty/netty/blob/netty-4.2.20.Final/transport/src/main/java/io/netty/channel/nio/NioIoHandler.java) counts these returns. After 512 in sequence, it makes a new selector. The limit is the property `io.netty.selectorAutoRebuildThreshold`."
 },
 "sources": [
  {"title": "Selector (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/nio/channels/Selector.html"},
  {"title": "WritableByteChannel (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/nio/channels/WritableByteChannel.html"},
  {"title": "ByteBuffer (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/nio/ByteBuffer.html"},
  {"title": "EPollSelectorImpl (JDK 25 source)", "url": "https://github.com/openjdk/jdk/blob/jdk-25-ga/src/java.base/linux/classes/sun/nio/ch/EPollSelectorImpl.java"},
  {"title": "NioIoHandler (Netty 4.2.20 source)", "url": "https://github.com/netty/netty/blob/netty-4.2.20.Final/transport/src/main/java/io/netty/channel/nio/NioIoHandler.java"}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/io02_stage.py)
from io02_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/io-02.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
