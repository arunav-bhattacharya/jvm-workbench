"""Lesson cap1-01, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/cap1-01.py

Each number in this lesson comes from a run on the test Mac (Apple M2 Max, 12 cores, macOS 27.0.1,
OpenJDK 25.0.5). The runs are listed in brief/retrofit/cap1-01.md.
"""
import json, pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, compare, figure

lab = "labs/ledger/src"
P = "java/workbench/ledger/l01"
DJ = "java/workbench/ledger/l01/demo"
DK = "kotlin/workbench/ledger/l01/demo"
read = lambda p: (ROOT / p).read_text()
demo = lambda name: f"./gradlew :ledger:demo -Pmain=workbench.ledger.l01.demo.{name}"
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

# ------------------------------------------------------------------ a helper that the kit does not have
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

# ------------------------------------------------------------------ part 1: the rules (the video is here, index 0)
S0 = f"""Write the rules of the ledger before you write its code. A ledger is the book of a bank: it holds the accounts, and it records each transfer of money between two accounts. The bank of this capstone has 50 accounts with 10,000 cents each, so the ledger holds 500,000 cents.

The smallest ledger that can be wrong is an array with no lock:

{pair('''long[] balance = new long[50];          // 10,000 cents each: 500,000 in total

void transfer(int from, int to, long cents) {
    if (balance[from] >= cents) {       // check
        balance[from] -= cents;         // read, subtract, write
        balance[to] += cents;           // read, add, write
    }
}''', '''val balance = LongArray(50) { 10_000L } // 500,000 cents in total

fun transfer(from: Int, to: Int, cents: Long) {
    if (balance[from] >= cents) {       // check
        balance[from] -= cents          // read, subtract, write
        balance[to] += cents            // read, add, write
    }
}''')}

Each transfer subtracts and adds the same amount, so the total must stay at 500,000 cents. `BrokenLedgerDemo` starts eight threads, and each thread makes 100,000 random transfers. On the test Mac (Apple M2 Max, 12 cores, JDK 25), one launch printed:

```text
run 1: total 6,161,121 cents, expected 500,000, off by 5,661,121
run 2: total 7,898,509 cents, expected 500,000, off by 7,398,509
run 3: total 5,958,265 cents, expected 500,000, off by 5,458,265
```

The bank now holds more than ten times its money, and the program printed no error. The lesson on race conditions gives the cause. `balance[from] -= cents` is a read, a subtract and a write. Two threads read the same balance, and one of the two writes is lost. A lost debit makes money, and a lost credit destroys money.

What is a correct ledger? An invariant is a rule about the data that is true at each moment when a second thread can look. This ledger has three invariants:

1. The sum of all balances does not change.
2. No balance is below zero.
3. A transfer is complete or absent: no thread sees the debit without the credit.

Each rule decides a part of the design. Rules 1 and 3 make the debit and the credit one step that no thread can divide, and that step changes two accounts. Rule 2 puts the balance check into the same step. The words "at each moment" decide the test: it must check the rules during the run, and not only at the end.

Next action: run the box below, and write the total that you expect before each run."""

RUNS = [("Run 1", 6_161_121), ("Run 2", 7_898_509), ("Run 3", 5_958_265)]
rows0 = [("Correct total", 500_000, "500,000", "mint")] + [(n, v, f"{v:,}", "sky") for n, v in RUNS]
aria0 = ("Bars: three runs of the ledger with no lock ended with 6,161,121 cents, then 7,898,509, then 5,958,265. "
         "The correct total is 500,000 cents.")
FIG0 = figure("With no lock, three runs ended with 6 to 8 million cents, and the correct total is 500,000",
              "The total that `BrokenLedgerDemo` printed at the end of each run, in cents. The first bar is the correct total.",
              bars(rows0, 8_000_000, aria0, accent=2), bars(rows0, 8_000_000, aria0, accent=2, wide=False),
              "One launch on the test Mac. In nine runs, the lowest total was 4,656,335 cents and the highest was 8,987,725. Your totals will be different.")

# ------------------------------------------------------------------ part 2: the transfer is a value
S1 = f"""Make `Transfer` a record: a value with `final` fields that no code can change after the constructor. A transfer starts on one thread, and other threads use it. An importer reads a file of transfers, a thread pool applies each line, and a log prints the transfer later.

A usual mistake is to fill one row object again for each line:

{pair('''TransferRow row = new TransferRow();             // one object for all lines
for (String line : file) {
    row.parse(line);                             // writes id, from, to, cents
    pool.execute(() -> ledger.apply(row));       // a pool thread reads row later
}''', '''val row = TransferRow()                          // one object for all lines
for (line in file) {
    row.parse(line)                              // writes id, from, to, cents
    pool.execute { ledger.apply(row) }           // a pool thread reads row later
}''')}

When a pool thread reads `row`, the importer is at a later line. `ReusedTransferDemo` imports 100,000 lines in this way. On the test Mac, one run printed:

```text
file: 100,000 lines, 54,910,000 cents
applied: 15,265 different lines, 26,461,820 cents, 110 rows mixing two lines
```

The pool ran 100,000 tasks, and only 15,265 different lines arrived. In three runs, between 15,265 and 24,625 lines arrived. Between 90 and 139 rows had the id of one line and the amount of a second line.

The lesson on happens-before names the cause. `execute` gives a link for the writes before the call, so the pool thread sees them. The importer writes the same row again after the call, and no link covers those writes. This is a data race: two threads use one field, one of them writes, and no happens-before link orders them.

The fix is a new value for each line, with fields that do not change:

{pair('''public record Transfer(String id, String from, String to, long cents) {
    public Transfer {                            // the compact constructor
        Objects.requireNonNull(id, "id");
        Objects.requireNonNull(from, "from");
        Objects.requireNonNull(to, "to");
        if (cents <= 0) throw new IllegalArgumentException("amount must be positive");
        if (from.equals(to)) throw new IllegalArgumentException("two different accounts");
    }
}''', '''data class Transfer(val id: String, val from: String, val to: String, val cents: Long) {
    init {                                       // runs for each new Transfer, also for copy()
        require(cents > 0) { "amount must be positive" }
        require(from != to) { "two different accounts" }
    }
}''')}

The compact constructor of a record runs before the fields get their values, so it can refuse a bad value. With a record for each line, three runs applied all 100,000 lines and all 54,910,000 cents, with no mixed row.

The record gives two more things:

- The checks run one time. A `Transfer` that exists is valid, so the ledger does not test for a negative amount or for two equal accounts.
- The amount is a `long` count of cents. A `double` cannot hold 0.1 exactly: on the test Mac, `0.1 + 0.2` printed `0.30000000000000004`.

Next action: run the box below, and write the number of lines that you expect to arrive."""

def import_panel(one):
    """The importer at the top, the row or the records in the middle, and three pool tasks at the bottom."""
    def draw(s, x, y):
        at = [x + 49, x + 160, x + 271]                       # the centres of the three columns
        s.card(x + 100, y, 120, 34, "importer", "peach")
        mid = [x + 160] if one else at
        for i, m in enumerate(mid):
            s.line(x + 160 + (0 if one else (i - 1) * 34), y + 38, m, y + 72, "ln", True)
            s.card(m - 49, y + 78, 98, 46, "one row" if one else f"record {i + 1}", "acc" if one else "lilac",
                   sub="now line 3" if one else f"line {i + 1}")
        for i, t in enumerate(at):
            s.line(x + 160 + (i - 1) * 34 if one else t, y + 128, t, y + 162, "ln", True)
            s.card(t - 49, y + 168, 98, 46, f"task {i + 1}", "mint", sub=f"gets line {3 if one else i + 1}")
        s.text(x + 160, y + 238, "15,265 of 100,000 lines arrived" if one else "100,000 of 100,000 lines arrived", "cap")
    return draw

aria1 = ("Two panels with one importer and three pool tasks. Left, one reused row: the importer wrote line 3 over the lines 1 and 2 in one "
         "row, so the three tasks each get line 3, and 15,265 of 100,000 lines arrived. Right, a record for each line: each task "
         "gets its own record, and all 100,000 lines arrived.")
IMPORT = ("One reused row", import_panel(True)), ("A record for each line", import_panel(False))
FIG1 = figure("With one reused row, each task reads the line that the importer wrote last",
              "Three lines of the file as an example. The importer writes at the top, and the pool tasks read later, at the bottom.",
              compare(aria1, 246, *IMPORT), compare(aria1, 246, *IMPORT, wide=False),
              "One run of `ReusedTransferDemo` on the test Mac, and one run with `-Pargs=record`. In three runs with the reused row, 15,265 to 24,625 lines arrived.")

# ------------------------------------------------------------------ part 3: one lock for each account, one order
APPLY_JAVA = same_as(f"{lab}/solution/{P}/Ledger.java", '''public Outcome apply(Transfer t) {
    Account from = account(t.from());
    Account to = account(t.to());
    Account first = from.id().compareTo(to.id()) < 0 ? from : to;   // 1. the lower id first
    Account second = first == from ? to : from;
    first.lock().lock();
    try {
        second.lock().lock();
        try {
            if (from.balance() < t.cents()) return Outcome.INSUFFICIENT_FUNDS;   // 2. the check
            from.debit(t.cents());                                  // 3. the debit and the credit
            to.credit(t.cents());
            return Outcome.APPLIED;
        } finally {
            second.lock().unlock();                                 // 4. on each path
        }
    } finally {
        first.lock().unlock();
    }
}''')
APPLY_KT = '''fun apply(t: Transfer): Outcome {
    val from = account(t.from)
    val to = account(t.to)
    val first = if (from.id < to.id) from else to                   // 1. the lower id first
    val second = if (first === from) to else from
    return first.lock.withLock {
        second.lock.withLock {
            if (from.balance < t.cents) return Outcome.INSUFFICIENT_FUNDS   // 2. the check
            from.debit(t.cents)                                     // 3. the debit and the credit
            to.credit(t.cents)
            Outcome.APPLIED
        }
    }                                                               // 4. withLock releases in a finally block
}'''

S2 = f"""Give each account its own lock, and take the lock of the lower account id first. A lock lets one thread at a time into a piece of code. The code that a thread runs with the lock is the critical section.

Why not one lock for the full ledger? One lock is correct, and it keeps all three rules. Each transfer then waits for each other transfer. With a lock for each account, a transfer between acc-03 and acc-07 and a transfer between acc-12 and acc-40 can run at the same time.

Two locks for one transfer bring back the deadlock of the lesson on deadlock. One transfer holds the lock of acc-03 and waits for acc-07. An opposite transfer holds acc-07 and waits for acc-03. The fix of that lesson is one lock order for all code. The account id is unique and does not change, so the id gives the order:

{pair(APPLY_JAVA, APPLY_KT)}

The numbers in the comments are the four decisions:

1. The lower id is the first lock, for a transfer in each direction.
2. The balance check runs under the two locks.
3. The debit and the credit are one critical section, so no thread sees half of a transfer.
4. The `finally` blocks release the two locks on each path, also after the early `return`.

What does the order prevent? In a copy of the lab solution, `apply` took the lock of `from` first. The lab test with two opposite transfer threads stopped at its limit:

```text
the two transfer threads deadlocked: lock the lower account id first ==> execution timed out after 15000 ms
```

Why `ReentrantLock` and not `synchronized`? A `ReentrantLock` can tell if the current thread holds it. The lab class `Account` uses this fact. A `debit` with no lock stops with `IllegalStateException: take the lock of account acc-03 first`.

Next action: do the box below, and write the first lock of each of its four transfers."""

def order(wide):
    label = ("Two rows in time. Transfer A, from acc-07 to acc-03, locks acc-03, then locks acc-07, moves the money and releases. "
             "Transfer B, from acc-03 to acc-07, waits for acc-03 and holds no lock. After the release, B locks acc-03.")
    if wide:
        s = Svg(700, 166, label)
        s.text(10, 49, "A: 07 to 03", "lbl", "start").text(10, 109, "B: 03 to 07", "lbl", "start")
        s.card(150, 26, 120, 38, "lock 03", "sky").card(280, 26, 120, 38, "lock 07", "sky")
        s.card(410, 26, 140, 38, "check, move", "mint").card(560, 26, 128, 38, "release", "stone")
        s.card(150, 86, 400, 38, "waits for 03, and holds no lock", "acc").card(560, 86, 128, 38, "lock 03", "sky")
        s.line(150, 142, 688, 142, "ln", head=True)
        s.text(419, 160, "time", "cap mute")
        return s.svg()
    s = Svg(340, 232, label)
    s.text(170, 16, "A: acc-07 to acc-03", "cap sm mute")
    s.card(10, 26, 155, 36, "lock 03", "sky").card(175, 26, 155, 36, "lock 07", "sky")
    s.card(10, 70, 155, 36, "check, move", "mint").card(175, 70, 155, 36, "release", "stone")
    s.text(170, 132, "B: acc-03 to acc-07", "cap sm mute")
    s.card(10, 142, 320, 36, "waits for 03, and holds no lock", "acc")
    s.card(10, 186, 155, 36, "lock 03", "sky")
    return s.svg()

FIG2 = figure("Two opposite transfers ask for acc-03 first, so one waits and holds no lock",
              "The steps of two transfers between acc-03 and acc-07, from left to right in time.",
              order(True), order(False),
              "Transfer B holds no lock while it waits, so no thread waits for B, and no circle can form. With the lock of `from` first, the lab test stopped at its limit of 15 seconds on the test Mac.")

# ------------------------------------------------------------------ part 4: count, then measure
S3 = """Count the transfers in the locks, and measure the time, before you say that more locks are faster. `LockGranularityDemo` runs the same 400,000 random transfers in two designs: one lock for the ledger, and one lock for each account in id order. A counter records how many transfers are in a critical section at the same moment.

Each transfer does 50 small steps of work in its locks. On the test Mac, one run printed these lines after a warm-up round:

```text
8 threads x 50,000 transfers, 50 accounts, 50 steps of work inside the lock
one ledger lock      15 ms, total 500,000, most transfers in progress at once: 1
per-account locks    60 ms, total 500,000, most transfers in progress at once: 5
one ledger lock      14 ms, total 500,000, most transfers in progress at once: 1
per-account locks    59 ms, total 500,000, most transfers in progress at once: 5
```

The count agrees with the design: one transfer at a time with one lock, and five with the account locks. The time is a surprise. In three runs, one lock took 14 to 21 ms, and the account locks took 56 to 68 ms. The design with more locks was about four times slower.

A probable cause: each transfer takes two locks in place of one, and the locks cost more time than the short work in them. No run of this lesson measured the cause.

The result changes when the work in the locks is long. With `-Pargs=20000`, each transfer does 20,000 steps in its locks. In three runs, one lock took 490 to 518 ms. The account locks took 267 to 390 ms, with seven transfers in progress at the same moment.

So a lock for each account gives speed only when the work in the locks is long. The two designs are correct: the total was 500,000 cents in each line.

Which design does the capstone use? It uses the account locks. A real ledger does slow work for each transfer, and the lock order is the skill that this lesson trains. In your code, measure the two designs before you choose. These times also change with the load of the computer.

Next action: run the box below, and write your guess for the last column first."""

rows3 = [("One lock, short work", 14, "14 ms", "stone"), ("Account locks, short work", 59, "59 ms", "sky"),
         ("One lock, long work", 503, "503 ms", "stone"), ("Account locks, long work", 267, "267 ms", "sky")]
aria3 = ("Bars: with 50 steps of work in the lock, one lock took 14 milliseconds and the account locks took 59. "
         "With 20,000 steps, one lock took 503 milliseconds and the account locks took 267.")
FIG3 = figure("With short work in the locks, the account locks took 59 ms and one lock took 14 ms",
              "The time of 400,000 transfers on eight threads, in milliseconds. Short work is 50 steps in the locks, and long work is 20,000 steps.",
              bars(rows3, 520, aria3, accent=1), bars(rows3, 520, aria3, accent=1, wide=False),
              "The last round of one run of `LockGranularityDemo` for each setting, on the test Mac. The times change with the load of the computer.")

# ------------------------------------------------------------------ part 5: the check is in the locks
S4 = """Put the balance check in the same locks as the debit. A check before the locks is check-then-act, the second form of race from the lesson on race conditions. A second transfer can spend the money in the gap.

`CheckOutsideLockDemo` runs two ledgers, and each ledger takes the two locks in id order. The first ledger reads the balance, looks up a fee, and then takes the locks and moves the money. The second ledger takes the locks first. On the test Mac, one run printed:

```text
check, then lock and move
  total 500,000 (conserved), negative at the end: 0, overdrafts while running: 1,927
lock, then check and move
  total 500,000 (conserved), negative at the end: 0, overdrafts while running: 0
```

The first ledger kept rule 1, and no balance was negative at the end. During the run, 1,927 debits took an account below zero. Later credits filled these accounts before the end. In three runs, the count was 1,916 to 1,952. A test that reads only the final state sees a correct ledger.

So check each rule at the place where it can break. The lab class `Account` does this: `debit` throws an `IllegalStateException` when the amount is larger than the balance. The check costs one comparison.

Does the check find the bug? A copy of the lab solution read the balance before it took the locks. The stress test of the lab failed in three runs of three. Seven of its eight threads stopped with a line such as this one:

```text
Exception in thread "stress-0" java.lang.IllegalStateException: overdraft on acc-00: 624 - 891
```

The test then printed `expected: 800000L but was: 100000L`, because only one thread counted its transfers.

Next action: run the box below, and find the line of the demo that counts the overdrafts."""

GAP = [("Balance: 100", "A and B check"), ("A debits 80", "balance: 20"), ("B debits 70", "balance: -50"), ("Credit of 60", "balance: 10")]
aria4 = ("Four steps in time for one account. The balance is 100, and transfers A and B each check it. A debits 80, and the balance is 20. "
         "B debits 70, and the balance is minus 50. A later credit of 60 makes the balance 10.")
FIG4 = figure("The balance goes to -50 during the run, and a later credit hides it before the end",
              "One account in time. Transfers A and B each check the balance before they take the locks.",
              flow(True, aria4, GAP, 2), flow(False, aria4, GAP, 2),
              "Example numbers. In three runs of `CheckOutsideLockDemo` on the test Mac, 1,916 to 1,952 debits took an account below zero. No balance was negative at the end.")

# ------------------------------------------------------------------ part 6: the stress test
S5 = f"""Release all test threads at the same moment, and check the rules after the last thread ends. A stress test runs many threads and many operations, so that a race shows.

The start line is a pair of latches. A latch is a counter that threads wait on: at zero, each thread that waits continues. The harness of the lab has this form:

{pair('''CountDownLatch ready = new CountDownLatch(threads), go = new CountDownLatch(1);
List<Thread> workers = new ArrayList<>();
for (int i = 0; i < threads; i++) {
    int me = i;
    workers.add(Thread.ofPlatform().start(() -> {
        ready.countDown();                         // 1. at the start line
        try { go.await(); } catch (InterruptedException e) { return; }
        long ok = 0, no = 0;                       // 2. local counts: no shared data
        for (int n = 0; n < perThread; n++) {
            if (ledger.apply(randomTransfer(me, n)) == Outcome.APPLIED) ok++; else no++;
        }
        applied[me] = ok; refused[me] = no;        // 3. one slot for each thread
    }));
}
ready.await(); go.countDown();                     // release all threads together
for (Thread w : workers) w.join();                 // 4. after join(), main sees each slot''', '''val ready = CountDownLatch(threads); val go = CountDownLatch(1)
val workers = List(threads) { me ->
    thread {
        ready.countDown()                          // 1. at the start line
        go.await()
        var ok = 0L; var no = 0L                   // 2. local counts: no shared data
        repeat(perThread) { n ->
            if (ledger.apply(randomTransfer(me, n)) == Outcome.APPLIED) ok++ else no++
        }
        applied[me] = ok; refused[me] = no         // 3. one slot for each thread
    }
}
ready.await(); go.countDown()                      // release all threads together
workers.forEach {{ it.join() }}                      // 4. after join(), main sees each slot''')}

Does the start line matter? A scratch copy of the ledger with no lock made only 100 transfers on each of eight threads. With a start line, 35 runs of 36 had a wrong total. With no start line, no run of 36 had a wrong total: each thread ended before the next thread started.

After the joins, the lab test checks four things:

- The total is 500,000 cents (rule 1).
- No balance is negative (rule 2). `debit` also checks rule 2 during the run.
- Applied plus refused is 800,000, so each transfer got an outcome.
- Some transfers were refused, so the overdraft branch ran.

The test has two limits. No check covers rule 3 during the run, because `total()` reads one account at a time. A pass also proves nothing. On the test Mac, the solution passed nine tests of nine in two runs. The proof is still the argument that you make for each rule from the code.

Next action: start the task below, and run the tests one time before you change a file."""
S5 = S5.replace("{{ it.join() }}", "{ it.join() }")

def start_panel(line):
    """Four threads as bars on a time line. A dotted line is a thread that waits at the start line."""
    def draw(s, x, y):
        x0, w, step = x + 76, 54, 60
        for i in range(4):
            yy, begin = y + 12 + i * 34, x0 + i * step
            s.text(x, yy + 16, f"thread {i + 1}", "cap", "start")
            if line and i < 3:
                s.line(begin, yy + 12, x0 + 3 * step - 6, yy + 12, "ln-b")
            s.rect(x0 + 3 * step + 4 if line else begin, yy, w, 24, "bar mint", rx=3)
        if line:
            s.rect(x0 + 3 * step - 3, y + 4, 5, 142, "bar acc", rx=2)
        s.line(x0, y + 156, x + 316, y + 156, "ln", True)
        s.text(x, y + 160, "time", "cap mute", "start")
        s.text(x + 160, y + 186, "35 of 36 runs showed the bug" if line else "0 of 36 runs showed the bug", "cap")
    return draw

aria5 = ("Two panels with four threads as bars on a time line. Left, no start line: each thread ends before the next thread starts, "
         "like a stair, and 0 of 36 runs showed the bug. Right, with a start line: each thread waits at the line, and then all of them "
         "run at the same time. 35 of 36 runs showed the bug.")
START = ("No start line", start_panel(False)), ("With a start line", start_panel(True))
FIG5 = figure("With a start line the threads overlap, and with no start line they run one after the other",
              "Four of the eight threads. A bar is the work of one thread, and a dotted line is its wait at the start line.",
              compare(aria5, 194, *START), compare(aria5, 194, *START, wide=False),
              "A scratch copy of `BrokenLedgerDemo` on the test Mac: 100 transfers on each thread, and no lock. Each form had four launches of nine runs. The bars show the order, and not measured times.")

# ------------------------------------------------------------------ the record
L = {
 "id": "cap1-01",
 "format": 2,
 "title": "Design the ledger and make it correct",
 "minutes": 60,
 "goal": "By the end, you can write the rules of a ledger before its code. You can keep them with one lock for each account in one fixed order, and test them with 8 threads that each make 100,000 transfers.",
 "before": [
  {"id": "conc-03", "idea": "`balance -= cents` is a read, a subtract and a write, so two threads can read the same balance and lose one update."},
  {"id": "conc-06", "idea": "Two threads that take two locks in opposite orders can stop each other, and one lock order for all code removes the circle."},
  {"id": "jmm-02", "idea": "A call such as `execute`, `start` or `join` gives a happens-before link: the second thread sees each write that came before the link."}
 ],
 "warmup": {
  "q": "A bank has 50 accounts with 500,000 cents in total. Eight threads each make 100,000 random transfers on a `long[]` with no lock. Each transfer subtracts an amount from one account and adds it to a second account. What is the total at the end of a run on the test Mac?",
  "options": ["500,000 cents, because each transfer adds what it subtracts", "A total below 500,000 cents in each run",
              "More than 4,000,000 cents in each run", "500,000 cents, with some balances below zero"],
  "answer": 2,
  "why": "On the test Mac, nine runs of `BrokenLedgerDemo` ended with 4,656,335 to 8,987,725 cents, and the program printed no error. `-=` and `+=` are each a read, a change and a write. A lost debit makes money, and a lost credit destroys money. With only 1,000 transfers for each thread, three runs of nine ended below 500,000. Your totals will be different."
 },
 "sections": [
  {"h": "Three rules before any code", "body": S0, "figure": FIG0,
   "try": {"title": "Count what a ledger with no lock loses", "minutes": 3,
    "steps": ["Open `BrokenLedgerDemo` in the labs project, and write the total that you expect after each run.",
              "Run the command of the box from the `labs` folder.",
              "Add `-Pargs=1000` to the command, and run it again. Each thread then makes only 1,000 transfers."],
    "code": jv("BrokenLedgerDemo"),
    "expect": "With 100,000 transfers for each thread, each run ends with a wrong total. On the test Mac, nine runs ended with 4,656,335 to 8,987,725 cents. With 1,000 transfers for each thread, nine runs were off by 572 to 360,096 cents: six runs made money, and three runs lost money. The Kotlin twin gave 6,146,737 to 8,892,866 cents in one launch. Your totals will be different."}},
  {"h": "A transfer is a value that does not change", "body": S1, "figure": FIG1,
   "refs": [{"title": "Java Language Specification, section 8.10: Record classes", "url": "https://docs.oracle.com/javase/specs/jls/se25/html/jls-8.html#jls-8.10", "kind": "docs"}],
   "try": {"title": "Use one row again, then use a record", "minutes": 3,
    "steps": ["Read `ReusedTransferDemo`, and write the number of different lines that you expect to arrive.",
              "Run the command of the box, and compare the two numbers of cents.",
              "Add `-Pargs=record` to the command, and run it again."],
    "code": jv("ReusedTransferDemo"),
    "expect": "With the reused row, only a part of the lines arrives, and the cents do not agree with the file. On the test Mac, three runs gave 15,265 to 24,625 different lines and 90 to 139 mixed rows. With a record, three runs gave 100,000 lines, 54,910,000 cents and no mixed row. Your numbers for the reused row will be different."}},
  {"h": "One lock for each account, in one order", "body": S2, "figure": FIG2,
   "refs": [{"title": "ReentrantLock (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/concurrent/locks/ReentrantLock.html", "kind": "docs"}],
   "try": {"title": "Find the first lock of four transfers", "minutes": 2,
    "steps": ["Write these four transfers on paper: acc-07 to acc-03, acc-03 to acc-07, acc-12 to acc-40, and acc-09 to acc-03.",
              "Next to each transfer, write the account that `apply` locks first.",
              "Mark the transfer that can run at the same time as each of the other three."],
    "expect": "The first locks are acc-03, acc-03, acc-12 and acc-03. The transfer from acc-12 to acc-40 shares no account with the three other transfers. It can run at the same time as each of them. The first, second and fourth transfers each need acc-03, so they run one after the other."}},
  {"h": "More locks let transfers overlap, and short work gets slower", "body": S3, "figure": FIG3,
   "try": {"title": "Count the transfers in progress", "minutes": 4,
    "steps": ["Read `LockGranularityDemo`, and write your guess for the last column of each design.",
              "Run the command of the box, and compare the two times.",
              "Add `-Pargs=20000` to the command, and run it again."],
    "code": jv("LockGranularityDemo"),
    "expect": "With one lock, the last column is 1 in each line. With the account locks, it was 5 to 7 on the test Mac, which has 12 cores. With 50 steps, one lock took 14 to 21 ms and the account locks took 56 to 68 ms. With 20,000 steps, one lock took 490 to 518 ms and the account locks took 267 to 390 ms. The total is 500,000 in each line. Your times will be different."}},
  {"h": "Check the balance under the locks", "body": S4, "figure": FIG4,
   "try": {"title": "Find the bug that keeps the total correct", "minutes": 4,
    "steps": ["Read `CheckOutsideLockDemo`, and write the rules that you expect each ledger to break.",
              "Run the command of the box.",
              "Find the line that counts the overdrafts, and say why the column `negative at the end` does not see them."],
    "code": jv("CheckOutsideLockDemo"),
    "expect": "The two totals are 500,000, and no ledger ends with a negative balance. On the test Mac, the first ledger had 1,916 to 1,952 overdrafts during three runs, and the second ledger had 0. The Kotlin twin gave 1,928 and 0. The method `move` counts an overdraft directly after the debit. The last column reads the balances after the joins, when later credits filled the accounts."}},
  {"h": "A stress test with a start line", "body": S5, "figure": FIG5,
   "refs": [{"title": "CountDownLatch (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/concurrent/CountDownLatch.html", "kind": "docs"}]}
 ],
 "analogy": "A bank has a wall of safe-deposit boxes, and each box has one key on a hook. A clerk who moves papers between two boxes takes the two keys, and always the key of the lower box number first. Two clerks who need the same two boxes then ask for the same key first, and one of them waits with empty hands. The picture breaks at this point: two clerks who each hold one key can see each other and talk. Two threads cannot, so only the fixed order saves them.",
 "in_your_world": "You meet these rules in each service that moves a quantity between two rows: money, stock or seats. A database has a lock for each row. The [PostgreSQL manual](https://www.postgresql.org/docs/current/explicit-locking.html) gives the advice of this lesson: take the locks on many objects in one consistent order. The rule \"no balance below zero\" has a place in the table too, as a `CHECK` constraint. The start line and the four checks of the stress test work for each such service.",
 "mistake": "The usual mistake is to test only the final state. A ledger that checks the balance before it takes the locks ends with the correct total and with no negative balance. On the test Mac, it still had 1,916 to 1,952 overdrafts during a run. Put the check of each rule at the place where the rule can break, such as the check in `debit`. Then a race stops a test thread with an exception.",
 "compare": {
  "title": "The apply method in Java and Kotlin",
  "java": {"title": "Ledger.java", "src": APPLY_JAVA},
  "kotlin": {"title": "Ledger.kt", "src": APPLY_KT},
  "note": "The two versions take the same two locks in the same order. `withLock` is an inline function of the Kotlin library: it calls `lock()`, runs the block, and calls `unlock()` in a `finally` block. So `return Outcome.INSUFFICIENT_FUNDS` in the block returns from `apply`, and the two locks are still released. `from.id < to.id` on two strings calls the same `compareTo` as the Java version. The lab file is Java. The Kotlin version ran in a scratch program on the test Mac, and it kept the total of 500,000 cents."
 },
 "worked": {
  "title": "Add a fee, and keep the three rules",
  "steps": [
   {"say": "The bank takes a fee for each transfer, and the fee goes to an account of the bank. The sender pays `cents + fee`, the receiver gets `cents`, and the fee account gets `fee`. Three accounts now change in one step. Read this first version, and find its two bugs before you go on.",
    "code": """Outcome applyWithFee(Transfer t, long fee) {
    Account from = account(t.from()), to = account(t.to());
    from.lock().lock();
    to.lock().lock();
    feeAccount.lock().lock();
    try {
        if (from.balance() < t.cents()) return Outcome.INSUFFICIENT_FUNDS;
        from.debit(t.cents() + fee);
        to.credit(t.cents());
        feeAccount.credit(fee);
        return Outcome.APPLIED;
    } finally {
        feeAccount.lock().unlock();
        to.lock().unlock();
        from.lock().unlock();
    }
}""", "lang": "java", "alt_lang": "kotlin",
    "alt_code": """fun applyWithFee(t: Transfer, fee: Long): Outcome {
    val from = account(t.from); val to = account(t.to)
    from.lock.lock()
    to.lock.lock()
    feeAccount.lock.lock()
    try {
        if (from.balance < t.cents) return Outcome.INSUFFICIENT_FUNDS
        from.debit(t.cents + fee)
        to.credit(t.cents)
        feeAccount.credit(fee)
        return Outcome.APPLIED
    } finally {
        feeAccount.lock.unlock()
        to.lock.unlock()
        from.lock.unlock()
    }
}"""},
   {"say": "The first bug: the code takes the locks in the order of the roles, the sender first. Two opposite transfers then take their first locks in opposite orders. The second bug: the check tests `cents`, and the debit takes `cents + fee`. A sender with exactly `cents` goes below zero. In a scratch program on the test Mac, eight threads ran this version three times. Each run stopped in a deadlock, after 115 to 3,461 transfers of 800,000, and one run also had 5 overdrafts.", "code": "", "lang": ""},
   {"say": "Sort the accounts of the operation by id, lock them in that order, and release them in the opposite order. The same code works for two accounts, for three, and for a batch of fifty. `distinct()` covers the case where the sender is the fee account. A thread that takes a `ReentrantLock` two times must also release it two times.",
    "code": """Outcome applyWithFee(Transfer t, long fee) {
    Account from = account(t.from()), to = account(t.to());
    List<Account> touched = Stream.of(from, to, feeAccount)
            .distinct()
            .sorted(Comparator.comparing(Account::id))      // 1. one order, for any number of locks
            .toList();
    touched.forEach(a -> a.lock().lock());
    try {
        if (from.balance() < t.cents() + fee) return Outcome.INSUFFICIENT_FUNDS;   // 2. check the amount of the debit
        from.debit(t.cents() + fee);                         // 3. three changes, one critical section
        to.credit(t.cents());
        feeAccount.credit(fee);
        return Outcome.APPLIED;
    } finally {
        for (int i = touched.size() - 1; i >= 0; i--) touched.get(i).lock().unlock();   // 4. the opposite order
    }
}""", "lang": "java", "alt_lang": "kotlin",
    "alt_code": """fun applyWithFee(t: Transfer, fee: Long): Outcome {
    val from = account(t.from); val to = account(t.to)
    val touched = listOf(from, to, feeAccount)
        .distinct()
        .sortedBy { it.id }                                  // 1. one order, for any number of locks
    touched.forEach { it.lock.lock() }
    try {
        if (from.balance < t.cents + fee) return Outcome.INSUFFICIENT_FUNDS   // 2. check the amount of the debit
        from.debit(t.cents + fee)                            // 3. three changes, one critical section
        to.credit(t.cents)
        feeAccount.credit(fee)
        return Outcome.APPLIED
    } finally {
        touched.asReversed().forEach { it.lock.unlock() }    // 4. the opposite order
    }
}"""},
   {"say": "Check the new version against the rules. Rule 1: the sender loses `cents + fee`, and the two other accounts get exactly that sum. Rule 2: the check and the debit use the same amount, under the same locks. Rule 3: the three changes are in one critical section. The plain `apply` and this method each lock their accounts in id order, so two calls never take two locks in opposite orders. In the scratch program, three runs of this version returned all 800,000 transfers, and the total stayed at 500,000 cents.", "code": "", "lang": ""}
  ]
 },
 "lab": {
  "title": "Build the ledger and the test that tries to break it",
  "minutes": 15,
  "files": [f"{lab}/main/{P}/Transfer.java", f"{lab}/main/{P}/Ledger.java", f"{lab}/main/{P}/StressHarness.java", f"{lab}/main/{P}/Account.java"],
  "run": "./gradlew :ledger:test --tests 'workbench.ledger.l01.*'",
  "steps": [
   "Run the tests one time. On the test Mac, all nine tests failed before the work. Then read `Account`: you do not change it.",
   "In `Transfer`, add the compact constructor. It refuses a `null` id or account, an amount of zero or less, and two equal accounts.",
   "Write `Ledger.apply`: lock the account with the lower `id()` first, and check the balance under the two locks. Keep each `unlock()` in a `finally` block.",
   "Write `StressHarness.run` with the two latches `ready` and `go`. Each thread counts in local variables and writes its counts to its own slot.",
   "Run the tests three times. Then lock `from` first in `apply`, and run the tests again: on the test Mac, two tests stopped at their time limits. Put the order back."
  ],
  "hints": [
   "Two different random accounts with no retry loop: `int a = rnd.nextInt(n); int b = rnd.nextInt(n - 1); if (b >= a) b++;`.",
   "Make the id of each transfer from the thread number and the loop counter, such as `\"t\" + me + \"-\" + n`. Call `ThreadLocalRandom.current()` in the lambda of the thread.",
   "If the overlap test fails, look at the order. Each thread counts down `ready` before it waits at `go`, and `run` waits at `ready` before it counts down `go`."
  ],
  "done_when": "All nine tests in `LedgerTest` pass in three runs in sequence, and with `from` first the deadlock test stops at its limit of 15 seconds."
 },
 "drill": {
  "title": "Write the transfer with two ordered locks from memory",
  "minutes": 5,
  "prompt": "Close this page and the lab. In an empty file, write `Outcome move(Account from, Account to, long cents)` for accounts with a unique `id()` and a `ReentrantLock lock()`. The method must not deadlock, must not overdraw, and must release the two locks on each path. Then compare your code with the answer.",
  "answer": {"lang": "java", "src": """Outcome move(Account from, Account to, long cents) {
    Account first = from.id().compareTo(to.id()) < 0 ? from : to;   // the lower id first
    Account second = first == from ? to : from;
    first.lock().lock();
    try {
        second.lock().lock();
        try {
            if (from.balance() < cents) return Outcome.INSUFFICIENT_FUNDS;   // the check, under the two locks
            from.debit(cents);
            to.credit(cents);
            return Outcome.APPLIED;
        } finally {
            second.lock().unlock();
        }
    } finally {
        first.lock().unlock();
    }
}""",
   "alt": {"lang": "kotlin", "src": """fun move(from: Account, to: Account, cents: Long): Outcome {
    val first = if (from.id < to.id) from else to                 // the lower id first
    val second = if (first === from) to else from
    return first.lock.withLock {
        second.lock.withLock {
            if (from.balance < cents) return Outcome.INSUFFICIENT_FUNDS   // the check, under the two locks
            from.debit(cents)
            to.credit(cents)
            Outcome.APPLIED
        }
    }
}"""}}
 },
 "recap": [
  "Write the rules first: the sum does not change, no balance is below zero, and a transfer is complete or absent.",
  "A transfer is a record that is checked in its constructor, so each thread gets a valid value that does not change.",
  "Each account has its own lock, and each piece of code takes the lock of the lower account id first.",
  "More locks let transfers overlap. On the test Mac, they were faster only with long work in the locks.",
  "The balance check is in the same locks as the debit, and `debit` checks rule 2 at the place where it can break.",
  "A stress test needs a start line and a check for each rule. A pass is evidence, and the proof is the argument from the code."
 ],
 "quiz": [
  {"q": "A refund method locks the account of the shop and then the account of the customer. A payment method locks the account of the customer and then the account of the shop. Each method is correct on one thread. What can occur under load?",
   "options": ["The two methods lose updates, because they use two different locks",
               "Each of two threads holds one lock and waits for the other lock",
               "Nothing: a `ReentrantLock` sees the circle and throws an exception",
               "The refund always waits, because a payment has priority"],
   "answer": 1,
   "why": "The two methods take the same two locks in opposite orders. A refund and a payment for the same pair can each hold one lock and wait with no end. No lock breaks the circle for you. Sort the two accounts by id, and take the lower id first in the two methods.",
   "from": "conc-06"},
  {"q": "An `apply` method first runs `if (balanceOf(from) < cents) return INSUFFICIENT_FUNDS;`. Then it locks the two accounts in id order and moves the money. Eight threads stress it. Which rule can break?",
   "options": ["A balance can go below zero",
               "The sum of the balances changes",
               "Two opposite transfers stop each other",
               "No rule: each step of the method holds a lock"],
   "answer": 0,
   "why": "This is check-then-act: a second transfer can spend the money between `balanceOf` and the locks. Each move is still one step under the two locks, so the sum stays correct, and a test of the final state passes. Two steps that each hold a lock are not one step.",
   "from": "conc-03"},
  {"q": "An importer fills one `TransferRow` object, calls `pool.execute(() -> ledger.apply(row))`, and then fills the same object for the next line. Which writes does the pool thread see with a guarantee?",
   "options": ["All writes, because the queue of the pool is thread-safe",
               "The writes of the line that the task belongs to",
               "Only the writes that came before the `execute` call",
               "No write, because the row has no `volatile` field"],
   "answer": 2,
   "why": "`execute` gives a happens-before link for the writes before the call. The later writes of the importer have no link to the pool thread, so the task can read a mix of two lines. On the test Mac, only 15,265 to 24,625 of 100,000 lines arrived. Give each task its own record.",
   "from": "jmm-02"},
  {"q": "The stress test of the ledger passed 50 runs in sequence on your laptop, with a start line and eight threads. What do the runs show?",
   "options": ["The ledger is thread-safe on this laptop and on each other computer",
               "The JIT compiler removed the race from the hot loop",
               "The ledger is thread-safe for eight threads or fewer",
               "These runs found no failure, and that is not a proof"],
   "answer": 3,
   "why": "A stress test can show that a race exists. It cannot show that no race exists. The proof is the argument for each rule: which lock guards which field, and why the rule holds in the critical section."},
  {"q": "Which change to the ledger breaks rule 3, \"a transfer is complete or absent\"?",
   "options": ["A debit in one locked block, and the credit in a second locked block",
               "The lock of `to` first, each time that `to` has the lower id",
               "A `synchronized` block in place of each `ReentrantLock`, in the same order",
               "A Kotlin data class with `val` properties in place of the Java record"],
   "answer": 0,
   "why": "Between the two blocks, a thread that locks the two accounts sees the money in no account. An exception at that point loses the money. The three other changes keep the debit and the credit in one critical section."}
 ],
 "flashcards": [
  {"front": "What are the three rules of the ledger?", "back": "The sum of all balances does not change. No balance is below zero. A transfer is complete or absent: no thread sees the debit without the credit."},
  {"front": "Why is the balance check in the same locks as the debit?", "back": "A check before the locks is check-then-act. A second transfer can spend the money in the gap, and the balance goes below zero."},
  {"front": "What stops a deadlock between `transfer(A, B)` and `transfer(B, A)`?", "back": "One lock order for all code: take the lock of the account with the lower id first, in each direction."},
  {"front": "How do you lock three or more accounts for one operation?", "back": "Sort the accounts by id, lock them in that order, and release them in the opposite order. Call `distinct()` first if one account can come two times."},
  {"front": "What does the compact constructor of a record give a `Transfer`?", "back": "Checks that run before the fields get their values. A `Transfer` that exists is valid, and its `final` fields do not change."},
  {"front": "A stress test checks only the final state. What can it miss?", "back": "A rule that breaks and then heals, such as an account that goes below zero before a later credit. Check each rule at the place where it can break."},
  {"front": "Is a lock for each account faster than one lock for the ledger?", "back": "Only with long work in the locks. On the test Mac, short work took 59 ms with account locks and 14 ms with one lock."}
 ],
 "terms": [
  {"term": "Ledger", "plain": "The book of a bank: its accounts, and each transfer of money between them. In the lab, the class that holds the accounts and applies transfers."},
  {"term": "Invariant", "plain": "A rule about the data that is true at each moment when a second thread can look."},
  {"term": "Critical section", "plain": "The code that a thread runs with a lock. One thread at a time is in it."},
  {"term": "Lock order", "plain": "One rule, such as \"the lower account id first\", that all code follows when it takes more than one lock."},
  {"term": "Compact constructor", "plain": "A record constructor with no parameter list. It runs before the fields get their values, so it can check them."},
  {"term": "Stress test", "plain": "A test that starts many threads at the same moment, runs many operations, and then checks the rules."},
  {"term": "Overdraft", "plain": "A debit that takes a balance below zero. In this ledger it is a bug, so `debit` refuses it."}
 ],
 "explain_back": {
  "prompt": "A reviewer reads your `apply` and says: \"Why two locks and a lock order? Put one lock on the full ledger.\" Say what one lock gives, what it costs, and where the balance check goes in each design.",
  "answer": "One lock for the ledger is correct: it keeps all three rules, and it has no order that a programmer can get wrong. Its cost is that one transfer runs at a time. On the test Mac, that was still the faster design for short work: 14 ms against 59 ms for 400,000 transfers. A lock for each account was faster only with long work in the locks, 267 ms against 503 ms, and it needs the rule \"the lower id first\". In each design, the balance check stays in the same locks as the debit."
 },
 "deeper": {
  "minutes": 8,
  "body": f"""One account can work with no lock. The lesson on atomics gives the tool: a compare-and-set loop. The check is a part of the loop:

{pair('''boolean debit(AtomicLong balance, long cents) {
    while (true) {
        long current = balance.get();
        if (current < cents) return false;                   // the check is in the loop
        if (balance.compareAndSet(current, current - cents)) return true;
    }
}''', '''fun debit(balance: AtomicLong, cents: Long): Boolean {
    while (true) {
        val current = balance.get()
        if (current < cents) return false                    // the check is in the loop
        if (balance.compareAndSet(current, current - cents)) return true
    }
}''')}

A transfer changes two accounts, and two compare-and-set calls in sequence are not one step. Between the calls, the money is in no account, and that breaks rule 3. So a transfer keeps its two locks.

A ledger in a database uses the same ideas with other tools. The [PostgreSQL manual](https://www.postgresql.org/docs/current/explicit-locking.html) describes row locks and deadlocks between transactions, and it advises one consistent lock order. A [CHECK constraint](https://www.postgresql.org/docs/current/ddl-constraints.html) on the balance column is rule 2 in the table."""
 },
 "sources": [
  {"title": "ReentrantLock (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/concurrent/locks/ReentrantLock.html"},
  {"title": "Java Language Specification, section 8.10: Record classes", "url": "https://docs.oracle.com/javase/specs/jls/se25/html/jls-8.html#jls-8.10"},
  {"title": "CountDownLatch (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/concurrent/CountDownLatch.html"},
  {"title": "PostgreSQL manual: Explicit Locking (row locks, deadlocks)", "url": "https://www.postgresql.org/docs/current/explicit-locking.html"},
  {"title": "PostgreSQL manual: Constraints", "url": "https://www.postgresql.org/docs/current/ddl-constraints.html"}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/cap101_stage.py)
from cap101_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/cap1-01.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
