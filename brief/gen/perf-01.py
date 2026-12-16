"""Lesson perf-01, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/perf-01.py

Each output in this lesson comes from a run of a lab demo on the test Mac (Apple M2 Max, 12 cores, macOS 27.0.1,
OpenJDK 25.0.5, Kotlin 2.4.21; the counts of part 2 also with OpenJDK 21.0.13 and 27.0.1). The runs, the sources and the
choice of each figure are in brief/retrofit/perf-01.md.
"""
import json, pathlib, re, sys, textwrap
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, compare, figure, flow, sequence, tw

UNIT = "l01"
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

HS = "https://raw.githubusercontent.com/openjdk/jdk/jdk-25-ga/src/hotspot/share"
POL, POLC = HS + "/compiler/compilationPolicy.hpp", HS + "/compiler/compilationPolicy.cpp"
TASK, BROKER = HS + "/compiler/compileTask.cpp", HS + "/compiler/compileBroker.cpp"
GLOB, CACHE = HS + "/compiler/compiler_globals.hpp", HS + "/code/codeCache.cpp"
J515 = "https://openjdk.org/jeps/515"
RPOL = {"title": "compilationPolicy.hpp (JDK 25): the five tiers and their rules", "url": POL, "kind": "read"}

# ------------------------------------------------------------------ part 1 (the video is at this index)
S0 = """Run the same code many times before you judge its speed. The JVM makes it faster while it runs.

The report service reads a document, and says how long a person needs to read it:

""" + pair(jv("WarmupDemo", "// seconds to read", "}"), kt("WarmupDemo", "// seconds to read", "fun readingSeconds")) + """

`WarmupDemo` does this for 20,000 documents, and measures the batch. Then it does the same batch again, 400 times in all. On the test Mac, the time went down in two steps:

```text
batch   1:    503 us
batch   2:    440 us
batch   3:    430 us
batch   4:    215 us
batch   5:     75 us
batch  12:     57 us
batch  50:     58 us
batch 100:     17 us
batch 400:     16 us
```

Nobody changed a line. What changed is the program that runs your code.

`javac` and `kotlinc` write bytecode: short instructions for the JVM. HotSpot, the JVM of OpenJDK, has three ways to run them:

- The interpreter reads one instruction at a time, and does it. It is ready at once, and slow.
- C1 is a compiler that works quickly. It makes machine code, and this code can also take notes.
- C2 is a compiler that takes more time. It reads the notes, and makes faster machine code.

The notes are the profile of a method. They say which branches ran, and which types came to each call. C1 and C2 work while your program runs, so people call them the JIT: just in time.

The first step down is C1, at batch 5. Its code counts and writes notes, and that has a price. The second step is C2.

You can take the compilers away. With the interpreter only, each batch took 625 to 1,196 us, and batch 400 was no faster than batch 1. With C1 and no notes, batch 12 took 17 to 33 us. For this short method, C2 did not win against C1 with no notes. The lesson on inlining shows the code where C2 wins.

Next action: run the box below, and find the two steps in your own numbers."""
R0 = [("batch 1", 503, "503 us", "stone"), ("batch 4", 215, "215 us", "stone"), ("batch 5", 75, "75 us", "stone"),
      ("batch 50", 58, "58 us", "stone"), ("batch 100", 17, "17 us", "stone"), ("batch 400", 16, "16 us", "stone")]
L0 = "The time of the same batch in microseconds. Batch 1: 503. Batch 4: 215. Batch 5: 75. Batch 50: 58. Batch 100: 17. Batch 400: 16."
FIG0 = figure("The same batch went from 503 to 17 microseconds, in two steps",
              "The time of one batch of 20,000 equal calculations, in microseconds.",
              bars(R0, 503, L0, 4), bars(R0, 503, L0, 4, wide=False),
              "From `WarmupDemo` on the test Mac, JDK 25.0.5, the first of three runs. Batch 1 took 503 to 746 us, batch 50 took 58 to 86 us, and batch 100 took 17 to 24 us.")

# ------------------------------------------------------------------ part 2
S1 = """Count calls, and not seconds: the JVM compiles a method when it was called often enough. `TierStepsDemo` counts the calls for you.

The JVM has five levels, the tiers:

| Tier | What runs the method | Notes |
|---|---|---|
| 0 | the interpreter | counts calls and loops |
| 1 | C1 | none: for very small methods |
| 2 | C1 | counts calls and loops only |
| 3 | C1 | all notes: branches and types |
| 4 | C2 | uses the notes of tier 3 |

The demo starts a JVM that must wait for each compile. So the count is exact. It prints:

```text
words     tier 1 at call 128
seconds   tier 3 at call 256, tier 4 at call 1,280
checked   tier 3 at call 256, tier 4 at call 5,376
```

JDK 21, 25 and 27 gave the same numbers, in Java and in Kotlin. The three methods take three ways:

- `words` only reads a field. C2 cannot make it better, so it gets tier 1, and stays there.
- `checked` has one `if`. It goes from tier 0 to tier 3, and then to tier 4. That is the usual way.
- `seconds` has no branch and no call, so there is nothing to note. It goes to C2 early.

Why 256 and not 200? The limit for tier 3 is 200 calls, and the interpreter looks at its counter only each 128 calls. The limit for tier 4 is 5,000 more calls, and tier 3 looks each 1,024 calls.

In a real program the compilers work in the background, and your code does not wait. When many methods wait for a compiler, the JVM makes these limits higher. So use the numbers as a size, and not as a promise.

You can read in old texts that a method gets compiled after 10,000 calls. That is the flag `CompileThreshold`. It counts only when you turn the tiers off. With `-XX:CompileThreshold=3000`, our demo printed the same four lines.

Next action: run the box below, and write how many calls your `if` costs."""
L1 = "One method goes through three stages. Calls 1 to 256: the interpreter, which counts. From call 256: C1 at tier 3, which takes notes. From call 5,376: C2 at tier 4, which uses the notes."
F1 = [(("Tier 0: interpreter", "Tier 0: interpreter"), "calls 1 to 255", "stone"), (("Tier 3: C1 with notes", "Tier 3: C1 with notes"), "from call 256", "sky"), (("Tier 4: C2", "Tier 4: C2"), "from call 5,376", "acc")]
FIG1 = figure("A method with one `if` gets to C2 at call 5,376",
              "The usual way of a method, with the count of its calls.",
              flow(L1, F1), flow(L1, F1, wide=False),
              "From `TierStepsDemo`, the method `checked`: the same counts with JDK 21.0.13, 25.0.5 and 27.0.1. The demo makes the program wait for each compile.")

# ------------------------------------------------------------------ part 3
S2 = """Add `-XX:+PrintCompilation`, and the JVM prints one line when it starts a compile. A second kind of line says that it stopped the use of some code.

The demo `Hot` adds up the reading time of a document. A document is a list of blocks, and each kind of block knows its own time:

""" + pair(jv("Hot", "static long readingMillis", "    }\n" if False else "return sum;") + "\n}", kt("Hot", "fun readingMillis", "return sum") + "\n}") + """

These are six of its lines on the test Mac:

```text
59   23 %     3       workbench.performance.l01.Hot::readingMillis @ 11 (42 bytes)
59   24       3       workbench.performance.l01.Hot::readingMillis (42 bytes)
59   25 %     4       workbench.performance.l01.Hot::readingMillis @ 11 (42 bytes)
61   26       4       workbench.performance.l01.Hot::readingMillis (42 bytes)
63   24       3       workbench.performance.l01.Hot::readingMillis (42 bytes)   made not entrant: not used
74   26       4       workbench.performance.l01.Hot::readingMillis (42 bytes)   made not entrant: uncommon trap
```

Read the third line with the figure. 59 ms after the start of the JVM, compile number 25 started. The `%` says that it is for a loop. The 4 is the tier, so C2 did the work. The method has 42 bytes of bytecode. This is not the size of the machine code.

Between the number and the tier are five places for flags. `%` is a compile for a loop. `s` is a `synchronized` method, and `!` is a method with a `try`. `b` is a compile that the program waited for. `n` is a method in C, for example `System.arraycopy`.

The number of the compile connects two lines. Compile 24 started at 59 ms, and the JVM stopped its use at 63 ms.

Two warnings. The times and the numbers change with each run, so do not compare two logs line by line. And the JVM compiles its own methods too. Keep only the lines with the name of your package.

Next action: run the box below, and find the first line with a 4."""
PARTS = [("59", "time in ms"), ("25", "compile number"), ("%", "for a loop"), ("4", "tier 4: C2"), ("Hot::readingMillis", "the method"), ("@ 11", "top of the loop"), ("(42 bytes)", "bytecode size")]
L2 = "One line of the log and its seven parts. 59: milliseconds since the start. 25: the number of the compile. A percent sign: it is for a loop. 4: tier 4, so C2. Hot::readingMillis: the method. @ 11: the top of the loop. 42 bytes: the size of the bytecode."
def line(wide):
    if wide:
        s = Svg(700, 144, L2)
        W = [48, 48, 40, 48, 178, 66, 116]
        x = (700 - sum(W) - 6 * 12) / 2
        for i, ((t, n), w) in enumerate(zip(PARTS, W)):
            s.card(x, 54, w, 36, t, "acc" if i == 3 else "stone")
            c = x + w / 2
            if i % 2 == 0:
                s.line(c, 34, c, 50, "axis")
                s.text(max(c, tw(n, "cap") / 2 + 4), 24, n, "cap")
            else:
                s.line(c, 94, c, 110, "axis")
                s.text(c, 126, n, "cap")
            x += w + 12
        return s.svg()
    s = Svg(340, 7 * 42 + 6, L2)
    for i, (t, n) in enumerate(PARTS):
        y = 6 + 42 * i
        s.card(20, y, 170, 32, t, "acc" if i == 3 else "stone")
        s.text(202, y + 21, n, "cap", "start")
    return s.svg()
FIG2 = figure("One digit in the line says which compiler works",
              "One line of `-XX:+PrintCompilation`, part by part. The package is left out.",
              line(True), line(False),
              "From `Hot` on the test Mac, JDK 25.0.5. A line that ends with `made not entrant` has the same parts.")

# ------------------------------------------------------------------ part 4
S3 = """Look for a `%` when one call has a long loop. The JVM can change the code of a method in the middle of its loop.

`Hot` calls `longLoop` one time. The loop in it has 50 million laps. One call is far below 200 calls, but the log has these lines:

```text
22   15 %     3       ...Hot::longLoop @ 4 (27 bytes)
22   17 %     4       ...Hot::longLoop @ 4 (27 bytes)
```

The JVM counts the laps of a loop too. `TierStepsDemo` has a method with one long loop, and it prints:

```text
scanBook  tier 3 at lap 60,416, tier 4 at lap 101,376
```

Normal machine code starts at the first line of the method. That does not help a call that is already at lap 60,416. So the JVM makes a second version, with its door at the top of the loop. It copies the local variables into this version, and the call goes on there. The name is on-stack replacement, OSR.

The number after the `@` is this door. `javap -c` shows it:

```text
static long longLoop();
   0: lconst_0
   ...
   4: iload_2                 the top of the loop, and the door
   5: ldc     #13             50,000,000
   7: if_icmpge 25            leave the loop here
   ...
  22: goto    4               one more lap
  25: lload_0
  26: lreturn
```

The log has one more line for `longLoop`, at the end of the loop:

```text
57   17 %     4       ...Hot::longLoop @ 4 (27 bytes)   made not entrant: uncommon trap
```

The notes of C1 said that the exit at 7 was never used. So C2 made no code for the exit. It put a trap there, and the trap gives the call back to the interpreter.

This matters when you measure. A long loop in `main` measures the loop version of your code. A service calls its methods many times, so it runs the normal version. The lesson on JMH shows the tool that keeps the two apart.

Next action: run the two commands of the box, and find the door of `longLoop`."""
def door(osr):
    def draw(s, x, y):
        rows = [("0: the start", "stone"), ("4: the loop", "sky"), ("25: the end", "stone")]
        for i, (t, hue) in enumerate(rows):
            s.card(x + 146, y + 4 + i * 52, 168, 34, t, hue)
            if i:
                s.line(x + 230, y + 4 + i * 52 - 15, x + 230, y + 4 + i * 52 - 4, "ln", True)
        k = 1 if osr else 0
        s.card(x + 2, y + 4 + k * 52, 108, 34, "lap 60,416" if osr else "a new call", "acc" if osr else "peach")
        s.line(x + 114, y + 21 + k * 52, x + 140, y + 21 + k * 52, "ln", True)
    return draw
L3 = "Two versions of the machine code of one method. In the normal version, a new call comes in at the start of the method. In the version for the loop, the call that is at lap 60,416 comes in at the top of the loop."
A3, B3 = ("Normal code: in at the start", door(False)), ("OSR code: in at the loop", door(True))
FIG3 = figure("OSR code has its door at the loop, so a call can change over in the middle",
              "Two compiled versions of one method, and the place where a call comes in.",
              compare(L3, 152, A3, B3), compare(L3, 152, A3, B3, wide=False),
              "The numbers on the left of the colon are the places in the bytecode of `longLoop`. Lap 60,416 is from `TierStepsDemo`.")

# ------------------------------------------------------------------ part 5
S4 = """Read the words after `made not entrant`. They say why the JVM stopped the use of some machine code.

"Not entrant" means that no new call goes in. On the test Mac, the log of `Hot` had three reasons:

| Words in the log | What occurred | Is it normal? |
|---|---|---|
| `not used` | a newer compile of the method took over | yes |
| `OSR invalidation of lower level` | the loop code of C2 took over from C1 | yes |
| `uncommon trap` | C2 left something out, and then it occurred | look at it |

JDK 21 prints only `made not entrant`, with no reason.

The third reason is the one to know. In the first half of `Hot`, a document has only paragraphs. The notes of C1 say: one type came to `b.millis()`, 20,000 documents long. So C2 makes code for paragraphs, and a trap for all other types.

Then the second document comes, with headings and quotes. The figure shows what the JVM did at 74 ms. The two versions of C2 ended at the same time. A new compile started at once, with new notes.

This is called deoptimization. The program gave the correct sum, because the trap gives the call back to the interpreter at the exact instruction. You lose milliseconds, and no result.

The log has a limit. It says when C2 code ended, and not which instruction had the trap. This flag tells more:

```text
$ java -Xlog:deoptimization=debug ... Hot child
... Hot.longLoop()J trap_bci=7 osr_bci=4 unstable_if reinterpret
... Hot.readingMillis(...)J trap_bci=27 class_check maybe_recompile
```

Instruction 7 of `longLoop` is the exit of the loop. Instruction 27 of `readingMillis` is the call of `millis()`. The lesson on inlining goes on from here.

Next action: run the box below, and name the instruction of each trap."""
G = [("23: C1, loop", 59, 61, "sky"), ("24: C1", 59, 63, "sky"), ("25: C2, loop", 59, 74, "mint"), ("26: C2", 61, 74, "mint"), ("31: C2 again", 74, 79, "mint")]
L4 = "Five compiled versions of readingMillis on a time line in milliseconds. Number 23, C1 for the loop: 59 to 61. Number 24, C1: 59 to 63. Number 25, C2 for the loop: 59 to 74. Number 26, C2: 61 to 74. At 74, headings and quotes come. Number 31, C2 again: from 74 to the end."
def lives(wide):
    W, left, right, row, y0 = (700, 130, 680, 34, 44) if wide else (340, 116, 330, 34, 44)
    X = lambda t: left + (right - left) * (t - 58) / 21
    s = Svg(W, y0 + 5 * row + 30, L4)
    t = "headings and quotes come" if wide else "new types come"
    w = tw(t) + 18
    s.card(min(X(74) - w / 2, W - w - 4), 4, w, 28, t, "acc")
    s.line(X(74), 36, X(74), y0 + 5 * row, "ln-r")
    s.line(left, y0 + 5 * row + 2, right, y0 + 5 * row + 2, "axis")
    for i, (n, a, b, hue) in enumerate(G):
        y = y0 + i * row
        s.text(8, y + 18, n, "lbl", "start")
        s.rect(X(a), y + 4, X(b) - X(a) - 2, 20, "bar " + hue, rx=3)
    for v in ((59, 63, 74) if wide else (59, 74)):
        s.text(X(v), y0 + 5 * row + 18, f"{v} ms", "cap sm")
    return s.svg()
FIG4 = figure("Two new types ended both C2 versions of `readingMillis` at 74 ms",
              "The five compiled versions of one method. A bar starts with the compile, and ends at `made not entrant`.",
              lives(True), lives(False),
              "From one run of `Hot` on the test Mac, JDK 25.0.5. The number before the name is the number of the compile. Times and numbers change with each run.")

# ------------------------------------------------------------------ part 6
S5 = """Compiled code has a place of its own: the code cache. It is memory outside the heap, and you can ask the JVM how full it is.

With the tiers on, the JVM reserves 240 MB for it, in three parts. One part is for the code of tier 1 and tier 4. One part is for tier 2 and tier 3, the code with counters. A small part is for the code of the JVM itself, such as the interpreter.

How much does a program need? This command compiles the demos of this lesson with `javac`, and prints the code cache at the end. On the test Mac, it used 5 MB of the 240:

```text
CodeHeap 'non-profiled nmethods': size=120032Kb used=502Kb ...
CodeHeap 'profiled nmethods': size=120032Kb used=3164Kb ...
CodeHeap 'non-nmethods': size=5712Kb used=1264Kb ...
CodeCache: size=245776Kb, used=4930Kb, max_used=4995Kb, free=240843Kb
```

An nmethod is one compiled method. About 2,100 of them were in the cache.

A large service has many more methods, and can fill the cache. To see that with a small program, make the cache small. With 3 MB, the same `javac` worked, and kept only about 850 compiled methods. The JVM threw cold code away, to make room. There was no error and no warning. The methods that it threw away ran in the interpreter again.

What if there is no room at all? Not measured on the test Mac. The source code of the JVM has a warning for it: `CodeCache is full` and the compiler stops.

You can ask a program that runs. The process number comes from `jcmd -l`:

```bash
jcmd <pid> Compiler.codecache
```

Look at `used` before you change `-XX:ReservedCodeCacheSize`. If it is far below `size`, a larger cache does not help.

Next action: run the box below, and compare the two numbers of compiled methods."""
C5 = [("C2, and tier 1", 502, 120032, "mint"), ("C1 with counters", 3164, 120032, "sky"), ("the JVM itself", 1264, 5712, "stone")]
L5 = "The three parts of the code cache, drawn to scale. For C2 and tier 1: 0.5 of 117 MB used. For C1 with counters: 3.1 of 117 MB used. For the JVM itself: 1.2 of 5.6 MB used."
def cache(wide):
    W = 700 if wide else 340
    s = Svg(W, 3 * 52 + 6, L5)
    left, span = (150, 400) if wide else (10, 320)
    for i, (n, used, size, hue) in enumerate(C5):
        y = 6 + i * 52
        t = f"{used / 1024:.1f} of {size / 1024:.0f} MB" if i < 2 else "1.2 of 5.6 MB"
        if wide:
            s.text(10, y + 21, n, "lbl", "start"); s.text(690, y + 21, t, "lbl num", "end"); yb = y + 4
        else:
            s.text(10, y + 13, n, "lbl", "start"); s.text(330, y + 13, t, "lbl num", "end"); yb = y + 20
        w = span * size / 120032
        s.rect(left, yb, w, 24, "bar stone", rx=3)
        s.rect(left, yb, max(3, span * used / 120032), 24, "bar " + ("acc" if i == 1 else hue), rx=2)
    return s.svg()
FIG5 = figure("The code of a short `javac` run fills 5 MB of the 240",
              "The three parts of the code cache, to scale. The filled piece at the left is in use.",
              cache(True), cache(False),
              "From `javac -J-XX:+PrintCodeCache` on the test Mac, JDK 25.0.5. In three runs, the code with counters took 3.1 to 3.2 MB.")

# ------------------------------------------------------------------ part 7
S6 = """Measure after the warm-up, or say that you measured a cold start. All machine code is gone when the process ends.

Run `WarmupDemo` two times. Batch 1 of the second run is as slow as batch 1 of the first. On the test Mac, five starts with the same class gave 458 to 746 us.

For a service, this is a real cost. After a new version goes live, the first thousands of requests run in the interpreter and in C1. The compilers need processor time too, and they take it from the same machine. A load test in the first minute measures this state.

There are two answers:

1. Send practice requests to the new copy before real users come. Use the same kinds of requests as your users.
2. On JDK 25, give the JVM the notes of an earlier run. The file is called an AOT cache. It keeps loaded classes and the profiles of methods. It does not keep the machine code.

The second answer is easy to try with `WarmupDemo`. The first command makes the file, and the second one uses it:

```bash
java -XX:AOTCacheOutput=warm.aot -cp warm.jar workbench.performance.l01.WarmupDemo
java -XX:AOTCache=warm.aot -cp warm.jar workbench.performance.l01.WarmupDemo
```

On the test Mac, batch 2 then took 68 to 83 us in place of 404 to 411. The notes were there, so the compilers did not have to wait for 256 calls. Later batches were the same.

The limits: the program must be in a JAR, and the file fits only this JAR and this JDK. The lesson on the AOT cache has the full method.

Next action: run the box below, and compare batch 2 of the two runs."""
R6 = [("batch 1, no file", 462, "462 us", "stone"), ("batch 1, AOT cache", 213, "213 us", "butter"), ("batch 2, no file", 408, "408 us", "stone"),
      ("batch 2, AOT cache", 83, "83 us", "butter"), ("batch 4, no file", 187, "187 us", "stone"), ("batch 4, AOT cache", 84, "84 us", "butter")]
L6 = "The time of a batch in microseconds, with no file and with an AOT cache. Batch 1: 462 and 213. Batch 2: 408 and 83. Batch 4: 187 and 84."
FIG6 = figure("With the notes of an earlier run, batch 2 is already fast",
              "The time of one batch in microseconds, with no file and with an AOT cache.",
              bars(R6, 462, L6, 3), bars(R6, 462, L6, 3, wide=False),
              "From `WarmupDemo` in a JAR on the test Mac, JDK 25.0.5, the first of three runs of each kind. From batch 100 on, both took 14 to 16 us.")

# ------------------------------------------------------------------ the record
CP = "performance/build/classes/java/demo"
L = {
 "id": "perf-01", "format": 2,
 "title": "From bytecode to machine code: interpreter, C1, C2",
 "minutes": 80,
 "goal": "By the end, you can say what runs a method now: the interpreter, C1 or C2. You can read each part of a `-XX:+PrintCompilation` line. You can also say why a JVM is slow after its start, and measure after that time.",
 "before": [{"id": "cls-02", "idea": "`javac` and `kotlinc` write bytecode. Each instruction has a number, and `javap -c` prints them."},
            {"id": "cls-01", "idea": "The JVM loads a class at its first use, so the first call of a program does more work."}],
 "warmup": {
  "q": "A method `scanBook` is called one time. Its loop has 200,000 laps. When does HotSpot make machine code for it?",
  "options": ["Never, because one call is far below the limit", "After the call ends, for the next call", "In the middle of the loop, at lap 60,416", "Before the first lap, when the class loads"],
  "answer": 2,
  "why": "The JVM counts the laps of a loop and not only calls. On the test Mac, C1 started at lap 60,416 and C2 at lap 101,376. The call went on in the new code, from the top of the loop. This is on-stack replacement."
 },
 "sections": [
  {"h": "Every method starts in the interpreter and climbs to C2", "body": S0, "figure": FIG0, "refs": [RPOL],
   "try": {"title": "Find the two steps", "minutes": 5,
    "steps": ["Write your guess: how much faster is batch 400 than batch 1?",
              "Run the command of the box from the `labs` folder. Mark the two places where the time falls.",
              f"Run it again with `-Pargs=int`, and then with `-Pargs=c1`. Compare the last batches of the three runs."],
    "code": demo("WarmupDemo"),
    "expect": "With no argument: about 500 to 750 us, then 57 to 89 us from batch 8, then 16 to 25 us from batch 100. With `int`, all batches stay at 625 to 1,200 us. With `c1`, there is only one step, to 17 to 35 us. With much other work on the Mac, all times were about two times as long, with the same two steps. The demo runs on the JDK that runs Gradle."}},
  {"h": "How many calls a compiler waits for", "body": S1, "figure": FIG1,
   "refs": [RPOL, {"title": "compilationPolicy.cpp (JDK 25): very small methods, and methods with nothing to note", "url": POLC, "kind": "read"},
            {"title": "compiler_globals.hpp (JDK 25): the limits of each tier", "url": GLOB, "kind": "read"}],
   "try": {"title": "Count the calls", "minutes": 4,
    "steps": ["Read the four methods of the demo. Write which one gets tier 1.",
              "Run the command of the box.",
              "Add `&& words > -5` to the `if` of `checked`. Run it again: does the second branch change the count? Then take it out."],
    "code": demo("TierStepsDemo"),
    "expect": "The four lines of the text, with the same counts in each run. A second branch changes nothing: the JVM counts calls, and not branches. The Kotlin twin prints `getWords` in place of `words`, because the property has a getter with that name."}},
  {"h": "Read one line of `-XX:+PrintCompilation`", "body": S2, "figure": FIG2,
   "refs": [{"title": "compileTask.cpp (JDK 25): the code that prints the line and its flags", "url": TASK, "kind": "read"},
            {"title": "compileBroker.cpp (JDK 25): the line comes before the compile", "url": BROKER, "kind": "read"}],
   "try": {"title": "Read the log of a small program", "minutes": 5,
    "steps": ["Run the command of the box. The demo starts a second JVM, and keeps the lines about its own classes.",
              "Find the first line of `readingMillis` with tier 4 and no `%`. Write its number.",
              "Find the later line with the same number. What came to the program just before it?"],
    "code": demo("Hot"),
    "expect": "`readingMillis` gets tier 3, then tier 4, then a `made not entrant: uncommon trap` with the same number, and a new tier 4. The headings and the quotes came just before that. With `-Pargs=all`, you also see the methods of the JDK, for example `String::hashCode`. In Kotlin the method has 43 bytes, and its door is `@ 14`."}},
  {"h": "OSR: new code in the middle of a loop", "body": S3, "figure": FIG3, "refs": [RPOL],
   "try": {"title": "Find the door of the loop", "minutes": 3,
    "steps": ["Run the first command from the `labs` folder. Find the instructions 4, 7 and 22.",
              "Run the second command. Write the number after the `@` in the lines of `longLoop`.",
              "Say what is at this number in the first output."],
    "code": bash(f"javap -c -p -cp {CP} workbench.performance.l01.Hot | grep -A 20 'long longLoop()'",
                 f"java -XX:+PrintCompilation -cp {CP} workbench.performance.l01.Hot child | grep longLoop"),
    "expect": "The number is 4, and instruction 4 is `iload_2`, the top of the loop. Instruction 22 is `goto 4`. The second command prints five lines. Four of them have a `%`. The line with no `%` is a normal C1 compile that nobody calls, because the method has only one call."}},
  {"h": "Why the JVM stops the use of compiled code", "body": S4, "figure": FIG4,
   "refs": [{"title": "JDK 25 release: `made not entrant` with a reason (nmethod.hpp)", "url": HS + "/code/nmethod.hpp", "kind": "read"}],
   "try": {"title": "Name the instruction of each trap", "minutes": 4,
    "steps": ["Run the command of the box from the `labs` folder.",
              "Write the two values of `trap_bci`, and the word after each one.",
              "Find the two instructions with the `javap` command of the box before this one. Use the name `readingMillis` for the second."],
    "code": bash(f"java -Xlog:deoptimization=debug -cp {CP} workbench.performance.l01.Hot child | grep -o 'Hot.*reinterpret\\|Hot.*maybe_recompile'"),
    "expect": "One line for `longLoop` with `trap_bci=7` and `unstable_if`: a branch that C2 left out. Then lines for `readingMillis` with `trap_bci=27` and `class_check`: a type that C2 did not expect. On the test Mac there were five of them, because some calls came before the new code was ready."}},
  {"h": "The code cache: where machine code lives", "body": S5, "figure": FIG5,
   "refs": [{"title": "codeCache.cpp (JDK 25): the three parts, and the messages when it is full", "url": CACHE, "kind": "read"}],
   "try": {"title": "Make the code cache too small", "minutes": 4,
    "steps": ["Run the first command from the `labs` folder. Write the value of `nmethods`.",
              "Run the second command. It does the same work with a code cache of 3 MB. Write `nmethods` again.",
              "Run `jcmd -l`, choose a Java process of your own, and run `jcmd <pid> Compiler.codecache`."],
    "code": bash("javac -J-XX:+PrintCodeCache -d performance/build/l01 performance/src/demo/java/workbench/performance/l01/*.java",
                 "javac -J-XX:+PrintCodeCache -J-XX:ReservedCodeCacheSize=3m -d performance/build/l01 performance/src/demo/java/workbench/performance/l01/*.java"),
    "expect": "About 2,100 compiled methods in the first run, and 830 to 880 in the second. With 3 MB there is only one part, so the output has one line for the cache. The second run is slower on most tries, but the time changes much with the other work on the computer."}},
  {"h": "Why every new JVM starts cold", "body": S6, "figure": FIG6,
   "refs": [{"title": "JEP 515: Ahead-of-Time Method Profiling", "url": J515, "kind": "read"}],
   "try": {"title": "Give the JVM the notes of an earlier run", "minutes": 5,
    "steps": ["Run the first two commands from the `labs` folder. They make a JAR and the file.",
              "Run the third command, and then the fourth. The third one uses no file.",
              "Compare batch 2 of the two outputs. You need JDK 25 or later."],
    "code": bash(f"jar cf performance/build/warm.jar -C {CP} workbench/performance/l01/WarmupDemo.class",
                 "java -XX:AOTCacheOutput=performance/build/warm.aot -cp performance/build/warm.jar workbench.performance.l01.WarmupDemo",
                 "java -cp performance/build/warm.jar workbench.performance.l01.WarmupDemo",
                 "java -XX:AOTCache=performance/build/warm.aot -cp performance/build/warm.jar workbench.performance.l01.WarmupDemo"),
    "expect": "The file has about 11 MB. With no file, batch 2 took 404 to 411 us in three runs. With the file, it took 68 to 83 us. From batch 100 on, there is no difference: both took 14 to 16 us."}}
 ],
 "analogy": "Picture a new cook. On the first day, she reads each dish from its recipe card, one line at a time. That is the interpreter.\n\nShe makes a mark for each order. A dish with many marks gets a short note on the wall: the quick way to make it. While she cooks from the note, she writes down what the guests change. That is C1, and what she writes down is the profile.\n\nA dish with very many orders she learns by heart, and she leaves out the steps that nobody asked for. That is C2. If a guest asks for such a step, she goes back to the card. That is a trap.\n\nThe picture breaks at night. The cook remembers the dish tomorrow. The JVM forgets all of it when the process ends.",
 "in_your_world": "You meet this after each deployment. The first requests take longer, and after some minutes the graph is flat. Compare the graph of two versions only after both are warm.\n\nYou meet it in tests too. A unit test that measures one call measures the interpreter. A short job, such as a command-line tool, can end before C2 is ready.\n\nWhen a person says \"the JIT does something strange\", add `-XX:+PrintCompilation` and look for your method. The log says which compiler worked, and when.",
 "mistake": "The usual mistake is to measure one call, or one batch, directly after the start. In our demo the first batch took 503 us and batch 100 took 17 us. Both numbers are correct, and they answer two different questions.\n\nThe fix: run the work many times, and look at all times before you use one. If the times still fall, the program is not warm. Then say which state you measured: cold or warm. For a small piece of code, use JMH.",
 "compare": {
  "title": "The same notes for Java and for Kotlin",
  "java": {"title": "Hot.java", "src": jv("Hot", "interface Block", "record Quote")},
  "kotlin": {"title": "Hot.kt", "src": kt("Hot", "interface KBlock", "class KQuote")},
  "note": "The JIT sees bytecode, and not your language. The two versions of `Hot` took the same steps: an OSR compile of `longLoop`, C2 for `readingMillis`, and a trap when the new types came. The method has 42 bytes in Java and 43 in Kotlin. The names in the log are different: a top-level function of `Hot.kt` is in the class `HotKt`."
 },
 "worked": {
  "title": "Follow one method through the log",
  "steps": [
   {"say": "Keep only the lines of one method. The log of `Hot` had 44 lines about compiles, and nine of them are about `readingMillis`.",
    "code": f"java -XX:+PrintCompilation -cp {CP} workbench.performance.l01.Hot child | grep readingMillis", "lang": "bash"},
   {"say": "Find each number two times: one line for its start, and one for its end. Number 24 lived from 59 to 63 ms. The reason is `not used`, so a better version was ready.",
    "code": "59   24       3       workbench.performance.l01.Hot::readingMillis (42 bytes)\n63   24       3       workbench.performance.l01.Hot::readingMillis (42 bytes)   made not entrant: not used", "lang": "text"},
   {"say": "Number 26 is that better version: tier 4, and no `%`. It ended at 74 ms with an `uncommon trap`. Something came that C2 left out. The source code says what: at this time the second document starts, with headings and quotes.",
    "code": "61   26       4       workbench.performance.l01.Hot::readingMillis (42 bytes)\n74   26       4       workbench.performance.l01.Hot::readingMillis (42 bytes)   made not entrant: uncommon trap", "lang": "text"},
   {"say": "Which version runs at the end? It is the last line with tier 4 and no `%` whose number has no `made not entrant`. Here that is 31. The lab asks you to write this rule as code.",
    "code": "74   31       4       workbench.performance.l01.Hot::readingMillis (42 bytes)", "lang": "text"}
  ]
 },
 "lab": {
  "title": "Parse PrintCompilation output",
  "minutes": 15,
  "files": ["labs/performance/src/main/kotlin/workbench/performance/l01/PrintCompilation.kt"],
  "run": "./gradlew :performance:test --tests 'workbench.performance.l01.*'",
  "steps": [
   "Run the tests from the `labs` folder. All 8 fail with `NotImplementedError`. The text in `PrintCompilationTest` is real output of `Hot` from JDK 21 and JDK 25.",
   "Write `parse(line)`. Return `null` for a line that is not about a compile.",
   "Make it accept three special lines: `(native)`, a line with no tier, and `made not entrant` with and without a reason.",
   "Write `parseAll`, then `deoptimizedFromC2`, then `runningInC2`. Read the comment above each one first.",
   "Run the tests until all 8 pass."
  ],
  "hints": [
   "The places are fixed: the time, the number, one space, then exactly five characters for the flags. After one more space comes the tier, if there is one.",
   "`MatchResult.destructured` gives the groups of a regex as strings. `toIntOrNull()` makes `null` from an empty group.",
   "`runningInC2` needs two passes. First collect the numbers of all lines with `made not entrant`. Then keep the lines with tier 4, no `%`, and a number that is not in this set."
  ],
  "done_when": "All 8 tests in `PrintCompilationTest` pass."
 },
 "drill": {
  "title": "Name the parts of a line from memory",
  "minutes": 4,
  "prompt": "Close this page. Write what each part of this line means. Then write one sentence for each of the tiers 0, 1, 3 and 4.\n\n```text\n57   17 %     4       Hot::longLoop @ 4 (27 bytes)   made not entrant: uncommon trap\n```",
  "answer": {"lang": "text", "src": "57              milliseconds since the start of the JVM\n17              the number of the compile (the line of its start has the same number)\n%               OSR: code for a loop\n4               tier 4: C2 made it\nHot::longLoop   class and method\n@ 4             the door: instruction 4, the top of the loop\n(27 bytes)      the size of the bytecode\nmade not ...    no new call goes in; C2 left something out, and it occurred\n\ntier 0   the interpreter, and it counts\ntier 1   C1 with no notes, for very small methods\ntier 3   C1 with all notes\ntier 4   C2, with the notes of tier 3"}
 },
 "recap": [
  "The interpreter runs a method first. C1 makes machine code that takes notes, and C2 uses the notes. The batch of the demo went from 503 to 58 to 17 us.",
  "The JVM counts calls. A method with one `if` got tier 3 at call 256 and tier 4 at call 5,376, on JDK 21, 25 and 27.",
  "A line of `-XX:+PrintCompilation` has the time, the number, the flags, the tier, the method and the size of its bytecode.",
  "OSR puts a call into new code in the middle of a loop. The `%` marks it, and the number after `@` is the door.",
  "`made not entrant` has a reason in JDK 25. `uncommon trap` with tier 4 means that C2 left something out, and then it occurred.",
  "Machine code lives in the code cache, and is gone at the end of the process. So measure warm, or say that you measured cold."
 ],
 "quiz": [
  {"q": "A nightly job calls `rebuildIndex()` one time. Its loop has 3 million laps. What do you expect in the log of `-XX:+PrintCompilation`?",
   "options": ["Nothing, because it has only one call", "One line with tier 4, after 10,000 laps", "Lines with a `%`, first with tier 3 and then with tier 4", "One line with tier 1, because it runs rarely"], "answer": 2,
   "why": "The JVM counts laps too. At about 60,000 laps C1 starts, and at about 100,000 laps C2 starts. Both compiles are for the loop, so both lines have a `%`."},
  {"q": "The log of your service shows this line two hours after the start: `Report::total (64 bytes)   made not entrant: uncommon trap`, with tier 4. What occurred?",
   "options": ["C2 left a case out, and now this case came", "The code cache is full", "The garbage collector moved the code", "A newer C2 version took over, as always"], "answer": 0,
   "why": "C2 makes code for that which the notes show, and puts a trap in all other places. A new type or a new branch fires the trap. One such line is normal. The same method again and again is worth a look."},
  {"q": "A test starts a JVM, calls `total()` one time with a short list, and gets 4 ms. The team writes \"total() needs 4 ms\". What did the test measure?",
   "options": ["The speed of C2 code", "Mostly the interpreter, and the load of the classes", "The speed of C1 code with notes", "The size of the code cache"], "answer": 1,
   "why": "One call is far below 256 calls, and the list is too short for OSR. So the interpreter ran the method. The first call also loads classes. Call it many times, and look at the later times."},
  {"q": "Which tool shows the number `4` in `Hot::longLoop @ 4` as an instruction?",
   "options": ["`jcmd <pid> Compiler.codecache`", "`javac -g`", "`jps -l`", "`javap -c`"], "answer": 3, "from": "cls-02",
   "why": "`javap -c` prints each instruction of a class file with its number. Number 4 of `longLoop` is `iload_2`, the first instruction of the loop. The other tools do not print bytecode."},
  {"q": "A program has a field with a getter `words()`. It is called a million times, and the log shows it with tier 1 only. Is this a problem?",
   "options": ["Yes, C2 has too much work and left it out", "Yes, the method is never fast", "No, the method is so small that C2 code is no better", "No, tier 1 code changes to tier 4 later"], "answer": 2,
   "why": "Tier 1 is C1 with no notes. The JVM uses it for very small methods, because C2 cannot make them faster. In the demo, the getter got tier 1 at call 128 and stayed there."}
 ],
 "flashcards": [
  {"front": "Which three things can run a method in HotSpot?", "back": "The interpreter (tier 0), C1 (tiers 1, 2 and 3) and C2 (tier 4)."},
  {"front": "What is in the profile of a method?", "back": "How often each branch ran, and which types came to each call. C1 code at tier 3 collects it, and C2 uses it."},
  {"front": "When does a normal method get to C1 and to C2?", "back": "After about 200 calls, and after about 5,000 more. With the exact counter: call 256 and call 5,376."},
  {"front": "What does a `%` in a PrintCompilation line mean?", "back": "OSR: the code is for a loop, and a call that runs now can go into it at the top of the loop."},
  {"front": "What is `made not entrant`?", "back": "No new call goes into this machine code. JDK 25 adds the reason."},
  {"front": "Why can C1 code be slower at tier 3 than at tier 1?", "back": "Tier 3 code counts and takes notes. Tier 1 code does not. In the demo: 57 to 89 us and 17 to 35 us."},
  {"front": "What does an AOT cache of JDK 25 keep, and what not?", "back": "It keeps loaded classes and profiles. It does not keep machine code."}
 ],
 "terms": [
  {"term": "Interpreter", "plain": "The part of the JVM that reads bytecode and does one instruction at a time."},
  {"term": "JIT", "plain": "Just-in-time compiler: it makes machine code while the program runs. HotSpot has two, C1 and C2."},
  {"term": "Tier", "plain": "A level from 0 to 4 that says what runs a method, and how many notes it takes."},
  {"term": "Profile", "plain": "The notes about a method: which branches ran, and which types came to each call."},
  {"term": "OSR", "plain": "On-stack replacement: a call changes from slow code to fast code in the middle of a loop."},
  {"term": "Uncommon trap", "plain": "A place in C2 code for a case that the notes never showed. It gives the call back to the interpreter."},
  {"term": "Code cache", "plain": "The memory outside the heap where the JVM keeps machine code."},
  {"term": "Warm-up", "plain": "The time when a new JVM still makes machine code, so the program is slower than later."}
 ],
 "explain_back": {
  "prompt": "A person on your team says: \"I measured the new method. The first run took 500 microseconds and a later run took 17. The measurement is broken.\" Explain what occurred, and what to write in the report.",
  "answer": "The measurement is correct. The first run was in the interpreter, which reads one instruction at a time. After some hundred calls, or 60,000 laps of a loop, C1 made machine code, and this code took notes. Then C2 used the notes and made faster code. So the same method has two or three speeds in the life of one process. In the report, I write the state: 500 microseconds cold, and 17 microseconds warm. If the method runs one time for each start, the cold number is the right one. If a service calls it all day, the warm number is."
 },
 "deeper": {
  "minutes": 8,
  "body": "Which of your own methods does C2 take? Start your program with `-XX:+PrintCompilation`, and count the methods of your package at tier 4:\n\n```bash\njava -XX:+PrintCompilation -jar app.jar > compile.log\ngrep -v 'made not entrant' compile.log | grep -E '^ +[0-9]+ +[0-9]+ .{5} 4 ' | grep -c 'com.example'\n```\n\nThe list is short for most programs. It is the part of your code where a faster algorithm helps.\n\nThe comment at the top of `compilationPolicy.hpp` in the source code of the JVM explains all rules in about one page. It also says why tier 2 is there. Tier 2 code is faster than tier 3 code by about 30%, so a method waits there when C2 has a long queue. In our short demo the difference was larger."
 },
 "sources": [
  {"title": "compilationPolicy.hpp (JDK 25): the five tiers and their rules", "url": POL},
  {"title": "compiler_globals.hpp (JDK 25): the limits of each tier", "url": GLOB},
  {"title": "compileTask.cpp (JDK 25): the format of a PrintCompilation line", "url": TASK},
  {"title": "codeCache.cpp (JDK 25): the parts of the code cache and the messages when it is full", "url": CACHE},
  {"title": "JEP 515: Ahead-of-Time Method Profiling", "url": J515}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/perf01_stage.py)
from perf01_stage import STAGE
L["stage"] = STAGE
save(L, 5.9)
