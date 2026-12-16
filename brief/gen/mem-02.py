"""Lesson mem-02, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/mem-02.py

Each number in this lesson comes from a run of a lab demo on the test Mac (Apple M2 Max, 12 cores, 32 GB, macOS 27.0.1,
OpenJDK 25.0.5, G1, Kotlin 2.4.21). The fast path, the limit of 64 elements and the limit of half a region come from the
source code of JDK 25. The runs, the sources and the choice of each figure are in brief/retrofit/mem-02.md. The
isometric scene of part 1 is in brief/gen/iso/mem-02.js.
"""
import json, pathlib, re, sys, textwrap
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, compare, figure, flow, iso, tw


UNIT = "l02"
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
def pair(java, kotlin):
    """A Java fence and its Kotlin twin, side by side, as the validator expects."""
    return f"```java\n{java}\n```\n\n```kotlin\n{kotlin}\n```"
def bash(*lines): return {"lang": "bash", "title": "terminal", "src": "\n".join(lines), "run": ""}
def save(L, video_min=0.0):
    """Write the record, and print the time estimate: read time, boxes, task, questions, drill, video."""
    words = sum(len(re.sub(r"```.*?```", " ", s["body"], flags=re.S).split()) for s in L["sections"])
    m = words / 130 + sum(s["try"]["minutes"] for s in L["sections"] if "try" in s) + 3 * len(L["lab"]["steps"]) + 5 + L["drill"]["minutes"] + video_min
    out = ROOT / f"content/lessons/{L['id']}.json"
    out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
    print(out, f"{words} words, estimate {m:.0f} min, record says {L['minutes']}")

HS = "https://raw.githubusercontent.com/openjdk/jdk/jdk-25-ga/src"
TLABSRC = HS + "/hotspot/share/gc/shared/threadLocalAllocBuffer.inline.hpp"
C2SRC = HS + "/hotspot/share/opto/c2_globals.hpp"
BEAN = HS + "/jdk.management/share/classes/com/sun/management/ThreadMXBean.java"
G1SRC = HS + "/hotspot/share/gc/g1/g1CollectedHeap.hpp"

# ------------------------------------------------------------------ part 1 (the video is at this index)
S0 = """Make small objects with no fear of a lock. Each thread puts its new objects into its own piece of the heap, and no other thread uses that piece.

New objects go into eden, the part of the heap for new arrivals. All threads share eden. If each `new` took its memory directly from there, the threads had to take turns. So a thread takes a large piece of eden for itself, one time. The name of this piece is TLAB (thread-local allocation buffer).

In a TLAB, `new` is three small steps:

1. Compare: does the object fit between `top` and the end?
2. If it fits, move `top` forward by the size of the object.
3. Write the header, and set the fields to zero.

This is the fast path. The source code of JDK 25 has it in five lines. When the TLAB is full, the thread goes to the shared eden for a new one.

How frequently does that occur? `TlabDemo` makes 5,000,000 arrays of 40 bytes, with `-Xmx256m` and G1. On the test Mac with JDK 25, one thread filled 236 TLABs before the second collection. Together they had 118 MB. That is 500 KB for each TLAB, and 13,000 arrays for one visit to eden.

What does a shared eden cost? `SharedEdenDemo` starts eight threads, and each one makes 5,000,000 arrays. With TLABs, the first round took 93 to 103 ms in three runs. With `-XX:-UseTLAB`, it took 6.9 to 9.1 seconds. The threads wait for each other, and each `new` also takes a longer way through the JVM.

A very large object does not go into a TLAB. With G1, an object that is larger than half a region gets regions of its own. The lesson on generations and G1 measures that.

So one `new` is cheap, and you pay later. Each full TLAB brings a full eden nearer, and a full eden starts a collection. The number to look at is the allocation rate: the bytes that your program allocates in one second.

Next action: run the box below, and calculate the size of one TLAB."""
ISO0 = iso("mem-02", "tlab")   # the scene is in brief/gen/iso/mem-02.js
FIG0 = figure("A thread goes to the shared eden only when its own TLAB is full",
              "Two workers put new boxes on their own tables. The shelves at the back are for all of them.",
              ISO0["svg"], ISO0["phone"],
              "The workers are threads, the tables are TLABs, and the shelves are eden. In `TlabDemo`, one table had room for 13,000 arrays.",
              legend=ISO0["legend"])

# ------------------------------------------------------------------ part 2
S1 = """To know what a piece of code allocates, read a counter before it and after it. The JVM counts the bytes of each thread.

""" + pair("""var threads = (com.sun.management.ThreadMXBean) ManagementFactory.getThreadMXBean();
long before = threads.getCurrentThreadAllocatedBytes();
byte[] photo = new byte[1 << 20];
long bytes = threads.getCurrentThreadAllocatedBytes() - before;   // 1,048,592""", """val threads = ManagementFactory.getThreadMXBean() as com.sun.management.ThreadMXBean
val before = threads.currentThreadAllocatedBytes
val photo = ByteArray(1 shl 20)
val bytes = threads.currentThreadAllocatedBytes - before          // 1,048,592""") + """

The array has 1,048,576 bytes of data, and its header with the length has 16. The counter gave exactly the sum. `AllocationCounterDemo` also made 1,000 `Long` objects, and the counter said 24,000 bytes. A `Long` has 24.

The counter has two traps:

- The first run also pays for the setup. The first `Long.valueOf` makes 256 objects for the values from -128 to 127, and keeps them: 7,456 bytes. The second run allocated 0 bytes, because each value was there. So measure two times, and use the second number.
- On a virtual thread, the counter gives -1. Measure on a platform thread.

This gives you a good test, in three steps. Call the method one time with a small input, so that its classes are there. Then measure one call with the real input. At the end, compare the bytes with the size of the result.

A method that returns a `long[500]` needs 4,016 bytes. If it allocates 1.5 MB, it makes objects that nobody asked for. The lab has tests of this form.

The counter tells you which code allocates. It does not tell you the rate of the full program. For that, use the GC log or JFR (Java Flight Recorder), which have their own lessons.

Next action: write your number for each line of the demo, and then run the box."""
R1 = [("1,000 names, first run", 100480, "100,480 bytes", "peach"), ("1,000 names, second run", 48000, "48,000 bytes", "peach"),
      ("Cached Long, first run", 7456, "7,456 bytes", "butter"), ("Cached Long, second run", 0, "0 bytes", "butter")]
L1 = "Bytes that 1,000 operations allocate. Names such as img-7: 100,480 bytes in the first run and 48,000 in the second. Long values from the cache: 7,456 bytes in the first run and 0 in the second."
FIG1 = figure("The first run costs more than the second, because it also pays for the setup",
              "Bytes of 1,000 calls of `\"img-\" + i`, and of 1,000 calls of `Long.valueOf(i % 128)`.",
              bars(R1, 100480, L1, 0), bars(R1, 100480, L1, 0, wide=False),
              "From `AllocationCounterDemo` on the test Mac: JDK 25.0.5. In three runs, the first bar was 100,480 to 100,720 bytes, and the others did not change.")

# ------------------------------------------------------------------ part 3
S2 = """Do not change your code to remove a small object from a hot loop. The JIT compiler can remove it for you. But never write a test that needs this.

This loop makes a million points:

""" + pair(jv("EscapeDemo", "static long sumPoints", "return s;") + "\n}", kt("EscapeDemo", "fun sumPoints", "return s") + "\n}") + """

A `Point` is 12 + 8 + 8 = 28 bytes, and that becomes 32. So one call must allocate 32,000,000 bytes. `EscapeDemo` calls it ten times, and counts each call. On the test Mac, with JDK 25:

```text
round 0:   10,137,816 bytes
round 1:    8,912,864 bytes
round 2:      262,112 bytes
round 3:      262,112 bytes
round 4:            0 bytes
```

The code still says `new`, and no byte goes to the heap. C2 does this. It is the compiler of the JVM for the code that runs most.

C2 asks if other code can see the object. The name of this check is escape analysis. Here `p` stays in the method, so C2 keeps `x` and `y` in registers of the processor, and makes no object. That step is scalar replacement.

With `-XX:-DoEscapeAnalysis`, each round allocated 32,000,000 bytes.

Look at the first rounds. The interpreter and the first compiler (C1) make each object. The zero comes only after C2 compiled the method. In one of three runs, it came in round 6. So a test that asks for 0 bytes can pass on your computer, and fail on a server with more load.

An object escapes in these cases:

- You store it in a field, an array or a collection.
- You return it.
- You give it to a method that C2 did not copy into the caller.

The demo has a second form, with `last = p` in the loop. It allocated 32,000,000 bytes in each round. C2 also does not remove an array with more than 64 elements. (Not measured on the test Mac. Source: the flag `EliminateAllocationArraySizeLimit` of JDK 25.)

Next action: run the box below, and find the round with the first zero."""
ROUNDS = [10137816, 8912864, 262112, 262112, 0, 0, 0, 0, 0, 0]
L2 = "Bytes of each of ten rounds. Round 0: 10.1 MB. Round 1: 8.9 MB. Rounds 2 and 3: 0.26 MB. Rounds 4 to 9: 0. A dashed line at 32 MB shows each round with no escape analysis."
def rounds(wide):
    W, H, x0, x1, base, top = (700, 236, 40, 660, 196, 36) if wide else (340, 236, 16, 324, 196, 36)
    s = Svg(W, H, L2)
    step, scale = (x1 - x0) / 10, (base - top) / 32e6
    s.text(W / 2, 22, "32.0 MB in each round with -XX:-DoEscapeAnalysis" if wide else "32.0 MB: no escape analysis", "cap" if wide else "cap sm")
    s.line(x0, top, x1, top, "ln-r")
    s.line(x0, base, x1, base, "axis")
    names = {0: "10.1 MB", 1: "8.9 MB", 2: "0.26 MB"} if wide else {0: "10.1", 1: "8.9", 2: "0.3"}
    for i, b in enumerate(ROUNDS):
        cx, h = x0 + step * (i + 0.5), b * scale
        if b:
            s.rect(cx - step * 0.3, base - max(h, 2), step * 0.6, max(h, 2), "bar sky", rx=2)
        if i in names:
            s.text(cx, base - h - 8, names[i], "cap sm")
        s.text(cx, base + 20, str(i), "cap sm")
    mid = x0 + step * 7
    s.card(mid - (95 if wide else 68), base - 44, 190 if wide else 136, 30, "0 bytes from round 4" if wide else "0 from round 4", "acc", "lbl" if wide else "lbl sm")
    return s.svg()
FIG2 = figure("The same `new` allocates 10 MB in round 0, and nothing from round 4",
              "Bytes for each round of a million points. The numbers below are the rounds.",
              rounds(True), rounds(False),
              "One run of `EscapeDemo` on the test Mac: JDK 25.0.5, default flags. In two other runs, the first zero was in round 4 and in round 6.")

# ------------------------------------------------------------------ part 4
S3 = """Look for allocation in the lines with no `new`. Most of the bytes come from boxes, copies and strings.

A box is an object around a primitive value, such as a `Long` around a `long`. The report of the photo site adds the bytes of each user, and this line makes three boxes for each upload:

""" + pair(jv("HiddenAllocationDemo", "totals.merge", "totals.merge"), kt("HiddenAllocationDemo", "totals.merge", "totals.merge")) + """

`HiddenAllocationDemo` does it for 20,000 uploads from 500 users. With the `HashMap`, the Java form allocated 1,209,912 bytes. The user ids are 0 to 499, so they can be the index of a `long[500]`. The same totals then cost about 4,000 bytes.

The Kotlin form with the map allocated 1,528,832 bytes. The compiler makes one more object of 16 bytes for each call of `merge`, to change the Kotlin lambda into a Java `BiFunction`.

The figure shows three more lines that look free:

- `"img-" + id` makes a string and its array: 48 bytes for each name.
- `map` on a list of `Long` makes a new box for each value, and a new list.
- A lambda that uses a local variable is a new object each time: 16 bytes.

In a hot loop, use a primitive array: `long[]` in Java, `LongArray` in Kotlin. For a key with three parts, use a record, and not a string. The worked example measures that change.

Do not go after each allocation. A request that allocates 50 KB is fine. Start with the loops over large lists, and with the code that runs for each request. Measure, change one line, and measure again.

Next action: run the box below, and write the bytes for one upload of each line."""
R3 = [("Totals in a HashMap", 1209912, "1,209,912 bytes", "peach"), ("A name for each upload", 960024, "960,024 bytes", "peach"), ("Each size times 2 in a list", 560256, "560,256 bytes", "peach"),
      ("A lambda for each upload", 320024, "320,024 bytes", "peach"), ("Totals in a long[500]", 4040, "4,040 bytes", "mint")]
L3 = "Bytes for 20,000 uploads. Totals in a HashMap: 1,209,912. A name for each upload: 960,024. Each size times 2 in a list: 560,256. A lambda for each upload: 320,024. Totals in a long array of 500: 4,040."
FIG3 = figure("A map with boxes allocates 300 times the bytes of a primitive array",
              "Bytes for 20,000 uploads from 500 users, for five ways to process them.",
              bars(R3, 1209912, L3, 0), bars(R3, 1209912, L3, 0, wide=False),
              "From `HiddenAllocationDemo` (Java) on the test Mac: JDK 25.0.5. The first and the last bar have the same result.")

# ------------------------------------------------------------------ the record
L = {
 "id": "mem-02", "format": 2,
 "title": "Allocation, TLABs and escape analysis",
 "minutes": 55,
 "goal": "By the end, you can say why `new` needs no lock, and you can count the bytes that a piece of code allocates. You can find the lines that make hidden objects, and you can say why a test must not depend on escape analysis.",
 "before": [{"id": "mem-01", "idea": "The size of an object is its header of 12 bytes, plus its fields, rounded up to a multiple of 8. A `Long` has 24 bytes."}],
 "warmup": {
  "q": "A loop runs `Point p = new Point(i, i + 1); sum += p.x() + p.y();` a million times. `p` goes nowhere else. The method already ran many times. How many bytes does one more call usually allocate?",
  "options": ["32,000,000 bytes: a million points", "16,000,000 bytes: only the fields", "12,000,000 bytes: only the headers", "0 bytes"],
  "answer": 3,
  "why": "`EscapeDemo` printed 0 bytes from round 4. The compiler C2 saw that `p` stays in the method, so it made no object. The first rounds allocated megabytes, because C2 was not ready. With `-XX:-DoEscapeAnalysis`, each round allocated 32,000,000 bytes."
 },
 "sections": [
  {"h": "A piece of the heap for each thread: the TLAB", "body": S0, "figure": FIG0,
   "refs": [{"title": "threadLocalAllocBuffer.inline.hpp of JDK 25: the fast path", "url": TLABSRC, "kind": "read"}],
   "try": {"title": "Count the visits to eden", "minutes": 4,
    "steps": ["Run the command of the box from the `labs` folder.",
              "Find the line `GC(1) TLAB totals`, and write the number after `refills`.",
              "Find the line `GC(1) Pause Young`. The first number is the heap before the collection, and the second one is the heap after it.",
              "Divide the difference by the refills."],
    "code": demo("TlabDemo"),
    "expect": "On the test Mac: `thrds: 1 refills: 236`, and then `119M->1M`. So 118 MB in 236 TLABs is 0.5 MB for each one. `slow allocs: 0` says that no array went around its TLAB. The Kotlin twin had 224 refills. With JDK 21, the TLABs were smaller. Your numbers can be different."}},
  {"h": "Count the bytes of a piece of code", "body": S1, "figure": FIG1,
   "refs": [{"title": "com.sun.management.ThreadMXBean (JDK 25, source with its documentation)", "url": BEAN, "kind": "docs"}],
   "try": {"title": "Four lines, two runs", "minutes": 4,
    "steps": ["Read `AllocationCounterDemo`. Write your number for each line, for the first run and for the second.",
              "Run the command of the box, and compare.",
              "Say why the second line has a 0.",
              "Read the last line, from the virtual thread."],
    "code": demo("AllocationCounterDemo"),
    "expect": "`new byte[1 MiB]`: 1,048,592 bytes two times. `Long.valueOf(i % 128)`: 7,456 and then 0. `Long.valueOf(1_000 + i)`: 24,000 two times. `\"img-\" + i`: about 100,000 and then 48,000. The virtual thread gives -1. The first run of the Kotlin twin has 40 bytes more for the array."}},
  {"h": "Objects that the compiler removes: escape analysis", "body": S2, "figure": FIG2,
   "refs": [{"title": "c2_globals.hpp of JDK 25: DoEscapeAnalysis and the limit for arrays", "url": C2SRC, "kind": "read"}],
   "try": {"title": "Let the point escape", "minutes": 4,
    "steps": ["Run the command of the box. Write the number of the first round with 0 bytes.",
              "Compare it with the second half of the output, with no escape analysis.",
              "Add `-Pargs=store` to the command. Each point then goes into a static field. Write your number, and run.",
              "Find the line `last = p` in the code."],
    "code": demo("EscapeDemo"),
    "expect": "With default flags, the bytes fall to 0: in round 4, 4 and 6 in three runs on the test Mac. With `-XX:-DoEscapeAnalysis`, each round has 32,000,000 bytes. With `-Pargs=store`, also each round: the point escapes, and C2 must make it."}},
  {"h": "Boxes, copies and strings", "body": S3, "figure": FIG3,
   "try": {"title": "Bytes for one upload", "minutes": 4,
    "steps": ["Read `HiddenAllocationDemo`, and write which line allocates most.",
              "Run the command of the box. Divide each number by 20,000.",
              "Run the Kotlin twin, and compare the line `totals in a HashMap`.",
              "Find the line of your own code that is most like one of these five."],
    "code": demo("HiddenAllocationDemo"),
    "expect": "On the test Mac, Java gave about 60, 48, 28 and 16 bytes for one upload, and 0.2 bytes for the `long[]`. Kotlin gave 76 for the map, and the same numbers for the other lines. The numbers did not change in three runs."}}
 ],
 "analogy": "Picture the warehouse again. New boxes come in all day. If each worker went to the shared shelves with each box, the workers had to wait for each other.\n\nSo each worker has an own table for new boxes. A box goes on the next free place, and nobody asks. When the table is full, the worker goes to the shared shelves one time, for a new table. The workers are threads, the table is a TLAB, and the shelves are eden.\n\nThe picture breaks in one place. In a warehouse, the walk with the box is the work. In the JVM, the new object costs almost nothing, and the work comes later, when eden is full.",
 "in_your_world": "You meet the allocation rate in the GC log of a service: many young collections in each second, and a small heap after each one. The objects are short-lived, and some line of code makes them.\n\nLook at the keys of your caches first: `String.format` is an expensive way to make one. Then look at each `Map<Integer, Long>` in a report, and at each chain of `map` calls on a large list. Measure them with the counter on one thread.",
 "mistake": "The usual mistake is a test such as \"this method allocates 0 bytes\". It passes after C2 compiled the method, and it fails when the same code runs for the first time. The result depends on the load of the computer.\n\nThe fix is a limit that does not need C2: the size of the result, and some room more. The tests of the lab allow 512 bytes more than the result. One box for each of 20,000 uploads is far over that limit.",
 "compare": {
  "title": "A type for a file size, with an object and with none",
  "java": {"title": "From FileSizeDemo.java", "src": jv("FileSizeDemo", "record FileSize", "FileSize plus") + "\n}\n\n" + jv("FileSizeDemo", "static FileSize total", "return total;") + "\n}"},
  "kotlin": {"title": "From FileSizeDemo.kt", "src": kt("FileSizeDemo", "@JvmInline", "operator fun plus") + "\n}\n\n" + kt("FileSizeDemo", "fun total", "return total") + "\n}"},
  "note": f"The two programs add 10,000 sizes. `FileSizeDemo` runs them with `-Xint`, so no compiler can remove an object. On the test Mac, the Java record allocated 480,024 bytes, and the Kotlin value class allocated 0.\n\nA Kotlin `value class` is a plain `long` in the compiled code. A Java record is an object each time. C2 can remove it in a hot loop, and you cannot depend on that.\n\nThe Kotlin value becomes an object again when you use it as a type argument or as a nullable type: `List<FileSize>` or `FileSize?`.\n\nRun: `{run('FileSizeDemo')}`, and then `FileSizeDemoKt`."
 },
 "worked": {
  "title": "A key for a cache: from 632 bytes to 24",
  "steps": [
   {"say": "The photo site keeps thumbnails in a map. A request asks for a photo name and a size. The first form makes the key with `String.format`. On the test Mac, one lookup allocated 769 bytes in the first round, and 632 in round 20.",
    "code": jv("LookupKeyDemo", "static byte[] findFormat", "return byText") + "\n}", "lang": "java", "alt_code": kt("LookupKeyDemo", "private fun findFormat", "byText["), "alt_lang": "kotlin"},
   {"say": "Make the same text with `+`. The key is equal, so the map does not change. One lookup allocated 78 bytes in the first round. After C2 compiled it, the number was 40: only the array of the 19 letters.",
    "code": jv("LookupKeyDemo", "static byte[] findConcat", "return byText") + "\n}", "lang": "java", "alt_code": kt("LookupKeyDemo", "private fun findConcat", "byText["), "alt_lang": "kotlin"},
   {"say": "Make no text. A record keeps the three values as they are, and its `equals` and `hashCode` are ready. The size of one key is 12 + 4 + 4 + 4 = 24 bytes. Round 20 gave 24 bytes in two runs, and 0 in the third run.",
    "code": jv("LookupKeyDemo", "record ThumbKey", "record ThumbKey") + "\n\n" + jv("LookupKeyDemo", "static byte[] findRecord", "return byKey") + "\n}", "lang": "java", "alt_code": kt("LookupKeyDemo", "private data class ThumbKey", "private data class ThumbKey") + "\n\n" + kt("LookupKeyDemo", "private fun findRecord", "byKey["), "alt_lang": "kotlin"},
   {"say": "The 0 is the work of C2, and it is not a promise. The step from 632 to 24 is in your code, and it is always there. With 2,000 lookups in a second, the first form makes 1.3 MB of garbage in each second, and the record makes 48 KB at most. Run the demo to see the three lines.",
    "code": run("LookupKeyDemo"), "lang": "bash"}
  ]
 },
 "lab": {
  "title": "Make the upload report allocate only its result",
  "minutes": 15,
  "files": ["labs/memory/src/main/kotlin/workbench/memory/l02/AllocationMeter.kt", "labs/memory/src/main/kotlin/workbench/memory/l02/UploadReport.kt"],
  "run": "./gradlew :memory:test --tests 'workbench.memory.l02.*'",
  "steps": [
   "Run the tests from the `labs` folder. Five of seven fail. Read the message of `bytesByUser`: about 1,539,000 bytes, and its result has 4,016.",
   "Write `bytesAllocatedBy` in `AllocationMeter.kt`: the counter, the block, the counter. If the counter is -1, throw `IllegalStateException`.",
   "Write `bytesByUser` again, with one `LongArray(userCount)`. The user id is the index.",
   "Write `rollingSums` again, with one sum. In each step, add the new size, and subtract the oldest one.",
   "Run the tests again, until all seven pass."
  ],
  "hints": [
   "`check(before >= 0) { \"message\" }` throws `IllegalStateException` when the condition is false.",
   "`for (i in userIds.indices)` is a plain loop in the compiled code. It makes no iterator.",
   "The two tests that pass at the start check the answers. They must also pass at the end."
  ],
  "done_when": "All 7 tests in `AllocationTest` pass."
 },
 "drill": {
  "title": "Write the allocation counter from memory",
  "minutes": 4,
  "prompt": "Close this page. Write a function that returns the number of bytes that a block of code allocates on this thread. It must fail where the counter does not work. Which threads are these?",
  "answer": {"lang": "java", "src": "static final com.sun.management.ThreadMXBean THREADS =\n        (com.sun.management.ThreadMXBean) ManagementFactory.getThreadMXBean();\n\nstatic long bytesAllocatedBy(Runnable block) {\n    long before = THREADS.getCurrentThreadAllocatedBytes();\n    if (before < 0) throw new IllegalStateException(\"use a platform thread\");   // -1 on a virtual thread\n    block.run();\n    return THREADS.getCurrentThreadAllocatedBytes() - before;\n}",
   "alt": {"lang": "kotlin", "src": "private val THREADS = ManagementFactory.getThreadMXBean() as com.sun.management.ThreadMXBean\n\nfun bytesAllocatedBy(block: () -> Unit): Long {\n    val before = THREADS.currentThreadAllocatedBytes\n    check(before >= 0) { \"use a platform thread\" }   // -1 on a virtual thread\n    block()\n    return THREADS.currentThreadAllocatedBytes - before\n}"}}
 },
 "recap": [
  "Each thread has its own piece of eden, the TLAB. A `new` moves one pointer in it, with no lock.",
  "The counter of `com.sun.management.ThreadMXBean` gives the bytes of one thread. Use the second run, and a platform thread.",
  "C2 can remove an object that stays in a method. This comes only after C2 compiled the code, so a test must not depend on it.",
  "Most bytes come from boxes, copies and strings. In a hot loop, use a primitive array and a record as the key."
 ],
 "quiz": [
  {"q": "A test calls `parseSize` three times, and then checks that a call allocates 0 bytes. It passes on your computer and fails on the build server. What is the most likely reason?",
   "options": ["The TLABs of the server are smaller", "The server did not compile the method with C2 before the check", "The counter is not exact on Linux", "The server runs its tests on virtual threads"], "answer": 1,
   "why": "The interpreter and C1 make each object. The object goes away only after C2 compiled the method, and the time of that changes. The size of a TLAB does not change the number of bytes. A virtual thread gives -1."},
  {"q": "A service uses G1 with regions of 2 MB. Which object does not go into a TLAB?",
   "options": ["`new byte[1_500_000]` for a photo", "`new Thumbnail()`", "`new byte[1_024]`", "`Long.valueOf(1_000_000)`"], "answer": 0,
   "why": "With G1, an object that is larger than half a region gets regions of its own. Half of 2 MB is about 1,000,000 bytes. The other three are small, and they go into the TLAB of the thread."},
  {"q": "Which of these lines still allocates after C2 compiled its loop?",
   "options": ["`Point p = new Point(i, i + 1); sum += p.x();`", "`totals[userIds[i]] += sizes[i];`", "`sum += sizes[i] / 1_024;`", "`results.add(new Point(i, i + 1));`"], "answer": 3,
   "why": "The point goes into a list, so it escapes, and the JVM must make it. In the line with the sum, C2 can keep `x` in a register. The other two lines make no object at all."},
  {"q": "You have 10,000 file sizes in Kotlin. Which type keeps them with no box?",
   "options": ["`List<Long>`", "`Array<Long>`", "`LongArray`", "`MutableList<Long?>`"], "answer": 2,
   "why": "`LongArray` is a `long[]` in the JVM, with the values in the array. `Array<Long>` is a `Long[]`, so it has references to boxes, the same as the two lists. Each box has 24 bytes."},
  {"q": "With default flags on JDK 25, how many bytes do 1,000 calls of `Long.valueOf(1_000 + i)` allocate?",
   "options": ["0 bytes", "24,000 bytes", "16,000 bytes", "8,000 bytes"], "answer": 1,
   "why": "The cache of `Long` has the values from -128 to 127, so each call makes a new object. Its size is 12 + 8 = 20 bytes, and that becomes 24. With compact headers it is 16.",
   "from": "mem-01"}
 ],
 "flashcards": [
  {"front": "What is a TLAB?", "back": "A piece of eden for one thread. The thread puts new objects into it with no lock."},
  {"front": "What does `new` do in a TLAB?", "back": "It compares, moves `top` forward by the size of the object, and writes the header."},
  {"front": "When does a thread go to the shared eden?", "back": "When its TLAB is full, to get a new one."},
  {"front": "What gives you the bytes that a thread allocated?", "back": "`getCurrentThreadAllocatedBytes()` of `com.sun.management.ThreadMXBean`. On a virtual thread it gives -1."},
  {"front": "When does an object escape?", "back": "When you store it in a field, an array or a collection, or return it. Also when you give it to a method that C2 did not copy."},
  {"front": "Why must a test not ask for 0 bytes?", "back": "The zero needs C2, and the moment when C2 compiles the code changes from run to run."},
  {"front": "How many boxes does `totals.merge(userId, size, Long::sum)` make?", "back": "Up to three: the key, the size and the new sum."}
 ],
 "terms": [
  {"term": "Eden", "plain": "The part of the heap for new objects."},
  {"term": "TLAB", "plain": "A piece of eden that only one thread uses for its new objects."},
  {"term": "Allocation rate", "plain": "The bytes that a program allocates in one second."},
  {"term": "C2", "plain": "The compiler of the JVM for the code that runs most. C1 compiles the code first, and faster."},
  {"term": "Escape analysis", "plain": "The check of C2 that asks if code outside the method can see an object."},
  {"term": "Scalar replacement", "plain": "C2 keeps the fields of an object in registers, and makes no object."},
  {"term": "Box", "plain": "An object around a primitive value, such as a `Long` around a `long`."}
 ],
 "explain_back": {
  "prompt": "A person on your team says: \"We must reuse our objects, because each `new` needs the lock of the heap.\" Explain what `new` does, and what you look at in place of it.",
  "answer": "A `new` needs no lock. Each thread has its own TLAB, a piece of eden, and a new object only moves a pointer in it. The thread goes to the shared eden only for a new TLAB, and in our demo that was one time for 13,000 arrays. Objects that stay in a method can disappear fully, because C2 keeps their fields in registers. The cost of allocation comes later: a full eden starts a collection. So I measure the bytes of the hot code with the counter of the thread, and I remove boxes and strings from large loops first."
 },
 "deeper": {
  "minutes": 4,
  "body": "A TLAB has no fixed size. `-Xlog:gc+tlab=trace` prints a line for each new TLAB. This one is from the test Mac, with JDK 25 and `-Xmx256m`:\n\n```text\nTLAB: fill thread: 0x0000000102b0dd00 [id: 4867] desired_size: 512KB slow allocs: 0  refill waste: 8192B\n```\n\n`desired_size` is the size that the JVM wants for this thread. It depends on how much the thread allocates. `refill waste` is for an object that does not fit. If the TLAB has less than 8,192 bytes of room, the thread leaves it and gets a new one. If it has more, the thread keeps the TLAB, and puts this one object directly into eden. The log counts that as a `slow alloc`.\n\nEscape analysis also helps with locks. When no other thread can see an object, C2 can remove the `synchronized` on it. Not measured on the test Mac. Source: the flag `EliminateLocks` of JDK 25.\n\nThe counter also works for other threads: `getThreadAllocatedBytes(long[] ids)`. For a full program, JFR records which code allocates most."
 },
 "sources": [
  {"title": "threadLocalAllocBuffer.inline.hpp of JDK 25: the fast path", "url": TLABSRC},
  {"title": "c2_globals.hpp of JDK 25: DoEscapeAnalysis, EliminateAllocationArraySizeLimit, EliminateLocks", "url": C2SRC},
  {"title": "com.sun.management.ThreadMXBean (JDK 25, source with its documentation)", "url": BEAN},
  {"title": "g1CollectedHeap.hpp of JDK 25: an object larger than half a region", "url": G1SRC},
  {"title": "Inline value classes (Kotlin documentation)", "url": "https://kotlinlang.org/docs/inline-classes.html"}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/mem02_stage.py)
from mem02_stage import STAGE
L["stage"] = STAGE
save(L, 5.7)
