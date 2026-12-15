"""Lesson exec-02, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/exec02.py

Each number in this lesson comes from a run on the test Mac (Apple M2 Max, 12 cores, macOS 27.0.1,
OpenJDK 25.0.5). The runs are listed in brief/retrofit/exec-02.md.
"""
import json, math, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, compare, figure

lab = "labs/executors/src"
P = "java/workbench/executors/l02"
K = "kotlin/workbench/executors/l02"
read = lambda p: (ROOT / p).read_text()
demo = lambda name: f"./gradlew :executors:demo -Pmain=workbench.executors.l02.{name}"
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
def body(text, **pairs):
    """Put each code pair in its place: the text has a line @NAME@ for the pair NAME."""
    for k, v in pairs.items():
        assert f"@{k}@" in text, k
        text = text.replace(f"@{k}@", v)
    assert "@" not in text, "a pair has no place"
    return text

# ------------------------------------------------------------------ figure helpers
def seven(wide, label, groups, acc):
    """Where each task of the burst went: one group for each rule. groups: (header, task numbers, hue).
    acc: the index of the group that the text talks about (its header card has the accent)."""
    rows = lambda n, per: max(1, math.ceil(n / per))
    if wide:
        s = Svg(700, 56 + max(rows(len(g[1]), 2) for g in groups) * 40, label)
        for i, (head, tasks, hue) in enumerate(groups):
            x = 9 + i * 174
            s.card(x, 8, 160, 34, head, "acc" if i == acc else "stone")
            for j, n in enumerate(tasks):
                s.card(x + 3 + (j % 2) * 80, 54 + (j // 2) * 40, 74, 34, f"task {n}", hue)
            if not tasks:
                s.card(x + 3, 54, 154, 34, "no task", "ghost", cls="cap mute")
        return s.svg()
    s = Svg(340, sum(42 + rows(len(g[1]), 4) * 40 for g in groups), label)
    y = 4
    for i, (head, tasks, hue) in enumerate(groups):
        s.card(10, y, 320, 30, head, "acc" if i == acc else "stone")
        for j, n in enumerate(tasks):
            s.card(10 + (j % 4) * 82, y + 36 + (j // 4) * 40, 74, 34, f"task {n}", hue)
        if not tasks:
            s.card(10, y + 36, 320, 34, "no task", "ghost", cls="cap mute")
        y += 42 + rows(len(tasks), 4) * 40
    return s.svg()

# ------------------------------------------------------------------ part 1
S0 = body("""`ThreadPoolExecutor` puts a new task in its queue before it starts a thread above the core size. It is the class behind `newFixedThreadPool`, and its constructor takes five settings:

@CTOR@

- The core pool size is the number of threads that the pool keeps, also when they are idle.
- The maximum pool size is the largest number of threads that the pool can have.
- The keep-alive time is the time that an idle thread above the core size stays.
- The work queue holds the tasks that wait. This one has room for 2 tasks.
- The rejection handler gets each task that the pool cannot take. `AbortPolicy` is the default.

Each call of `execute` goes through four rules, in this order:

1. If the pool has fewer threads than the core size, it starts a new thread for the task.
2. If not, the pool offers the task to the queue.
3. If the queue is full, the pool starts a new thread, up to the maximum.
4. If the pool is at the maximum, it gives the task to the rejection handler.

Rule 1 also applies when a thread of the pool is idle.

`PoolPuzzleDemo` sends seven tasks of 500 ms each to this pool. On the test Mac, each of three runs printed:

```text
core=2 max=4 queue=bounded policy=abort
task 1 accepted: threads=1 queued=0
task 2 accepted: threads=2 queued=0
task 3 accepted: threads=2 queued=1
task 4 accepted: threads=2 queued=2
task 5 accepted: threads=3 queued=2
task 6 accepted: threads=4 queued=2
task 7 REJECTED: threads=4 queued=2
```

Tasks 1 and 2 started the two core threads. Tasks 3 and 4 went into the queue. Only then, with a full queue, did tasks 5 and 6 get new threads. Task 7 found four threads and a full queue, and `execute` threw `RejectedExecutionException`.

Most people expect the opposite order: more threads first, and the queue second. The pool does it this way because a task in a queue is cheap and a thread is not. The threads above the core size are for a burst that the queue cannot hold.

Next action: do the box below, and write where each of the seven tasks goes before you run the demo.""",
 CTOR=pair('''new ThreadPoolExecutor(
    2,                                      // corePoolSize
    4,                                      // maximumPoolSize
    60, TimeUnit.SECONDS,                   // keepAliveTime
    new ArrayBlockingQueue<>(2),            // the work queue: room for 2 tasks
    new ThreadPoolExecutor.AbortPolicy());  // the rejection handler''', '''ThreadPoolExecutor(
    2,                                      // corePoolSize
    4,                                      // maximumPoolSize
    60, TimeUnit.SECONDS,                   // keepAliveTime
    ArrayBlockingQueue(2),                  // the work queue: room for 2 tasks
    ThreadPoolExecutor.AbortPolicy())       // the rejection handler'''))

RULES = [("1. Core thread", (1, 2), "mint", "2 core threads busy"), ("2. Queue", (3, 4), "lilac", "queue full"),
         ("3. New thread", (5, 6), "mint", "4 threads busy"), ("4. Rejected", (7,), "stone", None)]
def rules(wide):
    """The four rules as a flow. A task goes to the next rule when the words at the arrow are true."""
    label = ("Four rules in a row. Rule 1: tasks 1 and 2 start the two core threads. The 2 core threads are busy, so rule 2 comes next: tasks 3 "
             "and 4 go into the queue. The queue is full, so rule 3 comes next: tasks 5 and 6 get new threads. The 4 threads are busy, so "
             "rule 4 comes next: the pool rejects task 7.")
    s = Svg(700, 128, label) if wide else Svg(340, 280, label)
    for i, (head, tasks, hue, full) in enumerate(RULES):
        x, y = (10 + i * 180.6, 34) if wide else (10, 4 + i * 78)
        s.card(x, y, 138 if wide else 150, 40, head, "acc" if i == 1 else "stone")
        for j, n in enumerate(tasks):
            if wide:
                s.card(x + (j * 72 if len(tasks) > 1 else 36), 84, 66, 36, f"task {n}", hue)
            else:
                s.card(172 + j * 82, y + 2, 76, 36, f"task {n}", hue)
        if full and wide:
            s.text(x + 159.3, 18, full, "cap")
            s.line(x + 144, 54, x + 173, 54, "ln", True)
        elif full:
            s.line(85, y + 45, 85, y + 72, "ln", True)
            s.text(102, y + 63, full, "cap", "start")
    return s.svg()

FIG0 = figure("The pool put tasks 3 and 4 in the queue before it started threads for tasks 5 and 6",
              "The four rules for a pool with core 2, maximum 4 and a queue of 2. A task goes to the next rule only when the words at the arrow are true.",
              rules(True), rules(False),
              "The result of `PoolPuzzleDemo` on the test Mac, the same in three runs. Each task takes 500 ms, so no thread is free in the burst.")

# ------------------------------------------------------------------ part 2
S1 = """A new thread runs the task that made the pool start it. So tasks 5 and 6 run before tasks 3 and 4, which came earlier.

The `done` lines of the same run show it:

```text
     518 ms  task 1 done on pool-1-thread-1
     526 ms  task 2 done on pool-1-thread-2
     526 ms  task 5 done on pool-1-thread-3
     526 ms  task 6 done on pool-1-thread-4
    1026 ms  task 3 done on pool-1-thread-1
    1035 ms  task 4 done on pool-1-thread-2
all done in 1037 ms, completed tasks: 6
```

In three runs, tasks 1, 2, 5 and 6 ended at 510 to 527 ms. Tasks 3 and 4 ended at 1,013 to 1,035 ms. Task 3 came third, and it ended fifth in each run.

Why? Rule 3 gives the new thread its task directly, and that task never goes through the queue. Tasks 3 and 4 wait in the queue until a thread is free. The first thread is free after 500 ms, when its first task ends. In each of the three runs, `pool-1-thread-1` then took task 3.

The queue of this pool is first in, first out. That rule is for the tasks in the queue only. The pool makes no promise that tasks run in the order of their arrival.

What do you do when the order matters? Use a pool of one thread. The documentation of `Executors.newSingleThreadExecutor()` says that its tasks run in sequence, one at a time. With two threads or more, two tasks run at the same time, and no order holds.

The last line says `completed tasks: 6`. That count is correct: the pool never ran task 7.

Next action: do the box below, and find the task that ends last."""

def gantt(wide):
    label = ("Timeline of four threads. Thread 1 runs task 1 until 518 milliseconds and then task 3 until 1,026. Thread 2 runs task 2 until 526 "
             "and then task 4 until 1,035. Thread 3 runs task 5 until 526, and thread 4 runs task 6 until 526.")
    data = [("thread-1", [(1, 0, 518, "sky"), (3, 518, 1026, "acc")]), ("thread-2", [(2, 0, 526, "sky"), (4, 526, 1035, "lilac")]),
            ("thread-3", [(5, 0, 526, "sky")]), ("thread-4", [(6, 0, 526, "sky")])]
    if wide:
        s = Svg(700, 190, label)
        x = lambda t: 110 + 570 * t / 1040
        for i, (name, tasks) in enumerate(data):
            y = 8 + i * 38
            s.text(10, y + 19, name, "lbl", "start")
            for n, a, b, hue in tasks:
                s.card(x(a), y, x(b) - x(a) - 4, 28, f"task {n}", hue)
        s.line(x(0), 164, x(1040), 164, "axis")
        for t, txt in ((0, "0 ms"), (500, "500 ms"), (1000, "1,000 ms")):
            s.line(x(t), 160, x(t), 168, "axis")
            s.text(x(t), 184, txt, "cap sm mute")
        return s.svg()
    s = Svg(340, 222, label)
    x = lambda t: 10 + 320 * t / 1040
    for i, (name, tasks) in enumerate(data):
        y = 2 + i * 48
        s.text(10, y + 14, name, "lbl", "start")
        for n, a, b, hue in tasks:
            s.card(x(a), y + 20, x(b) - x(a) - 4, 24, f"task {n}", hue)
    s.line(x(0), 198, x(1040), 198, "axis")
    for t in (0, 500, 1000):
        s.line(x(t), 194, x(t), 202, "axis")
    s.text(10, 216, "0 ms", "cap sm mute", "start").text(x(500), 216, "500 ms", "cap sm mute").text(330, 216, "1,000 ms", "cap sm mute", "end")
    return s.svg()

FIG1 = figure("Task 3 came third and ended fifth, because tasks 5 and 6 ran before it",
              "The task that each thread ran, on a scale of time in milliseconds. The pool started `thread-3` and `thread-4` for tasks 5 and 6.",
              gantt(True), gantt(False),
              "The `done` times of one run of `PoolPuzzleDemo` on the test Mac. Tasks 3 and 4 waited in the queue for 500 ms. Your times will be different.")

# ------------------------------------------------------------------ part 3
S2 = body("""Give the queue a limit. With a queue that has no limit, the pool never starts a thread above the core size, and it never rejects a task.

`Executors.newFixedThreadPool(n)` makes such a pool. This is its line in the source of JDK 25:

@FIXED@

A `LinkedBlockingQueue` with no capacity has no limit. So rule 2 always puts the task in the queue, and rules 3 and 4 never run.

Run the seven tasks with this queue and a maximum of 4. On the test Mac, each of three runs printed:

```text
task 5 accepted: threads=2 queued=3
task 6 accepted: threads=2 queued=4
task 7 accepted: threads=2 queued=5
```

The pool accepted all seven tasks, and it stayed at two threads. The last task ended at 2,036 to 2,047 ms: four rounds of 500 ms on two threads. The maximum of 4 did nothing.

A larger maximum does not help. A scratch test gave 50 tasks to a pool with core 10, maximum 100 and a `LinkedBlockingQueue` with no capacity. The pool had 10 threads, and 40 tasks waited.

Why is that a problem? The queue hides an overload. An example with round numbers: 400 tasks arrive in each second, and the pool ends 300 of them. The queue grows by 100 tasks in each second. After 10 minutes, 60,000 tasks wait, and a new task waits 200 seconds for a thread.

No error tells you. The documentation of `ThreadPoolExecutor` names the risk: a queue with no limit can grow with no limit.

Next action: run the box below, and write the largest number of threads that you see.""",
 FIXED=pair("return new ThreadPoolExecutor(nThreads, nThreads, 0L, TimeUnit.MILLISECONDS, new LinkedBlockingQueue<Runnable>());",
            "ThreadPoolExecutor(nThreads, nThreads, 0L, TimeUnit.MILLISECONDS, LinkedBlockingQueue<Runnable>())"))

G2 = [("1. Core thread", (1, 2), "mint"), ("2. Queue", (3, 4, 5, 6, 7), "lilac"), ("3. New thread", (), "mint"), ("4. Rejected", (), "stone")]
aria2 = ("Seven tasks in four groups, for a queue with no limit. Rule 1: tasks 1 and 2 start the two core threads. Rule 2: tasks 3, 4, 5, 6 "
         "and 7 go into the queue. Rule 3 gets no task, so the pool starts no new thread. Rule 4 gets no task.")
FIG2 = figure("With a queue that has no limit, the pool started no thread above its core size of 2",
              "The rule that took each of seven tasks, for a pool with core 2, maximum 4 and a `LinkedBlockingQueue` with no capacity.",
              seven(True, aria2, G2, 2), seven(False, aria2, G2, 2),
              "The result of `PoolPuzzleDemo` with the argument `unbounded` on the test Mac, the same in three runs. The seven tasks took 2,036 to 2,047 ms.")

# ------------------------------------------------------------------ part 4
S3 = body("""A `SynchronousQueue` has no room for a task. With this queue, each task needs a thread at once, and the pool rejects the task if it has none.

A `SynchronousQueue` takes a task only if an idle thread waits for one. The name of this is a direct handoff. In a burst no thread is idle, so rule 2 fails for each task, and the pool goes on to rule 3.

Run the seven tasks with the argument `handoff`. On the test Mac, each of three runs printed:

```text
task 3 accepted: threads=3 queued=0
task 4 accepted: threads=4 queued=0
task 5 REJECTED: threads=4 queued=0
task 6 REJECTED: threads=4 queued=0
task 7 REJECTED: threads=4 queued=0
```

Four tasks got four threads, no task waited, and the pool rejected three tasks. The four tasks ended at 512 to 536 ms.

`Executors.newCachedThreadPool()` uses this queue. This is its line in the source of JDK 25:

@CACHED@

The maximum is `Integer.MAX_VALUE`, so this pool never rejects a task. In a burst, it starts one thread for each task, with no upper limit. That is the problem of a new thread for each task: in the lesson on why pools exist, the test Mac stopped at 8,162 threads.

The figure compares the three queues for the same seven tasks. Only one form tells you about an overload: a queue with a limit, and a maximum that you chose. Then rule 4 can run, and you decide what it does.

Next action: run the box below, and count the tasks that the pool rejects.""",
 CACHED=pair("return new ThreadPoolExecutor(0, Integer.MAX_VALUE, 60L, TimeUnit.SECONDS, new SynchronousQueue<Runnable>());",
             "ThreadPoolExecutor(0, Integer.MAX_VALUE, 60L, TimeUnit.SECONDS, SynchronousQueue<Runnable>())"))

def places(wide):
    """Where each of the seven tasks went, for three queues. One square is one task, and an empty square is a thread that did not start."""
    label = ("Three rows, with the seven tasks as squares. A queue with 2 places: tasks 1, 2, 5 and 6 got threads, 3 and 4 wait in the queue, and 7 is rejected. "
             "A queue with no limit: tasks 1 and 2 got threads, and 3 to 7 wait in the queue. A queue with no room: tasks 1 to 4 got threads, no task waits, "
             "and 5, 6 and 7 are rejected.")
    rows = [("ArrayBlockingQueue(2)", (1, 2, 5, 6), (3, 4), (7,)), ("LinkedBlockingQueue()", (1, 2), (3, 4, 5, 6, 7), ()), ("SynchronousQueue()", (1, 2, 3, 4), (), (5, 6, 7))]
    if wide:
        s, xs, w, p, top, rh, dy = Svg(700, 184, label), (206, 378, 586), 30, 35, 30, 50, 0
    else:
        s, xs, w, p, top, rh, dy = Svg(340, 238, label), (12, 124, 258), 20, 22, 26, 70, 24
    for x, t in zip(xs, ("4 threads", "queue", "rejected")):
        s.text(x, 16, t, "cap mute" if wide else "cap sm mute", "start")
    for i, (name, on, wait, out) in enumerate(rows):
        y = top + i * rh
        s.text(10, y + (22 if wide else 16), name, "lbl", "start")
        y += dy
        if wait:
            s.rect(xs[1] - 5, y - 2, len(wait) * p + 5, 38, "card")
        else:
            s.rect(xs[1] - 5, y - 2, 8, 38, "bar acc", rx=2)
            s.text(xs[1] + 12, y + 22, "no room", "cap", "start")
        for x, tasks, hue in zip(xs, (on, wait, out), ("mint", "lilac", "peach")):
            for j, t in enumerate(tasks):
                s.rect(x + j * p, y + 3, w, 28, "card " + hue, rx=4)
                s.text(x + j * p + w / 2, y + 21.5, str(t), "lbl")
        for j in range(len(on), 4):
            s.rect(xs[0] + j * p, y + 3, w, 28, "ghost", rx=4)
    return s.svg()

FIG3 = figure("A queue with no room held no task: the pool started 4 threads and rejected 3 tasks",
              "Each square is one of the seven tasks, with its number. A dashed square is a thread that the pool did not start. Core 2, maximum 4.",
              places(True), places(False),
              "Three runs of `PoolPuzzleDemo` for each queue on the test Mac, with the arguments `bounded`, `unbounded` and `handoff`.")

# ------------------------------------------------------------------ part 5
S4 = """Choose the rejection handler for a reason: it decides who pays when the pool is full. The pool calls its `RejectedExecutionHandler` when rule 4 runs, and for each task that comes after `shutdown()`. The JDK has four handlers:

- `AbortPolicy`, the default: `execute` throws `RejectedExecutionException`.
- `CallerRunsPolicy`: the thread that called `execute` runs the task.
- `DiscardPolicy`: the pool drops the task, with no error.
- `DiscardOldestPolicy`: the pool drops the oldest task of the queue, and it tries the new task again.

`PoolPuzzleDemo` takes the policy as its second argument. On the test Mac, three runs of each policy gave these results:

- `abort`: `task 7 REJECTED`.
- `caller`: `task 7 done on main` at 528 to 530 ms. The line `task 7 accepted` came after it.
- `discard`: `task 7 accepted`, and no `done` line for task 7.
- `oldest`: task 7 ran. Task 3, the oldest task of the queue, never ran.

With `CallerRunsPolicy`, `main` ran task 7 for 500 ms, and it sent no new task in that time. The pool slows its caller down to its own speed. The name of this is back-pressure. It fits a job that reads a file and hands out the work. It does not fit a thread that must stay free, such as a thread that accepts the requests of all users.

The two discard policies lose work with no sign, and `submit` makes that worse. In a scratch test with `DiscardPolicy`, `submit(task).get(2, TimeUnit.SECONDS)` threw `TimeoutException`, and `isDone()` was `false`. The pool never runs the task, so a `get()` with no timeout waits without end.

One more trap: after `shutdown()`, `CallerRunsPolicy` drops the task and throws nothing. A scratch test on the test Mac showed it.

In a service, write your own handler: count each rejection, and then throw. The lab has such a handler.

Next action: run the box below, and find the thread that runs task 7."""

def seventh(caller):
    """Task 7 comes to a full pool. caller: the pool gives it back to main. If not, the pool drops it."""
    def draw(s, x, y):
        s.card(x + 60, y, 200, 46, "main", "acc" if caller else "sky", sub="runs task 7, 500 ms" if caller else "sees no error")
        s.rect(x + 20, y + 100, 280, 66, "card")
        s.text(x + 160, y + 119, "a full pool: 4 threads, 2 in the queue", "cap")
        for i, t in enumerate((1, 2, 5, 6, 3, 4)):
            s.card(x + 33 + i * 40 + (16 if i > 3 else 0), y + 128, 34, 30, str(t), "lilac" if i > 3 else "mint")
        a = x + (110 if caller else 160)
        s.line(a, y + 50, a, y + 96, "ln", True)
        s.text(a - 8 if caller else a + 10, y + 77, "task 7", "cap", "end" if caller else "start")
        if caller:
            s.line(x + 210, y + 96, x + 210, y + 50, "ln", True)
            s.text(x + 218, y + 77, "back", "cap", "start")
        else:
            s.line(x + 160, y + 170, x + 160, y + 194, "ln", True)
            s.rect(x + 110, y + 198, 100, 30, "ghost", rx=4)
        s.text(x + 160, y + 218, "main sends no new task" if caller else "dropped", "cap")
    return draw

aria4 = ("Two panels. Task 7 goes from main to a full pool. With CallerRunsPolicy, the pool gives it back, and main runs it for 500 milliseconds. With "
         "DiscardPolicy, the pool drops it, and main sees no error.")
FIG4 = figure("With CallerRunsPolicy, task 7 goes back to main; with DiscardPolicy, it is lost with no sign",
              "The path of task 7, the task that came to a full pool. Each square is one of the tasks 1 to 6.",
              compare(aria4, 234, ("CallerRunsPolicy", seventh(True)), ("DiscardPolicy", seventh(False))),
              compare(aria4, 234, ("CallerRunsPolicy", seventh(True)), ("DiscardPolicy", seventh(False)), wide=False),
              "Three runs of `PoolPuzzleDemo` for each policy on the test Mac. `AbortPolicy` threw an exception, and `DiscardOldestPolicy` dropped task 3 in place of task 7.")

# ------------------------------------------------------------------ part 6
S5 = """A thread above the core size ends when it is idle for longer than the keep-alive time. The core threads stay.

`KeepAliveDemo` has a pool with core 2, maximum 4, a queue of 2 and a keep-alive time of 300 ms. It gets six tasks of 200 ms. Then it prints the state of the pool each 150 ms. On the test Mac, one run printed these lines first:

```text
before any task: threads=0
   0 ms: threads=4 active=4 queued=2
 168 ms: threads=4 active=4 queued=2
 329 ms: threads=4 active=2 queued=0
 479 ms: threads=4 active=0 queued=0
 639 ms: threads=2 active=0 queued=0
```

The pool starts with no thread. It makes each thread, also a core thread, only when a task arrives. The burst takes the pool to 4 threads. All tasks ended before 479 ms. At 639 ms, the pool was back at 2 threads, and it stayed at 2 until the last line at 1,270 ms. Three runs gave the same thread counts.

Two methods change this:

- `allowCoreThreadTimeOut(true)` applies the keep-alive time to the core threads also. With the argument `core`, the demo printed `threads=0` at 794 to 800 ms.
- `prestartAllCoreThreads()` starts the core threads before the first task. `AuthPoolConfig.kt` calls it, and it printed `threads before any task: 4`.

Four getters show the state of a pool: `getPoolSize()`, `getActiveCount()`, `getLargestPoolSize()` and `getQueue().size()`.

Which sizes do you choose? For a pool that answers requests, set the core size equal to the maximum. Then use a queue with a limit and a rejection handler. Such a pool has one size, and you can predict it. Keep the core size below the maximum only for bursts that are short and rare.

Next action: run the box below, and write the number of threads in the last line."""

rows5 = [("Before the tasks", 0, "0 threads", "sky"), ("At 0 ms", 4, "4 threads", "sky"), ("At 329 ms", 4, "4 threads", "sky"),
         ("At 479 ms", 4, "4 threads", "sky"), ("At 639 ms", 2, "2 threads", "sky"), ("At 1,270 ms", 2, "2 threads", "sky")]
aria5 = ("Bars: the number of threads in the pool. Before the tasks: 0. At 0 milliseconds: 4. At 329 milliseconds: 4. At 479 milliseconds: 4. "
         "At 639 milliseconds: 2. At 1,270 milliseconds: 2.")
FIG5 = figure("The pool grew to 4 threads, and at 639 ms it was back at its core size of 2",
              "The number of threads in the pool at six times of one run of `KeepAliveDemo`.",
              bars(rows5, 4, aria5, accent=4), bars(rows5, 4, aria5, accent=4, wide=False),
              "Measured on the test Mac: core 2, maximum 4, keep-alive time 300 ms, six tasks of 200 ms. Three runs gave the same thread counts.")

# ------------------------------------------------------------------ the record
L = {
 "id": "exec-02",
 "format": 2,
 "title": "Inside ThreadPoolExecutor: core, max, queue, rejection",
 "minutes": 65,
 "goal": "By the end, you can predict where each task of a burst goes: a core thread, the queue, a new thread or the rejection handler. You can configure a `ThreadPoolExecutor` that rejects work when it is full.",
 "before": [
  {"id": "exec-01", "idea": "A thread pool is a small set of threads that take tasks from one queue, and `Executors.newFixedThreadPool(n)` makes one."},
  {"id": "conc-09", "idea": "An `ArrayBlockingQueue` has a fixed capacity, and a `LinkedBlockingQueue` with no argument has no limit."}
 ],
 "warmup": {
  "q": "`new ThreadPoolExecutor(2, 10, 60, SECONDS, new LinkedBlockingQueue<>())` gets a burst of 50 tasks, and each task waits. What is the largest number of threads that the pool runs?",
  "options": ["10, the maximum pool size", "50, one for each task", "2, the core pool size", "12, the core size plus the maximum"],
  "answer": 2,
  "why": "In a scratch test on the test Mac, this pool had 2 threads, and 48 tasks waited in the queue. The pool starts a thread above the core size only when the queue is full. A `LinkedBlockingQueue` with no capacity is never full, so the maximum of 10 does nothing."
 },
 "sections": [
  {"h": "Seven tasks go through four rules", "body": S0, "figure": FIG0,
   "refs": [{"title": "ThreadPoolExecutor (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/concurrent/ThreadPoolExecutor.html", "kind": "docs"}],
   "try": {"title": "Predict a burst, then run it", "minutes": 4,
    "steps": ["Write where each of tasks 1 to 7 goes: a core thread, the queue, a new thread or the handler.",
              "Run the command of the box from the `labs` folder.",
              "Compare the seven `accepted` and `REJECTED` lines with your list."],
    "code": jv("PoolPuzzleDemo"),
    "expect": "Tasks 1 and 2 start the core threads (`threads=1`, `threads=2`). Tasks 3 and 4 go into the queue (`queued=1`, `queued=2`). Tasks 5 and 6 get new threads (`threads=3`, `threads=4`). The pool rejects task 7. On the test Mac, three runs printed the same seven lines."}},
  {"h": "A new thread runs its own task first", "body": S1, "figure": FIG1,
   "try": {"title": "Give the queue one more place", "minutes": 4,
    "steps": ["In `PoolPuzzleDemo`, change `new ArrayBlockingQueue<>(2)` to `new ArrayBlockingQueue<>(3)`.",
              "Write which tasks get a new thread now, and which task ends last.",
              "Run the demo, and read the times of the `done` lines. Then undo the change."],
    "expect": "The pool rejects no task. Tasks 3, 4 and 5 go into the queue, and tasks 6 and 7 get new threads. On the test Mac, tasks 1, 2, 6 and 7 ended at 501 to 515 ms. Tasks 3, 4 and 5 ended at 1,006 to 1,025 ms. Task 4 ended last in each of three runs, and all seven tasks took 1,022 to 1,026 ms."}},
  {"h": "A queue with no limit makes the maximum dead code", "body": S2, "figure": FIG2,
   "try": {"title": "Change the queue", "minutes": 3,
    "steps": ["Write the number of threads and the total time that you expect for a queue with no limit.",
              "Add `-Pargs=unbounded` to the command of the `PoolPuzzleDemo` box, and run it.",
              "Compare the last line with your numbers."],
    "code": {"lang": "bash", "title": "PoolPuzzleDemo with a queue that has no limit", "src": demo("PoolPuzzleDemo") + " -Pargs=unbounded\n"},
    "expect": "The pool stays at 2 threads and accepts all seven tasks, and five of them wait in the queue. On the test Mac, the last line was `all done in 2038 ms, completed tasks: 7`, and three runs took 2,037 to 2,049 ms. The tasks ended in the order of their arrival, two in each 500 ms."}},
  {"h": "A queue with no room: a thread for each task, or a rejection", "body": S3, "figure": FIG3,
   "try": {"title": "Hand each task to a thread", "minutes": 3,
    "steps": ["Write the number of tasks that you expect the pool to reject with a `SynchronousQueue`.",
              "Add `-Pargs=handoff` to the command of the `PoolPuzzleDemo` box, and run it.",
              "Count the `REJECTED` lines and the `done` lines."],
    "code": {"lang": "bash", "title": "PoolPuzzleDemo with a SynchronousQueue", "src": demo("PoolPuzzleDemo") + " -Pargs=handoff\n"},
    "expect": "No task waits: each line shows `queued=0`. Tasks 1 to 4 get one thread each, and the pool rejects tasks 5, 6 and 7. On the test Mac, the last line was `all done in 537 ms, completed tasks: 4`, and three runs took 529 to 537 ms."}},
  {"h": "A full pool: four policies, and who pays", "body": S4, "figure": FIG4,
   "try": {"title": "Try the other three policies", "minutes": 4,
    "steps": ["Run the command of the box, and find the line `task 7 done`.",
              "Change `caller` to `discard`, and run it. Count the `done` lines.",
              "Change `discard` to `oldest`, and run it. Write the number of the task that has no `done` line."],
    "code": {"lang": "bash", "title": "PoolPuzzleDemo with CallerRunsPolicy", "src": demo("PoolPuzzleDemo") + " -Pargs='bounded caller'\n"},
    "expect": "With `caller`, task 7 runs on `main`, and the line `task 7 accepted` comes only after `task 7 done on main`. The last line says `completed tasks: 6`, because the pool did not run task 7. With `discard`, the demo prints `task 7 accepted` and six `done` lines: task 7 never runs. With `oldest`, task 3 has no `done` line, and task 7 runs in its place. On the test Mac, the two discard policies printed no error."}},
  {"h": "After the burst: idle threads above the core size end", "body": S5, "figure": FIG5,
   "try": {"title": "See the pool get smaller", "minutes": 3,
    "steps": ["Write the number of threads that you expect in the last line.",
              "Run the command of the box from the `labs` folder.",
              "Add `-Pargs=core` to the command, and run it again."],
    "code": jv("KeepAliveDemo"),
    "expect": "The pool starts with 0 threads, has 4 in the burst, and is back at 2 some hundred milliseconds after the work ends. On the test Mac, the first line with `threads=2` came at 639 to 649 ms. The line `largest pool size seen: 4` ends the output. With `core`, the pool goes from 4 to 2 and then to 0: the core threads end also. On the test Mac, the first line with `threads=0` came at 794 to 800 ms."}}
 ],
 "analogy": "A kitchen has two cooks with a permanent job, and a rail with room for two orders. The manager phones for a temporary cook only when the rail is full. An order on the rail costs nothing, and a cook costs wages. When all cooks work and the rail is full, a rule at the door decides what occurs to the next customer. The picture breaks at the order of the work. A real kitchen cooks the oldest order first, and a pool gives the new thread the new task.",
 "in_your_world": "Each server framework has a pool with these settings, frequently with other names. Look for a number of worker threads, a queue length, and a rule for a full pool. In a web service, a rejected task usually becomes a fast reply with HTTP status 503, which means \"busy, try again later\". That reply is better than a request that waits minutes in a queue and then gets a timeout. Count the rejections, and show the count on a dashboard.",
 "mistake": "The usual mistake is a large maximum with a queue that has no limit: `new ThreadPoolExecutor(10, 100, 60, SECONDS, new LinkedBlockingQueue<>())`. The code compiles, and the pool stays at 10 threads. In a scratch test on the test Mac, 50 tasks gave 10 threads and 40 tasks in the queue. The mistake shows as a slow service with a queue that grows. Search your code for `new LinkedBlockingQueue<>()` in the constructor of a pool. Give the queue a capacity, and choose the rejection handler.",
 "compare": {
  "title": "The same pool in Java and Kotlin",
  "java": {"title": "AuthPool.java (solution)", "src": read(f"{lab}/solution/{P}/AuthPool.java")},
  "kotlin": {"title": "AuthPoolConfig.kt", "src": read(f"{lab}/demo/{K}/AuthPoolConfig.kt")},
  "note": "The two files make the pool of the lab: 4 core threads, a maximum of 8 and a queue of 16. The keep-alive time is 30 seconds, and the core threads start early. On the test Mac, `AuthPoolConfigKt` printed `threads before any task: 4`. The Kotlin version has a handler of its own: a lambda that counts each rejection and then throws. Kotlin has no named arguments for a Java constructor, so the comments name the numbers in the two languages. Kotlin changes a lambda into a Java interface with one method, so the `RejectedExecutionHandler` is a trailing lambda."
 },
 "worked": {
  "title": "Follow a burst through the card pool of a checkout",
  "steps": [
   {"say": "This is `AuthPool`, the pool of the lab. The checkout of a shop uses it to ask a bank about a card payment. Each task waits about 200 ms for the answer. The pool starts its 4 core threads early. Then 30 customers pay at the same time. Write how many threads run, how many tasks wait and how many tasks the pool rejects.",
    "code": "ThreadPoolExecutor pool = new ThreadPoolExecutor(\n        4, 8, 30, TimeUnit.SECONDS,\n        new ArrayBlockingQueue<>(16),\n        new ThreadPoolExecutor.AbortPolicy());\npool.prestartAllCoreThreads();", "lang": "java",
    "alt_lang": "kotlin", "alt_code": "val pool = ThreadPoolExecutor(\n    4, 8, 30, TimeUnit.SECONDS,\n    ArrayBlockingQueue(16),\n    ThreadPoolExecutor.AbortPolicy())\npool.prestartAllCoreThreads()"},
   {"say": "Use the rules in their order. The 4 core threads take 4 tasks. The queue holds 16 tasks (rule 2). With a full queue, 4 tasks start new threads, up to the maximum of 8 (rule 3). The pool rejects the last 6 tasks (rule 4). A scratch test on the test Mac gave the same numbers in three runs.",
    "code": "threads = 8, queued = 16, rejected = 6", "lang": "text"},
   {"say": "Six calls of `execute` throw `RejectedExecutionException`, and six customers must pay again. Decide for a reason. In this shop, a short wait at the checkout is better than a failed payment. So the thread that sends the payments runs a task when the pool is full.",
    "code": "ThreadPoolExecutor pool = new ThreadPoolExecutor(\n        4, 8, 30, TimeUnit.SECONDS,\n        new ArrayBlockingQueue<>(16),\n        new ThreadPoolExecutor.CallerRunsPolicy());   // the caller runs a task when the pool is full", "lang": "java",
    "alt_lang": "kotlin", "alt_code": "val pool = ThreadPoolExecutor(\n    4, 8, 30, TimeUnit.SECONDS,\n    ArrayBlockingQueue(16),\n    ThreadPoolExecutor.CallerRunsPolicy())   // the caller runs a task when the pool is full"},
   {"say": "How long does the caller wait? Not for six tasks. In a scratch test on the test Mac, only 1 or 2 of the 30 tasks ran on the caller. Its loop took 209 to 414 ms. While the caller runs one task, the 8 threads end their tasks and take 8 more from the queue, so the queue has room again. The pool rejected no payment, and all 30 tasks ended after 830 to 837 ms.",
    "code": "", "lang": ""}
  ]
 },
 "lab": {
  "title": "Predict a pool, configure a pool, handle its rejections",
  "minutes": 15,
  "files": [f"{lab}/main/{P}/PoolMath.java", f"{lab}/main/{P}/AuthPool.java", f"{lab}/main/{P}/CountingRejectionHandler.java"],
  "run": "./gradlew :executors:test --tests 'workbench.executors.l02.*'",
  "steps": [
   "Run the tests. On the test Mac, all 12 tests failed before the work.",
   "Write `PoolMath.predict`: go through the tasks, and apply the four rules to three counters.",
   "Write `AuthPool.create` from the list in its Javadoc. Start the core threads before the first task.",
   "Write `CountingRejectionHandler`. It counts each call, returns if the pool is shut down, and throws in each other case.",
   "Run the tests again, and write the number of tests that pass."
  ],
  "hints": [
   "`predict` needs no special case for a capacity of 0 or of `Integer.MAX_VALUE`. The comparison `queued < queueCapacity` is correct for the two.",
   "`ThreadPoolExecutor` has a constructor with a `RejectedExecutionHandler` as its sixth argument. `prestartAllCoreThreads()` is a method that you call on the new pool.",
   "Use a `LongAdder` or an `AtomicLong` for the count. The pool can reject the tasks of two threads at the same time."
  ],
  "done_when": "All 12 tests in `ThreadPoolExecutorRulesTest` pass."
 },
 "drill": {
  "title": "Run the four rules in your head",
  "minutes": 4,
  "prompt": "Close this page. Write the four rules of `ThreadPoolExecutor.execute` from memory, in their order. Then predict the threads, the tasks in the queue and the rejected tasks for `new ThreadPoolExecutor(3, 6, 60, SECONDS, new ArrayBlockingQueue<>(4))` with 15 tasks that all wait. Do the same with `new LinkedBlockingQueue<>()` as the queue.",
  "answer": {"lang": "text", "src": "1. fewer threads than core   -> start a new thread\n2. if not                    -> offer the task to the queue\n3. the queue is full         -> start a thread, up to max\n4. the pool is at max        -> RejectedExecutionHandler\n\nArrayBlockingQueue(4), 15 tasks:\n  tasks 1-3   core threads      threads = 3\n  tasks 4-7   in the queue      queued  = 4\n  tasks 8-10  new threads       threads = 6\n  tasks 11-15 rejected          rejected = 5\n\nLinkedBlockingQueue (no limit), 15 tasks:\n  threads = 3, queued = 12, rejected = 0   (max = 6 does nothing)\n\nA scratch test on the test Mac gave these numbers for the two pools."}
 },
 "recap": [
  "`execute` has four rules: a core thread, then the queue, then a new thread up to the maximum, then the rejection handler.",
  "A new thread runs the task that made the pool start it, so the pool does not keep the order of arrival.",
  "A queue with no limit is never full, so the pool stays at its core size and rejects nothing.",
  "A `SynchronousQueue` holds no task: each task gets a thread, or the pool rejects it.",
  "The rejection handler decides who pays. `AbortPolicy` and `CallerRunsPolicy` tell the caller, and the two discard policies lose work with no sign.",
  "An idle thread above the core size ends after the keep-alive time, and the core threads stay."
 ],
 "quiz": [
  {"q": "`new ThreadPoolExecutor(2, 4, 60, SECONDS, new ArrayBlockingQueue<>(10))` gets 8 tasks, and each task waits for a minute. Where are the tasks?",
   "options": ["4 run, and 4 are in the queue", "2 run, and 6 are in the queue", "4 run, 2 are in the queue, and 2 are rejected", "All 8 run, because 8 is not much"],
   "answer": 1,
   "why": "Tasks 1 and 2 start the core threads. The other 6 fit in a queue of 10, so the queue is never full and the pool starts no new thread. A scratch test on the test Mac gave 2 threads and 6 tasks in the queue."},
  {"q": "A job reads 2,000,000 sales from a file and sends one task for each 1,000 sales to a pool. The job must not go faster than the pool, and it must lose no task. You do not want a retry loop. Which policy fits?",
   "options": ["`AbortPolicy`", "`DiscardOldestPolicy`", "`CallerRunsPolicy`", "`DiscardPolicy`"],
   "answer": 2,
   "why": "With `CallerRunsPolicy`, the thread that reads the file runs the task when the pool is full, so it reads no more in that time. That is back-pressure, and no task is lost. `AbortPolicy` needs a retry loop, and the two discard policies lose tasks with no error."},
  {"q": "A pool uses `DiscardPolicy`. A thread calls `pool.submit(task).get()` while the pool is full. What occurs?",
   "options": ["`get()` throws `RejectedExecutionException`", "`get()` returns `null`", "`get()` throws `CancellationException`", "`get()` waits without end"],
   "answer": 3,
   "why": "`DiscardPolicy` drops the task and does not cancel it. The task never runs, so its `Future` never has a result. In a scratch test on the test Mac, `get(2, TimeUnit.SECONDS)` threw `TimeoutException`, and `isDone()` was `false`."},
  {"q": "A pool with core 4, maximum 16 and a queue with a limit grew to 16 threads in a burst one hour ago. No task came after that. With the default settings, how many threads does the pool have now?",
   "options": ["4: the idle threads above the core size ended", "16: a pool never removes a thread", "0: each idle thread ends after the keep-alive time", "1: a pool keeps one thread as its minimum"],
   "answer": 0,
   "why": "The keep-alive time applies to the threads above the core size, so the pool goes back to 4. It goes to 0 only after `allowCoreThreadTimeOut(true)`. In `KeepAliveDemo`, the pool went from 4 threads to its core size of 2."},
  {"q": "A thread calls `execute` on a `ThreadPoolExecutor` with the default handler. A second thread called `shutdown()` on that pool before. What does the first thread see?",
   "options": ["The task runs, because `shutdown()` lets the work end", "A `RejectedExecutionException` from `execute`", "Nothing: the pool drops the task with no error", "An `IllegalStateException` from `execute`"],
   "answer": 1,
   "why": "After `shutdown()`, each new task goes to the rejection handler, and the default `AbortPolicy` throws `RejectedExecutionException`. Only the tasks that were in the queue before `shutdown()` still run.",
   "from": "exec-01"}
 ],
 "flashcards": [
  {"front": "In which order does `ThreadPoolExecutor.execute` use a core thread, a new thread and the queue?", "back": "A core thread first. Then the queue. A thread above the core size only when the queue is full. Then the rejection handler."},
  {"front": "Why does `new ThreadPoolExecutor(10, 100, 60, SECONDS, new LinkedBlockingQueue<>())` never have more than 10 threads?", "back": "The queue has no limit, so it is never full. The pool starts a thread above the core size only when the queue is full."},
  {"front": "What does `Executors.newCachedThreadPool()` do in a burst?", "back": "It starts one thread for each task. Its queue is a `SynchronousQueue`, which holds no task, and its maximum is `Integer.MAX_VALUE`."},
  {"front": "Name the four rejection policies of the JDK.", "back": "`AbortPolicy` (throws, the default), `CallerRunsPolicy` (the caller runs the task), `DiscardPolicy` (drops the task), `DiscardOldestPolicy` (drops the oldest task of the queue)."},
  {"front": "What does `CallerRunsPolicy` do to the thread that sends the tasks?", "back": "That thread runs the task, so it sends no new task in that time. This is back-pressure: the caller slows down to the speed of the pool."},
  {"front": "Which threads end after the keep-alive time?", "back": "The idle threads above the core size. After `allowCoreThreadTimeOut(true)`, the idle core threads end also."}
 ],
 "terms": [
  {"term": "Core pool size", "plain": "The number of threads that a pool keeps, also when they are idle."},
  {"term": "Maximum pool size", "plain": "The largest number of threads that a pool can have."},
  {"term": "Work queue", "plain": "The queue that holds the tasks that wait for a thread."},
  {"term": "Keep-alive time", "plain": "The time that an idle thread above the core size stays before it ends."},
  {"term": "Rejection handler", "plain": "The object that gets a task when the pool cannot take it."},
  {"term": "Direct handoff", "plain": "A queue with no room gives each task directly to a thread that waits."},
  {"term": "Back-pressure", "plain": "A full receiver slows its sender down, so the work does not pile up."}
 ],
 "explain_back": {
  "prompt": "A teammate changed a pool from `newFixedThreadPool(10)` to core 10 and maximum 100, with the same queue. The service is still slow in a burst, and the pool still has 10 threads. Explain why, and what you change.",
  "answer": "The queue of that pool is a `LinkedBlockingQueue` with no limit. `ThreadPoolExecutor` starts a thread above the core size only when the queue is full, and this queue is never full. So each new task waits in the queue, and the maximum of 100 does nothing. Give the queue a capacity, and choose a rejection handler for the case that the pool is full."
 },
 "deeper": {
  "minutes": 8,
  "body": "Why does `ThreadPoolExecutor` use the queue first? The [documentation of the class](https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/concurrent/ThreadPoolExecutor.html) lists three ways to queue, with the cost of each one. A direct handoff \"avoids lockups\" when a task depends on a second task of the same pool, and it needs a maximum with no limit. A queue with no limit fits tasks that do not depend on each other, and it \"admits the possibility of unbounded work queue growth\". A queue with a limit \"helps prevent resource exhaustion\", and it is harder to tune. A large queue with a small pool can give \"artificially low throughput\".\n\nOne case looks wrong at first. With a core size of 0 and a queue with no limit, rule 1 starts no thread and rule 3 never runs. The pool has a special case for this: after it puts a task in the queue, it starts one thread if it has none. A scratch test on the test Mac gave 5 tasks to such a pool: it had 1 thread, and 4 tasks waited.\n\nTwo more details help when you read the code of a pool. `setCorePoolSize` and `setMaximumPoolSize` change the sizes of a pool that runs. And `ScheduledThreadPoolExecutor` extends `ThreadPoolExecutor` with a queue that has no limit. Its documentation says that a change of the maximum has \"no useful effect\"."
 },
 "sources": [
  {"title": "ThreadPoolExecutor (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/concurrent/ThreadPoolExecutor.html"},
  {"title": "Executors (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/concurrent/Executors.html"},
  {"title": "Executors.java (OpenJDK source)", "url": "https://github.com/openjdk/jdk/blob/master/src/java.base/share/classes/java/util/concurrent/Executors.java"},
  {"title": "ScheduledThreadPoolExecutor (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/concurrent/ScheduledThreadPoolExecutor.html"},
  {"title": "Java Concurrency in Practice, Goetz et al., chapter 8", "url": "https://jcip.net/"}
 ]
}
# the stage: the lesson in six steps, at the top of the page (brief/gen/exec02_stage.py)
from exec02_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/exec-02.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
