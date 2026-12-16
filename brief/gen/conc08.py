"""Lesson conc-08, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/conc08.py

Each number in this lesson comes from a run on the test Mac (Apple M2 Max, 12 cores, macOS 27.0.1,
OpenJDK 25.0.5). The runs are listed in brief/retrofit/conc-08.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, flow, compare, figure

lab = "labs/concurrency/src"
P = "java/workbench/concurrency/l08"
K = "kotlin/workbench/concurrency/l08"
read = lambda p: (ROOT / p).read_text()
demo = lambda name: f"./gradlew :concurrency:demo -Pmain=workbench.concurrency.l08.{name}"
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

def lanes(names, cells, label, wide):
    """Two threads in time. cells: (lane, text, sub, hue) in the order of time. The kit has no drawing with
    lanes, so this helper is in the generator."""
    n = len(cells)
    if wide:
        left = 34
        col = (700 - left - 2) / n
        s = Svg(700, 160, label)
        s.text(left + 4, 15, "time", "cap mute", "start")
        s.line(left + 44, 11, 690, 11, "axis", head=True)
        for li, name in enumerate(names):
            s.text(8, 58 + li * 62, name, "lbl", "start")
        for i, (lane, t, sub, hue) in enumerate(cells):
            s.card(left + i * col + 3, 30 + lane * 62, col - 6, 46, t, hue, sub=sub)
        return s.svg()
    s = Svg(340, 10 + n * 56, label)
    for i, (lane, t, sub, hue) in enumerate(cells):
        s.card(2 if lane == 0 else 98, 6 + i * 56, 240, 46, f"{names[lane]}: {t}", hue, sub=sub)
    return s.svg()

# ------------------------------------------------------------------ part 1: one step
J_BASIC = """private final AtomicLong balanceCents = new AtomicLong();   // no lock

void deposit(long cents) {
    balanceCents.addAndGet(cents);        // read, add, write: one step
}

long balance() {
    return balanceCents.get();            // like a volatile read
}"""
K_BASIC = """private val balanceCents = AtomicLong()      // no lock

fun deposit(cents: Long) {
    balanceCents.addAndGet(cents)            // read, add, write: one step
}

fun balance(): Long = balanceCents.get()     // like a volatile read"""

S0 = f"""Use an atomic variable when many threads change one number. Its update is one step, so no deposit is lost, and no thread waits for a lock.

Eight tellers add deposits to the balance of one account. Each teller is a thread. With a `long` field, `balance += 1` is three steps: read, add, write. Two threads can read the same value, and then one deposit is lost. An `AtomicLong` does the same update as one step:

{pair(J_BASIC, K_BASIC)}

An atomic variable holds one value. Each of its update methods reads the value, changes it and writes it as one step. No second thread can run between the read and the write. `get()` and `set()` behave like a read and a write of a `volatile` field.

The name of a method gives its return value. `incrementAndGet()` returns the new value, and `getAndIncrement()` returns the old value. The usual classes are `AtomicInteger`, `AtomicLong`, `AtomicBoolean` and `AtomicReference`.

`OneStep` compares three balances. Eight threads each add 1,000,000 deposits. On the test Mac (Apple M2 Max, 12 cores, JDK 25), one run printed:

```text
volatile long, +=  kept 1,060,855 of 8,000,000 in  379 ms   looks with a BLOCKED teller: 0 of 196
synchronized       kept 8,000,000 of 8,000,000 in  189 ms   looks with a BLOCKED teller: 127 of 128
AtomicLong         kept 8,000,000 of 8,000,000 in  344 ms   looks with a BLOCKED teller: 0 of 180
```

In three runs, the `volatile` field kept 969,468 to 1,417,883 deposits. The lock and the `AtomicLong` kept all 8,000,000 each time.

The last column shows the difference between the two fixes. While the tellers worked, `main` read their states each millisecond. With `synchronized`, a teller was `BLOCKED` in almost each look. With the `AtomicLong`, no teller was `BLOCKED` in any look. The documentation of the package calls this lock-free programming on single variables.

Lock-free does not mean faster. The `AtomicLong` took 293 to 369 ms, and the lock took 126 to 725 ms. The times change with the load of the computer.

Next action: run the box below, and compare the first column of numbers."""

rows0 = [("volatile long, +=", 1_060_855, "1,060,855", "sky"), ("synchronized", 8_000_000, "8,000,000", "mint"),
         ("AtomicLong", 8_000_000, "8,000,000", "mint")]
aria0 = ("Bars: deposits kept of 8,000,000 on eight threads. A volatile long with plus-equals kept 1,060,855. "
         "A synchronized method kept 8,000,000. An AtomicLong kept 8,000,000.")
FIG0 = figure("The volatile field kept 1,060,855 of 8,000,000 deposits, and the AtomicLong kept all of them",
              "Deposits that each balance kept after eight threads added 1,000,000 deposits each.",
              bars(rows0, 8_000_000, aria0, accent=0), bars(rows0, 8_000_000, aria0, accent=0, wide=False),
              "One run of `OneStep` on the test Mac. In three runs, the `volatile` field kept 969,468 to 1,417,883. Your numbers will be different.")

# ------------------------------------------------------------------ part 2: compare-and-set (the video)
J_NAIVE = """// Version 1: read, decide, then write with no check
private volatile long max = Long.MIN_VALUE;

void offer(long amount) {
    if (amount > max) max = amount;      // a second thread can change max after the read
}"""
K_NAIVE = """// Version 1: read, decide, then write with no check
@Volatile private var max = Long.MIN_VALUE

fun offer(amount: Long) {
    if (amount > max) max = amount       // a second thread can change max after the read
}"""
J_LOOP = """// Version 2: max is an AtomicLong, and the write has a check
void offer(long amount) {
    long prev;
    do {
        prev = max.get();                       // 1. read
        if (amount <= prev) return;             // 2. decide: nothing to do
    } while (!max.compareAndSet(prev, amount)); // 3. write only if max is still prev
}"""
K_LOOP = """// Version 2: max is an AtomicLong, and the write has a check
fun offer(amount: Long) {
    var prev: Long
    do {
        prev = max.get()                        // 1. read
        if (amount <= prev) return              // 2. decide: nothing to do
    } while (!max.compareAndSet(prev, amount))  // 3. write only if max is still prev
}"""

S1 = f"""Use `compareAndSet` when the new value depends on the old value. It writes only if no thread changed the value after your read.

The fraud team of the bank has a screen with the largest payment of the day. Many threads report payments. A thread writes a new maximum if its payment is larger. The first version has a `volatile` field:

{pair(J_NAIVE, K_NAIVE)}

The maximum is 500. Thread 1 reports 900, and thread 2 reports 700, at the same time. The two threads read 500, and each thread decides to write. Thread 1 writes 900. Then thread 2 writes 700 over it. The write of thread 2 has no check, so the thread does not see that the value changed.

`MaxRace` plays this round 200,000 times. On the test Mac, 52,246 to 113,759 rounds ended with 700 in three runs.

Compare-and-set (CAS) is a write with a check. `max.compareAndSet(expected, next)` does this as one step:

- If the value is equal to `expected`, it stores `next` and returns `true`.
- If not, it changes nothing and returns `false`.

A thread reads the value, decides, and then asks for the write with the value that it read:

{pair(J_LOOP, K_LOOP)}

Follow thread 2 in the figure. It read 500, so it calls `compareAndSet(500, 700)`. The value is 900 now, so the call returns `false` and writes nothing. Thread 2 reads again and sees 900. Its 700 is not larger, so it stops. With this loop, 0 of 200,000 rounds ended with 700, in three runs.

The loop has three steps: read, decide, and write only if the value is the same. After a `false`, the decision came from an old value, so the thread decides again.

Next action: run the box below, and compare the two lines."""

cells1 = [(0, "get() = 500", "reads 500", "sky"), (1, "get() = 500", "reads 500", "sky"),
          (0, "CAS(500, 900)", "true: now 900", "mint"), (1, "CAS(500, 700)", "false: 900 now", "acc"),
          (1, "get() = 900", "700 is smaller", "mint")]
aria1 = ("Two threads in time. Thread 1 and thread 2 read 500. Thread 1 calls compare-and-set from 500 to 900, and it returns true. "
         "Thread 2 calls compare-and-set from 500 to 700, and it returns false because the value is 900. Thread 2 reads 900, "
         "sees that 700 is smaller, and stops.")
FIG1 = figure("The second compare-and-set expects 500, finds 900, and writes nothing",
              "The steps of two threads that report 900 and 700 at the same time, from left to right in time. CAS is `compareAndSet`.",
              lanes(["T1", "T2"], cells1, aria1, True), lanes(["T1", "T2"], cells1, aria1, False),
              "With the loop, 0 of 200,000 rounds of `MaxRace` ended with 700 on the test Mac. With the `volatile` field, 52,246 to 113,759 rounds did.")

# ------------------------------------------------------------------ part 3: a failure costs a retry
S2 = """A thread that loses a compare-and-set does not wait. It reads again and tries again.

How many times does a CAS fail? `CasRetries` has an increment with a CAS loop that counts its failures. Each thread calls it 1,000,000 times, with 1, 2, 4 and then 8 threads. On the test Mac, one run printed:

```text
threads: 1  counter:  1,000,000  failed CAS:          0  (0.00 per increment)
threads: 2  counter:  2,000,000  failed CAS:  1,011,868  (0.51 per increment)
threads: 4  counter:  4,000,000  failed CAS:  2,271,726  (0.57 per increment)
threads: 8  counter:  8,000,000  failed CAS: 17,266,932  (2.16 per increment)
```

Read three things from this output:

1. The counter is exact in each line. A failure writes nothing, and the thread tries again.
2. One thread has no failures, because no second thread changes the value.
3. With eight threads, each increment failed about two times before its write. Three runs gave 15.7 to 17.3 million failures.

Each failure has a winner. A CAS fails only because the CAS of a second thread did its write. So at each time, one of the threads gets its work done. This property has the name lock-free.

A lock is different. While one thread holds a lock, each other thread waits, also when the owner does no work.

The failures are not free. Eight threads did 8 million increments and 17 million failed tries, so most of the work was repeated. With many threads on one variable, a CAS loop can be slower than a lock. In `OneStep`, the lock was faster than the `AtomicLong` in two of three runs.

So a CAS loop fits a small update with few collisions. For many threads that only count, a later part of this lesson has a better tool.

Next action: write your guess for eight threads, and then run the box below."""

rows2 = [("1 thread", 0, "0", "mint"), ("2 threads", 1_011_868, "1,011,868", "sky"),
         ("4 threads", 2_271_726, "2,271,726", "sky"), ("8 threads", 17_266_932, "17,266,932", "sky")]
aria2 = ("Bars: failed compare-and-set calls for 1,000,000 increments on each thread. One thread: 0. Two threads: 1,011,868. "
         "Four threads: 2,271,726. Eight threads: 17,266,932.")
FIG2 = figure("Eight threads failed 17,266,932 times for 8,000,000 increments, and one thread failed 0 times",
              "Failed `compareAndSet` calls while each thread did 1,000,000 increments on one counter.",
              bars(rows2, 17_266_932, aria2, accent=3), bars(rows2, 17_266_932, aria2, accent=3, wide=False),
              "One run of `CasRetries` on the test Mac. The counter was exact in each line. Three runs gave 15.7 to 17.3 million failures with eight threads.")

# ------------------------------------------------------------------ part 4: updateAndGet
J_LIB = """max.accumulateAndGet(amount, Math::max);          // the loop of the largest payment
balanceCents.updateAndGet(b -> b + 100);          // a pure function of the old value"""
K_LIB = """max.accumulateAndGet(amount, Math::max)           // the loop of the largest payment
balanceCents.updateAndGet { b -> b + 100 }        // a pure function of the old value"""

S3 = f"""Let the library write the loop. `updateAndGet(f)` takes a function from the old value to the new value. Keep that function free of side effects, because the library can call it again.

{pair(J_LIB, K_LIB)}

In the method, the library reads the value, calls your function, and tries the CAS. After a failed CAS, it calls your function again with the new value. So one update can call the function two times or more. The result of a failed try is not used.

`UpdateTwice` counts the calls. Four threads each make 250,000 deposits of 1 cent with `updateAndGet`. The function also adds 1 to a count of its calls. On the test Mac, one run printed:

```text
updates: 1,000,000   times the function ran: 1,772,314
```

The balance is exact. The function ran 772,314 times more than the number of deposits. In six runs, the function ran 1,772,314 to 2,159,690 times.

Think of a function that sends a text message to the customer. In this run, the bank sends 772,314 messages too many, each with a balance that the account did not get.

So the function must be pure: it uses only its argument, and it only returns a result. Do not log, count or send in the function. Do the side effect after the call, with the value that the call returned. The documentation of `updateAndGet` gives the cause: the function can be "re-applied" after a failed update.

Two more methods of this family:

- `accumulateAndGet(x, f)` joins the old value with `x`. The first line of the code above is the full loop of the largest payment.
- `getAndUpdate(f)` returns the value from before the update. The worked example uses it.

Next action: run the box below, and compare the two numbers."""

def again(wide):
    label = ("One update in five stages. The library reads the value, and it calls your function f. The compare-and-set fails. "
             "The library calls f again with the new value, and this compare-and-set writes.")
    return flow(label, [("read", "the value", "lilac"), ("call f", ("old value", "with the old value"), "sky"), ("CAS fails", ("no write", "a second thread was first"), "stone"),
                        ("call again", ("new value", "with the new value"), "acc"), ("CAS writes", ("the result", "the result of the second call"), "mint")], wide)

FIG3 = figure("After a failed compare-and-set, the library calls your function again",
              "One call of `updateAndGet(f)` that needs two tries. CAS is the compare-and-set.",
              again(True), again(False),
              "One run of `UpdateTwice` on the test Mac: the function ran 1,772,314 times for 1,000,000 updates. In six runs, it ran 1,772,314 to 2,159,690 times. Your numbers will be different.")

# ------------------------------------------------------------------ part 5: two calls are two steps
J_W1 = """private final AtomicLong balance = new AtomicLong(100);

boolean withdraw(long amount) {
    if (balance.get() >= amount) {        // check: one atomic call
        balance.addAndGet(-amount);       // act: a second atomic call
        return true;
    }
    return false;
}"""
K_W1 = """private val balance = AtomicLong(100)

fun withdraw(amount: Long): Boolean {
    if (balance.get() >= amount) {        // check: one atomic call
        balance.addAndGet(-amount)        // act: a second atomic call
        return true
    }
    return false
}"""
J_W2 = """boolean withdraw(long amount) {
    while (true) {
        long seen = balance.get();                                     // 1. read
        if (seen < amount) return false;                               // 2. decide with that value
        if (balance.compareAndSet(seen, seen - amount)) return true;   // 3. write only if it is still `seen`
    }
}"""
K_W2 = """fun withdraw(amount: Long): Boolean {
    while (true) {
        val seen = balance.get()                                       // 1. read
        if (seen < amount) return false                                // 2. decide with that value
        if (balance.compareAndSet(seen, seen - amount)) return true    // 3. write only if it is still `seen`
    }
}"""

S4 = f"""Put the check and the write in one compare-and-set. Two atomic calls in sequence are two steps, and a second thread can run between them.

An account holds 100. A withdrawal must not make the balance negative. This version uses an `AtomicLong` and two calls:

{pair(J_W1, K_W1)}

Each call is atomic. The pair is not.

Two threads each withdraw 80 at the same time. The two threads call `get()` and see 100. Each thread decides that 100 is sufficient, and each thread subtracts 80. The balance ends at -60. This is check-then-act, made from atomic parts.

`OverdrawDemo` plays this round 200,000 times. On the test Mac, one run printed:

```text
get(), then addAndGet()      rounds: 200,000   rounds that ended at -60: 96,071
check in compareAndSet       rounds: 200,000   rounds that ended at -60: 0
```

In three runs with the two calls, 88,806 to 142,377 rounds ended at -60.

The second line of the output comes from a CAS loop. The check uses the same value that the CAS compares:

{pair(J_W2, K_W2)}

The first thread changes 100 to 20. The CAS of the second thread expects 100 and finds 20, so it returns `false`. The second thread reads 20, sees that 20 is less than 80, and returns `false`. No round ended at -60 in three runs.

An atomic variable guards one variable for one call. For a decision and a write, use one CAS loop or one `updateAndGet`. For two variables, use a lock, or the reference in the last part of this lesson.

Next action: run the box below, and find the line with 0."""

cells4 = [(0, "get() = 100", "100 >= 80", "sky"), (1, "get() = 100", "100 >= 80", "sky"),
          (0, "addAndGet(-80)", "balance: 20", "sky"), (1, "addAndGet(-80)", "balance: -60", "acc")]
aria4 = ("Two threads in time. Thread 1 and thread 2 call get and read 100. Thread 1 subtracts 80 and the balance is 20. "
         "Thread 2 subtracts 80 and the balance is minus 60.")
FIG4 = figure("The two threads read 100 before the first withdrawal, and the balance ends at -60",
              "The steps of two threads that each withdraw 80 from a balance of 100, from left to right in time.",
              lanes(["T1", "T2"], cells4, aria4, True), lanes(["T1", "T2"], cells4, aria4, False),
              "In one run of `OverdrawDemo` on the test Mac, 96,071 of 200,000 rounds ended at -60. With the check in the CAS loop, 0 rounds did.")

# ------------------------------------------------------------------ part 6: LongAdder
J_ADDER = """private final LongAdder depositsToday = new LongAdder();

void onDeposit() { depositsToday.increment(); }          // many threads add
long depositsSoFar() { return depositsToday.sum(); }     // adds the cells: not a snapshot"""
K_ADDER = """private val depositsToday = LongAdder()

fun onDeposit() = depositsToday.increment()               // many threads add
fun depositsSoFar(): Long = depositsToday.sum()           // adds the cells: not a snapshot"""

S5 = f"""Count with a `LongAdder` when many threads add and the count is only for statistics. Use an `AtomicLong` when the value controls a decision.

The screen of the manager shows the number of deposits of the day. Eight threads add to the count, and the screen reads it one time each minute. On one `AtomicLong`, all threads compete for one variable. This is contention. `CasRetries` showed the cost: about two failed tries for each increment with eight threads.

A `LongAdder` keeps the count in one or more variables. Its documentation says that the set of variables can grow when threads contend. `sum()` adds the variables:

{pair(J_ADDER, K_ADDER)}

`AdderVsAtomic` measures the two classes. Eight threads count 2,000,000 deposits each. On the test Mac, one run printed:

```text
threads: 8
round 1: AtomicLong 16,000,000 in  383 ms   LongAdder 16,000,000 in   33 ms
round 2: AtomicLong 16,000,000 in  456 ms   LongAdder 16,000,000 in   26 ms
round 3: AtomicLong 16,000,000 in  511 ms   LongAdder 16,000,000 in   11 ms
```

The two counts are exact. In three runs, the `AtomicLong` took 344 to 511 ms, and the `LongAdder` took 11 to 39 ms. The times change with the load of the computer.

With one thread (`-Pargs=1`), the order was the opposite. The `AtomicLong` took 4 to 6 ms, and the `LongAdder` took 10 to 13 ms.

The price is the read. The documentation of `sum()` says that the result is not an atomic snapshot. An update that occurs during the sum can be missing from the result. A `LongAdder` also has no `compareAndSet`.

So the rule has two parts:

- For statistics with many writers, use a `LongAdder`. Examples are deposits, requests and errors.
- For a value that controls a decision, use an `AtomicLong`. Examples are a balance, a limit and a sequence number.

Next action: run the box below with eight threads, and then with one thread."""

def counters(cells):
    """Three threads that add, at the same places in the two panels. cells: each thread has a variable of its own."""
    def draw(s, x, y):
        for i in range(3):
            m = x + 46 + i * 114
            s.card(m - 46, y, 92, 34, "thread", "sky")
            if cells:
                s.card(m - 46, y + 82, 92, 34, "variable", "lilac")
                s.line(m, y + 37, m, y + 77, "ln", True)
                s.line(m, y + 119, x + 160 + (i - 1) * 24, y + 151, "ln-r", True)
            else:
                s.line(m, y + 37, x + 160 + (i - 1) * 34, y + 77, "ln", True)
        if cells:
            s.card(x + 92, y + 156, 136, 34, "sum() adds them", "stone", "cap")
        else:
            s.card(x + 92, y + 82, 136, 34, "one variable", "acc")
        s.text(x + 160, y + (214 if cells else 138), "33 ms" if cells else "383 ms", "lbl num")
    return draw

aria5 = ("Two panels with three threads. With an AtomicLong, all threads add to one variable: 383 milliseconds. With a LongAdder, the threads add to "
         "separate variables, and sum adds these variables: 33 milliseconds.")
FIG5 = figure("All threads compete for the one variable of an AtomicLong, and a LongAdder spreads them",
              "Three of the eight threads. Each arrow from a thread is an add, and a dashed arrow is a value that `sum()` reads.",
              compare(aria5, 220, ("AtomicLong", counters(False)), ("LongAdder", counters(True))),
              compare(aria5, 220, ("AtomicLong", counters(False)), ("LongAdder", counters(True)), wide=False),
              "Round 1 of one run of `AdderVsAtomic` on the test Mac: 8 threads, 16,000,000 deposits. With one thread, the `AtomicLong` was faster: 4 to 6 ms and 10 to 13 ms.")

# ------------------------------------------------------------------ part 7: AtomicReference and ABA
J_PAIR = """record Balances(long a, long b) {}           // immutable: a transfer makes a new one

private final AtomicReference<Balances> balances =
        new AtomicReference<>(new Balances(1_000, 1_000));

void transfer(long amount) {
    balances.updateAndGet(x -> new Balances(x.a() - amount, x.b() + amount));   // the two change in one swap
}

long total() {
    Balances x = balances.get();             // one read: the two balances of one transfer
    return x.a() + x.b();
}"""
K_PAIR = """data class Balances(val a: Long, val b: Long)   // immutable: a transfer makes a new one

private val balances = AtomicReference(Balances(1_000, 1_000))

fun transfer(amount: Long) {
    balances.updateAndGet { x -> Balances(x.a - amount, x.b + amount) }   // the two change in one swap
}

fun total(): Long {
    val x = balances.get()                   // one read: the two balances of one transfer
    return x.a + x.b
}"""

S6 = f"""To change two values as one step, put them in one immutable object, and swap the reference with an `AtomicReference`. Then learn its trap, which has the name ABA.

Two `AtomicLong` balances cannot make a transfer one step. In a test, four threads moved 50 from account A to account B, 200,000 times in total. A checker thread read the two balances in a loop. It saw a wrong total in 8.5 to 10.5 million of 9.5 to 12.1 million reads.

`AtomicReference<V>` does a compare-and-set on a reference. Put the two balances in one object that cannot change. A transfer makes a new object and swaps the reference:

{pair(J_PAIR, K_PAIR)}

With this version, the checker saw a wrong total in 0 of 12.2 to 15.1 million reads, in three runs.

The CAS compares references with `==`, not with `equals`. In a test, the reference held a `String` with the text "open". A CAS that expected a second `String` object with the same text returned `false`.

Now the trap. A CAS checks that the value is the same as before. It does not check that the value stayed the same between the read and the write. `AbaDemo` plays the steps on a stack with the nodes A, B and C. The code uses each node again after a pop:

1. Thread 1 starts a pop. It reads the top A and the next node B, and then it stops.
2. Thread 2 pops A, pops B, and pushes A again. The stack is A, C.
3. Thread 1 continues. The top is A again, so `compareAndSet(A, B)` returns `true`.

The stack is now B, C, and B is a node that thread 2 took. ABA needs a value that can come back: a node from a pool, an index or a number.

`AtomicStampedReference` adds a stamp, a number that the code increases with each change. In the demo, the same CAS with stamp 0 returns `false`, because the stamp is 3.

Next action: run the box below, and compare the two results of `compareAndSet`."""

cells6 = [(0, "Reads top A", "next node: B", "sky"), (1, "Pops A and B", "stack: C", "stone"),
          (1, "Pushes A again", "stack: A, C", "stone"), (0, "CAS(A, B)", "true: stack B, C", "acc")]
aria6 = ("Two threads in time. Thread 1 reads the top node A and the next node B. Thread 2 pops A and B, and the stack is C. "
         "Thread 2 pushes A again, and the stack is A, C. Thread 1 calls compare-and-set from A to B. It returns true, and the stack is B, C.")
FIG6 = figure("The top is A again, so the compare-and-set returns true and puts B on the stack",
              "The steps of two threads on a stack of A, B and C that uses its nodes again, from left to right in time.",
              lanes(["T1", "T2"], cells6, aria6, True), lanes(["T1", "T2"], cells6, aria6, False),
              "From `AbaDemo` on the test Mac. With an `AtomicStampedReference`, the same compare-and-set returned `false`: the stamp was 3, not 0.")

# ------------------------------------------------------------------ worked example, drill, compare
J_BADMSG = """void withdrawAndTell(long cents) {
    balanceCents.updateAndGet(b -> {
        if (b < cents) return b;
        send("New balance: " + (b - cents));     // a side effect in the function
        return b - cents;
    });
}"""
K_BADMSG = """fun withdrawAndTell(cents: Long) {
    balanceCents.updateAndGet { b ->
        if (b < cents) b
        else {
            send("New balance: ${b - cents}")        // a side effect in the function
            b - cents
        }
    }
}"""
J_W3 = """boolean tryWithdraw(long cents) {
    long before = balanceCents.getAndUpdate(b -> b >= cents ? b - cents : b);   // pure
    if (before < cents) return false;                // the function changed nothing
    send("New balance: " + (before - cents));        // one message, after the call
    return true;
}"""
K_W3 = """fun tryWithdraw(cents: Long): Boolean {
    val before = balanceCents.getAndUpdate { b -> if (b >= cents) b - cents else b }   // pure
    if (before < cents) return false                 // the function changed nothing
    send("New balance: ${before - cents}")           // one message, after the call
    return true
}"""

J_DRILL = """static boolean tryTake(AtomicInteger tokens) {
    while (true) {
        int left = tokens.get();
        if (left == 0) return false;                       // no token: no write
        if (tokens.compareAndSet(left, left - 1)) return true;
    }                                                      // a second thread took one: try again
}"""
K_DRILL = """fun tryTake(tokens: AtomicInteger): Boolean {
    while (true) {
        val left = tokens.get()
        if (left == 0) return false                        // no token: no write
        if (tokens.compareAndSet(left, left - 1)) return true
    }                                                      // a second thread took one: try again
}"""

J_VH = """class Account {
    private volatile long balanceCents;
    private static final VarHandle BALANCE;
    static {
        try {
            BALANCE = MethodHandles.lookup().findVarHandle(Account.class, "balanceCents", long.class);
        } catch (ReflectiveOperationException e) {
            throw new ExceptionInInitializerError(e);
        }
    }

    boolean swap(long expected, long next) {
        return BALANCE.compareAndSet(this, expected, next);   // CAS on the field of this object
    }
}"""
K_VH = """class Account {
    @Volatile private var balanceCents = 0L

    fun swap(expected: Long, next: Long): Boolean =
        BALANCE.compareAndSet(this, expected, next)        // CAS on the field of this object

    companion object {
        private val BALANCE: VarHandle = MethodHandles.privateLookupIn(Account::class.java, MethodHandles.lookup())
            .findVarHandle(Account::class.java, "balanceCents", Long::class.java)
    }
}"""

API = "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/concurrent/atomic"

# ------------------------------------------------------------------ the record
L = {
 "id": "conc-08",
 "format": 2,
 "title": "Atomics and compare-and-set",
 "minutes": 70,
 "goal": "By the end, you can write a compare-and-set loop and put a check in it. You can choose between `AtomicLong`, `LongAdder` and `AtomicReference`, and you can explain why two atomic calls in sequence are not one step.",
 "before": [
  {"id": "conc-03", "idea": "`count++` is three steps: read, add, write. Two threads can read the same value, and then one update is lost."},
  {"id": "conc-04", "idea": "A lock lets one thread at a time run a block, and each other thread waits in the state `BLOCKED`."}
 ],
 "warmup": {
  "q": "`balance` is an `AtomicLong` with the value 100. Two threads run `if (balance.get() >= 80) balance.addAndGet(-80);` at the same time. Which values can the balance have at the end?",
  "options": ["Only 20, because each call of an `AtomicLong` is atomic", "20 or 100, because one of the two updates can be lost", "20 or -60", "Only -60, because the two checks always run first"],
  "answer": 2,
  "why": "Each call is atomic, so no update is lost. The check and the withdrawal are two calls, and the two threads can see 100 before the first withdrawal. On the test Mac, 88,806 to 142,377 of 200,000 rounds of `OverdrawDemo` ended at -60 in three runs. The other rounds ended at 20."
 },
 "sections": [
  {"h": "An atomic variable makes one update one step", "body": S0, "figure": FIG0,
   "refs": [{"title": "Package java.util.concurrent.atomic (Java SE 25 API)", "url": f"{API}/package-summary.html", "kind": "docs"}],
   "try": {"title": "Lose deposits, then keep all of them", "minutes": 3,
    "steps": ["Read `OneStep`, and find the three ways to add a deposit.",
              "Write which lines you expect to keep all 8,000,000 deposits.",
              "Run the command of the box from the `labs` folder, two times."],
    "code": jv("OneStep"),
    "expect": "The `volatile` field keeps only a part of the deposits: 969,468 to 1,417,883 of 8,000,000 on the test Mac. The lock and the `AtomicLong` keep all of them. Only the line with `synchronized` has looks with a `BLOCKED` teller. Your numbers and times will be different."}},
  {"h": "Compare-and-set writes only if the value did not change", "body": S1, "figure": FIG1,
   "refs": [{"title": "AtomicLong.compareAndSet (Java SE 25 API)", "url": f"{API}/AtomicLong.html", "kind": "docs"}],
   "try": {"title": "Lose the largest payment, then keep it", "minutes": 3,
    "steps": ["Read `offer` and `offerCas` in `MaxRace`.",
              "Write how many of 200,000 rounds you expect to end with 700, for each version.",
              "Run the command of the box two times."],
    "code": jv("MaxRace"),
    "expect": "With the `volatile` field, tens of thousands of rounds end with 700: 52,246 to 113,759 in three runs on the test Mac. With the compare-and-set loop, the number is 0 in each run. Your first number will be different."}},
  {"h": "A failed compare-and-set costs one more try, not a wait", "body": S2, "figure": FIG2,
   "try": {"title": "Count the failed tries", "minutes": 3,
    "steps": ["Read `increment` in `CasRetries`. It returns the number of failed `compareAndSet` calls.",
              "Write your guess for the failures with 1 thread and with 8 threads.",
              "Run the command of the box two times, and check the counter in each line."],
    "code": jv("CasRetries"),
    "expect": "One thread has 0 failures. With more threads, the failures go into the millions: 15.7 to 17.3 million for eight threads in three runs on the test Mac. The counter is exact in each line. Your numbers will be different."}},
  {"h": "A function in updateAndGet can run again", "body": S3, "figure": FIG3,
   "refs": [{"title": "AtomicLong.updateAndGet (Java SE 25 API)", "url": f"{API}/AtomicLong.html", "kind": "docs"}],
   "try": {"title": "Count the calls of the function", "minutes": 3,
    "steps": ["Read `UpdateTwice`. The function in `updateAndGet` adds 1 to a count of its calls.",
              "Write your guess: does the function run 1,000,000 times?",
              "Run the command of the box three times."],
    "code": jv("UpdateTwice"),
    "expect": "The balance is 1,000,000 in each run. The function runs more times than that: 1,772,314 to 2,159,690 times in six runs on the test Mac. Each call above 1,000,000 is a try whose result was not used. Your numbers will be different."}},
  {"h": "Two atomic calls are two steps", "body": S4, "figure": FIG4,
   "try": {"title": "Overdraw an AtomicLong", "minutes": 3,
    "steps": ["Read `withdrawTwoCalls` and `withdrawCas` in `OverdrawDemo`.",
              "Write how many of 200,000 rounds you expect to end at -60, for each version.",
              "Run the command of the box two times."],
    "code": jv("OverdrawDemo"),
    "expect": "With `get()` and then `addAndGet()`, a large part of the rounds ends at -60. On the test Mac, 88,806 to 142,377 of 200,000 rounds did, in three runs. With the check in the compare-and-set loop, the number is 0. Your first number will be different."}},
  {"h": "Count with a LongAdder, decide with an AtomicLong", "body": S5, "figure": FIG5,
   "refs": [{"title": "LongAdder (Java SE 25 API)", "url": f"{API}/LongAdder.html", "kind": "docs"}],
   "try": {"title": "Compare an AtomicLong with a LongAdder", "minutes": 4,
    "steps": ["Read `AdderVsAtomic`, and write which class you expect to be faster with eight threads.",
              "Run the command of the box, and compare the two times in each round.",
              "Add `-Pargs=1` to the command, and run it again with one thread."],
    "code": jv("AdderVsAtomic"),
    "expect": "The two totals are 16,000,000 in each round. With eight threads, the `LongAdder` is much faster: 11 to 39 ms and 344 to 511 ms on the test Mac. With one thread, the `AtomicLong` was faster: 4 to 6 ms and 10 to 13 ms. Your times will be different."}},
  {"h": "AtomicReference swaps a full object, and ABA is its trap", "body": S6, "figure": FIG6,
   "refs": [{"title": "AtomicStampedReference (Java SE 25 API)", "url": f"{API}/AtomicStampedReference.html", "kind": "docs"}],
   "try": {"title": "Follow ABA step by step", "minutes": 3,
    "steps": ["Read `AbaDemo`. One thread plays the steps of two threads, so the result is the same in each run.",
              "Write the stack that you expect after the `compareAndSet` of T1.",
              "Run the command of the box, and compare the two parts of the output."],
    "code": jv("AbaDemo"),
    "expect": "In the first part, `compareAndSet(A, B)` returns `true`, and the stack is `B -> C`. T2 took B before that, so the stack is wrong. In the second part, the same call with stamp 0 returns `false`, because the stamp is 3."}}
 ],
 "analogy": "A clerk keeps a number on a board behind the counter of the bank. You can ask her to change it, but you must say the number that the board shows now: \"It shows 41, make it 42.\" If the board shows 41, she writes 42. If a second customer came first and the board shows 42, she says no, and you look again. No customer waits in a queue. The picture breaks at ABA: the clerk does not see that the board went from 41 to 50 and back to 41.",
 "in_your_world": "You meet atomics in counters, sequence numbers, flags and limits of a service. Search your code for `.get()` on an atomic variable with a second call on the same variable some lines later. An `if (x.get() ...)` before an `x.addAndGet(...)` is check-then-act, made from atomic parts. Also look at each lambda in `updateAndGet`: a log line or a metric in it can run more than one time.",
 "mistake": "The usual mistake is a check with `get()` and then a write with a second call. Each call is atomic, so the code looks safe. In `OverdrawDemo`, this code made the balance negative in 88,806 to 142,377 of 200,000 rounds. Put the check in the compare-and-set loop, or in the function of `updateAndGet`.",
 "compare": {
  "title": "The largest payment with the atomics of Java and of Kotlin",
  "java": {"title": "Java (java.util.concurrent.atomic)", "src": """class MaxTracker {
    private final AtomicLong max = new AtomicLong(Long.MIN_VALUE);

    void offer(long amount) {
        max.accumulateAndGet(amount, Math::max);   // a CAS loop in the library
    }

    long max() { return max.get(); }
}"""},
  "kotlin": {"title": "Kotlin (kotlin.concurrent.atomics)", "src": """@OptIn(ExperimentalAtomicApi::class)
class MaxTracker {
    private val max = AtomicLong(Long.MIN_VALUE)   // kotlin.concurrent.atomics, not java.util

    fun offer(amount: Long) {
        max.update { prev -> maxOf(prev, amount) }  // a CAS loop in the library
    }

    fun max(): Long = max.load()
}"""},
  "note": "On the JVM, Kotlin code can use `java.util.concurrent.atomic` directly, and each demo of this lesson has a Kotlin twin that does. Kotlin also has its own atomic types in `kotlin.concurrent.atomics`, with other names: `load`, `update`, `incrementAndFetch`. Their documentation marks them as experimental. With Kotlin 2.4.21 on the test Mac, the code on the right compiled only with `@OptIn(ExperimentalAtomicApi::class)`. In a test with eight threads, it gave the correct maximum. One thing is the same in the two languages: `@Volatile var count = 0` with `count++` compiles, and it loses updates."
 },
 "worked": {
  "title": "One text message for each withdrawal",
  "steps": [
   {"say": "A withdrawal must take the money only if the balance covers it. Then the bank sends one text message with the new balance. A first version sends the message in the function of `updateAndGet`. Find the problem before you read the next step.",
    "code": J_BADMSG, "lang": "java", "alt_code": K_BADMSG, "alt_lang": "kotlin"},
   {"say": "The library calls the function again after each failed compare-and-set, and each call sends a message. In a test, four threads made 500,000 successful withdrawals of 1 cent. The bank sent 1,421,929 to 1,537,516 messages in three runs. The balance was correct each time, so a test of the balance does not find this bug.",
    "code": "", "lang": ""},
   {"say": "The fix has two parts. The function is pure: it only decides the new balance. `getAndUpdate` returns the balance from before the update, and that value tells the caller if the withdrawal went through.",
    "code": J_W3, "lang": "java", "alt_code": K_W3, "alt_lang": "kotlin"},
   {"say": "Why `before < cents`, and not a check that the value changed? `before` is the value that the last, successful call of the function saw. If it covers `cents`, the function took the money. If not, the function returned the same balance. A change of the value tells you nothing, because other threads also change it.",
    "code": "", "lang": ""},
   {"say": "In the same test, this version sent 500,000 messages for 500,000 successful withdrawals, in three runs. A second test started eight threads that each withdrew 80 from a balance of 100. One withdrawal returned `true`, and the balance ended at 20.",
    "code": "", "lang": ""}
  ]
 },
 "lab": {
  "title": "A largest-payment tracker and a stack, with no lock",
  "minutes": 15,
  "files": [f"{lab}/main/{P}/MaxTracker.java", f"{lab}/main/{P}/TreiberStack.java"],
  "run": "./gradlew :concurrency:test --tests 'workbench.concurrency.l08.*'",
  "steps": [
   "Run the tests, and read the messages. On the test Mac, four of five tests failed. The `MaxTracker` test with eight threads reported 191,120 lost updates.",
   "Fix `MaxTracker` with no `synchronized` and no lock: use an `AtomicLong` and a compare-and-set loop. `offer` still returns the maximum from before the call.",
   "Write `TreiberStack.push`: read the head, make a `Node` that points at it, and `compareAndSet` the head in a loop. Throw `NullPointerException` for a `null` item.",
   "Write `pop` and `isEmpty`. `pop` returns `null` for an empty stack.",
   "Run the tests three times."
  ],
  "hints": [
   "The loop in `offer` has two exits, and the two return `prev`: when `amount <= prev`, and when the compare-and-set returns `true`.",
   "`getAndAccumulate(amount, Math::max)` does the work of `offer` in one line. Write the loop first, and then compare.",
   "In `pop`, take the next node from the node that you read (`top.next`). Do not call `head.get()` a second time, because the head can be a different node then."
  ],
  "done_when": "All five tests in `AtomicsTest` pass in three runs in sequence."
 },
 "drill": {
  "title": "Write a compare-and-set loop from memory",
  "minutes": 4,
  "prompt": "Close this page. Each account gets five free withdrawals in a month. An `AtomicInteger` holds the tokens that are left. Write `tryTake(AtomicInteger tokens)`: take one token and return `true`, or return `false` when no token is left. Use a `compareAndSet` loop and no lock. Then check: can the count go below zero?",
  "answer": {"lang": "java", "src": J_DRILL, "alt": {"lang": "kotlin", "title": "Kotlin", "src": K_DRILL}}
 },
 "recap": [
  "An atomic variable does one read-modify-write as one step, and no thread waits in the state `BLOCKED`.",
  "`compareAndSet(expected, next)` writes only if the value is still `expected`. The loop is: read, decide, CAS, and decide again after a `false`.",
  "`updateAndGet` contains the loop, so it can call your function more than one time. Keep the function pure.",
  "Two atomic calls in sequence are two steps. Put the check in the CAS loop.",
  "A `LongAdder` is faster for a count with many writers, and its `sum()` is not a snapshot. Use an `AtomicLong` for a decision.",
  "An `AtomicReference` to an immutable object changes two values in one swap. ABA needs a value that comes back, and a stamp finds it."
 ],
 "quiz": [
  {"q": "Sixteen threads count each deposit of the bank. A screen reads the count one time each minute. Which tool fits best?",
   "options": ["A `volatile long` with `count++`", "A `synchronized` method that adds 1", "An `AtomicLong` with `incrementAndGet()`", "A `LongAdder`"],
   "answer": 3,
   "why": "Many writers and a rare read for statistics is the case for a `LongAdder`. On the test Mac, eight threads counted 16,000,000 deposits in 11 to 39 ms with a `LongAdder`. With an `AtomicLong`, they took 344 to 511 ms. The `volatile` field loses deposits."},
  {"q": "What does this code print?\n\n```java\nAtomicInteger n = new AtomicInteger(5);\nint a = n.getAndIncrement();\nint b = n.incrementAndGet();\nSystem.out.println(a + \" \" + b + \" \" + n.get());\n```\n\n```kotlin\nval n = AtomicInteger(5)\nval a = n.getAndIncrement()\nval b = n.incrementAndGet()\nprintln(\"$a $b ${n.get()}\")\n```",
   "options": ["5 7 7", "6 7 7", "5 6 7", "6 6 6"],
   "answer": 0,
   "why": "`getAndIncrement` returns the old value 5, and the value is 6. `incrementAndGet` makes it 7 and returns the new value 7. The last `get()` returns 7. A run on the test Mac printed `5 7 7`."},
  {"q": "Many threads run `balance.updateAndGet(b -> { sms.send(\"New balance: \" + (b - cents)); return b - cents; })`. What can occur?",
   "options": ["Nothing wrong, because `updateAndGet` calls the function one time for each update", "The balance can lose a withdrawal", "A customer gets messages with balances that the account did not get", "The call throws an exception when two threads collide"],
   "answer": 2,
   "why": "After a failed compare-and-set, `updateAndGet` calls the function again with the new value, and the failed try already sent its message. The balance is correct. In a test, 500,000 withdrawals sent 1.42 to 1.54 million messages. Send the message after the call."},
  {"q": "The bank keeps `count` and `totalCents` of the deposits of the day, and a reader computes the average. The two values must change together. Which choice is correct?",
   "options": ["Two `AtomicLong` fields, and one `addAndGet` call for each of them", "One lock, or one `AtomicReference` to an immutable pair", "Two `volatile long` fields", "Two `LongAdder` fields"],
   "answer": 1,
   "why": "An atomic variable guards one variable. With two of them, a reader can see the new count with the old total. In a test with two `AtomicLong` balances, a checker saw a wrong total in millions of reads. One lock, or one swap of a reference, makes the two values change as one step.",
   "from": "conc-04"},
  {"q": "For which compare-and-set in Java is ABA a risk?",
   "options": ["For each CAS on an `AtomicReference`, also with a new node for each push", "Only on ARM processors", "For no CAS, because the JVM prevents it", "For a CAS on a value that can come back"],
   "answer": 3,
   "why": "A CAS only checks that the value is equal to the value that the thread read. So ABA needs a value that can be the same again after changes. In `AbaDemo`, the code pushes the node A a second time, and the CAS returns `true`. A stamp in an `AtomicStampedReference` finds the change."}
 ],
 "flashcards": [
  {"front": "What does `ref.compareAndSet(expected, next)` do?", "back": "As one step: if the value is equal to `expected`, it stores `next` and returns `true`. If not, it changes nothing and returns `false`."},
  {"front": "What do `incrementAndGet()` and `getAndIncrement()` return?", "back": "`incrementAndGet()` returns the new value. `getAndIncrement()` returns the old value. The two add 1 as one step."},
  {"front": "Why must the function in `updateAndGet` have no side effects?", "back": "After a failed compare-and-set, the library calls the function again with the new value. One update can call it two times or more."},
  {"front": "A count with many writers and a rare read: `AtomicLong` or `LongAdder`?", "back": "`LongAdder`. With eight threads on the test Mac, it took 11 to 39 ms, and the `AtomicLong` took 344 to 511 ms. Use an `AtomicLong` when the value controls a decision."},
  {"front": "Is `LongAdder.sum()` exact while other threads add?", "back": "No. Its documentation says that the result is not an atomic snapshot. An update during the sum can be missing."},
  {"front": "What is the ABA problem?", "back": "A CAS returns `true` because the value is the same as before: A, then B, then A again. The value changed between the read and the write. A stamp in an `AtomicStampedReference` finds the change."},
  {"front": "`if (n.get() < limit) n.incrementAndGet();` on an `AtomicInteger`: is it safe?", "back": "No. Two atomic calls are two steps: this is check-then-act. Put the check in a CAS loop or in `updateAndGet`."}
 ],
 "terms": [
  {"term": "Atomic variable", "plain": "A variable whose update methods read, change and write the value as one step."},
  {"term": "Compare-and-set (CAS)", "plain": "A write that stores a new value only if the variable still holds the expected value, and that returns `true` or `false`."},
  {"term": "CAS loop", "plain": "Read, decide, try a CAS, and start again if a second thread changed the value first."},
  {"term": "Lock-free", "plain": "A property of code with no lock: at each time, one of the threads gets its work done."},
  {"term": "Contention", "plain": "Many threads that try to change the same variable at the same time."},
  {"term": "Pure function", "plain": "A function that uses only its argument and only returns a result, so a second call does no harm."},
  {"term": "LongAdder", "plain": "A counter in one or more variables for many writers. Its sum is not a snapshot."},
  {"term": "ABA problem", "plain": "A CAS that returns `true` because a value changed and then changed back."}
 ],
 "explain_back": {
  "prompt": "A teammate asks: \"How can eight threads change one balance correctly when no thread holds a lock?\" Explain it with a compare-and-set loop.",
  "answer": "Each thread reads the balance and computes the balance that it wants. Then it asks for a write that occurs only if the variable still holds the value that the thread read. The compare and the write are one step, so no second thread can run between them. If a second thread changed the balance first, the call writes nothing and returns `false`. Then the thread reads again and decides again. No thread waits, and each failure means that a second thread got its write. The work in the loop can run more than one time, so it must have no side effects."
 },
 "deeper": {
  "minutes": 10,
  "body": "Two more results from the test Mac.\n\nAn `AtomicLong` is a separate object. A class with one million `Account` objects then has one million more objects. A `VarHandle` does a compare-and-set directly on a `volatile` field of the class:\n\n" + pair(J_VH, K_VH) + "\n\nIn a test of the two versions, `swap(0, 5)` returned `true`, and a second `swap(0, 5)` returned `false`. `VarHandle` is in `java.lang.invoke`. The documentation of `AtomicLong` describes its methods with the memory effects of the `VarHandle` methods.\n\nThe second result is a trap with numbers in an `AtomicReference`. The CAS compares references with `==`. In a test, an `AtomicReference<Integer>` held 1000, and `compareAndSet(1000, 1001)` returned `false`. The same test with 100 and 101 returned `true`. \n\nEach number in the call becomes an `Integer` object, and `==` compares the objects. The documentation of [Integer.valueOf](https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/lang/Integer.html) says that Java keeps shared objects for the values -128 to 127. So the small number passed. For a number, use `AtomicInteger` or `AtomicLong`, which compare the values.\n\nRead the documentation of [LongAdder](" + API + "/LongAdder.html) for its own rule. It says that the class is usually preferable to `AtomicLong` for statistics, and not for fine-grained control of synchronization."
 },
 "sources": [
  {"title": "Package java.util.concurrent.atomic (Java SE 25 API)", "url": f"{API}/package-summary.html"},
  {"title": "AtomicLong (Java SE 25 API)", "url": f"{API}/AtomicLong.html"},
  {"title": "LongAdder (Java SE 25 API)", "url": f"{API}/LongAdder.html"},
  {"title": "AtomicStampedReference (Java SE 25 API)", "url": f"{API}/AtomicStampedReference.html"},
  {"title": "Kotlin standard library: kotlin.concurrent.atomics", "url": "https://kotlinlang.org/api/core/kotlin-stdlib/kotlin.concurrent.atomics/"}
 ]
}
# the stage: the lesson in seven steps, at the top of the page (brief/gen/conc08_stage.py)
from conc08_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/conc-08.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
