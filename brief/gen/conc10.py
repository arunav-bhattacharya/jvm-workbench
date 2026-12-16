"""Lesson conc-10, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/conc10.py

Each number in this lesson comes from a run on the test Mac (Apple M2 Max, 12 cores, macOS 27.0.1,
OpenJDK 25.0.5). The runs are listed in brief/retrofit/conc-10.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, sequence, figure, tw, iso

lab = "labs/concurrency/src"
P = "java/workbench/concurrency/l10"
K = "kotlin/workbench/concurrency/l10"
read = lambda p: (ROOT / p).read_text()
demo = lambda name: f"./gradlew :concurrency:demo -Pmain=workbench.concurrency.l10.{name}"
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

API = "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/concurrent"

def spans(rows, top, label, wide, ref):
    """A timeline: each bar starts and ends at its times. rows: (name, start, end, text, hue). ref: (time, text)
    draws a dashed mark. The kit has bars that start at zero only, so this helper is in the generator."""
    valw = max(tw(r[3], "lbl num") for r in rows)
    n = len(rows)
    if wide:
        left = 10 + max(tw(r[0]) for r in rows) + 6
        span = 700 - left - valw - 22
        s = Svg(700, 30 + n * 34 + 8, label)
        xr = left + span * ref[0] / top
        s.line(xr, 22, xr, 30 + n * 34, "ln-r")
        s.text(max(xr, left + tw(ref[1], "cap") / 2), 14, ref[1], "cap mute")
        s.line(left, 30, left, 30 + n * 34, "axis")
        for i, (name, a, b, txt, hue) in enumerate(rows):
            y = 35 + i * 34
            s.text(10, y + 16, name, "lbl", "start")
            s.rect(left + span * a / top, y, max(2, span * (b - a) / top), 24, "bar " + hue, rx=3)
            s.text(690, y + 16, txt, "lbl num", "end")
        return s.svg()
    span = 340 - 20 - valw - 12
    s = Svg(340, 26 + n * 46 + 4, label)
    xr = 10 + span * ref[0] / top
    s.text(max(tw(ref[1], "cap sm") / 2 + 4, min(xr, 340 - tw(ref[1], "cap sm") / 2 - 4)), 13, ref[1], "cap sm mute")
    for i, (name, a, b, txt, hue) in enumerate(rows):
        y = 26 + i * 46
        s.text(10, y + 15, name, "lbl", "start")
        s.rect(10 + span * a / top, y + 20, max(2, span * (b - a) / top), 18, "bar " + hue, rx=3)
        s.line(xr, y + 21, xr, y + 42, "ln-r")
        s.text(330, y + 34, txt, "lbl num", "end")
    return s.svg()

def bars_phone(rows, top, label, accent, ref):
    """Phone bars with a mark that crosses only the bars. The kit draws one line through all rows, and that
    line runs over the names when the mark is near the left edge."""
    valw = max(tw(r[2], "lbl num") for r in rows)
    span = 340 - 20 - valw - 12
    s = Svg(340, 26 + len(rows) * 46 + 4, label)
    xr = 10 + span * ref[0] / top
    s.text(max(tw(ref[1], "cap sm") / 2 + 4, min(xr, 340 - tw(ref[1], "cap sm") / 2 - 4)), 13, ref[1], "cap sm mute")
    for i, (name, val, txt, hue) in enumerate(rows):
        y = 26 + i * 46
        s.text(10, y + 15, name, "lbl", "start")
        s.rect(10, y + 20, max(2, span * val / top), 18, "bar " + ("acc" if i == accent else hue), rx=3)
        s.line(xr, y + 21, xr, y + 42, "ln-r")
        s.text(330, y + 34, txt, "lbl num", "end")
    return s.svg()

# ------------------------------------------------------------------ part 1: the latch (the video)
S0 = f"""Wait for the three loads with a `CountDownLatch`. A sleep is a guess about a time, and the guess fails.

A shop opens at nine. Before the doors open, its program loads three lists on three threads. The price list takes 200 ms, the stock counts take 400 ms, and the offers of the day take 300 ms. A fourth thread opens the doors. The first idea is a sleep:

{pair('''startLoading();            // three threads: 200, 400 and 300 ms
Thread.sleep(250);         // a guess
openDoors();''', '''startLoading()             // three threads: 200, 400 and 300 ms
Thread.sleep(250)          // a guess
openDoors()''')}

On the test Mac (Apple M2 Max, 12 cores, JDK 25), `LatchDemo` with `-Pargs=sleep` printed:

```text
  214 ms  price list loaded
  270 ms  doors open after a sleep of 250 ms, lists not loaded: 2
```

The doors opened with two lists not loaded, in three runs of three. A longer sleep is still a guess, because the load time changes with the computer and the network.

The door thread must wait for three events, not for a time. A `CountDownLatch` is a gate with a counter. `countDown()` lowers the counter by one, and `await()` waits until the counter is 0:

{pair('''CountDownLatch loaded = new CountDownLatch(3);

// each loader thread, after its list is in:
loaded.countDown();

// the door thread:
loaded.await();
openDoors();''', '''val loaded = CountDownLatch(3)

// each loader thread, after its list is in:
loaded.countDown()

// the door thread:
loaded.await()
openDoors()''')}

The same demo with the latch printed:

```text
  217 ms  price list loaded
  322 ms  today's offers loaded
  420 ms  stock counts loaded
  421 ms  doors open, ready=true, lists not loaded: 0
```

In three runs, the doors opened at 420 to 423 ms, 1 or 2 ms after the last list.

Why not `join()`? `join()` waits for the end of a thread. A latch counts events: three threads can count down one time each, or one thread can count down three times. A thread of a thread pool does not end after its task, so `join()` does not fit there.

The latch also makes the data visible. The [API page of `CountDownLatch`]({API}/CountDownLatch.html) gives the guarantee: the actions of a thread before `countDown()` happen-before the return of `await()` in a second thread. So the door thread reads the three lists with no lock.

Next action: run the box below with `-Pargs=sleep`, and then with no argument."""

rows0 = [("Price list", 0, 217, "217 ms", "sky"), ("Offers", 0, 322, "322 ms", "sky"), ("Stock counts", 0, 420, "420 ms", "acc")]
aria0 = ("Timeline of three loads. The price list was loaded after 217 milliseconds, the offers after 322, and the stock counts "
         "after 420. A dashed mark at 270 milliseconds shows the moment when the sleep ended and the doors opened.")
FIG0 = figure("The sleep opened the doors at 270 ms, and the last list came in at 420 ms",
              "The time of each load, in milliseconds. The dashed mark is the end of the sleep of 250 ms.",
              spans(rows0, 450, aria0, True, (270, "sleep: doors open at 270 ms")),
              spans(rows0, 450, aria0, False, (270, "sleep: doors open at 270 ms")),
              "The bars are one run of `LatchDemo` on the test Mac, and the mark is one run with `-Pargs=sleep`. The latch opened the doors at 421 ms, when the last bar ended. Your times will be different.")

# ------------------------------------------------------------------ part 2: one shot, finally, a time limit
S1 = f"""Put each `countDown()` in a `finally` block, and give `await()` a time limit. A latch that misses one `countDown()` stays closed.

A latch opens one time. After the count is 0, a later `await()` returns at once, a later `countDown()` changes nothing, and the class has no reset. The last line of `LatchDemo` shows it:

```text
after one more countDown(): count=0, a second await() took 0 ms
```

This rule has a cost. The count goes down only when a thread calls `countDown()`. If a loader fails before that line, the count stays above 0.

`MissedCountDown` has the same three loaders, and the load of the stock counts throws an exception after 400 ms. In its first form, `countDown()` is the line after the load:

{pair('''load(name, ms);
loaded.countDown();            // a failed load does not get here''', '''load(name, ms)
loaded.countDown()             // a failed load does not get here''')}

The door thread calls `loaded.await(2, TimeUnit.SECONDS)`. This form of `await` returns `false` when the time ends. On the test Mac, the demo printed:

```text
 2014 ms  await returned false, count=1, failed=[stock counts]
```

The door thread waited the full 2 seconds: 2,014 to 2,023 ms in three runs. With a plain `await()`, the door thread waits with no limit, and the program prints no error for the wait. With `-Pargs=finally`, the demo uses the second form:

{pair('''try {
    load(name, ms);
} finally {
    loaded.countDown();        // runs after a failure too
}''', '''try {
    load(name, ms)
} finally {
    loaded.countDown()         // runs after a failure too
}''')}

```text
  426 ms  await returned true, count=0, failed=[stock counts]
```

Now the latch opened after 419 to 426 ms in three runs. Read the line again: `await` returned `true`, and one load failed. The latch says that each loader ended. It does not say that each load worked. So keep each failure in a list, as the demo does, and read the list after `await()`.

Next action: run the box below, and compare the two times."""

rows1 = [("countDown() after the load", 2014, "2,014 ms", "sky"), ("countDown() in finally", 426, "426 ms", "mint")]
aria1 = ("Bars: the time until await returned, for a load that fails. With countDown after the load, await returned false "
         "after 2,014 milliseconds, at the time limit of 2,000. With countDown in a finally block, await returned true after 426.")
FIG1 = figure("With no finally block, the door thread waited the full 2 seconds and got false",
              "The time until `await(2, TimeUnit.SECONDS)` returned, in milliseconds. One of three loads fails after 400 ms.",
              bars(rows1, 2100, aria1, accent=0, ref=(2000, "time limit: 2,000 ms")),
              bars_phone([("countDown() after the load", 2014, "2,014 ms", "sky"), ("countDown() in finally", 426, "426 ms", "mint")],
                         2100, aria1, 0, (2000, "time limit: 2,000 ms")),
              "One run of `MissedCountDown` in each form, on the test Mac. The first `await` returned `false`, and the second returned `true`. Your times will be different.")

# ------------------------------------------------------------------ part 3: the barrier
S2 = f"""Use a `CyclicBarrier` when a fixed group of threads must meet at the end of each round. A latch cannot do this, because it stays open.

The shop has three tills. Three threads add up the tills, one day at a time. At the end of each day, one thread adds the three subtotals into the total of the day. No thread can start the next day before that. For one day, till-0 needs 20 ms, till-1 needs 150 ms and till-2 needs 200 ms.

`LatchRounds` uses one latch of 3 for all three days. Each till calls `countDown()` and then `await()`, and till-0 prints the total. On the test Mac, it printed:

```text
  222 ms  day 1 closed by till-0: sales 6,000 (correct: 6,000)
  271 ms  day 2 closed by till-0: sales 7,000 (correct: 12,000)
  299 ms  day 3 closed by till-0: sales 8,000 (correct: 18,000)
```

The total of day 1 is correct. On day 2, the latch is open from day 1, so the `await()` of till-0 returns at once. Then till-0 adds its new number to the old numbers of the two other tills. Three runs gave the same three totals.

A `CyclicBarrier` is a meeting point that closes again after each round. You give it the number of parties: the threads that must meet. Each thread calls `await()`, and waits until the last party arrives. Then the barrier runs the barrier action one time, on the thread that arrived last. After the action, all parties go on.

{pair('''CyclicBarrier endOfDay = new CyclicBarrier(3, () -> report(sum(sales)));   // the barrier action

// each of the 3 till threads, for each day:
sales[me] = addUp(me, day);
endOfDay.await();          // the last thread that arrives runs the action''', '''val endOfDay = CyclicBarrier(3) { report(sales.sum()) }   // the barrier action

// each of the 3 till threads, for each day:
sales[me] = addUp(me, day)
endOfDay.await()           // the last thread that arrives runs the action''')}

`BarrierDemo` does the same three days with this barrier:

```text
  223 ms  day 1 closed by till-2: sales 6,000
  460 ms  day 2 closed by till-2: sales 12,000
  667 ms  day 3 closed by till-2: sales 18,000
```

till-2 is the slowest, so it arrived last and ran the action on each day. Three runs gave the same totals.

Why does the action need no lock? Each thread writes only its own slot of `sales`, before its `await()`. The [API page of `CyclicBarrier`]({API}/CyclicBarrier.html) gives the guarantee: the actions of a thread before `await()` happen-before the barrier action.

Next action: run the box below, and compare the totals of the two demos."""

rows2 = [("Day 2, one latch", 7000, "7,000", "sky"), ("Day 2, barrier", 12000, "12,000", "mint"),
         ("Day 3, one latch", 8000, "8,000", "sky"), ("Day 3, barrier", 18000, "18,000", "mint")]
aria2 = ("Bars: the total that the program printed for a day. Day 2 with one latch: 7,000, and with the barrier: 12,000. "
         "Day 3 with one latch: 8,000, and with the barrier: 18,000. The totals of the barrier are the correct totals.")
FIG2 = figure("One latch closed day 3 with 8,000, and the barrier closed it with the correct 18,000",
              "The total of the sales that each program printed for day 2 and for day 3.",
              bars(rows2, 18000, aria2, accent=2), bars(rows2, 18000, aria2, accent=2, wide=False),
              "One run of `LatchRounds` and one run of `BarrierDemo` on the test Mac. Three runs of each demo gave the same totals.")

# ------------------------------------------------------------------ part 4: a broken barrier
S3 = f"""Give each `await()` on a barrier a time limit. A barrier waits for each party, also for a party that does not come.

On day 4 of `BarrierDemo`, till-2 ends before it calls `await()`. The two other tills use a time limit:

{pair('''endOfDay.await(300, TimeUnit.MILLISECONDS);   // TimeoutException after 300 ms''', '''endOfDay.await(300, TimeUnit.MILLISECONDS)    // TimeoutException after 300 ms''')}

On the test Mac, the last lines of one run were:

```text
  656 ms  day 3 closed by till-2: sales 18,000
  967 ms  till-0: TimeoutException
  967 ms  till-1: BrokenBarrierException
isBroken: true
a later await(): BrokenBarrierException
after reset(), isBroken: false
```

till-0 waited about 300 ms and got `TimeoutException`. That timeout broke the barrier, and till-1 got `BrokenBarrierException` in the same millisecond. In two of three runs, the two tills changed roles.

Why does the second till fail too? A round with a missing party cannot end. The API page of `CyclicBarrier` calls this an all-or-none model. If one thread leaves the barrier early, each thread that waits there leaves with `BrokenBarrierException`. Three events break a barrier:

- A thread that waits at the barrier gets an interrupt.
- The time limit of one `await` ends.
- The barrier action throws an exception.

A broken barrier stays broken. Each later `await()` throws `BrokenBarrierException` at once, as the fifth line shows. `reset()` makes the barrier good again.

One event does not break a barrier: a thread that ends before its `await()`. The barrier has only a count, and it does not know its threads. With a plain `await()`, the two tills wait with no limit, and no exception names the missing till.

Next action: run the box below three times, and write which till gets `TimeoutException`."""

def broken(wide):
    label = ("Three parties on day 4: till 0, the barrier and till 1. The two tills call await with a limit of 300 milliseconds, and till 2 does not come. "
             "The limit of till 0 ends, and till 0 leaves with TimeoutException. That breaks the barrier, and till 1 gets BrokenBarrierException.")
    return sequence(label, [("till-0", "sky"), (("Barrier for 3 tills", "Barrier"), "lilac"), ("till-1", "sky")], [
        ("call", 0, 1, "await(300 ms)"),
        ("call", 2, 1, "await(300 ms)"),
        ("note", 0, "TimeoutException", "stone", "its 300 ms ended"),
        ("call", 0, 1, "leaves early"),
        ("note", 1, "the barrier breaks", "acc"),
        ("reply", 1, 2, "BrokenBarrierException"),
    ], wide)

FIG3 = figure("The timeout of till-0 breaks the barrier, and the broken barrier fails till-1 too",
              "The last round of `BarrierDemo`, from the top down. till-2 ended, so the barrier waits for a third till that does not come.",
              broken(True), broken(False),
              "One run on the test Mac: the two exceptions came at 967 ms. In two of three runs, the two tills changed roles.")

# ------------------------------------------------------------------ part 5: the semaphore
S4 = f"""Put a `Semaphore` in front of a service that accepts only some calls at one time. A semaphore holds a number of permits. `acquire()` takes one permit, and waits while no permit is free. `release()` gives one permit back.

The shop takes card payments, and the bank checks each card. One check takes about 120 ms. The bank accepts five checks at one time from one shop, and it refuses the sixth. On a busy day, twenty customers pay at the same moment.

{pair('''private final Semaphore bankPermits = new Semaphore(5);

Approval check(Payment p) throws InterruptedException {
    bankPermits.acquire();             // before the try
    try {
        return bank.check(p);          // at most 5 threads are here
    } finally {
        bankPermits.release();
    }
}''', '''private val bankPermits = Semaphore(5)

fun check(p: Payment): Approval {
    bankPermits.acquire()              // before the try
    try {
        return bank.check(p)           // at most 5 threads are here
    } finally {
        bankPermits.release()
    }
}''')}

At most five threads are between the two calls. The form is the form of an explicit lock: `acquire()` on the line before the `try`, and `release()` in the `finally` block.

`SemaphoreDemo` sends 20 calls of 120 ms through a semaphore. On the test Mac, it printed these lines with 20 permits and with 5 permits:

```text
20 permits: 20 calls, most calls at one time 20, took 142 ms
5 permits: 20 calls, most calls at one time 5, took 528 ms
```

With 20 permits, no call waits, and the bank gets 20 calls at one time. With 5 permits, the most was 5 in three runs of three. The 20 calls then took 520 to 528 ms: four groups of five calls of 120 ms each.

The limit costs time, and a caller can wait long. `tryAcquire(2, TimeUnit.SECONDS)` waits two seconds at most, and returns `false` if no permit came free. Then the payment can fail with a clear message. `new Semaphore(5, true)` makes a fair semaphore: the [API page]({API}/Semaphore.html) says that it gives the permits in the order of the `acquire` calls.

A `Semaphore` counts in one running program. Three copies of the shop program with 5 permits each can send 15 calls to the bank. So divide the limit of the bank by the number of copies.

Next action: run the box below with `-Pargs=20`, and then with no argument."""

s4 = iso("conc-10", "permits")
FIG4 = figure("The semaphore lets five calls in, and the other callers wait in front of it",
              "A caller takes a permit first, and then it calls the bank. With no free permit, it waits.",
              s4["svg"], s4["phone"],
              "Two runs of `SemaphoreDemo` on the test Mac. With 5 permits, the most was 5 calls at one time, and 20 calls of 120 ms took 528 ms. With 20 permits, they took 142 ms.",
              legend=s4["legend"])

# ------------------------------------------------------------------ part 6: a permit has no owner
S5 = f"""Release only a permit that your thread took. A permit has no owner, so a semaphore accepts each `release()`.

A lock knows its owner: `unlock()` on a `ReentrantLock` that the thread does not hold throws `IllegalMonitorStateException`. A semaphore is only a counter. The last line of `PermitLeak` shows it:

```text
new Semaphore(5), then one release() with no acquire(): 6 permits
```

The program printed no exception, and the limit is now 6. The API page of `Semaphore` says that no rule ties a `release()` to the thread that took the permit. This freedom is useful: one thread can take a permit, and a second thread can give it back. It also makes this usual bug silent:

{pair('''try {
    bankPermits.acquire();         // wrong: in the try block
    return bank.check(p);
} finally {
    bankPermits.release();         // runs also when acquire() threw
}''', '''try {
    bankPermits.acquire()          // wrong: in the try block
    return bank.check(p)
} finally {
    bankPermits.release()          // runs also when acquire() threw
}''')}

A caller that waits in `acquire()` can get an interrupt, for example when the customer cancels the payment. Then `acquire()` throws `InterruptedException`, and the `finally` block releases a permit that the caller did not take.

`PermitLeak` does this with 5 permits. Five calls hold the permits, and three more callers get an interrupt while they wait. Then 20 new calls run. On the test Mac, each of three runs printed:

```text
permits at the start: 5
permits after 3 cancelled callers: 8
20 new calls, most calls at one time: 8
```

The bank now gets 8 calls at one time, and it refuses 3 of them. No exception and no log line shows the cause. With `-Pargs=fixed`, `acquire()` is on the line before the `try`, and the two numbers were 5 in three runs.

The bug has a second form: the code ignores the result of `tryAcquire`, runs the call, and releases. The two forms are in the lab.

Next action: run the box below, and then run it with `-Pargs=fixed`."""

rows5 = [("At the start", 5, "5 permits", "sky"), ("acquire() in the try block", 8, "8 permits", "sky"),
         ("acquire() before the try", 5, "5 permits", "mint")]
aria5 = ("Bars: the permits of a semaphore of 5. At the start: 5. After 3 cancelled callers with acquire in the try block: 8. "
         "After 3 cancelled callers with acquire before the try block: 5.")
FIG5 = figure("Three cancelled callers raised the limit from 5 permits to 8",
              "The free permits of a `Semaphore(5)` after three callers got an interrupt in `acquire()`.",
              bars(rows5, 8, aria5, accent=1, ref=(5, "limit: 5")), bars_phone(rows5, 8, aria5, 1, (5, "limit: 5")),
              "`PermitLeak` on the test Mac, with no argument and with `-Pargs=fixed`. Three runs of each form gave the same numbers.")

# ------------------------------------------------------------------ part 7: the phaser
S6 = f"""Use a `Phaser` when the group changes between rounds. A `CyclicBarrier` has a fixed number of parties from the moment you make it.

One time each year, the shop counts its stock in three phases: count the shelves, check the counts, write the report. Three helpers start. Helper 2 works only in the count phase, and then goes home. With a `CyclicBarrier(3)`, the two other helpers wait at the end of the check phase for a party that does not come.

A `Phaser` is a barrier with a group that can change:

- `register()` adds one party.
- `arriveAndAwaitAdvance()` ends the phase of this party, and waits for the other parties.
- `arriveAndDeregister()` ends the phase of this party, and removes the party.
- `onAdvance(phase, parties)` is a method that you can override. The phaser calls it at the end of each phase, and the phaser ends when it returns `true`.

{pair('''Phaser phaser = new Phaser(1);          // 1 party: the main thread
phaser.register();                      // before each helper starts
phaser.arriveAndAwaitAdvance();         // a helper, at the end of a phase
phaser.arriveAndDeregister();           // a helper that leaves, and main after the last start''', '''val phaser = Phaser(1)                  // 1 party: the main thread
phaser.register()                       // before each helper starts
phaser.arriveAndAwaitAdvance()          // a helper, at the end of a phase
phaser.arriveAndDeregister()            // a helper that leaves, and main after the last start''')}

`PhaserDemo` runs the three phases, and its `onAdvance` prints the parties of each phase. On the test Mac, three runs printed the same lines:

```text
  phase 0 (count) done, 3 parties
  phase 1 (check) done, 2 parties
  phase 2 (report) done, 2 parties
terminated: true
```

Phase 0 waited for three helpers. In phase 1, helper 2 called `arriveAndDeregister()`, so the phase did not wait for it, and the phaser counted 2 parties from then on.

Why `new Phaser(1)`? The 1 registers the `main` thread as a party. No phase can end while `main` still starts helpers, because `main` did not arrive. After the last start, `main` calls `arriveAndDeregister()`.

If the group is fixed, use a `CyclicBarrier`. Its code is shorter, and its name says what it does. One more class makes threads meet: an `Exchanger` lets two threads meet and swap one object each. You need it rarely.

Next action: run the box below, and write the number of parties that you expect in each phase."""

def phases(wide):
    label = ("Three phases from left to right. In phase 0, count, helpers 0 and 1 and helper 2 work: 3 parties. In phase 1, check, helper 2 "
             "leaves with arriveAndDeregister, and helpers 0 and 1 work: 2 parties. In phase 2, report, helpers 0 and 1 work: 2 parties.")
    rows = (("Phase 0: count", "3 parties"), ("Phase 1: check", "2 parties"), ("Phase 2: report", "2 parties"))
    def helper2(s, i, x, y, w):
        if i == 0:
            s.card(x, y, w, 46, "helper 2", "mint")
        elif i == 1:
            s.card(x, y, w, 46, "helper 2 leaves", "acc", sub="arriveAndDeregister()")
        else:
            s.rect(x, y, w, 46, "ghost").text(x + w / 2, y + 27, "not here", "cap mute")
    if wide:
        s = Svg(700, 166, label)
        for i, (name, n) in enumerate(rows):
            x = 10 + i * 240
            s.text(x + 100, 18, name, "lbl")
            s.card(x, 30, 200, 46, "helpers 0 and 1", "mint")
            helper2(s, i, x, 84, 200)
            s.text(x + 100, 154, n, "lbl num")
            if i:
                s.line(x - 34, 80, x - 6, 80, "ln", True)
        return s.svg()
    s = Svg(340, 290, label)
    for i, (name, n) in enumerate(rows):
        y = i * 102
        s.text(10, y + 18, name, "lbl", "start").text(330, y + 18, n, "lbl num", "end")
        s.card(10, y + 28, 134, 46, "helpers 0, 1", "mint")
        helper2(s, i, 152, y + 28, 178)
        if i:
            s.line(170, y - 24, 170, y - 2, "ln", True)
    return s.svg()

FIG6 = figure("Helper 2 leaves after the count, and the later phases wait for two parties",
              "The helpers in each phase, and the number of parties that `onAdvance` printed at its end.",
              phases(True), phases(False),
              "`PhaserDemo` on the test Mac, the same in three runs. A `CyclicBarrier(3)` keeps its 3 parties, so it waits for the helper that left.")

# ------------------------------------------------------------------ code of the other blocks
J_NAIVE = """// Wrong: one bad receipt, and this does not end
CountDownLatch done = new CountDownLatch(4);
List<Long> totals = new CopyOnWriteArrayList<>();
for (Till till : tills) {
    new Thread(() -> {
        totals.add(addUp(till));
        done.countDown();
    }).start();
}
done.await();
report(totals);"""
K_NAIVE = """// Wrong: one bad receipt, and this does not end
val done = CountDownLatch(4)
val totals = CopyOnWriteArrayList<Long>()
for (till in tills) {
    thread {
        totals.add(addUp(till))
        done.countDown()
    }
}
done.await()
report(totals)"""
J_FIXED = """CountDownLatch done = new CountDownLatch(tills.size());
List<Long> totals = new CopyOnWriteArrayList<>();
List<Throwable> failures = new CopyOnWriteArrayList<>();
for (Till till : tills) {
    new Thread(() -> {
        try {
            totals.add(addUp(till));              // 1. the work
        } catch (Throwable e) {
            failures.add(e);                      // 2. keep the failure
        } finally {
            done.countDown();                     // 3. count down in each case
        }
    }, "till-" + till.id()).start();
}
if (!done.await(1, TimeUnit.MINUTES)) {           // 4. a time limit
    throw new IllegalStateException("the tills are not done after 1 minute");
}
if (!failures.isEmpty()) throw new IllegalStateException("tills failed: " + failures);
report(totals);                                   // 5. each total is visible here"""
K_FIXED = """val done = CountDownLatch(tills.size)
val totals = CopyOnWriteArrayList<Long>()
val failures = CopyOnWriteArrayList<Throwable>()
for (till in tills) {
    thread(name = "till-${till.id}") {
        try {
            totals.add(addUp(till))               // 1. the work
        } catch (e: Throwable) {
            failures.add(e)                       // 2. keep the failure
        } finally {
            done.countDown()                      // 3. count down in each case
        }
    }
}
if (!done.await(1, TimeUnit.MINUTES)) {           // 4. a time limit
    throw IllegalStateException("the tills are not done after 1 minute")
}
if (failures.isNotEmpty()) throw IllegalStateException("tills failed: $failures")
report(totals)                                    // 5. each total is visible here"""
J_PERMIT = """static <T> T withPermit(Semaphore s, Callable<T> task) throws Exception {
    s.acquire();                  // before the try
    try {
        return task.call();
    } finally {
        s.release();              // the permit that this call took
    }
}

Approval a = withPermit(bankPermits, () -> bank.check(payment));"""
K_PERMIT = """inline fun <T> Semaphore.withPermit(block: () -> T): T {
    acquire()                     // before the try
    try {
        return block()
    } finally {
        release()                 // the permit that this call took
    }
}

val a = bankPermits.withPermit { bank.check(payment) }"""
J_DRILL = """static boolean awaitAll(List<Runnable> tasks, Duration limit) throws InterruptedException {
    CountDownLatch done = new CountDownLatch(tasks.size());
    for (Runnable task : tasks) {
        new Thread(() -> {
            try {
                task.run();
            } finally {
                done.countDown();          // also when the task throws
            }
        }).start();
    }
    return done.await(limit.toMillis(), TimeUnit.MILLISECONDS);
}"""
K_DRILL = """fun awaitAll(tasks: List<() -> Unit>, limit: Duration): Boolean {
    val done = CountDownLatch(tasks.size)
    for (task in tasks) {
        thread {
            try {
                task()
            } finally {
                done.countDown()          // also when the task throws
            }
        }
    }
    return done.await(limit.toMillis(), TimeUnit.MILLISECONDS)
}"""

# ------------------------------------------------------------------ the record
L = {
 "id": "conc-10",
 "format": 2,
 "title": "Synchronizers: latch, barrier, semaphore, phaser",
 "minutes": 70,
 "goal": "By the end, you can choose a latch, a barrier, a semaphore or a phaser for a job where threads wait for each other. You can use each one without its usual bug.",
 "before": [
  {"id": "conc-02", "idea": "`join()` waits for the end of one thread, and `sleep()` waits for a time and for nothing else."},
  {"id": "conc-07", "idea": "With an explicit lock, `lock()` is on the line before the `try`, and `unlock()` is in the `finally` block."},
  {"id": "conc-06", "idea": "A thread dump reports a deadlock on locks with the line `Found one Java-level deadlock`."}
 ],
 "warmup": {
  "q": "A `Semaphore` is a counter of permits: `acquire()` takes one, and `release()` gives one back. A program makes `new Semaphore(5)`. Then a thread that took no permit calls `release()`. What does `availablePermits()` return?",
  "options": ["5, because the semaphore ignores the call", "6", "Nothing: `release()` throws `IllegalMonitorStateException`", "4"],
  "answer": 1,
  "why": "On the test Mac, `PermitLeak` printed `6 permits`, with no exception. A permit has no owner, so `release()` adds one permit for each caller. A bug of this kind raises a limit of 5, and the program shows no error."
 },
 "sections": [
  {"h": "Wait for three events with a CountDownLatch", "body": S0, "figure": FIG0,
   "refs": [{"title": "CountDownLatch (Java SE 25 API)", "url": f"{API}/CountDownLatch.html", "kind": "docs"}],
   "try": {"title": "Open the shop with a sleep, then with a latch", "minutes": 3,
    "steps": ["Read `LatchDemo`, and write the time at which you expect the doors to open in each mode.",
              "Run the command of the box from the `labs` folder, with `-Pargs=sleep` at the end.",
              "Run the command again with no argument, and compare the two lines about the doors."],
    "code": jv("LatchDemo"),
    "expect": "With the sleep, the doors open after about 270 ms, and 2 lists are not loaded. With the latch, the doors open 1 or 2 ms after the last list. In three runs on the test Mac, that was at 420 to 423 ms. Your times will be different, and they change with the load of the computer."}},
  {"h": "Count down in finally, and wait with a time limit", "body": S1, "figure": FIG1,
   "try": {"title": "Lose one countDown()", "minutes": 3,
    "steps": ["Read the two forms of the loader in `MissedCountDown`.",
              "Run the command of the box, and write the time and the result of `await`.",
              "Run it again with `-Pargs=finally` at the end, and compare."],
    "code": jv("MissedCountDown"),
    "expect": "With no argument, `await` returns `false` after about 2 seconds, and the count is 1: 2,014 to 2,023 ms on the test Mac. With `finally`, `await` returns `true` after 419 to 426 ms, and the list of failures still has `stock counts`. Your times will be different."}},
  {"h": "A CyclicBarrier makes a fixed group meet each round", "body": S2, "figure": FIG2,
   "refs": [{"title": "CyclicBarrier (Java SE 25 API)", "url": f"{API}/CyclicBarrier.html", "kind": "docs"}],
   "try": {"title": "Close three days with a latch, then with a barrier", "minutes": 4,
    "steps": ["Run `LatchRounds`: use the command of the box, with `LatchRounds` in the place of `BarrierDemo`.",
              "Write the three totals, and mark each wrong total.",
              "Read `BarrierDemo`, and find the barrier action.",
              "Run the command of the box, and read its first three lines."],
    "code": jv("BarrierDemo"),
    "expect": "`LatchRounds` prints 6,000, then 7,000 and 8,000: day 2 and day 3 are wrong. `BarrierDemo` prints 6,000, 12,000 and 18,000, and `till-2` closes each day. On the test Mac, three runs of each demo gave these totals. The times in front of the lines will be different."}},
  {"h": "A barrier waits for a party that does not come", "body": S3, "figure": FIG3,
   "try": {"title": "Break the barrier", "minutes": 3,
    "steps": ["Run `BarrierDemo` three times, with the command of the box.",
              "In each run, write which till gets `TimeoutException`.",
              "Read the last three lines, and find what `reset()` changes."],
    "code": {"lang": "bash", "title": "BarrierDemo", "src": demo("BarrierDemo") + "\n"},
    "expect": "About 300 ms after day 3, one till prints `TimeoutException` and the other till prints `BrokenBarrierException`. On the test Mac, `till-0` got the timeout in one run of three, and `till-1` in two. Then `isBroken` is `true`, a later `await()` throws `BrokenBarrierException`, and after `reset()` the value is `false`."}},
  {"h": "A Semaphore lets five calls in at one time", "body": S4, "figure": FIG4,
   "refs": [{"title": "Semaphore (Java SE 25 API)", "url": f"{API}/Semaphore.html", "kind": "docs"}],
   "try": {"title": "Send 20 calls through 5 permits", "minutes": 3,
    "steps": ["Read `SemaphoreDemo`, and write the total time that you expect with 5 permits.",
              "Run the command of the box with `-Pargs=20` at the end.",
              "Run the command again with no argument, and compare the two lines."],
    "code": jv("SemaphoreDemo"),
    "expect": "With 20 permits, 20 calls run at one time, and the run takes about 140 ms. With 5 permits, the most is 5 calls, and the run takes 520 to 528 ms on the test Mac. Your times will be different."}},
  {"h": "A permit has no owner", "body": S5, "figure": FIG5,
   "try": {"title": "Raise a limit of 5 to 8", "minutes": 3,
    "steps": ["Read the method `call` in `PermitLeak`, and find the two places of `acquire()`.",
              "Run the command of the box, and write the permits after the three cancelled callers.",
              "Run it again with `-Pargs=fixed` at the end."],
    "code": jv("PermitLeak"),
    "expect": "With no argument, the semaphore has 8 permits after the three cancelled callers, and 8 of the 20 new calls run at one time. With `fixed`, the two numbers are 5. The last line shows 6 permits in the two modes. On the test Mac, three runs of each mode gave these numbers."}},
  {"h": "A Phaser for a group that changes", "body": S6, "figure": FIG6,
   "refs": [{"title": "Phaser (Java SE 25 API)", "url": f"{API}/Phaser.html", "kind": "docs"}],
   "try": {"title": "Let one helper go home", "minutes": 3,
    "steps": ["Read `PhaserDemo`, and find the line where helper 2 leaves.",
              "Write the number of parties that you expect for each of the three phases.",
              "Run the command of the box."],
    "code": jv("PhaserDemo"),
    "expect": "The demo prints 3 parties for phase 0, and 2 parties for phase 1 and for phase 2. The last line is `terminated: true`. On the test Mac, three runs printed the same four lines."}}
 ],
 "analogy": "A car park has five spaces, a gate and a sign with the number of free spaces. A car that comes in takes a space, and a car that leaves gives it back. At zero, the next car waits at the gate. That is a `Semaphore`: the spaces are the permits. The picture breaks at the exit. A real gate counts the cars that leave, and a semaphore believes each `release()`, also from a car that was not in the car park.",
 "in_your_world": "You meet a semaphore in front of each service with a limit: a payment provider, a database with few connections, a slow report. You meet a latch at the start of a service that must load its data before it accepts requests. You also meet it in tests that start many threads at one moment. Search your code for `release()`, and find the `acquire()` of each one. Search for `await()` with no arguments on a latch or a barrier: each one can wait with no limit.",
 "mistake": "The usual mistake is `acquire()` in the `try` block that has the `release()` in its `finally`. It shows only when a caller gets an interrupt while it waits: the `finally` block then releases a permit that the caller did not take. The limit grows by one each time, and the service behind the semaphore starts to refuse calls. Put `acquire()` on the line before the `try`. With `tryAcquire`, test its result before the `try`.",
 "compare": {
  "title": "A permit helper in Java and Kotlin",
  "java": {"title": "Java", "src": J_PERMIT},
  "kotlin": {"title": "Kotlin", "src": K_PERMIT},
  "note": "The two helpers use the same `java.util.concurrent.Semaphore`, and each one blocks the thread while it waits for a permit. The Java helper takes a `Callable`, and each caller gives a lambda. The Kotlin helper is an extension function with the word `inline`: the compiler copies the block into each call, so the call makes no object. The Kotlin standard library has no `withPermit` for this class, so you write it one time. `SemaphoreDemo.kt` has this helper."
 },
 "worked": {
  "title": "Add up four tills, and do not wait without end",
  "steps": [
   {"say": "After the shop closes, it adds up its four tills on four threads. The main thread waits for all four with a latch. Read this first version. What does the program do if `addUp` throws for one till?",
    "code": J_NAIVE, "lang": "java", "alt_code": K_NAIVE, "alt_lang": "kotlin"},
   {"say": "The thread of that till ends before its `countDown()`. The count stays at 1, and `done.await()` waits with no limit. The program does not fail, and it does not end. This is the first form of `MissedCountDown`, where `await` with a limit of 2 seconds returned `false`. The fix has three parts: count down in a `finally` block, keep the failure, and wait with a time limit.", "code": "", "lang": ""},
   {"say": "This version ends in each case. The numbers in the comments give the order of the ideas.",
    "code": J_FIXED, "lang": "java", "alt_code": K_FIXED, "alt_lang": "kotlin"},
   {"say": "Read line 5 again. The latch gives the guarantee that each `totals.add` before a `countDown()` is visible after `await` returns. The list of failures tells the main thread that a till did not work. Without that list, the report shows three tills, and no person sees that the fourth is not there.", "code": "", "lang": ""}
  ]
 },
 "lab": {
  "title": "Fix a permit leak, then add up sales in rounds",
  "minutes": 15,
  "files": [f"{lab}/main/{P}/IssuerGate.java", f"{lab}/main/{P}/RoundRunner.java"],
  "run": "./gradlew :concurrency:test --tests 'workbench.concurrency.l10.*'",
  "steps": [
   "Read `IssuerGate` and `RoundRunner`, and run the tests. On the test Mac, four of the six tests failed before the fix.",
   "Fix `IssuerGate.call(task)`: put `acquire()` on the line before the `try`.",
   "Fix `IssuerGate.call(task, maxWait)`: if `tryAcquire` returns `false`, throw `TimeoutException` before the `try`.",
   "Write `RoundRunner.run` with one `CyclicBarrier(workers, action)`. The action adds the shares, and calls `onRoundTotal`.",
   "Run the tests three times, and write the result of each run."
  ],
  "hints": [
   "`IssuerGate` is the gate of the shop in front of the bank. The bank that gave out a card is the issuer of the card.",
   "In `RoundRunner.run`, keep a `long[] shares` with one slot for each worker. Each worker thread loops over the rounds: `shares[me] = step.applyAsLong(me, r)`, then `await()`. Join each thread before you return.",
   "`await()` throws `InterruptedException` and `BrokenBarrierException`. For the first, set the interrupt flag again. For each of the two, stop the loop."
  ],
  "done_when": "All six tests in `SynchronizersTest` pass in three runs in sequence."
 },
 "drill": {
  "title": "Wait for N tasks, with a time limit",
  "minutes": 4,
  "prompt": "Close this page. In an empty file, write `awaitAll(tasks, limit)`. It runs each task on its own thread. It returns `true` if all tasks ended in the time limit, and `false` if not. A task that throws must not make it wait to the limit. Then compare your code with the answer, and find your `countDown()`.",
  "answer": {"lang": "java", "src": J_DRILL, "alt": {"lang": "kotlin", "title": "Kotlin", "src": K_DRILL}}
 },
 "recap": [
  "A `CountDownLatch` waits for N events, and everything that a thread wrote before `countDown()` is visible after `await()`.",
  "A latch opens one time, so put `countDown()` in a `finally` block and give `await()` a time limit.",
  "A `CyclicBarrier` makes a fixed group meet each round, and the last thread that arrives runs the barrier action.",
  "A barrier waits for a thread that ended before its `await()`, so use the `await` with a time limit.",
  "A `Semaphore` lets N threads in at one time: `acquire()` before the `try`, and `release()` in the `finally` block.",
  "A permit has no owner, and a `Phaser` is a barrier with a group that can change."
 ],
 "quiz": [
  {"q": "A report job starts four threads, and each thread loads one file. The main thread must go on one time, after all four files are loaded. Which tool fits?",
   "options": ["A `CountDownLatch(4)` that each loader counts down", "A `CyclicBarrier(4)` that each loader waits at", "A `Semaphore(4)` that each loader acquires", "A `Phaser` with four phases, one for each file"],
   "answer": 0,
   "why": "The main thread waits for four events, one time. That is a latch. A barrier makes the four loaders wait for each other, and they have no reason to. A semaphore limits how many threads run at one time, and it waits for no event."},
  {"q": "Code runs `try { sem.acquire(); callBank(); } finally { sem.release(); }` with `new Semaphore(10)`. A thread gets an interrupt while it waits in `acquire()`. What is the result?",
   "options": ["`acquire()` returns with the permit, and the call runs", "The thread ends, and the semaphore still has 10 permits", "The `finally` block adds a permit, and the limit is now 11", "`release()` throws `IllegalMonitorStateException`"],
   "answer": 2,
   "why": "`acquire()` throws `InterruptedException`, and the `finally` block still runs. A permit has no owner, so `release()` adds one. In `PermitLeak`, three such callers raised 5 permits to 8. Put `acquire()` before the `try`."},
  {"q": "Three till threads use a `CyclicBarrier(3)` with a plain `await()`. On day 5, one thread throws an exception before it reaches `await()`. What do the other two threads do?",
   "options": ["They get `BrokenBarrierException` at once", "They go on, because the barrier counts only live threads", "They get `TimeoutException` after a default limit", "They wait with no limit"],
   "answer": 3,
   "why": "A barrier breaks when a thread that waits gets an interrupt or a timeout, or when the action throws. It does not know a thread that did not arrive, and a plain `await()` has no limit. With `await(300, TimeUnit.MILLISECONDS)`, `BarrierDemo` printed `TimeoutException` and `BrokenBarrierException`."},
  {"q": "Two threads each hold one permit of a `Semaphore(2)`, and each thread waits in `acquire()` for a second permit. What does the deadlock detector of the JVM report?",
   "options": ["`Found one Java-level deadlock`, with the semaphore", "Nothing: the two threads are `WAITING`, and no deadlock is listed", "Two threads in the state `BLOCKED`", "A livelock of two threads"],
   "answer": 1,
   "why": "A permit has no owner, so the JVM cannot see which thread waits for which. On the test Mac, `PermitDeadlock` printed `WAITING` for the two threads, and `findDeadlockedThreads()` returned `null`. You find this stop when you read the stacks.",
   "from": "conc-06"},
  {"q": "Four threads each add up one till, and each thread calls `done.countDown()` in a `finally` block. `done.await(1, TimeUnit.MINUTES)` returns `true`. What does the main thread know?",
   "options": ["All four tills have a correct total", "Each of the four threads ended its work or failed", "No thread threw an exception", "The four threads ended in the order of their start"],
   "answer": 1,
   "why": "The latch counts calls of `countDown()`, and the `finally` block makes the call after a failure too. In `MissedCountDown`, `await` returned `true` with one failed load. Keep the failures in a list, and read the list after `await`."}
 ],
 "flashcards": [
  {"front": "The count of a `CountDownLatch` is 0. What do a later `await()` and a later `countDown()` do?", "back": "`await()` returns at once, and `countDown()` changes nothing. A latch has no reset."},
  {"front": "Which two habits keep a latch from a wait with no end?", "back": "Put `countDown()` in a `finally` block, and call `await` with a time limit. It returns `false` when the time ends."},
  {"front": "On which thread does the action of a `CyclicBarrier` run, and when?", "back": "One time for each round, on the last thread that arrives, before the barrier lets the threads go on."},
  {"front": "What breaks a `CyclicBarrier`?", "back": "An interrupt or a timeout of a thread that waits at it, or an exception in the barrier action. Each thread that waits then gets `BrokenBarrierException`, until `reset()`."},
  {"front": "What does `release()` do when the caller took no permit?", "back": "It adds a permit. A permit has no owner, so a `release()` too many raises the limit with no exception."},
  {"front": "Where do `acquire()` and `release()` go?", "back": "`acquire()` on the line before the `try`, and `release()` in the `finally` block. With `tryAcquire`, test the result before the `try`."},
  {"front": "What can a `Phaser` do that a `CyclicBarrier` cannot?", "back": "Change its group between phases: `register()` adds a party, and `arriveAndDeregister()` removes one."}
 ],
 "terms": [
  {"term": "Synchronizer", "plain": "An object that makes threads wait for each other or for events. A latch, a barrier and a semaphore are synchronizers."},
  {"term": "CountDownLatch", "plain": "A gate with a counter. It opens one time, when the count is 0."},
  {"term": "CyclicBarrier", "plain": "A meeting point for a fixed number of threads. It closes again after each round."},
  {"term": "Barrier action", "plain": "Code that a `CyclicBarrier` runs one time for each round, on the last thread that arrives."},
  {"term": "Semaphore", "plain": "A counter of permits. It limits how many threads do one thing at the same time."},
  {"term": "Permit", "plain": "One unit of the count of a semaphore. It has no owner."},
  {"term": "Phaser", "plain": "A barrier with a group of parties that can change between phases."}
 ],
 "explain_back": {
  "prompt": "A teammate asks: \"We have a `CountDownLatch`, a `CyclicBarrier` and a `Semaphore`. Which one do I use where?\" Answer with one job for each tool, and its usual bug.",
  "answer": "A latch waits for a number of events and then stays open: the door thread waits until three lists are loaded. Its bug is a `countDown()` that a failed thread does not reach. A barrier makes a fixed group of threads meet in each round: three till threads close each day together. Its bug is a plain `await()` for a thread that does not come. A semaphore limits how many threads do one thing at one time: five calls to the bank. Its bug is a `release()` for a permit that the thread did not take."
 },
 "deeper": {
  "minutes": 10,
  "body": f"A stop on a semaphore is not in the deadlock report. Run `PermitDeadlock`: two threads each hold one permit of a `Semaphore(2)`, and each thread waits for a second permit. On the test Mac, it printed `WAITING in Semaphore.acquire()` for the two threads, and `findDeadlockedThreads(): null`. A thread dump of this program has no `Found one Java-level deadlock` line. The entry of each thread shows `WAITING (parking)` and `parking to wait for <0x...> (a java.util.concurrent.Semaphore$NonfairSync)`. `acquire(2)` takes the two permits in one step, and the stop cannot occur.\n\nThe source of the JDK shows how the tools are made. `CountDownLatch` and `Semaphore` each have an inner class `Sync` that extends `AbstractQueuedSynchronizer`: one `int` of state, and a queue of parked threads. For a latch, the state is the count. For a semaphore, it is the number of free permits. `CyclicBarrier` is a `ReentrantLock` with one `Condition`.\n\nThe API pages give more calls. `drainPermits()` takes all free permits, for example to stop new work. `acquireUninterruptibly()` ignores an interrupt. `CyclicBarrier.await()` returns the arrival index of the thread, and the last thread gets 0. A [`Phaser`]({API}/Phaser.html) can have a parent phaser, and one phaser has 65,535 parties at most.\n\nSome calls of the JDK do the job of a latch for you. `ExecutorService.invokeAll` returns when all its tasks are done, and `CompletableFuture.allOf` gives one future for many. In Kotlin coroutines, [`kotlinx.coroutines.sync.Semaphore`](https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-core/kotlinx.coroutines.sync/-semaphore/) has its own `withPermit`. It suspends a coroutine and blocks no thread."
 },
 "sources": [
  {"title": "CountDownLatch (Java SE 25 API)", "url": f"{API}/CountDownLatch.html"},
  {"title": "CyclicBarrier (Java SE 25 API)", "url": f"{API}/CyclicBarrier.html"},
  {"title": "Semaphore (Java SE 25 API)", "url": f"{API}/Semaphore.html"},
  {"title": "Phaser (Java SE 25 API)", "url": f"{API}/Phaser.html"}
 ]
}
# the stage: the lesson in seven steps, at the top of the page (brief/gen/conc10_stage.py)
from conc10_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/conc-10.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
