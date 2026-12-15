"""Lesson cap1-02, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/cap1-02.py

Each number in this lesson comes from a run of a demo in labs/ on the test Mac (Apple M2 Max, 12 cores,
macOS 27.0.1, OpenJDK 25.0.5). The runs are listed in brief/retrofit/cap1-02.md.
"""
import json, pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, figure

lab = "labs/ledger/src"
P = "java/workbench/ledger/l02"
DJ = "java/workbench/ledger/l02/demo"
DK = "kotlin/workbench/ledger/l02/demo"
read = lambda p: (ROOT / p).read_text()
demo = lambda name: f"./gradlew :ledger:demo -Pmain=workbench.ledger.l02.demo.{name}"
def kt(name):
    """The Kotlin twin of a Java demo: Foo.kt with a top-level main, class FooKt."""
    return {"lang": "kotlin", "title": f"{name}.kt", "src": read(f"{lab}/demo/{DK}/{name}.kt"),
            "run": demo(f"{name}Kt"), "file": f"{lab}/demo/{DK}/{name}.kt"}
def jv(name):
    return {"lang": "java", "title": f"{name}.java", "src": read(f"{lab}/demo/{DJ}/{name}.java"),
            "run": demo(name), "file": f"{lab}/demo/{DJ}/{name}.java", "alt": kt(name)}
def pair(java, kotlin):
    """A Java fence and its Kotlin twin, side by side, as the validator expects."""
    return f"```java\n{java}\n```\n\n```kotlin\n{kotlin}\n```"
def same_as(path, snippet):
    """A typed Java snippet must agree with the lab file: each of its code lines is a line of that file."""
    strip = lambda line: re.sub(r"\s+", " ", line.split("//")[0]).strip()
    have = {strip(l) for l in read(path).splitlines()}
    for line in snippet.splitlines():
        assert not strip(line) or strip(line) in have, f"not in {path}: {line}"
    return snippet

# ------------------------------------------------------------------ part 1: the size of the pool
PLAN_JAVA = same_as(f"{lab}/solution/{P}/PoolPlan.java", '''public static PoolPlan fromLittlesLaw(int perSecond, Duration timePerTransfer, Duration maxQueueWait) {
    long threads = Math.ceilDiv(perSecond * timePerTransfer.toNanos(), 1_000_000_000L);   // rate x time on a thread
    long queue = Math.ceilDiv(perSecond * maxQueueWait.toNanos(), 1_000_000_000L);        // rate x longest wait
    return new PoolPlan((int) Math.max(1, threads), (int) Math.max(1, queue));
}''')
PLAN_KT = '''fun fromLittlesLaw(perSecond: Int, timePerTransfer: Duration, maxQueueWait: Duration): PoolPlan {
    val threads = Math.ceilDiv(perSecond * timePerTransfer.toNanos(), 1_000_000_000L)   // rate x time on a thread
    val queue = Math.ceilDiv(perSecond * maxQueueWait.toNanos(), 1_000_000_000L)        // rate x longest wait
    return PoolPlan(maxOf(1L, threads).toInt(), maxOf(1L, queue).toInt())
}'''

S0 = f"""Measure the time that one transfer holds a thread, and size the pool from that number. The ledger of this capstone writes each transfer to a journal before it changes a balance. A journal is a log on disk that is still there after a crash. The plan says that one write takes 5 ms, and the thread waits for the disk during that time.

On payday at noon, transfers arrive at 1,600 a second. The lesson on pool sizing gives Little's law: the requests inside a system are the arrival rate times the time that one request stays inside.

1. Threads: 1,600 a second x 0.005 seconds = 8 transfers on a thread at the same moment.
2. Queue: 1,600 a second x 0.050 seconds = 80 transfers, when 50 ms is the longest wait that you accept.

`PoolPlan` of the lab does this arithmetic in whole nanoseconds:

{pair(PLAN_JAVA, PLAN_KT)}

Is the plan correct? `ArrivalDemo` sends transfers at 1,600 a second for 3 seconds to a pool with 8 threads and 80 queue slots. Each task calls `Thread.sleep(5)` in place of the journal write. On the test Mac, one run printed:

```text
8 threads, queue of 80: accepted 3,985, refused 815, in the queue at the end 80
time on a thread 6.2 ms, longest wait in the queue 67 ms
```

The pool refused 815 of the 4,800 transfers. The second line gives the cause: a task held its thread for 6.2 ms, and not for 5 ms. Eight threads then finish about 1,290 transfers a second, and 1,600 arrive. The law is correct, and its input was a guess.

With the measured time, 1,600 x 0.0062 is 9.9, so the plan needs 10 threads and some spare room. With 11 threads, three runs refused no transfer, and the longest wait was 1 to 2 ms.

The queue needs its limit for the same reason. With 8 threads and a queue with no limit, the pool refused nothing. After 3 seconds, 873 to 911 transfers were in the queue, and the last ones waited 736 to 776 ms. That wait grows for as long as the load stays.

The journal has a limit too. The lesson on pool sizing showed that the smallest limit decides, so more threads than the disk can serve give no speed.

Next action: run the box below, and write the number of refused transfers that you expect."""

rows0 = [("8 threads, queue of 80", 67, "67 ms", "sky"), ("8 threads, no limit", 776, "776 ms", "stone"),
         ("11 threads, queue of 80", 1, "1 ms", "mint")]
aria0 = ("Bars: the longest wait in the queue. With 8 threads and a queue of 80 slots it was 67 milliseconds. "
         "With 8 threads and a queue with no limit it was 776 milliseconds. With 11 threads and a queue of 80 it was 1 millisecond.")
FIG0 = figure("A queue of 80 kept the longest wait at 67 ms, and a queue with no limit let it grow to 776 ms",
              "The longest wait of a transfer in the queue, in milliseconds. Transfers arrived at 1,600 a second for 3 seconds.",
              bars(rows0, 800, aria0, accent=1), bars(rows0, 800, aria0, accent=1, wide=False),
              "One run of `ArrivalDemo` for each setting, on the test Mac. With the queue of 80, the pool of 8 threads refused 815 of 4,800 transfers. The times change with the load of the computer.")

# ------------------------------------------------------------------ part 2: the four choices
START_JAVA = same_as(f"{lab}/solution/{P}/LedgerService.java", '''public static LedgerService start(Ledger ledger, Journal journal, PoolPlan plan) {
    CountingAbortPolicy rejections = new CountingAbortPolicy();
    ThreadPoolExecutor pool = new ThreadPoolExecutor(
            plan.threads(), plan.threads(),                    // 1. core = max
            0, TimeUnit.MILLISECONDS,
            new ArrayBlockingQueue<>(plan.queueCapacity()),    // 2. a queue with a limit
            Thread.ofPlatform().name("ledger-", 0).factory(),  // 3. ledger-0, ledger-1, ...
            rejections);                                       // 4. count, then throw
    pool.prestartAllCoreThreads();
    return new LedgerService(ledger, journal, pool, rejections);
}''')
START_KT = '''fun start(ledger: Ledger, journal: Journal, plan: PoolPlan): LedgerService {
    val rejections = CountingAbortPolicy()
    val pool = ThreadPoolExecutor(
        plan.threads, plan.threads,                            // 1. core = max
        0, TimeUnit.MILLISECONDS,
        ArrayBlockingQueue(plan.queueCapacity),                // 2. a queue with a limit
        Thread.ofPlatform().name("ledger-", 0).factory(),      // 3. ledger-0, ledger-1, ...
        rejections)                                            // 4. count, then throw
    pool.prestartAllCoreThreads()
    return LedgerService(ledger, journal, pool, rejections)
}'''

S1 = f"""Build the pool with the long constructor of `ThreadPoolExecutor`, and give a reason for each argument. `Executors.newFixedThreadPool(8)` is one line, and it hides three choices. Its queue has no limit, its threads have names such as `pool-1-thread-1`, and it never refuses a task.

{pair(START_JAVA, START_KT)}

The numbers in the comments are the four choices:

1. Core size and maximum size are equal. The lesson on `ThreadPoolExecutor` showed that a pool adds a thread above the core size only when the queue is full. With core = max, the pool has the planned threads from the first task to the last.
2. `ArrayBlockingQueue` has a fixed capacity, so the wait in the queue has a limit.
3. The thread factory names the threads `ledger-0`, `ledger-1` and up. You find these names later in a thread dump.
4. The handler decides what the pool does with a transfer when each thread is busy and the queue is full.

Which rejection policy fits a bank? `DiscardPolicy` and `DiscardOldestPolicy` drop a task with no signal, and a bank cannot lose a transfer in silence. Two candidates stay, and `BurstDemo` runs the two. 300 transfers arrive together at a pool of 8 threads and 80 slots. On the test Mac:

```text
counting abort: accepted 88, rejected 212, run by the submitting thread 0
submitting took 1 ms, all done after 78 ms
CallerRunsPolicy: accepted 300, rejected 0, run by the submitting thread 25
submitting took 170 ms, all done after 240 ms
```

With the abort policy, the pool accepted 88 transfers: 8 for the threads and 80 for the queue. The 212 other transfers got an exception, and all 300 calls returned in 1 ms. The caller can tell its client "busy, try again".

With `CallerRunsPolicy`, no transfer was refused. The submitting thread did 24 or 25 journal writes itself, and it was busy for 165 to 170 ms in three runs. A thread that accepts requests serves no other client in that time. This policy is a good brake for a batch job, and a bad one for a request thread.

So the lab handler counts the rejection and then throws `RejectedExecutionException`. The count is the signal for the operators: a count that grows says that the plan is too small.

Next action: run the box below, and write the number of accepted transfers that you expect."""

rows1 = [("Got a thread", 8, "8", "mint"), ("Got a queue slot", 80, "80", "lilac"), ("Refused in 1 ms", 212, "212", "stone")]
aria1 = "Bars: of 300 transfers that arrive together, 8 got a thread, 80 got a queue slot, and 212 were refused in 1 millisecond."
FIG1 = figure("Of 300 transfers that arrive together, the pool accepts 88 and refuses 212 in 1 ms",
              "Where each transfer of the burst went, with 8 threads, 80 queue slots and the counting abort policy.",
              bars(rows1, 300, aria1, accent=2), bars(rows1, 300, aria1, accent=2, wide=False),
              "Three runs of `BurstDemo` on the test Mac printed the same counts: accepted 88, rejected 212. The pool has 8 threads and 80 slots, so 88 is its limit.")

# ------------------------------------------------------------------ part 3: the snapshot (the video is here, index 2)
ONE_JAVA = same_as(f"{lab}/demo/{DJ}/TornSnapshotDemo.java", '''long sum = 0;
for (Account a : accounts) {
    a.lock.lock();
    try { sum += a.balance; } finally { a.lock.unlock(); }   // each read is safe
}                                                            // the sum is not''')
ONE_KT = '''var sum = 0L
for (a in accounts) {
    sum += a.lock.withLock { a.balance }                     // each read is safe
}                                                            // the sum is not'''
SNAP_JAVA = same_as(f"{lab}/solution/{P}/Ledger.java", '''public BalanceSnapshot snapshot() {
    for (Account a : inLockOrder) a.lock().lock();            // 1. all locks, in id order
    try {
        Map<String, Long> copy = new HashMap<>();
        long total = 0;
        for (Account a : inLockOrder) {                       // 2. copy the balances
            copy.put(a.id(), a.balance());
            total += a.balance();
        }
        BalanceSnapshot s = new BalanceSnapshot(copy, total, ++version);   // 3. a record with a number
        latest = s;                                           //    one write to a volatile field
        return s;
    } finally {
        for (int i = inLockOrder.size() - 1; i >= 0; i--) {   // 4. release, in the opposite order
            inLockOrder.get(i).lock().unlock();
        }
    }
}''')
SNAP_KT = '''fun snapshot(): BalanceSnapshot {
    inLockOrder.forEach { it.lock.lock() }                         // 1. all locks, in id order
    try {
        val copy = inLockOrder.associate { it.id to it.balance }   // 2. copy the balances
        val s = BalanceSnapshot(copy, copy.values.sum(), ++version)   // 3. a record with a number
        latest = s                                                 //    one write to a @Volatile field
        return s
    } finally {
        inLockOrder.asReversed().forEach { it.lock.unlock() }      // 4. release, in the opposite order
    }
}'''

S2 = f"""Take all the account locks before you read the first balance. The app of the bank has a page with all balances, and rule 1 says that their sum does not change. The direct way reads the accounts one after the other, each under its own lock:

{pair(ONE_JAVA, ONE_KT)}

Follow one case with 50 accounts of 1,000 cents each:

1. The reader reads acc-03 and gets 1,000 cents.
2. A transfer moves 300 cents from acc-40 to acc-03.
3. The reader arrives at acc-40 and gets 700 cents.
4. The sum is 49,700 cents, and the ledger never held that amount.

A sum of this kind is torn: it mixes two moments. A panorama photo has the same fault. Each slice is sharp, and a person who walks during the sweep is in the photo two times or not at all.

`TornSnapshotDemo` runs four threads that move money while a reader adds the balances. On the test Mac, one run of each form printed:

```text
one account at a time: 6,476 snapshots, 6,059 torn (worst off by 7,625 cents), 800,000 transfers in 79 ms
every lock held: 293,087 snapshots, 0 torn (worst off by 0 cents), 800,000 transfers in 242 ms
```

Each read held a lock, and 6,059 of 6,476 sums were wrong. In six runs, 86 to 95 of each 100 sums were torn.

The fix is one moment with no transfer in progress. `snapshot()` of the lab takes the lock of each account, in id order. That is the order of `apply`, so a snapshot and a transfer cannot deadlock:

{pair(SNAP_JAVA, SNAP_KT)}

1. With all locks held, no transfer can move money.
2. The copy is the state of one moment.
3. `BalanceSnapshot` is a record that no code can change, and it carries a version number.
4. The `finally` block releases the locks on each path.

With every lock held, three runs gave no torn sum. The second line of the output also shows the price. The reader took snapshots with no pause, and the 800,000 transfers took 212 to 242 ms in place of 75 to 84 ms.

Next action: run the box below, and write the number of torn sums that you expect."""

def torn(wide):
    label = ("Steps in time. The reader reads acc-03 and gets 1,000 cents. A transfer then moves 300 cents from acc-40 to acc-03. "
             "The reader reads acc-40 and gets 700 cents. Its sum is 49,700 cents, and the ledger holds 50,000.")
    if wide:
        s = Svg(700, 200, label)
        s.text(10, 49, "Reader", "lbl", "start").text(10, 101, "Transfer", "lbl", "start")
        s.card(110, 26, 180, 38, "reads acc-03: 1,000", "sky")
        s.card(289, 78, 220, 38, "300 cents from 40 to 03", "peach")
        s.card(508, 26, 180, 38, "reads acc-40: 700", "sky")
        s.line(110, 130, 688, 130, "ln", head=True)
        s.text(399, 148, "time", "cap mute")
        s.card(110, 158, 578, 38, "The sum is 49,700 cents, and the ledger holds 50,000", "acc")
        return s.svg()
    s = Svg(340, 184, label)
    s.card(10, 6, 320, 36, "1. The reader gets acc-03: 1,000", "sky")
    s.card(10, 50, 320, 36, "2. A transfer: 300 from 40 to 03", "peach")
    s.card(10, 94, 320, 36, "3. The reader gets acc-40: 700", "sky")
    s.card(10, 138, 320, 36, "4. The sum is 49,700, not 50,000", "acc")
    return s.svg()

FIG2 = figure("The reader passes acc-03 before the money arrives and reads acc-40 after it leaves",
              "One reader and one transfer of 300 cents, from left to right in time. There are 50 accounts with 1,000 cents each.",
              torn(True), torn(False),
              "Example numbers. In six runs of `TornSnapshotDemo` on the test Mac, 86 to 95 of each 100 sums were torn. The worst sum was off by 12,278 cents.")

# ------------------------------------------------------------------ part 4: publish the snapshot
LATEST_JAVA = same_as(f"{lab}/solution/{P}/Ledger.java", '''private volatile BalanceSnapshot latest;       // the newest published snapshot

public BalanceSnapshot latestSnapshot() {
    return latest;                             // one volatile read, and no lock
}''')
LATEST_KT = '''@Volatile private var latest: BalanceSnapshot   // the newest published snapshot

fun latestSnapshot(): BalanceSnapshot =
    latest                                     // one volatile read, and no lock'''

S3 = f"""Publish each finished snapshot with one write to a `volatile` field, and let each reader read that field. A snapshot stops all transfers while it holds the locks. `SnapshotCostDemo` measures that time with no transfer in progress. On the test Mac, one run printed:

```text
     50 accounts: one snapshot holds the locks for 1.5 microseconds
  5,000 accounts: one snapshot holds the locks for 181.1 microseconds
500,000 accounts: one snapshot holds the locks for 82,183.1 microseconds
```

For 50 accounts the time is small. For 500,000 accounts it was 78 to 85 ms in three runs, and each transfer waits for that time. So a reader does not take its own snapshot. One job takes a snapshot at an interval, and each reader gets the newest one:

{pair(LATEST_JAVA, LATEST_KT)}

A reader gets all of version 7 or all of version 8, and never a mix. Why is that safe? The lesson on happens-before asks for a named link from each write to each read of shared data. The figure gives the link for each shared field of the ledger. Three of the fields need a comment:

- `latest` needs `volatile`. The lesson on safe publication has `WaitForCardDemo`, where a thread waits for a new object in a plain field. On the test Mac, that thread was still in its loop 3 seconds after the write, in three runs of three. With a `volatile` field, it got the object in three runs of three.
- The fields of `BalanceSnapshot` are `final`, and `Map.copyOf` gives a map that no code can change. A reader that gets the reference sees a complete record.
- `version` has no `volatile`. Only `snapshot()` uses it, and `snapshot()` holds all the locks. The release of a lock gives the link to the thread that takes the same lock next.

`snapshot()` writes `latest` before it releases the locks. Two snapshots cannot overlap, because each one needs all locks. So the versions arrive in order, and a reader never goes back to an older version.

Next action: cover the right column of the figure, and name the link of each field."""

LINKS = [("balance of an account", "its own lock", "release, then the next lock"),
         ("version of the ledger", "all account locks", "release, then the next lock"),
         ("latest", "volatile", "the write, then a later read"),
         ("fields of a snapshot", "final", "the end of the constructor")]
LINKS_PHONE = ["balance, by its own lock", "version, by all account locks", "latest, by volatile", "snapshot fields, by final"]
def links(wide):
    label = "A table of the shared fields of the ledger, the guard of each field, and the happens-before link to a reader. " + " ".join(
        f"Field: {f}. Guard: {g}. Link: {l}." for f, g, l in LINKS)
    if wide:
        xs, ws = (10, 230, 420), (210, 180, 270)
        s = Svg(700, 30 + len(LINKS) * 46 - 6, label)
        for x, w, t in zip(xs, ws, ("Field", "Guard", "Link to each reader")):
            s.text(x + w / 2, 18, t, "cap mute")
        for i, row in enumerate(LINKS):
            for j, (x, w, t) in enumerate(zip(xs, ws, row)):
                s.card(x, 30 + i * 46, w, 36, t, "acc" if (i, j) == (2, 0) else ("lilac" if j == 0 else "stone"))
        return s.svg()
    s = Svg(340, len(LINKS) * 60 + 2, label)
    for i, (f, g, l) in enumerate(LINKS):
        s.card(10, 4 + i * 60, 320, 52, LINKS_PHONE[i], "acc" if i == 2 else "lilac", sub=l)
    return s.svg()

FIG3 = figure("Each shared field of the ledger has one guard, and the guard gives the link to each reader",
              "The shared fields of `Ledger`, `Account` and `BalanceSnapshot`. A link orders a write before a later read on a second thread.",
              links(True), links(False),
              "`latest` is the only `volatile` field. The lesson on happens-before has the rule for each link: a lock, a `volatile` field, and a `final` field.")

# ------------------------------------------------------------------ part 5: shutdown
STOP_JAVA = same_as(f"{lab}/solution/{P}/LedgerService.java", '''public ShutdownReport shutdown(Duration grace) throws InterruptedException {
    pool.shutdown();                                                   // 1. no new transfers
    if (pool.awaitTermination(grace.toNanos(), TimeUnit.NANOSECONDS)) {
        return new ShutdownReport(true, List.of());                    // 2. the queue is empty
    }
    List<Transfer> neverStarted = new ArrayList<>();
    for (Runnable r : pool.shutdownNow()) {                            // 3. interrupt, and take the queue
        TransferTask task = (TransferTask) r;
        task.cancel(false);                                            //    a caller in get() wakes
        neverStarted.add(task.transfer());
    }
    pool.awaitTermination(grace.toNanos(), TimeUnit.NANOSECONDS);
    return new ShutdownReport(false, List.copyOf(neverStarted));       // 4. give the list to the caller
}''')
STOP_KT = '''fun shutdown(grace: Duration): ShutdownReport {
    pool.shutdown()                                               // 1. no new transfers
    if (pool.awaitTermination(grace.toNanos(), TimeUnit.NANOSECONDS))
        return ShutdownReport(true, emptyList())                  // 2. the queue is empty
    val neverStarted = pool.shutdownNow().map { r ->              // 3. interrupt, and take the queue
        val task = r as TransferTask
        task.cancel(false)                                        //    a caller in get() wakes
        task.transfer
    }
    pool.awaitTermination(grace.toNanos(), TimeUnit.NANOSECONDS)
    return ShutdownReport(false, neverStarted)                    // 4. give the list to the caller
}'''

S4 = f"""Stop the pool in two phases, and give back each transfer that did not start. A new version of the service goes live, and the old process must stop while transfers are in the queue. The pool accepted each of them, and a client waits for each answer.

`shutdownNow()` alone breaks that promise. It interrupts the tasks in progress, and it returns the queue as a list. `ShutdownDemo` accepts 1,000 transfers, and its `naive` mode drops that list. On the test Mac, three runs printed the same two lines:

```text
naive, grace 100 ms: accepted 1,000 | applied 0 | interrupted 8 | handed back 0 | lost 992
futures that will never complete: 992
```

992 transfers have no result and no record. A caller in `get()` on one of them waits with no end. The lesson on executors and shutdown gave the order of a clean stop, and the lab method follows it:

{pair(STOP_JAVA, STOP_KT)}

1. `shutdown()` refuses new transfers, and the queue still runs.
2. `awaitTermination` waits for the grace period. On `true`, each accepted transfer has its result.
3. `shutdownNow()` interrupts the tasks in progress and returns the queue. `cancel(false)` completes each returned `Future`, so a caller in `get()` gets a `CancellationException`.
4. The report carries the transfers that did not start. The caller logs them or sends them again.

Two details make this work:

- The queue holds `TransferTask` objects. A `TransferTask` is a `FutureTask` that knows its transfer. `submit` of the lab calls `pool.execute(task)`, because `pool.submit` puts a second `FutureTask` around the task.
- Each task writes the journal first and changes the balances second. The lesson on cancellation showed that an interrupt ends a call that waits. An interrupt in the journal write ends the task before a balance changes.

With the two phases and a grace period of 100 ms, three runs applied 116 to 127 transfers and interrupted 7 or 8. They handed back 866 to 876 transfers, and they lost none. With a grace period of 5,000 ms, all 1,000 transfers were applied.

Next action: run the box below, and read the column `lost` in each line."""

rows4 = [("Hard stop: lost", 992, "992", "stone"), ("Two phases: handed back", 870, "870", "lilac"),
         ("Two phases: applied", 122, "122", "mint"), ("Two phases: interrupted", 8, "8", "peach"), ("Two phases: lost", 0, "0", "stone")]
aria4 = ("Bars: of 1,000 accepted transfers, a hard stop lost 992. A stop in two phases with a grace period of 100 milliseconds "
         "handed back 870, applied 122, interrupted 8, and lost 0.")
FIG4 = figure("A hard stop lost 992 of 1,000 accepted transfers, and a stop in two phases lost none",
              "Where the 1,000 accepted transfers went. The hard stop is `shutdownNow()` alone. The stop in two phases has a grace period of 100 ms.",
              bars(rows4, 1000, aria4, accent=0), bars(rows4, 1000, aria4, accent=0, wide=False),
              "One run of `ShutdownDemo` for each form, on the test Mac. The hard stop also interrupted 8 transfers. In three runs, the two phases applied 116 to 127 transfers.")

# ------------------------------------------------------------------ part 6: the stuck pool
HANG_JAVA = same_as(f"{lab}/demo/{DJ}/PoolHangDemo.java", '''static String statement(ExecutorService pool, String account) throws Exception {
    Future<Long> balance = pool.submit(() -> balanceOf(account));   // a task from a task
    return account + ": " + balance.get();                          // waits for it
}''')
HANG_KT = '''private fun statement(pool: ExecutorService, account: String): String {
    val balance = pool.submit(Callable { balanceOf(account) })      // a task from a task
    return "$account: ${balance.get()}"                             // waits for it
}'''
DUMP = '''"ledger-0" #22 [26627] prio=5 os_prio=31 cpu=0.82ms elapsed=2.78s ... waiting on condition
   java.lang.Thread.State: WAITING (parking)
	at jdk.internal.misc.Unsafe.park(java.base@25.0.5.0.3/Native Method)
	- parking to wait for  <0x00000070207e0318> (a java.util.concurrent.FutureTask)
	...
	at java.util.concurrent.FutureTask.get(java.base@25.0.5.0.3/FutureTask.java:192)
	at workbench.ledger.l02.demo.PoolHangDemo.statement(PoolHangDemo.java:34)
	at workbench.ledger.l02.demo.PoolHangDemo.lambda$main$0(PoolHangDemo.java:22)
	...
	at java.util.concurrent.ThreadPoolExecutor.runWorker(java.base@25.0.5.0.3/ThreadPoolExecutor.java:1090)
	...
   Locked ownable synchronizers:
	- <0x00000070204c7a28> (a java.util.concurrent.ThreadPoolExecutor$Worker)'''

S5 = f"""Read the name, the state and the first frame of your code for each pool thread when a pool stops. This bug passes each test with a small batch. A statement job runs on the ledger pool, and each statement task asks the same pool for a balance and waits:

{pair(HANG_JAVA, HANG_KT)}

`PoolHangDemo` has a pool of 2 threads and 3 statements. The first two statements take the two threads. Each one submits a lookup, and the lookup goes to the queue behind the third statement. No thread is free for a lookup, so the two threads wait with no end. On the test Mac, the demo printed `after 4 s: active=2, queued=3, completed=0` in three runs of three.

`jcmd` comes with the JDK, and it sends a command to a Java process. `jcmd <pid> Thread.print -l` prints a thread dump: the name, the state and the stack of each thread. This is one pool thread from a run on JDK 25 on the test Mac. Each `...` is text that this page removed:

```text
{DUMP}
```

Read it in four steps:

1. The name `ledger-0` says that this is a thread of the ledger pool. `ledger-1` had the same stack.
2. The state `WAITING (parking)` says that the thread waits with no time limit.
3. The line `parking to wait for` names the object: a `FutureTask`.
4. The frames go from the newest call down. `FutureTask.get` has its caller in `statement`, at line 34. Lower, `runWorker` shows that a pool task made the call.

The option `-l` adds the last two lines. Each pool thread that runs a task holds its own `Worker`, so these lines do not show the cause.

The dump had no line `Found one Java-level deadlock`. That report needs a circle of locks, and no thread here holds a lock that a second thread waits for. The name of this fault is thread starvation deadlock.

The fix: a task of a pool with a limit does not wait for a task of the same pool. With the argument `inline`, the statement reads the balance itself, and the demo printed `active=0, queued=0, completed=3`.

Next action: run the box below, and take the dump in a second terminal."""

def stuck(wide):
    label = ("Two columns. On the left, the two threads of the pool: ledger-0 runs the statement of acc-01, and ledger-1 runs the "
             "statement of acc-02. Each one waits in get() for a lookup. On the right, the queue: the lookup of acc-01, the lookup "
             "of acc-02 and the statement of acc-03. No thread is free, so no lookup starts.")
    if wide:
        s = Svg(700, 206, label)
        s.text(180, 18, "The 2 threads of the pool", "cap mute").text(520, 18, "The queue", "cap mute")
        s.card(60, 30, 240, 50, "ledger-0: statement acc-01", "mint", sub="waits in get()")
        s.card(400, 30, 240, 50, "lookup acc-01", "lilac", sub="needs a thread")
        s.line(306, 55, 392, 55, "ln", head=True)
        s.card(60, 90, 240, 50, "ledger-1: statement acc-02", "mint", sub="waits in get()")
        s.card(400, 90, 240, 50, "lookup acc-02", "lilac", sub="needs a thread")
        s.line(306, 115, 392, 115, "ln", head=True)
        s.card(60, 150, 240, 50, "0 free threads", "acc", sub="so no lookup starts")
        s.card(400, 150, 240, 50, "statement acc-03", "lilac", sub="needs a thread")
        return s.svg()
    s = Svg(340, 206, label)
    s.text(80, 18, "Pool threads", "cap sm mute").text(260, 18, "The queue", "cap sm mute")
    s.card(10, 30, 140, 50, "ledger-0", "mint", sub="waits in get()")
    s.card(190, 30, 140, 50, "lookup acc-01", "lilac", sub="needs a thread")
    s.line(155, 55, 184, 55, "ln", head=True)
    s.card(10, 90, 140, 50, "ledger-1", "mint", sub="waits in get()")
    s.card(190, 90, 140, 50, "lookup acc-02", "lilac", sub="needs a thread")
    s.line(155, 115, 184, 115, "ln", head=True)
    s.card(10, 150, 140, 50, "0 free threads", "acc", sub="no lookup starts")
    s.card(190, 150, 140, 50, "statement 03", "lilac", sub="needs a thread")
    return s.svg()

FIG5 = figure("Each pool thread waits for a lookup, and each lookup waits in the queue for a thread",
              "The pool of `PoolHangDemo` after its start: 2 threads, and 3 tasks in the queue. An arrow goes from a thread to the task that it waits for.",
              stuck(True), stuck(False),
              "On the test Mac, the demo printed `active=2, queued=3, completed=0` in three runs of three. No lock is in this circle, so the thread dump does not report a deadlock.")

# ------------------------------------------------------------------ code of the other blocks
TASK_JAVA = same_as(f"{lab}/solution/{P}/LedgerService.java", '''static final class TransferTask extends FutureTask<Outcome> {
    private final Transfer transfer;

    TransferTask(Transfer transfer, Callable<Outcome> work) {
        super(work);
        this.transfer = transfer;
    }

    Transfer transfer() {
        return transfer;
    }
}

public Future<Outcome> submit(Transfer t) {
    TransferTask task = new TransferTask(t, () -> {
        journal.append(t);              // 1. the journal first
        return ledger.apply(t);         // 2. then the balances
    });
    pool.execute(task);                 // 3. execute, and not submit
    return task;
}''')
TASK_KT = '''class TransferTask(val transfer: Transfer, work: Callable<Outcome>) : FutureTask<Outcome>(work)

fun submit(t: Transfer): Future<Outcome> {
    val task = TransferTask(t) {
        journal.append(t)               // 1. the journal first
        ledger.apply(t)                 // 2. then the balances
    }
    pool.execute(task)                  // 3. execute, and not submit
    return task
}'''
DRILL_JAVA = '''List<Runnable> stop(ExecutorService pool, Duration grace) {
    pool.shutdown();                                         // no new work; the queue still runs
    try {
        if (pool.awaitTermination(grace.toNanos(), TimeUnit.NANOSECONDS)) return List.of();
    } catch (InterruptedException e) {
        Thread.currentThread().interrupt();                  // keep the flag, then stop hard
    }
    List<Runnable> neverStarted = pool.shutdownNow();        // interrupts the tasks in progress
    for (Runnable r : neverStarted) {
        if (r instanceof Future<?> f) f.cancel(false);       // a caller in get() wakes
    }
    return neverStarted;                                     // log them, or run them later
}'''
DRILL_KT = '''fun stop(pool: ExecutorService, grace: Duration): List<Runnable> {
    pool.shutdown()                                          // no new work; the queue still runs
    try {
        if (pool.awaitTermination(grace.toNanos(), TimeUnit.NANOSECONDS)) return emptyList()
    } catch (e: InterruptedException) {
        Thread.currentThread().interrupt()                   // keep the flag, then stop hard
    }
    val neverStarted = pool.shutdownNow()                    // interrupts the tasks in progress
    neverStarted.forEach { (it as? Future<*>)?.cancel(false) }   // a caller in get() wakes
    return neverStarted                                      // log them, or run them later
}'''
COW_JAVA = '''private final AtomicReference<Map<String, Long>> balances =
        new AtomicReference<>(Map.of("alice", 100_000L, "bob", 0L));

boolean transfer(String from, String to, long cents) {
    while (true) {
        Map<String, Long> now = balances.get();                   // a complete snapshot
        if (now.get(from) < cents) return false;
        Map<String, Long> next = new HashMap<>(now);              // copy, and change two entries
        next.merge(from, -cents, Long::sum);
        next.merge(to, cents, Long::sum);
        if (balances.compareAndSet(now, Map.copyOf(next))) return true;   // a second writer won: try again
    }
}'''
COW_KT = '''private val balances = AtomicReference(mapOf("alice" to 100_000L, "bob" to 0L))

fun transfer(from: String, to: String, cents: Long): Boolean {
    while (true) {
        val now = balances.get()                                  // a complete snapshot
        if (now.getValue(from) < cents) return false
        val next = now + mapOf(from to now.getValue(from) - cents, to to now.getValue(to) + cents)
        if (balances.compareAndSet(now, next)) return true        // a second writer won: try again
    }
}'''
DEEPER = f"""A snapshot under all locks costs time in proportion to the number of accounts. On the test Mac, it held the locks for 78 to 85 ms with 500,000 accounts. Three designs avoid that pause.

The first design is a snapshot for each group. Divide the accounts into groups, and take the locks of one group at a time. The sum of the group totals is exact only while no transfer goes from one group to a second group.

The second design keeps all balances in one map that no code changes, behind an `AtomicReference`. Each transfer is a compare-and-set of a new map:

{pair(COW_JAVA, COW_KT)}

A reader gets a complete snapshot with one `get()`, and it takes no lock. A writer pays for a copy of the map for each transfer, and it tries again when a second writer was faster. This design fits data with many reads and few writes.

The third design builds the snapshot from the journal. The journal has each transfer in order, so a second process can read it and apply the transfers to its own copy. This style has the name event sourcing. The live ledger does not stop for a snapshot.

A thread dump also has a second form. `jcmd <pid> Thread.dump_to_file -format=json <file>` writes the same data as JSON, which a program can group and count. The lesson "Serve it with virtual threads" uses it on 10,000 virtual threads."""

# ------------------------------------------------------------------ the record
L = {
 "id": "cap1-02",
 "format": 2,
 "title": "Run it on a pool you can reason about",
 "minutes": 75,
 "goal": "By the end, you can run the ledger on a thread pool, and you can give a reason for each of its settings. You can stop the pool with no lost transfer, publish balances that always add up, and find a stuck pool in a thread dump.",
 "before": [
  {"id": "exec-03", "idea": "Little's law: the requests inside a system are the arrival rate times the time that one request stays inside."},
  {"id": "exec-02", "idea": "A `ThreadPoolExecutor` adds a thread above its core size only when the queue is full. A full pool gives the task to its rejection policy."},
  {"id": "jmm-04", "idea": "A `volatile` write publishes an object safely, and `final` fields arrive complete at each thread that gets the reference."}
 ],
 "warmup": {
  "q": "A pool has 8 threads and a queue of 80 slots. Each task calls `Thread.sleep(5)`, so the plan is 1,600 x 0.005 = 8 threads. Transfers arrive at exactly 1,600 a second for 3 seconds: 4,800 in total. How many transfers does the pool refuse on the test Mac?",
  "options": ["None, because 1,600 x 0.005 is exactly 8 threads", "Fewer than 50, all of them in the first second",
              "More than 700 of the 4,800", "About 4,700, because the pool holds only 88 at a time"],
  "answer": 2,
  "why": "On the test Mac, three runs of `ArrivalDemo` refused 791 to 815 transfers. A task held its thread for 6.1 to 6.2 ms, and not for 5 ms, so eight threads finish about 1,290 transfers a second. The queue of 80 fills, and the pool refuses the rest. With 11 threads, three runs refused none. Your numbers will be different."
 },
 "sections": [
  {"h": "Size the pool from the rate and the measured time", "body": S0, "figure": FIG0,
   "try": {"title": "Send 1,600 transfers a second at the plan", "minutes": 4,
    "steps": ["Read `ArrivalDemo`, and write the number of the 4,800 transfers that you expect the pool to refuse.",
              "Run the command of the box from the `labs` folder, and read the time on a thread.",
              "Add `-Pargs=11` to the command, and run it again with 11 threads.",
              "Run it with `-Pargs='8 0'`. The queue then has no limit."],
    "code": jv("ArrivalDemo"),
    "expect": "On the test Mac, 8 threads refused 791 to 815 of 4,800 transfers in three runs. The time on a thread was 6.1 to 6.2 ms, and the longest wait was 67 to 69 ms. With 11 threads, the pool refused none, and the longest wait was 1 to 2 ms. With no limit, 873 to 911 transfers were in the queue at the end, and the longest wait was 736 to 776 ms. The Kotlin twin refused 841 and 0. Your numbers will be different."}},
  {"h": "A reason for each argument of the pool", "body": S1, "figure": FIG1,
   "refs": [{"title": "ThreadPoolExecutor (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/concurrent/ThreadPoolExecutor.html", "kind": "docs"},
            {"title": "Executors.defaultThreadFactory (Java SE 25 API): the names pool-N-thread-M", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/concurrent/Executors.html#defaultThreadFactory()", "kind": "docs"}],
   "try": {"title": "Send a burst of 300 at the pool", "minutes": 3,
    "steps": ["Read `BurstDemo`, and write the number of the 300 transfers that you expect the pool to accept.",
              "Run the command of the box, and read the time of the submit loop.",
              "Add `-Pargs=callerRuns` to the command, and run it again."],
    "code": jv("BurstDemo"),
    "expect": "With the counting abort policy, the pool accepts 88 and rejects 212. On the test Mac, the submit loop took 1 ms, and all tasks were done after 78 to 81 ms. With `CallerRunsPolicy`, the pool accepts 300, and the submitting thread runs 24 or 25 of them. The submit loop then took 165 to 170 ms. The Kotlin twin printed 88 and 212, then 300 and 24. Your times will be different."}},
  {"h": "A sum of locked reads mixes two moments", "body": S2, "figure": FIG2,
   "try": {"title": "Tear a sum, then make it whole", "minutes": 3,
    "steps": ["Read `TornSnapshotDemo`, and write the number of wrong sums that you expect of each 100.",
              "Run the command of the box.",
              "Add `-Pargs=locked` to the command, and run it again. The reader then holds every lock while it adds."],
    "code": jv("TornSnapshotDemo"),
    "expect": "With one account at a time, most sums are torn. On the test Mac, three runs gave 3,533 to 6,059 torn sums of 4,077 to 6,476, and the transfers took 75 to 81 ms. With every lock held, three runs gave 0 torn sums of 192,091 to 293,087, and the transfers took 212 to 242 ms. The Kotlin twin gave 5,393 torn of 6,212, then 0 of 126,591. Your numbers will be different."}},
  {"h": "One volatile write publishes the snapshot", "body": S3, "figure": FIG3,
   "refs": [{"title": "java.util.concurrent package summary: Memory Consistency Properties", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/concurrent/package-summary.html#MemoryVisibility", "kind": "docs"}]},
  {"h": "Stop the pool, and lose no transfer", "body": S4, "figure": FIG4,
   "refs": [{"title": "ExecutorService (Java SE 25 API): the usage example with two phases", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/concurrent/ExecutorService.html", "kind": "docs"}],
   "try": {"title": "Lose 992 transfers, then lose none", "minutes": 4,
    "steps": ["Add `-Pargs=naive` to the command of the box, and run it. Read the column `lost`.",
              "Run the command with no argument. This is the stop in two phases, with a grace period of 100 ms.",
              "Write the number of applied transfers that you expect for a grace period of 5 seconds.",
              "Run it with `-Pargs='drain 5000'`, and compare."],
    "code": jv("ShutdownDemo"),
    "expect": "On the test Mac, `naive` lost 992 transfers in three runs, and 992 futures stayed open. The two phases with 100 ms applied 116 to 127 transfers, interrupted 7 or 8, handed back 866 to 876, and lost 0. With 5,000 ms, all 1,000 transfers were applied. The Kotlin twin lost 992, and then applied 131 and handed back 861. Your counts for 100 ms will be different."}},
  {"h": "A stuck pool, found in a thread dump", "body": S5, "figure": FIG5,
   "refs": [{"title": "The jcmd command (JDK 25): Thread.print", "url": "https://docs.oracle.com/en/java/javase/25/docs/specs/man/jcmd.html", "kind": "docs"}],
   "try": {"title": "Take the dump of a pool that waits for itself", "minutes": 6,
    "steps": ["Add `-Pargs=60` to the command of the box, and run it. The demo prints its process id and stays stuck for 60 seconds.",
              "In a second terminal, run `jcmd <pid> Thread.print -l` with that process id.",
              "Find `ledger-0` and `ledger-1`. For each one, read the state, the `parking to wait for` line and the first frame of `workbench.ledger`.",
              "Run the demo again with `-Pargs='4 inline'`, and read its last line."],
    "code": jv("PoolHangDemo"),
    "expect": "The two threads are in the state `WAITING (parking)`, and each one waits for a `java.util.concurrent.FutureTask`. The first frame of the demo is `PoolHangDemo.statement(PoolHangDemo.java:34)`, under `FutureTask.get`. The dump has no line with the word `deadlock`. The stuck run ends with `active=2, queued=3, completed=0`, and the `inline` run ends with `active=0, queued=0, completed=3`. The Kotlin twin shows the frame `PoolHangDemoKt.statement(PoolHangDemo.kt:31)`. Your addresses and thread numbers will be different."}}
 ],
 "analogy": "A post office has 8 counters and a room with 80 chairs. When each chair is taken, a clerk at the door says \"come back later\" and makes a mark on a sheet. At closing time, the clerk locks the door, and the counters serve the people in the room until the bell. After the bell, each person who still waits gets the form back, and nobody is left in the dark. The picture breaks at one point: a person on a chair can stand up and leave. A task in a queue cannot leave, so your code must set the limit of the wait.",
 "in_your_world": "You set these numbers in each web service, also when you do not see them. In Spring Boot, `server.tomcat.threads.max` is the number of request threads, and `server.tomcat.accept-count` is the queue of connections that wait for one. The [Spring Boot reference](https://docs.spring.io/spring-boot/appendix/application-properties/index.html) gives their defaults as 200 and 100. A database connection pool is a second limit of the same kind. Measure the time that a request holds a thread, and do the arithmetic of this lesson for each of them.",
 "mistake": "The usual mistake is `Executors.newFixedThreadPool(n)` in a service that takes load from outside. Its queue has no limit, so the pool never refuses a task, and the wait grows in silence. On the test Mac, 8 threads with such a queue had 873 to 911 transfers in the queue after 3 seconds. The last ones waited 736 to 776 ms. Search your code for `newFixedThreadPool(` and for `new LinkedBlockingQueue<>()` with no size. Give each of them a capacity and a rejection policy.",
 "compare": {
  "title": "The task that knows its transfer, in Java and Kotlin",
  "java": {"title": "LedgerService.java", "src": TASK_JAVA},
  "kotlin": {"title": "LedgerService.kt", "src": TASK_KT},
  "note": "`ThreadPoolExecutor`, `FutureTask` and `ArrayBlockingQueue` are the same JDK classes in the two languages. Kotlin writes the subclass in one line, because the parameter `work` goes directly to the constructor of `FutureTask`. The last expression of the Kotlin lambda is the result of the `Callable`, so it has no `return`. The two versions call `pool.execute(task)`. `pool.submit(task)` puts a second `FutureTask` around the task, and `shutdownNow()` then returns that outer object. The lab file is Java, and the Kotlin version ran in a scratch program on the test Mac."
 },
 "worked": {
  "title": "One snapshot for all readers",
  "steps": [
   {"say": "The page with all balances gets many requests. The first version takes a new snapshot for each request. Each snapshot is correct. Find the cost before you go on.",
    "code": """BalanceSnapshot page() {
    return ledger.snapshot();                  // all locks, for each request
}""", "lang": "java", "alt_lang": "kotlin",
    "alt_code": """fun page(): BalanceSnapshot =
    ledger.snapshot()                          // all locks, for each request"""},
   {"say": "Each call holds all 50 locks, and each transfer waits in that time. `SnapshotJobDemo` with the argument `each` does this: a reader takes its own snapshot for each read, with no pause. On the test Mac, four threads made 8,000,000 transfers in 2,086 to 2,360 ms in three runs.", "code": "", "lang": ""},
   {"say": "Give the snapshot to one job with its own named thread. The job takes a snapshot each 10 ms, and the page reads the field `latest`. With a fixed delay, the next run starts 10 ms after the end of the run before it, so two runs never overlap. Do not make the job a task of the ledger pool: it takes one of the planned threads from the transfers.",
    "code": """ScheduledExecutorService job = Executors.newSingleThreadScheduledExecutor(
        Thread.ofPlatform().name("ledger-snapshot").factory());      // 1. its own thread, with a name
job.scheduleWithFixedDelay(ledger::snapshot, 10, 10, TimeUnit.MILLISECONDS);   // 2. one snapshot each 10 ms

BalanceSnapshot page() {
    return ledger.latestSnapshot();                                   // 3. one volatile read, no lock
}""", "lang": "java", "alt_lang": "kotlin",
    "alt_code": """val job = Executors.newSingleThreadScheduledExecutor(
    Thread.ofPlatform().name("ledger-snapshot").factory())           // 1. its own thread, with a name
job.scheduleWithFixedDelay({ ledger.snapshot() }, 10, 10, TimeUnit.MILLISECONDS)   // 2. one snapshot each 10 ms

fun page(): BalanceSnapshot = ledger.latestSnapshot()                // 3. one volatile read, no lock"""},
   {"say": "Check the result. With the job, the same 8,000,000 transfers took 542 to 602 ms in three runs. The job published 40 to 45 versions, and the reader made 3.7 to 4.3 million reads. No read was torn, and no read got an older version than the read before it. The price is the age of the data: a page can show balances that are one interval old. These times change with the load of the computer.", "code": "", "lang": ""}
  ]
 },
 "lab": {
  "title": "Put the ledger on a pool, stop it, and publish snapshots",
  "minutes": 15,
  "files": [f"{lab}/main/{P}/PoolPlan.java", f"{lab}/main/{P}/LedgerService.java", f"{lab}/main/{P}/Ledger.java", f"{lab}/main/{P}/BalanceSnapshot.java"],
  "run": "./gradlew :ledger:test --tests 'workbench.ledger.l02.*'",
  "steps": [
   "Run the tests one time: on the test Mac, all eight failed before the work. Then write `PoolPlan.fromLittlesLaw` with `Math.ceilDiv` in whole nanoseconds.",
   "Write `LedgerService.start` with the four choices of the second part. Write the handler `CountingAbortPolicy`: it counts, and then it throws.",
   "Write `submit`: make a `TransferTask` that appends to the journal and then calls `ledger.apply`. Give it to `pool.execute`.",
   "Write `shutdown` in two phases: `shutdown`, `awaitTermination`, then `shutdownNow`. Cancel each returned task, and return its transfer in the report.",
   "Write `Ledger.snapshot`: take each lock of `inLockOrder`, copy the balances, write `latest`, and release in the opposite order. Run the tests three times."
  ],
  "hints": [
   "`perSecond * timePerTransfer.toNanos()` is an `int` times a `long`, so Java computes a `long`. It does not overflow at these sizes.",
   "The journal of the shutdown test waits until an interrupt arrives. If your `shutdown` does not return, check the call of `shutdownNow()` after the first `awaitTermination` returns `false`.",
   "If the torn snapshot test fails, look at the order. Take every lock before the first read, and release no lock before the write to `latest`."
  ],
  "done_when": "All eight tests in `LedgerServiceTest` pass in three runs in sequence."
 },
 "drill": {
  "title": "Write the stop in two phases from memory",
  "minutes": 5,
  "prompt": "Close this page and the lab. In an empty file, write `List<Runnable> stop(ExecutorService pool, Duration grace)`. It refuses new work, and it lets the queue run for the grace period at most. Then it interrupts the tasks in progress, cancels each task of the queue that is a `Future`, and returns those tasks. An interrupt of the caller during the wait must not be lost. Then compare your code with the answer.",
  "answer": {"lang": "java", "src": DRILL_JAVA, "alt": {"lang": "kotlin", "src": DRILL_KT}}
 },
 "recap": [
  "Size the pool with Little's law, and measure the time on a thread: the plan said 5 ms, and the run gave 6.2 ms.",
  "Give the queue a capacity. On the test Mac, a queue with no limit let the longest wait grow to 776 ms in 3 seconds.",
  "Choose the rejection policy on purpose. The ledger pool counts each rejection and then throws, so the caller gets an answer in 1 ms.",
  "A sum of reads that each hold a lock can be torn. A snapshot takes all locks in id order and copies the balances into a record.",
  "One write to a `volatile` field publishes the snapshot, and each shared field has a named happens-before link.",
  "Stop in two phases, and hand back what did not start. A task does not wait for a task of the same pool."
 ],
 "quiz": [
  {"q": "A colleague builds the ledger pool as `new ThreadPoolExecutor(8, 32, 60, SECONDS, new LinkedBlockingQueue<>())`. The journal write slows from 5 ms to 500 ms. What does the pool do?",
   "options": ["The pool grows to 32 threads and keeps the rate",
               "The pool stays at 8 threads, and the queue grows",
               "The pool refuses each transfer after 32 are in progress",
               "The pool grows to 32 threads after 60 seconds"],
   "answer": 1,
   "why": "A pool adds a thread above its core size only when the queue is full, and a `LinkedBlockingQueue` with no size is never full. So the maximum of 32 is dead code. On the test Mac, 8 threads with a queue with no limit had 873 to 911 transfers in the queue after 3 seconds.",
   "from": "exec-02"},
  {"q": "Transfers arrive at 1,600 a second. The plan says 5 ms for each transfer, and `ArrivalDemo` measures 6.2 ms on a thread. How many threads does Little's law give?",
   "options": ["8 threads", "160 threads", "10 threads", "13 threads"],
   "answer": 2,
   "why": "The law multiplies the rate by the time that a request holds a thread: 1,600 x 0.0062 is 9.9, so 10 threads. The 5 ms of the plan gives 8, and on the test Mac a pool of 8 refused 791 to 815 of 4,800 transfers. Use the measured time, and add spare room.",
   "from": "exec-03"},
  {"q": "A snapshot job writes `latest = new BalanceSnapshot(copy, total, v)` to a plain field, with no `volatile`. Request threads read `latest`. The record has only `final` fields. What can a request thread get?",
   "options": ["A snapshot with balances that are half copied",
               "A `NullPointerException` in `latestSnapshot()`",
               "Nothing different, because the record has final fields",
               "An old snapshot, for an unlimited time"],
   "answer": 3,
   "why": "The `final` fields make each snapshot complete for a thread that gets its reference. They give no promise that a thread sees a new reference. In `WaitForCardDemo` on the test Mac, a thread read a plain field in a loop. It was still in its loop 3 seconds after the write, in three runs of three.",
   "from": "jmm-04"},
  {"q": "Four statement tasks run on a pool of 4 threads. Each one submits a lookup to the same pool and calls `get()`. A thread dump shows 4 threads in `WAITING (parking)` under `FutureTask.get`, and no deadlock report. What is the fault?",
   "options": ["Each thread waits for a task that needs a free thread",
               "The dump is not complete, and the option `-l` adds the deadlock report",
               "The lookups are slow, and a longer time limit on `get()` repairs it",
               "The queue is full, so the pool refused the four lookups"],
   "answer": 0,
   "why": "The four lookups are in the queue, and no thread is free to run them. No lock is in the circle, so the dump has no line `Found one Java-level deadlock`. Read the states and the frames. The fix: a task does not wait for a task of the same pool.",
   "from": "conc-06"},
  {"q": "The thread that submits a transfer serves a client who waits for the answer. Which rejection policy fits the ledger pool?",
   "options": ["`CallerRunsPolicy`, so that the pool refuses no transfer",
               "A handler that counts, and then throws",
               "`DiscardOldestPolicy`, because an old request matters less",
               "`DiscardPolicy`, because the client can send it again"],
   "answer": 1,
   "why": "The exception lets the request thread answer \"busy, try again\" at once, and the count shows the operators that the plan is too small. In `BurstDemo` on the test Mac, `CallerRunsPolicy` kept the submitting thread busy for 165 to 170 ms. The two discard policies drop a transfer with no signal."}
 ],
 "flashcards": [
  {"front": "How do you size the threads and the queue of a pool for work that waits?", "back": "Threads = arrival rate x the measured time that a task holds a thread. Queue = arrival rate x the longest wait that you accept. Then add spare room."},
  {"front": "What does `Executors.newFixedThreadPool(8)` hide?", "back": "A queue with no limit, thread names such as `pool-1-thread-1`, and a pool that never refuses a task."},
  {"front": "Why can a sum of reads be wrong when each read holds a lock?", "back": "Money moves between two reads. The reader sees one account before a transfer and a second account after it, so the sum mixes two moments."},
  {"front": "What are the four steps of `snapshot()`?", "back": "Take all account locks in id order. Copy the balances. Make an immutable record and write it to the `volatile` field `latest`. Release the locks in the opposite order."},
  {"front": "What does `shutdownNow()` return, and what do you do with it?", "back": "The tasks that did not start. Cancel each one, so that a caller in `get()` wakes, and give the transfers back to the caller."},
  {"front": "A pool stops, and the thread dump has no deadlock report. What do you read?", "back": "The name, the state and the frames of each pool thread. Threads in `FutureTask.get` under `runWorker` wait for a task of their own pool."},
  {"front": "Why does a task write the journal before it changes a balance?", "back": "An interrupt in the journal write ends the task before a balance changes. So a transfer is in the journal and applied, or it is in none of the two."}
 ],
 "terms": [
  {"term": "Journal", "plain": "A log on disk that gets each transfer before a balance changes. It is still there after a crash."},
  {"term": "Bounded queue", "plain": "A queue with a fixed capacity. When it is full, the pool must refuse the next task or make the caller pay."},
  {"term": "Rejection policy", "plain": "The handler that a `ThreadPoolExecutor` calls for a task when each thread is busy and the queue is full."},
  {"term": "Grace period", "plain": "The time that a stop gives the queue to run empty, before it interrupts the tasks in progress."},
  {"term": "Torn read", "plain": "A result that mixes the data of two moments, such as a sum of balances with one half of a transfer."},
  {"term": "Snapshot", "plain": "A copy of all balances at one moment, in a record that no code can change."},
  {"term": "Thread starvation deadlock", "plain": "Each thread of a pool waits for a task that is in the queue of the same pool. No lock is in the circle."},
  {"term": "Thread dump", "plain": "A text with the name, the state and the stack of each thread of a JVM at one moment. `jcmd <pid> Thread.print` prints it."}
 ],
 "explain_back": {
  "prompt": "A colleague asks: \"The computer has memory for thousands of threads. Why does the ledger pool have about 10 threads and 80 queue slots?\" Say where the two numbers come from, and what the pool does when the load is above the plan.",
  "answer": "The threads come from Little's law: 1,600 transfers a second times the measured 6.2 ms on a thread is about 10. More threads give no speed, because each transfer waits for the journal, and the journal has its own limit. The queue is the rate times the longest wait that a client accepts: 1,600 x 0.050 seconds is 80 slots. Above the plan, the handler counts the transfer and throws, so the client gets \"busy\" in about 1 ms. With no limit on the queue, the longest wait grew to 736 to 776 ms in 3 seconds on the test Mac."
 },
 "deeper": {"minutes": 8, "body": DEEPER},
 "sources": [
  {"title": "ThreadPoolExecutor (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/concurrent/ThreadPoolExecutor.html"},
  {"title": "ExecutorService (Java SE 25 API): shutdown in two phases", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/concurrent/ExecutorService.html"},
  {"title": "java.util.concurrent package summary: Memory Consistency Properties", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/concurrent/package-summary.html#MemoryVisibility"},
  {"title": "The jcmd command (JDK 25)", "url": "https://docs.oracle.com/en/java/javase/25/docs/specs/man/jcmd.html"},
  {"title": "Spring Boot reference: common application properties", "url": "https://docs.spring.io/spring-boot/appendix/application-properties/index.html"}
 ]
}
out = ROOT / "content/lessons/cap1-02.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
