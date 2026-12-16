"""Lesson mem-05, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/mem-05.py

Each result in this lesson comes from a run of a lab demo on the test Mac (Apple M2 Max, 12 cores, 32 GB, macOS 27.0.1,
OpenJDK 25.0.5, Kotlin 2.4.21; the flags also with OpenJDK 21.0.13 and 27.0.1). The inner parts of ZGC come from JEP 439 and
the source of JDK 25. The runs, the sources and the choice of each figure are in brief/retrofit/mem-05.md.
"""
import json, pathlib, re, sys, textwrap
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, compare, figure, sequence, tw


UNIT = "l05"
SRC = "labs/memory/src"
P = f"java/workbench/memory/{UNIT}"
K = f"kotlin/workbench/memory/{UNIT}"
read = lambda p: (ROOT / p).read_text()
run = lambda cls, args="": f"./gradlew -q :memory:demo -Pmain=workbench.memory.{UNIT}.{cls}{' -Pargs=' + args if args else ''} --offline"
def demo(name):
    """A Java demo Foo.java and its Kotlin twin Foo.kt (class FooKt), read from the lab files."""
    d = {"lang": "java", "title": f"{name}.java", "src": read(f"{SRC}/demo/{P}/{name}.java"), "run": run(name), "file": f"{SRC}/demo/{P}/{name}.java"}
    d["alt"] = {"lang": "kotlin", "title": f"{name}.kt", "src": read(f"{SRC}/demo/{K}/{name}.kt"), "run": run(name + "Kt"), "file": f"{SRC}/demo/{K}/{name}.kt"}
    return d
def cut(path, first, last):
    """The lines of a lab file from the line that contains `first` to the next line that contains `last`, with no indent."""
    rows = read(f"{SRC}/{path}").splitlines()
    a = next(i for i, r in enumerate(rows) if first in r)
    b = next(i for i, r in enumerate(rows) if i >= a and last in r)
    return textwrap.dedent("\n".join(rows[a:b + 1]))
def jv(name, first, last): return cut(f"demo/{P}/{name}.java", first, last)
def kt(name, first, last): return cut(f"demo/{K}/{name}.kt", first, last)
def bash(*lines): return {"lang": "bash", "title": "terminal", "src": "\n".join(lines), "run": ""}
def save(L, video_min=0.0):
    """Write the record, and print the time estimate: read time, boxes, task, questions, drill, video."""
    words = sum(len(re.sub(r"```.*?```", " ", s["body"], flags=re.S).split()) for s in L["sections"])
    m = words / 130 + sum(s["try"]["minutes"] for s in L["sections"] if "try" in s) + 3 * len(L["lab"]["steps"]) + 5 + L["drill"]["minutes"] + video_min
    out = ROOT / f"content/lessons/{L['id']}.json"
    out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
    print(out, f"{words} words, estimate {m:.0f} min, record says {L['minutes']}")

def bars2(data, top, label, hue, wide, ref=None, number=False):
    """Bars on one scale, as bars() of the kit. number: the last bar is too short for a colour, so the accent is on its number.
    ref: (value, text), a dashed mark. On the phone the mark is only next to the bars, so it crosses no name."""
    W, row, y0 = (700, 36, 30 if ref else 10) if wide else (340, 50, 26 if ref else 6)
    x0 = 10 + max(tw(d[0]) for d in data) + 6 if wide else 10
    span = (690 if wide else 330) - x0 - 88
    s = Svg(W, y0 + row * len(data) + 4, label)
    if wide:
        s.line(x0, y0, x0, y0 + row * len(data) - 4, "axis")
    if ref:
        xr = x0 + span * ref[0] / top
        s.text(max(xr, tw(ref[1], "cap") / 2 + 6), 14, ref[1], "cap mute")
        if wide:
            s.line(xr, 20, xr, y0 + row * len(data) - 4, "ln-r")
    for i, (name, n, txt) in enumerate(data):
        y, last = y0 + i * row, i == len(data) - 1
        s.text(10, y + (20 if wide else 14), name, "lbl", "start")
        by = y + 3 if wide else y + 20
        s.rect(x0, by, max(2, span * n / top), 24 if wide else 18, "bar " + ("acc" if last and not number else hue), rx=3)
        if last and number:
            s.card((690 if wide else 330) - 70, by - 3, 70, 28 if wide else 24, txt, "acc")
        else:
            s.text((690 if wide else 330) - (8 if number else 0), by + (17 if wide else 14), txt, "lbl num", "end")
        if ref and not wide:
            s.line(xr, by - 1, xr, by + 22, "ln-r")
    return s.svg()

HS = "https://raw.githubusercontent.com/openjdk/jdk/jdk-25-ga/src"
MAN = HS + "/java.base/share/man/java.md"
OSCPP = HS + "/hotspot/share/runtime/os.cpp"
ZB = HS + "/hotspot/share/gc/z/zBarrier.hpp"
J439 = "https://openjdk.org/jeps/439"
J521 = "https://openjdk.org/jeps/521"
J523 = "https://openjdk.org/jeps/523"
R439 = {"title": "JEP 439: Generational ZGC", "url": J439, "kind": "read"}
RMAN = {"title": "The java command (JDK 25): the options of each collector", "url": MAN, "kind": "docs"}

# ------------------------------------------------------------------ part 1 (the video is at this index)
S0 = """Use ZGC when your pauses must stay short, also with a large cache in the heap. ZGC moves objects while your threads run.

The garbage collector (GC) frees memory. G1, the default one, copies live objects while all threads wait. So its pause grows with the data that stays alive. ZGC, the Z Garbage Collector, does not have this problem. `LiveDataDemo` gives both the same load:

```text
-XX:+UseG1GC     5 MB alive:   3 pauses, the longest   1.686 ms
-XX:+UseG1GC   200 MB alive:   5 pauses, the longest  79.428 ms
-XX:+UseZGC      5 MB alive:  15 pauses, the longest   0.007 ms
-XX:+UseZGC    200 MB alive:  18 pauses, the longest   0.091 ms
```

But there is a problem. ZGC moves a photo to a new address while your thread runs. A field still has the old address. Why does your thread not read the wrong memory?

ZGC has two tools for this:

- A colored pointer. Each reference in the heap has some additional bits: its color. The color says if the address is known to be correct.
- A load barrier. This is a small check that the JIT compiler adds at each place where your code reads a reference from a field.

Here is the check, as an idea:

```text
photo = album.cover                  // the load in your code
if (color(photo) is not good)        // the barrier: a quick check
    photo = album.cover = repair(photo)
```

Most of the time the color is good, and the check is all. If the color is old, the thread asks for the new address. ZGC keeps these addresses in a forwarding table, next to the area that it empties. If ZGC did not move the object yet, your thread moves it. Then the thread writes the correct reference back into the field. The next load from this field is quick again.

(The inner parts are from JEP 439 and the source of JDK 25, and not from a measurement.)

Next action: run the box below, and compare the pauses with 200 MB alive."""
PART = [("Your thread", "sky"), ("The field", "lilac"), (("Forwarding table", "Table"), "butter")]
R0 = [("call", 0, 1, "1. load the reference"), ("reply", 1, 0, "its color is old"),
      ("call", 0, 2, ("2. ask for the new address", "2. where is the photo?")), ("reply", 2, 0, "the new address"),
      ("call*", 0, 1, ("3. repair the field", "3. repair")),
      ("call", 0, 1, "4. load it again"), ("reply", 1, 0, ("good color: no more work", "good color"))]
L0 = "Three parties: your thread, the field with the reference, and the forwarding table. 1: the thread loads the reference, and its color is old. 2: the thread asks the forwarding table, and gets the new address. 3: the thread writes the new reference into the field. 4: it loads the field again, the color is good, and there is no more work."
FIG0 = figure("The first load repairs the reference, so the next load is quick",
              "One thread reads the same field two times, after ZGC moved the object.",
              sequence(L0, PART, R0), sequence(L0, PART, R0, wide=False),
              "Each load does the check. Only a load of an old reference does steps 2 and 3. Source: JEP 439 and `zBarrier.hpp` of JDK 25.")

# ------------------------------------------------------------------ part 2
S1 = """In a ZGC log, read only the lines with the word `Pause`. The time on the last line of a collection is not a stop.

`ZgcDemo` runs the thumbnail service for two seconds, and prints one collection. Here are its important lines, from the test Mac with JDK 25:

```text
GC(3) Minor Collection (Allocation Rate)
GC(3) y: Pause Mark Start 0.004ms
GC(3) y: Concurrent Mark 2.392ms
GC(3) y: Pause Mark End 0.006ms
GC(3) y: Concurrent Select Relocation Set 0.108ms
GC(3) y: Pause Relocate Start 0.002ms
GC(3) y: Concurrent Relocate 3.732ms
GC(3) Minor Collection (Allocation Rate) 854M(83%)->120M(12%) 0.007s
```

A minor collection cleans only the young generation, and `y:` marks its lines. A major collection cleans the young and the old generation. `Allocation Rate` is the reason: your code made new objects quickly, so ZGC started early.

The last line says 0.007 s. That is 7 ms for the full collection. How long did your threads stop? Add the three `Pause` lines: 0.012 ms.

A pause only changes from one step to the next. ZGC marks the live objects and moves them in the `Concurrent` lines, while your program runs.

In the same run, 38 collections took 200 ms in total, and 130 pauses took 0.58 ms in total. The longest pause was 0.012 ms.

Other work on the Mac changes these times. In one run with much other work, a collection took 65 ms, and its three pauses took 0.032 ms.

The same mistake is easy in a dashboard. Java gives the times of ZGC in two counters: `ZGC Minor Cycles` and `ZGC Minor Pauses`. The first one is not a time that a user waits.

Next action: run the box below, and add the three pauses of your log."""
def strip(wide):
    """One collection at its scale: the threads of the program with three short stops, and the work of ZGC below."""
    ms = [2.392, 0.108, 3.732]                                  # mark, select, relocate
    label = "One collection of 7 ms. Your threads run all the time, with three stops: Mark Start 0.004 ms, Mark End 0.006 ms and Relocate Start 0.002 ms. Below, ZGC marks for 2.4 ms and then moves objects for 3.7 ms."
    if wide:
        s, x0, span, g, ty = Svg(700, 196, label), 120, 564, 3, (18, 38, 38)
    else:
        s, x0, span, g, ty = Svg(340, 262, label), 10, 320, 3, (16, 34, 52)
    k = span / sum(ms)
    a, b = x0 + ms[0] * k, x0 + (ms[0] + ms[1]) * k
    top = 58 if wide else 92
    if wide:
        s.text(10, top + 21, "Your threads", "lbl", "start")
        s.text(10, top + 75, "ZGC", "lbl", "start")
    else:
        s.text(10, top - 14, "Your threads", "lbl", "start")
        s.text(10, top + 62, "ZGC, at the same time", "lbl", "start")
    s.card(x0 + g, top, a - x0 - 2 * g, 32, "run", "sky")
    s.card(b + g, top, x0 + span - b - g, 32, "run", "sky")
    texts = [("Mark Start: 0.004 ms", x0), ("Mark End: 0.006 ms", a), ("Relocate Start: 0.002 ms", b)]
    if wide:
        s.text(x0 - 4, ty[0], texts[0][0], "cap", "start").text(a + 2, ty[1], texts[1][0], "cap", "end").text(b + 6, ty[2], texts[2][0], "cap", "start")
        for x, y in zip((x0, a, b), ty):
            s.line(x, y + 5, x, top + 32, "ln-b")
        gy, cy = top + 54, top + 100
    else:
        gy, cy = top + 70, top + 122
        s.text(x0 + 6, ty[0], texts[0][0], "cap sm", "start")
        s.text(a + 18, ty[1], texts[1][0], "cap sm", "start")
        s.text(b + 10, ty[2], texts[2][0], "cap sm", "start")
        s.line(x0, ty[0] - 9, x0, ty[2] + 6, "ln-b").line(a, ty[1] - 9, a, top + 32, "ln-b").line(b, ty[2] - 9, b, top + 32, "ln-b")
        s.line(a + 2, ty[1] - 4, a + 14, ty[1] - 4, "ln-b")
    s.card(x0 + g, gy, a - x0 - 2 * g, 32, "mark: 2.4 ms" if wide else "mark: 2.4", "mint")
    s.card(b + g, gy, x0 + span - b - g, 32, "move objects: 3.7 ms" if wide else "move: 3.7 ms", "mint")
    t = "all three stops: 0.012 ms"
    w = tw(t) + 20
    s.card((700 if wide else 340) / 2 - w / 2, cy, w, 32, t, "acc")
    return s.svg()
FIG1 = figure("The collection took 7 ms, and your threads stopped for 0.012 ms",
              "One minor collection, from the left to the right. Each dotted line is a stop of all threads.",
              strip(True), strip(False),
              "From `ZgcDemo` on the test Mac: ZGC, `-Xmx1g`, JDK 25.0.5. The stops are too short to draw at their size.")

# ------------------------------------------------------------------ part 3
S2 = """Give ZGC free heap to work in. If the heap is full before a collection ends, your threads wait.

Your code makes new objects also while ZGC works. In a log with all details, the program made 144 MB of new objects during one collection of 38 ms. This data needs a place. The free space for it is the headroom.

What occurs with no headroom? The thread that wants memory stops, until ZGC frees some. The log has a name for this: an allocation stall. `HeadroomDemo` runs eight threads with the same load, and gives them less and less heap:

```text
-Xmx2g       14 collections,     0 stalls, the longest    0.0 ms
-Xmx1g       40 collections,     0 stalls, the longest    0.0 ms
-Xmx512m     74 collections,    87 stalls, the longest   58.2 ms
-Xmx256m    178 collections,   434 stalls, the longest   67.1 ms
```

A stall of 67 ms is as bad as a long pause of G1, and it hits the threads with the most work. In four runs, 256 MB gave 307 to 473 stalls. With 1 GB, one run of four had 16 stalls, because the Mac had other work. So ZGC also needs processor time to stay in front.

The correct number of stalls in your log is zero. If you see `Allocation Stall`, give the JVM more heap or more processors.

Larger references are the second cost. The color needs room, so each reference in the heap has 8 bytes. G1 uses 4 bytes in a heap under 32 GB. `ReferenceSizeDemo` measures one thumbnail with two references:

- G1 and Shenandoah: 40 bytes
- ZGC: 48 bytes
- ZGC with `-XX:+UseCompactObjectHeaders` on JDK 25: 40 bytes

The load barrier is the third cost. The manual of `java` says that ZGC has its low pauses "at some throughput cost". Throughput is the work that a program completes in one second.

Next action: run the box below, and find the heap size where the stalls start."""
def heap(small):
    """The heap in use during one collection. The limit is high, or it is low and the line reaches it."""
    def draw(s, x, y):
        lim = y + (88 if small else 18)
        s.line(x + 8, lim, x + 312, lim, "ln-r")
        s.text(x + 10, lim - 8, "full heap", "cap sm", "start")
        y0 = y + 142
        s.line(x + 8, y0, x + 80, y + 118, "ln")
        if small:
            s.line(x + 80, y + 118, x + 172, lim, "ln").line(x + 172, lim, x + 250, lim, "ln")
            s.card(x + 160, y + 46, 136, 30, "a thread waits", "acc")
            s.line(x + 250, lim, x + 250, y + 132, "ln")
        else:
            s.line(x + 80, y + 118, x + 250, y + 64, "ln").line(x + 250, y + 64, x + 250, y + 132, "ln")
            s.text(x + 96, y + 70, "new objects", "cap sm", "start")
        s.line(x + 250, y + 132, x + 312, y + 112, "ln")
        s.card(x + 80, y + 152, 170, 30, "ZGC collects", "mint")
    return draw
L2 = "Two drawings of the heap in use during one collection. In the first, the limit is high: new objects come while ZGC collects, and the line stays under the limit. In the second, the limit is low: the line reaches it before ZGC is done, so a thread waits until the collection frees memory."
A2, B2 = ("Much heap: the threads run", heap(False)), ("Small heap: the threads stall", heap(True))
FIG2 = figure("A full heap before the end of the collection makes a thread wait",
              "The line is the heap in use. New objects come also while ZGC collects.",
              compare(L2, 190, A2, B2), compare(L2, 190, A2, B2, wide=False),
              "A drawing of the idea, with no scale. `HeadroomDemo` gave 0 stalls with `-Xmx2g`, and 307 to 473 with `-Xmx256m`.")

# ------------------------------------------------------------------ part 4
S3 = """Compare collectors with your own load, and not with a list from the internet. One flag changes the collector.

OpenJDK has a second collector that moves objects while your threads run: Shenandoah. It also has a barrier at each load of a reference. One thing is different: after it moves objects, it goes through the heap and corrects the old references. Its log has a line for that: `Concurrent update references`. Shenandoah keeps references of 4 bytes.

Some JDK builds do not have Shenandoah. Test yours with `java -XX:+UseShenandoahGC -version`.

`CollectorCompareDemo` runs the same second of load with five collectors. Each one gets a heap of 512 MB:

```text
collector             pauses    longest   all pauses   rounds   CPU ms
UseSerialGC               69    16.33ms      122.1ms     8322     1055
UseParallelGC             76     5.08ms      109.2ms     8694     1742
UseG1GC                   55     6.60ms      138.1ms     8027     1937
UseZGC                   139     0.01ms        0.5ms     7712     1219
UseShenandoahGC          134     0.22ms        7.9ms     7933     1234
```

Serial uses one GC thread, and all other threads wait. Parallel does the same with many GC threads. Look at three columns:

- All pauses: the first three stopped the program for more than 100 ms of that second. ZGC stopped it for less than 1 ms, in each of three runs.
- Rounds: the work that was done. ZGC did the fewest in each run: 3% to 7% fewer than G1. The order of the others changed from run to run.
- CPU: many people say that ZGC always needs the most. Here, G1 and Parallel used more.

Do not make a rule from that last line. This load has one busy thread on 12 cores. In a container with 2 processors, the threads of ZGC take time from your requests.

Next action: run the box below two times, and find the columns that stay the same."""
R3 = [("G1", 138.1, "138.1 ms"), ("Serial", 122.1, "122.1 ms"), ("Parallel", 109.2, "109.2 ms"), ("Shenandoah", 7.9, "7.9 ms"), ("ZGC", 0.5, "0.5 ms")]
L3 = "The sum of all pauses in one second of load. G1 138.1 ms, Serial 122.1 ms, Parallel 109.2 ms, Shenandoah 7.9 ms, ZGC 0.5 ms."
FIG3 = figure("ZGC stopped the program for less than 1 ms of one second of work",
              "The sum of all pauses in one second of the same load, with a heap of 512 MB.",
              bars2(R3, 138.1, L3, "stone", True, number=True), bars2(R3, 138.1, L3, "stone", False, number=True),
              "From the first of three runs of `CollectorCompareDemo` on the test Mac, JDK 25.0.5. In the three runs, ZGC was at 0.5 to 0.7 ms, and G1 at 138 to 157 ms.")

# ------------------------------------------------------------------ part 5
S4 = """Choose the collector by the thing that your program can least afford: a long pause, a slow job, or much memory.

First, find out what you have now. If you give no flag, the JVM chooses. JDK 21 to 26 take G1 only on a computer with two or more processors and 1,792 MB or more of memory. A smaller one gets Serial, and no line tells you. From JDK 27, the JVM always takes G1.

This matters in a container. A small helper service with one processor runs Serial on JDK 25, if nobody named a collector.

On the test Mac, the flag `-XX:ActiveProcessorCount=1` gave Serial with JDK 21 and 25, and G1 with JDK 27. The rule for the memory is from the source of JDK 25, and not from a run.

These rows are a place to start. They are not results:

| Collector | Choose it when | Look out for |
|---|---|---|
| Serial | one processor, and a small heap | pauses that grow with the live data |
| Parallel | a job for a full night, and nobody waits | long pauses |
| G1 | most services: pauses of some tens of milliseconds are good | `Evacuation Failure`, `Pause Full` |
| ZGC | pauses must stay under 10 ms, and there are free cores | `Allocation Stall`, larger references |
| Shenandoah | the same as ZGC, with references of 4 bytes | a JDK build that does not have it |
| Epsilon | tests only: it never frees memory | the program stops when the heap is full |

The flags change with the version of the JDK. We tried each line of this table:

| You want | JDK 21 | JDK 25 |
|---|---|---|
| ZGC with two generations | `-XX:+UseZGC -XX:+ZGenerational` | `-XX:+UseZGC` |
| Shenandoah with two generations | not there | `-XX:+UseShenandoahGC -XX:ShenandoahGCMode=generational` |

Remove `-XX:+ZGenerational` when you leave JDK 21. JDK 25 ignores it with a warning. JDK 27 does not start: `Unrecognized VM option 'ZGenerational'`.

Next action: run the box below, and see what your JVM takes with one processor."""

# ------------------------------------------------------------------ part 6
S5 = """To test how much memory your code allocates, run it with Epsilon. This collector never frees memory, so the size of the heap is a budget.

With Epsilon, a heap of 64 MB is enough only if the code allocates less than 64 MB in total. If not, the JVM stops:

```text
Terminating due to java.lang.OutOfMemoryError: Java heap space
```

With G1, such a test proves nothing. `EpsilonDemo` adds the bytes that each of 500 users uploaded, for 5 million uploads. One version has a `long[]`. The other one has a `Map<Integer, Long>`:

```text
Epsilon, 64 MB, primitive: finished, total 27487500000
Epsilon, 64 MB, boxed:     Terminating due to java.lang.OutOfMemoryError: Java heap space
G1,      64 MB, boxed:     finished, total 27487500000
```

The version with the map finishes with G1, because G1 frees the old objects many times. Epsilon shows what the version allocates.

Why so much? Each new sum is a new `Long` object. The map has only 500 entries, but the code makes one `Long` of 24 bytes for each upload. Some keys also become new `Integer` objects.

How much is it? Give the heap 1 GB, and read the last line of the log with `-Xlog:gc`. The `long[]` version used 1.4 MB, and most of that is for the start of the JVM. The map version used 290 MB. The numbers were the same in three runs.

Put the two flags in the correct order. Epsilon is experimental, and the flag that permits it must come first:

```text
-XX:+UnlockExperimentalVMOptions -XX:+UseEpsilonGC
```

In the opposite order, JDK 21, 25 and 27 all refuse to start: `The unlock option must precede 'UseEpsilonGC'.`

Never use Epsilon for a service. Its other good use is a benchmark that must have no collection.

Next action: run the box below, and compare the result of G1 with the result of Epsilon."""
R5 = [("long[], 5 million", 1.4, "1.4 MB"), ("Map, 1 million", 62.7, "63 MB"), ("Map, 2 million", 118, "118 MB"), ("Map, 5 million", 290, "290 MB")]
L5 = "Memory that the report allocated in total. With a long array and 5 million uploads: 1.4 MB. With a map and 1 million uploads: 63 MB. With 2 million: 118 MB. With 5 million: 290 MB. The budget is 64 MB."
FIG5 = figure("The map makes a new object for each upload, and goes far over the budget",
              "Memory that each version allocated in total, for a number of uploads. The budget is 64 MB.",
              bars2(R5, 290, L5, "lilac", True, ref=(64, "budget: 64 MB")), bars2(R5, 290, L5, "lilac", False, ref=(64, "budget: 64 MB")),
              "From the last log line of Epsilon with a heap of 1 GB: `EpsilonDemo`, JDK 25.0.5, the same in three runs. The Kotlin twin allocated more: 367 MB.")

# ------------------------------------------------------------------ the record
L = {
 "id": "mem-05", "format": 2,
 "title": "Low-pause collectors: ZGC, Shenandoah, and choosing a GC",
 "minutes": 70,
 "goal": "By the end, you can say how ZGC moves objects while your threads run, and what that costs. You can read its log and find the real pauses. You can also choose a collector for a program, with the correct flags for your JDK.",
 "before": [{"id": "mem-04", "idea": "A young collection of G1 copies the live objects while all threads stop, so its pause grows with the data that stays alive."},
            {"id": "mem-01", "idea": "A reference has 4 bytes in a heap under 32 GB, because the JVM compresses it."},
            {"id": "mem-03", "idea": "The GC keeps each object that a root can reach."}],
 "warmup": {
  "q": "A ZGC log says: `GC(3) Minor Collection (Allocation Rate) 854M(83%)->120M(12%) 0.007s`. How long did the threads of the program stop in this collection?",
  "options": ["7 ms", "About 0.01 ms", "Not at all", "It depends on the 734 MB that became free"],
  "answer": 1,
  "why": "0.007 s is the time of the full collection, and the program ran during that time. The same log has three `Pause` lines for this collection: 0.004, 0.006 and 0.002 ms. So ZGC does stop the threads, for 0.012 ms. From `ZgcDemo` on the test Mac."
 },
 "sections": [
  {"h": "ZGC moves objects while your threads run", "body": S0, "figure": FIG0,
   "refs": [R439, {"title": "zBarrier.hpp (JDK 25): the barriers of ZGC", "url": ZB, "kind": "read"}],
   "try": {"title": "More live data, and the longest pause", "minutes": 5,
    "steps": ["Read `LiveDataDemo`. Write the pause that you expect from G1 with 200 MB alive, and then the one from ZGC.",
              "Run the command of the box from the `labs` folder. It takes about 15 seconds.",
              "Compare the line for 5 MB with the line for 200 MB, for each collector."],
    "code": demo("LiveDataDemo"),
    "expect": "With G1, the longest pause grew from about 2 ms to about 80 ms. With ZGC, it stayed under 0.1 ms in three runs. Other work on the Mac made one ZGC pause of 0.3 ms in a fourth run. Your times will be different, and the shape is the same."}},
  {"h": "In a ZGC log, the collection is not the pause", "body": S1, "figure": FIG1,
   "refs": [R439],
   "try": {"title": "Find the three pauses", "minutes": 4,
    "steps": ["Run the command of the box. It prints one minor collection of a service with a heap of 1 GB.",
              "Find the three lines with `Pause`, and add their times.",
              "Compare the sum with the time at the end of the last line.",
              "Read the totals of all collections and of all pauses at the end."],
    "code": demo("ZgcDemo"),
    "expect": "Three pauses of some thousandths of a millisecond, and one collection of 7 ms. In three runs, 35 to 38 collections took about 200 ms in total. The 121 to 130 pauses took 0.54 to 0.63 ms in total. Allocation stalls: 0."}},
  {"h": "The costs: free heap, and larger references", "body": S2, "figure": FIG2,
   "refs": [RMAN, R439],
   "try": {"title": "Take the headroom away", "minutes": 4,
    "steps": ["Read `HeadroomDemo`. Write the heap size where you expect the first stalls.",
              "Run the command of the box. It takes about 12 seconds.",
              f"Then run `{run('ReferenceSizeDemo')}`, and compare the size of one thumbnail."],
    "code": demo("HeadroomDemo"),
    "expect": "No stall with `-Xmx4g` and `-Xmx2g`. With `-Xmx512m`, 8 to 151 stalls in four runs. With `-Xmx256m`, 307 to 473 stalls, and the longest wait was 24 to 67 ms. The second command prints 40 bytes for G1 and 48 for ZGC."}},
  {"h": "Shenandoah, and five collectors with one load", "body": S3, "figure": FIG3,
   "refs": [{"title": "JEP 521: Generational Shenandoah", "url": J521, "kind": "read"}, RMAN],
   "try": {"title": "One second, five collectors", "minutes": 5,
    "steps": ["Write the order that you expect for the longest pause, from the longest to the shortest.",
              "Run the command of the box, and compare.",
              "Run it again. Mark the columns that stay almost the same."],
    "code": demo("CollectorCompareDemo"),
    "expect": "In three runs, all pauses together were 121 to 125 ms with Serial, 109 to 114 with Parallel, and 138 to 157 with G1. ZGC had 0.5 to 0.7 ms, and Shenandoah 7.9 to 9.9 ms. Serial had the longest single pause: about 16 ms. The rounds change from run to run, so do not judge a collector by one run."}},
  {"h": "Choose a collector, and its flags", "body": S4,
   "no_figure": "The part gives six collectors with the same two properties, and flags for each JDK. That is a table, and not a relation between things.",
   "refs": [{"title": "os.cpp (JDK 25): the rule for a server-class machine", "url": OSCPP, "kind": "read"}, {"title": "JEP 523: Make G1 the Default Garbage Collector in All Environments", "url": J523, "kind": "read"}],
   "try": {"title": "Which collector does the JVM take?", "minutes": 3,
    "steps": ["Run the first command. The JVM believes that it has one processor, as in a small container.",
              "Run the second command, and compare.",
              "Run the third command, and read the warning or the error."],
    "code": bash("java -XX:ActiveProcessorCount=1 -XX:+PrintFlagsFinal -version | grep -E ' Use(Serial|G1)GC '",
                 "java -XX:+PrintFlagsFinal -version | grep -E ' Use(Serial|G1)GC '",
                 "java -XX:+UseZGC -XX:+ZGenerational -version"),
    "expect": "On JDK 25, the first command shows `UseSerialGC = true`, with the word `{ergonomic}`: the JVM chose it. The second one shows `UseG1GC = true`. The third one prints `Ignoring option ZGenerational; support was removed in 24.0`. On JDK 27, the first command shows G1, and the third one ends with an error."}},
  {"h": "Epsilon: a heap as a budget", "body": S5, "figure": FIG5,
   "refs": [{"title": "JEP 318: Epsilon, a no-op garbage collector", "url": "https://openjdk.org/jeps/318", "kind": "read"}],
   "try": {"title": "Put a report on a budget of 64 MB", "minutes": 4,
    "steps": ["Read `EpsilonDemo`. Write which version you expect to finish with 64 MB and Epsilon.",
              "Run the command of the box, and compare.",
              "Read the last three lines. Divide the memory by the number of uploads."],
    "code": demo("EpsilonDemo"),
    "expect": "Only the `long[]` version finishes with Epsilon. With G1, the map version also finishes. The last lines say `64217K`, `118M` and `290M`: about 60 bytes for each upload. The Kotlin twin says 80914K, 151M and 367M."}}
 ],
 "analogy": "Picture the warehouse again. The crew of G1 calls \"pens down\" before it moves boxes, and each worker waits. With many good boxes, the wait is long.\n\nThe crew of ZGC moves boxes while the workers work. When it moves a box, it writes the new shelf number in a small book. Each shelf number on a notepad has a colored sticker. A worker looks at the sticker before he walks. If the color is old, he asks the book, and corrects his notepad one time.\n\nThe picture breaks in one place. A real worker looks at the sticker only when he suspects a move. In ZGC, the check runs at each load of a reference, also when the crew moves nothing.",
 "in_your_world": "You meet this when the slowest 1% of your requests is too slow, and the GC log shows long pauses at the same times. If the heap has a large cache, and G1 pauses for 50 ms or more, ZGC is a candidate.\n\nYou also meet it when you change the JDK version. A script with `-XX:+ZGenerational` starts on JDK 25 with a warning, and fails on JDK 27. And a service in a small container can change from Serial to G1 with no change in your code.",
 "mistake": "The usual mistake is to read the time of a ZGC collection as a pause. A dashboard adds the time of each `GarbageCollectorMXBean`, and ZGC looks like the slowest collector.\n\nThe fix is to look at the name. For ZGC and Shenandoah, a counter with `Cycles` is work beside your program. Only a counter with `Pauses` is a stop. In the log, count only the lines with `Pause`, and the lines with `Allocation Stall`.",
 "compare": {
  "title": "A program that reports its own collector",
  "java": {"title": "GcReportDemo.java", "src": jv("GcReportDemo", "static void report", "System.out.printf") + "\n    }\n}"},
  "kotlin": {"title": "GcReportDemo.kt", "src": kt("GcReportDemo", "private fun report", "println") + "\n    }\n}"},
  "note": "The two versions use the same API of the JDK. Kotlin reads `getName()` as `name`.\n\nThe names are different for each collector. On the test Mac, with JDK 25 and one second of load:\n\n- G1: `G1 Young Generation`, `G1 Concurrent GC` and `G1 Old Generation`\n- ZGC: `ZGC Minor Cycles`, `ZGC Minor Pauses`, `ZGC Major Cycles` and `ZGC Major Pauses`\n- Shenandoah: `Shenandoah Pauses` and `Shenandoah Cycles`\n\nIn one run, ZGC had 80 ms of minor cycles and 0 ms of minor pauses. Run it yourself: `" + run("GcReportDemo") + "`."
 },
 "worked": {
  "title": "Choose a collector for three programs of the photo site",
  "steps": [
   {"say": "Write the facts first. The numbers here are examples. The thumbnail service has 4 processors, a heap of 2 GB, and can accept a pause of 100 ms. The photo search has 8 processors, a heap of 16 GB with cached data, and can accept 5 ms. The night job makes all photos smaller, and nobody waits for it.",
    "code": "var thumbnails = new Workload(Workload.Kind.SERVICE, 4, 2_048, 100);\nvar search     = new Workload(Workload.Kind.SERVICE, 8, 16_384, 5);\nvar nightly    = new Workload(Workload.Kind.BATCH, 8, 16_384, 5_000);", "lang": "java",
    "alt_code": "val thumbnails = Workload(Workload.Kind.SERVICE, 4, 2_048, 100)\nval search     = Workload(Workload.Kind.SERVICE, 8, 16_384, 5)\nval nightly    = Workload(Workload.Kind.BATCH, 8, 16_384, 5_000)", "alt_lang": "kotlin"},
   {"say": "The thumbnail service keeps G1. Its pauses are far under 100 ms, so a change gives its users nothing. If the log shows `Evacuation Failure`, it needs more heap, and not a different collector.",
    "code": "thumbnails -> G1        look for: Evacuation Failure, Pause Full", "lang": "text"},
   {"say": "The search gets ZGC. It has a large cache, so a pause of G1 is too long for 5 ms. It also has free cores. After the change, look at the pauses, at the stalls and at the processor time.",
    "code": "search -> ZGC           JDK 21: -XX:+UseZGC -XX:+ZGenerational -Xmx16g\n                        JDK 25: -XX:+UseZGC -Xmx16g\n                        look for: Allocation Stall", "lang": "text"},
   {"say": "The night job gets Parallel. Only its end time matters, and a long pause hurts nobody. The lab has the same three decisions as code.",
    "code": "nightly -> Parallel     -XX:+UseParallelGC", "lang": "text"}
  ]
 },
 "lab": {
  "title": "The tables as code",
  "minutes": 15,
  "files": ["labs/memory/src/main/java/workbench/memory/l05/GcChoice.java", "labs/memory/src/main/java/workbench/memory/l05/Collector.java", "labs/memory/src/main/java/workbench/memory/l05/Workload.java"],
  "run": "./gradlew :memory:test --tests 'workbench.memory.l05.*'",
  "steps": [
   "Run the tests from the `labs` folder. All seven fail. Read `Collector` and `Workload`, and do not change them.",
   "Write `defaultCollector`: G1 from JDK 27. Before that, G1 needs two processors and 1,792 MB, and the rest gets Serial.",
   "Write `flagsFor` with a `switch`. Follow the list in its Javadoc, and put the flag that permits experimental options first.",
   "Write `recommend`: the five rows of its Javadoc, in the same order.",
   "Run the tests again, until all seven pass."
  ],
  "hints": [
   "The test uses 1,791 MB and 1,792 MB, so check the limit with `>=`.",
   "Generational Shenandoah has three cases: an exception before JDK 24, one more flag on JDK 24, and only its two flags from JDK 25.",
   "The order of the rows matters. A batch job with one processor and 256 MB gets Serial, because that row comes first."
  ],
  "done_when": "All 7 tests in `GcChoiceTest` pass."
 },
 "drill": {
  "title": "Write the flags from memory",
  "minutes": 4,
  "prompt": "Close this page. Write the flags for ZGC with two generations on JDK 21 and on JDK 25, and the flags for Epsilon. A container has 2 processors and 1.5 GB of memory. Which collector does JDK 25 take with no flag? Then write `defaultCollector`.",
  "answer": {"lang": "java", "src": "// ZGC on JDK 21:  -XX:+UseZGC -XX:+ZGenerational\n// ZGC on JDK 25:  -XX:+UseZGC\n// Epsilon:        -XX:+UnlockExperimentalVMOptions -XX:+UseEpsilonGC   (the first flag permits the second)\n// 1.5 GB is 1,536 MB. That is less than 1,792 MB, so JDK 25 takes Serial.\nstatic Collector defaultCollector(int jdk, int cpus, long memoryMb) {\n    if (jdk >= 27) return Collector.G1;\n    return cpus >= 2 && memoryMb >= 1_792 ? Collector.G1 : Collector.SERIAL;\n}",
   "alt": {"lang": "kotlin", "src": "// ZGC on JDK 21:  -XX:+UseZGC -XX:+ZGenerational\n// ZGC on JDK 25:  -XX:+UseZGC\n// Epsilon:        -XX:+UnlockExperimentalVMOptions -XX:+UseEpsilonGC   (the first flag permits the second)\n// 1.5 GB is 1,536 MB. That is less than 1,792 MB, so JDK 25 takes Serial.\nfun defaultCollector(jdk: Int, cpus: Int, memoryMb: Long): Collector = when {\n    jdk >= 27 -> Collector.G1\n    cpus >= 2 && memoryMb >= 1_792 -> Collector.G1\n    else -> Collector.SERIAL\n}"}}
 },
 "recap": [
  "ZGC moves objects while your threads run. Each load of a reference has a check, and the thread repairs an old reference one time.",
  "In a ZGC log, only the lines with `Pause` stop your threads. The time of a collection is work beside your program.",
  "ZGC needs free heap. If the heap is full before a collection ends, a thread waits: an allocation stall. Its references have 8 bytes.",
  "Shenandoah also has short pauses, and keeps references of 4 bytes. Compare the collectors with your own load.",
  "Choose by the thing that you can least afford. With no flag, JDK 21 to 26 take Serial on a small machine, and JDK 27 always takes G1.",
  "Epsilon never frees memory, so the heap is a budget for a test."
 ],
 "quiz": [
  {"q": "You have a service on JDK 25 in a container with 2 processors and 1.5 GB of memory. Nobody set a GC flag. Which collector runs?",
   "options": ["G1, because it is the default collector of the JDK", "Parallel, because there are two processors", "Serial, because the memory is under 1,792 MB", "ZGC, because the heap is small"], "answer": 2,
   "why": "JDK 21 to 26 take G1 only with two or more processors and 1,792 MB or more. This container has 1,536 MB, so the JVM takes Serial. JDK 27 takes G1 everywhere. ZGC is never the default."},
  {"q": "A team changes a service from G1 to ZGC, with the same `-Xmx512m`. The pauses are now 0.01 ms, but some requests wait for 50 ms. What do you look for in the GC log?",
   "options": ["`Allocation Stall`: the heap is full before a collection ends", "`Pause Full`: ZGC compacts the heap", "`Concurrent Relocate`: the threads wait for the moves", "`Evacuation Failure`: no region is free"], "answer": 0,
   "why": "A stall is a wait for memory, and no `Pause` line shows it. In `HeadroomDemo`, a heap of 512 MB gave 8 to 151 stalls, and the longest one took 58 ms. More heap is the first fix. `Evacuation Failure` is a line of G1."},
  {"q": "You copy `-XX:+UseZGC -XX:+ZGenerational` from a server with JDK 21 to a server with JDK 27. What occurs?",
   "options": ["The JVM prints a warning and uses ZGC", "The JVM uses ZGC with one generation", "The JVM uses G1", "The JVM does not start"], "answer": 3,
   "why": "JDK 27 does not know the flag: `Unrecognized VM option 'ZGenerational'`. JDK 25 ignores it with a warning. From JDK 24, ZGC always has two generations, so `-XX:+UseZGC` is sufficient."},
  {"q": "A test must prove that your report allocates less than 200 MB in total. Which run proves it?",
   "options": ["G1 with `-Xmx200m`, and no `OutOfMemoryError`", "Epsilon with `-Xmx200m`, and the program finishes", "ZGC with `-Xmx200m`, and no allocation stall", "Any collector, and then `Runtime.totalMemory()`"], "answer": 1,
   "why": "Epsilon frees nothing, so the total must fit in the heap. With G1, the report can allocate much more, because G1 frees the garbage. In `EpsilonDemo`, G1 finished with 64 MB, and the code allocated 290 MB."},
  {"q": "With 200 MB alive, a pause of G1 took about 80 ms, and a pause of ZGC less than 0.1 ms. Why does the pause of G1 grow with the live data?",
   "options": ["G1 reads the garbage, and there is more of it", "G1 has fewer GC threads than ZGC", "G1 copies the live objects during the pause", "G1 always compacts the complete heap"], "answer": 2,
   "why": "A young collection of G1 copies the objects that stay alive, and all threads wait for it. ZGC copies them too, but while the threads run. G1 does not look at the garbage, and it compacts the complete heap only in a `Pause Full`.",
   "from": "mem-04"}
 ],
 "flashcards": [
  {"front": "A ZGC log says `Minor Collection ... 0.007s`. What is 0.007 s?", "back": "The full collection, which ran beside the program. The stops are the three `Pause` lines."},
  {"front": "What does the load barrier of ZGC do?", "back": "It checks the color of each reference that your code loads from the heap. If the color is old, the thread gets the new address and repairs the field."},
  {"front": "What is an allocation stall?", "back": "A thread waits for memory, because the heap is full before ZGC freed enough."},
  {"front": "How do you get ZGC with two generations?", "back": "JDK 21: `-XX:+UseZGC -XX:+ZGenerational`. From JDK 23: only `-XX:+UseZGC`. JDK 27 does not start with the old flag."},
  {"front": "When does JDK 25 take Serial with no GC flag?", "back": "With one processor, or with less than 1,792 MB of memory."},
  {"front": "Why is a thumbnail 48 bytes with ZGC and 40 with G1?", "back": "References have 8 bytes with ZGC and 4 bytes with G1. Compact object headers bring it back to 40."},
  {"front": "What is Epsilon good for?", "back": "Tests and benchmarks. It never frees memory, so the heap is a budget for the allocation."}
 ],
 "terms": [
  {"term": "ZGC", "plain": "A collector that marks and moves objects while your threads run."},
  {"term": "Load barrier", "plain": "A small check that the JIT compiler adds at each load of a reference from the heap."},
  {"term": "Colored pointer", "plain": "A reference with some additional bits that say if its address is known to be correct."},
  {"term": "Forwarding table", "plain": "The table with the new addresses of the objects that ZGC moved."},
  {"term": "Headroom", "plain": "The free part of the heap for new objects during a collection."},
  {"term": "Allocation stall", "plain": "A wait of a thread that wants memory, until the collector frees some."},
  {"term": "Shenandoah", "plain": "A second collector that moves objects while your threads run. Its references have 4 bytes."},
  {"term": "Epsilon", "plain": "A collector that gives memory and never frees it. For tests only."}
 ],
 "explain_back": {
  "prompt": "A person on your team asks: \"ZGC has the shortest pauses. Why do we not use it everywhere?\" Explain how it gets its short pauses, what it costs, and how you decide.",
  "answer": "ZGC moves objects while the program runs. Each reference has a color, and a small check at each load finds an old reference and repairs it. So the pauses only change from one step to the next, and they do not grow with the live data. The cost is in other places. The GC threads need processor time beside the program, the heap needs free space during a collection, and each reference has 8 bytes. With a small heap, threads stall, and that is as bad as a pause. I look at the log of G1 first. If its pauses are short enough for our users, we keep it. If not, and we have free cores and heap, we try ZGC and look for stalls."
 },
 "deeper": {
  "minutes": 6,
  "body": "Run ZGC with `-Xlog:gc*`, and one collection has about 50 lines. Here are four of them, from one run on the test Mac with much other work:\n\n```text\nGC(3) y: Load: 47.57 (396%) / 42.97 (358%) / 40.01 (333%)\nGC(3) y: MMU: 2ms/98.8%, 5ms/99.3%, 10ms/99.4%, 20ms/99.7%, 50ms/99.8%, 100ms/99.9%\nGC(3) y: Eden              43M (4%)          768M (75%)        374 / 349            2 / 0              0 / 0\nGC(3) y: Allocated:         -                80M (8%)           92M (9%)          144M (14%)\n```\n\n- `Load` is the load of the complete computer. 396% says that there was work for four times as many cores. So other programs made this collection slower.\n- `MMU` is the time that your threads got. In the worst 2 ms, they had 98.8% of the time. This number also shows many short pauses that come together.\n- `Eden` shows live data and garbage: 43 MB alive, and 768 MB of garbage. Most objects die young.\n- `Allocated` is the new data since the start of the collection. At its end, it was 144 MB. That is the headroom that this load needs.\n\nZGC also gives memory back to the operating system. The manual of `java` says that the flag `ZUncommit` is on, and that ZGC waits for 300 seconds before it gives unused memory back (`ZUncommitDelay`). This was not measured on the test Mac."
 },
 "sources": [
  {"title": "JEP 439: Generational ZGC", "url": J439},
  {"title": "The java command (JDK 25): the options of each collector", "url": MAN},
  {"title": "os.cpp (JDK 25): the rule for a server-class machine", "url": OSCPP},
  {"title": "JEP 523: Make G1 the Default Garbage Collector in All Environments", "url": J523},
  {"title": "JEP 521: Generational Shenandoah", "url": J521}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/mem05_stage.py)
from mem05_stage import STAGE
L["stage"] = STAGE
save(L, 5.9)
