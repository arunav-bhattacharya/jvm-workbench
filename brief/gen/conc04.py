"""Lesson conc-04, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/conc04.py

Each number in this lesson comes from a run on the test Mac (Apple M2 Max, 12 cores, macOS 27.0.1,
OpenJDK 25.0.5). The runs are listed in brief/retrofit/conc-04.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, sequence, compare, figure, tw

lab = "labs/concurrency/src"
P = "java/workbench/concurrency/l04"
K = "kotlin/workbench/concurrency/l04"
read = lambda p: (ROOT / p).read_text()
demo = lambda name: f"./gradlew :concurrency:demo -Pmain=workbench.concurrency.l04.{name}"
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

# ------------------------------------------------------------------ part 1: the lock, and the reader
S0 = body(
"Put each read and each write of shared data in a `synchronized` block on the same lock object. A reader with no lock sees a transfer that is half done.",
"A bank has two balances, `a` and `b`, with 1,000 in each. A transfer takes 50 from `a` and adds 50 to `b`. A second thread, the auditor, adds the two balances. Money only moves, so each total must be 2,000.",
"A lock is a key that one thread at a time can hold. `synchronized (lock)` takes the key of the object `lock`, runs the block, and gives the key back:",
pair('''private final Object lock = new Object();
private long a = 1_000, b = 1_000;   // the two balances

void transfer(long amount) {
    synchronized (lock) {        // take the lock, or wait until it is free
        a -= amount;
        b += amount;
    }                            // give the lock back
}''', '''private val lock = Any()
private var a = 1_000L               // the two balances
private var b = 1_000L

fun transfer(amount: Long) {
    synchronized(lock) {         // take the lock, or wait until it is free
        a -= amount
        b += amount
    }                            // give the lock back
}'''),
"The debit and the credit are now one step for each thread that takes the same lock. A thread that asks for a held lock waits in the state `BLOCKED`.",
"`AuditDemo` moves 50 from `a` to `b` and back, 200,000 times, always in the lock. The auditor adds `a + b` in a loop until the transfers end. On the test Mac (Apple M2 Max, 12 cores, JDK 25), two runs printed:",
"""```text
auditor skipped the lock: 1,821,915 audits, 665,944 saw a total other than 2,000
auditor took the lock: 223,927 audits, 0 saw a total other than 2,000
```""",
"The transfer code is the same in the two runs, and it is correct. The auditor with no lock read `a` after a debit and `b` before the credit. In three runs, 27% to 48% of its totals were wrong. With the lock, no total was wrong in three runs.",
"The limit: the lock has a price. In each run, the auditor with the lock did fewer audits, because each audit waits for the key.",
"Next action: run the box below, and compare your two lines with the two lines above.")

def half_done(wide):
    label = ("Three parties: the transfer thread, the two balances, and an auditor with no lock. The transfer takes 50 from a. "
             "Then the auditor reads a and b, and its total is not 2,000. After that, the transfer adds 50 to b.")
    return sequence(label, [("Transfer", "mint"), (("Balances a and b", "a and b"), "lilac"), (("Auditor, no lock", "Auditor"), "sky")], [
        ("call", 0, 1, "takes 50 from a"),
        ("note", 1, "half done", "lilac"),
        ("call*", 2, 1, "reads a and b"),
        ("reply", 1, 2, "a total other than 2,000"),
        ("call", 0, 1, "adds 50 to b"),
        ("note", 1, "2,000 again", "lilac"),
    ], wide)

FIG0 = figure("The auditor with no lock reads between the debit and the credit",
              "One transfer and one audit, from the top down. The transfer holds the lock, and the auditor does not ask for it.",
              half_done(True), half_done(False),
              "One run of `AuditDemo` for each form, on the test Mac. With no lock, 665,944 of 1,821,915 audits were wrong (37%). With the lock, 0 of 223,927 were wrong. Your numbers will be different.")

# ------------------------------------------------------------------ part 2: the two promises
S1 = body(
"A monitor makes two promises, and it makes them only to the threads that take it.",
"The lock that each Java object carries is its monitor. The code that a thread runs while it holds a monitor is a critical section. The two promises:",
"""- Mutual exclusion: while one thread holds a monitor, no second thread enters a block on the same monitor.
- Visibility: a thread that takes a monitor sees each write that the last holder made before the release.""",
"The Java Language Specification gives the second promise as a rule of order. The release of a monitor happens before each later lock of that monitor. A thread that skips the lock gets no promise. It can read an old value, or a pair of values that do not agree.",
"The compiler turns the block into two instructions, `monitorenter` and `monitorexit`. `javap` is a tool of the JDK that prints the instructions of a class. For the first block of `AuditDemo`, it printed these lines on the test Mac:",
"""```text
13: monitorenter
35: monitorexit
36: goto          44
41: monitorexit
```""",
"The second `monitorexit` is on the path of an exception, so a block that throws also gives the key back. On the test Mac, one thread threw an exception in a block, and the next thread entered the block.",
"`synchronized` on a method is the short form. An instance method locks `this`. A `static` method locks the object of its class, such as `Bank.class`.",
"In the simulator below, you select the thread that runs its next line. T1 moves 50 in the lock. T2 adds the balances with no lock, and T3 takes the lock first.",
"Next action: in the simulator, make T2 read `a = 50` and `b = 100`, and then try the same with T3.")

SIM = {
 "title": "A transfer in a lock, and two auditors",
 "intro": "You are the scheduler. Click a thread to run its next line. Make T2 read a = 50 and b = 100, a total of 150. Then reset, and try the same with T3.",
 "vars": {"a": 100, "b": 100},
 "locks": ["lock"],
 "threads": [
  {"name": "T1 transfer", "steps": [
   {"op": "lock", "lock": "lock", "code": "synchronized (lock) {"},
   {"op": "read", "var": "a", "reg": "r", "code": "    long r = a;"},
   {"op": "add", "reg": "r", "n": -50, "code": "    r = r - 50;"},
   {"op": "write", "var": "a", "reg": "r", "code": "    a = r;"},
   {"op": "read", "var": "b", "reg": "r", "code": "    r = b;"},
   {"op": "add", "reg": "r", "n": 50, "code": "    r = r + 50;"},
   {"op": "write", "var": "b", "reg": "r", "code": "    b = r;"},
   {"op": "unlock", "lock": "lock", "code": "}"}]},
  {"name": "T2 audit, no lock", "steps": [
   {"op": "read", "var": "a", "reg": "x", "code": "long x = a;"},
   {"op": "read", "var": "b", "reg": "y", "code": "long y = b;"},
   {"op": "note", "code": "report(x + y);"}]},
  {"name": "T3 audit, with the lock", "steps": [
   {"op": "lock", "lock": "lock", "code": "synchronized (lock) {"},
   {"op": "read", "var": "a", "reg": "x", "code": "    long x = a;"},
   {"op": "read", "var": "b", "reg": "y", "code": "    long y = b;"},
   {"op": "unlock", "lock": "lock", "code": "}"},
   {"op": "note", "code": "report(x + y);"}]}]
}

# ------------------------------------------------------------------ part 3: reentrancy
S2 = body(
"A thread that holds a monitor enters each block on the same monitor with no wait. Java monitors are reentrant.",
"An account must not go below zero. So `withdraw` asks `canCover` first, and the two methods lock the same account:",
pair('''public synchronized void withdraw(long cents) {
    if (canCover(cents)) balanceCents -= cents;   // canCover takes the same lock
}

public synchronized boolean canCover(long cents) {
    return balanceCents >= cents;
}''', '''@Synchronized fun withdraw(cents: Long) {
    if (canCover(cents)) balanceCents -= cents    // canCover takes the same lock
}

@Synchronized fun canCover(cents: Long): Boolean = balanceCents >= cents'''),
"`withdraw` holds the monitor of the account, and it calls `canCover`, which asks for the same monitor. With a lock that is not reentrant, the thread waits here for a key that it holds, without end.",
"The JVM counts in place of that. The Java Language Specification says that a thread can lock one monitor many times, and that each release reverses one lock. So each entry adds one to a count, each exit subtracts one, and the monitor is free at zero.",
"`ReentrancyDemo` goes three levels deep. A subclass overrides `withdraw`, and its method calls `super.withdraw`, which calls `canCover`. Each level prints `Thread.holdsLock(this)`. On the test Mac, it printed:",
"""```text
audit:    holds the lock? true
withdraw: holds the lock? true
canCover: holds the lock? true
main:     holds the lock? false
done: no thread waited for a lock that it held
```""",
"The limit: a monitor does not stop the thread that holds it. Code that you call in the lock can call your object again, and it gets in while your data is half changed. The last part of this lesson shows that failure.",
"Next action: run the box below, and count the levels that hold the lock.")

def reentry(wide):
    label = ("Three calls on one thread and one monitor. The withdraw method of the subclass holds the lock. It calls withdraw of "
             "the account, which holds the lock, and that method calls canCover, which also holds the lock. No call waited.")
    steps = (("1. audited withdraw()", "stone"), ("2. withdraw()", "stone"), ("3. canCover()", "acc"))
    if wide:
        s = Svg(700, 112, label)
        s.text(350, 16, "one thread, one monitor", "cap mute")
        s.rect(12, 24, 676, 80, "ghost", rx=8)
        for i, (name, hue) in enumerate(steps):
            x = 24 + i * 226
            s.card(x, 38, 200, 52, name, hue, sub="holds the lock: true")
            if i:
                s.line(x - 24, 64, x - 4, 64, "ln", head=True)
        return s.svg()
    s = Svg(340, 222, label)
    s.text(170, 14, "one thread, one monitor", "cap sm mute")
    s.rect(4, 22, 332, 196, "ghost", rx=8)
    for i, (name, hue) in enumerate(steps):
        y = 32 + i * 62
        s.card(14, y, 312, 46, name, hue, sub="holds the lock: true")
        if i:
            s.line(170, y - 14, 170, y - 4, "ln", head=True)
    return s.svg()

FIG2 = figure("One thread entered the same monitor three times, and it did not wait",
              "The three calls of `ReentrancyDemo`, in order. Each arrow is a call to a `synchronized` method of the same object.",
              reentry(True), reentry(False),
              "`ReentrancyDemo` on the test Mac, three runs of three. After the three calls returned, `main` printed `false`: the monitor was free.")

# ------------------------------------------------------------------ part 4: the lock object
S3 = body(
"Give each piece of shared data one lock object, and make the field `private` and `final`:",
pair("private final Object lock = new Object();", "private val lock = Any()"),
"`private` means that no other class can take the lock. `final` means that the field points to the same object for each thread, at all times.",
"`LockChoice` counts the card payments that the bank refused. Eight threads add 100,000 each, so the total must be 800,000. Four counters differ only in the object that they lock on. On the test Mac, one run printed:",
"""```text
lock on the Integer field:       313,873 of 800,000 declines
lock on new Object():            209,749 of 800,000 declines
static count, lock on this:      287,843 of 800,000 declines
lock on a private final Object:  800,000 of 800,000 declines
```""",
"In six runs, each of the first three counters lost more than half of the counts. Each one has a different error:",
"""- The `Integer` field: `declines++` makes a new `Integer` and puts it in the field. The next thread locks a different object.
- `new Object()`: each call locks its own new object, so no thread waits for a second thread.
- `this` for a `static` count: the eight objects share one count, and each thread locks its own object.""",
"javac warns about the first error: `warning: [identity] attempt to synchronize on an instance of a value-based class`. The Kotlin compiler stops with an error: `Synchronizing on 'Int' is forbidden.`",
"The limit: the correct lock object is not sufficient. Each method that reads or writes the count must take that lock, and no method can use a second lock for the same count.",
"Next action: run the box below, and find the line in the code that loses the counts of each counter.")

rows3 = [("An Integer field", 313873, "313,873", "stone"), ("new Object()", 209749, "209,749", "stone"),
         ("this, for a static count", 287843, "287,843", "stone"), ("A private final Object", 800000, "800,000", "sky")]
aria3 = ("Bar chart: declines counted of 800,000, for four lock objects. A lock on an Integer field: 313,873. A lock on a new "
         "Object in each call: 209,749. A lock on this for a static count: 287,843. A lock on a private final Object: 800,000.")
FIG3 = figure("Only the private final lock counted each of the 800,000 declines",
              "The total that each counter of `LockChoice` gave, of 800,000 declines. A full bar is 800,000.",
              bars(rows3, 800000, aria3, accent=3), bars(rows3, 800000, aria3, accent=3, wide=False),
              "One run of `LockChoice` on the test Mac. In six runs, the `Integer` field gave 284,524 to 343,703, and `new Object()` gave 118,379 to 231,902. `this` gave 285,651 to 325,886, and the private lock gave 800,000 each time.")

# ------------------------------------------------------------------ part 5: a shared lock object
S4 = body(
"Do not lock on an object that code outside your class can reach. A string literal is the worst case.",
"Java keeps one `String` object for each literal of a program. So `\"lock\"` in one class and `\"lock\"` in a second class are the same object.",
"`SharedLiteralLock` has two classes that do not know each other. `TokenCache` loads new data for 1 second, in a block on `\"lock\"`. `Metrics` records one count, also in a block on `\"lock\"`:",
pair('''// in TokenCache
synchronized ("lock") {
    sleep(1_000);                        // a slow load
}

// in Metrics
synchronized ("lock") {
    System.out.println("metrics: recorded");
}''', '''// in TokenCache
synchronized("lock") {
    Thread.sleep(1_000)                  // a slow load
}

// in Metrics
synchronized("lock") {
    println("metrics: recorded")
}'''),
"The demo starts the load, and it starts the `Metrics` thread 100 ms later. On the test Mac, it printed:",
"""```text
metrics thread state after 200 ms: BLOCKED
metrics: recorded
metrics waited about 897 ms for a lock it never shared on purpose
```""",
"The `Metrics` thread waited for the full load of a class that it does not use. In three runs, the wait was 897 to 907 ms.",
"`this` has the same problem in a smaller form. A `synchronized` method locks `this`, and each caller that has your object can lock it also. On the test Mac, a caller held `synchronized (account)` for 500 ms. A thread that called `account.withdraw()` in this time was `BLOCKED`, and it waited 447 ms. A private lock object keeps the lock in your class.",
"Next action: run the box below, and then change one of the two literals.")

def shared(wide):
    label = ("Timeline from 0 to 1,000 milliseconds. TokenCache holds the lock on the literal from 0 to 1,000 ms. The Metrics "
             "thread starts at 100 ms and is BLOCKED until 997 ms: a wait of 897 ms.")
    rows = (("TokenCache holds the lock", 0, 1000, "1,000 ms", "stone"), ("Metrics waits, BLOCKED", 100, 997, "897 ms", "acc"))
    valw = max(tw(r[3], "lbl num") for r in rows)
    if wide:
        left = 10 + max(tw(r[0]) for r in rows) + 6
        span = 700 - left - valw - 22
        s = Svg(700, 104, label)
        s.text(left + 14, 14, "0 ms", "cap mute")
        s.text(left + span - 26, 14, "1,000 ms", "cap mute")
        s.line(left, 22, left, 98, "axis")
        for i, (name, a, b, txt, hue) in enumerate(rows):
            y = 30 + i * 34
            s.text(10, y + 16, name, "lbl", "start")
            s.rect(left + span * a / 1000, y, span * (b - a) / 1000, 24, "bar " + hue, rx=3)
            s.text(690, y + 16, txt, "lbl num", "end")
        return s.svg()
    span = 340 - 20 - valw - 12
    s = Svg(340, 122, label)
    s.text(24, 13, "0 ms", "cap sm mute")
    s.text(10 + span - 26, 13, "1,000 ms", "cap sm mute")
    for i, (name, a, b, txt, hue) in enumerate(rows):
        y = 24 + i * 48
        s.text(10, y + 15, name, "lbl", "start")
        s.rect(10 + span * a / 1000, y + 20, span * (b - a) / 1000, 18, "bar " + hue, rx=3)
        s.text(330, y + 34, txt, "lbl num", "end")
    return s.svg()

FIG4 = figure("Metrics waited 897 ms for a lock that TokenCache held",
              "The time from the start of the load, in milliseconds. Each bar starts and ends at its times.",
              shared(True), shared(False),
              "One run of `SharedLiteralLock` on the test Mac. In three runs, the wait was 897 to 907 ms. With two different literals, the `Metrics` thread ended before the demo read its state.")

# ------------------------------------------------------------------ part 6: slow calls
S5 = body(
"Hold a lock only for the reads and writes of the shared data. Do slow work before the block or after it.",
"Before a transfer, the bank asks a fraud check service on a different computer. In the demo, one answer is a sleep of 40 ms. The code in a `synchronized` block runs one thread at a time. So a slow call in the block makes each other thread wait.",
"`SlowCallUnderLock` has eight threads with five transfers each. Each transfer asks the fraud check, and then adds to the total `movedCents`. One version asks in the block. The second version asks before the block:",
pair('''boolean ok = checkForFraud();           // slow work with no lock held
synchronized (lock) {                   // lock only the shared update
    if (ok) movedCents += 1_999;
}''', '''val ok = checkForFraud()         // slow work with no lock held
synchronized(transferLock) {     // lock only the shared update
    if (ok) movedCents += 1_999
}'''),
"On the test Mac, the demo printed:",
"""```text
fraud check inside the lock:  1,842 ms
fraud check outside the lock:   233 ms
```""",
"With the check in the block, the 40 checks ran in sequence, at about 46 ms each. With the check before the block, eight checks ran at the same time, in five rounds. The two versions gave the correct total.",
"In three runs, the times were 1,842 to 1,866 ms and 233 to 238 ms. The times change with the load of the computer.",
"The limit: move only work that does not use the shared data. A check of the data and the write that depends on it stay together in one block. The worked example below shows a case.",
"Next action: run the box below, and divide the first time by the second time.")

def blocks(s, spots, w, h, cls):
    """Many equal blocks as one shape, so that a group of blocks can have the one accent."""
    s.acc += "acc" in cls.split()
    s.out.append(f'<path class="bar {cls}" d="' + "".join(f"M{x:g} {y:g}h{w:g}v{h:g}h{-w:g}Z" for x, y in spots) + '"/>')

def checks(in_lock):
    """Eight thread rows with five checks of 40 ms each. A panel of 320 units is 1,842 ms, so one check is 8 units."""
    def draw(s, x, y):
        for r in range(8):
            s.line(x, y + r * 15 + 6.5, x + 320, y + r * 15 + 6.5, "axis")
        if in_lock:
            blocks(s, [(x + k * 8, y + k % 8 * 15) for k in range(40)], 8, 13, "acc")
            s.text(x, y + 140, "one at a time", "cap", "start").text(x + 320, y + 140, "1,842 ms", "lbl num", "end")
        else:
            blocks(s, [(x + c * 8, y + r * 15) for r in range(8) for c in range(5)], 8, 13, "mint")
            s.text(x, y + 140, "eight at a time", "cap", "start").text(x + 320, y + 140, "233 ms", "lbl num", "end")
    return draw

aria5 = ("Two panels with eight thread rows on one time scale. With the check in the lock, the 40 checks form a stair: one check at a time, "
         "1,842 milliseconds. With the check before the lock, eight checks are side by side, in five rounds: 233 milliseconds.")
FIG5 = figure("A check in the lock runs alone, and a check before the lock runs with seven others",
              "One row for each of the eight threads, and one block for each fraud check of 40 ms. The two panels have one time scale.",
              compare(aria5, 146, ("Check in the lock", checks(True)), ("Check before the lock", checks(False))),
              compare(aria5, 146, ("Check in the lock", checks(True)), ("Check before the lock", checks(False)), wide=False),
              "One run of `SlowCallUnderLock` on the test Mac. In three runs: 1,842 to 1,866 ms and 233 to 238 ms. The order of the threads in the stair is an example. Your times will be different.")

# ------------------------------------------------------------------ part 7: alien code
S6 = body(
"Copy the data that you need in the lock, release the lock, and then call code that is not yours.",
"A listener is a function that a different class gives to your class. Your class calls it when a value changes. This bank tells its listeners about each new balance, and it calls them while it holds the lock:",
pair('''synchronized (lock) {
    balances.put(accountId, newBalance);
    for (Listener l : listeners) l.onBalance(accountId, newBalance);   // alien code in the lock
}''', '''synchronized(lock) {
    balances[accountId] = newBalance
    for (l in listeners) l.onBalance(accountId, newBalance)            // alien code in the lock
}'''),
"A listener is alien code: you did not write it, and you do not know what it does. The lab has a class with this bug, `FxRateBoard`. On the test Mac, its tests failed in two ways:",
"""- A listener started a helper thread that reads the board, and waited for it. The helper needs the lock that `publish` holds. It did not finish in the 2 seconds of the test.
- A listener added a second listener. The monitor is reentrant, so `subscribe` got in and changed the list. The loop ended with `ConcurrentModificationException`.""",
"The fix has three steps, and only two of them are in the lock:",
pair('''List<Listener> toNotify;
synchronized (lock) {
    balances.put(accountId, newBalance);   // 1. your data, in the lock
    toNotify = List.copyOf(listeners);     // 2. a copy of the list
}
for (Listener l : toNotify) l.onBalance(accountId, newBalance);   // 3. alien code, no lock held''', '''val toNotify = synchronized(lock) {
    balances[accountId] = newBalance       // 1. your data, in the lock
    listeners.toList()                     // 2. a copy of the list (the value of the block)
}
for (l in toNotify) l.onBalance(accountId, newBalance)            // 3. alien code, no lock held'''),
"The limit: two threads can publish at the same time. Then a listener can get the two values in an order that is not the order of the writes. A listener that needs the newest value reads it from your class.",
"Next action: start the task below. It asks you to make this change in `FxRateBoard`.")

def publish(wide):
    label = ("Three steps of a publish method. Step 1, store the balance, and step 2, copy the list of listeners, run in the lock. "
             "Step 3, call each listener, runs after the release, with no lock held.")
    steps = (("1. Store the balance", "your data", "sky"), ("2. Copy the list", "List.copyOf(listeners)", "sky"),
             ("3. Call each listener", "alien code", "acc"))
    if wide:
        s = Svg(700, 112, label)
        s.text(237, 16, "in the lock", "cap mute")
        s.text(584, 16, "after the release", "cap mute")
        s.rect(12, 24, 450, 80, "ghost", rx=8)
        for i, (name, sub, hue) in enumerate(steps):
            x = 24 + i * 226 + (8 if i == 2 else 0)
            s.card(x, 38, 200, 52, name, hue, sub=sub)
        s.line(226, 64, 246, 64, "ln", head=True)
        s.line(464, 64, 480, 64, "ln", head=True)
        return s.svg()
    s = Svg(340, 250, label)
    s.text(170, 14, "in the lock", "cap sm mute")
    s.rect(4, 22, 332, 128, "ghost", rx=8)
    for i, (name, sub, hue) in enumerate(steps[:2]):
        s.card(14, 32 + i * 60, 312, 46, name, hue, sub=sub)
    s.line(170, 80, 170, 88, "ln", head=True)
    s.line(170, 152, 170, 164, "ln", head=True)
    s.text(170, 182, "after the release", "cap sm mute")
    s.card(14, 192, 312, 46, steps[2][0], "acc", sub=steps[2][1])
    return s.svg()

FIG6 = figure("publish() holds the lock for two steps, and it calls the listeners after the release",
              "The three steps of the fixed method, in order. The frame shows the steps that run in the lock.",
              publish(True), publish(False),
              "The form of the fix in the lab. With this form, the four tests of `FxRateBoard` and `DeclineCounter` passed in two runs on the test Mac.")

L = {
 "id": "conc-04",
 "format": 2,
 "title": "synchronized and intrinsic locks",
 "minutes": 60,
 "goal": "By the end, you can protect shared data with `synchronized` and select a safe lock object. You can keep slow calls and listener code out of a locked block.",
 "before": [
  {"id": "conc-03", "idea": "`count++` is a read, an add and a write. Two threads that run these steps at the same time lose updates."},
  {"id": "conc-03", "idea": "A check and the action that depends on it must run as one step, or two threads pass the same check."},
  {"id": "conc-02", "idea": "A thread that waits to enter a `synchronized` block is in the state `BLOCKED`."}
 ],
 "warmup": {
  "q": "`transfer()` moves 50 between two balances in a `synchronized` block. A second thread, the auditor, adds the two balances with no lock while 400,000 transfers run. How many of its totals are wrong?",
  "options": ["None, because `transfer()` runs as one step", "Only some in each million", "More than one in five", "Each total"],
  "answer": 2,
  "why": "On the test Mac, 27% to 48% of the totals were wrong in three runs of `AuditDemo`. A lock keeps out only the threads that ask for the same lock. The auditor did not ask, so it read one balance after a debit and the second balance before the credit."
 },
 "sections": [
  {"h": "Lock the transfer, and lock the reader too", "body": S0, "figure": FIG0,
   "try": {"title": "Audit with the lock and with no lock", "minutes": 4,
    "steps": ["Read `AuditDemo`. The transfer thread always takes the lock, and the auditor takes it only with the argument `locked`.",
              "Run the command of the box from the `labs` folder, and write the number of wrong totals.",
              "Add `-Pargs=locked` to the command, and run it again."],
    "code": jv("AuditDemo"),
    "expect": "With no argument, a large share of the audits see a total other than 2,000. On the test Mac, the share was 27% to 48% in three runs. With `locked`, the line ends with `0 saw a total other than 2,000` in each run, and the number of audits is smaller. Your numbers will be different."}},
  {"h": "The two promises of a monitor", "body": S1, "sim": SIM,
   "refs": [{"title": "Java Language Specification, 17.1: Synchronization", "url": "https://docs.oracle.com/javase/specs/jls/se25/html/jls-17.html", "kind": "docs"}],
   "try": {"title": "Read the lock in the bytecode", "minutes": 3,
    "steps": ["Run `AuditDemo` one time, so that Gradle compiles the class.",
              "Run the command of the box from the `labs` folder.",
              "Find `lambda$main$0` in the output. Count the `monitorenter` lines and the `monitorexit` lines."],
    "code": {"lang": "bash", "title": "javap", "src": "javap -c -p concurrency/build/classes/java/demo/workbench/concurrency/l04/AuditDemo.class\n"},
    "expect": "`lambda$main$0` has two `monitorenter` lines and four `monitorexit` lines: the transfer thread has two blocks. Each block has one `monitorexit` for the normal end and one for the path of an exception. On the test Mac, the first block was at lines 13, 35 and 41."}},
  {"h": "A thread enters its own lock again", "body": S2, "figure": FIG2,
   "try": {"title": "Enter one lock three times", "minutes": 3,
    "steps": ["Read `ReentrancyDemo`. Write your answer: does the program end, or does it wait at `canCover`?",
              "Run the command of the box from the `labs` folder.",
              "Remove `synchronized` from `canCover` (in Kotlin, remove `@Synchronized`). Write the value that you expect in line 3, and run the demo again."],
    "code": jv("ReentrancyDemo"),
    "expect": "The program ends. It prints `true` for the three calls and `false` for `main`. After the change, line 3 still says `true`, as on the test Mac. `canCover` runs on the thread that holds the monitor from `withdraw`, with or without its own `synchronized`."}},
  {"h": "Lock on a private final object", "body": S3, "figure": FIG3,
   "try": {"title": "Count with four lock objects", "minutes": 3,
    "steps": ["Read the four counters of `LockChoice`. Write which of them you expect to print 800,000.",
              "Run the command of the box from the `labs` folder, two times.",
              "Read the output of Gradle above the four lines, and find the warning of javac."],
    "code": jv("LockChoice"),
    "expect": "Only the last line says `800,000 of 800,000`. On the test Mac, the first three lines were below 350,000 in six runs, and they changed from run to run. When Gradle compiles the Java file, javac prints the `[identity]` warning two times. The Kotlin file has three counters, because Kotlin does not compile a lock on an `Int`."}},
  {"h": "A string literal is a lock that all classes share", "body": S4, "figure": FIG4,
   "try": {"title": "Share a lock by accident", "minutes": 3,
    "steps": ["Read `SharedLiteralLock`. Write the state that you expect for the `metrics` thread after 200 ms.",
              "Run the command of the box from the `labs` folder, and read the wait in the last line.",
              "In `Metrics`, change the literal to `\"metrics-lock\"`, and run the demo again."],
    "code": jv("SharedLiteralLock"),
    "expect": "The first run prints `BLOCKED`, and a wait of about 900 ms (897 to 907 ms on the test Mac). With two different literals, `metrics: recorded` is the first line, and the state is `TERMINATED`. The last line then says about 210 ms: that is the sleep of 200 ms in `main`, not a wait for a lock."}},
  {"h": "Keep slow calls out of the lock", "body": S5, "figure": FIG5,
   "try": {"title": "Move the slow call out of the lock", "minutes": 3,
    "steps": ["Read `SlowCallUnderLock`. Write the two times that you expect for 8 threads, 5 transfers each, and 40 ms for each check.",
              "Run the command of the box from the `labs` folder.",
              "In `checkForFraud`, change the sleep to 80 ms. Write the two times that you expect, and run the demo again."],
    "code": jv("SlowCallUnderLock"),
    "expect": "The first time is about eight times the second, because eight threads wait for one lock. On the test Mac, the times were 1,842 to 1,866 ms and 233 to 238 ms. With a sleep of 80 ms, they were 3,451 to 3,469 ms and 436 to 445 ms. Your times will be different."}},
  {"h": "Call listener code after you release the lock", "body": S6, "figure": FIG6}
 ],
 "analogy": "The bank has a vault with one door and one key on a hook. A thread takes the key, goes in, changes the balance book, and puts the key back. Each other thread that wants the key waits at the door. The picture breaks at the walls. A real vault has walls, so nobody reads the book from outside. In Java, the walls are glass: a thread that does not ask for the key reads the fields at any time.",
 "in_your_world": "You meet monitors in each class with a `synchronized` method or block. You see them in a thread dump of a slow service. A thread that waits for a monitor shows `BLOCKED (on object monitor)`, and a line `waiting to lock` names the class of the lock object. You see the alien code problem in each class that keeps a list of listeners or callbacks.",
 "mistake": "The usual mistake is a lock on the write and no lock on the read: a `synchronized` setter and a plain getter. The reader gets no promise from the monitor, so it can read a pair of values in the middle of an update. Search for each use of the field. Each read and each write must be in a block on the same lock object.",
 "compare": {
  "title": "Locks in Java and Kotlin",
  "java": {"title": "Java", "src": "public class DeclineCounter {\n    private final Object lock = new Object();\n    private int declines;\n\n    public void recordDecline() {\n        synchronized (lock) {        // a keyword\n            declines++;\n        }\n    }\n\n    public int total() {\n        synchronized (lock) {\n            return declines;\n        }\n    }\n}\n\npublic class HitCounter {\n    private int hits;\n    public synchronized void hit() { hits++; }      // locks this\n    public synchronized int total() { return hits; }\n}"},
  "kotlin": {"title": "KotlinLocks.kt", "src": read(f"{lab}/demo/{K}/KotlinLocks.kt")},
  "note": "The two files lock in the same way. On the test Mac, the Kotlin file printed `declines = 800000, hits = 800000`. Kotlin has no `synchronized` keyword: `synchronized(lock) { ... }` is a function of the standard library. `javap` showed the same `monitorenter` and `monitorexit` instructions in the Kotlin class. The function returns the value of its block, so `total()` is one expression. `@Synchronized` gives the method the same `synchronized` flag as the Java modifier, so it locks `this`."
 },
 "worked": {
  "title": "Fix a cash limit with the wrong lock and a slow call",
  "steps": [
   {"say": "A bank limits the cash that all its cash machines pay out in one day. The program has one `PayoutLimit` object for each machine, and the total is a `static` field. Before each payout, the code asks the fraud check service, which takes 300 ms. Find the two lock problems.",
    "code": "public class PayoutLimit {\n    private static long paidOutCents;                      // one total for all machines\n    private static final long LIMIT_CENTS = 5_000_000;\n\n    public synchronized boolean tryPayOut(long cents) {    // locks this\n        if (paidOutCents + cents > LIMIT_CENTS) return false;\n        fraudCheck.verify(cents);                          // a web service call, 300 ms\n        paidOutCents += cents;\n        return true;\n    }\n}",
    "lang": "java",
    "alt_code": "class PayoutLimit {\n    companion object {\n        private var paidOutCents = 0L                     // one total for all machines\n        private const val LIMIT_CENTS = 5_000_000L\n    }\n\n    @Synchronized fun tryPayOut(cents: Long): Boolean {   // locks this\n        if (paidOutCents + cents > LIMIT_CENTS) return false\n        fraudCheck.verify(cents)                          // a web service call, 300 ms\n        paidOutCents += cents\n        return true\n    }\n}",
    "alt_lang": "kotlin"},
   {"say": "Problem 1: the method locks `this`, but the total is `static`. Eight machines lock eight monitors. On the test Mac, eight machines asked for 1,000,000 cents each at the same time, and all eight paid, with a limit of 5,000,000. Give the one total one lock.",
    "code": "private static final Object LOCK = new Object();   // 1. one lock for the static total",
    "lang": "java",
    "alt_code": "private val LOCK = Any()        // 1. one lock for the total, in the companion object",
    "alt_lang": "kotlin"},
   {"say": "Problem 2: the call of 300 ms runs in the lock. With one lock and the call in the block, five machines paid and three got `false`, but the eight calls took 1,524 to 1,530 ms. So reserve the amount in the lock, release the lock, and then make the call. If the fraud check refuses, give the amount back, in the lock again.",
    "code": "public boolean tryPayOut(long cents) {\n    synchronized (LOCK) {                                  // 2. check and reserve as one step\n        if (paidOutCents + cents > LIMIT_CENTS) return false;\n        paidOutCents += cents;\n    }\n    try {\n        fraudCheck.verify(cents);                          // 3. the slow call, no lock held\n        return true;\n    } catch (RuntimeException e) {\n        synchronized (LOCK) { paidOutCents -= cents; }     // 4. give the amount back\n        throw e;\n    }\n}",
    "lang": "java",
    "alt_code": "fun tryPayOut(cents: Long): Boolean {\n    synchronized(LOCK) {                              // 2. check and reserve as one step\n        if (paidOutCents + cents > LIMIT_CENTS) return false\n        paidOutCents += cents\n    }\n    try {\n        fraudCheck.verify(cents)                      // 3. the slow call, no lock held\n        return true\n    } catch (e: RuntimeException) {\n        synchronized(LOCK) { paidOutCents -= cents }  // 4. give the amount back\n        throw e\n    }\n}",
    "alt_lang": "kotlin"},
   {"say": "On the test Mac, this version paid five machines, stopped at 5,000,000 cents, and took 309 to 311 ms. The check and the `+=` stay in one block. If you split them, two threads pass the same check, as in the lesson on race conditions. The slow call is the only line that moved out.", "code": "", "lang": ""}
  ]
 },
 "lab": {
  "title": "Select the correct lock, then move listener code out of it",
  "minutes": 15,
  "files": [f"{lab}/main/{P}/DeclineCounter.java", f"{lab}/main/{P}/FxRateBoard.java"],
  "run": "./gradlew :concurrency:test --tests 'workbench.concurrency.l04.*'",
  "steps": [
   "Run the tests. On the test Mac, three of the four tests failed, and javac printed an `[identity]` warning for `DeclineCounter`.",
   "Fix `DeclineCounter`: keep the count in an `int`, and lock on a `private final Object`. Take the same lock in `total()`.",
   "Read `FxRateBoard.publish`. It keeps the newest exchange rate for each pair of currencies. Find the line that calls listener code in the lock.",
   "Fix `publish`: write the map and copy the list of listeners in the lock. Then call each listener of the copy with no lock held.",
   "Run the tests two times, and write the result of each run."
  ],
  "hints": [
   "`declines++` on an `Integer` field is `declines = Integer.valueOf(declines.intValue() + 1)`. Which object does the next thread lock?",
   "`List.copyOf(listeners)` gives a copy that does not change. A listener that subscribes in the loop changes the list of the board, not your copy.",
   "If the test with the helper thread fails after 2 seconds, `publish` still calls a listener while it holds `lock`."
  ],
  "done_when": "All four tests in `SynchronizedTest` pass in two runs in sequence, and javac prints no `[identity]` warning for `DeclineCounter`."
 },
 "drill": {
  "title": "Copy in the lock, call outside it, from memory",
  "minutes": 4,
  "prompt": "Close this page. In an empty file, write a class `StatusBoard` with a `String status`, a list of `Consumer<String>` listeners, `subscribe(listener)` and `update(newStatus)`. `update` stores the status and tells each listener. It must not call a listener while it holds the lock. Then compare your code with the answer.",
  "answer": {"lang": "java", "src": "public class StatusBoard {\n    private final Object lock = new Object();\n    private final List<Consumer<String>> listeners = new ArrayList<>();\n    private String status;\n\n    public void subscribe(Consumer<String> l) {\n        synchronized (lock) { listeners.add(l); }\n    }\n\n    public void update(String newStatus) {\n        List<Consumer<String>> toNotify;\n        synchronized (lock) {\n            status = newStatus;\n            toNotify = List.copyOf(listeners);\n        }\n        for (Consumer<String> l : toNotify) l.accept(newStatus);\n    }\n}",
   "alt": {"lang": "kotlin", "title": "Kotlin", "src": "class StatusBoard {\n    private val lock = Any()\n    private val listeners = mutableListOf<(String) -> Unit>()\n    private var status: String? = null\n\n    fun subscribe(l: (String) -> Unit) {\n        synchronized(lock) { listeners += l }\n    }\n\n    fun update(newStatus: String) {\n        val toNotify = synchronized(lock) {\n            status = newStatus\n            listeners.toList()\n        }\n        for (l in toNotify) l(newStatus)\n    }\n}"}}
 },
 "recap": [
  "A lock keeps out only the threads that take it, so each reader takes the lock also.",
  "A monitor gives mutual exclusion and visibility to the threads that use the same monitor.",
  "Monitors are reentrant: the thread that holds one enters it again with no wait.",
  "Lock on one `private final Object` for each piece of shared data, not on a boxed number, a literal or `new Object()`.",
  "Keep only the reads and writes of the shared data in the block, and do slow work outside it.",
  "Copy the listeners in the lock, release the lock, and then call them."
 ],
 "quiz": [
  {"q": "The program has one `FeeCounter` for each branch of the bank. Which line has the bug?\n\n" + pair('''class FeeCounter {
    private static long feesCents;                // line 2
    public synchronized void add(long cents) {    // line 3
        feesCents += cents;                       // line 4
    }
}''', '''class FeeCounter {
    companion object { private var feesCents = 0L }   // line 2
    @Synchronized fun add(cents: Long) {              // line 3
        feesCents += cents                            // line 4
    }
}'''),
   "options": ["Line 2: a `static` field cannot have a lock", "Line 4: `+=` is not permitted in a `synchronized` method", "Line 3: it locks `this`, and the field is `static`", "No line: the method is `synchronized`"],
   "answer": 2,
   "why": "Each object locks its own monitor, and all objects share `feesCents`. Two branches run `+=` at the same time and lose updates. On the test Mac, the counter of `LockChoice` with this form gave 285,651 to 325,886 of 800,000. A `static` field needs one lock, such as a `private static final Object`."},
  {"q": "A thread is in `synchronized void withdraw()`. It calls `canCover()`, which is `synchronized` on the same object. What occurs?",
   "options": ["It enters at once", "It waits for itself without end", "It throws `IllegalMonitorStateException`", "It waits until `withdraw()` returns"],
   "answer": 0,
   "why": "Java monitors are reentrant. The JVM sees that the thread holds the monitor, and it adds one to the count. On the test Mac, `ReentrancyDemo` entered one monitor three times and ended."},
  {"q": "`publish()` calls each listener in a `synchronized` block. One listener calls a web service that answers after 2 seconds. A second thread calls `rate()`, which locks the same object. What occurs for the second thread?",
   "options": ["Nothing: each listener runs on its own thread", "It waits for up to 2 seconds", "The JVM sees the slow call and releases the lock", "It reads the old rate with no wait"],
   "answer": 1,
   "why": "A listener runs on the thread that publishes, in its critical section. Each thread that needs the same monitor waits until the listener returns. Copy the listeners in the lock, release the lock, and then call them."},
  {"q": "Which object is safe as the lock for the data of one class?",
   "options": ["`\"bank-lock\"`, a string literal", "`Integer.valueOf(1)`", "`this`, in a public class that each caller can lock also", "A `private final Object`"],
   "answer": 3,
   "why": "No other class can take a private lock object, and a `final` field does not change. A literal is one object for all classes of the JVM. On the test Mac, a class waited 897 ms for the literal lock of a different class. `Integer.valueOf(1)` returns a shared object from a cache."},
  {"q": "Two threads run `balances.put(id, balances.get(id) + 1)` on a `ConcurrentHashMap`, and deposits get lost. Which call makes the update exact?",
   "options": ["`balances.merge(id, 1L, Long::sum)`", "`balances.putIfAbsent(id, 1L)`", "`balances.put(id, balances.getOrDefault(id, 0L) + 1)`", "`balances.replace(id, 1L)`"],
   "answer": 0,
   "why": "`get` and `put` are two calls, and a second thread can write between them. `merge` does the read, the add and the write as one step on that key.",
   "from": "conc-03"}
 ],
 "flashcards": [
  {"front": "Which two promises does a monitor make?", "back": "Mutual exclusion: one thread at a time holds it. Visibility: the next holder sees each write that the last holder made before the release."},
  {"front": "Which object does a `synchronized` instance method lock? And a `static synchronized` method?", "back": "The instance method locks `this`. The static method locks the object of the class, such as `Bank.class`."},
  {"front": "Java monitors are reentrant. What does that mean?", "back": "A thread that holds a monitor enters it again with no wait. The JVM counts the entries, and the monitor is free when the count is zero."},
  {"front": "Why is `synchronized (count)` on an `Integer` field wrong?", "back": "`count++` puts a new `Integer` in the field, so the threads lock different objects. javac prints an `[identity]` warning, and Kotlin does not compile it."},
  {"front": "Why is a string literal a bad lock?", "back": "Java keeps one object for each literal. Each class that writes `\"lock\"` locks the same object."},
  {"front": "What does `synchronized (new Object()) { ... }` protect?", "back": "Nothing. Each call locks a new object that no other thread has."},
  {"front": "What do you do before you call listeners from a method that locks?", "back": "Write your data and copy the list in the lock. Release the lock. Then call the listeners of the copy."}
 ],
 "terms": [
  {"term": "Lock", "plain": "A key that one thread at a time can hold. A thread must take it to run the code that it guards."},
  {"term": "Monitor (intrinsic lock)", "plain": "The lock that each Java object carries. `synchronized` takes it and gives it back."},
  {"term": "Mutual exclusion", "plain": "Only one thread at a time runs the code that one lock guards."},
  {"term": "Visibility", "plain": "The promise that one thread sees the writes of a second thread."},
  {"term": "Critical section", "plain": "The code that a thread runs while it holds a lock."},
  {"term": "Reentrant", "plain": "A thread takes a lock that it holds again, with no wait."},
  {"term": "Alien code", "plain": "Code that you do not control, such as a listener or a callback. It can be slow, and it can call your object again."}
 ],
 "explain_back": {
  "prompt": "A friend adds `synchronized` to a `publish()` method that loops over its listeners, \"so that it is safe with many threads\". Explain in your own words what can go wrong, and what you recommend.",
  "answer": "The lock protects the data of the board, but each listener now runs while the lock is held. A slow listener makes each other thread that needs the board wait. A listener that waits for a helper thread stops, if the helper needs the same lock. The monitor is reentrant, so a listener that subscribes on the same thread changes the list in the loop, and the loop ends with `ConcurrentModificationException`. Keep the lock only for the write and for a copy of the list. Then release it, and call the listeners of the copy."
 },
 "deeper": {
  "minutes": 6,
  "body": body(
   "You can record each long wait for a monitor. Java Flight Recorder (JFR) is a recorder of events in the JVM. From the `labs` folder, two commands record `SharedLiteralLock` and print the waits:",
   "```bash\njava -XX:StartFlightRecording=filename=lit.jfr -cp concurrency/build/classes/java/demo workbench.concurrency.l04.SharedLiteralLock\njfr print --events jdk.JavaMonitorEnter lit.jfr\n```",
   "On the test Mac, the output had one event: `duration = 895 ms`, `monitorClass = java.lang.String`, `previousOwner = \"token-refresh\"` and `eventThread = \"metrics\"`. The event also has the stack of the thread that waited. So one recording names the lock, the thread that held it, and the line that waited.",
   "`AuditDemo` declares its two balances `volatile`. A read of a `volatile` field sees the newest write. But the auditor reads two fields, and a transfer can run between the two reads. Each value is new, and the pair still does not agree. Two fields that change together need a lock.",
   "Virtual threads are light threads that the JDK runs on a small number of platform threads. JEP 491 changed `synchronized` for them in JDK 24: a virtual thread that blocks in a `synchronized` block now releases its platform thread. The JEP says that this removes nearly all cases of a virtual thread that is pinned to its platform thread.")
 },
 "sources": [
  {"title": "Java Language Specification, chapter 17: Threads and Locks", "url": "https://docs.oracle.com/javase/specs/jls/se25/html/jls-17.html"},
  {"title": "Intrinsic Locks and Synchronization (The Java Tutorials)", "url": "https://docs.oracle.com/javase/tutorial/essential/concurrency/locksync.html"},
  {"title": "Thread (Java SE 25 API): holdsLock", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/lang/Thread.html"},
  {"title": "JEP 491: Synchronize Virtual Threads without Pinning", "url": "https://openjdk.org/jeps/491"}
 ]
}
# the stage: the lesson in seven steps, at the top of the page (brief/gen/conc04_stage.py)
from conc04_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/conc-04.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
