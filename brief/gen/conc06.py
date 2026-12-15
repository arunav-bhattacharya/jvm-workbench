"""Lesson conc-06, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/conc06.py

Each number in this lesson comes from a run on the test Mac (Apple M2 Max, 12 cores, macOS 27.0.1,
OpenJDK 25.0.5). The runs are listed in brief/retrofit/conc-06.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, figure

lab = "labs/concurrency/src"
P = "java/workbench/concurrency/l06"
K = "kotlin/workbench/concurrency/l06"
read = lambda p: (ROOT / p).read_text()
demo = lambda name: f"./gradlew :concurrency:demo -Pmain=workbench.concurrency.l06.{name}"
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

# ------------------------------------------------------------------ part 1: the freeze
S0 = f"""Run `DeadlockDemo`, and the two transfers stop without end. The program prints no exception.

A bank gives each account its own lock, so that transfers between different accounts can run at the same time. A transfer takes the lock of the account that pays, and then the lock of the account that receives:

{pair('''void transfer(Account from, Account to, long cents) {
    synchronized (from) {
        synchronized (to) {
            from.debit(cents);
            to.credit(cents);
        }
    }
}''', '''fun transfer(from: Account, to: Account, cents: Long) {
    synchronized(from) {
        synchronized(to) {
            from.debit(cents)
            to.credit(cents)
        }
    }
}''')}

Ana and Ben are friends who pay each other back. Ana sends Ben 100 for lunch: `transfer(a, b, 100)`. At the same moment, Ben sends Ana 50 for the cinema: `transfer(b, a, 50)`. Follow the two threads:

1. T1 takes the lock of `a`.
2. T2 takes the lock of `b`.
3. T1 asks for the lock of `b`. T2 holds it, so T1 waits.
4. T2 asks for the lock of `a`. T1 holds it, so T2 waits.

Each thread releases its first lock only after it gets its second lock. So no thread releases a lock. This is a deadlock: each thread of a group waits for a lock that a second thread of the group holds.

`DeadlockDemo` runs the two transfers, with a sleep of 300 ms between the first lock and the second lock. After 1 second, `main` asks the JVM which threads are in a deadlock. On the test Mac (Apple M2 Max, 12 cores, JDK 25), three runs printed the same lines:

```text
deadlocked threads: 2
  transfer-A-to-B is BLOCKED, wants a lock held by transfer-B-to-A
  transfer-B-to-A is BLOCKED, wants a lock held by transfer-A-to-B
```

No run printed `moved the money`. `BLOCKED` is the state of a thread that waits for a monitor. The balances stay correct, because the locks still work. But each later transfer that needs `a` or `b` waits behind the two threads.

Why do tests pass? The two threads must take their first locks at almost the same time. In a copy of the demo with no sleep, the two transfers ended in ten runs of ten. The bug was still in the code.

Next action: in the simulator below, give each thread its first lock, and then click each thread again."""

SIM = {
 "title": "Two transfers that take two locks in opposite orders can stop each other",
 "intro": "You are the scheduler. T1 runs transfer(a, b), and T2 runs transfer(b, a). Click a thread to run its next line. First let the two transfers end. Then click Reset, and find the order that stops the two threads.",
 "vars": {"transfers": 0},
 "locks": ["a", "b"],
 "threads": [
  {"name": "T1: transfer(a, b)", "steps": [
   {"op": "lock", "lock": "a", "code": "synchronized (a) {"},
   {"op": "lock", "lock": "b", "code": "    synchronized (b) {"},
   {"op": "read", "var": "transfers", "reg": "r", "code": "        int r = transfers;"},
   {"op": "add", "reg": "r", "n": 1, "code": "        r = r + 1;   // move the money"},
   {"op": "write", "var": "transfers", "reg": "r", "code": "        transfers = r;"},
   {"op": "unlock", "lock": "b", "code": "    }"},
   {"op": "unlock", "lock": "a", "code": "}"}]},
  {"name": "T2: transfer(b, a)", "steps": [
   {"op": "lock", "lock": "b", "code": "synchronized (b) {"},
   {"op": "lock", "lock": "a", "code": "    synchronized (a) {"},
   {"op": "read", "var": "transfers", "reg": "r", "code": "        int r = transfers;"},
   {"op": "add", "reg": "r", "n": 1, "code": "        r = r + 1;   // move the money"},
   {"op": "write", "var": "transfers", "reg": "r", "code": "        transfers = r;"},
   {"op": "unlock", "lock": "a", "code": "    }"},
   {"op": "unlock", "lock": "b", "code": "}"}]}
 ],
 "goal": {"var": "transfers", "eq": 2, "say": "The two transfers ended. Click Reset. Then give each thread its first lock before a thread takes its second lock."}
}

# ------------------------------------------------------------------ part 2: the thread dump
DUMP = """Found one Java-level deadlock:
=============================
"transfer-A-to-B":
  waiting to lock monitor 0x0000007cca95ee60 (object 0x000000702048b820, a java.lang.Object),
  which is held by "transfer-B-to-A"

"transfer-B-to-A":
  waiting to lock monitor 0x0000007cca95ef40 (object 0x000000702048b810, a java.lang.Object),
  which is held by "transfer-A-to-B"

Java stack information for the threads listed above:
===================================================
"transfer-A-to-B":
	at workbench.concurrency.l06.DeadlockDemo.move(DeadlockDemo.java:42)
	- waiting to lock <0x000000702048b820> (a java.lang.Object)
	- locked <0x000000702048b810> (a java.lang.Object)
"transfer-B-to-A":
	at workbench.concurrency.l06.DeadlockDemo.move(DeadlockDemo.java:42)
	- waiting to lock <0x000000702048b810> (a java.lang.Object)
	- locked <0x000000702048b820> (a java.lang.Object)

Found 1 deadlock."""

S1 = f"""Take a thread dump before you restart a program that stopped. The dump names the threads and the locks of a deadlock, and a restart deletes this record.

`jcmd` is a JDK tool that sends a command to a running JVM. It needs the process id (PID) of the program:

```bash
jcmd                      # list the Java processes with their PIDs
jcmd <pid> Thread.print   # the state and the stack of each thread
```

On the test Mac, the dump of `DeadlockDemo` ended with this block. Each stack is shortened to its first lines:

```text
{DUMP}
```

Read the two stacks first. Each thread shows the lock that it holds (`- locked`) and the lock that it wants (`- waiting to lock`). The first thread holds the object that ends in `b810`, and the second thread wants it. The object that ends in `b820` has the opposite roles. The two stacks give one line of code: `DeadlockDemo.java:42`, the inner `synchronized`.

The two threads did almost no work. After 11.69 seconds, the dump showed 0.27 ms and 0.11 ms of CPU time for them.

Is each thread of a deadlock `BLOCKED`? No. `ReentrantLock` is a lock object of the JDK, and the lab uses it. In a dump of two threads that stopped at two `ReentrantLock` objects, the state was `WAITING (parking)`. The block said `waiting for ownable synchronizer`. So do not search a dump only for `BLOCKED`.

A program can ask the same question about itself, for example in a health check:

{pair("long[] ids = ManagementFactory.getThreadMXBean().findDeadlockedThreads();   // null: no deadlock",
      "val ids: LongArray? = ManagementFactory.getThreadMXBean().findDeadlockedThreads()   // null: no deadlock")}

The JVM finds the cycle, and it does not break the cycle. The Java Language Specification says that the language "neither prevents nor requires detection of deadlock conditions". The fix must be in your code.

Next action: do the box below, and find the two `locked` lines in your own dump."""

def cycle(wide):
    label = ("Diagram of a cycle. The thread transfer-A-to-B holds the object that ends in b810 and waits for the object that ends in b820. "
             "The thread transfer-B-to-A holds b820 and waits for b810.")
    if wide:
        s = Svg(700, 196, label)
        s.card(270, 12, 160, 40, "Object …b810", "stone")
        s.card(270, 144, 160, 40, "Object …b820", "stone")
        s.card(20, 70, 200, 56, "transfer-A-to-B", "sky", sub="stopped at line 42")
        s.card(480, 70, 200, 56, "transfer-B-to-A", "sky", sub="stopped at line 42")
        s.card(300, 80, 100, 36, "a cycle", "acc")
        s.line(120, 70, 268, 33, "ln-b")
        s.text(160, 38, "holds", "cap mute")
        s.line(120, 126, 264, 162, "ln", head=True)
        s.text(160, 168, "waits for", "cap mute")
        s.line(580, 126, 432, 163, "ln-b")
        s.text(540, 168, "holds", "cap mute")
        s.line(580, 70, 436, 34, "ln", head=True)
        s.text(540, 38, "waits for", "cap mute")
        return s.svg()
    s = Svg(340, 246, label)
    s.card(90, 10, 160, 40, "Object …b810", "stone")
    s.card(90, 196, 160, 40, "Object …b820", "stone")
    s.card(10, 98, 110, 50, "A to B", "sky", sub="line 42")
    s.card(220, 98, 110, 50, "B to A", "sky", sub="line 42")
    s.card(130, 106, 80, 34, "a cycle", "acc")
    s.line(65, 98, 108, 52, "ln-b")
    s.text(44, 72, "holds", "cap sm mute")
    s.line(65, 148, 106, 192, "ln", head=True)
    s.text(44, 180, "waits for", "cap sm mute")
    s.line(275, 148, 232, 194, "ln-b")
    s.text(296, 180, "holds", "cap sm mute")
    s.line(275, 98, 234, 54, "ln", head=True)
    s.text(296, 72, "waits for", "cap sm mute")
    return s.svg()

FIG1 = figure("Each thread holds the lock that the other thread waits for",
              "The two threads and the two lock objects of the dump. A dotted line is \"holds\", and an arrow is \"waits for\".",
              cycle(True), cycle(False),
              "From `jcmd <pid> Thread.print` on the test Mac. The addresses of the objects are different in each run.")

# ------------------------------------------------------------------ part 3: four conditions
S2 = """Remove one of four conditions, and a deadlock cannot form. A deadlock needs all four at the same time. A paper from 1971 gave this list, and its authors are Coffman, Elphick and Shoshani. A resource is a thing that a thread must hold to do its work, such as a lock.

1. Mutual exclusion: only one thread at a time can hold a resource.
2. Hold and wait: a thread holds one resource while it waits for a second resource.
3. No preemption: nothing can take a resource away from the thread that holds it.
4. Circular wait: the threads wait in a circle. T1 waits for T2, and T2 waits for T1.

Find the four conditions in the dump of `DeadlockDemo`. Each monitor had one owner. Each thread held its first lock and waited for its second lock. No thread had a way to take a lock from the other thread. The two `which is held by` lines made the circle.

Which condition do you remove? You have three fixes:

- One lock order removes the circular wait. It costs the least, so use it first.
- A lock that gives up removes "no preemption". A thread that cannot get its second lock releases its first lock.
- One lock for the full job removes "hold and wait". The cost is speed: only one transfer runs at a time.

Mutual exclusion usually stays, because it is the reason for the lock.

The four conditions are not only about locks. A kitchen has 20 cooks and 20 pans, and each dish needs two pans. Each cook takes one pan and then reaches for a second pan. All four conditions are true, so the kitchen can stop with one pan in each hand.

Next action: do the box below, and choose a fix for the kitchen."""

def conditions(wide):
    label = ("Grid with four rows. Mutual exclusion: no fix, because the lock needs it. Hold and wait: one lock for the full job removes it. "
             "No preemption: a lock that gives up removes it. Circular wait: one lock order removes it.")
    if wide:
        s = Svg(700, 214, label)
        rows = [("Mutual exclusion", "stays: the lock needs it", "stone"), ("Hold and wait", "one lock for the full job", "mint"),
                ("No preemption", "a lock that gives up", "mint"), ("Circular wait", "one lock order", "acc")]
        s.text(180, 18, "A deadlock needs", "cap mute").text(520, 18, "The fix that removes it", "cap mute")
        for i, (cond, fix, hue) in enumerate(rows):
            y = 30 + i * 46
            s.card(50, y, 260, 36, cond, "stone")
            s.card(390, y, 260, 36, fix, hue)
            if i:
                s.line(314, y + 18, 386, y + 18, "ln", head=True)
        return s.svg()
    s = Svg(340, 214, label)
    rows = [("Mutual exclusion", "stays", "stone"), ("Hold and wait", "one lock", "mint"),
            ("No preemption", "give up", "mint"), ("Circular wait", "one order", "acc")]
    s.text(88, 18, "A deadlock needs", "cap sm mute").text(260, 18, "The fix", "cap sm mute")
    for i, (cond, fix, hue) in enumerate(rows):
        y = 30 + i * 46
        s.card(10, y, 156, 36, cond, "stone")
        s.card(200, y, 120, 36, fix, hue)
        if i:
            s.line(169, y + 18, 197, y + 18, "ln", head=True)
    return s.svg()

FIG2 = figure("Each fix removes one condition, and one lock order removes the circle",
              "Left: the four conditions that a deadlock needs at the same time. Right: the fix that removes each condition.",
              conditions(True), conditions(False),
              "The four conditions come from the paper \"System Deadlocks\" (Coffman, Elphick and Shoshani, 1971).")

# ------------------------------------------------------------------ part 4: one lock order
S3 = f"""Give each account a key that is unique and does not change, and always lock the lower key first. The direction of the money does not change the order:

{pair('''void transfer(Account from, Account to, long cents) {
    Account first = from.id() < to.id() ? from : to;   // one order for each caller
    Account second = first == from ? to : from;
    synchronized (first) {
        synchronized (second) {
            from.debit(cents);
            to.credit(cents);
        }
    }
}''', '''fun transfer(from: Account, to: Account, cents: Long) {
    val first = if (from.id < to.id) from else to      // one order for each caller
    val second = if (first === from) to else from
    synchronized(first) {
        synchronized(second) {
            from.debit(cents)
            to.credit(cents)
        }
    }
}''')}

Now `transfer(a, b)` and `transfer(b, a)` each lock `a` first. One thread gets `a`. The other thread waits for `a`, and it holds nothing. So no circle can form: the second thread waits for its turn, and then it runs.

`OrderedLocks` runs the same traffic as before: 200,000 transfers between two accounts, half in each direction. On the test Mac, three runs printed:

```text
200,000 opposite transfers in 12 ms, total still 2,000,000
200,000 opposite transfers in 12 ms, total still 2,000,000
200,000 opposite transfers in 10 ms, total still 2,000,000
```

With `-Pargs=argument`, the demo locks `from` first and then `to`. Five runs of five stopped, after 3 to 78 transfers:

```text
stopped after 78 transfers: A-to-B is BLOCKED, B-to-A is BLOCKED
```

The times change with the load of the computer. The number of transfers before the stop is different in each run.

A lock order has three conditions:

- The key is unique and does not change. An account number is a good key.
- Each piece of code follows the order. Put the order in one helper method, and let each caller use it.
- The code calls no unknown code while it holds a lock. A listener can take its own locks in its own order.

One lock order needs all the locks before the first `lock`. Sometimes the code learns the second account only after it reads the first account. That case needs a lock that gives up.

Next action: run the box below, and write the number of transfers before the stop."""

def orders(wide):
    label = ("Two timelines. In the order of the arguments, transfer A takes lock a, transfer B takes lock b, and then each waits for the "
             "lock of the other. With the lower id first, transfer A takes a and then b, and transfer B waits for a and holds nothing.")
    left = [("A: takes a", "first lock"), ("A: waits for b", "holds a"), ("B: takes b", "first lock"), ("B: waits for a", "holds b")]
    right = [("A: takes a", "first lock"), ("A: takes b", "moves the money"), ("B: waits for a", "holds nothing"), ("B: takes a and b", "moves the money")]
    if wide:
        s = Svg(700, 150, label)
        for x0, title, cards, good in ((15, "Order of the arguments", left, False), (365, "Lower id first", right, True)):
            s.text(x0 + 160, 16, title, "cap mute")
            for i, (t, sub) in enumerate(cards):
                x, y = x0 + (i % 2) * 165, 28 + (i // 2) * 56
                hue = "acc" if good and i == 2 else "mint" if good else "stone" if i % 2 else "sky"
                s.card(x, y, 155, 46, t, hue, sub=sub)
        return s.svg()
    s = Svg(340, 292, label)
    for y0, title, cards, good in ((0, "Order of the arguments", left, False), (148, "Lower id first", right, True)):
        s.text(170, y0 + 16, title, "cap sm mute")
        for i, (t, sub) in enumerate(cards):
            x, y = 10 + (i % 2) * 165, y0 + 28 + (i // 2) * 56
            hue = "acc" if good and i == 2 else "mint" if good else "stone" if i % 2 else "sky"
            s.card(x, y, 155, 46, t, hue, sub=sub)
    return s.svg()

FIG3 = figure("With one lock order, transfer B waits for its first lock and holds nothing",
              "The steps of two opposite transfers. In each group, the top row is transfer A and the bottom row is transfer B, from left to right in time.",
              orders(True), orders(False),
              "On the test Mac, the order of the arguments stopped five runs of five of `OrderedLocks`. The lock order finished 200,000 transfers in three runs of three.")

# ------------------------------------------------------------------ part 5: a lock that gives up
S4 = f"""Use `tryLock` when you cannot order the locks: it returns `false` in place of a wait with no end. `ReentrantLock` is a lock object with the methods `lock()` and `unlock()`. It also has two forms of `tryLock`:

- `tryLock()` does not wait. It returns `true` if the lock was free, and `false` if not.
- `tryLock(10, TimeUnit.MILLISECONDS)` waits 10 ms at most.

A transfer that cannot get its second lock releases its first lock, and tries again later:

{pair('''if (from.lock().tryLock(10, TimeUnit.MILLISECONDS)) {
    try {
        if (to.lock().tryLock(10, TimeUnit.MILLISECONDS)) {
            try { /* move the money */ return true; }
            finally { to.lock().unlock(); }
        }
    } finally {
        from.lock().unlock();      // no second lock: give the first lock back
    }
}
Thread.sleep(ThreadLocalRandom.current().nextLong(1, 10));   // rest, then try again''', '''if (from.lock().tryLock(10, TimeUnit.MILLISECONDS)) {
    try {
        if (to.lock().tryLock(10, TimeUnit.MILLISECONDS)) {
            try { /* move the money */ return true }
            finally { to.lock().unlock() }
        }
    } finally {
        from.lock().unlock()       // no second lock: give the first lock back
    }
}
Thread.sleep(ThreadLocalRandom.current().nextLong(1, 10))    // rest, then try again''')}

The `finally` block is the fix. A thread that cannot end its work holds no lock while it rests. This removes the condition "no preemption": the thread gives up its own lock.

`GiveUpDemo` runs two opposite transfers on two `ReentrantLock` objects. Each transfer holds its first lock for 5 ms, and then calls `tryLock()` for its second lock. On the test Mac, one run printed:

```text
  15 ms  transfer-B-to-A gave up in attempt 1
  17 ms  transfer-A-to-B moved the money in attempt 1
  49 ms  transfer-B-to-A moved the money in attempt 2
  49 ms  attempts that gave up: 1; the threads are TERMINATED and TERMINATED
deadlocked threads: 0
```

In six runs, one attempt gave up, and the two transfers ended after 41 to 58 ms. With `-Pargs=lock`, the demo uses `lock()` for the second lock. Then the two threads were `WAITING` after 2 seconds, and the JVM found a deadlock of 2 threads.

The limits:

- A time limit is also a delay. With `tryLock(5, TimeUnit.SECONDS)`, a transfer can stop for 5 seconds before it gives up.
- The caller must handle `false`: try again, or report that the transfer did not run.
- `synchronized` has no `tryLock`. A thread that waits for a monitor cannot give up.

Next action: run the box below, and find the line where a transfer gives up."""

def giveup(wide):
    label = ("Flow of one run. Transfer A to B got its two locks in attempt 1 and moved the money at 17 milliseconds. Transfer B to A "
             "got no second lock and gave up at 15 milliseconds. It rested with no lock, and it moved the money in attempt 2 at 49 milliseconds.")
    if wide:
        s = Svg(700, 150, label)
        s.text(10, 44, "A to B", "lbl", "start").text(10, 110, "B to A", "lbl", "start")
        s.card(90, 16, 190, 50, "Attempt 1: two locks", "mint", sub="17 ms: moves the money")
        s.card(90, 82, 190, 50, "Attempt 1: one lock", "acc", sub="15 ms: gives up")
        s.card(300, 82, 180, 50, "Rest", "stone", sub="holds no lock")
        s.card(500, 82, 190, 50, "Attempt 2: two locks", "mint", sub="49 ms: moves the money")
        s.line(282, 107, 297, 107, "ln", head=True).line(482, 107, 497, 107, "ln", head=True)
        return s.svg()
    s = Svg(340, 282, label)
    s.text(170, 16, "Transfer A to B", "cap sm mute")
    s.card(60, 24, 220, 46, "Attempt 1: two locks", "mint", sub="17 ms: moves the money")
    s.text(170, 96, "Transfer B to A", "cap sm mute")
    s.card(60, 104, 220, 46, "Attempt 1: one lock", "acc", sub="15 ms: gives up")
    s.card(60, 166, 220, 46, "Rest", "stone", sub="holds no lock")
    s.card(60, 228, 220, 46, "Attempt 2: two locks", "mint", sub="49 ms: moves the money")
    s.line(170, 151, 170, 164, "ln", head=True).line(170, 213, 170, 226, "ln", head=True)
    return s.svg()

FIG4 = figure("Transfer B gave up at 15 ms, released its lock, and moved the money at 49 ms",
              "The attempts of the two transfers in one run of `GiveUpDemo`, with the time of each printed line.",
              giveup(True), giveup(False),
              "One run on the test Mac. In six runs, the two transfers ended after 41 to 58 ms. The times change with the load of the computer.")

# ------------------------------------------------------------------ part 6: livelock
S5 = """Rest for a random time before each new attempt. Without the rest, two threads can fail in step. Each thread takes its first lock, fails at its second lock, and tries again at the same time as the other thread.

This is a livelock: the threads run and change state, and no work ends. No thread waits for a lock without end, so the JVM reports no deadlock.

`GiveUpDemo` with `-Pargs=norest` tries again at once. On the test Mac, eight runs gave these results:

- In seven runs, 9 to 230 attempts gave up before the two transfers ended.
- In one run, 615 attempts gave up in 2 seconds, and no transfer ended. The two threads were `TIMED_WAITING`, and the demo printed `deadlocked threads: 0`.

Each of these runs ended only when the timing of the two threads moved apart by chance. With the random rest, 1 attempt gave up in each of six runs.

`LivelockDemo` shows a livelock with no end. Two polite diners share one spoon. Each diner gives the spoon to the other diner while the other diner is hungry. On the test Mac, three runs printed lines such as these:

```text
after 511 ms: diner-0 is RUNNABLE, diner-1 is RUNNABLE
spoon handed over 10,243,469 times in 1,053 ms; meals eaten: 0
```

In about 1 second, the spoon moved 9.3 to 10.8 million times, and no diner ate. With `-Pargs=fixed`, a diner eats after three polite turns. Then the spoon moved 6 times, and the two diners ate.

How do you find a livelock? A thread dump does not help much: the threads look healthy. Count the work that ends. If the processor is busy and the count stays the same, look for a loop that tries again with no rest.

Next action: run the box below, and compare the number of meals in the two runs."""

rows5 = [("No rest: run 1", 230, "230", "sky"), ("No rest: run 2", 104, "104", "sky"), ("No rest: run 3", 97, "97", "sky"),
         ("No rest: run 4", 117, "117", "sky"), ("No rest: run 5", 9, "9", "sky"), ("Random rest", 1, "1", "mint")]
aria5 = ("Bars: the attempts that gave up before the two transfers ended. With no rest, five runs gave 230, 104, 97, 117 and 9. "
         "With a random rest, 1.")
FIG5 = figure("With no rest, the transfers gave up 9 to 230 times, and with a random rest 1 time",
              "Attempts that gave up before the two transfers of `GiveUpDemo` moved the money.",
              bars(rows5, 230, aria5, accent=0), bars(rows5, 230, aria5, accent=0, wide=False),
              "Five runs with `-Pargs=norest` on the test Mac. With the random rest, each of six runs gave 1. Your numbers will be different.")

# ------------------------------------------------------------------ part 7: starvation
S6 = """Use a fair lock when one thread must not wait behind the others without a limit: `new ReentrantLock(true)`. A fair lock gives the next turn to the thread that waited longest.

Starvation is the third way to make no progress. The program works, and one thread gets almost no turn. The default `ReentrantLock` is not fair. A thread that releases the lock can take it again before a thread that waits is awake.

`StarvationDemo` shows it. Four teller threads take one lock in a loop for 2 seconds, and each turn holds the lock for 1 ms. On the test Mac, one run with the default lock printed:

```text
default lock, 2 seconds, 4 threads
  teller-0:       731 turns (55.5%), longest wait   469 ms
  teller-1:       219 turns (16.6%), longest wait   743 ms
  teller-2:        24 turns ( 1.8%), longest wait   726 ms
  teller-3:       342 turns (26.0%), longest wait   503 ms
  total:        1,316 turns
```

In three runs, the teller with the fewest turns got 24, 63 and 142 turns. The longest wait of a teller was 469 to 924 ms. With `-Pargs=fair`, each teller got 333 to 340 turns in three runs, and the longest wait was 4 to 7 ms.

Is the fair lock free? No. With a turn of 1 ms, the two locks did about the same number of turns. With a turn of less than 1 microsecond, the result was different:

- The default lock did 31.7 to 31.9 million turns in 2 seconds.
- The fair lock did 671,000 to 682,000 turns, about 47 times fewer.

So keep the default lock for short turns, and measure before you change it. The same problem has a second fix: hold the lock for less time.

`synchronized` has no fair mode. The documentation of `ReentrantLock` has one more warning: the untimed `tryLock()` takes a free lock at once, also on a fair lock.

Next action: run the box below, and find the teller with the fewest turns."""

rows6 = [("teller-0", 731, "731 turns", "sky"), ("teller-1", 219, "219 turns", "sky"), ("teller-2", 24, "24 turns", "sky"), ("teller-3", 342, "342 turns", "sky")]
aria6 = ("Bars: the turns of four teller threads at one default lock in 2 seconds. teller-0 got 731, teller-1 got 219, teller-2 got 24 "
         "and teller-3 got 342. An equal share is 329 turns.")
FIG6 = figure("With the default lock, one teller got 24 turns of 1,316",
              "Turns of each teller thread at one `ReentrantLock` in 2 seconds. The dashed mark is an equal share: 329 turns.",
              bars(rows6, 731, aria6, accent=2, ref=(329, "equal share: 329")),
              bars(rows6, 731, aria6, accent=2, wide=False, ref=(329, "equal share: 329")),
              "One run of `StarvationDemo` on the test Mac. With the fair lock, each teller got 340 turns. Your numbers will be different.")

# ------------------------------------------------------------------ code for the drill and the compare block
J_DRILL = """void transfer(Account from, Account to, long cents) {
    Account first = from.id() < to.id() ? from : to;
    Account second = first == from ? to : from;
    first.lock().lock();
    try {
        second.lock().lock();
        try {
            from.debit(cents);
            to.credit(cents);
        } finally {
            second.lock().unlock();
        }
    } finally {
        first.lock().unlock();
    }
}"""
K_DRILL = """fun transfer(from: Account, to: Account, cents: Long) {
    val first = if (from.id() < to.id()) from else to
    val second = if (first === from) to else from
    first.lock().lock()
    try {
        second.lock().lock()
        try {
            from.debit(cents)
            to.credit(cents)
        } finally {
            second.lock().unlock()
        }
    } finally {
        first.lock().unlock()
    }
}"""
K_WITHLOCK = """fun transfer(from: Account, to: Account, cents: Long) {
    val first = if (from.id() < to.id()) from else to
    val second = if (first === from) to else from
    first.lock().withLock {                 // kotlin.concurrent.withLock: lock, try, finally unlock
        second.lock().withLock {
            from.debit(cents)
            to.credit(cents)
        }
    }
}"""

# ------------------------------------------------------------------ the record
L = {
 "id": "conc-06",
 "format": 2,
 "title": "Deadlock, livelock and starvation",
 "minutes": 75,
 "goal": "By the end, you can find a deadlock in a thread dump and name the four conditions that it needs. You can remove one condition with a lock order or with `tryLock`, and you can tell a deadlock from a livelock and from starvation.",
 "before": [
  {"id": "conc-04", "idea": "A `synchronized` block takes the monitor of an object. A second thread that wants this monitor is `BLOCKED` until the first thread leaves the block."},
  {"id": "conc-02", "idea": "`jcmd <pid> Thread.print` prints a thread dump: the name, the state and the stack of each thread."}
 ],
 "warmup": {
  "q": "Two threads run 100,000 transfers each between the same two accounts, in opposite directions. `transfer(from, to)` locks `from` and then `to`. The program runs five times on a Mac with 12 cores. How many runs finish?",
  "options": ["All five runs, because the window is very small", "Two or three of the five runs", "No run: each run stops before transfer 100", "No run: each run ends with an exception"],
  "answer": 2,
  "why": "On the test Mac, five runs of five stopped, after 3 to 78 transfers of 200,000. Each thread held one lock and waited for the other lock, and the program printed no exception. With the lower account id first, three runs finished all 200,000 transfers in 10 to 12 ms. Your numbers will be different."
 },
 "sections": [
  {"h": "Two transfers freeze each other", "body": S0, "sim": SIM,
   "try": {"title": "Freeze two transfers", "minutes": 4,
    "steps": ["Read `DeadlockDemo`, and write the lines that you expect.",
              "Run the command of the box from the `labs` folder.",
              "Delete the sleep of 300 ms in `move`, and run the demo three times."],
    "code": jv("DeadlockDemo"),
    "expect": "With the sleep, the demo prints `deadlocked threads: 2` and no line with `moved the money`. On the test Mac, three runs gave this result. Without the sleep, each transfer prints `moved the money`, and the last line is `deadlocked threads: 0`. On the test Mac, ten runs of ten ended in this way. The sleep only makes the window wide."}},
  {"h": "Take a thread dump before you restart", "body": S1, "figure": FIG1,
   "refs": [{"title": "ThreadMXBean.findDeadlockedThreads (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.management/java/lang/management/ThreadMXBean.html", "kind": "docs"}],
   "try": {"title": "Take the dump of a deadlock", "minutes": 5,
    "steps": ["Add `-Pargs=wait` to the command of `DeadlockDemo`, and run it. The demo prints its PID and stays alive for 60 seconds.",
              "In a second terminal, run `jcmd <pid> Thread.print` with that PID.",
              "Find `Found one Java-level deadlock`. Write the line number that the two stacks give.",
              "Run the second command of the box two times, and open the file."],
    "code": {"lang": "bash", "title": "terminal 2", "src": "jcmd <pid> Thread.print\njcmd <pid> Thread.dump_to_file -format=json dump.json\n"},
    "expect": "The dump ends with `Found 1 deadlock.`, and the two stacks give `DeadlockDemo.java:42`. On the test Mac, each of the two threads used less than 0.3 ms of CPU time. The JSON file gives each thread a `state`, a `blockedOn` object and its `monitorsOwned`. The second run of the command prints `dump.json exists, use -overwrite to overwrite`. Your addresses and your PID are different."}},
  {"h": "Four conditions, and you remove one", "body": S2, "figure": FIG2,
   "refs": [{"title": "System Deadlocks (Coffman, Elphick, Shoshani, 1971)", "url": "https://doi.org/10.1145/356586.356588", "kind": "read"}],
   "try": {"title": "Choose a fix for the kitchen", "minutes": 3,
    "steps": ["Read the kitchen case again: 20 cooks, 20 pans, and two pans for each dish.",
              "For each of the four conditions, write one sentence that shows it in the kitchen.",
              "Write two rules for the cooks. Each rule removes one condition."],
    "expect": "A pan has one user, and no cook takes a pan from a second cook. A cook holds one pan and waits for a second pan, and the cooks wait in a circle. Rule 1 removes \"hold and wait\": a cook takes two pans in one step, or cooks with one pan. Rule 2 removes \"no preemption\": a cook that gets no second pan in 1 minute puts the first pan back."}},
  {"h": "One lock order for each transfer", "body": S3, "figure": FIG3,
   "try": {"title": "Run the transfers in two lock orders", "minutes": 4,
    "steps": ["Read `OrderedLocks`, and find the two lines that choose the first lock.",
              "Run the command of the box three times.",
              "Add `-Pargs=argument` to the command, and run it three times."],
    "code": jv("OrderedLocks"),
    "expect": "With the lock order, each run prints `200,000 opposite transfers` and `total still 2,000,000`. On the test Mac, three runs took 10 to 12 ms. With `-Pargs=argument`, the demo waits 3 seconds and prints `stopped after ... transfers`, with the two threads `BLOCKED`. On the test Mac, five runs stopped after 3 to 78 transfers. Your numbers will be different."}},
  {"h": "A lock that gives up: tryLock", "body": S4, "figure": FIG4,
   "refs": [{"title": "ReentrantLock (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/concurrent/locks/ReentrantLock.html", "kind": "docs"}],
   "try": {"title": "Let a transfer give up", "minutes": 4,
    "steps": ["Read `move` in `GiveUpDemo`, and find the `finally` block that releases the first lock.",
              "Run the command of the box three times.",
              "Add `-Pargs=lock` to the command, and run it one time."],
    "code": jv("GiveUpDemo"),
    "expect": "Without an argument, one transfer gives up in attempt 1 and moves the money in attempt 2. The last line is `deadlocked threads: 0`. On the test Mac, six runs ended after 41 to 58 ms. With `-Pargs=lock`, the demo prints `the threads are WAITING and WAITING` and `deadlocked threads: 2`. Your times will be different."}},
  {"h": "Livelock: the threads run, and no work ends", "body": S5, "figure": FIG5,
   "refs": [{"title": "Starvation and Livelock (The Java Tutorials)", "url": "https://docs.oracle.com/javase/tutorial/essential/concurrency/starvelive.html", "kind": "read"}],
   "try": {"title": "See a livelock, then end it", "minutes": 4,
    "steps": ["Run `LivelockDemo` with the command of the box, and read the two lines.",
              "Write the number of meals that you expect with the rule \"three polite turns, then eat\".",
              "Add `-Pargs=fixed` to the command, and run it again.",
              "Run `GiveUpDemo` three times with `-Pargs=norest`, and write the attempts that gave up."],
    "code": jv("LivelockDemo"),
    "expect": "The first run prints two `RUNNABLE` diners, millions of handovers and `meals eaten: 0`. On the test Mac, the spoon moved 9.3 to 10.8 million times in about 1 second. With `-Pargs=fixed`, the demo prints 6 handovers and `meals eaten: 2`. `GiveUpDemo` with `-Pargs=norest` gave up 9 to 230 times in seven runs, and one run did not end in 2 seconds. Your numbers will be different."}},
  {"h": "Starvation: one thread gets almost no turn", "body": S6, "figure": FIG6,
   "try": {"title": "Starve a teller, then use a fair lock", "minutes": 4,
    "steps": ["Run `StarvationDemo` with the command of the box, and find the teller with the fewest turns.",
              "Add `-Pargs=fair` to the command, and run it again.",
              "Run it with `-Pargs='default short'`, and then with `-Pargs='fair short'`. Compare the two totals."],
    "code": jv("StarvationDemo"),
    "expect": "With the default lock, the turns are not equal. On the test Mac, the teller with the fewest turns got 24, 63 and 142 turns in three runs. With `fair`, each teller gets 25% of the turns, and the longest wait was 4 to 7 ms. With `short`, the default lock did 31.7 to 31.9 million turns, and the fair lock did 671,000 to 682,000. Your numbers will be different."}}
 ],
 "analogy": "Two cars meet in the middle of a bridge with one lane. Each car holds its half of the bridge and waits for the other half. No car moves, and the cars behind them wait too. One rule removes the problem: the car from the north always goes first. The picture breaks at one point. A driver can go back, and a thread in a `synchronized` block cannot give up its lock.",
 "in_your_world": "You meet this bug where one piece of code holds two locks. Examples are a transfer between two accounts, a merge of two carts, and a cache that calls a second cache. The usual sign is a service that stops with an idle processor. Take a thread dump before the restart. A database has the same problem with its row locks. The [PostgreSQL manual](https://www.postgresql.org/docs/current/explicit-locking.html) says that the database detects a deadlock and aborts one transaction, and it recommends one consistent lock order.",
 "mistake": "The usual mistake is a lock order that comes from the arguments: `from` first, and then `to`. Each method is correct alone. The program stops only when two calls run in opposite directions at the same time. A test with one thread does not find the bug. Put the order in one helper method that compares a unique key. Then let each caller use that helper.",
 "compare": {
  "title": "The same lock order in Java and Kotlin",
  "java": {"title": "Java", "src": J_DRILL},
  "kotlin": {"title": "Kotlin", "src": K_WITHLOCK},
  "note": "The two versions take the same two locks in the same order, so the two versions are safe for the same reason. Without the order, the two versions stop in the same way: Kotlin adds no protection here. One thing is different. The Kotlin function `withLock` writes the `lock()`, the `try` and the `finally` for you. In Java, you write each `unlock()` in a `finally` block by hand. The thread dump is the same for the two languages, because the two versions call the same `ReentrantLock`."
 },
 "worked": {
  "title": "Find a deadlock behind a callback",
  "steps": [
   {"say": "A bank has a `Ledger` that records each entry, and an `AuditLog` that writes the entries to a file. `post` tells the log about each entry. A timer thread calls `flush`, which writes the entries with the balance of the ledger. Each class is correct alone. Find the circle before you read the next step.",
    "code": "class Ledger {\n    synchronized void post(Entry e) {\n        entries.add(e);\n        auditLog.record(e);              // calls AuditLog with the Ledger lock held\n    }\n    synchronized long balance() { return sum(entries); }\n}\n\nclass AuditLog {\n    synchronized void record(Entry e) { pending.add(e); }\n    synchronized void flush() {\n        long b = ledger.balance();       // calls Ledger with the AuditLog lock held\n        write(pending, b);\n        pending.clear();\n    }\n}", "lang": "java",
    "alt_code": "class Ledger(private val auditLog: AuditLog) {\n    @Synchronized fun post(e: Entry) {\n        entries += e\n        auditLog.record(e)               // calls AuditLog with the Ledger lock held\n    }\n    @Synchronized fun balance(): Long = sum(entries)\n}\n\nclass AuditLog {\n    @Synchronized fun record(e: Entry) { pending += e }\n    @Synchronized fun flush() {\n        val b = ledger.balance()         // calls Ledger with the AuditLog lock held\n        write(pending, b)\n        pending.clear()\n    }\n}", "alt_lang": "kotlin"},
   {"say": "A teller thread is in `post`: it holds the lock of the ledger and wants the lock of the log. The timer thread is in `flush`: it holds the lock of the log and wants the lock of the ledger. These are the two transfers again, with the two locks in two classes. A test program with these two classes stopped in three runs of three on the test Mac, after 1 to 8 entries. It printed these lines (shortened):",
    "code": "deadlocked threads: 2\n  teller-7 waits for AuditLog, holds [Ledger]\n  log-flusher waits for Ledger, holds [AuditLog]", "lang": "text"},
   {"say": "The fix removes \"hold and wait\": no method holds its own lock while it calls the other class. Each method keeps its lock only around its own data.",
    "code": "void post(Entry e) {\n    synchronized (this) { entries.add(e); }\n    auditLog.record(e);                  // 1. no Ledger lock during the call\n}\n\nvoid flush() {\n    long b = ledger.balance();           // 2. read the balance before the own lock\n    List<Entry> batch;\n    synchronized (this) { batch = List.copyOf(pending); pending.clear(); }\n    write(batch, b);                     // 3. the slow write with no lock\n}", "lang": "java",
    "alt_code": "fun post(e: Entry) {\n    synchronized(this) { entries += e }\n    auditLog.record(e)                   // 1. no Ledger lock during the call\n}\n\nfun flush() {\n    val b = ledger.balance()             // 2. read the balance before the own lock\n    val batch = synchronized(this) {\n        pending.toList().also { pending.clear() }\n    }\n    write(batch, b)                      // 3. the slow write with no lock\n}", "alt_lang": "kotlin"},
   {"say": "Now no thread holds one of the two locks while it asks for the other lock, so no circle can form. With this fix, the test program ended 200,000 calls of `post` and 200,000 calls of `flush` in three runs of three. The cost: the balance in a batch can be older than the last entry of the batch. If that is not acceptable, use one lock for the two classes.",
    "code": "", "lang": ""}
  ]
 },
 "lab": {
  "title": "Fix a transfer that stops, then add a transfer that gives up",
  "minutes": 15,
  "files": [f"{lab}/main/{P}/Transfers.java", f"{lab}/main/{P}/Account.java"],
  "run": "./gradlew :concurrency:test --tests 'workbench.concurrency.l06.*'",
  "steps": [
   "Run the tests, and read the messages. On the test Mac, all five tests failed, and two of them stopped at the limit of 10 seconds.",
   "Read `Account`. You do not change it. `debit` and `credit` throw an exception if the thread does not hold the lock of the account.",
   "Fix `Transfers.transfer`: lock the account with the lower `id()` first. Keep each `unlock()` in a `finally` block.",
   "Write `tryTransfer` as a loop that ends at the deadline. In the loop, try each lock for 10 ms. After a failure, release each lock that you hold, and rest for a random 1 to 10 ms.",
   "Run the tests three times, and write the result of each run."
  ],
  "hints": [
   "A transfer from an account to the same account takes one `ReentrantLock` two times. That is correct, because the lock is reentrant. Release it two times.",
   "In `tryTransfer`, put `from.lock().unlock()` in a `finally` block that runs with and without the lock of `to`. One test checks that `from` is free after a failure.",
   "`ThreadLocalRandom.current().nextLong(1, 10)` gives a random rest, and the threads share no `Random` object."
  ],
  "done_when": "All five tests in `TransfersTest` pass in three runs in sequence."
 },
 "drill": {
  "title": "Write the lock order from memory",
  "minutes": 4,
  "prompt": "Close this page and the lab. In an empty file, write `transfer(Account from, Account to, long cents)` with the `ReentrantLock` of each account. Two transfers in opposite directions must not stop each other. Then compare your code with the answer, and check that each `unlock()` is in a `finally` block.",
  "answer": {"lang": "java", "src": J_DRILL, "alt": {"lang": "kotlin", "title": "Kotlin", "src": K_DRILL}}
 },
 "recap": [
  "A deadlock is a circle of threads: each thread holds a lock and waits for a lock that the next thread holds.",
  "Take a thread dump with `jcmd <pid> Thread.print` before the restart. It names the threads, the locks and the line of code.",
  "A deadlock needs four conditions at the same time. Remove one of them.",
  "One lock order by a unique key removes the circle. Put the order in one helper method.",
  "`tryLock` gives up in place of a wait with no end. Release each lock after a failure, and rest for a random time.",
  "In a livelock the threads run and no work ends. In starvation one thread gets almost no turn, and a fair lock gives each thread its turn."
 ],
 "quiz": [
  {"q": "`transfer(from, to)` takes `synchronized (from)` and then `synchronized (to)`. In production, two transfers in opposite directions stop each other. Which change removes the deadlock?",
   "options": ["Make the balance field of each account `volatile`", "Lock the account with the lower id first", "Add `Thread.sleep(1)` between the two locks", "Make `transfer` a `synchronized` method of the account that pays"],
   "answer": 1,
   "why": "With one order for each caller, no thread holds the second lock while it waits for the first lock, so no circle can form. A sleep only changes the timing. A `synchronized` method of the account that pays still locks `from` first and then `to`."},
  {"q": "Two threads call `tryLock()` in a loop and try again at once after a failure. A thread dump shows no deadlock, and the stacks change between two dumps. No transfer ended in the last minute. What is this?",
   "options": ["A deadlock that the JVM did not find in this dump", "Starvation of one of the two threads by the other thread", "A livelock: the threads fail in step", "A long pause of the garbage collector"],
   "answer": 2,
   "why": "The threads run, release their locks and take them again, and no thread makes progress. That is a livelock. A random rest before each new attempt moves the two threads apart. It is not starvation, because no thread makes progress."},
  {"q": "A payment service stopped 10 minutes ago, and its processor use is near zero. What do you do first?",
   "options": ["Restart the service, and read the log after the restart", "Run `jcmd <pid> Thread.print`, and keep the output", "Start a JFR recording, and search it for a deadlock event", "Add `tryLock` to each lock, and deploy the service again"],
   "answer": 1,
   "why": "The thread dump names the threads, the locks and the line of code of a deadlock. A restart deletes this record. On the test Mac, the list of JFR event types of JDK 25 had no event with \"deadlock\" in its name."},
  {"q": "A report thread needs a `ReentrantLock` one time each minute. Teller threads take the same lock in a loop, and the report waits behind them for minutes. The tellers make progress. What is this, and what is one fix?",
   "options": ["Starvation; use `new ReentrantLock(true)`", "A deadlock; make each thread take the locks in one order", "A livelock; add a random rest before each new attempt", "A race condition; make the shared field `volatile`"],
   "answer": 0,
   "why": "The program works, and one thread gets almost no turn: that is starvation. A fair lock gives the next turn to the thread that waited longest. On the test Mac, the longest wait went from 469 to 924 ms to 4 to 7 ms with the fair lock. A shorter time in the lock also helps."},
  {"q": "A thread dump shows two threads in `WAITING (parking)`, each in `ReentrantLock.lock()`. A teammate says: \"No thread is `BLOCKED`, so this is not a deadlock.\" What is correct?",
   "options": ["The teammate is right: a deadlock needs two threads that are `BLOCKED`", "A thread at a `ReentrantLock` shows `WAITING`, so a deadlock is possible", "`WAITING` means that the two threads wait for `notify()`, so a signal was lost", "The dump is not complete, because `jcmd` prints only the threads that run"],
   "answer": 1,
   "why": "Only a thread that waits for a monitor is `BLOCKED`. A thread that waits at a `ReentrantLock` is parked, and its state is `WAITING`. Look for `Found one Java-level deadlock` in the dump: the JVM also finds a circle of `ReentrantLock` objects.",
   "from": "conc-02"}
 ],
 "flashcards": [
  {"front": "What is a deadlock?", "back": "A circle of threads. Each thread holds a lock and waits for a lock that the next thread holds, so no thread can continue."},
  {"front": "Name the four conditions that a deadlock needs.", "back": "Mutual exclusion, hold and wait, no preemption, circular wait. Remove one, and no deadlock can form."},
  {"front": "How does one lock order prevent a deadlock?", "back": "Each thread locks the lower key first. A thread that waits for its first lock holds nothing, so no circle can form."},
  {"front": "A program stopped, and the processor is idle. What do you do first?", "back": "Take a thread dump with `jcmd <pid> Thread.print`, and look for `Found one Java-level deadlock`. Restart after that."},
  {"front": "Which state do two threads show in a deadlock on `ReentrantLock`?", "back": "`WAITING (parking)`, and not `BLOCKED`. The dump says `waiting for ownable synchronizer`."},
  {"front": "What must a thread do after `tryLock` returns `false` for its second lock?", "back": "Release its first lock, rest for a random time, and try again. Without the rest, two threads can fail in step: a livelock."},
  {"front": "Deadlock, livelock, starvation: one line each.", "back": "Deadlock: the threads wait for each other without end. Livelock: the threads run and no work ends. Starvation: the program works and one thread gets almost no turn."}
 ],
 "terms": [
  {"term": "Deadlock", "plain": "A circle of threads in which each thread waits for a lock that the next thread holds."},
  {"term": "Thread dump", "plain": "A list of each thread of a JVM with its name, its state and its stack."},
  {"term": "Circular wait", "plain": "T1 waits for T2, and T2 waits for T1. A circle can have more than two threads."},
  {"term": "Lock order", "plain": "A rule that each thread takes its locks in the same order, for example the lower id first."},
  {"term": "tryLock", "plain": "A method of `ReentrantLock` that returns `false` if it does not get the lock, at once or after a time limit."},
  {"term": "Livelock", "plain": "Threads that run and answer each other, and no work ends."},
  {"term": "Starvation", "plain": "One thread gets almost no turn while the other threads make progress."},
  {"term": "Fair lock", "plain": "A lock that gives the next turn to the thread that waited longest."}
 ],
 "explain_back": {
  "prompt": "A teammate says: \"We use `tryLock(5, TimeUnit.SECONDS)` for each lock now, so the service cannot have a deadlock.\" Explain what is correct, and what can still go wrong.",
  "answer": "It is correct that no thread waits without end: a thread that gets no second lock gives up after 5 seconds. That helps only if the code then releases each lock that it holds and tries again after a random rest. Without the rest, two threads can fail in step, and that is a livelock. A limit of 5 seconds is also a delay of 5 seconds for a transfer. Where the code knows the two locks before it starts, one lock order is the better fix."
 },
 "deeper": {
  "minutes": 10,
  "body": "The detector of the JVM finds only a circle of locks that have an owner.\n\nThe documentation of [ThreadMXBean](https://docs.oracle.com/en/java/javase/25/docs/api/java.management/java/lang/management/ThreadMXBean.html) says that `findDeadlockedThreads()` finds cycles on object monitors and on ownable synchronizers, such as `ReentrantLock`. The older `findMonitorDeadlockedThreads()` finds cycles on monitors only. The two methods do not find a cycle that includes a virtual thread.\n\nA wait for a result has no owner, so the detector does not see it. A test on the test Mac used a thread pool with one thread. A task of the pool gave a second task to the same pool and called `get()` on its result. The second task needs the one thread of the pool, and that thread waits. After 2 seconds the program had no result, and `findDeadlockedThreads()` returned `null`. The stack of the pool thread showed the cause: `FutureTask.get`.\n\nA thread dump as JSON is easier to read with a program. `jcmd <pid> Thread.dump_to_file -format=json dump.json` writes it. On JDK 25 on the test Mac, each thread of the deadlock had a `state`, a `blockedOn` object and a list `monitorsOwned`. That is the data for the circle.\n\nA fair lock has limits. The documentation of [ReentrantLock](https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/concurrent/locks/ReentrantLock.html) says that fairness of locks does not guarantee fairness of thread scheduling. It also says that `tryLock(0, TimeUnit.SECONDS)` follows the fair order, and the untimed `tryLock()` does not."
 },
 "sources": [
  {"title": "Java Language Specification, chapter 17: Threads and Locks", "url": "https://docs.oracle.com/javase/specs/jls/se25/html/jls-17.html"},
  {"title": "ThreadMXBean (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.management/java/lang/management/ThreadMXBean.html"},
  {"title": "ReentrantLock (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/concurrent/locks/ReentrantLock.html"},
  {"title": "Starvation and Livelock (The Java Tutorials)", "url": "https://docs.oracle.com/javase/tutorial/essential/concurrency/starvelive.html"},
  {"title": "System Deadlocks (Coffman, Elphick, Shoshani, ACM Computing Surveys, 1971)", "url": "https://doi.org/10.1145/356586.356588"}
 ]
}
out = ROOT / "content/lessons/conc-06.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
