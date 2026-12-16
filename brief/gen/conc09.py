"""Lesson conc-09, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/conc09.py

Each number in this lesson comes from a run on the test Mac (Apple M2 Max, 12 cores, macOS 27.0.1,
OpenJDK 25.0.5). The runs are listed in brief/retrofit/conc-09.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, sequence, compare, figure

lab = "labs/concurrency/src"
P = "java/workbench/concurrency/l09"
K = "kotlin/workbench/concurrency/l09"
read = lambda p: (ROOT / p).read_text()
demo = lambda name: f"./gradlew :concurrency:demo -Pmain=workbench.concurrency.l09.{name}"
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

API = "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util"

# ------------------------------------------------------------------ part 1: one call for each key (the video)
J_CHM = """ConcurrentHashMap<String, Long> balances = new ConcurrentHashMap<>();

void deposit(String account, long cents) {
    balances.merge(account, cents, Long::sum);          // insert or add, as one step for this key
}

boolean open(String account) {
    return balances.putIfAbsent(account, 0L) == null;   // true only for the caller that opened it
}"""
K_CHM = """val balances = ConcurrentHashMap<String, Long>()

fun deposit(account: String, cents: Long) {
    balances.merge(account, cents, Long::plus)          // insert or add, as one step for this key
}

fun open(account: String): Boolean =
    balances.putIfAbsent(account, 0L) == null           // true only for the caller that opened it"""

S0 = f"""Do each change of one key with one call of `ConcurrentHashMap`. One call is atomic for its key. Two calls are two steps, and a second thread can write between them.

The bank has a map from the account number to the number of deposits. Eight tellers, each a thread, record 800,000 deposits for 1,000 accounts. `MapShootout` does this with three maps. On the test Mac (Apple M2 Max, 12 cores, JDK 25), one run printed:

```text
HashMap.merge                    total   100,009 of 800,000   keys 1,000 of 1,000   threw ConcurrentModificationException
ConcurrentHashMap get then put   total   752,939 of 800,000   keys 1,000 of 1,000
ConcurrentHashMap.merge          total   800,000 of 800,000   keys 1,000 of 1,000
```

A `HashMap` is not made for more than one thread. In three runs, it kept 99,900 to 100,027 deposits and threw an exception. One run counted 1,761 accounts in a bank with 1,000.

The second line is the surprise. Each call of a `ConcurrentHashMap` is safe, and the map lost 31,491 to 47,362 deposits in three runs. The cause is the gap between `get` and `put`:

1. Teller A calls `get` and reads 500.
2. Teller B calls `get` and also reads 500.
3. A calls `put` with 520.
4. B calls `put` with 530. The deposit of A is gone.

`merge` reads, adds and writes in one call, and it kept all 800,000 deposits in three runs. The map has one call for each read-modify-write of one key:

- `putIfAbsent(k, v)` inserts only if the key is absent.
- `computeIfAbsent(k, f)` computes and inserts a value only if the key is absent.
- `compute(k, f)` replaces the value with `f` of the old value.
- `merge(k, v, f)` inserts `v`, or replaces the old value with `f(old, v)`.
- `replace(k, expected, next)` is a compare-and-set for one key.

The documentation of `compute` and `computeIfAbsent` says that the full method call is atomic. Two of these calls at the bank:

{pair(J_CHM, K_CHM)}

Next action: run the box below, and compare the three totals."""

rows0 = [("HashMap, merge", 100_009, "100,009", "stone"), ("ConcurrentHashMap, get then put", 752_939, "752,939", "sky"),
         ("ConcurrentHashMap, merge", 800_000, "800,000", "mint")]
aria0 = ("Bars: deposits kept of 800,000 on eight threads. A HashMap with merge kept 100,009. A ConcurrentHashMap with get and then put "
         "kept 752,939. A ConcurrentHashMap with merge kept 800,000.")
FIG0 = figure("A ConcurrentHashMap with get and then put kept 752,939 of 800,000 deposits, and merge kept all of them",
              "Deposits that each map kept after eight threads recorded 800,000 deposits for 1,000 accounts.",
              bars(rows0, 800_000, aria0, accent=1), bars(rows0, 800_000, aria0, accent=1, wide=False),
              "One run of `MapShootout` on the test Mac. In three runs, get and then put kept 752,638 to 768,509. Your numbers will be different.")

# ------------------------------------------------------------------ part 2: the function runs with a lock
S1 = """Keep the function that you give to `compute` or `merge` short. The map holds a lock while the function runs, and other writes wait for it.

A hash map has an array of bins. The hash code of a key, a number that the map computes from the key, selects the bin. Think of a cabinet with drawers of account cards: each drawer holds the cards of some accounts. For a write, a `ConcurrentHashMap` does not lock the full map. It locks one bin.

`SlowCompute` shows that lock. One thread calls `compute` for `acct-1` with a function that takes 120 ms. Four other threads start 20 ms later. On the test Mac, one run printed:

```text
get(acct-1), a read                  returned 500 after   0 ms
merge on acct-2, a different bin     returned 530 after   0 ms
merge on acct-60, the same bin       returned 530 after 101 ms
merge on acct-1, the same key        returned 550 after 101 ms
acct-1 at the end: 550
```

Read three things from this output:

1. The read did not wait, and it returned the old value 500. The documentation of the map says that a read takes no lock.
2. The write to a different bin did not wait.
3. The two writes to the same bin waited for the slow function: 88 to 101 ms in three runs. One of them is for a different account.

So a slow function stops more than its own key. The documentation of `compute` asks for a computation that is short and simple.

Which work is slow? A call to a different service, a database query and a file read are the usual cases. The worked example keeps such a call out of the map.

Two more facts about the function, from a test:

- If the function throws an exception, the map stores nothing, and the caller gets the exception.
- If the function of `computeIfAbsent` returns `null`, the map stores nothing.

Next action: run the box below, and find the two lines that waited."""

rows1 = [("get(acct-1), a read", 0, "0 ms", "mint"), ("merge on acct-2, a different bin", 0, "0 ms", "mint"),
         ("merge on acct-60, the same bin", 101, "101 ms", "sky"), ("merge on acct-1, the same key", 101, "101 ms", "sky")]
aria1 = ("Bars: the time that four calls waited while a compute function for acct-1 ran for 120 milliseconds. A read of acct-1: 0. "
         "A merge on acct-2 in a different bin: 0. A merge on acct-60 in the same bin: 101 milliseconds. A merge on acct-1: 101 milliseconds.")
FIG1 = figure("A write to a different account in the same bin waited 101 ms, and a read waited 0 ms",
              "The time that four calls took while a `compute` function for `acct-1` ran for 120 ms, in milliseconds.",
              bars(rows1, 120, aria1, accent=2), bars(rows1, 120, aria1, accent=2, wide=False),
              "One run of `SlowCompute` on the test Mac. The four calls started 20 ms after the slow function. The times change with the load of the computer.")

# ------------------------------------------------------------------ part 3: do not change the map
J_FIB = """long fib(int n) {
    if (n < 2) return n;
    return memo.computeIfAbsent(n, k -> fib(k - 1) + fib(k - 2));   // the function calls computeIfAbsent again
}"""
K_FIB = """fun fib(n: Int): Long {
    if (n < 2) return n.toLong()
    return memo.computeIfAbsent(n) { k -> fib(k - 1) + fib(k - 2) }   // the function calls computeIfAbsent again
}"""

S2 = f"""Do not change the map in a function that you give to `compute`, `merge` or `computeIfAbsent`. The documentation says that the function must not modify the map.

The usual way to break this rule is a recursive function that keeps its results in a map:

{pair(J_FIB, K_FIB)}

`fib(30)` calls `computeIfAbsent` for the key 30. In the function, `fib(29)` calls `computeIfAbsent` again on the same map. `RecursiveUpdate` runs this code with two maps, and then a correct version. On the test Mac, three runs printed:

```text
ConcurrentHashMap: threw java.lang.IllegalStateException: Recursive update
HashMap: threw java.util.ConcurrentModificationException
bottom-up: fib(30) = 832040
```

The exception is help, not a guarantee. The documentation promises `IllegalStateException` only if the map can detect the recursive update.

The rule has two fixes:

1. Compute the value before the call of the map, and store it with `putIfAbsent`.
2. Fill the table from the smallest key up, with `put` and no compute call. The last line of the output comes from this version.

The same rule applies to a loader of a cache. If the loader of one account reads a second account from the same map with `computeIfAbsent`, it breaks the rule. Load the second account first.

Next action: run the box below, and read the two lines with an exception."""

def recursive(wide):
    label = ("Two flows. Top: computeIfAbsent for the key 30 calls the function, the function calls computeIfAbsent for 29 on the same map, "
             "and the map throws IllegalStateException, Recursive update. Bottom: a loop puts the keys 2 to 30 from the smallest key up, "
             "and the result is 832040.")
    bad = [("computeIfAbsent(30)", "the function starts"), ("computeIfAbsent(29)", "in the function, same map"), ("IllegalStateException", "Recursive update")]
    good = [("put(2), put(3), ...", "from the smallest key up"), ("put(30)", "no compute call"), ("fib(30) = 832040", "no exception")]
    if wide:
        s = Svg(700, 172, label)
        for y0, title, cards, ok in ((0, "A function that calls the map again", bad, False), (88, "A table from the smallest key up", good, True)):
            s.text(350, y0 + 16, title, "cap mute")
            for i, (t, sub) in enumerate(cards):
                x = 10 + i * 232
                hue = "acc" if (not ok and i == 2) else "mint" if ok else "sky"
                s.card(x, y0 + 26, 216, 46, t, hue, sub=sub)
                if i:
                    s.line(x - 14, y0 + 49, x - 2, y0 + 49, "ln", head=True)
        return s.svg()
    s = Svg(340, 400, label)
    for y0, title, cards, ok in ((0, "A function that calls the map again", bad, False), (204, "A table from the smallest key up", good, True)):
        s.text(170, y0 + 16, title, "cap sm mute")
        for i, (t, sub) in enumerate(cards):
            y = y0 + 26 + i * 60
            hue = "acc" if (not ok and i == 2) else "mint" if ok else "sky"
            s.card(50, y, 240, 46, t, hue, sub=sub)
            if i:
                s.line(170, y - 13, 170, y - 2, "ln", head=True)
    return s.svg()

FIG2 = figure("The function calls computeIfAbsent on the same map, and the map throws",
              "The steps of `fib(30)` with a map of results. Top: the recursive version. Bottom: the version that fills the table with `put`.",
              recursive(True), recursive(False),
              "From `RecursiveUpdate` on the test Mac with JDK 25, three runs. A `HashMap` threw `ConcurrentModificationException` for the same code.")

# ------------------------------------------------------------------ part 4: ConcurrentModificationException
S3 = """Do not read `ConcurrentModificationException` as "two threads used my collection". An iterator throws it when its collection changed in a way that the iterator did not make. One thread is sufficient.

An iterator is the object that a for-each loop uses to go through a collection. The iterators of `ArrayList` and `HashMap` are fail-fast: the collection counts its changes, and the iterator checks that count at each step.

`FailFast` shows five cases. On the test Mac, one run printed:

```text
ArrayList, one thread:      ConcurrentModificationException
ConcurrentHashMap:          no exception, now 4 keys
CopyOnWriteArrayList:       loop saw 3 items, list now has 6
ArrayList.removeIf:         [pay-1, pay-3, pay-4]
ArrayList, two threads add: size 108,537 of 200,000, exception: none
```

In line 1, one thread removes an item in a for-each loop, and the iterator throws. Line 4 is the fix for one thread: `removeIf`.

Line 5 is a real race. Two threads add 100,000 numbers each to one `ArrayList`. In six runs, the list kept 100,097 to 117,846 of the 200,000 numbers. No run threw `ConcurrentModificationException`, and one run threw `ArrayIndexOutOfBoundsException`.

So this exception does not find races. The documentation of `ArrayList` says that the check is best-effort, and that a program must not depend on it.

Lines 2 and 3 are concurrent collections. Their iterators do not throw this exception:

- The iterator of a `ConcurrentHashMap` is weakly consistent. It shows the map as it was at the start of the loop or at a later time. A change during the loop can be in the loop or not.
- The iterator of a `CopyOnWriteArrayList` reads the array from the start of the loop. The next part is about this list.

Next action: run the box below, and compare line 1 with line 5."""

def fail_fast(wide):
    label = ("Three parties in one thread: the loop, its iterator and the ArrayList. The iterator keeps the count of changes of the list. "
             "The loop removes an item, and the count of the list goes up. The loop asks the iterator for the next item. "
             "The iterator compares the two counts and throws ConcurrentModificationException.")
    return sequence(label, [("Loop", "sky"), ("Iterator", "stone"), ("ArrayList", "lilac")], [
        ("call", 1, 2, "keeps its change count"),
        ("call", 0, 2, "removes an item"),
        ("note", 2, "count goes up", "lilac"),
        ("call", 0, 1, "next item?"),
        ("call", 1, 2, "compares the counts"),
        ("reply*", 1, 0, "throws the exception"),
    ], wide)

FIG3 = figure("The loop removed an item, and the next step of the iterator found the change",
              "One thread, a for-each loop and one `ArrayList`: line 1 of `FailFast`. Read from the top down.",
              fail_fast(True), fail_fast(False),
              "`FailFast` on the test Mac: the exception is `ConcurrentModificationException`. In line 5, two threads lost 91,463 of 200,000 adds, and this exception did not come.")

# ------------------------------------------------------------------ part 5: copy on write
S4 = """Use a `CopyOnWriteArrayList` for a small list that changes rarely and that many threads loop over. Each write makes a new copy of the array. Each loop reads the array that was current at its start, and it takes no lock.

The bank has a list of listeners: pieces of code that get each new balance. The list changes only when a listener registers or leaves. Each deposit loops over it. This is the case for a copy-on-write list.

In `FailFast`, the loop over the `CopyOnWriteArrayList` adds one item for each item that it sees. The loop saw 3 items and ended, and the list then had 6 items. The loop went through the old array, and each `add` made a new array.

The cost is the copy. In a test on the test Mac, one thread added items to an empty list, three times for each size:

| Items | `CopyOnWriteArrayList` | `ArrayList` |
|---|---|---|
| 10,000 | 20 to 22 ms | 0 ms |
| 100,000 | 975 to 993 ms | 2 to 3 ms |

Ten times the items took more than 40 times the time. So do not use this list for data that grows with the traffic. The documentation of the class says that the copy is ordinarily too costly. It pays when loops are much more frequent than writes.

How do you choose a collection for many threads?

- Many loops, few writes and a small list: `CopyOnWriteArrayList`. An example is a list of listeners.
- Many reads and writes by key: `ConcurrentHashMap`.
- Work that goes from one thread to a different thread: a `BlockingQueue`. The next part is about it.

Next action: search your code for a list of listeners or handlers, and check its type."""

def arrays(after):
    """The list and the loop, and the array that each one points to. One cell is one item."""
    def cells(s, x, y, n, hue):
        s.acc += hue == "acc"
        s.out.append(f'<path class="bar {hue}" d="' + "".join(f"M{x + k * 34:g} {y:g}h34v34h-34Z" for k in range(n)) + '"/>')
    def draw(s, x, y):
        s.card(x, y, 70, 34, "list", "sky").card(x, y + 76, 70, 34, "loop", "mint")
        s.line(x + 73, y + 93, x + 106, y + 93, "ln", True)
        cells(s, x + 112, y + 76, 3, "acc" if after else "lilac")
        if after:
            s.line(x + 73, y + 17, x + 106, y + 17, "ln", True)
            cells(s, x + 112, y, 6, "lilac")
            s.text(x + 112, y + 52, "new array, 6 items", "cap", "start")
        else:
            s.line(x + 73, y + 24, x + 124, y + 70, "ln", True)
        s.text(x + 112, y + 128, "old array, 3 items" if after else "array, 3 items", "cap", "start")
    return draw

aria4 = ("Two panels. When the loop starts, the list and the loop point to one array with 3 items. After three adds, the list points to a new "
         "array with 6 items, and the loop still reads the old array with 3 items.")
FIG4 = figure("The write makes a new array, and the loop still reads the old one",
              "A `CopyOnWriteArrayList` and one loop over it. One cell is one item, and an arrow points to the array in use.",
              compare(aria4, 134, ("When the loop starts", arrays(False)), ("After three adds", arrays(True))),
              compare(aria4, 134, ("When the loop starts", arrays(False)), ("After three adds", arrays(True)), wide=False),
              "Line 3 of `FailFast` on the test Mac: the loop saw 3 items, and the list then had 6. Each `add` made a new array, and the drawing shows the last one.")

# ------------------------------------------------------------------ part 6: BlockingQueue
TABLE = """| | Throws | Returns a special value | Waits | Waits with a time limit |
|---|---|---|---|---|
| Insert | `add(e)` | `offer(e)`: `false` if full | `put(e)` | `offer(e, time, unit)` |
| Remove | `remove()` | `poll()`: `null` if empty | `take()` | `poll(time, unit)` |"""

QUEUE_OUT = """add:            throws java.lang.IllegalStateException: Queue full
offer:          false
offer(300 ms):  false after 311 ms
put:            the waiter is WAITING until a slot opens
take:           ticket-1 (frees a slot)
queue now:      [ticket-2, ticket-3]
offer(null):    throws NullPointerException
new LinkedBlockingQueue<>() capacity: 2147483647
SynchronousQueue.offer with no taker waiting: false"""

S5 = f"""Use a `BlockingQueue` to give work from one thread to a different thread, and give the queue a capacity.

`ArrayBlockingQueue` is the bounded buffer of the kitchen, ready in the JDK. Waiters put order tickets on a rail, and cooks take them. A `BlockingQueue` has four ways to insert and to remove. Choose by what the caller must do when the queue is full or empty:

{TABLE}

`QueueMethods` tries them on a rail with room for two tickets. On the test Mac, one run printed:

```text
{QUEUE_OUT}
```

The first four lines are the four columns of the table. `offer(null)` throws, because `poll` uses `null` to say that the queue is empty.

The line with 2147483647 is the trap. `new LinkedBlockingQueue<>()` has no real capacity, so its `put` does not wait. In a test, a producer thread put tickets for 1 second, and a consumer took one ticket each millisecond. The queue grew to 31 to 41 million tickets in three runs.

With `new ArrayBlockingQueue<>(1000)`, the queue held 1,000 tickets at most, and the producer waited in `put`. That wait is backpressure: when the cooks are slow, the waiters slow down, and the queue does not grow.

So decide what a full queue means for each caller. A caller can wait with `put`. Or it can get `false` from `offer` and tell the customer to come back.

The last line is a `SynchronousQueue`. It holds no ticket: an `offer` with no thread in `take` returns `false`.

Next action: run the box below, and find the capacity of the queue with no argument."""

def queues(limit):
    """A producer, a queue and a consumer. limit: the queue has a capacity, and it is full."""
    def draw(s, x, y):
        s.card(x + 60, y, 200, 46, "producer", "acc" if limit else "sky", sub="waits in put()" if limit else "put() does not wait")
        s.line(x + 160, y + 49, x + 160, y + (109 if limit else 67), "ln", True)
        rows = 1 if limit else 4
        top = y + 137 - 14 * rows - 8
        s.rect(x, top, 320, 14 * rows + 8, "card" if limit else "ghost")
        s.out.append('<path class="bar peach" d="' + "".join(f"M{x + 6 + c * 12:g} {top + 6 + r * 14:g}h8v10h-8Z"
                                                              for r in range(rows) for c in range(26)) + '"/>')
        s.text(x + 160, y + 156, "full: 1,000 tickets" if limit else "31 to 41 million tickets", "lbl num")
        s.line(x + 160, y + 164, x + 160, y + 182, "ln", True)
        s.card(x + 60, y + 188, 200, 46, "consumer", "mint", sub="1 ticket each ms")
    return draw

aria5 = ("Two panels with a producer, a queue and a slow consumer. With no capacity, put does not wait, and the queue grows to 31 to 41 million tickets. "
         "With a capacity of 1,000, the queue is full and the producer waits in put.")
FIG5 = figure("A full queue with a capacity makes the producer wait, and a queue with no capacity grows",
              "A fast producer and a slow consumer, after 1 second. The small blocks are tickets, and they are not to scale.",
              compare(aria5, 238, ("new LinkedBlockingQueue<>()", queues(False)), ("new ArrayBlockingQueue<>(1000)", queues(True))),
              compare(aria5, 238, ("new LinkedBlockingQueue<>()", queues(False)), ("new ArrayBlockingQueue<>(1000)", queues(True)), wide=False),
              "A test on the test Mac. Three runs gave 31 to 41 million tickets for the queue with no capacity, and 1,000 at most for the queue with a capacity.")

# ------------------------------------------------------------------ worked example, drill
J_ONE = """ConcurrentHashMap<String, BigDecimal> rates = new ConcurrentHashMap<>();

BigDecimal rate(String pair) {
    return rates.computeIfAbsent(pair, rateService::lookup);   // 120 ms with the bin locked
}"""
K_ONE = """val rates = ConcurrentHashMap<String, BigDecimal>()

fun rate(pair: String): BigDecimal =
    rates.computeIfAbsent(pair, rateService::lookup)           // 120 ms with the bin locked"""
J_MEMO = """private final ConcurrentHashMap<String, CompletableFuture<BigDecimal>> rates = new ConcurrentHashMap<>();

BigDecimal rate(String pair) {
    // 1. the function only makes a future and starts the lookup on a pool: the bin is free at once
    CompletableFuture<BigDecimal> f = rates.computeIfAbsent(pair,
            p -> CompletableFuture.supplyAsync(() -> rateService.lookup(p), slowCalls));
    try {
        return f.join();                                  // 2. wait for the result, with no lock of the map
    } catch (CompletionException e) {
        rates.remove(pair, f);                            // 3. failed: remove THIS future, so the next call loads again
        throw e;
    }
}"""
K_MEMO = """private val rates = ConcurrentHashMap<String, CompletableFuture<BigDecimal>>()

fun rate(pair: String): BigDecimal {
    // 1. the function only makes a future and starts the lookup on a pool: the bin is free at once
    val f = rates.computeIfAbsent(pair) { p ->
        CompletableFuture.supplyAsync({ rateService.lookup(p) }, slowCalls)
    }
    try {
        return f.join()                                   // 2. wait for the result, with no lock of the map
    } catch (e: CompletionException) {
        rates.remove(pair, f)                             // 3. failed: remove THIS future, so the next call loads again
        throw e
    }
}"""
J_DRILL = """class DepositCounter {
    private final ConcurrentHashMap<String, LongAdder> byAccount = new ConcurrentHashMap<>();

    void record(String account) {
        byAccount.computeIfAbsent(account, a -> new LongAdder()).increment();
    }

    long count(String account) {
        LongAdder a = byAccount.get(account);
        return a == null ? 0 : a.sum();
    }
}"""
K_DRILL = """class DepositCounter {
    private val byAccount = ConcurrentHashMap<String, LongAdder>()

    fun record(account: String) {
        byAccount.computeIfAbsent(account) { LongAdder() }.increment()
    }

    fun count(account: String): Long = byAccount[account]?.sum() ?: 0L
}"""

# ------------------------------------------------------------------ the record
L = {
 "id": "conc-09",
 "format": 2,
 "title": "Concurrent collections",
 "minutes": 55,
 "goal": "By the end, you can change one key of a `ConcurrentHashMap` with one atomic call, and keep the function in that call short. You can explain `ConcurrentModificationException`, and you can choose between a concurrent map, a copy-on-write list and a bounded queue.",
 "before": [
  {"id": "conc-03", "idea": "A `put` after a `get` is two steps, and a second thread can write between them."},
  {"id": "conc-08", "idea": "A compare-and-set writes only if the value did not change, and a `LongAdder` is a counter for many writers."},
  {"id": "conc-05", "idea": "A bounded buffer makes a producer wait when it is full, and a consumer wait when it is empty."}
 ],
 "warmup": {
  "q": "One thread loops over an `ArrayList` with for-each, and it calls `list.remove(item)` for one of the items. The program has no other thread. What occurs?",
  "options": ["The loop works, because `ConcurrentModificationException` needs two threads", "The loop throws `ConcurrentModificationException`", "The loop does not see the other items, and it throws nothing", "The loop does not end"],
  "answer": 1,
  "why": "The iterator of the list checks at each step that only the iterator changed the list. One thread is sufficient. `FailFast` on the test Mac printed `ArrayList, one thread: ConcurrentModificationException` in each run. The opposite case is worse: two threads that added to one `ArrayList` lost items, and this exception did not come."
 },
 "sections": [
  {"h": "One call of ConcurrentHashMap is atomic for its key", "body": S0, "figure": FIG0,
   "refs": [{"title": "ConcurrentHashMap (Java SE 25 API)", "url": f"{API}/concurrent/ConcurrentHashMap.html", "kind": "docs"}],
   "try": {"title": "Count deposits with three maps", "minutes": 3,
    "steps": ["Read `MapShootout`, and find the three ways to count one deposit.",
              "Write the total that you expect for each map.",
              "Run the command of the box from the `labs` folder, two times."],
    "code": jv("MapShootout"),
    "expect": "The `HashMap` loses most of the deposits and throws `ConcurrentModificationException`: it kept 99,900 to 100,027 of 800,000 on the test Mac. The `ConcurrentHashMap` with `get` and then `put` loses tens of thousands: it kept 752,638 to 768,509. Only `merge` gives 800,000 in each run. Your numbers will be different."}},
  {"h": "The function in compute runs with a lock on one bin", "body": S1, "figure": FIG1,
   "try": {"title": "Make other writes wait", "minutes": 3,
    "steps": ["Read `SlowCompute`. One thread runs a `compute` function that takes 120 ms.",
              "Write which of the four other calls you expect to wait.",
              "Run the command of the box two times."],
    "code": jv("SlowCompute"),
    "expect": "The read and the write to a different bin return after about 0 ms. The write to `acct-60` and the write to `acct-1` wait for the slow function: 88 to 101 ms in three runs on the test Mac. The last line shows 550: no deposit is lost. Your times will be different."}},
  {"h": "Do not change the map in the function", "body": S2, "figure": FIG2,
   "try": {"title": "Break the rule, and read the exception", "minutes": 3,
    "steps": ["Read `fib` in `RecursiveUpdate`, and find the second call of `computeIfAbsent`.",
              "Run the command of the box, and read the three lines.",
              "Find the loop of the correct version in `main`."],
    "code": jv("RecursiveUpdate"),
    "expect": "The `ConcurrentHashMap` throws `IllegalStateException: Recursive update`. The `HashMap` throws `ConcurrentModificationException`. The version that fills the table with `put` prints `fib(30) = 832040`. On the test Mac, three runs gave the same three lines."}},
  {"h": "ConcurrentModificationException is a check of the iterator", "body": S3, "figure": FIG3,
   "refs": [{"title": "ArrayList, fail-fast iterators (Java SE 25 API)", "url": f"{API}/ArrayList.html", "kind": "docs"}],
   "try": {"title": "Get the exception with one thread", "minutes": 3,
    "steps": ["Read `FailFast`. Cases 1 to 4 use one thread, and case 5 uses two threads.",
              "Write which lines you expect to show an exception.",
              "Run the command of the box three times, and compare the last line of each run."],
    "code": jv("FailFast"),
    "expect": "Line 1 shows `ConcurrentModificationException` with one thread. Lines 2 and 3 show no exception. In line 5, the list has fewer than 200,000 numbers: 100,097 to 117,846 in six runs on the test Mac. The exception of line 5 is usually `none`, and one run showed `ArrayIndexOutOfBoundsException`."}},
  {"h": "A copy-on-write list for many loops and few writes", "body": S4, "figure": FIG4,
   "refs": [{"title": "CopyOnWriteArrayList (Java SE 25 API)", "url": f"{API}/concurrent/CopyOnWriteArrayList.html", "kind": "docs"}]},
  {"h": "A BlockingQueue with a capacity moves work between threads", "body": S5, "figure": FIG5,
   "refs": [{"title": "BlockingQueue (Java SE 25 API)", "url": f"{API}/concurrent/BlockingQueue.html", "kind": "docs"}],
   "try": {"title": "Fill the rail in four ways", "minutes": 3,
    "steps": ["Read `QueueMethods`. It fills an `ArrayBlockingQueue` with room for 2 tickets.",
              "Write what you expect from `add`, `offer`, `offer` with 300 ms, and `put` on the full rail.",
              "Run the command of the box."],
    "code": jv("QueueMethods"),
    "expect": "`add` throws `IllegalStateException: Queue full`. `offer` returns `false` at once, and `offer` with a limit returns `false` after about 300 ms. The waiter in `put` is `WAITING` until `take` frees a slot. The `LinkedBlockingQueue` with no argument has a capacity of 2147483647."}}
 ],
 "analogy": "A bank keeps its account cards in a cabinet with many drawers. A clerk who changes a card opens one drawer, and a second clerk can work in a different drawer at the same time. Two clerks cannot work in one drawer together. That is a `ConcurrentHashMap`: a drawer is a bin, and a write locks one bin. The picture breaks at the reads: in the map, a thread can read a card with no lock, also while a clerk changes it.",
 "in_your_world": "You meet these collections in each service with a cache, a registry or a worker thread. Search your code for `.get(` and `.put(` on the same concurrent map in one method: that pair is two steps. Search for `new LinkedBlockingQueue<>()` with no argument: that queue has no limit. And read each lambda in `computeIfAbsent`: a call to a different service in it holds a bin lock.",
 "mistake": "The usual mistake is to think that a thread-safe map makes the code thread-safe. A `ConcurrentHashMap` makes each call safe. In `MapShootout`, `put(k, get(k) + 1)` on a `ConcurrentHashMap` lost 31,491 to 47,362 of 800,000 deposits. Use one call for the full change of a key: `merge`, `compute`, `computeIfAbsent` or `putIfAbsent`.",
 "compare": {
  "title": "Load a value one time in Java and Kotlin",
  "java": {"title": "Java", "src": """ConcurrentHashMap<String, BigDecimal> rates = new ConcurrentHashMap<>();

BigDecimal rate(String pair) {
    return rates.computeIfAbsent(pair, rateService::lookup);   // the lookup runs one time for each pair
}"""},
  "kotlin": {"title": "Kotlin", "src": """val rates = ConcurrentHashMap<String, BigDecimal>()

fun rate(pair: String): BigDecimal =
    rates.getOrPut(pair) { rateService.lookup(pair) }          // the lookup can run more than one time

fun rateOnce(pair: String): BigDecimal =
    rates.computeIfAbsent(pair) { rateService.lookup(it) }     // the lookup runs one time for each pair"""},
  "note": "The usual Kotlin function `getOrPut` is the trap. For a `ConcurrentMap`, it does not put a value over a value that is in the map. But its documentation says that the function for the default value can run also when the key is in the map. In a test, eight threads asked for one new key at the same time. The lookup ran 8 times with `getOrPut` and 1 time with `computeIfAbsent`, in each of three runs. Use `computeIfAbsent` when the lookup is slow or must run one time."
 },
 "worked": {
  "title": "Load a rate one time, with no slow work in the map",
  "steps": [
   {"say": "A table of exchange rates loads each currency pair from a rate service, and one lookup takes 120 ms. This version is correct: the lookup runs one time for each pair. But the lookup runs in the function of `computeIfAbsent`, so each write to the same bin waits. `SlowCompute` measured that wait.",
    "code": J_ONE, "lang": "java", "alt_code": K_ONE, "alt_lang": "kotlin"},
   {"say": "Store a `CompletableFuture` in place of the value. A `CompletableFuture` is an object that gets its result later, and `join()` waits for that result. The function in `computeIfAbsent` now only makes the future and starts the lookup on `slowCalls`, a thread pool for slow calls. Each caller for the pair gets the same future and waits for it with no lock of the map.",
    "code": J_MEMO, "lang": "java", "alt_code": K_MEMO, "alt_lang": "kotlin"},
   {"say": "Why `remove(pair, f)` with two arguments, and not `remove(pair)`? Between the failure and the remove, a second thread can put a new future for the pair. The call with two arguments removes the entry only if it still holds the future that failed. It is a compare-and-set for one key.",
    "code": "", "lang": ""},
   {"say": "A test on the test Mac started eight threads that asked for one new pair. The lookup ran 1 time, and all eight threads had the rate after 127 to 132 ms, in three runs. In a second test, the lookup threw an exception. After that, the key was not in the map, and the next call ran the lookup again.",
    "code": "", "lang": ""},
   {"say": "One gap stays: an entry has no end of life, so an old rate stays in the table until the program stops. A cache library with a time limit for each entry closes this gap. This version shows what such a library does for one key.",
    "code": "", "lang": ""}
  ]
 },
 "lab": {
  "title": "Three fixes with concurrent collections",
  "minutes": 15,
  "files": [f"{lab}/main/{P}/BinCache.java", f"{lab}/main/{P}/WebhookRegistry.java", f"{lab}/main/{P}/Batcher.java"],
  "run": "./gradlew :concurrency:test --tests 'workbench.concurrency.l09.*'",
  "steps": [
   "Run the tests, and read the messages. On the test Mac, six of eight tests failed: 8 loader calls for one key, a `ConcurrentModificationException`, and `UnsupportedOperationException`.",
   "Fix `BinCache.issuerFor` with one call of `ConcurrentHashMap`, so that the slow loader runs one time for each BIN. A BIN is the first six digits of a card number.",
   "Fix `WebhookRegistry`, the list of listeners for each payment: change the type of its collection. Do not add a lock.",
   "Write `Batcher` with an `ArrayBlockingQueue`. `submit` uses `offer`. `nextBatch` waits for the first entry with `poll(timeout)`, and then calls `drainTo(batch, max - 1)`.",
   "Run the tests three times."
  ],
  "hints": [
   "`computeIfAbsent` takes the loader directly: `issuers.computeIfAbsent(bin, loader)`. If the loader throws, the map stores nothing.",
   "`Collections.synchronizedList` does not fix the registry. A listener that leaves during `publish` changes the list in the loop of its own thread, and the iterator throws.",
   "`poll(timeout)` returns `null` when the time is over. `drainTo` does not wait: it moves only the entries that are in the queue."
  ],
  "done_when": "All eight tests in `ConcurrentCollectionsTest` pass in three runs in sequence."
 },
 "drill": {
  "title": "Write a counter for each key from memory",
  "minutes": 4,
  "prompt": "Close this page. Write `DepositCounter` with `record(String account)` and `long count(String account)`. Many threads call the two methods. Use a `ConcurrentHashMap` and one `LongAdder` for each account. Then check: can two threads make two adders for one account?",
  "answer": {"lang": "java", "src": J_DRILL, "alt": {"lang": "kotlin", "title": "Kotlin", "src": K_DRILL}}
 },
 "recap": [
  "One call of a `ConcurrentHashMap` is atomic for its key. A `get` and then a `put` are two steps, and they lost deposits.",
  "For a read-modify-write of one key, use `merge`, `compute`, `computeIfAbsent`, `putIfAbsent` or `replace` with an expected value.",
  "The function in a compute call runs with a lock on one bin. Keep it short, and do not change the map in it.",
  "`ConcurrentModificationException` is a check of a fail-fast iterator. One thread can cause it, and a real race can be silent.",
  "A `CopyOnWriteArrayList` fits a small list with many loops and few writes. Each write copies the array.",
  "Give each queue between threads a capacity. `new LinkedBlockingQueue<>()` has a capacity of 2147483647."
 ],
 "quiz": [
  {"q": "Sixteen threads count the deposits for each account, and about 200 accounts get most of the deposits. Which choice fits best?",
   "options": ["`HashMap<String, Long>` with `merge`, because `merge` is one call", "`ConcurrentHashMap<String, LongAdder>` with `computeIfAbsent` and `increment()`", "`ConcurrentHashMap<String, Long>` with `put(k, get(k) + 1)`, because each call is safe", "`Collections.synchronizedMap(new HashMap<>())` with `get` and then `put`"],
   "answer": 1,
   "why": "`computeIfAbsent` makes each adder one time, and a `LongAdder` is the counter for many writers. A `HashMap` is not safe for two threads. A `get` and then a `put` loses updates on each map: in a test, a synchronized map kept about 797,500 of 800,000.",
   "from": "conc-08"},
  {"q": "Two tellers open the same new account at the same time. Each teller runs `if (!map.containsKey(id)) map.put(id, 0L);` on a `ConcurrentHashMap`. What can occur, and which call prevents it?",
   "options": ["Nothing wrong, because each call of the map is atomic", "The map throws `ConcurrentModificationException`; a lock prevents it", "The two tellers put a value; `putIfAbsent` prevents it", "The two tellers wait for each other without end; `merge` prevents it"],
   "answer": 2,
   "why": "The check and the put are two calls, so the two tellers can see that the key is absent. `putIfAbsent` does the check and the insert as one step. In a test, the first `putIfAbsent` returned `null`, and the second returned the value 0 and changed nothing."},
  {"q": "A cache uses `map.computeIfAbsent(id, k -> loadAccount(k))`. `loadAccount` calls `map.computeIfAbsent(parentId, ...)` on the same map. What do you expect?",
   "options": ["It works, because the two keys are different", "The map can throw `IllegalStateException`", "A deadlock in each call", "A `ConcurrentModificationException` from an iterator"],
   "answer": 1,
   "why": "The function must not modify the map. The documentation promises the exception only if the map can detect the recursive update. In `RecursiveUpdate`, the map threw `IllegalStateException: Recursive update`. Load the parent account before the call."},
  {"q": "A list holds five listeners, and it changes only when the program starts. Many threads loop over it for each of 3,000 deposits in a second. Which collection fits?",
   "options": ["An `ArrayList` with `synchronized` around each loop and each change", "`Collections.synchronizedList(new ArrayList<>())` with no other lock", "A `ConcurrentLinkedQueue`", "A `CopyOnWriteArrayList`"],
   "answer": 3,
   "why": "Loops are much more frequent than writes, and the list is small. So the copy of the array for each write costs little, and each loop reads its array with no lock. In a test, the copy became a problem only for large lists: 100,000 adds took about 1 second."},
  {"q": "A producer thread puts tasks in `new LinkedBlockingQueue<>()`, and a slower consumer thread takes them. What occurs when the consumer stays slower?",
   "options": ["The queue grows, because `put` does not wait", "The producer waits in `put` when the queue has 16 tasks", "`put` throws `IllegalStateException: Queue full`", "The queue removes the oldest task for each new task"],
   "answer": 0,
   "why": "`QueueMethods` printed the capacity 2147483647 for this queue. In a test with a consumer that took one ticket each millisecond, the queue grew to 31 to 41 million tickets in 1 second. A queue with a capacity makes the producer wait in `put`."}
 ],
 "flashcards": [
  {"front": "Why does `map.put(k, map.get(k) + 1)` lose updates on a `ConcurrentHashMap`?", "back": "Each call is atomic, but the pair is two steps. A second thread can write between the `get` and the `put`. Use `merge(k, 1, Integer::sum)`."},
  {"front": "Which calls of `ConcurrentHashMap` do a read-modify-write of one key as one step?", "back": "`merge`, `compute`, `computeIfAbsent`, `putIfAbsent`, and `replace` or `remove` with an expected value."},
  {"front": "What waits while the function of `compute` runs?", "back": "Each write to the same bin, also for a different key. Reads and writes to other bins do not wait. Keep the function short."},
  {"front": "What does `ConcurrentModificationException` mean?", "back": "A fail-fast iterator saw a change that it did not make. One thread can cause it. It does not find races: a real race can lose data with no exception."},
  {"front": "When does a `CopyOnWriteArrayList` fit?", "back": "For a small list with many loops and few writes, for example listeners. Each write copies the array, and each loop reads its array with no lock."},
  {"front": "What is the capacity of `new LinkedBlockingQueue<>()`?", "back": "2147483647, the largest `int`. Its `put` does not wait. Give each queue between threads a real capacity."},
  {"front": "On a full `ArrayBlockingQueue`: what do `add`, `offer` and `put` do?", "back": "`add` throws `IllegalStateException`. `offer` returns `false`. `put` waits until a slot is free."}
 ],
 "terms": [
  {"term": "Bin", "plain": "One slot in the array of a hash map. The hash code of a key selects its bin."},
  {"term": "Atomic for a key", "plain": "One call does the full change of one key as one step. No second thread can change that key in the middle."},
  {"term": "Fail-fast iterator", "plain": "An iterator that throws `ConcurrentModificationException` when it sees a change that it did not make."},
  {"term": "Weakly consistent iterator", "plain": "An iterator that does not throw for a change, and that can show a change from during the loop or not."},
  {"term": "Copy-on-write", "plain": "Each write makes a new copy of the data, so a reader of the old copy needs no lock."},
  {"term": "Blocking queue", "plain": "A queue whose `put` waits when the queue is full, and whose `take` waits when it is empty."},
  {"term": "Backpressure", "plain": "A full queue slows the producer down, so the queue does not grow without a limit."}
 ],
 "explain_back": {
  "prompt": "A teammate says: \"We use a `ConcurrentHashMap`, so our counter code is thread-safe.\" The code is `map.put(k, map.get(k) + 1)`. Explain the problem and the fix.",
  "answer": "A `ConcurrentHashMap` makes each call safe, not a sequence of calls. Two threads can call `get` and read the same value, and then each thread puts that value plus 1. One update is lost. In a test with eight threads, this code lost tens of thousands of 800,000 updates. The fix is one call that reads, changes and writes for the key: `map.merge(k, 1, Integer::sum)`. The map runs the function with a lock on the bin of the key, so the function must be short and must not change the map."
 },
 "deeper": {
  "minutes": 8,
  "body": "Four more results from tests on the test Mac.\n\n`size()` of a `ConcurrentHashMap` is an estimate while other threads write. One thread put 2,000,000 keys, and a second thread read the size each 20 ms. One run gave 393,216, then 1,219,366, then 1,587,675, then 2,000,000. The documentation of [ConcurrentHashMap](" + API + "/concurrent/ConcurrentHashMap.html) says that `size`, `isEmpty` and `containsValue` are for monitoring or estimation, and not for program control. So `if (map.size() < 10_000) map.put(k, v)` is check-then-act on an estimate.\n\n`Collections.synchronizedMap(new HashMap<>())` has the same gap between two calls. With `get` and then `put` on eight threads, it kept 797,294 to 797,595 of 800,000 deposits in three runs.\n\nA `ConcurrentHashMap` does not accept `null`. `put(k, null)` and `put(null, v)` threw `NullPointerException`. So a `null` from `get` always means that the key is absent, and no second call is necessary.\n\nThe calls with an expected value are a compare-and-set for one key. `replace(a, 0, 5)` returned `true`, and the same call again returned `false`. `remove(a, 0)` returned `false`, and `remove(a, 5)` returned `true`."
 },
 "sources": [
  {"title": "ConcurrentHashMap (Java SE 25 API)", "url": f"{API}/concurrent/ConcurrentHashMap.html"},
  {"title": "ArrayList (Java SE 25 API)", "url": f"{API}/ArrayList.html"},
  {"title": "CopyOnWriteArrayList (Java SE 25 API)", "url": f"{API}/concurrent/CopyOnWriteArrayList.html"},
  {"title": "BlockingQueue (Java SE 25 API)", "url": f"{API}/concurrent/BlockingQueue.html"},
  {"title": "Kotlin standard library: getOrPut", "url": "https://kotlinlang.org/api/core/kotlin-stdlib/kotlin.collections/get-or-put.html"}
 ]
}
# the stage: the lesson in six steps, at the top of the page (brief/gen/conc09_stage.py)
from conc09_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/conc-09.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
