"""Lesson mem-03, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/mem-03.py

Each result in this lesson comes from a run of a lab demo on the test Mac (Apple M2 Max, 12 cores, 32 GB, macOS 27.0.1,
OpenJDK 25.0.5, G1, Kotlin 2.4.21). The rules of the references come from the documentation in the source of JDK 25. The
runs, the sources and the choice of each figure are in brief/retrofit/mem-03.md. The isometric scene of part 1 is in
brief/gen/iso/mem-03.js.
"""
import json, pathlib, re, sys, textwrap
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, compare, figure, flow, iso, tw


UNIT = "l03"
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
REFPKG = HS + "/java.base/share/classes/java/lang/ref/package-info.java"
SOFT = HS + "/java.base/share/classes/java/lang/ref/SoftReference.java"
WHM = HS + "/java.base/share/classes/java/util/WeakHashMap.java"
CLEAN = HS + "/java.base/share/classes/java/lang/ref/Cleaner.java"
FENCE = HS + "/java.base/share/classes/java/lang/ref/Reference.java"

# ------------------------------------------------------------------ part 1 (the video is at this index)
S0 = """To free an object, remove the last path of references to it. You do not tell the garbage collector (GC) that you are done. It finds that out by itself, and it looks only for paths.

The GC starts at the roots. A root is a place where the running program holds a reference directly:

- a local variable of a method that runs now, on any thread
- a static field
- a reference in native code, such as a library in C.

From the roots, the GC follows each reference to an object, and then each reference in that object. It keeps each object that it finds. All other objects are garbage, and the GC uses their memory again.

`GcRootsDemo` asks the GC about four things:

```text
static field               kept
through the static field   kept
local variable             kept
ring of three              collected
```

The ring is three albums. Each album has a reference to the next one, so each has a reference to it. But no root leads to the ring, and the GC took all three. The GC does not count references. It asks one question: can a root reach this object?

When does this occur? When the heap needs room. That can be many times in a second in a service with much work, and not one time in an hour in a quiet one. So never make a plan that needs the time of a collection.

`System.gc()` is a request. Its documentation gives no guarantee, and the flag `-XX:+DisableExplicitGC` makes the JVM ignore it. The demos of this lesson use it. Do not use it in the code of a service.

Next action: run the box below, and then cut one more path."""
ISO0 = iso("mem-03", "roots")   # the scene is in brief/gen/iso/mem-03.js
FIG0 = figure("The collector keeps what a root can reach, and a ring with no root goes",
              "The boxes are objects, and the arrows are references. The desk and the noticeboard are roots.",
              ISO0["svg"], ISO0["phone"],
              "Each box of the ring has an arrow to it, and that does not help. `GcRootsDemo` gave this result in three runs, with G1 on JDK 25.0.5.",
              legend=ISO0["legend"])

# ------------------------------------------------------------------ part 2
S1 = """Use a reference object when you want to know an object, but not hold it. The package `java.lang.ref` has three kinds. Each one points at one object, and `get()` gives you that object while it is there.

An object is as safe as its strongest path from a root:

| The strongest path | When the GC clears it | `get()` after one GC |
|---|---|---|
| strong: a usual reference | never | the object |
| `SoftReference` | when memory is short | the object |
| `WeakReference` | at the next GC that finds it | `null` |
| `PhantomReference` | at the next GC that finds it | `null`, also before |

The last column is from `ReferenceLadderDemo`, with G1 on JDK 25. The demo puts an array behind each kind, asks for one GC, and looks again.

A phantom reference never gives you the object. It has one use: it tells you that the object is gone. For that, you give it a `ReferenceQueue`. When the GC clears a reference, it puts the reference object on that queue, and your code can take it:

```java
ReferenceQueue<byte[]> queue = new ReferenceQueue<>();
WeakReference<byte[]> weak = new WeakReference<>(new byte[1_000], queue);
System.gc();                              // a request, fine in a demo
Reference<?> gone = queue.remove(500);    // wait 500 ms at most: the same object as `weak`
```

```kotlin
val queue = ReferenceQueue<ByteArray>()
val weak = WeakReference(ByteArray(1_000), queue)
System.gc()                               // a request, fine in a demo
val gone = queue.remove(500)              // wait 500 ms at most: the same object as `weak`
```

In the demo, the weak and the phantom reference came to the queue. The soft one did not, because the heap had much room.

The table gives no time, and no collector promises one. With Shenandoah, a different collector, the same demo also cleared the soft reference.

Next action: cover the last column of the table, and say it for each line. Then run the box."""

# ------------------------------------------------------------------ part 3
S2 = """Do not build the cache of a service with soft references. Use a cache with a maximum size and a time limit for each entry.

A `SoftReference` sounds right for a cache: keep the object if there is room. Its documentation promises one thing only. The JVM clears all soft references before it throws an `OutOfMemoryError`. For all other cases, it names no time.

So make the memory short, and look. `SoftCacheDemo` has a heap of 64 MB. It keeps one photo of 40 MB behind a soft reference, and then it needs room for a second photo of 40 MB. This is the GC log on the test Mac, with G1 and JDK 25:

```text
beach photo cached: true
GC(5) Pause Full (G1 Compaction Pause) 42M->42M(64M) 1.493ms
GC(6) Pause Full (G1 Compaction Pause) 42M->1M(64M) 2.096ms
after decoding a 40 MB dog photo: beach photo cached: false
```

A full GC collects the complete heap while all threads stop. The first one kept the photo, and 42 MB stayed in use. There was no room. So G1 did a second full GC, and that one cleared the soft reference.

Now think of a service with a thousand photos in such a cache. Three bad things come together:

- The cache keeps the heap full, so the GC has much work all the time.
- It becomes empty at one moment, when memory is short.
- Then each request must decode its photo again, while the service is slow.

Also, you cannot see how much heap you need, because the cache takes all the room that there is.

A cache with a maximum size has none of these problems. You choose the size, and you give the heap room for it. The lesson on memory leaks builds one.

Next action: run the box below, and find the line where the photo goes."""
R2 = [("Before the second photo", 42, "42 MB", "butter"), ("After the first full GC", 42, "42 MB", "butter"), ("After the second full GC", 1, "1 MB", "butter")]
L2 = "Heap in use, with a limit of 64 MB. Before the second photo: 42 MB. After the first full GC: 42 MB, and the soft reference still holds its photo. After the second full GC: 1 MB."
FIG2 = figure("The soft reference holds its photo until the second full collection",
              "Heap in use. The limit is 64 MB, and the next photo needs 40 MB.",
              bars(R2, 64, L2, 1, ref=(64, "limit: 64 MB")), bars(R2, 64, L2, 1, wide=False, ref=(64, "limit: 64 MB")),
              "From the GC log of `SoftCacheDemo` with `-Xmx64m`: G1, JDK 25.0.5. The two steps were the same in three runs.")

# ------------------------------------------------------------------ part 4
S3 = """Use a weak reference to add data to an object that belongs to other code. Never use one for a cache: the next GC makes it empty.

`WeakHashMap` is a map with this idea. Its keys are weak, and its values are strong. When no other path leads to a key, the GC clears it. The next call of `size()`, `get()` or `put()` then removes the entry:

""" + pair("""Map<Photo, Preview> previews = new WeakHashMap<>();
previews.put(beach, new Preview(160));
beach = null;               // the photo is deleted: after a GC, the size is 0""", """val previews = WeakHashMap<Photo, Preview>()
previews[beach] = Preview(160)
beach = null                // the photo is deleted: after a GC, the size is 0""") + """

There is one trap. The value must not have a path to its own key. `WeakHashMapDemo` has two maps with one photo each:

```text
previews left:   0
thumbnails left: 1
```

A `Preview` has only a width. A `Thumbnail` has a field with its photo. So the map holds the thumbnail, and the thumbnail holds the key. The path from the root is strong, and the entry stays as long as the map.

A list of listeners has the same problem. A plugin registers to hear about each new thumbnail. If the list holds it strongly, a plugin that you removed stays in memory. With a `WeakReference` for each listener, it goes.

But then each owner must keep a reference to its listener. `WeakListenerDemo` registers three lambdas. After a GC, the held one was there, and the one that uses a local variable was gone. The third one uses no variable. The JVM makes one object for it and keeps it, so it stayed. Do not depend on that.

Next action: run the box below, and then find the path that keeps the entry."""
def panel(wrong):
    def draw(s, x, y):
        s.card(x + 90, y + 4, 140, 34, "WeakHashMap", "lilac")
        s.card(x + 6, y + 112, 120, 44, "Photo", "peach", sub="the key")
        s.card(x + 194, y + 112, 120, 44, "Thumbnail" if wrong else "Preview", "butter", sub="the value")
        s.line(x + 128, y + 42, x + 78, y + 106, "ln-b")
        s.line(x + 192, y + 42, x + 242, y + 106, "ln", True)
        s.text(x + 92, y + 74, "weak", "cap sm", "end")
        s.text(x + 228, y + 74, "strong", "cap sm", "start")
        if wrong:
            s.line(x + 190, y + 134, x + 132, y + 134, "ln", True)
            s.card(x + 45, y + 172, 230, 32, "strong path to the key", "acc")
        else:
            s.text(x + 160, y + 192, "no path to the key", "cap sm")
    return draw
L3 = "Two maps. On one side, the map holds a Preview strongly and its key, a Photo, weakly. The Preview has no path to the Photo, so the entry goes. On the other side, the value is a Thumbnail, and it has a strong reference to the Photo, so the entry stays."
FIG3 = figure("A value that refers to its key keeps the entry for ever",
              "Solid arrows are strong references. The dotted line is the weak reference to the key.",
              compare(L3, 210, ("After a GC: 0 entries", panel(False)), ("After a GC: 1 entry", panel(True))),
              compare(L3, 210, ("After a GC: 0 entries", panel(False)), ("After a GC: 1 entry", panel(True)), wide=False),
              "From `WeakHashMapDemo` on the test Mac: G1, JDK 25.0.5, three runs.")

# ------------------------------------------------------------------ part 5
S4 = """Free native memory in `close()`, and use a `Cleaner` only as the safety net. The action of the cleaner must not hold the object.

Some objects own a thing that the GC does not see, such as memory of a library in C. When the GC takes the Java object, that memory stays in use. Some code must give it back.

`finalize()` was the first tool for this. Do not use it: it is deprecated, and Java will remove it. It also keeps objects longer. In `FinalizerHeapDemo`, an object of 40 MB with a `finalize()` was still there after one GC, and went at the second. With a `Cleaner`, it went at the first.

You register an object with a `Cleaner`, and give it an action. When only phantom references lead to the object, the thread of the cleaner runs the action. Here are two buffers. One of them has a bug:

""" + pair(jv("CleanerDemo", "static class LambdaBuffer", "record Release") + "\n    }\n}", kt("CleanerDemo", "private class LambdaBuffer", "override fun run") + "\n    }\n}") + """

`CleanerDemo` forgets both buffers, and asks for 20 collections. On the test Mac:

```text
free B (the record holds the handle) on thread Cleaner-0
20 collections are done
the program ends
```

Buffer A never came. Its lambda reads the field `handle`, and that is `this.handle`. So the cleaner holds the lambda, the lambda holds the buffer, and the GC can never take it. The record holds only the text of the handle.

The demo also makes a buffer C just before the end. No GC occurred, so nothing freed it. That is why a cleaner is only the net:

- `close()` calls `cleanable.clean()`. This runs the action one time at most, so a second `close()` is safe.
- Your code uses try-with-resources in Java, or `use {}` in Kotlin.

Next action: run the box below. The lab then repairs the same bug."""
def chain(wrong):
    def draw(s, x, y):
        s.card(x + 100, y + 4, 120, 34, "Cleaner", "mint")
        s.card(x + 70, y + 70, 180, 34, "Action: the lambda" if wrong else "Action: the record", "sky")
        s.line(x + 160, y + 42, x + 160, y + 64, "ln", True)
        if wrong:
            s.card(x + 6, y + 142, 130, 44, "Buffer A", "acc", sub="never goes")
            s.line(x + 108, y + 108, x + 80, y + 136, "ln", True)
            s.line(x + 140, y + 164, x + 180, y + 164, "ln", True)
        else:
            s.card(x + 6, y + 142, 130, 44, "Buffer B", "butter", sub="can go")
            s.line(x + 212, y + 108, x + 240, y + 136, "ln", True)
        s.card(x + 184, y + 142, 130, 44, "Handle", "peach", sub="native memory")
    return draw
L4 = "Two chains of references. In the first, the cleaner holds the action, the lambda holds buffer A, and the buffer holds the handle, so the buffer never goes. In the second, the cleaner holds the action, and the record holds the handle only. Nothing leads to buffer B, so it can go."
FIG4 = figure("A lambda that reads a field holds the buffer, so its action never runs",
              "Each arrow is a strong reference. The cleaner is in a static field, so it is always reachable.",
              compare(L4, 192, ("The lambda reads this.handle", chain(True)), ("The record has the handle", chain(False))),
              compare(L4, 192, ("The lambda reads this.handle", chain(True)), ("The record has the handle", chain(False)), wide=False),
              "From `CleanerDemo` on the test Mac: after 20 collections, only the action of B had run. G1, JDK 25.0.5, three runs.")

# ------------------------------------------------------------------ the record
WK = lambda a, b: jv("UploadProgressDemo", a, b) + "\n}"
WKK = lambda a, b: kt("UploadProgressDemo", a, b) + "\n}"
L = {
 "id": "mem-03", "format": 2,
 "title": "Reachability: strong, soft, weak and phantom references",
 "minutes": 60,
 "goal": "By the end, you can find the path that keeps an object in memory. You can say when the GC clears each kind of reference, and choose one for listeners and for data on other objects. You can also write a `Cleaner` that runs.",
 "before": [{"id": "mem-01", "idea": "Objects are in the heap, and the references of local variables are in the stack of each thread."},
            {"id": "conc-11", "idea": "Each thread has its own map for its `ThreadLocal` values, and a pool thread keeps it from task to task."}],
 "warmup": {
  "q": "Three albums refer to each other in a ring: 1 to 2, 2 to 3, and 3 to 1. No variable and no field refers to any of them. The GC runs. What occurs?",
  "options": ["All three stay, because each one has a reference to it", "All three go", "The JVM throws an `OutOfMemoryError`", "Only the first one goes"],
  "answer": 1,
  "why": "`GcRootsDemo` printed `ring of three: collected`. The GC starts at the roots and follows references. No root leads to the ring, so the GC never sees it. The references in the ring do not count."
 },
 "sections": [
  {"h": "The GC keeps what a root can reach", "body": S0, "figure": FIG0,
   "refs": [{"title": "java.lang.ref: the definition of each kind of reachability (JDK 25)", "url": REFPKG, "kind": "docs"}],
   "try": {"title": "Cut one more path", "minutes": 4,
    "steps": ["Run the command of the box from the `labs` folder.",
              "Add the line `front = null;` directly before the loop with `System.gc()`. Write what you expect for the first two lines of the output.",
              "Run it again, and compare.",
              "Put the file back."],
    "code": demo("GcRootsDemo"),
    "expect": "On the test Mac: `kept`, `kept`, `kept`, `collected`. With `front = null;`, the first two lines also say `collected`: the static field was the only path to both albums."}},
  {"h": "Strong, soft, weak and phantom", "body": S1,
   "no_figure": "The part gives four kinds with the same two properties (when the GC clears it, and what get() gives), so it has a table.",
   "refs": [{"title": "java.lang.ref: the definition of each kind of reachability (JDK 25)", "url": REFPKG, "kind": "docs"}],
   "try": {"title": "One array behind each kind", "minutes": 3,
    "steps": ["Read `ReferenceLadderDemo`. Write which references still give an array after the GC.",
              "Write which references come to the queue.",
              "Run the command of the box, and compare."],
    "code": demo("ReferenceLadderDemo"),
    "expect": "Before the GC: soft `true`, weak `true`, and `phantom.get()` is `null`. After it: soft `true`, weak `false`. The queue gets the `WeakReference` and the `PhantomReference`. The strong array is still there. The result was the same in three runs."}},
  {"h": "Soft references make a bad cache", "body": S2, "figure": FIG2,
   "refs": [{"title": "SoftReference (JDK 25, source with its documentation)", "url": SOFT, "kind": "docs"}],
   "try": {"title": "Make the memory short", "minutes": 4,
    "steps": ["Read `SoftCacheDemo`. Write if the second photo fits.",
              "Run the command of the box. The demo starts a second JVM with `-Xmx64m -Xlog:gc`.",
              "Find the two lines with `Pause Full`, and read the numbers before and after each arrow."],
    "code": demo("SoftCacheDemo"),
    "expect": "No `OutOfMemoryError`. The first `Pause Full` shows `42M->42M(64M)`, and the second `42M->1M(64M)`. The last line says `beach photo cached: false`. The two pauses took 1.5 to 2.5 ms on the test Mac."}},
  {"h": "Weak references, and the trap of WeakHashMap", "body": S3, "figure": FIG3,
   "refs": [{"title": "WeakHashMap (JDK 25, source with its documentation)", "url": WHM, "kind": "docs"}],
   "try": {"title": "Two maps, one entry each", "minutes": 4,
    "steps": ["Read `WeakHashMapDemo`. Write the two numbers that you expect.",
              "Run the command of the box, and compare.",
              "Change `Thumbnail` to hold the name: `record Thumbnail(String source, int width)`, and `new Thumbnail(dog.name(), 160)`. Run again.",
              "Put the file back."],
    "code": demo("WeakHashMapDemo"),
    "expect": "`previews left: 0` and `thumbnails left: 1`, the same in three runs. After the change, the second number is 0: the thumbnail has the text of the name, and no path to the photo."}},
  {"h": "Clean up after an object: close() and Cleaner", "body": S4, "figure": FIG4,
   "refs": [{"title": "Cleaner (JDK 25, source with its documentation)", "url": CLEAN, "kind": "docs"}],
   "try": {"title": "Which action runs?", "minutes": 4,
    "steps": ["Read `CleanerDemo`. Write which of A, B and C you expect in the output.",
              "Run the command of the box, and compare.",
              "Change the lambda: `String h = handle; CLEANER.register(this, () -> free(h));`. Run again.",
              "Put the file back. Then run `FinalizerDemo`, to see a JVM with no finalizers."],
    "code": demo("CleanerDemo"),
    "expect": "Only B at first. After the change, A also comes: the lambda holds a local variable, and not `this`. C never comes. `FinalizerDemo` prints `finalized 1000 of 1000`, and then `finalized 0 of 1000` with the flag `--finalization=disabled`. Run your tests with this flag to find old finalizers."}}
 ],
 "analogy": "Picture the warehouse at night. A cleaning crew takes the boxes that nobody needs. The crew does not ask the workers, because each worker says: \"I need all of them.\"\n\nThe crew starts at the desks of the workers, and at the noticeboard at the door. It follows each note with a shelf number to a box. It reads the notes in that box, and goes on. Each box that it finds stays. All others go, also three boxes that have notes to each other.\n\nThe picture breaks in one place. A real crew comes each night at the same time. The GC comes when the heap needs room, and you do not know when that is.",
 "in_your_world": "You meet this when the memory of a service grows each day. The objects are not lost. Some root still reaches them: a static map, a list of listeners, or a `ThreadLocal` on a pool thread. A heap dump shows you the path from the root, and the lesson on memory leaks does that step.\n\nYou also meet it in libraries. Netty, database drivers and image decoders have native memory, and they ask you to call `close()` or `release()`.",
 "mistake": "The usual mistake is a cleaner with a lambda that reads a field: `CLEANER.register(this, () -> free(handle))`. It looks right, and no test fails, because most code calls `close()`. The net is broken, and you see it only when native memory is full.\n\nThe fix is a small type for the action, and you give it only the handle. In Java, use a `record` or a static nested class. In Kotlin, use a nested class.",
 "compare": {
  "title": "Who holds the outer object",
  "java": {"title": "NativeThumbnail.java", "src": "class NativeThumbnail {\n    private final long handle = allocate();\n\n    // a class in a class is inner: it holds NativeThumbnail.this\n    class Wrong implements Runnable {\n        public void run() { free(handle); }\n    }\n\n    // write static: it holds only its own fields\n    static class Right implements Runnable {\n        private final long handle;\n        Right(long handle) { this.handle = handle; }\n        public void run() { free(handle); }\n    }\n}"},
  "kotlin": {"title": "NativeThumbnail.kt", "src": "class NativeThumbnail {\n    private val handle: Long = allocate()\n\n    // you must write inner: it holds this@NativeThumbnail\n    inner class Wrong : Runnable {\n        override fun run() = free(handle)\n    }\n\n    // a class in a class is nested: it holds only its own fields\n    class Right(private val handle: Long) : Runnable {\n        override fun run() = free(handle)\n    }\n}"},
  "note": "The defaults are opposite. In Java, a class in a class holds the outer object, until you write `static`. In Kotlin, it does not, until you write `inner`. So the bug is easier to make in Java.\n\nLambdas are the same in the two languages: a lambda that reads a field or a property holds `this`.\n\nRun the two forms in `CleanerDemo` and `CleanerDemoKt`: each of them frees only buffer B."
 },
 "worked": {
  "title": "Find why a WeakHashMap does not become empty",
  "steps": [
   {"say": "The photo site shows the progress of each upload. The progress is in a `WeakHashMap` with the upload as the key, so finished uploads must go by themselves. Each entry also has a callback that tells the owner. `UploadProgressDemo` adds 1,000 finished uploads. After five collections, all 1,000 are still there.",
    "code": WK("static void trackWrong", "HOLDS_KEY.put"), "lang": "java", "alt_code": WKK("private fun trackWrong", "HOLDS_KEY["), "alt_lang": "kotlin"},
   {"say": "Start at the root, and write each reference. The static field holds the map, and the map holds each value. The value holds the callback. The callback is a lambda that uses `upload`, so it holds the key.",
    "code": "static HOLDS_KEY -> WeakHashMap -> Progress -> onDone (a lambda) -> upload = the key", "lang": "text"},
   {"say": "Cut the path at the lambda. The callback needs only the name of the owner. Read the name before you make the lambda.",
    "code": WK("static void trackRight", "HOLDS_NAME.put"), "lang": "java", "alt_code": WKK("private fun trackRight", "HOLDS_NAME["), "alt_lang": "kotlin"},
   {"say": "Run the demo. On the test Mac, the map with the first form has 1,000 entries left, and the map with the second form has 0. The method is the same for each leak: find the path from a root, and cut it.",
    "code": run("UploadProgressDemo"), "lang": "bash"}
  ]
 },
 "lab": {
  "title": "A cleaner that runs, and a list that forgets",
  "minutes": 15,
  "files": ["labs/memory/src/main/java/workbench/memory/l03/NativeBuffer.java", "labs/memory/src/main/java/workbench/memory/l03/WeakListenerRegistry.java", "labs/memory/src/main/java/workbench/memory/l03/NativeMemory.java"],
  "run": "./gradlew :memory:test --tests 'workbench.memory.l03.*'",
  "steps": [
   "Run the tests from the `labs` folder. Four of seven fail. Read `NativeMemory`, which takes the place of a library in C, and do not change it.",
   "In `NativeBuffer`, keep the `Cleanable` that `register` returns. Call its `clean()` in `close()`.",
   "Replace the lambda with a record or a static class that has only the `NativeMemory` and the handle.",
   "In `WeakListenerRegistry`, keep a `WeakReference<L>` for each listener. `size()` and `fire()` first remove the empty ones.",
   "Run the tests again, until all seven pass."
  ],
  "hints": [
   "In the lambda, `memory` and `handle` are fields: `this.memory` and `this.handle`.",
   "`list.removeIf(ref -> ref.get() == null)` removes the empty references.",
   "In `fire()`, put the result of `ref.get()` in a local variable, and check it for `null`. The variable is a strong reference, so the listener stays during the call."
  ],
  "done_when": "All 7 tests in `ReachabilityTest` pass."
 },
 "drill": {
  "title": "Write a temporary file with a cleaner from memory",
  "minutes": 5,
  "prompt": "Close this page. Write a class `TempPreview` that makes a temporary file. `close()` deletes the file, and a second `close()` does nothing. If nobody calls `close()`, a `Cleaner` deletes it. What does your action hold?",
  "answer": {"lang": "java", "src": "final class TempPreview implements AutoCloseable {\n    private static final Cleaner CLEANER = Cleaner.create();\n    private final Path file;\n    private final Cleaner.Cleanable cleanable;\n\n    TempPreview() throws IOException {\n        file = Files.createTempFile(\"preview-\", \".jpg\");\n        cleanable = CLEANER.register(this, new Delete(file));   // the path, and not `this`\n    }\n\n    private record Delete(Path file) implements Runnable {\n        public void run() {\n            try { Files.deleteIfExists(file); } catch (IOException ignored) { }\n        }\n    }\n\n    @Override public void close() { cleanable.clean(); }        // one time at most\n}",
   "alt": {"lang": "kotlin", "src": "class TempPreview : AutoCloseable {\n    private val file: Path = Files.createTempFile(\"preview-\", \".jpg\")\n    private val cleanable = CLEANER.register(this, Delete(file))   // the path, and not `this`\n\n    private class Delete(private val file: Path) : Runnable {        // nested, and not inner\n        override fun run() {\n            try { Files.deleteIfExists(file) } catch (ignored: IOException) { }\n        }\n    }\n\n    override fun close() = cleanable.clean()                          // one time at most\n\n    companion object { private val CLEANER: Cleaner = Cleaner.create() }\n}"}}
 },
 "recap": [
  "The GC keeps each object that a root can reach: from local variables, static fields and native code. It does not count references.",
  "A soft reference goes when memory is short, and a weak one at the next GC that finds it. A phantom one only tells you that the object is gone.",
  "Soft references keep the heap full, and then let all objects go at one moment. For a cache, use a maximum size.",
  "Weak references add data to objects of other code. A value of a `WeakHashMap` must not have a path to its key.",
  "Free native memory in `close()`. A `Cleaner` is the safety net, and its action must not hold the object."
 ],
 "quiz": [
  {"q": "A `WeakHashMap<Album, AlbumView>` grows all day, also after the albums are deleted. `AlbumView` has a field `Album album` for the log. What is the cause?",
   "options": ["The map removes entries only after `System.gc()`", "Each value has a strong path to its own key", "`Album` has no `equals` and no `hashCode`", "The map needs a `ReferenceQueue` from you to remove entries"], "answer": 1,
   "why": "The map holds its values strongly. The view holds the album, so a strong path leads from the map to the key, and the GC never clears it. Each usual GC clears weak keys, and the map has its own queue."},
  {"q": "You need a cache for watermark pictures. After a miss, the service reads the picture from disk. Which choice fits?",
   "options": ["`Map<String, WeakReference<Picture>>`", "`Map<String, SoftReference<Picture>>`", "`Map<String, PhantomReference<Picture>>`", "A cache with a maximum size and a time limit"], "answer": 3,
   "why": "You decide the size, so you know how much heap it needs. Weak references are empty after the next GC. Soft references keep the heap full, and go at one moment when memory is short. A phantom reference never gives you the picture."},
  {"q": "A class calls `CLEANER.register(this, () -> codec.release(pointer))`. `codec` and `pointer` are fields. One part of the code forgets `close()`. What occurs to the native memory?",
   "options": ["It stays in use: the lambda holds `this`, so the action never runs", "The cleaner frees it at the next GC", "The cleaner frees it when the JVM ends", "The JVM throws an exception"], "answer": 0,
   "why": "The lambda reads `this.codec` and `this.pointer`, so it holds the object, and the cleaner holds the lambda. The object stays reachable. In `CleanerDemo`, buffer A has this bug, and its action did not run in 20 collections."},
  {"q": "You want to know if a library in your program still needs `finalize()`. What do you do first?",
   "options": ["Look for the word `Finalizer` in the log", "Call `System.runFinalization()` after each request", "Run the tests with `--finalization=disabled`", "Run the tests with `-XX:+DisableExplicitGC`"], "answer": 2,
   "why": "With this flag, the JVM calls no finalizer. `FinalizerDemo` then printed `finalized 0 of 1000`. If your tests pass, they do not need one. The last flag only makes the JVM ignore `System.gc()`."},
  {"q": "A task on a pool with one thread stores an array of 1 MB in a `ThreadLocal`, and does not call `remove()`. The task ends. What keeps the array in memory?",
   "options": ["Nothing: the next GC takes it", "The map of the pool thread, and the thread is alive", "The queue of the pool", "The stack frame of the task"], "answer": 1,
   "why": "Each thread has its own map for `ThreadLocal` values. The pool thread is alive, so the GC can reach its map, and the map holds the array. The frame of the task is gone. Call `remove()` in a `finally` block.",
   "from": "conc-11"}
 ],
 "flashcards": [
  {"front": "What does the GC keep?", "back": "Each object that it can reach from a root by a path of references."},
  {"front": "Name three kinds of GC root.", "back": "Local variables of running methods, static fields, and references in native code."},
  {"front": "When does the GC clear a weak reference?", "back": "At the next GC that finds no stronger path to the object."},
  {"front": "What does the JVM promise for soft references?", "back": "It clears all of them before it throws an `OutOfMemoryError`. It promises no other time."},
  {"front": "When does a `WeakHashMap` entry never go?", "back": "When its value has a strong path to its own key."},
  {"front": "What must a cleaning action not hold?", "back": "The object that it cleans. Use a record or a static class that has only the handle."}
 ],
 "terms": [
  {"term": "GC root", "plain": "A place where the program holds a reference directly: a local variable, a static field, or native code."},
  {"term": "Reachable", "plain": "A path of references leads from a root to the object."},
  {"term": "SoftReference", "plain": "A reference that the GC clears when memory is short."},
  {"term": "WeakReference", "plain": "A reference that the GC clears when no stronger path leads to the object."},
  {"term": "PhantomReference", "plain": "A reference that never gives the object, and tells you when it is gone."},
  {"term": "ReferenceQueue", "plain": "The queue where the GC puts a reference object after it cleared it."},
  {"term": "Cleaner", "plain": "A thread that runs your action after the object is gone, or when you call `clean()`."},
  {"term": "Finalizer", "plain": "The old `finalize()` method. It is deprecated, and Java will remove it."}
 ],
 "explain_back": {
  "prompt": "A person on your team says: \"I set the variable to null, so the photo is gone.\" Explain what the GC does, and what you look at to know if the photo can go.",
  "answer": "The variable was one path to the photo, and there can be others. The GC starts at the roots: the local variables of all threads, the static fields and native code. It keeps each object that it can reach from there. So I look for all paths from a root: a static map, a list of listeners, a lambda that uses the photo, a ThreadLocal on a pool thread. When the last path is gone, the photo can go. It goes at a later GC, and I do not know when, so native memory needs a call of close()."
 },
 "deeper": {
  "minutes": 5,
  "body": "The JVM can see an object as unreachable earlier than you think, also while one of its methods runs. After the last use of `this` in a method, the compiled code needs the object no more. If the method still uses a native handle that it read before, the cleaner can free this handle too early.\n\nThe method `Reference.reachabilityFence(x)` keeps `x` reachable until that line:\n\n```java\nint decode(byte[] input) {\n    try {\n        return Decoder.decode(handle, input);      // a native call with the handle\n    } finally {\n        Reference.reachabilityFence(this);         // `this` is reachable until here\n    }\n}\n```\n\n```kotlin\nfun decode(input: ByteArray): Int {\n    try {\n        return Decoder.decode(handle, input)       // a native call with the handle\n    } finally {\n        Reference.reachabilityFence(this)          // `this` is reachable until here\n    }\n}\n```\n\nNot measured on the test Mac. Source: the documentation of `Reference.reachabilityFence`. The tests of the lab use the same method to keep a listener reachable until the last check.\n\nOne more fact from `FinalizerHeapDemo`: its `finalize()` adds 1 to a counter. With an empty `finalize()`, the object went at the first GC. The JVM ignores an empty one.\n\nA `Cleaner` has its own thread. So make one for your library, in a static field, and not one for each object."
 },
 "sources": [
  {"title": "java.lang.ref: the definition of each kind of reachability (JDK 25)", "url": REFPKG},
  {"title": "SoftReference (JDK 25, source with its documentation)", "url": SOFT},
  {"title": "WeakHashMap (JDK 25, source with its documentation)", "url": WHM},
  {"title": "Cleaner (JDK 25, source with its documentation)", "url": CLEAN},
  {"title": "Reference.reachabilityFence (JDK 25, source with its documentation)", "url": FENCE}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/mem03_stage.py)
from mem03_stage import STAGE
L["stage"] = STAGE
save(L, 5.2)
