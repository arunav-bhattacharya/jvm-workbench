"""Lesson conc-07, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/conc07.py

Each number in this lesson comes from a run on the test Mac (Apple M2 Max, 12 cores, macOS 27.0.1,
OpenJDK 25.0.5). The runs are listed in brief/retrofit/conc-07.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, sequence, compare, figure, tw

lab = "labs/concurrency/src"
P = "java/workbench/concurrency/l07"
K = "kotlin/workbench/concurrency/l07"
read = lambda p: (ROOT / p).read_text()
demo = lambda name: f"./gradlew :concurrency:demo -Pmain=workbench.concurrency.l07.{name}"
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

def spans(rows, top, label, wide, ref):
    """A timeline: each bar starts and ends at its times. rows: (name, start, end, text, hue). ref: (time, text)
    draws a dashed mark. The kit has bars that start at zero only, so this helper is in the generator
    (the same helper as in conc05.py)."""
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
    s.text(max(tw(ref[1], "cap sm") / 2 + 4, xr), 13, ref[1], "cap sm mute")
    for i, (name, a, b, txt, hue) in enumerate(rows):
        y = 26 + i * 46
        s.text(10, y + 15, name, "lbl", "start")
        s.rect(10 + span * a / top, y + 20, max(2, span * (b - a) / top), 18, "bar " + hue, rx=3)
        s.line(xr, y + 21, xr, y + 42, "ln-r")
        s.text(330, y + 34, txt, "lbl num", "end")
    return s.svg()

# ------------------------------------------------------------------ part 1: a lock that gives up
S0 = """Use `ReentrantLock` when a thread that waits for a lock needs a way out. A thread that waits at a `synchronized` block has none: it has no time limit, and an interrupt does not end its wait.

Each evening, a bank adds interest to each account. The `interest` thread holds the lock of the ledger for 1.5 seconds. In that time, a customer at a cash machine asks for her balance. With `synchronized`, her request waits until the job ends.

`ReentrantLock` is a lock object from `java.util.concurrent.locks`. It has the two rules of `synchronized`: one thread at a time holds it, and the next owner sees each write of the last owner. It is reentrant: the owner can take it again. A thread that wants the lock has three more choices:

- `tryLock()` takes the lock only if it is free, and returns `false` if not.
- `tryLock(200, TimeUnit.MILLISECONDS)` waits 200 ms at most.
- `lockInterruptibly()` waits, and it ends with `InterruptedException` when a second thread interrupts the wait.

`TryLockDemo` runs that evening. Three threads start while `interest` holds the lock: `cash-machine` with `tryLock` and 200 ms, `statement` with `lockInterruptibly()`, and `teller` with `synchronized`. In the demo, `interest` holds a `ReentrantLock` and also a monitor, so all three waits run in one program. After 400 ms, `main` interrupts `statement` and `teller`, as a shutdown does. On the test Mac (Apple M2 Max, 12 cores, JDK 25), one run printed:

```text
  201 ms  cash-machine: no lock, asks the customer to try again
  410 ms  main: statement is WAITING, teller is BLOCKED; main interrupts the two
  410 ms  statement: interrupted while it waited, and stops
 1402 ms  teller: got the monitor, interrupted=true
```

Three runs gave the same order. The cash machine answered after 201 to 210 ms. The statement thread stopped in the same millisecond as the interrupt. The teller entered its block 984 to 992 ms after the interrupt, and only then it saw the request to stop.

The two states are different. A thread that waits for a `ReentrantLock` is parked: the JVM puts it to sleep until a second thread wakes it. Its state is `WAITING`. A thread that waits for a monitor is `BLOCKED`.

Next action: run the box below, and write the line that you expect last."""

rows0 = [("cash-machine: tryLock, 200 ms", 0, 201, "answers at 201 ms", "mint"),
         ("statement: lockInterruptibly()", 0, 410, "stops at 410 ms", "mint"),
         ("teller: synchronized", 0, 1402, "enters at 1,402 ms", "acc")]
aria0 = ("Timeline of three threads that wait for a lock. The cash machine with tryLock waits 201 milliseconds and answers. The statement "
         "thread with lockInterruptibly waits until the interrupt at 410 milliseconds and stops. The teller at a synchronized block waits "
         "until 1,402 milliseconds, 992 milliseconds after the interrupt.")
FIG0 = figure("The teller at `synchronized` waited 992 ms after the interrupt, and the statement thread stopped at once",
              "The time that each thread waited for the lock, in milliseconds after its start. The dashed mark is the interrupt.",
              spans(rows0, 1500, aria0, True, (410, "interrupt at 410 ms")),
              spans(rows0, 1500, aria0, False, (410, "interrupt at 410 ms")),
              "One run of `TryLockDemo` on the test Mac. The interest job held the lock until about 1,400 ms. The times change with the load of the computer.")

# ------------------------------------------------------------------ part 2: unlock in finally
J_IDIOM = """private final ReentrantLock lock = new ReentrantLock();
private final List<String> entries = new ArrayList<>();   // guarded by lock

void post(String entry) {
    lock.lock();               // before the try, and not in it
    try {
        entries.add(entry.trim());
    } finally {
        lock.unlock();         // the first line of finally: runs also when add throws
    }
}"""
K_IDIOM = """private val lock = ReentrantLock()
private val entries = mutableListOf<String>()      // guarded by lock

fun post(entry: String) {
    lock.withLock {            // kotlin.concurrent: lock(), try, finally unlock()
        entries.add(entry.trim())
    }
}"""

S1 = f"""Call `lock()` directly before `try`, and call `unlock()` as the first statement of `finally`. A `synchronized` block releases its monitor when the block ends, also after an exception. A `ReentrantLock` releases only when the code calls `unlock()`.

{pair(J_IDIOM, K_IDIOM)}

In Kotlin, `withLock` writes the `lock()`, the `try` and the `finally` for you.

What does one missing `finally` cost? `LeakedLock` has a `post` method with no `finally`, and one call gets a bad input. On the test Mac, three runs printed:

```text
teller-1 ended with java.lang.NullPointerException: Cannot invoke "String.trim()" because "entry" is null
teller-1 is TERMINATED, lock held: true
teller-2 got no lock in 1 second
```

The thread that held the lock ended, and the lock stayed held. No thread can release it now, so each later `lock()` call waits without end. With `-Pargs=finally`, the demo uses the pattern above. Then it printed `lock held: false` and `teller-2 got the lock`.

Why is `lock()` before the `try`? If the lock call fails in the `try`, the `finally` block calls `unlock()` for a lock that the thread does not hold. In a test, an interrupt ended `lockInterruptibly()` in a `try` block. The caller got `IllegalMonitorStateException` from `unlock()`, and the `InterruptedException` was gone. The same rule is true for `tryLock`: enter the `try` only after it returns `true`.

The lock counts its holds. In a test, the owner called `lock()` two times, and the hold count was 2. After one `unlock()`, the lock was still held.

Which lock do you choose? Use `synchronized` for short and simple code, because it cannot forget the release. Use `ReentrantLock` when you need a time limit, an interrupt, a fair lock or a `Condition`.

Next action: run the box below, and read the line with `lock held`."""

def leak(wide):
    label = ("Two flows. With no finally block: lock, the add throws an exception, unlock does not run and the lock stays held, and teller-2 "
             "gets no lock in 1 second. With a finally block: lock, the add throws, the finally block calls unlock, and teller-2 gets the lock.")
    bad = [("lock()", "teller-1"), ("add() throws", "an exception"), ("No unlock()", "lock held: true"), ("teller-2 waits", "no lock after 1 s")]
    good = [("lock()", "teller-1"), ("add() throws", "an exception"), ("finally: unlock()", "lock held: false"), ("teller-2 enters", "got the lock")]
    if wide:
        s = Svg(700, 172, label)
        for y0, title, cards, ok in ((0, "With no finally block", bad, False), (88, "With unlock() in a finally block", good, True)):
            s.text(350, y0 + 16, title, "cap mute")
            for i, (t, sub) in enumerate(cards):
                x = 5 + i * 175
                hue = "acc" if (not ok and i == 2) else "mint" if (ok and i >= 2) else "stone" if i == 3 else "sky"
                s.card(x, y0 + 26, 165, 46, t, hue, sub=sub)
                if i:
                    s.line(x - 9, y0 + 49, x - 2, y0 + 49, "ln", head=True)
        return s.svg()
    s = Svg(340, 300, label)
    for y0, title, cards, ok in ((0, "With no finally block", bad, False), (152, "With unlock() in a finally block", good, True)):
        s.text(170, y0 + 16, title, "cap sm mute")
        for i, (t, sub) in enumerate(cards):
            x, y = 2 + (i % 2) * 170, y0 + 28 + (i // 2) * 56
            hue = "acc" if (not ok and i == 2) else "mint" if (ok and i >= 2) else "stone" if i == 3 else "sky"
            s.card(x, y, 166, 46, t, hue, sub=sub)
    return s.svg()

FIG1 = figure("With no finally block, the thread ended and the lock stayed held",
              "The steps of two versions of `post` when `add` throws an exception, from left to right in time.",
              leak(True), leak(False),
              "From `LeakedLock` on the test Mac, three runs for the first version and one run with `-Pargs=finally`.")

# ------------------------------------------------------------------ part 3: Condition
J_PUT = """private final ReentrantLock lock = new ReentrantLock();
private final Condition notFull = lock.newCondition();    // waiters wait here for room
private final Condition notEmpty = lock.newCondition();   // cooks wait here for a ticket

public void put(T ticket) throws InterruptedException {
    lock.lock();
    try {
        while (items.size() == capacity) notFull.await();   // releases the lock while it waits
        items.addLast(ticket);
        notEmpty.signal();                                   // wake one cook
    } finally {
        lock.unlock();
    }
}"""
K_PUT = """private val lock = ReentrantLock()
private val notFull = lock.newCondition()      // waiters wait here for room
private val notEmpty = lock.newCondition()     // cooks wait here for a ticket

fun put(ticket: T) = lock.withLock {
    while (items.size == capacity) notFull.await()   // releases the lock while it waits
    items.addLast(ticket)
    notEmpty.signal()                                 // wake one cook
}"""

S2 = f"""Give each reason to wait its own `Condition`, and one `signal()` wakes a thread of the correct kind.

In the kitchen of the lesson on `wait()`, waiter threads clip order tickets to a rail, and cook threads take them. A full rail makes the waiters wait, and an empty rail makes the cooks wait. A monitor has one wait set for the two kinds, so that lesson used `notifyAll()`.

A `Condition` is a queue of threads that wait for one change. `lock.newCondition()` makes one, and a lock can have many. `await()` does the work of `wait()`: it releases the lock, parks the thread, and takes the lock again before it returns. `signal()` and `signalAll()` do the work of `notify()` and `notifyAll()`.

The rail gets two conditions: `notFull` for the waiters and `notEmpty` for the cooks. This is `put`:

{pair(J_PUT, K_PUT)}

Only cooks wait on `notEmpty`, and one new ticket lets one cook continue. So one `signal()` is enough.

`WakeupCount` measures the difference. Four waiters and four cooks move 20,000 tickets through a rail with room for one ticket. A wake-up is wasted when a thread wakes, tests its loop, and must wait again. On the test Mac, one run printed:

```text
one condition, signalAll():        wasted wake-ups:    82,026   (375 ms)
notFull + notEmpty, signal():      wasted wake-ups:        35   (121 ms)
```

In three runs, one condition wasted 42,360 to 82,026 wake-ups and took 259 to 375 ms. Two conditions wasted 27 to 35 wake-ups and took 121 to 125 ms. The times change with the load of the computer.

The count is not zero, so the rules of `wait()` stay:

- Wait in a `while` loop. The documentation of `Condition` permits a wake-up with no signal.
- Call `await()` and `signal()` only with the lock held. In a test, each call with no lock threw `IllegalMonitorStateException`.
- Do not call `wait()` or `notify()` on a `Condition`. The code compiles, and in a test it threw `IllegalMonitorStateException`.

A wait can have a time limit. `awaitNanos(n)` waits n nanoseconds at most, and it returns the time that is left.

Next action: run the box below, and compare the two counts."""

def wakeups(two):
    """Two waiters and two cooks in wait, at the same places in the two panels. two: each kind has its own condition."""
    def draw(s, x, y):
        s.card(x + 95, y, 130, 34, "signal()" if two else "signalAll()", "stone")
        mid = [x + c for c in (40, 112, 208, 280)]
        if two:
            s.rect(x, y + 76, 152, 70, "card").rect(x + 168, y + 76, 152, 70, "card")
            s.text(x + 76, y + 136, "notFull", "cap").text(x + 244, y + 136, "notEmpty", "cap")
        else:
            s.rect(x, y + 76, 320, 70, "card acc")
            s.text(x + 160, y + 136, "one Condition for all", "cap on-acc")
        for i, m in enumerate(mid):
            s.card(m - 33, y + 84, 66, 32, "cook" if i > 1 else "waiter", "mint" if i > 1 else "sky")
            if i == 2 or not two:
                s.line(x + 160 + (m - x - 160) * 0.42, y + 37, m, y + 71, "ln", True)
        s.text(x + 160, y + 170, "35 wasted wake-ups" if two else "82,026 wasted wake-ups", "lbl num")
    return draw

aria2 = ("Two panels with two waiters and two cooks that wait. With one condition, all four are in one queue, and signalAll wakes each of them: "
         "82,026 wasted wake-ups. With the conditions notFull and notEmpty, the cooks have their own queue, and signal wakes one cook: 35 wasted wake-ups.")
FIG2 = figure("With one condition each thread wakes, and with two conditions only one cook wakes",
              "A new ticket is on the rail. An arrow means: this thread wakes.",
              compare(aria2, 176, ("One condition", wakeups(False)), ("Two conditions", wakeups(True))),
              compare(aria2, 176, ("One condition", wakeups(False)), ("Two conditions", wakeups(True)), wide=False),
              "One run of `WakeupCount` on the test Mac, with four waiters and four cooks. In three runs: 42,360 to 82,026 wasted wake-ups with one condition, and 27 to 35 with two. Your numbers will be different.")

# ------------------------------------------------------------------ part 4: readers share
J_RW = """private final ReentrantReadWriteLock rw = new ReentrantReadWriteLock();
private final Map<String, BigDecimal> rates = new HashMap<>();   // guarded by rw

BigDecimal rate(String pair) {
    rw.readLock().lock();                 // many threads can hold this lock at the same time
    try {
        return rates.get(pair);
    } finally {
        rw.readLock().unlock();
    }
}

void replaceAll(Map<String, BigDecimal> fresh) {
    rw.writeLock().lock();                // waits until no reader and no writer holds the lock
    try {
        rates.clear();
        rates.putAll(fresh);
    } finally {
        rw.writeLock().unlock();
    }
}"""
K_RW = """private val rw = ReentrantReadWriteLock()
private val rates = HashMap<String, BigDecimal>()    // guarded by rw

fun rate(pair: String): BigDecimal? = rw.read {     // many threads can hold this lock at the same time
    rates[pair]
}

fun replaceAll(fresh: Map<String, BigDecimal>) = rw.write {   // waits until no reader and no writer holds the lock
    rates.clear()
    rates.putAll(fresh)
}"""

S3 = f"""Use a `ReentrantReadWriteLock` when many threads read, each read is long, and writes are rare. Many threads can hold its read lock at the same time. Its write lock is exclusive: it waits until no reader and no writer holds the lock.

The bank keeps a table of exchange rates. For a currency pair such as `EURUSD`, the table says how many dollars one euro costs. Each cash machine reads the table, and a refresh job replaces the rates:

{pair(J_RW, K_RW)}

How much do the readers gain? `ReadersShare` starts eight reader threads and no writer. Each thread reads 25 times, and each read stays in the lock for 10 ms. On the test Mac, one run printed these lines. A third line of the output belongs to the last part of this lesson:

```text
8 readers, 25 reads each, each read takes 10 ms in the lock
  ReentrantLock     2,642 ms
  read lock           339 ms
```

With the plain lock, the 200 reads ran one after the other. With the read lock, the eight threads read at the same time. Three runs gave 2,642 to 2,679 ms and 339 to 346 ms.

Is a read lock always faster? No. With `-Pargs=fast`, each read is one field, and the threads read for 1 second. Three runs gave these numbers:

- The plain `ReentrantLock` did 69 to 73 million reads.
- The read lock did 2.3 to 2.9 million reads, 25 to 30 times fewer.

A probable cause: each reader writes to the count of readers in the lock, and the cores compete for that piece of memory. A read lock pays only when the read is long compared with the cost of the lock. Measure before you change a lock.

Next action: run the box below, and compare the two times."""

def blocks(s, spots, w, h, cls):
    """Many equal blocks as one shape, so that a group of blocks can have the one accent."""
    s.acc += "acc" in cls.split()
    s.out.append(f'<path class="bar {cls}" d="' + "".join(f"M{x:g} {y:g}h{w:g}v{h:g}h{-w:g}Z" for x, y in spots) + '"/>')

def reads(shared):
    """Eight reader rows in the time of eight reads. One read of 10 ms is 40 units wide."""
    def draw(s, x, y):
        for r in range(8):
            s.line(x, y + r * 15 + 6.5, x + 320, y + r * 15 + 6.5, "axis")
        if shared:
            blocks(s, [(x + c * 40, y + r * 15) for r in range(8) for c in range(1, 8)], 40, 13, "mint")
            blocks(s, [(x, y + r * 15) for r in range(8)], 40, 13, "acc")
        else:
            blocks(s, [(x + r * 40, y + r * 15) for r in range(8)], 40, 13, "sky")
        s.text(x, y + 140, "all 200 reads", "cap", "start").text(x + 320, y + 140, "339 ms" if shared else "2,642 ms", "lbl num", "end")
    return draw

aria3 = ("Two panels with eight reader rows and the same short time. With the plain lock, the reads form a stair: one reader at a time, "
         "and 200 reads take 2,642 milliseconds. With the read lock, the eight readers read at the same time in each moment, and 200 reads take 339 milliseconds.")
FIG3 = figure("With a plain lock the readers take turns, and with a read lock they read together",
              "One row for each of the eight readers, and one block for each read of 10 ms. The two panels show the same short time.",
              compare(aria3, 146, ("ReentrantLock", reads(False)), ("Read lock", reads(True))),
              compare(aria3, 146, ("ReentrantLock", reads(False)), ("Read lock", reads(True)), wide=False),
              "One run of `ReadersShare` on the test Mac. The order of the readers in the stair is an example. With reads of one field, the read lock did 25 to 30 times fewer reads than the plain lock.")

# ------------------------------------------------------------------ part 5: the upgrade
J_UPGRADE = """// Stops the first time a pair is not in the table
rw.readLock().lock();
try {
    BigDecimal r = rates.get(pair);
    if (r != null) return r;
    rw.writeLock().lock();         // waits until each reader leaves, and this thread is a reader
    try {
        r = loader.apply(pair);
        rates.put(pair, r);
        return r;
    } finally {
        rw.writeLock().unlock();
    }
} finally {
    rw.readLock().unlock();
}"""
K_UPGRADE = """// Stops the first time a pair is not in the table
rw.readLock().lock()
try {
    val r = rates[pair]
    if (r != null) return r
    rw.writeLock().lock()         // waits until each reader leaves, and this thread is a reader
    try {
        return loader(pair).also { rates[pair] = it }
    } finally {
        rw.writeLock().unlock()
    }
} finally {
    rw.readLock().unlock()
}"""

S4 = f"""Release the read lock before you ask for the write lock. A `ReentrantReadWriteLock` cannot change a read lock into a write lock.

The trap is a rate that is not in the table. The usual first code reads with the read lock. For a missing rate, it takes the write lock and loads the rate:

{pair(J_UPGRADE, K_UPGRADE)}

This is an upgrade: the thread asks for the write lock while it holds the read lock. The write lock waits until each reader leaves. This thread is a reader, and it does not leave before it gets the write lock. So the thread waits for itself, without end.

`UpgradeDeadlock` tries the upgrade with a time limit of 1 second. On the test Mac, three runs printed:

```text
holding the read lock, read holds = 1
write lock while holding a read lock, after 1 s: false
downgraded: write locked = false, read holds = 1
```

The JVM does not report this wait. With `-Pargs=hang`, the demo calls `lock()` with no time limit. Its thread dump showed `main` in `WAITING (parking)` at `ReentrantReadWriteLock$WriteLock.lock`, and no line with the word "deadlock". In a second test, `findDeadlockedThreads()` returned `null` for one thread that tried the upgrade. It also returned `null` for two such threads on one lock.

The fix has three steps:

1. Release the read lock.
2. Take the write lock.
3. Read the table again. A second thread can load the rate between step 1 and step 2.

The opposite direction is a downgrade, and the lock permits it. With the write lock held, take the read lock, and then release the write lock. The last line of the output shows this.

Kotlin has the helpers `read` and `write`. A `write` block in a `read` block does not stop: its documentation says that `write` first releases the read locks of the thread. That is not one atomic step, so read the table again in the `write` block.

Next action: run the box below, and find the line with `false`."""

def upgrade(wide):
    label = ("Two flows. The upgrade: a thread holds the read lock, so the lock has one reader. It asks for the write lock, which needs zero "
             "readers. The thread waits for itself with no end. The fix: release the read lock, take the write lock, and read the table again before the load.")
    bad = [("Holds the read lock", "readers: 1"), ("Asks for the write lock", "needs readers: 0"), ("Waits for itself", "with no end")]
    good = [("Releases the read lock", "readers: 0"), ("Takes the write lock", "alone in the lock"), ("Reads again, then loads", "one load for each pair")]
    if wide:
        s = Svg(700, 172, label)
        for y0, title, cards, ok in ((0, "The upgrade", bad, False), (88, "The fix", good, True)):
            s.text(350, y0 + 16, title, "cap mute")
            for i, (t, sub) in enumerate(cards):
                x = 10 + i * 232
                hue = "acc" if (not ok and i == 2) else "mint" if ok else "sky"
                s.card(x, y0 + 26, 216, 46, t, hue, sub=sub)
                if i:
                    s.line(x - 14, y0 + 49, x - 2, y0 + 49, "ln", head=True)
        return s.svg()
    s = Svg(340, 400, label)
    for y0, title, cards, ok in ((0, "The upgrade", bad, False), (204, "The fix", good, True)):
        s.text(170, y0 + 16, title, "cap sm mute")
        for i, (t, sub) in enumerate(cards):
            y = y0 + 26 + i * 60
            hue = "acc" if (not ok and i == 2) else "mint" if ok else "sky"
            s.card(55, y, 230, 46, t, hue, sub=sub)
            if i:
                s.line(170, y - 13, 170, y - 2, "ln", head=True)
    return s.svg()

FIG4 = figure("A thread with the read lock waits for a write lock that needs zero readers",
              "The steps of one thread that finds no rate in the table. Top: the upgrade. Bottom: the fix.",
              upgrade(True), upgrade(False),
              "On the test Mac, `tryLock` with a limit of 1 second returned `false` for the upgrade in three runs of `UpgradeDeadlock`.")

# ------------------------------------------------------------------ part 6: StampedLock
J_OPT = """long stamp = lock.tryOptimisticRead();   // 1. no lock, only a version number
long b = buy, s = sell;                  // 2. copy the two prices into locals
if (!lock.validate(stamp)) {             // 3. a writer came: the copies can be torn
    stamp = lock.readLock();             // 4. read again with a read lock
    try { b = buy; s = sell; } finally { lock.unlockRead(stamp); }
}
return new EuroPrices(b, s);             // 5. use the locals only after validate"""
K_OPT = """var stamp = lock.tryOptimisticRead()     // 1. no lock, only a version number
var b = buy; var s = sell                // 2. copy the two prices into locals
if (!lock.validate(stamp)) {             // 3. a writer came: the copies can be torn
    stamp = lock.readLock()              // 4. read again with a read lock
    try { b = buy; s = sell } finally { lock.unlockRead(stamp) }
}
return EuroPrices(b, s)                  // 5. use the locals only after validate"""

S5 = f"""For data with very many short reads and rare writes, read with no lock, and then check. This is the optimistic read of `StampedLock`.

Why not the read lock? In the test with reads of one field, the read lock did 2.3 to 2.9 million reads in 1 second. An optimistic read writes nothing to the lock, and in the same test it did about 2 billion reads. No thread wrote in that test, so this number is not the speed of a real program.

The bank has two prices for the euro: it buys at one price and sells 2 cents higher. A reader must not see a new buy price with an old sell price:

{pair(J_OPT, K_OPT)}

`tryOptimisticRead()` returns a stamp: a version number of the lock, or 0 if a writer holds the lock. The code copies the two prices with no lock. Then `validate(stamp)` answers one question: did a writer take the lock after this stamp? If it returns `false`, the code reads again with a read lock.

Between the stamp and the check, the copies can be torn: one price is new and one price is old. So the code must not use the copies before `validate` returns `true`.

`OptimisticRead` tests this. A writer changes the two prices in a loop, and a reader reads for 1 second. On the test Mac, one run printed:

```text
reads: 8,375,694   failed validate(): 2,163,327   torn pairs caught: 38,667   torn pairs that passed validate(): 0
```

In three runs, `validate()` returned `false` for 2.08 to 2.19 million of 8.1 to 8.4 million reads. It caught 38,667 to 65,878 torn pairs, and no torn pair passed.

The limits:

- `StampedLock` is not reentrant. In a test, a thread with the write lock asked for it again, and got no lock in 1 second.
- It has no `Condition`.
- Each unlock call needs the stamp of its lock call.

Use it for a small group of fields with very many reads. First measure that the read lock is the cost.

Next action: run the box below, and read the last number of the line."""

def optimistic(wide):
    label = ("Three parties: the reader, the StampedLock with the two prices, and the writer. The reader takes a stamp and copies the buy price. "
             "Then the writer takes the lock and changes the two prices. The reader copies the sell price and asks validate. "
             "validate returns false, and the reader reads again with a read lock.")
    return sequence(label, [("Reader", "sky"), (("Lock and two prices", "Lock, prices"), "lilac"), ("Writer", "peach")], [
        ("call", 0, 1, "takes a stamp"),
        ("call", 0, 1, "copies the buy price"),
        ("call", 2, 1, "changes the two prices"),
        ("call", 0, 1, "copies the sell price"),
        ("reply*", 1, 0, "validate(): false"),
        ("note", 0, "reads again", "sky", "with a read lock"),
    ], wide)

FIG5 = figure("A writer came between the stamp and the check, so validate() returns false",
              "One optimistic read that fails, from the top down. The two copies are torn: the buy price is old, and the sell price is new.",
              optimistic(True), optimistic(False),
              "One run of `OptimisticRead` on the test Mac: `validate()` returned `false` for 2,163,327 of 8,375,694 reads. It caught 38,667 torn pairs, and 0 passed. Your numbers will be different.")

# ------------------------------------------------------------------ worked example, drill, compare
J_ACCT = """class AccountLocks {
    private final ConcurrentHashMap<String, ReentrantLock> locks = new ConcurrentHashMap<>();

    <T> T withAccount(String accountId, Duration maxWait, Supplier<T> action) throws InterruptedException {
        // 1. one lock for each account, made one time
        ReentrantLock lock = locks.computeIfAbsent(accountId, id -> new ReentrantLock());
        // 2. wait for a limited time; an interrupt also ends the wait
        if (!lock.tryLock(maxWait.toNanos(), TimeUnit.NANOSECONDS)) {
            throw new AccountBusyException(accountId);    // 3. busy: the caller tries again later
        }
        try {
            return action.get();                          // 4. the work in the lock
        } finally {
            lock.unlock();                                // 5. always release
        }
    }
}"""
K_ACCT = """class AccountLocks {
    private val locks = ConcurrentHashMap<String, ReentrantLock>()

    fun <T> withAccount(accountId: String, maxWait: Duration, action: () -> T): T {
        // 1. one lock for each account, made one time
        val lock = locks.computeIfAbsent(accountId) { ReentrantLock() }
        // 2. wait for a limited time; an interrupt also ends the wait
        if (!lock.tryLock(maxWait.toNanos(), TimeUnit.NANOSECONDS)) {
            throw AccountBusyException(accountId)         // 3. busy: the caller tries again later
        }
        try {
            return action()                               // 4. the work in the lock
        } finally {
            lock.unlock()                                 // 5. always release
        }
    }
}"""
J_STRIPE = """private static final ReentrantLock[] stripes = new ReentrantLock[256];
static {
    for (int i = 0; i < stripes.length; i++) stripes[i] = new ReentrantLock();
}

static ReentrantLock lockFor(String accountId) {
    return stripes[Math.floorMod(accountId.hashCode(), stripes.length)];   // two accounts can share a stripe
}"""
K_STRIPE = """private val stripes = Array(256) { ReentrantLock() }

fun lockFor(accountId: String): ReentrantLock =
    stripes[Math.floorMod(accountId.hashCode(), stripes.size)]          // two accounts can share a stripe"""

J_DRILL = """class Buffer<T> {
    private final ReentrantLock lock = new ReentrantLock();
    private final Condition notFull = lock.newCondition();
    private final Condition notEmpty = lock.newCondition();
    private final Deque<T> items = new ArrayDeque<>();
    private final int capacity;

    Buffer(int capacity) { this.capacity = capacity; }

    void put(T item) throws InterruptedException {
        lock.lock();
        try {
            while (items.size() == capacity) notFull.await();
            items.addLast(item);
            notEmpty.signal();
        } finally {
            lock.unlock();
        }
    }

    T take() throws InterruptedException {
        lock.lock();
        try {
            while (items.isEmpty()) notEmpty.await();
            T head = items.removeFirst();
            notFull.signal();
            return head;
        } finally {
            lock.unlock();
        }
    }
}"""
K_DRILL = """class Buffer<T>(private val capacity: Int) {
    private val lock = ReentrantLock()
    private val notFull = lock.newCondition()
    private val notEmpty = lock.newCondition()
    private val items = ArrayDeque<T>()

    fun put(item: T) = lock.withLock {
        while (items.size == capacity) notFull.await()
        items.addLast(item)
        notEmpty.signal()
    }

    fun take(): T = lock.withLock {
        while (items.isEmpty()) notEmpty.await()
        items.removeFirst().also { notFull.signal() }
    }
}"""
J_RATE = """BigDecimal rate(String pair) {
    rw.readLock().lock();
    try {
        BigDecimal r = rates.get(pair);
        if (r != null) return r;            // 1. the usual path, with the read lock
    } finally {
        rw.readLock().unlock();             // 2. release BEFORE the write lock
    }
    rw.writeLock().lock();
    try {
        BigDecimal r = rates.get(pair);     // 3. read again with the write lock
        if (r == null) {
            r = loader.apply(pair);
            rates.put(pair, r);
        }
        return r;
    } finally {
        rw.writeLock().unlock();
    }
}"""
K_RATE = """fun rate(pair: String): BigDecimal = rw.read {
    rates[pair] ?: rw.write {
        // write {} released the read lock first, so a second thread can be faster: read again
        rates.getOrPut(pair) { loader(pair) }
    }
}"""

# ------------------------------------------------------------------ the record
L = {
 "id": "conc-07",
 "format": 2,
 "title": "Explicit locks: ReentrantLock, Condition, ReadWriteLock",
 "minutes": 70,
 "goal": "By the end, you can use a `ReentrantLock` with `tryLock`, `lockInterruptibly` and `unlock()` in a `finally` block. You can give each reason to wait its own `Condition`. You can use a read-write lock without the upgrade that waits without end.",
 "before": [
  {"id": "conc-04", "idea": "A `synchronized` block releases its monitor when the block ends, also after an exception."},
  {"id": "conc-05", "idea": "A thread waits in a `while` loop around `wait()`, and one monitor with two kinds of threads that wait needs `notifyAll()`."},
  {"id": "conc-02", "idea": "`interrupt()` asks a thread to stop, and a thread that is `BLOCKED` at a `synchronized` block does not react to it."}
 ],
 "warmup": {
  "q": "Eight threads read one field for 1 second, and no thread writes. Each read takes a lock. With one `ReentrantLock`, the threads do about 71 million reads. How many reads do they do with the read lock of a `ReentrantReadWriteLock`?",
  "options": ["About 8 times as many, because the eight readers share the lock", "About the same number, because no thread writes", "About half as many", "About 25 times fewer"],
  "answer": 3,
  "why": "On the test Mac, the read lock did 2.3 to 2.9 million reads in three runs, and the plain lock did 69 to 73 million. A read lock pays when each read is long: with reads of 10 ms, eight readers took 339 ms in place of 2,642 ms. Your numbers will be different."
 },
 "sections": [
  {"h": "A lock that gives up: tryLock and lockInterruptibly", "body": S0, "figure": FIG0,
   "refs": [{"title": "ReentrantLock (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/concurrent/locks/ReentrantLock.html", "kind": "docs"}],
   "try": {"title": "Wait for a busy lock in three ways", "minutes": 4,
    "steps": ["Read `TryLockDemo`, and write which thread you expect to print the last line.",
              "Run the command of the box from the `labs` folder.",
              "Add `-Pargs=2000` to the command, and run it again. The cash machine now waits 2,000 ms at most."],
    "code": jv("TryLockDemo"),
    "expect": "The cash machine answers at about 200 ms. The statement thread stops at the interrupt, at about 410 ms. The teller prints the last line at about 1,400 ms, with `interrupted=true`. With `-Pargs=2000`, the cash machine prints `got the lock` at about 1,400 ms: on the test Mac, at 1,396 ms. Your times will be different."}},
  {"h": "Put each unlock() in a finally block", "body": S1, "figure": FIG1,
   "try": {"title": "Lose a lock, then keep it safe", "minutes": 4,
    "steps": ["Read `post` and `postSafe` in `LeakedLock`, and find the line that does not run after an exception.",
              "Run the command of the box, and read the three lines.",
              "Add `-Pargs=finally` to the command, and run it again."],
    "code": jv("LeakedLock"),
    "expect": "The first run prints `lock held: true` and `teller-2 got no lock in 1 second`. The thread `teller-1` is `TERMINATED`, and no thread can release its lock. With `-Pargs=finally`, the demo prints `lock held: false` and `teller-2 got the lock`. On the test Mac, three runs of the first form gave the same lines."}},
  {"h": "One Condition for each reason to wait", "body": S2, "figure": FIG2,
   "refs": [{"title": "Condition (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/concurrent/locks/Condition.html", "kind": "docs"}],
   "try": {"title": "Count the wasted wake-ups", "minutes": 4,
    "steps": ["Read `put` and `take` in `WakeupCount`, and find the line that counts a wasted wake-up.",
              "Write which version you expect to waste more wake-ups, and how many times more.",
              "Run the command of the box two times, and compare the counts and the times."],
    "code": jv("WakeupCount"),
    "expect": "One condition with `signalAll()` wastes tens of thousands of wake-ups: 42,360 to 82,026 in three runs on the test Mac. Two conditions with `signal()` wasted 27 to 35. The second version also took less time: 121 to 125 ms in place of 259 to 375 ms. Your numbers will be different."}},
  {"h": "Readers share a read lock", "body": S3, "figure": FIG3,
   "refs": [{"title": "ReentrantReadWriteLock (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/concurrent/locks/ReentrantReadWriteLock.html", "kind": "docs"}],
   "try": {"title": "Read with a plain lock and with a read lock", "minutes": 4,
    "steps": ["Read `read` in `ReadersShare`, and find the three kinds of lock.",
              "Run the command of the box, and compare the first two times.",
              "Add `-Pargs=fast` to the command, and run it again. Compare the first two counts."],
    "code": jv("ReadersShare"),
    "expect": "With reads of 10 ms, the plain lock takes about 2.6 seconds, and the read lock takes about 0.34 seconds. With `-Pargs=fast`, the order is the opposite. On the test Mac, the plain lock did 69 to 73 million reads, and the read lock did 2.3 to 2.9 million. The third line is the optimistic read of the last part. Your numbers will be different."}},
  {"h": "A read lock does not become a write lock", "body": S4, "figure": FIG4,
   "try": {"title": "Try an upgrade, then a downgrade", "minutes": 4,
    "steps": ["Run `UpgradeDeadlock` with the command of the box, and read the three lines.",
              "Run the Kotlin twin. Its last line comes from a `write` block in a `read` block.",
              "Add `-Pargs=hang` to the Java command, and run it. In a second terminal, run `jcmd <pid> Thread.print` with the PID that the demo prints.",
              "Find `main` in the dump. Then stop the demo with Ctrl+C."],
    "code": jv("UpgradeDeadlock"),
    "expect": "The demo prints `write lock while holding a read lock, after 1 s: false`, and then `downgraded: write locked = false, read holds = 1`. The Kotlin twin adds `kotlin write {} inside read {}: write locked = true, read holds = 0`. With `-Pargs=hang`, the dump shows `main` in `WAITING (parking)` at `WriteLock.lock`, and it reports no deadlock."}},
  {"h": "Read with no lock: the optimistic read of StampedLock", "body": S5, "figure": FIG5,
   "refs": [{"title": "StampedLock (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/concurrent/locks/StampedLock.html", "kind": "docs"}],
   "try": {"title": "Catch torn pairs with validate()", "minutes": 4,
    "steps": ["Read `OptimisticRead`. After each write, the sell price is the buy price plus 2.",
              "Write how many torn pairs you expect to pass `validate()`.",
              "Run the command of the box three times, and read the last number of each line."],
    "code": jv("OptimisticRead"),
    "expect": "Each run prints millions of reads, and the last number is 0. On the test Mac, three runs did 8.1 to 8.4 million reads. `validate()` returned `false` for 2.08 to 2.19 million of them, and 38,667 to 65,878 of those reads had a torn pair. Your numbers will be different."}}
 ],
 "analogy": "A reading room in a library has one door. Many people can read in the room at the same time. A librarian who moves the books waits until the room is empty, and then works alone with the door closed. That is a read-write lock. The upgrade is a reader who decides to move the books and waits in the room until the room is empty. The picture breaks at one point: a person sees the mistake and leaves, and a thread waits without end.",
 "in_your_world": "You meet these locks in a service that must answer in a fixed time. A request that waits at a `synchronized` block cannot give up, and a request with `tryLock` and a time limit can return \"busy, try again\". You meet `Condition` in each bounded queue, and the read-write lock in a cache that many requests read. Search your code for `.lock()`. Each call must be directly before a `try` with `unlock()` in its `finally` block.",
 "mistake": "The usual mistake is an `unlock()` that is not in a `finally` block. The code works for months. Then one rare exception skips the release, and each later request waits at `lock()` without end. In `LeakedLock`, the thread that held the lock ended, and the lock stayed held. Put `lock()` directly before `try` and `unlock()` first in `finally`, or use `withLock` in Kotlin.",
 "compare": {
  "title": "A cache with many readers in Java and Kotlin",
  "java": {"title": "Java", "src": J_RATE},
  "kotlin": {"title": "Kotlin", "src": K_RATE},
  "note": "The Java version must release the read lock before it takes the write lock, or it waits without end. The Kotlin version looks like an upgrade, and it does not stop. The Kotlin function `write` releases all read locks of the thread, takes the write lock, and takes the read locks again after the block. Its documentation says that this is not atomic, and that the code must check its condition again in the block. So the two versions read the table again: with a second `get` in Java, and with `getOrPut` in Kotlin. In a test with eight threads that asked for one missing pair, the Kotlin version called the loader one time."
 },
 "worked": {
  "title": "A lock for each account, with a time limit",
  "steps": [
   {"say": "Each change of an account checks the balance and then updates it, so the changes of one account must run one at a time. Changes of different accounts must not wait for each other. If one thread stays in the lock of an account, a second request for that account must give up after a short wait. Read the solution and its five numbered comments.",
    "code": J_ACCT, "lang": "java", "alt_code": K_ACCT, "alt_lang": "kotlin"},
   {"say": "A test program held the lock of `acc-1` for 500 ms. In three runs on the test Mac, a call for `acc-2` returned after 0 ms. A call for `acc-1` with a limit of 100 ms threw `AccountBusyException` after 103 to 109 ms. `tryLock` is before the `try`: if it returns `false`, the thread holds no lock, and the `finally` block must not run.",
    "code": "", "lang": ""},
   {"say": "Why not `synchronized (accountId)`? Two `String` objects with the same letters can be two different objects: in the test, `new String(\"acc-1\") == \"acc-1\"` was `false`. Then two requests for one account lock two objects and run at the same time. `synchronized` also has no time limit. A map from the id to a lock object has the two properties.",
    "code": "", "lang": ""},
   {"say": "One problem stays: the map gets one lock for each account that it sees, and it never gets smaller. A usual answer is lock striping: an array of locks with a fixed size, and the hash of the account id chooses the lock.",
    "code": J_STRIPE, "lang": "java", "alt_code": K_STRIPE, "alt_lang": "kotlin"},
   {"say": "Two accounts on one stripe now wait for each other. In the test, 8 of 1,000 account ids were on the stripe of `acc-1`. That costs speed, and the result stays correct. If a transfer holds two stripes, take them in the order of their index, as the lesson on deadlock shows. If the two accounts are on one stripe, take the lock one time.",
    "code": "", "lang": ""}
  ]
 },
 "lab": {
  "title": "A rail with two conditions, and a rate table that does not stop",
  "minutes": 15,
  "files": [f"{lab}/main/{P}/LockBuffer.java", f"{lab}/main/{P}/FxRateCache.java"],
  "run": "./gradlew :concurrency:test --tests 'workbench.concurrency.l07.*'",
  "steps": [
   "Run the tests, and read the messages. On the test Mac, all eight tests failed, and two of them stopped at a time limit.",
   "Write `LockBuffer` with one `ReentrantLock` and two conditions, `notFull` and `notEmpty`. Check the capacity in the constructor.",
   "Write `offer(item, timeout)`: wait with `notFull.awaitNanos(...)`, and return `false` when no time is left.",
   "Fix `FxRateCache.rate`: release the read lock, take the write lock, and read the table again before the loader call.",
   "Fix `snapshot` so that it reads all pairs with one read lock. Then run the tests three times."
  ],
  "hints": [
   "`awaitNanos` returns the nanoseconds that are left, and zero or less when the time is over. Keep that value, and give it to the next `awaitNanos` call in the loop.",
   "Start `put`, `take` and `offer` with `lock.lockInterruptibly()`, so that an interrupt also ends the wait for the lock. `await()` throws `InterruptedException` after an interrupt.",
   "The `HashMap` of the cache is correct: each access has the read lock or the write lock. Only the order of the two locks is wrong."
  ],
  "done_when": "All eight tests in `ExplicitLocksTest` pass in three runs in sequence."
 },
 "drill": {
  "title": "Write two conditions from memory",
  "minutes": 5,
  "prompt": "Close this page and the lab. In an empty file, write a bounded buffer with a `ReentrantLock` and two conditions. `put` waits while the buffer is full, and `take` waits while it is empty. Then compare your code with the answer. Check three things: each `unlock()` is in a `finally` block, each `await()` is in a `while` loop, and each method signals the other condition.",
  "answer": {"lang": "java", "src": J_DRILL, "alt": {"lang": "kotlin", "title": "Kotlin", "src": K_DRILL}}
 },
 "recap": [
  "`ReentrantLock` gives a thread a way out of a wait: `tryLock` with a time limit, and `lockInterruptibly`.",
  "The lock releases only in `unlock()`. Call `lock()` directly before `try` and `unlock()` first in `finally`, or use `withLock` in Kotlin.",
  "A `Condition` is one queue of threads that wait. With one condition for each reason to wait, `signal()` is enough. Keep the `while` loop.",
  "Readers share the read lock of a `ReentrantReadWriteLock`. It pays when each read is long, and it was slower for reads of one field.",
  "A read lock does not become a write lock. Release the read lock, take the write lock, and read again.",
  "An optimistic read of `StampedLock` takes no lock. Copy the fields, call `validate`, and use the copies only after it returns `true`."
 ],
 "quiz": [
  {"q": "The request of a cash machine needs the lock of the ledger. If it does not get the lock in 50 ms, it must tell the customer to try again. Which tool fits?",
   "options": ["`synchronized (ledger)`", "`ledger.lockInterruptibly()`", "`ledger.tryLock(50, TimeUnit.MILLISECONDS)`", "A `volatile boolean busy` flag that the code checks before `lock()`"],
   "answer": 2,
   "why": "`tryLock` with a time limit waits 50 ms at most, and returns `false` if the lock is still held. `lockInterruptibly` has no time limit, and `synchronized` cannot give up. The flag is check-then-act: a second thread can take the lock between the check and the `lock()` call."},
  {"q": "Kotlin code: `rw.read { if (cache[k] == null) rw.write { cache[k] = load(k) } }`. Two threads ask for the same missing key at the same time. What can occur?",
   "options": ["The two threads wait without end, because a read lock cannot become a write lock", "`load(k)` runs two times, because `write` releases the read lock first", "Nothing wrong: `write` makes the upgrade as one atomic step", "The second thread gets `IllegalMonitorStateException` from `write`"],
   "answer": 1,
   "why": "The Kotlin function `write` releases the read locks of the thread, takes the write lock, and takes the read locks again after the block. The two threads can see `null`, and then each thread loads in its turn. Check again in the `write` block, for example with `getOrPut`."},
  {"q": "A teammate replaces `notFull` and `notEmpty` with one `Condition changed`, and keeps `changed.signal()` in `put` and in `take`. Four waiters and four cooks use a rail with room for one ticket. What can occur?",
   "options": ["Nothing changes, because `signal()` wakes the thread that waited longest", "Tickets get lost, and the count at the end is too low", "The code throws, because two methods cannot share one `Condition`", "The kitchen stops, and all eight threads wait"],
   "answer": 3,
   "why": "With one queue for two kinds of threads, `signal()` can wake the wrong kind. That thread tests its loop and waits again, and the signal is gone. On the test Mac, this version stopped in five runs of five after 3 to 10 tickets, with all eight threads `WAITING`. With one condition, use `signalAll()`.",
   "from": "conc-05"},
  {"q": "With a `StampedLock`, the code calls `tryOptimisticRead()` and copies `buy` and `sell` into locals. What must it do before it uses the copies?",
   "options": ["Call `validate(stamp)`, and read again if it returns `false`", "Nothing, because the stamp guarantees that the two copies belong together", "Call `unlockRead(stamp)`, because each stamp needs an unlock call", "Call `tryConvertToWriteLock(stamp)`, so that no writer can come"],
   "answer": 0,
   "why": "An optimistic read takes no lock, so a writer can change the prices between the two copies. `validate` returns `true` only if no writer took the lock after the stamp. The code has no lock to release, because it took no lock."},
  {"q": "After one rare exception in a request, each later request waits at `ledger.lock()` without end. The thread dump reports no deadlock, and the thread of the failed request is gone. What is the most probable bug?",
   "options": ["A deadlock between the requests that wait", "The lock is not fair, so the requests that wait get no turn", "A path took the lock, and its `unlock()` is not in a `finally` block", "The JVM released the lock when the thread ended, and the dump is old"],
   "answer": 2,
   "why": "A `ReentrantLock` releases only in `unlock()`. If an exception skips that call, the lock stays held, also after its thread ends. In `LeakedLock`, the thread was `TERMINATED` and the lock was still held. A lock that is not fair still changes hands."}
 ],
 "flashcards": [
  {"front": "Where do `lock()` and `unlock()` go, relative to `try` and `finally`?", "back": "`lock()` on the line directly before `try`. `unlock()` as the first statement of `finally`. In Kotlin, `lock.withLock { }` does the two things."},
  {"front": "What does `lock.tryLock(50, TimeUnit.MILLISECONDS)` do when a second thread holds the lock?", "back": "It waits 50 ms at most. It returns `true` if it got the lock in that time, and `false` if not. An interrupt ends the wait with `InterruptedException`."},
  {"front": "A thread waits in `lockInterruptibly()`, and a second thread interrupts it. What occurs? And for a thread that waits at `synchronized`?", "back": "`lockInterruptibly()` ends at once with `InterruptedException`. The thread at `synchronized` waits until it gets the monitor, and sees its interrupt flag only then."},
  {"front": "Why is `signal()` enough in a bounded buffer with `notFull` and `notEmpty`?", "back": "Only one kind of thread waits on each condition, and one change lets one of them continue. Keep the `while` loop."},
  {"front": "A thread holds the read lock of a `ReentrantReadWriteLock` and calls `writeLock().lock()`. What occurs?", "back": "It waits without end, and the JVM reports no deadlock. Release the read lock first, take the write lock, and read again."},
  {"front": "After `long s = lock.tryOptimisticRead()` and the copies of the fields, what is the next step?", "back": "Call `lock.validate(s)`. If it returns `false`, a writer came: read the fields again with `lock.readLock()`."},
  {"front": "When does a read-write lock pay?", "back": "When many threads read, each read is long, and writes are rare. For reads of one field, the read lock did 25 to 30 times fewer reads than a plain lock on the test Mac."}
 ],
 "terms": [
  {"term": "ReentrantLock", "plain": "A lock object with the rules of `synchronized`, and with `tryLock`, a time limit, an interruptible wait and conditions."},
  {"term": "Hold count", "plain": "The number of times that the owner took a reentrant lock. The owner must release it the same number of times."},
  {"term": "Parked", "plain": "A thread that the JVM put to sleep until a second thread wakes it. Its state is `WAITING`."},
  {"term": "Condition", "plain": "A queue of threads that wait, and it belongs to one lock. `await()` releases the lock and waits, and `signal()` wakes one thread."},
  {"term": "Read-write lock", "plain": "A pair of locks: many threads can hold the read lock together, and one thread alone holds the write lock."},
  {"term": "Upgrade", "plain": "A request for the write lock from a thread that holds the read lock. `ReentrantReadWriteLock` does not permit it."},
  {"term": "Optimistic read", "plain": "A read of `StampedLock` that takes no lock and then checks with `validate` that no writer came."},
  {"term": "Torn read", "plain": "Copies of two or more fields with old and new values together, because a writer ran between the reads."}
 ],
 "explain_back": {
  "prompt": "A teammate asks: \"Must we replace all our `synchronized` blocks with `ReentrantLock`? I heard that it is faster.\" Explain your answer.",
  "answer": "No. The two locks let one thread in at a time, and the next owner sees the writes of the last owner. `synchronized` cannot forget the release, and a `ReentrantLock` with one `unlock()` outside a `finally` block can stay held without end. Change a lock only where the code needs a time limit, an interruptible wait, a fair lock or a second `Condition`. Speed is a reason only after a measurement of our own code."
 },
 "deeper": {
  "minutes": 10,
  "body": "Three more results from the test Mac, for the cases at the edge.\n\nA writer that waits stops new readers. In a test, one thread held the read lock of a `ReentrantReadWriteLock`, and a second thread waited for the write lock. A third thread then asked for the read lock with `tryLock` and a limit of 500 ms, and it got `false`. So a long read, then a writer, then more readers can make a queue, also with the default lock.\n\n`StampedLock` has the one upgrade of the JDK locks: `tryConvertToWriteLock(stamp)`. In a test, it returned a write stamp when the thread held the only read lock. With two read locks, it returned 0. So the code still needs the path with a release.\n\nA thread dump shows how these locks wait. A thread that waits for a `ReentrantLock` is in `LockSupport.park`, with the line `parking to wait for <...> (a java.util.concurrent.locks.ReentrantLock$NonfairSync)`. `NonfairSync` is the default mode: the lock does not promise an order. The documentation of [ReentrantLock](https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/concurrent/locks/ReentrantLock.html) says that a fair lock favors the thread that waited longest. It also says that programs with fair locks can be much slower.\n\nThe documentation of [StampedLock](https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/concurrent/locks/StampedLock.html) has a warning for the optimistic read: the fields can be \"wildly inconsistent\" before `validate`. So do not use the copies as an array index or as a loop limit before the check."
 },
 "sources": [
  {"title": "ReentrantLock (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/concurrent/locks/ReentrantLock.html"},
  {"title": "Condition (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/concurrent/locks/Condition.html"},
  {"title": "ReentrantReadWriteLock (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/concurrent/locks/ReentrantReadWriteLock.html"},
  {"title": "StampedLock (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/concurrent/locks/StampedLock.html"},
  {"title": "Kotlin standard library: ReentrantReadWriteLock.write", "url": "https://kotlinlang.org/api/core/kotlin-stdlib/kotlin.concurrent/write.html"}
 ]
}
# the stage: the lesson in six steps, at the top of the page (brief/gen/conc07_stage.py)
from conc07_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/conc-07.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
