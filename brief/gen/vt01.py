"""Lesson vt-01, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/vt01.py

Each number in this lesson comes from a run on the test Mac (Apple M2 Max, 12 cores, macOS 27.0.1,
OpenJDK 25.0.5). The runs are listed in brief/retrofit/vt-01.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, figure

lab = "labs/vthreads/src"
P = "java/workbench/vthreads/l01"
K = "kotlin/workbench/vthreads/l01"
read = lambda p: (ROOT / p).read_text()
demo = lambda name: f"./gradlew :vthreads:demo -Pmain=workbench.vthreads.l01.{name}"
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
def sh(title, args):
    return {"lang": "bash", "title": title, "src": f"{demo('WallDemo')} -Pargs='{args}'\n"}

# ------------------------------------------------------------------ part 1
S0 = """A pool of 200 threads finishes at most 1,000 checkouts in one second, if each checkout holds a thread for 200 ms. More traffic does not change that limit.

A shop sells online. Its program does five things for one checkout:

- It reads the request: 2 ms.
- It asks the stock service for the items: 40 ms.
- It asks the bank for the payment: 120 ms.
- It saves the order in the database: 35 ms.
- It writes the reply: 3 ms.

The sum is 200 ms. The code uses the processor for only 5 ms. For the other 195 ms, the thread waits for an answer from a second computer. A thread that waits in this way is blocked: it cannot continue before the answer arrives.

The program takes one thread from a pool of 200 for each checkout, and the thread stays with that checkout to the reply. This style is thread-per-request. Each thread of the pool is a platform thread: a Java thread that is one thread of the operating system.

A blocked thread does no work, and no other checkout can use it. So the arithmetic is short:

```text
1 thread:    1 / 0.2 s   =     5 checkouts in one second
200 threads: 200 / 0.2 s = 1,000 checkouts in one second
```

What occurs at 1,500 checkouts in one second? The pool finishes 1,000, and the other 500 wait in the queue of the pool. The queue grows by 500 each second. The processor is almost idle: at each moment, about 5 of the 200 threads run code.

`WallDemo` shows the limit on a real computer. It runs 2,000 requests that each sleep for 100 ms, on a pool of 100 threads. The arithmetic gives 1,000 requests in one second, so the run needs 2 seconds. On the test Mac (Apple M2 Max, 12 cores, JDK 25), three runs took 2,151 to 2,165 ms:

```text
fixed pool of 100           2,000 requests in  2,159 ms  =      926 requests/s
```

Why not 2,000 ms? On the test Mac, one `Thread.sleep(100)` took 101 to 110 ms. Your times can be different, and they change with the load of the computer.

Next action: run the box below, and write the time that you expect before the run."""

rows0 = [("Read and reply: CPU", 5, "5 ms", "sky"), ("Wait: stock service", 40, "40 ms", "stone"),
         ("Wait: bank", 120, "120 ms", "stone"), ("Wait: database", 35, "35 ms", "stone")]
aria0 = ("Bars: one checkout of 200 milliseconds. The code uses the processor for 5 milliseconds. The thread waits 40 milliseconds "
         "for the stock service, 120 milliseconds for the bank and 35 milliseconds for the database.")
FIG0 = figure("One checkout holds its thread for 200 ms, and the thread waits for 195 of them",
              "The time of each step of one checkout, in milliseconds. The thread stays with the checkout for all four bars.",
              bars(rows0, 120, aria0, accent=2), bars(rows0, 120, aria0, accent=2, wide=False),
              "Example numbers for the checkout of a shop. Only the first bar uses the processor.")

# ------------------------------------------------------------------ part 2
S1 = """Multiply the arrival rate by the time of one request. The result is the number of threads that thread-per-request needs. This is Little's law:

```text
L = λ × W
requests inside = arrival rate × time of one request inside
```

`L` is the number of requests that are inside the system at the same time. `λ` (lambda) is the arrival rate: the requests that arrive in one second. `W` is the time that one request stays inside. For a request, that time is its latency. The law holds for a stable system: on average, as many requests leave as arrive.

With thread-per-request, each request inside holds one thread. So `L` is also the number of threads. For the shop at its busy hour:

```text
L = 1,500 in one second × 0.2 s = 300 requests inside = 300 threads
```

The pool has 200 threads. Turn the law around, and it gives the throughput limit of a pool. Throughput is the number of requests that finish in one second:

```text
λ max = L / W = 200 / 0.2 s = 1,000 checkouts in one second
```

What if the bank is slow? On a bad afternoon, the bank answers in 1.2 seconds, not in 120 ms. `W` grows from 0.2 s to 1.28 s. The same 200 threads now finish at most 200 / 1.28 = 156 checkouts in one second. Nobody changed the code of the shop, and the shop lost 84% of its capacity.

`WallDemo` confirms the division. On the test Mac, a pool of 100 threads finished 924 to 930 requests in one second with a sleep of 100 ms. With a sleep of 300 ms, the same pool finished 324 or 325. Three times the wait gave one third of the throughput.

The limit of the law: it gives averages. It does not show how long the queue gets in a short burst of traffic. So measure `W` on a bad day, and keep spare capacity.

Next action: do the box below, and calculate the two numbers before you run the demo."""

rows1 = [("100 threads, 100 ms", 926, "926", "sky"), ("200 threads, 100 ms", 1826, "1,826", "sky"), ("100 threads, 300 ms", 325, "325", "sky")]
aria1 = ("Bars: a fixed pool of 100 threads finished 926 requests in one second when each request slept for 100 milliseconds. "
         "A pool of 200 threads finished 1,826. The pool of 100 threads finished 325 when each request slept for 300 milliseconds.")
FIG1 = figure("Three times the wait gave one third of the throughput: 325 requests in one second",
              "Requests that a fixed pool finished in one second. Each row gives the size of the pool and the sleep of one request.",
              bars(rows1, 2000, aria1, accent=2), bars(rows1, 2000, aria1, accent=2, wide=False),
              "The middle run of three for each row of `WallDemo`, on the test Mac. Little's law gives 1,000, 2,000 and 333. "
              "The measured numbers are lower, because each sleep took some milliseconds more than its number.")

# ------------------------------------------------------------------ part 3
S2 = """A larger pool moves the wall, and each platform thread in it costs memory and one thread of the operating system. On the test Mac, one JVM stopped at 8,162 platform threads.

The operating system does work for each platform thread:

- `start()` asks the operating system for a new thread. This request is a system call.
- The operating system reserves memory for the stack of the thread. The stack holds the method calls that the thread is in, with their local variables.
- The operating system shares the cores between all threads, and each switch between two threads costs time.

How large is the stack? On the test Mac, `java -XX:+PrintFlagsFinal -version` printed `ThreadStackSize = 2048`: the JVM reserves 2 MB for each thread. A thread uses only a part of it. The [documentation of the `java` command](https://docs.oracle.com/en/java/javase/25/docs/specs/man/java.html) gives 1 MB as the default on Linux with an x64 processor.

`ThreadCostDemo` starts 4,000 platform threads that all stay alive, and then it releases them. Then it does the same with 100,000 virtual threads: the cheap kind of thread that a later part of this lesson explains. On the test Mac, one run printed:

```text
platform   4,000 threads alive at once: started in   233 ms, all finished after   333 ms (83.3 us per thread)
virtual  100,000 threads alive at once: started in   122 ms, all finished after 1,049 ms (10.5 us per thread)
```

In three runs, one platform thread cost 78 to 86 microseconds, and one virtual thread cost 9 to 11 microseconds.

The memory shows more. A test program read the memory of its JVM process before and after the start of the threads. With 4,000 platform threads that wait, the process gained 202 to 206 MB. With 100,000 virtual threads that wait, it gained 164 to 166 MB.

Where is the hard limit? A second test program started platform threads until the JVM failed. In three runs of three, thread 8,163 failed:

```text
java.lang.OutOfMemoryError: unable to create native thread: possibly out of memory or process/resource limits reached
```

On the test Mac, macOS allows 8,192 threads for one process (`sysctl kern.num_taskthreads`). Your limit can be different. A pool of 8,000 threads finishes 40,000 checkouts of 0.2 s in one second. With the slow bank, it finishes 6,250.

Next action: run the box below, and guess which line finishes first."""

rows2 = [("4,000 platform threads", 206, "206 MB", "stone"), ("4,000 virtual threads", 19, "19 MB", "mint"),
         ("100,000 virtual threads", 166, "166 MB", "mint")]
aria2 = ("Bars: 4,000 platform threads that wait added 206 megabytes to the memory of the JVM process. 4,000 virtual threads that wait "
         "added 19 megabytes, and 100,000 virtual threads that wait added 166 megabytes.")
FIG2 = figure("4,000 platform threads used more memory than 100,000 virtual threads",
              "Memory that the JVM process gained after the start of the threads, in MB. Each thread waits on one latch.",
              bars(rows2, 206, aria2, accent=0), bars(rows2, 206, aria2, accent=0, wide=False),
              "The middle run of three on the test Mac, read with `ps -o rss`. One platform thread that waits cost about 52 KB, "
              "and one virtual thread of the 100,000 cost about 1.7 KB.")

# ------------------------------------------------------------------ part 4
J_BLOCK = """// blocking: one thread for each checkout, held for all 200 ms
Receipt checkout(Basket basket) {
    Stock stock = warehouse.reserve(basket);         // 40 ms
    Payment paid = bank.charge(basket, stock);       // 120 ms
    return orders.save(basket, paid);                // 35 ms
}

// async: the thread goes back to the pool at each wait
CompletableFuture<Receipt> checkoutAsync(Basket basket) {
    return warehouse.reserveAsync(basket)
        .thenCompose(stock -> bank.chargeAsync(basket, stock))
        .thenCompose(paid -> orders.saveAsync(basket, paid));
}"""
K_BLOCK = """// blocking: one thread for each checkout, held for all 200 ms
fun checkout(basket: Basket): Receipt {
    val stock = warehouse.reserve(basket)            // 40 ms
    val paid = bank.charge(basket, stock)            // 120 ms
    return orders.save(basket, paid)                 // 35 ms
}

// async: the thread goes back to the pool at each wait
fun checkoutAsync(basket: Basket): CompletableFuture<Receipt> =
    warehouse.reserveAsync(basket)
        .thenCompose { stock -> bank.chargeAsync(basket, stock) }
        .thenCompose { paid -> orders.saveAsync(basket, paid) }"""

S3 = f"""Async code gives the thread back to the pool at each wait. The price is in the code, and the stack trace shows it first.

The checkout makes the same three calls in the two styles:

{pair(J_BLOCK, K_BLOCK)}

A `CompletableFuture` holds a result that arrives later. `thenCompose` means: when the result is there, start the next step. No thread waits for the bank. A program in this style keeps thousands of checkouts open on a small number of threads.

What does the style cost?

- Each library on the path must be async too. One blocking call on a shared thread stops each request that shares the thread.
- `try` and `catch` become methods such as `exceptionally`, and a loop becomes a chain.
- The stack trace does not show who started the checkout.

`AsyncTraceDemo` shows the third cost. The bank refuses the payment in `charge`. With blocking code, the stack trace on the test Mac was:

```text
blocking code, platform thread: the bank said no to basket-7
    at AsyncTraceDemo.charge
    at AsyncTraceDemo.checkout
    at AsyncTraceDemo.handle
    at AsyncTraceDemo.main
```

With the async chain, the stack trace was:

```text
async chain, pool of 4: the bank said no to basket-7
    at AsyncTraceDemo.charge
    at AsyncTraceDemo.lambda$checkoutAsync$1
    at CompletableFuture$UniApply.tryFire
    at CompletableFuture$Completion.run
    at ThreadPoolExecutor.runWorker
    at ThreadPoolExecutor$Worker.run
    at Thread.run
```

The async trace has no `handleAsync` and no `main`. It shows the pool thread that ran the step, and the caller is gone. In a service with 40 callers of `checkoutAsync`, this trace does not say which caller failed.

If your async code works, keep it. Do not change blocking code into chains only to save threads.

Next action: run the box below, and find the frames that the second trace does not have."""

def trace(wide):
    label = ("Two stack traces of one failure. The trace of the blocking code has four frames of your code: charge, checkout, "
             "handle and main. The trace of the async chain has charge and one lambda, and then five frames of the JDK from the "
             "pool thread. It has no handle and no main.")
    if wide:
        s = Svg(700, 216, label)
        s.text(185, 18, "Trace of the blocking code", "cap mute").text(515, 18, "Trace of the async chain", "cap mute")
        for i, name in enumerate(("charge", "checkout", "handle", "main")):
            s.card(70, 30 + i * 46, 230, 38, name, "sky")
        s.card(400, 30, 230, 38, "charge", "sky")
        s.card(400, 76, 230, 38, "lambda of checkoutAsync", "sky")
        s.card(400, 122, 230, 84, "5 frames of the JDK", "acc", sub="the pool thread, no caller")
        return s.svg()
    s = Svg(340, 204, label)
    s.text(85, 16, "Blocking code", "cap sm mute").text(255, 16, "Async chain", "cap sm mute")
    for i, name in enumerate(("charge", "checkout", "handle", "main")):
        s.card(10, 26 + i * 44, 150, 36, name, "sky")
    s.card(180, 26, 150, 36, "charge", "sky")
    s.card(180, 70, 150, 36, "lambda", "sky")
    s.card(180, 114, 150, 80, "5 JDK frames", "acc", sub="no caller")
    return s.svg()

FIG3 = figure("The async trace ends in five frames of the pool, with no caller",
              "The frames of two stack traces of one failure, from top to bottom. A sky card is a method of your code.",
              trace(True), trace(False),
              "One run of `AsyncTraceDemo` on the test Mac. The blocking trace names `handle` and `main`. The async trace names no method that called `checkoutAsync`.")

# ------------------------------------------------------------------ part 5
J_PER = """try (ExecutorService perCheckout = Executors.newVirtualThreadPerTaskExecutor()) {
    for (Basket basket : incoming) {
        perCheckout.submit(() -> checkout(basket));   // blocking code, cheap thread
    }
}   // close() waits for each task"""
K_PER = """Executors.newVirtualThreadPerTaskExecutor().use { perCheckout ->
    for (basket in incoming) {
        perCheckout.submit(Callable { checkout(basket) })   // blocking code, cheap thread
    }
}   // use {} closes the executor, and close() waits for each task"""

S4 = f"""Give each checkout its own virtual thread, and the pool limit is gone. The blocking `checkout` method stays as it is:

{pair(J_PER, K_PER)}

A virtual thread is a `java.lang.Thread` that the JDK schedules. The operating system does not know it. It runs on a small pool of platform threads. When a virtual thread blocks in a sleep or a network read, the JDK takes it off its platform thread. Then that platform thread runs a different virtual thread.

The lesson "How virtual threads work: carriers and continuations" shows the mechanism. Virtual threads are a final feature since JDK 21 ([JEP 444](https://openjdk.org/jeps/444)).

`newVirtualThreadPerTaskExecutor()` starts a new virtual thread for each task and keeps none. `close()` at the end of the `try` block waits for all tasks.

The second line of `WallDemo` uses this executor. On the test Mac, one run printed:

```text
fixed pool of 100           2,000 requests in  2,159 ms  =      926 requests/s
virtual thread per task     2,000 requests in    122 ms  =   16,393 requests/s
```

All 2,000 requests slept at the same time, so the run took a little more than one sleep. In three runs, the virtual line took 118 to 124 ms. With 5,000 requests, it took 120 to 126 ms, and the pool took 5,352 to 5,356 ms. With a sleep of 300 ms, the virtual line took 318 to 330 ms.

The time follows the latency of one request. It does not follow the number of requests.

Little's law still holds. At 1,500 checkouts in one second and 0.2 s each, 300 checkouts are inside. They hold 300 virtual threads, and a virtual thread is cheap: on the test Mac, 100,000 of them added about 166 MB. When the bank slows to 1.2 s, 1,920 checkouts are inside, and the program still has a thread for each of them.

Next action: run the box below, and predict the two lines for 5,000 requests."""

rows4 = [("Pool of 100: 2,000 requests", 2159, "2,159 ms", "stone"), ("Virtual: 2,000 requests", 122, "122 ms", "mint"),
         ("Pool of 100: 5,000 requests", 5355, "5,355 ms", "stone"), ("Virtual: 5,000 requests", 126, "126 ms", "mint")]
aria4 = ("Bars: 2,000 requests of 100 milliseconds took 2,159 milliseconds on a fixed pool of 100 threads and 122 milliseconds on "
         "virtual threads. 5,000 requests took 5,355 milliseconds on the pool and 126 milliseconds on virtual threads.")
FIG4 = figure("5,000 requests on virtual threads took 126 ms, about the time of one request",
              "The time of one run of `WallDemo`, in milliseconds. Each request sleeps for 100 ms.",
              bars(rows4, 5355, aria4, accent=3), bars(rows4, 5355, aria4, accent=3, wide=False),
              "The middle run of three for each row, on the test Mac. The times change with the load of the computer.")

# ------------------------------------------------------------------ part 6
S5 = """Virtual threads give scale: more requests can wait at the same time. They do not make one request faster.

Three things stay the same:

- One request takes as long as before. A checkout still waits 120 ms for the bank.
- Work on the processor gains nothing. With 12 cores, 12 threads at most calculate at the same time.
- The limits of other systems stay. If the database accepts 20 connections, the queue moves from the pool to the database.

The test Mac confirms the first two points. `WallDemo` with one request took 111 to 113 ms on the pool and 109 to 110 ms on a virtual thread. With 100 requests on a pool of 100 threads, the pool took 119 to 120 ms and the virtual threads 109 to 113 ms. Below the wall, the two kinds of thread give the same time.

A test program ran 48 tasks that only calculate. A pool of 12 platform threads took 1,709 to 1,778 ms. One virtual thread for each task took 1,714 to 1,806 ms.

When do virtual threads help? They help when the program has more waiting requests than pool threads. The shop is such a program: its thread waits for 195 of each 200 ms.

The third point causes the most trouble in real services. The pool of 200 threads was also a limit for the database: no more than 200 checkouts reached it at the same time. With one virtual thread for each checkout, nothing holds the checkouts back. The lesson "Using virtual threads: one per task, limits with semaphores" puts a `Semaphore` in front of such a resource.

Some code also keeps a virtual thread on its platform thread during a wait. The lesson "Pinning, ThreadLocals and other traps" gives the cases.

Next action: run the box below, and compare the two lines below the wall."""

CASES = (("1 request", "pool of 100 threads", 111, 109), ("100 requests", "pool of 100 threads", 120, 111),
         ("2,000 requests", "pool of 100 threads", 2159, 122), ("48 CPU tasks", "pool of 12 threads", 1745, 1763))
def pairs(wide):
    """Two bars for each case, on one scale in ms: the fixed pool above, the virtual threads below."""
    label = ("Four pairs of bars on one scale. One request: 111 milliseconds on the fixed pool and 109 on a virtual thread. "
             "100 requests: 120 and 111. 2,000 requests on a pool of 100 threads: 2,159 on the pool and 122 on virtual threads. "
             "48 tasks that only calculate: 1,745 and 1,763. Only the third pair has two different lengths.")
    if wide:
        step, left, span = 62, 226, 390
        s = Svg(700, 4 * step + 4, label)
        s.line(left, 4, left, 4 * step - 4, "axis")
    else:
        step, left, span = 82, 72, 186
        s = Svg(340, 4 * step + 2, label)
    for i, (case, sub, pool, virt) in enumerate(CASES):
        y = 6 + i * step
        if wide:
            s.text(10, y + 18, case, "lbl", "start").text(10, y + 36, sub, "cap sm mute", "start")
        else:
            s.text(10, y + 12, f"{case}, {sub}", "cap sm", "start")
            y += 20
        for k, (name, ms) in enumerate((("pool", pool), ("virtual", virt))):
            yb = y + k * 23
            hue = "stone" if k == 0 else "acc" if i == 2 else "mint"
            s.text(left - 8, yb + 14, name, "cap sm mute", "end")
            s.rect(left, yb, span * ms / 2159, 19, "bar " + hue, rx=3)
            s.text(left + span * ms / 2159 + 8, yb + 14.5, f"{ms:,} ms", "lbl num" if i == 2 else "cap num", "start")
    return s.svg()

FIG5 = figure("Virtual threads were faster in one case of four: more waiting requests than pool threads",
              "The time of each case, in milliseconds. The upper bar is a fixed pool, and the lower bar is one virtual thread for each task.",
              pairs(True), pairs(False),
              "The middle run of three for each case, on the test Mac. The requests sleep for 100 ms, and the CPU tasks only calculate.")

# ------------------------------------------------------------------ the record
L = {
 "id": "vt-01",
 "format": 2,
 "title": "The thread-per-request wall",
 "minutes": 65,
 "goal": "By the end, you can calculate the throughput limit of a thread-per-request service with Little's law. You can say what virtual threads change in that limit, and what stays the same.",
 "before": [
  {"id": "exec-01", "idea": "A thread pool is a fixed team of threads that take tasks from a queue."},
  {"id": "exec-03", "idea": "Little's law: the requests inside a system are the arrival rate multiplied by the time of one request."},
  {"id": "exec-06", "idea": "A `CompletableFuture` holds a result that arrives later, and `thenCompose` starts the next step when the result is there."}
 ],
 "warmup": {
  "q": "A program runs 2,000 requests, and each request sleeps for 100 ms. First it uses a fixed pool of 100 platform threads. Then it uses one virtual thread for each request. How long does each version take on a Mac with 12 cores?",
  "options": ["About 2 s for each version, because the sleep is the same",
              "About 2 s on the pool, and about 0.1 s on virtual threads",
              "About 2 s on the pool, and about 1 s on virtual threads",
              "About 0.2 s on the pool, and about 0.1 s on the virtual threads"],
  "answer": 1,
  "why": "On the test Mac, the pool took 2,151 to 2,165 ms and the virtual threads took 118 to 124 ms in three runs. The pool runs 100 sleeps at a time, so it needs 20 rounds of 100 ms. The 2,000 virtual threads all sleep at the same time. Your times can be different."
 },
 "sections": [
  {"h": "One checkout holds one thread: 200 threads stop at 1,000 a second", "body": S0, "figure": FIG0,
   "try": {"title": "Predict the wall, then measure it", "minutes": 4,
    "steps": ["Read `WallDemo`, and write the time that you expect for its first line.",
              "Run the command of the box from the `labs` folder. Read only the first line.",
              "Add `-Pargs='200 2000 100'` for a pool of 200 threads, and run it again."],
    "code": jv("WallDemo"),
    "expect": "The first line gives about 2 seconds: on the test Mac, 2,151 to 2,165 ms in three runs. With 200 threads, three runs took 1,087 to 1,106 ms. Two times the threads gave half of the time. Your times can be different."}},
  {"h": "Little's law: the threads that a service needs", "body": S1, "figure": FIG1,
   "refs": [{"title": "JEP 444: Virtual Threads (Little's law is in its motivation)", "url": "https://openjdk.org/jeps/444", "kind": "read"}],
   "try": {"title": "Size a service by hand, then check the demo", "minutes": 4,
    "steps": ["A search page gets 600 requests in one second, and each request waits 250 ms. Calculate the requests inside.",
              "The page runs on a pool of 64 threads. Calculate its throughput limit.",
              "Predict the pool time of `WallDemo` with a sleep of 300 ms. Then run the command of the box."],
    "code": sh("WallDemo with a sleep of 300 ms", "100 2000 300"),
    "expect": "The page has 600 × 0.25 = 150 requests inside, so it needs 150 threads. Its limit is 64 / 0.25 = 256 requests in one second, so the queue grows by 344 each second. The demo takes about 6 seconds on the pool: on the test Mac, 6,150 to 6,166 ms in three runs."}},
  {"h": "Why not more threads: the cost of a platform thread", "body": S2, "figure": FIG2,
   "try": {"title": "Count the cost of a thread", "minutes": 4,
    "steps": ["Guess which line finishes first: 4,000 platform threads, or 100,000 virtual threads.",
              "Run the command of the box from the `labs` folder, and compare the two lines.",
              "Add `-Pargs='5000 1000000'` for 1,000,000 virtual threads, and run it again."],
    "code": jv("ThreadCostDemo"),
    "expect": "On the test Mac, the 4,000 platform threads finished after 310 to 342 ms, and the 100,000 virtual threads after 898 to 1,050 ms. The platform line finishes first, and it has 25 times fewer threads. One platform thread cost about 8 times as much. The 1,000,000 virtual threads started in 448 to 474 ms and finished after 4.9 to 6.3 seconds. Keep the platform count at 5,000 or lower."}},
  {"h": "Async code frees the thread, and the stack trace loses the caller", "body": S3, "figure": FIG3,
   "try": {"title": "Lose the caller in a stack trace", "minutes": 3,
    "steps": ["Run the command of the box from the `labs` folder.",
              "Compare the first trace with the second trace, and mark the frames of your code.",
              "Read the third trace: the blocking code on a virtual thread."],
    "code": jv("AsyncTraceDemo"),
    "expect": "The first trace names `charge`, `checkout`, `handle` and `main`. The second trace names `charge` and one lambda, and then five frames of the JDK. The third trace names `charge`, `checkout` and `handle` again, and it ends with `VirtualThread.run`. A virtual thread keeps the full call stack of its blocking code."}},
  {"h": "Virtual threads: the same blocking code on a cheap thread", "body": S4, "figure": FIG4,
   "try": {"title": "Run the same wall on virtual threads", "minutes": 3,
    "steps": ["Predict the two lines of `WallDemo` for 5,000 requests of 100 ms.",
              "Run the command of the box from the `labs` folder.",
              "Change the arguments to `'100 2000 300'`, and run the command again."],
    "code": sh("WallDemo with 5,000 requests", "100 5000 100"),
    "expect": "On the test Mac, the pool took 5,352 to 5,356 ms for 5,000 requests, and the virtual line took 120 to 126 ms. With 2,000 requests and a sleep of 300 ms, the virtual line took 318 to 330 ms: a little more than one sleep. Your times can be different."}},
  {"h": "What virtual threads do not change", "body": S5, "figure": FIG5,
   "try": {"title": "Run the demo below the wall", "minutes": 3,
    "steps": ["Predict the two lines of `WallDemo` for 100 requests on a pool of 100 threads.",
              "Run the command of the box from the `labs` folder.",
              "Change the arguments to `'100 1 100'` for one request, and run the command again."],
    "code": sh("WallDemo with 100 requests", "100 100 100"),
    "expect": "The two lines are almost the same. On the test Mac, 100 requests took 119 to 120 ms on the pool and 109 to 113 ms on virtual threads. One request took 111 to 113 ms on the pool and 109 to 110 ms on a virtual thread. Virtual threads help only when more requests wait than the pool has threads."}}
 ],
 "analogy": "A restaurant gives each table its own waiter. The waiter takes the order, and then stands at the kitchen door until the food is ready. With 200 waiters, table 201 waits outside, and almost all waiters stand at the door. A virtual thread is a waiter that costs almost nothing to hire, so each table can have one. The picture breaks at the door: a real waiter can fill a glass while the food cooks, and a blocked thread can do nothing. It also breaks at the kitchen: cheap waiters do not make the cooks faster.",
 "in_your_world": "Tomcat, the web server inside a default Spring Boot service, runs each request on a thread from a pool. The [Tomcat documentation](https://tomcat.apache.org/tomcat-11.0-doc/config/http.html) gives 200 as the default of `maxThreads`. So a default Java web service has the wall of this lesson: 200 divided by the latency of one request. Spring Boot has the setting [`spring.threads.virtual.enabled`](https://docs.spring.io/spring-boot/appendix/application-properties/index.html), and its default is `false`. The lesson \"Moving a blocking service to virtual threads\" gives the steps of the change.",
 "mistake": "The usual mistake is to make the pool larger when the service is slow at its busy hour. The dashboard shows an idle processor and a long queue, so more threads look like the fix. The larger pool moves the wall and adds memory, and the next slow answer of the bank fills it again. Calculate first: the threads that you need are the arrival rate multiplied by the latency of a bad day. If the number is in the thousands, use one virtual thread for each request, and put a limit in front of each scarce resource.",
 "compare": {
  "title": "Blocking code that scales: virtual threads and coroutines",
  "java": {"title": "Java 21 and later: virtual threads", "src": "// blocking code, one cheap virtual thread for each checkout\nList<Receipt> checkoutAll(List<Basket> baskets) throws Exception {\n    try (ExecutorService perTask = Executors.newVirtualThreadPerTaskExecutor()) {\n        List<Future<Receipt>> futures = new ArrayList<>();\n        for (Basket b : baskets) futures.add(perTask.submit(() -> checkout(b)));\n        List<Receipt> receipts = new ArrayList<>();\n        for (Future<Receipt> f : futures) receipts.add(f.get());\n        return receipts;\n    }\n}\n\nReceipt checkout(Basket b) {\n    Stock stock = warehouse.reserve(b);      // a blocking call on the network\n    Payment paid = bank.charge(b, stock);\n    return orders.save(b, paid);             // a blocking database call\n}"},
  "kotlin": {"title": "Kotlin: kotlinx.coroutines", "src": "// suspend functions: the compiler makes steps that it can pause between\nsuspend fun checkoutAll(baskets: List<Basket>): List<Receipt> = coroutineScope {\n    baskets.map { b -> async { checkout(b) } }.awaitAll()\n}\n\nsuspend fun checkout(b: Basket): Receipt {\n    val stock = warehouse.reserve(b)         // must be a suspend function to free the thread\n    val paid = bank.charge(b, stock)\n    return orders.save(b, paid)              // a blocking database call here blocks a real thread\n}"},
  "note": "The two versions read from top to bottom, and each keeps thousands of checkouts open on a small number of operating system threads. Kotlin does the pause in the compiler. Only a `suspend` function can give the thread back, so each call on the path must be a `suspend` function. A blocking call in a coroutine blocks a real thread. The coroutine library has [`Dispatchers.IO`](https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-core/kotlinx.coroutines/-dispatchers/-i-o.html) for such calls, and that dispatcher is a thread pool again.\n\nVirtual threads do the pause in the JDK while the program runs. A blocking JDK call such as a network read or a `sleep` takes the virtual thread off its platform thread. So a blocking library works with no change to its code."
 },
 "worked": {
  "title": "Size the checkout service with Little's law",
  "steps": [
   {"say": "Write `W` for one checkout, one line for each step. Use the usual times first. Do the same calculation later with the times of a bad day.", "code": "read request   2 ms  (processor)\nstock         40 ms  (network, a wait)\nbank         120 ms  (network, a wait)\ndatabase      35 ms  (database, a wait)\nreply          3 ms  (processor)\nW            200 ms", "lang": "text"},
   {"say": "Calculate `L` at the busy hour. `L` is the number of checkouts inside, so it is the number of threads that thread-per-request needs.", "code": "L = λ × W = 1,500 in one second × 0.200 s = 300 threads", "lang": "text"},
   {"say": "Compare `L` with the pool. 200 threads finish 1,000 checkouts in one second, and 1,500 arrive. The queue grows by 500 each second. After 10 seconds, 5,000 checkouts wait, and a new checkout waits about 5 seconds for a thread.", "code": "λ max        = 200 / 0.200 s = 1,000 in one second\nqueue growth = 1,500 - 1,000 = 500 each second\nwait after 10 s = 5,000 / 1,000 = 5 s", "lang": "text"},
   {"say": "Use the same law for each thing that a checkout holds. The database step holds one connection for 35 ms. With 20 connections, that step finishes at most 571 checkouts in one second. More threads of any kind only move the queue to the connections.", "code": "connections needed = 1,500 × 0.035 s = 53\nλ max (database)   = 20 / 0.035 s = 571 in one second   <- the lowest limit", "lang": "text"},
   {"say": "Decide. Raise the number of connections only if the database can serve 53 at the same time. Then use one virtual thread for each checkout, and keep a limit of 20 in front of the database."}
  ]
 },
 "lab": {
  "title": "Measure the wall: a fixed pool and one virtual thread for each task",
  "minutes": 15,
  "files": [f"{lab}/main/{P}/LittlesLaw.java", f"{lab}/main/{P}/BlockingRunner.java"],
  "run": "./gradlew :vthreads:test --tests 'workbench.vthreads.l01.*'",
  "steps": [
   "Run the tests, and read the messages. On the test Mac, all five tests failed with `UnsupportedOperationException`.",
   "Write `LittlesLaw.inFlight` (L = λ × W) and `LittlesLaw.maxThroughput` (λ = L / W). Change the `Duration` to seconds as a `double` first.",
   "Write `BlockingRunner.runOnFixedPool` with `Executors.newFixedThreadPool(poolSize)` in a try-with-resources block. Count each finished task in an `AtomicInteger`, and return the count after the block.",
   "Write `runOnVirtualThreads` in the same way, with `Executors.newVirtualThreadPerTaskExecutor()`.",
   "Run the tests two times. The last test runs 2,000 calls of 100 ms on a pool of 100 threads, and then on virtual threads."
  ],
  "hints": [
   "`close()` on an `ExecutorService` calls `shutdown()` and then waits for each task. So the try-with-resources block makes your method wait.",
   "Count with an `AtomicInteger`, because the tasks finish on many threads at the same time. The lesson \"Race conditions: why count++ lies\" shows what `count++` does there.",
   "`latency.toNanos() / 1_000_000_000.0` gives the seconds as a `double` and keeps the milliseconds."
  ],
  "done_when": "All five tests in `ThreadPerRequestTest` pass in two runs in sequence."
 },
 "drill": {
  "title": "Little's law and the executor for virtual threads, from memory",
  "minutes": 4,
  "prompt": "Close this page. A page for order tracking gets 400 requests in one second, and each request waits 300 ms for a web service. First, calculate the requests inside. Second, calculate the throughput limit of a pool of 50 threads. Third, write a method that runs each `Runnable` of a list on its own virtual thread, and returns when all of them are done.",
  "answer": {"lang": "java", "src": "// 1. L = 400 × 0.3 s = 120 requests inside\n// 2. λ max = 50 / 0.3 s = about 167 requests in one second, far below 400\n// 3.\nstatic void runAll(List<Runnable> tasks) {\n    try (ExecutorService perTask = Executors.newVirtualThreadPerTaskExecutor()) {\n        for (Runnable r : tasks) perTask.execute(r);\n    }   // close() waits for all of them\n}",
             "alt": {"lang": "kotlin", "src": "// 1. L = 400 × 0.3 s = 120 requests inside\n// 2. λ max = 50 / 0.3 s = about 167 requests in one second, far below 400\n// 3.\nfun runAll(tasks: List<Runnable>) {\n    Executors.newVirtualThreadPerTaskExecutor().use { perTask ->\n        tasks.forEach { perTask.execute(it) }\n    }   // close() waits for all of them\n}"}}
 },
 "recap": [
  "A thread-per-request pool finishes at most its threads divided by the latency in one second, also when the processor is idle.",
  "Little's law: the requests inside are the arrival rate multiplied by the latency. A slow service that you call makes your capacity smaller.",
  "A platform thread is one thread of the operating system. On the test Mac, 4,000 of them cost about 206 MB, and the JVM stopped at 8,162.",
  "Async code frees the thread at each wait, and its stack trace loses the caller.",
  "One virtual thread for each request keeps the blocking code and removes the pool limit.",
  "Virtual threads give scale and no speed. One request, work on the processor and the limits of other systems stay the same."
 ],
 "quiz": [
  {"q": "A service receives 3,000 requests in one second, and each request takes 50 ms. How many requests are inside at the same time, on average?",
   "options": ["60", "150", "600", "3,000"], "answer": 1,
   "why": "L = λ × W = 3,000 × 0.05 s = 150. A division gives 60, which is a usual slip. Write the units: requests in one second multiplied by seconds gives requests."},
  {"q": "A pool of 200 threads serves checkouts of 200 ms. The bank becomes slow, and each checkout now takes 2 s. Most cores are idle. What is the throughput limit of the shop now?",
   "options": ["1,000 in one second, because the cores are idle", "500 in one second", "100 in one second", "20 in one second"], "answer": 2,
   "why": "The limit is the threads divided by the latency: 200 / 2 s = 100 checkouts in one second. Idle cores do not help, because the threads wait and do not calculate."},
  {"q": "You move a blocking handler from a pool of 200 threads to one virtual thread for each request. The traffic is low, and each request waits 120 ms for the bank. How does the latency of one request change?",
   "options": ["It stays about the same", "It drops to 5 ms, because a virtual thread does not block", "It is half, because virtual threads switch faster", "It doubles, because the JDK schedules each step"], "answer": 0,
   "why": "Virtual threads give scale and no speed. The request still waits for the bank. On the test Mac, one request of 100 ms took 111 to 113 ms on a pool thread. On a virtual thread, it took 109 to 110 ms."},
  {"q": "Which program gains the most from virtual threads?",
   "options": ["A job that calculates checksums of 50 million rows on 8 cores", "An admin page with 5 requests in one second", "A report with one database query of 30 s", "A busy checkout that waits 195 of each 200 ms"], "answer": 3,
   "why": "Virtual threads help when more requests wait than the pool has threads. The checksum job only calculates, so the cores are its limit. The admin page has free threads. The slow query is one request, and it stays slow on each kind of thread."},
  {"q": "`Executors.newFixedThreadPool(200)` receives 1,500 tasks in one second, and each task blocks for 200 ms. What occurs with the tasks that the pool cannot start?",
   "options": ["The pool rejects them with `RejectedExecutionException`", "The pool adds threads up to its maximum", "They wait in a queue with no limit", "They run on the thread that submitted them"], "answer": 2,
   "why": "`newFixedThreadPool` uses a queue with no limit, and its core size is equal to its maximum size. The pool rejects no task and adds no thread. The queue and the latency grow, as Little's law says.",
   "from": "exec-02"}
 ],
 "flashcards": [
  {"front": "State Little's law.", "back": "L = λ × W: the requests inside a system are the arrival rate multiplied by the time that each request stays inside."},
  {"front": "1,500 requests in one second, 200 ms each. How many threads does thread-per-request need?", "back": "300 (1,500 × 0.2)."},
  {"front": "200 threads, and each request holds one thread for 200 ms. What is the throughput limit?", "back": "1,000 requests in one second (200 / 0.2 s). Above that rate the queue grows, also with idle cores."},
  {"front": "What is a platform thread?", "back": "A `java.lang.Thread` that is one thread of the operating system, with its own stack. On the test Mac, the JVM reserves 2 MB for each stack."},
  {"front": "Do virtual threads make one request faster?", "back": "No. They give scale: more requests can wait at the same time. Each request waits as long as before."},
  {"front": "What does the stack trace of an async chain not show?", "back": "The caller. It shows the step that failed and the frames of the pool thread that ran the step."},
  {"front": "Which executor gives each task its own virtual thread?", "back": "`Executors.newVirtualThreadPerTaskExecutor()`. Use it in a try-with-resources block: `close()` waits for all tasks."}
 ],
 "terms": [
  {"term": "Platform thread", "plain": "A Java thread that is one thread of the operating system."},
  {"term": "Virtual thread", "plain": "A Java thread that the JDK schedules on a small pool of platform threads."},
  {"term": "Thread-per-request", "plain": "A server style where each request has one thread from its start to its reply."},
  {"term": "Blocked thread", "plain": "A thread that cannot continue before something arrives, such as an answer from a second computer."},
  {"term": "Little's law", "plain": "Requests inside = arrival rate × time inside. L = λ × W."},
  {"term": "Throughput", "plain": "The number of requests that finish in one second."},
  {"term": "Latency", "plain": "The time of one request from its start to its end."},
  {"term": "Stack", "plain": "The memory of one thread for the method calls that it is in, with their local variables."}
 ],
 "explain_back": {
  "prompt": "A friend asks why the website of the shop stops at about 1,000 checkouts in one second while most of its cores are idle. Explain it with Little's law. Say what virtual threads change and what stays the same.",
  "answer": "Each checkout takes about 200 ms, and for 195 ms its thread waits for the stock service, the bank and the database. A checkout holds its thread for the full time, so 200 threads finish at most 200 / 0.2 s = 1,000 checkouts in one second. The cores are idle because the threads wait and do not calculate. With one virtual thread for each checkout, the thread limit is gone, but one checkout is not faster, and the database still has its own limit."
 },
 "deeper": {
  "minutes": 8,
  "body": "Why did thread-per-request last so long? If `W` is 5 ms, 200 threads finish 40,000 requests in one second, and few services need more. The wall shows only when `W` is a wait for other programs. The motivation of [JEP 444](https://openjdk.org/jeps/444) gives the same argument: with a thread for each request, the number of threads must grow with the throughput.\n\nWhy not make the stack smaller with `-Xss` and run more platform threads? On the test Mac, that did not move the limit. With `-Xss256k`, thread 8,163 still failed, because macOS counts the threads of a process and not their memory. Also with `-Xss256k`, 4,000 platform threads that wait added 202 to 213 MB, about the same as with the default stack. On a system with a higher thread limit, the operating system still schedules each thread, and each start is a system call.\n\nA stack that is too small has its own failure: a deep chain of calls ends with a `StackOverflowError`. The lesson \"How virtual threads work: carriers and continuations\" shows where the stack of a virtual thread is, and how large it is."
 },
 "sources": [
  {"title": "JEP 444: Virtual Threads", "url": "https://openjdk.org/jeps/444"},
  {"title": "The java command (JDK 25): -Xss and the default stack size of each platform", "url": "https://docs.oracle.com/en/java/javase/25/docs/specs/man/java.html"},
  {"title": "Executors.newVirtualThreadPerTaskExecutor (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/concurrent/Executors.html"},
  {"title": "Thread (Java SE 25 API): platform threads and virtual threads", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/lang/Thread.html"},
  {"title": "Apache Tomcat 11 configuration: the HTTP connector and maxThreads", "url": "https://tomcat.apache.org/tomcat-11.0-doc/config/http.html"}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/vt01_stage.py)
from vt01_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/vt-01.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
