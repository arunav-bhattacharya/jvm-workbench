"""Generator of content/lessons/perf-04.json (format 2). Run: python3 brief/gen/perf-04.py"""
import json, pathlib, re, sys, textwrap
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, compare, figure, flow, sequence, tw

UNIT = "l04"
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

STRIPED = "https://github.com/openjdk/jdk/blob/jdk-25-ga/src/java.base/share/classes/java/util/concurrent/atomic/Striped64.java"
CONT = "https://github.com/openjdk/jdk/blob/jdk-25-ga/src/java.base/share/classes/jdk/internal/vm/annotation/Contended.java"
SHARE = "https://raw.githubusercontent.com/openjdk/jmh/master/jmh-samples/src/main/java/org/openjdk/jmh/samples/JMHSample_22_FalseSharing.java"
X86 = "https://raw.githubusercontent.com/openjdk/jdk/jdk-25-ga/src/hotspot/cpu/x86/globalDefinitions_x86.hpp"
ADDER = "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/concurrent/atomic/LongAdder.html"
JOL = "https://github.com/openjdk/jol"

# ------------------------------------------------------------------ part 1
S0 = """Think in cache lines, and not in fields. A processor moves memory in blocks, and all fields of one block travel together.

The main memory is slow. So each core, a unit that runs one thread at a time, has a small and fast memory next to it: the cache. The block that moves into a cache is a cache line. The JVM expects 64 bytes for a line on x86 and on ARM processors. On the test Mac, `sysctl hw.cachelinesize` says 128.

Many cores can have a copy of one line, to read it. To write, a core needs the only valid copy. The copies of the other cores become invalid. A core that needs the line again must get it again. This is cache coherence.

Now look at an object of the report service. One thread counts the documents that it read, and one counts the reports that it wrote:

""" + pair(jv("LayoutDemo", "static final class Adjacent", "volatile long written;") + "\n}", kt("LayoutDemo", "class KAdjacent", "var written") + "\n}") + """

Where are these two fields in the memory? JOL is a small OpenJDK library that reads it from the running JVM. `LayoutDemo` prints:

```text
Adjacent: 32 bytes
  parsed  at offset  16
  written at offset  24
```

An offset is the distance from the start of the object. The first 16 bytes are the header of the object and a gap. The two fields are 8 bytes apart. So they are almost always in the same line.

For one thread this is good: it reads `parsed`, and gets `written` with it. For two threads that write, it is a problem, as the next part shows.

Do not learn the offsets. JDK 27 has a shorter header, and the same class has `parsed` at 8 and `written` at 16 there. The distance is 8 in each JDK that we tried.

Next action: run the box below, and find the class whose fields are far apart."""
def line0(wide):
    W, x0, u = (700, 30, 10) if wide else (340, 10, 5)
    s = Svg(W, 150, L0)
    s.rect(x0, 44, 64 * u, 54, "card butter")
    w8 = 8 * u
    s.text(x0, 30, "one cache line: 64 bytes", "lbl", "start")
    s.rect(x0 + 6, 52, 16 * u - 8, 38, "card stone")
    s.text(x0 + 8 * u + 2, 76, "header" if wide else "head", "lbl" if wide else "cap sm")
    s.rect(x0 + 16 * u + 1, 52, w8 - 2, 38, "card acc")
    s.rect(x0 + 24 * u + 1, 52, w8 - 2, 38, "card sky")
    s.text(x0 + 48 * u, 76, "other objects", "cap")
    a, b = x0 + 20 * u, x0 + 28 * u
    s.line(a, 94, a, 112, "ln-b")
    s.line(b, 94, b, 112, "ln-b")
    s.text(a + w8 / 2 - 12 + (0 if wide else 2), 130, "parsed, at 16", "cap", "end")
    s.text(b - w8 / 2 + 12, 130, "written, at 24", "cap", "start")
    return s.svg()
L0 = "One cache line of 64 bytes, drawn to scale. The object has a header of 16 bytes, then parsed at offset 16 and written at offset 24. Both fields are in the same line. Other objects fill the rest."
FIG0 = figure("The two counters are neighbors in one cache line",
              "The object `Adjacent` in a line of 64 bytes, to scale.",
              line0(True), line0(False),
              "The offsets are from JOL on the test Mac, JDK 25.0.5. The object can also start in the middle of a line.")

# ------------------------------------------------------------------ part 2 (the video is at this index)
S1 = """Two threads can slow each other down with no shared field. It is sufficient that their fields are in the same cache line.

Follow two writes. Core 1 has the line, and adds 1 to `parsed`. Core 2 wants to add 1 to `written`. Its copy is invalid, so it asks for the line and waits. Now the copy of core 1 is invalid, so its next write waits too. And this goes on, for each write.

The name is false sharing. The program shares nothing, and the hardware shares the line.

`FalseSharingDemo` measures it. Each of two threads adds 1 to its own counter 25 million times. First the counters are neighbors. Then there are 64 bytes of padding between them: fields that nobody uses. On the test Mac:

```text
round 1: adjacent   922 ms   padded   139 ms   (counts 25000000/25000000, 25000000/25000000)
round 2: adjacent 1,018 ms   padded   147 ms   (counts 25000000/25000000, 25000000/25000000)
round 3: adjacent   949 ms   padded   133 ms   (counts 25000000/25000000, 25000000/25000000)
```

The same 50 million writes take about 7 times as long when the counters are neighbors.

Look at the counts in the output: each one is exactly 25,000,000. False sharing costs time. It never gives a wrong result, because each field has one thread that writes it.

The number is not the same on each computer. The two threads must write at the same moment, on two cores. If they take turns on a computer with much work, the line stays where it is. So measure on the computer where your program runs.

You find this in code that looks correct. It can be an array with one slot for each thread, or an object with one counter for each worker.

Next action: run the box below two times, and compare the two columns."""
L1 = "Two cores take turns with one line. Core 1 writes parsed. Core 2 asks for the line, and core 1 gives it, so the copy of core 1 is invalid. Core 2 writes written. Then core 1 asks for the line again."
SEQ = [("note", 0, "adds 1 to parsed", "sky"), ("call", 1, 0, "give me the line"), ("reply", 0, 1, "the line"), ("note", 1, "adds 1 to written", "mint"), ("call*", 0, 1, "give it back"), ("reply", 1, 0, "the line"), ("note", 0, "adds 1 to parsed", "sky")]
PART = [(("Core 1: thread parsed", "Core 1"), "sky"), (("Core 2: thread written", "Core 2"), "mint")]
FIG1 = figure("Each write takes the line away from the other core",
              "Two threads on two cores. Each thread has its own field, and the two fields are in one line.",
              sequence(L1, PART, SEQ), sequence(L1, PART, SEQ, wide=False),
              "A simple picture of cache coherence. It does not show the messages of a specific processor.")

# ------------------------------------------------------------------ part 3
S2 = """Put more than one line between two fields that two threads write. 128 bytes are a safe number for the computers of today.

How far is far enough? You can measure it. `DistanceDemo` uses plain memory, and not an object. Four pairs of threads run at the same time, and the two counters of a pair are 8 bytes apart, then 32, then 64:

```text
  8 bytes apart:  1493 ms   (lowest 1297, highest 1573)
 32 bytes apart:  1582 ms   (lowest 1478, highest 1586)
 64 bytes apart:   485 ms   (lowest 430, highest 517)
120 bytes apart:   541 ms   (lowest 410, highest 559)
128 bytes apart:   200 ms   (lowest 198, highest 208)
256 bytes apart:   226 ms   (lowest 206, highest 227)
```

The time goes down in two steps. The first step is at 64 bytes: the pairs need a third of the time. The second step is at 128 bytes, and it halves the time again. macOS says that a line has 128 bytes, and this result agrees.

With one pair of threads, the second step is much smaller. So a test with two threads is too small for this question. The demo cannot choose the cores for its threads, and each chip has its own rules. Take the result as a fact about this computer.

The JVM takes the double distance for its own data: 128 bytes. A comment in its source code gives the reason: some processors fetch the next line too, so two lines can travel together. The same comment asks if this is still true for new processors.

For you, the rule is simple:

- Less than 64 bytes apart: the two fields can be in one line.
- 64 bytes or more: they are in two lines on a computer with lines of 64 bytes.
- 128 bytes or more: they are apart on the computers that we know, and you lose 64 more bytes.

Next action: run the box below, and find the distance where your computer gets fast."""
ROWS2 = [("8 bytes", 1493, "1,493 ms", "sky"), ("32 bytes", 1582, "1,582 ms", "sky"), ("64 bytes", 485, "485 ms", "sky"), ("120 bytes", 541, "541 ms", "sky"), ("128 bytes", 200, "200 ms", "sky"), ("256 bytes", 226, "226 ms", "sky")]
L2 = "Six bars for the time at each distance. 8 and 32 bytes take about 1,500 ms. 64 and 120 bytes take about 500 ms. 128 and 256 bytes take about 200 ms."
FIG2 = figure("The time goes down at 64 bytes, and again at 128",
              "Time for four pairs of threads with 25 million writes each, for the distance between the two counters of a pair.",
              bars(ROWS2, 1650, L2, 4), bars(ROWS2, 1650, L2, 4, wide=False),
              "The middle value of five rounds, from the first run of `DistanceDemo` on the test Mac, JDK 25.0.5. Four pairs of threads.")

# ------------------------------------------------------------------ part 4
S3 = """Use a chain of classes to keep two fields apart. The JVM can change the order of the fields inside one class, so padding in one class is no promise.

`LayoutDemo` has a class with `parsed`, then 16 unused fields, then `written`. JDK 25 keeps this order. JDK 21 does not:

```text
JDK 25.0.5    parsed  at offset  16    written at offset 152
JDK 21.0.13   written at offset  16    parsed  at offset 152
```

Here the two fields are still apart. But the JVM did not keep the order of the source code, and nothing says that it must.

The JVM puts the fields of a superclass before the fields of its subclass. So give each block its own class:

""" + pair(cut(f"solution/{P}/StageCounters.java", "abstract class ParsedCounter", "public final class StageCounters").replace("public final class StageCounters extends PadAfterWritten {", "public final class StageCounters extends PadAfterWritten { }"), kt("LayoutDemo", "open class KParsedField", "class KPadded")) + """

JOL shows `parsed` at 16 and `written` at 88 on JDK 21 and JDK 25. They are 72 bytes apart. For a computer with lines of 128 bytes, put 16 unused fields between them. The last block keeps the next object away from `written`.

The price is memory: 160 bytes for one object in place of 32. For one object with counters, this is nothing. For a million objects, it is 128 MB more.

So pad only fields that different threads write in a hot loop. And check the distance in a test with JOL, because a new JDK can change the layout. Compare distances there, and not offsets.

Next action: run the box below, and look at the order of the fields on your JDK."""
def chain(wide):
    W, x0 = (700, 10) if wide else (340, 8)
    parts = [("header", 16, "stone", "0"), ("parsed", 8, "sky", "16"), ("8 unused fields", 64, "acc", "24"), ("written", 8, "mint", "88"), ("8 unused fields", 64, "stone", "96")]
    if wide:
        s, x = Svg(700, 112, L3), x0
        widths = [84, 84, 214, 84, 198]
        for (t, n, hue, off), w in zip(parts, widths):
            s.card(x, 34, w, 46, t, hue)
            s.text(x + 2, 24, off, "cap", "start")
            s.text(x + w / 2, 100, f"{n} bytes", "cap")
            x += w + 4
        return s.svg()
    s = Svg(340, 5 * 46 + 8, L3)
    for i, (t, n, hue, off) in enumerate(parts):
        y = 6 + i * 46
        s.text(40, y + 24, off, "cap", "end")
        s.card(52, y, 180, 38, t, hue)
        s.text(330, y + 24, f"{n} bytes", "cap", "end")
    return s.svg()
L3 = "The object of the chain of classes, block by block. The header starts at 0, parsed at 16. Then 8 unused fields with 64 bytes, then written at 88, and 8 more unused fields."
FIG3 = figure("64 unused bytes keep the two fields in their places, 72 bytes apart",
              "The object `StageCounters` of the solution, from offset 0 to 160.",
              chain(True), chain(False),
              "The offsets are from JOL, the same on JDK 21.0.13 and 25.0.5. The blocks are not to scale.")

# ------------------------------------------------------------------ part 5
S4 = """Leave `@Contended` to the JDK. It is the annotation of the JDK for padding, and for your own classes the JVM ignores it, with no warning.

`@Contended` on a field says: keep this field away from all others. The JVM then puts 128 bytes of padding around it.

`ContendedDemo` writes a small class with the annotation on both counters, and runs it two times:

| | `parsed` | `written` | Size |
|---|---|---|---|
| With no flag | 16 | 24 | 32 bytes |
| With `-XX:-RestrictContended` | 144 | 280 | 288 bytes |

In the first run, the annotation does nothing. The JVM accepts it only in classes of the JDK, until you set the flag. It says nothing about that. So a person can add the annotation, see no error, and believe that the problem is gone.

There is a second problem. The annotation is in an internal package, so `javac` needs `--add-exports`. And `javac` does not accept that together with `--release`:

```text
error: exporting a package from system module java.base is not allowed with --release
```

Many builds use `--release`, and the labs of this course do too. That is why the demo compiles its class on its own.

Where does the annotation help? In the JDK itself. `LayoutDemo` shows the class `Cell`, the inside of `LongAdder`. Its one field `value` is at offset 144, in an object of 152 bytes. The other bytes are only there to keep it alone.

Next action: run the box below, and compare the two sizes."""

# ------------------------------------------------------------------ part 6
S5 = """Use a `LongAdder` for a counter that many threads write and few threads read. It has the padding inside, and you write no padding of your own.

With an `AtomicLong`, all threads write one field. That is true sharing: padding cannot help, because it is the same field. A thread writes with compare-and-set: "change it only if nobody changed it before me". When another thread was quicker, it tries again.

A `LongAdder` starts with one number too. After the first failed try, it makes a table of cells. Each thread then mostly writes its own cell, in a line of its own. `sum()` adds them up.

`AdderDemo` lets four threads count 10 million each:

```text
round 1: AtomicLong   580 ms (40,000,000)   LongAdder    82 ms (40,000,000)
round 2: AtomicLong   646 ms (40,000,000)   LongAdder    75 ms (40,000,000)
round 3: AtomicLong   573 ms (40,000,000)   LongAdder    63 ms (40,000,000)
```

The `LongAdder` is 7 to 9 times as fast here. With one thread it loses: 51 to 57 ms against 19 to 23 ms for the `AtomicLong`. With nobody to wait for, the simple counter is better.

Both counters are exact at the end. There is one difference. `sum()` reads the cells one after the other, so a write in the same moment can be missing. For a metric this is no problem. When the number decides something, such as a limit, use `AtomicLong`.

This is the metric of the report service with `LongAdder`:

""" + pair(cut(f"solution/{P}/RequestMetrics.java", "public void record", "}"), "fun record(words: Long) {\n    count.increment()\n    totalWords.add(words)\n}") + """

Next action: run the box below with four threads, and then with one."""
def cells(own):
    def draw(s, x, y):
        for i in range(4):
            cx = x + 4 + i * 80
            s.card(cx, y, 72, 32, f"T{i + 1}", "sky")
            if own:
                s.line(cx + 36, y + 37, cx + 36, y + 65, "ln", True)
                s.card(cx, y + 70, 72, 34, "cell", "acc" if i == 0 else "mint")
            else:
                s.line(cx + 36, y + 37, x + 160 + (i - 1.5) * 26, y + 65, "ln", True)
        if not own:
            s.card(x + 84, y + 70, 152, 34, "one number", "stone")
    return draw
L5 = "Four threads count in two ways. With AtomicLong, the four arrows go to one number. With LongAdder, each thread has an arrow to its own cell."
A5, B5 = ("AtomicLong", cells(False)), ("LongAdder", cells(True))
FIG5 = figure("With `LongAdder`, each thread has a place of its own to write",
              "Four threads that count, with the two counters.",
              compare(L5, 108, A5, B5), compare(L5, 108, A5, B5, wide=False),
              "From the comment in `Striped64.java` (JDK 25). Two threads can also get the same cell.")

# ------------------------------------------------------------------ the record
DIR = f"{SRC}/main/{P}"
L = {
 "id": "perf-04", "format": 2,
 "title": "CPU caches, false sharing and @Contended",
 "minutes": 65,
 "goal": "By the end, you can say why two threads with two different fields can slow each other down. You can read the place of a field with JOL, and keep two hot fields apart with a chain of classes. You can also say when a `LongAdder` is the better answer.",
 "before": [{"id": "jmm-01", "idea": "A `volatile` field makes a write visible to other threads. `++` on it is still a read and a write."},
            {"id": "conc-08", "idea": "`AtomicLong` adds with compare-and-set, and tries again when a different thread was first."},
            {"id": "perf-03", "idea": "A time is different in each run. So measure more than one time, and give the range."}],
 "warmup": {
  "q": "One thread writes only `stats.parsed`, and one thread writes only `stats.written`. Both are `volatile long` fields of one small object. What can go wrong?",
  "options": ["Nothing, because the threads share no field", "Updates get lost, because `++` on a `volatile` is not atomic", "Both threads can get slow, because the two fields are in one cache line", "The two threads can wait for each other without an end"],
  "answer": 2,
  "why": "The fields are 8 bytes apart, so they are in the same block that the cores move. Each write takes the block away from the other core. On the test Mac this was about 7 times as slow as two fields with padding. No update gets lost, because each field has one thread that writes it."
 },
 "sections": [
  {"h": "Caches move memory in lines, not in fields", "body": S0, "figure": FIG0,
   "refs": [{"title": "JOL: the library that reads the layout", "url": JOL, "kind": "docs"},
            {"title": "globalDefinitions_x86.hpp (JDK 25): the cache line that the JVM expects", "url": X86, "kind": "read"}],
   "try": {"title": "Read the place of each field", "minutes": 4,
    "steps": ["Read the classes of `LayoutDemo`. Write the distance between `parsed` and `written` for each one.",
              "Run the command of the box.",
              "Look at the last class, `Cell`. Where is its only field?"],
    "code": demo("LayoutDemo"),
    "expect": "On JDK 25: `Adjacent` has 16 and 24, `PaddedInOneClass` 16 and 152, `Padded` 16 and 88, and the field of `Cell` is at 144. The Kotlin classes have the same layout, because the JVM makes it. JOL also prints some warnings, and you can ignore them."}},
  {"h": "False sharing: two threads, two fields, one line", "body": S1, "figure": FIG1,
   "refs": [{"title": "JMHSample_22_FalseSharing: the same problem as a benchmark", "url": SHARE, "kind": "read"}],
   "try": {"title": "Measure two counters in one line", "minutes": 4,
    "steps": ["Write how many times as slow the neighbors are, in your opinion.",
              "Run the command of the box two times.",
              "If you see no difference, run `uptime`. A load above the number of your cores means that the threads take turns."],
    "code": demo("FalseSharingDemo"),
    "expect": "On the test Mac, the neighbors took 833 to 1,029 ms in eight of nine rounds, and the padded counters 130 to 182 ms. One round was the other way around: 154 ms for the neighbors and 250 ms for the padded ones. So one round proves nothing. The Kotlin twin took 644 to 733 ms, and 112 to 117 ms with padding. The counts are always 25,000,000."}},
  {"h": "How far apart is far enough?", "body": S2, "figure": FIG2,
   "refs": [{"title": "globalDefinitions_x86.hpp (JDK 25): why the JVM takes the double distance", "url": X86, "kind": "read"}],
   "try": {"title": "Find the size of the line yourself", "minutes": 4,
    "steps": ["Ask your computer: `sysctl hw.cachelinesize` on macOS, `getconf LEVEL1_DCACHE_LINESIZE` on Linux.",
              "Run the command of the box, and find the last step down.",
              f"Run it with one pair: `{run('DistanceDemo', '1')}`. Is the step at 128 still clear?"],
    "code": demo("DistanceDemo", "4"),
    "expect": "In three runs with four pairs on the test Mac, 64 bytes gave 467 to 485 ms and 128 bytes gave 183 to 207. With one pair, the second step is small: 179 to 424 ms at 64 bytes, and 126 to 257 at 128. So a small test can say that 64 bytes are enough. The larger one shows that they are not."}},
  {"h": "Padding with a chain of classes", "body": S3, "figure": FIG3,
   "refs": [{"title": "JMHSample_22_FalseSharing: four ways to pad", "url": SHARE, "kind": "read"}],
   "try": {"title": "Put one more field into the chain", "minutes": 4,
    "steps": ["In `LayoutDemo.java`, take the fields `p5` to `p8` out of the class `Pad1`.",
              f"Run `{run('LayoutDemo')}`. How far apart are the two fields of `Padded` now?",
              "Put the four fields back."],
    "expect": "`Padded` has 128 bytes now, with `parsed` at 16 and `written` at 56. The distance is 40 bytes, so the two fields can be in one line again. Nothing warns you about it."}},
  {"h": "@Contended works for the JDK, and not for you", "body": S4,
   "no_figure": "Two runs with the same three numbers are a table.",
   "refs": [{"title": "Contended.java (JDK 25): what the annotation asks for", "url": CONT, "kind": "read"}],
   "try": {"title": "Use the annotation, and see nothing", "minutes": 3,
    "steps": ["Read the class in the text `SOURCE` of the demo.",
              "Run the command of the box.",
              f"Run `java -XX:+PrintFlagsFinal -version | grep Contended`, and find the two flags."],
    "code": demo("ContendedDemo"),
    "expect": "The numbers of the table, and the error of `javac`. They are the same in each run. The flags say `ContendedPaddingWidth = 128` and `RestrictContended = true`."}},
  {"h": "LongAdder: the padding that the JDK did for you", "body": S5, "figure": FIG5,
   "refs": [{"title": "Striped64.java (JDK 25): the cells of LongAdder", "url": STRIPED, "kind": "read"},
            {"title": "LongAdder (Java SE 25 API)", "url": ADDER, "kind": "docs"}],
   "try": {"title": "Four threads, and then one", "minutes": 4,
    "steps": ["Write which counter is faster with four threads, and which one with one thread.",
              "Run the command of the box.",
              f"Run `{run('AdderDemo', '1')}`."],
    "code": demo("AdderDemo"),
    "expect": "On the test Mac with four threads, `AtomicLong` took 565 to 646 ms in three runs, and `LongAdder` 63 to 82. With one thread it was 19 to 23 ms against 51 to 57. With eight threads (`-Pargs=8`) it was 1,599 to 1,792 ms against 56 to 84. The sums in the brackets are always exact."}}
 ],
 "analogy": "Picture two cooks with one cutting board. Anna cuts onions, and Ben cuts peppers. They share no vegetable. But the board has room for one knife, so each cook waits for the board again and again.\n\nThe board is the cache line. The onions and the peppers are the two fields. The way of the board from one cook to the other is the time that you lose.\n\nGive each cook a board of their own, and nobody waits. In the memory, this is the job of padding. It costs room on the table.\n\nA `LongAdder` is a different idea. Each cook makes marks on a paper of their own, and the manager adds the papers when the kitchen closes.\n\nThe picture breaks in one place. A cook sees that she waits. A core waits some nanoseconds, and nobody sees it. Only a measurement shows it.",
 "in_your_world": "You meet this in code that is quick with one thread and slow with many. A profile shows much time in a line such as `count++`, and the line looks harmless.\n\nLook for three forms:\n\n- an array with one slot for each thread;\n- an object with one counter for each worker;\n- two hot fields next to each other in a queue.\n\nMost programs never need padding. A library such as a queue or a thread pool needs it, and its authors did the work. For your own metrics, use `LongAdder`, or the counter of your metrics library.",
 "mistake": "The usual mistake is to add padding and to measure nothing. The memory is gone, and nobody knows if it helped. If the two threads seldom write at the same time, it helps nothing.\n\nThe second mistake is `@Contended` in your own class with no flag. The program compiles, it runs, and the JVM ignores the annotation.\n\nThe fix for both: read the distance with JOL, and measure with and without the padding. If you see no clear difference, keep the simple code.",
 "compare": {
  "title": "The chain of classes in Java and in Kotlin",
  "java": {"title": "LayoutDemo.java", "src": jv("LayoutDemo", "static class ParsedField", "static final class Padded")},
  "kotlin": {"title": "LayoutDemo.kt", "src": kt("LayoutDemo", "open class KParsedField", "class KPadded")},
  "note": "The JVM makes the layout, so both languages get the same offsets. A class in Kotlin is final, so the classes of the chain need `open` or `abstract`.\n\nA `var` in Kotlin is a private field with a getter and a setter. `@Volatile` goes to the field. Both compilers keep the unused fields, so JOL can see them."
 },
 "worked": {
  "title": "Find false sharing in an object with two counters",
  "steps": [
   {"say": "Two worker threads write `done0` and `done1` of one object, and the job is slow. First, print the layout.",
    "code": "System.out.println(ClassLayout.parseClass(WorkerStats.class).toPrintable());", "lang": "java",
    "alt_lang": "kotlin", "alt_code": "println(ClassLayout.parseClass(WorkerStats::class.java).toPrintable())"},
   {"say": "The two fields are 8 bytes apart, so they are neighbors in one line. This is the output of JOL on JDK 25, with the columns for the place and the size.",
    "code": "OFF  SZ   TYPE DESCRIPTION\n  0   8        (object header: mark)\n  8   4        (object header: class)\n 12   4        (alignment/padding gap)\n 16   8   long WorkerStats.done0\n 24   8   long WorkerStats.done1", "lang": "text"},
   {"say": "Can you give each worker an object of its own? That is no promise. A thread makes its new objects one after the other, so two small objects can be neighbors too. Use a `LongAdder` for each counter, or pad the class of the counter.",
    "code": "final class WorkerCounter {\n    volatile long done;              // one thread writes it\n    long p1, p2, p3, p4, p5, p6, p7, p8;\n}", "lang": "java",
    "alt_lang": "kotlin", "alt_code": "class WorkerCounter {\n    @Volatile var done = 0L          // one thread writes it\n    var p1 = 0L; var p2 = 0L; var p3 = 0L; var p4 = 0L\n    var p5 = 0L; var p6 = 0L; var p7 = 0L; var p8 = 0L\n}"},
   {"say": "Measure the two versions on the computer where the program runs, with its normal work. If the two ranges overlap, keep the simple code.",
    "code": run("FalseSharingDemo"), "lang": "bash"}
  ]
 },
 "lab": {
  "title": "Pad two counters, and repair a metric",
  "minutes": 15,
  "files": [f"{DIR}/StageCounters.java", f"{DIR}/RequestMetrics.java"],
  "run": "./gradlew :performance:test --tests 'workbench.performance.l04.*'",
  "steps": [
   "Run the tests from the `labs` folder. Three of the four fail: the two fields of `StageCounters` are 8 bytes apart, and `RequestMetrics` loses updates with 8 threads.",
   "Put 64 bytes or more between `parsed` and `written` in `StageCounters`. Keep both names, and keep them `volatile long`. Use a chain of classes.",
   "Repair `RequestMetrics`, so that `count()` and `totalWords()` are exact. Many threads write, and one program reads every few seconds.",
   "Run the tests two times. All four must pass each time, because two of them are race tests."
  ],
  "hints": [
   "Make a class with `parsed`, then a subclass with eight `long` fields, then a subclass with `written`. `StageCounters` is the last one.",
   "The fields of the superclasses cannot be `private`, because `StageCounters` reads them.",
   "`count++` is a read and a write. Two threads can read 41, and both write 42. `LongAdder.increment()` does not lose an update."
  ],
  "done_when": "All four tests in `CacheLineTest` pass, two times one after the other."
 },
 "drill": {
  "title": "Two fields apart, from memory",
  "minutes": 5,
  "prompt": "Close this page. A queue has two fields: `head`, which the reader thread writes, and `tail`, which the writer thread writes. JOL shows them at 16 and 24. Say in one sentence what goes wrong. Then write the classes that keep the two fields 64 bytes or more apart.",
  "answer": {"lang": "java", "src": "// Both fields are in one cache line, so each write of one thread takes the line away from the other thread.\nabstract class Head { volatile long head; }\nabstract class PadAfterHead extends Head { long p1, p2, p3, p4, p5, p6, p7, p8; }\nabstract class Tail extends PadAfterHead { volatile long tail; }\nabstract class PadAfterTail extends Tail { long q1, q2, q3, q4, q5, q6, q7, q8; }\nfinal class QueueIndexes extends PadAfterTail { }   // head at 16, tail at 88 on JDK 25",
   "alt": {"lang": "kotlin", "src": "// Both fields are in one cache line, so each write of one thread takes the line away from the other thread.\nabstract class Head { @Volatile var head = 0L }\nabstract class PadAfterHead : Head() { var p1 = 0L; var p2 = 0L; var p3 = 0L; var p4 = 0L; var p5 = 0L; var p6 = 0L; var p7 = 0L; var p8 = 0L }\nabstract class Tail : PadAfterHead() { @Volatile var tail = 0L }\nabstract class PadAfterTail : Tail() { var q1 = 0L; var q2 = 0L; var q3 = 0L; var q4 = 0L; var q5 = 0L; var q6 = 0L; var q7 = 0L; var q8 = 0L }\nclass QueueIndexes : PadAfterTail()                 // head at 16, tail at 88 on JDK 25"}}
 },
 "recap": [
  "A cache moves lines, and not fields. A core that writes a line makes the copies of the other cores invalid.",
  "Two threads that write two fields of one line slow each other down: about 7 times on the test Mac. The result stays correct.",
  "With four pairs of threads on the test Mac, 64 bytes between two counters helped, and 128 helped more. The JVM takes 128 for its own data.",
  "The JVM can change the order of fields in one class. A chain of classes keeps the padding in its place.",
  "`@Contended` does nothing in your own classes until you set `-XX:-RestrictContended`.",
  "For a counter with many threads that write, use `LongAdder`. With one thread, `AtomicLong` was more than two times as fast."
 ],
 "quiz": [
  {"q": "JOL shows `w0` at 16 and `w1` at 24. Thread 0 writes only `w0`, and thread 1 writes only `w1`. What is the problem?",
   "options": ["Updates of the two fields can get lost", "The two threads can block each other", "The object is too large for a cache line", "Each write takes the line away from the other core"], "answer": 3,
   "why": "The fields are 8 bytes apart, so they are in one line. Each field has one thread that writes it, so no update gets lost. The cost is time."},
  {"q": "You put `@Contended` on two fields of your own class. It compiles, and you start it as always. JOL shows the fields at 16 and 24. Why?",
   "options": ["The JVM ignores it in your classes with no flag", "JOL does not show padding", "The fields must be `final` too", "The annotation came with JDK 27"], "answer": 0,
   "why": "`RestrictContended` is true, so only classes of the JDK get the padding. With `-XX:-RestrictContended`, the fields are at 144 and 280. The JVM prints no warning."},
  {"q": "All request threads add to one metric, and a monitor reads it every 10 seconds. Which counter fits?",
   "options": ["A `volatile long` with `count++`", "A `LongAdder`", "A padded `AtomicLong`", "A `long` with eight unused fields"], "answer": 1,
   "why": "Many threads write, and few read: that is the case for `LongAdder`. Padding does not help an `AtomicLong` here, because all threads write the same field. `count++` on a `volatile` loses updates."},
  {"q": "A test says that `parsed` is at 16 and `written` at 88. It passes on JDK 25 and fails on JDK 27. What is the best repair?",
   "options": ["Run the tests only on JDK 25", "Add more unused fields", "Check that the distance is 64 or more", "Change the two numbers to 8 and 80"], "answer": 2,
   "why": "JDK 27 has a shorter header, so each field moves by 8 bytes. The distance stays 72. Only the distance decides if the fields can be in one line."},
  {"q": "Eight threads call `incrementAndGet()` on one `AtomicLong`. A colleague pads the object with 128 bytes. The time stays the same. Why?",
   "options": ["All threads write the same field, so there is nothing to keep apart", "The padding must be 256 bytes", "An `AtomicLong` is always in its own line", "Compare-and-set does not use the cache"], "answer": 0, "from": "conc-08",
   "why": "This is true sharing. Each compare-and-set needs the one field, so the line must move. The repair is to split the number, and `LongAdder` does that."}
 ],
 "flashcards": [
  {"front": "What is a cache line?", "back": "The block of memory that a cache moves: 64 bytes on x86. macOS says 128 on an Apple M2."},
  {"front": "What is false sharing?", "back": "Two threads write two different fields of one cache line, and the line goes from core to core. It costs time, and the result stays correct."},
  {"front": "Why is a chain of classes better than padding in one class?", "back": "The JVM puts the fields of a superclass first. Inside one class, it can change the order. JDK 21 does it in our demo."},
  {"front": "What does `@Contended` need in your own class?", "back": "`-XX:-RestrictContended` when you run it, and `--add-exports` when you compile it. With no flag, the JVM ignores it."},
  {"front": "How does `LongAdder` keep threads apart?", "back": "It has cells with padding, and each thread mostly writes its own cell. `sum()` adds the cells."},
  {"front": "When is `AtomicLong` the better choice?", "back": "When the number decides something, or when few threads write it."},
  {"front": "What does a layout test compare?", "back": "The distance between two fields. The offsets change with the header of the JDK."}
 ],
 "terms": [
  {"term": "Core", "plain": "A unit of the processor that runs one thread at a time."},
  {"term": "Cache line", "plain": "The block of memory that a cache moves and keeps."},
  {"term": "Cache coherence", "plain": "The rule of the hardware that a core needs the only valid copy of a line to write it."},
  {"term": "False sharing", "plain": "Two threads write different data in one cache line, and slow each other down."},
  {"term": "Padding", "plain": "Unused bytes that keep two fields in different cache lines."},
  {"term": "Offset", "plain": "The distance of a field from the start of its object, in bytes."},
  {"term": "JOL", "plain": "A library that reads the layout of objects from the running JVM."},
  {"term": "`@Contended`", "plain": "An annotation of the JDK that asks the JVM for padding."}
 ],
 "explain_back": {
  "prompt": "A person on your team says: \"Each worker has its own field, so they cannot disturb each other.\" Explain what is wrong, and how you check it.",
  "answer": "The fields are separate, but the hardware does not move fields. It moves blocks of 64 bytes or more. Two fields that are 8 bytes apart are in one block. A core must have the only copy to write, so each write takes the block away from the other core. I read the distance with JOL. Then I measure the same work with 128 bytes between the fields. If it is clearly faster, I keep the padding in a chain of classes, or I use a `LongAdder` for each counter."
 },
 "deeper": {
  "minutes": 8,
  "body": "JMH has a sample for this lesson, `JMHSample_22_FalseSharing`. It has the problem and four repairs next to each other. JMH pads the `@State` objects by itself, but not the fields inside them.\n\nOn Linux, `perf c2c` finds the lines that go from core to core in a running program. Not measured on the test Mac, because the tool is only for Linux. Source: its manual page.\n\nRead the long comment at the top of `Striped64.java` too. It tells when the table of `LongAdder` grows: up to the number of processors, and only after a try that failed."
 },
 "sources": [
  {"title": "Striped64.java (JDK 25): the cells of LongAdder", "url": STRIPED},
  {"title": "Contended.java (JDK 25)", "url": CONT},
  {"title": "JMHSample_22_FalseSharing", "url": SHARE},
  {"title": "globalDefinitions_x86.hpp (JDK 25): line and padding sizes", "url": X86},
  {"title": "perf c2c: the manual page of the Linux tool", "url": "https://man7.org/linux/man-pages/man1/perf-c2c.1.html"}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/perf04_stage.py)
from perf04_stage import STAGE
L["stage"] = STAGE
save(L, 5.6)
