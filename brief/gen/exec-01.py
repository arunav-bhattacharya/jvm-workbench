"""Lesson exec-01, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/exec01.py

Each number in this lesson comes from a run on the test Mac (Apple M2 Max, 12 cores, macOS 27.0.1,
OpenJDK 25.0.5). The runs are listed in brief/retrofit/exec-01.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, compare, figure, sequence

lab = "labs/executors/src"
P = "java/workbench/executors/l01"
K = "kotlin/workbench/executors/l01"
read = lambda p: (ROOT / p).read_text()
demo = lambda name: f"./gradlew :executors:demo -Pmain=workbench.executors.l01.{name}"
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
    assert "@" not in text.replace("@Volatile", ""), "a pair has no place"
    return text

# ------------------------------------------------------------------ part 1
S0 = body("""Run `ThreadPerTaskDemo`, and a pool of 4 threads beats 5,000 new threads by 19 times or more. A task is a piece of work that you hand over to run. In Java, a task is usually a `Runnable`. The demo runs 5,000 small tasks in two ways:

@WAYS@

`done` is a `CountDownLatch`: `await()` returns after each task counted down. On the test Mac (Apple M2 Max, 12 cores, JDK 25), one launch printed:

```text
round 1: 5,000 tasks  new thread each: 254 ms  pool of 4: 11 ms
round 2: 5,000 tasks  new thread each: 261 ms  pool of 4: 9 ms
```

Three launches gave six rounds. The new threads took 170 to 261 ms, and the pool took 4 to 12 ms. In each round, the pool was 19 to 63 times as fast. The times change with the load of the computer, and your times will be different.

Where does the time go? The tasks are small: 5,000 of them in a plain loop on `main` took less than 3 ms. The rest is the price of the threads.

An ordinary Java thread is a platform thread: it wraps one thread of the operating system. For each new thread, the operating system makes a thread, and the JVM reserves memory for its stack. The stack holds the local variables and the calls of the thread. On the test Mac, the JVM reserves 2 MB for each stack. When the task ends, the thread and its stack go away.

So 5,000 threads in 170 to 261 ms is 34 to 52 microseconds for each task. The pool pays for four threads, one time.

The limit of this result: the tasks are small. For a task that takes 1 second, 50 microseconds do not matter. A thread for each task has a second cost, and that cost is the same for each size of task.

Next action: run the box below, and write your guess for 10,000 tasks before the second run.""",
 WAYS=pair('''// 1. a new thread for each task
CountDownLatch done = new CountDownLatch(tasks);
for (int i = 0; i < tasks; i++) {
    new Thread(() -> { task(); done.countDown(); }).start();
}
done.await();

// 2. four threads, made one time
try (ExecutorService pool = Executors.newFixedThreadPool(4)) {
    for (int i = 0; i < tasks; i++) pool.execute(ThreadPerTaskDemo::task);
}   // close() waits for all tasks''', '''// 1. a new thread for each task
val done = CountDownLatch(tasks)
repeat(tasks) {
    Thread { task(); done.countDown() }.start()
}
done.await()

// 2. four threads, made one time
Executors.newFixedThreadPool(4).use { pool ->
    repeat(tasks) { pool.execute(::task) }
}   // close() waits for all tasks'''))

rows0 = [("New thread each", 254, "254 ms", "sky"), ("Pool of 4", 11, "11 ms", "mint")]
aria0 = "Bars: 5,000 small tasks took 254 milliseconds with a new thread for each task, and 11 milliseconds on a pool of 4 threads."
FIG0 = figure("5,000 new threads took 254 ms, and a pool of 4 threads took 11 ms",
              "The time for 5,000 small tasks in round 1 of one launch of `ThreadPerTaskDemo`, in milliseconds.",
              bars(rows0, 254, aria0, accent=0), bars(rows0, 254, aria0, accent=0, wide=False),
              "Measured on the test Mac (Apple M2 Max, 12 cores, JDK 25). In six rounds, the new threads took 170 to 261 ms and the pool took 4 to 12 ms. Your times will be different.")

# ------------------------------------------------------------------ part 2
S1 = body("""Give the tasks to a pool, and the number of threads has a limit. A thread for each task has none: 3,000 tasks that wait make 3,000 threads.

`NoLimitDemo` shows it. 3,000 tasks arrive at the same time, and each task waits for one slow service. On the test Mac, each of three runs printed:

```text
3,000 tasks arrive, and each task waits for one slow service
new thread each: 3,000 threads alive at the same time
pool of 4:       4 threads alive at the same time, 2,996 tasks in the queue
```

What stops the growth? Only the operating system. With 20,000 tasks, each of three runs on the test Mac stopped at the same place:

```text
new thread each: stopped after 8,162 threads: java.lang.OutOfMemoryError: unable to create native thread: possibly out of memory or process/resource limits reached
```

The test Mac allows 8,192 threads for one process (`sysctl kern.num_taskthreads`), and the JVM has threads of its own. Your limit can be different. A service that makes a thread for each request gets this error when the most requests arrive.

A thread pool is a small set of threads and one queue. The pool makes its threads one time. Each thread runs a loop: take a task from the queue, run the task, take the next task. The size of the pool is the largest number of tasks that run at the same time. A task that waits costs one entry in the queue and no thread.

One line makes a pool:

@POOL@

`Executors` is a class of the JDK, and its methods make pools.

The limit of this pool: its queue has no limit. With 20,000 tasks, the queue held 19,996 tasks. A queue that grows uses memory, and each new task in it waits longer. The lesson on `ThreadPoolExecutor` gives the queue a limit.

Next action: run the box below, and read the lines that start with `new thread each` and `pool of 4`.""",
 POOL=pair("ExecutorService pool = Executors.newFixedThreadPool(4);   // 4 threads, and a queue with no limit",
           "val pool = Executors.newFixedThreadPool(4)                   // 4 threads, and a queue with no limit"))

def burst(pool):
    """The same 3,000 tasks at the top, and the threads that are alive at the bottom. The pool has a queue between them."""
    def draw(s, x, y):
        s.card(x + 50, y, 220, 44, "3,000 tasks", "peach", sub="arrive together")
        if pool:
            s.line(x + 160, y + 48, x + 160, y + 70, "ln", True)
            s.card(x + 50, y + 76, 220, 44, "queue: 2,996 tasks", "lilac", sub="wait, with no thread")
            s.line(x + 160, y + 124, x + 160, y + 146, "ln", True)
            for i in range(4):
                s.card(x + 1 + i * 81, y + 152, 75, 50, f"thread {i + 1}", "mint", cls="cap sm")
        else:
            s.line(x + 160, y + 48, x + 160, y + 146, "ln", True)
            s.text(x + 174, y + 102, "no queue", "cap mute", "start")
            s.card(x + 1, y + 152, 318, 50, "3,000 threads", "acc", sub="one for each task")
        s.text(x + 160, y + 226, f"{'4' if pool else '3,000'} threads alive at the same time", "cap")
    return draw

aria1 = ("Two panels with the same 3,000 tasks that arrive together. Left, a new thread for each task: no queue, and 3,000 threads are alive at "
         "the same time. Right, a pool of 4: 2,996 tasks wait in the queue, and 4 threads are alive, each with one task.")
BURST = ("A new thread for each task", burst(False)), ("A pool of 4", burst(True))
FIG1 = figure("The same 3,000 tasks kept 3,000 threads alive with no pool, and 4 threads with a pool",
              "3,000 tasks arrive together, and each task waits for one slow service.",
              compare(aria1, 234, *BURST), compare(aria1, 234, *BURST, wide=False),
              "The numbers of `NoLimitDemo` on the test Mac, the same in three runs.")

# ------------------------------------------------------------------ part 3
S2 = """Use `execute` for a task that no code waits for. Use `submit` only when some code calls `get()` on the result. The two methods handle a failed task in opposite ways.

The methods come from two interfaces of the JDK:

- `Executor` has one method, `execute(Runnable)`. It promises only that the task runs later, on some thread.
- `ExecutorService` extends `Executor`. It adds `submit`, which returns a `Future`, and the methods that close a pool.

A `Future` is an object that holds the result of a task when the task ends.

`SwallowDemo` sends one task to a pool of one thread, first with `execute` and then with `submit`. The task prints the name of its thread, and then it throws an exception. On the test Mac, each of three runs printed these lines (the stack trace is shortened here):

```text
--- execute ---
cooking on pool-1-thread-1
Exception in thread "pool-1-thread-1" java.lang.IllegalStateException: out of eggs
	at workbench.executors.l01.SwallowDemo.lambda$main$0(SwallowDemo.java:14)
--- submit ---
cooking on pool-1-thread-2
submit: nothing printed. isDone=true
--- get ---
get() threw ExecutionException, cause: java.lang.IllegalStateException: out of eggs
```

With `execute`, the exception leaves the task and ends the worker thread. The JVM then calls the `UncaughtExceptionHandler` of the thread, and the default handler prints the stack trace. The pool starts a new thread in the place of the dead one. That is why the second task runs on `pool-1-thread-2` in a pool of one.

With `submit`, the pool wraps the task in a `FutureTask`. The `FutureTask` catches the exception and stores it in the `Future`. Nothing prints. Only `get()` shows the failure: it throws an `ExecutionException` with your exception as its cause. In a copy of the demo with no `get()` call, the second failure left no line in the output.

The limit of `execute`: the default handler only prints. It does not run the task again, and it does not tell the caller.

Next action: run the box below, and find the thread name in each half of the output."""

def lost(wide):
    label = ("Sequence of main, the Future and the pool thread. main calls submit. The task throws on the pool thread, and the exception goes into the "
             "Future. main prints nothing. Then main calls get(), and an ExecutionException comes back.")
    return sequence(label, [("main", "sky"), ("the Future", "lilac"), ("pool thread", "mint")],
                    [("call", 0, 2, "submit(task)"), ("note", 2, "the task throws", "peach", "out of eggs"),
                     ("call*", 2, 1, ("keeps the exception", "keeps it")), ("note", 0, ("nothing printed", "no output"), "stone"),
                     ("call", 0, 1, "get()"), ("reply", 1, 0, ("ExecutionException", "exception"))], wide)

FIG2 = figure("With submit, the failed task printed nothing until get()",
              "One task that throws, sent with `submit`. Time goes from the top to the bottom.",
              lost(True), lost(False),
              "From `SwallowDemo` on the test Mac, the same in three runs. With `execute`, the thread printed the stack trace at once, and the pool started a new thread.")

# ------------------------------------------------------------------ part 4
S3 = """Call `shutdown()`, and then wait with `awaitTermination`. `shutdown()` alone waits for nothing.

`shutdown()` does two things, and then it returns:

- The pool accepts no new task. A later `execute` throws `RejectedExecutionException`.
- The tasks in the queue and the tasks that run go on to their end.

`ShutdownDemo` tests it. A pool of two threads gets six orders, and each order takes 300 ms to cook. Then `main` calls `shutdown()`, tries a seventh order, and waits. On the test Mac, one run printed:

```text
   14 ms  shutdown returned. isShutdown=true isTerminated=false
   29 ms  order 7 rejected: the kitchen is closed
  319 ms  cooked order 2
  320 ms  cooked order 1
  625 ms  cooked order 4
  627 ms  cooked order 3
  925 ms  cooked order 5
  934 ms  cooked order 6
  934 ms  awaitTermination returned true. isTerminated=true
```

The clock starts with the program. In each of three runs, `shutdown()` returned at 14 ms, before the first order was cooked. The pool then cooked all six orders, two at a time. It cooked the last order at 929 to 934 ms.

The wait is a second call. `awaitTermination(5, TimeUnit.SECONDS)` blocks until all tasks ended or 5 seconds passed. It returns `true` in the first case and `false` in the second case. In the three runs, it returned `true` at 930 to 935 ms.

Two methods tell you the state of the pool. `isShutdown()` is `true` directly after `shutdown()`. `isTerminated()` is `true` only after all tasks ended and all threads of the pool ended.

What goes wrong with no wait? The code after `shutdown()` runs while the tasks still run. If that code closes a file that the tasks write to, the tasks fail. The worked example of this lesson shows that failure.

Next action: run the box below, and compare the time of the first line with the time of the last line."""

rows3 = [("shutdown() returned", 14, "14 ms", "sky"), ("First order cooked", 319, "319 ms", "mint"),
         ("Last order cooked", 934, "934 ms", "mint"), ("awaitTermination returned", 934, "934 ms", "sky")]
aria3 = ("Bars on a scale of time from the start of the program: shutdown() returned at 14 milliseconds, the first order was cooked "
         "at 319 milliseconds, the last order was cooked at 934 milliseconds, and awaitTermination returned at 934 milliseconds.")
FIG3 = figure("shutdown() returned at 14 ms, and the pool cooked its last order at 934 ms",
              "The time of four events in one run of `ShutdownDemo`, in milliseconds from the start of the program.",
              bars(rows3, 934, aria3, accent=0), bars(rows3, 934, aria3, accent=0, wide=False),
              "One run on the test Mac: two threads, six orders of 300 ms each. In three runs, `shutdown()` returned at 14 ms each time. Your times will be different.")

# ------------------------------------------------------------------ part 5
S4 = """Call `shutdownNow()` when the pool must stop now. It does three things, and then it returns:

1. It closes the pool for new tasks, the same as `shutdown()`.
2. It takes the tasks that wait out of the queue, and it returns them as a `List<Runnable>`.
3. It interrupts each thread that runs a task.

Run `ShutdownDemo` with the argument `now`, and `main` calls `shutdownNow()` after 100 ms. On the test Mac, one run printed:

```text
  116 ms  order 2 interrupted
  116 ms  order 1 interrupted
  116 ms  shutdownNow returned 4 tasks that never started
  132 ms  order 7 rejected: the kitchen is closed
  133 ms  awaitTermination returned true. isTerminated=true
```

The pool cooked no order. Orders 1 and 2 were in `Thread.sleep(300)`, and the interrupt ended the sleep with an `InterruptedException`. Orders 3 to 6 came back in the list, so the caller can log them or run them later. In three runs, the pool terminated at 133 to 144 ms. The first three lines come from three threads, so their order changed between the runs.

Does an interrupt stop each task? No. An interrupt is a request: it sets a flag on the thread. A method that waits, such as `sleep` or `take`, throws `InterruptedException` when the flag is set. A task that never waits and never checks the flag does not stop.

A scratch test on the test Mac shows it. One task ran a `while (true)` loop with only arithmetic in it. After `shutdownNow()`, `awaitTermination(2, TimeUnit.SECONDS)` returned `false`, and the pool did not terminate.

So write each long task to stop on an interrupt. The lesson on cancellation and interruption gives the rules.

Next action: run the box below three times, and compare the order of the first three lines."""

def close6(now):
    """Orders 1 and 2 on the two threads, and orders 3 to 6 in the queue. now: shutdownNow() sends the queue back to main."""
    def draw(s, x, y):
        s.card(x + 90, y, 140, 36, "main", "sky")
        s.rect(x + 66, y + 84, 188, 44, "card acc" if now else "card")
        for i in range(4):
            s.card(x + 74 + i * 44, y + 91, 40, 30, str(i + 3), "peach" if now else "mint")
        s.text(x + 14, y + 111, "queue", "cap", "start")
        for i in range(2):
            s.card(x + 92 + i * 72, y + 176, 64, 34, str(i + 1), "ghost" if now else "mint")
        s.text(x + 236, y + 198, "threads", "cap", "start")
        if now:
            s.line(x + 160, y + 80, x + 160, y + 40, "ln", True)
            s.text(x + 172, y + 65, "4 in a list", "cap", "start")
            s.text(x + 160, y + 162, "2 interrupted", "cap")
        else:
            s.line(x + 160, y + 132, x + 160, y + 172, "ln", True)
            s.text(x + 172, y + 157, "4 still start", "cap", "start")
        s.text(x + 160, y + 234, "0 orders cooked" if now else "6 orders cooked", "lbl")
    return draw

aria4 = ("Two panels with main, a queue with orders 3 to 6, and two threads with orders 1 and 2. After shutdown(), the orders of the queue still go to the "
         "threads, and the pool cooked 6 orders. After shutdownNow(), the 4 orders of the queue go back to main in a list, the 2 orders on the threads get an "
         "interrupt, and the pool cooked 0.")
FIG4 = figure("shutdown() cooked all six orders, and shutdownNow() cooked none",
              "Each square is one order of 300 ms. A dashed square is an order that did not get to its end.",
              compare(aria4, 242, ("shutdown()", close6(False)), ("shutdownNow()", close6(True))),
              compare(aria4, 242, ("shutdown()", close6(False)), ("shutdownNow()", close6(True)), wide=False),
              "Three runs of each way on the test Mac. `shutdownNow()` ran 100 ms after the start, while orders 1 and 2 were in their sleep.")

# ------------------------------------------------------------------ part 6
S5 = body("""Close each pool that you make. With a time limit, use three calls. With no time limit, use `close()`.

With a time limit, use the pattern from the documentation of `ExecutorService`:

@THREE@

The first wait gives the tasks 20 seconds to end. If they do not end, `shutdownNow()` interrupts them, and a second wait gives them 5 seconds more. You choose the two times. The `catch` is for the case that a different thread interrupts the thread that waits. Then the code stops the pool, and it sets the interrupt flag again for its caller.

With no time limit, use `close()`. `ExecutorService` has this method since JDK 19, so a pool works in try-with-resources and in the Kotlin function `use`. `close()` calls `shutdown()`, and then it waits until all tasks ended. It has no timeout: if one task never ends, `close()` never returns. Use `close()` for a pool that lives in one method.

What if you forget the two? The program does not exit. The threads of `newFixedThreadPool` are not daemon threads. A daemon thread is a thread that the JVM does not wait for. The JVM exits only after each thread that is not a daemon thread ended, and the idle threads of a pool wait for new tasks.

A scratch test on the test Mac shows it. A pool of two threads ran three tasks, and `main` returned with no `shutdown()`. After 12 seconds, the JVM was still alive.

Next action: do the box below, and stop the program with Ctrl+C at the end.""",
 THREE=pair('''pool.shutdown();                                         // 1. no new tasks
try {
    if (!pool.awaitTermination(20, TimeUnit.SECONDS)) {  // 2. wait for the tasks
        pool.shutdownNow();                              // 3. interrupt the rest
        if (!pool.awaitTermination(5, TimeUnit.SECONDS))
            System.err.println("pool did not terminate");
    }
} catch (InterruptedException e) {
    pool.shutdownNow();                                  // a thread interrupted this wait: stop now
    Thread.currentThread().interrupt();                  // keep the flag for the caller
}''', '''pool.shutdown()                                          // 1. no new tasks
try {
    if (!pool.awaitTermination(20, TimeUnit.SECONDS)) {  // 2. wait for the tasks
        pool.shutdownNow()                               // 3. interrupt the rest
        if (!pool.awaitTermination(5, TimeUnit.SECONDS))
            System.err.println("pool did not terminate")
    }
} catch (e: InterruptedException) {
    pool.shutdownNow()                                   // a thread interrupted this wait: stop now
    Thread.currentThread().interrupt()                   // keep the flag for the caller
}'''))

L5 = ("Flow of four calls. First shutdown(): the pool takes no new tasks. Then awaitTermination waits 20 seconds. "
      "If it returns false, shutdownNow() interrupts the rest, and a second awaitTermination waits 5 seconds.")
def close_wide():
    s = Svg(700, 86, L5)
    s.card(9, 26, 130, 50, "shutdown()", "sky", sub="no new tasks")
    s.card(171, 26, 152, 50, "awaitTermination", "acc", sub="wait 20 seconds")
    s.card(355, 26, 152, 50, "shutdownNow()", "sky", sub="interrupt the rest")
    s.card(539, 26, 152, 50, "awaitTermination", "sky", sub="wait 5 seconds")
    for x in (142, 326, 510):
        s.line(x, 51, x + 25, 51, "ln", head=True)
    s.text(339, 14, "if false", "cap mute")
    return s.svg()

def close_phone():
    s = Svg(340, 262, L5)
    cards = (("shutdown()", "sky", "no new tasks"), ("awaitTermination", "acc", "wait 20 seconds"),
             ("shutdownNow()", "sky", "interrupt the rest"), ("awaitTermination", "sky", "wait 5 seconds"))
    for i, (t, hue, sub) in enumerate(cards):
        y = 6 + i * 68
        s.card(70, y, 200, 46, t, hue, sub=sub)
        if i < 3:
            s.line(170, y + 49, 170, y + 64, "ln", head=True)
    s.text(182, 135, "if false", "cap mute", "start")
    return s.svg()

FIG5 = figure("With a time limit, a pool closes in three calls, and the wait is in the middle",
              "The calls of the pattern, in their order. The times are the times of the code above.",
              close_wide(), close_phone(),
              "The pattern comes from the documentation of `ExecutorService`. If the first wait returns `true`, the code makes no more calls.")

# ------------------------------------------------------------------ part 7
S6 = body("""A fixed pool is one queue and a set of worker threads that run the same loop:

@LOOP@

`execute` puts a task into a `BlockingQueue`, and `take()` waits while the queue is empty. So an idle worker waits in `take()`. How does `shutdown()` tell that worker to end?

The usual answer is a poison pill: a marker task that means "end now". `shutdown()` puts one pill for each worker into the queue, behind all real tasks. A worker that takes a pill returns from its loop. The queue is first in, first out, so each task that came before `shutdown()` runs first.

Is one pill for each worker necessary? Yes. A scratch test started four workers and added one pill. One worker ended, and three workers waited in `take()`. `awaitTermination(2, TimeUnit.SECONDS)` returned `false`.

One race is left, and its form is check-then-act. `execute` checks a flag, and then it adds the task. Follow two threads:

1. Thread A calls `execute`, reads the flag, and sees an open pool.
2. Thread B calls `shutdown()`: it sets the flag, and it adds the pills.
3. Thread A adds its task, behind the pills.

No worker takes that task. A scratch test gave four workers a queue with 3 tasks, then 4 pills, then 1 late task. All four workers ended, 3 tasks ran, and the late task stayed in the queue. The caller of `execute` got no error.

The fix is one lock for `execute` and `shutdown()`. Then the check and the add are one step: a task goes in before the pills, or the pool rejects it.

Next action: do the box below, and then start the lab.""",
 LOOP=pair('''while (true) {
    Runnable task = queue.take();   // waits while the queue is empty
    if (task == POISON) return;     // shutdown: this worker ends
    task.run();
}''', '''while (true) {
    val task = queue.take()         // waits while the queue is empty
    if (task === POISON) return     // shutdown: this worker ends
    task.run()
}'''))

L6 = ("The queue of a pool of four workers, in the order in which the workers take from it: three tasks, then four poison pills, "
      "then one late task. The three tasks run, the four workers take the pills and end, and the late task stays in the queue.")
def pills_wide():
    s = Svg(700, 90, L6)
    s.text(36, 14, "taken first", "cap mute", "start").text(664, 14, "taken last", "cap mute", "end")
    for i in range(3):
        s.card(36 + i * 74, 22, 64, 40, "task", "sky")
    for i in range(4):
        s.card(258 + i * 74, 22, 64, 40, "pill", "stone")
    s.card(554, 22, 110, 40, "late task", "acc")
    s.text(142, 80, "3 tasks run", "cap mute").text(401, 80, "4 workers end", "cap mute").text(609, 80, "stays in the queue", "cap mute")
    return s.svg()

def pills_phone():
    s = Svg(340, 170, L6)
    for i in range(3):
        s.card(30 + i * 72, 8, 64, 38, "task", "sky")
    s.text(248, 32, "3 tasks run", "cap mute", "start")
    for i in range(4):
        s.card(30 + i * 72, 58, 64, 38, "pill", "stone")
    s.text(30, 112, "4 workers end", "cap mute", "start")
    s.card(30, 124, 110, 38, "late task", "acc")
    s.text(150, 148, "stays in the queue", "cap mute", "start")
    return s.svg()

FIG6 = figure("A task that goes into the queue behind the pills never runs",
              "The queue of a pool of four workers, in the order in which the workers take from it.",
              pills_wide(), pills_phone(),
              "The result of a scratch test on the test Mac, with the worker loop of this part. Three tasks ran, and the late task stayed in the queue.")

# ------------------------------------------------------------------ the record
L = {
 "id": "exec-01",
 "format": 2,
 "title": "Why pools: Executor, ExecutorService and shutdown",
 "minutes": 65,
 "goal": "By the end, you can say what a thread pool saves, and choose `execute` or `submit` for a reason. You can close a pool so that no task is lost and the JVM exits.",
 "before": [
  {"id": "conc-01", "idea": "A thread is one path of work in a program, and `start()` makes a new thread of the operating system."},
  {"id": "conc-02", "idea": "An interrupt is a request to stop: it sets a flag on the thread, and `sleep` ends with an `InterruptedException`."},
  {"id": "conc-09", "idea": "A `BlockingQueue` passes items from one thread to another, and `take()` waits while the queue is empty."}
 ],
 "warmup": {
  "q": "A pool of 2 threads gets 6 tasks, and each task takes 300 ms. Then `main` calls `pool.shutdown()` and prints the time since the start of the program. Which time does it print?",
  "options": ["About 900 ms, after the last task ends", "About 300 ms, after the two tasks that run end", "Less than 50 ms, before any task ends", "No time: `shutdown()` blocks until `awaitTermination` runs"],
  "answer": 2,
  "why": "On the test Mac, `shutdown()` returned at 14 ms in each of three runs. The pool cooked the last order at 929 to 934 ms. `shutdown()` only closes the pool for new tasks. The wait is a second call: `awaitTermination` or `close()`. Your times will be different."
 },
 "sections": [
  {"h": "A new thread for each task costs more than the task", "body": S0, "figure": FIG0,
   "refs": [{"title": "Thread Pools (The Java Tutorials)", "url": "https://docs.oracle.com/javase/tutorial/essential/concurrency/pools.html", "kind": "read"}],
   "try": {"title": "Pay for 5,000 threads", "minutes": 3,
    "steps": ["Write your guess: how many times as fast is the pool of 4?",
              "Run the command of the box from the `labs` folder. It runs two rounds.",
              "Add `-Pargs=10000` to the command, and run it again."],
    "code": jv("ThreadPerTaskDemo"),
    "expect": "On the test Mac, 5,000 new threads took 170 to 261 ms in six rounds, and the pool took 4 to 12 ms. With 10,000 tasks, the new threads took 383 to 452 ms, and the pool took 6 to 19 ms. The first column is about two times as large, because each task pays for its own thread. Your times will be different."}},
  {"h": "A thread for each task has no upper limit", "body": S1, "figure": FIG1,
   "refs": [{"title": "Executors (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/concurrent/Executors.html", "kind": "docs"}],
   "try": {"title": "Count the threads that are alive", "minutes": 3,
    "steps": ["Run the command of the box from the `labs` folder.",
              "Add `-Pargs=20000` to the command, and run it again.",
              "Read the line that starts with `new thread each`, and write the number of threads."],
    "code": jv("NoLimitDemo"),
    "expect": "With 3,000 tasks, the new threads line shows 3,000 threads, and the pool line shows 4 threads and 2,996 tasks in the queue. With 20,000 tasks, the test Mac stopped after 8,162 threads with `OutOfMemoryError: unable to create native thread`. The JVM also printed two warning lines about `pthread_create`. The pool line showed 4 threads and 19,996 tasks in the queue. Your limit can be different: on a computer with a higher limit, the demo starts all 20,000 threads."}},
  {"h": "A failed task: execute prints it, and submit keeps it", "body": S2, "figure": FIG2,
   "try": {"title": "Lose an exception", "minutes": 3,
    "steps": ["Run the command of the box, and read the thread name in each half of the output.",
              "In `SwallowDemo`, delete the `--- get ---` part: the `println` and the `try` block around `f.get()`.",
              "Run the demo again, and look for a line about the second failure."],
    "code": jv("SwallowDemo"),
    "expect": "The first run prints a stack trace for the `execute` half. The `submit` half runs on `pool-1-thread-2`, and the `get()` block prints the `ExecutionException` with its cause, `out of eggs`. After the change, the output ends with `submit: nothing printed. isDone=true`. On the test Mac, the second failure left no line: the exception stays in a `Future` that no code reads."}},
  {"h": "Close gently: shutdown() returns before the work ends", "body": S3, "figure": FIG3,
   "try": {"title": "See that shutdown() does not wait", "minutes": 3,
    "steps": ["Write the time that you expect on the `shutdown returned` line.",
              "Run the command of the box from the `labs` folder.",
              "Compare the time of the first line with the time of the last `cooked` line."],
    "code": jv("ShutdownDemo"),
    "expect": "On the test Mac, the `shutdown returned` line came at 14 ms in each of three runs. The pool rejected order 7 at 29 to 30 ms. It cooked the six orders in pairs, about 300 ms apart, and the last one at 929 to 934 ms. Then `awaitTermination` returned `true`. Your times will be different."}},
  {"h": "Close hard: shutdownNow() returns the tasks that did not start", "body": S4, "figure": FIG4,
   "try": {"title": "Stop the kitchen in the middle of the work", "minutes": 3,
    "steps": ["Add `-Pargs=now` to the command of the `ShutdownDemo` box, and run it.",
              "Count the orders that the pool cooked, interrupted and returned.",
              "Run the command two more times, and compare the order of the first three lines."],
    "code": {"lang": "bash", "title": "ShutdownDemo with shutdownNow()", "src": demo("ShutdownDemo") + " -Pargs=now\n"},
    "expect": "The pool cooks no order. It interrupts orders 1 and 2, and `shutdownNow` returns the 4 orders that did not start. On the test Mac, the pool terminated at 133 to 144 ms in three runs. In three runs, the first three lines came in two different orders, because three threads print them."}},
  {"h": "Close each pool: three calls, or close()", "body": S5, "figure": FIG5,
   "refs": [{"title": "ExecutorService (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/concurrent/ExecutorService.html", "kind": "docs"}],
   "try": {"title": "Leave a pool open", "minutes": 4,
    "steps": ["In `ShutdownDemo`, delete the line `pool.shutdown();`. Keep the `log` line after it.",
              "Run the demo with no argument, and read the last line.",
              "Count 10 seconds after the last line. Then press Ctrl+C, and undo the change."],
    "expect": "On the test Mac, the first line showed `isShutdown=false`. The pool accepted order 7 and cooked it at 1,227 ms. `awaitTermination` returned `false` at 5,017 ms, because no code closed the pool. After that line, the program did not exit: 16 seconds after its start, the JVM was still alive. The two idle threads of the pool keep the JVM alive."}},
  {"h": "Inside a pool: a queue and threads that loop", "body": S6, "figure": FIG6,
   "try": {"title": "Predict the end of a worker", "minutes": 2,
    "steps": ["Read the worker loop of this part again.",
              "Write what occurs to the worker thread if `task.run()` throws a `RuntimeException`.",
              "Write the change that keeps the worker alive."],
    "expect": "The exception leaves `task.run()` and the loop, and the worker thread ends. `ThreadPoolExecutor` does the same with `execute`: in `SwallowDemo`, the pool started `pool-1-thread-2` in the place of the dead thread. The pool of the lab keeps its worker: it catches the `RuntimeException` around `task.run()`, counts it, and takes the next task."}}
 ],
 "analogy": "A kitchen hires its cooks one time and clips each order to a rail. A cook with free hands takes the next order from the rail. The cooks are the threads, the rail is the queue, and the number of cooks is the size of the pool. A manager who hires a new cook for each order pays for a contract each time, and nothing limits the number of cooks. The picture breaks at the stop. A real cook hears a shout, and a task hears an interrupt only when it waits or checks the flag.",
 "in_your_world": "You use a pool in each server program: a web server runs each request on a thread of a pool. You meet shutdown each time a new version of your service goes out. The platform sends a stop signal, waits for a grace period, and then kills the process. In that period, stop new requests, call `shutdown()`, wait with `awaitTermination`, and then call `shutdownNow()`. The framework closes the pools that it made, and you close the pools that you made.",
 "mistake": "The usual mistake is to call `shutdown()` and then go on as if the work ended. `shutdown()` returns directly, so the next line runs while the tasks still run. The mistake shows as a closed file or a closed connection in the middle of a task. After each `shutdown()`, call `awaitTermination`, and check the value that it returns. For a pool that lives in one method, use try-with-resources or `use`.",
 "compare": {
  "title": "Close a pool in Java and Kotlin",
  "java": {"title": "UseDemo.java (sketch)", "src": "try (ExecutorService pool = Executors.newFixedThreadPool(4)) {\n    List<Future<Integer>> futures = new ArrayList<>();\n    for (int n = 1; n <= 10; n++) {\n        int k = n;\n        futures.add(pool.submit(() -> k * k));\n    }\n    int total = 0;\n    for (Future<Integer> f : futures) {\n        total += f.get();   // you must catch or declare InterruptedException and ExecutionException\n    }\n    System.out.println(\"sum of squares 1..10 = \" + total);\n}   // close(): shutdown, then wait for each task"},
  "kotlin": {"title": "UseDemo.kt", "src": read(f"{lab}/demo/{K}/UseDemo.kt")},
  "note": "The two versions submit ten small tasks and end with `ExecutorService.close()`, so the wait is the same. On the test Mac, `UseDemoKt` printed `sum of squares 1..10 = 385`. The difference is the checked exceptions. Java makes you catch or declare `InterruptedException` and `ExecutionException` for `get()`. Kotlin compiles with no `catch`, so a failed task shows as an exception that no code expects. On a JDK before 19, `ExecutorService` has no `close()`: write the three calls in a `finally` block."
 },
 "worked": {
  "title": "Close the kitchen and keep its order log",
  "steps": [
   {"say": "A kitchen keeps a log file of its orders. Four threads cook the orders, and each task writes one line to the shared `orderLog`, a `BufferedWriter`, at its end. This is the end of `main`. Decide what the tasks print before you read the next step.",
    "code": "for (Order o : orders) pool.execute(() -> cookAndLog(o));\npool.shutdown();\norderLog.close();                   // close the log file\nSystem.out.println(\"kitchen closed\");", "lang": "java",
    "alt_lang": "kotlin", "alt_code": "for (o in orders) pool.execute { cookAndLog(o) }\npool.shutdown()\norderLog.close()                    // close the log file\nprintln(\"kitchen closed\")"},
   {"say": "`shutdown()` returns directly, so `orderLog.close()` runs while the four threads still cook. A scratch test on the test Mac ran six orders of 200 ms each in this way. It printed `kitchen closed` first. Then each of the six orders failed with `java.io.IOException: Stream closed`, in three runs of three.", "code": "", "lang": ""},
   {"say": "Wait, with a time limit. In this example, the kitchen has 10 minutes to close, and the tasks get 9 of them. After that time, `shutdownNow()` interrupts the tasks that still run, and the code logs the number of orders that did not start. The log file closes only after the pool.",
    "code": "pool.shutdown();                                            // 1. no new orders\ntry {\n    if (!pool.awaitTermination(9, TimeUnit.MINUTES)) {      // 2. wait for the orders\n        List<Runnable> rest = pool.shutdownNow();           // 3. interrupt, and take the rest\n        System.err.println(rest.size() + \" orders did not start\");\n        pool.awaitTermination(30, TimeUnit.SECONDS);\n    }\n} catch (InterruptedException e) {\n    pool.shutdownNow();\n    Thread.currentThread().interrupt();\n}\norderLog.close();                                           // 4. only now", "lang": "java",
    "alt_lang": "kotlin", "alt_code": "pool.shutdown()                                             // 1. no new orders\ntry {\n    if (!pool.awaitTermination(9, TimeUnit.MINUTES)) {      // 2. wait for the orders\n        val rest = pool.shutdownNow()                       // 3. interrupt, and take the rest\n        System.err.println(\"${rest.size} orders did not start\")\n        pool.awaitTermination(30, TimeUnit.SECONDS)\n    }\n} catch (e: InterruptedException) {\n    pool.shutdownNow()\n    Thread.currentThread().interrupt()\n}\norderLog.close()                                            // 4. only now"},
   {"say": "With no time limit, try-with-resources is shorter, and the order is correct by its form. The block ends only after the pool terminated, so the log file closes after the last order.",
    "code": "try (ExecutorService pool = Executors.newFixedThreadPool(4)) {\n    for (Order o : orders) pool.execute(() -> cookAndLog(o));\n}                                   // close() waits for each order\norderLog.close();\nSystem.out.println(\"kitchen closed\");", "lang": "java",
    "alt_lang": "kotlin", "alt_code": "Executors.newFixedThreadPool(4).use { pool ->\n    for (o in orders) pool.execute { cookAndLog(o) }\n}                                   // close() waits for each order\norderLog.close()\nprintln(\"kitchen closed\")"}
  ]
 },
 "lab": {
  "title": "Build a small fixed pool",
  "minutes": 15,
  "files": [f"{lab}/main/{P}/TinyPool.java"],
  "run": "./gradlew :executors:test --tests 'workbench.executors.l01.*'",
  "steps": [
   "Read `TinyPool`: a fixed number of worker threads that take tasks from one queue. The constructor and `close()` are done.",
   "Run the tests, and read the messages. On the test Mac, all eight tests failed with `UnsupportedOperationException` before the work.",
   "Write `execute` and `workerLoop`. `execute` checks the flag and adds the task in one `synchronized (lock)` block.",
   "Write `shutdown` and `awaitTermination`. Then write `shutdownNow`, which also interrupts each worker.",
   "Run the tests three times, and write the result of each run."
  ],
  "hints": [
   "In `workerLoop`, return on `POISON` and on `InterruptedException`. Catch a `RuntimeException` around `task.run()`, and count it in `failed`.",
   "`shutdownNow` also adds one pill for each worker. A task can ignore the interrupt, and its worker then goes back to `take()`.",
   "`queue.drainTo(list)` moves each task of the queue into `list`, in the order of the queue. Remove the pills from the list, and return the same `Runnable` objects."
  ],
  "done_when": "All eight tests in `TinyPoolTest` pass in three runs in sequence."
 },
 "drill": {
  "title": "Write the three calls from memory",
  "minutes": 4,
  "prompt": "Close this page. In an empty file, write `static void stop(ExecutorService pool, Duration grace)`. It stops new tasks, waits up to `grace`, interrupts the tasks that still run, and waits 5 seconds more. It also handles an interrupt of its own thread. Then compare your code with the answer, and check that you set the interrupt flag again.",
  "answer": {"lang": "java", "src": "static void stop(ExecutorService pool, Duration grace) {\n    pool.shutdown();                                        // no new tasks\n    try {\n        if (!pool.awaitTermination(grace.toMillis(), TimeUnit.MILLISECONDS)) {\n            pool.shutdownNow();                             // interrupt the tasks that still run\n            if (!pool.awaitTermination(5, TimeUnit.SECONDS)) {\n                System.err.println(\"pool did not terminate\");\n            }\n        }\n    } catch (InterruptedException e) {\n        pool.shutdownNow();\n        Thread.currentThread().interrupt();                 // keep the flag for the caller\n    }\n}",
   "alt": {"lang": "kotlin", "title": "stop.kt", "src": "fun stop(pool: ExecutorService, grace: Duration) {\n    pool.shutdown()                                         // no new tasks\n    try {\n        if (!pool.awaitTermination(grace.toMillis(), TimeUnit.MILLISECONDS)) {\n            pool.shutdownNow()                              // interrupt the tasks that still run\n            if (!pool.awaitTermination(5, TimeUnit.SECONDS)) {\n                System.err.println(\"pool did not terminate\")\n            }\n        }\n    } catch (e: InterruptedException) {\n        pool.shutdownNow()\n        Thread.currentThread().interrupt()                  // keep the flag for the caller\n    }\n}"}}
 },
 "recap": [
  "A new platform thread for each small task costs more than the task. On the test Mac, 5,000 threads took 170 to 261 ms, and a pool of 4 took 4 to 12 ms.",
  "A thread for each task has no upper limit. A pool has one: its size, and the other tasks wait in a queue.",
  "`execute` sends a failure to the handler of the thread, and `submit` keeps it in the `Future` until `get()`.",
  "`shutdown()` closes the pool for new tasks and returns directly. `shutdownNow()` also returns the tasks that wait, and it interrupts the tasks that run.",
  "Wait with `awaitTermination`, or use `close()`. A pool that stays open keeps the JVM alive.",
  "Inside, a fixed pool is one queue and worker threads in a loop, and `execute` and `shutdown()` share one lock."
 ],
 "quiz": [
  {"q": "A program runs `pool.submit(() -> saveOrder(order))` and does not keep the `Future`. One day, `saveOrder` throws an `IllegalStateException`. What does the output of the program show?",
   "options": ["A stack trace from the default `UncaughtExceptionHandler`", "Nothing", "A `RejectedExecutionException` at the next `submit`", "A warning that the pool lost a worker thread"],
   "answer": 1,
   "why": "`submit` wraps the task in a `FutureTask`, which catches the exception and stores it in the `Future`. No code calls `get()`, so no code sees the failure. A stack trace from the default handler is the result of `execute`."},
  {"q": "`main` makes `Executors.newFixedThreadPool(2)`, runs three short tasks, and returns with no `shutdown()`. What does the JVM do?",
   "options": ["It exits when `main` returns", "It exits after the three tasks end", "It stays alive, because of the two idle threads", "It throws `IllegalStateException`, because the pool is still open"],
   "answer": 2,
   "why": "The JVM exits only after each thread that is not a daemon thread ended. The threads of a fixed pool are not daemon threads, and they wait for new tasks. In a scratch test on the test Mac, the JVM was still alive after 12 seconds."},
  {"q": "A pool runs one task with the loop `while (true) { total += next(); }`. The loop never checks the interrupt flag, and it never waits. You call `shutdownNow()` and then `awaitTermination(5, TimeUnit.SECONDS)`. What does `awaitTermination` return?",
   "options": ["`true`, because `shutdownNow()` stops each thread", "`true`, because the task leaves the queue", "Nothing: it throws `InterruptedException`", "`false`, because the task ignores the interrupt"],
   "answer": 3,
   "why": "`shutdownNow()` interrupts the worker threads. An interrupt sets a flag, and it ends only a method that waits, such as `sleep` or `take`. This loop goes on, so the pool does not terminate. A scratch test on the test Mac returned `false` after 2 seconds."},
  {"q": "A job runs 500 tasks on a pool. It has no time limit, and the next line of code must run only after all 500 tasks ended. Which code waits for the tasks?",
   "options": ["try-with-resources, which calls `close()`", "`pool.shutdown();`", "`pool.shutdownNow();`", "`pool.shutdown();` and then `while (!pool.isShutdown()) { }`"],
   "answer": 0,
   "why": "`close()` calls `shutdown()` and then waits until the pool terminated, with no timeout. `shutdown()` and `shutdownNow()` return directly. `isShutdown()` is `true` directly after `shutdown()`, so that loop ends at once. The state to wait for is `isTerminated()`."},
  {"q": "Four tasks on a fixed pool of 4 threads each run `total += amount` 100,000 times on one shared `long` field. What is `total` after `close()` returns?",
   "options": ["Exactly the correct sum, because a pool runs its tasks in sequence", "Frequently too low, because four threads lose updates", "Exactly the correct sum, because each task has its own thread", "Not known, because the pool throws `ConcurrentModificationException`"],
   "answer": 1,
   "why": "A pool of four threads runs four tasks at the same time, so `total += amount` is the same read-modify-write race as `count++`. A pool changes who makes the threads. It does not change the rules for shared data. Use a `LongAdder`, or give each task its own subtotal.",
   "from": "conc-03"}
 ],
 "flashcards": [
  {"front": "Does `shutdown()` wait for the tasks to end?", "back": "No. It closes the pool for new tasks and returns directly. The tasks in the queue and the tasks that run go on. Wait with `awaitTermination` or `close()`."},
  {"front": "What does `shutdownNow()` return?", "back": "A `List<Runnable>` with the tasks of the queue that did not start. It also interrupts each thread that runs a task."},
  {"front": "A task that you sent with `submit()` throws. Where does the exception go?", "back": "Into the `Future`. Nothing prints. `get()` throws an `ExecutionException` with the exception as its cause."},
  {"front": "A task that you sent with `execute()` throws. What occurs?", "back": "The worker thread ends, and its `UncaughtExceptionHandler` runs (the default one prints the stack trace). The pool starts a new thread in its place."},
  {"front": "What does `ExecutorService.close()` do (JDK 19 and later)?", "back": "It calls `shutdown()` and then waits, with no timeout, until all tasks ended. If a thread interrupts the wait, it stops the tasks as `shutdownNow()` does, and goes on with the wait."},
  {"front": "Why does a `newFixedThreadPool` that no code closes keep the JVM alive after `main` returns?", "back": "Its worker threads are not daemon threads, and they wait for new tasks without end."}
 ],
 "terms": [
  {"term": "Task", "plain": "A piece of work that you hand over to run, usually a `Runnable` or a `Callable`."},
  {"term": "Platform thread", "plain": "An ordinary Java thread. It wraps one thread of the operating system and has its own stack."},
  {"term": "Thread pool", "plain": "A set of threads, made one time, that take tasks from a queue and run them."},
  {"term": "Executor", "plain": "An object that can run a `Runnable`. It has one method, `execute`."},
  {"term": "ExecutorService", "plain": "An `Executor` that also returns a `Future` for a task and has methods to close it."},
  {"term": "Future", "plain": "An object that holds the result of a task, or its exception, when the task ends."},
  {"term": "Poison pill", "plain": "A marker item in a queue. The worker that takes it ends."},
  {"term": "Daemon thread", "plain": "A thread that the JVM does not wait for at exit. The threads of a fixed pool are not daemon threads."}
 ],
 "explain_back": {
  "prompt": "A teammate asks what `shutdown()`, `awaitTermination()` and `shutdownNow()` each do, and in which order a service with 30 seconds to stop calls them. Explain it.",
  "answer": "`shutdown()` closes the pool for new tasks, lets the tasks in the queue and the tasks that run go on, and returns directly. `awaitTermination(timeout)` is the wait: it blocks until all tasks ended or the time passed, and its return value says which. `shutdownNow()` takes the tasks that wait out of the queue, returns them, and interrupts the tasks that run. With 30 seconds, call `shutdown()`, wait about 20 seconds, then call `shutdownNow()`, log its list, and wait 5 seconds more. Only then close the files and the connections that the tasks use."
 },
 "deeper": {
  "minutes": 8,
  "body": "`ThreadPoolExecutor` is the class behind `newFixedThreadPool`. Its source in JDK 25 has five run states: `RUNNING`, `SHUTDOWN`, `STOP`, `TIDYING` and `TERMINATED`. `shutdown()` moves the pool to `SHUTDOWN`, and `shutdownNow()` moves it to `STOP`. When the queue is empty and the last worker ended, the pool moves to `TIDYING`, runs the method `terminated()`, and then moves to `TERMINATED`.\n\nThe class keeps the state and the number of workers in one `AtomicInteger` with the name `ctl`. The top 3 bits hold the state, and the other 29 bits hold the number of workers. One compare-and-set can then check the state and add a worker in one atomic step. The lab gets the same result with a lock, which is slower and easier to read.\n\nThe documentation of [Executors](https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/concurrent/Executors.html) has one more detail. `newSingleThreadExecutor()` is \"guaranteed not to be reconfigurable to use additional threads\", and `newFixedThreadPool(1)` is not. If your design needs tasks that run one at a time, in order, use `newSingleThreadExecutor()`.\n\nVirtual threads change the first cost of this lesson. [JEP 444](https://openjdk.org/jeps/444) says that virtual threads are cheap and that a program does not pool them. The second cost stays: you still set a limit for the work that runs at the same time. The track on virtual threads covers the two costs."
 },
 "sources": [
  {"title": "ExecutorService (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/concurrent/ExecutorService.html"},
  {"title": "Executors (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/concurrent/Executors.html"},
  {"title": "ThreadPoolExecutor.java (OpenJDK source)", "url": "https://github.com/openjdk/jdk/blob/master/src/java.base/share/classes/java/util/concurrent/ThreadPoolExecutor.java"},
  {"title": "JEP 444: Virtual Threads", "url": "https://openjdk.org/jeps/444"},
  {"title": "Java Concurrency in Practice, Goetz et al., chapters 6 and 7", "url": "https://jcip.net/"}
 ]
}
# the stage: the lesson in seven steps, at the top of the page (brief/gen/exec01_stage.py)
from exec01_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/exec-01.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
