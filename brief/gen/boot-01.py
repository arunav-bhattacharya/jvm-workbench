"""Lesson boot-01, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/boot-01.py

Each result in this lesson comes from a run of a lab demo on the test Mac (Apple M2 Max, 12 cores, 32 GB, macOS 27.0.1,
OpenJDK 25.0.5, Kotlin 2.4.21; the counts also with OpenJDK 21.0.13 and 27.0.1). The runs, the sources and the choice of
each figure are in brief/retrofit/boot-01.md.
"""
import json, pathlib, re, sys, textwrap
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, compare, figure, tw

UNIT = "l01"
SRC = "labs/startup/src"
P = f"java/workbench/startup/{UNIT}/demo"
K = f"kotlin/workbench/startup/{UNIT}/demo"
read = lambda p: (ROOT / p).read_text()
run = lambda cls, args="": f"./gradlew -q :startup:demo -Pmain=workbench.startup.{UNIT}.demo.{cls}{' -Pargs=' + args if args else ''} --offline"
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
def save(L, video_min=0.0):
    """Write the record, and print the time estimate: read time, boxes, task, questions, drill, video."""
    words = sum(len(re.sub(r"```.*?```", " ", s["body"], flags=re.S).split()) for s in L["sections"])
    m = words / 130 + sum(s["try"]["minutes"] for s in L["sections"] if "try" in s) + 3 * len(L["lab"]["steps"]) + 5 + L["drill"]["minutes"] + video_min
    out = ROOT / f"content/lessons/{L['id']}.json"
    out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
    print(out, f"{words} words, estimate {m:.0f} min, record says {L['minutes']}")

def bars2(data, top, label, hue, wide, acc):
    """Bars on one scale, as bars() of the kit, with the accent on the number of row `acc`: the bar is too short for a colour."""
    W, row, y0 = (700, 36, 8) if wide else (340, 52, 4)
    x0 = 10 + max(tw(d[0]) for d in data) + 6 if wide else 10
    span = (690 if wide else 330) - x0 - 78
    s = Svg(W, y0 + row * len(data) + 4, label)
    if wide:
        s.line(x0, y0, x0, y0 + row * len(data) - 4, "axis")
    for i, (name, n, txt) in enumerate(data):
        y = y0 + i * row
        s.text(10, y + (20 if wide else 14), name, "lbl", "start")
        by = y + 3 if wide else y + 22
        s.rect(x0, by, max(2, span * n / top), 24 if wide else 18, "bar " + hue, rx=3)
        if i == acc:
            s.card((690 if wide else 330) - 60, by - 3, 60, 28 if wide else 24, txt, "acc")
        else:
            s.text((690 if wide else 330) - 10, by + (17 if wide else 14), txt, "lbl num", "end")
    return s.svg()

HS = "https://raw.githubusercontent.com/openjdk/jdk/jdk-25-ga/src"
MAN = HS + "/java.base/share/man/java.md"
GLOB = HS + "/hotspot/share/runtime/globals.hpp"
JLS = "https://docs.oracle.com/javase/specs/jls/se25/html/jls-12.html#jls-12.4"
QK = "https://github.com/quarkusio/quarkus/blob/main/docs/src/main/asciidoc/performance-measure.adoc"
RMAN = {"title": "The java command (JDK 25): -Xlog and class data sharing", "url": MAN, "kind": "docs"}

# ------------------------------------------------------------------ part 1 (the video is at this index)
S0 = """Count the classes of a start first. A program with one class of its own makes the JVM load about 800 classes.

`ClassSourcesDemo` starts a second JVM. This JVM reads three lines of settings, formats a date and joins some text. Its log has one line for each class, and the demo counts them. On the test Mac with JDK 25:

```text
804 classes loaded, 404 of them before this class
      1  file: (your classes and JARs)
     16  jrt:/ (the JDK's modules file, parsed now)
      5  other (hidden classes: lambdas, method handles)
    782  shared objects file (the CDS archive)
```

Why so many? The JVM needs classes for text, threads, modules and class loaders before it can run a program. Here, 404 classes were there before the JVM read the class of the demo.

Each launch does the same work:

1. A small native program, the launcher, loads the JVM.
2. The JVM makes its virtual machine: the heap, the interpreter and its own threads.
3. The JVM loads each class at its first use. It finds the bytes of the class and parses them.
4. It verifies your classes: it makes sure that each instruction is type-safe.
5. The interpreter runs your code. The JIT compiler makes machine code later, from what it saw.

A framework adds its own work. It looks for annotations, reads settings, and makes objects by reflection.

When the process ends, all this is gone, and the next launch does it again. There is one exception. The JDK has an archive with about 1,500 of its own classes, already parsed. The JVM maps this file into memory. These are the 782 classes from the `shared objects file`.

What does the archive save? `-Xshare:off` turns it off. Then 802 classes come from `jrt:/`, and the JVM parses each one.

Step 4 is only for code that the JVM does not trust. It does not verify the core classes of the JDK. In the log of this demo, only the demo class and its lambda had this check.

Next action: run the box below, and find your class in the list."""
R0 = [("JDK archive, already parsed", 782, "782"), ("JDK modules file, parsed now", 16, "16"), ("made in memory: lambdas", 5, "5"), ("your class", 1, "1")]
L0 = "Where 804 classes came from. The archive of the JDK, already parsed: 782. The modules file of the JDK, parsed now: 16. Made in memory, for lambdas: 5. Your class: 1."
FIG0 = figure("One class is yours, and the JVM loads 804",
              "The classes of one small program, for each place that they come from.",
              bars2(R0, 782, L0, "lilac", True, 3), bars2(R0, 782, L0, "lilac", False, 3),
              "From `ClassSourcesDemo` on the test Mac, JDK 25.0.5. JDK 21 loads 723 classes for the same work, and JDK 27 loads 810.")

# ------------------------------------------------------------------ part 2
S1 = """To know what a start pays for, ask which classes your code touches, and how. A class loads at its first use. Its static code runs later, and not for each use.

The static code of a class is each initializer of a `static` field, and each `static {}` block. The compiler puts all of it into one method with the name `<clinit>`. The JVM runs it one time.

`InitTriggersDemo` touches eight classes in eight ways, and reads the log of the JVM:

| Your code | The class loads | Its static code runs |
|---|---|---|
| `A a = null` | no | no |
| `B.class` | yes | no |
| `new C[3]` | yes | no |
| `D.VERSION`, a constant | no | no |
| `E.version()`, a static method | yes | yes |
| `F.version`, a static field | yes | yes |
| `new G()` | yes | yes |
| `new SubH()`, a subclass of `H` | yes | yes |

JDK 21, 25 and 27 gave the same table. The Java Language Specification has the rule: the static code runs at the first active use of the class.

Look at `D`. A constant of a primitive type or a `String` is copied into your class by the compiler. So your code reads the copy, and the JVM does not even load `D`.

Look at `E` too. Its method returns a short text, and needs no field. But the call is a use of the class, so all the static code of `E` runs first.

Kotlin has one surprise here. A property of a `companion object` is a static field of the outer class. Its value is made when the outer class starts, and not when you first read the property. The worked example shows it in the class file.

The rule has a good side. The JVM runs the static code under a lock, so two threads cannot run it at the same time.

Next action: run the box below, and compare your guess with the table."""

# ------------------------------------------------------------------ part 3
S2 = """Give a slow static field a small class of its own. Then a start does not pay for it, and the first caller does.

The parcel service calls the depot with an HTTP client. The client is a static field:

```java
""" + jv("HolderStartDemo", "static class EagerService", "static HttpClient depot") + """
}
```

```kotlin
""" + kt("HolderStartDemo", "class EagerService {", "fun depot()") + """
    }
}
```

The JVM must run the static code before it can run `main`. So each start makes the client, also when nobody calls the depot.

The repair is the holder idiom: a nested class that has only this field.

```java
""" + jv("HolderStartDemo", "private static class Holder", "        }") + """
static HttpClient depot() { return Holder.DEPOT; }
```

```kotlin
""" + kt("HolderStartDemo", "private object Holder", "    }") + """
fun depot() = Holder.depot
```

`Holder` is a class, so its static code runs at its first use. That is the first call of `depot()`.

`HolderStartDemo` starts each version 15 times, and takes the middle value of the time to the first answer. On the test Mac, the static field gave 187 to 193 ms in three runs. The holder gave 97 to 100 ms. One line of static code cost about 90 ms at each start.

Why is an HTTP client so slow? It loads more than 900 classes, and many of them are for encryption. The service loaded 2,418 classes with the field, and 1,483 with the holder.

We found this one by accident. The first version of this demo had such a field, and the service said `started in` 155 ms in place of 59.

The holder does not remove the work. The first customer who needs the depot waits for it. So use a holder for an object that many starts never need. If each request needs the object, make it at the start.

Next action: search your code for a `static final` field with a call on its right side."""
def boxes(eager):
    """The same four things in the two versions: the start, the service class, the first call of depot(), the client."""
    def draw(s, x, y):
        s.card(x + 2, y + 6, 92, 36, "a start", "stone")
        s.line(x + 98, y + 24, x + 148, y + 24, "ln", True)
        s.card(x + 154, y + 6, 160, 36, "EagerService" if eager else "HolderService", "sky")
        s.card(x + 2, y + 104, 92, 36, "depot()", "peach")
        if eager:
            s.line(x + 234, y + 46, x + 234, y + 98, "ln", True)
            s.text(x + 226, y + 77, "static field", "cap", "end")
            s.card(x + 154, y + 104, 160, 36, "HTTP client", "acc")
            s.line(x + 98, y + 122, x + 148, y + 122, "ln", True)
        else:
            s.line(x + 98, y + 122, x + 138, y + 122, "ln", True)
            s.rect(x + 144, y + 70, 170, 78, "card mint")
            s.text(x + 229, y + 88, "Holder", "lbl")
            s.card(x + 154, y + 100, 150, 40, "HTTP client", "butter")
    return draw
L2 = "Two versions of the service. In the first, a start runs the static code of EagerService, and a solid arrow goes from there to the HTTP client. So each start makes the client. In the second, the client is inside the class Holder. A start reaches only HolderService, and no arrow goes to the client. Only a call of depot reaches it."
A2, B2 = ("A static field: each start makes it", boxes(True)), ("A holder: only depot() makes it", boxes(False))
FIG2 = figure("With a holder, a start does not reach the client",
              "An arrow shows what makes a class run its static code.",
              compare(L2, 156, A2, B2), compare(L2, 156, A2, B2, wide=False),
              "`HolderStartDemo` on the test Mac: 187 to 193 ms to the first answer with the static field, and 97 to 100 ms with the holder.")

# ------------------------------------------------------------------ part 4
S3 = """Measure a start from outside the process: from the launch to the first correct answer. That is the time that your users wait.

Three clocks give three numbers for one start. `StartRangeDemo` starts the parcel service 15 times and prints the middle value of each clock:

- Create VM, 15 ms. The JVM prints it with `-Xlog:startuptime`. The JVM is ready for `main`, and your code did not run yet.
- Started in, 58 ms. The service prints it, as a framework does. It is the time since the JVM started.
- First 200, 95 ms. Another process asks the service again and again, and stops its clock at the first answer with the status 200.

No clock is wrong. They stop at different moments. A load balancer is a program that sends requests to the copies of a service. It waits for the third moment, and so do your users.

The second clock also starts late. The operating system must first make the process and load the JVM, and the service cannot see that time.

One start proves nothing. On the test Mac, 15 starts gave 91 to 153 ms for the third clock. Other programs had much work at the same time. So start the service many times, and compare the middle values.

When you compare two versions, start them in turns: one, the other, one, the other. Then the other work on the computer slows both in the same way.

With `-Xshare:off`, the same three clocks gave 31, 93 and 132 ms. The archive of the JDK saved about 35 ms, and about 15 of them were before `main`.

Your numbers will be different. A real framework starts in seconds and not in milliseconds, and the three clocks have the same order.

Next action: run the box below, and find the clock that your team puts in its reports."""
R3 = [("Create VM, from the JVM", 15.1, "15 ms", "stone"), ("started in, from the log", 58, "58 ms", "stone"), ("first 200, from outside", 95.3, "95 ms", "stone")]
L3 = "Three clocks for one start, all from the launch. Create VM, from the JVM: 15 ms. Started in, from the log of the service: 58 ms. First 200, measured from outside: 95 ms."
FIG3 = figure("The log says 58 ms, and the user waited for 95 ms",
              "The middle value of 15 starts of the parcel service, in milliseconds.",
              bars(R3, 95.3, L3, 2), bars(R3, 95.3, L3, 2, wide=False),
              "From `StartRangeDemo` on the test Mac, JDK 25.0.5. In three runs, the first 200 came after 93 to 112 ms.")

# ------------------------------------------------------------------ part 5
S4 = """Send one request to each new copy of a service before real users do. The first request is much slower than the second.

The last part leaves a gap: the service says "started", and 37 ms later the first answer comes. What takes so long?

`FirstRequestCostDemo` starts the service, and waits until it is ready and quiet. Then it sends five requests. For each one, it counts the classes that the service loads:

```text
ready: 1,246 classes loaded, and no request yet
request 1:  32.0 ms,  235 more classes
request 2:   1.4 ms,    0 more classes
request 3:   1.3 ms,    0 more classes
request 4:   1.2 ms,    0 more classes
request 5:   1.3 ms,    0 more classes
```

The first request needs code that nothing used before: code to read the request, to call your handler and to write the answer. The JVM loads these 235 classes now, and not at the start. That is lazy loading, and here a user pays for it.

In three runs, the first request took 32 to 35 ms, and the second one 1.3 to 1.5 ms.

A request that answers is still not a quick one. Until the JIT compiler has made machine code, the interpreter runs most of your code. That takes many more requests. The lesson on CRaC shows how long.

So "ready" is your decision. Many services have a health check: an address that says if the service can take requests. If your health check only says "yes", the first user pays. If it makes one real request first, the users do not.

This trick has a limit. One practice request loads only the classes of its own path through the code. A search and an order can have different paths, so each one needs its own practice.

Next action: run the box below, and compare the first two requests."""
def trip(first):
    """The way of one request: from outside to the service, and to the class files or not."""
    def draw(s, x, y):
        s.card(x + 2, y + 10, 92, 44, "a request", "peach")
        s.card(x + 176, y + 10, 138, 44, "the service", "sky")
        s.line(x + 98, y + 24, x + 170, y + 24, "ln", True)
        s.line(x + 172, y + 42, x + 100, y + 42, "ln-r", True)
        s.card(x + 176, y + 118, 138, 40, "class files", "lilac")
        if first:
            s.line(x + 230, y + 58, x + 230, y + 112, "ln", True)
            s.line(x + 260, y + 114, x + 260, y + 60, "ln-r", True)
            s.card(x + 62, y + 72, 152, 30, "235 classes", "acc")
        s.text(x + 48, y + 132, "answer after", "cap")
        s.text(x + 48, y + 152, "32 ms" if first else "1.4 ms", "lbl")
    return draw
L4 = "Two requests to one service. In the first drawing, the request goes to the service, and the service goes to the class files for 235 classes. The answer comes after 32 ms. In the second drawing, the request goes to the service and the answer comes back after 1.4 ms, with no trip to the class files."
A4, B4 = ("The first request", trip(True)), ("The second request", trip(False))
FIG4 = figure("The first request waits for 235 classes, and the second for none",
              "The way of two equal requests to a service that was ready.",
              compare(L4, 166, A4, B4), compare(L4, 166, A4, B4, wide=False),
              "From the first of three runs of `FirstRequestCostDemo` on the test Mac, JDK 25.0.5. The numbers of classes were the same in each run.")

# ------------------------------------------------------------------ part 6
S5 = """To know how much memory a start takes, ask the operating system for the RSS. It is the memory of the process that is in RAM now.

RSS means resident set size. The JVM gives larger numbers, because it counts a different thing. `StartFootprintDemo` starts the service with four sets of flags. It sends one request, and reads the memory in MB:

```text
flags                       heap used  heap committed  all committed   RSS
                                   10             516            614    63
-Xms2g                             17            2052           2180    67
-Xms2g -XX:+AlwaysPreTouch         17            2052           2180  2153
-Xmx64m -XX:+UseSerialGC            6              64             98    61
```

Committed memory is the memory that the JVM asked for. But a page of memory comes into RAM only when the program first touches it. The service asked for 614 MB, touched a small part, and has 63 MB in RAM.

The second line shows this well. `-Xms2g` gives a heap of 2 GB from the start, and the RSS grows by only 4 MB. The third line has the flag `AlwaysPreTouch`. It touches each page at the start, and the RSS is 2,153 MB.

The heap used is also not the footprint. 10 MB are in the heap here, and the RSS is 63 MB. The other memory is the JVM itself, the classes, the machine code, the stacks of the threads and the tables of the garbage collector.

With the smallest heap, the service still has 61 MB. A smaller heap does not make a small JVM.

Which number is for a memory limit? A container has a limit for the pages that are in RAM. The lesson on the heap in containers shows how that ends.

Two commands give you the numbers for any Java process. The second one needs the flag `-XX:NativeMemoryTracking=summary` at the start:

```bash
ps -o pid,rss,args -p <pid>
jcmd <pid> VM.native_memory summary
```

Next action: run the first command for one Java process on your computer."""
R5 = [("all committed", 614, "614 MB", "stone"), ("heap committed", 516, "516 MB", "stone"), ("RSS: in RAM now", 63, "63 MB", "stone"), ("heap used", 10, "10 MB", "stone")]
L5 = "Four numbers for the memory of one service. All committed memory: 614 MB. Committed heap: 516 MB. RSS, the memory in RAM now: 63 MB. Heap used: 10 MB."
FIG5 = figure("The JVM asked for 614 MB, and 63 MB are in RAM",
              "Four numbers for the same service after its first request, in MB.",
              bars(R5, 614, L5, 2), bars(R5, 614, L5, 2, wide=False),
              "From `StartFootprintDemo` on the test Mac with 32 GB, JDK 25.0.5, G1. The RSS was 63 to 64 MB in three runs.")

# ------------------------------------------------------------------ the record
L = {
 "id": "boot-01", "format": 2,
 "title": "Why the JVM starts slowly, and how to measure it",
 "minutes": 70,
 "goal": "By the end, you can say what the JVM does between the launch and the first answer. You can measure that time and the memory from outside the process. You can also find a static field that makes each start slow, and move it into a holder class.",
 "before": [{"id": "cls-01", "idea": "The JVM loads a class when something first needs it, and runs its static code one time."},
            {"id": "perf-01", "idea": "The interpreter runs a method first, and the JIT compiler makes machine code for the methods that run often."},
            {"id": "mem-06", "idea": "The limit of a container is for the full process, and the heap is only one part of it."}],
 "warmup": {
  "q": "`ClassSourcesDemo` has one class of its own. It reads three lines of settings, formats a date and joins some text. How many classes does JDK 25 load to run it?",
  "options": ["About 10: the demo and the few classes that it names", "About 100", "About 800", "About 30,000: all classes of the JDK"],
  "answer": 2,
  "why": "On the test Mac, JDK 25.0.5 loaded 804 classes. One was the class of the demo. The JVM loaded 404 classes before it read that class, because it needs its own classes for text, threads, modules and class loaders."
 },
 "sections": [
  {"h": "Start-up is work the JVM repeats on every launch", "body": S0, "figure": FIG0,
   "refs": [RMAN, {"title": "globals.hpp (JDK 25): the flag BytecodeVerificationLocal", "url": GLOB, "kind": "read"}],
   "try": {"title": "Count where your classes come from", "minutes": 4,
    "steps": ["Run the command of the box from the `labs` folder. Write how many classes come from the archive.",
              f"Run `{run('ClassSourcesDemo', '-Xshare:off')}`. The second JVM now has no archive.",
              "Compare the line `jrt:/` of the two runs."],
    "code": demo("ClassSourcesDemo"),
    "expect": "With the archive: 804 classes, 782 from the archive and 16 from `jrt:/`. With `-Xshare:off`: 817 classes, and 802 of them from `jrt:/`. The numbers were the same in each run on the test Mac, and another JDK gives different ones. The Kotlin twin loads 916 classes. 63 of them come from `file:`, because the standard library of Kotlin is a JAR on the class path."}},
  {"h": "When the static code of a class runs", "body": S1,
   "no_figure": "The part gives eight uses of a class with the same two properties. That is a table, and not a relation between things.",
   "refs": [{"title": "JLS 12.4: Initialization of Classes and Interfaces", "url": JLS, "kind": "docs"}],
   "try": {"title": "Eight ways to touch a class", "minutes": 4,
    "steps": ["Read the method `use()`. For each line, write if the static code of the class runs.",
              "Run the command of the box, and compare.",
              "Remove the word `final` from the field of `D`. Run the demo again, and look at the line of `D`. Then put `final` back."],
    "code": demo("InitTriggersDemo"),
    "expect": "The same table as in the text: four times `no`, and then four times `yes`. With no `final`, `D.VERSION` is a normal field, so the line of `D` says `yes` two times. In Kotlin, the same change is `val` in place of `const val`."}},
  {"h": "Move slow static work into a holder class", "body": S2, "figure": FIG2,
   "refs": [{"title": "JLS 12.4.2: Detailed Initialization Procedure", "url": JLS + ".2", "kind": "docs"}],
   "try": {"title": "The price of one static field", "minutes": 5,
    "steps": ["Read the two services in `HolderStartDemo`. Write how many milliseconds you expect between them.",
              "Run the command of the box. It starts the two services 15 times each, in about 6 seconds.",
              "Compare the line `first 200` of the two versions, and then the number of classes."],
    "code": demo("HolderStartDemo"),
    "expect": "The middle value of `first 200` was 187 to 193 ms with the static field, and 97 to 100 ms with the holder. The classes: about 2,418 and 1,483. The line `first request` is shorter with the static field, because the client already loaded some of the classes that a request needs."}},
  {"h": "Three clocks, and only one is what users see", "body": S3, "figure": FIG3,
   "refs": [RMAN],
   "try": {"title": "Read the three clocks", "minutes": 5,
    "steps": [f"Run `{run('FirstRequestTimer')}` three times. It is one start each time. Write the three clocks.",
              "Run the command of the box. It gives the lowest, the middle and the highest value of 15 starts.",
              "Compare the two sets of flags. Which clocks does the archive of the JDK change?"],
    "code": demo("StartRangeDemo"),
    "expect": "With the archive, the middle values were about 15, 58 and 95 ms. With `-Xshare:off`, they were about 31, 93 and 132 ms. So the archive changes all three clocks: the JVM loads 404 classes before `main`. The highest values move much from run to run."}},
  {"h": "The first request pays for its own classes", "body": S4, "figure": FIG4,
   "refs": [RMAN],
   "try": {"title": "Five requests to a quiet service", "minutes": 4,
    "steps": ["Write the time that you expect for the first and for the second request.",
              "Run the command of the box, and compare.",
              "Read `warmUpClient` in `FirstRequestTimer`. Write why the client of the measurement must also be warm."],
    "code": demo("FirstRequestCostDemo"),
    "expect": "The first request took 32 to 35 ms and loaded 235 classes. The other ones took 1.2 to 1.5 ms and loaded none. A cold client also loads classes at its first request, and the outside clock adds that time to the service."}},
  {"h": "Footprint is RSS, and the heap is only part of it", "body": S5, "figure": FIG5,
   "refs": [{"title": "Quarkus guide: Measuring performance (RSS, and not docker stats)", "url": QK, "kind": "read"}, RMAN],
   "try": {"title": "Asked for, and in RAM", "minutes": 4,
    "steps": ["Write the RSS that you expect with `-Xms2g`.",
              "Run the command of the box, and compare the line of `-Xms2g` with the first line.",
              "Find the line where the RSS is larger than 2 GB, and say which flag did it."],
    "code": demo("StartFootprintDemo"),
    "expect": "With `-Xms2g`, the RSS was 66 to 67 MB in three runs. With `-XX:+AlwaysPreTouch`, it was 2,153 to 2,154 MB. The first line depends on your computer: with no flag, the first heap is 1/64 of its memory."}}
 ],
 "analogy": "Picture a corner shop. Each evening, the shopkeeper packs the full shop into boxes. Each morning, she opens the door, puts on the lights, opens the boxes, and compares her own goods with the delivery note. Only then can she serve a customer. The first customer waits longer, because she must look for the tea.\n\nThe lights are `Create VM`. The sign \"open\" is the line `started in`. The first customer who leaves with his tea is the first 200. The holder is a closed box in the back room. She opens it only when a person asks for that thing.\n\nThe picture breaks in one place. The shopkeeper opens all boxes before she opens the door. The JVM opens a box only when someone needs a thing from it.",
 "in_your_world": "You meet this when a new version goes live. The load balancer starts a new copy, waits for its health check, and then sends users to it. Each second of the start is a second with fewer copies.\n\nYou meet it also in short programs: a command-line tool, a job that runs each minute, a function in the cloud. There, the start can take longer than the work.\n\nLook for static fields that make a client, read a file, compile many patterns or build a table. In a large service, no single one is slow, and there are hundreds of them.",
 "mistake": "The usual mistake is to take the line `started in` of the log as the start time. It starts its clock inside the process, and it stops before the first request. In our service it said 58 ms, and the first answer came after 95 ms.\n\nThe fix is a clock outside the process. Launch the service, ask its address again and again, and stop at the first 200. Do it 15 times or more, and use the middle value.",
 "compare": {
  "title": "A lazy field in Java and in Kotlin",
  "java": {"title": "HolderStartDemo.java", "src": jv("HolderStartDemo", "static class HolderService", "static HttpClient depot() { return Holder") + "\n}"},
  "kotlin": {"title": "HolderStartDemo.kt", "src": kt("HolderStartDemo", "class HolderService {", "fun depot() = Holder.depot") + "\n    }\n}"},
  "note": "The two versions use the same rule of the JVM. A nested `object` of Kotlin is a class with its own static code, as the nested class in Java. The JVM runs that code one time, under its own lock.\n\nKotlin also has `by lazy`. It is a function of the library, and not of the JVM: it makes a small object that keeps the value and a lock. Use it for a property of an object, where a holder class cannot help. `InitOrderDemo` shows the order of all three: `" + run("InitOrderDemoKt") + "`."
 },
 "worked": {
  "title": "Find the field that makes each start slow",
  "steps": [
   {"say": "Start with the number of classes. A service with one address loaded 2,418 classes. The same service with no client loaded 1,483. So something loads more than 900 classes at the start.",
    "code": "classes loaded: 2,418 with the static field, 1,483 with the holder", "lang": "text"},
   {"say": "Read the log of `-Xlog:class+load`, and count the packages. The service has one address with no encryption, but 186 classes are from `sun.security.ssl`. The classes of `jdk.internal.net.http` belong to the HTTP client.",
    "code": " 186 sun.security.ssl\n 174 java.util\n 149 java.lang.invoke\n 137 java.lang\n  80 jdk.internal.classfile.impl\n ...\n  36 jdk.internal.net.http", "lang": "text"},
   {"say": "Now ask who needs a client before the first request. `javap -p` shows all members of a class. In the Kotlin version, the property of the companion is a static field of the outer class, and `static {}` fills it.",
    "code": "$ javap -p -cp startup/build/classes/kotlin/demo workbench.startup.l01.demo.EagerService\npublic final class workbench.startup.l01.demo.EagerService {\n  public static final workbench.startup.l01.demo.EagerService$Companion Companion;\n  private static final java.net.http.HttpClient depot;\n  public workbench.startup.l01.demo.EagerService();\n  public static final void main(java.lang.String[]);\n  public static final java.net.http.HttpClient access$getDepot$cp();\n  static {};\n}", "lang": "text"},
   {"say": "Move the field into a holder, and look again. The service class has no client field now. The field is in the class `Holder`, with its own `static {}`.",
    "code": "$ javap -p -cp startup/build/classes/kotlin/demo 'workbench.startup.l01.demo.HolderService$Holder'\nfinal class workbench.startup.l01.demo.HolderService$Holder {\n  public static final workbench.startup.l01.demo.HolderService$Holder INSTANCE;\n  private static final java.net.http.HttpClient depot;\n  private workbench.startup.l01.demo.HolderService$Holder();\n  public final java.net.http.HttpClient getDepot();\n  static {};\n}", "lang": "text"},
   {"say": "Measure from outside, and do not trust the code. These are 15 starts of each version with the Kotlin twin. The middle value went from 188 to 99 ms.",
    "code": "the client is a property of the companion\n  first 200        182.8   188.4   217.9\nthe client is in a nested object\n  first 200         93.9    99.3   188.8", "lang": "text"}
  ]
 },
 "lab": {
  "title": "Move a table out of the start, and build an outside clock",
  "minutes": 15,
  "files": ["labs/startup/src/main/java/workbench/startup/l01/PostcodeTable.java", "labs/startup/src/main/java/workbench/startup/l01/FirstRequestProbe.java"],
  "run": "./gradlew :startup:test --tests 'workbench.startup.l01.*'",
  "steps": [
   "Run the tests from the `labs` folder. Five of the nine fail: one for `PostcodeTable`, and the four for the probe.",
   "Open `PostcodeTable`. Move `TABLE` into a `private static final class Holder`, and read `Holder.TABLE` in `depotOf`. Keep the call of `build()`.",
   "Write the loop of `FirstRequestProbe.await`: send the request, add the status as a string, and stop at 200.",
   "Catch `ConnectException`, and add `\"refused\"`. Sleep for `pause` between two attempts.",
   "Run the tests again, until all nine pass."
  ],
  "hints": [
   "`client.send(request, HttpResponse.BodyHandlers.discarding())` gives a response with `statusCode()`. You do not need the body.",
   "`ConnectException` is an `IOException`, so catch it first. Another `IOException` is also a failed attempt.",
   "The tests use a `FreshLoader`: a class loader for each test. A class runs its static code one time for each loader, so each test sees a new `PostcodeTable`."
  ],
  "done_when": "All 9 tests in `PostcodeTableTest` and `FirstRequestProbeTest` pass."
 },
 "drill": {
  "title": "Write a holder from memory",
  "minutes": 4,
  "prompt": "Close this page. Write a class `CountryRules`. `version()` returns `\"rules-3\"`. `regionOf(country)` reads a map that a slow method `load()` makes. A call of `version()` must not run `load()`. Many threads can make the first call together, and `load()` must run one time, with no `synchronized` in your code.",
  "answer": {"lang": "java", "src": "public final class CountryRules {\n    private static final class Holder {\n        static final Map<String, String> RULES = load();     // at the first read of Holder.RULES, one time\n    }\n\n    public static String version() { return \"rules-3\"; }\n\n    public static String regionOf(String country) {\n        return Holder.RULES.getOrDefault(country, \"unknown\");\n    }\n\n    private static Map<String, String> load() {\n        return Map.of(\"DE\", \"EU\", \"FR\", \"EU\", \"US\", \"NA\");   // think of a large file\n    }\n}",
   "alt": {"lang": "kotlin", "src": "object CountryRules {\n    fun version() = \"rules-3\"\n    fun regionOf(country: String) = Holder.rules[country] ?: \"unknown\"\n\n    private object Holder {\n        val rules: Map<String, String> = load()              // at the first read of Holder.rules, one time\n    }\n\n    private fun load() = mapOf(\"DE\" to \"EU\", \"FR\" to \"EU\", \"US\" to \"NA\")   // think of a large file\n}"}}
 },
 "recap": [
  "Each launch makes a new virtual machine and loads hundreds of classes. A program with one class loads 804 on JDK 25.",
  "The static code of a class runs at the first active use: `new`, a static method or a static field. A constant does not run it.",
  "Put a slow static field into a holder class. One HTTP client in a static field cost about 90 ms at each start.",
  "Measure from the launch to the first 200, from outside the process. The line `started in` stops too early.",
  "The first request loads its own classes: 235 here. Send a practice request before real users come.",
  "The footprint is the RSS of the process. Committed memory is larger, and the heap used is smaller."
 ],
 "quiz": [
  {"q": "A load balancer sends users to a new copy of your service. Which number tells you how long that takes after the launch?",
   "options": ["The line `Create VM` from `-Xlog:startuptime`", "The line `started in` from the log of the service", "The time from the launch to the first 200, measured from outside", "The time until the JIT compiler is done with the hot methods"], "answer": 2,
   "why": "The load balancer sees only the answers of the service. `Create VM` stops before your code runs. The line `started in` does not count the start of the process and the first request. In our service, the three numbers were 15, 58 and 95 ms."},
  {"q": "A health check calls `DepotDirectory.version()` in Kotlin. The class has `companion object { val codes = loadCodes(); fun version() = \"v3\" }`. Does the health check run `loadCodes()`?",
   "options": ["No, because `version()` does not read `codes`", "Yes, because `codes` is a static field of the outer class", "No, because a companion is lazy", "Only at the first request from another thread"], "answer": 1,
   "why": "Kotlin makes a static field of the outer class from each property of the companion. The call of `version()` is the first use of the class, so all its static code runs. A nested `object` or `by lazy` keeps the work away from this call."},
  {"q": "A service has these numbers: 420 MB committed, a heap of 300 MB, 90 MB of live objects, and an RSS of 260 MB. Which one do you compare with the memory limit of the container?",
   "options": ["260 MB", "420 MB", "300 MB", "90 MB"], "answer": 0,
   "why": "The limit counts pages that are in RAM, and the RSS does the same. Committed memory also has pages that nobody touched. The live objects leave out the classes, the machine code and the thread stacks."},
  {"q": "Which line runs the static code of the class `Depots`, if nothing used the class before?",
   "options": ["`Depots d = null;`", "`Class<?> c = Depots.class;`", "`Depots[] all = new Depots[3];`", "`String v = Depots.version();`"], "answer": 3,
   "from": "cls-01",
   "why": "A call of a static method is an active use. The variable does not even load the class. The class literal and the array load it, but they do not run its static code."},
  {"q": "You start the same service with `-Xshare:off`. It loads almost the same number of classes, but the first answer comes about 35 ms later. Why?",
   "options": ["The JIT compiler is off too", "The JVM must parse the classes of the JDK, and cannot map them from the archive", "The heap is smaller, so the garbage collector runs more", "The JVM loads each of your classes two times"], "answer": 1,
   "why": "The archive has the JDK classes in a form that is already parsed. With no archive, the JVM reads them from the modules file. In the demo, the count of `jrt:/` went from 16 to 802. The flag does not change the JIT compiler or the heap."}
 ],
 "flashcards": [
  {"front": "What does the end of a line of `-Xlog:class+load` say?", "back": "Where the class came from: `shared objects file` (the archive), `jrt:/` (the JDK, parsed now), `file:` (your class path), or a class name (made in memory)."},
  {"front": "When does the static code of a class run?", "back": "At the first active use: `new`, a static method, a static field that is not a constant, or a subclass that starts. Not for `X.class`, and not for a constant."},
  {"front": "Why does a holder class need no lock in your code?", "back": "The JVM runs the static code of a class under its own lock. One thread does the work, and the other ones wait."},
  {"front": "Is a property of a Kotlin `companion object` lazy?", "back": "No. It is a static field of the outer class, and the first use of the outer class fills it."},
  {"front": "Which clock do users see?", "back": "From the launch to the first 200, measured from outside. `started in` leaves out the start of the process and the first request."},
  {"front": "Why is the first request slow?", "back": "It loads its own classes: 235 in our service, in about 32 ms. The second one took 1.4 ms."},
  {"front": "A JVM has `-Xms2g`, and its RSS is 67 MB. Why?", "back": "A page comes into RAM only at its first touch. The JVM asked for 2 GB, and touched a small part."}
 ],
 "terms": [
  {"term": "Class loading", "plain": "The JVM finds the bytes of a class and turns them into its own form in memory."},
  {"term": "Verification", "plain": "The check that each instruction of a class is type-safe, before the class runs."},
  {"term": "Static initializer, `<clinit>`", "plain": "The method with all static code of a class. The JVM runs it one time, at the first active use."},
  {"term": "Holder idiom", "plain": "A small nested class that has only one slow static field, so the first reader makes it."},
  {"term": "Hidden class", "plain": "A class that the JVM makes in memory while the program runs, for example for a lambda."},
  {"term": "Time to first request", "plain": "The time from the launch to the first correct answer, measured from outside."},
  {"term": "RSS", "plain": "Resident set size: the memory of a process that is in RAM now."},
  {"term": "Committed memory", "plain": "The memory that the JVM asked the operating system for. It is not all in RAM."}
 ],
 "explain_back": {
  "prompt": "A person on your team says: \"Our service starts in 0.9 seconds and needs 180 MB. The first number is from its log, and the second is the heap from the dashboard.\" Explain what each number leaves out, and what you measure in its place.",
  "answer": "The 0.9 seconds are from a clock inside the process. It does not count the start of the process, and it stops before the first request, which loads its own classes. Our users see the time from the launch to the first correct answer. So I start the service 15 times, ask its health check from outside, and take the middle value. The heap is only one part of the process. The classes, the machine code, the stacks and the tables of the garbage collector come on top. The limit of the container counts the memory in RAM, so I read the RSS with `ps`. If it is too high, I use Native Memory Tracking to see which part is large."
 },
 "deeper": {
  "minutes": 8,
  "body": "Where does your own service spend its start? The log of the class loads is also a timeline, because each line starts with a time. Three commands help:\n\n```bash\njava -Xlog:class+load:file=load.txt -jar app.jar\ngrep -c ' source: ' load.txt\ngrep ' source: ' load.txt | sed -E 's/.*source: //; s/ .*//' | sort | uniq -c | sort -rn | head\n```\n\nThe last one gives the same list as `ClassSourcesDemo`, with one line for each JAR. A JAR that you did not expect is a good place to start.\n\nA second good list is the number of classes for each package. If it has many classes of `sun.security.ssl` before the first request, something makes an encrypted client or server at the start.\n\nFrameworks have an answer to all this work: do it in the build. A program indexes the classes and writes plain code that makes the objects, so a start looks for nothing. Quarkus does this. The lesson on native image and the capstone with the container come back to this idea."
 },
 "sources": [
  {"title": "The java command (JDK 25): -Xlog, class data sharing, AlwaysPreTouch", "url": MAN},
  {"title": "globals.hpp (JDK 25): the flag BytecodeVerificationLocal", "url": GLOB},
  {"title": "Java Language Specification 12.4: Initialization of Classes and Interfaces", "url": JLS},
  {"title": "Java Virtual Machine Specification, chapter 5: Loading, Linking, and Initializing", "url": "https://docs.oracle.com/javase/specs/jvms/se25/html/jvms-5.html"},
  {"title": "Quarkus guide: Measuring performance", "url": QK}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/boot01_stage.py)
from boot01_stage import STAGE
L["stage"] = STAGE
save(L, 5.9)
