"""Lesson exec-09, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/exec-09.py

Each number in this lesson comes from a run of a demo in labs/executors on the test Mac (Apple M2 Max,
12 cores, macOS 27.0.1, OpenJDK 25.0.5). The runs are listed in brief/retrofit/exec-09.md.
"""
import json, pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import fig2
from fig2 import Svg, bars, compare, figure, sequence, tw

lab = "labs/executors/src"
P = "java/workbench/executors/l09"
K = "kotlin/workbench/executors/l09"
read = lambda p: (ROOT / p).read_text()
demo = lambda name: f"./gradlew :executors:demo -Pmain=workbench.executors.l09.{name}"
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
    assert not re.search(r"@[A-Z]+@", text), "a pair has no place"
    return text
def cut(path, first, stop):
    """The lines of a lab file from the line that starts with `first` to the line before `stop`."""
    lines = read(path).split("\n")
    a = next(i for i, l in enumerate(lines) if l.startswith(first))
    b = next(i for i, l in enumerate(lines) if i > a and l.startswith(stop))
    return "\n".join(lines[a:b]).rstrip() + "\n"

# ------------------------------------------------------------------ part 1
S0 = body("""Give each pool a thread factory that names its threads. Then a thread dump and a log line say which pool a thread is from.

A thread dump is a list of each thread of a JVM that runs, with its name, its state and its stack. The command `jcmd <pid> Thread.print` prints one, and `<pid>` is the process number of the JVM.

`NamesDemo` makes three pools of 2 threads with `Executors.newFixedThreadPool(2)`: one for the grill, one for the fryer and one for the bills. One task hangs. The demo prints the name, the state and the place of each pool thread, as a thread dump shows them. On the test Mac (Apple M2 Max, 12 cores, JDK 25), three runs printed the same lines:

```text
pool-1-thread-1  WAITING  idle, waits for a task
pool-1-thread-2  WAITING  idle, waits for a task
pool-2-thread-1  WAITING  idle, waits for a task
pool-2-thread-2  WAITING  idle, waits for a task
pool-3-thread-1  WAITING  in NamesDemo.waitForPrinter
pool-3-thread-2  WAITING  idle, waits for a task
```

A thread of `pool-3` is stuck. Which pool is `pool-3`? The name gives only the order in which the program made its pools. In a service with many pools from different libraries, nobody knows that order.

A thread factory is the object that a pool asks for each new thread. From JDK 21, one line makes a factory that names its threads:

@NAMED@

With `-Pargs=named`, each pool of the demo has such a factory:

```text
billing-0        WAITING  in NamesDemo.waitForPrinter
billing-1        WAITING  idle, waits for a task
fryer-0          WAITING  idle, waits for a task
fryer-1          WAITING  idle, waits for a task
grill-0          WAITING  idle, waits for a task
grill-1          WAITING  idle, waits for a task
```

The first line now gives the answer: a thread of the billing pool waits for the printer. A log line that prints its thread has the same name, and `jcmd` prints it too. In a dump of `DeadlockDemo` from `jcmd` on the test Mac, the two pool threads had the names `bills-0` and `bills-1`.

Next action: run the box below with no argument and with `named`, and find the stuck thread in each output.""",
 NAMED=pair('''ThreadFactory named = Thread.ofPlatform().name("grill-", 0).factory();   // grill-0, grill-1, ...
ExecutorService grill = Executors.newFixedThreadPool(2, named);''',
            '''val named = Thread.ofPlatform().name("grill-", 0).factory()            // grill-0, grill-1, ...
val grill = Executors.newFixedThreadPool(2, named)'''))

def stuck(named):
    """The name of the stuck thread at the top, and the three pools below it. named: the name leads to one pool."""
    def draw(s, x, y):
        s.card(x + 60, y, 200, 46, "billing-0" if named else "pool-3-thread-1", "acc" if named else "sky", sub="waits for the printer")
        for i, pool in enumerate(("grill", "fryer", "billing")):
            c = x + 52 + i * 108
            s.card(c - 48, y + 122, 96, 40, pool, "mint" if named and i == 2 else "stone")
            if not named:
                s.line(x + 160 + (i - 1) * 40, y + 50, c, y + 118, "ln-b")
        if named:
            s.line(x + 200, y + 50, x + 268, y + 118, "ln", True)
        s.text(x + 160, y + 182, "one pool" if named else "which of the three pools?", "cap")
    return draw

aria0 = ("Two panels with the name of the stuck thread and three pools. The default name pool-3-thread-1 can be from the grill pool, the fryer pool or the "
         "billing pool. The name billing-0 leads to the billing pool.")
FIG0 = figure("The name `pool-3-thread-1` does not say which pool is stuck, and the name `billing-0` does",
              "The same stuck thread in a thread dump, with its two names, and the three pools of `NamesDemo`.",
              compare(aria0, 190, ("Default name", stuck(False)), ("Name from a factory", stuck(True))),
              compare(aria0, 190, ("Default name", stuck(False)), ("Name from a factory", stuck(True)), wide=False),
              "From the two modes of `NamesDemo` on the test Mac. Each of three runs printed the same names.")

# ------------------------------------------------------------------ part 2
S1 = """Report each failed task from one place: a wrapper in `execute`. A task from `submit` keeps its exception in its `Future`, and a task from `execute` ends its thread.

`FailureDemo` has a pool of one thread. Its factory names the thread `grill-0` and gives it an `UncaughtExceptionHandler`. The JVM calls this handler when an exception leaves the `run` method of a thread. The demo sends one task that throws through `execute`, and one through `submit`. On the test Mac, three runs printed the same lines:

```text
1. execute() a task that throws
   handler: grill-0 died of java.lang.IllegalStateException: the grill went out
   the next task runs on grill-1
2. submit() a task that throws
   (no line from the handler) the next task runs on grill-1
   the Future has it: state() is FAILED, exceptionNow() is java.lang.IllegalStateException: a negative price
   get() throws ExecutionException, with the cause java.lang.IllegalStateException: a negative price
```

With `execute`, the exception left the task. The thread `grill-0` ended, the handler ran, and the pool made `grill-1`. With `submit`, the task is in a `FutureTask`, which catches the exception and keeps it. The handler printed nothing. If no code calls `get()` on that `Future`, nobody sees the negative price.

So a handler on the factory sees only the tasks from `execute`, and it does not know the request. To see each failure, wrap each task in one place. The third part of the demo counts the calls of `execute` in a pool:

```text
3. calls of execute() in a pool that counts them
   after submit() of one task:      1
   after invokeAll() of two tasks:  3
   after supplyAsync(task, pool):   4
```

Each of the three methods gave its tasks to `execute`. So a subclass of `ThreadPoolExecutor` that overrides `execute` sees each task. Its wrapper runs the task in a `try`:

- A task from `execute` throws, and the `catch` reports the exception. The wrapper does not throw it again, so the worker stays.
- A task from `submit` does not throw. After `run()`, the wrapper tests `state()` for `FAILED`, and reports `exceptionNow()`. The JDK has these two methods from version 19.

The lab builds this pool, `ProductionPool`.

Next action: run the box below, and find the failure that printed no line from the handler."""

def escape(submit):
    """A task that throws, inside its thread. submit: a FutureTask is around the task, and the exception stops there."""
    def draw(s, x, y):
        s.rect(x + 20, y, 280, 140, "card")
        s.text(x + 160, y + 20, "thread grill-0, stays" if submit else "thread grill-0, ends", "lbl")
        if submit:
            s.rect(x + 50, y + 32, 220, 96, "card")
            s.rect(x + 50, y + 116, 220, 12, "bar acc", rx=3)
            s.text(x + 172, y + 102, "Future", "cap", "start")
        s.card(x + 80, y + 40, 160, 34, "the task throws", "peach")
        s.line(x + 160, y + 78, x + 160, y + (112 if submit else 176), "ln", True)
        s.card(x + 54, y + 180, 212, 36, "handler: no line" if submit else "handler: prints a line", "ghost" if submit else "mint", cls="cap" if submit else "lbl")
    return draw

aria1 = ("Two panels with a task that throws, inside the thread grill-0. With execute, the exception leaves the thread and goes to the handler, which prints a "
         "line, and the thread ends. With submit, a Future is around the task and keeps the exception. The handler prints no line, and the thread stays.")
FIG1 = figure("A task from `submit` kept its exception in the `Future`, and the handler printed nothing",
              "The arrow is the path of the exception. In the two panels, the handler is the `UncaughtExceptionHandler` of the thread.",
              compare(aria1, 222, ("execute", escape(False)), ("submit", escape(True))),
              compare(aria1, 222, ("execute", escape(False)), ("submit", escape(True)), wide=False),
              "From the first two parts of `FailureDemo` on the test Mac, the same in three runs. After `execute`, the next task ran on a new thread, `grill-1`.")

# ------------------------------------------------------------------ part 3 (the video is here)
S2 = """Put four numbers of each pool on a dashboard. They are the queue size, the active threads, the rejected tasks and the time in the queue.

- The queue size is `getQueue().size()`: the tasks that wait for a thread. When it grows, tasks arrive faster than they end.
- The active count is `getActiveCount()`: the threads that run a task. Compare it with the maximum of the pool.
- The rejected tasks have no getter. Count them in the `RejectedExecutionHandler` of the pool.
- The time in the queue has no getter. Take the time at `execute`, on the thread of the caller, and compare when the task starts.

`MetricsDemo` sends 10 tasks of 300 ms at one time to a pool of 2 threads with a queue of 4. Then it prints the numbers of the pool each 200 ms. One run on the test Mac:

```text
  ms  threads  active  queued  done  rejected
   0        2       2       4     0         4
 262        2       2       4     0         4
 469        2       2       2     2         4
 675        2       2       0     4         4
 881        2       2       0     4         4
1094        2       0       0     6         4
longest time in the queue: 612 ms
```

The first row was the same in three runs: 2 tasks ran, 4 waited, and the pool rejected the other 4. Then 2 tasks ended each 300 ms. The callers of the 4 rejected tasks got their answer at once.

With `-Pargs=nolimit`, the queue has no limit, as in `Executors.newFixedThreadPool(2)`. These are the first row and the last line of one run:

```text
   0        2       2       8     0         0
longest time in the queue: 1223 ms
```

The pool rejected no task, and the last tasks waited 1,223 to 1,229 ms for a thread in three runs. With the queue of 4, the longest wait was 609 to 616 ms. On this board, only the queue size and the time in the queue show the problem. A caller feels that time, so put it on the dashboard.

The Javadoc of `ThreadPoolExecutor` says that `getActiveCount` and `getCompletedTaskCount` return approximate values, because the threads change the state while you read. That is good for a dashboard. Do not use these values for a decision in the code.

Next action: run the box below, and write the first row that you expect before you read it."""

def fig_board(wide):
    label = ("Ten tasks arrive at one time at a pool of 2 threads with a queue of 4. Two tasks run on the 2 threads, four tasks wait "
             "in the queue, and the pool rejects four tasks.")
    if wide:
        s = Svg(700, 170, label)
        s.card(20, 60, 190, 50, "10 tasks arrive", "peach", sub="at one time")
        ys = (6, 60, 114)
        cards = (("2 run", "mint", "on the 2 threads"), ("4 wait", "lilac", "in the queue of 4"), ("4 are rejected", "acc", "the pool is full"))
        for y, (t, hue, sub) in zip(ys, cards):
            s.card(460, y, 220, 50, t, hue, sub=sub)
        s.line(214, 74, 456, 34, "ln", head=True)
        s.line(214, 85, 456, 85, "ln", head=True)
        s.line(214, 96, 456, 136, "ln", head=True)
        return s.svg()
    s = Svg(340, 252, label)
    s.card(85, 6, 170, 46, "10 tasks arrive", "peach", sub="at one time")
    cards = (("2 run", "mint", "on the 2 threads"), ("4 wait", "lilac", "in the queue of 4"), ("4 are rejected", "acc", "the pool is full"))
    for i, (t, hue, sub) in enumerate(cards):
        s.card(85, 84 + i * 56, 170, 46, t, hue, sub=sub)
    s.line(170, 56, 170, 80, "ln", head=True)
    return s.svg()

FIG2 = figure("Of 10 tasks that came at one time, 2 ran, 4 waited in the queue, and the pool rejected 4",
              "The first row of the board of `MetricsDemo`. The pool has 2 threads and a queue of 4, and 10 tasks of 300 ms came at one time.",
              fig_board(True), fig_board(False),
              "The first row was the same in three runs on the test Mac. The longest time in the queue was 609 to 616 ms.")

# ------------------------------------------------------------------ part 4
S3 = body("""Copy the request id at the hand-off to the pool, and set it on the worker. After the task, put the old value of the worker back.

A request id is a short text, such as `req-42`, that a service prints on each log line of one request. Many programs keep it in a `ThreadLocal`, a variable with one value for each thread. The MDC of the log library SLF4J works this way. The trouble starts when the task goes to a thread of a pool.

`ContextDemo` has a pool of one thread. The thread `main` sets the id `req-42`, and submits three tasks. Write the three lines that you expect. On the test Mac, three runs printed:

```text
1. plain task sees:   null
2. wrapped task sees: req-42
3. next task sees:    req-7  (left over from an earlier task)
```

Line 1 is the id that did not come: the pool thread never had `req-42`. Line 3 is an old id. An earlier task set `req-7` on the worker and did not remove it. The next caller had no id, and its task saw `req-7`. Each log line of that task now names the wrong request.

Line 2 is the fix, in three steps:

@WRAP@

The first line runs on the thread of the caller, so it is outside the lambda. If you read the `ThreadLocal` in the lambda, you read the value of the worker, and that is the bug. The `finally` is as important: a pool uses its threads again, so the next task gets each value that a task leaves there.

Do not make each caller use the wrapper. Wrap one time, in the `execute` of the pool, as `ProductionPool` does in the lab.

Scoped values are a newer tool of the JDK for the context of a request, and JEP 506 describes them.

Next action: run the box below, and find the task that left `req-7` on the worker.""",
 WRAP=pair('''static Runnable withContext(Runnable task) {
    String captured = REQUEST_ID.get();             // 1. on the thread of the caller
    return () -> {
        String previous = REQUEST_ID.get();
        REQUEST_ID.set(captured);                   // 2. on the worker
        try {
            task.run();
        } finally {                                 // 3. the worker gets its old value back
            if (previous == null) REQUEST_ID.remove();
            else REQUEST_ID.set(previous);
        }
    };
}''',
           '''private fun withContext(task: () -> Unit): Runnable {
    val captured = requestId.get()                  // 1. on the thread of the caller
    return Runnable {
        val previous = requestId.get()
        requestId.set(captured)                     // 2. on the worker
        try {
            task()
        } finally {                                 // 3. the worker gets its old value back
            if (previous == null) requestId.remove() else requestId.set(previous)
        }
    }
}'''))

def fig_context(wide):
    label = ("Sequence between main, which has the id req-42, and the worker, which has an old value. main reads req-42. main gives the task with "
             "req-42 to the worker. The worker sets req-42, the task runs and sees req-42, and then the worker puts its old value back.")
    return sequence(label, (("main: has req-42", "sky"), (("worker: has an old value", "worker: old value"), "mint")), (
        ("note", 0, "1. reads req-42", "sky"),
        ("call*", 0, 1, ("2. the task, with a copy of req-42", "2. the task + req-42")),
        ("note", 1, "3. sets req-42", "mint"),
        ("note", 1, "4. the task sees req-42", "mint"),
        ("note", 1, "5. puts the old value back", "mint")), wide)

FIG3 = figure("The wrapper copies the id on the caller, sets it on the worker, and puts the old value back",
              "One wrapped task, from the top to the bottom. The copy is made before the task leaves `main`.",
              fig_context(True), fig_context(False),
              "From `ContextDemo` on the test Mac, the same in three runs. With no wrapper, one task saw `null`, and a later one saw `req-7` from an earlier task.")

# ------------------------------------------------------------------ part 5
S4 = body("""Do not let a task wait for another task of its own pool. When each thread of the pool waits in this way, the pool stops, and no error tells you.

When the restaurant closes, a job makes the bill of each table. A task gets the order lines of the table, and then makes the bill. A teammate made the fetch a task of its own, on the same pool:

@BUG@

`DeadlockDemo` runs this code. With `-Pargs="hang 20 400"`, it has 20 threads and 400 tables, and each thread gets a bill task before the first fetch starts. On the test Mac, three runs printed the same lines:

```text
after 300 ms: active=20, queued=400, completed=0
bills-0 is WAITING in java.util.concurrent.FutureTask.get
findDeadlockedThreads() finds no deadlock
after 2 s more: active=20, queued=400, completed=0
no bill for the last table: each thread waits for a fetch that cannot start
```

Follow the numbers. The 20 threads run 20 bill tasks. Each bill task submits its fetch, and the 20 fetches go to the end of the queue, behind 380 bill tasks. Then each bill task waits in `get()`. A fetch needs a free thread, and no thread gets free. The pool is not slow: a fetch in this demo only makes a list of two texts.

This is a pool-induced deadlock. The book "Java Concurrency in Practice" calls it thread starvation deadlock. No lock is in it, so the deadlock search of the JVM finds nothing. Each thread is `WAITING` in `FutureTask.get`, and the CPU has no work.

The demo has three fixes. With 20 threads and 400 tables, each one gave all 400 bills on the test Mac:

- `fixed` composes the steps with `supplyAsync(fetch, pool).thenApply(render)`, and only the caller waits: 19 to 20 ms.
- `inline` does the fetch in the bill task: 14 to 18 ms.
- `twopools` gives the fetches a pool of their own: 16 to 18 ms.

With two pools, a bill task can wait for a fetch task. A fetch task must never wait for the bill pool.

Next action: run the box below with no argument, and then with `fixed`.""",
 BUG=pair('''pool.submit(() -> {
    Future<List<String>> lines = pool.submit(() -> fetchLines(t));   // a task in a task, on the same pool
    return render(t, lines.get());                                   // waits for a task in the queue
});''',
          '''pool.submit(Callable {
    val lines = pool.submit(Callable { fetchLines(t) })           // a task in a task, on the same pool
    render(t, lines.get())                                        // waits for a task in the queue
})'''))

def fig_dead(wide):
    label = ("A pool of 2 threads that stopped. The thread bills-0 runs the bill of table 1 and waits in get for the fetch of table 1. "
             "The thread bills-1 runs the bill of table 2 and waits for the fetch of table 2. The two fetch tasks are in the queue, "
             "and they wait for a free thread.")
    if wide:
        s = Svg(700, 150, label)
        s.text(140, 16, "The 2 threads of the pool", "cap mute")
        s.text(560, 16, "The queue of the pool", "cap mute")
        for i in (0, 1):
            y = 28 + i * 64
            s.card(20, y, 240, 50, f"bills-{i}: the bill of t{i + 1}", "sky", sub="waits in get()")
            s.card(440, y, 240, 50, f"the fetch of t{i + 1}", "acc" if i == 0 else "lilac", sub="waits for a free thread")
            s.line(264, y + 25, 436, y + 25, "ln-r", head=True)
        return s.svg()
    s = Svg(340, 262, label)
    s.text(170, 16, "The 2 threads of the pool", "cap sm mute")
    s.card(3, 26, 163, 50, "bills-0", "sky", sub="bill t1, in get()")
    s.card(174, 26, 163, 50, "bills-1", "sky", sub="bill t2, in get()")
    s.line(84, 80, 84, 172, "ln-r", head=True)
    s.line(256, 80, 256, 172, "ln-r", head=True)
    s.text(170, 150, "The queue of the pool", "cap sm mute")
    s.card(3, 176, 163, 50, "the fetch of t1", "acc", sub="waits for a thread")
    s.card(174, 176, 163, 50, "the fetch of t2", "lilac", sub="waits for a thread")
    s.text(170, 250, "A dashed arrow: waits for", "cap sm mute")
    return s.svg()

FIG4 = figure("Each of the 2 threads waits for a fetch, and each fetch waits in the queue for a thread",
              "`DeadlockDemo` with its default of 2 threads and 2 tables, after 300 ms. A dashed arrow goes from a task to the task that it waits for.",
              fig_dead(True), fig_dead(False),
              "From the line `active=2, queued=2, completed=0`, which was the same after 300 ms and after 2 more seconds in three runs on the test Mac.")

# ------------------------------------------------------------------ part 6
S5 = body("""Stop the pools in the order of the work: first the intake, then the pool that gives work to another pool, then that other pool. Give all of it one time limit.

A kitchen pool cooks dishes, and gives each dish to a billing pool, which puts it on the bill. `ShutdownOrderDemo` stops the two pools with a loop of this form:

@STOP@

`shutdown()` takes no new task, and the tasks in the queue still run. In the demo, each dish cooks for 200 ms on 2 kitchen threads. With 6 dishes and the kitchen first, one run on the test Mac printed:

```text
   27 ms  stop: 6 dishes in the kitchen, one limit of 2000 ms for the two pools
  642 ms  kitchen is closed
  642 ms  billing is closed
  644 ms  cooked 6, billed 6, cooked and not billed 0, interrupted 0
```

With `-Pargs=wrong`, the billing pool comes first. These are the last three lines of one run:

```text
   46 ms  billing is closed
  641 ms  kitchen is closed
  645 ms  cooked 6, billed 0, cooked and not billed 6, interrupted 0
```

The kitchen cooked the 6 dishes, and each one got a `RejectedExecutionException` from the closed billing pool. Six dinners were free. The counts were the same in three runs of each mode.

The loop has one deadline for the two pools, so the waits do not add up. With `-Pargs=limit`, the demo has 8 dishes and a limit of 500 ms. These are the last three lines of one run:

```text
  556 ms  kitchen: the time is over, shutdownNow() returned 2 tasks that never started
  556 ms  billing: the time is over, shutdownNow() returned 0 tasks that never started
  557 ms  cooked 4, billed 4, cooked and not billed 0, interrupted 2
```

`shutdownNow()` interrupted the 2 dishes on the threads, and returned the 2 tasks from the queue. Write these tasks to the log with their request ids, so that a person can run them again.

Before this loop, stop the intake: the code that takes new requests. If not, new work arrives at pools that try to get empty. Choose a limit that is shorter than the time that your platform gives a service to stop.

Next action: run the box below in the three modes, and write the last line of each run.""",
 STOP=pair('''long deadline = System.nanoTime() + TimeUnit.MILLISECONDS.toNanos(limitMs);   // one limit for the two pools
for (ExecutorService pool : List.of(kitchen, billing)) {                    // the kitchen gives work to billing
    pool.shutdown();
    long left = Math.max(0, deadline - System.nanoTime());
    if (!pool.awaitTermination(left, TimeUnit.NANOSECONDS)) {
        List<Runnable> neverStarted = pool.shutdownNow();                   // interrupt the tasks that run
        report(neverStarted);                                               // say what was lost
    }
}''',
           '''val deadline = System.nanoTime() + TimeUnit.MILLISECONDS.toNanos(limitMs)    // one limit for the two pools
for (pool in listOf(kitchen, billing)) {                                    // the kitchen gives work to billing
    pool.shutdown()
    val left = maxOf(0L, deadline - System.nanoTime())
    if (!pool.awaitTermination(left, TimeUnit.NANOSECONDS)) {
        val neverStarted = pool.shutdownNow()                               // interrupt the tasks that run
        report(neverStarted)                                                // say what was lost
    }
}'''))

def stop(right):
    """Six dishes go from the kitchen pool down to the billing pool. right: the billing pool is open when they come."""
    def draw(s, x, y):
        for top, name in ((0, "kitchen pool"), (116, "billing pool, open" if right else "billing pool, closed at 46 ms")):
            s.rect(x + 20, y + top, 280, 72, "card")
            s.text(x + 160, y + top + 22, name, "lbl")
            for i in range(6):
                hue = "ghost" if top and not right else "card lilac" if top else "card mint"
                s.rect(x + 45 + i * 40, y + top + 34, 30, 26, hue, rx=4)
        s.line(x + 160, y + 76, x + 160, y + (112 if right else 102), "ln", head=True)
        s.text(x + 174, y + 95, "6 cooked dishes", "cap", "start")
        if not right:
            s.rect(x + 20, y + 106, 280, 10, "bar acc", rx=3)
        s.text(x + 160, y + 212, "6 billed" if right else "6 rejected, 0 billed", "lbl")
    return draw

def fig_stop(wide):
    label = ("Two panels. In each, 6 cooked dishes go from the kitchen pool to the billing pool. With the kitchen closed first, the billing pool is open, "
             "and 6 dishes are billed. With the billing closed first, the arrow stops at a closed lid: 6 dishes are rejected and 0 are billed.")
    return compare(label, 220, ("Kitchen closed first", stop(True)), ("Billing closed first", stop(False)), wide)

FIG5 = figure("The kitchen still sends its 6 dishes after the stop, and a closed billing pool rejects each one",
              "Each small square is one dish. An empty square is a dish that did not get on the bill.",
              fig_stop(True), fig_stop(False),
              "From the modes `right` and `wrong` of `ShutdownOrderDemo` on the test Mac, with the same counts in three runs of each.")

# ------------------------------------------------------------------ the record
DOCS = "https://docs.oracle.com/en/java/javase/25/docs/api/"
DUMP = '''"bills-0" #22 [28419] prio=5 os_prio=31 cpu=1.08ms elapsed=1.01s tid=0x0000007534e60000 nid=28419 waiting on condition
   java.lang.Thread.State: WAITING (parking)
	at jdk.internal.misc.Unsafe.park(java.base@25.0.5.0.3/Native Method)
	- parking to wait for  <0x00000070207e0c90> (a java.util.concurrent.FutureTask)
	at java.util.concurrent.locks.LockSupport.park(java.base@25.0.5.0.3/LockSupport.java:223)
	at java.util.concurrent.FutureTask.awaitDone(java.base@25.0.5.0.3/FutureTask.java:511)
	at java.util.concurrent.FutureTask.get(java.base@25.0.5.0.3/FutureTask.java:192)
	at workbench.executors.l09.DeadlockDemo.lambda$hang$1(DeadlockDemo.java:81)
	...'''
L = {
 "id": "exec-09",
 "format": 2,
 "title": "Pools in production: names, errors, context, shutdown",
 "minutes": 65,
 "goal": "By the end, you can set up a pool that you can debug. The pool gets named threads, a report for each failed task, the request id on the worker, and four numbers on a dashboard. You can find a pool that waits for its own tasks, and stop pools in the correct order.",
 "before": [
  {"id": "exec-01", "idea": "`execute` sends a failure to the handler of the thread, and `submit` keeps it in the `Future` until `get()`."},
  {"id": "exec-02", "idea": "A pool with busy threads and a full queue gives the next task to its rejection handler."},
  {"id": "exec-06", "idea": "A `thenApply` step runs when its stage completes, and no thread waits for it."}
 ],
 "warmup": {
  "q": "A job makes the bills of 400 tables on a fixed pool of 20 threads. Each bill task submits a fetch to the same pool, and calls `get()` on it. Each thread has a bill task before the first fetch starts. How many bills are complete after 2 seconds?",
  "options": ["All 400: each fetch is fast",
              "20: one bill for each thread of the pool",
              "None",
              "380: the pool rejects the 20 fetch tasks"],
  "answer": 2,
  "why": "In three runs of `DeadlockDemo` with `hang 20 400` on the test Mac, the pool had `active=20, queued=400, completed=0` after 300 ms, and the same after 2 more seconds. Each thread waited in `FutureTask.get` for a fetch at the end of the queue. No thread was free for a fetch, and nothing threw. The part on tasks that wait for their own pool has the fixes."
 },
 "sections": [
  {"h": "Give the threads of each pool the name of the pool", "body": S0, "figure": FIG0,
   "refs": [{"title": "Thread.Builder (Java SE 25 API): name, factory", "url": DOCS + "java.base/java/lang/Thread.Builder.html", "kind": "docs"}],
   "try": {"title": "Find the stuck pool", "minutes": 3,
    "steps": ["Run `NamesDemo` with the command of the box from the `labs` folder.",
              "Say which of the three pools has the stuck thread: the grill, the fryer or the billing pool.",
              "Add `-Pargs=named` to the command, and run it again."],
    "code": jv("NamesDemo"),
    "expect": "The first run shows the stuck thread as `pool-3-thread-1`, and the name does not say which pool it is. With `named`, the line is `billing-0  WAITING  in NamesDemo.waitForPrinter`. On the test Mac, three runs of each mode printed the same six lines."}},
  {"h": "A task from submit fails with no sign", "body": S1, "figure": FIG1,
   "refs": [{"title": "Future (Java SE 25 API): state, exceptionNow", "url": DOCS + "java.base/java/util/concurrent/Future.html", "kind": "docs"}],
   "try": {"title": "Find who gets the failure", "minutes": 3,
    "steps": ["Read `FailureDemo`. For each of the two tasks that throw, write if the handler prints a line.",
              "Run the command of the box, and compare.",
              "Read part 3 of the output, and write which methods call `execute`."],
    "code": jv("FailureDemo"),
    "expect": "After `execute`, the handler prints `grill-0 died of ... the grill went out`, and the next task runs on `grill-1`. After `submit`, the handler prints nothing, and the `Future` has the state `FAILED`. Part 3 counts 1, 3 and 4 calls of `execute`. On the test Mac, three runs printed the same lines."}},
  {"h": "Four numbers show that a pool falls behind", "body": S2, "figure": FIG2,
   "refs": [{"title": "ThreadPoolExecutor (Java SE 25 API): getActiveCount, getQueue, the hook methods", "url": DOCS + "java.base/java/util/concurrent/ThreadPoolExecutor.html", "kind": "docs"}],
   "try": {"title": "Read the board of a pool", "minutes": 3,
    "steps": ["Write the first row that you expect: 10 tasks, 2 threads, a queue of 4.",
              "Run `MetricsDemo` with the command of the box, and read the rows.",
              "Add `-Pargs=nolimit` to the command, and compare the last line."],
    "code": jv("MetricsDemo"),
    "expect": "The first row is 2 active, 4 queued and 4 rejected. Then 2 tasks end each 300 ms. With `nolimit`, the first row is 8 queued and 0 rejected, and the longest time in the queue is about twice as long. On the test Mac, three runs gave 609 to 616 ms, and 1,223 to 1,229 ms with `nolimit`."}},
  {"h": "Carry the request id to the worker, and put the old value back", "body": S3, "figure": FIG3,
   "refs": [{"title": "SLF4J manual: Mapped Diagnostic Context (MDC)", "url": "https://www.slf4j.org/manual.html#mdc", "kind": "docs"},
            {"title": "JEP 506: Scoped Values", "url": "https://openjdk.org/jeps/506", "kind": "read"}],
   "try": {"title": "Lose an id, and get an old one", "minutes": 3,
    "steps": ["Read `ContextDemo`, and write the three lines that you expect.",
              "Run the command of the box, and compare.",
              "For line 3, find the task that set `req-7`."],
    "code": jv("ContextDemo"),
    "expect": "Line 1 prints `null`, because the pool thread never had `req-42`. Line 2 prints `req-42`, because the wrapper read it on `main`. Line 3 prints `req-7`, which an earlier task left on the worker. On the test Mac, three runs printed the same three lines."}},
  {"h": "A task that waits for a task of its own pool stops the pool", "body": S4, "figure": FIG4,
   "refs": [{"title": "Java Concurrency in Practice (Goetz and others), section 8.1: thread starvation deadlock", "url": "https://jcip.net/", "kind": "read"}],
   "try": {"title": "Stop a pool, and fix it", "minutes": 4,
    "steps": ["Run `DeadlockDemo` with the command of the box. The run takes about 3 seconds.",
              "Read the three numbers of the first line and of the fourth line.",
              "Add `-Pargs=fixed` to the command, and run it again."],
    "code": jv("DeadlockDemo"),
    "expect": "The first run prints `active=2, queued=2, completed=0` two times, and no bill. `findDeadlockedThreads()` finds no deadlock. With `fixed`, the run prints `2 bills on 2 threads` after some milliseconds. On the test Mac, three runs of each mode gave these lines, and the 2 bills came after 8 to 19 ms."}},
  {"h": "Stop the pools in the order of the work, with one time limit", "body": S5, "figure": FIG5,
   "refs": [{"title": "ExecutorService (Java SE 25 API): shutdown, awaitTermination, shutdownNow", "url": DOCS + "java.base/java/util/concurrent/ExecutorService.html", "kind": "docs"}],
   "try": {"title": "Close in the wrong order", "minutes": 4,
    "steps": ["Run `ShutdownOrderDemo` with the command of the box, and read the last line.",
              "Add `-Pargs=wrong` to the command, and run it again.",
              "Run it with `-Pargs=limit`, and write the number of tasks that never started."],
    "code": jv("ShutdownOrderDemo"),
    "expect": "The first run ends with `cooked 6, billed 6`. With `wrong`, it ends with `cooked 6, billed 0, cooked and not billed 6`. With `limit`, `shutdownNow()` returns 2 tasks, 2 dishes are interrupted, and 4 are cooked and billed. On the test Mac, three runs of each mode gave the same counts."}}
 ],
 "analogy": "A kitchen on a busy night has the same four problems. Each cook has the same white jacket and no name, so nobody can say which station is stuck. The note about table 4 stays on the jacket of the waiter, and the cook never sees it. Nobody counts the tickets on the rail. And at the end of the night, a person turns off the light while two dishes are in the oven.\n\nThe picture breaks at the note. A paper note falls off a jacket after some hours. A value in a `ThreadLocal` stays on its thread until code removes it.",
 "in_your_world": "You meet these pools in each back-end service. One pool is for requests, one for calls to a database, and one for jobs that run at night.\n\nLook at one pool of your service. Do its threads have a name? Does a failed task from `submit` get to your log, with the request id? Does a dashboard show the queue size and the rejected tasks? Does the code that stops the service wait for the pool?",
 "mistake": "The usual mistake is `pool.submit(task)` for work that nobody waits for, with no `get()` on the `Future`. Each test passes, because the task does not fail there. In production, the task throws, the `Future` keeps the exception, and no line gets to the log. In `FailureDemo`, the handler printed nothing for the task from `submit`. Report failures from a wrapper in `execute`, as `ProductionPool` does in the lab.",
 "compare": {
  "title": "The wrapper for the request id in Java and Kotlin",
  "java": {"title": "ContextDemo.java (the wrapper)", "src": cut(f"{lab}/demo/{P}/ContextDemo.java", "    // capture on", "    public static void main")},
  "kotlin": {"title": "ContextDemo.kt (the wrapper)", "src": cut(f"{lab}/demo/{K}/ContextDemo.kt", "// capture on", "/** A request id")},
  "note": "The two versions ran on the test Mac, and the two printed the same three lines: `null`, `req-42` and `req-7`. The `ThreadLocal` and the pool are the same classes of the JDK from the two languages.\n\nTwo details are different in Kotlin. The wrapper takes a Kotlin function, `() -> Unit`, and returns a `Runnable` with the form `Runnable { ... }`. And the `ThreadLocal` has the type `ThreadLocal<String?>`, so the compiler makes you handle the `null` of a thread with no id."
 },
 "worked": {
  "title": "Find why the bill job stopped",
  "steps": [
   {"say": "The bill job printed nothing for 30 minutes, and the CPU has no work. Start `DeadlockDemo` with `-Pargs=\"hang 2 2 hold\"`, and run the `jcmd` command that it prints. This is the start of one thread in the dump from the test Mac. Before you read on, say what the thread waits for.",
    "code": DUMP, "lang": "text"},
   {"say": "The name `bills-0` gives the pool. The state is `WAITING (parking)`, and the thread waits for a `FutureTask` in `FutureTask.get`, called from a bill task. The thread `bills-1` had the same stack. The dump had no line about a deadlock, and the demo printed `findDeadlockedThreads() finds no deadlock`. The numbers of the pool complete the picture: `active=2, queued=2, completed=0`, and the same 2 seconds later.", "code": "", "lang": ""},
   {"say": "So each thread waits for a task that is in the queue of its own pool. The fix: no thread of the pool waits. Compose the fetch and the bill, start the pipeline of each table, and let only the thread of the job wait at the end. With `fixed 20 400`, the demo gave 400 bills on 20 threads after 19 to 20 ms.",
    "code": "List<CompletableFuture<String>> all = tables.stream()\n        .map(t -> CompletableFuture.supplyAsync(() -> fetchLines(t), pool)   // 1. the fetch runs on the pool\n                .thenApply(lines -> render(t, lines)))                       // 2. the bill is a next step\n        .toList();\nfor (CompletableFuture<String> bill : all) bills.add(bill.join());           // 3. only the caller waits", "lang": "java",
    "alt_lang": "kotlin", "alt_code": "val bills: List<String> = tables.map { t ->\n    CompletableFuture.supplyAsync({ fetchLines(t) }, pool)                   // 1. the fetch runs on the pool\n        .thenApply { lines -> render(t, lines) }                             // 2. the bill is a next step\n}.map { it.join() }                                                          // 3. only the caller waits"},
   {"say": "Then make the next bad night shorter. The name `bills-` showed the pool in one look. Put the queue size and the longest time in the queue of this pool on the dashboard, with an alarm. A queue that does not move for a minute then calls a person.", "code": "", "lang": ""}
  ]
 },
 "lab": {
  "title": "A pool for production, and a bill job that hangs",
  "minutes": 15,
  "files": [f"{lab}/main/{P}/ProductionPool.java", f"{lab}/main/{P}/BillJob.java", f"{lab}/main/{P}/RequestContext.java", f"{lab}/main/{P}/FailureLog.java"],
  "run": "./gradlew :executors:test --tests 'workbench.executors.l09.*'",
  "steps": [
   "Run the tests, and read the Javadoc of `ProductionPool` and of `BillJob`. On the test Mac, all eight tests failed before the work.",
   "Write `ProductionPool.create`. Make the factory with `Thread.ofPlatform().name(name + \"-\", 0).factory()`, and give it to the private constructor.",
   "In `execute`, read `RequestContext.get()` first. Then call `super.execute` with a lambda that sets this id and runs the task. In a `finally`, the lambda puts the old value of the worker back.",
   "Report failures in that lambda. Catch `RuntimeException | Error` from `task.run()`, and report it. After `run()`, report `exceptionNow()` if the task is a `Future` with the state `FAILED`.",
   "Fix `BillJob.run` with one `supplyAsync(fetch, pool).thenApply(render)` for each table, and join on the thread of the caller. Then run the tests three times."
  ],
  "hints": [
   "Read the id before `super.execute`. In the lambda, the code runs on the worker, and `RequestContext.get()` returns the value of the worker.",
   "`task instanceof Future<?> f && f.state() == Future.State.FAILED` finds a failed task from `submit`. `f.exceptionNow()` gives the exception of the task, and not an `ExecutionException`.",
   "If `reportsExecuteFailures` sees the next task on `orders-1`, your wrapper threw the exception again. The worker ended, and the pool made a new one."
  ],
  "done_when": "All eight tests in `ProductionTest` pass in three runs in sequence."
 },
 "drill": {
  "title": "An executor that carries the request id",
  "minutes": 5,
  "prompt": "Close this page. Write `Executor withRequestId(Executor delegate)`. Each task runs with the `RequestContext` of the thread that called `execute`, and the worker gets its old value back after the task. Then compare your code with the answer. Where did you read the id, and is the last step in a `finally`?",
  "answer": {"lang": "java", "title": "Contexts.java", "src": "static Executor withRequestId(Executor delegate) {\n    return task -> {\n        String captured = RequestContext.get();          // on the thread of the caller\n        delegate.execute(() -> {\n            String previous = RequestContext.get();\n            RequestContext.set(captured);                // on the worker\n            try {\n                task.run();\n            } finally {\n                if (previous == null) RequestContext.clear();\n                else RequestContext.set(previous);\n            }\n        });\n    };\n}",
   "alt": {"lang": "kotlin", "title": "Contexts.kt", "src": "fun withRequestId(delegate: Executor) = Executor { task ->\n    val captured = RequestContext.get()                  // on the thread of the caller\n    delegate.execute {\n        val previous = RequestContext.get()\n        RequestContext.set(captured)                     // on the worker\n        try {\n            task.run()\n        } finally {\n            if (previous == null) RequestContext.clear() else RequestContext.set(previous)\n        }\n    }\n}"}}
 },
 "recap": [
  "Name the threads of each pool with `Thread.ofPlatform().name(\"grill-\", 0).factory()`, so a thread dump says which pool is stuck.",
  "A handler on the thread sees only a failure from `execute`, and `submit` keeps a failure in the `Future`. Report the two from one wrapper in `execute`.",
  "Watch the queue size, the active count, the rejected tasks and the time in the queue. Count the rejected tasks in the handler.",
  "A `ThreadLocal` value does not go with a task to a pool. Read it at the hand-off, set it on the worker, and put the old value back in a `finally`.",
  "A task that waits for a task of its own pool can stop the pool with no error. Compose the steps, do the work in one task, or use a second pool.",
  "Stop the intake first, then the pools in the order of the work, with one time limit. Log the tasks that `shutdownNow()` returns."
 ],
 "quiz": [
  {"q": "A report job has a fixed pool of 4 threads. Each report task submits a query to the same pool and calls `get()` on it. On a busy day, 4 report tasks start at the same time, and the job stops with no work on the CPU. Why?",
   "options": ["The queries are slow on a busy day, and the reports need more time",
               "Each thread waits for a query that waits in the queue for a thread",
               "Two report tasks hold the monitor of each other, and a thread dump shows this deadlock",
               "The queue of the pool is full, and the pool rejects each query"],
   "answer": 1,
   "why": "Each of the 4 threads runs a report task that waits in `get()`. The queries are in the queue, and no thread is free for them. In `DeadlockDemo`, a pool in this state had `completed=0` after 300 ms and after 2 more seconds. No lock is in it, so `findDeadlockedThreads()` found no deadlock."},
  {"q": "A request thread puts `req-42` in a `ThreadLocal` and submits a task to a fixed pool. The task prints the id, and no code carries the id to the pool. Which id does the task print?",
   "options": ["`req-42`, because a pool thread gets the `ThreadLocal` values of the caller",
               "No id in each case, because a pool removes the `ThreadLocal` values after each task",
               "The value of that pool thread: `null`, or the id of an old task",
               "No id: the call throws, because a `ThreadLocal` is not safe for threads"],
   "answer": 2,
   "why": "A `ThreadLocal` value is a value of one thread. In `ContextDemo` on the test Mac, a plain task saw `null`, and a later task saw `req-7`, which an earlier task left on the worker. A wrapper reads the id on the thread of the caller and sets it on the worker."},
  {"q": "Which number shows first that a pool with a queue falls behind, before the pool rejects a task?",
   "options": ["`getPoolSize()`, when it stays the same",
               "`getCompletedTaskCount()`, when it grows",
               "`getLargestPoolSize()`, when it stays the same",
               "`getQueue().size()`, when it grows"],
   "answer": 3,
   "why": "A queue that grows says that tasks arrive faster than they end. In `MetricsDemo` with `nolimit`, the pool rejected nothing, and the board showed 8 tasks in the queue. The longest time in the queue was 1,223 to 1,229 ms in three runs."},
  {"q": "The intake of a service gives orders to `kitchenPool`, and the tasks of that pool submit to `billingPool`. The service gets the signal to stop. Which order is correct?",
   "options": ["Stop the intake, close `kitchenPool` and wait, then close `billingPool` and wait",
               "Close `billingPool`, then `kitchenPool`, and stop the intake when the two pools are empty",
               "Call `shutdownNow()` on the two pools at the same time, because that is the fastest way",
               "Stop the intake, then close `billingPool` first, because it has the money"],
   "answer": 0,
   "why": "Each stage must stay open until the stage before it is empty. In `ShutdownOrderDemo` with `wrong`, the billing pool closed first. The kitchen cooked 6 dishes, and each one got a `RejectedExecutionException`: 0 were billed. With the kitchen first, 6 were billed."},
  {"q": "A pool has 2 threads, a queue of 4 and a handler that throws. 10 tasks of 300 ms arrive at one time. How many tasks does the pool reject?",
   "options": ["None: the queue takes the tasks that find no thread",
               "4",
               "6: each task that finds no thread",
               "8: each task that does not run at once"],
   "answer": 1,
   "why": "The pool holds 2 tasks on its threads and 4 in its queue, and it gives the other 4 to the handler. The first row of `MetricsDemo` was `active 2, queued 4, rejected 4` in three runs on the test Mac.",
   "from": "exec-02"}
 ],
 "flashcards": [
  {"front": "How do you name the threads of a pool from JDK 21?", "back": "Give the pool `Thread.ofPlatform().name(\"grill-\", 0).factory()`. The first two threads get the names `grill-0` and `grill-1`."},
  {"front": "Which failures of a pool get to an `UncaughtExceptionHandler`?", "back": "Only failures of tasks from `execute`. With `submit`, the exception stays in the `Future`, and the handler prints nothing."},
  {"front": "Why does a request id in a `ThreadLocal` not get to a pool task?", "back": "The value is a value of the thread of the caller, and the task runs on another thread. Read it at the hand-off, and set it on the worker."},
  {"front": "Why does a context wrapper put the old value back in a `finally`?", "back": "A pool uses its threads again. A value that a task leaves on the thread is the value of the next task."},
  {"front": "What is a pool-induced deadlock?", "back": "Each thread of a pool waits for a task that is in the queue of the same pool. No task can start, and nothing throws."},
  {"front": "Which two numbers of a pool have no getter?", "back": "The rejected tasks and the time in the queue. Count the first in the rejection handler, and take the time at `execute` for the second."},
  {"front": "In which order do you stop two pools when the first gives work to the second?", "back": "Stop the intake, then close the first pool and wait, then the second, with one time limit for all of it."}
 ],
 "terms": [
  {"term": "Thread factory", "plain": "The object that a pool asks for each new thread. It sets the name and the exception handler of the thread."},
  {"term": "Thread dump", "plain": "A list of each thread of a JVM that runs, with its name, its state and its stack."},
  {"term": "UncaughtExceptionHandler", "plain": "Code that the JVM calls when an exception leaves the `run` method of a thread."},
  {"term": "ThreadLocal", "plain": "A variable with one value for each thread."},
  {"term": "MDC", "plain": "Mapped Diagnostic Context: a map of values for the thread, such as a request id, that SLF4J can print on each log line."},
  {"term": "Request id", "plain": "A short text that a service gives to one request and prints on each log line of that request."},
  {"term": "Pool-induced deadlock", "plain": "Each thread of a pool waits for a task in the queue of the same pool. A second name is thread starvation deadlock."},
  {"term": "Intake", "plain": "The code that takes new work for a service, such as the listener for requests."}
 ],
 "explain_back": {
  "prompt": "The bill job of a teammate works with 5 tables, and stops with 400 tables on a fixed pool of 20 threads. Explain what occurs in the pool, why a thread dump shows no deadlock, and two ways to fix the job.",
  "answer": "Each bill task submits a fetch to the same pool and waits for it in `get()`. With 5 tables, threads are free for the fetches. With 400 tables, each of the 20 threads runs a bill task, and the fetches are in the queue behind the other bill tasks. A fetch needs a free thread, and each thread waits for a fetch, so nothing completes. The deadlock search of the JVM looks for threads that wait for locks of each other, and here no lock is in the cycle. The dump shows each thread as `WAITING` in `FutureTask.get`. Fix one: compose with `supplyAsync(fetch, pool).thenApply(render)`, so no thread of the pool waits. Fix two: do the fetch in the bill task, or give the fetches a pool of their own."
 },
 "deeper": {
  "minutes": 6,
  "body": "Why does the JVM find no deadlock? The Javadoc of `ThreadMXBean.findDeadlockedThreads` says what it looks for: a cycle of threads that wait for object monitors or ownable synchronizers. A monitor is the lock of `synchronized`, and a `ReentrantLock` is an ownable synchronizer. A thread in `FutureTask.get` waits for no lock, and a `Future` has no owner. In `DeadlockDemo`, the method returned no thread, and the dump from `jcmd` had no line about a deadlock. So the names of the threads and their stacks are your tools.\n\nThe start of this hang is a race in real code. With `-Pargs=\"race 20 400\"`, the demo does not hold the bill tasks until each thread has one. On the test Mac, the pool then completed 20 to 22 tasks before it stopped, with 389 to 390 tasks in the queue. The lesson \"Inside ThreadPoolExecutor: core, max, queue, rejection\" gives the reason. A pool below its core size starts a new thread for each task, and an early fetch is such a task. When each thread has a bill task, the pool stops.\n\n`ThreadPoolExecutor` has three hook methods for a subclass, and its Javadoc describes them. `beforeExecute(Thread, Runnable)` runs on the worker before each task, which is a place to measure the time in the queue. `afterExecute(Runnable, Throwable)` runs after each task, and the Javadoc shows how to find the failure of a task from `submit` there. `terminated()` runs one time, when the pool is at its end. The hooks do not know the request id of the caller. That is the reason why the lab wraps the task in `execute`."
 },
 "sources": [
  {"title": "ThreadPoolExecutor (Java SE 25 API): the getters, the hook methods, rejected tasks", "url": DOCS + "java.base/java/util/concurrent/ThreadPoolExecutor.html"},
  {"title": "ExecutorService (Java SE 25 API): shutdown, awaitTermination, shutdownNow", "url": DOCS + "java.base/java/util/concurrent/ExecutorService.html"},
  {"title": "Thread.Builder (Java SE 25 API)", "url": DOCS + "java.base/java/lang/Thread.Builder.html"},
  {"title": "ThreadMXBean (Java SE 25 API): findDeadlockedThreads", "url": DOCS + "java.management/java/lang/management/ThreadMXBean.html"},
  {"title": "Java Concurrency in Practice (Goetz and others), section 8.1: thread starvation deadlock", "url": "https://jcip.net/"}
 ]
}
# the stage: the lesson in six steps, at the top of the page (brief/gen/exec09_stage.py)
from exec09_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/exec-09.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
