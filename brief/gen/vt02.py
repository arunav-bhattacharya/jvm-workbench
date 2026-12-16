"""Lesson vt-02, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/vt02.py

Each number in this lesson comes from a run on the test Mac (Apple M2 Max, 12 cores, macOS 27.0.1,
OpenJDK 25.0.5). The runs are listed in brief/retrofit/vt-02.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, compare, figure

lab = "labs/vthreads/src"
P = "java/workbench/vthreads/l02"
K = "kotlin/workbench/vthreads/l02"
read = lambda p: (ROOT / p).read_text()
demo = lambda name: f"./gradlew :vthreads:demo -Pmain=workbench.vthreads.l02.{name}"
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

# ------------------------------------------------------------------ part 1
SINGLE = f"{lab}/single/l02/ContinuationDemo.java"
RUN_SINGLE = "java --add-exports java.base/jdk.internal.vm=ALL-UNNAMED vthreads/src/single/l02/ContinuationDemo.java"

S0 = """A virtual thread is a normal `Thread` object that holds a continuation. A continuation is a task that can stop in the middle and go on later from the same line.

What must the JDK save to stop a method in the middle? It must save the line where the method is, and the values of its local variables. It must save the same for each method that called it. Each method call that did not return yet has a frame with these two things. The frames of a thread make its stack.

A continuation is a task with its frames. The JDK has an internal class for it, `jdk.internal.vm.Continuation`, with two operations:

- `run()` starts the task, or resumes it at the line where it stopped.
- `yield()`, called inside the task, stops the task and returns to the caller of `run()`. The frames stay.

`ContinuationDemo` uses this class directly:

```java solo
Continuation checkout = new Continuation(scope, () -> {
    int items = 3;                          // a local variable in a frame
    System.out.println("  task: reserved " + items + " items");
    Continuation.yield(scope);              // stop here, and keep the frames
    System.out.println("  task: charged for " + items + " items");
});
checkout.run();     // runs to the yield
checkout.run();     // goes on after the yield
```

On the test Mac with JDK 25, the full demo printed:

```text
main: first run()
  task: reserved 3 items, on main
main: run() returned, done = false
main: second run()
  task: charged for 3 items, on main
main: run() returned, done = true
```

The second `run()` did not start the task again. It went on after the `yield`, and `items` was still 3. JDK 21 printed the same lines.

A virtual thread puts your task in such a continuation. When the task comes to a blocking call, the JDK calls `yield()` for you. Your code cannot use the class in a normal build: Java does not export its package, and an internal class can change in each release.

For your code, a virtual thread is a thread. On the test Mac, its class was `java.lang.VirtualThread`, and `isVirtual()` and `isDaemon()` returned `true`. A daemon thread does not keep the JVM alive after `main` ends.

Next action: run the box below, and write the six lines that you expect before the run."""

def seq(wide):
    label = ("Sequence between main and the task of a continuation. Main calls run, and the task prints that it reserved 3 items. "
             "The task calls yield, and run returns to main. Main calls run again, and the task goes on after the yield and prints "
             "that it charged for 3 items. The task ends, and run returns with done.")
    if wide:
        s = Svg(700, 244, label)
        lx, rx, w, h, step = 70, 430, 200, 40, 52
        heads = ("The caller: main", "The task in the continuation")
        left = ("run()", "run() returns", "run() again", "run() returns: done")
        right = ("reserved 3 items", "yield()", "charged for 3 items", "end of the task")
        hc = "cap mute"
    else:
        s = Svg(340, 224, label)
        lx, rx, w, h, step = 10, 190, 140, 36, 48
        heads = ("Caller: main", "The task")
        left = ("run()", "returns", "run() again", "returns: done")
        right = ("reserved 3", "yield()", "charged for 3", "end of task")
        hc = "cap sm mute"
    s.text(lx + w / 2, 18, heads[0], hc).text(rx + w / 2, 18, heads[1], hc)
    for i in range(4):
        y = 30 + i * step
        s.card(lx, y, w, h, left[i], "sky")
        s.card(rx, y, w, h, right[i], "acc" if i == 1 else "stone")
        m = y + h / 2
        if i % 2 == 0:
            s.line(lx + w + 4, m, rx - 5, m, "ln", head=True)       # run(): main starts or resumes the task
        else:
            s.line(rx - 4, m, lx + w + 5, m, "ln-r", head=True)     # the task stops, and run() returns
    return s.svg()

FIG0 = figure("The second run() went on after the yield, with the same local variable",
              "The steps of `ContinuationDemo`, from top to bottom. A solid arrow starts or resumes the task. A dashed arrow returns to the caller.",
              seq(True), seq(False),
              "One run on the test Mac with JDK 25. The local variable `items` was 3 before the yield and after it. JDK 21 gave the same output.")

# ------------------------------------------------------------------ part 2
S1 = """A carrier is a platform thread that runs virtual threads, one at a time. At a blocking call, the virtual thread leaves its carrier, and the carrier takes the next virtual thread.

The scheduler of the JDK decides which virtual thread runs on which carrier. It is a `ForkJoinPool` that the JDK makes only for virtual threads, and its worker threads are the carriers. [JEP 444](https://openjdk.org/jeps/444) gives its two rules. By default, it has one carrier for each core. It runs the ready virtual threads first in, first out.

Two words describe the work of a carrier:

- To mount a virtual thread is to run its continuation on the carrier. The frames of the virtual thread are then on the stack of the carrier.
- To unmount it is the opposite. At a blocking call, the continuation yields, the JDK copies the frames to the heap, and the carrier is free.

Follow two carriers, C1 and C2, and three virtual threads:

1. VT1 and VT2 are ready. C1 mounts VT1, and C2 mounts VT2.
2. VT1 calls `sleep(50)`. VT1 unmounts, and C1 is free.
3. VT3 arrives, and C1 mounts it while VT1 sleeps.
4. VT2 ends, so C2 is free. The 50 ms of VT1 end, and VT1 is ready again.
5. C2 mounts VT1, and VT1 goes on after its `sleep`.

No operating system thread waited for VT1 in steps 2 to 4. The lesson "The thread-per-request wall" showed the result: 2,000 sleeps of 100 ms took 118 to 124 ms on the test Mac.

`CarrierDemo` shows the carriers. It starts 8 virtual threads. Each one prints `Thread.currentThread()`, sleeps for 50 ms, and prints it again. The text of a virtual thread names its carrier after the `@`. On the test Mac (12 cores, JDK 25), the first line of one run was:

```text
before: VirtualThread[#23,checkout-0]/runnable@ForkJoinPool-1-worker-1  after: VirtualThread[#23,checkout-0]/runnable@ForkJoinPool-1-worker-6
```

The summary of that run said that the 8 virtual threads ran on 8 carrier threads, and that all 8 finished after 74 ms. With 24 virtual threads, three runs used 12 carriers: one for each core.

Next action: run the box below, and count the carriers in the summary line."""

def cycle(wide):
    label = ("Cycle with three stations. A carrier mounts a virtual thread from the ready queue. At a blocking call the thread "
             "unmounts: its frames go to the heap, and the carrier is free. When the wait ends, the thread goes back to the ready queue.")
    if wide:
        s = Svg(700, 160, label)
        s.card(30, 40, 192, 52, "Ready queue", "stone", sub="threads that can run")
        s.card(254, 40, 192, 52, "Carrier", "sky", sub="runs one virtual thread")
        s.card(478, 40, 192, 52, "Heap", "acc", sub="the frames wait here")
        s.line(225, 66, 250, 66, "ln", head=True).line(449, 66, 474, 66, "ln", head=True)
        s.text(238, 28, "mount", "cap mute").text(462, 28, "unmount", "cap mute")
        s.line(574, 92, 574, 124, "ln-r").line(574, 124, 126, 124, "ln-r").line(126, 124, 126, 97, "ln-r", head=True)
        s.text(350, 146, "the wait ends: the thread is ready again", "cap mute")
        return s.svg()
    s = Svg(340, 300, label)
    s.card(90, 10, 210, 48, "Ready queue", "stone", sub="threads that can run")
    s.card(90, 96, 210, 48, "Carrier", "sky", sub="runs one virtual thread")
    s.card(90, 182, 210, 48, "Heap", "acc", sub="the frames wait here")
    s.line(195, 58, 195, 91, "ln", head=True).line(195, 144, 195, 177, "ln", head=True)
    s.text(212, 80, "1", "lbl").text(212, 166, "2", "lbl")
    s.line(90, 206, 56, 206, "ln-r").line(56, 206, 56, 34, "ln-r").line(56, 34, 85, 34, "ln-r", head=True)
    s.text(40, 124, "3", "lbl")
    s.text(170, 254, "1: mount", "cap sm mute").text(170, 272, "2: unmount at a blocking call", "cap sm mute")
    s.text(170, 290, "3: the wait ends, ready again", "cap sm mute")
    return s.svg()

FIG1 = figure("At a blocking call, the frames go to the heap, and the carrier takes the next thread",
              "The path of one virtual thread. The thread goes around one time for each blocking call.",
              cycle(True), cycle(False),
              "The carrier is a platform thread. A thread that waits is only frames on the heap, and it holds no carrier.")

# ------------------------------------------------------------------ part 3
S2 = """Do not write code that depends on the carrier. After each blocking call, a virtual thread can go on with a different carrier.

In the first run of `CarrierDemo` on the test Mac, 7 of the 8 virtual threads woke on a different carrier. Two of its lines:

```text
before: VirtualThread[#23,checkout-0]/runnable@ForkJoinPool-1-worker-1  after: VirtualThread[#23,checkout-0]/runnable@ForkJoinPool-1-worker-6
before: VirtualThread[#35,checkout-6]/runnable@ForkJoinPool-1-worker-7  after: VirtualThread[#35,checkout-6]/runnable@ForkJoinPool-1-worker-7
```

`checkout-0` slept on `worker-1` and woke on `worker-6`. Only `checkout-6` came back to its carrier. In the next two runs, 5 and then 8 of the 8 threads moved. Nothing told the threads.

Why does the carrier change? When the sleep ends, the virtual thread goes back to the queue of the scheduler. The carrier that is free at that time mounts it.

The JDK hides the carrier from your code. [JEP 444](https://openjdk.org/jeps/444) gives the rules:

- `Thread.currentThread()` returns the virtual thread, before and after the sleep. It never returns the carrier.
- A `ThreadLocal` is a variable with one value for each thread. The `ThreadLocal` values of the carrier are not available to the virtual thread.
- The carrier shows only in the text of `toString()`, after the `@`. Use that text only when you debug.

Does a move cost time? The demo gives no sign of it. With one carrier, no thread can move, and three runs took 72 to 82 ms. With the default carriers, three runs took 71 to 78 ms. The 8 sleeps of 50 ms overlap in the two cases, because a virtual thread that sleeps holds no carrier.

A thread dump hides virtual threads too. On the test Mac, `jcmd <pid> Thread.print` listed the carriers, and none of 100 virtual threads with names. The command `jcmd <pid> Thread.dump_to_file -format=json <file>` listed all 100.

Next action: run the box below, and predict the time of 8 sleeps on one carrier."""

def state(on_1, on_6, hot=None):
    """Three carriers at fixed places, each with the virtual thread that it carries, and what the code of checkout-0 sees."""
    def draw(s, x, y):
        for i, (thread, carrier) in enumerate(((on_1, "worker-1"), (on_6, "worker-6"), ("checkout-6", "worker-7"))):
            cx = x + i * 108
            mine = thread == "checkout-0"
            s.rect(cx, y, 104, 34, "card " + ("acc" if thread == hot else "sky" if mine else "ghost"))
            s.text(cx + 52, y + 21.5, thread, "cap sm" + (" on-acc" if thread == hot else "" if mine else " mute"))
            s.card(cx, y + 46, 104, 36, carrier, "mint")
            s.line(cx + 52, y + 35, cx + 52, y + 45, "ln-b")
        s.card(x, y + 102, 320, 44, "checkout-0", "", sub="what currentThread() gives")
    return draw
LABEL2 = ("Two panels with the same three carriers. Before the sleep, worker-1 carries checkout-0, worker-6 carries checkout-4 and "
          "worker-7 carries checkout-6. After the sleep, worker-6 carries checkout-0, worker-1 carries checkout-3 and worker-7 "
          "carries checkout-6 again. In the two panels, Thread.currentThread() gives checkout-0 to the code of checkout-0.")
BEFORE2 = ("Before the sleep", state("checkout-0", "checkout-4"))
AFTER2 = ("After the sleep", state("checkout-3", "checkout-0", hot="checkout-0"))

FIG2 = figure("`checkout-0` slept on `worker-1` and woke on `worker-6`, and its code saw the same thread",
              "Three carriers (`worker-1`, `worker-6`, `worker-7`), and above each one the virtual thread that it carries. The last row is what the code of `checkout-0` sees.",
              compare(LABEL2, 152, BEFORE2, AFTER2), compare(LABEL2, 152, BEFORE2, AFTER2, wide=False),
              "Run 1 of three of `CarrierDemo` on the test Mac. In this run, 7 of the 8 threads woke on a different carrier, and `checkout-6` came back to `worker-7`. In runs 2 and 3, 5 and 8 threads moved.")

# ------------------------------------------------------------------ part 4
S3 = """A virtual thread leaves its carrier only at a blocking call of the JDK. Code that calculates keeps the carrier until it blocks or ends.

The JDK team changed the blocking methods of the class library. Each one tests if the current thread is virtual. If it is, the method yields the continuation, and no operating system thread blocks. In the JDK 25 source, `VirtualThread.parkNanos` is the method below `sleep`, and it calls `yieldContinuation()`.

`LetGoDemo` tests five waits. It gives the scheduler one carrier. Virtual thread A waits for 200 ms. Virtual thread B starts 20 ms later, and records when it got the carrier. On the test Mac with JDK 25, one run printed:

```text
Thread.sleep           A waits 200 ms, B got the carrier after   2 ms
BlockingQueue.poll     A waits 200 ms, B got the carrier after   0 ms
sleep in synchronized  A waits 200 ms, B got the carrier after   0 ms
socket read            A waits 200 ms, B got the carrier after   0 ms
loop that calculates   A waits 200 ms, B got the carrier after 175 ms
```

Three runs gave 0 to 2 ms for the first four waits, and 170 to 176 ms for the loop.

What do the lines show?

- `sleep`, the queue and the socket read unmount. [JEP 444](https://openjdk.org/jeps/444) says the same for the classes that park a thread, such as `ReentrantLock` and `Semaphore`.
- A sleep in a `synchronized` block unmounts on JDK 25. With JDK 21 on the test Mac, B waited 181 ms in each of three runs. The virtual thread was pinned: it kept its carrier during the wait. [JEP 491](https://openjdk.org/jeps/491) removed this limit in JDK 24.
- The loop keeps the carrier. Virtual threads have no time slicing: the scheduler does not take a carrier from a thread that calculates.

A file read also keeps the carrier. In a test on the test Mac, thread A waited 300 ms in a `FileInputStream` read. Thread B got the one carrier only after that read ended.

The lesson "Pinning, ThreadLocals and other traps" gives the cases that still pin on JDK 25.

Next action: run the box below, and guess which of the five waits makes B wait."""

rows3 = [("Thread.sleep", 2, "2 ms", "sky"), ("BlockingQueue.poll", 0, "0 ms", "sky"), ("Sleep in synchronized", 0, "0 ms", "sky"),
         ("Socket read", 0, "0 ms", "sky"), ("Loop that calculates", 175, "175 ms", "sky")]
aria3 = ("Bars: with one carrier, virtual thread B got the carrier after 2 milliseconds when thread A slept, after 0 milliseconds "
         "when A waited on a queue, slept in a synchronized block or waited in a socket read, and after 175 milliseconds when A ran "
         "a loop that calculates for 200 milliseconds.")
FIG3 = figure("With one carrier, only the loop that calculates made thread B wait",
              "Milliseconds before virtual thread B got the one carrier, for five waits of virtual thread A. The dashed mark is the wait of A.",
              bars(rows3, 200, aria3, accent=4, ref=(200, "A waits 200 ms")),
              bars(rows3, 200, aria3, accent=4, wide=False, ref=(200, "A waits 200 ms")),
              "One run of `LetGoDemo` on the test Mac with JDK 25. B starts about 20 ms after A, so 175 ms is the rest of the loop. With JDK 21, the bar of the sleep in `synchronized` was 181 ms.")

# ------------------------------------------------------------------ part 5
S4 = """The frames of a waiting virtual thread are objects on the heap, and their size follows the real depth of the stack. A platform thread reserves its full stack at the start: 2 MB on the test Mac.

When a virtual thread unmounts, the JDK copies its frames from the stack of the carrier into a stack chunk. A stack chunk is an object of the class `jdk.internal.vm.StackChunk`. The garbage collector manages it as it manages each object. When the thread mounts again, the JDK copies frames back to the stack of a carrier.

`StackOnHeapDemo` measures the size. It starts 10,000 virtual threads. Each one calls a method to a chosen depth, and then waits on a latch. The demo reads the used heap before and after. On the test Mac, one run printed:

```text
depth   1: 10,000 parked virtual threads use about 21 MB of heap (2,293 bytes each)
depth 200: 10,000 parked virtual threads use about 120 MB of heap (12,635 bytes each)
```

Three runs gave 2,153 to 2,293 bytes at depth 1, and 7,712 to 13,791 bytes at depth 200. At depth 1,000, three runs gave 19,283 to 19,497 bytes. The numbers at depth 200 change much between runs. A probable cause: the JIT compiler changes the size of the frames while the program runs.

So 200 times the depth cost about 3 to 6 times the memory. Each waiting thread has a fixed part: the `Thread` object, and the frames of the JDK methods that wait. A class histogram of 10,000 waiting virtual threads on the test Mac showed 10,000 `StackChunk` objects of about 1,592 bytes each. It also showed 10,000 `VirtualThread` objects of 168 bytes each.

At depth 1,000, one waiting virtual thread used about 19 KB. That is about 1% of the 2 MB that a platform thread reserves.

The limit of the measure: the demo subtracts two readings of the used heap after `System.gc()`. That method is rough, and your numbers can be different.

Next action: run the box below, and guess the factor between depth 1 and depth 200."""

rows4 = [("Depth 1", 2230, "2,230", "butter"), ("Depth 200", 12635, "12,635", "butter"), ("Depth 1,000", 19466, "19,466", "butter")]
aria4 = ("Bars: one waiting virtual thread used 2,230 bytes of heap with a call stack of depth 1, 12,635 bytes at depth 200 "
         "and 19,466 bytes at depth 1,000.")
FIG4 = figure("A virtual thread that waits 1,000 calls deep used about 19 KB of heap",
              "Heap bytes for one waiting virtual thread, by the depth of its call stack.",
              bars(rows4, 19466, aria4, accent=2), bars(rows4, 19466, aria4, accent=2, wide=False),
              "The middle run of three of `StackOnHeapDemo` on the test Mac, with 10,000 threads in each run. At depth 200, the three runs gave 7,712 to 13,791 bytes. A platform thread reserves 2,097,152 bytes.")

# ------------------------------------------------------------------ the record
L = {
 "id": "vt-02",
 "format": 2,
 "title": "How virtual threads work: carriers and continuations",
 "minutes": 60,
 "goal": "By the end, you can say how a blocked virtual thread leaves its carrier, where its stack goes, and how the scheduler brings it back. You can name the waits that keep the carrier.",
 "before": [
  {"id": "conc-01", "idea": "Each thread has its own stack for its method calls, and all threads share the heap."},
  {"id": "exec-08", "idea": "A `ForkJoinPool` is a thread pool where each worker thread takes tasks from queues."},
  {"id": "vt-01", "idea": "A virtual thread is a `Thread` that the JDK schedules, and a virtual thread that waits holds no operating system thread."}
 ],
 "warmup": {
  "q": "8 virtual threads each print `Thread.currentThread()`, sleep for 50 ms, and print it again. The text names the platform thread that runs the virtual thread. On a Mac with 12 cores, how many of the 8 threads name a different platform thread after the sleep?",
  "options": ["None, because a thread cannot change its operating system thread",
              "All 8, in each run",
              "5 to 8, different in each run",
              "Exactly 4, one half of them"],
  "answer": 2,
  "why": "In three runs on the test Mac, 7, then 5, then 8 of the 8 threads woke on a different platform thread. During the sleep, a virtual thread holds no platform thread. After the sleep, the platform thread that is free at that time runs it. Your numbers can be different."
 },
 "sections": [
  {"h": "What a virtual thread is made of: a Thread and a continuation", "body": S0, "figure": FIG0,
   "try": {"title": "Stop a task in the middle, and resume it", "minutes": 4,
    "steps": ["Read `ContinuationDemo`, and write the six lines that you expect.",
              "Run the command of the box from the `labs` folder.",
              "Run it again with no `--add-exports` option, and read the error."],
    "code": {"lang": "java", "solo": True, "title": "ContinuationDemo.java", "src": read(SINGLE), "run": RUN_SINGLE, "file": SINGLE},
    "expect": "The task prints `reserved 3 items`, and then `main` prints that `run()` returned with `done = false`. The second `run()` prints `charged for 3 items`, and then `done = true`. The two task lines end with `on main`: a continuation runs on the thread that calls `run()`. With no `--add-exports` option, the compiler stops with `package jdk.internal.vm is not visible`."}},
  {"h": "Mount, unmount, mount again: a few carriers run all virtual threads", "body": S1, "figure": FIG1,
   "refs": [{"title": "JEP 444: Virtual Threads (the section on the scheduler)", "url": "https://openjdk.org/jeps/444", "kind": "read"}],
   "try": {"title": "Count the carriers", "minutes": 3,
    "steps": ["Run the command of the box from the `labs` folder.",
              "Count the carriers in the summary line, and compare the number with your cores.",
              "Add `-Pargs='24'` for 24 virtual threads, and count the carriers again."],
    "code": jv("CarrierDemo"),
    "expect": "On the test Mac (12 cores), 8 virtual threads ran on 8 carriers in three runs, and each run took 71 to 78 ms. With 24 virtual threads, three runs used 12 carriers and took 71 to 79 ms. The scheduler has one carrier for each core, and it does not start more for threads that sleep."}},
  {"h": "A virtual thread wakes on any carrier, and its code cannot tell", "body": S2, "figure": FIG2,
   "try": {"title": "Run all threads on one carrier", "minutes": 3,
    "steps": ["Predict the time of 8 sleeps of 50 ms on one carrier.",
              "Run the command of the box from the `labs` folder.",
              "Read the last line of the output: `isVirtual()` and `daemon`."],
    "code": {"lang": "bash", "title": "CarrierDemo with one carrier", "src": f"{demo('CarrierDemo')} -Pargs='8 1'\n"},
    "expect": "Each line shows `worker-1` before and after the sleep, and 0 threads moved. On the test Mac, three runs took 72 to 82 ms, and not 400 ms: the sleeps overlap. The last line prints `true` for `isVirtual()` and `true` for `daemon`."}},
  {"h": "Where a virtual thread lets go of its carrier, and where it keeps it", "body": S3, "figure": FIG3,
   "try": {"title": "Find the wait that keeps the carrier", "minutes": 4,
    "steps": ["Read `LetGoDemo`, and guess which of the five waits makes B wait.",
              "Run the command of the box from the `labs` folder.",
              "Add `Thread.sleep(1);` to the body of the loop that calculates, and run the demo again."],
    "code": jv("LetGoDemo"),
    "expect": "On the test Mac with JDK 25, B got the carrier after 0 to 2 ms for the first four waits. For the loop, B waited 170 to 176 ms. With `Thread.sleep(1)` in the body of the loop, B got the carrier after 0 to 1 ms in a test. Each sleep is a blocking call, so A unmounts. On a JDK older than 24, the line `sleep in synchronized` also shows a long wait."}},
  {"h": "Where the saved stack is, and how large it is", "body": S4, "figure": FIG4,
   "try": {"title": "Measure a waiting virtual thread", "minutes": 4,
    "steps": ["Guess the factor between the heap at depth 1 and the heap at depth 200.",
              "Run the command of the box from the `labs` folder.",
              "Add `-Pargs=1000` for depth 1,000, and run it again."],
    "code": jv("StackOnHeapDemo"),
    "expect": "On the test Mac, one waiting virtual thread used 2,153 to 2,293 bytes at depth 1 and 7,712 to 13,791 bytes at depth 200. The factor is about 3 to 6, and not 200. At depth 1,000, it used 19,283 to 19,497 bytes: about 1% of the 2 MB of a platform thread. Your numbers can be different."}}
 ],
 "analogy": "A restaurant has four waiters, and it writes the service of each table on an order slip. When a table waits for the kitchen, the waiter puts its slip on a board and takes a slip that is ready. When the dish is ready, a free waiter takes that slip and goes on from its last line. The slip is the virtual thread with its frames, the waiters are the carriers, and the board is the heap. The picture breaks at long work: a waiter who cuts onions for one table keeps that slip in his hand. A real manager sends a second waiter, and the scheduler does not.",
 "in_your_world": "You meet the carriers in each thread dump of a service that uses virtual threads. `jcmd <pid> Thread.print` shows threads with the name `ForkJoinPool-1-worker-N`: these are the carriers, and the virtual threads are not in that list. Use `jcmd <pid> Thread.dump_to_file -format=json <file>` to see the virtual threads with their stacks. Give a name to each virtual thread that you want to find in that file. In a log line, the text after the `@` is the carrier at that time, and it is different after the next wait.",
 "mistake": "The usual mistake is to think of a virtual thread as a faster platform thread, and to run a long calculation on it. The calculation keeps its carrier, because nothing takes a carrier from a thread that calculates. With 12 carriers, 12 such threads stop each other virtual thread of the program: requests wait, and timers fire late. Run long calculations on a pool of platform threads with one thread for each core. Keep virtual threads for code that waits.",
 "compare": {
  "title": "Virtual threads save the stack, and coroutines save a state machine",
  "java": {"title": "Java: the JDK saves the real stack",
           "src": "// each method can block, also deep inside an old library\nvoid checkout(Basket b) throws InterruptedException {\n    Payment paid = bank.charge(b);         // a blocking network read: unmounts here\n    Thread.sleep(Duration.ofMillis(30));   // unmounts here too\n    orders.save(b, paid);                  // a blocking database call on a socket: unmounts\n}\n\n// run it on a virtual thread; no line of checkout() changes\nThread.ofVirtual().name(\"checkout-\", 0).start(() -> {\n    try { checkout(basket); } catch (InterruptedException e) { Thread.currentThread().interrupt(); }\n});"},
  "kotlin": {"title": "Kotlin: the compiler makes a state machine",
             "src": "// only a suspend call can pause; the compiler changes this function\nsuspend fun checkout(b: Basket) {\n    val paid = bank.charge(b)      // must be a suspend function to free the thread\n    delay(30)\n    orders.save(b, paid)           // a blocking database call here blocks the thread\n}\n\n// about what the compiler makes (shortened):\n// class CheckoutContinuation(var label: Int, var paid: Payment?)\n// label 0: call charge(b); label = 1; return COROUTINE_SUSPENDED\n// label 1: paid = result; call delay(30); label = 2; return COROUTINE_SUSPENDED\n// label 2: orders.save(b, paid)"},
  "note": "Each version stops in the middle of a function and goes on later, possibly on a different thread. Kotlin coroutines are stackless. The compiler changes each `suspend` function into a state machine: a class with a counter for the next step, and fields for the local variables. The [design document of coroutines](https://github.com/Kotlin/KEEP/blob/master/proposals/coroutines.md) describes it. So only a `suspend` call can pause.\n\nVirtual threads are stackful. The JVM copies the real frames, so a blocking JDK call at each depth of the stack can unmount. This is also true in a library that is older than virtual threads. The fibers of the lab are state machines with a counter, in the Kotlin style."
 },
 "worked": {
  "title": "Follow one checkout through a sleep",
  "steps": [
   {"say": "Read the task. The comments with numbers mark the four points where the state of the virtual thread changes. `sleepQuietly` is a small helper that calls `Thread.sleep` and handles the interrupt.",
    "code": "Thread vt = Thread.ofVirtual().name(\"checkout-1\").start(() -> {   // 1. start: in the queue of the scheduler\n    Stock stock = warehouse.reserve(basket);   // 2. mounted on a carrier, for example worker-2\n    sleepQuietly(Duration.ofMillis(50));       // 3. unmounts here; worker-2 is free\n    bank.charge(basket, stock);                // 4. goes on, possibly on worker-4\n});", "lang": "java",
    "alt_lang": "kotlin",
    "alt_code": "val vt = Thread.ofVirtual().name(\"checkout-1\").start {   // 1. start: in the queue of the scheduler\n    val stock = warehouse.reserve(basket)      // 2. mounted on a carrier, for example worker-2\n    Thread.sleep(Duration.ofMillis(50))        // 3. unmounts here; worker-2 is free\n    bank.charge(basket, stock)                 // 4. goes on, possibly on worker-4\n}"},
   {"say": "Point 1, the start. `start()` runs no line of the task on the thread of the caller. It puts the continuation of the virtual thread in the queue of the scheduler, and the caller goes on."},
   {"say": "Point 2, the mount. A free carrier, for example `worker-2`, takes the task and calls `run()` on the continuation. The frames of the lambda and of `warehouse.reserve` are now on the stack of `worker-2`. In these frames, `Thread.currentThread()` is `checkout-1`."},
   {"say": "Point 3, the unmount. `sleep` comes to `parkNanos`, which sets a timer of 50 ms and yields the continuation. The JDK copies the frames into a stack chunk on the heap, and `run()` returns on `worker-2`. Then `worker-2` mounts a different virtual thread. No operating system thread is blocked."},
   {"say": "Point 4, the second mount. The timer makes `checkout-1` ready, and its continuation goes back to the queue. The next free carrier, for example `worker-4`, mounts it, and `sleep` returns. The code calls `bank.charge`, and no line of it can see the move."}
  ]
 },
 "lab": {
  "title": "Build a scheduler with one carrier",
  "minutes": 15,
  "files": [f"{lab}/main/{P}/ToyScheduler.java", f"{lab}/main/{P}/Fiber.java", f"{lab}/main/{P}/Step.java"],
  "run": "./gradlew :vthreads:test --tests 'workbench.vthreads.l02.*'",
  "steps": [
   "Read `Fiber` and `Step`. A `Fiber` is a continuation that a person wrote: each `resume()` runs to the next wait and returns a `Step`.",
   "Run the tests, and read the messages. On the test Mac, all six tests failed with `UnsupportedOperationException`.",
   "In `ToyScheduler`, add a ready queue (`ArrayDeque<Fiber>`), a timer queue (`PriorityQueue`) and a clock (`long now`).",
   "Write `run()` as one loop. If no fiber is ready, move the clock to the first wake-up time, and make the fibers of that time ready. Then mount one ready fiber with `resume()`.",
   "Run the tests two times. Read the test with 10,000 fibers: 30,000 mounts on one thread, and the clock ends at 150 ms."
  ],
  "hints": [
   "Sort the timer queue by the wake-up time, and then by a sequence number that you increase at each park. Fibers with the same wake-up time then keep their order.",
   "Java 21 has a `switch` on the sealed `Step`: `switch (step) { case Step.Sleep s -> ...; case Step.Done d -> { } }`. The compiler tests that the two cases are there.",
   "Move fibers out of the timer queue only when the ready queue is empty. Code takes no virtual time, so the clock moves only when no fiber can run."
  ],
  "done_when": "All six tests in `ToySchedulerTest` pass in two runs in sequence."
 },
 "drill": {
  "title": "The scheduler loop, from memory",
  "minutes": 5,
  "prompt": "Close the lab. In an empty file, write the body of `run()`. It needs a ready queue, a timer queue in the order of the wake-up time, a virtual clock, and the mount and unmount steps. Then write next to each part the thing of the JDK that it stands for.",
  "answer": {"lang": "java", "src": "int mounts = 0;\nwhile (!ready.isEmpty() || !sleeping.isEmpty()) {\n    if (ready.isEmpty()) {                          // JDK: the carriers are idle\n        now = sleeping.peek().wakeAt();\n        while (!sleeping.isEmpty() && sleeping.peek().wakeAt() <= now) {\n            ready.addLast(sleeping.poll().fiber()); // JDK: a timer makes the thread ready again\n        }\n    }\n    Fiber f = ready.pollFirst();                    // JDK: a carrier takes the next task (first in, first out)\n    mounts++;\n    Step step = f.resume();                         // JDK: mount, Continuation.run()\n    if (step instanceof Step.Sleep s) {             // JDK: Continuation.yield() at sleep, unmount\n        sleeping.add(new Parked(now + s.millis(), seq++, f));\n    }\n}\nreturn mounts;",
             "alt": {"lang": "kotlin", "src": "var mounts = 0\nwhile (ready.isNotEmpty() || sleeping.isNotEmpty()) {\n    if (ready.isEmpty()) {                          // JDK: the carriers are idle\n        now = sleeping.peek().wakeAt\n        while (sleeping.isNotEmpty() && sleeping.peek().wakeAt <= now) {\n            ready.addLast(sleeping.poll().fiber)    // JDK: a timer makes the thread ready again\n        }\n    }\n    val f = ready.removeFirst()                     // JDK: a carrier takes the next task (first in, first out)\n    mounts++\n    when (val step = f.resume()) {                  // JDK: mount, Continuation.run()\n        is Step.Sleep -> sleeping.add(Parked(now + step.millis(), seq++, f))   // JDK: yield() at sleep, unmount\n        is Step.Done -> {}\n    }\n}\nreturn mounts"}}
 },
 "recap": [
  "A virtual thread is a `Thread` that runs its task in a continuation. The task stops at `yield()` and goes on later with the same frames.",
  "A carrier is a platform thread of the scheduler. It mounts a ready virtual thread, and the thread unmounts at a blocking call.",
  "A virtual thread can wake on a different carrier after each blocking call, and `Thread.currentThread()` always returns the virtual thread.",
  "A sleep, a queue, a lock and a socket read unmount. A loop that calculates and a file read keep the carrier, and virtual threads have no time slicing.",
  "The frames of a waiting virtual thread are stack chunks on the heap: about 2 KB for a short stack on the test Mac."
 ],
 "quiz": [
  {"q": "A virtual thread is mounted on `ForkJoinPool-1-worker-3`. What does `Thread.currentThread()` return in its code?",
   "options": ["The carrier thread `ForkJoinPool-1-worker-3`", "The virtual thread", "`null`, because the JVM does not register virtual threads", "The `ForkJoinPool` of the scheduler"],
   "answer": 1,
   "why": "The JDK hides the carrier. Code in a virtual thread always sees the virtual thread as the current thread, so a `ThreadLocal` and `interrupt()` work for each virtual thread. The carrier shows only in the text of `toString()`."},
  {"q": "On a computer with 8 cores and default settings, 100,000 virtual threads each sleep for 10 seconds. How many carrier threads does the scheduler need while they sleep?",
   "options": ["100,000: one for each virtual thread", "256: the maximum of the scheduler", "No more than 8", "1: the scheduler has one thread"],
   "answer": 2,
   "why": "By default, the scheduler has one carrier for each core. A virtual thread that sleeps is unmounted and needs no carrier. On the test Mac with 12 cores, 24 virtual threads that sleep ran on 12 carriers."},
  {"q": "A scheduler has 4 carriers. Four virtual threads each run a loop that calculates for 2 seconds with no blocking call. A fifth virtual thread must write a log line each 100 ms. What occurs with the log lines?",
   "options": ["They come on time, because the JVM gives each virtual thread a short turn", "They stop for about 2 seconds, until one loop ends", "The JVM moves the fifth thread to a new platform thread", "The loops stop each 10 ms, so that other threads can run"],
   "answer": 1,
   "why": "Virtual threads have no time slicing. A virtual thread leaves its carrier only when it blocks or ends. On the test Mac with one carrier, a loop of 200 ms made a second virtual thread wait 170 to 176 ms."},
  {"q": "A virtual thread waits in `queue.take()`, 120 calls deep in a library. Where are its 120 frames?",
   "options": ["On the stack of its carrier, which stays reserved for it", "In a native stack of 2 MB that the thread reserved at its start", "On the heap, in stack chunk objects", "Nowhere: the JDK runs the method again from its first line"],
   "answer": 2,
   "why": "At the unmount, the JDK copies the frames into stack chunk objects on the heap, and the carrier is free. The size follows the real depth: on the test Mac, about 19 KB at depth 1,000."},
  {"q": "You call `t.interrupt()` on a virtual thread that is in `Thread.sleep(10_000)`. What occurs?",
   "options": ["`sleep` throws `InterruptedException` at once", "Nothing for 10 seconds, because the thread is unmounted", "The JVM stops the virtual thread with no exception", "The carrier thread gets the interrupt"],
   "answer": 0,
   "why": "An interrupt works for a virtual thread as it works for a platform thread. On the test Mac, `sleep` threw `InterruptedException` in less than 1 ms, and the interrupt flag was `false` after it.",
   "from": "conc-02"}
 ],
 "flashcards": [
  {"front": "What is a continuation?", "back": "A task that can stop at `yield()` and go on later from the same line, with the same frames."},
  {"front": "What is a carrier thread?", "back": "A platform thread of the virtual thread scheduler. It runs one virtual thread at a time, while that thread is mounted."},
  {"front": "What occurs when a virtual thread unmounts?", "back": "At a blocking call, its continuation yields. The JDK copies the frames to the heap, and the carrier takes the next ready virtual thread."},
  {"front": "How many carriers does the default scheduler have?", "back": "One for each core. The system property `jdk.virtualThreadScheduler.parallelism` changes the number."},
  {"front": "Does the JVM give each virtual thread a time slice?", "back": "No. A virtual thread keeps its carrier until it blocks or ends."},
  {"front": "Where are the frames of a waiting virtual thread?", "back": "On the heap, in stack chunk objects. Their size follows the real depth of the stack."},
  {"front": "Name two waits that unmount a virtual thread, and one that keeps the carrier.", "back": "Unmount: `Thread.sleep`, a socket read, `BlockingQueue.poll`. Keeps the carrier: a loop that calculates, or a file read."}
 ],
 "terms": [
  {"term": "Continuation", "plain": "A task that can stop at a point and go on later from the same line, with its frames."},
  {"term": "Frame", "plain": "The record of one method call that did not return yet: its local variables and the line to go back to."},
  {"term": "Carrier thread", "plain": "A platform thread that runs virtual threads, one at a time."},
  {"term": "Mount", "plain": "To start or resume a virtual thread on a carrier."},
  {"term": "Unmount", "plain": "To take a virtual thread off its carrier at a blocking call."},
  {"term": "Scheduler", "plain": "The `ForkJoinPool` that gives each ready virtual thread to a free carrier."},
  {"term": "Stack chunk", "plain": "An object on the heap that holds the frames of an unmounted virtual thread."},
  {"term": "Time slicing", "plain": "A scheduler stops a thread that runs after a short turn. The operating system does this, and the virtual thread scheduler does not."}
 ],
 "explain_back": {
  "prompt": "A friend asks: \"A virtual thread is a real `Thread`. How can 100,000 of them run on 12 operating system threads? `Thread.sleep` blocks the thread.\" Explain what occurs when a virtual thread sleeps.",
  "answer": "A virtual thread runs its task in a continuation, on a carrier thread from a small `ForkJoinPool` with one thread for each core. When the code calls `sleep`, the JDK sets a timer and yields the continuation: it copies the frames to the heap, and the carrier runs a different virtual thread. When the timer ends, the virtual thread goes back to the queue, and a free carrier mounts it. So 100,000 threads that sleep are objects on the heap, and only the threads that run need a carrier."
 },
 "deeper": {
  "minutes": 8,
  "body": "Read the scheduler in the JDK 25 source: the method `VirtualThread.createDefaultScheduler` makes the `ForkJoinPool`. Its parallelism is `Runtime.availableProcessors()`, or the value of the system property `jdk.virtualThreadScheduler.parallelism`. The pool runs in async mode, which is first in, first out. The property `jdk.virtualThreadScheduler.maxPoolSize` limits the platform threads of the pool. Its default is 256, or the parallelism if that number is larger.\n\nWhy is a file read different? [JEP 444](https://openjdk.org/jeps/444) gives the cause: many file operations of the operating system have no form that does not block. The same document says that the scheduler can add a platform thread temporarily in such a case. In the test with the `FileInputStream` read on JDK 25, thread B still got a carrier only after the read ended.\n\n`Thread.yield()` did not help the loop in a test. On the test Mac with one carrier, a loop with `Thread.yield()` in its body kept thread B away for 170 to 178 ms. With `Thread.sleep(1)` in its body, B got the carrier after 0 to 1 ms. Do not count on `yield` to share a carrier."
 },
 "sources": [
  {"title": "JEP 444: Virtual Threads", "url": "https://openjdk.org/jeps/444"},
  {"title": "JEP 491: Synchronize Virtual Threads without Pinning", "url": "https://openjdk.org/jeps/491"},
  {"title": "Thread (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/lang/Thread.html"},
  {"title": "Virtual Threads (Java SE 25 Core Libraries guide)", "url": "https://docs.oracle.com/en/java/javase/25/core/virtual-threads.html"},
  {"title": "Kotlin coroutines design document (KEEP): state machines", "url": "https://github.com/Kotlin/KEEP/blob/master/proposals/coroutines.md"}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/vt02_stage.py)
from vt02_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/vt-02.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
