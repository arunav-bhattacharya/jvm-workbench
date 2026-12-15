"""Lesson jmm-03, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/jmm03.py

Each number in this lesson comes from a run on the test Mac (Apple M2 Max, 12 cores, macOS 27.0.1,
OpenJDK 25.0.5), or from a source that the text links. The runs are listed in brief/retrofit/jmm-03.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, figure

lab = "labs/jmm/src"
P = "java/workbench/jmm/l03"
K = "kotlin/workbench/jmm/l03"
read = lambda p: (ROOT / p).read_text()
demo = lambda name: f"./gradlew :jmm:demo -Pmain=workbench.jmm.l03.{name}"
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
API = "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/concurrent/atomic"
JCS = "https://github.com/openjdk/jcstress/blob/master/jcstress-samples/src/main/java/org/openjdk/jcstress/samples/jmm"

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
S0 = f"""Make each field of a protocol between two threads `volatile`, and not only one of them. A `volatile` field gives three promises, and each promise holds only for the accesses that use such a field.

The three promises:

- Visibility. A read of a `volatile` field sees the last write of that field. The JIT compiler cannot keep the value in a register.
- Order. Each plain write before a `volatile` write is visible after a read that sees that write. This is the order "data first, flag last".
- One sequence. All `volatile` reads and writes of a program are in one sequence, and each thread agrees with it. The [Java Language Specification]({JLS}#jls-17.4.4) calls it the synchronization order.

The third promise forbids the result of the store-buffer test. In that test, thread A runs `x = 1; r1 = y;`, and thread B runs `y = 1; r2 = x;`. With plain fields, the two threads can each read 0. With two `volatile` fields, the four actions are in one sequence. The read that is last in the sequence comes after the write of the other thread, so it gives 1.

`HalfVolatileDemo` runs this test three ways: no `volatile` field, only `x` as `volatile`, and the two fields as `volatile`. One launch on the test Mac printed:

```text
run 1: both read 0 in  plain: 144,110   only x volatile:  17,068   both volatile: 0
run 2: both read 0 in  plain:  14,227   only x volatile:   8,148   both volatile: 0
run 3: both read 0 in  plain:  20,942   only x volatile:   6,592   both volatile: 0
```

Three launches gave nine runs. With only `x` as `volatile`, the count was 5,565 to 17,068 of 524,288. In one run, it was larger than the count with plain fields.

Why does one `volatile` field not help? The field `y` is plain, so its write and its read are still a data race. Only with the two fields as `volatile` was the count 0, in each of the nine runs.

Next action: run the box below, and compare the three columns."""

rows0 = [("No volatile field", 144110, "144,110", "sky"), ("Only x volatile", 17068, "17,068", "sky"),
         ("x and y volatile", 0, "0", "mint")]
aria0 = ("Bars: the number of trials of 524,288 in which the two threads each read 0. With no volatile field: 144,110. "
         "With only x volatile: 17,068. With x and y volatile: 0.")
FIG0 = figure("With only x volatile, the two threads each read 0 in 17,068 trials, and with two volatile fields in none",
              "The number of trials of 524,288 in which the two threads each read 0, for run 1 of one launch of `HalfVolatileDemo`.",
              bars(rows0, 150000, aria0, accent=1), bars(rows0, 150000, aria0, accent=1, wide=False),
              "One run on the test Mac. In nine runs, the count with only `x` volatile was 5,565 to 17,068, and with plain fields 5,558 to 145,859.")

# ------------------------------------------------------------------ part 2
C1A = pair('''private volatile int visitors;

void onVisitor() {
    visitors++;   // a read, an add and a write
}''', '''@Volatile private var visitors = 0

fun onVisitor() {
    visitors++    // a read, an add and a write
}''')
C1B = pair('''private final AtomicInteger visitors = new AtomicInteger();

void onVisitor() {
    visitors.incrementAndGet();   // the read, the add and the write as one step
}''', '''private val visitors = AtomicInteger()

fun onVisitor() {
    visitors.incrementAndGet()    // the read, the add and the write as one step
}''')

S1 = f"""Do not count with `++` on a `volatile` field. `visitors++` is three steps: a read, an add and a write. `volatile` makes each step visible, and it does not join the steps.

A museum counts its visitors, with one thread for each of its four gates:

{C1A}

The smallest case that fails has two threads, with the count at 41:

1. The thread of gate 1 reads `visitors`: 41.
2. The thread of gate 2 reads `visitors`: 41.
3. Gate 1 adds one and writes 42.
4. Gate 2 adds one and writes 42.

Two visitors came in, and the count went up by one. Each of the four accesses was a correct `volatile` read or write. This is a lost update, and no error reports it.

`VolatileCounterDemo` runs four threads, and each thread adds 1,000,000 to four counters. One launch on the test Mac printed:

```text
expected 4,000,000 each
plain 1,918,740   volatile 1,600,256   atomic 4,000,000   adder 4,000,000
```

In three launches, the `volatile` counter showed 1,345,540 to 1,600,256, and the plain counter showed 1,319,938 to 1,918,740. Each of the two lost more than half of the visitors. The plain counter was the higher one in one launch, and the `volatile` counter in two.

The fix is one step that reads and writes as a unit. An atomic operation is one that other threads see as not started or as complete:

{C1B}

The `AtomicInteger` showed exactly 4,000,000 in each launch, and so did the `LongAdder`. The [documentation of `LongAdder`]({API}/LongAdder.html) prefers it to an atomic class when many threads add to a sum for statistics.

Next action: run the box below, and write the four totals of each run."""

rows1 = [("plain int", 1918740, "1,918,740", "sky"), ("volatile int", 1600256, "1,600,256", "sky"),
         ("AtomicInteger", 4000000, "4,000,000", "mint"), ("LongAdder", 4000000, "4,000,000", "mint")]
aria1 = ("Bars: the total of four counters after four threads each added 1,000,000. The plain int: 1,918,740. The volatile int: "
         "1,600,256. The AtomicInteger: 4,000,000. The LongAdder: 4,000,000. The expected total is 4,000,000.")
FIG1 = figure("The volatile counter showed 1,600,256 of 4,000,000 visitors, and the two atomic counters showed all of them",
              "The total of each counter in one launch of `VolatileCounterDemo`. Four threads each added 1,000,000.",
              bars(rows1, 4000000, aria1, accent=1, ref=(4000000, "expected: 4,000,000")),
              bars(rows1, 4000000, aria1, accent=1, wide=False, ref=(4000000, "expected")),
              "One launch on the test Mac. In three launches, the `volatile` counter showed 1,345,540 to 1,600,256. Your totals will be different.")

# ------------------------------------------------------------------ part 3
C2 = pair('''volatile int status = SEAT_LEFT;
volatile int sold;

void sell() {
    if (status != SEAT_LEFT) return;   // check
    sold = sold + 1;                   // act
    status = FULL;
}''', '''@Volatile var status = SEAT_LEFT
@Volatile var sold = 0

fun sell() {
    if (status != SEAT_LEFT) return   // check
    sold = sold + 1                   // act
    status = FULL
}''')

S2 = f"""Do the check and the write under one lock when a decision uses a value that the thread read. `volatile` on each field does not help.

A tour of the museum has one seat left. The sale code checks the status, adds one to `sold`, and then sets the status to full:

{C2}

Two threads can each pass the check before either of them sets `FULL`. This fault has the name check-then-act: the code tests a condition, and then it acts as if the condition still holds. The simulator below lets you run the two threads line by line.

`LastSeatDemo` runs this sale on 524,288 tours, with two threads for each tour. One launch on the test Mac printed:

```text
run 1: the last seat sold two times in  31,817 tours with volatile fields, 0 with a lock (of 524,288)
run 2: the last seat sold two times in  17,221 tours with volatile fields, 0 with a lock (of 524,288)
run 3: the last seat sold two times in  24,005 tours with volatile fields, 0 with a lock (of 524,288)
```

Three launches gave nine runs. The tours with `volatile` fields sold the last seat two times in 15,670 to 32,880 tours. The tours with a `synchronized` sale sold it two times in none.

The same fault is in each statement that reads a `volatile` field and then writes it:

- `if (balance >= amount) balance -= amount;`
- `max = Math.max(max, x);`
- `if (state == OPEN) state = CLOSED;`

A test for this lesson ran the `max` line on two threads, with the values 5 and 9, on one `volatile` field. The field lost the 9 in 28 to 349 trials of 524,288.

Next action: sell the seat two times in the simulator, and then run the box below."""

SIM = {'title': 'The last seat on the tour, with every field volatile', 'intro': 'Both fields are volatile. status 1 means one seat is left and 2 means the tour is full. You are the scheduler: click a thread to run its next line. Can you sell the last seat twice?', 'vars': {'status': 1, 'sold': 0}, 'threads': [{'name': 'T1', 'steps': [{'op': 'check', 'var': 'status', 'eq': 1, 'code': 'if (status != SEAT_LEFT) return false;'}, {'op': 'read', 'var': 'sold', 'reg': 'r', 'code': 'int r = sold;'}, {'op': 'add', 'reg': 'r', 'n': 1, 'code': 'r = r + 1;'}, {'op': 'write', 'var': 'sold', 'reg': 'r', 'code': 'sold = r;'}, {'op': 'set', 'var': 'status', 'n': 2, 'code': 'status = FULL;'}]}, {'name': 'T2', 'steps': [{'op': 'check', 'var': 'status', 'eq': 1, 'code': 'if (status != SEAT_LEFT) return false;'}, {'op': 'read', 'var': 'sold', 'reg': 'r', 'code': 'int r = sold;'}, {'op': 'add', 'reg': 'r', 'n': 1, 'code': 'r = r + 1;'}, {'op': 'write', 'var': 'sold', 'reg': 'r', 'code': 'sold = r;'}, {'op': 'set', 'var': 'status', 'n': 2, 'code': 'status = FULL;'}]}], 'goal': {'var': 'sold', 'eq': 2, 'say': 'Both threads passed the check before either set FULL: two tickets for one seat. Every read and write was volatile and visible at once. The check and the act were still two steps.'}}
SIM["title"] = "The last seat of the tour, with each field volatile"
SIM["intro"] = ("The two fields are volatile. Status 1 means that one seat is left, and status 2 means that the tour is full. "
                "You are the scheduler: click a thread to run its next line. Can you sell the last seat two times?")
SIM["goal"]["say"] = ("The two threads passed the check before either of them set FULL: two tickets for one seat. "
                      "Each read and each write was a volatile access. The check and the write were still two steps.")

# ------------------------------------------------------------------ part 4
C3 = pair('''private volatile long balance;

public long balance() { return balance; }                          // a reader: one volatile read
public synchronized void apply(long delta) { balance += delta; }   // a writer: the lock makes += safe''', '''@Volatile private var balance = 0L

fun balance(): Long = balance                                 // a reader: one volatile read
@Synchronized fun apply(delta: Long) { balance += delta }     // a writer: the lock makes += safe''')

S3 = f"""Use `volatile` alone only when these three conditions are true:

- One thread writes the field, or no write uses the old value.
- No rule joins the field to a second field.
- A reader needs the last value and nothing more.

Many fields pass this test: a stop flag, a status that one thread moves forward, the time of the last heartbeat. A reference to an immutable object also passes, when one thread replaces the full object.

If a field fails the test, the figure shows the tool. One variable with many writers needs an atomic class. Two fields with one rule need a lock around each read and each write of the two.

One mix of two tools is useful when writes are rare and reads are frequent. Make the write method `synchronized`, and keep the field `volatile`:

{C3}

The lock keeps the writers apart, so `+=` is safe. A reader does one `volatile` read, and it waits for no lock.

A test for this lesson ran this class with four threads, and each thread called `apply(1)` 1,000,000 times. The balance was 4,000,000 in each of three runs.

Next action: do the box below, and select a tool for each of four fields."""

M3 = ("Table with four rows. A field with one writer, where readers want the last value: volatile. One variable with many "
      "writers: AtomicInteger or LongAdder. Two or more fields with one rule: a lock. An immutable object that one thread "
      "replaces as a whole: a volatile reference.")
FIG3 = figure("volatile is enough for a field with one writer, and the other cases need an atomic class or a lock",
              "Four forms of a field that threads share, and the lightest tool that is correct for each form.",
              table([("One writer, readers want the last value", "volatile", None, "acc"),
                     ("Many writers, one variable", "AtomicInteger, LongAdder", None, "mint"),
                     ("Two or more fields, one rule", "a lock", None, "mint"),
                     ("An immutable object, replaced whole", "volatile reference", None, "mint")], True, M3,
                    ("The field", "The tool"), 360, 240),
              table([("One writer", "volatile", None, "acc"), ("Many writers", "atomic class", None, "mint"),
                     ("Rule on two fields", "a lock", None, "mint"), ("Immutable object", "volatile", None, "mint")], False, M3,
                    ("The field", "The tool"), 175, 145),
              "A lock is around each read and each write of the fields that the rule joins.")

# ------------------------------------------------------------------ part 5
C4 = pair('''private volatile List<Tour> tours = List.of();   // volatile covers the reference only

void replaceTours(List<Tour> fresh) {
    tours = List.copyOf(fresh);                  // one volatile write of a list that nobody can change
}''', '''@Volatile private var tours: List<Tour> = emptyList()   // @Volatile covers the reference only

fun replaceTours(fresh: List<Tour>) {
    tours = fresh.toList()                               // one write of a copy that no other code holds
}''')

S4 = f"""Replace the full object when the field is a `volatile` reference. A change inside the object is not a `volatile` write.

`volatile` covers one variable: the field. For a reference, that variable holds only the address of the object. So `tours.add(t)` on a `volatile List<Tour> tours` does a `volatile` read of the field, and then plain writes inside the list. No link reaches a reader, and nothing protects the list from two writers.

An array is the same. With `volatile boolean[] open`, the field is `volatile`, and each element is plain. In `VolatileArrayDemo`, a gate thread loops until `open[0]` is true, and `main` sets that element after 1 second. On the test Mac, each of three runs ended with:

```text
gate thread still waiting 3 s later? true
```

With an `AtomicIntegerArray`, each element acts as a `volatile` field. The gate thread saw the write and stopped, in three runs of three.

The jcstress sample [AdvancedJMM_05_MisplacedVolatile]({JCS}/advanced/AdvancedJMM_05_MisplacedVolatile.java) has the same fault with an object. A `volatile` field holds a holder, and the writer puts a new object into a plain field of the holder. On a 64-bit ARM computer, a reader got the field of the new object as 0 in 553 of about 478 million samples.

Two fixes are correct:

- Build a new immutable object, and publish it with one write of the `volatile` field.
- Use a class that makes each element safe: an `AtomicIntegerArray`, an `AtomicLongArray` or a `ConcurrentHashMap`.

The first fix for the list of tours:

{C4}

Next action: run the box below, and then run it with the atomic array."""

def behind(wide):
    label = ("Structure: the field open is a volatile reference. An arrow goes from the field to the array object. "
             "The array object has four elements, and each element is plain.")
    if wide:
        s = Svg(700, 100, label)
        s.text(140, 16, "the field", "cap mute")
        s.card(40, 30, 200, 46, "open", "acc", sub="volatile: the reference")
        s.line(240, 53, 293, 53, "ln", head=True)
        s.text(475, 16, "the array object", "cap mute")
        for i in range(4):
            s.card(300 + i * 90, 30, 80, 46, f"open[{i}]", "stone", sub="plain")
        return s.svg()
    s = Svg(340, 160, label)
    s.card(70, 10, 200, 46, "open", "acc", sub="volatile: the reference")
    s.line(170, 56, 170, 74, "ln", head=True)
    s.text(170, 94, "the array object", "cap sm mute")
    for i in range(4):
        s.card(35 + i * 70, 104, 60, 46, f"[{i}]", "stone", sub="plain")
    return s.svg()

FIG4 = figure("The field is volatile, and the four elements behind it are plain",
              "The field `open` of `VolatileArrayDemo` and the array that it refers to.",
              behind(True), behind(False),
              "On the test Mac, the gate thread still waited 3 seconds after the write of `open[0]`, in three runs of three.")

# ------------------------------------------------------------------ the record
L = {
 "id": "jmm-03",
 "format": 2,
 "title": "volatile: what it gives you and what it doesn't",
 "minutes": 60,
 "goal": "By the end, you can say what a `volatile` field promises and what it does not promise. You can select `volatile`, an atomic class or a lock for each field that threads share.",
 "before": [
  {"id": "jmm-01", "idea": "A loop that reads a plain field can get the old value in each pass, and `volatile` fixes that."},
  {"id": "jmm-02", "idea": "A write of a `volatile` field happens-before each later read of the same field."},
  {"id": "conc-03", "idea": "`count++` is a read, an add and a write, and two threads can lose an update between those steps."}
 ],
 "warmup": {
  "q": "A museum counts its visitors in `private volatile int visitors;`. Four threads, one for each gate, each run `visitors++` 1,000,000 times. What does `visitors` hold at the end?",
  "options": ["Exactly 4,000,000, because each read and each write of a `volatile` field goes to memory", "Less than 4,000,000", "More than 4,000,000, because two threads can count one visitor two times", "Nothing: `++` on a `volatile` field does not compile"],
  "answer": 1,
  "why": "On the test Mac, the counter showed 1,345,540 to 1,600,256 in three launches. `visitors++` is a read, an add and a write. Two threads can read the same count, and then each of them writes that count plus one. `volatile` makes each step visible, and it does not make three steps one."
 },
 "sections": [
  {"h": "volatile gives three promises, and the two threads must both use it", "body": S0, "figure": FIG0,
   "refs": [{"title": "Java Language Specification, section 17.4.4: Synchronization Order", "url": JLS + "#jls-17.4.4", "kind": "docs"}],
   "try": {"title": "Make only one field volatile", "minutes": 4,
    "steps": ["Read `HalfVolatileDemo`, and find the three classes: `Plain`, `XOnly` and `Both`.",
              "Write your guess for the middle column: does one `volatile` field make the count 0?",
              "Run the command of the box two times from the `labs` folder, and compare the three columns."],
    "code": jv("HalfVolatileDemo"),
    "expect": "The column `both volatile` is 0 in each run. The column `only x volatile` is not 0: on the test Mac, it was 5,565 to 17,068 of 524,288 in nine runs. The column `plain` changes much from run to run. On the test Mac, it was 5,558 to 145,859."}},
  {"h": "count++ on a volatile field is still three steps", "body": S1, "figure": FIG1,
   "refs": [{"title": "LongAdder (Java SE 25 API)", "url": API + "/LongAdder.html", "kind": "docs"}],
   "try": {"title": "Count the visitors four ways", "minutes": 4,
    "steps": ["Read `VolatileCounterDemo`, and write which of the four counters you expect to get to 4,000,000.",
              "Run the command of the box two times from the `labs` folder.",
              "Compare the plain counter with the `volatile` counter in each run."],
    "code": jv("VolatileCounterDemo"),
    "expect": "The atomic counter and the adder print exactly 4,000,000 in each run. The plain counter and the `volatile` counter are too low. On the test Mac, the two counters showed 1.3 to 1.9 million in three launches. The `volatile` counter was not more correct than the plain one."}},
  {"h": "A check and then a write is also two steps", "body": S2, "sim": SIM,
   "try": {"title": "Sell the last seat two times", "minutes": 4,
    "steps": ["In the simulator above, click T1 one time, and then T2 one time. Then run T1 to its end, and then T2.",
              "Read `LastSeatDemo`, and compare `VolatileTour.sell()` with `LockedTour.sell()`.",
              "Run the command of the box from the `labs` folder, and read the two counts of each run."],
    "code": jv("LastSeatDemo"),
    "expect": "In the simulator, `sold` ends at 2: the two threads passed the check before either of them set the status. The demo prints a count for the `volatile` fields that is not 0. On the test Mac, it was 15,670 to 32,880 of 524,288 in nine runs. The count with a lock is 0 in each run."}},
  {"h": "When volatile is enough, and when you need an atomic class or a lock", "body": S3, "figure": FIG3,
   "try": {"title": "Select volatile, an atomic class or a lock for four fields", "minutes": 3,
    "steps": ["Field 1: `boolean closedForCleaning`. One manager thread sets it, and each gate thread reads it.",
              "Field 2: `int insideNow`. The gate threads add one for each entry, and they subtract one for each exit.",
              "Field 3: `long dailyLimitCents` and `long spentTodayCents`. The code checks the two together before each payment.",
              "Field 4: `Map<String, Long> prices`. One thread replaces it each minute with a new map that nobody changes."],
    "expect": "Field 1: `volatile`, because it has one writer, and the new value does not use the old value. Field 2: an atomic class, because many writers do a read and then a write. Field 3: a lock, because one rule joins the two fields. Field 4: a `volatile` reference to a copy from `Map.copyOf`."}},
  {"h": "A volatile reference covers the reference, and not the object behind it", "body": S4, "figure": FIG4,
   "refs": [{"title": "jcstress sample AdvancedJMM_05_MisplacedVolatile", "url": JCS + "/advanced/AdvancedJMM_05_MisplacedVolatile.java", "kind": "read"}],
   "try": {"title": "Wait for one element of a volatile array", "minutes": 4,
    "steps": ["Read `VolatileArrayDemo`, and write your guess: does the gate thread see the write of `open[0]`?",
              "Run the command of the box from the `labs` folder.",
              "Add `-Pargs=atomic` to the command, and run it again. Now the gate thread reads an `AtomicIntegerArray`."],
    "code": jv("VolatileArrayDemo"),
    "expect": "The first run ends with `gate thread still waiting 3 s later? true`. With `-Pargs=atomic`, the gate thread prints the number of its spins, and the last line ends with `false`. On the test Mac, three runs of each case gave these results."}}
 ],
 "analogy": "A museum has a sign on its front door, OPEN or CLOSED, and a board with the number of visitors. The sign is a `volatile` field: each guard reads the sign itself, and never a note in a pocket. One guard turns the sign, and the new text does not use the old text, so the sign is always right. At the board, a guard reads the number, adds one and writes the result, and a second guard can read the same number in between. The fix is a clicker on the board: one press reads, adds and writes as one move, as `incrementAndGet()` does. The picture breaks at one point: a real guard sees a second guard at the board and waits, and a thread sees nothing.",
 "in_your_world": "A backend service has many fields that fit `volatile`. Examples are a feature flag, a reference to the configuration that a refresh thread replaces, and the time of the last health check. The usual fault is a counter. A singleton service with `private volatile long requests;` and `requests++` in each request thread loses counts under load, and a test with one thread does not show it. In a code review, search for `++`, `+=` and `-=` on a `volatile` field. Search also for a `volatile` field that holds a `HashMap` or an `ArrayList`, with a `put` or an `add` call on it.",
 "mistake": "The usual mistake is the quick fix: `volatile` on each field of a class that has a race. `PaymentSession` in the lab shows the result. With no `volatile`, four tests of five failed on the test Mac. With `volatile` on each of the five fields, the two tests of the waiting threads passed, and two tests still failed. The counter of attempts showed 296,361 and 366,939 of 1,600,000 in two runs, and the rule for the money broke. The fix is one question for each field: who writes it, and does the write use a value that the thread read?",
 "compare": {
  "title": "A volatile reference to a snapshot in Java and in Kotlin",
  "java": {"title": "PriceBoard.java", "src": 'public class PriceBoard {\n    // replaced whole, never changed: one volatile read gives a consistent snapshot\n    private volatile Map<String, Long> prices = Map.of();\n\n    // one refresher thread\n    public void refresh(Map<String, Long> fresh) {\n        prices = Map.copyOf(fresh);   // build first, then publish with one volatile write\n    }\n\n    // many till threads\n    public Long priceOf(String item) {\n        return prices.get(item);\n    }\n}'},
  "kotlin": {"title": "PriceBoard.kt", "src": 'class PriceBoard {\n    // replaced whole, never changed: one volatile read gives a consistent snapshot\n    @Volatile\n    private var prices: Map<String, Long> = emptyMap()\n\n    // one refresher thread\n    fun refresh(fresh: Map<String, Long>) {\n        prices = fresh.toMap()   // a private copy, then publish with one volatile write\n    }\n\n    // many till threads\n    fun priceOf(item: String): Long? = prices[item]\n}'},
  "note": "The two classes build a new map and publish it with one `volatile` write, and no code changes the map after that. The difference is the copy. `Map.copyOf` of Java returns a map that no code can change. The `Map` type of Kotlin is a read-only view, so the safety comes from `toMap()`, which makes a new map that no other code holds. In Kotlin, `@Volatile` on a `var` property makes its backing field `volatile`. On the test Mac, the Kotlin twins of the four demos showed the same faults and the same fixes as the Java demos."
 },
 "worked": {
  "title": "Select the tools for a circuit breaker",
  "steps": [
   {"say": "A program calls a slow web service through a circuit breaker. After 5 failures in sequence, the breaker stops the calls, and 30 seconds later it lets them through again. Request threads call `onFailure` and `onSuccess`, and they call `allowRequest` before each call. Before you read the next step, answer two questions for each of the two `volatile` fields. Who writes it? Does the write use a value that the thread read?",
    "code": 'class ServiceBreaker {\n    private volatile int consecutiveFailures;   // written by request threads\n    private volatile long openedAtMillis;       // 0 means closed: calls go through\n\n    void onFailure(long now) {\n        consecutiveFailures++;                                             // 1. read-modify-write\n        if (consecutiveFailures >= 5 && openedAtMillis == 0) openedAtMillis = now;   // 2. check-then-act\n    }\n\n    void onSuccess() { consecutiveFailures = 0; }\n\n    boolean allowRequest(long now) {\n        long opened = openedAtMillis;\n        return opened == 0 || now - opened > 30_000;\n    }\n}', "lang": "java",
    "alt_lang": "kotlin", "alt_code": 'class ServiceBreaker {\n    @Volatile private var consecutiveFailures = 0   // written by request threads\n    @Volatile private var openedAtMillis = 0L       // 0 means closed: calls go through\n\n    fun onFailure(now: Long) {\n        consecutiveFailures++                                                  // 1. read-modify-write\n        if (consecutiveFailures >= 5 && openedAtMillis == 0L) openedAtMillis = now   // 2. check-then-act\n    }\n\n    fun onSuccess() { consecutiveFailures = 0 }\n\n    fun allowRequest(now: Long): Boolean {\n        val opened = openedAtMillis\n        return opened == 0L || now - opened > 30_000\n    }\n}'},
   {"say": "`consecutiveFailures` has many writers, and `++` uses a read. So the counter loses updates, and the breaker opens late. The second line of `onFailure` reads the counter again, and then it checks and writes `openedAtMillis`. Two threads can each see 5, and each of them sets the time. For `allowRequest`, `openedAtMillis` is correct as a `volatile` field: that method needs one value and nothing more.", "code": "", "lang": ""},
   {"say": "Make the counter an `AtomicInteger`, and decide with the value that `incrementAndGet()` returns. Each call returns a different number, so only one thread gets exactly 5 in one sequence of failures. Only that thread opens the breaker.",
    "code": 'class ServiceBreaker {\n    private final AtomicInteger consecutiveFailures = new AtomicInteger();   // 1. many writers: atomic\n    private volatile long openedAtMillis;                                    // 2. readers need one value: volatile\n\n    void onFailure(long now) {\n        int n = consecutiveFailures.incrementAndGet();   // 3. one atomic step, and keep the result\n        if (n == 5) openedAtMillis = now;                // 4. only one thread sees n == 5\n    }\n\n    void onSuccess() { consecutiveFailures.set(0); }\n\n    boolean allowRequest(long now) {\n        long opened = openedAtMillis;                    // 5. read the volatile once\n        return opened == 0 || now - opened > 30_000;\n    }\n}', "lang": "java",
    "alt_lang": "kotlin", "alt_code": 'class ServiceBreaker {\n    private val consecutiveFailures = AtomicInteger()   // 1. many writers: atomic\n    @Volatile private var openedAtMillis = 0L           // 2. readers need one value: @Volatile\n\n    fun onFailure(now: Long) {\n        val n = consecutiveFailures.incrementAndGet()   // 3. one atomic step, and keep the result\n        if (n == 5) openedAtMillis = now                // 4. only one thread sees n == 5\n    }\n\n    fun onSuccess() { consecutiveFailures.set(0) }\n\n    fun allowRequest(now: Long): Boolean {\n        val opened = openedAtMillis                     // 5. read the volatile once\n        return opened == 0L || now - opened > 30_000\n    }\n}'},
   {"say": "Two rules made this work. Use the value that the atomic call returns: a call of `incrementAndGet()` and then a call of `get()` brings the gap back. Read a `volatile` field into a local variable one time when the code uses it two times, as `allowRequest` does. If the breaker later gets a half-open state, two fields change together, and then the class needs a lock.", "code": "", "lang": ""}
  ]
 },
 "lab": {
  "title": "Select volatile, an atomic class or a lock for a card payment",
  "minutes": 15,
  "files": [f"{lab}/main/{P}/PaymentSession.java"],
  "run": "./gradlew :jmm:test --tests 'workbench.jmm.l03.*'",
  "steps": [
   "Read `PaymentSession`. It follows one card payment: the shop reserves the money, takes it (a capture), and can give some back (a refund). The comment above each field names its writers and its readers.",
   "Run the tests. On the test Mac, four tests of five failed, and the run took about 12 seconds.",
   "Put `volatile` on each of the five fields, and run the tests again. Two tests still fail. Write which two, and why.",
   "Select the tool for each field: `volatile`, an atomic class or a lock. Add a comment of one line that gives the reason.",
   "Keep each public signature. Run the tests until all five pass, and then run them two more times."
  ],
  "hints": [
   "`status` and `lastHeartbeatMillis` each have one writer, and the new value does not use the old value.",
   "`attempts++` is a read, an add and a write, with many writers. With an `AtomicInteger`, `attempts()` can still return an `int`.",
   "`tryRefund` reads `capturedCents`, and `tryCapture` writes it. Guard the two fields with one lock, and take that lock in the two getters also."
  ],
  "done_when": "All five tests in `PaymentSessionTest` pass in three runs in sequence, and each field has a comment with the reason for its tool."
 },
 "drill": {
  "title": "Write a gauge and a counter from memory",
  "minutes": 4,
  "prompt": "Close this page. Write two small classes. `PrinterQueueGauge`: one thread calls `update(long)` with the number of jobs in the queue, and display threads call `waiting()`. `RetryCounter`: many threads call `onRetry()`, and a statistics thread calls `retries()`. Use the lightest correct tool for each class, and give the reason in a comment. Then compare your code with the answer.",
  "answer": {"lang": "java", "src": '// one writer, readers need the latest value: volatile is enough\npublic final class PrinterQueueGauge {\n    private volatile long waiting;   // volatile also keeps the 64-bit write in one piece\n\n    public void update(long jobs) { waiting = jobs; }\n    public long waiting() { return waiting; }\n}\n\n// many writers doing read-modify-write: atomic (LongAdder if it is very busy)\npublic final class RetryCounter {\n    private final AtomicLong count = new AtomicLong();\n\n    public void onRetry() { count.incrementAndGet(); }\n    public long retries() { return count.get(); }\n}',
   "alt": {"lang": "kotlin", "src": '// one writer, readers need the latest value: @Volatile is enough\nclass PrinterQueueGauge {\n    @Volatile private var current = 0L   // also keeps the 64-bit write in one piece\n\n    fun update(jobs: Long) { current = jobs }\n    fun waiting(): Long = current\n}\n\n// many writers doing read-modify-write: atomic (LongAdder if it is very busy)\nclass RetryCounter {\n    private val count = AtomicLong()\n\n    fun onRetry() { count.incrementAndGet() }\n    fun retries(): Long = count.get()\n}'}}
 },
 "recap": [
  "`volatile` gives three promises: a read sees the last write, the writes before it are visible also, and all `volatile` accesses are in one sequence.",
  "The promises hold only for the accesses that use a `volatile` field. One `volatile` field does not fix a protocol with two fields.",
  "`volatile` does not join a read and a write. `count++`, check-then-act and `max = Math.max(max, x)` still lose updates.",
  "Use `volatile` for a field with one writer. Use an atomic class for one variable with many writers, and a lock for a rule on two or more fields.",
  "A `volatile` reference or array covers only the reference. Replace the full object, or use a class that makes each element safe."
 ],
 "quiz": [
  {"q": "Many threads run `balance += amount` on a `volatile long balance`. What can go wrong?",
   "options": ["Two threads read the same balance, and one amount is lost", "Nothing: `volatile` makes the full statement one atomic step", "A reader gets one half of the old value and one half of the new value", "A reader does not see the new balance, also seconds after the write"],
   "answer": 0,
   "why": "`+=` is a read, an add and a write. `volatile` makes each step visible, and it leaves the gap between the steps. On the test Mac, a `volatile` counter with four writers showed 1,345,540 to 1,600,256 of 4,000,000."},
  {"q": "Which of these fields is correct with `volatile` alone?",
   "options": ["A counter of visitors that each gate thread increments", "A reference to an immutable `PriceList` that one thread replaces", "`limit` and `spent`, which the code checks together before each card payment", "A `volatile ArrayList<Tour>` to which many threads add tours"],
   "answer": 1,
   "why": "The reference has one writer, the writer replaces the full object, and a reader needs only the last reference. The counter needs an atomic class, and the pair of fields needs a lock. The `volatile` list covers only the reference, and `ArrayList.add` from many threads is a race."},
  {"q": "In `HalfVolatileDemo`, only `x` is `volatile`. Why can the two threads still each read 0?",
   "options": ["The `volatile` write of `x` is lost in some trials", "`volatile` gives its promises only for two fields of two different objects", "`y` is plain, so its write and its read are still a data race", "The two threads of the demo run different trials at the same time"],
   "answer": 2,
   "why": "The one sequence of all `volatile` accesses forbids the result only when the four accesses are all in it. The write and the read of the plain `y` are not. On the test Mac, the count with only `x` as `volatile` was 5,565 to 17,068 of 524,288."},
  {"q": "A class has `private volatile long[] balances`. Thread A runs `balances[3] = 500`. Later, thread B reads `balances[3]`. What is thread B sure to read?",
   "options": ["500, because the array is `volatile`", "500, after thread A returns from the method that wrote it", "500 or 0, and each later read gives the same value as the first read", "Nothing is sure: only the reference is `volatile`"],
   "answer": 3,
   "why": "A write of an element of a `volatile` array is a plain write, so nothing links it to the read of thread B. On the test Mac, a thread that waited for such an element still waited 3 seconds after the write. Use an `AtomicLongArray`."},
  {"q": "T1 sets a plain field `fee = 25`, and then the `volatile` field `ready = true`. T2 reads `ready`, gets `true`, and then reads `fee`. Why is T2 sure to read 25?",
   "options": ["Because `fee` is an `int`, and a write of an `int` is atomic", "The links chain: program order, the `volatile` write and read, program order", "Because a `volatile` write empties each cache of each processor core into the memory", "It is not sure: T2 can read 0"],
   "answer": 1,
   "why": "The write of `fee` is before the `volatile` write in the program order of T1. The read of `fee` is after the `volatile` read in the program order of T2. The three steps chain, so the write of `fee` happens-before its read.",
   "from": "jmm-02"}
 ],
 "flashcards": [
  {"front": "What does a `volatile` field promise?", "back": "A read sees the last write. The plain writes before a `volatile` write are visible after its read. All `volatile` accesses are in one sequence."},
  {"front": "Is `count++` on a `volatile int` atomic?", "back": "No. It is a read, an add and a write. Use `AtomicInteger.incrementAndGet()` or a `LongAdder`."},
  {"front": "When is `volatile` alone enough for a field?", "back": "When one thread writes it, or no write uses the old value, and no rule joins it to a second field."},
  {"front": "Two fields change together under one rule. Which tool?", "back": "A lock, around each read and each write of the two fields."},
  {"front": "`volatile List<Tour> tours;` Is `tours.add(t)` from two threads safe?", "back": "No. `volatile` covers only the reference. Replace the list with an immutable copy, or use a concurrent collection."},
  {"front": "Are the elements of a `volatile long[]` `volatile`?", "back": "No, only the reference to the array. Use an `AtomicLongArray`."},
  {"front": "Can a write of a plain `long` tear?", "back": "The specification lets a JVM write it as two halves of 32 bits. A `volatile long` is always atomic."}
 ],
 "terms": [
  {"term": "Visibility", "plain": "A read in one thread sees a write of a second thread."},
  {"term": "Atomic operation", "plain": "An operation that other threads see as not started or as complete, and never as half done."},
  {"term": "Read-modify-write", "plain": "The code reads a value, calculates a new value from it, and writes the result. `count++` is the usual example."},
  {"term": "Check-then-act", "plain": "The code tests a condition, and then it acts as if the condition still holds."},
  {"term": "Lost update", "plain": "Two threads read the same value, and each of them writes a result. The second write hides the first."},
  {"term": "Single writer", "plain": "A field that only one thread writes. `volatile` is enough for it."},
  {"term": "Torn read", "plain": "A read that gives one half of one value and one half of a second value. The specification permits it for a plain `long` or `double`."}
 ],
 "explain_back": {
  "prompt": "A friend asks: \"`volatile` makes each read and each write go to memory. Why does `retries++` on a `volatile int` still lose updates?\" Explain it, and say what you use in its place.",
  "answer": "`volatile` makes each read see the last write, and it makes each write visible. But `retries++` is three steps: a read, an add and a write. Two threads can each read 41 before either of them writes, and then each of them writes 42. Each access was a correct `volatile` access, and the fault is the gap between the read and the write. For one counter with many writers, I use `AtomicInteger.incrementAndGet()`, which does the three steps as one atomic step. If the update uses two fields, I use a lock."
 },
 "deeper": {
  "minutes": 8,
  "body": "Two more facts are useful after the rules are clear.\n\nThe first fact: a plain `long` or `double` can tear. The [Java Language Specification](" + JLS + "#jls-17.7) lets a JVM treat one write of such a value as two writes of 32 bits each. A reader can then get one half of each of two values. This is a torn read. The same section says that writes and reads of `volatile long` and `double` values are always atomic. It says the same for a reference.\n\nThe jcstress sample [BasicJMM_02_AccessAtomicity](" + JCS + "/basic/BasicJMM_02_AccessAtomicity.java) writes -1 to a plain `long` that holds 0. Its comment gives a result from a 32-bit x86 JVM: a reader got -4294967296 in 9,586,556 samples, and 4294967295 in 86,082 samples. With a `volatile` field, the reader got only 0 or -1. No run for this lesson used that sample.\n\nThe second fact: the classes of `java.util.concurrent.atomic` keep the promises of `volatile`. The documentation of `AtomicInteger.get()` gives its memory effects as those of a `volatile` read. So a change from a `volatile int` to an `AtomicInteger` loses no promise. It adds the methods that read and write as one step: `incrementAndGet`, `compareAndSet` and `updateAndGet`.\n\nOne limit of `LongAdder`: its documentation says that `sum()` is not an atomic snapshot. An add that runs during the call can be missing from the result."
 },
 "sources": [
  {"title": "Java Language Specification, chapter 17: Threads and Locks (17.4.4 and 17.7)", "url": JLS},
  {"title": "jcstress samples of OpenJDK: BasicJMM_02_AccessAtomicity and AdvancedJMM_05_MisplacedVolatile", "url": "https://github.com/openjdk/jcstress/tree/master/jcstress-samples/src/main/java/org/openjdk/jcstress/samples/jmm"},
  {"title": "java.util.concurrent.atomic package summary (Java SE 25 API)", "url": API + "/package-summary.html"},
  {"title": "LongAdder (Java SE 25 API)", "url": API + "/LongAdder.html"},
  {"title": "Kotlin API: @Volatile", "url": "https://kotlinlang.org/api/core/kotlin-stdlib/kotlin.concurrent/-volatile/"}
 ]
}
out = ROOT / "content/lessons/jmm-03.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
