"""Lesson jmm-01, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/jmm01.py

Each number in this lesson comes from a run on the test Mac (Apple M2 Max, 12 cores, macOS 27.0.1,
OpenJDK 25.0.5). The runs are listed in brief/retrofit/jmm-01.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, figure

lab = "labs/jmm/src"
P = "java/workbench/jmm/l01"
K = "kotlin/workbench/jmm/l01"
read = lambda p: (ROOT / p).read_text()
demo = lambda name: f"./gradlew :jmm:demo -Pmain=workbench.jmm.l01.{name}"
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

JCS = "https://github.com/openjdk/jcstress/blob/master/jcstress-samples/src/main/java/org/openjdk/jcstress/samples/jmm/basic"
JLS = "https://docs.oracle.com/javase/specs/jls/se25/html/jls-17.html"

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
C0 = pair('''static boolean stop;                 // a plain field

Thread worker = new Thread(() -> {
    long spins = 0;
    while (!stop) spins++;           // one pass stands for one small job
    System.out.println("worker saw stop");
});
worker.start();
Thread.sleep(1_000);
stop = true;                         // main asks the worker to stop''', '''var stop = false                     // a plain property

val worker = thread {
    var spins = 0L
    while (!stop) spins++            // one pass stands for one small job
    println("worker saw stop")
}
Thread.sleep(1_000)
stop = true                          // main asks the worker to stop''')
C0FIX = pair("static volatile boolean stop;", "@Volatile var stop = false")

S0 = f"""Run `StopFlagDemo`, and the worker thread never stops. The worker counts in a loop until the shared field `stop` is `true`. `main` waits one second, and then it sets the field.

{C0}

On the test Mac (Apple M2 Max, 12 cores, JDK 25), each of three launches printed these lines:

```text
main set stop = true
worker still running 3 s later? true
```

`main` wrote `true`. Three seconds later, the worker still read `false`. The program printed no exception and no warning. One core of the processor stayed busy with a loop that cannot end.

The subject here is visibility: can a read in one thread see a write of a second thread? For a plain field, Java gives no promise. The Java Memory Model (JMM) is the part of the Java rules that says what one thread can see of the writes of other threads. It promises visibility only when something links the two threads.

The shortest link is one word on the field:

{C0FIX}

`volatile` marks a field that threads share. Each read of a `volatile` field gets the newest value, so the loop reads the field again in each pass. With this change, the worker stopped in three runs of three on the test Mac. Kotlin has no `volatile` keyword. The annotation `@Volatile` does the same job.

Does `volatile` make the loop slow? In this demo, it does not. With the `volatile` field, the worker did 3.0 to 3.1 billion passes in its one second. That number comes from one small loop on one computer. Your number will be different.

Next action: run the box below, and write what you expect before the first run."""

def time_wide():
    s = Svg(700, 176, "Timeline with two rows. In the row of main, three steps: main starts the worker at 0 seconds, sets stop to true "
            "at 1 second, and its join returns at 4 seconds. In the row of the worker, one long card: the loop still runs at 4 seconds.")
    s.text(12, 50, "main", "lbl", "start").text(12, 114, "worker", "lbl", "start")
    s.card(80, 24, 180, 46, "start the worker", "sky", sub="0 s")
    s.card(290, 24, 180, 46, "stop = true", "sky", sub="1 s")
    s.card(500, 24, 180, 46, "join(3 s) returns", "sky", sub="4 s")
    s.card(80, 88, 600, 46, "the loop still runs", "acc", sub="3 s after the write, the worker reads stop as false")
    s.line(80, 152, 680, 152, "ln", head=True)
    s.text(380, 170, "time", "cap mute")
    return s.svg()

def time_phone():
    s = Svg(340, 214, "Timeline from top to bottom. Main starts the worker at 0 seconds, sets stop to true at 1 second, and its join "
            "returns at 4 seconds. Next to these three steps, one tall card: the loop of the worker still runs.")
    s.text(85, 16, "main", "cap sm mute").text(255, 16, "worker", "cap sm mute")
    s.card(10, 26, 150, 46, "start worker", "sky", sub="0 s")
    s.card(10, 84, 150, 46, "stop = true", "sky", sub="1 s")
    s.card(10, 142, 150, 46, "join returns", "sky", sub="4 s")
    s.card(180, 26, 150, 162, "loop still runs", "acc", sub="it reads false")
    s.text(170, 208, "time goes down", "cap sm mute")
    return s.svg()

FIG0 = figure("Three seconds after main set the flag, the worker was still in the loop",
              "The steps of `main` and of the worker thread in `StopFlagDemo`, in the order of time.",
              time_wide(), time_phone(),
              "Three launches on the test Mac (Apple M2 Max, 12 cores, JDK 25) gave this result. With a `volatile` flag, the worker stopped in each run.")

# ------------------------------------------------------------------ part 2
S1 = f"""Turn off the JIT compiler, and the same program stops. The JIT (just-in-time) compiler is the part of the JVM that turns code that runs frequently into machine code. With the flag `-Xint`, the JVM uses only its interpreter, which runs the bytecode one instruction at a time. On the test Mac, the interpreter run printed:

```text
worker saw stop after 243,777,532 spins
main set stop = true
worker still running 3 s later? false
```

The worker stopped in three runs of three, after 229 to 246 million passes. The computer, the processor and the memory were the same as in the run that hangs. Only the compiler changed.

Which compiler? HotSpot, the JVM of the standard JDK, has two JIT compilers. C1 compiles fast and optimizes little. C2 compiles the code that runs most, and it optimizes much more. With C1 only (`-XX:TieredStopAtLevel=1`), the worker also stopped in three runs of three. The loop hangs only when C2 is on.

What does C2 do? `javac` did not move the read. On the test Mac, `javap -c` showed the read of `stop` (`getstatic`) inside the loop.

C2 sees that no line of the loop writes `stop`. So C2 can read the field one time, before the loop, and keep the value in a register. This change has a name: hoisting. A comment in the [jcstress samples of OpenJDK]({JCS}/BasicJMM_04_Progress.java) describes the result:

```text
// what you wrote            // what the compiled code can do
while (!stop) {{              if (!stop) {{
    spins++;                     while (true) {{ spins++; }}
}}                            }}
```

Why is that legal? Each optimizer of the JVM follows one rule: it can change the code in each way that one thread, alone, cannot see. If no second thread exists, `stop` cannot change in the loop, so one read is enough. The [Java Language Specification]({JLS}#jls-17.3) says the same about a loop on a plain field: the compiler is free to read the field one time.

The limit of this evidence: nobody read the machine code of C2 for this lesson. The evidence is the three runs. The loop hangs with C2, and it stops with no C2.

Next action: run the box below, and write which of the three runs hangs."""

M0 = "Table with three rows. With the interpreter only, the worker stops after 229 to 246 million passes. With the C1 compiler only, the worker stops after 2.5 to 2.7 billion passes. With C1 and C2, the default, the worker never stops."
FIG1 = figure("The loop hangs only when the C2 compiler is on",
              "Three ways to run `StopFlagDemo` with the plain flag, and what the worker did in three runs of each.",
              table([("Interpreter only: -Xint", "stops", "229 to 246 million passes", "mint"),
                     ("C1 only: TieredStopAtLevel=1", "stops", "2.5 to 2.7 billion passes", "mint"),
                     ("C1 and C2: the default", "never stops", "still in the loop after 3 s", "acc")], True, M0,
                    ("How the JVM runs the loop", "The worker"), 280, 280),
              table([("Interpreter", "stops", None, "mint"), ("C1 only", "stops", None, "mint"),
                     ("C1 and C2", "never stops", None, "acc")], False, M0, ("The JVM runs", "The worker"), 155, 155),
              "Measured on the test Mac with the plain flag. The passes are the count that the worker printed after one second of work.")

# ------------------------------------------------------------------ part 3
S2 = """The old value of `stop` lives in a register, and not in a cache. A usual explanation blames the cache: each core keeps a copy of `stop`, and the copy of the worker stays old. The runs above show that this explanation is wrong. The interpreter run and the C1 run used the same caches, and the worker stopped.

A core is the part of the processor that runs one thread at a time. A value can be in three places in a core:

- A cache is a small, fast memory with copies of the data that the core used recently. The hardware keeps the caches in agreement. When one core writes a value, the copies of the other cores become invalid. This rule is cache coherence.
- A store buffer is a small queue. A write waits there on its way to the cache, and the core continues with its next instruction.
- A register is a storage slot for the code that runs on the core. It is the fastest place for a value. No hardware rule updates a register when memory changes.

How fast does a write arrive when the loop reads the field? A test for this lesson used a `volatile` flag. It measured the time from the write in `main` to the end of the loop. In 15 runs on the test Mac, that time was between 709 and 29,375 nanoseconds. No cache and no store buffer kept the old value for 3 seconds.

The register is different. C2 copied `stop` into a register one time, and the compiled loop reads only the register. `main` cannot write to a register of a second core. So the old value stays for as long as the loop runs.

The figure shows each place 3 seconds after the write. Only one place holds `false`.

Next action: do the box below, and name the place that kept the old value."""

def core_fig(wide):
    label = ("Two cores above the shared memory. The core of the worker has a register with stop = false, an empty store buffer and "
             "a cache with stop = true. The core of main has an empty store buffer and a cache with stop = true. The shared memory "
             "has stop = true. Only the register of the worker holds the old value.")
    if wide:
        s = Svg(700, 214, label)
        s.text(180, 16, "Core of the worker thread", "cap mute").text(520, 16, "Core of the main thread", "cap mute")
        for x, reg, hue in ((30, "Register: stop = false", "acc"), (370, "Register: not used for stop", "stone")):
            s.card(x, 26, 300, 36, reg, hue)
            s.card(x, 72, 300, 36, "Store buffer: empty", "stone")
            s.card(x, 118, 300, 36, "Cache: stop = true", "butter")
        s.card(30, 168, 640, 36, "Memory that all cores share: stop = true", "butter")
        return s.svg()
    s = Svg(340, 232, label)
    s.text(87, 16, "Worker core", "cap sm mute").text(253, 16, "Main core", "cap sm mute")
    for x, reg, hue in ((10, "stop = false", "acc"), (175, "no copy of stop", "stone")):
        s.card(x, 26, 155, 44, "Register", hue, sub=reg)
        s.card(x, 78, 155, 44, "Store buffer", "stone", sub="empty")
        s.card(x, 130, 155, 44, "Cache", "butter", sub="stop = true")
    s.card(10, 186, 320, 36, "Shared memory: stop = true", "butter")
    return s.svg()

FIG2 = figure("The caches hold true, and the worker reads false from a register",
              "The three places for a value in each core, and the shared memory, 3 seconds after `main` wrote `stop = true`.",
              core_fig(True), core_fig(False),
              "The picture follows the runs: the loop stops with no C2, so the caches and the store buffers deliver the write. The register is the place that C2 chose.")

# ------------------------------------------------------------------ part 4
C3 = pair('''// thread A          // thread B
x = 1;               y = 1;
r1 = y;              r2 = x;''', '''// thread A          // thread B
x = 1                y = 1
r1 = y               r2 = x''')

S3 = f"""Run `ReorderDemo`, and two threads get a result that no order of their lines allows. The two threads share the fields `x` and `y`, and each field starts at 0:

{C3}

Play the four lines by hand. Mix the two threads in each way that you like, and keep the two lines of each thread in their order. The thread that reads last reads after the write of the other thread, so it reads 1. In each order, one thread or more reads 1. The result `r1 == 0` with `r2 == 0` is not possible.

`ReorderDemo` runs this test 524,288 times with plain fields, and then again with `volatile` fields. On the test Mac, one launch printed:

```text
run 1: both read 0 in 108,576 trials with plain fields, 0 with volatile fields (of 524,288)
run 2: both read 0 in   9,837 trials with plain fields, 0 with volatile fields (of 524,288)
run 3: both read 0 in  15,649 trials with plain fields, 0 with volatile fields (of 524,288)
```

Three launches gave nine runs. With plain fields, the two threads each read 0 in 9,837 to 108,576 trials. With `volatile` fields, the count was 0 in each run.

How can each thread read 0? The usual cause is the store buffer. Thread A puts `x = 1` into the store buffer of its core, and then it reads `y`: 0. Thread B does the same with `y` and `x`. The two writes arrive after the two reads.

For `volatile` fields, the JMM forbids this result. The [jcstress sample for this test]({JCS}/BasicJMM_07_Consensus.java) marks it as forbidden.

The limit of the test: it does not tell which layer swapped the lines. With `-Xint`, the plain count was 0 in nine runs on the test Mac. A probable cause: the interpreter runs many instructions between the write and the read, so the write leaves the store buffer first. The JIT compiler can also swap a write and a read of two different fields. The JMM permits the two causes.

Next action: run the box below, and write the plain count of each run."""

rows3 = [("Plain fields, run 1", 108_576, "108,576", "sky"), ("Plain fields, run 2", 9_837, "9,837", "sky"),
         ("Plain fields, run 3", 15_649, "15,649", "sky"), ("Volatile fields, each run", 0, "0", "mint")]
aria3 = ("Bars: with plain fields, the two threads each read 0 in 108,576 trials in run 1, in 9,837 trials in run 2 and in 15,649 "
         "trials in run 3, of 524,288 trials. With volatile fields, the count was 0 in each run.")
FIG3 = figure("With plain fields, each thread read 0 in up to 108,576 trials, and with volatile fields in none",
              "The number of trials of 524,288 in which `r1` and `r2` were 0, for one launch of `ReorderDemo`.",
              bars(rows3, 120_000, aria3, accent=0), bars(rows3, 120_000, aria3, accent=0, wide=False),
              "One launch on the test Mac. In nine runs, the plain count was between 9,837 and 108,576. Your counts will be different.")

# ------------------------------------------------------------------ part 5
C4 = pair('''while (!stop) {
    Thread.yield();   // new: one call in the loop
    spins++;
}''', '''while (!stop) {
    Thread.yield()    // new: one call in the loop
    spins++
}''')

S4 = f"""Do not trust a loop because it stops: one call in the loop can hide the bug. In the tests below, the field stays plain. Only the body of the loop changes:

{C4}

`Thread.yield()` tells the scheduler that the thread can give its core to a second thread. On the test Mac, three loop bodies with a call gave these results, in three runs each:

- With `Thread.yield()`, the worker stopped after about 8 million passes.
- With `Thread.sleep(1)`, the worker stopped after 671 to 677 passes.
- With `Thread.onSpinWait()`, the worker stopped after about 3.1 billion passes.

Why does the worker stop? A probable cause: C2 does not know what the call does, so the compiled code reads `stop` again after the call. That is a property of this JIT compiler in this JDK. It is no promise. The [Java Language Specification]({JLS}#jls-17.3) says that `sleep` and `yield` do not link threads. After such a call, the compiler does not have to read a field again.

This is how the bug passes each test and each code review. A log line in the loop is also a call. The loop works for two years. Then a teammate removes the log line, or a new JDK compiles the call in a different way. The thread hangs in production, and nobody changed the flag.

A loop that stops by luck is still wrong. Look for the link between the two threads: a `volatile` field, a lock or a `join()`. If you find no link, the loop has the bug, with a call or with no call.

Next action: do the box below, and see the bug hide."""

M4 = ("Table with four rows, each with the same plain flag. With no call in the loop, the worker never stops. With Thread.yield in the "
      "loop, the worker stops after about 8 million passes. With Thread.sleep of 1 millisecond, it stops after 671 to 677 passes. "
      "With Thread.onSpinWait, it stops after about 3.1 billion passes.")
FIG4 = figure("With a call in the loop, the worker stopped, and the flag was still plain",
              "Four loop bodies with the same plain flag, and what the worker did in three runs of each.",
              table([("No call", "never stops", "still in the loop after 3 s", "acc"),
                     ("Thread.yield()", "stops", "about 8 million passes", "mint"),
                     ("Thread.sleep(1)", "stops", "671 to 677 passes", "mint"),
                     ("Thread.onSpinWait()", "stops", "about 3.1 billion passes", "mint")], True, M4,
                    ("The call in the loop", "The worker"), 280, 280),
              table([("No call", "never stops", None, "acc"), ("Thread.yield()", "stops", None, "mint"),
                     ("Thread.sleep(1)", "stops", None, "mint"), ("Thread.onSpinWait()", "stops", None, "mint")], False, M4,
                    ("The call", "The worker"), 190, 120),
              "Measured on the test Mac with JDK 25. A loop that stops here has no promise from the Java Memory Model.")

# ------------------------------------------------------------------ part 6
C5 = pair('''// thread A          // thread B
x = 1;               r1 = y;
y = 1;               r2 = x;''', '''// thread A          // thread B
x = 1                r1 = y
y = 1                r2 = x''')

S5 = f"""Write your code to the Java Memory Model, and not to the computer on your desk. Three layers are between your code and the result that a second thread sees:

- `javac` keeps the order of your statements.
- The JIT compiler hoists reads, and it can swap reads and writes of different fields.
- The processor lets a write wait in a store buffer, and some processors reorder more.

Each layer follows the same rule: one thread, alone, sees no difference. A second thread can see one.

Your processor is one of many. An x86 processor (most laptops and servers) keeps the order of its writes. An ARM processor (phones, Apple Silicon Macs, many cloud servers) does not promise that order. `WriteOrderDemo` tests it. Thread A writes `x` and then `y`. Thread B reads `y` and then `x`:

{C5}

If thread B reads the new `y`, the write of `x` came earlier. So thread B must also read the new `x`. The test Mac has an ARM processor. In nine runs, thread B read the new `y` with the old `x` in 57 to 819 trials of 524,288. With `volatile` fields, the count was 0.

The [jcstress samples]({JCS}/BasicJMM_06_Causality.java) recorded 0 for this result on x86 and 0.68% on ARM. Those runs used reads that the compiler cannot reorder.

So a clean test on one computer proves little. The JMM is the contract above the three layers. It names the operations that link threads:

- a write and a read of one `volatile` field
- the release and the take of one lock
- `start()` and `join()` of a thread
- the classes of `java.util.concurrent`

With no link, the program has a data race. In a data race, two threads use one variable, one or more of them writes it, and nothing links the two accesses. Give each read of shared data a link to the write that it needs. Then the layers below are not your problem.

Next action: run the box below, and compare your count with the count of the test Mac."""

def stack(wide):
    label = ("Stack from top to bottom. Your code is at the top. Below it is the Java Memory Model, the contract that says what a "
             "second thread can see. Below the contract are three layers that can reorder: javac, the JIT compiler and the processor.")
    if wide:
        s = Svg(700, 190, label)
        s.card(250, 10, 200, 34, "Your code", "sky")
        s.line(350, 44, 350, 58, "ln", head=True)
        s.card(30, 64, 640, 46, "Java Memory Model: the contract", "acc", sub="what a second thread can see of your writes")
        s.card(30, 130, 200, 46, "javac", "stone", sub="keeps your order")
        s.card(250, 130, 200, 46, "JIT compiler", "stone", sub="hoists and swaps")
        s.card(470, 130, 200, 46, "Processor", "stone", sub="store buffers")
        return s.svg()
    s = Svg(340, 280, label)
    s.card(70, 10, 200, 34, "Your code", "sky")
    s.line(170, 44, 170, 58, "ln", head=True)
    s.card(10, 64, 320, 46, "Java Memory Model: the contract", "acc", sub="what a second thread can see")
    for i, (name, sub) in enumerate((("javac", "keeps your order"), ("JIT compiler", "hoists and swaps"), ("Processor", "store buffers"))):
        s.card(10, 122 + i * 52, 320, 44, name, "stone", sub=sub)
    return s.svg()

FIG5 = figure("Three layers can reorder your code, and one contract sets the limit for each of them",
              "Your code at the top, the contract below it, and the three layers that run the code.",
              stack(True), stack(False),
              "The Java Language Specification, chapter 17, is the text of the contract. It is the same text for each processor.")

# ------------------------------------------------------------------ the record
L = {
 "id": "jmm-01",
 "format": 2,
 "title": "Why your loop never stops: caches and reordering",
 "minutes": 65,
 "goal": "By the end, you can explain why a loop on a plain stop flag can run with no end. You can show that the cause is the JIT compiler and not a cache, and you can fix the loop with `volatile`.",
 "before": [
  {"id": "conc-01", "idea": "A thread is one path of work in a program, and all threads of a program share its memory."},
  {"id": "conc-02", "idea": "`join()` waits for a thread to end. `join(3_000)` waits 3 seconds at most."},
  {"id": "conc-03", "idea": "A race condition gives a wrong result with no exception, and a small test can hide it."}
 ],
 "warmup": {
  "q": "A worker thread runs `while (!stop) spins++;` on a plain `boolean` field. After one second, `main` sets `stop = true`. On a Mac with 12 cores and JDK 25, what does the worker do in the next 3 seconds?",
  "options": ["It stops in less than one millisecond", "It stops when the cache of its core gets the new value", "It runs for the full 3 seconds", "It throws an exception, because the field is not `volatile`"],
  "answer": 2,
  "why": "On the test Mac, the worker still ran 3 seconds after the write, in three launches of three. The C2 compiler can read a plain field one time and keep the value in a register. The caches are not the cause: with the interpreter only, the same loop stopped in each run."
 },
 "sections": [
  {"h": "A plain stop flag never reaches the loop", "body": S0, "figure": FIG0,
   "try": {"title": "Hang a thread, then fix it", "minutes": 4,
    "steps": ["Read `StopFlagDemo`, and write your guess: does the worker print `worker saw stop`?",
              "Run the command of the box from the `labs` folder. The demo ends after 4 seconds.",
              "Make the field `volatile`, and run the demo again. Java: `static volatile boolean stop;`. Kotlin: `@Volatile private var stop = false`.",
              "Undo the change, so that the flag is plain again."],
    "code": jv("StopFlagDemo"),
    "expect": "The first run prints `main set stop = true` and then `worker still running 3 s later? true`. With `volatile`, the worker prints its count, and the last line ends with `false`. On the test Mac, the count was 3.0 to 3.1 billion in three runs. Your count will be different."}},
  {"h": "The JIT compiler reads the flag one time", "body": S1, "figure": FIG1,
   "refs": [{"title": "jcstress sample BasicJMM_04_Progress: loops on a plain, a volatile and an opaque field", "url": f"{JCS}/BasicJMM_04_Progress.java", "kind": "read"}],
   "try": {"title": "Find the compiler that hangs the loop", "minutes": 4,
    "steps": ["Run the first command of the box from the `labs` folder. It runs the Java file with the interpreter only.",
              "Run the second command. It runs the same file with the C1 compiler only.",
              "Write which of your three runs hangs: the default run, the `-Xint` run or the C1 run."],
    "code": {"lang": "bash", "title": "One Java file, two JVM flags", "src": "java -Xint jmm/src/demo/java/workbench/jmm/l01/StopFlagDemo.java\njava -XX:TieredStopAtLevel=1 jmm/src/demo/java/workbench/jmm/l01/StopFlagDemo.java\n"},
    "expect": "The two runs print `worker saw stop after ... spins`, and the last line ends with `false`. On the test Mac, the interpreter did 229 to 246 million passes, and C1 did 2.5 to 2.7 billion. Only the default run, with C2, hangs. The `java` command runs one Java source file, so this box has no Kotlin form. The Kotlin twin compiles to the same read of a static field."}},
  {"h": "Where the old value lives: caches, store buffers and registers", "body": S2, "figure": FIG2,
   "refs": [{"title": "MESI protocol: cache coherence and store buffers (Wikipedia)", "url": "https://en.wikipedia.org/wiki/MESI_protocol", "kind": "read"}],
   "try": {"title": "Name the place that kept the old value", "minutes": 2,
    "steps": ["Write the three places for a value in a core: the cache, the store buffer and the register.",
              "For each place, write if it can hold `stop = false` for 3 seconds after the write.",
              "Write the run of this lesson that is your evidence for the cache."],
    "expect": "The cache and the store buffer cannot: the hardware delivers the write. The register can, because the compiled loop reads only the register. The evidence for the cache is the `-Xint` run: the caches were the same, and the worker stopped."}},
  {"h": "Two threads each read 0: the store buffer test", "body": S3, "figure": FIG3,
   "refs": [{"title": "jcstress sample BasicJMM_07_Consensus: the same test with plain and volatile fields", "url": f"{JCS}/BasicJMM_07_Consensus.java", "kind": "read"}],
   "try": {"title": "Get a result that no order allows", "minutes": 4,
    "steps": ["Read `ReorderDemo`, and write the plain count that you expect for 524,288 trials.",
              "Run the command of the box three times, and write the nine plain counts.",
              "Run the Java file with the interpreter only: `java -Xint jmm/src/demo/java/workbench/jmm/l01/ReorderDemo.java`."],
    "code": jv("ReorderDemo"),
    "expect": "With plain fields, the count is above 0 and different in each run. On the test Mac, nine runs gave 9,837 to 108,576. With `volatile` fields, the count is 0. With `-Xint`, the plain count was 0 in nine runs on the test Mac. Your counts can be different, and a count above 0 with `-Xint` is also a legal result."}},
  {"h": "A call in the loop hides the bug", "body": S4, "figure": FIG4,
   "try": {"title": "Hide the bug, and do not fix it", "minutes": 3,
    "steps": ["In `StopFlagDemo`, keep the flag plain. Add `Thread.yield()` as the first line of the `while` loop.",
              "Write your guess, and run the demo with the command of the first box.",
              "Undo the change. The fix for this loop is `volatile`."],
    "expect": "The worker stops. On the test Mac, it printed about 8 million passes in three runs of three. The program is still wrong: nothing links the two threads. The loop stops only because this JIT compiler reads the field again after the call."}},
  {"h": "Three layers reorder, and one contract sets the limit", "body": S5, "figure": FIG5,
   "refs": [{"title": "jcstress sample BasicJMM_06_Causality: the write order test on x86 and on ARM", "url": f"{JCS}/BasicJMM_06_Causality.java", "kind": "read"}],
   "try": {"title": "Test the order of two writes on your processor", "minutes": 4,
    "steps": ["Read `WriteOrderDemo`, and write the plain count that you expect.",
              "Run the command of the box three times, and write the nine plain counts.",
              "Find the type of your processor: ARM (Apple Silicon) or x86 (Intel, AMD)."],
    "code": jv("WriteOrderDemo"),
    "expect": "On the test Mac (ARM), nine runs gave a plain count of 57 to 819 of 524,288, and 0 with `volatile` fields. On an x86 computer, your plain count can be 0 or much smaller. A count of 0 does not make the code correct: the two plain fields are still a data race."}}
 ],
 "analogy": "An office has a whiteboard with the numbers that all clerks share: this is memory. Each desk has a photocopy of the board (a cache), and the office crosses out each photocopy when the board changes. Each desk has an outbox tray (a store buffer), and a runner always takes its notes to the board. Each clerk also has a notepad (a register), and no rule updates a notepad. The worker of this lesson copied \"stop: no\" to the notepad one time, and reads only the notepad. The picture breaks at one point: a clerk decides where to look each time, and the JIT compiler decides one time for the full loop.",
 "in_your_world": "You meet this bug in each background thread that ends on a flag, such as a poller or a consumer loop with `while (running)`. You also meet it in a \"ready\" flag that a startup thread sets and request threads read. Search your services for loops on a `boolean` field, and check that the field is `volatile` or an `AtomicBoolean`. If a service moves from x86 servers to ARM servers, a data race that never showed can start to show.",
 "mistake": "The usual mistake is to blame the cache, and then to \"fix\" the loop with a `Thread.sleep` or a log line. The loop stops, so the fix looks correct. The field is still plain, and the Java Memory Model gives no promise for it. The bug comes back when the call leaves the loop or when the JIT compiler changes. Make the field `volatile`, and keep the sleep only to save processor time.",
 "compare": {
  "title": "A stop flag in Java and Kotlin",
  "java": {"title": "ReceiptPrinter.java", "src": "public class ReceiptPrinter implements Runnable {\n    private volatile boolean running = true;\n\n    @Override\n    public void run() {\n        while (running) {\n            printNextReceipt();\n        }\n    }\n\n    public void stop() {\n        running = false;\n    }\n}"},
  "kotlin": {"title": "ReceiptPrinter.kt", "src": "class ReceiptPrinter : Runnable {\n    @Volatile\n    private var running = true\n\n    override fun run() {\n        while (running) {\n            printNextReceipt()\n        }\n    }\n\n    fun stop() {\n        running = false\n    }\n}"},
  "note": "The two classes are the same stop flag. Kotlin has no `volatile` keyword: put `@Volatile` on a `var` property, and the compiler marks the field of the property as `volatile`. A plain Kotlin `var` has the same bug as a plain Java field. On the test Mac, `StopFlagDemoKt` also printed `worker still running 3 s later? true`, and `javap` showed its top-level `var` as a `private static boolean` field. `AtomicBoolean` works the same from the two languages."
 },
 "worked": {
  "title": "Find the two flags that stop a backup printer",
  "steps": [
   {"say": "A shop has a backup printer for receipts. A thread that watches the main printer calls `takeOver()` when the main printer fails. At the end of the program, a shutdown thread calls `stop()`. In a test, the backup printed nothing after `takeOver()`, and it did not stop after `stop()`. Find the shared fields before you read the next step.",
    "code": "class BackupPrinter implements Runnable {\n    private boolean onDuty;                 // 1. written by the thread that watches the main printer\n    private boolean running = true;         // 2. written by the shutdown thread\n\n    @Override\n    public void run() {\n        while (running) {                   // 3. the loop reads the two flags\n            if (onDuty) printNext();\n        }\n    }\n\n    void takeOver() { onDuty = true; }\n    void stop() { running = false; }\n}", "lang": "java",
    "alt_lang": "kotlin", "alt_code": "class BackupPrinter : Runnable {\n    private var onDuty = false              // 1. written by the thread that watches the main printer\n    private var running = true              // 2. written by the shutdown thread\n\n    override fun run() {\n        while (running) {                   // 3. the loop reads the two flags\n            if (onDuty) printNext()\n        }\n    }\n\n    fun takeOver() { onDuty = true }\n    fun stop() { running = false }\n}"},
   {"say": "One thread writes each flag, and a different thread reads it. The two flags are plain, so nothing links the threads. A copy of this class ran three times on the test Mac. Each time, it printed 0 receipts in the second after `takeOver()`, and it still ran 3 seconds after `stop()`. A probable cause: C2 read each plain field one time, before the loop.", "code": "", "lang": ""},
   {"say": "Make the two flags `volatile`. Then give the core back while the backup has no work: sleep between two checks.",
    "code": "class BackupPrinter implements Runnable {\n    private volatile boolean onDuty;            // 1. two threads use each flag: volatile\n    private volatile boolean running = true;\n\n    @Override\n    public void run() {\n        try {\n            while (running) {                   // 2. a new read in each pass\n                if (onDuty) {\n                    printNext();\n                } else {\n                    Thread.sleep(50);           // 3. no work: do not use a full core\n                }\n            }\n        } catch (InterruptedException e) {\n            Thread.currentThread().interrupt(); // 4. an interrupt also stops the loop\n        }\n    }\n\n    void takeOver() { onDuty = true; }\n    void stop() { running = false; }\n}", "lang": "java",
    "alt_lang": "kotlin", "alt_code": "class BackupPrinter : Runnable {\n    @Volatile private var onDuty = false     // 1. two threads use each flag: @Volatile\n    @Volatile private var running = true\n\n    override fun run() {\n        try {\n            while (running) {                    // 2. a new read in each pass\n                if (onDuty) {\n                    printNext()\n                } else {\n                    Thread.sleep(50)             // 3. no work: do not use a full core\n                }\n            }\n        } catch (e: InterruptedException) {\n            Thread.currentThread().interrupt()   // 4. an interrupt also stops the loop\n        }\n    }\n\n    fun takeOver() { onDuty = true }\n    fun stop() { running = false }\n}"},
   {"say": "The `sleep` alone can also hide the bug, as the test with `Thread.sleep(1)` showed. That is the reason to keep `volatile`. The `sleep` saves processor time. The `volatile` makes the loop correct, and it stays correct after the next change to the loop.", "code": "", "lang": ""}
  ]
 },
 "lab": {
  "title": "Fix a work loop and a board of exchange rates",
  "minutes": 15,
  "files": [f"{lab}/main/{P}/SettlementLoop.java", f"{lab}/main/{P}/FxRateBoard.java"],
  "run": "./gradlew :jmm:test --tests 'workbench.jmm.l01.*'",
  "steps": [
   "Read the two classes. `SettlementLoop` runs passes of work until a second thread calls `stop()`. `FxRateBoard` holds exchange rates: a loader thread calls `publish`, and request threads wait in `awaitRates()`.",
   "Run the tests, and read the two messages. On the test Mac, two tests of three failed, and the run took about 15 seconds.",
   "Fix `SettlementLoop` with one word on one field. Run the tests again.",
   "In `FxRateBoard`, find the field that the loop of `awaitRates()` reads. Make only that field `volatile`.",
   "Run the tests three times, and write the result of each run."
  ],
  "hints": [
   "Each test waits 300 ms before it calls `stop()` or `publish()`. In that time, the JIT compiler compiles the loop, and the plain field is read one time.",
   "`awaitRates()` loops on `ready`, and not on `rates`. With only `rates` as `volatile`, a copy of the class still waited after 3 seconds, in three rounds of three on the test Mac.",
   "`rates` can stay plain: `publish` writes it before the `volatile` write, and the reader reads it after the `volatile` read. The lesson on happens-before gives the rule."
  ],
  "done_when": "All three tests in `VisibilityTest` pass in three runs in sequence, and `rates` is still a plain field."
 },
 "drill": {
  "title": "Write a worker that stops for sure",
  "minutes": 4,
  "prompt": "Close this page. From memory, write a class `Poller` that implements `Runnable`. Its `run()` calls `pollOnce()` in a loop until a second thread calls `shutdown()`. Then write one sentence: why is a plain `boolean` not enough?",
  "answer": {"lang": "java", "src": "public class Poller implements Runnable {\n    private volatile boolean running = true;   // volatile: a new read in each pass, and the write is visible\n\n    @Override\n    public void run() {\n        while (running) {\n            pollOnce();\n        }\n    }\n\n    public void shutdown() {\n        running = false;\n    }\n\n    private void pollOnce() { /* one small job */ }\n}\n\n// With a plain boolean, nothing links the write in shutdown() to the read in run().\n// The JIT compiler can read the field one time, and the loop has no end.",
   "alt": {"lang": "kotlin", "src": "class Poller : Runnable {\n    @Volatile\n    private var running = true   // @Volatile: a new read in each pass, and the write is visible\n\n    override fun run() {\n        while (running) {\n            pollOnce()\n        }\n    }\n\n    fun shutdown() {\n        running = false\n    }\n\n    private fun pollOnce() { /* one small job */ }\n}\n\n// With a plain var, nothing links the write in shutdown() to the read in run().\n// The JIT compiler can read the field one time, and the loop has no end."}}
 },
 "recap": [
  "A loop on a plain flag can run with no end: Java gives no promise that the loop sees the write of a second thread.",
  "The cause is the C2 compiler, which can read a plain field one time: with the interpreter or with C1 only, the loop stopped.",
  "The old value lives in a register. The caches agree, and a store buffer delivers its write.",
  "With plain fields, two threads each read 0 in a test where no order of the lines allows that result. With `volatile` fields, the count was 0.",
  "A call in the loop (`yield`, `sleep`, a log line) can hide the bug. It gives no promise.",
  "The Java Memory Model is the contract above `javac`, the JIT compiler and the processor: link each read of shared data to its write."
 ],
 "quiz": [
  {"q": "A helper thread runs `while (!done) { Thread.sleep(10); }` on a plain `boolean done`. The loop worked for two years. Is the code correct?",
   "options": ["Yes: `Thread.sleep` makes the thread read each field from memory again", "Yes: a loop with a body cannot hang", "No: `sleep` links no threads, so the read has no promise", "No: `Thread.sleep` in a loop always throws `InterruptedException`"],
   "answer": 2,
   "why": "The Java Language Specification says that `sleep` has no synchronization effect. The JIT compiler of today reads the field again after the call, so the loop stops. That is a property of one compiler. Make `done` a `volatile` field."},
  {"q": "A loop on a plain stop flag hangs in a normal run. With `java -Xint`, the same loop stops. What is the best explanation?",
   "options": ["The compiled loop uses a copy of the field in a register", "The cache of the worker core never gets the new value from `main`", "The interpreter runs all threads on one core", "The write of `main` waits in its store buffer"],
   "answer": 0,
   "why": "The caches and the store buffers are the same in the two runs, so they cannot explain the difference. Only the JIT compiler changed. C2 can hoist the read of a plain field out of the loop."},
  {"q": "`FxRateBoard.publish` runs `rates = map; ready = true;`. Readers run `while (!ready) {}` and then return `rates`. Which change makes the class correct?",
   "options": ["Make `rates` volatile, and keep `ready` plain", "Add `Thread.onSpinWait()` to the loop", "Set `ready` before `rates` in `publish`", "Make `ready` volatile, and keep `rates` plain"],
   "answer": 3,
   "why": "The loop reads `ready`, so `ready` is the field that the compiler must not hoist. `publish` writes `rates` before the `volatile` write, and the reader reads `rates` after the `volatile` read, so the reader also sees the map."},
  {"q": "A team moves a service from x86 servers to ARM servers. No code changes. A total is now wrong about one time a day. What is the most probable cause?",
   "options": ["ARM processors calculate `long` values in a different way", "A data race that the stronger order of x86 hid", "The JDK for ARM has a different `HashMap`", "ARM servers have smaller caches, so values get lost"],
   "answer": 1,
   "why": "An x86 processor keeps the order of its writes, and an ARM processor does not promise it. On the test Mac (ARM), a reader saw the second of two plain writes without the first in 57 to 819 trials of 524,288. The fix is a link between the threads, on each processor."},
  {"q": "`count` is a `volatile int`. Two threads each run `count++` 1,000,000 times. What does the program print for `count` at the end?",
   "options": ["Exactly 2,000,000, because each read of a `volatile` field is new", "A total below 2,000,000, because `count++` is three steps", "Exactly 1,000,000, because one thread wins", "Nothing: `++` on a `volatile` field does not compile"],
   "answer": 1,
   "why": "`volatile` makes each read and each write visible. It does not make the read, the add and the write one step. Two threads can read the same value, and then one increment is lost.",
   "from": "conc-03"}
 ],
 "flashcards": [
  {"front": "Why can `while (!stop) {}` run with no end when `stop` is a plain field?", "back": "The C2 compiler can read `stop` one time, keep the value in a register, and compile the loop as `while (true)`. Nothing links the loop to the thread that writes the field."},
  {"front": "The loop on a plain flag stops with `java -Xint`. What does that show?", "back": "The cause is the JIT compiler. The interpreter reads the field in each pass, and the caches are the same in the two runs."},
  {"front": "Can a cache hold an old value for seconds while a second core writes the value?", "back": "No. The hardware keeps the caches in agreement (cache coherence). A register can hold an old value, because no hardware rule updates it."},
  {"front": "What is a store buffer?", "back": "A small queue in a core. A write waits there on its way to the cache, and the core continues with its next instruction."},
  {"front": "Thread A: `x = 1; r1 = y;`. Thread B: `y = 1; r2 = x;`. Plain fields that start at 0. Can `r1` and `r2` be 0?", "back": "Yes. On the test Mac, it occurred in 9,837 to 108,576 trials of 524,288. With `volatile` fields, the count was 0."},
  {"front": "Does a `Thread.sleep` or a log line in the loop fix a plain stop flag?", "back": "No. It can hide the bug, because the JIT compiler of today reads the field again after the call. The Java Memory Model gives no promise. Use `volatile`."}
 ],
 "terms": [
  {"term": "Visibility", "plain": "The question if a read in one thread sees a write of a second thread."},
  {"term": "Java Memory Model (JMM)", "plain": "The part of the Java rules that says what one thread can see of the writes of other threads."},
  {"term": "JIT compiler", "plain": "The part of the JVM that turns code that runs frequently into machine code. HotSpot has two: C1 and C2."},
  {"term": "Register", "plain": "A storage slot in a core. Compiled code keeps values there, and other threads cannot write to it."},
  {"term": "Hoisting", "plain": "The JIT compiler moves a read out of a loop, because no line of the loop changes the value."},
  {"term": "Cache coherence", "plain": "The hardware rule that keeps the caches of all cores in agreement about each value in memory."},
  {"term": "Store buffer", "plain": "A small queue in a core where a write waits on its way to the cache."},
  {"term": "Data race", "plain": "Two threads use one variable, one or more of them writes it, and nothing links the two accesses."}
 ],
 "explain_back": {
  "prompt": "A teammate says: \"The stop flag works when I step through the loop in the debugger, so this is not a visibility bug.\" Explain why the loop hangs in a normal run, and give the fix.",
  "answer": "In the debugger, the loop runs slowly, and each pass reads the field from memory. In a normal run, the loop gets hot, and the C2 compiler compiles it. The field is plain, so C2 can read it one time and keep the value in a register. The caches are not the problem: they agree. The fix is a `volatile` field or an `AtomicBoolean`, so that each pass reads the field and the write is visible."
 },
 "deeper": {
  "minutes": 10,
  "body": f"`volatile` does more than this loop needs. The weakest tool that still ends the loop is opaque access: `getOpaque` and `setOpaque` of a `VarHandle`. A `VarHandle` is an object that reads and writes a field in a mode that you choose.\n\nThe [jcstress sample BasicJMM_04_Progress]({JCS}/BasicJMM_04_Progress.java) records three loops. For the loop on a plain field, \"Test is stuck\" is a permitted result. The loop on a `volatile` field ended in all 17,882 runs of the sample. For the loop with opaque access, \"Test is stuck\" is marked as forbidden.\n\nOpaque access stops the compiler from the use of an old copy. It gives no order between two fields, so application code almost never needs it. The lesson on VarHandles and memory ordering modes gives the modes.\n\nFor the long form of the reason why the JMM is a contract, read [Java Memory Model Pragmatics](https://shipilev.net/blog/2014/jmm-pragmatics/) by Aleksey Shipilev."
 },
 "sources": [
  {"title": "Java Language Specification, chapter 17: Threads and Locks", "url": JLS},
  {"title": "jcstress samples of OpenJDK: BasicJMM_04_Progress, BasicJMM_06_Causality, BasicJMM_07_Consensus", "url": "https://github.com/openjdk/jcstress/tree/master/jcstress-samples/src/main/java/org/openjdk/jcstress/samples/jmm/basic"},
  {"title": "MESI protocol: cache coherence and store buffers (Wikipedia)", "url": "https://en.wikipedia.org/wiki/MESI_protocol"},
  {"title": "Aleksey Shipilev, Java Memory Model Pragmatics", "url": "https://shipilev.net/blog/2014/jmm-pragmatics/"},
  {"title": "Kotlin API: @Volatile", "url": "https://kotlinlang.org/api/core/kotlin-stdlib/kotlin.concurrent/-volatile/"}
 ]
}
out = ROOT / "content/lessons/jmm-01.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
