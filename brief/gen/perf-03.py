"""Generator of content/lessons/perf-03.json (format 2). Run: python3 brief/gen/perf-03.py"""
import json, pathlib, re, sys, textwrap
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, compare, figure, flow, sequence, tw

UNIT = "l03"
SRC = "labs/performance/src"
P = f"java/workbench/performance/{UNIT}"
K = f"kotlin/workbench/performance/{UNIT}"
read = lambda p: (ROOT / p).read_text()
run = lambda cls, args="": f"./gradlew -q :performance:demo -Pmain=workbench.performance.{UNIT}.{cls}{' -Pargs=' + args if args else ''} --offline"
def demo(name, args=""):
    """A Java demo Foo.java and its Kotlin twin Foo.kt (class FooKt), read from the lab files."""
    d = {"lang": "java", "title": f"{name}.java", "src": read(f"{SRC}/demo/{P}/{name}.java"), "run": run(name, args), "file": f"{SRC}/demo/{P}/{name}.java"}
    d["alt"] = {"lang": "kotlin", "title": f"{name}.kt", "src": read(f"{SRC}/demo/{K}/{name}.kt"), "run": run(name + "Kt", args), "file": f"{SRC}/demo/{K}/{name}.kt"}
    return d
def cut(path, first, last):
    """The lines of a lab file from the line that contains `first` to the next line that contains `last`, with no indent."""
    rows = read(f"{SRC}/{path}").splitlines()
    a = next(i for i, r in enumerate(rows) if first in r)
    b = next(i for i, r in enumerate(rows) if i >= a and last in r)
    return textwrap.dedent("\n".join(rows[a:b + 1]))
def jv(name, first, last): return cut(f"demo/{P}/{name}.java", first, last)
def kt(name, first, last): return cut(f"demo/{K}/{name}.kt", first, last)
def pair(java, kotlin):
    """A Java fence and its Kotlin twin, side by side, as the validator expects."""
    return f"```java\n{java}\n```\n\n```kotlin\n{kotlin}\n```"
def save(L, video_min=0.0):
    """Write the record, and print the time estimate: read time, boxes, task, questions, drill, video."""
    words = sum(len(re.sub(r"```.*?```", " ", s["body"], flags=re.S).split()) for s in L["sections"])
    m = words / 130 + sum(s["try"]["minutes"] for s in L["sections"] if "try" in s) + 3 * len(L["lab"]["steps"]) + 6 + L["drill"]["minutes"] + video_min
    out = ROOT / f"content/lessons/{L['id']}.json"
    out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
    print(out, f"{words} words, estimate {m:.0f} min, record says {L['minutes']}")
def bash(*lines): return {"lang": "bash", "title": "terminal", "src": "\n".join(lines), "run": ""}

SAMPLES = "https://raw.githubusercontent.com/openjdk/jmh/master/jmh-samples/src/main/java/org/openjdk/jmh/samples/JMHSample_"
LOOPS, FOLD, FORK, HOLE = SAMPLES + "11_Loops.java", SAMPLES + "10_ConstantFold.java", SAMPLES + "12_Forking.java", SAMPLES + "09_Blackholes.java"
PROF = SAMPLES + "35_Profilers.java"

# ------------------------------------------------------------------ part 1 (the video is at this index)
S0 = """Use the result of the code that you time. If nobody uses it, the JVM can delete the work, and your clock measures an empty loop.

A benchmark is a program that measures how long a piece of code takes. Most of us write this one first:

""" + pair(jv("NanoLoop", "long t0", "long t1"), kt("NanoLoop", "val t0", "val t1")) + """

`NanoLoop` runs this loop five times. Next to it, a second loop adds each result to a sum, and prints the sum. On the test Mac, shortened:

```text
round 1: discarded 0.0135 ns/op, used 0.9545 ns/op
round 2: discarded 0.0392 ns/op, used 0.9424 ns/op
round 3: discarded 0.0000 ns/op, used 0.9387 ns/op
round 4: discarded 0.0000 ns/op, used 0.9356 ns/op
round 5: discarded 0.0000 ns/op, used 0.9366 ns/op
```

No processor calculates a square root in 0.0000 ns. The work is gone.

C2 is the compiler that makes the fast code. It saw that nobody uses the result of `Math.sqrt(x)`, so it deleted the call. Then the loop was empty, and C2 deleted the loop too. This is dead-code elimination. C2 did its job: our code allowed it.

Two more things change the number of a loop that you write by hand:

- The first laps run in slow code, before C2 is ready.
- C2 joins many laps into one. A sample of JMH shows an addition that seems to take 1/20 ns. Its text says that no hardware is so fast.

A wrong number can also look correct. Change `Math.sqrt` to `Math.log`. On JDK 25 the clock says 0.0000 ns again. On JDK 21 it says 2.6 ns: there, C2 did not delete the logarithm. It is the same source code, and you cannot see the difference from outside.

Next action: run the box below, and look at the first column from round 1 to round 5."""
def kept(used):
    def draw(s, x, y):
        s.card(x + 40, y, 240, 34, "read the clock", "stone")
        s.line(x + 160, y + 38, x + 160, y + 51, "ln", True)
        s.card(x + 40, y + 56, 240, 40, "100 million square roots" if used else "nothing is left", "sky" if used else "acc")
        s.line(x + 160, y + 100, x + 160, y + 113, "ln", True)
        s.card(x + 40, y + 118, 240, 34, "read the clock", "stone")
    return draw
L0 = "What C2 keeps of two loops. When the result is thrown away, nothing is left between the two looks at the clock. When the result goes into a sum, the 100 million square roots are still there."
A0, B0 = ("The result is thrown away", kept(False)), ("The result goes into a sum", kept(True))
FIG0 = figure("With no use of the result, the clock measures nothing",
              "What is left of the two loops of `NanoLoop` after C2 compiled them.",
              compare(L0, 156, A0, B0), compare(L0, 156, A0, B0, wide=False),
              "The times of `NanoLoop` on the test Mac show it: 0.0000 ns against 0.94 ns in round 5.")

# ------------------------------------------------------------------ part 2
S1 = """Time each candidate in its own JVM. If two candidates share one JVM, the first one changes the number of the second one.

`OrderDemo` has two word counters, `First` and `Second`. Their code is the same, and only the names are different. A loop by hand times them, and each line here is one new JVM:

```text
First   4.88 ns   Second  15.59 ns
Second   4.88 ns   First  15.38 ns
First   4.87 ns
Second   4.89 ns
```

Alone, both counters need about 4.9 ns for each call. The second one of a JVM needs more than 15 ns. In the second line the names change places, and the slow place stays. So the place decides, and not the code.

Why does this occur? Both counters go through the same loop. C2 looks at the notes of the JVM for this loop: which types came to the call? For the first counter there was one type. Then the second type came. C2 threw the code away, and made new code for two types.

The lesson on inlining has the details. For a benchmark, one fact is sufficient: the notes stay until the JVM ends. All code that ran before is in them.

So a test that says "the new counter is slower" can measure only the order. JMH has a sample about this, with two counters that do the same work, and its answer is a new JVM for each test.

Next action: run the box below, and compare the two counters in each line."""
ROWS1 = [("First, alone", 4.87, "4.87 ns", "mint"), ("Second, alone", 4.89, "4.89 ns", "mint"), ("First, as number 2", 15.38, "15.38 ns", "sky"), ("Second, as number 2", 15.59, "15.59 ns", "sky")]
L1 = "Four bars. Alone, each counter takes about 4.9 ns. As the second test of a JVM, each one takes more than 15 ns."
FIG1 = figure("The same code takes 3 times as long when it is the second one",
              "Nanoseconds for one call. The two counters have the same code.",
              bars(ROWS1, 16, L1, 3), bars(ROWS1, 16, L1, 3, wide=False),
              "From the first run of `OrderDemo` on the test Mac, JDK 25.0.5. In two more runs, the second one took 3 to 7 times as long.")

# ------------------------------------------------------------------ part 3
S2 = """Let JMH write the measuring loop. You write one method with the code, and JMH does the warm-up, the timing and the new JVMs.

JMH is the benchmark tool of the OpenJDK project. This is a full benchmark for the reading time of the report service:

```java solo
@State(Scope.Thread)
@BenchmarkMode(Mode.AverageTime)
@OutputTimeUnit(TimeUnit.NANOSECONDS)
@Warmup(iterations = 5, time = 1)
@Measurement(iterations = 5, time = 1)
@Fork(2)
public class ReadingBench {
    long words = 1_234;

    @Benchmark
    public long seconds() {
        return ReadingMath.readingSeconds(words);
    }
}
```

Read it from the top:

- `@State`: an object with the input. `Scope.Thread` gives each thread its own object.
- `@Warmup`: five rounds of one second. JMH throws their times away.
- `@Measurement`: five rounds that count.
- `@Fork(2)`: do all of this in two new JVMs, one after the other.
- `@Benchmark`: the method to measure. JMH makes the loop around it when you compile.

A method with `@Setup` can prepare the input, outside the measured time. `@Param` runs the benchmark one time for each value of a list.

Do not write `@Fork(0)`. Then the benchmark runs in the JVM that started JMH, with all its old notes. That is the problem of `OrderDemo` again.

With no annotation, JMH 1.37 takes 5 forks, and 5 + 5 rounds of 10 seconds each. That is more than 8 minutes for one method. The demos here use much shorter rounds. They are good to see a trap, and too short for a decision.

In Kotlin, the class must be `open`, because JMH makes subclasses of it. The build needs a plugin for that. So the benchmarks of this lab are Java, and Kotlin starts them.

Next action: run the box below, and find the line of the first warm-up round."""
F2 = [(("New JVM", "New JVM"), "no old notes", "stone"), (("Warm-up", "Warm-up"), "thrown away", "acc"), (("Measure", "Measure"), "these count", "mint"), (("New JVM", "New JVM"), "all again", "stone"), (("Score", "Score"), "and an error", "lilac")]
L2 = "One benchmark in five stages. A new JVM starts with no old notes. The warm-up rounds are thrown away. The measurement rounds count. A second new JVM does it all again. The result is one score with an error."
FIG2 = figure("JMH throws the warm-up away, and does it all again in a new JVM",
              "The way of one benchmark with `@Fork(2)`.",
              flow(L2, F2), flow(L2, F2, wide=False),
              "The order is from the output of JMH 1.37 on the test Mac. The demos use one fork, to be quick.")

# ------------------------------------------------------------------ part 4
S3 = """Return the result from the benchmark method, and put an empty method next to it. JMH uses each value that you return, so C2 must do the work.

`TrapsBench` measures the same square root in four ways. `baseline` is an empty method: it shows the cost of JMH itself. On the test Mac:

```text
Benchmark             ns/op      error
baseline              0.394      0.053
sqrtBlackhole         0.714      0.090
sqrtDiscarded         0.388      0.153
sqrtOfConstant        0.376      0.127
sqrtReturned          0.661      0.168
```

`sqrtDiscarded` throws the result away, and it costs the same as the empty method. C2 deleted the square root. `sqrtReturned` and `sqrtBlackhole` cost more, so there the work is done.

A benchmark that scores like the empty method measures nothing. JMH gives you no warning about it. So the empty method is the cheapest check that you can have.

What if you have two results? Give each one to a `Blackhole`, an object of JMH that uses a value and does nothing with it:

```java solo
@Benchmark
public void readingAndSpeaking(Blackhole bh) {
    bh.consume(ReadingMath.readingSeconds(words));
    bh.consume(ReadingMath.speakingSeconds(words));
}
```

With one result, return it. It is shorter, and it does the same.

A returned value does not repair all. Look at `sqrtOfConstant`: it returns its result, and still it is as fast as the empty method. The problem there is the input, and the next part repairs it.

Next action: run the box below, and mark each benchmark that scores like `baseline`."""
ROWS3 = [("baseline (empty)", 0.394, "0.394 ns", "stone"), ("sqrtDiscarded", 0.388, "0.388 ns", "sky"), ("sqrtOfConstant", 0.376, "0.376 ns", "sky"), ("sqrtReturned", 0.661, "0.661 ns", "mint"), ("sqrtBlackhole", 0.714, "0.714 ns", "mint")]
L3 = "Five bars. The empty method, the discarded square root and the square root of a constant take about 0.4 ns. The returned one and the one in the Blackhole take about 0.7 ns."
FIG3 = figure("Two of the four square roots cost the same as an empty method",
              "Nanoseconds for one call of each benchmark.",
              bars(ROWS3, 0.75, L3, 1), bars(ROWS3, 0.75, L3, 1, wide=False),
              "From the second run of `TrapsBench` on the test Mac, JDK 25.0.5. The rounds are very short, so the numbers are rough.")

# ------------------------------------------------------------------ part 5
S4 = """Read each input from a field that is not `final`. If the compiler knows the input, it can calculate the answer one time, before the benchmark starts.

This is constant folding. Two compilers can do it:

- `javac` copies the value of a `final` field into the method, when the field has a constant next to it.
- C2 knows the value of each `static final` field, and calculates with it.

The benchmark `ConstantInputBench` of the lab has `private final long words = 1_234`. Look at its method with `javap`:

```text
// private final long words = 1_234;
ldc2_w        #7     // long 1234l
invokestatic  #15    // Method ReadingMath.readingSeconds:(J)J
lreturn
```

The field is gone. The method has the number in it, and C2 can do the rest of the calculation one time. Without `final`, the line is `getfield words`: the method reads the field in each call.

Your IDE gives you bad advice here. It says that the field can be `final`. The sample of JMH on this subject tells you not to trust it.

Try it with `TrapsBench`. With `final double x = 2.0`, each of the four square roots scores like the empty method. On the test Mac, all five had between 0.34 and 0.55 ns in three runs. So also the returned value and the `Blackhole` do not help.

Kotlin is different in one point. `val words = 1_234L` in a class stays a read of the field, and only `const val` is copied. Write `var` in a benchmark, so the next reader sees an input.

Next action: do the box below, and change one word in the benchmark."""
def field(final):
    def draw(s, x, y):
        s.card(x + 4, y + 36, 118, 40, "field: 1234", "stone" if final else "peach")
        s.rect(x + 170, y + 4, 146, 104, "card sky")
        s.text(x + 243, y + 27, "seconds()", "lbl")
        if final:
            s.card(x + 182, y + 42, 122, 46, "1234", "acc", sub="a fixed number")
        else:
            s.card(x + 182, y + 42, 122, 46, "words", "", sub="read each time")
            s.line(x + 126, y + 56, x + 166, y + 56, "ln", True)
    return draw
L4 = "The same method in two versions. With a final field, the number 1234 is inside the method and nothing reads the field. Without final, the method reads the field in each call."
A4, B4 = ("final long words = 1_234", field(True)), ("long words = 1_234", field(False))
FIG4 = figure("With `final`, the number is in the method, and nobody reads the field",
              "Where `seconds()` gets its input from, in the two versions.",
              compare(L4, 112, A4, B4), compare(L4, 112, A4, B4, wide=False),
              "From `javap -c` on the two versions of `ConstantInputBench`, compiled with JDK 25.0.5.")

# ------------------------------------------------------------------ part 6
S5 = """Count bytes when you cannot trust the time. For the same warm code and the same input, a method makes the same number of bytes of new objects in each call.

JMH counts them with its GC profiler: `-prof gc` on the command line, or `addProfiler(GCProfiler.class)` in the code. The name of the number is `gc.alloc.rate.norm`, in bytes for one operation (B/op).

`WordCountBench` counts the words of 100 lines in two ways. One uses `split`, and the other looks at each character:

""" + pair(jv("WordCountBench", "public long wordsBySplit()", "return total;") + "\n}", kt("WordCountBench", "fun wordsBySplit()", "return total") + "\n}") + """

On the test Mac, in two runs:

```text
Benchmark             ns/op      error           B/op    error
wordsByScan          2660.4      333.5          0.061    0.007
wordsBySplit        19853.6    37497.2      54400.455    0.784

wordsByScan          2651.5       94.2          0.060    0.006
wordsBySplit        19741.4     4950.0      54400.457    0.188
```

Look at `wordsBySplit`. In the first run, the error of the time is larger than the time. The bytes are the same in both runs: 54,400 for 100 lines, so 544 for one line.

`split` makes a new `String` for each word, and an array for them. The second way makes nothing.

So use B/op for a check in an automatic build. A test that says "under 30 microseconds" fails when the build computer has much work. A test that says "under 300 bytes" does not. The lesson on a full investigation has such a test.

Bytes do not tell you the time. For the time, use more forks, longer rounds and a quiet computer. And if the error ranges of two benchmarks overlap, you did not show a difference.

Next action: run the box below two times, and compare the two columns with the name `error`."""

# ------------------------------------------------------------------ the record
DIR = f"{SRC}/main/{P}"
L = {
 "id": "perf-03", "format": 2,
 "title": "Benchmarking with JMH, and the traps it saves you from",
 "minutes": 70,
 "goal": "By the end, you can say why a loop with `System.nanoTime()` gives a wrong number. You can write a JMH benchmark that returns its result, reads a real input and runs in a new JVM. You can also use `-prof gc` to get a number that stays the same.",
 "before": [{"id": "perf-01", "idea": "The JVM runs a method in the interpreter first, and C2 makes the fast code later. So the first rounds are slow."},
            {"id": "perf-02", "idea": "C2 uses notes about the types at a call. A new type can throw the compiled code away."}],
 "warmup": {
  "q": "You time 100 million calls of `Math.sqrt(x)` in a loop with `System.nanoTime()`, and you throw each result away. After some rounds, the loop reports 0.0000 ns for each call. What is the reason?",
  "options": ["The processor does many square roots in one step", "C2 saw that nobody uses the results, and deleted the work", "`System.nanoTime()` is not exact enough for a short call", "The JVM kept the result of the first call"],
  "answer": 1,
  "why": "Nobody uses the result, so C2 deleted the call and then the empty loop. `NanoLoop` shows it on the test Mac. The clock is exact enough: the second loop has the same number of laps, and it gives a normal time."
 },
 "sections": [
  {"h": "A nanoTime loop measures the optimizer, not your code", "body": S0, "figure": FIG0,
   "refs": [{"title": "JMHSample_11_Loops: why a loop of your own gives a wrong number", "url": LOOPS, "kind": "read"}],
   "try": {"title": "Watch the work go away", "minutes": 4,
    "steps": ["Read `NanoLoop`. Write the numbers that you expect for the two columns in round 5.",
              "Run the command of the box.",
              "Change `Math.sqrt(x)` in the first loop to `Math.log(x)`. Run it again, and then put `sqrt` back."],
    "code": demo("NanoLoop"),
    "expect": "In each of three runs, the first column was 0.0000 from round 3 on, and the second one stayed between 0.94 and 1.14 ns. In round 1 and round 2 there is still a small number, because C2 was not ready at the start. With `Math.log`, the first column goes to 0.0000 too. These numbers are from an Apple M2 Max with 12 cores, macOS 27.0.1 and OpenJDK 25.0.5. Yours are different."}},
  {"h": "In one JVM, the first test changes the second one", "body": S1, "figure": FIG1,
   "refs": [{"title": "JMHSample_12_Forking: two counters with the same work", "url": FORK, "kind": "read"}],
   "try": {"title": "Let one counter lose against itself", "minutes": 4,
    "steps": ["Read the two classes `First` and `Second`, and write which one is faster.",
              "Run the command of the box.",
              f"Run `{run('OrderDemo')} -Pargs=\"First Second First Second\"`. It does the four tests in one JVM."],
    "code": demo("OrderDemo"),
    "expect": "On the test Mac, the second counter took 3 to 7 times as long in three runs, and about 2.3 times as long in Kotlin. One line of the second run was far off: `First` alone took 34.84 ns. The computer had other work, and one short test cannot show that. With four tests in one JVM, the first one took 5.83 ns. All others took more than 18 ns, also `First` when it came again."}},
  {"h": "JMH builds the measuring loop for you", "body": S2, "figure": FIG2,
   "refs": [{"title": "JMH: the project page, with how to start", "url": "https://github.com/openjdk/jmh", "kind": "docs"}],
   "try": {"title": "Read the output of one JMH run", "minutes": 4,
    "steps": [f"Run `{run('TrapsBenchKt')}`. It shows the full output of JMH for two benchmarks.",
              "Find these lines for the first benchmark: `# Warmup Iteration`, `Iteration` and `# Fork`.",
              "Read the paragraph after `REMEMBER`, near the end."],
    "code": {"lang": "kotlin", "title": "TrapsBench.kt", "src": read(f"{SRC}/demo/{K}/TrapsBench.kt"), "run": run("TrapsBenchKt"), "file": f"{SRC}/demo/{K}/TrapsBench.kt", "solo": True},
    "expect": "JMH prints the JVM, the options and the plan first. Then come two lines with `# Warmup Iteration` and three with `Iteration`, for each benchmark. At the end there is a table. On the test Mac, `sqrtDiscarded` had 0.393 ns/op and `sqrtReturned` had 0.746. The paragraph after `REMEMBER` says that the numbers are only data, and that you must find out why they are so."}},
  {"h": "Return every result, and put an empty benchmark next to it", "body": S3, "figure": FIG3,
   "refs": [{"title": "JMHSample_09_Blackholes: two results in one benchmark", "url": HOLE, "kind": "read"}],
   "try": {"title": "Find the benchmarks that measure nothing", "minutes": 4,
    "steps": ["Read the five methods of `TrapsBench`. Write which ones score like `baseline`.",
              "Run the command of the box. It takes about 10 seconds.",
              "Run it again. Which numbers move, and does your list stay the same?"],
    "code": {"lang": "java", "title": "TrapsBench.java", "src": read(f"{SRC}/demo/{P}/TrapsBench.java"), "run": run("TrapsBench"), "file": f"{SRC}/demo/{P}/TrapsBench.java", "solo": True},
    "expect": "On the test Mac, `baseline` had 0.39 to 0.43 ns in three runs, and `sqrtOfConstant` was next to it each time. `sqrtReturned` and `sqrtBlackhole` had 0.65 to 0.76. `sqrtDiscarded` had 0.39 and 0.40 in two runs, but 0.71 with an error of 0.36 in one. Such a large error says that three short rounds are not sufficient."}},
  {"h": "Read inputs from fields that are not final", "body": S4, "figure": FIG4,
   "refs": [{"title": "JMHSample_10_ConstantFold: three wrong ways and one correct way", "url": FOLD, "kind": "read"}],
   "try": {"title": "Break a good benchmark with one word", "minutes": 4,
    "steps": ["Open `TrapsBench.java` of the demo folder. Change `double x = 2.0;` to `final double x = 2.0;`.",
              f"Run `{run('TrapsBench')}`, and compare `sqrtReturned` with `baseline`.",
              "Take the word `final` out again."],
    "expect": "On the test Mac, `sqrtReturned` was 0.39 to 0.45 ns in three runs, and `baseline` was 0.38 to 0.55. So the two are the same, and the benchmark measures nothing. With `final` taken out, `sqrtReturned` goes back to about 0.7."}},
  {"h": "Count bytes with -prof gc, because they stay the same", "body": S5,
   "no_figure": "Two methods with two numbers each are a text block.",
   "refs": [{"title": "JMHSample_35_Profilers: the profilers of JMH", "url": PROF, "kind": "read"}],
   "try": {"title": "Count the bytes of two word counters", "minutes": 5,
    "steps": ["Write how many bytes `wordsBySplit` needs for one line of nine words, in your opinion.",
              "Run the command of the box two times. Compare the `error` of the time with the `error` of the bytes.",
              "Run the Kotlin twin. It counts the bytes with a counter of the JVM, and not with JMH."],
    "code": demo("WordCountBench"),
    "expect": "On the test Mac, `wordsBySplit` had 54,400 B/op in each of three runs, and its time was between 19.7 and 26.0 microseconds. `wordsByScan` had 0.06 to 0.07 B/op. This is a small rest from JMH itself, and it means zero. The Kotlin twin prints 56,000 for `split`, because it makes a `List`, and 0 for the scan."}}
 ],
 "analogy": "Picture a restaurant that wants to know which of two cooks makes the soup faster. The manager starts a stopwatch, and stops it when the bowl is on the counter.\n\nOne cook sees that nobody eats the test bowls. So he stops making them, and the stopwatch shows zero. That is dead code. The other cook gets the same order each time, so she makes it before the doors open. That is a constant input.\n\nA fair test has a judge who eats each bowl: the returned result. The order is a surprise: the field that is not `final`. The cooks first make some bowls that do not count: the warm-up. And each cook gets a new kitchen, with no pots from the other one: the fork.\n\nThe picture breaks in one place. The cook knows that he cheats. C2 does not cheat. It deletes work that has no use, and your benchmark said that this work has none.",
 "in_your_world": "You meet this in a pull request with the words \"3 times as fast\". Ask how the author measured it. If the answer is a loop with `nanoTime` in a unit test, ask for a JMH benchmark.\n\nSearch your own tests for `System.nanoTime()` next to an `assert`. Such a test fails on a day when the build computer has much work.\n\nA benchmark answers one question about one small piece of code. It does not say which piece of your program is slow. For that you need a profiler, and the lessons on JFR and flame graphs have two of them.",
 "mistake": "The usual mistake is a benchmark with `@Fork(0)` or very few rounds, because the default takes minutes. The number comes quickly, and it has the old notes of the JVM in it.\n\nThe fix: one fork and short rounds while you write the benchmark, and then two forks or more for the number that you show. And look at the empty method first. If your benchmark scores the same, repair the benchmark before you talk about the result.",
 "compare": {
  "title": "The same input in Java and in Kotlin",
  "java": {"title": "ReadingBench.java", "src": "@State(Scope.Thread)\npublic class ReadingBench {\n    long words = 1_234;            // not final: the method reads the field\n\n    @Benchmark\n    public long seconds() {\n        return ReadingMath.readingSeconds(words);\n    }\n}"},
  "kotlin": {"title": "ReadingBench.kt", "src": "@State(Scope.Thread)\nopen class ReadingBench {              // open: JMH makes a subclass\n    var words = 1_234L             // var: the reader sees an input\n\n    @Benchmark\n    fun seconds(): Long = ReadingMath.readingSeconds(words)\n}"},
  "note": "`javac` copies a `final` field with a constant into each method that uses it, also when the field belongs to an object. `kotlinc` copies only a `const val`. So `val words = 1_234L` in a Kotlin class stays a read of the field.\n\nJMH makes its code with an annotation processor, and that one reads only Java. For benchmarks in Kotlin, a build needs a plugin such as kotlinx-benchmark. This lab has none."
 },
 "worked": {
  "title": "Check the claim \"the new word counter is 3 times as fast\"",
  "steps": [
   {"say": "A pull request has this test as its proof. Find the problems before you read on.",
    "code": "@Test\nvoid newCounterIsFaster() {\n    long t0 = System.nanoTime();\n    for (int i = 0; i < 1_000_000; i++) wordsByScan(\"the quick report\");\n    long newNs = System.nanoTime() - t0;\n    t0 = System.nanoTime();\n    for (int i = 0; i < 1_000_000; i++) wordsBySplit(\"the quick report\");\n    long oldNs = System.nanoTime() - t0;\n    assertTrue(newNs * 3 < oldNs);\n}", "lang": "java",
    "alt_lang": "kotlin", "alt_code": "@Test\nfun `new counter is faster`() {\n    var t0 = System.nanoTime()\n    repeat(1_000_000) { wordsByScan(\"the quick report\") }\n    val newNs = System.nanoTime() - t0\n    t0 = System.nanoTime()\n    repeat(1_000_000) { wordsBySplit(\"the quick report\") }\n    val oldNs = System.nanoTime() - t0\n    assertTrue(newNs * 3 < oldNs)\n}"},
   {"say": "The results have no use, so C2 can delete the work. The input is a constant. The two loops share one JVM. And a build computer with much work makes the test fail. So put the input into a field, and let `@Setup` fill it.",
    "code": jv("WordCountBench", "String[] lines;", "word on line number"), "lang": "java", "solo": True},
   {"say": "Return the result. JMH uses it, and C2 must do the work.",
    "code": jv("WordCountBench", "public long wordsByScan()", "return total;") + "\n}", "lang": "java",
    "alt_lang": "kotlin", "alt_code": kt("WordCountBench", "fun wordsByScan()", "return total") + "\n}"},
   {"say": "Turn the GC profiler on, so you get the bytes too.",
    "code": jv("WordCountBench", "var options = new OptionsBuilder()", ".build();"), "lang": "java", "solo": True},
   {"say": "Run it, and read the two numbers with their errors. On the test Mac the scan took 2.7 microseconds and 0 bytes. `split` took 19.9 microseconds and 54,400 bytes. The bytes are the safe part of the claim. For the time, use more forks and longer rounds.",
    "code": run("WordCountBench"), "lang": "bash"}
  ]
 },
 "lab": {
  "title": "Repair three broken benchmarks",
  "minutes": 15,
  "files": [f"{DIR}/DeadResultBench.java", f"{DIR}/ConstantInputBench.java", f"{DIR}/ColdBatchBench.java"],
  "run": "./gradlew :performance:test --tests 'workbench.performance.l03.*'",
  "steps": [
   "Run the tests from the `labs` folder. Five of the six fail. They measure no time: they call your methods and read their annotations.",
   "`DeadResultBench`: give the result of `seconds()` to JMH.",
   "`ConstantInputBench`: make `words` an input that the compiler does not know. Keep its name, because the test sets it.",
   "`ColdBatchBench`: make the batch in a method with `@Setup`, so `totalSeconds()` only adds. Then give it three warm-up rounds or more, and one fork or more.",
   "Run the tests until all six pass."
  ],
  "hints": [
   "For `DeadResultBench`, change `void` to `long`, and write `return`.",
   "Look at `ConstantInputBench` with `javap -c -p` before and after. The line `ldc2_w` becomes `getfield`.",
   "Use `@Setup(Level.Trial)`: it runs one time in each fork. `Level.Invocation` runs before each call, and that disturbs a short benchmark."
  ],
  "done_when": "All six tests in `BrokenBenchmarksTest` pass."
 },
 "drill": {
  "title": "A full benchmark from memory",
  "minutes": 5,
  "prompt": "Close this page. Write a JMH benchmark that adds the reading times of 1,000 documents. `Fixtures.batch(1000)` gives you their numbers of words. Write the state, the setup, the warm-up, the measurement, the forks and the mode. Then check the place where the batch is made, the result and the fields.",
  "answer": {"lang": "java", "src": read(f"{SRC}/solution/{P}/ColdBatchBench.java").split("import java.util.concurrent.TimeUnit;\n\n")[1].rstrip(), "solo": True}
 },
 "recap": [
  "If nobody uses a result, C2 can delete the work. The loop of `NanoLoop` then took 0.0000 ns for each call.",
  "Two tests in one JVM share the notes of the JVM. The same code was 3 times as slow as the second test.",
  "JMH does a warm-up that does not count, then the measurement, and then all of it again in a new JVM.",
  "Return each result, and put an empty benchmark next to it. A benchmark with the same score measures nothing.",
  "Read each input from a field of the `@State` object that is not `final`.",
  "`-prof gc` gives bytes for each operation. They stay the same on a computer with much work, and the time does not."
 ],
 "quiz": [
  {"q": "A benchmark is `public void seconds() { ReadingMath.readingSeconds(words); }`. It has the same score as an empty benchmark. What do you change?",
   "options": ["The number of warm-up rounds", "The method: it must return the result", "The field `words`: it must be `final`", "The unit: nanoseconds are too large"], "answer": 1,
   "why": "Nobody uses the result, so C2 deletes the calculation. JMH uses a value that you return. The same score as the empty benchmark is the sign for it."},
  {"q": "Which input can the compiler copy into a Java benchmark as a fixed number?",
   "options": ["`private final long words = 1_234;`", "`long words = 1_234;` in the `@State` class", "`@Param(\"1234\") long words;`", "`long words;` with a value from a `@Setup` method"], "answer": 0,
   "why": "`javac` copies a `final` field with a constant into the method: `ldc2_w 1234`. The method reads the other three fields in each call."},
  {"q": "Your automatic build must fail when a word counter gets worse. The build computer does other work too. Which number do you check?",
   "options": ["The time in ns/op", "The error of the time", "The number of rounds", "The bytes in B/op"], "answer": 3,
   "why": "For warm code and the same input, the bytes of each call stay the same. The time changes with the other work of the computer, so a limit for the time fails with no reason."},
  {"q": "A person on your team uses `@Fork(0)` to save time. What can go wrong?",
   "options": ["The benchmark has no warm-up any more", "`@Setup` does not run", "Code that ran before can change the result", "JMH does not print a score"], "answer": 2,
   "why": "With no fork, the benchmark runs in the JVM that started JMH. The notes about types and branches are from all code that ran there. `OrderDemo` shows what this can do."},
  {"q": "A shared loop calls `counter.count(line)`. It ran 20 million times with one type, and now a second type comes to the call. What does the JVM do?",
   "options": ["A trap fires, and C2 compiles the loop again for two types", "It keeps the code, because both types have the same method", "It stops with a `ClassCastException`", "It starts a new JVM for the second type"], "answer": 0, "from": "perf-02",
   "why": "C2 made the code for the one type that it saw. The second type goes into an uncommon trap, and the loop gets new code. This is why the second test of one JVM is not like the first one."}
 ],
 "flashcards": [
  {"front": "Why did a loop with `Math.sqrt(x)` report 0.0000 ns?", "back": "Dead-code elimination: nobody used the result, so C2 deleted the call and the loop."},
  {"front": "How do you make sure that C2 does the work of a benchmark?", "back": "Return the result. With two results, give each one to `Blackhole.consume`."},
  {"front": "Why must an input of a benchmark not be `final`?", "back": "`javac` copies the constant into the method, and C2 can calculate the answer one time."},
  {"front": "What does `@Fork(2)` do?", "back": "JMH runs the full benchmark in two new JVMs, one after the other. Each one starts with no old notes."},
  {"front": "What is `gc.alloc.rate.norm`?", "back": "The bytes of new objects for each operation. You get it with `-prof gc`."},
  {"front": "What is an empty benchmark good for?", "back": "It shows the cost of JMH itself. A benchmark with the same score measures nothing."},
  {"front": "Which Kotlin property does the compiler copy into a method?", "back": "Only a `const val`. A `val` in a class stays a read of the field."}
 ],
 "terms": [
  {"term": "Benchmark", "plain": "A program that measures how long a piece of code takes."},
  {"term": "Dead-code elimination", "plain": "The compiler deletes work when nobody uses its result."},
  {"term": "Constant folding", "plain": "The compiler calculates a result one time, because it knows all inputs."},
  {"term": "JMH", "plain": "The benchmark tool of the OpenJDK project. It makes the measuring loop and starts the JVMs."},
  {"term": "Fork", "plain": "A new JVM that JMH starts for a benchmark."},
  {"term": "`@State`", "plain": "Marks a class whose object holds the input of a benchmark."},
  {"term": "Blackhole", "plain": "An object of JMH that uses a value, so C2 must calculate it."},
  {"term": "B/op", "plain": "The bytes of new objects for one operation of a benchmark."}
 ],
 "explain_back": {
  "prompt": "A person on your team writes: \"new counter 12 ns, old counter 40 ns\". The numbers come from two loops with `System.nanoTime()` in one test. Explain why you do not trust them, and what you want to see.",
  "answer": "The two loops ran in one JVM, so the first one left its notes for the second one. That alone can make the same code some times slower. I also do not know if the results are used: if not, C2 can delete the work. I want to see a JMH benchmark. It returns the count, reads the text from a field that is not `final`, and has an empty benchmark next to it. It runs in two forks or more. With `-prof gc` I also see the bytes, and they stay the same on each computer with the same JDK."
 },
 "deeper": {
  "minutes": 8,
  "body": "JMH has more than the average time. `Mode.SampleTime` writes down the times of single calls, and prints percentiles. Use it for a question about slow requests. `Mode.SingleShotTime` measures one call with no warm-up, for a question about a cold start.\n\n`@Threads(4)` runs the benchmark on four threads, and `@State(Scope.Benchmark)` gives all of them the same object. So you can measure threads that disturb each other. The lesson on caches and false sharing shows such a case with a demo.\n\n`-prof stack` shows where the threads are. `-prof perfasm` shows the machine code, but it needs the tool `perf` of Linux. Not measured on the test Mac. Source: the sample `JMHSample_35_Profilers`."
 },
 "sources": [
  {"title": "JMH: the project page", "url": "https://github.com/openjdk/jmh"},
  {"title": "JMHSample_11_Loops", "url": LOOPS},
  {"title": "JMHSample_12_Forking", "url": FORK},
  {"title": "JMHSample_10_ConstantFold", "url": FOLD},
  {"title": "JMHSample_35_Profilers", "url": PROF}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/perf03_stage.py)
from perf03_stage import STAGE
L["stage"] = STAGE
save(L, 5.6)
