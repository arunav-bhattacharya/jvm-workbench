"""Lesson conc-05, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/conc05.py

Each number in this lesson comes from a run on the test Mac (Apple M2 Max, 12 cores, macOS 27.0.1,
OpenJDK 25.0.5). The runs are listed in brief/retrofit/conc-05.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, sequence, figure, tw

lab = "labs/concurrency/src"
P = "java/workbench/concurrency/l05"
K = "kotlin/workbench/concurrency/l05"
read = lambda p: (ROOT / p).read_text()
demo = lambda name: f"./gradlew :concurrency:demo -Pmain=workbench.concurrency.l05.{name}"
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
def body(*blocks):
    return "\n\n".join(blocks)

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
    s.text(max(tw(ref[1], "cap sm") / 2 + 4, xr), 13, ref[1], "cap sm mute")
    for i, (name, a, b, txt, hue) in enumerate(rows):
        y = 26 + i * 46
        s.text(10, y + 15, name, "lbl", "start")
        s.rect(10 + span * a / top, y + 20, max(2, span * (b - a) / top), 18, "bar " + hue, rx=3)
        s.line(xr, y + 21, xr, y + 42, "ln-r")
        s.text(330, y + 34, txt, "lbl num", "end")
    return s.svg()

# ------------------------------------------------------------------ part 1: the guarded block
S0 = body(
"Call `lock.wait()` in a `synchronized` block, and the thread sleeps with no CPU use until a second thread calls `lock.notifyAll()`.",
"The example is the kitchen of a restaurant. Waiter threads clip each order to a rail, and cook threads take the oldest order from it. The rail is a queue, and one lock guards it. The question is how a cook waits at an empty rail.",
"The first idea is a loop that looks again and again. This is a busy wait: the thread stays `RUNNABLE` and keeps one core busy. The better idea is a guarded block. It holds the lock, tests a condition, and waits until the condition is true:",
pair('''String nextOrder() throws InterruptedException {
    synchronized (lock) {
        while (rail.isEmpty()) {
            lock.wait();               // give the lock back, sleep, take the lock again
        }
        return rail.removeFirst();     // the rail has an order, and the thread holds the lock
    }
}''', '''fun nextOrder(): String {
    synchronized(lock) {               // lock is a java.lang.Object: Any has no wait()
        while (rail.isEmpty()) {
            lock.wait()                // give the lock back, sleep, take the lock again
        }
        return rail.removeFirst()      // the rail has an order, and the thread holds the lock
    }
}'''),
"`wait()` does three things in sequence:",
"""1. It releases the monitor of `lock`, so that a waiter can enter its own block.
2. It puts the thread to sleep, in the state `WAITING`.
3. After a wake-up, it takes the monitor again, and only then it returns.""",
"A waiter does the second half, with the same lock:",
pair('''void add(String order) {
    synchronized (lock) {
        rail.addLast(order);           // change the data first
        lock.notifyAll();              // then wake each thread that waits on lock
    }
}''', '''fun add(order: String) {
    synchronized(lock) {
        rail.addLast(order)            // change the data first
        lock.notifyAll()               // then wake each thread that waits on lock
    }
}'''),
"`BusyWaitDemo` lets two cooks wait 1 second for the first order. One cook spins on a flag, and one cook waits in a guarded block. On the test Mac (Apple M2 Max, 12 cores, JDK 25), it printed:",
"""```text
the spinning cook used about 1016 ms of CPU to wait 1 s
the waiting cook used about 0 ms of CPU to wait 1 s
```""",
"In three runs, the cook that spins used 1,003 to 1,018 ms of CPU time. The cook in `wait()` used 0 ms each time.",
"Next action: run the box below, and compare the two CPU times.")

def guarded(wide):
    label = ("Three parties: the cook, the lock and the waiter. The cook takes the lock and finds the rail empty. It calls wait, and wait "
             "releases the lock. The cook sleeps. The waiter takes the free lock, adds an order, calls notifyAll and gives the lock back. "
             "The cook takes the lock again, and only then wait returns.")
    return sequence(label, [("Cook", "mint"), ("Lock", "butter"), ("Waiter", "sky")], [
        ("call", 0, 1, "takes it: rail empty"),
        ("call*", 0, 1, "wait() releases it"),
        ("note", 0, "sleeps", "stone", "WAITING"),
        ("call", 2, 1, "takes the free lock"),
        ("note", 2, "adds an order", "sky", "notifyAll()"),
        ("call", 2, 1, "gives it back"),
        ("call", 0, 1, "takes it again"),
        ("note", 0, "wait() returns", "mint"),
    ], wide)

FIG0 = figure("wait() gives the lock back, so the waiter can add the order",
              "The cook, the lock and the waiter, from the top down.",
              guarded(True), guarded(False),
              "One run of `BusyWaitDemo` on the test Mac, with a wait of 1 second. The cook in `wait()` used 0 ms of CPU, and the cook that spins used 1,016 ms. In three runs: 0 ms, and 1,003 to 1,018 ms.")

# ------------------------------------------------------------------ part 2: the while loop (video)
S1 = body(
"Put each `wait()` in a `while` loop that tests the condition again. A thread that wakes has no promise that the condition is true.",
"With one cook, an `if` passes each test:",
pair('''synchronized (lock) {
    if (rail.isEmpty()) lock.wait();   // tests one time, before the wait
    return rail.removeFirst();
}''', '''synchronized(lock) {
    if (rail.isEmpty()) lock.wait()    // tests one time, before the wait
    return rail.removeFirst()
}'''),
"`IfInsteadOfWhile` has two cooks in `wait()` and one order. A waiter adds the order and calls `notifyAll()`. On the test Mac, the demo printed:",
"""```text
cook-1 took order-1
cook-2 failed: java.util.NoSuchElementException
```""",
"`notifyAll()` woke two cooks for one order:",
"""1. The two cooks find the rail empty, and each calls `wait()`.
2. The waiter adds `order-1` and calls `notifyAll()`. The two cooks wake.
3. Cook 1 gets the lock first, and it takes `order-1`.
4. Cook 2 gets the lock next. Its `if` ran before the wait, so it calls `removeFirst()` on an empty rail.""",
"In three runs, cook 2 failed each time, and the sequence of the two lines changed. With `while` in place of `if`, cook 2 tests the rail again, finds it empty, and waits. In three runs with `while`, cook 2 then took a second order.",
"One cook needs the loop also. The Javadoc of `Object.wait` says that a thread can wake with no notification, no interrupt and no timeout. This is a spurious wakeup. The Javadoc tells you to test the condition again and to continue the wait.",
"The limit: a wake-up is a hint that the data changed. It is not a promise about the data.",
"Next action: run the box below, and then change `if` to `while`.")

def steal(wide):
    label = ("Sequence with three threads. Cook 1 and cook 2 call wait() on an empty rail. The waiter adds one order and calls "
             "notifyAll(). Cook 1 takes the order. Cook 2 then calls removeFirst() on the empty rail, and gets a NoSuchElementException.")
    if wide:
        s = Svg(700, 250, label)
        cols = (122, 350, 578)
        for x, name in zip(cols, ("cook-1", "waiter", "cook-2")):
            s.text(x, 14, name, "cap mute")
            s.line(x, 22, x, 244, "ln-b")
        s.card(22, 30, 200, 44, "wait()", "stone", sub="the rail is empty")
        s.card(478, 30, 200, 44, "wait()", "stone", sub="the rail is empty")
        s.card(250, 86, 200, 44, "notifyAll()", "sky", sub="after it adds order-1")
        s.card(22, 142, 200, 44, "takes order-1", "mint", sub="the rail is empty again")
        s.card(478, 198, 200, 44, "removeFirst()", "acc", sub="NoSuchElementException")
        return s.svg()
    s = Svg(340, 222, label)
    rows = (("cook-1 and cook-2: wait()", "the rail is empty", "stone"), ("waiter: notifyAll()", "after it adds order-1", "sky"),
            ("cook-1: takes order-1", "the rail is empty again", "mint"), ("cook-2: removeFirst()", "NoSuchElementException", "acc"))
    for i, (name, sub, hue) in enumerate(rows):
        y = 4 + i * 55
        s.card(10, y, 320, 44, name, hue, sub=sub)
        if i:
            s.line(170, y - 10, 170, y - 3, "ln", head=True)
    return s.svg()

FIG1 = figure("Cook 2 woke after cook 1 took the one order, and its if did not test the rail again",
              "The calls of three threads, from the top down. Each column is one thread.",
              steal(True), steal(False),
              "`IfInsteadOfWhile` on the test Mac: `cook-2` failed in three runs of three. With `while`, `cook-2` waited again in three runs of three.")

# ------------------------------------------------------------------ part 3: the two sets
S2 = body(
"`notifyAll()` does not give the lock to the threads that it wakes. Each woken thread must get the monitor first, and `wait()` returns only then.",
"A monitor has two groups of threads:",
"""- The wait set: the threads that called `wait()`. They are `WAITING`, and they do not ask for the lock.
- The entry set: the threads that ask for the lock. They are `BLOCKED`.""",
"`notifyAll()` moves each thread of the wait set to the entry set, and `notify()` moves one. The thread that notifies still holds the lock. So no woken thread runs before that thread leaves its block.",
"`WokenThread` shows the move. A cook waits. A waiter adds an order, calls `notifyAll()`, and keeps the lock for 500 ms more. On the test Mac, it printed:",
"""```text
  27 ms: cook in wait():          WAITING
  42 ms: waiter called notifyAll()
 303 ms: cook after notifyAll():  BLOCKED
 553 ms: waiter leaves the block
 554 ms: cook took order-1
```""",
"Line 2 shows that `wait()` released the monitor: the waiter entered a block on `lock` while the cook was in its own block on `lock`. After the wake-up, the cook was `BLOCKED` until the waiter left.",
"The code after `wait()` thus runs with the lock held, the same as the code before it. But between the wake-up and the lock, a different thread of the entry set can run first and change the data. That is the reason for the `while` loop.",
"One rule goes with this: call `wait()`, `notify()` and `notifyAll()` only on an object whose monitor the thread holds. On the test Mac, a call with no lock threw `IllegalMonitorStateException: current thread is not owner`.",
"Next action: run the box below, and read the state of the cook in line 3.")

rows2 = [("Waiter holds the lock", 42, 553, "511 ms", "stone"), ("Cook is BLOCKED", 42, 553, "511 ms", "acc")]
aria2 = ("Timeline from 0 to 554 milliseconds. The waiter calls notifyAll() at 42 ms and holds the lock until 553 ms. The cook "
         "is BLOCKED from 42 ms to 553 ms, and takes the order at 554 ms.")
FIG2 = figure("After notifyAll(), the cook was BLOCKED for 511 ms, until the waiter left its block",
              "The time from the start of the demo, in milliseconds. Each bar starts and ends at its times. The dashed mark is the call of `notifyAll()`.",
              spans(rows2, 554, aria2, True, (42, "notifyAll(): 42 ms")), spans(rows2, 554, aria2, False, (42, "notifyAll(): 42 ms")),
              "One run of `WokenThread` on the test Mac. The cook took the order at 554 ms. In three runs, the cook was `BLOCKED` for 505 to 511 ms. Your times will be different.")

# ------------------------------------------------------------------ part 4: state first
S3 = body(
"Wait for a condition on shared data, not for the call of `notifyAll()`. A notification wakes only the threads that are in `wait()` at that time.",
"A waiter thread waits until the kitchen marks a dish as ready. The first version waits for the signal alone:",
pair('''synchronized (lock) {
    lock.wait();                        // waits for a signal
}''', '''synchronized(lock) {
    lock.wait()                         // waits for a signal
}'''),
"The kitchen calls `lock.notifyAll()` when the dish is ready. If the dish is ready before the waiter calls `wait()`, the signal wakes no thread, and the waiter then waits without end. This bug is a lost wake-up. `SignalFirst` makes the dish ready first. On the test Mac, it printed:",
"""```text
after 2,019 ms the waiter thread is WAITING
waiter: interrupted in wait()
```""",
"The demo interrupts the waiter after 2 seconds, so that the program ends. The fix has two halves. The kitchen writes a field and then notifies, in one block. The waiter tests the field in a loop:",
pair('''// the kitchen
synchronized (lock) {
    dishReady = true;                   // the data first
    lock.notifyAll();                   // then the signal
}

// the waiter
synchronized (lock) {
    while (!dishReady) lock.wait();     // waits for the data
}''', '''// the kitchen
synchronized(lock) {
    dishReady = true                    // the data first
    lock.notifyAll()                    // then the signal
}

// the waiter
synchronized(lock) {
    while (!dishReady) lock.wait()      // waits for the data
}'''),
"With the argument `state`, the demo uses this form. The waiter read `dishReady`, did not call `wait()`, and ended after 8 to 9 ms in three runs.",
"The lock makes this safe. The field changes only in the lock, and the waiter tests it in the lock. So the kitchen cannot write between the test and the `wait()`.",
"Next action: run the box below with no argument, and then with `-Pargs=state`.")

def lost(wide):
    label = ("Three parties: the kitchen, the threads in wait, and the waiter. The kitchen calls notifyAll first. No thread is in wait, so the signal "
             "wakes no thread. Then the waiter calls wait. No later signal comes, and the waiter is still WAITING after 2,019 milliseconds.")
    return sequence(label, [("Kitchen", "mint"), (("Threads in wait()", "In wait()"), "stone"), ("Waiter", "sky")], [
        ("call", 0, 1, "notifyAll()"),
        ("note", 1, "wakes no thread", "acc", "no thread is here"),
        ("call", 2, 1, "wait()"),
        ("note", 0, "no later signal", "mint"),
        ("note", 2, "WAITING", "sky", "after 2,019 ms"),
    ], wide)

FIG3 = figure("The signal came before the wait, so it woke no thread",
              "The dish is ready before the waiter calls `wait()`. Read from the top down.",
              lost(True), lost(False),
              "One run of `SignalFirst` on the test Mac. The demo stops its own wait after 2 seconds. With the field `dishReady`, the waiter ended after 8 to 9 ms in three runs.")

# ------------------------------------------------------------------ part 5: notify stalls
S4 = body(
"Use `notifyAll()` when threads wait on one monitor for different conditions. `notify()` wakes one thread, and it can be a thread of the wrong kind.",
"A rail with no limit grows until the memory is full. So the rail gets a capacity, and a waiter waits while the rail is full:",
pair("while (rail.size() == capacity) lock.wait();   // the guard of the waiter: not full",
     "while (rail.size == capacity) lock.wait()      // the guard of the waiter: not full"),
"Now two kinds of threads wait on one monitor. Waiters wait for room, and cooks wait for an order. A monitor has one wait set, so the two kinds share it.",
"`notify()` wakes one thread of the wait set, and the Javadoc says that the choice is arbitrary. `NotifyStall` has a rail with room for one order, two waiters and two cooks. Each signal is a `notify()`. On the test Mac, one run printed:",
"""```text
using notify()
after 1 s: 5 orders cooked
stalled after 5 orders. Thread states:
  waiter-0: WAITING
  waiter-1: WAITING
  cook-0: WAITING
  cook-1: WAITING
```""",
"One sequence that ends in this state:",
"""1. The two cooks wait. Waiter 1 adds an order, and its `notify()` wakes cook 1.
2. Before cook 1 gets the lock, the two waiters find the rail full, and they wait.
3. Cook 1 takes the order, and its `notify()` wakes cook 2: the wrong kind.
4. Cook 2 finds the rail empty and waits. Cook 1 comes back, finds it empty, and waits.""",
"All four threads are in `wait()`, and no thread is left to notify. In ten runs of ten, the demo stopped, after 2 to 115 orders. With `notifyAll()`, it did not stop in three runs, and it cooked 206,651 to 561,438 orders in 5 seconds. Each thread of the wrong kind tests its guard and waits again.",
"The limit: `notify()` is correct only if all threads wait for the same condition, and one change lets one thread go on.",
"Next action: run the box below, and then run it with `-Pargs=all`.")

def wrong_kind(wide):
    label = ("Three parties: the two waiters, cook 1 and cook 2. A waiter adds an order, and its notify wakes cook 1. The waiters find the rail full and wait. "
             "Cook 1 takes the order, and its notify wakes cook 2, the wrong kind of thread. Cook 2 finds the rail empty and waits. "
             "Cook 1 also finds it empty and waits. No thread is left to notify.")
    return sequence(label, [("Two waiters", "sky"), ("Cook 1", "mint"), ("Cook 2", "mint")], [
        ("call", 0, 1, "notify(): one order"),
        ("note", 0, "rail full: wait", "sky"),
        ("note", 1, "takes the order", "mint"),
        ("call*", 1, 2, "notify(): wrong kind"),
        ("note", 2, "rail empty: waits", "stone"),
        ("note", 1, "rail empty: waits", "stone"),
    ], wide)

FIG4 = figure("Cook 1 woke a cook in place of a waiter, and then no thread was left to notify",
              "Two waiters and two cooks on a rail with room for one order. At the start, the two cooks wait.",
              wrong_kind(True), wrong_kind(False),
              "One run of `NotifyStall` for each form, on the test Mac. With `notify()`, the kitchen stopped after 5 orders. With `notifyAll()`, it cooked 525,930 orders in 5 seconds. Your numbers will be different.")

# ------------------------------------------------------------------ part 6: the bounded buffer
S5 = body(
"Write each method of a bounded buffer in three steps: a guard in a `while` loop, the act, and a `notifyAll()`.",
"A bounded buffer is a queue with a fixed capacity that threads share. It is the rail, for items of each type. `put` waits while the buffer is full:",
pair('''public void put(T item) throws InterruptedException {
    synchronized (lock) {
        while (items.size() == capacity) {   // 1. the guard: test again after each wake-up
            lock.wait();
        }
        items.addLast(item);                 // 2. the act: the condition is true, the lock is held
        lock.notifyAll();                    // 3. the signal: the data changed
    }
}''', '''@Throws(InterruptedException::class)
fun put(item: T) {
    synchronized(lock) {
        while (items.size == capacity) {     // 1. the guard: test again after each wake-up
            lock.wait()
        }
        items.addLast(item)                  // 2. the act: the condition is true, the lock is held
        lock.notifyAll()                     // 3. the signal: the data changed
    }
}'''),
"`take` has the same three steps, with the guard `items.isEmpty()`. Three choices in this code come from the parts before:",
"""- The lock is a private object, so only the buffer can wait on it or notify on it.
- The signal is `notifyAll()`, because the threads that put and the threads that take share one wait set.
- The method declares `throws InterruptedException`. The buffer does not know what its caller wants after an interrupt, so the exception goes to the caller.""",
"A thread that puts items in is a producer, and a thread that takes items out is a consumer.",
"The limit: in real code, use `ArrayBlockingQueue` of the JDK. Its source has the same `while` loop, with a `ReentrantLock` and two conditions, `notEmpty` and `notFull`. So a signal wakes only a thread of the correct kind. The lesson on explicit locks explains conditions.",
"A test that passes does not prove a guarded block. On the test Mac, a buffer with `if` passed a copy of the large test of the lab in one run of three. A buffer with `notify()` passed the large test, and it failed only the test with one slot.",
"Next action: start the task below, and write `take()` with the same three steps.")

def anatomy(wide):
    label = ("The three steps of put, all in one synchronized block. Step 1, the guard: while the buffer is full, wait. "
             "Step 2, the act: add the item. Step 3, the signal: notifyAll.")
    steps = (("1. Guard", "while (full) wait()", "acc"), ("2. Act", "addLast(item)", "sky"), ("3. Signal", "notifyAll()", "sky"))
    if wide:
        s = Svg(700, 112, label)
        s.text(350, 16, "synchronized (lock)", "cap mute")
        s.rect(12, 24, 676, 80, "ghost", rx=8)
        for i, (name, sub, hue) in enumerate(steps):
            x = 24 + i * 226
            s.card(x, 38, 200, 52, name, hue, sub=sub)
            if i:
                s.line(x - 24, 64, x - 4, 64, "ln", head=True)
        return s.svg()
    s = Svg(340, 222, label)
    s.text(170, 14, "synchronized (lock)", "cap sm mute")
    s.rect(4, 22, 332, 196, "ghost", rx=8)
    for i, (name, sub, hue) in enumerate(steps):
        y = 32 + i * 62
        s.card(14, y, 312, 46, name, hue, sub=sub)
        if i:
            s.line(170, y - 14, 170, y - 4, "ln", head=True)
    return s.svg()

FIG5 = figure("put() is a guard, an act and a signal, in one synchronized block",
              "The three steps of `put`, in order. `take` has the same steps with the guard `while (empty) wait()`.",
              anatomy(True), anatomy(False),
              "The form of the solution of the lab. With this form, the seven tests of `BoundedBufferTest` passed in two runs on the test Mac.")

JAVA_BUFFER = '''public class BoundedBuffer<T> {
    private final Object lock = new Object();
    private final Deque<T> items = new ArrayDeque<>();
    private final int capacity;

    public BoundedBuffer(int capacity) {
        if (capacity < 1) throw new IllegalArgumentException("capacity must be at least 1");
        this.capacity = capacity;
    }

    public void put(T item) throws InterruptedException {
        synchronized (lock) {
            while (items.size() == capacity) {   // 1. the guard
                lock.wait();
            }
            items.addLast(item);                 // 2. the act
            lock.notifyAll();                    // 3. the signal
        }
    }

    public T take() throws InterruptedException {
        synchronized (lock) {
            while (items.isEmpty()) {
                lock.wait();
            }
            T head = items.removeFirst();
            lock.notifyAll();
            return head;
        }
    }
}'''
KOTLIN_BUFFER = '''class BoundedBuffer<T>(private val capacity: Int) {
    @Suppress("PLATFORM_CLASS_MAPPED_TO_KOTLIN")
    private val lock = Object()                    // java.lang.Object: Any has no wait()
    private val items = ArrayDeque<T>()

    init { require(capacity >= 1) { "capacity must be at least 1" } }

    @Throws(InterruptedException::class)
    fun put(item: T) {
        synchronized(lock) {
            while (items.size == capacity) {       // 1. the guard
                lock.wait()
            }
            items.addLast(item)                    // 2. the act
            lock.notifyAll()                       // 3. the signal
        }
    }

    @Throws(InterruptedException::class)
    fun take(): T {
        synchronized(lock) {
            while (items.isEmpty()) {
                lock.wait()
            }
            val head = items.removeFirst()
            lock.notifyAll()
            return head
        }
    }
}'''

L = {
 "id": "conc-05",
 "format": 2,
 "title": "wait, notify and guarded blocks",
 "minutes": 60,
 "goal": "By the end, you can write a guarded block with `wait()` in a `while` loop, and select `notify()` or `notifyAll()`. You can build a bounded buffer with them.",
 "before": [
  {"id": "conc-04", "idea": "`synchronized (lock)` lets one thread at a time run a block, and each reader of the shared data takes the lock too."},
  {"id": "conc-02", "idea": "A thread in `wait()` is in the state `WAITING`. A thread that waits to enter a `synchronized` block is `BLOCKED`."},
  {"id": "conc-02", "idea": "A method that throws `InterruptedException` clears the interrupt flag first."}
 ],
 "warmup": {
  "q": "Two cook threads wait at an empty rail with `if (rail.isEmpty()) lock.wait(); return rail.removeFirst();`. A waiter thread adds one order and calls `lock.notifyAll()`. What occurs?",
  "options": ["One cook takes the order, and the second cook goes back to its wait", "The second cook fails with `NoSuchElementException`", "No cook wakes until a second order comes", "The two cooks take the same order"],
  "answer": 1,
  "why": "On the test Mac, `IfInsteadOfWhile` printed this result in three runs of three. `notifyAll()` wakes the two cooks, and they get the lock one after the other. The first cook takes the order. The second cook tested the rail before its wait, so it calls `removeFirst()` on an empty rail."
 },
 "sections": [
  {"h": "Wait for an order with wait(), not with a loop", "body": S0, "figure": FIG0,
   "try": {"title": "Spin, and then wait", "minutes": 4,
    "steps": ["Read `BusyWaitDemo`. Write the CPU time that you expect for each of the two cooks.",
              "Run the command of the box from the `labs` folder, and compare.",
              "In the cook that waits, remove the line `synchronized (lock) {` and its closing brace. Run the demo again, and read the exception.",
              "Put the two lines back."],
    "code": jv("BusyWaitDemo"),
    "expect": "The cook that spins uses about 1,000 ms of CPU time for a wait of 1 second (1,003 to 1,018 ms on the test Mac). The cook in `wait()` uses 0 ms. With no `synchronized` block, the cook that waits ends at once with `IllegalMonitorStateException: current thread is not owner`."}},
  {"h": "A second cook: put each wait() in a loop", "body": S1, "figure": FIG1,
   "refs": [{"title": "Object.wait (Java SE 25 API): spurious wakeups", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/lang/Object.html", "kind": "docs"}],
   "try": {"title": "Wake two cooks for one order", "minutes": 4,
    "steps": ["Read `IfInsteadOfWhile`. The two cooks are in `wait()` before `main` adds one order and calls `notifyAll()`.",
              "Run the command of the box from the `labs` folder, and read the line of each cook.",
              "Change `if (rail.isEmpty())` to `while (rail.isEmpty())`. Write the lines that you expect, and run the demo again."],
    "code": jv("IfInsteadOfWhile"),
    "expect": "With `if`, one cook takes `order-1`, and the other cook fails with `java.util.NoSuchElementException`. With `while`, the demo prints `cook-1 took order-1`, then `one cook is still waiting; giving it a second order`, then `cook-2 took order-2`. On the test Mac, three runs of each form gave these lines."}},
  {"h": "A woken thread must get the lock again", "body": S2, "figure": FIG2,
   "try": {"title": "See a woken thread wait for the lock", "minutes": 3,
    "steps": ["Read `WokenThread`. Write the state that you expect for the cook 250 ms after the call of `notifyAll()`.",
              "Run the command of the box from the `labs` folder.",
              "Subtract the time of line 2 from the time of line 4."],
    "code": jv("WokenThread"),
    "expect": "Line 1 says `WAITING`, and line 3 says `BLOCKED`. The cook takes the order directly after the waiter leaves its block. On the test Mac, the cook was `BLOCKED` for 505 to 511 ms in three runs. That is the 500 ms for which the waiter kept the lock. Your times will be different."}},
  {"h": "Change the data first, and wait for the data", "body": S3, "figure": FIG3,
   "try": {"title": "Lose a wake-up", "minutes": 3,
    "steps": ["Read `SignalFirst`. The dish is ready before the waiter thread starts.",
              "Run the command of the box from the `labs` folder, and read the state of the waiter.",
              "Add `-Pargs=state` to the command, and run it again."],
    "code": jv("SignalFirst"),
    "expect": "With no argument, the waiter is `WAITING` after about 2,000 ms (2,018 to 2,019 ms on the test Mac), and then the demo interrupts it. With `state`, the demo prints `waiter: the dish is ready`, and the waiter is `TERMINATED` after a small number of milliseconds (8 to 9 ms on the test Mac)."}},
  {"h": "Two kinds of threads on one monitor: use notifyAll()", "body": S4, "figure": FIG4,
   "refs": [{"title": "Object.notify (Java SE 25 API): the choice of the thread is arbitrary", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/lang/Object.html", "kind": "docs"}],
   "try": {"title": "Stop a kitchen with notify()", "minutes": 3,
    "steps": ["Run `NotifyStall` with the command of the box. Each signal is a `notify()`.",
              "Read the four states that the demo prints when the count stops.",
              "Add `-Pargs=all` to the command. Then each signal is a `notifyAll()`. Run the demo again."],
    "code": jv("NotifyStall"),
    "expect": "With `notify()`, the demo stops in the first second, and all four threads are `WAITING`. On the test Mac, ten runs stopped after 2 to 115 orders. With `notifyAll()`, the demo runs for the full 5 seconds and prints `no stall`. On the test Mac, it cooked 206,651 to 561,438 orders. Your numbers will be different. If a run with `notify()` does not stop, run it again."}},
  {"h": "Build the bounded buffer in three steps", "body": S5, "figure": FIG5,
   "refs": [{"title": "ArrayBlockingQueue.java at jdk-25-ga: the fields notEmpty and notFull", "url": "https://github.com/openjdk/jdk/blob/jdk-25-ga/src/java.base/share/classes/java/util/concurrent/ArrayBlockingQueue.java", "kind": "read"}]}
 ],
 "analogy": "The rail of the kitchen has one key. Threads that want the key stand in a line at the rail: the entry set. A cook who finds the rail empty puts the key back and sits on a bench: the wait set. A waiter who adds a ticket rings a bell, and each cook on the bench gets up and goes to the line. The picture breaks at the bench. A person does not get up with no bell, and a Java thread can: that is a spurious wakeup.",
 "in_your_world": "You meet guarded blocks in each queue that makes a thread wait. `ArrayBlockingQueue` of the JDK has the loop `while (count == 0) notEmpty.await();` in its source. You see them in a thread dump also. On the test Mac, a thread in `wait()` showed `WAITING (on object monitor)`, with a line `waiting on` that names the class of the lock object. That line tells you which monitor the thread waits on.",
 "mistake": "The usual mistake is an `if` around `wait()`. It passes each test with one thread that waits. With two threads, the second thread wakes, does not test again, and works on data that is not there. Search the code for `.wait(`. Each call must be in a `while` loop that tests a condition on shared data.",
 "compare": {
  "title": "A guarded buffer in Java and Kotlin",
  "java": {"title": "BoundedBuffer.java", "src": JAVA_BUFFER},
  "kotlin": {"title": "KotlinGuarded.kt", "src": read(f"{lab}/demo/{K}/KotlinGuarded.kt")},
  "note": "The two files have the same guard, the same act and the same signal. Kotlin's `Any` has no `wait()`: on the test Mac, `lock.wait()` on an `Any` stopped the compiler with `Unresolved reference 'wait'`. So the usual Kotlin form has a `ReentrantLock` and a `Condition`. `lock.withLock { }` is in the place of `synchronized`, `await()` is in the place of `wait()`, and `signalAll()` is in the place of `notifyAll()`. The `while` loop stays. The Kotlin demos of this lesson use the second way: a lock that is declared as `Object()`."
 },
 "worked": {
  "title": "Wait for a dish, with a time limit",
  "steps": [
   {"say": "A waiter thread waits until the kitchen marks a dish as ready. After 2 seconds it stops the wait, to tell the table about the delay. This is the first version. Find the error.",
    "code": "boolean awaitDish() throws InterruptedException {\n    synchronized (lock) {\n        if (!dishReady) lock.wait(2_000);\n        return dishReady;\n    }\n}",
    "lang": "java",
    "alt_code": "fun awaitDish(): Boolean {\n    synchronized(lock) {\n        if (!dishReady) lock.wait(2_000)\n        return dishReady\n    }\n}",
    "alt_lang": "kotlin"},
   {"say": "It is the `if` error again. `wait(2_000)` waits 2 seconds at most, and it can return before that. On the test Mac, a `notifyAll()` for a different condition came after 200 ms, and this method returned `false` after 202 to 210 ms. A `while` loop around `wait(2_000)` is also wrong: each wake-up starts a new wait of 2 seconds.", "code": "", "lang": ""},
   {"say": "Set the deadline one time, and wait only for the time that is left. The loop tests the condition and the clock.",
    "code": "boolean awaitDish(Duration timeout) throws InterruptedException {\n    long deadline = System.nanoTime() + timeout.toNanos();     // 1. the deadline, one time\n    synchronized (lock) {\n        while (!dishReady) {                                    // 2. the guard on the condition\n            long leftMillis = (deadline - System.nanoTime()) / 1_000_000;\n            if (leftMillis <= 0) return false;                  // 3. no time is left\n            lock.wait(leftMillis);                              // 4. wait for the time that is left\n        }\n        return true;\n    }\n}",
    "lang": "java",
    "alt_code": "fun awaitDish(timeout: Duration): Boolean {\n    val deadline = System.nanoTime() + timeout.toNanos()     // 1. the deadline, one time\n    synchronized(lock) {\n        while (!dishReady) {                                  // 2. the guard on the condition\n            val leftMillis = (deadline - System.nanoTime()) / 1_000_000\n            if (leftMillis <= 0) return false                 // 3. no time is left\n            lock.wait(leftMillis)                             // 4. wait for the time that is left\n        }\n        return true\n    }\n}",
    "alt_lang": "kotlin"},
   {"say": "On the test Mac, this version returned `false` after 2,001 to 2,008 ms with the same early `notifyAll()`. When the kitchen set `dishReady` after 500 ms, it returned `true` after 500 to 507 ms. The kitchen writes the field and then notifies, in one block.",
    "code": "void onDishReady() {\n    synchronized (lock) {\n        dishReady = true;        // the data first\n        lock.notifyAll();        // then the signal\n    }\n}",
    "lang": "java",
    "alt_code": "fun onDishReady() {\n    synchronized(lock) {\n        dishReady = true        // the data first\n        lock.notifyAll()        // then the signal\n    }\n}",
    "alt_lang": "kotlin"}
  ]
 },
 "lab": {
  "title": "Build a bounded buffer with wait and notifyAll",
  "minutes": 15,
  "files": [f"{lab}/main/{P}/BoundedBuffer.java"],
  "run": "./gradlew :concurrency:test --tests 'workbench.concurrency.l05.*'",
  "steps": [
   "Run the tests. On the test Mac, all seven tests failed, and the run took 14 seconds.",
   "Add the fields: a private final lock object and an `ArrayDeque` for the items. In the constructor, throw `IllegalArgumentException` for a capacity below 1.",
   "Write `put` in three steps: `while (full) lock.wait();`, add the item at the tail, and call `lock.notifyAll()`.",
   "Write `take` with the same three steps: it removes the head and returns it. Write `size()` in the lock.",
   "Run the tests two times, and write the result of each run."
  ],
  "hints": [
   "Two tests look for the state `WAITING`. A thread that sleeps in a loop shows `TIMED_WAITING`, so use `wait()` with no time limit.",
   "Call `wait()` and `notifyAll()` on the object of the `synchronized` block. A call on a different object throws `IllegalMonitorStateException`.",
   "If the test with one slot stops after 10 seconds, look for a `notify()`. It must be `notifyAll()`."
  ],
  "done_when": "All seven tests in `BoundedBufferTest` pass in two runs in sequence."
 },
 "drill": {
  "title": "A bounded buffer from memory",
  "minutes": 6,
  "prompt": "Close this page and the lab. In an empty file, write a bounded buffer with `put` and `take`, with `synchronized`, `wait` and `notifyAll`. Then check three things. Is each `wait()` in a `while` loop? Do the two methods notify? Is the lock a private object?",
  "answer": {"lang": "java", "src": JAVA_BUFFER, "alt": {"lang": "kotlin", "title": "Kotlin", "src": KOTLIN_BUFFER}}
 },
 "recap": [
  "A guarded block holds the lock, tests a condition, and calls `wait()` until the condition is true.",
  "Put each `wait()` in a `while` loop: a woken thread has no promise that the condition is true.",
  "`wait()` releases the monitor and takes it again before it returns, so a woken thread is `BLOCKED` until the lock is free.",
  "Change the data first and then notify, and wait for the data, not for the signal.",
  "`notify()` wakes one arbitrary thread, so use `notifyAll()` when threads wait for different conditions.",
  "A bounded buffer is a guard, an act and a signal in each method. In real code, use `ArrayBlockingQueue`."
 ],
 "quiz": [
  {"q": "This code runs alone, with no `synchronized` block around it. What occurs?\n\n" + pair("Object lock = new Object();\nlock.notifyAll();", "val lock = Object()\nlock.notifyAll()"),
   "options": ["Nothing, because no thread waits", "It wakes each thread in the JVM that waits on a lock", "It throws `IllegalMonitorStateException`", "It blocks until a thread waits on `lock`"],
   "answer": 2,
   "why": "A thread can call `wait`, `notify` and `notifyAll` only on an object whose monitor it holds. On the test Mac, this call threw `IllegalMonitorStateException: current thread is not owner`. In a `synchronized (lock)` block, the same call did nothing, because no thread waited."},
  {"q": "A thread wakes from `lock.wait()` because a second thread called `lock.notifyAll()`. When does it run the line after `wait()`?",
   "options": ["At once, in parallel with the thread that notified", "After it holds the monitor again", "After each other woken thread ended", "It does not: it must call `wait()` again"],
   "answer": 1,
   "why": "`notifyAll()` does not release the lock. The woken thread goes to the entry set, and `wait()` returns only when the thread holds the monitor again. On the test Mac, the cook of `WokenThread` was `BLOCKED` for about 510 ms, until the waiter left its block."},
  {"q": "A rail has room for one order, with two waiters and two cooks. `put` and `take` call `notify()`, and each `wait()` is in a `while` loop. What can occur?",
   "options": ["No problem, because the `while` loops make the code safe", "Two cooks take the same order", "`IllegalMonitorStateException`", "All four threads wait, and no thread is left to notify"],
   "answer": 3,
   "why": "A `while` loop stops a thread that woke with a false condition. It cannot bring back a signal that went to the wrong thread. If the `notify()` of a cook wakes the second cook, that signal is lost. On the test Mac, `NotifyStall` stopped in ten runs of ten."},
  {"q": "A waiter thread calls `lock.wait()` with no condition, until a dish is ready. The cook thread calls `lock.notifyAll()` when the dish is ready. Now and then, the waiter waits without end. Why?",
   "options": ["The dish was ready before the waiter called `wait()`", "`wait()` with no time limit is not permitted", "`notifyAll()` needs a second call to wake a thread in a `synchronized` block", "The waiter must call `notify()` itself"],
   "answer": 0,
   "why": "A notification wakes only the threads that are in `wait()` at that time. If the dish is ready first, the signal wakes no thread, and the waiter then waits for a signal that came before. Wait for a field: `while (!ready) lock.wait();`, and set `ready = true` before `notifyAll()`."},
  {"q": "A cook thread is in `lock.wait()`, and a second thread interrupts it. Which statement is correct?",
   "options": ["`wait()` returns normally, and the interrupt flag stays set", "`wait()` throws `InterruptedException` at once, before it holds the monitor, and the flag stays set", "Nothing occurs until a thread calls `notify()`", "`wait()` takes the monitor again and then throws `InterruptedException`, with the flag clear"],
   "answer": 3,
   "why": "As `sleep` does, `wait` throws `InterruptedException` and clears the flag. It takes the monitor first. On the test Mac, the catch block printed `holdsLock=true, isInterrupted=false`. When a different thread held the lock, the interrupted thread was `BLOCKED` until the lock was free.",
   "from": "conc-02"}
 ],
 "flashcards": [
  {"front": "Which three things does `lock.wait()` do?", "back": "It releases the monitor of `lock`. It puts the thread to sleep (`WAITING`). After a wake-up, it takes the monitor again before it returns."},
  {"front": "Why must each `wait()` be in a `while` loop?", "back": "A different woken thread can change the data before your thread gets the lock. A thread can also wake with no notification (a spurious wakeup)."},
  {"front": "What occurs if a thread calls `wait()` or `notify()` on an object whose monitor it does not hold?", "back": "`IllegalMonitorStateException`, at once."},
  {"front": "Does `notifyAll()` release the lock?", "back": "No. The woken threads are `BLOCKED` until the thread that notified leaves its `synchronized` block."},
  {"front": "When is `notify()` correct in place of `notifyAll()`?", "back": "Only if all threads wait for the same condition, and one change lets one thread go on."},
  {"front": "What is a lost wake-up?", "back": "A notification that comes before a thread starts to wait. A thread that waits for the signal alone then waits without end. Wait for a field that is set before the notification."}
 ],
 "terms": [
  {"term": "Busy wait", "plain": "A wait in a loop that tests a condition again and again. The thread stays `RUNNABLE` and keeps a core busy."},
  {"term": "Guarded block", "plain": "Code that holds a lock and waits until a condition is true: `while (!condition) lock.wait();`."},
  {"term": "Wait set", "plain": "The threads that called `wait()` on one monitor and are not woken yet."},
  {"term": "Entry set", "plain": "The threads that ask for a monitor (`BLOCKED`). A woken thread is here until it gets the lock."},
  {"term": "Spurious wakeup", "plain": "A return from `wait()` with no notification, no interrupt and no timeout. The Javadoc permits it."},
  {"term": "Lost wake-up", "plain": "A signal that comes before a thread waits for it, so no thread gets it."},
  {"term": "Producer and consumer", "plain": "A producer is a thread that puts work in a shared queue. A consumer is a thread that takes work out."},
  {"term": "Bounded buffer", "plain": "A shared queue with a fixed capacity. A producer waits while it is full, and a consumer waits while it is empty."}
 ],
 "explain_back": {
  "prompt": "A friend is new to threads. Explain why a bounded buffer on one monitor needs `while` loops and `notifyAll()`, and what goes wrong with `if` or `notify()`.",
  "answer": "Producers wait for room, and consumers wait for an item, and with one monitor they share one wait set. A thread that wakes gets the lock after other threads, and they can change the data first. A thread can also wake with no notification. So each thread tests its condition again in a `while` loop. With `if`, a consumer wakes and removes from an empty buffer. `notify()` wakes one arbitrary thread, and it can be a thread of the wrong kind. Then that signal is lost, and soon all threads wait. `notifyAll()` wakes all threads, and the loops send back the threads that cannot go on."
 },
 "deeper": {
  "minutes": 6,
  "body": body(
   "`wait(millis)` returns for four reasons: a notification, an interrupt, a spurious wakeup, or the end of the time. It does not tell you the reason. So the worked example keeps its own deadline with `System.nanoTime()`.",
   "Java Flight Recorder (JFR) is a recorder of events in the JVM, and it records each long `wait()`. From the `labs` folder, two commands record `WokenThread` and print the event:",
   "```bash\njava -XX:StartFlightRecording=filename=w.jfr -cp concurrency/build/classes/java/demo workbench.concurrency.l05.WokenThread\njfr print --events jdk.JavaMonitorWait w.jfr\n```",
   "On the test Mac, the event of the cook had `duration = 519 ms`, `notifier = \"waiter\"`, `timedOut = false` and `monitorClass = java.lang.Object`. So one recording names the thread that waited, the thread that notified, and the line of the `wait()` call.",
   "Virtual threads are light threads that the JDK runs on a small number of platform threads. JEP 491, in JDK 24, changed `Object.wait()` for them: a virtual thread in `wait()` now releases its platform thread while it waits.")
 },
 "sources": [
  {"title": "Object (Java SE 25 API): wait, notify and notifyAll", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/lang/Object.html"},
  {"title": "Guarded Blocks (The Java Tutorials)", "url": "https://docs.oracle.com/javase/tutorial/essential/concurrency/guardmeth.html"},
  {"title": "ArrayBlockingQueue.java at jdk-25-ga", "url": "https://github.com/openjdk/jdk/blob/jdk-25-ga/src/java.base/share/classes/java/util/concurrent/ArrayBlockingQueue.java"},
  {"title": "JEP 491: Synchronize Virtual Threads without Pinning", "url": "https://openjdk.org/jeps/491"}
 ]
}
# the stage: the lesson in six steps, at the top of the page (brief/gen/conc05_stage.py)
from conc05_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/conc-05.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
