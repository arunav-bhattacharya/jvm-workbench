"""Lesson exec-05, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/exec-05.py

Each number in this lesson comes from a run on the test Mac (Apple M2 Max, 12 cores, macOS 27.0.1,
OpenJDK 25.0.5). The runs are listed in brief/retrofit/exec-05.md.
"""
import json, pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import fig2
from fig2 import Svg, compare, figure

lab = "labs/executors/src"
P = "java/workbench/executors/l05"
K = "kotlin/workbench/executors/l05"
read = lambda p: (ROOT / p).read_text()
demo = lambda name: f"./gradlew :executors:demo -Pmain=workbench.executors.l05.{name}"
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

# ------------------------------------------------------------------ part 1
S0 = body("""Use a `ScheduledExecutorService` for work that runs later, or again and again. It is a pool with three more methods:

@THREE@

- `schedule` runs the task one time, after the delay. Here it drops a table reservation that nobody confirmed.
- `scheduleAtFixedRate` follows a timetable. A heartbeat is due at 0, 30 and 60 seconds, and then each 30 seconds.
- `scheduleWithFixedDelay` waits 5 seconds after the end of each run, and then it starts the next run.

The second argument of the two repeating methods is the initial delay: the wait before the first run.

The two repeating methods count from different points. `ThreeWaysDemo` shows the points. Each run of its tasks takes 40 ms, and the period and the delay are 100 ms. On the test Mac (Apple M2 Max, 12 cores, JDK 25), one run printed:

```text
schedule, after 250 ms:           started at [259] ms
scheduleAtFixedRate, 100 ms:      started at [8, 116, 209, 308, 412] ms
scheduleWithFixedDelay, 100 ms:   started at [8, 162, 310, 466, 613] ms
```

The fixed rate started a run about each 100 ms: the 40 ms of a run are inside the period. The fixed delay started a run about each 150 ms: 40 ms for the run, and then 100 ms of delay. In three runs, the time between two starts was 93 to 108 ms for the fixed rate. For the fixed delay, it was 147 to 160 ms.

No start is exact. In the three runs, a run at the fixed rate started 7 to 18 ms after its due time. The times change with the load of the computer.

Each of the three calls returns a `ScheduledFuture`. Keep it, so that you can cancel the task later. Do not wait on it: in a test on the test Mac, `get(300, MILLISECONDS)` on a repeating task threw `TimeoutException`. A repeating task has no result.

The limit: the scheduler keeps its plans in memory. A restart of the program loses each plan, and each copy of the program runs its own schedule. A job that the business needs, such as the sales report of the day, belongs in a scheduler outside the program.

Next action: run the box below, and calculate the time between two starts in each row.""",
 THREE=pair('''ScheduledExecutorService scheduler = Executors.newScheduledThreadPool(2);

scheduler.schedule(this::dropReservation, 15, TimeUnit.MINUTES);               // one time, after a delay
scheduler.scheduleAtFixedRate(this::sendHeartbeat, 0, 30, TimeUnit.SECONDS);   // by the clock
scheduler.scheduleWithFixedDelay(this::refreshRate, 0, 5, TimeUnit.SECONDS);   // a gap after each run''',
            '''val scheduler = Executors.newScheduledThreadPool(2)

scheduler.schedule(this::dropReservation, 15, TimeUnit.MINUTES)               // one time, after a delay
scheduler.scheduleAtFixedRate(this::sendHeartbeat, 0, 30, TimeUnit.SECONDS)   // by the clock
scheduler.scheduleWithFixedDelay(this::refreshRate, 0, 5, TimeUnit.SECONDS)   // a gap after each run'''))

def points(wide):
    """Two lanes on one scale in ms. A bar is a run of 40 ms, with its start time above it."""
    label = ("Timeline with two lanes, with runs of 40 milliseconds. Fixed rate: runs start at 8, 116, 209, 308 and 412 milliseconds, and the period of "
             "100 milliseconds goes from a start to the next start. Fixed delay: runs start at 8, 162, 310, 466 and 613 milliseconds, and the "
             "delay of 100 milliseconds goes from the end of a run to the next start.")
    W, k, x0 = (700, 1.02, 14) if wide else (340, 0.485, 8)
    s = Svg(W, 258, label)
    X = lambda t: x0 + t * k
    for g, (name, starts, a, b, words) in enumerate((
            ("Fixed rate", (8, 116, 209, 308, 412), 209, 308, "100 ms, start to start"),
            ("Fixed delay", (8, 162, 310, 466, 613), 202, 310, "100 ms, end to start"))):
        y = g * 118
        s.text(X(0), y + 16, name, "lbl", "start")
        for t in starts:
            s.text(X(t + 20), y + 38, str(t), "cap sm mute")
            s.rect(X(t), y + 44, 40 * k, 26, "bar mint", rx=3)
        s.rect(X(a), y + 76, (b - a) * k, 9, "bar acc" if g else "bar stone", rx=2)
        s.text(X((a + b) / 2), y + 101, words, "lbl" if g else "cap")
    s.line(X(0), 228, X(660), 228, "axis")
    for t in (0, 200, 400, 600):
        s.line(X(t), 225, X(t), 231, "axis")
        s.text(X(t) if t else X(0), 246, f"{t} ms" if t else "0", "cap sm mute", "middle" if t else "start")
    return s.svg()

FIG0 = figure("The fixed rate counts from start to start, and the fixed delay counts from the end of a run",
              "Each bar is one run of 40 ms, and the number above it is its start in ms. The strip under a lane is the 100 ms of the setting.",
              points(True), points(False),
              "One run of `ThreeWaysDemo` on the test Mac. In three runs, two starts were 93 to 108 ms apart for the fixed rate, and 147 to 160 ms for the fixed delay.")

# ------------------------------------------------------------------ part 2 (the video is here)
S1 = """After a slow run, the fixed rate starts the late runs directly one after the other, until it is on its timetable again. The fixed delay moves each later run.

Picture a cleaner in a restaurant, with one of two instructions. By the clock: start a round at 6:00, 6:10 and 6:20. Or rest: after each round, rest ten minutes. One evening, a round takes 25 minutes.

Take one case first. The period is 100 ms, run 2 takes 250 ms, and each other run takes 10 ms. `Schedules.startTimes`, the model of the lab, counts with no clock. It gives these start times:

```text
fixed rate:   0, 100, 350, 360, 400, 500, 600
fixed delay:  0, 110, 460, 570, 680, 790, 900
```

With the fixed rate, run 2 ends at 350. Run 3 was due at 200, so it starts when run 2 ends. Run 4 was due at 300, so it starts when run 3 ends, at 360. Run 5 is due at 400, and the timetable is correct again.

The fixed delay has no timetable. Run 3 starts 100 ms after the end of run 2, at 460.

`RateVsDelayDemo` runs the fixed rate on a real clock. On the test Mac, one run printed:

```text
scheduleAtFixedRate, 100 ms
run 1 started at    8 ms, took  10 ms
run 2 started at  112 ms, took 250 ms
run 3 started at  368 ms, took  10 ms
run 4 started at  383 ms, took  10 ms
run 5 started at  410 ms, took  10 ms
run 6 started at  518 ms, took  10 ms
run 7 started at  616 ms, took  10 ms
```

Runs 3 and 4 started 15 ms apart. In three runs, run 5 started at 409 to 415 ms: near its due time again. With `-Pargs=delay`, run 3 started at 487 to 497 ms, and run 7 at 955 to 980 ms.

Why? The executor puts a repeating task back into its queue only when a run returns, with a new due time. The JDK source shows the two rules:

- Fixed rate: the new due time is the old due time plus the period.
- Fixed delay: the new due time is the time now plus the delay.

A due time in the past means: run when a thread is free.

The same rule keeps one task from two runs at the same time. In a test on the test Mac, a scheduler with 4 threads ran a task of 250 ms at a rate of 100 ms. The runs started at 0, 253, 510, 769 and 1,026 ms, one at a time.

Choose the fixed rate when the time is the point, as for a heartbeat. Choose the fixed delay when the task calls a service that can become slow.

Next action: run the box below, and compare the start times with the two rows of the model."""

RATE = (8, 112, 368, 383, 410, 518, 616)
DELAY = (9, 129, 497, 619, 737, 857, 980)
def fig_slow(wide):
    label = ("Timeline with two rows of runs, from 0 to 1,000 milliseconds. Fixed rate: run 2 takes 250 milliseconds, from 112 to 362. "
             "Runs 3 and 4 start directly after it, at 368 and 383 milliseconds, and run 5 starts at 410. "
             "Fixed delay: run 2 goes from 129 to 379, run 3 starts 100 milliseconds later, at 497, and run 7 starts at 980.")
    if wide:
        s = Svg(700, 180, label)
        x0, k, rows, h = 100, 0.55, (10, 78), 26
        names, notes = ("Fixed rate", "Fixed delay"), ("runs 3 and 4: 15 ms apart", "run 3: 100 ms after the end of run 2")
        slow, note_x = "run 2: 250 ms", (100 + 0.55 * 400, 100 + 0.55 * 560)
    else:
        s = Svg(340, 196, label)
        x0, k, rows, h = 10, 0.29, (26, 104), 22
        names, notes = ("Fixed rate", "Fixed delay"), ("runs 3 and 4: 15 ms apart", "run 3: 100 ms after run 2")
        slow, note_x = "run 2", (10 + 0.29 * 400, 10 + 0.29 * 520)
    x = lambda ms: x0 + k * ms
    base = rows[1] + h + (34 if wide else 30)
    s.line(x(0), base, x(1000), base, "axis")
    for t, txt in ((0, "0 ms"), (500, "500 ms"), (1000, "1,000 ms")):
        s.line(x(t), base, x(t), base + 5, "axis")
        s.text(max(x(t), 22), base + 19, txt, "cap sm mute")
    for y in rows:                      # the timetable: one thin line each 100 ms, only in the band of a row
        for t in range(0, 1001, 100):
            s.line(x(t), y - 5, x(t), y + h + 5, "axis")
    for r, (name, starts, y) in enumerate(zip(names, (RATE, DELAY), rows)):
        if wide:
            s.text(10, y + 17, name, "lbl", "start")
        else:
            s.text(10, y - 8, name, "lbl", "start")
        for n, st in enumerate(starts, 1):
            if n == 2:
                s.rect(x(st), y, 250 * k, h, "bar stone", rx=3)
                s.text(x(st) + 125 * k, y + h / 2 + 4.5, slow, "lbl")
            elif r == 0 and n == 3:
                s.rect(x(st), y, (starts[3] + 10 - st) * k, h, "bar acc", rx=2)   # runs 3 and 4, directly one after the other
            elif not (r == 0 and n == 4):
                s.rect(x(st), y, max(10 * k, 3), h, "bar sky", rx=2)
        s.text(note_x[r], y + h + 21, notes[r], "cap mute" if wide else "cap sm mute")
    return s.svg()

FIG1 = figure("After the slow run, the fixed rate started runs 3 and 4 only 15 ms apart, and the fixed delay waited 100 ms",
              "Each block is one run, at its measured start time. The thin lines are the timetable of the fixed rate: one line each 100 ms.",
              fig_slow(True), fig_slow(False),
              "One run of `RateVsDelayDemo` in each mode on the test Mac. Run 2 takes 250 ms, and each other run takes 10 ms.")

# ------------------------------------------------------------------ part 3
S2 = body("""Put a `try` and a `catch` in each repeating task. If one run throws, the scheduler never runs the task again, and it prints nothing.

The API page of `ScheduledExecutorService` gives the rule. A repeating task runs until you cancel it, until the executor ends, or until one run throws an exception. Then, in the words of the page, "Subsequent executions are suppressed."

The cause is the rule for the queue. The task goes back into the queue only when a run returns in the normal way. A run that throws leaves its exception in the `ScheduledFuture`, and the task does not go back.

`SilentDeathDemo` runs a health check each 100 ms. The check asks if the program can reach the bank, and its third run throws. After one second, the demo reads the `ScheduledFuture`. On the test Mac, three runs printed the same lines:

```text
health check 1
health check 2
health check 3
after 1 s: runs=3 isDone=true
get() threw ExecutionException, cause: java.lang.IllegalStateException: bank did not answer
```

Ten periods passed, and three checks ran. The scheduler wrote no log line, and it did not retry. It also did not stop. In a test on the test Mac, a second task on the same scheduler ran 7 times in the next 300 ms. That is why nobody sees the failure. Only `get()` shows the exception, and almost nobody calls `get()` on a repeating task.

The fix is a `catch` in the task, so that no exception gets to the scheduler:

@SAFE@

With `-Pargs=safe`, the demo has this `catch`. Run 3 printed `caught and logged: bank did not answer`, and the checks went on. After one second, three runs showed 10 or 11 checks and `isDone=false`.

Catch `RuntimeException`, or `Exception` if the task calls code with checked exceptions. Do not catch `Throwable`: an `Error` such as `OutOfMemoryError` says that the JVM has a problem. In a test, an `Error` in run 2 also ended the schedule, with `isDone=true`.

Make a second check on the health page of the service: report `future.isDone()`. For a task that must run with no end, done means dead.

Next action: run the box below, and count the health checks before the line `after 1 s`.""",
 SAFE=pair('''scheduler.scheduleWithFixedDelay(() -> {
    try {
        refreshRate();
    } catch (RuntimeException e) {
        log.warn("rate refresh failed, the old rate stays", e);   // report it, and keep the schedule
    }
}, 0, 5, TimeUnit.SECONDS);''', '''scheduler.scheduleWithFixedDelay({
    try {
        refreshRate()
    } catch (e: RuntimeException) {
        log.warn("rate refresh failed, the old rate stays", e)    // report it, and keep the schedule
    }
}, 0, 5, TimeUnit.SECONDS)'''))

def third_run(safe):
    """The same three stages after the exception of run 3."""
    cards = (("run 3 throws", "bank did not answer", "peach"),
             ("the catch logs it", "isDone=false", "mint") if safe else ("the ScheduledFuture keeps it", "isDone=true", "lilac"),
             ("back into the queue", "11 runs in 1 s", "mint") if safe else ("no next run", "3 runs in 1 s", "acc"))
    def draw(s, x, y):
        for i, (t, sub, hue) in enumerate(cards):
            s.card(x + 30, y + 2 + i * 80, 260, 48, t, hue, sub=sub)
            if i:
                s.line(x + 160, y + i * 80 - 26, x + 160, y + i * 80 - 4, "ln", True)
    return draw

aria2 = ("Two panels with the same three stages. Left, no catch: run 3 throws, the ScheduledFuture keeps the exception, and there is no next run. "
         "After 1 second the task had 3 runs, and isDone is true. Right, a catch in the task: run 3 throws, the catch logs the exception, and "
         "the task goes back into the queue. After 1 second it had 11 runs, and isDone is false.")
THIRD = ("No catch", third_run(False)), ("A catch in the task", third_run(True))
FIG2 = figure("A run that throws does not go back into the queue, so the schedule ends and nothing prints",
              "What occurs after the exception in run 3 of the health check. The period is 100 ms.",
              compare(aria2, 214, *THIRD), compare(aria2, 214, *THIRD, wide=False),
              "`SilentDeathDemo` on the test Mac. With no `catch`: 3 runs in three runs of three. With `safe`: 11, 10 and 10 runs.")

# ------------------------------------------------------------------ part 4
S3 = """Give slow work its own scheduler. A scheduler has a fixed number of threads, and a task that takes long holds one of them.

`Executors.newScheduledThreadPool(n)` returns a `ScheduledThreadPoolExecutor`. This class is a `ThreadPoolExecutor` with a delay queue. A delay queue keeps its tasks in the order of the due times, and it gives out a task only when the task is due. The queue has no limit, so the pool never starts a thread above its core size. In a test on the test Mac, a scheduler with a core size of 1 and a maximum of 10 got 5 tasks that wait. It had 1 thread, and 4 tasks were in the queue.

What does one thread mean for two tasks? `SharedThreadDemo` puts two tasks on one scheduler. A heartbeat runs at a fixed rate of 100 ms. One report starts at 150 ms, and it takes 450 ms. With one thread, one run on the test Mac printed:

```text
report:     from 167 to 627 ms
threads:    1
heartbeats: [9, 118, 636, 636, 636, 636, 636, 718, 818, 916] ms
longest time with no heartbeat: 518 ms
```

No heartbeat ran while the report ran: the one thread was busy. Then five heartbeats ran at 636 ms. Four of them were late, and the fifth was due at 600 ms. This is the catch-up of the fixed rate. The bank got no signal for 518 ms, and then five signals in one millisecond. In three runs, the longest gap was 507 to 518 ms.

With `-Pargs=2`, the scheduler has two threads, and the report holds only one:

```text
report:     from 169 to 624 ms
threads:    2
heartbeats: [8, 111, 214, 314, 413, 510, 613, 713, 813, 914] ms
longest time with no heartbeat: 103 ms
```

In three runs, the longest gap was 103 to 108 ms.

A second thread has two limits:

- It helps for one slow task. Two slow tasks hold two threads, and the heartbeat is late again.
- It does not let one task run two times at the same moment. A heartbeat that takes longer than its period is late with each number of threads.

So keep the work where time is the point on its own scheduler, away from the work that can become slow.

Next action: run the box below with one thread and with two threads, and compare the last line."""

def beats(wide):
    """Two groups on one scale in ms: the report as a bar, and each heartbeat as a short mark under it."""
    label = ("Timeline with two groups. One thread: the report runs from 167 to 627 milliseconds. Heartbeats run at 9 and 118 milliseconds, then none "
             "for 518 milliseconds, then five at 636, and then at 718, 818 and 916. Two threads: the report runs from 169 to 624 milliseconds, "
             "and ten heartbeats run about 100 milliseconds apart, from 8 to 914.")
    W, k, x0 = (700, 0.72, 16) if wide else (340, 0.335, 10)
    s = Svg(W, 284, label)
    X = lambda t: x0 + t * k
    for g, (name, a, b, marks) in enumerate((("One thread", 167, 627, (9, 118, 636, 718, 818, 916)),
                                             ("Two threads", 169, 624, (8, 111, 214, 314, 413, 510, 613, 713, 813, 914)))):
        y = g * 134
        s.text(X(0), y + 16, name, "lbl", "start")
        s.card(X(a), y + 26, (b - a) * k, 28, "report", "stone")
        for t in marks:
            five = t == 636
            s.rect(X(t), y + 62, 10 if five else 5, 30, "bar acc" if five else "bar mint", rx=2)
        if not g:
            s.text(X(377), y + 82, "518 ms with no heartbeat" if wide else "518 ms with none", "cap" if wide else "cap sm")
            s.text(X(636) + 5, y + 110, "five at 636 ms", "lbl")
    s.line(X(0), 250, X(930), 250, "axis")
    for t in (0, 300, 600, 900):
        s.line(X(t), 247, X(t), 253, "axis")
        s.text(X(t), 268, f"{t} ms" if t else "0", "cap sm mute", "middle" if t else "start")
    return s.svg()

FIG3 = figure("On one thread, no heartbeat ran during the report, and then five ran at the same time",
              "The long bar is the report of 450 ms, and each short mark is a heartbeat. A heartbeat is due each 100 ms.",
              beats(True), beats(False),
              "One run of `SharedThreadDemo` for each group, on the test Mac. Three runs gave a longest gap of 507 to 518 ms with one thread, and 103 to 108 ms with two threads.")

# ------------------------------------------------------------------ part 5
S4 = """Keep the `ScheduledFuture` of each repeating task, and call `cancel(false)` to stop that task. Call `shutdown()` to stop the scheduler.

`cancel(false)` lets a run that is in progress end its work, and no later run starts. In a test on the test Mac, `cancel(false)` came in the middle of run 1. Run 1 ended, run 2 never started, and `isCancelled()` was `true`.

A task that you cancel stays in the queue until its due time. `StopScheduleDemo` schedules the end of a reservation in 15 minutes, and cancels it at once. Then it does the same with `setRemoveOnCancelPolicy(true)`. After that, it stops two schedulers, one with `shutdown()` and one with `shutdownNow()`. Each has a repeating task of 100 ms and a one-time task that is due at 300 ms. On the test Mac, one run printed:

```text
cancel, removeOnCancel=false: tasks in the queue = 1
cancel, removeOnCancel=true: tasks in the queue = 0
shutdown() at 150 ms
  repeating task: 2 runs before, 0 runs after
  one-time task, due at 300 ms: ran at 304 ms
  awaitTermination returned true at 304 ms
shutdownNow() at 150 ms: it returned 2 tasks
  repeating task: 2 runs before, 0 runs after
  one-time task, due at 300 ms: did not run
  awaitTermination returned true at 157 ms
```

The first two lines matter when you schedule and cancel many tasks, for example one time limit for each request. With the default, each cancelled task holds memory until its due time. With the policy, `cancel` removes it.

The two halves below show the difference between the two ways to stop:

- After `shutdown()`, a repeating task has no more runs. A one-time task that waits still runs at its due time, and the scheduler ends only then.
- After `shutdownNow()`, no task runs. The call returns the tasks that waited.

So `close()` can take long. In a test on the test Mac, `close()` on a scheduler with a one-time task of 500 ms returned after 515 ms. With a reservation of 15 minutes in the queue, `close()` waits for those minutes.

Two methods of `ScheduledThreadPoolExecutor` change these defaults: `setExecuteExistingDelayedTasksAfterShutdownPolicy` and `setContinueExistingPeriodicTasksAfterShutdownPolicy`. The demo does not call them.

Next action: run the box below, and find the time at which each scheduler ended."""

def stopped(now):
    """The two tasks and the scheduler on one scale in ms. now: shutdownNow() in place of shutdown()."""
    def draw(s, x, y):
        X = lambda t: x + 76 + t * 0.72
        for i, lane in enumerate(("repeating", "one-time", "scheduler")):
            s.text(x, y + 41 + i * 38, lane, "cap", "start")
            s.line(X(0), y + 52 + i * 38, X(335), y + 52 + i * 38, "axis")
        for t in (0, 100, 200, 300):
            s.rect(X(t), y + 24, 10, 26, "bar mint" if t < 150 else "ghost", rx=2)
            s.text(X(t) + (4 if t else 0), y + 146, str(t) if t else "0", "cap sm mute")
        s.rect(X(300 if now else 304), y + 62, 10, 26, "ghost" if now else "bar acc", rx=2)
        s.text(X(300) - 8, y + 80, "never runs" if now else "runs at 304", "cap", "end")
        s.rect(X(0), y + 100, (157 if now else 304) * 0.72, 26, "bar stone", rx=3)
        s.text(X(0) + 50, y + 118, "ends at 157" if now else "ends at 304", "cap")
        s.line(X(150), y + 16, X(150), y + 128, "ln")
        s.text(X(150), y + 11, "stop at 150", "cap sm")
    return draw

aria4 = ("Two panels on one scale in milliseconds, with a stop at 150. In the two panels, the repeating task ran at 0 and at 100, and then no more. After "
         "shutdown(), the one-time task still runs at 304, and the scheduler ends then. After shutdownNow(), the one-time task never runs, and the scheduler ends at 157.")
FIG4 = figure("After `shutdown()`, a one-time task that waits still runs at its due time",
              "Time in milliseconds. Each small bar is one run, and a dashed bar is a run that did not occur.",
              compare(aria4, 154, ("shutdown()", stopped(False)), ("shutdownNow()", stopped(True))),
              compare(aria4, 154, ("shutdown()", stopped(False)), ("shutdownNow()", stopped(True)), wide=False),
              "One run of `StopScheduleDemo` on the test Mac. In three runs, the one-time task ran at 304 to 312 ms. The starts of the repeating task are the times of its setting.")

# ------------------------------------------------------------------ the record
SAFE_J = '''Runnable check = () -> {
    int n = runs.incrementAndGet();
    System.out.println("health check " + n);
    if (n == 3) throw new IllegalStateException("bank did not answer");
};
Runnable task = () -> {
    try {
        check.run();
    } catch (RuntimeException e) {
        System.out.println("  caught and logged: " + e.getMessage());
    }
};
ScheduledFuture<?> f = scheduler.scheduleAtFixedRate(task, 0, 100, TimeUnit.MILLISECONDS);'''
SAFE_K = '''val check = Runnable {
    val n = runs.incrementAndGet()
    println("health check $n")
    if (n == 3) throw IllegalStateException("bank did not answer")
}
val task = Runnable {
    try {
        check.run()
    } catch (e: RuntimeException) {
        println("  caught and logged: ${e.message}")
    }
}
val f = scheduler.scheduleAtFixedRate(task, 0, 100, TimeUnit.MILLISECONDS)'''

L = {
 "id": "exec-05",
 "format": 2,
 "title": "Scheduled executors: fixed rate vs fixed delay",
 "minutes": 60,
 "goal": "By the end, you can choose between `schedule`, a fixed rate and a fixed delay, and predict the start of each run. You can keep a repeating task alive when one run throws.",
 "before": [
  {"id": "exec-02", "idea": "A `ThreadPoolExecutor` with a queue that has no limit never starts a thread above its core size."},
  {"id": "exec-04", "idea": "A `Future` keeps the exception of its task until `get()`, and `cancel(false)` lets a task that runs end its work."}
 ],
 "warmup": {
  "q": "A health check runs with `scheduleAtFixedRate(check, 0, 100, MILLISECONDS)`. Its third run throws an `IllegalStateException`, and no code catches it. How many times does the check run in the first second?",
  "options": ["About 10 times: the scheduler logs the exception and goes on",
              "About 10 times: a new thread takes the place of the dead thread",
              "3 times, and nothing is printed",
              "3 times, and then the scheduler shuts down"],
  "answer": 2,
  "why": "On the test Mac, `SilentDeathDemo` printed 3 health checks in one second, in three runs of three. The scheduler runs a repeating task again only when a run returns in the normal way. The exception stays in the `ScheduledFuture`, and nothing prints it. The scheduler itself runs on."
 },
 "sections": [
  {"h": "Three calls for later: one time, a fixed rate, a fixed delay", "body": S0, "figure": FIG0,
   "refs": [{"title": "ScheduledExecutorService (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/concurrent/ScheduledExecutorService.html", "kind": "docs"}],
   "try": {"title": "Find the point where each method counts", "minutes": 3,
    "steps": ["Each run in `ThreeWaysDemo` takes 40 ms. Write the five start times that you expect for the two repeating tasks.",
              "Run the command of the box from the `labs` folder.",
              "Calculate the time between two starts in each row."],
    "code": jv("ThreeWaysDemo"),
    "expect": "The fixed rate starts a run about each 100 ms, and the fixed delay about each 150 ms. On the test Mac, three runs gave 93 to 108 ms and 147 to 160 ms. The one-time task started at 258 to 260 ms. Your times will be different by some milliseconds."}},
  {"h": "One slow run: the fixed rate catches up, and the fixed delay moves", "body": S1, "figure": FIG1,
   "try": {"title": "See one slow run", "minutes": 4,
    "steps": ["Run `RateVsDelayDemo` with the command of the box, and compare the start times with the first row of the model.",
              "Write the time at which you expect run 3 with a fixed delay.",
              "Add `-Pargs=delay` to the command, and run it again."],
    "code": jv("RateVsDelayDemo"),
    "expect": "With the fixed rate, runs 3 and 4 start directly after the slow run, and run 5 is near 400 ms again. On the test Mac, runs 3 and 4 were 13 to 15 ms apart. With the fixed delay, run 3 starts about 100 ms after the end of run 2: 487 to 497 ms in three runs. Each start is some milliseconds later than in the model."}},
  {"h": "A run that throws ends the schedule, and nothing prints", "body": S2, "figure": FIG2,
   "try": {"title": "Stop a schedule, then save it", "minutes": 3,
    "steps": ["Run `SilentDeathDemo` with the command of the box, and count the health checks.",
              "Write the number of checks that you expect with a `catch` in the task.",
              "Add `-Pargs=safe` to the command, and run it again."],
    "code": jv("SilentDeathDemo"),
    "expect": "The first run prints three health checks, then `isDone=true`, and then the exception that `get()` shows. With `safe`, run 3 prints `caught and logged: bank did not answer`, and the checks go on to 10 or 11, with `isDone=false`. The test Mac gave 3 checks in three runs, and then 11, 10 and 10."}},
  {"h": "One thread: a slow task makes each other task late", "body": S3, "figure": FIG3,
   "refs": [{"title": "ScheduledThreadPoolExecutor (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/concurrent/ScheduledThreadPoolExecutor.html", "kind": "docs"}],
   "try": {"title": "Share one thread", "minutes": 3,
    "steps": ["Run `SharedThreadDemo` with the command of the box, and count the heartbeats that have the same time.",
              "Add `-Pargs=2` to the command, and run it again.",
              "Compare the line `longest time with no heartbeat` of the two runs."],
    "code": jv("SharedThreadDemo"),
    "expect": "With one thread, no heartbeat runs during the report, and then five heartbeats run at the same time. On the test Mac, the longest gap was 507 to 518 ms. With two threads, the heartbeats stay about 100 ms apart: 103 to 108 ms."}},
  {"h": "Stop a schedule: cancel one task, or shut down the scheduler", "body": S4, "figure": FIG4,
   "try": {"title": "Stop a scheduler in two ways", "minutes": 3,
    "steps": ["Read `StopScheduleDemo`. Write if the one-time task runs after `shutdown()`, and if it runs after `shutdownNow()`.",
              "Run the command of the box from the `labs` folder.",
              "Compare the two `awaitTermination` lines."],
    "code": jv("StopScheduleDemo"),
    "expect": "After `shutdown()` at 150 ms, the one-time task still runs at about 300 ms, and the scheduler ends then. After `shutdownNow()`, the call returns 2 tasks, and the scheduler ends at once. On the test Mac, three runs gave 304 to 312 ms and 152 to 157 ms."}}
 ],
 "analogy": "A restaurant has a cleaner for the tables. The manager gives one of two instructions: start a round at 6:00, 6:10 and 6:20 by the clock, or rest ten minutes after each round. On a quiet evening, the two look the same. Then a pot of soup falls, and one round takes 25 minutes. The cleaner by the clock does the late rounds one directly after the other, and the cleaner who rests moves each later round. The picture breaks at help: a manager can send a second cleaner, and a scheduler never runs one task two times at the same moment.",
 "in_your_world": "You meet a scheduler in each service that keeps a value fresh in memory: an exchange rate, a feature flag, an access token. You also meet it in heartbeats and in jobs that write metrics. Spring has the same two words: `@Scheduled(fixedRate = ...)` and `@Scheduled(fixedDelay = ...)`. A scheduler in the program is correct for this kind of work. A job that the business needs one time each night belongs outside the program. A restart loses the plan, and each copy of the service runs the job.",
 "mistake": "The usual mistake is a repeating task with no `catch`. It works for weeks. Then the service that it calls has a short outage, one run throws, and the task never runs again. No log line shows it, and the first sign is a value that is hours old. Search for `scheduleAtFixedRate` and `scheduleWithFixedDelay`, and put the body of each task in a `try` with a `catch` that writes a log line.",
 "compare": {
  "title": "A task that keeps its schedule, in Java and Kotlin",
  "java": {"title": "SilentDeathDemo.java (the task with a catch)", "src": SAFE_J + "\n"},
  "kotlin": {"title": "SilentDeathDemo.kt (the task with a catch)", "src": SAFE_K + "\n"},
  "note": "The two versions ran on the test Mac, and each showed 10 or 11 checks in a second with `isDone=false`. The rule of the scheduler is the same from the two languages. In Kotlin, the task is not the last parameter of `scheduleAtFixedRate`. So write the lambda in the parentheses, or give it a name first with `Runnable { ... }`, as the demo does. Kotlin has no checked exceptions, so the compiler never asks for the `try`. The task needs it all the same."
 },
 "worked": {
  "title": "Why did the exchange rate stop?",
  "steps": [
   {"say": "The dollar prices of the shop come from an exchange rate that is six hours old. The logs show no error. This is the task that keeps the rate fresh. Find the bug before you read on.",
    "code": "scheduler.scheduleAtFixedRate(\n        () -> rate = rateService.eurToUsd(),   // throws when the rate service has an error\n        0, 30, TimeUnit.SECONDS);", "lang": "java",
    "alt_lang": "kotlin", "alt_code": "scheduler.scheduleAtFixedRate(\n    { rate = rateService.eurToUsd() },         // throws when the rate service has an error\n    0, 30, TimeUnit.SECONDS)"},
   {"say": "Six hours ago, the rate service had a short outage, and `eurToUsd()` threw. The exception went into the `ScheduledFuture`, and the code did not keep that object. The scheduler never ran the task again. The fixed rate is a second, smaller problem: after a slow answer, the late runs start one directly after the other.",
    "code": "", "lang": ""},
   {"say": "Catch in the task, keep the old rate, and count the failure. Change to a fixed delay, so that a slow rate service gets no burst of late calls. `FxRateRefresher` of the lab has this form. Its test with two failures in sequence passes: the rate after the failures is the new rate.",
    "code": "ScheduledFuture<?> refresher = scheduler.scheduleWithFixedDelay(() -> {\n    try {\n        rate = rateService.eurToUsd();               // 1. fetch\n        lastSuccess = Instant.now();\n    } catch (RuntimeException e) {\n        failures.increment();                        // 2. count it\n        log.warn(\"rate refresh failed, the rate stays {}\", rate, e);   // 3. keep the old rate\n    }\n}, 0, 30, TimeUnit.SECONDS);", "lang": "java",
    "alt_lang": "kotlin", "alt_code": "val refresher = scheduler.scheduleWithFixedDelay({\n    try {\n        rate = rateService.eurToUsd()                // 1. fetch\n        lastSuccess = Instant.now()\n    } catch (e: RuntimeException) {\n        failures.increment()                         // 2. count it\n        log.warn(\"rate refresh failed, the rate stays {}\", rate, e)    // 3. keep the old rate\n    }\n}, 0, 30, TimeUnit.SECONDS)"},
   {"say": "Make the next failure visible. A health check reports if the schedule is alive, and how old the rate is. Then six hours with no sign become one alert after five minutes.",
    "code": "boolean healthy = !refresher.isDone()\n        && Duration.between(lastSuccess, Instant.now()).toMinutes() < 5;", "lang": "java",
    "alt_lang": "kotlin", "alt_code": "val healthy = !refresher.isDone &&\n    Duration.between(lastSuccess, Instant.now()).toMinutes() < 5"}
  ]
 },
 "lab": {
  "title": "Model the timetable, then build a refresher that stays alive",
  "minutes": 15,
  "files": [f"{lab}/main/{P}/Schedules.java", f"{lab}/main/{P}/SafeTask.java", f"{lab}/main/{P}/FxRateRefresher.java"],
  "run": "./gradlew :executors:test --tests 'workbench.executors.l05.*'",
  "steps": [
   "Run the tests, and read the messages. On the test Mac, all eight tests failed before the work.",
   "Write `Schedules.startTimes`. Keep the end time of the run before in a variable.",
   "Write `SafeTask.wrap`: run the task in a `try`, and give a `RuntimeException` to `onError`.",
   "Write `FxRateRefresher`. `start()` calls `scheduleWithFixedDelay` with a `SafeTask`, and `close()` cancels the `ScheduledFuture`.",
   "Run the tests three times, and write the result of each run."
  ],
  "hints": [
   "In the model, the first run starts at `initialDelay`. With a fixed rate, a later run starts at its due time or at the end of the run before, the later of the two. With a fixed delay, it starts at that end plus the period.",
   "Many threads read `current()` while the scheduler thread writes the rate. Keep the rate in an `AtomicReference<BigDecimal>`, so that each reader sees the new rate.",
   "`close()` must not shut down the scheduler: the caller owns it. Cancel your own `ScheduledFuture` with `cancel(false)`."
  ],
  "done_when": "All eight tests in `SchedulingTest` pass in three runs in sequence."
 },
 "drill": {
  "title": "A refresher that cannot stop with no sign",
  "minutes": 4,
  "prompt": "Close this page. Write the code that loads a value into memory each 10 seconds, counted from the end of each load. It keeps the old value when a load throws, it writes a log line, and you can stop it later. Then compare your code with the answer.",
  "answer": {"lang": "java", "title": "Refresh.java", "src": "ScheduledExecutorService scheduler = Executors.newSingleThreadScheduledExecutor();\nAtomicReference<Limits> limits = new AtomicReference<>();\n\nScheduledFuture<?> refresh = scheduler.scheduleWithFixedDelay(() -> {\n    try {\n        limits.set(loadLimits());                     // a new value only after a success\n    } catch (RuntimeException e) {\n        log.warn(\"limit refresh failed, the old value stays\", e);\n    }\n}, 0, 10, TimeUnit.SECONDS);\n\n// to stop it\nrefresh.cancel(false);\nscheduler.shutdown();",
   "alt": {"lang": "kotlin", "title": "Refresh.kt", "src": "val scheduler = Executors.newSingleThreadScheduledExecutor()\nval limits = AtomicReference<Limits>()\n\nval refresh = scheduler.scheduleWithFixedDelay({\n    try {\n        limits.set(loadLimits())                      // a new value only after a success\n    } catch (e: RuntimeException) {\n        log.warn(\"limit refresh failed, the old value stays\", e)\n    }\n}, 0, 10, TimeUnit.SECONDS)\n\n// to stop it\nrefresh.cancel(false)\nscheduler.shutdown()"}}
 },
 "recap": [
  "`schedule` runs a task one time. A fixed rate counts from a timetable, and a fixed delay counts from the end of each run.",
  "After a slow run, the fixed rate starts the late runs one directly after the other, and the fixed delay moves each later run.",
  "If one run of a repeating task throws, the task never runs again, and nothing prints. Catch `RuntimeException` in the task.",
  "A scheduler has a fixed number of threads. A slow task on its one thread makes each other task late.",
  "`cancel(false)` stops one task. After `shutdown()`, a one-time task that waits still runs at its due time."
 ],
 "quiz": [
  {"q": "A task runs with `scheduleAtFixedRate(task, 0, 1, SECONDS)`, and each run takes 3 seconds. The scheduler has 4 threads. What occurs?",
   "options": ["Three runs are in progress at each moment, on three threads",
               "Each run starts when the run before ends",
               "The scheduler skips the late runs and waits for the next full second",
               "The scheduler throws `RejectedExecutionException`"],
   "answer": 1,
   "why": "One repeating task never has two runs at the same time. Each run is late when the run before ends, so it starts at once. In a test on the test Mac, a task of 250 ms ran at a rate of 100 ms on 4 threads. Its runs started at 0, 253, 510 and 769 ms."},
  {"q": "`scheduleWithFixedDelay(task, 0, 10, SECONDS)` runs a task that takes 2 seconds each time. When do the first three runs start?",
   "options": ["At 0, 10 and 20 seconds", "At 0, 2 and 12 seconds", "At 0, 8 and 16 seconds", "At 0, 12 and 24 seconds"],
   "answer": 3,
   "why": "The delay counts from the end of each run. Run 1 ends at 2 seconds, so run 2 starts at 12 and ends at 14, and run 3 starts at 24. The model of the lab gives the same times. A fixed rate gives 0, 10 and 20."},
  {"q": "A task that loads a value into memory each minute throws a `NullPointerException` in run 40, and no code catches it. What do you see?",
   "options": ["No more runs, no log line, and `isDone()` is `true`",
               "A log line with the exception, and run 41 one minute later",
               "A new thread in the scheduler, and the task goes on with run 41",
               "A scheduler that is shut down, with all its tasks"],
   "answer": 0,
   "why": "The scheduler does not run the task again, and the exception stays in the `ScheduledFuture`. In `SilentDeathDemo`, the check ran 3 times in a second and `isDone` was `true`. The other tasks of the scheduler run on, so nothing looks wrong."},
  {"q": "A scheduler with one thread sends a heartbeat each 30 seconds, and runs a report that takes 2 minutes. The bank reports that heartbeats are absent. What is the correct change?",
   "options": ["Set the maximum pool size of the scheduler to 4",
               "Change the heartbeat to a fixed delay",
               "Give the report its own scheduler",
               "Put a `try` and a `catch` around the heartbeat"],
   "answer": 2,
   "why": "With one thread, the heartbeat cannot run while the report runs. In `SharedThreadDemo`, a report of 450 ms stopped the heartbeat for 507 to 518 ms. The maximum pool size has no effect on a scheduler: its queue has no limit, so it stays at its core size."},
  {"q": "A repeating task is in the middle of a run. You call `cancel(false)` on its `ScheduledFuture`. What occurs?",
   "options": ["The run gets an interrupt, and no later run starts",
               "The run ends its work, and no later run starts",
               "Nothing: `cancel(false)` is only for a task that did not start",
               "The run ends its work, and the schedule goes on after it"],
   "answer": 1,
   "why": "`cancel(false)` sends no interrupt, so the run ends its work. The `Future` is cancelled, so the scheduler does not put the task back into its queue. In a test on the test Mac, run 1 ended and run 2 never started. `cancel(true)` also interrupts the run.",
   "from": "exec-04"}
 ],
 "flashcards": [
  {"front": "Fixed rate and fixed delay: from which point does each count?", "back": "Fixed rate: from a timetable (initial delay + n x period). Fixed delay: from the end of the run before."},
  {"front": "A repeating task throws one time, and no code catches it. What occurs to the later runs?", "back": "They never run. Nothing is printed, and the exception stays in the `ScheduledFuture`."},
  {"front": "Can two runs of one repeating task run at the same time?", "back": "No. A late run waits for the end of the run before, with each number of threads."},
  {"front": "Why does the maximum pool size have no effect on a `ScheduledThreadPoolExecutor`?", "back": "Its queue has no limit, so the pool never starts a thread above its core size."},
  {"front": "What runs after `shutdown()` of a scheduler?", "back": "A one-time task that waits still runs at its due time. A repeating task has no more runs."},
  {"front": "After a slow run, what does a fixed rate do?", "back": "It starts the late runs one directly after the other, until it is on its timetable again."}
 ],
 "terms": [
  {"term": "ScheduledExecutorService", "plain": "A pool that can run a task after a delay, or again and again."},
  {"term": "Fixed rate", "plain": "The runs are due at fixed times: the initial delay plus a number of periods."},
  {"term": "Fixed delay", "plain": "A fixed gap from the end of one run to the start of the next run."},
  {"term": "Initial delay", "plain": "The wait before the first run of a task."},
  {"term": "ScheduledFuture", "plain": "The handle to a scheduled task: cancel it, or read `isDone()`."},
  {"term": "Delay queue", "plain": "A queue in the order of the due times, which gives out a task only when the task is due."}
 ],
 "explain_back": {
  "prompt": "Explain to a teammate the difference between a fixed rate and a fixed delay, and why each repeating task needs a `try` and a `catch`.",
  "answer": "A fixed rate has a timetable: the runs are due at the start time plus full periods. After a slow run, the late runs start one directly after the other until the timetable is correct again. A fixed delay waits the full delay after the end of each run, so a slow run only moves the later runs. That makes the fixed delay the better choice for a task that calls a service that can become slow. With the two methods, one exception that leaves the task ends the schedule, and nothing prints it. So the body of the task needs a `try` and a `catch` that writes a log line."
 },
 "deeper": {
  "minutes": 8,
  "body": "The first scheduler of the JDK was `java.util.Timer`. It runs all its tasks on one thread, and one exception ends all of them. In a test on the test Mac, a `Timer` ran a heartbeat each 50 ms, and a second task threw at 120 ms. The heartbeat ran 3 times and never again. The next call of `schedule` threw `IllegalStateException: Timer already cancelled.` Use a `ScheduledExecutorService`, where one task that throws stops only that task.\n\nThe clock of the scheduler is `System.nanoTime()`: the JDK 25 source of `ScheduledThreadPoolExecutor` calculates each due time from it. This clock only counts time that passes. So a change of the time of day on the computer does not move a repeating task. It also means that a scheduler cannot say \"at 02:00 local time\". A job with a time of day is one more job for a scheduler outside the program.\n\nJDK 25 has a second scheduler that each program already has. On the test Mac, with JDK 25, `ForkJoinPool.commonPool()` was an instance of `ScheduledExecutorService`. A task with `scheduleWithFixedDelay` of 100 ms started on it at 1, 102, 202, 309 and 419 ms. The rule for exceptions was the same: a task that threw in run 2 had `isDone=true` after 2 runs.\n\nThe pool also has `submitWithTimeout`. With a limit of 300 ms and a task of 2 seconds, `get()` threw `CancellationException` after 304 ms. The labs compile for Java 21, so they do not use these methods.\n\n`CompletableFuture` has a small helper for a delay: `CompletableFuture.delayedExecutor(200, MILLISECONDS)` gives an `Executor` that starts each task after the delay. In the same test, its task ran at 214 ms, on a thread of the common pool."
 },
 "sources": [
  {"title": "ScheduledExecutorService (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/concurrent/ScheduledExecutorService.html"},
  {"title": "ScheduledThreadPoolExecutor (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/concurrent/ScheduledThreadPoolExecutor.html"},
  {"title": "ForkJoinPool (Java SE 25 API): schedule methods and submitWithTimeout", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/concurrent/ForkJoinPool.html"},
  {"title": "Task Execution and Scheduling: the @Scheduled annotation (Spring Framework reference)", "url": "https://docs.spring.io/spring-framework/reference/integration/scheduling.html"},
  {"title": "Java Concurrency in Practice, Goetz et al., section 6.2.5 (delayed and periodic tasks)", "url": "https://jcip.net/"}
 ]
}
# the stage: the lesson in five steps, at the top of the page (brief/gen/exec05_stage.py)
from exec05_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/exec-05.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
