"""Lesson perf-06, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/perf-06.py

Each output in this lesson comes from a run of a lab demo on the test Mac (Apple M2 Max, 12 cores, macOS 27.0.1,
OpenJDK 25.0.5, Kotlin 2.4.21; async-profiler is not on this Mac). The runs, the sources and the
choice of each figure are in brief/retrofit/perf-06.md.
"""
import json, pathlib, re, sys, textwrap
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, compare, figure, flow, sequence, tw

UNIT = "l06"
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

AP = "https://github.com/async-profiler/async-profiler"
MODES, ENG, FLAME = (AP + "/blob/master/docs/" + x for x in ("ProfilingModes.md", "CpuSamplingEngines.md", "FlamegraphInterpretation.md"))
GREGG = "https://github.com/brendangregg/FlameGraph"
JEP = "https://openjdk.org/jeps/518"

# ------------------------------------------------------------------ part 1
S0 = """Do not put timers into your code to find the slow line. Look at the program many times, and count what you see.

This is the busiest step of the report service. It is correct, and three lines of it cost much:

""" + pair(jv("SlowReport", "static long readingSeconds", "return seconds;") + "\n}", kt("ProfileMe", "fun kReadingSeconds", "return seconds") + "\n}") + """

A sampling profiler finds them. It is a loop with three steps:

1. Wait, for example for 10 ms.
2. Take the call stack of each thread. This is the list of methods that the thread is in now, from `Thread.run` to the method at the top.
3. Add 1 to the count of this stack.

If a method is in 30% of the samples, the thread was in it for about 30% of the time.

`PoorMansProfiler` is such a loop in 40 lines. It uses `Thread.getStackTrace()`, and it watches two threads for 4 seconds:

```text
400 samples; top frames:
   33.0%  java.lang.String.split
   15.5%  java.util.Formatter$FormatSpecifier.print
   11.5%  java.util.Formatter.parse
   11.3%  java.util.regex.Pattern.compile
```

A frame is one method on the stack. These are the frames at the top, so they did the work at this moment. That is called self time. The time of a method with all methods that it calls is the inclusive time.

The profiler writes one line for each different stack: the frames with `;` between them, and then the count. This text format has the name collapsed stacks.

The shares are not exact. In four runs, `split` had 20% to 33%. With some hundreds of samples, read the order, and not the last digit.

Next action: run the box below, and say which of the three costly lines each top frame belongs to."""
L0 = "A sampling profiler in four stages. Wait 10 milliseconds. Take the stack of each thread. Add 1 to the count of this stack. At the end, write one line for each stack."
F0 = [("Wait", "10 ms", "stone"), ("Take the stack", "of each thread", "sky"), ("Add 1", "to this stack", "acc"), ("Write lines", "stack and count", "mint")]
FIG0 = figure("A profiler counts stacks, and it measures no time",
              "The way of one sample. The first three stages come again and again, and the last one comes at the end.",
              flow(L0, F0), flow(L0, F0, wide=False),
              "The stages are in `PoorMansProfiler`. It took 354 to 446 samples in 4 seconds on the test Mac, JDK 25.0.5.")

# ------------------------------------------------------------------ part 2
S1 = """Do not trust the top frame of a profiler that uses `getStackTrace()`. It sees a thread only where the thread can stop.

Compiled code cannot stop at each instruction. It has some places for that, called safepoints: for example at the end of a method, or at the jump back in a loop. When somebody asks for the stack, the thread goes on to the next safepoint. Only there the JVM can read the stack.

So the sample says where the thread stopped, and not where it was. This error is called safepoint bias.

`BiasDemo` shows it. Two profilers watch the same four threads at the same time. The demo takes only the stacks with `String.split`, and prints the frame at the top:

```text
getStackTrace(), 208 samples in split:
   95.7%  java.lang.String.split
    2.9%  java.lang.StringLatin1.newString
    1.0%  java.util.Arrays.copyOfRange
JFR, 221 samples in split:
   63.3%  java.lang.String.split
   36.2%  java.util.Arrays.copyOf
    0.5%  java.lang.String.charAt
```

`split` builds an array, and `Arrays.copyOf` copies it. JFR finds more than a third of the samples there. The profiler with `getStackTrace()` does not have `copyOf` in its first three lines. C2 copied this method into `split`, and the copy has no place to stop. The thread stops later, when it is back in `split`, so `split` gets the blame.

JFR works in a different way. It notes the exact place at the moment of the sample. The JVM reads the rest of the stack a little later, at a safepoint. This is new in JDK 25, and its name is cooperative sampling. JEP 518 says that a small bias stays, for example in an intrinsic.

Both profilers agree that `split` is expensive with all that it calls. The bias is about the frame at the top. So inclusive time is safer than self time.

Next action: run the box below, and compare the two lists."""
R1 = [("getStackTrace()", 95.7, "95.7%", "stone"), ("JFR", 63.3, "63.3%", "stone")]
L1 = "The share of the samples in split that have split itself at the top. With getStackTrace: 95.7 percent. With JFR: 63.3 percent."
FIG1 = figure("`getStackTrace()` blames `split` for the work of a method inside it",
              "Of all samples with `split` on the stack: how many have `split` itself at the top?",
              bars(R1, 100, L1, 0), bars(R1, 100, L1, 0, wide=False),
              "From the first of three runs of `BiasDemo` on the test Mac, JDK 25.0.5. The other runs: 87.5% and 95.0%, against 56.0% and 59.5%.")

# ------------------------------------------------------------------ part 3 (the video is at this index)
S2 = """Read the width first. In a flame graph, a wide box is a method that was in many samples.

A flame graph is a drawing of collapsed stacks. `FlameDemo` runs the report step for 5 seconds, takes the samples of JFR, and draws one. You need no other tool. Open its file in a browser.

Each box is a frame. A box stands on the method that called it. Three rules are enough to read it:

1. The width is the number of samples with this frame at this place. The same frames on the same box become one box.
2. Left to right is the alphabet, and not the time. A box on the left did not run first.
3. The free top edge of a box is self time. There, the method did the work itself.

The figure has the numbers of one run with 607 samples. `readingSeconds` is in 602 of them, so it is almost as wide as the graph. But its top edge is full of other boxes. It does little work itself, and it calls three expensive methods:

```text
607 samples. The boxes on top of readingSeconds:
   34.6%  java.lang.String.format
   32.3%  java.lang.String.split
    2.5%  java.util.regex.Matcher.matches
   29.3%  java.util.regex.Pattern.compile
    0.2%  readingSeconds itself
```

`format` is at the left, because `java.lang.String.format` comes before `java.lang.String.split` in the alphabet. In the code, it runs last.

Now find the line to change. Start at a wide box at the top, and go down to the first box with your own code. Here it is always `readingSeconds`. You cannot make `String.format` faster. But you can stop calling it when the debug log is off.

Next action: run the box below, open the file, and put your mouse on the widest boxes."""
KIDS = [("String.format", "format", 210, "acc"), ("String.split", "split", 196, "peach"), ("Pattern.compile", "compile", 178, "butter")]
L2 = "A flame graph with three levels. At the bottom, SlowReport.hammer with 607 samples. On it, readingSeconds with 602. On top of it, from left to right by the alphabet: String.format with 210, String.split with 196, Pattern.compile with 178. A narrow box for Matcher.matches stands before Pattern.compile."
def flame(wide):
    W, x0, x1, h = (700, 10, 690, 46) if wide else (340, 8, 332, 46)
    s = Svg(W, 3 * h + 34, L2)
    u = (x1 - x0) / 607
    s.card(x0, 2 * h + 4, 607 * u, h - 2, "the loop of the thread", "stone", sub="607 samples")
    s.card(x0, h + 4, 602 * u, h - 2, "readingSeconds", "sky", sub="602 samples")
    x = x0
    for name, short, n, hue in KIDS:
        if short == "compile":                       # Matcher.matches, 15 samples, stands between split and compile
            s.rect(x, 4, 15 * u - 1, h - 2, "card mint", rx=2); x += 15 * u
        s.card(x, 4, n * u - 2, h - 2, name if wide else short, hue, sub=f"{n} samples" if wide else str(n))
        x += n * u
    s.text(W / 2, 3 * h + 24, "left to right: the alphabet, and not the time" if wide else "left to right: the alphabet", "cap")
    return s.svg()
FIG2 = figure("Three calls fill the top of `readingSeconds`, so the work is in them",
              "The three widest levels of the flame graph of `FlameDemo`. The narrow box is `Matcher.matches`, with 15 samples.",
              flame(True), flame(False),
              "From one run of `FlameDemo` on the test Mac, JDK 25.0.5: 607 samples in 5 seconds with much other work on the Mac. Four runs gave 517 to 1,127 samples, and the same three boxes.")

# ------------------------------------------------------------------ part 4
S3 = """Ask first: does the thread work, or does it wait? A CPU profile cannot see a thread that waits.

A CPU profile takes samples only of threads that run on a processor. A wall profile takes samples of each thread, in each state: it works, it sleeps, or it waits. The name comes from the clock on the wall.

`CpuOrWallDemo` has one thread that writes reports. It asks the document store, which answers after 8 ms. Then it works on the answer for about one millisecond. Both profiles watch the same 4 seconds:

```text
cpu    work 100%   (34 samples)
wall   askStore 87%  work 13%   (286 samples)
```

The CPU profile says: all the time is in `work`. This is true for the processor. But a user who waits for the report does not care about the processor. For the user, 87% of the time is in `askStore`.

Look at the number of samples too. 34 samples in 4 seconds means that this thread was almost never on a processor. That is the first sign of a wait.

| Question | Profile |
|---|---|
| Why is the processor at 100%? | CPU |
| Why does one request take so long? | wall |

A wall profile has a problem too. A service has many threads that wait for work, and each one gets samples. So look at one thread, or at the threads of one kind.

Our wall profile comes from `getStackTrace()`. The bias of part 2 is no problem here, because a thread that sleeps has already stopped. JFR has the waits too, as events with a duration.

Next action: run the box below, and say which number a user feels."""
W3 = [("cpu", 0, 100), ("wall", 87, 13)]
L3 = "Two profiles of the same thread. In the CPU profile, 100 percent of the samples are in work. In the wall profile, 87 percent are in askStore, and 13 percent in work."
def shares(wide):
    W, x0, x1 = (700, 60, 690) if wide else (340, 48, 332)
    s = Svg(W, 112, L3)
    for i, (name, store, work) in enumerate(W3):
        y, u = 8 + i * 50, (x1 - x0) / 100
        s.text(8, y + 25, name, "lbl", "start")
        if store:
            s.card(x0, y, store * u - 2, 38, f"waits for the store {store}%" if wide else f"waits {store}%", "acc")
            s.rect(x0 + store * u, y, work * u, 38, "card sky")
            s.text(x0 + (store + work / 2) * u, y + 24, f"{work}%" if wide else str(work), "cap sm")
        else:
            s.card(x0, y, work * u, 38, f"works {work}%", "sky")
    return s.svg()
FIG3 = figure("The CPU profile does not have the wait that fills 87% of the time",
              "The samples of one thread in the same 4 seconds, in two kinds of profile.",
              shares(True), shares(False),
              "From `CpuOrWallDemo` on the test Mac, JDK 25.0.5. In four runs, the wait had 85 to 87% of the wall samples. Its share of the CPU samples was 0 to 2%.")

# ------------------------------------------------------------------ part 5
S4 = """Take samples of memory when the garbage collector has much work. The drawing is the same, and the width is now bytes.

In this kind of profile, a sample is one new object that got memory. JFR has an event for it, `jdk.ObjectAllocationSample`. Each event has a weight: the bytes since the last sample of this thread.

`FlameDemo` can draw it. Give it the word `alloc`:

```text
4,998 samples. The boxes on top of readingSeconds:
    2.6%  [Ljava.lang.Object;
   31.0%  java.lang.String.format
   34.9%  java.lang.String.split
   28.7%  java.util.regex.Pattern.compile
    2.9%  java.util.regex.Pattern.matcher
```

The same three lines of the code cost the most here too. That is common: to make an object takes time, and to fill it takes more.

There is one difference to the CPU graph. The box at the top of each stack is not a method. It is the class of the object. In this run, 33% of the bytes were in `[B`, and 13% in `java.lang.String`. `[B` is the name of the JVM for `byte[]`. A `String` keeps its text in such an array.

`[Ljava.lang.Object;` is an `Object[]`. It stands directly on `readingSeconds`, because your line makes it. `String.format` takes its arguments in an array, so the compiler writes code that makes one.

An object that C2 left out is not here. It never got memory, so it costs nothing.

Next action: run the box below, and find the widest box at the top of `String.split`."""

# ------------------------------------------------------------------ part 6
S5 = """Use async-profiler when you need more than JFR gives: more samples, the code of the JVM itself, or the code of the operating system.

async-profiler is a free tool, and not a part of the JDK. It is not on the test Mac, so nothing in this part is measured. The source is its own documentation, for version 4.6.

It asks the operating system for a signal after each few milliseconds of work. In the signal, it reads the stack at the exact instruction. So it does not have the bias of part 2. It also shows frames that are not Java: the garbage collector, the compilers C1 and C2, and the kernel of Linux.

You start it from a second terminal. `<pid>` is the number of the process:

```bash
asprof -d 5 -f cpu.html <pid>
```

This takes samples for 5 seconds, and writes a flame graph that you can click and search. The option `-e` changes what a sample is:

| Option | One sample is | For this question |
|---|---|---|
| `-e cpu` | a thread that runs | Why is the processor busy? |
| `-e wall -t` | a thread in each state | Why does the request take so long? |
| `-e alloc` | memory for a new object | Who makes the garbage? |
| `-e lock` | a wait for a lock | Which lock stops my threads? |

The first three are the profiles that you made in this lesson. `-t` draws each thread separately. With `-o collapsed`, you get the stacks as text, in the format of part 1.

In a container, Linux often forbids the signal that `cpu` uses. Then the tool changes to a timer, `ctimer`, and the frames of the kernel are missing. On a Mac, it always uses a timer, and it is less exact.

JFR is in each JDK and can run all the time. So begin with JFR, and use async-profiler for the deep search.

Next action: run `ProfileMe` in the box below. If you have async-profiler, point it at the process."""
CF = "performance/build/flame-cpu.collapsed"
AWK = f"awk '{{n=$NF; k=split($1,f,\";\"); s[f[k]]+=n}} END {{for (x in s) print s[x], x}}' {CF} | sort -rn | head -4"
MINE = f"awk 'match($0, /readingSeconds;[^; ]*/) {{s[substr($0, RSTART + 15, RLENGTH - 15)]+=$NF}} END {{for (x in s) print s[x], x}}' {CF} | sort -rn"

L = {
 "id": "perf-06", "format": 2,
 "title": "async-profiler and flame graphs",
 "minutes": 72,
 "goal": "By the end, you can read a flame graph and find the line to change. You can say what a sample is, and choose between a CPU, a wall and an allocation profile. You know why a simple profiler blames the wrong method, and when to use async-profiler.",
 "before": [{"id": "perf-05", "idea": "JFR takes samples of threads that run, and writes them as events with a stack trace."},
            {"id": "perf-02", "idea": "C2 copies short methods into their callers, so in machine code there is often no call."}],
 "warmup": {
  "q": "In a flame graph, the box of `String.format` is to the left of `Pattern.compile`, on the same box. What does this tell you?",
  "options": ["`String.format` ran before `Pattern.compile`", "`String.format` is the slower one of the two", "Only that its name comes first in the alphabet", "`Pattern.compile` was called by `String.format`"],
  "answer": 2,
  "why": "Boxes on the same level are sorted by name. Only the width says something about time. A method that was called is above its caller, and not next to it."
 },
 "sections": [
  {"h": "A profiler is a loop that counts stacks", "body": S0, "figure": FIG0,
   "refs": [{"title": "FlameGraph: the format of collapsed stacks", "url": GREGG, "kind": "docs"}],
   "try": {"title": "A profiler in 40 lines", "minutes": 4,
    "steps": ["Read `readingSeconds`, and write which of its lines costs the most, in your opinion.",
              "Run the command of the box.",
              "Open `performance/build/poor-man.collapsed`, and find the line with the largest number at its end."],
    "code": demo("PoorMansProfiler"),
    "expect": "About 400 samples. `String.split`, two methods of `Formatter` and `Pattern.compile` are at the top, in an order that changes. The Kotlin twin has the `split` of Kotlin at the top, `StringsKt__StringsKt.split`."}},
  {"h": "Safepoint bias: the wrong method gets the blame", "body": S1, "figure": FIG1,
   "refs": [{"title": "JEP 518: JFR Cooperative Sampling", "url": JEP, "kind": "read"}],
   "try": {"title": "Two profilers, one program", "minutes": 4,
    "steps": ["Run the command of the box. It takes 5 seconds.",
              "Find `Arrays.copyOf` in both lists.",
              "Say what the second list tells you about `split`, and the first one does not."],
    "code": demo("BiasDemo"),
    "expect": "`split` has about 90% or more in the first list, and about 60% in the second. `Arrays.copyOf` has 36% to 42% in the list of JFR. In Kotlin, it has about a quarter."}},
  {"h": "The flame graph: width is samples, left to right is the alphabet", "body": S2, "figure": FIG2,
   "refs": [{"title": "How to read a flame graph (async-profiler)", "url": FLAME, "kind": "read"}],
   "try": {"title": "Draw a flame graph with the JDK only", "minutes": 5,
    "steps": ["Run the command of the box. It prints the names of two files.",
              "Open the `.html` file in a browser. Put the mouse on a box to see its full name and its samples.",
              "Find the widest box that has a free top edge. Then go down to `readingSeconds`."],
    "code": demo("FlameDemo"),
    "expect": "Some hundreds of samples: fewer on a busy computer. `String.format`, `String.split` and `Pattern.compile` have about a third each. The file name ends with `flame-cpu.html`, or `flame-cpu-kt.html` for Kotlin."}},
  {"h": "CPU or wall: work or wait", "body": S3, "figure": FIG3,
   "refs": [{"title": "Profiling modes (async-profiler): wall", "url": MODES, "kind": "docs"}],
   "try": {"title": "The same seconds, two answers", "minutes": 4,
    "steps": ["Write the share of `askStore` that you expect in each profile.",
              "Run the command of the box.",
              "Change the 8 in `askStore` to 1, and run it again. Then put the 8 back."],
    "code": demo("CpuOrWallDemo"),
    "expect": "CPU: almost all samples are in `work`. Wall: 85% to 87% are in `askStore`, and 76% to 83% in Kotlin. With a sleep of 1 ms, the wall profile has much more `work`. A few samples can be `other`: the start of the thread."}},
  {"h": "Samples of memory: who makes the garbage", "body": S4,
   "no_figure": "The drawing has the same form as in part 3. The new fact, the class at the top, is one word.",
   "refs": [{"title": "Profiling modes (async-profiler): allocation", "url": MODES, "kind": "docs"}],
   "try": {"title": "A flame graph of bytes", "minutes": 4,
    "steps": ["Write which of the three costly lines makes the most bytes, in your opinion.",
              "Run the command of the box.",
              "Open `flame-alloc.html` in a browser, and look at the boxes with no box on top."],
    "code": demo("FlameDemo", "alloc"),
    "expect": "About 4,200 to 5,000 samples. `format` and `split` had 31% to 38% of the bytes each on the test Mac, and `Pattern.compile` had 24% to 29%. The boxes at the top are classes, for example `[B`."}},
  {"h": "async-profiler: more samples, and the code below Java", "body": S5,
   "no_figure": "Four options with a meaning and a question are a table.",
   "refs": [{"title": "async-profiler: README and downloads", "url": AP, "kind": "docs"}, {"title": "CPU sampling engines (async-profiler)", "url": ENG, "kind": "read"}],
   "try": {"title": "A program that waits for a profiler", "minutes": 5,
    "steps": ["Run the command of the box. It prints its process number, and works for 8 seconds.",
              "If you have async-profiler, run the line `asprof ...` that it prints, in a second terminal, while it works.",
              "If not, look at `flame-cpu.html` from part 3 again. It has the same Java boxes."],
    "code": demo("ProfileMe"),
    "expect": "The number of the process, the line for `asprof`, and after 8 seconds `done`. We did not run `asprof`. Its documentation says that `cpu.html` is a flame graph for a browser. Download it only from its page on GitHub."}}
 ],
 "analogy": "Picture the manager of a restaurant. She wants to know where the evening goes. She does not ask the cooks to write down times. Every ten minutes she looks through the door, and writes one line: \"Ana, soup, cuts onions\". At the end she counts the lines. If a third of them say \"onions\", a third of the evening went there.\n\nNow she has a rule: she may look only when a cook puts the knife down. Then she never sees a cook who cuts. That is safepoint bias.\n\nShe can count only the cooks who work, or also the ones who wait for a delivery. These are the CPU and the wall profile.\n\nThe picture breaks in one place. Her notes are in the order of the evening. A flame graph sorts them by name, and the order is gone.",
 "in_your_world": "Use a flame graph when a service needs too much processor time. Take it under real load, for one minute. A profile of an idle service shows only the start of the JVM.\n\nLook for wide boxes that do nothing for the user. Examples are a log text that nobody reads, and a pattern that is compiled again in each call.\n\nWhen requests are slow and the processor has little to do, do not take a CPU profile. Take a wall profile, or look at the waits in JFR.",
 "mistake": "The usual mistake is to read a flame graph like a time line: \"first it formats, then it splits\". The order on the page is only the alphabet.\n\nThe second mistake is to look at the tallest tower. The height is only the number of calls inside each other. A tall and narrow tower costs almost nothing.\n\nThe fix is one question for each box: how wide is it? Then go down from the wide box to your own code.",
 "compare": {
  "title": "The step that we profile, in Java and in Kotlin",
  "java": {"title": "SlowReport.java", "src": jv("SlowReport", "static long readingSeconds", "return seconds;") + "\n}"},
  "kotlin": {"title": "ProfileMe.kt", "src": kt("ProfileMe", "fun kReadingSeconds", "return seconds") + "\n}"},
  "note": "The profiles are almost the same, but the names are not. `Regex(...)` becomes a box `kotlin.text.Regex.<init>`, and `Pattern.compile` stands on top of it. `split(' ')` is a function of Kotlin, `kotlin.text.StringsKt__StringsKt.split$default`.\n\nA function outside of a class is in a class with the name of the file. So `kReadingSeconds` is `ProfileMeKt.kReadingSeconds` in the graph. Search for `Kt` to find your own code."
 },
 "worked": {
  "title": "From the profile to the line to change",
  "steps": [
   {"say": "Take the profile. `FlameDemo` writes the stacks as text too. With async-profiler, `-o collapsed` gives the same format.",
    "code": run("FlameDemo"), "lang": "bash"},
   {"say": "Add the counts for each frame at the top. This is the self time. On the test Mac, `String.split` and `Arrays.copyOf` were the first two. Both are methods of the JDK, so you cannot change them.",
    "code": AWK, "lang": "bash"},
   {"say": "Go down to the first frame of your own code. Here each stack goes through `readingSeconds`. Add the samples of each method that it calls.",
    "code": MINE, "lang": "bash"},
   {"say": "The list has `format`, `split`, `compile` and `matches`. Each of them is in a line of your code. Now ask for each line: does somebody need this result?",
    "code": jv("SlowReport", "debug(String.format(", "d.id(), d.language()"), "lang": "java",
    "alt_lang": "kotlin", "alt_code": kt("ProfileMe", "kDebug(\"document", ".format(d.id")},
   {"say": "Nobody needs the text, because the debug log is off. Ask first, and format only then. Change one thing, and take the profile again.",
    "code": "if (debugEnabled) debug(String.format(...));", "lang": "java", "alt_lang": "kotlin", "alt_code": "if (kDebugEnabled) kDebug(\"...\".format(...))"}
  ]
 },
 "lab": {
  "title": "Build a flame graph from collapsed stacks",
  "minutes": 18,
  "files": ["labs/performance/src/main/kotlin/workbench/performance/l06/FlameGraph.kt",
            "labs/performance/src/main/kotlin/workbench/performance/l06/FlameNode.kt"],
  "run": "./gradlew :performance:test --tests 'workbench.performance.l06.*'",
  "steps": [
   "Run the tests from the `labs` folder. All five fail. `FlameNode` is complete, and `FlameGraph` is yours.",
   "Write `parse`. A frame name can have a space in it, so look for the last space of the line. An empty line gives `null`.",
   "Write `selfTime` and `inclusiveTime`. In `inclusiveTime`, a frame that is two times in one stack counts one time.",
   "Write `build`. Go through each stack from the root, and add the count to each box on the way.",
   "Write `hottestPath`: from the root, go to the widest child, again and again. Run the tests until all five pass."
  ],
  "hints": [
   "`line.lastIndexOf(' ')` finds the last space. `split(';')` gives the frames.",
   "`map.merge(frame, count, Long::plus)` adds. `frames.toSet()` removes the second one of two equal frames.",
   "`node = node.child(frame)` goes one level up. It makes the box if it is not there. The root gets each count too."
  ],
  "done_when": "All five tests in `FlameGraphTest` pass."
 },
 "drill": {
  "title": "Count stacks from memory",
  "minutes": 6,
  "prompt": "Close this page. Write the loop of a sampling profiler for one thread: it takes a sample each 10 ms, and counts equal stacks in a map. The key is the stack as one line, with the root first. Then say which of the two it is, a CPU profile or a wall profile, and what is wrong with its top frame.",
  "answer": {"lang": "java", "src": "Map<String, Long> stacks = new HashMap<>();\nwhile (worker.isAlive()) {\n    Thread.sleep(10);                                        // wait\n    List<String> frames = new ArrayList<>();\n    for (StackTraceElement f : worker.getStackTrace())       // the top comes first\n        frames.add(f.getClassName() + \".\" + f.getMethodName());\n    if (!frames.isEmpty()) stacks.merge(String.join(\";\", frames.reversed()), 1L, Long::sum);\n}\n// a wall profile: it counts the thread also when it sleeps\n// the top frame has safepoint bias: the place where the thread could stop",
   "alt": {"lang": "kotlin", "src": "val stacks = HashMap<String, Long>()\nwhile (worker.isAlive) {\n    Thread.sleep(10)                                         // wait\n    val frames = worker.stackTrace.map { \"${it.className}.${it.methodName}\" }   // the top comes first\n    if (frames.isNotEmpty()) stacks.merge(frames.reversed().joinToString(\";\"), 1L, Long::plus)\n}\n// a wall profile: it counts the thread also when it sleeps\n// the top frame has safepoint bias: the place where the thread could stop"}}
 },
 "recap": [
  "A sampling profiler takes the stack of each thread many times, and counts equal stacks.",
  "`getStackTrace()` sees a thread only at a safepoint. So the frame at the top is often wrong. JFR and async-profiler note the exact place.",
  "In a flame graph, the width is the number of samples, and left to right is the alphabet. Go down from a wide box to your own code.",
  "A CPU profile shows work, and a wall profile shows waits too. An allocation profile shows bytes.",
  "JFR is in the JDK. async-profiler is a separate tool with more samples, and it shows the JVM and the kernel too."
 ],
 "quiz": [
  {"q": "A report takes 120 ms, and almost all of this is a wait for the document store. The CPU flame graph shows no sign of it. What do you use?",
   "options": ["A CPU profile with two times as many samples", "A wall profile of the threads that write reports", "An allocation profile of the same minute", "The same graph, but from the top to the bottom"], "answer": 1,
   "why": "A thread that waits is not on a processor, so a CPU profile never sees it. A wall profile takes samples in each state. In our demo, the wait was 85 to 87% of the wall samples."},
  {"q": "A box is very wide, and other boxes cover its full top edge. What does this say about the method?",
   "options": ["It does the work itself, in its own code", "It is called more often than all others", "The methods that it calls do the work", "It ran with no stop at a safepoint"], "answer": 2,
   "why": "The width has the samples of all boxes above. The free top edge is the self time, and here there is none. Look at the wide boxes on top, and ask if you need these calls."},
  {"q": "A home-made profiler with `getStackTrace()` says that `String.split` does 95% of the work itself. JFR says 60%. Which one is nearer to the truth, and why?",
   "options": ["JFR, because it notes the place where the thread was", "The home-made one, because it stops the thread first", "Both are equal, because each has some hundreds of samples", "The home-made one, because JFR does not know inlined methods"], "answer": 0,
   "why": "`getStackTrace()` gets its answer at the next safepoint. A method that C2 copied in has often no such place, so its caller gets the blame. JFR notes the exact instruction, and it knows the inlined methods."},
  {"q": "Method A is a tower of 40 narrow boxes. Method B is one box with half the width of the graph. Where do you start?",
   "options": ["With A, because it makes the most calls", "With A, because its boxes are at the top", "With both, because each box is one sample", "With B, because it is in half of all samples"], "answer": 3,
   "why": "The height is only the number of calls inside each other. B is in half of the samples, so it has about half of the time."},
  {"q": "A view of JFR says that `Arrays.copyOfRange` makes the most objects. Where do you find the line to change?",
   "options": ["In the source code of `Arrays.copyOfRange`", "In the first frame of your own code, lower in the same stacks", "In the garbage collector log of the same minute", "In the box to the left of it in the graph"], "answer": 1, "from": "perf-05",
   "why": "The method of the JDK made the object, but your code asked for it. In a flame graph you go down from the box at the top until you see your own package."}
 ],
 "flashcards": [
  {"front": "What does a sampling profiler do?", "back": "It takes the stack of each thread many times, and counts equal stacks."},
  {"front": "Self time and inclusive time: what is the difference?", "back": "Self: the frame is at the top. Inclusive: the frame is anywhere on the stack."},
  {"front": "What is safepoint bias?", "back": "A profiler sees a thread only where it can stop, so the wrong frame is at the top."},
  {"front": "What does the width of a box in a flame graph mean?", "back": "The number of samples with this frame at this place."},
  {"front": "What does left to right in a flame graph mean?", "back": "Only the alphabet. It has nothing to do with time."},
  {"front": "CPU profile or wall profile for a slow request that waits?", "back": "Wall. A CPU profile has only threads that run."},
  {"front": "What is at the top of the stacks in an allocation profile?", "back": "The class of the new object, for example `[B`, which is `byte[]`."}
 ],
 "terms": [
  {"term": "Sample", "plain": "One look at a thread: its call stack at this moment."},
  {"term": "Frame", "plain": "One method on a call stack."},
  {"term": "Collapsed stacks", "plain": "A text with one line for each different stack and its count."},
  {"term": "Self time", "plain": "The samples with this method at the top."},
  {"term": "Inclusive time", "plain": "The samples with this method anywhere on the stack."},
  {"term": "Safepoint", "plain": "A place in compiled code where the JVM can stop a thread and read its stack."},
  {"term": "Flame graph", "plain": "A drawing of stacks as boxes. The width is the number of samples."},
  {"term": "Wall profile", "plain": "Samples of threads in each state, also when they wait."}
 ],
 "explain_back": {
  "prompt": "A person on your team reads a flame graph: \"`String.format` is on the left, so it runs first. The tower on the right is the tallest, so it is the slowest.\" Explain what is wrong.",
  "answer": "Both are wrong. Left to right is only the alphabet: `java.lang.String.format` comes before `java.lang.String.split`. In our code, the format even runs last. The height is the number of calls inside each other, and it says nothing about time. Only the width counts: it is the number of samples with this method. So I look for a wide box, and I look if its top edge is free. Then I go down to the first method of our own code, and ask if we need this call."
 },
 "deeper": {
  "minutes": 8,
  "body": "Look at the part of `FlameDemo` that builds the boxes. It is the method `add` with ten lines, and it is also the heart of the lab. The boxes are in a `TreeMap`, and this is the only reason for the order by name.\n\nThe first flame graph tool is a script with the name `flamegraph.pl`. Its first comment says that the order from left to right has no meaning. It reads the file `flame-cpu.collapsed` of this lesson.\n\nTo see two graphs of the same program side by side, make one before a change and one after it. Compare the shares, and not the numbers of samples. A busy computer gives fewer samples: our four runs had 517 to 1,127."
 },
 "sources": [
  {"title": "async-profiler: README and downloads", "url": AP},
  {"title": "Profiling modes (async-profiler)", "url": MODES},
  {"title": "CPU sampling engines (async-profiler)", "url": ENG},
  {"title": "FlameGraph (Brendan Gregg)", "url": GREGG},
  {"title": "JEP 518: JFR Cooperative Sampling", "url": JEP}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/perf06_stage.py)
from perf06_stage import STAGE
L["stage"] = STAGE
save(L, 6.0)
