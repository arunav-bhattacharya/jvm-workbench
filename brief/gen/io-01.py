"""Lesson io-01, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/io-01.py

Each number in this lesson comes from a run on the test Mac (Apple M2 Max, 12 cores, macOS 27.0.1,
OpenJDK 25.0.5). The runs are listed in brief/retrofit/io-01.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, figure

lab = "labs/nio/src"
P = "java/workbench/nio/l01"
K = "kotlin/workbench/nio/l01"
read = lambda p: (ROOT / p).read_text()
demo = lambda name: f"./gradlew :nio:demo -Pmain=workbench.nio.l01.{name}"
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
J_ECHO = '''try (ServerSocket server = new ServerSocket(8080)) {
    while (true) {
        Socket socket = server.accept();          // waits until a client connects
        pool.execute(() -> echo(socket));         // one task for each connection
    }
}

static void echo(Socket socket) {
    try (socket; var in = new BufferedReader(new InputStreamReader(socket.getInputStream(), UTF_8))) {
        var out = socket.getOutputStream();
        String line;
        while ((line = in.readLine()) != null) {  // waits until the client sends a line
            out.write((line + "\\n").getBytes(UTF_8));
        }
    } catch (IOException e) {
        // the client went away
    }
}'''
K_ECHO = '''ServerSocket(8080).use { server ->
    while (true) {
        val socket = server.accept()              // waits until a client connects
        pool.execute { echo(socket) }             // one task for each connection
    }
}

fun echo(socket: Socket) {
    try {
        socket.use { s ->
            val reader = s.getInputStream().bufferedReader(UTF_8)
            val out = s.getOutputStream()
            while (true) {
                val line = reader.readLine() ?: break   // waits until the client sends a line
                out.write("$line\\n".toByteArray(UTF_8))
            }
        }
    } catch (e: IOException) {
        // the client went away
    }
}'''

S0 = f"""A blocking server holds one thread for each open connection, also when the client sends nothing. Run `ThreadPerConnectionDemo`, and 2,000 idle clients hold 2,000 threads.

The example is an echo server: a server that sends each line back to its client. One thread accepts the connections. A thread pool runs one task for each connection.

{pair(J_ECHO, K_ECHO)}

Two calls wait: `accept()` waits for a client, and `readLine()` waits for a line. A call that makes its thread wait is a blocking call.

What does the thread do in `readLine()`? Nothing. The kernel is the core of the operating system. It keeps a receive buffer for each socket, and a socket is the handle of one end of a connection. A read copies bytes from that buffer. If the buffer is empty, the kernel takes the thread off the processor until bytes arrive.

Many clients keep a connection open between two requests, so that the next request starts faster. This is a keep-alive connection. Its thread waits in the read for all of that time. The design has a name: thread-per-connection.

The demo connects 2,000 clients that send no byte. On the test Mac (Apple M2 Max, 12 cores, JDK 25), it printed:

```text
platform thread per connection:
   2,000 idle clients connected
   platform threads: 6 before, 2,007 now
   a handler blocked in read() reports state RUNNABLE
```

A platform thread is a Java thread that is one thread of the operating system. The count went from 6 to 2,007: one thread for each client, and one thread that accepts. Six runs printed the same two counts. No thread did work.

Next action: run the box below, and write the thread count that you expect for 5,000 clients."""

CL = [(100, 107), (500, 507), (1_000, 1_007), (2_000, 2_007), (5_000, 5_007)]
rows0 = [(f"{c:,} idle clients", t, f"{t:,} threads", "sky") for c, t in CL]
aria0 = ("Bars: the platform threads of the demo with idle clients. 100 clients: 107 threads. 500 clients: 507. "
         "1,000 clients: 1,007. 2,000 clients: 2,007. 5,000 clients: 5,007. Each client adds one thread.")
FIG0 = figure("Each idle client holds one platform thread: 2,000 clients, 2,007 threads",
              "The platform threads of `ThreadPerConnectionDemo` while its clients are connected and send nothing.",
              bars(rows0, 5_007, aria0, accent=3), bars(rows0, 5_007, aria0, accent=3, wide=False),
              "Five launches on the test Mac, with `-Pargs=100`, `500`, `1000`, no argument and `5000`. The JVM had 6 threads before the clients connected.")

# ------------------------------------------------------------------ part 2
S1 = """Do not read the state `RUNNABLE` as work. A platform thread that waits in a socket read reports `RUNNABLE`.

The last line of the demo shows it: `a handler blocked in read() reports state RUNNABLE`. Each of the 2,000 handlers waited, and each one reported this state.

Why? The thread waits in native code of the JDK, in the method `SocketDispatcher.read0`. Native code is code that is not Java bytecode. The JVM does not see what a thread does there, so it reports `RUNNABLE`.

A thread dump shows the same. A thread dump is a list of the threads of a JVM, each with its state and its stack. The JDK tool `jcmd` prints it. On the test Mac, the dump of the demo with 300 idle clients had 300 entries of this form. The lines are shortened here:

```text
"pool-1-thread-7" #29 ... runnable
   java.lang.Thread.State: RUNNABLE
	at sun.nio.ch.SocketDispatcher.read0(Native Method)
	at sun.nio.ch.NioSocketImpl.implRead(NioSocketImpl.java:305)
	at java.net.Socket$SocketInputStream.read(Socket.java:958)
	at workbench.nio.l01.ThreadPerConnectionDemo.lambda$run$1(ThreadPerConnectionDemo.java:43)
	at java.util.concurrent.ThreadPoolExecutor$Worker.run(ThreadPoolExecutor.java:614)
```

So how do you see that a server waits? Use two facts together:

- Count the threads that have `read0` at the top of the stack.
- Read the load of the processor. Many `RUNNABLE` threads on an idle processor are threads that wait.

The limit: the stack shows where a thread is. It does not show how long the thread was there. Take a second dump after 10 seconds, and compare the two.

Next action: do the box below, and count the threads that wait in a read."""

def stack(wide):
    label = ("The stack of one handler thread, from top to bottom. The JVM reports the state RUNNABLE. The top frame is "
             "SocketDispatcher.read0, native code, where the thread waits. Below it: NioSocketImpl.implRead, the socket code of "
             "the JDK. Then the lambda of ThreadPerConnectionDemo, the handler. At the bottom: ThreadPoolExecutor Worker.run, the pool thread.")
    w, x = (440, 130) if wide else (320, 10)
    s = Svg(700 if wide else 340, 286, label)
    rows = [("State: RUNNABLE", "what the JVM reports", "acc"),
            ("SocketDispatcher.read0", "native code: the thread waits here", "stone"),
            ("NioSocketImpl.implRead", "the socket code of the JDK", "stone"),
            ("ThreadPerConnectionDemo lambda", "your handler: the call to read()", "sky"),
            ("ThreadPoolExecutor Worker.run", "the thread of the pool", "mint")]
    for i, (t, sub, hue) in enumerate(rows):
        s.card(x, 8 + i * 55 + (6 if i else 0), w, 46, t, hue, sub=sub)
    return s.svg()

FIG1 = figure("The handler waits in the native method read0, and the JVM reports RUNNABLE",
              "One entry of the thread dump: the state, and then the stack from its top to its bottom.",
              stack(True), stack(False),
              "From `jcmd ... Thread.print` on the test Mac, with 300 idle clients. 300 of the 300 handler threads had this stack.")

# ------------------------------------------------------------------ part 3
has("LittlesLawDemo", "java", "run(800, 150, 0);", "run(800, 630, 0);", "run(800, 630, 200);")
has("LittlesLawDemo", "kt", "littlesLaw(800, 150, 0)", "littlesLaw(800, 630, 0)", "littlesLaw(800, 630, 200)")
S2 = """Count the threads of a blocking server with Little's law: requests in service = requests each second x seconds for each request.

Example: a server gets 800 requests each second. One request takes 150 ms, and most of that time is a wait for a slow service. 800 x 0.15 s = 120 requests in service. Some servers lend a thread to a request only for the time of the request. This design is thread-per-request, and it needs 120 threads here.

Then the slow service has a bad day, and one request takes 630 ms. 800 x 0.63 s = 504 threads. The traffic is the same, and the processor does no more work. The added threads all wait.

`LittlesLawDemo` runs the two cases with a sleep in the place of the wait. Then it runs the bad day on a pool of 200 threads. On the test Mac, it printed:

```text
800 requests/s x 150 ms = 120 by Little's law. No limit: 124 in service (average), 129 threads, 0 in the queue after 3.6 s
800 requests/s x 630 ms = 504 by Little's law. No limit: 508 in service (average), 514 threads, 0 in the queue after 3.6 s
800 requests/s x 630 ms = 504 by Little's law. Pool of 200: 200 in service (average), 200 threads, 1,676 in the queue after 3.6 s
```

The measured averages are a little above the law, because a sleep of 150 ms takes a little more than 150 ms. In four runs, the averages were 124 to 125 and 508 to 511.

The pool of 200 did not keep up. All 200 threads waited, and 1,676 requests were in the queue after 3.6 seconds. In four runs, the queue had 1,676 to 1,817 requests. To a caller, this server is down, and its processor is idle.

Thread-per-connection needs more threads than the law gives, because it pays for each open connection. Example: 10,000 clients each keep one connection open and send one request each 10 seconds. That is 1,000 requests each second. At 150 ms for a request, 150 requests are in service. The server holds 10,000 threads, and 9,850 of them wait in a read.

Tomcat, a Java web server, has one setting for each number. Its documentation gives the defaults: `maxThreads` is 200, and `maxConnections` is 8,192.

Next action: run the box below, and calculate the second result before you run it."""

rows2 = [("A usual day: 150 ms", 124, "124 threads", "sky"), ("A bad day: 630 ms", 508, "508 threads", "sky")]
aria2 = ("Bars: threads that wait at 800 requests each second. With 150 ms for a request: 124 threads on average. "
         "With 630 ms for a request: 508 threads. A dashed mark shows a pool of 200 threads, between the two.")
FIG2 = figure("The same 800 requests each second held 124 threads on a usual day and 508 on a bad day",
              "The average number of requests in service, each on its own thread, with 150 ms and with 630 ms for a request. The dashed mark is a pool of 200 threads.",
              bars(rows2, 560, aria2, accent=1, ref=(200, "a pool of 200")),
              bars([("150 ms", 124, "124 threads", "sky"), ("630 ms", 508, "508 threads", "sky")], 560, aria2, accent=1, wide=False, ref=(200, "a pool of 200")),
              "One run of `LittlesLawDemo` on the test Mac. Little's law gives 120 and 504. With the pool of 200, 1,676 requests were in the queue after 3.6 seconds.")

# ------------------------------------------------------------------ part 4
S3 = """Ask the demo for 10,000 idle clients, and the server with platform threads stops before the end. On the test Mac, it stopped at 8,161 handler threads:

```text
[6.440s][warning][os,thread] Failed to start thread "Unknown thread" - pthread_create failed (EAGAIN) for attributes: stacksize: 2048k, guardsize: 16k, detached.
platform thread per connection:
   stopped at 8,161 handler threads: java.lang.OutOfMemoryError: unable to create native thread: possibly out of memory or process/resource limits reached
   platform threads: 6 before, 8,167 now
```

Three runs stopped at the same count. The error has the name `OutOfMemoryError`, and memory was not the cause. The cause was a limit of macOS for the threads of one process. On the test Mac, `sysctl kern.num_taskthreads` printed 8192. The other threads below that limit are threads of the JVM that the count does not show, for example the threads of the garbage collector.

This problem has a name: C10K, for ten thousand clients at the same time. Dan Kegel wrote the web page "The C10K problem". The page has a copyright from 1999, and it says that hardware was no longer the bottleneck. The design with one thread for each client was the bottleneck.

How much memory does a waiting thread use? The JVM printed `stacksize: 2048k` in the warning: it reserves 2,048 KB of address space for the stack of each thread. A reserved address is not memory in use. With 2,000 idle clients, the JVM of the demo had 2,028 threads, and their stacks used 122,944 KB. That is about 61 KB for each thread. "Go deeper" has the command for this number.

So on this Mac the limit of threads came first, and memory came second. Your computer can have other limits. The count where your run stops is the number to write down.

Next action: run the box below, and write the count where the first server stops."""

rows3 = [("2,000 clients", 2_000, "2,000 handlers", "sky"), ("5,000 clients", 5_000, "5,000 handlers", "sky"),
         ("10,000 clients", 8_161, "8,161 handlers", "sky")]
aria3 = ("Bars: handler threads that the server started. For 2,000 clients: 2,000. For 5,000 clients: 5,000. "
         "For 10,000 clients: 8,161, and then the JVM did not start one more thread. A dashed mark shows 10,000.")
FIG3 = figure("For 10,000 clients, the server started 8,161 handler threads and then no more",
              "Handler threads that `ThreadPerConnectionDemo` started with one platform thread for each connection. The dashed mark is 10,000.",
              bars(rows3, 10_000, aria3, accent=2, ref=(10_000, "asked: 10,000")),
              bars(rows3, 10_000, aria3, accent=2, wide=False, ref=(10_000, "asked: 10,000")),
              "Measured on the test Mac. Three runs with `-Pargs=10000` stopped at 8,161. The limit of macOS for the threads of one process is 8,192 here.")

# ------------------------------------------------------------------ part 5
has("ReadinessDemo", "java", "int ready = selector.select();", "client.configureBlocking(false);")
has("ReadinessDemo", "kt", "val ready = selector.select()", "client.configureBlocking(false)")
S4 = f"""Take the wait out of the read, and one thread can serve all connections. Two changes do it:

1. Put each socket in non-blocking mode. A read on an empty buffer then returns at once, with 0 bytes.
2. Ask the kernel one question: which of these sockets are ready now?

The answer of the kernel is a readiness notification. Kegel's page names the system calls that give it: `select`, `poll`, `kqueue` and `epoll`. In Java, a `Selector` asks the question. The JDK source builds the selector on `epoll` for Linux and on `kqueue` for macOS.

{pair('''client.configureBlocking(false);    // a read on this channel never waits
int ready = selector.select();      // the one place where this thread waits''', '''client.configureBlocking(false)     // a read on this channel never waits
val ready = selector.select()       // the one place where this thread waits''')}

`ReadinessDemo` registers 2,000 idle clients with one selector. Then one client sends one line. On the test Mac, it printed:

```text
the selector of this computer: KQueueSelectorImpl
2,000 idle clients connected. Platform threads: 6 before, 7 now
client 1,000 sends one line
   select() returned 1 ready channel of 2,000, and the loop read 5 bytes
client 1,000 got: ping
```

One added thread held 2,000 connections. `select()` returned 1 channel of 2,000, and the thread did work only for that channel. With 5,000 clients, the count was also 7.

A thread that repeats this cycle is an event loop: it waits for ready sockets, serves each one, and waits again.

The price is in your code. An event loop must never block on one socket, because the other 1,999 connections wait with it. A read can also return a part of a line. So the code keeps a record of the progress of each connection.

The lesson on NIO builds this server by hand. Netty, Vert.x and Jetty are libraries and servers that give you the loop.

Next action: run the box below, and write the two thread counts."""

def ready(wide):
    label = ("Flow: three of 2,000 clients on the left. Client 999 and client 1,001 are idle. Client 1,000 sends the line ping. "
             "In the middle, kqueue in the kernel watches the 2,000 sockets. On the right, the event loop is one thread, "
             "and its call to select returned 1 ready channel.")
    if wide:
        s = Svg(700, 178, label)
        for i, (t, sub, hue) in enumerate([("client 999", "idle", "stone"), ("client 1,000", "sends ping", "acc"), ("client 1,001", "idle", "stone")]):
            y = 10 + i * 56
            s.card(20, y, 170, 46, t, hue, sub=sub)
            s.line(190, y + 23, 250, y + 23, "ln" if i == 1 else "ln-b", head=(i == 1))
        s.card(255, 10, 190, 158, "kqueue", "butter", sub="watches 2,000 sockets")
        s.line(445, 89, 505, 89, "ln", head=True)
        s.card(510, 10, 170, 158, "event loop", "mint", sub="1 thread")
        s.text(595, 140, "select() returned 1", "cap sm")
        return s.svg()
    s = Svg(340, 262, label)
    s.text(170, 16, "three of the 2,000 clients", "cap sm mute")
    for i, (t, sub, hue) in enumerate([("999", "idle", "stone"), ("1,000", "sends ping", "acc"), ("1,001", "idle", "stone")]):
        x = 10 + i * 108
        s.card(x, 24, 104, 46, t, hue, sub=sub)
        s.line(x + 52, 70, x + 52, 96, "ln" if i == 1 else "ln-b", head=(i == 1))
    s.card(10, 102, 320, 46, "kqueue", "butter", sub="watches 2,000 sockets")
    s.line(170, 148, 170, 174, "ln", head=True)
    s.card(10, 180, 320, 46, "event loop", "mint", sub="1 thread")
    s.text(170, 248, "select() returned 1", "cap sm")
    return s.svg()

FIG4 = figure("One thread watches 2,000 sockets, and select() returns only the 1 that is ready",
              "Three of the 2,000 clients, the kernel, and the one thread of `ReadinessDemo`. A solid line is a call with data.",
              ready(True), ready(False),
              "`ReadinessDemo` on the test Mac, where the selector of the JDK uses kqueue. The JVM had 6 platform threads before and 7 with the 2,000 clients.")

# ------------------------------------------------------------------ part 6
has("ThreadPerConnectionDemo", "java", "Executors.newVirtualThreadPerTaskExecutor()", "Executors.newCachedThreadPool()")
has("ThreadPerConnectionDemo", "kt", "Executors.newVirtualThreadPerTaskExecutor()", "Executors.newCachedThreadPool()")
S5 = f"""Keep the blocking code, and change the pool to virtual threads. The second half of `ThreadPerConnectionDemo` does this, and the handler code is the same:

{pair('''// before: a new platform thread when no thread is free
ExecutorService pool = Executors.newCachedThreadPool();
// after: a new virtual thread for each task
ExecutorService pool = Executors.newVirtualThreadPerTaskExecutor();''', '''// before: a new platform thread when no thread is free
val pool = Executors.newCachedThreadPool()
// after: a new virtual thread for each task
val pool = Executors.newVirtualThreadPerTaskExecutor()''')}

On the test Mac, the second half printed:

```text
virtual thread per connection:
   2,000 idle clients connected
   platform threads: 6 before, 22 now
   a handler blocked in read() reports state WAITING
```

A virtual thread is a thread that the JDK runs on a platform thread, its carrier. Oracle's guide to virtual threads gives the rule: when a virtual thread calls a blocking read, the Java runtime suspends it. Then the carrier is free for other virtual threads. So the JDK runs the readiness cycle for you.

What are the 22 threads? The thread dump listed them: the 6 from the start, the acceptor, 12 carriers (one for each core), a `Read-Poller`, a `Write-Poller` and a `VirtualThread-unblocker`. With 10,000 clients, the count was also 22.

So two designs hold 10,000 connections:

- An event loop: few threads, and code that never blocks.
- Virtual threads: the blocking code of the echo server, and a thread that costs little while it waits.

Neither design makes one request faster. The guide says that virtual threads "exist to provide scale (higher throughput), not speed (lower latency)". A request that waits 120 ms for a slow service still waits 120 ms. A limit behind the server also stays. If the database has 20 connections, put a semaphore of 20 permits around the database call.

For a new blocking server, start with virtual threads. Use an event loop library when the server is on one, or when a measurement shows that you need it. With 50 connections that do not grow, one platform thread for each connection is still good.

Next action: do the box below, and choose a design for each of its three servers."""

rows5 = [("Platform thread per connection", 2_007, "2,007", "sky"), ("Virtual thread per connection", 22, "22", "mint"),
         ("One event loop", 7, "7", "mint")]
aria5 = ("Bars: platform threads of the JVM with 2,000 idle clients. One platform thread for each connection: 2,007. "
         "One virtual thread for each connection: 22. One event loop with a selector: 7.")
FIG5 = figure("2,000 idle clients held 2,007 platform threads, 22 with virtual threads, and 7 with one event loop",
              "Platform threads of the JVM while 2,000 clients are connected and send nothing. The JVM had 6 before the clients.",
              bars(rows5, 2_007, aria5, accent=1), bars(rows5, 2_007, aria5, accent=1, wide=False),
              "`ThreadPerConnectionDemo` and `ReadinessDemo` on the test Mac with 12 cores. The 22 include 12 carrier threads, so the count changes with the cores of your computer.")

# ------------------------------------------------------------------ the record
L = {
 "id": "io-01",
 "format": 2,
 "title": "Blocking IO, threads and the C10K problem",
 "minutes": 65,
 "goal": "By the end, you can count the threads that a blocking server needs, with Little's law and with the number of open connections. You can explain why 10,000 idle connections stop a server with one thread for each connection, and name two designs that hold them.",
 "before": [
  {"id": "exec-01", "idea": "A thread pool is a set of threads that run the tasks that you give to it."},
  {"id": "exec-03", "idea": "Little's law: the requests in a system are the arrival rate times the time that each request stays."},
  {"id": "vt-02", "idea": "A virtual thread runs on a carrier thread, and it leaves the carrier while it waits."}
 ],
 "warmup": {
  "q": "A server gives each connection its own platform thread. 2,000 clients connect and send nothing. What does `Thread.getState()` report for a handler thread that waits in `read()`?",
  "options": ["`WAITING`, because the thread waits for bytes", "`BLOCKED`, because the read is a blocking call", "`RUNNABLE`, the same as a thread that does work", "`TIMED_WAITING`, because a socket has a time limit"],
  "answer": 2,
  "why": "On the test Mac, the handler reported `RUNNABLE`, and the JVM had 2,007 platform threads for 2,000 idle clients. The thread waits in native code, and the JVM does not see what a thread does there. So a thread dump of an idle server shows many `RUNNABLE` threads."
 },
 "sections": [
  {"h": "A blocked read holds one thread", "body": S0, "figure": FIG0,
   "try": {"title": "Count the threads of 2,000 idle clients", "minutes": 4,
    "steps": ["Open `ThreadPerConnectionDemo` in the labs project, and find the two calls that wait.",
              "Run the command of the box from the `labs` folder, and read the first four lines.",
              "Add `-Pargs=5000` to the command, and run it again."],
    "code": jv("ThreadPerConnectionDemo"),
    "expect": "With 2,000 clients, the first half prints `platform threads: 6 before, 2,007 now`. With 5,000 clients, the test Mac printed `6 before, 5,007 now`. The second half of the output is for the last part of this lesson. Your count before the clients can be different from 6."}},
  {"h": "A waiting thread reports RUNNABLE", "body": S1, "figure": FIG1,
   "try": {"title": "Find the waiting threads in a thread dump", "minutes": 5,
    "steps": ["Run the first command of the box. The demo holds 300 connections for 20 seconds, two times.",
              "When the demo prints `holding the connections` the first time, run the second command in a second terminal.",
              "When the demo prints `holding the connections` the second time, run the second command again."],
    "code": {"lang": "bash", "title": "two terminals", "src": "# terminal 1, in the labs folder\n./gradlew :nio:demo -Pmain=workbench.nio.l01.ThreadPerConnectionDemo -Pargs='300 20'\n\n# terminal 2: count the threads that wait in a socket read\njcmd workbench.nio.l01.ThreadPerConnectionDemo Thread.print | grep -c NioSocketImpl.implRead\n"},
    "expect": "On the test Mac, the first count was 300 and the second count was 0. `Thread.print` lists only platform threads, and the second half of the demo uses virtual threads. To see them, run `jcmd workbench.nio.l01.ThreadPerConnectionDemo Thread.dump_to_file -overwrite dump.txt`. On the test Mac, that file had 300 virtual threads with `NioSocketImpl.implRead` in the stack, each in the state `WAITING`."}},
  {"h": "Little's law counts the threads", "body": S2, "figure": FIG2,
   "refs": [{"title": "Apache Tomcat 11 configuration reference: the HTTP connector", "url": "https://tomcat.apache.org/tomcat-11.0-doc/config/http.html", "kind": "docs"}],
   "try": {"title": "Calculate, then measure", "minutes": 4,
    "steps": ["Run the command of the box, and compare the three lines with the text above.",
              "Calculate the requests in service for 300 requests each second and 150 ms for each request.",
              "Add `-Pargs='300 150 0'` to the command, and run it."],
    "code": jv("LittlesLawDemo"),
    "expect": "Little's law gives 300 x 0.15 s = 45. On the test Mac, four runs printed `47 in service (average)`, with 49 to 54 threads. The three arguments are the requests each second, the milliseconds for each request, and the size of the pool. A pool size of 0 means no limit."}},
  {"h": "C10K: ten thousand clients stop the server", "body": S3, "figure": FIG3,
   "refs": [{"title": "The C10K problem (Dan Kegel)", "url": "https://www.kegel.com/c10k.html", "kind": "read"}],
   "try": {"title": "Find the thread limit of your computer", "minutes": 4,
    "steps": ["Run the command of the box from the `labs` folder. On the test Mac, the run took about 10 to 30 seconds.",
              "Write the count after `stopped at`, or write that the first half did not stop.",
              "On macOS, run `sysctl kern.num_taskthreads`, and compare the two numbers."],
    "code": {"lang": "bash", "title": "terminal", "src": "./gradlew :nio:demo -Pmain=workbench.nio.l01.ThreadPerConnectionDemo -Pargs=10000\n"},
    "expect": "On the test Mac, the first half printed `stopped at 8,161 handler threads` with an `OutOfMemoryError`, and `sysctl` printed `kern.num_taskthreads: 8192`. The second half connected all 10,000 clients with 22 platform threads. On a computer with a higher limit, the first half can connect all 10,000 clients."}},
  {"h": "Readiness: one thread watches all sockets", "body": S4, "figure": FIG4,
   "refs": [{"title": "DefaultSelectorProvider for Linux (JDK 25 source)", "url": "https://github.com/openjdk/jdk/blob/jdk-25-ga/src/java.base/linux/classes/sun/nio/ch/DefaultSelectorProvider.java", "kind": "read"}],
   "try": {"title": "Watch 2,000 sockets with one thread", "minutes": 3,
    "steps": ["Run the command of the box, and read the name of the selector of your computer.",
              "Write the thread count before and with the clients.",
              "Add `-Pargs=5000` to the command, and run it again."],
    "code": jv("ReadinessDemo"),
    "expect": "On the test Mac, the selector was `KQueueSelectorImpl`, and the count went from 6 to 7 with 2,000 clients and with 5,000 clients. `select()` returned 1 ready channel in each run. On Linux, the JDK source gives a selector on epoll, so the name is different there."}},
  {"h": "Virtual threads keep the blocking code", "body": S5, "figure": FIG5,
   "refs": [{"title": "Virtual Threads (Java SE 25 Core Libraries guide)", "url": "https://docs.oracle.com/en/java/javase/25/core/virtual-threads.html", "kind": "docs"}],
   "try": {"title": "Choose a design for three servers", "minutes": 2,
    "steps": ["Read the three servers: a tool with 50 connections, a blocking service with 20,000 idle phones, a Netty proxy.",
              "For each server, write the design that you choose, and one reason."],
    "expect": "The tool keeps one platform thread for each connection: 50 threads are far from each limit. The phone service moves to virtual threads: the blocking code stays, and an idle connection holds no platform thread. The proxy stays on its event loop, and its code must never block."}}
 ],
 "analogy": "A post office gives each customer a clerk for the full visit. The clerk gives the customer a form and waits at the counter while the customer writes. With 10,000 customers who write slowly, the office needs 10,000 clerks, and almost all of them stand still. The event loop is a wall of boxes with a light on each box: one clerk serves only the boxes with a light. The picture breaks at the state. You see that a clerk stands still, and the JVM reports a thread that waits in a read as `RUNNABLE`.",
 "in_your_world": "You meet thread-per-connection in each blocking server with keep-alive clients. Examples are an old servlet container and a server for devices that stay connected. The usual sign is a pool that is full while the processor is idle. Before you add threads, count the open connections and the requests in service. Then compare the two numbers with the thread limit of the pool and of the computer.",
 "mistake": "The usual mistake is to add threads when a pool is full. A team sees 200 busy threads after a slow service got slower, and it sets the limit to 4,000. The threads did not work, they waited, so the new limit sends 4,000 calls to a service that is slow already. Calculate the threads with Little's law for the bad day first. Then put a time limit and a semaphore on the slow call, or make the wait cheap with virtual threads.",
 "compare": {
  "title": "One virtual thread for each connection, in Java and Kotlin",
  "java": {"title": "VirtualEchoServer.java", "src": """try (ServerSocket server = new ServerSocket(8080);
     ExecutorService pool = Executors.newVirtualThreadPerTaskExecutor()) {
    while (true) {
        Socket socket = server.accept();
        pool.submit(() -> echo(socket));   // a blocked read suspends the virtual thread
    }
}"""},
  "kotlin": {"title": "VirtualEchoServer.kt", "src": """ServerSocket(8080).use { server ->
    Executors.newVirtualThreadPerTaskExecutor().use { pool ->
        while (true) {
            val socket = server.accept()
            pool.submit { echo(socket) }   // a blocked read suspends the virtual thread
        }
    }
}"""},
  "note": "The JDK does the work in the two languages, and `echo` is the function of the first part. The lab test `virtualThreadsScale` runs the lab server in this way with 500 idle clients. A Kotlin coroutine is a different thing. A coroutine that calls the blocking `readLine()` does not suspend, so it holds its thread for the full wait. The documentation of `Dispatchers.IO` gives the default limit of that pool: 64 threads, or the number of cores if that is larger. So `launch(Dispatchers.IO) { echo(socket) }` is thread-per-connection again, with that limit."
 },
 "worked": {
  "title": "Count the threads of a server for parcel lockers",
  "steps": [
   {"say": "A parcel company has 6,000 lockers. Each locker keeps one connection open to a server and sends a status line each 20 seconds. One line takes 150 ms: 15 ms of work and 135 ms of wait for a slow tracking service. The server has one platform thread for each connection. Calculate the requests in service and the threads before you read the next step.",
    "code": "// 1. now: one platform thread for each locker connection\nExecutorService pool = Executors.newCachedThreadPool();\nwhile (true) {\n    Socket locker = server.accept();\n    pool.execute(() -> serveLocker(locker));   // a loop: read a status line, call the tracking service, reply\n}",
    "lang": "java", "alt_lang": "kotlin",
    "alt_code": "// 1. now: one platform thread for each locker connection\nval pool = Executors.newCachedThreadPool()\nwhile (true) {\n    val locker = server.accept()\n    pool.execute { serveLocker(locker) }       // a loop: read a status line, call the tracking service, reply\n}"},
   {"say": "Use Little's law for the requests, and count the connections for the threads. The difference is the cost of the idle connections. `LittlesLawDemo` with the arguments `300 150 0` measured 47 requests in service on the test Mac.",
    "code": "arrival rate    = 6,000 lockers / 20 s    = 300 requests each second\ntime in service = 15 ms + 135 ms          = 0.15 s\nin service      = 300 x 0.15              = 45 requests\nthreads         = one for each connection = 6,000 threads\nidle threads    = 6,000 - 45              = 5,955 threads that wait in a read",
    "lang": "text"},
   {"say": "Make the idle connections cheap. A virtual thread that waits in a read holds no platform thread, so the 5,955 idle connections cost only a little memory. The code of `serveLocker` does not change.",
    "code": "// 2. the same serveLocker(), and a cheap wait\nExecutorService pool = Executors.newVirtualThreadPerTaskExecutor();",
    "lang": "java", "alt_lang": "kotlin",
    "alt_code": "// 2. the same serveLocker(), and a cheap wait\nval pool = Executors.newVirtualThreadPerTaskExecutor()"},
   {"say": "Protect the tracking service. In this example it accepts 64 requests at the same time. The old design had a limit by accident: the number of threads. Virtual threads remove that limit, so put a limit around the call that needs it.",
    "code": "// 3. limit the calls to the tracking service, not the number of connections\nprivate final Semaphore trackingSlots = new Semaphore(64);\n\nStatusReply report(StatusLine line) throws InterruptedException {\n    trackingSlots.acquire();\n    try {\n        return tracking.send(line);        // 135 ms\n    } finally {\n        trackingSlots.release();\n    }\n}",
    "lang": "java", "alt_lang": "kotlin",
    "alt_code": "// 3. limit the calls to the tracking service, not the number of connections\nprivate val trackingSlots = Semaphore(64)\n\nfun report(line: StatusLine): StatusReply {\n    trackingSlots.acquire()\n    try {\n        return tracking.send(line)         // 135 ms\n    } finally {\n        trackingSlots.release()\n    }\n}"}
  ]
 },
 "lab": {
  "title": "Write a blocking echo server, and find its three limits",
  "minutes": 12,
  "files": [f"{lab}/main/{P}/BlockingEchoServer.java"],
  "run": "./gradlew :nio:test --tests 'workbench.nio.l01.*'",
  "steps": [
   "Run the tests one time. On the test Mac, all four tests failed with `SocketTimeoutException: Read timed out`, because the two methods are stubs.",
   "Write `acceptLoop()`: accept a socket, add it to `open`, and call `handlers.execute(() -> handle(socket))`. Return when `accept()` throws.",
   "Write `handle(Socket)`: add 1 to `inHandler`, read lines as UTF-8, and write each line back with `\\n` and a `flush()`. In `finally`, remove the socket from `open` and subtract 1 from `inHandler`.",
   "Run the tests until all four tests pass.",
   "Read the tests `idleClientsHoldThreads`, `fixedPoolCapsConnections` and `virtualThreadsScale`. Write the limit that each pool gives to the same server code."
  ],
  "hints": [
   "`try (socket; BufferedReader in = ...)` closes the socket for you. From Java 9, a `try` can name a variable that exists.",
   "`accept()` throws a `SocketException` after `close()` closes the server socket. That exception is the signal to return.",
   "After `shutdownNow()`, `execute` throws `RejectedExecutionException`. Catch it in the accept loop too."
  ],
  "done_when": "All four tests in `BlockingEchoServerTest` pass, and you can say what the fifth client of the fixed pool of 4 sees."
 },
 "drill": {
  "title": "Write a thread-per-connection echo server from memory",
  "minutes": 5,
  "prompt": "Close this page and the lab. Write `static void serve(ServerSocket server, ExecutorService pool)`. It accepts connections with no end, and it sends each line back on a task of the pool. Then answer: with `Executors.newFixedThreadPool(10)`, what does idle client 11 see when it sends a line?",
  "answer": {"lang": "java", "src": """static void serve(ServerSocket server, ExecutorService pool) throws IOException {
    while (true) {
        Socket socket = server.accept();
        pool.execute(() -> {
            try (socket; var in = new BufferedReader(new InputStreamReader(socket.getInputStream(), UTF_8))) {
                var out = socket.getOutputStream();
                String line;
                while ((line = in.readLine()) != null) {
                    out.write((line + "\\n").getBytes(UTF_8));
                    out.flush();
                }
            } catch (IOException ignored) { }
        });
    }
}
// Client 11 connects: the accept loop accepts it, and its task goes into the queue of the pool.
// No thread reads its line until one of the first 10 clients closes its connection.""",
   "alt": {"lang": "kotlin", "src": """fun serve(server: ServerSocket, pool: ExecutorService) {
    while (true) {
        val socket = server.accept()
        pool.execute {
            try {
                socket.use { s ->
                    val reader = s.getInputStream().bufferedReader(UTF_8)
                    val out = s.getOutputStream()
                    while (true) {
                        val line = reader.readLine() ?: break
                        out.write("$line\\n".toByteArray(UTF_8))
                        out.flush()
                    }
                }
            } catch (_: IOException) {
            }
        }
    }
}
// Client 11 connects: the accept loop accepts it, and its task goes into the queue of the pool.
// No thread reads its line until one of the first 10 clients closes its connection."""}}
 },
 "recap": [
  "A blocking read holds its thread for the full wait, so 2,000 idle clients held 2,007 platform threads.",
  "A platform thread that waits in a socket read reports `RUNNABLE`. Count the stacks with `read0` at the top.",
  "Little's law gives the requests in service. Thread-per-connection needs one thread for each open connection.",
  "On the test Mac, the server stopped at 8,161 handler threads for 10,000 clients. The limit was the thread count of one process.",
  "An event loop is one thread that asks the kernel which sockets are ready, and it must never block.",
  "Virtual threads keep the blocking code and hold few platform threads. Neither design makes one request faster."
 ],
 "quiz": [
  {"q": "A thread-per-connection server has 3,000 clients with open connections. Together the clients send 600 requests each second, and one request takes 50 ms. How many threads does the server hold?",
   "options": ["30, the result of Little's law", "600, one for each request in a second", "About 3,000, one for each connection", "12, one for each core"],
   "answer": 2,
   "why": "Little's law gives 600 x 0.05 s = 30 requests in service, and thread-per-request needs that many threads. Thread-per-connection keeps a thread on each open socket, so it holds about 3,000. The difference is the idle time between the requests."},
  {"q": "A thread dump of a slow server shows 400 threads in `SocketDispatcher.read0` with the state `RUNNABLE`. The processor is 2% busy. What do the threads do?",
   "options": ["They wait for bytes on their sockets", "They use the processor in a loop", "They wait for a lock, in a deadlock", "They wait for the garbage collector"],
   "answer": 0,
   "why": "A platform thread that waits in a socket read is in native code, and the JVM reports `RUNNABLE` there. The idle processor confirms that the threads wait. A thread that waits for a lock reports `BLOCKED`."},
  {"q": "Which change lets the `BlockingEchoServer` of the lab hold 10,000 idle connections on the test Mac, with no change to `handle()`?",
   "options": ["Give it `Executors.newFixedThreadPool(10_000)`", "Run `handle()` in `CompletableFuture.supplyAsync`", "Call `socket.setSoTimeout(100)` on each connection", "Give it `Executors.newVirtualThreadPerTaskExecutor()`"],
   "answer": 3,
   "why": "A virtual thread that waits in a read holds no platform thread: the demo held 10,000 idle clients with 22 platform threads. A fixed pool of 10,000 platform threads stopped at 8,161 on the test Mac. `supplyAsync` uses a small shared pool, and a time limit only makes the reads fail."},
  {"q": "Each thread of a pool of 50 threads waits on a slow service that takes 2 s for each call. How many calls can this pool complete in one second at the most?",
   "options": ["25", "50", "100", "200"],
   "answer": 0,
   "why": "Turn Little's law around: calls each second = threads / seconds for each call = 50 / 2 = 25. More traffic only makes the queue longer.",
   "from": "exec-03"},
  {"q": "A request waits 120 ms for a slow service. The team moves the server from platform threads to virtual threads. What changes for this request?",
   "options": ["It completes in less than 120 ms", "It no longer needs a database connection", "Nothing: it still waits 120 ms", "The server sends it again when the service is slow"],
   "answer": 2,
   "why": "Virtual threads and event loops make a wait cheap, so one JVM holds more waits at the same time. The wait itself stays 120 ms. The limits behind the server, such as a pool of database connections, also stay."}
 ],
 "flashcards": [
  {"front": "What does `getState()` report for a platform thread that waits in a socket `read()`?", "back": "`RUNNABLE`. The thread waits in native code (`SocketDispatcher.read0`), so an idle server shows many `RUNNABLE` threads in a thread dump."},
  {"front": "Little's law, in one line?", "back": "Requests in service = requests each second x seconds for each request. With thread-per-request, that is the number of threads."},
  {"front": "Why does thread-per-connection need more threads than thread-per-request?", "back": "A connection holds its thread while it is idle between requests. The threads follow the open sockets, not the requests in service."},
  {"front": "What is the C10K problem?", "back": "Ten thousand clients at the same time on one server. The name is from Dan Kegel's web page. One thread for each client was the bottleneck, not the hardware."},
  {"front": "What do `epoll` (Linux) and `kqueue` (macOS) give a server?", "back": "A readiness notification: the kernel tells one thread which sockets are ready, so one thread can watch thousands of connections."},
  {"front": "Do virtual threads make a request faster?", "back": "No. They make a wait cheap, so more requests can wait at the same time. A call of 120 ms to a slow service still takes 120 ms."},
  {"front": "On the test Mac with 12 cores, how many platform threads held 2,000 virtual threads that waited in socket reads?", "back": "22: the 6 from the start, the acceptor, 12 carriers, two poller threads and one unblocker thread."}
 ],
 "terms": [
  {"term": "Blocking call", "plain": "A call that makes its thread wait until the operation can end."},
  {"term": "Socket", "plain": "The handle of a program for one end of a network connection."},
  {"term": "Thread-per-connection", "plain": "A server design that gives each open connection its own thread for the life of the connection."},
  {"term": "Thread-per-request", "plain": "A server design that lends a thread from a pool only for the time of one request."},
  {"term": "Little's law", "plain": "Requests in service = requests each second x seconds for each request."},
  {"term": "C10K", "plain": "Ten thousand clients at the same time on one server."},
  {"term": "Readiness notification", "plain": "The kernel tells a program which sockets it can read or write now."},
  {"term": "Event loop", "plain": "One thread that waits for ready sockets, serves each one, and waits again."}
 ],
 "explain_back": {
  "prompt": "A service that your server calls got slow, and the requests waited in a queue. A teammate wants to change the thread limit of the server from 200 to 4,000. Explain what the threads did, what Little's law says, and what you do.",
  "answer": "The threads did not work. Each thread waited in a blocking call to the slow service. Little's law says that the requests in service are the arrival rate times the time for each request, so a slower service needs more threads for the same traffic. A limit of 4,000 sends 4,000 calls to a service that is slow already. I keep the pool at its size, put a time limit and a semaphore on the slow call, and move the blocking code to virtual threads if the waiting threads are the cost."
 },
 "deeper": {
  "minutes": 10,
  "body": "Measure the memory of the thread stacks with Native Memory Tracking, a tool of the JVM. Start the demo with the tracking on, and hold the connections for 20 seconds:\n\n```bash\nJAVA_TOOL_OPTIONS=-XX:NativeMemoryTracking=summary ./gradlew :nio:demo -Pmain=workbench.nio.l01.ThreadPerConnectionDemo -Pargs='2000 20'\n```\n\nIn a second terminal, run `jcmd workbench.nio.l01.ThreadPerConnectionDemo VM.native_memory summary`, and find the block `Thread`. On the test Mac, it printed these lines for the first half of the demo:\n\n```text\nThread (reserved=4160408KB, committed=130008KB)\n       (threads #2028)\n       (stack: reserved=4153344KB, committed=122944KB, peak=122944KB)\n```\n\nThe reserved stack space is 2,048 KB for each of the 2,028 threads. The committed space is the memory in use: 122,944 KB, about 61 KB for each thread. In the second half, with virtual threads, the same block printed `threads #43` and a committed stack space of 1,840 KB.\n\nThe demo does not open connections faster than the server accepts them. The reason is a second limit of macOS: `sysctl kern.ipc.somaxconn` printed 128 on the test Mac. That is the largest number of connections that wait for an `accept()` on one server socket.\n\n[Kegel's page](https://www.kegel.com/c10k.html) lists five strategies for many clients. Four of them are designs for your code:\n\n- Many clients for each thread, with non-blocking IO and level-triggered readiness notification.\n- Many clients for each thread, with non-blocking IO and readiness change notification.\n- Many clients for each thread, with asynchronous IO.\n- One client for each thread.\n\nThe lesson on NIO uses the first strategy. Virtual threads are the fourth strategy in your code, and the JDK runs the first strategy below them."
 },
 "sources": [
  {"title": "The C10K problem (Dan Kegel)", "url": "https://www.kegel.com/c10k.html"},
  {"title": "Virtual Threads (Java SE 25 Core Libraries guide)", "url": "https://docs.oracle.com/en/java/javase/25/core/virtual-threads.html"},
  {"title": "Apache Tomcat 11 configuration reference: the HTTP connector", "url": "https://tomcat.apache.org/tomcat-11.0-doc/config/http.html"},
  {"title": "DefaultSelectorProvider for Linux (JDK 25 source)", "url": "https://github.com/openjdk/jdk/blob/jdk-25-ga/src/java.base/linux/classes/sun/nio/ch/DefaultSelectorProvider.java"},
  {"title": "Dispatchers.IO (kotlinx.coroutines API)", "url": "https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-core/kotlinx.coroutines/-dispatchers/-i-o.html"}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/io01_stage.py)
from io01_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/io-01.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
