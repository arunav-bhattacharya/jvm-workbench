"""Lesson mem-07, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/mem-07.py

Each result in this lesson comes from a run of a lab demo on the test Mac (Apple M2 Max, 12 cores, 32 GB, macOS 27.0.1,
OpenJDK 25.0.5, Kotlin 2.4.21). Eclipse MAT did not run: its terms come from its help pages, and the path to the root comes
from Java Flight Recorder. The runs, the sources and the choice of each figure are in brief/retrofit/mem-07.md.
The scene of part 2 is in brief/gen/iso/mem-07.js: after a change, run `node site/isofig.cjs mem-07` first.
"""
import json, pathlib, re, sys, textwrap
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, compare, figure, iso, tw


UNIT = "l07"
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
JCMD = HS + "/jdk.jcmd/share/man/jcmd.md"
MATB = "https://raw.githubusercontent.com/eclipse-mat/mat/master/plugins/org.eclipse.mat.ui.help/concepts/"
J454 = "https://openjdk.org/jeps/454"
ARENA = HS + "/java.base/share/classes/java/lang/foreign/Arena.java"
RJCMD = {"title": "The jcmd command (JDK 25): GC.class_histogram, GC.heap_dump and VM.native_memory", "url": JCMD, "kind": "docs"}

# ------------------------------------------------------------------ part 1
S0 = """If your heap grows and grows, count its objects first. The class with too many objects is the start of your search.

Java has a garbage collector (GC), so how can it leak? The GC keeps each object that a root can reach. (A root is a place where the GC starts, for example a static field.) A leak in Java is an object that a root still reaches, but that your program does not need now. The GC does its work correctly. Your code did not let go.

Here is a cache with that problem. It keeps the thumbnail of each upload, and nothing removes one:

```java
static final List<String> FORMATS = List.of("image/jpeg", "image/png");
static final Map<String, CachedThumbnail> THUMBNAILS = new ConcurrentHashMap<>();

static void handle(String uploadId) {
    THUMBNAILS.computeIfAbsent(uploadId, id ->
        new CachedThumbnail(id, System.currentTimeMillis(), FORMATS.get(0), new byte[2_048]));
}
```

```kotlin
val FORMATS = listOf("image/jpeg", "image/png")
val THUMBNAILS = ConcurrentHashMap<String, KCachedThumbnail>()

fun handle(uploadId: String) {
    THUMBNAILS.computeIfAbsent(uploadId) { id ->
        KCachedThumbnail(id, System.currentTimeMillis(), FORMATS[0], ByteArray(2_048))
    }
}
```

`jcmd <pid> GC.class_histogram` counts the live objects of each class. `jcmd` is a tool of the JDK, and `<pid>` is the number of the process. After 20,000 uploads, the first rows are:

```text
 num     #instances         #bytes  class name (module)
   1:         52552       43151248  [B (java.base@25.0.5.0.3)
   2:         32433         778392  java.lang.String (java.base@25.0.5.0.3)
   3:         22625         724000  java.util.concurrent.ConcurrentHashMap$Node (java.base@25.0.5.0.3)
   4:         20000         640000  workbench.memory.l07.LeakDemo$CachedThumbnail
```

`[B` is `byte[]`: 43 MB. But byte arrays are everywhere, so this row does not help much. Look for a class of your own. Row 4 has exactly 20,000 thumbnails, one for each upload.

Three more places often leak in the same way:

- A `ThreadLocal` on a thread of a pool, with no `remove()`.
- A listener that nobody removes.
- A list or a queue that only grows.

Next action: run the box below, and find the first class of your own in the list."""
def held(leak):
    """One thumbnail after the answer is sent. In the first panel nothing leads to it. In the second, a static map does."""
    def draw(s, x, y):
        s.card(x + 8, y + 8, 138, 34, "request: done", "stone")
        s.card(x + 92, y + 86, 136, 34, "thumbnail", "peach")
        if leak:
            s.card(x + 174, y + 8, 138, 34, "static map", "lilac")
            s.line(x + 243, y + 42, x + 190, y + 82, "ln", True)
            s.card(x + 76, y + 142, 168, 32, "the GC keeps it", "acc")
        else:
            s.text(x + 160, y + 162, "the GC frees it", "cap")
    return draw
L0 = "The same thumbnail after its request is done. In the first drawing, no arrow leads to the thumbnail, so the GC frees it. In the second drawing, a static map still has an arrow to it, so the GC keeps it."
A0, B0 = ("No cache: garbage", held(False)), ("A cache with no limit: a leak", held(True))
FIG0 = figure("Nobody needs the thumbnail now, but one map still holds it",
              "One thumbnail, after the answer is sent. An arrow is a reference.",
              compare(L0, 182, A0, B0), compare(L0, 182, A0, B0, wide=False),
              "The cache of `LeakDemo`. After 20,000 uploads, it held 20,000 thumbnails.")

# ------------------------------------------------------------------ part 2 (the video is at this index)
S1 = """The histogram says what fills the heap. To find who holds it, look for the path from the object up to a root.

For this, the JVM can write a heap dump: a file with each object and each reference between them. There are three ways to get one:

1. From outside: `jcmd <pid> GC.heap_dump /tmp/app.hprof`
2. At the first `OutOfMemoryError`: `-XX:+HeapDumpOnOutOfMemoryError -XX:HeapDumpPath=/tmp`
3. From your code, as `LeakDemo` does, with `HotSpotDiagnosticMXBean`

The help text of the first one says "Impact: High". It does a full collection, and the program waits. So take the server out of the traffic first.

A tool such as Eclipse MAT (Memory Analyzer) opens the file. It shows two sizes for each object:

- The shallow size: the bytes of the object itself. Our map has 64 bytes.
- The retained size: all the memory that becomes free when this one object goes away.

Imagine that the map goes away. Which objects go with it? The thumbnails, their keys and their pixels. Only the map leads to them. We say that the map dominates them.

But the string `"image/jpeg"` stays. Each thumbnail has a reference to it, but the list `FORMATS` has one too.

Add it up. One upload has 2,064 bytes of pixels, a key of 80, a thumbnail of 32, and 32 for a node of the map. With 20,000 uploads and the table of 128 KB, that is 44.3 MB. Now measure it. `LeakDemo` empties the map, and compares the live heap:

```text
live heap 47,291,656 bytes with the cache full, 2,698,024 after clear(): it kept 44,593,632 bytes alive
```

An object of 64 bytes held 44.6 MB. The dominator tree of MAT sorts the objects by this size, so the holder is near the top. (We did not run MAT. Source: its help pages.)

You can also find the path with the JDK alone. Java Flight Recorder takes samples of objects that stay alive. `LeakPathDemo` prints one path:

```text
byte[]  the pixels
  held by workbench.memory.l07.LeakDemo$CachedThumbnail, field pixels
  held by java.util.concurrent.ConcurrentHashMap$Node, field val
  held by [Ljava.util.concurrent.ConcurrentHashMap$Node;, one of 32768 places
  held by java.util.concurrent.ConcurrentHashMap, field table
  held by java.lang.Class, static field THUMBNAILS
```

The last line is the name of the field that you must repair.

Next action: run the box below, and read the path from the bottom to the top."""
I1 = iso("mem-07", "holder")
FIG1 = figure("Take the map away, and 44.6 MB go with it",
              "The warehouse of the analogy. The cabinet is the map, the boxes are the thumbnails, and an arrow is a reference.",
              I1["svg"], I1["phone"],
              "44.6 MB is from `LeakDemo` on the test Mac, JDK 25.0.5. The shared string stays, because the list `FORMATS` also leads to it.", legend=I1["legend"])

# ------------------------------------------------------------------ part 3
S2 = """Give each cache a maximum size, and let the map remove the old entries itself.

Which entry do you remove when the cache is full? A good choice is the one that nobody used for the longest time. This rule has the name LRU: least recently used.

The JDK has a map for this. `LinkedHashMap` keeps its entries in an order. With `true` as the third argument, each `get` moves the entry to the end. So the first entry is always the oldest one:

```java
static <K, V> Map<K, V> lru(int maxEntries) {
    return new LinkedHashMap<>(16, 0.75f, true) {            // true: get() moves an entry to the end
        @Override
        protected boolean removeEldestEntry(Map.Entry<K, V> eldest) {
            return size() > maxEntries;                      // true: the map removes the first entry
        }
    };
}
```

```kotlin
fun <K, V> lru(maxEntries: Int): MutableMap<K, V> =
    object : LinkedHashMap<K, V>(16, 0.75f, true) {          // true: get() moves an entry to the end
        override fun removeEldestEntry(eldest: MutableMap.MutableEntry<K, V>?): Boolean =
            size > maxEntries                                // true: the map removes the first entry
    }
```

After each `put`, the map calls `removeEldestEntry`. If the answer is `true`, the first entry goes out.

What does the limit change? `CacheLimitDemo` sends the same uploads to two caches:

```text
 20,000 uploads:   2.5 MB with a limit of 1,000 entries,  44.5 MB with no limit
100,000 uploads:   2.5 MB with a limit of 1,000 entries, 223.3 MB with no limit
```

With five times the uploads, the first cache has the same size. The second one is five times as large.

Be careful with threads. Here even `get` changes the order of the map, so two threads at the same time can damage it. Put a lock around each call, or use a cache library.

A limit on the number is not always enough. If one entry can have 10 MB, 1,000 entries can fill the heap. Then also limit the size of an entry.

Next action: run the box below, and watch the order of the three keys."""
def lru(wide):
    """The order of the keys in a map with three places: full, after get(1), after put(4)."""
    label = "A cache with three places. First the order is 1, 2, 3. After get(1), it is 2, 3, 1: entry 1 moved to the end. After put(4), it is 3, 1, 4: entry 2 was the first one, so it went out."
    rows = [("the cache is full", ["1", "2", "3"]), ("after get(1)", ["2", "3", "1"]), ("after put(4)", ["3", "1", "4"])]
    if wide:
        s = Svg(700, 136, label)
        for r, (name, keys) in enumerate(rows):
            x = 10 + r * 252
            s.text(x + 88, 20, name, "lbl")
            for k, key in enumerate(keys):
                s.card(x + k * 60, 34, 56, 40, key, "butter")
            if r:
                s.line(x - 66, 54, x - 10, 54, "ln", True)
        s.text(88 + 10, 100, "first = oldest use", "cap")
        s.text(262 + 88, 100, "1 is now at the end", "cap")
        s.card(514, 86, 176, 32, "2 went out", "acc")
        return s.svg()
    s = Svg(340, 318, label)
    for r, (name, keys) in enumerate(rows):
        y = 4 + r * 104
        s.text(170, y + 14, name, "lbl")
        for k, key in enumerate(keys):
            s.card(80 + k * 62, y + 24, 56, 36, key, "butter")
        if r < 2:
            s.text(170, y + 78, ["first = oldest use", "1 is now at the end"][r], "cap")
    s.card(80, 280, 180, 30, "2 went out", "acc")
    return s.svg()
FIG2 = figure("The entry that nobody used for the longest time goes out first",
              "A cache with three places, in three moments. The first place has the oldest use.",
              lru(True), lru(False),
              "The order is from the first lines of `CacheLimitDemo`.")

# ------------------------------------------------------------------ part 4
S3 = """If the process grows but the heap does not, ask the JVM for its memory outside the heap. A heap dump does not show it.

You see this in the GC log: the low points stay the same, day after day. But the container comes nearer to its limit.

The JVM has a tool for this: Native Memory Tracking (NMT). It is off by default. Start the program with this flag:

```text
-XX:NativeMemoryTracking=summary
```

Then take a first measurement, wait some hours, and ask what changed:

```text
jcmd <pid> VM.native_memory baseline
jcmd <pid> VM.native_memory summary.diff scale=MB
```

`NmtDemo` does the same from inside. It makes one direct buffer of 64 MB, and starts 100 threads:

```text
  Total                committed  +73 MB, reserved  +275 MB
  Thread               committed   +8 MB, reserved  +210 MB
  Other                committed  +64 MB, reserved   +64 MB
```

Reserved memory is only a range of addresses. Committed memory is memory that the process can use now. So look at the second number only when the first one also grows.

Each row sends you to a different place:

- `Other`: direct buffers, and memory from native code.
- `Thread`: threads that start and never end. On the test Mac, each one reserved about 2 MB.
- `Class` and `Metaspace`: classes that the program loads again and again.

In this demo, the heap has no new row, because it did not change. A heap dump shows you nothing here.

Direct buffers also have a limit of their own. Set it, and a leak gives you an error with a stack trace, and not a dead container:

```text
with -XX:MaxDirectMemorySize=32m: java.lang.OutOfMemoryError: Cannot reserve 67108864 bytes of direct buffer memory (allocated: 0, limit: 33554432)
```

Next action: run the box below, and find the row that grew the most."""
R3 = [("Java Heap", 0, "0 MB", "stone"), ("Thread", 8, "8 MB", "sky"), ("Other", 64, "64 MB", "lilac")]
L3 = "The memory that each part of the JVM got in addition. Java Heap 0 MB, Thread 8 MB, Other 64 MB."
FIG3 = figure("The row `Other` grew by 64 MB, and the heap did not grow",
              "Committed memory that came after the first measurement, for three rows of the report.",
              bars(R3, 64, L3, 2), bars(R3, 64, L3, 2, wide=False),
              "From `NmtDemo` on the test Mac, JDK 25.0.5, the same in three runs.")

# ------------------------------------------------------------------ part 5
S4 = """If you know the moment when memory outside the heap is no longer necessary, free it yourself with an arena. A direct buffer waits for the GC.

A direct buffer has two parts. Its data is outside the heap, and a small object inside the heap owns it. The data becomes free only after the GC collects the small object. `DirectWaitDemo` makes 64 buffers, and keeps no reference:

```text
no reference to the buffers:     64 MB outside the heap
3 seconds later, no collection:  64 MB
after a garbage collection:      0 MB
```

This is bad when the heap is quiet. The small objects do not fill the heap, so no collection comes, and the 64 MB stay.

From JDK 22, Java has a better tool: an arena. All memory of an arena becomes free at the same moment, when you close it:

```java
try (Arena arena = Arena.ofConfined()) {
    MemorySegment block = arena.allocate(32L * 1024 * 1024);   // 32 MB outside the heap
    block.setAtIndex(ValueLayout.JAVA_LONG, 0, 1_999);
}                                                              // free here, with no GC
```

```kotlin
Arena.ofConfined().use { arena ->
    val block = arena.allocate(32L * 1024 * 1024)              // 32 MB outside the heap
    block.setAtIndex(ValueLayout.JAVA_LONG, 0, 1_999)
}                                                              // free here, with no GC
```

In `ArenaDemo`, NMT shows 32 MB in the row `Other` inside the block, and 0 MB after it. If you use the memory after that, you get an exception with the text `Already closed`, and not wrong data.

There are four kinds of arena:

| Arena | Its memory becomes free | Who can use it |
|---|---|---|
| `ofConfined()` | at `close()` | one thread |
| `ofShared()` | at `close()` | all threads |
| `ofAuto()` | at a collection after the last reference | all threads |
| `global()` | never | all threads |

Look out for one thing. `-XX:MaxDirectMemorySize` does not count a confined arena. With a limit of 16 MB, the confined 32 MB worked, and the same size from `ofAuto()` failed.

Next action: run the box below, and compare the times of the three lines."""
def life(arena):
    """The life of memory outside the heap: in use, then free at once, or in use, then waiting for a collection."""
    def draw(s, x, y):
        s.card(x + 8, y + 30, 120, 36, "in use", "lilac")
        if arena:
            s.line(x + 128, y + 22, x + 128, y + 92, "ln-b")
            s.text(x + 128, y + 108, "close(): free", "cap")
        else:
            s.card(x + 132, y + 30, 136, 36, "still there", "acc")
            s.line(x + 130, y + 22, x + 130, y + 92, "ln-b").line(x + 268, y + 22, x + 268, y + 92, "ln-b")
            s.text(x + 110, y + 108, "last use", "cap").text(x + 248, y + 108, "GC: free", "cap")
        s.line(x + 8, y + 84, x + 312, y + 84, "ln", True)
    return draw
L4 = "The life of memory outside the heap. A direct buffer: the memory is in use, then it is still there after the last use, until the GC runs. An arena: the memory is in use, and it is free at close."
A4, B4 = ("A direct buffer waits for the GC", life(False)), ("An arena ends when you say so", life(True))
FIG4 = figure("After the last use, a direct buffer stays until the GC runs",
              "The time goes from the left to the right. The colored part is memory that the process still has.",
              compare(L4, 120, A4, B4), compare(L4, 120, A4, B4, wide=False),
              "A drawing with no scale. In `DirectWaitDemo`, 64 MB stayed for three seconds, until the demo asked for a collection.")

# ------------------------------------------------------------------ the record
L = {
 "id": "mem-07", "format": 2,
 "title": "Hunting memory leaks: heap dumps, native memory and off-heap",
 "minutes": 60,
 "goal": "By the end, you can say if a leak is in the heap or outside it. You can find the field that holds the objects, give a cache a limit, and free memory outside the heap at the correct moment.",
 "before": [{"id": "mem-03", "idea": "The GC keeps each object that a root can reach: a local variable, a static field, or a running thread."},
            {"id": "mem-06", "idea": "If the low points of the heap go up in the GC log, the live set grows."},
            {"id": "mem-01", "idea": "The heap is only one part of the process."}],
 "warmup": {
  "q": "The GC log of a service shows the same low points for days: about 300 MB. But its container grows until the kernel kills it. Where do you look first?",
  "options": ["In a heap dump", "Outside the heap, with Native Memory Tracking", "At the size of the young generation", "At the pause goal of G1"],
  "answer": 1,
  "why": "The low points are near the live set, and they do not grow. So the heap is healthy, and a heap dump looks normal. Something outside the heap grows: direct buffers, threads or classes. Part 4 shows the tool for it."
 },
 "sections": [
  {"h": "A leak in Java: a reference that nobody needs", "body": S0, "figure": FIG0,
   "refs": [RJCMD],
   "try": {"title": "Make a leak, and count it", "minutes": 4,
    "steps": ["Read `LeakDemo`. Write how many `CachedThumbnail` objects you expect.",
              "Run the command of the box from the `labs` folder.",
              "Find the first row with a class of your own.",
              "Read the last lines. They show a heap of 64 MB that becomes full."],
    "code": demo("LeakDemo"),
    "expect": "`[B` is first with 43 MB, and `CachedThumbnail` has exactly 20,000 objects. The row `FillerElement` is filler of the JVM, so ignore it. The heap dump has about 52 MB. The second part ends with `Java heap space`, and writes a dump of about 71 MB. The files are in `labs/memory/build/heapdumps`."}},
  {"h": "Find the holder: heap dumps, retained size, the path to a root", "body": S1, "figure": FIG1,
   "refs": [{"title": "Eclipse MAT: shallow and retained heap", "url": MATB + "shallowretainedheap.html", "kind": "docs"}, {"title": "Eclipse MAT: the dominator tree", "url": MATB + "dominatortree.html", "kind": "docs"}, RJCMD],
   "try": {"title": "From the pixels up to the field", "minutes": 5,
    "steps": ["Write the name of the field that you expect in the last line.",
              "Run the command of the box.",
              "Read the path from the bottom to the top. Say who holds whom.",
              "If you have Eclipse MAT, open `leak.hprof` from the first box, and look at its dominator tree."],
    "code": demo("LeakPathDemo"),
    "expect": "Six lines, and the last one says `static field THUMBNAILS`. The path was the same in three runs. We did not run MAT. From its definition, the map must be near the top, with about 44.6 MB."}},
  {"h": "The repair: a cache with a limit", "body": S2, "figure": FIG2,
   "refs": [{"title": "LinkedHashMap (JDK 25): access order and removeEldestEntry", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/LinkedHashMap.html", "kind": "docs"}],
   "try": {"title": "Five times the uploads", "minutes": 4,
    "steps": ["Write the order of the keys 1, 2, 3 after `get(1)`, and then after `put(4)`.",
              "Run the command of the box, and compare.",
              "Compare the two lines with the uploads. Which number stays the same?"],
    "code": demo("CacheLimitDemo"),
    "expect": "`[2, 3, 1]`, and then `[3, 1, 4]`. With the limit, the cache has 2.5 MB after 20,000 and after 100,000 uploads. With no limit, it has 44.5 MB and then 223 MB."}},
  {"h": "When the heap is healthy: Native Memory Tracking", "body": S3, "figure": FIG3,
   "refs": [RJCMD],
   "try": {"title": "Which row grows?", "minutes": 4,
    "steps": ["Read `NmtDemo`. Write the row where you expect the direct buffer.",
              "Run the command of the box.",
              "Compare the first list with the list of changes. Which rows are not in the second list?",
              "Read the error in the last line. Find the limit in it."],
    "code": demo("NmtDemo"),
    "expect": "The total is about 349 MB at the start, with a heap of 256 MB. Then `Other` grows by 64 MB, and `Thread` by 8 MB. `Java Heap` is not in the list of changes. The limit in the error is 33554432 bytes: 32 MB."}},
  {"h": "Free memory outside the heap: the GC or an arena", "body": S4, "figure": FIG4,
   "refs": [{"title": "JEP 454: Foreign Function & Memory API", "url": J454, "kind": "read"}, {"title": "Arena.java (JDK 25): the four kinds of arena", "url": ARENA, "kind": "read"}],
   "try": {"title": "Wait for the GC, or do not wait", "minutes": 5,
    "steps": ["Run the command of the box. It waits for three seconds.",
              "With JDK 22 or later, run `java -XX:NativeMemoryTracking=summary memory/jdk25/ArenaDemo.java`.",
              "Compare its two lines with `Other`.",
              "Run it again with `-XX:MaxDirectMemorySize=16m` in place of the first flag."],
    "code": demo("DirectWaitDemo"),
    "expect": "64 MB, 64 MB and 0 MB. The second command shows `committed=32MB` inside the arena, and `committed=0MB` after `close()`. With the limit of 16 MB, the confined arena still works, and the automatic one ends with `Cannot reserve 33554432 bytes`. `ArenaDemo` is not in the Gradle build, because the labs use JDK 21. Its Kotlin twin is in the same folder, with its commands."}}
 ],
 "analogy": "The floor of the warehouse is full, but the cleaning crew did nothing wrong. There is a noticeboard at the door, with a list of shelf numbers. Someone wrote on this list for months, and nobody crossed out a line. The crew keeps each box on the list.\n\nA histogram counts the boxes. A heap dump is a photo of the full floor, with each note to each box. With the photo, you find the list. Take the list away, and its boxes go with it.\n\nBehind the building, there is a yard. The photo does not show it. A crate in the yard has a small tag on the floor, and the crate goes only when the crew finds the tag.\n\nThe picture breaks in one place. A photo shows one moment, and a leak is a habit: the code writes on the list again with each upload. So the repair is in the code, and not in the dump.",
 "in_your_world": "You meet this when a service needs a restart every few days, and the restart \"repairs\" it. Look at the GC log first. If the low points go up, take a histogram now, and one more after an hour of load. The class that only grows is your first lead.\n\nSearch your code for a static map and for each field with the word cache. For each one, ask: what removes an entry, and when? If nobody knows the answer, you found a leak before your users did.",
 "mistake": "The usual mistake is to look at the first row of the histogram, see `byte[]`, and try to make fewer byte arrays. But `byte[]` is first in almost each program, because each string has one.\n\nThe fix is to go up, and not down. Find the first class of your own, and then the path from it to a root. The repair is almost always one line near that root: a limit, a `remove()`, or a listener that goes away.",
 "compare": {
  "title": "A map that forgets its oldest entry",
  "java": {"title": "CacheLimitDemo.java", "src": jv("CacheLimitDemo", "static Map<String", "        };") + "\n}"},
  "kotlin": {"title": "CacheLimitDemo.kt", "src": kt("CacheLimitDemo", "private fun <K, V> lru", "    }")},
  "note": "The two versions use the same class of the JDK. Java writes an anonymous subclass. Kotlin writes `object :`.\n\nIn Kotlin, the parameter `eldest` has a `?`. The JDK does not say if it can be null, so Kotlin asks you to be careful. The two demos printed the same order and the same sizes."
 },
 "worked": {
  "title": "From a dead container to the line that leaks",
  "steps": [
   {"say": "An album exporter puts the photos of a user into one file. It stops with exit code 137 every two days. This case is an example, and its numbers are not from a run. Start with the GC log: the low points are the same each day. So the heap is healthy, and you do not need a heap dump.",
    "code": "low points of the heap:   day 1  410 MB    day 2  405 MB\nmemory of the process:    day 1  900 MB    day 2  1,900 MB", "lang": "text"},
   {"say": "Look outside the heap. Start one server with NMT, take the first measurement, and ask for the changes some hours later. Only `Other` grows, so look for direct buffers.",
    "code": "jcmd <pid> VM.native_memory baseline\njcmd <pid> VM.native_memory summary.diff scale=MB", "lang": "text"},
   {"say": "Search the code for `allocateDirect`. Here a map keeps one buffer for each album, and nothing removes it.",
    "code": "private final Map<String, ByteBuffer> albumBuffers = new ConcurrentHashMap<>();\n\nByteBuffer bufferFor(String albumId) {\n    return albumBuffers.computeIfAbsent(albumId, id -> ByteBuffer.allocateDirect(1 << 20));\n}", "lang": "java",
    "alt_code": "private val albumBuffers = ConcurrentHashMap<String, ByteBuffer>()\n\nfun bufferFor(albumId: String): ByteBuffer =\n    albumBuffers.computeIfAbsent(albumId) { ByteBuffer.allocateDirect(1 shl 20) }", "alt_lang": "kotlin"},
   {"say": "Give each album its memory only for the time of its work. Use an arena on JDK 22 or later. Also set `-XX:MaxDirectMemorySize`, so that the next leak of direct buffers gives an error with a stack trace.",
    "code": "void packAlbum(String albumId, Album album) {\n    try (Arena arena = Arena.ofConfined()) {\n        MemorySegment buffer = arena.allocate(1 << 20);\n        album.writeInto(buffer);\n        upload(albumId, buffer);\n    }                                        // free here\n}", "lang": "java",
    "alt_code": "fun packAlbum(albumId: String, album: Album) {\n    Arena.ofConfined().use { arena ->\n        val buffer = arena.allocate(1L shl 20)\n        album.writeInto(buffer)\n        upload(albumId, buffer)\n    }                                        // free here\n}", "alt_lang": "kotlin"}
  ]
 },
 "lab": {
  "title": "Repair a cache with two leaks",
  "minutes": 15,
  "files": ["labs/memory/src/main/java/workbench/memory/l07/UploadCache.java", "labs/memory/src/main/java/workbench/memory/l07/PhotoUpload.java", "labs/memory/src/main/java/workbench/memory/l07/UploadResult.java"],
  "run": "./gradlew :memory:test --tests 'workbench.memory.l07.*'",
  "steps": [
   "Run the tests from the `labs` folder. Four of six fail. Then read `UploadCache` and its Javadoc.",
   "Repair the first leak. Use a `LinkedHashMap` in access order that keeps `maxEntries` entries at most.",
   "Make the methods `synchronized`, because `get` also changes this map.",
   "Run the tests again. One still fails: each entry keeps its full `PhotoUpload`. Store a SHA-256 digest of the photo in its place.",
   "Run the tests again, until all six pass."
  ],
  "hints": [
   "`new LinkedHashMap<>(16, 0.75f, true)` gives the access order. Override `removeEldestEntry` as in part 3.",
   "`MessageDigest.getInstance(\"SHA-256\").digest(photo)` gives 32 bytes. Compare two digests with `MessageDigest.isEqual`.",
   "The record `Entry` is private, so you can change its fields: a digest and a result."
  ],
  "done_when": "All 6 tests in `UploadCacheTest` pass."
 },
 "drill": {
  "title": "The first commands, from memory",
  "minutes": 5,
  "prompt": "Close this page. A container grows every day. Write what you look at first, and then the commands for a leak in the heap and for a leak outside it. Then write a map that keeps 1,000 entries at most, and removes the least recently used one.",
  "answer": {"lang": "java", "src": "// 1. The GC log: do the low points go up? Yes: the heap. No: outside the heap.\n// 2. The heap:     jcmd <pid> GC.class_histogram           what fills it\n//                  jcmd <pid> GC.heap_dump /tmp/app.hprof   who holds it\n// 3. Outside:      start with -XX:NativeMemoryTracking=summary\n//                  jcmd <pid> VM.native_memory baseline\n//                  jcmd <pid> VM.native_memory summary.diff scale=MB\nstatic <K, V> Map<K, V> lru() {\n    return new LinkedHashMap<>(16, 0.75f, true) {\n        @Override protected boolean removeEldestEntry(Map.Entry<K, V> eldest) {\n            return size() > 1_000;\n        }\n    };\n}",
   "alt": {"lang": "kotlin", "src": "// 1. The GC log: do the low points go up? Yes: the heap. No: outside the heap.\n// 2. The heap:     jcmd <pid> GC.class_histogram           what fills it\n//                  jcmd <pid> GC.heap_dump /tmp/app.hprof   who holds it\n// 3. Outside:      start with -XX:NativeMemoryTracking=summary\n//                  jcmd <pid> VM.native_memory baseline\n//                  jcmd <pid> VM.native_memory summary.diff scale=MB\nfun <K, V> lru(): MutableMap<K, V> =\n    object : LinkedHashMap<K, V>(16, 0.75f, true) {\n        override fun removeEldestEntry(eldest: MutableMap.MutableEntry<K, V>?) = size > 1_000\n    }"}}
 },
 "recap": [
  "A leak in Java is an object that a root still reaches, but that nobody needs. The class histogram counts the live objects.",
  "The histogram says what fills the heap. The path to a root says who holds it, and its last line names the field.",
  "The retained size is the memory that becomes free when one object goes away. A map of 64 bytes held 44.6 MB.",
  "Give each cache a limit. A `LinkedHashMap` in access order removes the entry that nobody used for the longest time.",
  "If the heap is healthy but the process grows, use Native Memory Tracking: first `baseline`, and then `summary.diff`.",
  "A direct buffer becomes free only after a collection. An arena becomes free when you close it."
 ],
 "quiz": [
  {"q": "A class histogram shows 2.1 million `byte[]` objects with 4.3 GB. What do you do next?",
   "options": ["Find the path from these arrays to a root", "Change the code so that it makes fewer arrays", "Look outside the heap, with NMT", "Nothing, because the histogram also counts garbage"], "answer": 0,
   "why": "The histogram says what fills the heap, and not who holds it. Strings, buffers and pixels all have a `byte[]`. The path to a root gives you the name of the field. `GC.class_histogram` counts only live objects, if you do not add `-all`."},
  {"q": "In a heap dump, an object `GalleryIndex` has a shallow size of 24 bytes and a retained size of 1.2 GB. What does this mean?",
   "options": ["The object has 1.2 GB of fields", "The dump is damaged, because the sizes do not agree", "When this object goes away, 1.2 GB become free", "1.2 GB of other objects have a reference to it"], "answer": 2,
   "why": "The shallow size is the object itself. The retained size also has all objects that only this object leads to. The map of `LeakDemo` had 64 bytes, and it held 44.6 MB. So `GalleryIndex` is the object to look at."},
  {"q": "The low points of the heap stay at 400 MB. After six hours, NMT shows: `Thread (reserved=4200MB +4000MB, committed=170MB +160MB)`. What is wrong?",
   "options": ["A cache in the heap has no limit", "Direct buffers wait for the GC", "The program loads classes again and again", "The program starts threads that never end"], "answer": 3,
   "why": "The row `Thread` is the stacks of the threads. In `NmtDemo`, 100 threads added 210 MB of reserved memory, so 4,000 MB is about 2,000 threads. Look for a thread pool that the code makes for each request. Direct buffers are in the row `Other`."},
  {"q": "You need 1 MB outside the heap for each album. Which choice frees it at the end of the work, with no GC?",
   "options": ["`ByteBuffer.allocateDirect`, and then set the variable to `null`", "`Arena.ofConfined()` in a `try` block", "`Arena.ofAuto()`, with no reference after the work", "`Arena.global()`, one time for all albums"], "answer": 1,
   "why": "`close()` runs at the end of the `try` block, and the memory is free at that moment. A direct buffer and an automatic arena wait for a collection. In `DirectWaitDemo`, 64 MB stayed until the GC ran. The global arena never frees its memory."},
  {"q": "A task in a thread pool calls `CURRENT_USER.set(user)` on a `ThreadLocal`, and never calls `remove()`. Why does the GC keep the user object?",
   "options": ["The `ThreadLocal` is a static field, and it holds each value", "The task object stays in the queue of the pool", "The thread of the pool still lives, and it holds its own values", "The GC does not look at the values of a `ThreadLocal`"], "answer": 2,
   "why": "Each thread keeps its own values. A thread of a pool lives as long as the pool, and a running thread is a root. So the last value stays. The repair is `remove()` in a `finally` block.",
   "from": "conc-11"}
 ],
 "flashcards": [
  {"front": "What is a memory leak in Java?", "back": "An object that a root still reaches, but that the program does not need now."},
  {"front": "What does a class histogram show, and what does it not show?", "back": "The number and the bytes of the live objects of each class. It does not show who holds them."},
  {"front": "What is the difference between shallow size and retained size?", "back": "Shallow: the bytes of the object itself. Retained: all the memory that becomes free when the object goes away."},
  {"front": "How do you get a heap dump when the heap is full?", "back": "`-XX:+HeapDumpOnOutOfMemoryError`, with `-XX:HeapDumpPath=...` for the folder."},
  {"front": "How do you make a `LinkedHashMap` an LRU cache?", "back": "Give `true` as the third argument, and override `removeEldestEntry` with `size() > maxEntries`."},
  {"front": "The heap is healthy, but the process grows. Which two commands do you use?", "back": "`jcmd <pid> VM.native_memory baseline`, and some hours later `jcmd <pid> VM.native_memory summary.diff`."},
  {"front": "When does the memory of a direct buffer become free?", "back": "After the GC collects the small object in the heap that owns it."}
 ],
 "terms": [
  {"term": "Memory leak", "plain": "Memory that the program does not need now, but that it still holds."},
  {"term": "Class histogram", "plain": "A list with the number and the bytes of the live objects of each class."},
  {"term": "Heap dump", "plain": "A file with each object of the heap, and each reference between them."},
  {"term": "Retained size", "plain": "The memory that becomes free when one object goes away."},
  {"term": "Dominator", "plain": "An object that is on each path from the roots to a different object."},
  {"term": "LRU", "plain": "Least recently used: the entry that nobody used for the longest time goes out first."},
  {"term": "Direct buffer", "plain": "A `ByteBuffer` with its data outside the heap."},
  {"term": "Arena", "plain": "An owner of memory outside the heap. It frees all its memory at the same moment."}
 ],
 "explain_back": {
  "prompt": "A person on your team says: \"The service grows every day, so I will take a heap dump.\" Explain what you do before that, and how you get from there to the line of code, for the two kinds of leak.",
  "answer": "First I look at the GC log, because it tells me which half of the memory grows. If the low points of the heap go up, the leak is in the heap. A class histogram shows me what fills it. A heap dump, or a recording with paths, shows me who holds it, up to a static field or a thread. Then I give that cache a limit, or I remove the entry at the end of the work. If the low points stay the same, a heap dump shows nothing. I start one server with Native Memory Tracking, take a baseline, and look at the changes later. `Other` sends me to direct buffers, and `Thread` sends me to threads that never end. I free that memory with an arena, and I set a limit for direct memory."
 },
 "deeper": {
  "minutes": 6,
  "body": "Some details help when the leak is in production.\n\nYou can switch on the heap dump in a JVM that runs. We tried this command on JDK 25:\n\n```text\njcmd <pid> VM.set_flag HeapDumpOnOutOfMemoryError true\n```\n\nA heap dump is about as large as the live heap: 52 MB for 47 MB in `LeakDemo`. `GC.heap_dump -gz=1` makes it smaller. For a small test program, the file had 2.6 MB in place of 8.0 MB. A dump has all data of your users, so treat it as a secret.\n\nClasses can leak too. The JVM can unload a class only together with its class loader. If one object of an old class stays reachable, the loader and all its classes stay. This occurs with servers that load a new version of a program with no restart. In NMT, the rows `Class` and `Metaspace` grow.\n\n(Not measured on the test Mac. Source: chapter 12.7 of the Java Language Specification.)\n\nJava Flight Recorder can run all the time in production. `LeakPathDemo` switches on the event `jdk.OldObjectSample` with the setting `cutoff=infinity`. From the command line, use `path-to-gc-roots=true` with `JFR.dump`. The manual of `jcmd` says that the search can pause the program, so use it only when you look for a leak."
 },
 "sources": [
  {"title": "The jcmd command (JDK 25)", "url": JCMD},
  {"title": "Eclipse MAT: shallow and retained heap", "url": MATB + "shallowretainedheap.html"},
  {"title": "JEP 454: Foreign Function & Memory API", "url": J454},
  {"title": "Arena.java (JDK 25): the four kinds of arena", "url": ARENA},
  {"title": "Java Language Specification, chapter 12.7: unloading of classes", "url": "https://docs.oracle.com/javase/specs/jls/se25/html/jls-12.html#jls-12.7"}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/mem07_stage.py)
from mem07_stage import STAGE
L["stage"] = STAGE
save(L, 4.5)
