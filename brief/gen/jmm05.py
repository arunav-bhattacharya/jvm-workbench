"""Lesson jmm-05, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/jmm05.py

Each number in this lesson comes from a run on the test Mac (Apple M2 Max, 12 cores, macOS 27.0.1,
OpenJDK 25.0.5), or from a source that the text links. The runs are listed in brief/retrofit/jmm-05.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, figure

lab = "labs/jmm/src"
P = "java/workbench/jmm/l05"
K = "kotlin/workbench/jmm/l05"
read = lambda p: (ROOT / p).read_text()
demo = lambda name: f"./gradlew :jmm:demo -Pmain=workbench.jmm.l05.{name}"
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

JLS12 = "https://docs.oracle.com/javase/specs/jls/se25/html/jls-12.html"
JLS8 = "https://docs.oracle.com/javase/specs/jls/se25/html/jls-8.html#jls-8.9"
S07 = "https://github.com/openjdk/jcstress/blob/master/jcstress-samples/src/main/java/org/openjdk/jcstress/samples/primitives/singletons/Singleton_07_BrokenNonVolatileDCL.java"
LAZYSRC = "https://github.com/JetBrains/kotlin/blob/master/libraries/stdlib/jvm/src/kotlin/util/LazyJVM.kt"
LAZYDOC = "https://kotlinlang.org/api/core/kotlin-stdlib/kotlin/-lazy-thread-safety-mode/"
GETORPUT = "https://kotlinlang.org/api/core/kotlin-stdlib/kotlin.collections/get-or-put.html"
CHM = "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/concurrent/ConcurrentHashMap.html#computeIfAbsent(K,java.util.function.Function)"
JEP531 = "https://openjdk.org/jeps/531"

# ------------------------------------------------------------------ part 1
C0 = pair('''private IssuerTable table;                // a plain field

IssuerTable get() {
    if (table == null) {                  // first check, with no lock
        synchronized (this) {
            if (table == null) {          // second check, under the lock
                table = new IssuerTable();
            }
        }
    }
    return table;
}''', '''private var table: IssuerTable? = null    // a plain property

fun get(): IssuerTable {
    if (table == null) {                  // first check, with no lock
        synchronized(this) {
            if (table == null) {          // second check, under the lock
                table = IssuerTable()
            }
        }
    }
    return table!!
}''')

S0 = f"""Do not write a double check on a plain field. A caller that takes no lock can get a table that is not `null` and is not complete.

Each card number starts with digits that name the bank of the card. A shop program keeps a table from those digits to the bank. To load the table takes time, so the program builds it at the first call. This is lazy initialization. Double-checked locking is one way to do it, with one check outside a lock and one check inside:

{C0}

The lock and the second check do their job: only one thread builds the table. The fault is in the first check. A caller that finds a table there takes no lock. So nothing links its read to the writes of the builder, and the code has a data race. The caller can see the write of the reference before a write of the constructor. It gets a half-built object, as in the lesson on safe publication.

`BrokenDclDemo` counts such tables. In each round, two threads ask 2,097,152 lazies for a table, and they ask each lazy at the same time. With only the C1 compiler, one launch on the test Mac printed:

```text
round 1: half-built tables  plain field:   402   volatile field: 0
round 2: half-built tables  plain field:    77   volatile field: 0
round 3: half-built tables  plain field:   236   volatile field: 0
round 4: half-built tables  plain field:    95   volatile field: 0
round 5: half-built tables  plain field:   194   volatile field: 0
each round: 2,097,152 tables, and two threads ask for each table at the same moment
one half-built table: rows=0 firstIssuer=Northwind Bank
```

Three launches with only C1 gave 77 to 492 half-built tables in a round. The default setting gave none in 15 rounds, and C2 alone gave none in 15 rounds. The data race is the same in each run. The compiler changes only how frequently the fault shows.

A second computer shows it also. The jcstress sample [Singleton_07]({S07}) of OpenJDK tests the same code on a 64-bit ARM computer. Its comment records about 2.33 billion samples, and 1,789,381 of them gave an object with no data. With a `final` data field, the sample records no such object.

Next action: give out a table with 0 rows in the simulator, and then run the box below."""

SIM = {
 "title": "A double check on a plain field gives T2 a table with 0 rows",
 "intro": ("T1 builds the card table under the lock. Its two writes are in an order that a second thread can see: "
           "the reference first, and the rows of the table second. T2 takes the path with no lock. "
           "You are the scheduler: click a thread to run its next line. Can T2 use a table with 0 rows?"),
 "vars": {"table": 0, "rows": 0, "seenRows": -1},
 "locks": ["lock"],
 "threads": [
  {"name": "T1", "steps": [
   {"op": "lock", "lock": "lock", "code": "synchronized (this) {"},
   {"op": "check", "var": "table", "eq": 0, "code": "if (table == null) {   // second check"},
   {"op": "set", "var": "table", "n": 1, "code": "table = t;   // T2 can see this write first"},
   {"op": "set", "var": "rows", "n": 3, "code": "t.rows = 3;   // the write of the constructor"},
   {"op": "unlock", "lock": "lock", "code": "}   // leave the lock"}]},
  {"name": "T2", "steps": [
   {"op": "check", "var": "table", "eq": 1, "code": "if (table != null) {   // first check, no lock"},
   {"op": "read", "var": "rows", "reg": "r", "code": "int rows = table.rows;"},
   {"op": "write", "var": "seenRows", "reg": "r", "code": "lookUp(rows);"}]}
 ],
 "goal": {"var": "seenRows", "eq": 0,
          "say": ("T2 used a table with 0 rows. It saw the reference, and it did not see the write of the constructor. "
                  "Its read on the path with no lock has no link to the writes of T1 under the lock. "
                  "A volatile field forbids this order.")}
}

# ------------------------------------------------------------------ part 2
C1 = pair('''private volatile Object table;

Object get() {
    Object t = table;                // 1. fast path: one volatile read, no lock
    if (t != null) return t;
    synchronized (this) {            // 2. slow path: one thread at a time
        t = table;                   // 3. second check: a thread before this one built the table
        if (t != null) return t;
        t = load();
        table = t;                   // 4. the volatile write publishes the complete table
        return t;
    }
}''', '''@Volatile private var table: Any? = null

fun get(): Any {
    val t = table                    // 1. fast path: one volatile read, no lock
    if (t != null) return t
    synchronized(this) {             // 2. slow path: one thread at a time
        val again = table            // 3. second check: a thread before this one built the table
        if (again != null) return again
        val fresh = load()
        table = fresh                // 4. the volatile write publishes the complete table
        return fresh
    }
}''')

S1 = f"""Make the field `volatile`, and keep the two checks. Then each caller gets the same table, and the table is complete.

{C1}

Each piece prevents one fault:

- The lock lets one thread at a time into the slow path.
- The second check stops a thread that waited for the lock. The winner built the table during that wait.
- `volatile` makes the link. The write of the field is the release, and the read on the fast path is the acquire. A caller that sees the reference also sees each write of the constructor.
- The local variable `t` keeps the fast path to one `volatile` read.

`DclDemo` starts 8 threads that ask for the table at the same time. Its load sleeps 50 ms. Three launches on the test Mac gave this line in each of 9 rounds:

```text
round 1: table loaded 1 time(s), threads saw 1 distinct table(s)
```

Two changes show which piece prevents which fault. With the second check deleted, each of 9 rounds printed this line:

```text
round 1: table loaded 8 time(s), threads saw 8 distinct table(s)
```

Each thread that waited for the lock built its own table.

With `volatile` deleted, the output did not change: 1 load and 1 table in each of 9 rounds. This demo cannot see the missing link, because it counts tables and does not look inside them. `BrokenDclDemo` looks inside, and with only C1 it found 77 to 492 half-built tables in a round.

So a test that passes is no proof for a double check. Read the declaration of the field.

Next action: run the box below, and make the two changes."""

def pieces(wide):
    label = ("Three rows. With no second check: 8 tables for 8 threads, in each of 9 rounds. With no volatile: 1 table, and 77 to 492 "
             "half-built tables in a round with only the C1 compiler. With nothing left out, two checks and a volatile field: "
             "1 table, and 0 half-built tables in each round.")
    if wide:
        s = Svg(700, 196, label)
        s.text(175, 16, "What the version leaves out", "cap mute").text(525, 16, "What the runs gave", "cap mute")
        rows = [(("No second check", "a lock and one check outside", "sky"), ("8 tables for 8 threads", "in each of 9 rounds", "stone")),
                (("No volatile", "two checks on a plain field", "sky"), ("1 table", "77 to 492 half-built in a round", "stone")),
                (("Nothing", "two checks and a volatile field", "sky"), ("1 table, and it is complete", "0 half-built in each round", "acc"))]
        for i, (l, r) in enumerate(rows):
            y = 28 + i * 56
            s.card(45, y, 260, 46, l[0], l[2], sub=l[1])
            s.card(395, y, 260, 46, r[0], r[2], sub=r[1])
            s.line(308, y + 23, 392, y + 23, "ln", head=True)
        return s.svg()
    s = Svg(340, 196, label)
    s.text(85, 14, "Left out", "cap sm mute").text(255, 14, "Result", "cap sm mute")
    rows = [(("No second check", None), ("8 tables", "for 8 threads", "stone")),
            (("No volatile", None), ("1 table", "max 492 half-built", "stone")),
            (("Nothing", "the full version"), ("1 table", "0 half-built", "acc"))]
    for i, (l, r) in enumerate(rows):
        y = 24 + i * 58
        s.card(5, y, 160, 46, l[0], "sky", sub=l[1])
        s.card(175, y, 160, 46, r[0], r[2], sub=r[1])
    return s.svg()

FIG1 = figure("The second check stops the extra tables, and volatile stops the half-built table",
              "Three versions of the lazy table, and what the runs on the test Mac gave for each one.",
              pieces(True), pieces(False),
              "Runs of `DclDemo` (8 threads, 9 rounds for each version) and of `BrokenDclDemo` (15 rounds with only the C1 compiler). Your counts can be different.")

# ------------------------------------------------------------------ part 3
C2 = pair('''private Object table;                  // a plain field is correct here

synchronized Object get() {            // each call takes the lock
    if (table == null) table = load();
    return table;
}''', '''private var table: Any? = null         // a plain property is correct here

@Synchronized
fun get(): Any {                       // each call takes the lock
    if (table == null) table = load()
    return table!!
}''')

S2 = f"""Start with a `synchronized` getter. It is correct with a plain field, and it has no fast path that can go wrong.

{C2}

Each call takes the lock, also long after the first build. The lock gives each caller a link to the writes of the builder, so no caller gets a half-built table. The price is time, and the price depends on the number of threads.

`LockCostDemo` builds the table one time. Then each thread calls a getter 10,000,000 times, and the demo times three getters. One launch with 8 threads on the test Mac printed:

```text
run 1: synchronized method  2,093 ms   volatile double check   33 ms   holder class   46 ms
run 2: synchronized method  2,402 ms   volatile double check   24 ms   holder class   27 ms
run 3: synchronized method  1,989 ms   volatile double check   30 ms   holder class   27 ms
each time: 8 thread(s), 10,000,000 calls for each thread
```

Three launches gave 9 runs. The `synchronized` method took 1,957 to 3,349 ms for the 80 million calls, and the double check took 24 to 33 ms. Eight threads wait in a line for one lock. The fast path of the double check takes no lock, so no thread waits.

With one thread, the result is different. The `synchronized` method took 66 to 71 ms for 10 million calls. That is about 7 nanoseconds for a call. A getter that runs before a database call does not show that price.

Read the small numbers as "almost nothing", and not as exact times. The JIT compiler can remove a part of the work from a loop this small.

So the choice has two cases:

- Few calls, or few threads: use the `synchronized` getter.
- Many threads that call the getter all the time: use a correct double check, a holder class, or `by lazy` of Kotlin.

Next action: run the box below with 8 threads, and then with 1 thread."""

rows2 = [("synchronized method", 1957, "1,957 ms", "sky"), ("volatile double check", 24, "24 ms", "mint"), ("holder class", 27, "27 ms", "mint")]
aria2 = ("Bars: the time for 80 million calls of a getter on 8 threads, the fastest of 9 runs. A synchronized method: 1,957 milliseconds. "
         "A volatile double check: 24 milliseconds. A holder class: 27 milliseconds.")
FIG2 = figure("With 8 threads, 80 million calls took 1,957 ms through the lock and 24 ms through the double check",
              "The fastest of 9 runs for each getter, in milliseconds. Eight threads make 10,000,000 calls each, after the first build.",
              bars(rows2, 2000, aria2, accent=0), bars(rows2, 2000, aria2, accent=0, wide=False),
              "Runs of `LockCostDemo` on the test Mac. The ranges of the 9 runs: 1,957 to 3,349 ms, 24 to 33 ms and 27 to 46 ms. With one thread, the lock took 66 to 71 ms for 10 million calls.")

# ------------------------------------------------------------------ part 4
C3 = pair('''final class LazyBins {
    private LazyBins() { /* load the table */ }

    private static final class Holder {
        static final LazyBins INSTANCE = new LazyBins();   // the JVM runs this line one time
    }

    static LazyBins instance() { return Holder.INSTANCE; } // the first call initializes Holder
}''', '''class LazyBins private constructor() {       // load the table in an init block
    private object Holder {
        val INSTANCE = LazyBins()                           // the JVM runs this line one time
    }

    companion object {
        fun instance(): LazyBins = Holder.INSTANCE          // the first call initializes Holder
    }
}''')

S3 = f"""For one static instance, write no lock. Put the instance in a `static final` field of a small nested class:

{C3}

The JVM initializes a class at its first use, and not when the program starts. The [Java Language Specification]({JLS12}#jls-12.4.1) lists the uses. Two of them are a call of a static method and a read of a static field that is not a constant. So the class `Holder` stays untouched until the first call of `instance()`.

The JVM also does the lock and the check. [Section 12.4.2]({JLS12}#jls-12.4.2) gives each class one initialization lock, and one thread runs the static initializer. A thread that comes later waits, and then it gets the complete instance. This is the static initializer from the lesson on safe publication. Your code has no `volatile`, no `synchronized` and no second check.

`HolderIdiomDemo` prints a line when a table is built. On the test Mac it printed:

```text
1. call EagerBins.tableSize()
     EagerBins built
2. call LazyBins.tableSize()
3. call LazyBins.instance()
     LazyBins built
4. call LazyBins.instance() again
5. call EnumBins.tableSize()
     EnumBins.INSTANCE built
```

`EagerBins` keeps the instance in a static field of the class itself, so the first use of the class builds the table. `LazyBins` builds nothing in step 2, and it builds the table in step 3. An `enum` with one constant builds at the first use of the enum class, as `EagerBins` does.

Kotlin has a keyword for this. An `object` declaration compiles to a class with a static field `INSTANCE`, and the first use of the object builds it. In the Kotlin twin, step 5 calls such an object, and the line `BinTable built` comes after it.

The holder class has two limits. It holds one instance for the program, so it does not fit a field of an object. And its build gets only one attempt.

Next action: run the box below, and compare step 2 with step 3."""

def holder(wide):
    label = ("Three calls in the order of time. LazyBins.tableSize(): nothing is built, and the class Holder is not initialized. "
             "LazyBins.instance(): the JVM initializes Holder now, and the table is built. instance() again: nothing is built, "
             "and the call is a read of a static field.")
    if wide:
        s = Svg(700, 146, label)
        s.text(350, 16, "three calls, in the order of time", "cap mute")
        calls = ["LazyBins.tableSize()", "LazyBins.instance()", "instance() again"]
        res = [("nothing built", "Holder: not initialized", "stone"), ("the table is built", "Holder is initialized", "acc"),
               ("nothing built", "a read of a static field", "stone")]
        for i in range(3):
            x = 20 + i * 230
            s.card(x, 26, 200, 40, calls[i], "sky")
            s.line(x + 100, 68, x + 100, 86, "ln", head=True)
            s.card(x, 88, 200, 46, res[i][0], res[i][2], sub=res[i][1])
            if i < 2:
                s.line(x + 203, 46, x + 227, 46, "ln", head=True)
        return s.svg()
    s = Svg(340, 196, label)
    s.text(85, 14, "The call", "cap sm mute").text(255, 14, "What the JVM does", "cap sm mute")
    calls = ["tableSize()", "instance()", "instance() again"]
    res = [("nothing built", "Holder: untouched", "stone"), ("table built", "Holder initialized", "acc"), ("nothing built", "one field read", "stone")]
    for i in range(3):
        y = 24 + i * 58
        s.card(5, y, 160, 46, calls[i], "sky")
        s.card(175, y, 160, 46, res[i][0], res[i][2], sub=res[i][1])
    return s.svg()

FIG3 = figure("The JVM builds the table at the first call of instance(), and not at the first use of LazyBins",
              "Three calls of `HolderIdiomDemo` in the order of time, and what each call makes the JVM do.",
              holder(True), holder(False),
              "From the output of `HolderIdiomDemo` on the test Mac: the line `LazyBins built` comes after step 3, and not after step 2 or step 4.")

# ------------------------------------------------------------------ part 5
S4 = f"""Use a holder class only for a build that cannot fail. If its static initializer throws, each later call fails also.

A till connects to its receipt printer at the first use. `FailedBuildDemo` does this in two ways. The printer is off at call 1 and on at call 2. On the test Mac it printed:

```text
double check, call 1: java.lang.IllegalStateException: the printer is off
holder class, call 1: java.lang.ExceptionInInitializerError
-- the printer is on now --
double check, call 2: got a printer
holder class, call 2: java.lang.NoClassDefFoundError: Could not initialize class workbench.jmm.l05.FailedBuildDemo$HolderTill$Holder
```

The double check stores nothing when the constructor throws, so the field stays `null`. The next call finds `null`, and it builds again. The caller of call 1 gets the real exception with its message.

The holder class gets one attempt. [Section 12.4.2]({JLS12}#jls-12.4.2) says what the JVM does when a static initializer throws. It marks the class as erroneous, and each later use throws `NoClassDefFoundError`. The message of that error names only the class. On JDK 25, its cause still carried the text of the first exception.

The Kotlin twin uses `by lazy` and an `object`, and it showed the same two results:

```text
by lazy, call 1: java.lang.IllegalStateException: the printer is off
object,  call 1: java.lang.ExceptionInInitializerError
-- the printer is on now --
by lazy, call 2: got a printer
object,  call 2: java.lang.NoClassDefFoundError: Could not initialize class workbench.jmm.l05.PrinterHolder
```

So the build decides the tool:

- A build from constants, or from files that come with the program: a holder class or a Kotlin `object`.
- A build that uses the network, a database or a device: a double check or `by lazy`.

Next action: run the box below, and read the two lines of call 2."""

def failed(wide):
    label = ("Grid with two rows. A till with a double check: call 1, with the printer off, gives IllegalStateException, and the field "
             "stays null. Call 2, with the printer on, gets a printer after a second build. A till with a holder class: call 1 gives "
             "ExceptionInInitializerError, and the class is now broken. Call 2 gives NoClassDefFoundError, and each later call gives it also.")
    if wide:
        s = Svg(700, 150, label)
        for x, t in ((135, "Call 1: the printer is off"), (350, "The till uses"), (565, "Call 2: the printer is on")):
            s.text(x, 18, t, "cap mute")
        rows = [("a double check", ("IllegalStateException", "the field stays null", "stone"), ("got a printer", "a second build", "mint")),
                ("a holder class", ("ExceptionInInitializerError", "the class is now broken", "stone"), ("NoClassDefFoundError", "in each later call", "acc"))]
        for i, (mid, l, r) in enumerate(rows):
            y = 30 + i * 58
            s.card(10, y, 250, 46, l[0], l[2], sub=l[1])
            s.card(275, y, 150, 46, mid, "sky")
            s.card(440, y, 250, 46, r[0], r[2], sub=r[1])
        return s.svg()
    s = Svg(340, 204, label)
    rows = [("a double check", ("call 1: IllegalStateException", "stone"), ("call 2: got a printer", "mint")),
            ("a holder class", ("call 1: ExceptionInInitializerError", "stone"), ("call 2: NoClassDefFoundError", "acc"))]
    for i, (name, c1, c2) in enumerate(rows):
        y = i * 104
        s.text(170, y + 14, name, "cap sm mute")
        s.card(5, y + 22, 330, 34, c1[0], c1[1])
        s.card(5, y + 62, 330, 34, c2[0], c2[1])
    return s.svg()

FIG4 = figure("After one failed build, the double check builds again, and the holder class fails in each later call",
              "Two tills connect to a printer at the first use. The printer is off at call 1, and on at call 2.",
              failed(True), failed(False),
              "From the output of `FailedBuildDemo` on the test Mac, in two runs. The Kotlin twin gave the same results for `by lazy` and for an `object`.")

# ------------------------------------------------------------------ part 6
C5 = '''```kotlin solo
val table: CardTable by lazy { load() }                                        // SYNCHRONIZED, the default
val names: List<String> by lazy(LazyThreadSafetyMode.PUBLICATION) { read() }
val label: String by lazy(LazyThreadSafetyMode.NONE) { render() }              // for one thread only
```'''

S5 = f"""In Kotlin, write `by lazy`, and the standard library does the double check for you.

{C5}

The compiler stores a `Lazy` object in a private final field with the name `table$delegate`. The getter asks that object for the value. The [source of the default implementation]({LAZYSRC}) is the code of this lesson. It has a `@Volatile` field, one read into a local variable, a lock, and a second check.

`LazyModesDemo` asks 8 threads for one lazy value at the same time. Its initializer sleeps 50 ms. One launch on the test Mac printed:

```text
SYNCHRONIZED initializer ran 1 time(s), threads saw 1 distinct value(s)
PUBLICATION  initializer ran 8 time(s), threads saw 1 distinct value(s)
NONE         initializer ran 8 time(s), threads saw 6 distinct value(s)
```

Three launches gave the same first two lines. `NONE` gave 6, 8 and 7 distinct values. The three modes make three different promises:

- `SYNCHRONIZED`: one thread runs the initializer, and the other threads wait for it.
- `PUBLICATION`: each thread can run the initializer, and the first result wins. Use it when a second run does no harm.
- `NONE`: no lock and no `volatile`. The [documentation]({LAZYDOC}) does not specify its behavior for more than one thread. Use it for a value that one thread owns.

A failed build is not final. If the initializer throws, the next access runs it again, as `FailedBuildDemoKt` showed.

Java has no such keyword in JDK 25. `LazyModesDemoJava` writes the three modes by hand, and three launches gave the same pattern. Its `NONE` version gave 6 to 8 distinct values.

Next action: run the box below three times, and compare the line of `NONE` in each launch."""

def modes(wide):
    label = ("Grid with three rows, for 8 threads that read one lazy value at the same time. SYNCHRONIZED: the initializer ran 1 time, "
             "and the threads got 1 value. PUBLICATION: the initializer ran 8 times, and the threads got 1 value. NONE: the "
             "initializer ran 8 times, and the threads got 6 to 8 different values.")
    if wide:
        s = Svg(700, 208, label)
        for x, t in ((125, "The initializer ran"), (350, "Mode"), (575, "The 8 threads got")):
            s.text(x, 18, t, "cap mute")
        rows = [("SYNCHRONIZED", ("1 time", "the other threads waited", "stone"), ("1 value", None, "mint")),
                ("PUBLICATION", ("8 times", "one run for each thread", "stone"), ("1 value", "the first result won", "mint")),
                ("NONE", ("8 times", "one run for each thread", "stone"), ("6 to 8 values", "no lock and no volatile", "acc"))]
        for i, (mid, l, r) in enumerate(rows):
            y = 30 + i * 58
            s.card(10, y, 230, 46, l[0], l[2], sub=l[1])
            s.card(265, y, 170, 46, mid, "sky")
            s.card(460, y, 230, 46, r[0], r[2], sub=r[1])
        return s.svg()
    s = Svg(340, 236, label)
    s.text(85, 14, "Initializer ran", "cap sm mute").text(255, 14, "Threads got", "cap sm mute")
    rows = [("SYNCHRONIZED", ("1 time", "stone"), ("1 value", "mint")), ("PUBLICATION", ("8 times", "stone"), ("1 value", "mint")),
            ("NONE", ("8 times", "stone"), ("6 to 8 values", "acc"))]
    for i, (mid, l, r) in enumerate(rows):
        y = 20 + i * 72
        s.text(170, y + 14, mid, "cap sm mute")
        s.card(5, y + 22, 160, 40, l[0], l[1])
        s.card(175, y + 22, 160, 40, r[0], r[1])
    return s.svg()

FIG5 = figure("Only NONE gave different values to the threads: 6 to 8 values for 8 threads",
              "The three modes of `lazy`, with 8 threads that read one lazy value at the same time. Left: the runs of the initializer. Right: the distinct values.",
              modes(True), modes(False),
              "Three launches of `LazyModesDemo` on the test Mac, with an initializer that sleeps 50 ms. With no sleep, `PUBLICATION` ran the initializer 2 or 3 times, and `NONE` gave 2 values.")

# ------------------------------------------------------------------ the record
LAZY_CODE = {"lang": "kotlin", "title": "LazyModesDemo.kt", "src": read(f"{lab}/demo/{K}/LazyModesDemo.kt"),
             "run": demo("LazyModesDemoKt"), "file": f"{lab}/demo/{K}/LazyModesDemo.kt",
             "alt": {"lang": "java", "title": "LazyModesDemoJava.java", "src": read(f"{lab}/demo/{P}/LazyModesDemoJava.java"),
                     "run": demo("LazyModesDemoJava"), "file": f"{lab}/demo/{P}/LazyModesDemoJava.java"}}

L = {
 "id": "jmm-05",
 "format": 2,
 "title": "Lazy init done right: double-checked locking and holders",
 "minutes": 75,
 "goal": "By the end, you can build a value at its first use so that each thread gets one complete instance. You can choose between a `synchronized` getter, a `volatile` double check, a holder class and `by lazy` of Kotlin.",
 "before": [
  {"id": "jmm-04", "idea": "A reader that gets a reference through a plain field can find fields that are still `null` or 0: a half-built object."},
  {"id": "jmm-03", "idea": "A `volatile` write and a later `volatile` read of the same field are a link. The link carries each earlier write of the writer."},
  {"id": "conc-04", "idea": "A `synchronized` block lets one thread at a time in, and it links only the threads that take the same lock."}
 ],
 "warmup": {
  "q": "Eight threads call a correct double-checked `get()` at the same time, and the load takes 50 ms. You delete the word `volatile` from the field and run the demo again. What does it print in 9 rounds?",
  "options": ["8 loads and 8 tables in each round, as with no lock at all", "1 load and 1 table in each round, as before", "A `NullPointerException` in most rounds", "1 load in each round, and 2 distinct tables in some rounds"],
  "answer": 1,
  "why": "On the test Mac, `DclDemo` with no `volatile` printed 1 load and 1 table in each of 9 rounds. The demo counts tables, and it does not look inside them. `BrokenDclDemo` looks inside: with only the C1 compiler, it found 77 to 492 half-built tables in a round. A test that passes is no proof for a double check."
 },
 "sections": [
  {"h": "A double check on a plain field can give out a half-built table", "body": S0, "sim": SIM,
   "refs": [{"title": "jcstress sample Singleton_07_BrokenNonVolatileDCL, with its recorded results", "url": S07, "kind": "read"}],
   "try": {"title": "Give out a half-built table", "minutes": 5,
    "steps": ["In the simulator above, click T1 three times. Then click T2 three times.",
              "Run the command of the box from the `labs` folder, and read the column `plain field`.",
              "Run `java -XX:TieredStopAtLevel=1 jmm/src/demo/java/workbench/jmm/l05/BrokenDclDemo.java`. This launch uses only the C1 compiler."],
    "code": jv("BrokenDclDemo"),
    "expect": "In the simulator, T2 uses a table with 0 rows. The command of the box showed 0 in each of 15 rounds on the test Mac. With only C1, each round shows half-built tables: 77 to 492 on the test Mac. The column `volatile field` shows 0 in each launch. Your counts can be different, and a count above 0 with the default setting is also a legal result."}},
  {"h": "One volatile field makes the double check correct", "body": S1, "figure": FIG1,
   "try": {"title": "Remove one piece at a time", "minutes": 6,
    "steps": ["Run the command of the box from the `labs` folder.",
              "Delete the line with the comment `(try deleting this line)`, and run the demo again. Then put the line back.",
              "Delete the word `volatile` from the field `table`, and run the demo again. Then put the word back."],
    "code": jv("DclDemo"),
    "expect": "The first run prints `table loaded 1 time(s), threads saw 1 distinct table(s)` in each round. With no second check, each round prints `table loaded 8 time(s), threads saw 8 distinct table(s)`. With no `volatile`, the output is the same as in the first run. On the test Mac, three launches of each version gave these results."}},
  {"h": "A lock in each call is correct, and it is slow only under load", "body": S2, "figure": FIG2,
   "try": {"title": "Time the lock with 8 threads and with 1 thread", "minutes": 5,
    "steps": ["Run the command of the box from the `labs` folder.",
              "Add `-Pargs=1` to the command, and run it again. Now one thread makes the calls.",
              "Divide each time of the `synchronized` method by the number of calls: 80 million, and then 10 million."],
    "code": jv("LockCostDemo"),
    "expect": "On the test Mac, the `synchronized` method took 1,957 to 3,349 ms with 8 threads. That is 24 to 42 nanoseconds for a call. With one thread it took 66 to 71 ms, which is about 7 nanoseconds for a call. The two other getters took 16 to 46 ms in each run. Your times will be different."}},
  {"h": "A holder class lets the JVM do the lock and the check", "body": S3, "figure": FIG3,
   "refs": [{"title": "Java Language Specification, section 12.4: Initialization of Classes and Interfaces", "url": JLS12 + "#jls-12.4", "kind": "docs"}],
   "try": {"title": "Find the step that builds each table", "minutes": 4,
    "steps": ["Read `HolderIdiomDemo`, and write the step after which you expect each `built` line.",
              "Run the command of the box from the `labs` folder.",
              "Run the Kotlin twin `HolderIdiomDemoKt`, and read the lines after step 5."],
    "code": jv("HolderIdiomDemo"),
    "expect": "`EagerBins built` comes after step 1, and `LazyBins built` comes after step 3. Steps 2 and 4 print no `built` line. `EnumBins.INSTANCE built` comes after step 5. In the Kotlin twin, step 5 calls an `object`, and the line is `BinTable built`. One run of each demo on the test Mac gave these lines."}},
  {"h": "A failed build breaks a holder class for good", "body": S4, "figure": FIG4,
   "try": {"title": "Make the build fail one time", "minutes": 4,
    "steps": ["Read `FailedBuildDemo`, and write the four results that you expect.",
              "Run the command of the box from the `labs` folder.",
              "Run the Kotlin twin `FailedBuildDemoKt`, and compare the two lines of call 2."],
    "code": jv("FailedBuildDemo"),
    "expect": "Call 1 gives `IllegalStateException: the printer is off` for the double check and `ExceptionInInitializerError` for the holder class. Call 2 gives `got a printer` for the double check and `NoClassDefFoundError: Could not initialize class ...` for the holder class. The Kotlin twin prints the same results for `by lazy` and for an `object`. Two runs on the test Mac gave these lines."}},
  {"h": "In Kotlin, by lazy is the double check, with three modes", "body": S5, "figure": FIG5,
   "refs": [{"title": "LazyThreadSafetyMode (Kotlin standard library)", "url": LAZYDOC, "kind": "docs"}],
   "try": {"title": "Run the three modes", "minutes": 5,
    "steps": ["Read `LazyModesDemo.kt`, and write the two numbers that you expect for each mode.",
              "Run the command of the box three times from the `labs` folder.",
              "Change `Thread.sleep(50)` to `Thread.sleep(0)`, and run the demo again. Then put the 50 back."],
    "code": LAZY_CODE,
    "expect": "`SYNCHRONIZED` prints 1 run and 1 value in each launch. `PUBLICATION` prints 8 runs and 1 value. `NONE` prints 8 runs, and 6 to 8 values on the test Mac. With `sleep(0)`, five launches gave 2 or 3 runs for `PUBLICATION`, and 2 runs with 2 values for `NONE`. A fast initializer makes the fault of `NONE` smaller, and the fault stays. Your counts can be different."}}
 ],
 "analogy": "A shop opens its stockroom only when the first customer needs something from it. One key hangs on a hook, so only one assistant opens the room. A walk to the hook for each visit makes a line at the hook. So each assistant looks at the door first, and takes the key only when the door is shut.\n\nA look through the door is the plain field: the door can be open while the lights are still off. A sign with the word OPEN is the `volatile` field. The assistant who opens the room hangs the sign last, after the lights are on. The picture breaks at the room: you see a dark room at once, and a half-built object looks the same as a complete one.",
 "in_your_world": "In a service, a lazy value is a client for a second system, a parsed configuration or a table of codes. Ask first whether each request needs the value. If the answer is yes, build it at startup, and keep it in a `final` field. A failure then shows at startup, and not at the first customer.\n\nKeep lazy initialization for a value that some runs never need. In a code review, search for `== null` near `synchronized`, and read the declaration of the field.",
 "mistake": "The usual mistake is this sentence: \"The write is inside the `synchronized` block, so it is safe.\" The block links only the threads that take the lock, and the fast path takes no lock. The second mistake is trust in a test. On the test Mac, a double check with no `volatile` passed `DclDemo` in 9 rounds. `BrokenDclDemo` gave 0 half-built tables in 15 rounds with the default setting, and 77 to 492 in a round with only C1.",
 "compare": {
  "title": "One lazy value for each key: computeIfAbsent in Java, and getOrPut in Kotlin",
  "java": {"title": "IssuerClients.java", "src": "class IssuerClients {\n    private final ConcurrentMap<String, IssuerClient> clients = new ConcurrentHashMap<>();\n\n    IssuerClient clientFor(String issuerId) {\n        // connect runs one time for a key that is not in the map\n        return clients.computeIfAbsent(issuerId, this::connect);\n    }\n\n    private IssuerClient connect(String issuerId) {\n        return new IssuerClient(issuerId);   // opens a connection\n    }\n}"},
  "kotlin": {"title": "IssuerClients.kt", "src": "class IssuerClients {\n    private val clients = ConcurrentHashMap<String, IssuerClient>()\n\n    // looks the same, and is not: two threads can run connect() for one key\n    fun clientForRacy(issuerId: String): IssuerClient =\n        clients.getOrPut(issuerId) { connect(issuerId) }\n\n    // the same promise as in Java: call the method of the JDK\n    fun clientFor(issuerId: String): IssuerClient =\n        clients.computeIfAbsent(issuerId) { connect(it) }\n\n    private fun connect(issuerId: String): IssuerClient = IssuerClient(issuerId)   // opens a connection\n}"},
  "note": "Sometimes you need one lazy value for each key, such as one connection for each bank. The two versions keep the clients in a `ConcurrentHashMap`. `getOrPut` of Kotlin reads as `computeIfAbsent` does, and it makes a weaker promise. Its [documentation](" + GETORPUT + ") says that it never replaces a value in the map, but the function can run when the key is already there.\n\nA test for this lesson asked 8 threads for one key, with a connect of 50 ms. With `getOrPut`, connect ran 8 times in each of three runs, and each thread got the same client. The map kept one client, and the 7 other results had no owner. With `computeIfAbsent`, connect ran one time.\n\nThe [Javadoc](" + CHM + ") of `computeIfAbsent` asks for a short function, because other updates of the map can wait during its run. For a slow connect, store a `Lazy` in the map: `clients.computeIfAbsent(id) { lazy { connect(id) } }.value`. In the same test, connect ran one time with this form."
 },
 "worked": {
  "title": "Download the discount rules at the first payment",
  "steps": [
   {"say": "A shop program downloads the discount rules of the day from the head office at the first use. The download takes 300 ms, and sometimes it fails. When the shop opens, 200 payments arrive at the same time. Find the two faults, and choose a tool, before you read the next step.",
    "code": "public class DiscountRulesProvider {\n    private final RulesClient rulesClient;\n    private DiscountRules rules;                // a plain field\n\n    public DiscountRulesProvider(RulesClient rulesClient) { this.rulesClient = rulesClient; }\n\n    public DiscountRules rules() {              // each payment thread calls it\n        if (rules == null) {\n            rules = rulesClient.download();     // 300 ms, and it can fail\n        }\n        return rules;\n    }\n}",
    "lang": "java", "alt_lang": "kotlin",
    "alt_code": "class DiscountRulesProvider(private val rulesClient: RulesClient) {\n    private var rules: DiscountRules? = null    // a plain property\n\n    fun rules(): DiscountRules {                // each payment thread calls it\n        if (rules == null) {\n            rules = rulesClient.download()      // 300 ms, and it can fail\n        }\n        return rules!!\n    }\n}"},
   {"say": "The first fault is a check and then a write with no lock. Each payment of the first 300 ms finds `null` and starts a download. The second fault is the plain field: a payment thread can get the reference before the fields of the rules. Now the tool. A holder class does not fit, because the field belongs to one object, and a failed download needs a second attempt. A `volatile` double check fits, and `by lazy` is that double check in Kotlin.", "code": "", "lang": ""},
   {"say": "Write the double check with a number on each step. In Kotlin, the same code is one line.",
    "code": "public class DiscountRulesProvider {\n    private final RulesClient rulesClient;\n    private volatile DiscountRules rules;               // 1. volatile: the fast path needs the link\n\n    public DiscountRulesProvider(RulesClient rulesClient) { this.rulesClient = rulesClient; }\n\n    public DiscountRules rules() {\n        DiscountRules r = rules;                        // 2. fast path: one volatile read\n        if (r != null) return r;\n        synchronized (this) {                           // 3. slow path: one download at a time\n            r = rules;\n            if (r == null) {                            // 4. second check: a thread before this one won\n                r = rulesClient.download();             //    if this throws, the field stays null\n                rules = r;                              // 5. publish the complete rules\n            }\n            return r;\n        }\n    }\n}",
    "lang": "java", "alt_lang": "kotlin",
    "alt_code": "class DiscountRulesProvider(private val rulesClient: RulesClient) {\n    // SYNCHRONIZED by default: steps 1 to 5 of the Java version, and a new attempt after an exception\n    val rules: DiscountRules by lazy { rulesClient.download() }\n}"},
   {"say": "A test for this lesson ran the two Java versions on the test Mac, with 200 threads and a download of 300 ms. The first version made 200 downloads in each of three runs. The second version made 1 download, and the 200 calls ended after 307 to 310 ms. Then the download failed one time: call 1 threw the exception, and call 2 returned the rules after a second download.", "code": "", "lang": ""},
   {"say": "Ask one more question: does each payment need the rules? If yes, lazy initialization gives a slow first payment, and a failure that shows at the first customer. Download the rules when the program starts, and publish them through a `volatile` field. Keep lazy initialization for a value that some runs never need.", "code": "", "lang": ""}
  ]
 },
 "lab": {
  "title": "Three lazy values that are built one time",
  "minutes": 15,
  "files": [f"{lab}/main/{P}/DoubleCheckedLazy.java", f"{lab}/main/{P}/CardBinTable.java", f"{lab}/main/{P}/IssuerClients.java"],
  "run": "./gradlew :jmm:test --tests 'workbench.jmm.l05.*'",
  "steps": [
   "Read the three classes. You write `DoubleCheckedLazy`, `CardBinTable` builds its table with a check and then a write, and `IssuerClients` keeps one client for each issuer.",
   "Run the tests, and read the messages. On the test Mac, all six tests failed: three with the `TODO` exception, and one because eight threads built eight tables.",
   "Write `DoubleCheckedLazy.get()` as a double check on a `volatile` field. Set the initializer field to `null` after its run.",
   "Change `CardBinTable.instance()` to the holder class idiom. Then fix `IssuerClients.clientFor` with one call of the map.",
   "Run the tests three times, and write the result of each run."
  ],
  "hints": [
   "Only code under the lock reads and writes the initializer field, so a plain field is correct for it. The fast path reads the value field with no lock, so that field needs `volatile`.",
   "In `CardBinTable`, delete the static field `instance`, and add `private static final class Holder { static final CardBinTable INSTANCE = new CardBinTable(); }`. Keep `creations()`: a call of it must not build the table.",
   "`ConcurrentHashMap.computeIfAbsent` runs the function one time for a key that is not in the map."
  ],
  "done_when": "All six tests in `LazyInitTest` pass in three runs in sequence."
 },
 "drill": {
  "title": "Write a holder class and a volatile double check from memory",
  "minutes": 5,
  "prompt": "Close this page. Write a static `CardBinTable.instance()` with the holder class idiom. Then write a method `printer()` of a class `Till` that connects to the printer at the first use, with a double check. Mark the line that needs `volatile`, and say why. Then compare your code with the answer, and count the reads of the field on your fast path.",
  "answer": {"lang": "java", "src": "public final class CardBinTable {\n    private CardBinTable() { /* read the file of the table */ }\n\n    private static final class Holder {\n        static final CardBinTable INSTANCE = new CardBinTable();   // one time, under the lock of the JVM\n    }\n\n    public static CardBinTable instance() { return Holder.INSTANCE; }\n}\n\npublic final class Till {\n    private final Shop shop;\n    private volatile ReceiptPrinter printer;   // volatile: the fast path reads it with no lock\n\n    public Till(Shop shop) { this.shop = shop; }\n\n    public ReceiptPrinter printer() {\n        ReceiptPrinter p = printer;            // one volatile read\n        if (p != null) return p;\n        synchronized (this) {\n            p = printer;                       // second check, under the lock\n            if (p == null) {\n                p = shop.connectPrinter();\n                printer = p;                   // the volatile write publishes the complete printer\n            }\n            return p;\n        }\n    }\n}",
             "alt": {"lang": "kotlin", "src": "class CardBinTable private constructor() {\n    private object Holder {\n        val INSTANCE = CardBinTable()      // one time, at the first use of Holder\n    }\n\n    companion object {\n        fun instance(): CardBinTable = Holder.INSTANCE\n    }\n}\n\nclass Till(private val shop: Shop) {\n    @Volatile private var printer: ReceiptPrinter? = null   // the fast path reads it with no lock\n\n    fun printer(): ReceiptPrinter {\n        printer?.let { return it }         // one volatile read\n        synchronized(this) {\n            printer?.let { return it }     // second check, under the lock\n            val p = shop.connectPrinter()\n            printer = p                    // the volatile write publishes the complete printer\n            return p\n        }\n    }\n    // the usual Kotlin form: val printer by lazy { shop.connectPrinter() }\n}"}}
 },
 "recap": [
  "A double check on a plain field can give out a half-built object. Its fast path has no link to the writes of the builder.",
  "The correct double check has a `volatile` field, one read into a local variable, a lock, and a second check under the lock.",
  "A `synchronized` getter is correct and simple. On the test Mac, its cost was large with 8 threads and small with 1 thread.",
  "A holder class is lazy and safe with no lock in your code, because the JVM initializes a class one time at its first use.",
  "After a failed build, a holder class throws `NoClassDefFoundError` in each later call. A double check and `by lazy` build again.",
  "`by lazy` of Kotlin is a `volatile` double check by default. `PUBLICATION` can run the initializer many times, and `NONE` is for one thread."
 ],
 "quiz": [
  {"q": "The write of `table` is inside a `synchronized` block. Why does the field still need `volatile`?",
   "options": ["Because `synchronized` makes no link between two threads", "The fast path takes no lock, so its read has no link", "Because the JVM releases a lock before the constructor ends", "Because two threads can hold one lock at the same time when the field is plain"],
   "answer": 1,
   "why": "A lock links only the threads that take it. A caller on the fast path reads the field and returns with no lock. The `volatile` write is a release, and the `volatile` read is an acquire. So the caller sees the reference and the writes of the constructor together."},
  {"q": "You delete the second check from a correct double check. Eight threads call `get()` at the same time, and the load takes 50 ms. How many tables does `DclDemo` count?",
   "options": ["1", "2", "8", "0, and one exception"],
   "answer": 2,
   "why": "On the test Mac, each of 9 rounds printed 8 loads and 8 distinct tables. The eight threads find `null` at the first check. Each thread then waits for the lock, and builds its own table. The second check stops them."},
  {"q": "The static initializer of a holder class throws at the first call. What does the second call get?",
   "options": ["A second attempt, which can pass", "The value `null`", "The same `ExceptionInInitializerError` as the first call", "`NoClassDefFoundError`"],
   "answer": 3,
   "why": "`FailedBuildDemo` printed `ExceptionInInitializerError` for call 1 and `NoClassDefFoundError: Could not initialize class ...` for call 2. The JVM marks the class as erroneous after one failed attempt. For a build that can fail, use a double check or `by lazy`."},
  {"q": "Eight threads read a `by lazy(LazyThreadSafetyMode.PUBLICATION)` value at the same time, and the initializer sleeps 50 ms. What did `LazyModesDemo` print?",
   "options": ["8 runs of the initializer, and 1 distinct value", "1 run of the initializer, and 1 distinct value", "8 runs of the initializer, and 6 to 8 distinct values", "1 run of the initializer, and then a deadlock of the 7 other threads"],
   "answer": 0,
   "why": "In `PUBLICATION` mode, each thread can run the initializer, and the first result wins. So each thread gets the same value. The line with 6 to 8 values is the result of `NONE`, and the line with 1 run is the result of `SYNCHRONIZED`."},
  {"q": "Which of these publishes a lazy table safely, with no `volatile` and no `synchronized` in your code?",
   "options": ["A plain static field with a check for `null`", "A `static final` field of a nested holder class", "A plain field that the constructor of the table writes", "A plain field, with `Thread.sleep(1)` before each read"],
   "answer": 1,
   "why": "A static initializer is one of the safe ways to publish an object. The JVM runs it one time, under the initialization lock of the class, and each later thread gets the complete instance. A plain field gives no link, and a sleep gives no link.",
   "from": "jmm-04"}
 ],
 "flashcards": [
  {"front": "What is wrong with a double check on a plain field?", "back": "The fast path reads the field with no lock, so it has no link to the builder. A caller can get a reference to a half-built object."},
  {"front": "Name the four pieces of a correct double check.", "back": "A `volatile` field. One read into a local variable. A lock. A second check under the lock."},
  {"front": "What does the second check prevent?", "back": "A second build by a thread that waited for the lock. With no second check, 8 threads built 8 tables on the test Mac."},
  {"front": "Write the holder class idiom.", "back": "`private static final class Holder { static final T INSTANCE = new T(); }`, and `static T instance() { return Holder.INSTANCE; }`."},
  {"front": "When does the JVM initialize the holder class?", "back": "At the first call of `instance()`: the first read of a static field of `Holder` that is not a constant. It does this one time, under a lock."},
  {"front": "The build of a holder class throws. What do later calls get?", "back": "`NoClassDefFoundError: Could not initialize class ...`. A double check and `by lazy` build again at the next call."},
  {"front": "What do the three modes of the Kotlin `lazy` promise?", "back": "`SYNCHRONIZED`: one run, and the other threads wait. `PUBLICATION`: many runs are possible, and one value wins. `NONE`: nothing for more than one thread."}
 ],
 "terms": [
  {"term": "Lazy initialization", "plain": "To build a value at its first use, and not at the start of the program."},
  {"term": "Double-checked locking", "plain": "A check with no lock, then a lock and a second check before the build. It is correct only with a `volatile` field."},
  {"term": "Fast path", "plain": "The first check of a double check. It reads the field with no lock."},
  {"term": "Holder class idiom", "plain": "The instance is in a `static final` field of a private nested class. The JVM builds it one time, at the first use of that class."},
  {"term": "Class initialization", "plain": "The JVM runs the static initializers of a class one time, under a lock, before the first use of the class."},
  {"term": "Initializer", "plain": "The function that builds the lazy value: the lambda of `lazy`, or the supplier of a lazy class in Java."},
  {"term": "LazyThreadSafetyMode", "plain": "The mode of the Kotlin `lazy`: `SYNCHRONIZED`, `PUBLICATION` or `NONE`."}
 ],
 "explain_back": {
  "prompt": "A colleague says: \"In our double check, the write of `table` is inside a `synchronized` block. Why does the field need `volatile`?\" Explain it. Then say why our test with eight threads did not find the fault.",
  "answer": "A `synchronized` block links only the threads that take the same lock. The purpose of a double check is a fast path with no lock: a caller reads `table` and returns. That read has no link to the write under the lock. So the caller can see the reference before the writes of the constructor, and it gets a half-built table. A `volatile` field makes the write a release and the read an acquire. The lock stays, for a different job: only one thread builds the table. The test did not find the fault because it counts the tables and does not look inside them. On the test Mac, the fault also showed only in code of the C1 compiler."
 },
 "deeper": {
  "minutes": 6,
  "body": "Four more facts are useful after the rules are clear.\n\nThe first fact: `null` needs care. A double check uses `null` for \"not built\". So an initializer that returns `null` runs again in each call. The [source of the Kotlin `lazy`](" + LAZYSRC + ") uses a private marker object for \"not built\", so `null` is a legal value there.\n\nThe second fact: the jcstress sample records no failure for an object with a `final` data field, on x86 and on 64-bit ARM. This is the promise for `final` fields from the lesson on safe publication. Do not build on it. One field that is not `final` breaks the promise, and the sample reads the field only one time, into a local variable.\n\nThe third fact: an `enum` with one constant is a singleton that the language protects. [Section 8.9](" + JLS8 + ") of the Java Language Specification names three mechanisms. An enum constant has no clone, reflection cannot make an instance, and deserialization makes no duplicate.\n\nThe fourth fact: Java gets its own lazy value. [JEP 531](" + JEP531 + ") is the third preview of an API for lazy constants, in JDK 27. Its first preview was the stable values of JEP 502 in JDK 25. The JEP says that the JVM treats a lazy constant as a true constant, with the same optimizations as for a `final` field. It is a preview API, so it needs a flag and can change. No run for this lesson used it."
 },
 "sources": [
  {"title": "Java Language Specification, section 12.4: Initialization of Classes and Interfaces", "url": JLS12 + "#jls-12.4"},
  {"title": "jcstress sample Singleton_07_BrokenNonVolatileDCL of OpenJDK", "url": S07},
  {"title": "Kotlin standard library, LazyJVM.kt: the implementations of lazy", "url": LAZYSRC},
  {"title": "ConcurrentHashMap.computeIfAbsent (Java SE 25 API)", "url": CHM},
  {"title": "JEP 531: Lazy Constants (Third Preview)", "url": JEP531}
 ]
}
out = ROOT / "content/lessons/jmm-05.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
