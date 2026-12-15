"""Lesson jmm-06, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/jmm06.py

Each number in this lesson comes from a run on the test Mac (Apple M2 Max, 12 cores, macOS 27.0.1,
OpenJDK 25.0.5), or from a source that the text links. The runs are listed in brief/retrofit/jmm-06.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, figure

lab = "labs/jmm/src"
P = "java/workbench/jmm/l06"
K = "kotlin/workbench/jmm/l06"
read = lambda p: (ROOT / p).read_text()
demo = lambda name: f"./gradlew :jmm:demo -Pmain=workbench.jmm.l06.{name}"
def kt(name, args=""):
    """The Kotlin twin of a Java demo: Foo.kt with a top-level main, class FooKt."""
    return {"lang": "kotlin", "title": f"{name}.kt", "src": read(f"{lab}/demo/{K}/{name}.kt"),
            "run": demo(f"{name}Kt") + args, "file": f"{lab}/demo/{K}/{name}.kt"}
def jv(name, args=""):
    return {"lang": "java", "title": f"{name}.java", "src": read(f"{lab}/demo/{P}/{name}.java"),
            "run": demo(name) + args, "file": f"{lab}/demo/{P}/{name}.java", "alt": kt(name, args)}
def pair(java, kotlin):
    """A Java fence and its Kotlin twin, side by side, as the validator expects."""
    return f"```java\n{java}\n```\n\n```kotlin\n{kotlin}\n```"

VH = "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/lang/invoke/VarHandle.html"
ATOMIC = "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/concurrent/atomic/AtomicReference.html"
JEP193 = "https://openjdk.org/jeps/193"
JEP471 = "https://openjdk.org/jeps/471"
JEP498 = "https://openjdk.org/jeps/498"
JCS = "https://github.com/openjdk/jcstress"
J06 = "https://github.com/openjdk/jcstress/blob/master/jcstress-samples/src/main/java/org/openjdk/jcstress/samples/jmm/basic/BasicJMM_06_Causality.java"
J07 = "https://github.com/openjdk/jcstress/blob/master/jcstress-samples/src/main/java/org/openjdk/jcstress/samples/jmm/basic/BasicJMM_07_Consensus.java"
UNSAFE = "https://github.com/openjdk/jdk/blob/jdk-25%2B36/src/java.base/share/classes/jdk/internal/misc/Unsafe.java#L2198"
FUTURE = "https://github.com/openjdk/jdk/blob/jdk-25%2B36/src/java.base/share/classes/java/util/concurrent/FutureTask.java"
J9MM = "https://gee.cs.oswego.edu/dl/html/j9mm.html"

# ------------------------------------------------------------------ part 1
C0 = pair('''final class SettlementSlot {
    private static final VarHandle ITEM;              // 2. one handle for the field, static final
    static {
        try {
            ITEM = MethodHandles.lookup()              // 1. a lookup inside the class reaches the private field
                    .findVarHandle(SettlementSlot.class, "item", Settlement.class);
        } catch (ReflectiveOperationException e) {
            throw new ExceptionInInitializerError(e);
        }
    }

    private Settlement item;                           // 3. a plain field

    Settlement peek() {
        return (Settlement) ITEM.getAcquire(this);     // 4. the object first, and a cast of the result
    }
}''', '''class SettlementSlot {
    private var item: Settlement? = null               // 3. a plain field

    fun peek(): Settlement? = ITEM.getAcquire(this) as Settlement?   // 4. the object first, and a cast of the result

    companion object {
        // 1. a lookup inside the class reaches the private field, 2. one handle for the field
        private val ITEM: VarHandle = MethodHandles.lookup()
            .findVarHandle(SettlementSlot::class.java, "item", Settlement::class.java)
    }
}''')

S0 = f"""Use a VarHandle when one field needs different memory rules for different reads and writes. The method that you call names the rule, and the declaration of the field does not.

A `volatile` field has one rule for each access: the strongest one. A VarHandle is a typed handle to one field or to one array element. It came with JDK 9, in [JEP 193]({JEP193}). Each of its methods reads or writes the field in one access mode:

{C0}

The code has four steps:

1. Look up the handle one time, with `MethodHandles.lookup()` inside the class.
2. Keep the handle in a `static final` field.
3. Keep the field plain.
4. Pass the object as the first argument of each call, and cast the result.

The compiler does not check the types of such a call. The [Javadoc]({VH}) says that the JVM checks the arguments when the call runs. A test for this lesson called `setRelease(slot, 42)` on a handle for a `String` field. The call threw `WrongMethodTypeException`.

The mode of the access wins over the declaration. `PlainGetDemo` has a `volatile` field `closed`, and a worker loops until the field is `true`. The loop reads the field with the plain read `CLOSED.get(shop)`. Three runs on the test Mac printed this line:

```text
plain: worker still in its loop 3 s after the write? true
```

The worker did not see the write, as in the lesson on the loop that never stops. With `getOpaque`, and with an ordinary read of the field, the worker saw the write in each of three runs. So send each access of a field through the handle, and name the mode each time.

You can use the modes with no lookup. The atomic classes, such as [AtomicReference]({ATOMIC}), have the methods `getPlain`, `getOpaque`, `getAcquire` and `setRelease` since JDK 9.

Next action: run the box below with the three kinds of read."""

def call(wide):
    label = ("The call (Settlement) ITEM.getAcquire(this) in four pieces. (Settlement): the cast gives the result type. ITEM: the handle "
             "of one field. getAcquire: the access mode of this one read. (this): the object that has the field.")
    parts = [("(Settlement)", "the result type", "stone"), ("ITEM", "handle of one field", "sky"),
             ("getAcquire", "the access mode", "acc"), ("(this)", "the object", "stone")]
    if wide:
        s = Svg(700, 96, label)
        s.text(350, 18, "(Settlement) ITEM.getAcquire(this)", "code")
        for i, (t, sub, hue) in enumerate(parts):
            s.card(10 + i * 173, 34, 160, 50, t, hue, sub=sub)
        return s.svg()
    s = Svg(340, 150, label)
    s.text(170, 18, "(Settlement) ITEM.getAcquire(this)", "code")
    for i, (t, sub, hue) in enumerate(parts):
        s.card(5 + (i % 2) * 170, 32 + (i // 2) * 58, 160, 50, t, hue, sub=sub)
    return s.svg()

FIG0 = figure("One call names the result type, the field, the access mode and the object",
              "The four pieces of one VarHandle call, in the order of the code.",
              call(True), call(False),
              "The access mode is in the name of the method. In `PlainGetDemo` on the test Mac, a plain `get` of a `volatile` field left the worker in its loop, in three runs of three.")

# ------------------------------------------------------------------ part 2
S1 = f"""Choose the weakest mode that makes the promise that your code needs, and never a weaker one. The four modes are a ladder: each mode keeps the promises of the modes below it.

The [Javadoc of VarHandle]({VH}) defines them:

- Plain (`get`, `set`): an ordinary access. It promises nothing about other threads.
- Opaque (`getOpaque`, `setOpaque`): each access happens, in the order of the program, for this one variable.
- Release and acquire (`setRelease`, `getAcquire`): a reader that sees a released value also sees the writes before the release.
- Volatile (`setVolatile`, `getVolatile`): all volatile accesses are in one total order for all threads.

What does the top mode add? `ModesDemo` runs the test from the lesson on the loop that never stops. Thread A writes `x` and then reads `y`. Thread B writes `y` and then reads `x`. In one total order, one of the two reads comes after the two writes, so it gives 1.

The demo counts the trials in which the two threads read 0. One launch on the test Mac printed:

```text
run 1: both read 0 with plain 120,873 | opaque 22,825 | release/acquire     54 | volatile 0  (of 262,144)
run 2: both read 0 with plain  9,481 | opaque 12,388 | release/acquire     28 | volatile 0  (of 262,144)
run 3: both read 0 with plain  1,122 | opaque 11,362 | release/acquire    168 | volatile 0  (of 262,144)
```

Three launches gave 9 runs. With release and acquire, the two threads read 0 in 1 to 168 trials of a run. With volatile, the count was 0 in each run.

Why is that legal? A release write keeps the earlier writes before it. An acquire read keeps the later reads after it. Neither keeps a read after a write of the same thread to a different variable.

So release and acquire are a weaker mode, and not `volatile` at a lower price. Code in which each thread writes its flag and then reads the flag of the other thread needs volatile, or a lock.

The counts depend on the processor. The jcstress sample [BasicJMM_07_Consensus]({J07}) of OpenJDK records two zeros in 6.18% of its samples for release and acquire.

Next action: run the box below, and compare the four columns."""

def ladder(wide):
    label = ("A ladder of four access modes, the strongest at the top. Volatile adds one total order of all volatile accesses: the demos "
             "showed none of the faults. Release and acquire add that the earlier writes arrive with the released value: two threads still "
             "read 0, in 1 to 168 trials of a run. Opaque adds that each access happens in the order of the program: the reader still saw "
             "the flag before the data, in 646 to 2,420 trials of a run. Plain adds nothing for other threads: a loop did not end.")
    if wide:
        s = Svg(700, 256, label)
        for x, t in ((110, "Mode"), (350, "The promise that it adds"), (590, "What the demos still showed")):
            s.text(x, 18, t, "cap mute")
        rows = [("volatile", ("one total order", "of all volatile accesses"), ("none of these", "0 in each run", "mint")),
                ("release / acquire", ("the earlier writes", "arrive with the released value"), ("two threads read 0", "1 to 168 in a run", "acc")),
                ("opaque", ("each access happens", "in the order of the program"), ("flag before the data", "646 to 2,420 in a run", "stone")),
                ("plain", ("nothing", "for other threads"), ("a loop with no end", "3 runs of 3", "stone"))]
        for i, (mode, mid, r) in enumerate(rows):
            y = 30 + i * 56
            s.card(10, y, 200, 46, mode, "sky")
            s.card(220, y, 260, 46, mid[0], "stone", sub=mid[1])
            s.card(490, y, 200, 46, r[0], r[2], sub=r[1])
        return s.svg()
    s = Svg(340, 306, label)
    s.text(85, 14, "It adds", "cap sm mute").text(255, 14, "Still possible", "cap sm mute")
    rows = [("volatile", ("one total order", None), ("none of these", "0 in each run", "mint")),
            ("release / acquire", ("earlier writes", "with the value"), ("two read 0", "1 to 168 in a run", "acc")),
            ("opaque", ("each access", "in program order"), ("flag, no data", "646 to 2,420", "stone")),
            ("plain", ("nothing", "for other threads"), ("endless loop", "3 runs of 3", "stone"))]
    for i, (mode, mid, r) in enumerate(rows):
        y = 18 + i * 72
        s.text(170, y + 14, mode, "cap sm mute")
        s.card(5, y + 22, 160, 44, mid[0], "stone", sub=mid[1])
        s.card(175, y + 22, 160, 44, r[0], r[2], sub=r[1])
    return s.svg()

FIG1 = figure("Each mode adds one promise, and release and acquire still let two threads read 0",
              "The four access modes, the strongest at the top: the promise that each one adds, and the fault that the demos still showed with it.",
              ladder(True), ladder(False),
              "Counts from `ModesDemo` (262,144 trials in a run), `ReadyFlagDemo` (1,048,576 trials in a run) and `PlainGetDemo` on the test Mac, 9 runs each. Your counts will be different.")

# ------------------------------------------------------------------ part 3
C2 = pair('''Transfer t = item;                                // plain: nothing makes the loop read it again
Transfer t = (Transfer) ITEM.getOpaque(this);     // opaque: each read happens''',
          '''val t = item                                      // plain: nothing makes the loop read it again
val t = ITEM.getOpaque(this) as Transfer?         // opaque: each read happens''')

S2 = f"""Give each read in a spin loop the opaque mode, or a stronger one. A plain read in a loop can stop at one value.

`HandoffDemo` has a slot for one item. A producer thread puts bank transfers into the slot, and a consumer thread takes them out. Each thread spins: the producer until the slot is empty, and the consumer until the slot is full. The slots differ in one thing, the read and the write of the field `item`:

{C2}

The demo runs one kind of slot for 3 seconds. On the test Mac, the three kinds printed lines such as these:

```text
plain: stuck after 52,816 handoffs. A spinning thread stopped seeing the slot change.
opaque: 24,912,530 transfers handed over in 3 s, 0 with wrong fields
release: 33,118,189 transfers handed over in 3 s, 0 with wrong fields
```

In three runs, the plain slot stopped after 42,840 to 58,550 handoffs, with no exception. A probable cause is the JIT compiler: it can read a plain field one time for a loop. The opaque slot handed over 18.8 to 27.9 million transfers. The release slot handed over 29.8 to 33.1 million.

Two limits of this result:

- A plain loop is allowed to hang, and it does not always hang. The Kotlin twin of the plain slot kept going in four runs. With only the C1 compiler, the Java plain slot kept going in three runs.
- The opaque slot showed 0 transfers with wrong fields. The opaque mode does not promise that. `ReadyFlagDemo` shows the fault that the opaque mode permits.

Next action: run the box below with `plain`, and then with `opaque`."""

rows2 = [("plain slot", 58550, "58,550, then stuck", "sky"), ("opaque slot", 27943438, "27,943,438", "mint"), ("release slot", 33118189, "33,118,189", "mint")]
aria2 = ("Bars: the highest number of handoffs in 3 seconds, in three runs of each slot. The plain slot: 58,550, and then it was stuck. "
         "The opaque slot: 27,943,438. The release slot: 33,118,189.")
FIG2 = figure("The plain slot stopped after 58,550 handoffs at most, and the two other slots handed over millions",
              "The highest number of handoffs in 3 seconds for each kind of slot, in three runs.",
              bars(rows2, 34000000, aria2, accent=0), bars(rows2, 34000000, aria2, accent=0, wide=False),
              "Runs of `HandoffDemo` on the test Mac. The plain slot stopped after 42,840 to 58,550 handoffs. A run of 3 seconds is not a benchmark of the two other slots.")

# ------------------------------------------------------------------ part 4
C3 = pair('''// the writer thread
report.total = 1_250_000;                         // 1. plain writes of the data
report.count = 42;
READY.setRelease(report, true);                   // 2. the release carries the writes before it

// the reader thread
if ((boolean) READY.getAcquire(report)) {         // 3. the acquire sees the released value
    publish(report.total, report.count);          // 4. so it sees the data also
}''', '''// the writer thread
report.total = 1_250_000                          // 1. plain writes of the data
report.count = 42
READY.setRelease(report, true)                    // 2. the release carries the writes before it

// the reader thread
if (READY.getAcquire(report) as Boolean) {        // 3. the acquire sees the released value
    publish(report.total, report.count)           // 4. so it sees the data also
}''')

S3 = f"""To give data to a second thread, write the data with plain writes, and then write a flag with `setRelease`. The reader reads the flag with `getAcquire`, and then it reads the data.

{C3}

The opaque mode is too weak for this job. It orders the accesses of the flag, and it says nothing about the data. `ReadyFlagDemo` runs the writer and the reader one time for each mode, with 1,048,576 trials in a run. It counts the trials in which the reader saw the flag and a `total` of 0. One launch on the test Mac printed:

```text
run 1: flag before data with plain  1,685 | opaque  1,386 | release/acquire 0 | volatile 0  (of 1,048,576)
run 2: flag before data with plain    839 | opaque  1,372 | release/acquire 0 | volatile 0  (of 1,048,576)
run 3: flag before data with plain  4,991 | opaque  1,332 | release/acquire 0 | volatile 0  (of 1,048,576)
```

Three launches gave 9 runs. With opaque, the reader saw the flag before the data in 646 to 2,420 trials of a run. With release and acquire, and with volatile, the count was 0 in each run.

The jcstress sample [BasicJMM_06_Causality]({J06}) records the same fault for the opaque mode. On a 64-bit ARM computer it came in 0.68% of the samples, and on an x86 computer in none.

Three rules keep the pattern correct:

- Use the same variable for the release and the acquire. A release of `ready` and an acquire of `done` make no link.
- The promise holds only when the acquire reads the released value. A reader that still sees `false` learns nothing, and it tries again later.
- Have one writer. When many threads write and only the first one wins, use `compareAndSet`. The [Javadoc]({VH}) gives it the memory rules of a volatile read and a volatile write.

Next action: run the box below, and compare the columns `opaque` and `release/acquire`."""

rows3 = [("plain", 4991, "4,991", "sky"), ("opaque", 2420, "2,420", "sky"), ("release / acquire", 0, "0", "mint"), ("volatile", 0, "0", "mint")]
aria3 = ("Bars: the highest number of trials in a run of 1,048,576 in which the reader saw the flag before the data. Plain: 4,991. "
         "Opaque: 2,420. Release and acquire: 0. Volatile: 0.")
FIG3 = figure("With opaque, the reader saw the flag before the data in up to 2,420 trials, and with release and acquire in none",
              "The highest count of the fault in one run of 1,048,576 trials, for each access mode of the flag.",
              bars(rows3, 5000, aria3, accent=1), bars(rows3, 5000, aria3, accent=1, wide=False),
              "Nine runs of `ReadyFlagDemo` on the test Mac. Plain: 556 to 4,991 in a run. Opaque: 646 to 2,420. Your counts will be different.")

# ------------------------------------------------------------------ part 5
S4 = f"""Do not trust a test that passes on your computer. The compiler and the processor decide whether a missing promise shows.

Run the two demos again with only the C1 compiler. On the test Mac, the faults of the two weak modes did not show. These are the first lines of two launches:

```text
run 1: flag before data with plain  2,381 | opaque      0 | release/acquire 0 | volatile 0  (of 1,048,576)
run 1: both read 0 with plain  6,835 | opaque      0 | release/acquire      0 | volatile 0  (of 262,144)
```

Nine runs of each demo gave 0 for opaque, and 0 for release and acquire. The code did not change. A probable cause is in the [source of the JDK]({UNSAFE}). The Java body of each opaque, acquire and release method calls the volatile method. C2 can replace such a body with its own code. No run for this lesson read the machine code, so this cause is not proved.

The processor decides also. For the flag before the data, the jcstress sample records 0 on x86 and 0.68% on ARM. So code with `setOpaque` in place of `setRelease` can pass each test on an x86 server. On an ARM server, the same code can deliver an empty report.

A unit test does not find such a fault. A test for this lesson changed the solution of the lab: `getOpaque` and `setOpaque` in place of `getAcquire` and `setRelease`. All seven tests of the lab passed, in three runs.

[jcstress]({JCS}) is the tool for this job. It runs two or more methods against each other on new objects, many millions of times, with different settings of the JVM. Then it prints the count of each result. For code with access modes, run it on an ARM computer and on an x86 computer.

Next action: run the box below, and compare the output with your earlier runs."""

def onlyc1(wide):
    label = ("Left, the default setting with the C1 and C2 compilers: with opaque, the flag came before the data in 646 to 2,420 trials of a "
             "run. With release and acquire, two threads read 0 in 1 to 168 trials of a run. Right, with only the C1 compiler: 0 for the "
             "two faults, in 9 runs of each demo.")
    if wide:
        s = Svg(700, 140, label)
        s.text(170, 18, "Default: C1 and C2", "cap mute").text(530, 18, "Only C1", "cap mute")
        s.card(15, 30, 310, 46, "the flag before the data", "stone", sub="opaque: 646 to 2,420 in a run")
        s.card(15, 86, 310, 46, "two threads read 0", "stone", sub="release/acquire: 1 to 168 in a run")
        s.card(375, 30, 310, 102, "0 for the two faults", "acc", sub="9 runs of each demo")
        s.line(328, 81, 372, 81, "ln", head=True)
        return s.svg()
    s = Svg(340, 216, label)
    s.text(170, 14, "Default: C1 and C2", "cap sm mute")
    s.card(5, 22, 330, 46, "the flag before the data", "stone", sub="opaque: 646 to 2,420 in a run")
    s.card(5, 76, 330, 46, "two threads read 0", "stone", sub="release/acquire: 1 to 168 in a run")
    s.text(170, 144, "Only C1", "cap sm mute")
    s.card(5, 152, 330, 46, "0 for the two faults", "acc", sub="9 runs of each demo")
    return s.svg()

FIG4 = figure("With only the C1 compiler, the two faults of the weak modes did not show",
              "The counts of two faults on the test Mac, with the default setting and with the flag `-XX:TieredStopAtLevel=1`.",
              onlyc1(True), onlyc1(False),
              "Runs of `ReadyFlagDemo` and `ModesDemo` on the test Mac, 9 runs for each setting. A count of 0 is not a proof: the same code showed the faults with the default setting.")

# ------------------------------------------------------------------ part 6
S5 = f"""In application code, do not use the weak modes. Take the tools in this order:

1. A class of `java.util.concurrent`, such as a `BlockingQueue` or a `ConcurrentHashMap`.
2. A `volatile` field, or an atomic class such as `AtomicLong`.
3. A lock.
4. An access mode of a VarHandle.

The fourth tool needs three conditions. The code is a low-level building block, such as a queue. A measurement shows that the cost of `volatile` is a problem. And a jcstress test covers the code.

Measure first, because the result can surprise you. `WriteCostDemo` times 100,000,000 writes of one field by one thread, for three modes. The last three runs of one launch on the test Mac printed:

```text
run 3: setOpaque   38 ms   setRelease   61 ms   setVolatile   30 ms
run 4: setOpaque   38 ms   setRelease   61 ms   setVolatile   30 ms
run 5: setOpaque   38 ms   setRelease   61 ms   setVolatile   30 ms
```

In three launches, the release write took 60 to 65 ms, and the volatile write took 30 to 33 ms. On this Mac, the weaker mode was the slower one in this loop. A different processor can give a different order, and no run for this lesson used an x86 computer. A loop this small is also a rough test.

The classes of the JDK use the modes. [FutureTask]({FUTURE}) keeps its state behind a VarHandle, with `compareAndSet` and `setRelease`.

A VarHandle is also the supported replacement for the memory methods of `sun.misc.Unsafe`, an internal class of the JDK. JDK 23 deprecated those methods for removal ([JEP 471]({JEP471})). JDK 24 prints a warning at their first use ([JEP 498]({JEP498})).

Next action: run the box below, and read runs 3 to 5."""

rows5 = [("setOpaque", 38, "38 ms", "sky"), ("setRelease", 61, "61 ms", "sky"), ("setVolatile", 30, "30 ms", "sky")]
aria5 = ("Bars: the time of 100 million writes of one field by one thread, in milliseconds. setOpaque: 38. setRelease: 61. setVolatile: 30.")
FIG5 = figure("On the test Mac, 100 million release writes took 61 ms, and 100 million volatile writes took 30 ms",
              "The time of 100,000,000 writes of one field by one thread, in milliseconds, for three access modes.",
              bars(rows5, 65, aria5, accent=1), bars(rows5, 65, aria5, accent=1, wide=False),
              "Run 4 of one launch of `WriteCostDemo`. In 15 runs: `setOpaque` 20 to 45 ms, `setRelease` 60 to 65 ms, `setVolatile` 30 to 33 ms. With only the C1 compiler, each mode took 128 to 136 ms.")

# ------------------------------------------------------------------ the record
L = {
 "id": "jmm-06",
 "format": 2,
 "title": "VarHandles and memory ordering modes",
 "minutes": 70,
 "goal": "By the end, you can name the four access modes of a VarHandle and the promise of each one. You can give data to a second thread with a release and an acquire. You can say why application code almost never needs these modes.",
 "before": [
  {"id": "jmm-01", "idea": "A loop that reads a plain field can keep one value. Two threads that each write one field and then read the other field can both read the old value."},
  {"id": "jmm-02", "idea": "A release and an acquire of the same variable are a happens-before link: the reader sees the earlier writes of the writer."},
  {"id": "jmm-03", "idea": "A `volatile` field makes each read and each write of that field a volatile access."}
 ],
 "warmup": {
  "q": "One thread writes one `long` field 100,000,000 times through a VarHandle. Which write took more time on the test Mac, a Mac with an ARM processor: `setRelease` or `setVolatile`?",
  "options": ["`setVolatile`: about two times the time", "`setRelease`: about two times the time", "The two took the same time", "`setVolatile`: about 100 times the time"],
  "answer": 1,
  "why": "On the test Mac, 15 runs of `WriteCostDemo` gave 60 to 65 ms for `setRelease` and 30 to 33 ms for `setVolatile`. Release is a weaker mode, and it is not a cheaper `volatile` on each processor. Measure on the processor of your production servers. Your times will be different."
 },
 "sections": [
  {"h": "A VarHandle puts the access mode on each access, and not on the field", "body": S0, "figure": FIG0,
   "refs": [{"title": "VarHandle (Java SE 25 API)", "url": VH, "kind": "docs"}],
   "try": {"title": "Read a volatile field with a plain get", "minutes": 4,
    "steps": ["Read `PlainGetDemo`, and write your guess: does the worker see the write?",
              "Run the command of the box from the `labs` folder. The loop of the worker uses `CLOSED.get(shop)`.",
              "Change the argument to `opaque`, and then to `field`, and run the demo each time."],
    "code": jv("PlainGetDemo", " -Pargs=plain"),
    "expect": "With `plain`, the demo prints `worker still in its loop 3 s after the write? true`. With `opaque` and with `field`, the worker prints the number of its spins, and the last line ends with `false`. On the test Mac, three runs of each case gave these results, with about 3.1 billion spins."}},
  {"h": "Four access modes: each mode adds one promise", "body": S1, "figure": FIG1,
   "refs": [{"title": "jcstress sample BasicJMM_07_Consensus: plain, volatile, and release with acquire", "url": J07, "kind": "read"}],
   "try": {"title": "Write one variable, then read the other, in four modes", "minutes": 4,
    "steps": ["Read `ModesDemo`, and write your guess for each mode: can the two threads read 0?",
              "Run the command of the box from the `labs` folder.",
              "Compare the columns `release/acquire` and `volatile` in the three runs."],
    "code": jv("ModesDemo"),
    "expect": "The column `volatile` shows 0 in each run. The three other columns show counts above 0. On the test Mac, 9 runs gave 1,122 to 134,390 for plain, 9,092 to 88,026 for opaque, and 1 to 168 for release and acquire. Your counts will be different, and a 0 for release and acquire in one run is also a legal result."}},
  {"h": "A loop needs opaque, or a stronger mode, to see a write", "body": S2, "figure": FIG2,
   "try": {"title": "Hand over transfers through three slots", "minutes": 5,
    "steps": ["Read `HandoffDemo`, and write your guess for each slot: does it keep going for 3 seconds?",
              "Run the command of the box from the `labs` folder. It uses the plain slot.",
              "Change the argument to `opaque`, and then to `release`, and run the demo each time."],
    "code": jv("HandoffDemo", " -Pargs=plain"),
    "expect": "The plain slot prints `stuck after ... handoffs`. On the test Mac it stopped after 42,840 to 58,550 handoffs, in three runs. The two other slots print a count of millions and `0 with wrong fields`. The Kotlin twin of the plain slot did not stop in four runs, so a plain slot that keeps going is also a legal result."}},
  {"h": "Release and acquire deliver the data with the flag", "body": S3, "figure": FIG3,
   "refs": [{"title": "jcstress sample BasicJMM_06_Causality: plain, opaque, volatile, and release with acquire", "url": J06, "kind": "read"}],
   "try": {"title": "Count the reports that arrive empty", "minutes": 4,
    "steps": ["Read `ReadyFlagDemo`, and find the two lines that differ between `opaque()` and `releaseAcquire()`.",
              "Run the command of the box from the `labs` folder.",
              "Write the highest count of each column in the three runs."],
    "code": jv("ReadyFlagDemo"),
    "expect": "The columns `release/acquire` and `volatile` show 0 in each run. The columns `plain` and `opaque` show counts above 0. On the test Mac, 9 runs gave 556 to 4,991 for plain and 646 to 2,420 for opaque. Your counts will be different. On an x86 computer, the jcstress sample records 0 for opaque."}},
  {"h": "A test on one computer cannot prove a mode", "body": S4, "figure": FIG4,
   "refs": [{"title": "jcstress: the stress tests of OpenJDK for code with threads (README and samples)", "url": JCS, "kind": "read"}],
   "try": {"title": "Run the two demos with only C1", "minutes": 4,
    "steps": ["Run the first command of the box from the `labs` folder. It runs `ReadyFlagDemo` with only the C1 compiler.",
              "Run the second command. It runs `ModesDemo` with only the C1 compiler.",
              "Compare the columns `opaque` and `release/acquire` with your earlier runs of the two demos."],
    "code": {"lang": "bash", "title": "Two Java files, one JVM flag", "src": "java -XX:TieredStopAtLevel=1 jmm/src/demo/java/workbench/jmm/l06/ReadyFlagDemo.java\njava -XX:TieredStopAtLevel=1 jmm/src/demo/java/workbench/jmm/l06/ModesDemo.java\n"},
    "expect": "On the test Mac, the columns `opaque`, `release/acquire` and `volatile` showed 0 in each of 9 runs of each demo. The column `plain` still showed counts: 842 to 2,381 for the flag, and 1,894 to 6,835 for the two zeros. Your counts can be different, and a count above 0 for a weak mode is also a legal result."}},
  {"h": "Use an access mode only after a measurement, and almost never", "body": S5, "figure": FIG5,
   "refs": [{"title": "JEP 498: Warn upon Use of Memory-Access Methods in sun.misc.Unsafe", "url": JEP498, "kind": "read"}],
   "try": {"title": "Time the write of three modes", "minutes": 3,
    "steps": ["Write your guess: which of `setOpaque`, `setRelease` and `setVolatile` takes the most time on your computer?",
              "Run the command of the box from the `labs` folder.",
              "Read runs 3 to 5. The first runs include the work of the JIT compiler."],
    "code": jv("WriteCostDemo"),
    "expect": "On the test Mac, runs 3 to 5 of three launches gave these times. `setOpaque`: 37 to 38 ms. `setRelease`: 60 to 61 ms. `setVolatile`: 30 ms. The Kotlin twin gave the same order. Your times will be different, and on a different processor the order can be different."}}
 ],
 "analogy": "A shop sends its parcels with a courier. A parcel with no label goes the way that is fastest for the courier: it can arrive late, or after a later parcel. A label is a promise of the courier for one parcel. \"Deliver this one for sure\" is the opaque mode. \"Deliver each earlier parcel before this one\" is a release, and the receiver who signs for the parcel is the acquire. \"Write each parcel into one central book\" is volatile.\n\nThe picture breaks at the price. A stronger label of a real courier costs more. On the test Mac, the release write took two times the time of the volatile write.",
 "in_your_world": "You will read these modes more frequently than you write them. They are in the source of `java.util.concurrent`, in queue libraries, and in code that moves away from `sun.misc.Unsafe`. In a service, a `volatile` field, an atomic class or a concurrent collection does the job.\n\nSometimes a profile points at one field with many writes. Then test the change with jcstress, on the processor type of your production servers.",
 "mistake": "The usual mistake is this sentence: \"Release and acquire are `volatile` at a lower price.\" They promise less. Two threads that each write a flag and then read the flag of the other thread can both read the old value. On the test Mac, that came in 1 to 168 trials of 262,144. The price was also not lower there: 60 to 65 ms against 30 to 33 ms for 100 million writes.\n\nThe second mistake is a mix of modes on one field with no plan. In `PlainGetDemo`, a plain `get` of a `volatile` field left the worker in its loop.",
 "compare": {
  "title": "The same release and acquire with AtomicReference, in Java and in Kotlin",
  "java": {"title": "LatestBatch.java", "src": "final class LatestBatch {\n    private final AtomicReference<Batch> latest = new AtomicReference<>();\n\n    // the writer: build the batch with plain writes, then release it\n    void publish(Batch b) { latest.setRelease(b); }\n\n    // a reader: an acquire read gets the fields of the batch as the writer set them\n    Batch current() { return latest.getAcquire(); }\n\n    // many writers, and only the first one wins: compareAndSet, with volatile rules\n    boolean publishFirst(Batch b) { return latest.compareAndSet(null, b); }\n}"},
  "kotlin": {"title": "LatestBatch.kt", "src": "class LatestBatch {\n    private val latest = AtomicReference<Batch?>(null)\n\n    // the writer: build the batch with plain writes, then release it\n    fun publish(b: Batch) = latest.setRelease(b)\n\n    // a reader: an acquire read gets the fields of the batch as the writer set them\n    fun current(): Batch? = latest.getAcquire()\n\n    // many writers, and only the first one wins: compareAndSet, with volatile rules\n    fun publishFirst(b: Batch): Boolean = latest.compareAndSet(null, b)\n}"},
  "note": "A batch is a group of records that one thread builds and other threads read. The two versions are the same three calls on the same class of the JDK. Kotlin has no syntax of its own for access modes on the JVM. `@Volatile` gives the volatile mode, and each other mode is a call of a JDK class.\n\nAn atomic class is the readable form of the modes: no lookup and no cast, for the price of one more object for each field. A VarHandle call also works from Kotlin. The Kotlin twins of the demos use `VarHandle` with an `as` cast, and they ran on the test Mac with Kotlin 2.4. Use a VarHandle when the additional object is a real cost, such as in the nodes of a queue with millions of entries."
 },
 "worked": {
  "title": "A counter with one writer: is the opaque mode enough?",
  "steps": [
   {"say": "A worker thread counts the payments that it processed. A dashboard thread reads the count each 15 seconds. The count is an `AtomicLong`. Write what the reader needs from the count, before you read the next step.",
    "code": "final class WorkerStats {\n    private final AtomicLong processed = new AtomicLong();\n\n    void onPayment() { processed.incrementAndGet(); }   // the worker thread, one time for each payment\n    long processed() { return processed.get(); }         // the dashboard thread, each 15 s\n}",
    "lang": "java", "alt_lang": "kotlin",
    "alt_code": "class WorkerStats {\n    private val processed = AtomicLong()\n\n    fun onPayment() { processed.incrementAndGet() }    // the worker thread, one time for each payment\n    fun processed(): Long = processed.get()            // the dashboard thread, each 15 s\n}"},
   {"say": "Only one thread writes, so the increment does not need to be one atomic step. The reader needs a `long` that arrives in one piece, and a count that moves. It reads no other data that depends on the count, so it needs no acquire. This is the promise of the opaque mode.", "code": "", "lang": ""},
   {"say": "Write the version with the weakest correct modes. `AtomicLong` has them as methods.",
    "code": "final class WorkerStats {\n    private final AtomicLong processed = new AtomicLong();\n\n    void onPayment() {\n        long next = processed.getPlain() + 1;      // 1. the one writer reads its own value: plain\n        processed.setOpaque(next);                 // 2. opaque: in one piece, and the reader sees it\n    }\n\n    long processed() {\n        return processed.getOpaque();              // 3. a recent value, in one piece\n    }\n}",
    "lang": "java", "alt_lang": "kotlin",
    "alt_code": "class WorkerStats {\n    private val processed = AtomicLong()\n\n    fun onPayment() {\n        val next = processed.getPlain() + 1        // 1. the one writer reads its own value: plain\n        processed.setOpaque(next)                  // 2. opaque: in one piece, and the reader sees it\n    }\n\n    fun processed(): Long = processed.getOpaque()  // 3. a recent value, in one piece\n}"},
   {"say": "Measure the gain. A test for this lesson made 100,000,000 increments on one thread of the test Mac. `incrementAndGet` took 198 to 204 ms, and the pair of `getPlain` and `setOpaque` took 61 to 68 ms. That is a gain of about 1.4 nanoseconds for a payment. A worker that processes 5,000 payments in a second gains 7 microseconds in that second.", "code": "", "lang": ""},
   {"say": "Now measure the risk. The same test let two threads call the opaque version, with 10,000,000 payments each. The count ended at 10,022,177 to 10,543,252, and not at 20,000,000. No line of the code shows the rule of one writer. Keep `incrementAndGet` until a measurement points at this line. For many writers, use `LongAdder`.", "code": "", "lang": ""}
  ]
 },
 "lab": {
  "title": "A payment slot and a kill switch with access modes",
  "minutes": 15,
  "files": [f"{lab}/main/{P}/SettlementSlot.java", f"{lab}/main/{P}/KillSwitch.java"],
  "run": "./gradlew :jmm:test --tests 'workbench.jmm.l06.*'",
  "steps": [
   "Read the three classes. `Settlement` is a payment record with plain fields, `SettlementSlot` is a slot for one item, and `KillSwitch` stops new card payments.",
   "Run the tests, and read the messages. On the test Mac, all seven tests failed.",
   "Write `SettlementSlot.offer` and `poll` with the handle `ITEM`. Read the slot with `getAcquire`, and write it with `setRelease`.",
   "In `KillSwitch`, add a `private static final VarHandle` for the field `reason`. Then write `trip` with `compareAndSet`, and the two read methods with `getAcquire`.",
   "Run the tests three times, and write the result of each run."
  ],
  "hints": [
   "A VarHandle call takes the object first, and its result needs a cast: `(Settlement) ITEM.getAcquire(this)` and `ITEM.setRelease(this, s)`.",
   "`offer` reads the slot in a spin loop of the producer, so a plain read is not enough there. The acquire is also the partner of the release with which the consumer empties the slot.",
   "`REASON.compareAndSet(this, null, why)` returns `true` only for the caller that found `null`. It has the rules of a volatile read and write, so a later acquire read gets the reason of the winner."
  ],
  "done_when": "All seven tests in `VarHandleModesTest` pass in three runs in sequence."
 },
 "drill": {
  "title": "Write a release and an acquire from memory",
  "minutes": 5,
  "prompt": "Close this page. Write the class `ReportBox` with plain fields `total` and `count`, and a plain field `ready` that only a VarHandle reads and writes. Add a method `publish(total, count)` for the writer, and a method `tryRead()` that returns `null` until the report is ready. Put a number on each of the four steps. Then compare your code with the answer, and check the variable of your release and of your acquire.",
  "answer": {"lang": "java", "src": "final class ReportBox {\n    private static final VarHandle READY;\n    static {\n        try {\n            READY = MethodHandles.lookup().findVarHandle(ReportBox.class, \"ready\", boolean.class);\n        } catch (ReflectiveOperationException e) {\n            throw new ExceptionInInitializerError(e);\n        }\n    }\n\n    private long total;          // plain: the release carries it\n    private int count;\n    private boolean ready;       // a plain field, used only through READY\n\n    void publish(long total, int count) {      // one writer, one time\n        this.total = total;                     // 1. plain writes of the data\n        this.count = count;\n        READY.setRelease(this, true);           // 2. the release carries the writes before it\n    }\n\n    String tryRead() {\n        if (!(boolean) READY.getAcquire(this)) return null;   // 3. the acquire, on the same variable\n        return count + \" payments, \" + total + \" cents\";       // 4. it sees the data\n    }\n}",
             "alt": {"lang": "kotlin", "src": "class ReportBox {\n    private var total = 0L       // plain: the release carries it\n    private var count = 0\n    private var ready = false    // a plain field, used only through READY\n\n    fun publish(total: Long, count: Int) {      // one writer, one time\n        this.total = total                      // 1. plain writes of the data\n        this.count = count\n        READY.setRelease(this, true)            // 2. the release carries the writes before it\n    }\n\n    fun tryRead(): String? {\n        if (!(READY.getAcquire(this) as Boolean)) return null   // 3. the acquire, on the same variable\n        return \"$count payments, $total cents\"                   // 4. it sees the data\n    }\n\n    companion object {\n        private val READY: VarHandle = MethodHandles.lookup()\n            .findVarHandle(ReportBox::class.java, \"ready\", Boolean::class.javaPrimitiveType)\n    }\n}"}}
 },
 "recap": [
  "A VarHandle names the access mode in each call. The mode of the call wins over the declaration of the field.",
  "The four modes are a ladder: plain, opaque, release with acquire, volatile. Each mode adds one promise.",
  "A read in a spin loop needs the opaque mode or a stronger one. The plain slot of the demo stopped after 58,550 handoffs at most.",
  "Release and acquire on one variable deliver the earlier writes with the flag. Opaque does not: 646 to 2,420 empty reports in a run.",
  "A clean test proves no mode. With only C1, the faults did not show, and the lab tests passed with the wrong mode.",
  "In application code, use `java.util.concurrent`, `volatile`, atomic classes and locks. Measure before you use a weaker mode."
 ],
 "quiz": [
  {"q": "A field is declared `volatile`. A loop reads it with `HANDLE.get(obj)`. What kind of read is that?",
   "options": ["A volatile read, because the declaration of the field wins", "A plain read, because the mode of the call wins", "An opaque read, the default of each VarHandle method", "No read: the call does not compile for a `volatile` field"],
   "answer": 1,
   "why": "The Javadoc says that the access mode overrides the declaration. In `PlainGetDemo`, a worker that read a `volatile` field with `get` was still in its loop 3 seconds after the write, in three runs."},
  {"q": "Thread A writes `x` and then reads `y`. Thread B writes `y` and then reads `x`. Each write is a `setRelease`, and each read is a `getAcquire`. What did `ModesDemo` show for \"the two threads read 0\"?",
   "options": ["0 trials in each run, the same as with volatile", "About half of the trials in each run", "1 to 168 trials of 262,144 in a run", "A `WrongMethodTypeException` in the first trial"],
   "answer": 2,
   "why": "Release and acquire order the writes before a release and the reads after an acquire. They do not keep a read after an earlier write of the same thread to a different variable. Only the volatile mode gave 0 in each run."},
  {"q": "A writer fills a report with plain writes and then calls `READY.setOpaque(report, true)`. A reader sees `true` through `getOpaque`, and reads the report. Can the report be empty?",
   "options": ["Yes: opaque orders only the accesses of the flag", "No: opaque and release are the same on each processor", "No: the reader saw the flag, so the data is there", "Only when the flag has the type `long`"],
   "answer": 0,
   "why": "The opaque mode promises nothing about other variables. On the test Mac, `ReadyFlagDemo` gave 646 to 2,420 empty reports in a run of 1,048,576 trials. With `setRelease` and `getAcquire`, the count was 0 in each run."},
  {"q": "With only the C1 compiler, `ReadyFlagDemo` showed 0 for opaque in 9 runs. What does that prove about `setOpaque` as a way to deliver data?",
   "options": ["That opaque is safe on a computer with an ARM processor", "That opaque is safe with each JIT compiler of HotSpot", "That the demo counts the wrong thing", "Nothing: the default setting showed the fault"],
   "answer": 3,
   "why": "The same code gave 646 to 2,420 faults in a run with the default setting. A count of 0 shows only that this setting did not produce the fault. The promise comes from the mode, and not from a test run."},
  {"q": "A worker loops with `while (!stop) {}` on a plain field, and a second thread sets `stop`. Which is the weakest access mode of the read that makes the loop see the write?",
   "options": ["Plain", "Opaque", "Release and acquire", "Volatile"],
   "answer": 1,
   "why": "The JIT compiler can read a plain field one time for the loop, so the loop can run with no end. In the opaque mode each read happens, so the loop sees a new value. The loop reads no other data, so it needs no stronger mode.",
   "from": "jmm-01"}
 ],
 "flashcards": [
  {"front": "What is a VarHandle?", "back": "A typed handle to one field or array element. Each of its methods reads or writes the variable in one access mode. It came with JDK 9."},
  {"front": "Name the four access modes, from the weakest to the strongest.", "back": "Plain, opaque, release with acquire, volatile. Each one keeps the promises of the modes below it."},
  {"front": "What does the opaque mode promise?", "back": "Each access happens, in the order of the program, for that one variable. It promises nothing about other variables."},
  {"front": "What do a release write and an acquire read promise?", "back": "A reader whose acquire sees the released value also sees the writes that the writer made before the release."},
  {"front": "What does volatile add to release and acquire?", "back": "One total order of all volatile accesses. So two threads that each write one variable and read the other cannot both read the old value."},
  {"front": "A field is `volatile`, and the code reads it with `HANDLE.get(obj)`. Which mode does the read have?", "back": "Plain. The mode of the call wins over the declaration."},
  {"front": "Which tool can test code with access modes?", "back": "jcstress, on an ARM computer and on an x86 computer. A unit test on one computer cannot show a missing promise."}
 ],
 "terms": [
  {"term": "VarHandle", "plain": "A typed handle to a field or an array element. Its methods read and write the variable in a chosen access mode."},
  {"term": "Access mode", "plain": "The memory rules of one read or one write: plain, opaque, release or acquire, or volatile."},
  {"term": "Opaque", "plain": "A mode in which each access happens, in the order of the program, for one variable. It orders no other variable."},
  {"term": "Release and acquire", "plain": "A pair of modes. The writes before a release are visible to a thread whose acquire sees the released value."},
  {"term": "Signature-polymorphic method", "plain": "A method that takes its types from each call: the arguments and the cast of the result. `VarHandle.get` is one."},
  {"term": "Store buffering", "plain": "The test in which each of two threads writes one variable and then reads the other. The two can read the old value in each mode below volatile."},
  {"term": "jcstress", "plain": "The tool of OpenJDK that runs methods against each other on threads, millions of times, and counts each result."}
 ],
 "explain_back": {
  "prompt": "A colleague wants to change each `volatile` field of the shop program to a release and an acquire of a VarHandle, \"because it is faster\". Say what the change gives, what it risks, and what you do in its place.",
  "answer": "The gain is not sure. On the test Mac, 100 million release writes took 60 to 65 ms, and 100 million volatile writes took 30 to 33 ms. A program that writes a field some thousand times in a second sees no difference on any processor. The risk is real, because release and acquire promise less than volatile. They are enough for one writer that gives data through one variable. They are not enough for two flags, where each thread writes its own flag and reads the flag of the other thread. A test on one computer can pass with the wrong mode: with only C1, the demos showed no fault. I keep `volatile` and the atomic classes. I use a weaker mode only for one path that a measurement points at, with a jcstress test on ARM and on x86."
 },
 "deeper": {
  "minutes": 6,
  "body": "Four more facts are useful after the rules are clear.\n\nThe first fact: the [Javadoc](" + VH + ") relates the modes to the memory model of C and C++. It calls the volatile mode compatible with `memory_order_seq_cst`, and the acquire mode compatible with `memory_order_acquire`. This helps when you read C++ or Rust code.\n\nThe second fact: a VarHandle has static fence methods, such as `fullFence()`, `acquireFence()`, `releaseFence()` and `storeStoreFence()`. A fence orders the accesses of one thread around one point of the code, with no variable. Fences are more difficult to use correctly than modes.\n\nThe third fact: a VarHandle is not only for fields. `MethodHandles.arrayElementVarHandle(String[].class)` gives the modes for the elements of an array. A `volatile` array cannot do that, because `volatile` covers only the reference to the array.\n\nThe fourth fact: `compareAndSet` has weaker variants, such as `weakCompareAndSetPlain`. The Javadoc says that a weak variant can fail when the value matches, so it belongs in a loop that tries again.\n\nFor the model behind the modes, read [Using JDK 9 Memory Order Modes](" + J9MM + ") by Doug Lea. To test your slot from the lab, the [README of jcstress](" + JCS + ") shows how to make a test project. No run for this lesson used jcstress."
 },
 "sources": [
  {"title": "VarHandle (Java SE 25 API): the definitions of the access modes", "url": VH},
  {"title": "JEP 193: Variable Handles", "url": JEP193},
  {"title": "jcstress samples of OpenJDK: BasicJMM_06_Causality and BasicJMM_07_Consensus", "url": J06},
  {"title": "JDK 25 source, jdk.internal.misc.Unsafe: the Java bodies of the opaque, acquire and release methods", "url": UNSAFE},
  {"title": "Using JDK 9 Memory Order Modes, Doug Lea", "url": J9MM}
 ]
}
out = ROOT / "content/lessons/jmm-06.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
