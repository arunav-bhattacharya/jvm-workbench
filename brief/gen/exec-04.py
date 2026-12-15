"""Lesson exec-04, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/exec-04.py

Each number in this lesson comes from a run on the test Mac (Apple M2 Max, 12 cores, macOS 27.0.1,
OpenJDK 25.0.5). The runs are listed in brief/retrofit/exec-04.md.
"""
import json, pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import fig2
from fig2 import Svg, figure, tw

lab = "labs/executors/src"
P = "java/workbench/executors/l04"
K = "kotlin/workbench/executors/l04"
read = lambda p: (ROOT / p).read_text()
demo = lambda name: f"./gradlew :executors:demo -Pmain=workbench.executors.l04.{name}"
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

# ------------------------------------------------------------------ figure helpers (not in the kit)
def spans(wide, label, rows, top, ticks):
    """Bars on a time axis. rows: (name, from, to, hue, text at the right edge, plan). top: the value at the right
    end of the axis. Each bar starts and ends at its two times. plan (or None): a dashed outline to the time that
    the work needs, for work that stopped before its end."""
    valw = max(tw(r[4], "lbl num") for r in rows)
    n = len(rows)
    if wide:
        left = 10 + max(tw(r[0]) for r in rows) + 14
        span = 700 - left - valw - 24
        s = Svg(700, 16 + n * 34 + 26, label)
        for v in ticks:
            x = left + span * v / top
            s.line(x, 10, x, 16 + n * 34, "axis")
            s.text(x, 16 + n * 34 + 18, f"{v} ms", "cap sm mute")
        for i, (name, lo, hi, hue, txt, plan) in enumerate(rows):
            y = 16 + i * 34
            s.text(10, y + 17, name, "lbl", "start")
            if plan:
                s.rect(left + span * lo / top, y, span * (plan - lo) / top, 24, "ghost", rx=3)
            s.rect(left + span * lo / top, y, max(2, span * (hi - lo) / top), 24, "bar " + hue, rx=3)
            s.text(690, y + 17, txt, "lbl num", "end")
        return s.svg()
    left, span = 10, 340 - 20 - valw - 12
    s = Svg(340, n * 46 + 28, label)
    base = n * 46 + 4
    s.line(left, base, left + span, base, "axis")
    for v in ticks:
        x = left + span * v / top
        s.line(x, base, x, base + 5, "axis")
        s.text(max(x, 22), base + 19, f"{v} ms", "cap sm mute")
    for i, (name, lo, hi, hue, txt, plan) in enumerate(rows):
        y = i * 46
        s.text(left, y + 15, name, "lbl", "start")
        if plan:
            s.rect(left + span * lo / top, y + 20, span * (plan - lo) / top, 18, "ghost", rx=3)
        s.rect(left + span * lo / top, y + 20, max(2, span * (hi - lo) / top), 18, "bar " + hue, rx=3)
        s.text(330, y + 34, txt, "lbl num", "end")
    return s.svg()

def grid(wide, label, heads, rows, hue):
    """A comparison: the case of each row in the middle, and the answer of each option on its side.
    rows: (left, middle, right). hue(row, column) gives the hue of a cell; one cell is "acc"."""
    if wide:
        s = Svg(700, 30 + len(rows) * 50 - 2, label)
        cols, w, mw, hc = (115, 350, 585), 210, 170, "cap mute"
    else:
        s = Svg(340, 30 + len(rows) * 50 - 2, label)
        cols, w, mw, hc = (56, 170, 284), 96, 120, "cap sm mute"
    for x, t in zip(cols, heads):
        s.text(x, 18, t, hc)
    for i, cells in enumerate(rows):
        y = 30 + i * 50
        for c, (x, cw) in enumerate(zip(cols, (w, mw, w))):
            s.card(x - cw / 2, y, cw, 38, cells[c], hue(i, c))
    return s.svg()

def flow(wide, label, cards, acc):
    """Steps in order: left to right on the wide drawing, top to bottom on the phone. cards: (text, sub)."""
    n = len(cards)
    if wide:
        w, gap, h = 150, 30, 52
        s = Svg(700, h + 16, label)
        x0 = (700 - n * w - (n - 1) * gap) / 2
        for i, (t, sub) in enumerate(cards):
            x = x0 + i * (w + gap)
            s.card(x, 8, w, h, t, "acc" if i == acc else "stone", sub=sub)
            if i < n - 1:
                s.line(x + w + 4, 8 + h / 2, x + w + gap - 4, 8 + h / 2, "ln", head=True)
        return s.svg()
    w, gap, h = 220, 24, 48
    s = Svg(340, n * h + (n - 1) * gap + 8, label)
    for i, (t, sub) in enumerate(cards):
        y = 4 + i * (h + gap)
        s.card(60, y, w, h, t, "acc" if i == acc else "stone", sub=sub)
        if i < n - 1:
            s.line(170, y + h + 4, 170, y + h + gap - 4, "ln", head=True)
    return s.svg()

# ------------------------------------------------------------------ part 1
S0 = body("""Give each `get` a time limit, and then decide what to do with the task. The time limit ends your wait, and the task runs on.

A task that returns a value is a `Callable<V>`. Its `call()` method returns a `V`, and it can throw a checked exception. `submit` hands the task to the pool, and returns a `Future<V>` at once. A `Future` is a handle to a result that does not exist yet.

@GET@

`get()` blocks: the thread that calls it waits until the task ends. If the task threw an exception, `get()` throws an `ExecutionException`, and the exception of the task is its cause.

`get()` with no argument waits as long as the task takes. `get(200, TimeUnit.MILLISECONDS)` waits 200 ms at most, and then it throws `TimeoutException`.

`TimeoutDemo` is a shop that asks a bank to charge a card. The bank takes 600 ms, and `main` waits 200 ms. On the test Mac (Apple M2 Max, 12 cores, JDK 25), one run printed:

```text
  11 ms  pool-1-thread-1  asking the bank to charge the card
 218 ms  main             get timed out after 200 ms
 633 ms  pool-1-thread-1  bank answered: APPROVED (the card was charged)
 633 ms  main             pool closed
```

`main` gave up at 218 ms. A real shop tells the customer at that time that the payment failed. Nothing told the task, and the bank charged the card at 633 ms. In six runs, `main` gave up at 212 to 221 ms, and the bank answered at 633 to 655 ms. The times change with the load of the computer.

Why does the time limit not cancel the task? More than one thread can wait on one `Future`. In a test on the test Mac, a first thread gave up and cancelled the task. A second thread that waited on the same `Future` got a `CancellationException` in place of the result. So the `Future` leaves the decision to you.

Next action: run the box below, and find the time between `get timed out` and `bank answered`.""",
 GET=pair('''Future<Integer> answer = pool.submit(() -> 6 * 7);   // returns at once
int n = answer.get();                                // waits for the task: 42''',
          '''val answer: Future<Int> = pool.submit<Int> { 6 * 7 }  // returns at once
val n = answer.get()                                  // waits for the task: 42'''))

rows0 = [("main waits in get()", 11, 218, "sky", "to 218 ms", None), ("The task asks the bank", 11, 633, "acc", "to 633 ms", None)]
rows0p = rows0
aria0 = ("Two bars on a time axis. main waits in get from 11 to 218 milliseconds, and then it gives up. "
         "The task asks the bank from 11 to 633 milliseconds, and then the bank charges the card.")
FIG0 = figure("`main` gave up at 218 ms, and the task charged the card at 633 ms",
              "The time that each thread was busy, in milliseconds from the start of the program. The limit of `get` was 200 ms.",
              spans(True, aria0, rows0, 700, (0, 200, 400, 600)), spans(False, aria0, rows0p, 700, (0, 200, 400, 600)),
              "One run of `TimeoutDemo` on the test Mac. In six runs, `main` gave up at 212 to 221 ms, and the bank answered at 633 to 655 ms.")

# ------------------------------------------------------------------ part 2 (the video is here)
S1 = body("""Call `future.cancel(true)` to ask a task to stop. The call interrupts the thread that runs the task, and it does nothing more.

An interrupt sets the interrupt flag of a thread. Two kinds of task see the flag:

- A task that waits, in `sleep`, in `BlockingQueue.take` or in `Future.get`. The call ends with an `InterruptedException`.
- A task that reads the flag with `Thread.currentThread().isInterrupted()`.

A task that computes and never reads the flag sees nothing. Java has no call that stops a thread by force. So cancellation is cooperative: it works only if the task helps.

Picture a kitchen with three cooks. The manager puts a note on each station: "stop order 42". The first cook waits for the oven. The second cook chops onions, and looks up after each onion. The third cook chops, and never looks up.

`CancelDemo` has the three cooks as tasks. The `sleeper` sleeps for 5 seconds. The `checker` does 400 slices of arithmetic, and it reads the flag before each slice. The `ignorer` does the same 400 slices, and never reads the flag. After 100 ms, `main` calls `cancel(true)` on the three tasks. On the test Mac, one run printed:

```text
main:    after cancel(true): isCancelled=true/true/true isDone=true/true/true
sleeper: InterruptedException, stopped 0 ms after the cancel
checker: saw the flag after 58 slices, stopped 1 ms after the cancel
ignorer: ended all 400 slices, 621 ms after the cancel
main:    pool closed 621 ms after the cancel
```

In three runs, the sleeper and the checker stopped 0 to 1 ms after the cancel. The ignorer computed for 621 to 637 ms more, and `close()` waited for it. If its work was a card charge, the bank charged the card.

A loop that computes must read the flag at a point where its data is complete:

@LOOK@

With this check in the ignorer, a test copy stopped 1 ms after the cancel.

The same call ended the bank task of `TimeoutDemo`. That task waited in `sleep`, so the interrupt woke it. With `-Pargs=cancel`, the task stopped 0 to 2 ms after the time limit in six runs, and the bank charged no card.

Next action: run the box below, and write the time that the ignorer runs after the cancel.""",
 LOOK=pair('''for (int s = 0; s < 400; s++) {
    if (Thread.currentThread().isInterrupted()) return;   // stop between two slices
    x = slice(x);
}''', '''for (s in 0 until 400) {
    if (Thread.currentThread().isInterrupted) return@submit   // stop between two slices
    x = slice(x)
}'''))

rows1 = [("Sleeper: waits in sleep", 0, "0 ms", "mint"), ("Checker: reads the flag", 1, "1 ms", "mint"),
         ("Ignorer: never reads it", 621, "621 ms", "stone")]
aria1 = ("Bars: the time from cancel(true) to the end of each task. The sleeper stopped after 0 milliseconds, "
         "the checker after 1 millisecond, and the ignorer ran for 621 milliseconds more.")
FIG1 = figure("After `cancel(true)`, the task that never reads the flag ran for 621 ms more",
              "The time from `cancel(true)` to the end of each task, in milliseconds.",
              fig2.bars(rows1, 640, aria1, accent=2), fig2.bars(rows1, 640, aria1, accent=2, wide=False),
              "One run of `CancelDemo` on the test Mac. In three runs, the ignorer ran for 621 to 637 ms after the cancel, to the end of its 400 slices.")

# ------------------------------------------------------------------ part 3
S2 = """Do not read `isCancelled()` as "the work did not run". `cancel` changes the `Future` at once, and the task ends in its own time.

Read the first line of `CancelDemo` again:

```text
main:    after cancel(true): isCancelled=true/true/true isDone=true/true/true
```

The three futures said cancelled and done while the ignorer still computed. It computed for 621 ms more.

The argument of `cancel` is `mayInterruptIfRunning`. `CancelStateDemo` shows what `false` and `true` do. It has a pool of one thread and three tasks: one that ended, one that waits in the queue, and one that runs. The task that runs sleeps for 300 ms, as a call to the bank, and then it records that its work ended. On the test Mac, three runs printed the same lines:

```text
cancel(false)
  task that ended:    returned false, state SUCCESS
  task in the queue:  returned true, state CANCELLED
  task that runs:     returned true, state CANCELLED
  get() on the task that runs: CancellationException
  after close(): the task that ran ended its work = true, the task in the queue ran = false
cancel(true)
  task that ended:    returned false, state SUCCESS
  task in the queue:  returned true, state CANCELLED
  task that runs:     returned true, state CANCELLED
  get() on the task that runs: CancellationException
  after close(): the task that ran ended its work = false, the task in the queue ran = false
```

The output gives three rules:

- A task that ended: `cancel` returns `false`, and the result stays. The request came too late.
- A task in the queue: it never starts, with `false` and with `true`.
- A task that runs: `cancel(false)` lets it run to its end, and `cancel(true)` also interrupts its thread.

In the two halves, the task that runs is `CANCELLED`, and `get()` throws `CancellationException`. With `cancel(false)`, the task ended its work, and no caller gets its result.

So a cancelled `Future` says one thing: no caller gets a result from it. It does not say what the task did. If you must know, the task must record its own result, for example in a table with the id of the payment.

When is `cancel(false)` the correct call? Use it for a task that must not stop in the middle, such as a write to a file. The tasks in the queue do not start, and the task that runs ends its work.

Next action: run the box below, and compare the two `after close()` lines."""

def fig_cancel(wide):
    label = ("Grid with three tasks. For a task that ended, cancel(false) and cancel(true) return false. A task in the queue never "
             "starts with the two calls. A task that runs gets an interrupt from cancel(true), and with cancel(false) it runs to its end.")
    rows = ([("returns false", "The task ended", "returns false"), ("never starts", "In the queue", "never starts"),
             ("runs to its end", "The task runs", "gets an interrupt")] if wide else
            [("false", "Ended", "false"), ("no start", "In the queue", "no start"), ("runs on", "Runs", "interrupt")])
    return grid(wide, label, ("cancel(false)", "The task", "cancel(true)"), rows,
                lambda i, c: "stone" if c == 1 else "acc" if (i, c) == (2, 0) else "sky")

FIG2 = figure("`cancel(false)` marks a task that runs as cancelled, and the task still runs to its end",
              "Three tasks in the middle. On each side: what one form of `cancel` does to that task.",
              fig_cancel(True), fig_cancel(False),
              "From `CancelStateDemo` on the test Mac, the same in three runs. In the two bottom cells, the state of the `Future` is `CANCELLED`.")

# ------------------------------------------------------------------ part 4
S3 = body("""In a `catch` for `InterruptedException`, set the interrupt flag again, or let the exception go up. If the `catch` does nothing, `shutdownNow()` and `cancel(true)` do not stop the task.

`StatementPoller`, the class of the lab, asks a bank for the new lines of an account statement. It runs as a task on a pool, in a loop:

@NAIVE@

The loop reads the flag in each pass, so it looks correct. `LostStopDemo` runs the same loop with a sleep of 50 ms. After 220 ms, `main` calls `shutdownNow()`, which interrupts each thread of the pool. On the test Mac, one run printed:

```text
main:   shutdownNow() after 5 polls
poller: caught InterruptedException, flag is false
main:   awaitTermination(1 s) returned false after 1010 ms, with 18 polls after the stop request
```

Follow the stop request:

1. The poller sleeps. It is in `sleep` for most of its time.
2. `shutdownNow()` interrupts the thread of the poller.
3. `sleep` clears the interrupt flag, and then it throws `InterruptedException`.
4. The `catch` does nothing.
5. The loop reads the flag, gets `false`, and polls again.

No code interrupts the thread a second time. In three runs, the poller polled 18 or 19 times in the second that `main` waited.

The fix is one statement in the `catch`:

@FIX@

With `-Pargs=fix`, the last two lines of the demo were:

```text
poller: the loop read the flag, and stopped
main:   awaitTermination(1 s) returned true after 0 ms, with 0 polls after the stop request
```

The second correct way is to let the exception go up. A `Callable` can throw it. `Runnable.run()` cannot, so a `Runnable` sets the flag again.

The limit: an interrupt does not end each wait. In a test on the test Mac, a thread read from a `java.net.Socket`, and no data came. Two seconds after the interrupt, the thread still waited in the read. So give each network call its own time limit. With `setSoTimeout(300)`, the same read ended after 300 ms with `SocketTimeoutException`.

Next action: run the box below with `fix` and with no argument, and compare the last line.""",
 NAIVE=pair('''public void run() {
    while (!Thread.currentThread().isInterrupted()) {
        pollOnce.run();
        polls.incrementAndGet();
        pause();
    }
}

private void pause() {
    try {
        Thread.sleep(interval.toMillis());
    } catch (InterruptedException e) {
        // nothing useful to do here; the loop will carry on
    }
}''', '''override fun run() {
    while (!Thread.currentThread().isInterrupted) {
        pollOnce.run()
        polls.incrementAndGet()
        pause()
    }
}

private fun pause() {
    try {
        Thread.sleep(interval.toMillis())
    } catch (e: InterruptedException) {
        // nothing useful to do here; the loop will carry on
    }
}'''),
 FIX=pair('''} catch (InterruptedException e) {
    Thread.currentThread().interrupt();   // set the flag again: the loop reads it
}''', '''} catch (e: InterruptedException) {
    Thread.currentThread().interrupt()    // set the flag again: the loop reads it
}'''))

def fig_lost(wide):
    label = ("Flow with four steps. shutdownNow sets the interrupt flag to true. sleep throws InterruptedException and clears the flag. "
             "The catch block does nothing, so the flag stays false. The loop reads false, and the poller polls again.")
    cards = [("shutdownNow()", "flag: true"), ("sleep() throws", "flag: false"), ("catch: nothing", "flag: false"),
             ("loop: read flag", "false: polls on")]
    return flow(wide, label, cards, acc=1)

FIG3 = figure("`sleep()` clears the flag before it throws, so the loop reads `false` and polls again",
              "The path of one stop request through the poller, with the value of the interrupt flag after each step.",
              fig_lost(True), fig_lost(False),
              "`LostStopDemo` on the test Mac printed `flag is false` in the `catch`, in three runs of three. One statement in the `catch` sets the flag again.")

# ------------------------------------------------------------------ part 5
S4 = body("""Call `state()` to learn how a task ended. It returns at once, with one of four values: `RUNNING`, `SUCCESS`, `FAILED` or `CANCELLED`.

Before JDK 19, the only way was a `get()` in a `try`, with one `catch` for each case. The API page of `Future` marks `state()`, `resultNow()` and `exceptionNow()` as "Since: 19". With them, a `switch` reads a `Future`:

@SWITCH@

`resultNow()` returns the value. `exceptionNow()` returns the exception of the task, with no `ExecutionException` around it. Each of the two methods throws `IllegalStateException` in a state where it has nothing to return. `StateDemo` calls the two methods on one `Future` in each state. On the test Mac, it printed:

```text
RUNNING
  resultNow():    throws IllegalStateException: Task has not completed
  exceptionNow(): throws IllegalStateException: Task has not completed
SUCCESS
  resultNow():    APPROVED
  exceptionNow(): throws IllegalStateException: Task completed with a result
FAILED
  resultNow():    throws IllegalStateException: Task completed with exception
  exceptionNow(): java.io.IOException: bank is down
CANCELLED
  resultNow():    throws IllegalStateException: Task was cancelled
  exceptionNow(): throws IllegalStateException: Task was cancelled
get() on the failed task: ExecutionException, cause: java.io.IOException: bank is down
```

`resultNow()` returns only for `SUCCESS`, and `exceptionNow()` returns only for `FAILED`. A cancelled task did not fail, so `exceptionNow()` throws for it too. The last line shows the old way: `get()` puts the same `IOException` into an `ExecutionException`.

So read `state()` first, and then call the method of that state, as the `switch` does. The method `Futures.describe` of the lab is this `switch`, with one text for each state.

`state()` has two limits:

- `RUNNING` means "not ended". A task that did not start also reads `RUNNING`: a test of the lab checks this with a task that never ran.
- The value is a snapshot. A task that reads `RUNNING` can end before your next line runs.

Next action: run the box below, and write which of the eight calls you expect to return.""",
 SWITCH=pair('''switch (f.state()) {
    case RUNNING   -> log.info("still waits for the bank");
    case SUCCESS   -> record(f.resultNow());                           // the value
    case FAILED    -> log.warn("bank call failed", f.exceptionNow());  // the exception of the task
    case CANCELLED -> log.info("cancelled");
}''', '''when (f.state()) {
    Future.State.RUNNING -> log.info("still waits for the bank")
    Future.State.SUCCESS -> record(f.resultNow())                          // the value
    Future.State.FAILED -> log.warn("bank call failed", f.exceptionNow())  // the exception of the task
    Future.State.CANCELLED -> log.info("cancelled")
}'''))

def fig_state(wide):
    label = ("Grid with the four states. resultNow returns the value only for SUCCESS, and it throws for RUNNING, FAILED and CANCELLED. "
             "exceptionNow returns the exception only for FAILED, and it throws for RUNNING, SUCCESS and CANCELLED.")
    val, exc = ("the value", "the exception") if wide else ("value", "exception")
    rows = [("throws", "RUNNING", "throws"), (val, "SUCCESS", "throws"), ("throws", "FAILED", exc), ("throws", "CANCELLED", "throws")]
    def hue(i, c):
        if c == 1:
            return "sky"
        if (i, c) == (3, 2):
            return "acc"
        return "mint" if (i, c) in ((1, 0), (2, 2)) else "stone"
    return grid(wide, label, ("resultNow()", "state()", "exceptionNow()"), rows, hue)

FIG4 = figure("`exceptionNow()` returns only for `FAILED`: it throws for a cancelled task",
              "The four states in the middle. On each side: what one method does in that state.",
              fig_state(True), fig_state(False),
              "From `StateDemo` on the test Mac. Each \"throws\" is an `IllegalStateException`.")

# ------------------------------------------------------------------ part 6
S5 = """Use `invokeAny` when one good answer is enough, and `invokeAll` when you need each answer. The two methods take a list of `Callable` tasks, and they block until they return.

- `invokeAny(tasks)` returns the result of the first task that succeeds, and it cancels the other tasks. It throws `ExecutionException` only if each task fails.
- `invokeAll(tasks)` returns one `Future` for each task, after each task ended.
- `invokeAll(tasks, 250, TimeUnit.MILLISECONDS)` cancels the tasks that still run at the limit. So each `Future` that it returns is done.

`InvokeAnyDemo` asks three services for one exchange rate: the US dollars that one euro buys. `alpha` takes 300 ms. `beta` takes 100 ms, and then it fails. `gamma` takes 200 ms. On the test Mac, one run printed:

```text
  beta: failed after 103 ms
  gamma: answered after 210 ms
  alpha: interrupted after 210 ms
invokeAny returned after 210 ms: gamma EUR/USD 1.0842
  beta: failed after 108 ms
  gamma: answered after 202 ms
  alpha: interrupted after 252 ms
invokeAll with a limit of 250 ms returned after 252 ms:
  alpha: CANCELLED
  beta: FAILED, beta is down
  gamma: SUCCESS, gamma EUR/USD 1.0842
```

`beta` ended first, with a failure. A failure is no answer for `invokeAny`, so it waited for `gamma`. Then it returned the rate of `gamma`, and it interrupted `alpha`. In three runs, `invokeAny` returned after 205 to 211 ms.

`invokeAll` with the limit returned after 252 to 260 ms, with one `Future` of each kind. It cancelled `alpha` at the limit.

The two methods cancel with `cancel(true)`: the JDK source shows the call. So `alpha` stopped because it waited in `sleep`. A task that never reads the flag gets the same interrupt as the ignorer of `CancelDemo`.

The limit: do not call the two methods from a task of the same pool. In a test on the test Mac, a pool of 3 threads ran 3 tasks. Each task called `invokeAll` with 3 subtasks on that pool. After 3 seconds, the 9 subtasks were still in the queue, and each of the 3 threads waited for its subtasks. The lesson on pools in production names this deadlock, and fixes it.

Next action: run the box below, and write the answer of `invokeAny` before you run it."""

rows5 = [("alpha", 0, 210, "stone", "interrupted at 210 ms", 300), ("beta", 0, 103, "stone", "failed at 103 ms", None),
         ("gamma", 0, 210, "acc", "answered at 210 ms", None)]
rows5p = [("alpha: interrupted", 0, 210, "stone", "210 ms", 300), ("beta: failed", 0, 103, "stone", "103 ms", None),
          ("gamma: answered", 0, 210, "acc", "210 ms", None)]
aria5 = ("Three bars on a time axis, for one call of invokeAny. beta failed at 103 milliseconds. gamma answered at 210 milliseconds, "
         "and invokeAny returned its answer. alpha was interrupted at 210 milliseconds, before the end of its 300 milliseconds.")
FIG5 = figure("`invokeAny` did not stop at the failure at 103 ms: it returned the first success, at 210 ms",
              "The time that each service ran in one call of `invokeAny`, in milliseconds.",
              spans(True, aria5, rows5, 300, (0, 100, 200, 300)), spans(False, aria5, rows5p, 300, (0, 100, 200, 300)),
              "One run of `InvokeAnyDemo` on the test Mac. In three runs, `invokeAny` returned after 205 to 211 ms. The dashed outline is the 300 ms that `alpha` needs for its answer.")

# ------------------------------------------------------------------ the record
POLL_J = '''private void pause() {
    try {
        Thread.sleep(interval.toMillis());
    } catch (InterruptedException e) {
        Thread.currentThread().interrupt();   // set the flag again
    }
}

// a task that returns a value: the lambda is a Callable
Future<Integer> answer = pool.submit(() -> 6 * 7);'''
POLL_K = '''private fun pause() {
    try {
        Thread.sleep(interval.toMillis())     // Kotlin does not make you write this try
    } catch (e: InterruptedException) {
        Thread.currentThread().interrupt()    // set the flag again
    }
}

// a task that returns a value: name the type, or Kotlin takes the lambda as a Runnable
val answer: Future<Int> = pool.submit<Int> { 6 * 7 }'''

L = {
 "id": "exec-04",
 "format": 2,
 "title": "Callable, Future, cancellation and interruption",
 "minutes": 65,
 "goal": "By the end, you can wait for a result with a time limit, and cancel a task in a way that stops it. You can handle `InterruptedException` so that no stop request is lost.",
 "before": [
  {"id": "exec-01", "idea": "A pool runs each task that you submit on one of its threads, and `close()` waits for the tasks that still run."},
  {"id": "conc-02", "idea": "An interrupt is a request to stop: it sets a flag on the thread, and a thread in `sleep` gets an `InterruptedException`."}
 ],
 "warmup": {
  "q": "`main` calls `future.get(200, MILLISECONDS)` on a task that asks a bank to charge a card. The bank answers after 600 ms, so `get` throws `TimeoutException`. What does the task do?",
  "options": ["It stops, because the time limit cancels the task",
              "It runs on, and the bank charges the card",
              "It gets a `TimeoutException` too, and it stops",
              "It waits until `main` calls `get` a second time"],
  "answer": 1,
  "why": "On the test Mac, `main` gave up at 218 ms, and the task printed `bank answered: APPROVED` at 633 ms. A time limit on `get` ends the wait of the caller. Nothing tells the task. To stop the task, call `cancel(true)`, and make the task listen."
 },
 "sections": [
  {"h": "A time limit on get() ends the wait, and the task runs on", "body": S0, "figure": FIG0,
   "refs": [{"title": "Future (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/concurrent/Future.html", "kind": "docs"}],
   "try": {"title": "Give up on a slow bank", "minutes": 3,
    "steps": ["Run the command of the box from the `labs` folder.",
              "Write the time of the line `get timed out` and the time of the line `bank answered`.",
              "Find the line `pool closed`, and say why it comes last."],
    "code": jv("TimeoutDemo"),
    "expect": "`main` gives up at about 220 ms, and the bank answers at about 640 ms. On the test Mac, six runs gave 212 to 221 ms and 633 to 655 ms. `pool closed` comes last, because `close()` waits for the task that still runs. Your times will be different."}},
  {"h": "Ask a task to stop: cancel(true) only sends an interrupt", "body": S1, "figure": FIG1,
   "try": {"title": "Cancel three kinds of task", "minutes": 4,
    "steps": ["Run `CancelDemo` with the command of the box, and write the time of the `ignorer` line.",
              "Copy the `isInterrupted()` check of the checker, with its `return`, into the loop of the ignorer.",
              "Write the time that you expect for the ignorer, and run the demo again. Then undo the change."],
    "code": jv("CancelDemo"),
    "expect": "Before the change, the sleeper and the checker stop at once, and the ignorer runs to the end of its 400 slices. On the test Mac, that was 621 to 637 ms after the cancel. After the change, the ignorer also stops between two slices: a test copy stopped 1 ms after the cancel. Then `pool closed` comes at once."}},
  {"h": "A cancelled Future does not tell you what the task did", "body": S2, "figure": FIG2,
   "try": {"title": "Cancel a task in three states", "minutes": 3,
    "steps": ["Read `CancelStateDemo`. For each of the three tasks, write what `cancel(false)` returns.",
              "Run the command of the box from the `labs` folder.",
              "Compare the two `after close()` lines."],
    "code": jv("CancelStateDemo"),
    "expect": "`cancel` returns `false` for the task that ended, and `true` for the two other tasks. The two halves of the output differ only in the last line. After `cancel(false)`, the task that ran ended its work: `true`. After `cancel(true)`, the interrupt stopped it: `false`. The test Mac printed the same lines in three runs."}},
  {"h": "Keep the stop request: set the interrupt flag again", "body": S3, "figure": FIG3,
   "refs": [{"title": "Thread.interrupt() (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/lang/Thread.html#interrupt()", "kind": "docs"}],
   "try": {"title": "Lose a stop request, then keep it", "minutes": 4,
    "steps": ["Run `LostStopDemo` with the command of the box, and write the value that `awaitTermination` returns.",
              "Add `-Pargs=fix` to the command, and run it again.",
              "Compare the number of polls after the stop request in the two runs."],
    "code": jv("LostStopDemo"),
    "expect": "With no argument, `awaitTermination(1 s)` returns `false` after about 1,000 ms, and the poller polls about 18 times after the stop request. With `fix`, it returns `true` at once, with 0 polls. On the test Mac, three runs of each gave 18 or 19 polls, and then 0 polls. The line `flag is false` is in the two outputs: `sleep` clears the flag in each case."}},
  {"h": "Read a Future with no wait: state()", "body": S4, "figure": FIG4,
   "try": {"title": "Read four tasks with no wait", "minutes": 3,
    "steps": ["Read `StateDemo`. It calls `resultNow()` and `exceptionNow()` on a `Future` in each of the four states.",
              "Write which of the eight calls you expect to return a value.",
              "Run the command of the box, and compare."],
    "code": jv("StateDemo"),
    "expect": "Two of the eight calls return: `resultNow()` for `SUCCESS` gives `APPROVED`, and `exceptionNow()` for `FAILED` gives `java.io.IOException: bank is down`. The six other calls throw `IllegalStateException`, each with a message that names the state. The output was the same in three runs on the test Mac."}},
  {"h": "First success or each result: invokeAny and invokeAll", "body": S5, "figure": FIG5,
   "refs": [{"title": "ExecutorService (Java SE 25 API): invokeAll and invokeAny", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/concurrent/ExecutorService.html", "kind": "docs"}],
   "try": {"title": "Take the first good answer", "minutes": 3,
    "steps": ["Read the three services in `InvokeAnyDemo`. Write the service that `invokeAny` returns, and the service that it interrupts.",
              "Write the three states that `invokeAll` reports with its limit of 250 ms.",
              "Run the command of the box, and compare."],
    "code": jv("InvokeAnyDemo"),
    "expect": "`invokeAny` returns the rate of `gamma` after about 200 ms, and it interrupts `alpha`. `beta` ends first, and its failure does not count. `invokeAll` reports `alpha` as `CANCELLED`, `beta` as `FAILED` and `gamma` as `SUCCESS`. On the test Mac, three runs gave 205 to 211 ms for `invokeAny` and 252 to 260 ms for `invokeAll`."}}
 ],
 "analogy": "A `Future` is the ticket of a takeaway counter. You order a burger, and you get ticket 42 at once. You can wait at the counter, wait only five minutes, or look at the screen. If you leave after five minutes, nobody tells the kitchen, and the kitchen makes the burger. To cancel, the manager puts a note on the station of the cook, and only a cook who waits or who looks up reads it. The picture breaks at the end: a real kitchen knows if it made the burger, and a cancelled `Future` does not.",
 "in_your_world": "You meet this in each call from a request thread to a second service through a pool. Search your code for `.get(` on a `Future`. Each call needs a time limit, and each `TimeoutException` needs a decision: cancel the task, or record that its result is open. You meet the interrupt at each shutdown. A consumer loop or a poller that catches `InterruptedException` and goes on keeps the service alive after `shutdownNow()`.",
 "mistake": "The usual mistake is a `catch (InterruptedException e)` that only writes a log line, in a loop that retries. The exception cleared the flag, so the loop goes on, and `cancel(true)` and `shutdownNow()` do nothing. The bug shows at shutdown: `awaitTermination` returns `false`, and the platform stops the process in the middle of its work. Search for `catch (InterruptedException`. Each such block must throw the exception again, or call `Thread.currentThread().interrupt()` and stop the loop.",
 "compare": {
  "title": "The flag and the Callable in Java and Kotlin",
  "java": {"title": "Poller.java", "src": POLL_J + "\n"},
  "kotlin": {"title": "Poller.kt", "src": POLL_K + "\n"},
  "note": "The interrupt rules are the same in the two languages, and two things are different. Kotlin has no checked exceptions, so the compiler does not ask for the `try`. With no `try`, the exception goes up, and that is one of the two correct ways. \n\n`runCatching` is the trap. In a test on the test Mac, `runCatching { Thread.sleep(5000) }` caught the `InterruptedException`, and the flag was `false` after it. The second difference is `submit`. In the same test, `pool.submit { 6 * 7 }.get()` returned `null`, because Kotlin took the lambda as a `Runnable`. `pool.submit<Int> { 6 * 7 }.get()` returned 42."
 },
 "worked": {
  "title": "Give up on a slow bank, and tell the customer the truth",
  "steps": [
   {"say": "A payment handler gives the bank call to a pool, and waits for the answer. On a normal day, the bank answers in about 200 ms. Decide what occurs when the bank takes 30 seconds, before you read on.",
    "code": "Future<String> charge = pool.submit(() -> bank.charge(payment));\nreturn charge.get();                     // waits as long as the bank does", "lang": "java",
    "alt_lang": "kotlin", "alt_code": "val charge = pool.submit<String> { bank.charge(payment) }\nreturn charge.get()                      // waits as long as the bank does"},
   {"say": "Each request thread waits in `get()` for 30 seconds. Little's law gives the size of the problem: 400 payments in a second, times 30 seconds, is 12,000 requests that each hold a thread. So wait with a time limit, and cancel the task that you no longer wait for.",
    "code": "Future<String> charge = pool.submit(() -> bank.charge(payment));\ntry {\n    return charge.get(800, TimeUnit.MILLISECONDS);   // 1. wait, with a limit\n} catch (TimeoutException e) {\n    charge.cancel(true);                             // 2. ask the bank call to stop\n    return \"PENDING\";                                // 3. do not say that it failed\n}", "lang": "java",
    "alt_lang": "kotlin", "alt_code": "val charge = pool.submit<String> { bank.charge(payment) }\nreturn try {\n    charge.get(800, TimeUnit.MILLISECONDS)           // 1. wait, with a limit\n} catch (e: TimeoutException) {\n    charge.cancel(true)                              // 2. ask the bank call to stop\n    \"PENDING\"                                        // 3. do not say that it failed\n}"},
   {"say": "Why `PENDING`, and why not `DECLINED`? The request can be at the bank before the interrupt arrives. A read from a plain socket does not see the interrupt at all, as the test in this lesson showed. So the bank can still charge the card. A customer who reads \"declined\" pays again, and then pays two times.",
    "code": "", "lang": ""},
   {"say": "Make the result easy to find later. Give each payment a unique id, and send the id with the request, so that the bank charges one id only one time. This id is an idempotency key. After a timeout, put the id in a list, and let a second job ask the bank later about each id. A test on the test Mac ran this handler with a bank call of 2 seconds. The handler returned `PENDING` after 802 to 805 ms, and the list held the id.",
    "code": "String paymentId = payment.id();\nFuture<String> charge = pool.submit(() -> bank.charge(payment, paymentId));\ntry {\n    return charge.get(800, TimeUnit.MILLISECONDS);\n} catch (TimeoutException e) {\n    charge.cancel(true);\n    checkLater.add(paymentId);                       // 4. a second job asks the bank about it\n    return \"PENDING\";\n}", "lang": "java",
    "alt_lang": "kotlin", "alt_code": "val paymentId = payment.id()\nval charge = pool.submit<String> { bank.charge(payment, paymentId) }\nreturn try {\n    charge.get(800, TimeUnit.MILLISECONDS)\n} catch (e: TimeoutException) {\n    charge.cancel(true)\n    checkLater.add(paymentId)                        // 4. a second job asks the bank about it\n    \"PENDING\"\n}"}
  ]
 },
 "lab": {
  "title": "Time limits, states and a poller that does not stop",
  "minutes": 15,
  "files": [f"{lab}/main/{P}/Futures.java", f"{lab}/main/{P}/StatementPoller.java"],
  "run": "./gradlew :executors:test --tests 'workbench.executors.l04.*'",
  "steps": [
   "Run the tests, and read the messages. On the test Mac, all seven tests failed before the work.",
   "Write `Futures.getOrDefault`. Call `get` with the time limit, and write one `catch` for each case of the Javadoc.",
   "Write `Futures.describe` as a `switch` on `future.state()`, with `resultNow()` and `exceptionNow()`.",
   "Fix `StatementPoller` with one statement, so that its two tests pass.",
   "Run the tests three times, and write the result of each run."
  ],
  "hints": [
   "`get(long, TimeUnit)` can end in four ways besides a result: `TimeoutException`, `ExecutionException`, `CancellationException` and `InterruptedException`. One multi-catch handles the two that give the fallback with no cancel.",
   "After a `TimeoutException` and after an `InterruptedException`, call `future.cancel(true)` first. Then return the fallback, or throw the same `InterruptedException` again.",
   "The `while` condition of the poller is correct. Ask which value the interrupt flag has when the condition runs, directly after `pause()` caught an `InterruptedException`."
  ],
  "done_when": "All seven tests in `CancellationTest` pass in three runs in sequence."
 },
 "drill": {
  "title": "A poll loop that stops on request",
  "minutes": 4,
  "prompt": "Close this page. Write a `Runnable` that calls `poll()` one time in each second until its thread is interrupted, and then returns. It must stop for an interrupt during `poll()` and for an interrupt during the sleep. Then compare your code with the answer.",
  "answer": {"lang": "java", "title": "Poller.java", "src": "Runnable poller = () -> {\n    while (!Thread.currentThread().isInterrupted()) {   // an interrupt during poll(): seen here\n        poll();\n        try {\n            Thread.sleep(1_000);\n        } catch (InterruptedException e) {              // an interrupt during sleep: the flag is clear\n            Thread.currentThread().interrupt();         // set it again (or return)\n        }\n    }\n};",
   "alt": {"lang": "kotlin", "title": "Poller.kt", "src": "val poller = Runnable {\n    while (!Thread.currentThread().isInterrupted) {     // an interrupt during poll(): seen here\n        poll()\n        try {\n            Thread.sleep(1_000)\n        } catch (e: InterruptedException) {             // an interrupt during sleep: the flag is clear\n            Thread.currentThread().interrupt()          // set it again (or return)\n        }\n    }\n}"}}
 },
 "recap": [
  "`submit(Callable)` returns a `Future` at once. A time limit on `get` ends your wait, and the task runs on.",
  "`cancel(true)` only interrupts. A task stops if it waits in a call that throws `InterruptedException`, or if it reads the flag.",
  "A cancelled `Future` is done at once. It does not say what the task did, and `cancel(false)` lets a task that runs end its work.",
  "`sleep` clears the flag before it throws. Throw the exception again, or call `Thread.currentThread().interrupt()`.",
  "`state()` returns at once. `resultNow()` is for `SUCCESS`, and `exceptionNow()` is for `FAILED`.",
  "`invokeAny` returns the first success and cancels the other tasks. `invokeAll` waits for each task, or cancels at its time limit."
 ],
 "quiz": [
  {"q": "A task asks a bank to move money between two accounts. The `get(500, MILLISECONDS)` of the caller throws `TimeoutException`, and the caller does nothing more. What occurs to the transfer?",
   "options": ["The pool cancels it when `get` times out",
               "The task gets the `TimeoutException`, and it stops",
               "The task runs on, so the transfer can still occur",
               "The pool takes the transfer back"],
   "answer": 2,
   "why": "The time limit is only for the wait of the caller. In `TimeoutDemo` on the test Mac, `main` gave up at 218 ms, and the bank charged the card at 633 ms. Only `cancel(true)` sends a signal to the task, and that signal is a request."},
  {"q": "A worker runs `while (!Thread.currentThread().isInterrupted()) { work(); try { Thread.sleep(100); } catch (InterruptedException e) { log.warn(\"interrupted\"); } }`. The pool calls `shutdownNow()` while the worker sleeps. What occurs?",
   "options": ["The worker stops at the next check of the loop, as the code says",
               "The worker writes the log line, and the loop goes on",
               "The worker throws, and the pool starts a new one",
               "`shutdownNow()` waits until the worker ends"],
   "answer": 1,
   "why": "`sleep` clears the interrupt flag before it throws. The `catch` only writes a log line, so the loop condition reads `false`. In `LostStopDemo`, the poller polled 18 or 19 times in the second after `shutdownNow()`. Set the flag again in the `catch`, or return from it."},
  {"q": "You call `cancel(true)` on a task that computes in a long loop and never reads the interrupt flag. What do you see?",
   "options": ["`isCancelled()` is `true` at once, and the loop runs to its end",
               "`isCancelled()` stays `false` until the loop ends",
               "The JVM stops the thread at its next instruction",
               "`cancel` returns `false`, because a task that runs cannot change its state"],
   "answer": 0,
   "why": "The `Future` changes to `CANCELLED` at the call, and `cancel` returns `true` for a task that runs. The interrupt sets a flag that the loop never reads. In `CancelDemo`, the ignorer computed for 621 to 637 ms after the cancel."},
  {"q": "You ask three exchange-rate services for one rate. You want the first good answer, no error from a service that fails, and a cancel for the slow services. Which call fits?",
   "options": ["`submit` each task, and call `get()` on the futures in order",
               "`invokeAll`, and then take the first `SUCCESS`",
               "A pool of one thread, so that the tasks run in sequence",
               "`invokeAny`"],
   "answer": 3,
   "why": "`invokeAny` returns the first task that succeeds, and it cancels the other tasks. In `InvokeAnyDemo`, it passed the failure of `beta` at 103 ms and returned the rate of `gamma` at 210 ms. `invokeAll` waits for the slowest service."},
  {"q": "Thread `t` is in `Thread.sleep(10_000)`. A second thread calls `t.interrupt()`. In the `catch` block of `t`, what does `Thread.currentThread().isInterrupted()` return?",
   "options": ["`true`, because a second thread set the flag with `interrupt()`",
               "`false`, because `sleep` cleared the flag",
               "`true`, until the 10 seconds of the sleep end",
               "It throws `IllegalThreadStateException`"],
   "answer": 1,
   "why": "A method that throws `InterruptedException` clears the interrupt flag first. `LostStopDemo` printed `flag is false` in the `catch`. That is why a `catch` must throw the exception again or call `Thread.currentThread().interrupt()`.",
   "from": "conc-02"}
 ],
 "flashcards": [
  {"front": "What does `cancel(true)` do to a task that runs?", "back": "It interrupts the thread of the task. The task stops only if it waits in a call that throws `InterruptedException`, or if it reads the flag."},
  {"front": "You call `cancel(true)`, and the task never reads the flag. What does `isCancelled()` return?", "back": "`true`, at once. The task still runs to its end."},
  {"front": "Does `future.get(timeout)` stop the task when it throws `TimeoutException`?", "back": "No. It ends only your wait. Call `cancel(true)` if the task must stop."},
  {"front": "What is the interrupt flag after `sleep` throws `InterruptedException`?", "back": "`false`: `sleep` clears it. Throw the exception again, or set the flag with `Thread.currentThread().interrupt()`."},
  {"front": "What does `cancel(false)` do to a task that runs?", "back": "It marks the `Future` as cancelled, and sends no interrupt. The task runs to its end, and no caller gets its result."},
  {"front": "What does `invokeAny(tasks)` return?", "back": "The result of the first task that succeeds. It cancels the other tasks, and it throws `ExecutionException` only if each task fails."},
  {"front": "What does `resultNow()` do on a `Future` of a task that failed?", "back": "It throws `IllegalStateException`. Read `state()` first, and call `exceptionNow()` for `FAILED`."}
 ],
 "terms": [
  {"term": "Callable", "plain": "A task that returns a value and can throw a checked exception."},
  {"term": "Future", "plain": "A handle to the result of a task: wait for the result, read the state, or cancel the task."},
  {"term": "Interrupt flag", "plain": "A true-or-false value in each thread. `interrupt()` sets it, and a method that throws `InterruptedException` clears it."},
  {"term": "Cooperative cancellation", "plain": "A cancel that works only if the task sees the request and stops by itself."},
  {"term": "Future.State", "plain": "One of `RUNNING`, `SUCCESS`, `FAILED` and `CANCELLED`: the answer of `state()`."},
  {"term": "Idempotency key", "plain": "A unique id that you send with a request, so that the receiver does the work only one time."}
 ],
 "explain_back": {
  "prompt": "The code of a teammate has `catch (InterruptedException e) { log.warn(\"interrupted, retrying\"); }` in a retry loop. Explain why the service does not stop cleanly, and what to write.",
  "answer": "A method such as `sleep` or `take` clears the interrupt flag before it throws `InterruptedException`. The `catch` writes a log line and retries, so nothing in the thread still knows about the stop request. `shutdownNow()` and `cancel(true)` then have no effect on this task, and `awaitTermination` returns `false`. The fix: let the exception go up, or call `Thread.currentThread().interrupt()` in the `catch` and leave the loop."
 },
 "deeper": {
  "minutes": 8,
  "body": "How does `cancel(true)` find the thread? `submit` puts your task into a `FutureTask`. In the JDK 25 source, a `FutureTask` keeps the thread that runs it in a field with the name `runner`. `cancel(true)` changes the state of the task, and then it calls `interrupt()` on that thread.\n\nThe flag belongs to the thread, and a pool thread runs many tasks. Does a flag from one task reach the next task? In a test on the test Mac, a first task set the flag of its own thread, and it read `true`. A second task on the same thread, `pool-2-thread-1`, read `false`. The worker loop of `ThreadPoolExecutor` clears the flag before each task, unless the pool stops after `shutdownNow()`. A comment in the source of `runWorker` states this rule.\n\nNot each read from the network is deaf to an interrupt. The same test ran three reads with no data:\n\n- A read from a `java.net.Socket` on a platform thread still waited 2 seconds after the interrupt.\n- A read from a `SocketChannel` ended after 3 ms with `ClosedByInterruptException`, and the channel was closed.\n- A read from a `java.net.Socket` on a virtual thread ended with `SocketException: Closed by interrupt`, and the socket was closed.\n\nSo the same code can stop on a virtual thread and not stop on a platform thread. A time limit on the call works in the two cases."
 },
 "sources": [
  {"title": "Future (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/concurrent/Future.html"},
  {"title": "ExecutorService (Java SE 25 API): invokeAll and invokeAny", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/concurrent/ExecutorService.html"},
  {"title": "Thread (Java SE 25 API): interrupt()", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/lang/Thread.html"},
  {"title": "runCatching (Kotlin standard library)", "url": "https://kotlinlang.org/api/core/kotlin-stdlib/kotlin/run-catching.html"},
  {"title": "Java Concurrency in Practice, Goetz et al., chapter 7 (cancellation and shutdown)", "url": "https://jcip.net/"}
 ]
}
# the stage: the lesson in six steps, at the top of the page (brief/gen/exec04_stage.py)
from exec04_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/exec-04.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
