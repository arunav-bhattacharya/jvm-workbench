"""Lesson io-08, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/io-08.py

Each number in this lesson comes from a run on the test Mac (Apple M2 Max, 12 cores, macOS 27.0.1,
OpenJDK 25.0.5, Netty 4.2.20, kqueue). The facts about Linux (sendfile, epoll, io_uring, the Netty transports for
Linux) come from sources that the writer read, and the text marks each one with "Not measured on the test Mac".
The runs and the sources are listed in brief/retrofit/io-08.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, figure, iso, tw

lab = "labs/nio/src"
P = "java/workbench/nio/l08"
K = "kotlin/workbench/nio/l08"
read = lambda p: (ROOT / p).read_text()
demo = lambda name: f"./gradlew -q :nio:demo -Pmain=workbench.nio.l08.{name} --offline"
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
def cut(path, first, last="}"):
    """The block of a lab file from the line that starts with `first` to the `last` at the same indent, with no indent."""
    lines = read(f"{lab}/{path}").split("\n")
    i = next(n for n, l in enumerate(lines) if l.strip().startswith(first))
    pad = len(lines[i]) - len(lines[i].lstrip())
    j = next(n for n in range(i + 1, len(lines)) if lines[n] == " " * pad + last)
    return "\n".join(l[pad:] for l in lines[i:j + 1])

JDK = "https://raw.githubusercontent.com/openjdk/jdk25u/master/src/java.base"
FILECHANNEL = f"{JDK}/share/classes/java/nio/channels/FileChannel.java"
SENDFILE = f"{JDK}/macosx/native/libnio/ch/FileDispatcherImpl.c"
POLLER = f"{JDK}/share/classes/sun/nio/ch/Poller.java"
SENDFILE_LINUX = f"{JDK}/linux/native/libnio/ch/FileDispatcherImpl.c"
POLLPROV_LINUX = f"{JDK}/linux/classes/sun/nio/ch/DefaultPollerProvider.java"
MAN = "https://man7.org/linux/man-pages"
MAN_SENDFILE, MAN_EPOLL, MAN_URING, MAN_STRACE = f"{MAN}/man2/sendfile.2.html", f"{MAN}/man7/epoll.7.html", f"{MAN}/man7/io_uring.7.html", f"{MAN}/man1/strace.1.html"
MAN_KQUEUE = "https://man.freebsd.org/cgi/man.cgi?query=kqueue&sektion=2&format=html"
NETTY = "https://raw.githubusercontent.com/netty/netty/netty-4.2.20.Final"
N_EPOLL = f"{NETTY}/transport-classes-epoll/src/main/java/io/netty/channel/epoll/AbstractEpollStreamChannel.java"
N_EPOLL_C = f"{NETTY}/transport-native-epoll/src/main/c/netty_epoll_linuxsocket.c"
N_URING = f"{NETTY}/transport-classes-io_uring/src/main/java/io/netty/channel/uring/AbstractIoUringStreamChannel.java"
N_URING_FR = f"{NETTY}/transport-classes-io_uring/src/main/java/io/netty/channel/uring/IoUringFileRegion.java"
N_MIG = "https://github.com/netty/netty/wiki/Netty-4.2-Migration-Guide"
N_NATIVE = "https://github.com/netty/netty/wiki/Native-transports"

# ------------------------------------------------------------------ part 1 (the video is on this part)
COPY_J = """ByteBuffer b = ByteBuffer.allocate(64 * 1024);   // 64 KiB on the heap
while (f.read(b) >= 0) {
    b.flip();
    while (b.hasRemaining()) {
        out.write(b);
    }
    b.clear();
}"""
COPY_K = """val b = ByteBuffer.allocate(64 * 1024)           // 64 KiB on the heap
while (f.read(b) >= 0) {
    b.flip()
    while (b.hasRemaining()) {
        out.write(b)
    }
    b.clear()
}"""
has(f"demo/{P}/ZeroCopyDemo.java", "ByteBuffer b = ByteBuffer.allocate(64 * 1024);   // 64 KiB on the heap", "while (f.read(b) >= 0) {", "out.write(b);",
    "sent += f.transferTo(sent, size - sent, out);")
has(f"demo/{K}/ZeroCopyDemo.kt", "val b = ByteBuffer.allocate(64 * 1024)           // 64 KiB on the heap", "while (f.read(b) >= 0) {", "out.write(b)",
    "sent += f.transferTo(sent, size - sent, out)")
S0 = f"""Send a file with `FileChannel.transferTo` when the bytes go out as they are in the file. Your program then holds no byte of the file.

The usual way to send a file over a socket is a loop:

{pair(COPY_J, COPY_K)}

`read` copies a piece of the file into a buffer of your program. `write` copies the same bytes out of that buffer, to the socket. Your program does not change the bytes. It only carries them, and each piece costs two calls.

`transferTo(position, count, target)` asks the operating system to move the bytes from the file to the target. Its Javadoc says that it can be much more efficient than a loop of reads and writes. Behind it is one system call: a call from your program into the operating system. Part 2 names that call, for macOS and for Linux.

`ZeroCopyDemo` sends a file of 64 MiB over a loopback socket in the two ways. A loopback socket goes from the computer to itself. On the test Mac (an Apple M2 Max with 12 cores, macOS and JDK 25), it printed:

```text
transferTo 64 MiB in  39 ms,     1 calls,          0 bytes through a buffer of the program, sender CPU 26 ms
copy       64 MiB in  30 ms, 2,048 calls, 67,108,864 bytes through a buffer of the program, sender CPU 29 ms
```

`transferTo` needed 1 call, and the loop needed 2,048 calls: 1,024 reads and 1,024 writes. With `transferTo`, no byte went through a buffer of the program. The name for this is zero-copy.

Look at the times before you promise more speed. In these three runs, the loop took 25 to 30 ms, and `transferTo` took 35 to 39 ms. In three other runs on the same Mac, `transferTo` took 82 to 123 ms and the loop 111 to 156 ms. With 256 MiB, `transferTo` took 74 to 80 ms and the loop 104 to 119 ms. The time of one run proves nothing, and the calls and the bytes are the same in each run.

There is one condition. `transferTo` sends the bytes as they are in the file. If your program must change them, for example to compress them, the bytes must go through a buffer.

Next action: run the box below, and write the number of calls that you expect for each way."""

ISO0 = iso("io-08", "dock")   # the scene is in brief/gen/iso/io-08.js
FIG0 = figure("With transferTo, 64 MiB went from the file to the socket in 1 call, and 0 bytes went through a buffer",
              "The loading dock of this lesson: the parcels on the dock, the van, and the counter that the long way goes over.",
              ISO0["svg"], ISO0["phone"],
              "`ZeroCopyDemo` on the test Mac: 1 call and 0 bytes through a buffer for `transferTo`, and 2,048 calls and 67,108,864 bytes for the loop. The numbers were the same in three Java runs and one Kotlin run.",
              legend=ISO0["legend"])

# ------------------------------------------------------------------ part 2
LOOP_J = """out.register(selector, SelectionKey.OP_WRITE);
while (sent < size) {
    n = f.transferTo(sent, size - sent, out);
    sent += n;
    if (n == 0) {                                        // the socket is full: wait, do not spin
        selector.select();
        selector.selectedKeys().clear();
    }
}"""
LOOP_K = """out.register(selector, SelectionKey.OP_WRITE)
while (sent < size) {
    val n = f.transferTo(sent, size - sent, out)
    sent += n
    if (n == 0L) {                                       // the socket is full: wait, do not spin
        selector.select()
        selector.selectedKeys().clear()
    }
}"""
has(f"demo/{P}/PartialTransferDemo.java", "out.register(selector, SelectionKey.OP_WRITE);", "while (sent < size) {", "n = f.transferTo(sent, size - sent, out);", "sent += n;",
    "if (n == 0) {                                        // the socket is full: wait, do not spin", "selector.select();", "selector.selectedKeys().clear();")
has(f"demo/{K}/PartialTransferDemo.kt", "out.register(selector, SelectionKey.OP_WRITE)", "while (sent < size) {", "val n = f.transferTo(sent, size - sent, out)", "sent += n",
    "if (n == 0L) {                                       // the socket is full: wait, do not spin", "selector.select()", "selector.selectedKeys().clear()")
# The Linux lines of this part are from two sources that the writer read: sendfile(2) and FileDispatcherImpl.c for Linux in JDK 25.
# The strace lines are not run: the options are from strace(1).
S1 = f"""Put each `transferTo` in a loop, and use the number that it returns. The system call behind it does not promise the full file.

Which system call is that? The JDK has one native method for each operating system:

- macOS: the source of JDK 25 calls `sendfile`. The demos of this lesson ran there.
- Linux: the source of JDK 25 first tries `copy_file_range`. If that call fails with one of four error codes, for example `EINVAL`, the method calls `sendfile`.

Not measured on the test Mac. Source: `sendfile(2)`, the Linux man page. `sendfile` copies data between one file descriptor and another. A file descriptor is the number that the operating system gives an open file or socket.

The copy is done within the kernel, the core of the operating system. A loop of `read` and `write` moves the data to user space, the memory of your program, and back. So with `sendfile`, no byte crosses your program.

The same page says that one call can write fewer bytes than requested, and that the caller must be ready to call again. `PartialTransferDemo` shows that on the Mac. It sends the file of 64 MiB to a non-blocking socket, and the peer does not read:

```text
non-blocking socket, the peer does not read: call 1 moved   310,828 bytes
non-blocking socket, the peer does not read: call 2 moved   351,788 bytes
non-blocking socket, the peer does not read: call 3 moved   556,484 bytes
non-blocking socket, the peer does not read: call 4 moved   523,820 bytes
non-blocking socket, the peer does not read: call 5 moved 0 bytes, the socket is full after 1,742,920 of 67,108,864 bytes
the peer reads: 297 more calls moved the other 65,365,944 bytes, with 134 waits for OP_WRITE
a channel that takes 4 KiB for each write: 256 calls for 1,048,576 bytes
```

Each call asked for all the bytes that were left. Four calls moved 1,742,920 bytes, and call 5 moved 0 bytes. That 0 is not an error. The socket is full, and a loop that calls again at once uses a full core for nothing.

The repair is the partial write of lesson io-02. Wait for `OP_WRITE`, and then call again from the new position:

{pair(LOOP_J, LOOP_K)}

When the peer started to read, this loop needed 297 more calls and 134 waits for the other 65,365,944 bytes. The last line is a channel that takes 4 KiB for each write: 256 calls for 1 MiB. On a blocking channel, the loop needs no selector, and that is the loop of the lab.

On Linux, a trace shows the system call of `ZeroCopyDemo`. Not run for this lesson:

```bash
strace -f -e trace=copy_file_range,sendfile -o trace.txt \\
  ./gradlew --no-daemon -q :nio:demo -Pmain=workbench.nio.l08.ZeroCopyDemo --offline
grep sendfile trace.txt | head
```

Next action: run the box below two times, and compare the number of calls."""

rows1 = [("Call 1 asked for the full file", 67108864, "67,108,864 bytes", "stone"), ("Calls 1 to 4 moved", 1742920, "1,742,920 bytes", "sky"),
         ("Call 5 moved", 0, "0 bytes", "mint")]
aria1 = ("Bars: the bytes of transferTo to a non-blocking socket whose peer does not read. Call 1 asked for the full file: 67,108,864 bytes. "
         "Calls 1 to 4 moved 1,742,920 bytes. Call 5 moved 0 bytes.")
FIG1 = figure("A full socket took 1,742,920 of 67,108,864 bytes in four calls, and call 5 moved 0 bytes",
              "The bytes that `transferTo` moved to a non-blocking socket in `PartialTransferDemo`, while the peer did not read.",
              bars(rows1, 67108864, aria1, accent=1), bars(rows1, 67108864, aria1, accent=1, wide=False),
              "One run on the test Mac, where `transferTo` calls `sendfile` of macOS. In three Java runs and one Kotlin run, the call with 0 bytes was call 3 to call 7, after 662,616 to 2,276,544 bytes.")

# ------------------------------------------------------------------ part 3
# Measured: ReadinessCompletionDemo (two APIs of the JDK on the Mac). From a source: the call names and the two queues,
# epoll(7) and io_uring(7); kqueue(2) of macOS ("returns whenever there is data available to read").
has(f"demo/{P}/ReadinessCompletionDemo.java", "int ready = selector.select();                           // the event: this socket is ready",
    "int n = client.read(buffer);                             // your thread moves the bytes")
has(f"demo/{K}/ReadinessCompletionDemo.kt", "val ready = selector.select()                    // the event: this socket is ready",
    "val n = client.read(buffer)                      // your thread moves the bytes")
S_RC = """Ask one question about each I/O interface of an operating system. Does its event say that a socket is ready, or that the work is done?

**Readiness.** You give the kernel a list of sockets, and you wait. The event says that a socket is ready, so a read does not block. Then your thread calls `read`, and that call moves the bytes. `epoll` on Linux and `kqueue` on macOS have this shape, and so does the `Selector` of lesson io-02.

**Completion.** You give the kernel the full request first: read this socket into this buffer. The event says that the read is done, with the number of bytes. The bytes are in the buffer before your code runs. `io_uring` on Linux has this shape.

`ReadinessCompletionDemo` shows the two shapes with two APIs of the JDK. A peer sends 11 bytes after 200 ms. On the test Mac, it printed:

```text
readiness:  sun.nio.ch.KQueueSelectorImpl
readiness:  select() returned 1 key after 206 ms, and the buffer has 0 bytes
readiness:  read() then moved 11 bytes on thread main
completion: sun.nio.ch.BsdAsynchronousChannelProvider
completion: read(buffer, handler) returned after 1 ms, and the buffer has 0 bytes
completion: completed(11) ran after 200 ms on thread InnocuousThread-2, and the buffer has 11 bytes
```

After the readiness event, the buffer had 0 bytes, and `read` then moved the 11. When the completion handler ran, the 11 bytes were in the buffer. The first line shows that the `Selector` of the JDK is on kqueue on this Mac. The demo shows the shape only: it runs no epoll and no io_uring.

Not measured on the test Mac. Source: the Linux man pages `epoll(7)` and `io_uring(7)`.

- `epoll_ctl` adds a socket to the interest list, and `epoll_wait` blocks until a socket of the list is ready.
- `io_uring` has two queues that the kernel and the program share: one for requests, and one for results.
- `io_uring_enter` tells the kernel to take the requests. One call can submit a batch of requests and wait for results.
- Each result has a field `res`, with the value that the equal system call returns.

With readiness, your thread makes one system call to wait and one more for each read. With completion, one call carries a batch. The page of `io_uring` says that the cost of system calls starts to matter in a program that makes a lot of them.

Next action: run the box below, and write the bytes in the buffer after each event."""

def panel(s, x0, y0, title, rows):
    """One sequence between your thread and the kernel, 340 units wide. rows: ("call", text) goes left to right as a
    solid line, ("event", text) comes back as a dashed line, ("note", text) is the one accent card. Returns the bottom."""
    xl, xr, hw, mid = x0 + 66, x0 + 274, 122, x0 + 170
    top = y0 + 24
    h = sum(50 if k == "note" else 30 for k, _ in rows)
    s.text(mid, y0 + 14, title, "lbl")
    end = top + 40 + h - (38 if rows[-1][0] == "note" else 0)   # the two lines stop at the note card
    s.line(xl, top + 34, xl, end, "axis").line(xr, top + 34, xr, end, "axis")
    s.card(xl - hw / 2, top, hw, 34, "Your thread", "sky").card(xr - hw / 2, top, hw, 34, "Kernel", "stone")
    y = top + 40
    for kind, text in rows:
        if kind == "note":
            w = tw(text) + 26
            s.card(mid - w / 2, y + 12, w, 30, text, "acc")
            y += 50
            continue
        y += 30
        s.text(mid, y - 7, text, "cap")
        if kind == "call":
            s.line(xl, y, xr - 4, y, "ln", head=True)
        else:
            s.line(xr, y, xl + 4, y, "ln-r", head=True)
    return y + 8

READY = [("call", "epoll_ctl: add the socket"), ("call", "epoll_wait"), ("event", "event: the socket is ready"),
         ("call", "read(socket, buffer)"), ("event", "11 bytes")]
DONE = [("call", "request: read into this buffer"), ("call", "io_uring_enter: submit and wait"), ("event", "event: the read is done, res = 11"),
        ("note", "The 11 bytes are in the buffer")]
def shapes(wide):
    label = ("Two sequences between your thread and the kernel, for one read of 11 bytes. Readiness, with epoll: your thread adds the socket "
             "with epoll_ctl and waits in epoll_wait. The event says that the socket is ready. Then your thread calls read, and the 11 bytes "
             "come. Completion, with io_uring: your thread puts a request to read into a buffer, and it calls io_uring_enter to submit and "
             "wait. The event says that the read is done, with res = 11. The 11 bytes are in the buffer.")
    if wide:
        s = Svg(700, 232, label)
        panel(s, 5, 0, "Readiness: epoll, kqueue", READY)
        panel(s, 355, 0, "Completion: io_uring", DONE)
        return s.svg()
    s = Svg(340, 432, label)
    y = panel(s, 0, 0, "Readiness: epoll, kqueue", READY)
    panel(s, 0, y + 6, "Completion: io_uring", DONE)
    return s.svg()

FIG_RC = figure("A readiness event says that the socket is ready, and a completion event says that the read is done",
                "Two sequences between your thread and the kernel, for one read of 11 bytes. A solid line is a call, and a dashed line is an answer.",
                shapes(True), shapes(False),
                "The call names are from the man pages `epoll(7)` and `io_uring(7)`: not measured on the test Mac. The 11 bytes are from `ReadinessCompletionDemo`, which showed the two shapes with two APIs of the JDK.")

# ------------------------------------------------------------------ part 4 (the transports of Netty)
# Measured: NIO and kqueue on the Mac, and the message of Netty for epoll and io_uring. From the source of Netty 4.2.20:
# NioSocketChannel.doWriteFileRegion (region.transferTo), AbstractEpollStreamChannel and AbstractKQueueStreamChannel
# (socket.sendFile, and sendfile in the native code), AbstractIoUringStreamChannel (IORING_OP_RECV with a buffer) and
# IoUringFileRegion (splice to a pipe, then splice to the socket).
TR_J = """send("nio", NioIoHandler.newFactory(), NioServerSocketChannel.class, file, size);
send("epoll", EpollIoHandler.newFactory(), EpollServerSocketChannel.class, file, size);
send("kqueue", KQueueIoHandler.newFactory(), KQueueServerSocketChannel.class, file, size);
send("io_uring", IoUringIoHandler.newFactory(), IoUringServerSocketChannel.class, file, size);

EventLoopGroup group = new MultiThreadIoEventLoopGroup(1, factory);   // the same group type, a different IoHandler"""
TR_K = """sendRegion("nio", NioIoHandler.newFactory(), NioServerSocketChannel::class.java, file, size)
sendRegion("epoll", EpollIoHandler.newFactory(), EpollServerSocketChannel::class.java, file, size)
sendRegion("kqueue", KQueueIoHandler.newFactory(), KQueueServerSocketChannel::class.java, file, size)
sendRegion("io_uring", IoUringIoHandler.newFactory(), IoUringServerSocketChannel::class.java, file, size)

val group = MultiThreadIoEventLoopGroup(1, factory)              // the same group type, a different IoHandler"""
has(f"demo/{P}/TransportsDemo.java", *[l for l in TR_J.split("\n") if l], "ctx.writeAndFlush(new DefaultFileRegion(file.toFile(), 0, size))",
    'if (!Epoll.isAvailable()) System.out.println("epoll    not available on " + os + ": " + root(Epoll.unavailabilityCause()));')
has(f"demo/{K}/TransportsDemo.kt", *[l for l in TR_K.split("\n") if l], "ctx.writeAndFlush(DefaultFileRegion(file.toFile(), 0, size))",
    'if (!Epoll.isAvailable()) println("epoll    not available on $os: ${root(Epoll.unavailabilityCause())}")')
S2 = f"""Select the transport of a Netty server in one place, and measure more than one round before you keep a change.

A transport is the part of Netty that waits for events and moves the bytes. Netty 4.2.20 has four transports for sockets:

- `NioIoHandler` uses the `Selector` of the JDK. It sends a file region with `transferTo`.
- `KQueueIoHandler` calls kqueue of macOS with no `Selector` between. It sends a file region with `sendfile`.
- `EpollIoHandler` does the same on Linux, with epoll and `sendfile`.
- `IoUringIoHandler` uses io_uring on Linux. It submits each read with a buffer, and it sends a file region with `splice` through a pipe.

The first three report readiness, and io_uring reports completion. NIO and kqueue ran on the test Mac. The lines about epoll and io_uring are not measured on the test Mac. Source: the classes of Netty 4.2.20 in the links of this part.

One factory and one channel class select the transport. The event loop group and your handlers stay the same:

{pair(TR_J, TR_K)}

`TransportsDemo` sends a file of 32 MiB as a `DefaultFileRegion`, a range of a file, on each transport of the computer. On the test Mac, one run printed:

```text
os=Mac OS X, 3 rounds of 32 MiB for each transport
nio      received 33,554,432 bytes in 75 ms
nio      received 33,554,432 bytes in 27 ms
nio      received 33,554,432 bytes in 22 ms
epoll    not available on Mac OS X: IllegalStateException: Only supported on Linux
kqueue   received 33,554,432 bytes in 25 ms
kqueue   received 33,554,432 bytes in 18 ms
kqueue   received 33,554,432 bytes in 20 ms
io_uring not available on Mac OS X: IllegalStateException: Only supported on Linux
```

Netty answers the question about a transport itself: `Epoll.isAvailable()` and `IoUring.isAvailable()` are false on this Mac. On Linux, `-Pargs=epoll` or `-Pargs=io_uring` runs one transport. Not run for this lesson.

Which transport is faster here? In three runs, NIO took 22 to 91 ms, and kqueue took 17 to 58 ms. The ranges overlap, so these runs show no winner. The documentation of Netty says that its native transports make less garbage and generally improve performance. That is a claim of Netty, with no number, so measure your own load.

Next action: run the box below, and write the transports that you expect on your computer."""

def transports(wide):
    label = ("The four socket transports of Netty 4.2.20. NioIoHandler, on each platform, uses the Selector of the JDK: kqueue on macOS and "
             "epoll on Linux. It reports readiness and sends a file region with transferTo. KQueueIoHandler, on macOS, uses kqueue: readiness, "
             "and a file region goes with sendfile. EpollIoHandler, on Linux, uses epoll: readiness, and a file region goes with sendfile. "
             "IoUringIoHandler, on Linux, uses io_uring: completion, and a file region goes with splice through a pipe. "
             "NioIoHandler and KQueueIoHandler ran on the test Mac.")
    rows = [("NioIoHandler", "each platform: the Selector of the JDK", "kqueue on macOS, epoll on Linux", "readiness, file region: transferTo", "mint", ""),
            ("KQueueIoHandler", "macOS", "kqueue: readiness", "file region: sendfile", "mint", ""),
            ("EpollIoHandler", "Linux", "epoll: readiness", "file region: sendfile", "stone", ""),
            ("IoUringIoHandler", "Linux", "io_uring: completion", "file region: splice through a pipe", "stone", "acc")]
    if wide:
        s = Svg(700, 4 * 50 + 3 * 12 + 8, label)
        for i, (name, where, face, region, ran, to) in enumerate(rows):
            y = 4 + i * 62
            s.card(10, y, 320, 50, name, ran, sub=where)
            s.line(336, y + 25, 364, y + 25, "ln", head=True)
            s.card(370, y, 320, 50, face, to, sub=region)
        return s.svg()
    phone = ["JDK Selector: readiness, transferTo", "macOS, kqueue: readiness, sendfile", "Linux, epoll: readiness, sendfile", "Linux, io_uring: completion, splice"]
    s = Svg(340, 4 * 50 + 3 * 12 + 8, label)
    for i, (name, where, face, region, ran, to) in enumerate(rows):
        s.card(10, 4 + i * 62, 320, 50, name, to or ran, sub=phone[i])
    return s.svg()

FIG2 = figure("Three transports of Netty report readiness, and the io_uring transport reports completion",
              "Each socket transport of Netty 4.2.20, the interface that it waits with, and the call that sends a file region. Green: it ran on the test Mac.",
              transports(True), transports(False),
              "From the source of Netty 4.2.20 and of JDK 25. On the test Mac, `TransportsDemo` ran NIO and kqueue: three rounds of 32 MiB took 22 to 91 ms and 17 to 58 ms. The transports epoll and io_uring are not measured.")

# ------------------------------------------------------------------ part 5
has(f"demo/{P}/PollerDemo.java", "s.getInputStream().read();                   // blocks: the JDK parks this virtual thread")
has(f"demo/{K}/PollerDemo.kt", "s.use { it.getInputStream().read() }             // blocks: the JDK parks this virtual thread")
S3 = """Write plain blocking socket code on a virtual thread, and count the platform threads before you fear the number of connections.

What does `socket.getInputStream().read()` do on a virtual thread when no byte is there? It does not block a platform thread. `PollerDemo` starts 2,000 virtual threads, and each one blocks in `read()` on its own socket. Then it lists the platform threads and the stack of one reader. On the test Mac, it printed:

```text
java 25.0.5.0.3, os=Mac OS X, cpus=12, pid=51467
2000 virtual threads blocked in read(); platform threads: 21
   12 x ForkJoinPool-N-worker-N
   1 x Read-Poller
   1 x VirtualThread-unblocker
   1 x Write-Poller
   ...
the stack of reader-0, state WAITING:
   java.lang.VirtualThread.park
   sun.nio.ch.Poller.poll
   sun.nio.ch.NioSocketImpl.park
   sun.nio.ch.NioSocketImpl.implRead
   workbench.nio.l08.PollerDemo.lambda$main$0
wrote 1 byte to each socket: all 2,000 readers continued and ended in 35 ms
```

The JVM had 21 platform threads for 2,000 blocked readers. The 12 `ForkJoinPool` workers are the carriers: the platform threads that run virtual threads, one for each core here. The `...` is six more threads of the JVM, such as `main`. With 500 readers, the count was also 21.

Read the stack from the bottom. The demo calls `read`, and `NioSocketImpl.implRead` finds no byte. It calls `Poller.poll`, and that parks the virtual thread. A parked virtual thread uses no carrier.

The source of `Poller` in JDK 25 gives the three steps of `poll`:

1. It registers the file descriptor of the socket with a poller.
2. It parks the current thread.
3. After the wake, it removes the registration.

The thread `Read-Poller` waits for all the registered sockets. When a byte arrives, it wakes the virtual thread of that socket, and a free carrier continues its `read`. The command `jcmd <pid> Thread.vthread_pollers` showed the registrations of the demo:

```text
Read I/O pollers:
[0] sun.nio.ch.KQueuePoller@72e9ddd9 [registered = 2000, owner = Thread[#60,Read-Poller,5,InnocuousThreadGroup]]
```

One poller on kqueue, with 2,000 registered sockets and one platform thread as its owner. This is the select loop of lesson io-02 again, inside the JDK. Your code stays in the blocking style, and the loop of the JDK does the wait.

On Linux, expect different thread names. Not measured on the test Mac. Source: `DefaultPollerProvider` for Linux and `Poller` in JDK 25. The poller there is an `EPollPoller`. In its default mode, one platform thread `MasterPoller` has sub-pollers that are virtual threads.

Next action: run the box below, and write the number of platform threads that you expect."""

rows3 = [("Virtual threads blocked in read()", 2000, "2,000", "stone"), ("Platform threads of the JVM", 21, "21", "sky"),
         ("Carriers among them", 12, "12", "mint"), ("Read-Poller threads among them", 1, "1", "mint")]
rows3p = [("Virtual threads in read()", 2000, "2,000", "stone"), ("Platform threads of the JVM", 21, "21", "sky"),
          ("Carriers among them", 12, "12", "mint"), ("Read-Poller threads among them", 1, "1", "mint")]
aria3 = ("Bars: the threads of PollerDemo. 2,000 virtual threads blocked in read. The JVM had 21 platform threads. "
         "12 of them were carriers, and 1 of them was the Read-Poller thread.")
FIG3 = figure("2,000 virtual threads blocked in read(), and the JVM had 21 platform threads with 1 Read-Poller",
              "The threads that `PollerDemo` counted while each reader waited for a byte.",
              bars(rows3, 2000, aria3, accent=1), bars(rows3p, 2000, aria3, accent=1, wide=False),
              "The test Mac, JDK 25 on macOS with 12 cores. The counts were the same in three Java runs and one Kotlin run, and with 500 readers.")

# ------------------------------------------------------------------ part 6
LIM_J = cut(f"demo/{P}/ExportLimitDemo.java", "exports.submit(() -> {", "});")
LIM_K = cut(f"demo/{K}/ExportLimitDemo.kt", "exports.submit {")
S4 = f"""Find the place where your service waits. Then select the model, and put a limit before each thing that it waits for.

The lessons of this track measured four cases:

- The service waits in blocking calls. Give each request a thread: a worker pool, or a virtual thread. In lesson io-06, 200 calls of 100 ms took 1,085 ms on a pool of 20 threads and 114 ms on virtual threads.
- No handler waits. An event loop fits, and nothing can block it. In lesson io-07, one blocking handler on a selector made a status request wait 1,168 ms.
- Most connections are idle. An event loop fits, and virtual threads fit too: 2,000 parked readers needed 21 platform threads in this lesson.
- The service sends a file with no change. Use `transferTo` in a loop.

No model makes a slow call faster. A query of 100 ms takes 100 ms on each of them. The model changes how many of these calls can wait at the same moment, and what each wait costs.

The transport is a smaller choice than the model. Readiness or completion changes the system calls under the event loop, and your handlers stay the same. It matters when the system calls are a large part of the work: a lot of small reads and writes. It does not matter when each request waits 100 ms for a query.

So each model needs a limit. A pool has one: its size. An event loop has one: it never waits. Virtual threads have none, so you add it.

`ExportLimitDemo` starts 20 exports on virtual threads. Each export makes a query of 100 ms to a database that permits 4 queries at the same moment. On the test Mac, it printed:

```text
no limit      20 exports of 100 ms on virtual threads -> 123 ms, at most 20 queries at the same moment
Semaphore(4)  20 exports of 100 ms on virtual threads -> 536 ms, at most  4 queries at the same moment
```

With no limit, the database got 20 queries at the same moment: five times its limit. The semaphore is a counter of permits, and it kept the queries at 4. The 20 exports then took five rounds of 100 ms. That is the true speed of this database.

{pair(LIM_J, LIM_K)}

A virtual thread that waits in `acquire()` is parked, as in `read()`. The wait costs no platform thread.

Next action: run the box below, and write the time that you expect with 8 permits."""

def models(wide):
    label = ("The place where a service waits and the model that fits. It waits in blocking calls: a thread for each request, from a pool, "
             "or virtual threads with a limit. It never waits in a handler: an event loop, and nothing can block the loop. It keeps many idle "
             "connections: an event loop or virtual threads, and an idle connection takes no thread. It sends a file with no change: "
             "transferTo in a loop, with no buffer in your program.")
    rows = [("It waits in blocking calls", "A thread for each request", "a pool, or virtual threads with a limit", "acc"),
            ("It never waits in a handler", "An event loop", "nothing can block the loop", "sky"),
            ("It keeps many idle connections", "An event loop or virtual threads", "an idle connection takes no thread", "sky"),
            ("It sends a file with no change", "transferTo in a loop", "no buffer in your program", "mint")]
    if wide:
        s = Svg(700, 4 * 50 + 3 * 12 + 8, label)
        for i, (lab_, mode, sub, to) in enumerate(rows):
            y = 4 + i * 62
            s.card(10, y, 320, 50, lab_, "")
            s.line(336, y + 25, 364, y + 25, "ln", head=True)
            s.card(370, y, 320, 50, mode, to, sub=sub)
        return s.svg()
    phone = ["a pool, or virtual threads with a limit", "an event loop", "an event loop or virtual threads", "transferTo in a loop"]
    s = Svg(340, 4 * 50 + 3 * 12 + 8, label)
    for i, (lab_, mode, sub, to) in enumerate(rows):
        s.card(10, 4 + i * 62, 320, 50, lab_, to, sub=phone[i])
    return s.svg()

FIG4 = figure("The place where a service waits selects the model, and virtual threads need a limit that you add",
              "Four cases that this track measured, and the model that fits each one.",
              models(True), models(False),
              "In `ExportLimitDemo` on the test Mac, 20 exports on virtual threads made 20 queries at the same moment. With `Semaphore(4)`, they made 4 at the most.")

# ------------------------------------------------------------------ the compare block, the worked example and the drill
FS_K = cut(f"solution/{K}/FileSender.kt", "fun transferFully(")
FS_J = """static int transferFully(FileChannel file, long position, long count, WritableByteChannel target) throws IOException {
    long sent = 0;
    int calls = 0;
    while (sent < count) {
        // may move fewer bytes than asked: keep going from where it stopped
        sent += file.transferTo(position + sent, count - sent, target);
        calls++;
    }
    return calls;
}"""
W1_K = """runExports("no limit", null)

no limit      20 exports of 100 ms on virtual threads -> 114 ms, at most 20 queries at the same moment"""
W1_J = """run("no limit", null);

no limit      20 exports of 100 ms on virtual threads -> 123 ms, at most 20 queries at the same moment"""
has(f"demo/{K}/ExportLimitDemo.kt", 'runExports("no limit", null)')
has(f"demo/{P}/ExportLimitDemo.java", 'run("no limit", null);')
EXPORT_K = cut(f"solution/{K}/LogbookServer.kt", "fun export(day: String, out: SocketChannel) {")
W2_K = "private val exportSlots = Semaphore(maxConcurrentExports)\n\n" + EXPORT_K.replace("   // sendfile on Linux", "")
has(f"solution/{K}/LogbookServer.kt", "private val exportSlots = Semaphore(maxConcurrentExports)")
W2_J = LIM_J + "\n\nSemaphore(4)  20 exports of 100 ms on virtual threads -> 536 ms, at most  4 queries at the same moment"
W3_J = """long sent = 0;
while (sent < size) {                            // can move less than you asked for: loop
    sent += f.transferTo(sent, size - sent, out);
    calls++;
}"""
has(f"demo/{P}/ZeroCopyDemo.java", *W3_J.split("\n")[1:3])
W4 = """LogbookServerTest > 300 idle connections cost a handful of platform threads() PASSED

2000 virtual threads blocked in read(); platform threads: 21"""
NOTE_K = "\n// The loop: transferTo can move fewer bytes than you asked for, and it returns the number.\n// A buffer is necessary when the program must change the bytes, for example to compress them."

# ------------------------------------------------------------------ the record
L = {
 "id": "io-08",
 "format": 2,
 "title": "Zero-copy, epoll, io_uring, and choosing a server model",
 "minutes": 65,
 "goal": "By the end, you can send a file with `transferTo` in a loop, and say which system call does the copy on Linux. You can say how readiness (epoll, kqueue) is different from completion (io_uring), and select the transport of a Netty server. You can say where a virtual thread waits in a blocking read, and select a server model from the place where a service waits.",
 "before": [
  {"id": "io-02", "idea": "A non-blocking write can take a part of the bytes, and `OP_WRITE` tells you when the socket has room again."},
  {"id": "io-03", "idea": "A Netty event loop is one thread that waits for events and runs the handlers of its channels."},
  {"id": "io-06", "idea": "A virtual thread for each call removes the limit of a pool, so you add a limit before a slow service."}
 ],
 "warmup": {
  "q": "On a computer with 12 cores, 2,000 virtual threads each block in `socket.getInputStream().read()`. No byte arrives. About how many platform threads does the JVM have?",
  "options": ["About 2,000, because each blocked read keeps one platform thread of the operating system below it",
              "About 20: the carriers, the poller threads and some threads of the JVM",
              "12 and no more: the carriers do each wait", "About 1,000: two virtual threads share a platform thread"],
  "answer": 1,
  "why": "A blocked virtual thread is parked, and it keeps no platform thread. `PollerDemo` counted 21 platform threads on the test Mac: 12 carriers, `Read-Poller`, `Write-Poller`, `VirtualThread-unblocker` and six threads of the JVM. One poller thread waited for all 2,000 sockets."
 },
 "sections": [
  {"h": "With transferTo, a file goes to a socket with no buffer in your program", "body": S0, "figure": FIG0,
   "refs": [{"title": "FileChannel.transferTo: the Javadoc in the source of JDK 25", "url": FILECHANNEL, "kind": "docs"}],
   "try": {"title": "Send a file in two ways", "minutes": 3,
    "steps": ["Write the number of calls that you expect for 64 MiB through a buffer of 64 KiB.",
              "Run the command of the box from the `labs` folder two times, and compare the times.",
              "Add `-Pargs=256` to the command, and run it again with a file of 256 MiB."],
    "code": jv("ZeroCopyDemo"),
    "expect": "1 call and 0 bytes for `transferTo`, and 2,048 calls and 67,108,864 bytes for the loop, in each run. On the test Mac, the times were 35 to 39 ms and 25 to 30 ms. With 256 MiB: 1 call in 74 to 80 ms, and 8,192 calls in 104 to 119 ms. Your times are different, and they change between runs."}},
  {"h": "Behind transferTo is the system call sendfile, and one call can move a part of the bytes", "body": S1, "figure": FIG1,
   "refs": [{"title": "sendfile(2): the Linux man page", "url": MAN_SENDFILE, "kind": "docs"},
            {"title": "FileDispatcherImpl.c for Linux in JDK 25: copy_file_range, then sendfile (source)", "url": SENDFILE_LINUX, "kind": "read"},
            {"title": "FileDispatcherImpl.c for macOS in JDK 25: the call of sendfile (source)", "url": SENDFILE, "kind": "read"},
            {"title": "strace(1): the options of the trace command", "url": MAN_STRACE, "kind": "docs"}],
   "try": {"title": "Fill a socket", "minutes": 4,
    "steps": ["Write what you expect from `transferTo` when the peer does not read.",
              "Run the command of the box two times.",
              "Compare the number of calls and the number of waits of the two runs.",
              "On Linux only: run the `strace` lines of this part, and find `sendfile` in the output."],
    "code": jv("PartialTransferDemo"),
    "expect": "Some calls move bytes, and then one call moves 0 bytes. On the test Mac, that was call 3 to call 7, after 662,616 to 2,276,544 bytes. The rest needed 156 to 297 calls with 69 to 134 waits. The last line was 256 calls in each run. Your numbers are different. The `strace` lines are for Linux, and this lesson did not run them: from the source of JDK 25, expect lines with `sendfile`."}},
  {"h": "A readiness event says that a socket is ready, and a completion event says that the read is done", "body": S_RC, "figure": FIG_RC,
   "refs": [{"title": "epoll(7): the Linux man page", "url": MAN_EPOLL, "kind": "docs"},
            {"title": "io_uring(7): the Linux man page", "url": MAN_URING, "kind": "docs"},
            {"title": "kqueue(2): the FreeBSD man page (on macOS: man 2 kqueue)", "url": MAN_KQUEUE, "kind": "docs"}],
   "try": {"title": "See the two shapes", "minutes": 3,
    "steps": ["Write the number of bytes in the buffer after each of the two events.",
              "Run the command of the box, and find the two lines with `the buffer has`.",
              "Compare the thread that ran `completed` with the thread of `read()`."],
    "code": jv("ReadinessCompletionDemo"),
    "expect": "On the test Mac, `select()` returned after 206 to 212 ms with 0 bytes in the buffer, and `read()` then moved 11 bytes on `main`. `read(buffer, handler)` returned after 1 to 2 ms. `completed(11)` ran after 200 to 216 ms on a thread `InnocuousThread-N`, with 11 bytes in the buffer. On Linux, the first line names a different class: the source of JDK 25 selects `EPollSelectorProvider` there. This lesson did not run that."}},
  {"h": "One factory selects the transport of Netty: epoll, kqueue or io_uring", "body": S2, "figure": FIG2,
   "refs": [{"title": "Netty 4.2 Migration Guide: IoHandler, and io_uring as a full transport", "url": N_MIG, "kind": "docs"},
            {"title": "Netty wiki: Native transports", "url": N_NATIVE, "kind": "docs"},
            {"title": "AbstractEpollStreamChannel in Netty 4.2.20: sendFile for a file region (source)", "url": N_EPOLL, "kind": "read"},
            {"title": "AbstractIoUringStreamChannel in Netty 4.2.20: reads and file regions (source)", "url": N_URING, "kind": "read"},
            {"title": "IoUringFileRegion in Netty 4.2.20: splice through a pipe (source)", "url": N_URING_FR, "kind": "read"}],
   "try": {"title": "Run each transport of your computer", "minutes": 4,
    "steps": ["Write the transports that you expect on your computer: macOS has kqueue, and Linux has epoll and io_uring.",
              "Run the command of the box, and compare the three rounds of each transport.",
              "Add `-Pargs=10` to the command, and compare rounds 4 to 10.",
              "Add `-Pargs=epoll`: the demo then runs that one transport, or it prints the reason."],
    "code": jv("TransportsDemo"),
    "expect": "On the test Mac, NIO and kqueue ran, and epoll and io_uring printed `Only supported on Linux`. Three rounds took 22 to 91 ms on NIO and 17 to 58 ms on kqueue. In an earlier session, they took 10 to 28 ms and 13 to 19 ms. With ten rounds, rounds 4 to 10 took 7 to 14 ms and 7 to 15 ms. With `-Pargs=epoll`, the Mac printed `epoll    not available on Mac OS X: IllegalStateException: Only supported on Linux`. On Linux, the list of transports is different, and this lesson did not run it."}},
  {"h": "A blocked read parks the virtual thread, and one poller thread waits for all sockets", "body": S3, "figure": FIG3,
   "refs": [{"title": "sun.nio.ch.Poller in JDK 25 (source)", "url": POLLER, "kind": "read"},
            {"title": "DefaultPollerProvider for Linux in JDK 25 (source)", "url": POLLPROV_LINUX, "kind": "read"}],
   "try": {"title": "Count the platform threads", "minutes": 4,
    "steps": ["Write the number of platform threads that you expect for 2,000 blocked readers.",
              "Run the command of the box, and read the list of threads and the stack.",
              "Run it again with `-Pargs='2000 30'`. It prints its pid and waits 30 seconds.",
              "In a second terminal, run `jcmd <pid> Thread.vthread_pollers` with that pid."],
    "code": jv("PollerDemo"),
    "expect": "On the 12 cores of the test Mac: 21 platform threads, with 12 carriers and one `Read-Poller`. All readers continued in 35 to 39 ms. `jcmd` showed one `KQueuePoller` with `registered = 2000`. With 5,000 readers, one run printed 21 again, and two runs stopped with `BindException: Can't assign requested address`. On a computer with a different number of cores, the number of carriers is different. On Linux, the names of the poller threads are different, and this lesson did not run it."}},
  {"h": "Choose the model from the place where the service waits, and add a limit", "body": S4, "figure": FIG4,
   "try": {"title": "Add the limit", "minutes": 3,
    "steps": ["Write the time and the most queries that you expect for each line.",
              "Run the command of the box.",
              "Add `-Pargs=8` to the command. The semaphore then has 8 permits."],
    "code": jv("ExportLimitDemo"),
    "expect": "On the test Mac: 121 to 123 ms with 20 queries at the same moment, and 524 to 545 ms with 4 at the most. With 8 permits, the second line was 314 to 319 ms with 8 at the most: three rounds of 100 ms. Your times are different."}}
 ],
 "analogy": "The post office has a loading dock at the back. A van comes for parcels that are packed and ready on the dock. The long way carries each parcel to the counter, where a clerk takes it in the hands, and then to the van. The short way goes from the dock to the van, and no parcel comes to the counter. The picture breaks at a parcel that the clerk must open: that parcel must come to the counter.",
 "in_your_world": "In a review, search for a loop that reads a file into a buffer and writes the buffer to a socket. If the bytes go out with no change, `transferTo` in a loop is the candidate. Search for a `transferTo` with no loop around it. For a service on virtual threads, find the semaphore before each database and each slow service. In the start code of a Netty server on Linux, find the factory: it names the transport. When somebody proposes a new transport, ask for the measurement, with more than one round.",
 "mistake": "The usual mistake is one call of `transferTo` with no loop. A test with a small file and a fast reader passes, because one call moves all the bytes. With a full socket, a call moves a part or 0 bytes: 1,742,920 of 67,108,864 bytes in `PartialTransferDemo`. The client then gets a file that is too short. Loop until the count is sent.",
 "compare": {
  "title": "The transfer loop of the lab",
  "java": {"title": "transferFully in Java", "src": FS_J},
  "kotlin": {"title": "FileSender.kt, the solution of the lab", "src": FS_K},
  "note": "The two versions call the same method of the JDK. The Kotlin version is the solution of the lab, and its tests pass. The Java version has no file in the lab: `ZeroCopyDemo.java` runs the same loop with no `position`.\n\nThe loop is for a blocking target. For a non-blocking socket, add the wait for `OP_WRITE` of `PartialTransferDemo`, in Java and in Kotlin."
 },
 "worked": {
  "title": "Build the logbook download of the lab",
  "steps": [
   {"say": "The requirement: 20 clients ask for a logbook at the same moment. Each export makes a query of 100 ms, and the database permits 4 queries at the same moment. With a virtual thread for each connection and no limit, `ExportLimitDemo` measured 20 queries at the same moment.",
    "code": W1_K, "lang": "kotlin", "alt_lang": "java", "alt_code": W1_J},
   {"say": "Put a semaphore before the query, with as many permits as the database gives. Release the permit in `finally`, so that an error does not lose it. The Kotlin code is the solution of the lab. The Java code is the task of the demo: 536 ms, with 4 queries at the most.",
    "code": W2_K, "lang": "kotlin", "alt_lang": "java", "alt_code": W2_J},
   {"say": "Send the file with `transferTo` in a loop. The channel of the lab is a blocking channel on a virtual thread, so the loop needs no selector. A slow client then parks one virtual thread. The test channel of the lab takes 4 KiB for each write, so 1 MiB needs 256 calls.",
    "code": FS_K, "lang": "kotlin", "alt_lang": "java", "alt_code": W3_J},
   {"say": "Check the cost of the idle connections. The third test of the lab opens 300 connections that send nothing, and it passes with the stub: fewer than 40 new platform threads. `PollerDemo` shows the reason: 2,000 parked readers and 21 platform threads.",
    "code": W4, "lang": "text"}
  ]
 },
 "lab": {
  "title": "Send logbooks with transferTo on virtual threads, with a limit",
  "minutes": 12,
  "files": [f"{lab}/main/{K}/FileSender.kt", f"{lab}/main/{K}/LogbookServer.kt"],
  "run": "./gradlew :nio:test --tests 'workbench.nio.l08.*' --offline",
  "steps": [
   "Run the tests. Two of three fail: one with `NotImplementedError`, and the download test with `but was: []`.",
   "Read the test of the 300 idle connections. It passes with the stub.",
   "Write `FileSender.transferFully` as a loop, and return the number of calls. Run the tests.",
   "The download test now fails with `[exports running at once] Expecting actual: 20`. Add a `Semaphore` to `LogbookServer.export`.",
   "Run the tests until all three pass."
  ],
  "hints": [
   "`transferTo` returns the bytes of this call. Add them to `sent`, and start the next call at `position + sent`.",
   "Call `acquire()` before `measured { }`, and `release()` in a `finally`. A thread that waits for a permit is then not counted as an export.",
   "Use `java.util.concurrent.Semaphore` with `maxConcurrentExports` permits. A virtual thread that waits in `acquire()` is parked."
  ],
  "done_when": "All three tests in `LogbookServerTest` pass in two runs, and you saw the 20 of step 4."
 },
 "drill": {
  "title": "Write the transfer loop from memory",
  "minutes": 4,
  "prompt": "Close this page. Write `transferFully(file, position, count, target)`: it sends `count` bytes of a `FileChannel` with `transferTo` and returns the number of calls. Then answer two questions. Why is the loop necessary? When must the bytes go through a buffer of your program?",
  "answer": {"lang": "kotlin", "src": FS_K + NOTE_K, "alt": {"lang": "java", "src": FS_J + NOTE_K}}
 },
 "recap": [
  "`transferTo` sent 64 MiB to a socket in 1 call with 0 bytes through a buffer of the program, where a loop needed 2,048 calls.",
  "Behind `transferTo` is `sendfile`, which copies inside the kernel and can move a part of the bytes, so the call goes in a loop.",
  "epoll and kqueue report that a socket is ready, and your thread then reads. io_uring reports that the read is done.",
  "One factory and one channel class select the transport of Netty: NIO, kqueue and epoll for readiness, and io_uring for completion.",
  "A blocked read parks its virtual thread, and one `Read-Poller` thread waited for 2,000 sockets on the test Mac.",
  "The place where a service waits selects the model, and with virtual threads you add the limit: a semaphore kept 20 exports at 4 queries."
 ],
 "quiz": [
  {"q": "`file.transferTo(0, size, socket)` returns a number that is less than `size`. What does that mean?",
   "options": ["An error is the cause, so the program must close the socket and report the failure to the client",
               "The file is damaged", "It moved a part of the bytes, and the program calls it again from the new position",
               "The operating system has no `sendfile`"],
   "answer": 2,
   "why": "`transferTo` returns the number of bytes that it moved, and the Javadoc names a non-blocking target with a full output buffer as one cause. In `PartialTransferDemo`, four calls moved 1,742,920 of 67,108,864 bytes, and call 5 moved 0."},
  {"q": "On Linux, `transferTo` sends a file to a socket. Why does no byte of the file cross your program?",
   "options": ["The JDK maps the file into the memory of the program and gives the socket a pointer, so no copy is necessary",
               "The JDK uses a direct buffer", "The socket reads the disk with no help of the kernel",
               "`sendfile` copies between the two file descriptors inside the kernel"],
   "answer": 3,
   "why": "The source of JDK 25 for Linux calls `sendfile`. Its man page says that the copy is done within the kernel, where `read` and `write` move the data to user space and back. This lesson read the two sources and did not run Linux."},
  {"q": "An event says that a socket is readable. No byte is in your buffer yet. Which interfaces have this shape?",
   "options": ["`io_uring`, because its second queue lists each socket that the kernel found ready for the next read",
               "`epoll` on Linux and `kqueue` on macOS", "`sendfile` and `splice`", "No interface: each one moves the bytes first"],
   "answer": 1,
   "why": "`epoll` and `kqueue` report readiness, and your thread then calls `read`. In `ReadinessCompletionDemo`, the buffer had 0 bytes after `select()`, and `read()` moved the 11. `io_uring` reports completion: the event has the result of the read."},
  {"q": "10,000 requests run on virtual threads. Each one calls a service that permits 100 calls at the same moment. What protects the service?",
   "options": ["Nothing is necessary, because a virtual thread is cheap and the scheduler of the JDK limits the calls", "A `Semaphore(100)` before the call",
               "A fixed pool of 100 virtual threads", "The system property `jdk.virtualThreadScheduler.parallelism` with the value 100"],
   "answer": 1,
   "why": "Virtual threads have no limit of their own. In lesson io-06, a `Semaphore(20)` kept 200 virtual threads at 20 calls. In `ExportLimitDemo`, `Semaphore(4)` kept 20 exports at 4 queries. The other threads are parked while they wait.",
   "from": "io-06"},
  {"q": "A colleague wants to change a Netty server on Linux from the NIO transport to io_uring, because it is newer. What is the correct next step?",
   "options": ["Change the factory and the channel class, and measure your own load in more than one round",
               "Change it at once, because a completion interface is faster than a readiness interface in each case and for each load",
               "Write each handler again for the new transport", "Refuse, because Netty has only the NIO transport"],
   "answer": 0,
   "why": "The transport is one factory and one channel class, and the handlers stay the same. This lesson has no measurement of io_uring. On the test Mac, NIO took 22 to 91 ms and kqueue 17 to 58 ms for the same file, so the ranges overlap. A different transport is a question for a measurement."}
 ],
 "flashcards": [
  {"front": "What does `FileChannel.transferTo` do?", "back": "It asks the operating system to move bytes from a file to a channel. With a socket as the target, no byte goes through a buffer of your program: 1 call for 64 MiB in `ZeroCopyDemo`."},
  {"front": "Why is `transferTo` in a loop?", "back": "It can move fewer bytes than you asked for, or 0. Call it again from `position + sent`. On a non-blocking socket, wait for `OP_WRITE` after a 0."},
  {"front": "Which system call is behind `transferTo` on Linux?", "back": "`sendfile`, after a try of `copy_file_range` (source of JDK 25). It copies between two file descriptors inside the kernel."},
  {"front": "Readiness or completion?", "back": "Readiness (epoll, kqueue): the event says that a socket is ready, and your thread then calls `read`. Completion (io_uring): you give the buffer first, and the event says that the read is done."},
  {"front": "How do you select the transport of a Netty 4.2 server?", "back": "With one `IoHandlerFactory` and one channel class, for example `EpollIoHandler.newFactory()` and `EpollServerSocketChannel`. `Epoll.isAvailable()` says if the computer has it."},
  {"front": "Where does a virtual thread wait in a blocking socket read?", "back": "`NioSocketImpl.implRead` calls `Poller.poll`, which registers the socket and parks the virtual thread. A poller thread wakes it when a byte arrives."},
  {"front": "Which limit does each server model have?", "back": "A pool: its size. An event loop: it never waits. Virtual threads: none, so you add a semaphore before each slow service."}
 ],
 "terms": [
  {"term": "System call", "plain": "A call from your program into the operating system, for example to read a file or to write to a socket."},
  {"term": "Kernel", "plain": "The core of the operating system. It owns the files and the sockets."},
  {"term": "Zero-copy", "plain": "A file goes to a socket, and no byte goes through a buffer of your program."},
  {"term": "File descriptor", "plain": "The number that the operating system gives an open file or socket."},
  {"term": "Readiness", "plain": "The event says that a socket is ready. Your thread then makes the read or the write. epoll and kqueue work this way."},
  {"term": "Completion", "plain": "You give the request with its buffer first. The event says that the work is done. io_uring works this way."},
  {"term": "Transport", "plain": "The part of Netty that waits for events and moves the bytes: NIO, kqueue, epoll or io_uring."},
  {"term": "Poller", "plain": "The part of the JDK that waits for sockets and wakes the virtual thread of a socket that is ready."}
 ],
 "explain_back": {
  "prompt": "A colleague says that virtual threads made event loops unnecessary, and that io_uring is the next free gain in speed. Explain what this lesson measured about the two claims, and what it only read in a source.",
  "answer": "A virtual thread that blocks in a socket read is parked, and a poller thread of the JDK waits for its socket. On the test Mac, one `Read-Poller` thread waited for 2,000 sockets, and the JVM had 21 platform threads. So the event loop is still there, inside the JDK, and your code can stay in the blocking style. Virtual threads have no limit of their own, so a semaphore before each slow service is necessary. About io_uring, this lesson has only sources. epoll and kqueue report that a socket is ready, and io_uring reports that a read is done, so one system call can carry a batch of requests. That helps a program that makes a lot of system calls, and it changes nothing for a request that waits 100 ms for a query. In Netty, the transport is one factory and one channel class. On the test Mac, NIO and kqueue were in the same range of times. Only a measurement with your own load on Linux can answer the question."
 },
 "deeper": {
  "minutes": 8,
  "body": "Eight details behind this lesson. The first three are from sources, and they are not measured on the test Mac.\n\nThe [native code for Linux](" + SENDFILE_LINUX + ") in JDK 25 tries `copy_file_range` first, if the C library has it. It goes on to `sendfile` after the error codes `EINVAL`, `ENOSYS`, `EXDEV` and `EOPNOTSUPP`. When `sendfile` gives `EAGAIN`, the method reports that the target is not ready. The [man page of sendfile](" + MAN_SENDFILE + ") gives the limit of one call: 2,147,479,552 bytes.\n\n[epoll(7)](" + MAN_EPOLL + ") has two modes. Level-triggered is the default: `epoll_wait` reports a socket as long as it is ready. Edge-triggered reports only a change, so the program reads until `EAGAIN`. The flag `EPOLLONESHOT` turns a socket off after one event, until the program arms it again.\n\nIn Netty 4.2.20, [IoUringFileRegion](" + N_URING_FR + ") opens a pipe. One `splice` request moves bytes from the file to the pipe, and a second request moves them from the pipe to the socket. Each result comes back as a completion. The epoll transport calls `sendfile` in its [native code](" + N_EPOLL_C + ") and calls again after `EINTR`. When the socket takes no more bytes, the [channel](" + N_EPOLL + ") waits for the event `EPOLLOUT`.\n\nThe [source of Poller](" + POLLER + ") in JDK 25 has two modes. In `SYSTEM_THREADS`, the pollers are platform threads: `Read-Poller` and `Write-Poller`. In `VTHREAD_POLLERS`, a platform thread `MasterPoller` has sub-pollers that are virtual threads. The system property `jdk.pollerMode` selects the mode, and `jdk.readPollers` sets the number of read pollers, as a power of 2. The test Mac showed the names of the first mode.\n\nThe [provider for Linux](" + POLLPROV_LINUX + ") selects the second mode when the JVM supports continuations, with an `EPollPoller`. This lesson did not run the second mode.\n\nThe [native code for macOS](" + SENDFILE + ") returns the number of bytes when `sendfile` moved some bytes and then found a full socket. It reports a full socket only when no byte moved. That fits the output of `PartialTransferDemo`: some calls with bytes, and then a call with 0.\n\nA demo can fail on the number of connections before it shows a thread. The first form of `PollerDemo` opened 2,000 connections at the same moment, and on the test Mac it printed `Connection reset by peer (connect failed)` and did not end. The command `sysctl kern.ipc.somaxconn` printed 128 there. The demo now opens one connection after the other. With 5,000 readers, two of three runs stopped with `BindException: Can't assign requested address`.\n\nThe sender in `ZeroCopyDemo` also prints its CPU time. With 256 MiB, the sender used 60 to 71 ms with `transferTo` and 102 to 118 ms with the loop. With 64 MiB, the two were 25 to 26 ms and 25 to 30 ms."
 },
 "sources": [
  {"title": "sendfile(2): the Linux man page", "url": MAN_SENDFILE},
  {"title": "epoll(7): the Linux man page", "url": MAN_EPOLL},
  {"title": "io_uring(7): the Linux man page", "url": MAN_URING},
  {"title": "FileDispatcherImpl.c for Linux in JDK 25: transferTo0", "url": SENDFILE_LINUX},
  {"title": "Netty 4.2 Migration Guide", "url": N_MIG}
 ]
}
out = ROOT / "content/lessons/io-08.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
