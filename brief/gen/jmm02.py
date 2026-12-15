"""Lesson jmm-02, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/jmm02.py

Each number in this lesson comes from a run on the test Mac (Apple M2 Max, 12 cores, macOS 27.0.1,
OpenJDK 25.0.5). The runs are listed in brief/retrofit/jmm-02.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, figure

lab = "labs/jmm/src"
P = "java/workbench/jmm/l02"
K = "kotlin/workbench/jmm/l02"
read = lambda p: (ROOT / p).read_text()
demo = lambda name: f"./gradlew :jmm:demo -Pmain=workbench.jmm.l02.{name}"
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

JLS = "https://docs.oracle.com/javase/specs/jls/se25/html/jls-17.html"
JUC = "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/concurrent/package-summary.html#MemoryVisibility"

def table(rows, wide, label, heads, lw, rw):
    """A comparison in two columns: a stone card on the left (the case), a result card on the right.
    rows: (case, result, sub of the result or None, hue of the result). lw, rw: the two card widths."""
    W = 700 if wide else 340
    gap = 20 if wide else 10
    x0 = (W - lw - rw - gap) / 2
    rh = 46 if any(r[2] for r in rows) else 38
    s = Svg(W, 26 + len(rows) * (rh + 10), label)
    cls = "cap mute" if wide else "cap sm mute"
    s.text(x0 + lw / 2, 16, heads[0], cls).text(x0 + lw + gap + rw / 2, 16, heads[1], cls)
    for i, (case, result, sub, hue) in enumerate(rows):
        y = 26 + i * (rh + 10)
        s.card(x0, y, lw, rh, case, "stone")
        s.card(x0 + lw + gap, y, rw, rh, result, hue, sub=sub)
    return s.svg()

# ------------------------------------------------------------------ part 1
S0 = f"""A read is sure to see a write only when the write happens-before the read. The order on the clock gives no promise. In `StopFlagDemo`, `main` wrote the stop flag, and 3 seconds later the worker still read the old value.

Happens-before is a relation between two actions, for example a write of a field and a read of that field. The [documentation of `java.util.concurrent`]({JUC}) gives the rule. A write of one thread is guaranteed to be visible to a read of a second thread only if the write happens-before the read.

Two kinds of rule build the relation:

- Program order. In one thread, each action happens-before each later action of that thread.
- A link between two threads. One thread does a release, and a second thread does the acquire that fits it. The release happens-before the acquire.

The rules chain. Thread T1 writes a field and then does a release. Thread T2 does the acquire and then reads the field. So the write happens-before the read. The figure shows this chain.

What if the chain has no link? Then the program has a data race. In a data race, two threads use one field, one or more of them writes it, and no chain orders the two accesses. The read can give the new value or the old value. As the stop flag showed, it can give the old value in each pass of a loop.

What does happens-before not mean? It is not a time. A write can run a full second before a read and still not happen-before it.

The method for your code is short. For each field that two threads share, name the link between the write and the read. If you cannot name a link, the code has a data race.

Next action: do the box below, and try to name the link for one read."""

def chain(wide):
    label = ("Chain of four steps. Thread T1 writes balance and then does a release. A link joins the release to the acquire "
             "of thread T2. Thread T2 does the acquire and then reads balance, and it is sure to see the write.")
    if wide:
        s = Svg(700, 166, label)
        s.card(40, 10, 190, 46, "T1 writes balance", "sky", sub="a plain field")
        s.line(230, 33, 249, 33, "ln", head=True)
        s.card(255, 10, 190, 46, "T1: release", "sky", sub="leaves the lock")
        s.card(300, 66, 100, 30, "link", "acc")
        s.card(255, 106, 190, 46, "T2: acquire", "sky", sub="takes the same lock")
        s.line(445, 129, 464, 129, "ln", head=True)
        s.card(470, 106, 190, 46, "T2 reads balance", "mint", sub="sure to see the write")
        return s.svg()
    s = Svg(340, 306, label)
    s.card(70, 10, 200, 46, "T1 writes balance", "sky", sub="a plain field")
    s.line(170, 56, 170, 70, "ln", head=True)
    s.card(70, 76, 200, 46, "T1: release", "sky", sub="leaves the lock")
    s.card(120, 132, 100, 30, "link", "acc")
    s.card(70, 172, 200, 46, "T2: acquire", "sky", sub="takes the same lock")
    s.line(170, 218, 170, 232, "ln", head=True)
    s.card(70, 238, 200, 46, "T2 reads balance", "mint", sub="sure to see the write")
    return s.svg()

FIG0 = figure("A read is sure to see a write only through a chain with a link between the two threads",
              "Four actions of two threads. An arrow is program order in one thread. The accent is the link between the threads.",
              chain(True), chain(False),
              "The rule is from the Java Language Specification, section 17.4.5. With no link, the two accesses are a data race.")

# ------------------------------------------------------------------ part 2
C1 = pair('''// the writer
synchronized (LEDGER_LOCK) { balance = 12_000; }

// reader 1: a new lock in each pass
synchronized (new Object()) { seen = balance; }

// reader 2: the lock of the writer
synchronized (LEDGER_LOCK) { seen = balance; }''', '''// the writer
synchronized(LEDGER_LOCK) { balance = 12_000 }

// reader 1: a new lock in each pass
seen = synchronized(Any()) { balance }

// reader 2: the lock of the writer
seen = synchronized(LEDGER_LOCK) { balance }''')

S1 = f"""Use the same lock, or the same `volatile` field, on the write side and on the read side. A lock on a different object links nothing.

The lock rule: the release of a lock happens-before each later take of the same lock. A thread releases the lock when it leaves a `synchronized` block. It takes the lock when it enters one. The take is the acquire of this link.

The `volatile` rule: a write of a `volatile` field happens-before each later read of the same field. A `volatile` field makes no thread wait.

`LockScopeDemo` tests the word "same". A writer sets `balance` inside `synchronized (LEDGER_LOCK)`. A reader loops until it sees the balance, and it reads inside a lock too:

{C1}

On the test Mac, three runs of each case gave these results:

- Reader 1 still ran 3 seconds after the write. It never printed the balance.
- Reader 2 printed `balance = 12000`, and it stopped.
- With `balance` as a `volatile` field, reader 1 also printed the balance.

Why does reader 1 fail? No other thread can get the new object, so no other thread can release its lock. The pair of release and acquire does not exist. The JIT compiler can then remove the lock and read `balance` one time.

Two more runs support this. With the JVM flag `-XX:-EliminateLocks`, the JIT compiler keeps each lock, and reader 1 saw the balance. With `-Xint`, reader 1 also saw it. Neither run makes the code correct: it has a data race in each of them.

The same mistake has a more usual form: a `synchronized` setter with a plain getter. The writer releases the lock, and the reader never takes it.

Next action: run the box below, and write which reader stops."""

M1 = ("Table with three rows. A reader that locks a new object in each pass never sees the write. A reader that locks LEDGER_LOCK, "
      "the lock of the writer, sees 12000. A reader with a new lock and a volatile balance field also sees 12000.")
FIG1 = figure("The reader with its own lock never saw the balance, and the reader with the lock of the writer saw it",
              "Three ways to read `balance` in `LockScopeDemo`, and what the reader did in three runs of each.",
              table([("Reader locks a new object", "never sees the write", "still in the loop after 3 s", "acc"),
                     ("Reader locks LEDGER_LOCK", "sees 12000", "the lock of the writer", "mint"),
                     ("New object, volatile balance", "sees 12000", "the same volatile field", "mint")], True, M1,
                    ("The read side", "The reader"), 280, 280),
              table([("A new lock", "never sees it", None, "acc"), ("LEDGER_LOCK", "sees 12000", None, "mint"),
                     ("volatile field", "sees 12000", None, "mint")], False, M1, ("The read side", "The reader"), 155, 155),
              "Measured on the test Mac. The writer always wrote inside `synchronized (LEDGER_LOCK)`.")

# ------------------------------------------------------------------ part 3
C2A = pair('''worker.start();
worker.join();                 // waits for the worker, and links its writes to main
System.out.println(total);''', '''val worker = thread { /* adds the 20 shops */ }   // thread { } calls start()
worker.join()                  // waits for the worker, and links its writes to main
println(total)''')
C2B = pair('''Thread printer = new Thread(() -> print(settings));
printer.start();
settings = loadSettings();     // after start(): no link to the printer thread''', '''val printer = thread { print(settings) }
settings = loadSettings()      // after start(): no link to the printer thread''')

S2 = f"""Wait for a thread with `join()`, and you can read each value that the thread wrote. A `sleep` gives you no such promise.

Two rules link a thread to its parent, the thread that starts it:

- `start()` happens-before each action of the new thread. The new thread sees each write that the parent made before `start()`.
- Each action of a thread happens-before the return of `join()` on that thread. After `join()`, the parent sees each write of the worker, also in plain fields.

`SleepIsNotJoinDemo` uses neither rule. A worker adds the sales of 20 shops, with one slow call for each shop, and then it writes `total`. `main` sleeps 50 ms and reads `total`. On the test Mac, each of three runs printed:

```text
after sleep(50): total = 0 (expected 2,000,000)
```

The sleep was too short: in ten runs of a test for this lesson, the worker needed 259 to 280 ms. A longer sleep is still no fix. With `Thread.sleep(5_000)`, three runs printed 2,000,000, and the code still had a data race. The [Java Language Specification]({JLS}#jls-17.3) says that `sleep` links no threads. The fix is to wait for the worker:

{C2A}

With `join()`, three runs printed 2,000,000.

The start rule covers only the writes before `start()`. This code writes one line too late:

{C2B}

In a test on the test Mac, `loadSettings()` took 1 ms. The printer thread read `null` in 1,000 trials of 1,000.

Next action: run the box below, and replace the sleep with a `join()`."""

def family(wide):
    label = ("Sequence with a parent thread and a worker thread. The start call of the parent links to the worker, which reads the "
             "input and writes the total. The end of the worker links to the return of join in the parent. A sleep of the parent "
             "has no link to the worker.")
    if wide:
        s = Svg(700, 204, label)
        s.text(350, 16, "parent thread", "cap mute")
        s.card(40, 26, 180, 46, "start()", "sky", sub="after its own writes")
        s.card(260, 26, 180, 46, "sleep(50)", "ghost", sub="no link to the worker")
        s.card(480, 26, 180, 46, "join() returns", "acc", sub="then reads total")
        s.card(150, 128, 400, 46, "reads the input, writes total", "mint", sub="sees each write that came before start()")
        s.text(350, 194, "worker thread", "cap mute")
        s.line(130, 72, 196, 122, "ln", head=True)
        s.line(504, 128, 568, 78, "ln", head=True)
        return s.svg()
    s = Svg(340, 296, label)
    s.card(60, 10, 220, 46, "parent: start()", "sky", sub="after its own writes")
    s.line(170, 56, 170, 72, "ln", head=True)
    s.card(40, 76, 260, 46, "worker: writes total", "mint", sub="sees the writes before start()")
    s.line(170, 122, 170, 138, "ln", head=True)
    s.card(60, 142, 220, 46, "parent: join() returns", "acc", sub="the parent reads total")
    s.text(170, 220, "in the place of join():", "cap sm mute")
    s.card(60, 232, 220, 46, "parent: sleep(50)", "ghost", sub="no link to the worker")
    return s.svg()

FIG2 = figure("start() carries the writes of the parent to the worker, and join() carries the writes of the worker back",
              "The actions of a parent thread and of its worker. An arrow is a link between the two threads.",
              family(True), family(False),
              "The two rules are from the Java Language Specification, section 17.4.4. A sleep is on no arrow: it gives no link.")

# ------------------------------------------------------------------ part 4
C3 = pair('''// loader thread                  // request thread
rates = "EURUSD 1.0842";   // A   while (!ready) { }     // C: sees true
ready = true;              // B   String r = rates;      // D''', '''// loader thread                  // request thread
rates = "EURUSD 1.0842"    // A   while (!ready) { }     // C: sees true
ready = true               // B   val r = rates          // D''')

S3 = f"""Write the data first and the flag last. Then one `volatile` flag covers a full group of plain fields.

Happens-before chains: if A happens-before B, and B happens-before C, then A happens-before C. `PiggybackDemo` uses this chain. A loader thread publishes exchange rates, and a request thread waits for a flag:

{C3}

`ready` is `volatile`, and `rates` is plain. A is before B in program order. B is a `volatile` write, and C is a `volatile` read that sees it. C is before D in program order. So A happens-before D, and the request thread is sure to see the rates.

The demo also runs the wrong order: B first, and then A. Now no link covers the write of `rates`. On the test Mac, one launch printed:

```text
run 1: the reader got null in 0 trials with the data first,     440 with the flag first (of 200,000)
run 2: the reader got null in 0 trials with the data first,      27 with the flag first (of 200,000)
run 3: the reader got null in 0 trials with the data first,       0 with the flag first (of 200,000)
```

Three launches gave nine runs. With the data first, the reader got `null` in 0 trials of each run. With the flag first, it got `null` in 0 to 440 trials. The 0 of run 3 does not show that the wrong order is safe. It shows that a data race can hide.

The chain has two conditions:

- The plain writes come before the release.
- The reader uses the data only after its acquire saw the release. If the read of `ready` gives `false`, the reader has no promise for `rates`.

A lock chains in the same way. Each write before the end of a `synchronized` block is visible to the next thread that takes the same lock.

Next action: run the box below, and write the two counts of each run."""

rows3 = [("Data first, each run", 0, "0", "mint"), ("Flag first, run 1", 440, "440", "sky"),
         ("Flag first, run 2", 27, "27", "sky"), ("Flag first, run 3", 0, "0", "sky")]
aria3 = ("Bars: with the data first, the reader got null in 0 trials of 200,000 in each run. With the flag first, the reader got "
         "null in 440 trials in run 1, in 27 trials in run 2 and in 0 trials in run 3.")
FIG3 = figure("With the flag first, the reader got null in up to 440 trials, and with the data first in none",
              "The number of trials of 200,000 in which the request thread read `rates` as `null`, for one launch of `PiggybackDemo`.",
              bars(rows3, 500, aria3, accent=1), bars(rows3, 500, aria3, accent=1, wide=False),
              "One launch on the test Mac. In nine runs, the count with the flag first was between 0 and 440. Your counts will be different.")

# ------------------------------------------------------------------ part 5
C4 = pair('''private final CountDownLatch done = new CountDownLatch(1);
private String authCode;          // a plain field

void complete(String code) {
    authCode = code;              // 1. write the data
    done.countDown();             // 2. release
}

String awaitReply() throws InterruptedException {
    done.await();                 // 3. acquire: the thread sleeps until the release
    return authCode;              // 4. sees the write of step 1
}''', '''private val done = CountDownLatch(1)
private var authCode: String? = null   // a plain property

fun complete(code: String) {
    authCode = code               // 1. write the data
    done.countDown()              // 2. release
}

fun awaitReply(): String? {
    done.await()                  // 3. acquire: the thread sleeps until the release
    return authCode               // 4. sees the write of step 1
}''')

S4 = f"""Use a class of `java.util.concurrent` to pass data between threads, and do not build a flag of your own. Each of these classes has a release side and an acquire side, and its [documentation]({JUC}) names them.

An example: a request thread waits for the reply of a card issuer, and an I/O thread delivers the reply. A loop on a flag of your own (`while (!done) {{ }}`) has three problems. The flag needs `volatile`. The loop uses a full core while it waits. The loop does not react to an interrupt.

A `CountDownLatch` does the same job with none of these problems. A latch is a gate that opens when its count gets to zero:

{C4}

`countDown()` is the release, and the return of `await()` is the acquire. Each write before `countDown()` is visible after `await()` returns. So `authCode` stays a plain field.

The lab has this class with a plain flag. On the test Mac, its test failed: the request thread still waited 5 seconds after the reply. With the latch, the test passed.

The figure shows four pairs from the documentation. Two conditions are the same as for a lock:

- The two sides use the same object: the same queue, the same latch, the same future.
- The writer stops its writes to the data after the release. A change to a ticket after `queue.put(ticket)` has no link.

Next action: do the box below, and name the link in each of the four cases."""

M4 = ("Table with four pairs. Left, the release side. Right, the acquire side. queue.put links to queue.take. executor.submit links "
      "to the start of the task. The end of the task links to the return of future.get. latch.countDown links to the return of latch.await.")
FIG4 = figure("Each class of java.util.concurrent has a release side and an acquire side",
              "Four pairs from the documentation of the package. The writes before the left action are visible after the right action.",
              table([("queue.put(x)", "queue.take() returns x", None, "mint"),
                     ("executor.submit(task)", "the task starts", None, "mint"),
                     ("the task ends", "future.get() returns", None, "mint"),
                     ("latch.countDown()", "latch.await() returns", None, "acc")], True, M4,
                    ("Release: the write side", "Acquire: the read side"), 280, 280),
              table([("queue.put(x)", "queue.take()", None, "mint"), ("submit(task)", "the task starts", None, "mint"),
                     ("the task ends", "future.get()", None, "mint"), ("countDown()", "await() returns", None, "acc")], False, M4,
                    ("Release", "Acquire"), 155, 155),
              "From \"Memory Consistency Properties\" in the documentation of `java.util.concurrent`. The accent is the pair of the code above.")

# ------------------------------------------------------------------ the record
L = {
 "id": "jmm-02",
 "format": 2,
 "title": "Happens-before, the rules that matter",
 "minutes": 60,
 "goal": "By the end, you can name the happens-before link that makes a read see a write of a second thread. You can find a data race where no link exists, and fix it with a lock, a `volatile` field, `join()` or a class of `java.util.concurrent`.",
 "before": [
  {"id": "jmm-01", "idea": "A plain field gives no promise that a thread sees the write of a second thread, also seconds later."},
  {"id": "conc-04", "idea": "`synchronized` lets one thread at a time into the code that uses one lock."},
  {"id": "conc-02", "idea": "`join()` waits for a thread to end."}
 ],
 "warmup": {
  "q": "A writer sets `balance = 12_000` inside `synchronized (LEDGER_LOCK)`. A reader loops until `balance` is not 0, and it reads `balance` inside `synchronized (new Object())`. What does the reader do in the 3 seconds after the write?",
  "options": ["It sees 12,000 in its next pass, because its read is in a `synchronized` block", "It sees 12,000 after the writer leaves its block", "It stays in the loop and never sees 12,000", "It throws `IllegalMonitorStateException`"],
  "answer": 2,
  "why": "On the test Mac, the reader still ran 3 seconds after the write, in three runs of three. A lock links two threads only when the two threads use the same lock. No other thread can get the new object, so its lock gives no link, and the JIT compiler can remove it."
 },
 "sections": [
  {"h": "Happens-before is a promise about what a read sees", "body": S0, "figure": FIG0,
   "refs": [{"title": "java.util.concurrent: Memory Consistency Properties (Java SE 25 API)", "url": JUC, "kind": "docs"}],
   "try": {"title": "Name the link, or name the race", "minutes": 3,
    "steps": ["Read the case. T1 runs `balance = 12_000` on a plain field. One second later, T2 reads `balance`, with no lock.",
              "Write the chain on paper: the write, the release, the acquire, the read. Leave a gap for each action that the code does not have.",
              "Decide: is T2 sure to read 12,000?"],
    "expect": "The chain has no release and no acquire, so it has no link. This is a data race, and T2 can read 12,000 or the old value. One second on the clock is not a link."}},
  {"h": "Only the same lock or the same volatile field links two threads", "body": S1, "figure": FIG1,
   "try": {"title": "Read with your own lock, then with the same lock", "minutes": 4,
    "steps": ["Read `LockScopeDemo`, and write your guess: does the reader with its own lock see the balance?",
              "Run the command of the box from the `labs` folder.",
              "Add `-Pargs=shared` to the command, and run it again. Now the reader locks `LEDGER_LOCK`.",
              "Remove `-Pargs=shared`. Make `balance` a `volatile` field (`@Volatile` in Kotlin), and run the demo again."],
    "code": jv("LockScopeDemo"),
    "expect": "The first run ends with `reader still spinning 3 s later? true`. With `-Pargs=shared`, the reader prints `saw balance = 12000`, and the last line ends with `false`. With a `volatile` field, the reader with its own lock also prints the balance. On the test Mac, three runs of each case gave these results."}},
  {"h": "start() and join() link a thread to its parent, and sleep() links nothing", "body": S2, "figure": FIG2,
   "try": {"title": "Replace a sleep with a join", "minutes": 4,
    "steps": ["Read `SleepIsNotJoinDemo`, and write the total that you expect `main` to print.",
              "Run the command of the box from the `labs` folder.",
              "Replace `Thread.sleep(50)` with `worker.join()`, and run the demo again."],
    "code": jv("SleepIsNotJoinDemo"),
    "expect": "The first run prints `total = 0`. On the test Mac, the worker needed 259 to 280 ms, and `main` read the total after 50 ms. With `join()`, the demo prints `total = 2,000,000` in each run. The text `after sleep(50)` in the output line stays, because it is part of the print call."}},
  {"h": "One link carries each write that came before it", "body": S3, "figure": FIG3,
   "try": {"title": "Write the flag too early", "minutes": 4,
    "steps": ["Read `PiggybackDemo`, and find the two orders of the loader: the data first, and the flag first.",
              "Write the count of `null` that you expect for each order.",
              "Run the command of the box three times, and write the two counts of each run."],
    "code": jv("PiggybackDemo"),
    "expect": "With the data first, the count is 0 in each run. With the flag first, the count changes from run to run. On the test Mac, nine runs gave 0 to 440 of 200,000. A count of 0 with the flag first is a legal result, and the code is still wrong."}},
  {"h": "java.util.concurrent gives you ready links", "body": S4, "figure": FIG4,
   "refs": [{"title": "java.util.concurrent: Memory Consistency Properties (Java SE 25 API)", "url": JUC, "kind": "docs"}],
   "try": {"title": "Name the link in four cases", "minutes": 4,
    "steps": ["Case 1: `order.setTotal(500); executor.submit(() -> pack(order));`. The task reads `order.total()`. Name the link, or write \"none\".",
              "Case 2: `queue.put(ticket); ticket.setNote(\"no onions\");`. The cook runs `queue.take().note()`. Name the link for the note.",
              "Case 3: T1 runs `x = 1; v = 1;`. T2 runs `if (w == 1) print(x);`. `v` and `w` are two different `volatile` fields.",
              "Case 4: T1 runs `synchronized (ledger) { total += 5; }`. T2 runs `synchronized (ledger) { print(total); }`."],
    "expect": "Case 1: the submit of the task. Each write before `submit` is visible to the task. Case 2: none for the note, because `setNote` runs after `put`. Case 3: none, because the write and the read use two different `volatile` fields. Case 4: the lock `ledger`, if the block of T1 ran first."}}
 ],
 "analogy": "A cashier writes the closing balance in a ledger, locks the ledger in a cabinet, and leaves the key for the night manager. The night manager opens that cabinet with that key, and she can trust each line that the cashier wrote before the lock. The cashier does the release, and the night manager does the acquire. A sign \"ledger closed\" on the cabinet is a `volatile` field: nobody waits for it, and each reader of the sign gets the same promise. The picture breaks at one point: nothing moves from one place to a second place. The two threads look at the same memory, and a reader with no link frequently sees the write, with no promise.",
 "in_your_world": "You use these links each day, and frequently you do not name them. A task that you submit to an executor sees the objects that you made before the submit. A consumer sees the fields of a message that a producer put into a `BlockingQueue`. A bug starts when a thread changes an object after the release. Two examples: a field that the code sets after `submit`, and a DTO that the producer changes after `put`. In a code review, ask one question for each shared field: which link is between this write and that read?",
 "mistake": "The usual mistake is a class with a `synchronized` setter and a plain getter. The writer releases the lock, and the reader never takes it, so no link exists. `LedgerTotals` in the lab has this form. On the test Mac, its report thread still waited 5 seconds after the last write. The fix is the same lock on the read side: make the getter `synchronized`. A `volatile` field also gives the link, and the `synchronized` on `add` must stay, because `+=` is a read, an add and a write.",
 "compare": {
  "title": "The same lock on the write side and on the read side",
  "java": {"title": "LedgerTotals.java", "src": 'public class LedgerTotals {\n    private long total;   // guarded by this\n\n    public synchronized void add(long cents) {\n        total += cents;\n    }\n\n    // hb: the release at the end of add() pairs with the acquire here\n    public synchronized long total() {\n        return total;\n    }\n}'},
  "kotlin": {"title": "LedgerTotals.kt", "src": 'class LedgerTotals {\n    private val lock = Any()\n    private var totalCents = 0L   // guarded by lock\n\n    fun add(cents: Long) {\n        synchronized(lock) { totalCents += cents }\n    }\n\n    // hb: same lock object on both sides\n    fun total(): Long = synchronized(lock) { totalCents }\n}'},
  "note": "The two classes take the same lock to write and to read, so each `total()` sees each `add()` that released the lock before it. In Kotlin, `synchronized(lock) { }` is a function of the standard library, and not a keyword. Kotlin code frequently locks a private `val lock = Any()`, so that code outside the class cannot take the lock. For a method that locks `this`, Java has the `synchronized` modifier, and Kotlin has the `@Synchronized` annotation. On the test Mac, the Kotlin twins of the demos gave the same results as the Java demos."
 },
 "worked": {
  "title": "Find the write that has no link when an order goes to a pool",
  "steps": [
   {"say": "A shop takes orders. A thread builds an `Order` and gives it to a pool of packer threads through an executor. Then the thread sets the time of arrival. The packers log that time, and a small number of log lines say `receivedAt=null`. List each write and each read, with its thread, before you read the next step.",
    "code": 'void onOrder(String text) {                       // the receiving thread\n    Order order = Order.parse(text);              // 1. build a changeable object\n    packers.submit(() -> pack(order));            // 2. hand it to a pool thread\n    order.setReceivedAt(Instant.now());           // 3. one more write, after the handover\n}', "lang": "java",
    "alt_lang": "kotlin", "alt_code": 'fun onOrder(text: String) {                       // the receiving thread\n    val order = Order.parse(text)                 // 1. build a changeable object\n    packers.execute { pack(order) }               // 2. hand it to a pool thread\n    order.receivedAt = Instant.now()              // 3. one more write, after the handover\n}'},
   {"say": "The writes of step 1 are before `submit` in program order, and `submit` happens-before the start of the task. So the packer sees them. The write of step 3 is after `submit`, and nothing links it to the packer. That read is a data race. A copy of this code ran six times on the test Mac. The packer read `null` in 0 to 8 orders of 100,000.", "code": "", "lang": ""},
   {"say": "Put each write before the release, and do not change the object after it. Then the one link covers all the writes.",
    "code": 'void onOrder(String text) {\n    Order order = Order.parse(text);\n    order.setReceivedAt(Instant.now());          // 1. every write happens before the release\n    packers.submit(() -> pack(order));           // 2. submit carries them all to the packer\n    // 3. no writes to order after this line\n}', "lang": "java",
    "alt_lang": "kotlin", "alt_code": 'fun onOrder(text: String) {\n    val order = Order.parse(text)\n    order.receivedAt = Instant.now()             // 1. every write happens before the release\n    packers.execute { pack(order) }              // 2. the handover carries them all to the packer\n    // 3. no writes to order after this line\n}'},
   {"say": "If the first thread needs the answer of the packer, `Future.get()` is the link back. Each action of the task happens-before the return of `get()`. No field of `Order` needs `volatile`. A better design: build the order one time with all its fields, as a Java record or as a Kotlin `data class` with only `val` properties. Then no thread can write after the release.",
    "code": "Future<Label> f = packers.submit(() -> pack(order));\nLabel label = f.get(2, TimeUnit.SECONDS);   // hb: the task's actions happen-before get() returns", "lang": "java",
    "alt_lang": "kotlin", "alt_code": "val f: Future<Label> = packers.submit(Callable { pack(order) })\nval label = f.get(2, TimeUnit.SECONDS)   // hb: the task's actions happen-before get() returns"}
  ]
 },
 "lab": {
  "title": "Name the link, then fix three classes",
  "minutes": 15,
  "files": [f"{lab}/main/{P}/LedgerTotals.java", f"{lab}/main/{P}/IssuerReply.java", f"{lab}/main/{P}/PartitionReconciler.java"],
  "run": "./gradlew :jmm:test --tests 'workbench.jmm.l02.*'",
  "steps": [
   "Read the three classes. `LedgerTotals` keeps a total, `IssuerReply` passes one reply to a thread that waits, and `PartitionReconciler` adds parts on worker threads.",
   "Run the tests, and read the three messages. On the test Mac, three tests of five failed, and the run took about 12 seconds.",
   "In `LedgerTotals`, give `total()` a link to `add()`. Write a `// hb:` comment that names the rule.",
   "In `IssuerReply`, replace `boolean done` with a `CountDownLatch` of 1. Write the `// hb:` comment.",
   "In `PartitionReconciler`, replace the sleep with a `join()` of each worker. Then run the tests three times."
  ],
  "hints": [
   "`LedgerTotals` has two correct fixes: a `synchronized` getter, or a `volatile` field. In each fix, `add` stays `synchronized`.",
   "In `IssuerReply`, call `countDown()` after the two writes, and call `await()` before the two reads. `awaitReply()` declares `InterruptedException` for this.",
   "In `PartitionReconciler`, keep the threads in a list. Start all of them in the first loop, and join them in a second loop."
  ],
  "done_when": "All five tests in `HappensBeforeTest` pass in three runs in sequence, and each fix has a `// hb:` comment that names its link."
 },
 "drill": {
  "title": "Write a slot for one result from memory",
  "minutes": 5,
  "prompt": "Close this page. Write the class `OneShot<T>`. A producer thread calls `void set(T value)` one time. `T get()` waits until the value is there. Use a `CountDownLatch` and no `volatile`. Mark the happens-before link in a comment, and then compare your code with the answer.",
  "answer": {"lang": "java", "src": 'public final class OneShot<T> {\n    private final CountDownLatch done = new CountDownLatch(1);\n    private T value;   // plain: the latch orders it\n\n    public void set(T v) {\n        value = v;          // 1. write\n        done.countDown();   // 2. release\n    }\n\n    // hb: actions before countDown() happen-before actions after await() returns\n    public T get() throws InterruptedException {\n        done.await();       // 3. acquire\n        return value;       // 4. sees the write from step 1\n    }\n}',
   "alt": {"lang": "kotlin", "src": 'class OneShot<T> {\n    private val done = CountDownLatch(1)\n    private var value: T? = null   // plain: the latch orders it\n\n    fun set(v: T) {\n        value = v          // 1. write\n        done.countDown()   // 2. release\n    }\n\n    // hb: actions before countDown() happen-before actions after await() returns\n    fun get(): T {\n        done.await()       // 3. acquire\n        @Suppress("UNCHECKED_CAST")\n        return value as T  // 4. sees the write from step 1\n    }\n}'}}
 },
 "recap": [
  "A read is sure to see a write of a second thread only if the write happens-before the read. The order on the clock gives no promise.",
  "A lock or a `volatile` field links two threads only if the two threads use the same lock or the same field.",
  "`start()` and `join()` link a thread to its parent. `sleep()` links nothing.",
  "The links chain: write the data before the release, and read it after the acquire. Then one link covers many plain fields.",
  "Each class of `java.util.concurrent` documents its release side and its acquire side. Use one, and do not build a flag of your own."
 ],
 "quiz": [
  {"q": "`setBalance` writes inside `synchronized (ledgerLock)`. `getBalance` reads inside `synchronized (reportLock)`. Is the getter sure to see the newest balance?",
   "options": ["Yes, because each of the two methods takes a lock", "No: the link needs the same lock on the two sides", "Yes, because a thread that enters a `synchronized` block reads all fields from memory again", "No, because a `synchronized` block cannot read a field of a different lock"],
   "answer": 1,
   "why": "The release of a lock happens-before a later take of the same lock. Two different locks give no link. On the test Mac, a reader with its own lock never saw the write in three runs of three."},
  {"q": "T1 runs `x = 1; v = 1;`. `v` is `volatile`, and `x` is plain. T2 reads `v` and gets 0, and then it reads `x`. What can T2 read for `x`?",
   "options": ["Always 0, because T1 did not write `v` at that time", "Always 1, because `volatile` sends each earlier write to memory", "0 or 1: the read of `v` did not see the write, so no link covers `x`", "Nothing: a read of a plain field next to a `volatile` field does not compile"],
   "answer": 2,
   "why": "The link exists only when the read of `v` sees the write of `v`. T2 read 0, so it has no link to the writes of T1, and its read of `x` is a data race."},
  {"q": "`main` puts 10,000 entries into a plain `HashMap`. Then it calls `executor.submit(() -> lookup(map))`, and it never writes to the map again. Is the read of the task safe?",
   "options": ["Yes: the submit happens-before the start of the task", "No: a `HashMap` is not thread-safe", "Only if the field of the map is `volatile`", "Only with a `ConcurrentHashMap` in the place of the `HashMap`"],
   "answer": 0,
   "why": "A `HashMap` is not safe when threads write to it at the same time. Here, each write is before the submit, and no write is after it. The link of the submit makes the writes visible to the task."},
  {"q": "A worker thread writes `result`. Which of these gives `main` no happens-before link to that write?",
   "options": ["`worker.join()` returns", "`future.get()` returns, and the worker ran the task of the future", "`latch.await()` returns, after the worker wrote and called `latch.countDown()`", "`Thread.sleep(1_000)` returns"],
   "answer": 3,
   "why": "`join`, `Future.get` and the latch have a documented link. A sleep only lets time go by. On the test Mac, `main` read `total = 0` after a sleep of 50 ms, because the worker needed 259 to 280 ms."},
  {"q": "You add `Thread.onSpinWait()` to a loop on a plain stop flag, and the loop now stops. What changed for the memory model?",
   "options": ["The loop now has a happens-before link to the thread that writes the flag", "Nothing: the loop still has no link to the writer", "`onSpinWait` makes the next read a `volatile` read", "`onSpinWait` empties the store buffer of the writer"],
   "answer": 1,
   "why": "`onSpinWait` is a hint to the processor. It links no threads. On the test Mac, the worker stopped with this call in the loop, and the flag was still a data race. Only a `volatile` field, a lock or a different link fixes it.",
   "from": "jmm-01"}
 ],
 "flashcards": [
  {"front": "When is a write of one thread sure to be visible to a read of a second thread?", "back": "Only when the write happens-before the read."},
  {"front": "Give the lock rule of happens-before.", "back": "The release of a lock happens-before each later take of the same lock."},
  {"front": "T1 writes inside `synchronized (a)`. T2 reads inside `synchronized (b)`. Is there a link?", "back": "No. The link needs the same lock on the two sides."},
  {"front": "Give the `volatile` rule of happens-before.", "back": "A write of a `volatile` field happens-before each later read of the same field."},
  {"front": "What does `start()` promise to the new thread?", "back": "The new thread sees each write that the parent made before `start()`. A write after `start()` has no link."},
  {"front": "Is `Thread.sleep(100)` a happens-before link?", "back": "No. Use `join()`, `Future.get()` or a latch."},
  {"front": "Why does the order \"data first, flag last\" let the data stay in plain fields?", "back": "The links chain. The plain writes are before the `volatile` write in program order, and the plain reads are after the `volatile` read."}
 ],
 "terms": [
  {"term": "Happens-before", "plain": "The order that the memory model gives between two actions. If a write happens-before a read, the read sees the write."},
  {"term": "Program order", "plain": "The order of the actions of one thread, as the code gives it."},
  {"term": "Link", "plain": "A release in one thread and the acquire that fits it in a second thread. The specification calls it a synchronizes-with edge."},
  {"term": "Release", "plain": "The write side of a link: the end of a `synchronized` block, a `volatile` write, `countDown()`, `put` into a concurrent queue."},
  {"term": "Acquire", "plain": "The read side of a link: the start of a `synchronized` block, a `volatile` read, the return of `await()`, `take` from a concurrent queue."},
  {"term": "Data race", "plain": "Two threads use one variable, one or more of them writes it, and no happens-before chain orders the two accesses."}
 ],
 "explain_back": {
  "prompt": "`FxRateBoard` keeps `rates` in a plain field, and only `ready` is `volatile`. Explain why a reader is sure to see the map. Use the words release, acquire and program order.",
  "answer": "The loader writes `rates` and then `ready`, so the write of `rates` is before the write of `ready` in program order. The write of the `volatile` field `ready` is a release. The read of `ready` that sees `true` is the acquire. After the loop, the reader reads `rates`, which is later in its program order. The three steps chain, so the write of `rates` happens-before the read of `rates`."
 },
 "deeper": {
  "minutes": 10,
  "body": "Two details help after the rules are clear.\n\nThe first detail: the [Java Language Specification](" + JLS + "#jls-17.4.4) builds happens-before from a smaller relation with the name synchronizes-with. Each such edge joins a release in one thread to an acquire in a second thread. Happens-before is program order and these edges, with the chain rule. The specification also says that two actions with a happens-before order do not have to run in that order. The JVM can swap them if no thread can see the difference.\n\nThe second detail: a lock is not a barrier in memory. It is easy to think that `synchronized` sends all writes to memory at its end. The memory model promises less.\n\nThe jcstress sample [AdvancedJMM_01_SynchronizedBarriers](https://github.com/openjdk/jcstress/blob/master/jcstress-samples/src/main/java/org/openjdk/jcstress/samples/jmm/advanced/AdvancedJMM_01_SynchronizedBarriers.java) writes `x` and `y` in two `synchronized (this)` blocks, one after the other. A second thread takes no lock, and it reads the two fields with `volatile` reads. On x86, the sample recorded the new `y` with the old `x` in 207,479 of about 4.1 billion samples. The comment of the sample gives the cause: the JIT compiler merged the two blocks. That is legal, because only a thread that takes the same lock has a promise."
 },
 "sources": [
  {"title": "java.util.concurrent package summary (Java SE 25 API): Memory Consistency Properties", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/concurrent/package-summary.html"},
  {"title": "Java Language Specification, chapter 17: Threads and Locks", "url": JLS},
  {"title": "jcstress samples of OpenJDK: AdvancedJMM_01_SynchronizedBarriers", "url": "https://github.com/openjdk/jcstress/tree/master/jcstress-samples/src/main/java/org/openjdk/jcstress/samples/jmm/advanced"},
  {"title": "Aleksey Shipilev, Close Encounters of The Java Memory Model Kind", "url": "https://shipilev.net/blog/2016/close-encounters-of-jmm-kind/"}
 ]
}
out = ROOT / "content/lessons/jmm-02.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
