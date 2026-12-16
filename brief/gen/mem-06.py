"""Lesson mem-06, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/mem-06.py

Each result in this lesson comes from a run of a lab demo on the test Mac (Apple M2 Max, 12 cores, 32 GB, macOS 27.0.1,
OpenJDK 25.0.5, Kotlin 2.4.21; the flags also with OpenJDK 21.0.13 and 27.0.1). No container ran: -XX:MaxRAM and a small
program that kills a process are in its place. The facts of the Linux kernel and of Kubernetes are from their documents.
The runs, the sources and the choice of each figure are in brief/retrofit/mem-06.md.
"""
import json, pathlib, re, sys, textwrap
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, compare, figure, flow, tw


UNIT = "l06"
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

HS = "https://raw.githubusercontent.com/openjdk/jdk/jdk-25-ga/src"
MAN = HS + "/java.base/share/man/java.md"
LOGF = HS + "/hotspot/share/logging/logFileOutput.cpp"
ARGS = HS + "/hotspot/share/runtime/arguments.cpp"
VMJ = HS + "/java.base/share/classes/jdk/internal/misc/VM.java"
CG = "https://docs.kernel.org/admin-guide/cgroup-v2.html"
K8S = "https://kubernetes.io/docs/tasks/configure-pod-container/assign-memory-resource/"
RMAN = {"title": "The java command (JDK 25): -Xlog, MaxRAMPercentage and UseContainerSupport", "url": MAN, "kind": "docs"}

# ------------------------------------------------------------------ part 1 (the video is at this index)
S0 = """Start your program with `-Xlog:gc`. Then the JVM writes one line for each garbage collection (GC).

Your requests were slow this afternoon. Was it the garbage collector? Without a log, you can only guess. Here is the first line that G1 wrote for the thumbnail service, with JDK 25:

```text
[0.053s][info][gc] GC(0) Pause Young (Normal) (G1 Evacuation Pause) 48M->4M(256M) 1.058ms
```

Read it from the left to the right:

- `[0.053s][info][gc]`: the time since the start of the JVM, the level, and the topic.
- `GC(0)`: the number of the collection. Lines with the same number belong together.
- `Pause Young (Normal)`: what it was. All threads stopped, and G1 cleaned only the young regions.
- `(G1 Evacuation Pause)`: why it ran. Eden, the area for new objects, was full.
- `48M->4M(256M) 1.058ms`: the memory, and the time of the stop.

The memory has three numbers. Before the pause, 48 MB of the heap were in use, and after it 4 MB. The third number is the committed heap: the memory that the JVM has from the operating system.

The last number is the one that your users feel. For 1.058 ms, no thread of your program did any work.

A line can also have a third label in parentheses. `(Evacuation Failure: Allocation)` says that G1 found no free region for its copies. JDK 21 writes only `(Evacuation Failure)`. So search for the two words `Evacuation Failure`, and you find both.

Old guides show `-XX:+PrintGCDetails`. JDK 25 still knows this flag. It prints a warning, and uses `-Xlog:gc*`.

Next action: run the box below, and read the first line of your own log."""
def anatomy(wide):
    """The line of the log, in five parts. A short line goes from each part to its meaning."""
    label = "One line of a GC log and its parts. 0.053s: the time since the start. GC(0): the number of the collection. Pause Young: all threads stopped. 48M to 4M of 256M: the heap before, after, and committed. 1.058ms: how long all threads stood still."
    parts = [("0.053s", "stone", "when: since the start"), ("GC(0)", "stone", "the number"), ("Pause Young", "sky", "all threads stopped"),
             ("48M->4M(256M)", "butter", "heap before, after, committed"), ("1.058ms", "acc", "how long they stood still")]
    if wide:
        s = Svg(700, 150, label)
        ws = [84, 74, 124, 150, 94]
        gap = (680 - sum(ws)) / 4
        x, mids = 10, []
        for (t, hue, _), w in zip(parts, ws):
            s.card(x, 58, w, 36, t, hue, "code")
            mids.append(x + w / 2)
            x += w + gap
        for i, (m, (_, _, say)) in enumerate(zip(mids, parts)):
            up, w = i % 2 == 0, tw(say, "cap")
            tx = max(w / 2 + 6, min(m, 694 - w / 2))
            s.text(tx, 20 if up else 136, say, "cap")
            s.line(m, 27 if up else 121, m, 54 if up else 98, "ln-b")
        return s.svg()
    s = Svg(340, 5 * 62 + 2, label)
    for i, (t, hue, say) in enumerate(parts):
        y = 4 + i * 62
        s.card(10, y, 320, 30, t, hue, "code")
        s.text(170, y + 47, say, "cap")
    return s.svg()
FIG0 = figure("The last number of the line is the time that your users wait",
              "The important parts of one line. We left out the level, the topic and the labels.",
              anatomy(True), anatomy(False),
              "The first line from `GcLineDemo` on the test Mac: G1, `-Xmx256m`, JDK 25.0.5.")

# ------------------------------------------------------------------ part 2
S1 = """Look at the word after `GC(14)`. If it is `Pause`, your threads stopped. If it is `Concurrent`, your program ran.

Here is one full cycle of G1 from the same log, without the start of each line:

```text
GC(13) Pause Young (Concurrent Start) (G1 Evacuation Pause) (Evacuation Failure: Allocation) 249M->221M(256M) 1.810ms
GC(14) Concurrent Mark Cycle
GC(14) Pause Remark 231M->231M(256M) 0.290ms
GC(14) Pause Cleanup 240M->240M(256M) 0.024ms
GC(14) Concurrent Mark Cycle 3.185ms
GC(15) Pause Young (Prepare Mixed) (G1 Evacuation Pause) 244M->158M(256M) 0.670ms
GC(16) Pause Young (Mixed) (G1 Evacuation Pause) (Evacuation Failure: Allocation) 243M->131M(256M) 1.424ms
```

Six lines end with a time. How long did your threads stop? Do you want to add all six? That is wrong.

The line `Concurrent Mark Cycle 3.185ms` is work beside your program. So the stops are the other five lines: 4.2 ms.

Use this rule for each collector of OpenJDK: **a pause line has `Pause` after `GC(number)`, and ends with a time in `ms`**. ZGC puts `y:`, `Y:` or `O:` between the two.

In the full log, 118 lines had a time, with a sum of 190 ms. Only 100 of them were pauses, with a sum of 143 ms. So the simple sum was too high by one third.

Now get four numbers from the pause lines:

1. The longest pause. Your slowest requests feel this one.
2. The sum of all pauses, divided by the time of the run. This is the part of the time with no work.
3. The number of `Pause Full` lines. In a healthy program with G1, it is zero.
4. The number of lines with `Evacuation Failure`. This one is also zero in a healthy program.

This log has many evacuation failures, so the heap of 256 MB is too small for this load.

Next action: mark the five pauses in your own log, and add their times."""

# ------------------------------------------------------------------ part 3
S2 = """To find a leak in a GC log, look at the heap after each collection. If its low points go up and up, something keeps your objects.

The live set is the data that your program still uses. You want to know it, because it decides the size of the heap. But the log does not show it directly. The number after a young collection also has garbage: dead objects in old regions that G1 did not clean yet.

`LiveSetDemo` shows the difference. It gets 380,000 uploads, and puts a thumbnail of each one into a cache. In the first run, the cache has 40,000 thumbnails at most. In the second run, it has no limit. These are some values after a young collection, in MB:

```text
at most 40,000:   2  30  62  93  127  28  41  62  93
no limit:         2  34  69  103  126  145  166  186  209
```

The first 120 MB look the same. With the limit, the heap also goes up to 127 MB. Is this a leak?

No. Then G1 cleans the old regions, and the number falls to 28 MB. That low point is near the live set: the 40,000 thumbnails take about 21 MB.

With no limit, G1 does the same work, but it finds almost nothing to free. The number does not fall. At the end, 209 MB are in use, and they are alive.

So do not judge by one line, and do not judge by a short log. Wait for the mixed collections. A `Pause Full` is even better: it cleans the complete heap, so the number after it is the live set at that moment.

If the live set grows, a larger heap does not help. It only gives you more hours before the same end.

Next action: run the box below, and find the low point in each row."""
LIM = [2, 5, 9, 14, 16, 20, 23, 27, 30, 34, 38, 41, 44, 48, 52, 55, 58, 62, 65, 69, 73, 76, 80, 83, 87, 90, 93, 96, 101, 103, 110, 117, 123, 122, 119, 121, 123, 127, 28, 29, 29, 31, 32, 34, 36, 39, 41, 43, 46, 48, 51, 53, 56, 59, 62, 64, 67, 70, 73, 76, 80, 83, 86, 90, 93]
NOL = [2, 5, 9, 13, 17, 20, 23, 27, 30, 34, 38, 42, 45, 49, 52, 56, 61, 65, 69, 73, 76, 80, 83, 86, 92, 96, 100, 106, 111, 118, 118, 117, 122, 122, 126, 129, 131, 135, 139, 144, 145, 148, 150, 152, 154, 155, 158, 160, 162, 164, 166, 169, 169, 171, 174, 175, 177, 179, 181, 182, 184, 184, 186, 187, 188, 190, 192, 193, 194, 196, 197, 198, 198, 199, 203, 204, 205, 206, 207, 208, 209]
def lines(wide):
    """The heap after each young collection, for the two caches. The accent is on the fall to 28 MB."""
    label = "The heap in use after each young collection. With a cache of 40,000 entries at most, the line goes up to 127 MB, falls to 28 MB, and goes up again to 93 MB. With no limit, the line goes up to 209 MB and does not fall."
    W, H = (700, 268) if wide else (340, 268)
    s = Svg(W, H, label)
    x0, x1, y0, y1 = (64, 610, 232, 22) if wide else (34, 318, 232, 30)
    X = lambda i: x0 + (x1 - x0) * i / (len(NOL) - 1)
    Y = lambda v: y0 - (y0 - y1) * v / 220
    s.line(x0, y0, x1, y0, "axis")
    for v in (0, 100, 200):
        s.text(x0 - 6, Y(v) + 4, str(v), "cap sm mute", "end")
        if v:
            s.line(x0, Y(v), x1, Y(v), "axis")
    for data, cls in ((NOL, "ln-r"), (LIM, "ln")):
        for i in range(len(data) - 1):
            s.line(round(X(i), 1), round(Y(data[i]), 1), round(X(i + 1), 1), round(Y(data[i + 1]), 1), "ln")
    low = LIM.index(28)
    if wide:
        s.text(X(80) + 8, Y(209) + 4, "no limit", "lbl", "start")
        s.text(X(64) + 8, Y(93) + 14, "40,000 at most", "lbl", "start")
        s.card(X(low) - 122, Y(28) - 14, 112, 28, "falls to 28", "acc")
    else:
        s.text(X(54), 38, "no limit", "lbl", "end")
        s.text(X(64) + 5, 158, "40,000", "lbl sm", "start").text(X(64) + 5, 173, "at most", "lbl sm", "start")
        s.card(X(low) + 36, Y(28) - 1, 112, 26, "falls to 28", "acc")
    s.text((x0 + x1) / 2, 256, "young collections, first to last", "cap sm mute")
    return s.svg()
FIG2 = figure("With a limit, the heap falls back. With no limit, it only goes up.",
              "MB in use after each young collection, for a cache with a limit and a cache with no limit.",
              lines(True), lines(False),
              "From the first of three runs of `LiveSetDemo` on the test Mac: G1, `-Xmx256m`, JDK 25.0.5. The low point was 27 to 29 MB in the three runs.")

# ------------------------------------------------------------------ part 4
S3 = """Write the log of a service to files that rotate, with the date on each line. Use this option:

```text
-Xlog:gc*:file=/var/log/app/gc.log:time,uptime,level,tags:filecount=5,filesize=20m
```

The colons divide it into four parts:

- `gc*`: what to write. The star adds the details of each collection.
- `file=...`: where to write it.
- `time,uptime,level,tags`: the start of each line. `time` is the date and the time of day.
- `filecount=5,filesize=20m`: five old files at most, of about 20 MB each.

You need the date. A user says "it was slow at three o'clock", and `[1.877s]` does not help you.

The star costs more lines. In the log of the demo, one young collection has 14 to 23 lines in place of one.

When `gc.log` is full, the JVM gives it a number, for example `gc.log.0`, and starts a new `gc.log`. What occurs when all numbers are in use? The JVM starts again at 0 and writes over the oldest file. So the log never fills your disk.

But there is a trap. After many files, the one with the number 0 is not the oldest one. Here is one run of `GcLogFileDemo`, with three files of only 40 KB:

```text
gc.log.1   41,028 bytes   GC(27) to GC(52)
gc.log.2   40,993 bytes   GC(52) to GC(77)
gc.log.0   40,965 bytes   GC(77) to GC(102)
gc.log     23,042 bytes   GC(102) to GC(115)
```

The collections 0 to 26 are lost. And `gc.log.0` is newer than `gc.log.2`. Sort the files by the date of the first line, and not by the number.

Make the files large enough for the time that you want to look back. Two or three days is a good start.

Next action: run the box below, and find the oldest file."""
F3 = [(("gc.log", "gc.log"), ("JVM writes here", "the JVM writes here"), "sky"), (("full", "the file is full"), ("at about 20 MB", "at about 20 MB"), "stone"),
      (("gc.log.0", "gc.log.0"), ("its next number", "it gets the next number"), "lilac"), (("written over", "written over"), ("at its next turn", "when its number comes again"), "acc")]
L3 = "A log file goes through four stages. 1: the JVM writes to gc.log. 2: the file is full at about 20 MB. 3: it gets the next number, for example gc.log.0, and a new gc.log starts. 4: when the number comes again, the JVM writes over the file."
FIG3 = figure("The oldest file goes away, so the log never fills your disk",
              "One log file, from its start to its end.",
              flow(L3, F3), flow(L3, F3, wide=False),
              "Seen in `GcLogFileDemo`. The source is `logFileOutput.cpp` of JDK 25.")

# ------------------------------------------------------------------ part 5
S4 = """In a container, tell the JVM which part of the memory it can use for the heap. With no flag, it takes only one quarter.

A container runs your program on a shared machine, with a limit for its memory and its processors. The Linux kernel checks the limit. The JVM reads the same limit at its start, and then it chooses the largest heap.

(The flag for that is `UseContainerSupport`. It exists only on Linux, and it is on by default. Not measured on the test Mac. Source: the manual of `java`.)

On the test Mac, `-XX:MaxRAM` is in the place of the limit. `HeapSizingDemo` prints the heap that JDK 25 chose:

| Limit | No flag (25%) | `-XX:MaxRAMPercentage=75` |
|---|---|---|
| 256 MB | 128 MB | 192 MB |
| 1 GB | 256 MB | 768 MB |
| 2 GB | 512 MB | 1,536 MB |
| 4 GB | 1,024 MB | 3,072 MB |
| 64 GB | 16 GB | 48 GB, with references of 8 bytes |

Look at the second row. You pay for 1 GB, and the heap gets 256 MB. Many teams never see this.

Two rows are special:

- With 256 MB, the JVM takes half and not a quarter. For a small limit, a different flag counts: `MinRAMPercentage`, with the value 50.
- With 64 GB and 75%, the heap is larger than 32 GB. So each reference takes 8 bytes and not 4.

Why a percentage, and not a fixed `-Xmx`? If someone gives the container more memory, the heap grows with it. A fixed `-Xmx` stays the same, and nobody sees it. If you set both, `-Xmx` wins.

Always check what the JVM found. On Linux, `java -XshowSettings:system -version` prints the limit. On macOS, it prints `No metrics available for this platform`.

JDK 27 ignores `-XX:MaxRAM`: `support was removed in 27.0`. There, test in a real container.

Next action: run the box below, and write the heap of your own container next to its limit."""

# ------------------------------------------------------------------ part 6
S5 = """Never give `-Xmx` the full limit of the container. The limit is for the process, and the heap is only one part of it.

Direct buffers, thread stacks, metaspace and compiled code need memory too. `FootprintDemo` starts a JVM with a heap of 256 MB, one direct buffer of 64 MB and 56 threads:

```text
  largest heap           256 MB
  process, from the OS   378 MB
```

What occurs when the process goes over the limit? In Linux, the OOM killer of the kernel stops it. (OOM is "out of memory". Source: the document of the kernel about cgroups.) It sends SIGKILL, a signal that no program can catch.

`KilledDemo` plays this kernel on your computer. It reads the memory of a JVM, and kills it above 256 MB. The same work runs with three heaps:

```text
limit 256 MB for the process, -Xmx256m
  kernel:  exit code 137, the process had 315 MB
limit 256 MB for the process, -Xmx128m
  program: the work is done, 60 MB of arrays and a buffer of 64 MB
  program: the shutdown hook runs
  kernel:  exit code 0, the process had 224 MB
limit 256 MB for the process, -Xmx48m
Exception in thread "main" java.lang.OutOfMemoryError: Cannot reserve 67108864 bytes of direct buffer memory (allocated: 0, limit: 50331648)
  program: the shutdown hook runs
  kernel:  exit code 1, the process had 39 MB
```

Look at the first run. There is no error, no shutdown hook, no line from the program. Only the exit code tells you: 137 is 128 plus 9, the number of SIGKILL. Kubernetes shows the same number, with the reason `OOMKilled`.

Why does it often take hours? A page of memory counts only after the first write. `FootprintDemo` shows this too: with an almost empty heap, the same process has 115 MB.

The third run shows a different end. The JVM itself says no, so you get a Java error. It also shows the limit for direct buffers: with no flag, it is the size of the heap. Set it yourself with `-XX:MaxDirectMemorySize`.

Next action: run the box below, and compare the three exit codes."""
def stack(heap, top, kill):
    """The memory of one process, from the ground up: the rest of the JVM, the direct buffer, the heap."""
    def draw(s, x, y):
        g, k = y + 186, 0.5
        s.line(x + 6, g, x + 314, g, "axis")
        parts = [(32, "", "stone"), (64, "buffer: 64 MB", "butter"), (heap, f"heap: {heap} MB", "sky")]
        yy = g
        for mb, t, hue in parts:
            h = mb * k
            yy -= h
            if t:
                s.card(x + 16, yy, 140, h, t, hue)
            else:
                s.rect(x + 16, yy, 140, h, "card " + hue)
                s.text(x + 166, g - 4, "the rest: 32 MB", "cap sm", "start")
        lim = g - 256 * k
        s.line(x + 6, lim, x + 314, lim, "ln-r")
        s.text(x + 312, lim - 7, "limit: 256 MB", "cap sm", "end")
        if kill:
            s.card(x + 170, lim + 34, 138, 32, "exit code 137", "acc")
        else:
            s.text(x + 166, lim + 54, "32 MB are free", "cap", "start")
    return draw
L5 = "Two processes with a limit of 256 MB. In the first, with -Xmx256m, the heap has 219 MB, the direct buffer 64 MB and the rest 32 MB. Together they go over the limit, and the exit code is 137. In the second, with -Xmx128m, the heap has 128 MB, and the buffer and the rest are the same. They stay under the limit, and 32 MB are free."
A5, B5 = ("-Xmx256m: 315 MB, over the limit", stack(219, 315, True)), ("-Xmx128m: 224 MB, under the limit", stack(128, 224, False))
FIG5 = figure("A heap as large as the limit leaves no room for the other parts",
              "The memory of the same program with two sizes of the heap, under one limit.",
              compare(L5, 200, A5, B5), compare(L5, 200, A5, B5, wide=False),
              "The totals are from `KilledDemo` on the test Mac, JDK 25.0.5, the same in four runs. With `-Xmx128m`, we took the heap as full, and the rest of 32 MB is what stays. The first drawing uses the same 32 MB.")

# ------------------------------------------------------------------ the record
WORK = [
   {"say": "Write what you measured under a real load. The numbers here are examples. The live set is from the GC log, and the other lines are from Native Memory Tracking, a report of the JVM.",
    "code": "live set, after a Pause Full          310 MB\nmetaspace and classes                  95 MB\ncompiled code                          45 MB\nstacks of 140 threads                  35 MB\nrecords of the GC                      40 MB\ndirect buffers                         70 MB", "lang": "text"},
   {"say": "Choose the heap from the live set. G1 copies objects, so it needs free regions. Start with two to three times the live set, and then test.",
    "code": "heap = 2.5 x 310 MB = about 768 MB", "lang": "text"},
   {"say": "Add the other parts, and some free room for a bad day. The sum is the limit that you ask for.",
    "code": "heap                                  768 MB\noutside the heap                      285 MB   (95 + 45 + 35 + 40 + 70)\nfree room                             227 MB\n                                    --------\nlimit of the container              1,280 MB\nheap / limit = 768 / 1,280          60%", "lang": "text"},
   {"say": "Write the flags. The heap follows the limit, the direct buffers have their own limit, and the log has dates. Then do the load test again. Look for zero `Pause Full` lines, and for a process that stays under the limit.",
    "code": "-XX:MaxRAMPercentage=60\n-XX:MaxDirectMemorySize=96m\n-Xlog:gc*:file=/var/log/app/gc.log:time,uptime,level,tags:filecount=5,filesize=20m", "lang": "text"}]
L = {
 "id": "mem-06", "format": 2,
 "title": "Reading GC logs and sizing the heap in containers",
 "minutes": 70,
 "goal": "By the end, you can read a line of a GC log, and find the real pauses and the live set of a program. You can also choose the heap for a container, so that the kernel does not kill your program.",
 "before": [{"id": "mem-04", "idea": "G1 has young collections, a marking that runs beside the program, and mixed collections that clean old regions."},
            {"id": "mem-05", "idea": "Only a line with `Pause` stops your threads. ZGC does most of its work beside them."},
            {"id": "mem-01", "idea": "`-Xmx` limits only the heap. Stacks, metaspace and direct buffers are outside it."}],
 "warmup": {
  "q": "A service runs in a container with a limit of 2 GB, and with `-Xmx2g`. Under load, it goes away, and the exit code is 137. What do you find in the log of the service?",
  "options": ["An `OutOfMemoryError: Java heap space`", "The path of a heap dump, if the flag for it is set", "A `Pause Full` line, and then a crash report", "Nothing about memory"],
  "answer": 3,
  "why": "137 is 128 plus 9, and 9 is SIGKILL. The kernel stopped the process from the outside, because the process was over the limit. The JVM had no time to write a line. `KilledDemo` shows this end in part 6. An `OutOfMemoryError` comes only when the JVM itself says no."
 },
 "sections": [
  {"h": "One line for each collection", "body": S0, "figure": FIG0,
   "refs": [RMAN],
   "try": {"title": "Read your first line", "minutes": 4,
    "steps": ["Run the command of the box from the `labs` folder.",
              "Read only the first line of the output. Say each part aloud.",
              "Subtract the memory after the pause from the memory before it. That is the garbage that G1 freed."],
    "code": demo("GcLineDemo"),
    "expect": "A first line with `GC(0) Pause Young (Normal)`, and `48M->4M(256M)`. So G1 freed 44 MB. The pause took 1.1 to 1.9 ms in six runs. The same run also prints one cycle and two sums, for the next part."}},
  {"h": "Count only the lines with Pause", "body": S1,
   "no_figure": "The log is the thing to look at, and the reader marks its lines. A drawing would copy the same words. The figure of the lesson on ZGC shows stops and concurrent work on one scale.",
   "refs": [RMAN],
   "try": {"title": "Mark the stops", "minutes": 4,
    "steps": ["Take the output of `GcLineDemo` again, or run the command of the box.",
              "In the second block, mark each line that has `Pause` after the number.",
              "Add the times of your marked lines.",
              "Read the two sums at the end, and compare them."],
    "code": bash(run("GcLineDemo")),
    "expect": "Five lines in the cycle are pauses. Sometimes one more `Pause Young` is in the middle, because a young collection ran during the marking. In three runs, the lines with a time had a sum of 165 to 190 ms. The pauses had only 125 to 143 ms."}},
  {"h": "Find the live set, and find a leak", "body": S2, "figure": FIG2,
   "refs": [{"title": "Garbage-First (G1) tuning guide, JDK 25", "url": "https://docs.oracle.com/en/java/javase/25/gctuning/garbage-first-garbage-collector-tuning.html", "kind": "docs"}],
   "try": {"title": "With a limit and with no limit", "minutes": 4,
    "steps": ["Read `LiveSetDemo`. Write the number that you expect at the end of each row.",
              "Run the command of the box.",
              "Find the place in the first row where the number falls.",
              "Find the same place in the second row."],
    "code": demo("LiveSetDemo"),
    "expect": "The first row goes up to about 125, and then falls to 27 to 29. The second row stays at about 120 for some collections, and then goes up to 209. Each row has 60 to 85 numbers."}},
  {"h": "Keep the log in files that rotate", "body": S3, "figure": FIG3,
   "refs": [RMAN, {"title": "logFileOutput.cpp (JDK 25): how a log file rotates", "url": LOGF, "kind": "read"}],
   "try": {"title": "Small files, so that you see them rotate", "minutes": 4,
    "steps": ["Run the command of the box. It writes a log for two seconds, in files of 40 KB.",
              "Look at the order of the files. Is the number 0 the oldest one?",
              "Open the file `gc.log` in the folder that the output names.",
              "Find a line with `Pause Young`, and read its date."],
    "code": demo("GcLogFileDemo"),
    "expect": "Four files: three with a number, and `gc.log`. Each old file has about 41,000 bytes and 25 collections. The oldest collections are lost: the first one that is left was 27, 50 and 76 in three runs. The oldest file was number 1, 2 and 0."}},
  {"h": "The heap that the JVM takes in a container", "body": S4,
   "no_figure": "The part gives five limits with the same two properties: the heap with no flag, and the heap with 75%. That is a table.",
   "refs": [RMAN, {"title": "arguments.cpp (JDK 25): the size of the heap", "url": ARGS, "kind": "read"}],
   "try": {"title": "Five limits, two percentages", "minutes": 4,
    "steps": ["Cover the table. Write the heap that you expect for a limit of 2 GB, with no flag.",
              "Run the command of the box with JDK 21 or 25.",
              f"Then run `{run('MemoryBannerDemo')}`. It prints what your JVM believes now."],
    "code": demo("HeapSizingDemo"),
    "expect": "The same numbers as in the table. They do not change from run to run. The second command printed `memory 32,768 MB, processors 12, largest heap 8,192 MB` on the test Mac: a quarter of the memory."}},
  {"h": "The limit is for the process, and not for the heap", "body": S5, "figure": FIG5,
   "refs": [{"title": "The Linux kernel: cgroup v2, memory.max", "url": CG, "kind": "docs"}, {"title": "Kubernetes: assign memory to containers (OOMKilled, exit code 137)", "url": K8S, "kind": "docs"}],
   "try": {"title": "Be the kernel", "minutes": 5,
    "steps": ["Read `KilledDemo`. Write the exit code that you expect for each of the three heaps.",
              "Run the command of the box. It takes some seconds.",
              "Find the run that has no line from the program.",
              f"Then run `{run('FootprintDemo')}`, and compare the heap with the process."],
    "code": demo("KilledDemo"),
    "expect": "Exit codes 137, 0 and 1. The process had 315, 224 and 39 MB. The second command shows 378 MB for a process with a heap of 256 MB, and 115 MB when the heap is almost empty. The Kotlin twins show 1 or 2 MB more."}}
 ],
 "analogy": "The cleaning crew of the warehouse has a logbook. After each round, someone writes one line: when, why, how full the floor was before and after, and how long the workers stood still. After a bad afternoon, you open the logbook.\n\nThe warehouse stands on rented ground, with a fence around it. The fence is the limit of the container. The floor for the boxes is the heap. But the building also has offices, stairs and a back yard, and they must fit inside the fence too.\n\nThe picture breaks in one place. A real owner sends a letter before he acts. The kernel sends no letter: the building is gone in one moment, and the logbook stops in the middle.",
 "in_your_world": "You meet this when a container starts again and again, and its log says nothing. Look at the exit code first. 137 sends you to the memory of the process, and not to your code.\n\nYou also meet it when a service is slow at certain times. Put the dates of the long pauses next to the dates of the slow requests. If they do not match, the GC is not the reason, and you saved a day of work on the wrong flag.\n\nOpen the start command of one service today. If it has no `MaxRAMPercentage` and no `-Xmx`, its heap is a quarter of the limit.",
 "mistake": "The usual mistake is to answer exit code 137 with a larger `-Xmx`. It feels correct, because the message is about memory. But the heap was not full. The process was too large, so a larger heap makes it worse.\n\nThe fix is to ask who stopped the program. If the JVM wrote an `OutOfMemoryError`, a limit inside the JVM was full. If nothing is in the log and the exit code is 137, the kernel did it. Then make the heap smaller, or give the container more memory.",
 "compare": {
  "title": "One line for the start of each service",
  "java": {"title": "MemoryBannerDemo.java", "src": jv("MemoryBannerDemo", "var os", "maxMemory()")},
  "kotlin": {"title": "MemoryBannerDemo.kt", "src": kt("MemoryBannerDemo", "val os", "maxMemory()")},
  "note": "The two versions use the same API of the JDK. Kotlin reads `getTotalMemorySize()` as a property, and writes `>>` as `shr`.\n\nPut this line at the start of a service. Then its log says what the JVM believes about its limit, on each machine. If it prints the memory of the full machine in a container, the JVM did not see your limit."
 },
 "worked": {"title": "Choose the limit and the heap for the thumbnail service", "steps": WORK},
 "lab": {
  "title": "A parser for the pauses of a GC log",
  "minutes": 15,
  "files": ["labs/memory/src/main/kotlin/workbench/memory/l06/GcLog.kt", "labs/memory/src/main/kotlin/workbench/memory/l06/GcPause.kt"],
  "run": "./gradlew :memory:test --tests 'workbench.memory.l06.*'",
  "steps": [
   "Run the tests from the `labs` folder. All eleven fail. Read `GcPause.kt`, and do not change it.",
   "Write the regular expression for a pause line: number, optional `y: `, kind, labels, memory and time.",
   "Write `parsePause`. Return `null` for a line that is not a pause, and `null` for memory that is not there.",
   "Write `summarize`: the six numbers of `PauseSummary`, from the pause lines only.",
   "Run the tests again, until all eleven pass."
  ],
  "hints": [
   "A label can have `()` inside, as in `(System.gc())`. This pattern accepts it: `\\((?:[^()]|\\(\\))*\\)`.",
   "End the pattern with `ms$`, and call `trimEnd()` on the line first. Then the time of a ZGC collection, in `s`, does not match.",
   "Count a label with `startsWith(\"Evacuation Failure\")`. This works for JDK 21 and for JDK 25."
  ],
  "done_when": "All 11 tests in `GcLogTest` pass."
 },
 "drill": {
  "title": "Read a line with the page closed",
  "minutes": 5,
  "prompt": "Close this page. Say what each part of this line means, and if the program is healthy: `GC(13) Pause Young (Concurrent Start) (G1 Evacuation Pause) (Evacuation Failure: Allocation) 249M->221M(256M) 1.810ms`. Then write a function that returns the time of a pause line, or -1 for a different line.",
  "answer": {"lang": "java", "src": "// Collection 13. A young pause that also starts the marking. Eden was full. G1 found no free region for its copies.\n// 249 MB in use before, 221 MB after, 256 MB committed. All threads stood still for 1.8 ms.\n// Not healthy: the pause is short, but almost the full heap is still in use after it.\nstatic final Pattern PAUSE = Pattern.compile(\"GC\\\\(\\\\d+\\\\) (?:[yYO]: )?Pause .* ([\\\\d.]+)ms$\");\n\nstatic double pauseMillis(String line) {\n    Matcher m = PAUSE.matcher(line);\n    return m.find() ? Double.parseDouble(m.group(1)) : -1;\n}",
   "alt": {"lang": "kotlin", "src": "// Collection 13. A young pause that also starts the marking. Eden was full. G1 found no free region for its copies.\n// 249 MB in use before, 221 MB after, 256 MB committed. All threads stood still for 1.8 ms.\n// Not healthy: the pause is short, but almost the full heap is still in use after it.\nval PAUSE = Regex(\"\"\"GC\\(\\d+\\) (?:[yYO]: )?Pause .* ([\\d.]+)ms$\"\"\")\n\nfun pauseMillis(line: String): Double =\n    PAUSE.find(line)?.groupValues?.get(1)?.toDouble() ?: -1.0"}}
 },
 "recap": [
  "`-Xlog:gc` writes one line for each collection: what it was, why it ran, the heap before and after, and the time.",
  "A pause line has `Pause` after `GC(number)`, and ends with `ms`. A `Concurrent` line is work beside your program.",
  "Look at the low points of the heap after the collections. If they go up and up, the live set grows.",
  "Log to files that rotate, with the date on each line. Sort the files by the date, and not by the number.",
  "With no flag, the heap is 25% of the limit of the container. Change it with `-XX:MaxRAMPercentage`.",
  "The limit is for the full process. Above it, the kernel kills the program: exit code 137, and nothing in the log."
 ],
 "quiz": [
  {"q": "You add the stops of this log. Which line do you count?",
   "options": ["`GC(14) Concurrent Mark Cycle 3.185ms`", "`GC(14) Pause Remark 231M->231M(256M) 0.290ms`", "`GC(3) Minor Collection (Allocation Rate) 854M(83%)->120M(12%) 0.007s`", "`GC(14) Concurrent Mark Cycle`"], "answer": 1,
   "why": "Only this line has `Pause` after the number, and a time in `ms` at its end. The mark cycle ran beside the program. The line of ZGC gives the time of the full collection, and its three stops have lines of their own."},
  {"q": "Over one hour, the low points of the heap are 310, 400, 495 and 590 MB. Then the log says `Pause Full ... 1490M->1210M(1536M)`. What do you do next?",
   "options": ["Give the JVM a larger heap, because it is full", "Make the young generation larger", "Find what keeps the objects, because the live set grows", "Change to ZGC, because its pauses are shorter"], "answer": 2,
   "why": "After a `Pause Full`, only live objects are left: 1,210 MB of 1,536. So something keeps them, as in the cache with no limit. A larger heap only moves the end to a later hour. A different collector also cannot free live objects."},
  {"q": "A container has a limit of 2 GB, and you set no flag for the heap. How large can the heap become with JDK 25?",
   "options": ["512 MB", "1 GB", "1.5 GB", "2 GB, the full limit"], "answer": 0,
   "why": "With no flag, the JVM takes 25% of the limit. `HeapSizingDemo` gave 512 MB for 2 GB. For 75%, set `-XX:MaxRAMPercentage=75`. Only a very small limit gets 50%."},
  {"q": "A service goes away with exit code 137. Its log has no error. What is the best first step?",
   "options": ["Set `-Xmx` to the limit of the container", "Search the code for `System.exit(137)`", "Add `-XX:+HeapDumpOnOutOfMemoryError` and wait", "Compare the memory of the process with the limit"], "answer": 3,
   "why": "137 is SIGKILL, and the kernel sends it when the process is over the limit. So look at the process: heap, direct buffers, stacks and the rest. A larger `-Xmx` makes it worse. No heap dump comes, because the JVM has no time to write it."},
  {"q": "A service with ZGC writes lines with `Allocation Stall`. What do they mean?",
   "options": ["ZGC stopped all threads for a full collection", "A thread waited for memory, because the heap was full before ZGC was done", "The JIT compiler needed more memory for its code", "ZGC gave memory back to the operating system"], "answer": 1,
   "why": "Your program made new objects faster than ZGC freed memory. The thread that wanted memory had to wait. The correct number of these lines is zero. More heap or more processors is the first fix.",
   "from": "mem-05"}
 ],
 "flashcards": [
  {"front": "In `48M->4M(256M) 1.058ms`, what are the four numbers?", "back": "The heap in use before, the heap in use after, the committed heap, and the time that all threads stood still."},
  {"front": "How do you find a pause line in a log of each collector?", "back": "`Pause` comes after `GC(number)`, and the line ends with a time in `ms`. ZGC puts `y:`, `Y:` or `O:` between the two."},
  {"front": "Which number in a GC log shows the live set?", "back": "The heap after a `Pause Full`, or the low points after the mixed collections."},
  {"front": "Which log option do you use for a service?", "back": "`-Xlog:gc*:file=gc.log:time,uptime,level,tags:filecount=5,filesize=20m`"},
  {"front": "How large is the heap in a container with no flag?", "back": "25% of the limit. With a very small limit, 50%."},
  {"front": "What does exit code 137 say?", "back": "The process got SIGKILL: 128 plus 9. In a container, it was most probably over the memory limit."},
  {"front": "How much memory can direct buffers take with no flag?", "back": "As much as the largest heap. Set `-XX:MaxDirectMemorySize` to change it."}
 ],
 "terms": [
  {"term": "GC log", "plain": "The text that the JVM writes about each garbage collection, with `-Xlog:gc`."},
  {"term": "Committed heap", "plain": "The memory for the heap that the JVM has from the operating system now."},
  {"term": "Live set", "plain": "The objects that the program still uses."},
  {"term": "Log rotation", "plain": "A full log file gets a number, a new file starts, and the oldest one goes away."},
  {"term": "Container", "plain": "A program on a shared machine, with its own limits for memory and processors."},
  {"term": "Resident memory", "plain": "The pages of a process that are in RAM now."},
  {"term": "OOM killer", "plain": "The part of the Linux kernel that stops a process when there is no memory left."},
  {"term": "SIGKILL", "plain": "The signal with the number 9. It stops a program at once, and no program can catch it."}
 ],
 "explain_back": {
  "prompt": "A person on your team sets `-Xmx2g` in a container with a limit of 2 GB, \"so the service can use all its memory\". The container stops some hours after each start. Explain what occurs, and what you set in its place.",
  "answer": "`-Xmx` limits only the heap. The process also needs memory for classes, compiled code, stacks and direct buffers. When the heap fills, all parts together go over 2 GB. Then the kernel kills the process with SIGKILL, so we see exit code 137 and no Java error. It takes hours, because a page counts only after the first write, and the heap fills slowly. I set `-XX:MaxRAMPercentage` to about 60, and I give the direct buffers a limit with `-XX:MaxDirectMemorySize`. Then I run a load test, and compare the memory of the process with the limit."
 },
 "deeper": {
  "minutes": 6,
  "body": "Three settings are different in each version of the JDK. We printed them with `-XX:+PrintFlagsFinal` on the test Mac:\n\n| Flag | JDK 21 and 25 | JDK 27 |\n|---|---|---|\n| `InitialRAMPercentage` | 1.5625 | 0 |\n| `InitialHeapSize` on 32 GB | 512 MB | 8 MB |\n| `MaxRAM` | 128 GB | not there |\n\nSo a service on JDK 27 starts with a small heap, and lets it grow. If you want the old start, set `-Xms` or `-XX:InitialRAMPercentage`.\n\nSome teams set `-Xms` to the same value as `-Xmx`, and add `-XX:+AlwaysPreTouch`. Then the JVM writes to each page of the heap at its start. The start is slower, but a limit that is too small shows itself in the first minute, and not in the night. `FootprintDemo` uses these flags.\n\nOne more flag is useful in a container: `-XX:+ExitOnOutOfMemoryError`. With it, the JVM stops at the first `OutOfMemoryError`, and the container can start again. On the test Mac, the exit code was 3, and no shutdown hook ran. It does not help against the kernel."
 },
 "sources": [
  {"title": "The java command (JDK 25): -Xlog, MaxRAMPercentage, UseContainerSupport", "url": MAN},
  {"title": "logFileOutput.cpp (JDK 25): how a log file rotates", "url": LOGF},
  {"title": "VM.java (JDK 25): the limit of direct buffers with no flag", "url": VMJ},
  {"title": "The Linux kernel: cgroup v2, memory.max", "url": CG},
  {"title": "Kubernetes: assign memory to containers", "url": K8S}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/mem06_stage.py)
from mem06_stage import STAGE
L["stage"] = STAGE
save(L, 5.4)
