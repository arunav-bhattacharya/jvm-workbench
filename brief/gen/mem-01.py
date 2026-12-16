"""Lesson mem-01, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/mem-01.py

Each number in this lesson comes from a run of a lab demo on the test Mac (Apple M2 Max, 12 cores, 32 GB, macOS 27.0.1,
OpenJDK 25.0.5, G1, Kotlin 2.4.21, JOL 0.17). The default of the flag UseCompactObjectHeaders in JDK 24, 26 and 27 comes
from the source code of each JDK. The runs, the sources and the choice of each figure are in brief/retrofit/mem-01.md.
"""
import json, pathlib, re, sys, textwrap
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, figure, iso, tw


UNIT = "l01"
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

MAN = "https://raw.githubusercontent.com/openjdk/jdk/jdk-25-ga/src/java.base/share/man/java.md"
MARK = "https://raw.githubusercontent.com/openjdk/jdk/jdk-25-ga/src/hotspot/share/oops/markWord.hpp"
G = "https://raw.githubusercontent.com/openjdk/jdk/{}/src/hotspot/share/runtime/globals.hpp"
G25, G27 = G.format("jdk-25-ga"), G.format("jdk-27-ga")

def strip(s, x, y, unit, rows, h=32):
    """An object as rows of 8 bytes. rows: [(label, bytes, hue), ...] for each row. unit: the width of one byte."""
    for r, cells in enumerate(rows):
        cx = x
        assert sum(c[1] for c in cells) == 8, cells
        for name, n, hue in cells:
            s.card(cx, y + r * (h + 4), n * unit - 4, h, name, hue, "lbl sm" if unit < 40 else "lbl")
            cx += n * unit

# ------------------------------------------------------------------ part 1
S0 = """`-Xmx` limits the heap, and the heap is only one part of the memory of a program. So give the process more memory than the value of `-Xmx`.

The example of this lesson is a photo site. When a person uploads a photo, a service makes a small preview of it, a thumbnail, and keeps it in memory. The JVM (Java Virtual Machine, the program that runs your compiled code) uses these areas:

| Area | What is in it |
|---|---|
| Heap | each object that you make with `new` |
| Direct memory | the bytes of `ByteBuffer.allocateDirect` and of `Arena.allocate` |
| GC records | the notes of the garbage collector about the heap |
| Class archive | classes of the JDK, ready to use, from a file |
| Compiled code | machine code from the JIT compilers |
| Thread stacks | the local variables and the open calls of each thread |
| Metaspace | the description of each class that your program loaded |

The garbage collector (GC) is the part of the JVM that finds objects with no use, and takes their memory back. A local variable does not hold an object. It holds a reference: the place of the object on the heap.

`ProcessMemoryDemo` starts a JVM with `-Xmx256m` and the G1 collector. It makes 100 MB of arrays, 50 more threads and a direct buffer of 64 MB. Then it prints the account of the JVM itself: Native Memory Tracking (NMT). On the test Mac (Apple M2 Max, 32 GB, macOS 27.0.1, OpenJDK 25.0.5), the process took 417 MB from the operating system. The heap was 256 MB of that.

Two areas have a size that can surprise you:

- A platform thread reserves a stack of 2 MB on this Mac, and 1 MB on Linux x64. It takes only the pages that it uses. The stacks of all threads took 4.5 MB together.
- Metaspace has no limit by default. A program that loads more and more classes makes it larger and larger.

A virtual thread is different. While it waits, its stack is in objects on the heap.

Next action: run the box below, and find the direct buffer in the list."""
R0 = [("Heap", 256, "256.0 MB", "lilac"), ("Direct buffer", 64, "64.0 MB", "stone"), ("GC records", 58, "58.0 MB", "stone"), ("Class archive", 13.6, "13.6 MB", "stone"),
      ("Compiled code", 8, "8.0 MB", "stone"), ("Thread stacks", 4.5, "4.5 MB", "stone")]
L0 = "Memory of one JVM process with -Xmx256m. Heap 256 MB, direct buffer 64 MB, GC records 58 MB, class archive 13.6 MB, compiled code 8 MB, thread stacks 4.5 MB. The total was 417 MB."
FIG0 = figure("`-Xmx256m` limits only the first bar, and 161 of the 417 MB are outside it",
              "Memory that the process took from the operating system, for the six largest areas.",
              bars(R0, 256, L0, 0), bars(R0, 256, L0, 0, wide=False),
              "From `ProcessMemoryDemo` on the test Mac: JDK 25.0.5, G1, `-Xmx256m`. In three runs, the total was 416.9 to 418.1 MB. The areas that are not here took 13 MB together.")

# ------------------------------------------------------------------ part 2 (the video is at this index)
S1 = """Take 12 bytes for the header, add the fields, and round up to a multiple of 8: that is the size of an object. `new Object()` has no field, and it takes 16 bytes.

Each object starts with a header of two parts:

- The mark word, 8 bytes. It holds the identity hash code, the number of collections that the object survived (its age), and the lock bits of `synchronized`.
- The class pointer, 4 bytes. It points to the description of the class in metaspace.

Then come the fields. A reference takes 4 bytes here, and part 3 shows why. An `Integer` is 12 + 4 = 16 bytes. A `Long` is 12 + 8 = 20 bytes, and that becomes 24.

A thumbnail has six fields:

""" + pair(jv("LayoutDemo", "boolean cached;", "byte[] pixels;"), kt("LayoutDemo", "var cached", "var pixels")) + """

The sum of the fields is 22 bytes. With the header it is 34, and the next multiple of 8 is 40. JOL (Java Object Layout) is a small tool of OpenJDK that shows the real places. On the test Mac, with JDK 25 and the default flags, it printed `Instance size: 40 bytes`, for Java and for Kotlin.

Look at `width` in the figure. It is the fifth field of the code, and the first one in memory. A `long` must start at a multiple of 8, so `createdAtMillis` does not fit at byte 12. The JVM puts the `int` there, and wastes nothing. Your code does not see the order.

The gaps are room for later. In the lab, a subclass adds a `String` and a `short`, and its size stays at 40 bytes.

So count the objects, and not the data:

- The string `"jpg"` is two objects: a `String` of 24 bytes, and a `byte[]` of 24 bytes.
- An `ArrayList<Integer>` with the numbers 0 to 999 took 20,976 bytes. An `int[1000]` took 4,016.

Next action: write your sizes for `Thumbnail`, `Integer` and `Long`, and then run the box."""
W1 = [[("mark word", 8, "stone")], [("class pointer", 4, "stone"), ("width", 4, "acc")], [("createdAtMillis", 8, "lilac")],
      [("cached", 1, "lilac"), ("format", 1, "lilac"), ("gap", 2, "ghost"), ("name", 4, "lilac")], [("pixels", 4, "lilac"), ("gap", 4, "ghost")]]
PH1 = [("0", "mark word", "8 bytes", "stone"), ("8", "class pointer", "4 bytes", "stone"), ("12", "width", "4 bytes", "acc"), ("16", "createdAtMillis", "8 bytes", "lilac"), ("24", "cached, format", "1 + 1 bytes", "lilac"),
       ("26", "gap", "2 bytes", "ghost"), ("28", "name", "4 bytes", "lilac"), ("32", "pixels", "4 bytes", "lilac"), ("36", "gap", "4 bytes", "ghost")]
L1 = ("The 40 bytes of a Thumbnail, in rows of 8 bytes. Byte 0: mark word, 8 bytes. Byte 8: class pointer, 4 bytes. Byte 12: width, 4 bytes. Byte 16: createdAtMillis, 8 bytes. "
      "Byte 24: cached and format, 1 byte each. Byte 26: a gap of 2. Byte 28: name, 4 bytes. Byte 32: pixels, 4 bytes. Byte 36: a gap of 4.")
def anatomy(wide):
    if wide:
        s = Svg(700, 190, L1)
        for r in range(5):
            s.text(50, 4 + r * 36 + 21, f"byte {r * 8}", "cap sm")
        strip(s, 94, 4, 70, W1)
        return s.svg()
    s = Svg(340, 9 * 36 + 4, L1)
    for i, (at, name, n, hue) in enumerate(PH1):
        y = 2 + i * 36
        s.text(34, y + 20, f"byte {at}", "cap sm")
        s.card(68, y, 172, 30, name, hue)
        s.text(292, y + 20, n, "cap sm")
    return s.svg()
FIG1 = figure("The JVM puts `width` directly after the header, and the object ends at byte 40",
              "One `Thumbnail` in memory. The stone boxes are the header.",
              anatomy(True), anatomy(False),
              "From the output of JOL 0.17 in `LayoutDemo` on the test Mac: JDK 25.0.5, default flags.")

# ------------------------------------------------------------------ part 3
S2 = """Keep the largest heap under 32 GB, or your references double in size. From `-Xmx32g`, each reference takes 8 bytes and not 4.

The address of a thing in a 64-bit program has 8 bytes. Why can a reference be 4 bytes? Each object starts at a multiple of 8, so the last three bits of its address are always zero. The JVM does not store them. It stores a number of 32 bits, and multiplies it by 8 when it uses the reference.

A number of 32 bits can count about 4 billion places. Each place has 8 bytes, and that gives 32 GB.

The name of this is compressed oops. An oop is an "ordinary object pointer": the word of the JVM for a reference.

Run `LayoutDemo` with a different largest heap, and the JVM makes the decision for you. The JVM does not take the full heap at the start, so `-Xmx40g` also works on a Mac with 32 GB. On the test Mac, with JDK 25:

| Object | `-Xmx31g` | `-Xmx32g` and `-Xmx40g` |
|---|---|---|
| `Thumbnail` | 40 | 48 |
| `String`, with no array | 24 | 32 |
| `"jpg"`, with its array | 48 | 56 |

The figure shows the same step for 1,000 numbers. The list became 24% larger. The array of `int` has no references, so it did not change.

This makes a heap of 40 GB a bad purchase. From `-Xmx31g` to `-Xmx40g` you get 29% more heap, and a list like this one takes 24% more of it.

One flag moves the limit: `-XX:ObjectAlignmentInBytes=16`. The places are then 16 bytes, so the same 32 bits reach 64 GB. But each object is now a multiple of 16: the thumbnail was 48 bytes again, and a `Long` was 32. Two JVMs with 31 GB each are usually the better plan.

The class pointer stays at 4 bytes in all these runs. It points into a different space, with its own short numbers.

Next action: run the box below, and compare the last line of the two runs."""
R2 = [("Integer list, -Xmx31g", 20976, "20,976 bytes", "lilac"), ("Integer list, -Xmx32g", 25920, "25,920 bytes", "lilac"),
      ("int[1000], -Xmx31g", 4016, "4,016 bytes", "stone"), ("int[1000], -Xmx32g", 4016, "4,016 bytes", "stone")]
L2 = "The size of 1,000 numbers. An ArrayList of Integer takes 20,976 bytes with -Xmx31g and 25,920 bytes with -Xmx32g. An int array takes 4,016 bytes with each of them."
FIG2 = figure("One more GB of largest heap makes the same list 24% larger",
              "The numbers 0 to 999 in a list of `Integer` and in an `int[]`, with two values of `-Xmx`.",
              bars(R2, 25920, L2, 1), bars(R2, 25920, L2, 1, wide=False),
              "From `LayoutDemo` on the test Mac: JDK 25.0.5, G1. `-Xmx40g` and `-XX:-UseCompressedOops` gave the same numbers as `-Xmx32g`.")

# ------------------------------------------------------------------ part 4
S3 = f"""On JDK 25, add `-XX:+UseCompactObjectHeaders`, and measure your program again. The header becomes 8 bytes, and a program with many small objects uses less heap.

The class pointer does not go away. It moves into the mark word, and takes 22 bits there. The flag has a different status in each version:

| JDK | Compact object headers |
|---|---|
| 21 | no such flag: the JVM stops with `Unrecognized VM option 'UseCompactObjectHeaders'` |
| 24 | experimental: it also needs `-XX:+UnlockExperimentalVMOptions` |
| 25 and 26 | a product flag, off by default |
| 27 | on by default |

The rows 21 and 25 are from runs on the test Mac. The rows 24, 26 and 27 are not measured on the test Mac. Source: the default of the flag in the source code of each JDK.

How much do you save? The manual of JDK 25 says 4 bytes for each object, on average. One object never saves 4. It saves 8 or nothing, because its size is a multiple of 8. `LayoutDemo` printed these sizes:

| Object | Default | With the flag |
|---|---|---|
| `Object` | 16 | 8 |
| `Thumbnail` | 40 | 32 |
| `Long` | 24 | 16 |
| `Integer` | 16 | 16 |
| `String`, with no array | 24 | 24 |

The list of 1,000 `Integer` objects stayed at 20,976 bytes. The map with a million entries at the end of this lesson became 17% smaller. So the gain comes from the number of small objects, and not from the size of the heap. A large array saves 8 bytes at most.

Can it break your code? Java and Kotlin code does not see the header. A library that reads fields at fixed places with `sun.misc.Unsafe` can break. The first field of a `Thumbnail` was at byte 12, and now it is at byte 8. Run the tests of such libraries with the flag.

Next action: run the box below, and find the object that does not change."""
L3 = ("Two objects with two headers. With the default header, a Long has the mark word, the class pointer, a gap of 4 bytes and its value: 24 bytes. An Integer has the mark word, the class pointer and its value: 16 bytes. "
      "With the compact header, a Long has the header and its value: 16 bytes. An Integer has the header, its value and a gap of 4 bytes: 16 bytes.")
def versions(wide):
    A = ("Default header", [("Long: 24 bytes", [[("mark word", 8, "stone")], [("class", 4, "stone"), ("gap", 4, "ghost")], [("value", 8, "lilac")]]),
                            ("Integer: 16 bytes", [[("mark word", 8, "stone")], [("class", 4, "stone"), ("value", 4, "lilac")]])])
    B = ("Compact header", [("Long: 16 bytes", [[("mark word with class", 8, "acc")], [("value", 8, "lilac")]]),
                            ("Integer: 16 bytes", [[("mark word with class", 8, "stone")], [("value", 4, "lilac"), ("gap", 4, "ghost")]])])
    s = Svg(700, 262, L3) if wide else Svg(340, 502, L3)
    unit = 36 if wide else 38
    for i, (head, objs) in enumerate((A, B)):
        x, y0 = (30 + i * 352, 0) if wide else (18, i * 276)
        mid = x + 4 * unit - 2
        s.text(mid, y0 + 18, head, "lbl")
        s.text(mid, y0 + 44, objs[0][0], "cap sm")
        strip(s, x, y0 + 52, unit, objs[0][1])
        y1 = y0 + 186 if wide or i == 0 else y0 + 150      # on the phone, no empty row after the shorter object
        s.text(mid, y1 - 8, objs[1][0], "cap sm")
        strip(s, x, y1, unit, objs[1][1])
    return s.svg()
FIG3 = figure("The compact header makes a `Long` 8 bytes smaller, and an `Integer` keeps its size",
              "Two objects in rows of 8 bytes, with the default header and with the compact header.",
              versions(True), versions(False),
              "The sizes are from `LayoutDemo` on the test Mac: JDK 25.0.5, with the default flags and with compact headers.")

# ------------------------------------------------------------------ the record
W_OUT = """String keys   4,000,002 objects  144,388,672 bytes  144.4 per entry
UUID keys     3,000,002 objects   96,388,672 bytes   96.4 per entry"""
L = {
 "id": "mem-01", "format": 2,
 "title": "Where objects live: heap, stacks, metaspace and object headers",
 "minutes": 55,
 "goal": "By the end, you can name the memory areas of a JVM process, and calculate the size of an object from its fields. You can also say what a heap of 32 GB and the compact headers of JDK 25 change.",
 "before": [{"id": "vt-02", "idea": "When a virtual thread waits, its stack is in objects on the heap. The stack of a platform thread is outside the heap."},
            {"id": "conc-03", "idea": "`synchronized` locks an object, so each object needs a place for the state of its lock."}],
 "warmup": {
  "q": "On a 64-bit JDK 25 with default flags, how many bytes of heap does one `Long` object take?",
  "options": ["8 bytes", "24 bytes", "16 bytes", "32 bytes"],
  "answer": 1,
  "why": "`LayoutDemo` printed `Long 24`. The value has 8 bytes, and the header of each object has 12. The sum is 20, and an object has a multiple of 8 bytes. An `Integer` takes 16: its 4 bytes fit directly after the header."
 },
 "sections": [
  {"h": "The areas of a JVM process: heap, stacks and metaspace", "body": S0, "figure": FIG0,
   "refs": [{"title": "The java command, JDK 25 (source of the manual): -Xss and -Xmx", "url": MAN, "kind": "docs"}],
   "try": {"title": "Where is the direct buffer?", "minutes": 4,
    "steps": ["Run the command of the box from the `labs` folder. Compare the line `Total` with 256 MB.",
              "Find the 64 MB of the direct buffer. Write the name of its area.",
              f"Run `{run('MemoryAreasDemo')}`. Look for the same 64 MB in its pools.",
              "In that output, compare the largest heap with the memory of your computer."],
    "code": demo("ProcessMemoryDemo"),
    "expect": "On the test Mac: `Total` 417.0 MB, `Java Heap` 256.0 MB, and the buffer is in `Other`, 64.0 MB. In `MemoryAreasDemo`, the buffer is in no heap pool, only in the line `direct buffers: 1, 64 MB, outside the heap`. The largest heap was 8,192 MB, a quarter of 32 GB. Your numbers can be different."}},
  {"h": "The size of an object: header, fields and gaps", "body": S1, "figure": FIG1,
   "refs": [{"title": "JOL (Java Object Layout) on GitHub", "url": "https://github.com/openjdk/jol", "kind": "docs"}],
   "try": {"title": "Read the layout of a thumbnail", "minutes": 5,
    "steps": ["Write your sizes for `Thumbnail`, `Integer`, `Long`, and the string `\"jpg\"` with its array.",
              "Run the command of the box. JOL prints two warnings first, and JDK 25 prints four about `sun.misc.Unsafe`.",
              "Find the two gaps in the list of the fields.",
              "Read the last line. The JVM counted these bytes itself, with no help from JOL."],
    "code": demo("LayoutDemo"),
    "expect": "`Instance size: 40 bytes`, with a gap of 2 bytes and a gap of 4. Then `Object 16, Integer 16, Long 24, String shell 24 bytes`, and 48 bytes for `\"jpg\"`. The last line is `10,000 Thumbnails allocated 400,000 bytes: 40 per object in this JVM`."}},
  {"h": "References of 4 bytes, up to a heap of 32 GB", "body": S2, "figure": FIG2,
   "refs": [{"title": "The java command, JDK 25: UseCompressedOops and ObjectAlignmentInBytes", "url": MAN, "kind": "docs"}],
   "try": {"title": "Two heaps, one GB apart", "minutes": 4,
    "steps": ["Write the new size of a `Thumbnail` with references of 8 bytes.",
              "Run the first command of the box, and then the second one. The demo starts a child JVM with the flag.",
              "Compare the lines `ArrayList<Integer>` and `10,000 Thumbnails`.",
              "Run the second command again with `-Pargs=-XX:-UseCompressedOops`. Compare it with the run before it."],
    "code": bash(run("LayoutDemo", "-Xmx31g"), run("LayoutDemo", "-Xmx32g")),
    "expect": "With `-Xmx31g`: 20,976 bytes for the list, and 40 for each thumbnail. With `-Xmx32g`: 25,920 and 48. The flag `-XX:-UseCompressedOops` gives the numbers of `-Xmx32g`, so the large heap did only that. `int[1000]` is 4,016 in each run."}},
  {"h": "An 8-byte header: compact object headers", "body": S3, "figure": FIG3,
   "refs": [{"title": "JEP 519: Compact Object Headers", "url": "https://openjdk.org/jeps/519", "kind": "read"},
            {"title": "globals.hpp of JDK 27: the default of the flag", "url": G27, "kind": "docs"}],
   "try": {"title": "Set the flag", "minutes": 3,
    "steps": ["Run `java -version`. This box needs JDK 25 or a later version.",
              "Write the new sizes of `Object`, `Long` and `Integer` with a header of 8 bytes.",
              "Run the command of the box, and compare.",
              "Read the place of `createdAtMillis` in the layout."],
    "code": bash(run("LayoutDemo", "-XX:+UseCompactObjectHeaders")),
    "expect": "`Object 8, Integer 16, Long 16, String shell 24 bytes`. The thumbnail has 32 bytes, and `createdAtMillis` starts at byte 8. The JVM counted `320,000 bytes: 32 per object`. With JDK 21, the child JVM stops with `Unrecognized VM option`."}}
 ],
 "analogy": "Picture a large warehouse. The floor has shelves with thousands of boxes: that is the heap. Each worker has a desk at the door, with a list of shelf numbers: that is a thread stack with its references. A filing room has the plan of each kind of box: that is metaspace.\n\nEach box has a label, and the label says what kind of box it is. That is the header. A short shelf number is sufficient while the warehouse is not too large. That is a reference of 4 bytes.\n\nThe picture breaks in one place. A paper label takes no room on a shelf. A header is inside the box, and takes 12 of its bytes, also when the box holds only 4.",
 "in_your_world": "You meet these areas when a container stops your service with the message OOMKilled, and the heap was not full. The limit of the container is for the full process, and `-Xmx` is only for the heap.\n\nYou meet the object sizes in each cache. A `Map<String, Long>` with a million entries has four million objects. Before you ask for a larger heap, count the objects of one entry.",
 "mistake": "The usual mistake is to count the data, and not the objects. An upload id with 36 letters and a size of 8 bytes look like 44 bytes. In a `HashMap`, they took 144.4 bytes for each entry.\n\nTo fix the estimate, write one line for each object of an entry: header, fields, round up to 8. Then check the sum with JOL, or with the allocation counter of the JVM.",
 "compare": {
  "title": "The same two fields in Java and Kotlin",
  "java": {"title": "Photo.java", "src": "class Photo {\n    long sizeBytes;       // 8 bytes in the object\n    Long takenAtMillis;   // a reference of 4 bytes, and a Long object of 24 bytes (null: unknown)\n}"},
  "kotlin": {"title": "Photo.kt", "src": "class Photo(\n    var sizeBytes: Long,        // a long field: 8 bytes in the object\n    var takenAtMillis: Long?,   // a java.lang.Long field: a reference, and an object of 24 bytes\n)"},
  "note": "The two classes have the same fields in the JVM, and each object has 24 bytes.\n\nJava shows the object in the name of the type: `Long` is an object, and `long` is not. Kotlin has one name, `Long`. It becomes an object when the type can be `null`, and when it is a type argument, as in `List<Long>`. So in Kotlin, one `?` can add an object for each value.\n\n`val` or `var` does not change the size. A `data class` adds methods, and no fields."
 },
 "worked": {
  "title": "A map with a million upload ids: calculate, then measure",
  "steps": [
   {"say": "The photo service remembers each upload that it processed. The key is the id, a text with 36 letters. The value is the size of the thumbnail. How much heap do a million entries need? Write your number before you read on.",
    "code": jv("MapFootprintDemo", "Map<String, Long> byText", "for (UUID id : ids) byText"), "lang": "java", "alt_code": kt("MapFootprintDemo", "val byText", "for (id in ids) byText"), "alt_lang": "kotlin"},
   {"say": "Write each object of one entry, and use the rule. The table of the map has 2,097,152 places, because a `HashMap` doubles its table when it is more than 75% full.",
    "code": "String          12 + 4 + 4 + 1 + 1  = 22  -> 24\nbyte[36]        12 + 4 + 36         = 52  -> 56\nLong            12 + 8              = 20  -> 24\nHashMap.Node    12 + 4 + 3 x 4      = 28  -> 32\nplace in table  2,097,152 x 4 / 1,000,000 ->  8.4\n                                            -----\n                                            144.4 bytes",
    "lang": "text"},
   {"say": "Now measure. `GraphLayout` of JOL visits each object of the map. On the test Mac it gave the same number: 144.4 bytes. The data are only 44 of them. A `UUID` object has the same id in two `long` fields, and its size is 32 bytes and not 80. The map became one third smaller.",
    "code": W_OUT, "lang": "text"},
   {"say": "Add the flag of part 4 to the command: `-Pargs=-XX:+UseCompactObjectHeaders`. The two maps had 120.4 and 72.4 bytes for each entry. This is 17% and 25% less. A limit for the number of entries saves more than each of these steps.",
    "code": jv("MapFootprintDemo", "static <K> void show", "(double) all.totalSize()") + "\n}", "lang": "java", "alt_code": kt("MapFootprintDemo", "private fun <K> show", "name, all.totalCount()") + "\n}", "alt_lang": "kotlin"}
  ]
 },
 "lab": {
  "title": "Calculate object sizes, and check them with JOL",
  "minutes": 15,
  "files": ["labs/memory/src/main/java/workbench/memory/l01/ObjectSize.java", "labs/memory/src/test/java/workbench/memory/l01/Samples.java"],
  "run": "./gradlew :memory:test --tests 'workbench.memory.l01.*'",
  "steps": [
   "Run the tests from the `labs` folder. All 8 fail with `UnsupportedOperationException`. Then read the classes in `Samples.java`.",
   "In `ObjectSize.java`, write `alignUp`. The alignment is always a power of two.",
   "Write `fieldBytes`. It gives the width of each primitive type, and `vm.referenceBytes()` for all other types.",
   "Write `instanceSize`: the header, then each field that is not static, of the class and its superclasses. Round up. Then write `arraySize`, with 4 bytes for the length.",
   "Run the tests again, until all 8 pass. The last test compares your numbers with JOL, for nine classes and three arrays."
  ],
  "hints": [
   "`(size + alignment - 1) / alignment * alignment` rounds up.",
   "`Modifier.isStatic(field.getModifiers())` finds a static field. `getSuperclass()` gives `null` after `Object`.",
   "`isPrimitive()` is false for `Integer.class` and for `int[].class`. As a field, each of them is a reference."
  ],
  "done_when": "All 8 tests in `ObjectSizeTest` pass."
 },
 "drill": {
  "title": "The size of a crop, three times",
  "minutes": 4,
  "prompt": "Close this page. Calculate the size of `class Crop { long sizeBytes; int width; boolean square; String name; }` with the default flags. Then calculate it with a heap of 32 GB, and with compact headers. At the end, write `alignUp` from memory.",
  "answer": {
   "lang": "java",
   "src": "// Crop { long sizeBytes; int width; boolean square; String name; }\n// default flags:     12 + 8 + 4 + 1 + 4 = 29 -> 32 bytes\n// -Xmx32g:           12 + 8 + 4 + 1 + 8 = 33 -> 40 bytes\n// compact headers:    8 + 8 + 4 + 1 + 4 = 25 -> 32 bytes (the gap takes the gain)\nstatic long alignUp(long size, int alignment) {\n    return (size + alignment - 1) / alignment * alignment;\n}",
   "alt": {"lang": "kotlin",
    "src": "// class Crop(var sizeBytes: Long, var width: Int, var square: Boolean, var name: String)\n// default flags:     12 + 8 + 4 + 1 + 4 = 29 -> 32 bytes\n// -Xmx32g:           12 + 8 + 4 + 1 + 8 = 33 -> 40 bytes\n// compact headers:    8 + 8 + 4 + 1 + 4 = 25 -> 32 bytes (the gap takes the gain)\nfun alignUp(size: Long, alignment: Int): Long =\n    (size + alignment - 1) / alignment * alignment"}
  }
 },
 "recap": [
  "`-Xmx` limits only the heap. A process with `-Xmx256m` took 417 MB, because stacks, metaspace, GC records and direct buffers are outside the heap.",
  "The size of an object is its header of 12 bytes, plus its fields, rounded up to a multiple of 8. Count objects, and not data.",
  "From `-Xmx32g`, a reference takes 8 bytes and not 4, and a list of 1,000 `Integer` objects becomes 24% larger.",
  "With compact headers, an object saves 8 bytes or nothing. On JDK 25 it is one flag, and on JDK 27 it is the default."
 ],
 "quiz": [
  {"q": "`class Size { long bytes; int width; }` has default flags on JDK 25. How many bytes does one object take?",
   "options": ["12 bytes", "16 bytes", "32 bytes", "24 bytes"], "answer": 3,
   "why": "12 bytes of header, 8 for the `long` and 4 for the `int` are 24, and this is a multiple of 8. The JVM puts the `int` directly after the header, so there is no gap. 12 bytes are the fields with no header."},
  {"q": "A job has a large map in memory. A person changes `-Xmx` from 30g to 36g to keep 20% more entries. What occurs?",
   "options": ["References take 8 bytes, so the new room is almost all lost", "The map can keep 20% more entries, in proportion to the heap", "The JVM does not start, because 4-byte references cannot reach 36 GB", "Nothing changes before the heap is full"], "answer": 0,
   "why": "From 32 GB, the JVM uses references of 8 bytes, with no message. In `LayoutDemo`, a list of `Integer` became 24% larger at that step. The JVM starts normally, and that is why the mistake is easy to make."},
  {"q": "Which object becomes smaller with `-XX:+UseCompactObjectHeaders` on JDK 25?",
   "options": ["An `Integer`", "A `String`, with no array", "A `Long`", "None of these three"], "answer": 2,
   "why": "A `Long` was 12 + 8 = 20, so 24 bytes. It is now 8 + 8 = 16. An `Integer` is 8 + 4 = 12, and that becomes 16 again. A `String` is 8 + 10 = 18, and that becomes 24 again."},
  {"q": "A program with `-Xmx512m` calls `ByteBuffer.allocateDirect(64 * 1024 * 1024)`. Where are the 64 MB?",
   "options": ["In the old generation of the heap", "Outside the heap, in native memory", "In metaspace, with the class data", "On the stack of the thread"], "answer": 1,
   "why": "`MemoryAreasDemo` showed the buffer in no heap pool, and NMT showed it in the area `Other`. The heap has only a small object that points to it. So `-Xmx` does not limit it."},
  {"q": "A virtual thread waits for a slow web service. Where is its stack now?",
   "options": ["On the stack of its carrier, which waits too", "In a stack of 2 MB outside the heap", "In objects on the heap", "In metaspace"], "answer": 2,
   "why": "The virtual thread unmounts at the blocking call, and its frames go into objects on the heap. The carrier is free for the next virtual thread. Only a platform thread has a stack of a fixed size outside the heap.",
   "from": "vt-02"}
 ],
 "flashcards": [
  {"front": "How large is the header of an object on JDK 25 with default flags?", "back": "12 bytes: a mark word of 8 bytes and a class pointer of 4 bytes."},
  {"front": "What is in the mark word?", "back": "The identity hash code, the age of the object for the GC, and the lock bits."},
  {"front": "How do you calculate the size of an object?", "back": "The header plus the fields, rounded up to a multiple of 8."},
  {"front": "When does a reference take 8 bytes?", "back": "When the largest heap is 32 GB or more, or with `-XX:-UseCompressedOops`."},
  {"front": "Does `-Xmx` limit thread stacks, metaspace or direct buffers?", "back": "No. It limits only the heap."},
  {"front": "How do you get compact headers on JDK 25?", "back": "`-XX:+UseCompactObjectHeaders`. On JDK 27 they are the default."},
  {"front": "Why can a new field cost 0 bytes?", "back": "It can fill a gap. A `Thumbnail` with a `String` and a `short` more is still 40 bytes."}
 ],
 "terms": [
  {"term": "Heap", "plain": "The memory for each object that you make with `new`. The garbage collector cleans it."},
  {"term": "Thread stack", "plain": "The memory of one thread for its local variables and its open calls."},
  {"term": "Metaspace", "plain": "Memory outside the heap for the description of each class. It has no limit by default."},
  {"term": "Object header", "plain": "The first bytes of each object: the mark word and the class pointer, 12 bytes by default."},
  {"term": "Mark word", "plain": "The first 8 bytes of an object: hash code, age and lock bits."},
  {"term": "Compressed oops", "plain": "References of 4 bytes. The JVM multiplies them by 8 to reach 32 GB."},
  {"term": "Compact object headers", "plain": "A header of 8 bytes, with the class pointer in the mark word."},
  {"term": "Native Memory Tracking", "plain": "The account of the JVM about all its memory, in the heap and outside it. Short name: NMT."}
 ],
 "explain_back": {
  "prompt": "A person on your team asks: \"The ids and the sizes of a million uploads are 44 MB of data. Why does the `HashMap<String, Long>` take 144 MB?\" Explain where the other 100 MB are.",
  "answer": "One entry is four objects, and each object has a header of 12 bytes and a size that is a multiple of 8. The id is a `String` of 24 bytes and a `byte[]` of 56 bytes. The size is a `Long` of 24 bytes for 8 bytes of data. The map adds a node of 32 bytes, and about 8 bytes for the place in its table. The sum is 144 bytes, and JOL measured 144.4. To make it smaller, I make fewer objects or smaller ones: a `UUID` as the key, or compact headers on JDK 25. A limit for the number of entries helps most."
 },
 "deeper": {
  "minutes": 5,
  "body": f"`MarkWordDemo` prints the mark word of one object four times. On the test Mac, with JDK 25:\n\n```text\nnew                      0x0000000000000001\nidentityHashCode         0x6fe7aac8\nafter the hash           0x0000037f3d564001\ninside synchronized      0x0000037f3d564000\nafter synchronized       0x0000037f3d564001\n```\n\nA new object has no hash code. The first call of `identityHashCode` makes one, and the JVM stores it in the word, 11 bits from the right. `synchronized` changes only the last two bits: `01` is open, and `00` is locked. With compact headers, the new object starts with `0x00176...`: the upper 22 bits are the class.\n\nThe source of JDK 25 gives 4 bits to the age, so the age stops at 15. The lesson on generations uses this number.\n\nRun it with `{run('MarkWordDemo')}`.\n\nJOL 0.17 tries to attach a debugger to the JVM. On this Mac, that stopped the demo for good. So each demo and the test of this lesson set `jol.skipHotspotSAAttach` to `true`. The sizes do not need the debugger."
 },
 "sources": [
  {"title": "The java command, JDK 25 (source of the manual): thread stacks, compressed oops, compact headers", "url": MAN},
  {"title": "markWord.hpp of JDK 25: the bits of the mark word", "url": MARK},
  {"title": "globals.hpp of JDK 25: compact headers are a product flag, off by default", "url": G25},
  {"title": "globals.hpp of JDK 27: compact headers are on by default", "url": G27},
  {"title": "JOL (Java Object Layout)", "url": "https://github.com/openjdk/jol"}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/mem01_stage.py)
from mem01_stage import STAGE
L["stage"] = STAGE
save(L, 5.7)
