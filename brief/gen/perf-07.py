"""Generator of content/lessons/perf-07.json (format 2). Run: python3 brief/gen/perf-07.py"""
import json, pathlib, re, sys, textwrap
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, compare, figure, flow, sequence, tw

UNIT = "l07"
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

REC = "https://docs.oracle.com/en/java/javase/25/docs/api/jdk.jfr/jdk/jfr/consumer/RecordingFile.html"
TMX = "https://docs.oracle.com/en/java/javase/25/docs/api/jdk.management/com/sun/management/ThreadMXBean.html"
PROF = "https://raw.githubusercontent.com/openjdk/jmh/master/jmh-samples/src/main/java/org/openjdk/jmh/samples/JMHSample_35_Profilers.java"

# ------------------------------------------------------------------ part 1 (the video is at this index)
S0 = """Look at the slowest calls and at the number of garbage collections. The call in the middle is fast, so it hides the problem.

This is the report step that people call slow, "but only sometimes":

""" + pair(jv("ReportVariants", "static long slow(", "return seconds;") + "\n}", kt("ReportInvestigation", "fun ktSlow(", "return seconds") + "\n}") + """

`ReportInvestigation` runs it on four threads for 3 seconds, in a JVM with a heap of 256 MB. It measures each call. On the test Mac:

```text
slow: 3,759,888 calls/s  p50 <700ns  p99 <2100ns  p99.9 <9800ns  p99.99 <42100ns  GCs 170 (110 ms)
```

Sort all calls from fast to slow. The p50 is the call in the middle. Of 100 calls, 99 are faster than the p99. Of 10,000 calls, only one is slower than the p99.99. The rare slow calls are the tail.

Here the p50 is 0.7 microseconds, and the p99.99 is 42. So one call in 10,000 takes 60 times as long as the call in the middle. A user who gets that call does not care about the p50.

Now look at the end of the line: 170 garbage collections (GCs) in 3 seconds. Each call makes new objects. When the part of the heap for new objects is full, the JVM stops all threads of the program, and takes the dead objects away. This stop is a GC pause.

That gives us a suspect: a slow call is perhaps a call that had to wait for a pause. At this point it is only an idea. The next part tests it.

Do not use the slowest call of all as your number. It changes much from run to run, and a thread that waits for a core also makes it long.

Next action: run the box below, and write down four numbers: the p50, the p99.99, the calls in one second and the GCs."""
ROWS0 = [("p50", 0.7, "0.7 µs", "sky"), ("p99", 2.1, "2.1 µs", "sky"), ("p99.9", 9.8, "9.8 µs", "sky"), ("p99.99", 42.1, "42.1 µs", "sky")]
L0 = "Four bars. The p50 is 0.7 microseconds, the p99 is 2.1, the p99.9 is 9.8 and the p99.99 is 42.1."
FIG0 = figure("One call in 10,000 takes 60 times as long as the call in the middle",
              "The time that a given share of the calls stays under, in microseconds. The bars are to scale.",
              bars(ROWS0, 43, L0, 3), bars(ROWS0, 43, L0, 3, wide=False),
              "From the first run of `ReportInvestigation` with `slow` on the test Mac, JDK 25.0.5. 1,000 ns are 1 microsecond (µs).")

# ------------------------------------------------------------------ part 2
S1 = """Test your suspect before you change code. Write down when each slow call ran, and compare it with the times of the GC pauses.

JFR writes each pause with its start and its length. `PauseDemo` also writes down the start and the end of each call over 0.5 ms. Then it asks for each slow call: was there a pause at the same time?

```text
8,604,276 calls, 130 GC pauses
calls over 0.5 ms: 507, and 475 of them met a GC pause
```

Of 507 slow calls, 475 ran during a pause. That is 94 of 100. These calls are very rare: one in 17,000, so they are even behind the p99.99. But each of them is more than 700 times as slow as the p50.

So the suspect is correct. The report step does not get slow by itself. A pause starts in the middle of a call, and the call waits until it ends.

This also tells you what helps. A faster `split` does not make the pause shorter. Fewer new objects make the pauses rare.

Why so many pauses? The step makes about 2,400 bytes of new objects for each call. The program of part 1 does almost four million calls in one second. That is 9 GB of new objects per second, and the heap has 256 MB.

What if most slow calls meet no pause? Then look for a different cause: a lock, a call to a different service, or a computer with too much work. The lesson on JFR shows how to see locks and waits on the same clock.

Next action: run the box below, and look at the second line."""
def pausefig(met):
    def draw(s, x, y):
        s.text(x + 4, y + 20, "call", "cap", "start")
        if met:
            s.rect(x + 50, y + 2, 60, 28, "bar sky", rx=3)
            s.line(x + 114, y + 16, x + 242, y + 16, "ln-b")
            s.rect(x + 246, y + 2, 60, 28, "bar sky", rx=3)
            s.card(x + 112, y + 50, 132, 32, "GC pause", "acc")
        else:
            s.rect(x + 50, y + 2, 120, 28, "bar sky", rx=3)
        s.text(x + 4, y + 70, "JVM", "cap", "start")
    return draw
L1 = "The same call two times. With no GC, it runs from its start to its end. With a GC pause in the middle, it stops, waits for the end of the pause, and then does the second half."
A1, B1 = ("No GC pause", pausefig(False)), ("A pause in the middle of the call", pausefig(True))
FIG1 = figure("The slow call does the same work, and it waits for the pause",
              "One call of the report step, with the time from left to right.",
              compare(L1, 92, A1, B1), compare(L1, 92, A1, B1, wide=False),
              "Not to scale: the call takes about a microsecond, and a pause takes about 0.6 milliseconds here.")

# ------------------------------------------------------------------ part 3
S2 = """Ask JFR which code makes the new objects, and then go down the stack to your own code. The method at the top belongs to the JDK, and you cannot change it.

The demo wrote a recording. This view of it shows who makes objects, shortened:

```text
$ jfr view allocation-by-site performance/build/report-slow.jfr
java.util.Formatter.parse(String)                             18.57%
java.util.Arrays.copyOfRange(byte[], int, int)                16.81%
java.util.regex.Pattern$BitClass.<init>()                     12.11%
```

That is correct, and it does not help yet. Each of these samples has a full stack. Go down from the top until you see the first method of your own code. That line is the one to change.

`ReportInvestigation` does this for all samples. This is the center of it:

""" + pair(jv("ReportInvestigation", "for (RecordedFrame f", "break;") + "\n    }\n}", kt("ReportInvestigation", "val frame = e.stackTrace", "weight.merge")) + """

`weight` says how many bytes a sample stands for. The result for the slow step, with the code of each line:

```text
47.7%  slow line 21    String.format(...) for the log
27.5%  slow line 17    Pattern.compile(...)
24.9%  slow line 19    d.text().split(" ")
```

JFR takes samples, so the shares are not exact. In three runs, line 21 had 43 to 48 of 100, line 17 had 24 to 28, and line 19 had 24 to 34. The same three lines came in each run.

`LineCostDemo` gives exact numbers. It runs each suspect alone, and counts the bytes: 880 for the pattern, 832 for the log line and 691 for `split`. The full step needs 2,443. So the real share of the log line is 34%, and not 48%. Trust the samples for the names of the lines, and count the bytes for their order.

An allocation flame graph shows the same thing as a picture. The lesson on flame graphs makes one for this code, with the option `alloc`.

Next action: run the two commands of the box below, and find one line number of `ReportVariants`."""
ST = [("Pattern.compile", "a method of the JDK", "stone"), ("ReportVariants.slow, line 17", "your code: change this", "acc"), ("ReportInvestigation", "the loop of the demo", "stone"), ("Thread.run", "the root", "stone")]
L2 = "One stack of an allocation sample, from the top to the root. At the top is Pattern.compile, a method of the JDK. Under it is ReportVariants.slow, line 17, the first line of your code. Then the loop of the demo, and Thread.run."
def stack(wide):
    W, x, w = (700, 140, 270) if wide else (340, 35, 270)
    s = Svg(W, 4 * 46 + 34 if wide else 4 * 58 + 10, L2)
    for i, (t, n, hue) in enumerate(ST):
        if wide:
            y = 26 + i * 46
            s.card(x, y, w, 38, t, hue)
            s.text(x + w + 16, y + 24, n, "cap", "start")
        else:
            s.card(x, 6 + i * 58, w, 50, t, hue, sub=n)
    if wide:
        s.text(x + w / 2, 16, "top of the stack", "cap")
    return s.svg()
FIG2 = figure("The first frame of your own code names the line to change",
              "The stack of one sample, shortened. The method at the top made the object.",
              stack(True), stack(False),
              "From `jfr print --events jdk.ObjectAllocationSample` on the recording of `ReportInvestigation`, test Mac, JDK 25.0.5.")

# ------------------------------------------------------------------ part 4
S3 = """Change one thing, and measure again. If you change three things at one time, you never know which one helped.

Begin with work that has no use. Two of the three lines do the same kind of useless work: they do again what was done before, or what nobody reads.

- Line 17 compiles the same pattern in each call. Make it one time, in a `static final` field.
- Line 21 makes a text for a log that is off. Ask first if the log is on.

To move work out of the code that runs each time is called hoisting. This is the step after round 1:

""" + pair(jv("ReportVariants", "static final Pattern LANGUAGE", "return seconds;") + "\n}", kt("ReportInvestigation", "val KT_LANGUAGE", "return seconds") + "\n}") + """

The same program, with `hoisted`:

```text
hoisted: 5,345,639 calls/s  p50 <500ns  p99 <1000ns  p99.9 <5600ns  p99.99 <20300ns  GCs 77 (57 ms)
```

The p99.99 went from 42 to 20 microseconds. The GCs went from 170 to 77, so less than half are left. But the program also did 42% more calls in the same time. For one million calls, the GCs went from 15 to 5: only a third is left.

This is a trap in each test with a fixed time. The quicker program does more work in 3 seconds, so its number of GCs looks worse than it is. Always count the GCs for one million calls.

Then look at the lines again:

```text
95.0%  hoisted line 31    d.text().split(" ")
 5.0%  hoisted line 30    LANGUAGE.matcher(...)
```

The order is new. `split` was the smallest of the three costs, and now it is almost all that is left.

Next action: run the box below, and divide the GCs by the millions of calls."""
ROWS3 = [("slow", 15.1, "15.1", "stone"), ("hoisted (round 1)", 4.8, "4.8", "sky"), ("scanned (round 2)", 0.4, "0.4", "sky"), ("noregex (round 3)", 0, "0", "sky")]
L3 = "Four bars for the GCs of one million calls: 15.1 for slow, 4.8 after round 1, 0.4 after round 2 and 0 after round 3."
FIG3 = figure("For the same number of calls, round 1 leaves a third of the GCs",
              "Garbage collections for one million calls of the report step, in the four versions.",
              bars(ROWS3, 16, L3, 1), bars(ROWS3, 16, L3, 1, wide=False),
              "From the first run of each version with `ReportInvestigation` on the test Mac, JDK 25.0.5. In 3 seconds there were 170, 77, 8 and 0 GCs.")

# ------------------------------------------------------------------ part 5
S4 = """Set a budget before you start, and stop when you are under it. The budget of this step is 300 bytes for each call.

Round 2 repairs `split`. The step needs only the number of words, so count the places where a word starts, and make no word:

""" + pair(jv("ReportVariants", "static long countWords(", "return words;") + "\n}", kt("ReportInvestigation", "fun ktCountWords(", "return words") + "\n}") + """

The program with `scanned`:

```text
scanned: 6,716,425 calls/s  p50 <300ns  p99 <700ns  p99.9 <1500ns  p99.99 <8800ns  GCs 8 (12 ms)

99.9%  scanned line 51
```

There are 8 GCs in place of 170, and the p99.99 is 9 microseconds in place of 42.

What is on line 51? `LANGUAGE.matcher(...)` makes a new `Matcher` for each call. The pattern is made one time, but a matcher holds the state of one search. This cost was there from the start, behind the larger ones.

Do we repair it too? It needs 56 bytes, and the budget is 300. So we stop.

There is a round 3 in the demo, with the name `noregex`. It checks the two letters by hand, and makes no object. It has 0 GCs, but its p99.99 is 10 to 11 microseconds, so the slow calls did not get better. For a rule with two letters this is a small change. For a rule with ten cases, the pattern is easier to read, and 56 bytes are a fair price.

Without a budget, you do not know when to stop. Then you change good code for a number that nobody needs.

Next action: run the box below, and find the one line that is left."""

# ------------------------------------------------------------------ part 6
S5 = """Show the result in bytes, and keep it with a test. The time is different in each run, and the bytes of warm code are not.

`ReportBench` measures the four versions with JMH and its GC profiler, on one document of 12 words:

```text
Benchmark           ns/op      error         B/op    error
after1Hoisted       196.3      188.9      832.005    0.004
after2Scanned        78.8       20.9       56.002    0.001
after3NoRegex        41.8       37.4        0.001    0.001
before              588.3      190.3     2464.013    0.002
```

Look at the two columns with the name `error`. The time of `after1Hoisted` is 196 ns, and its error is 189. Its bytes have an error of 0.004. So the bytes are the proof, and the time is only a hint.

A benchmark shows that the repair works today. A test keeps it. The JVM counts the bytes of new objects for each thread, and a test can read this counter:

""" + pair("""var threads = (com.sun.management.ThreadMXBean) ManagementFactory.getThreadMXBean();
long before = threads.getCurrentThreadAllocatedBytes();
for (int i = 0; i < 100_000; i++) sink += report.readingSeconds(ds[i & 1023]);
double perCall = (threads.getCurrentThreadAllocatedBytes() - before) / 100_000.0;
assertThat(perCall).isLessThan(300);""", """val threads = ManagementFactory.getThreadMXBean() as com.sun.management.ThreadMXBean
val before = threads.currentThreadAllocatedBytes
repeat(100_000) { sink += report.readingSeconds(ds[it and 1023]) }
val perCall = (threads.currentThreadAllocatedBytes - before) / 100_000.0
assertThat(perCall).isLessThan(300.0)""") + """

This is an allocation budget test. It fails when a change makes the step expensive again, also on a build computer with much work.

Two rules make it stable:

- Measure warm code. C2 can leave objects out, and before C2 is ready the number is higher. The test of the lab takes the best of ten rounds.
- Leave room. The repaired step needs 56 bytes on JDK 25 and 27, and 128 on JDK 21. So 300 is a better limit than 60.

Next action: run the box below, and compare the two columns with the name `error`."""
ROWS5 = [("before", 2464, "2,464 B", "stone"), ("round 1", 832, "832 B", "sky"), ("the budget", 300, "300 B", "butter"), ("round 2", 56, "56 B", "sky"), ("round 3", 0, "0 B", "sky")]
L5 = "Five bars: 2,464 bytes before, 832 after round 1, the budget of 300, then 56 after round 2 and 0 after round 3."
FIG5 = figure("Two rounds take the step from 2,464 bytes to 56, under the budget of 300",
              "Bytes of new objects for one call, in the four versions, with the budget between them.",
              bars(ROWS5, 2500, L5, 3), bars(ROWS5, 2500, L5, 3, wide=False),
              "From `ReportBench` on the test Mac, JDK 25.0.5. The bytes were the same in three runs.")

# ------------------------------------------------------------------ the record
DIR = f"{SRC}/main/{P}"
V = f"{SRC}/demo/{P}/ReportVariants.java"
L = {
 "id": "perf-07", "format": 2,
 "title": "A performance investigation, start to finish",
 "minutes": 65,
 "goal": "By the end, you can take the sentence \"it is slow, but only sometimes\" and find its cause. You can read the slowest calls and the GC pauses, find the line that makes the objects, and repair one thing at a time. You can also show the result in bytes and keep it with a test.",
 "before": [{"id": "perf-03", "idea": "`-prof gc` gives the bytes of new objects for each call. For warm code, this number stays the same."},
            {"id": "perf-05", "idea": "JFR is a log of the JVM. It writes GC pauses and samples of new objects with one clock."},
            {"id": "perf-06", "idea": "The frame at the top of a stack made the object, and the first frame of your own code is the one to change."}],
 "warmup": {
  "q": "Half of the calls of a report step take under 0.7 microseconds. One call in 10,000 takes more than 42 microseconds. The program had 170 garbage collections in 3 seconds. What do you test first?",
  "options": ["If the slow calls wait for the document store", "If C2 compiles the method in these calls", "If the clock is not exact enough", "If the slow calls ran during a GC pause"],
  "answer": 3,
  "why": "A GC pause stops all threads, so a call that runs at that moment waits. It is rare, and it hits any call: that fits the symptom. `PauseDemo` tests it on the test Mac. Nothing here waits for a document store, and C2 is ready long before the end."
 },
 "sections": [
  {"h": "Start from the symptom: the slowest calls and the GC count, not the average", "body": S0, "figure": FIG0,
   "try": {"title": "See the slow calls yourself", "minutes": 5,
    "steps": ["Read the method `slow` in `ReportVariants.java`. Write which of its lines makes the most objects, in your opinion.",
              "Run the command of the box. It starts a second JVM and takes about 10 seconds.",
              "Run it again. Which of your four numbers moves the most?"],
    "code": demo("ReportInvestigation", "slow"),
    "expect": "On the test Mac, three runs gave a p50 of 0.7 to 0.8 microseconds and a p99.99 of 41 to 57. There were 162 to 177 GCs in 3 seconds. The program also prints a list of lines, which a later part uses. The Kotlin twin has no percentiles: it prints the calls, the GCs and the lines."}},
  {"h": "Test the suspect: do the slow calls meet a pause?", "body": S1, "figure": FIG1,
   "try": {"title": "Compare slow calls with GC pauses", "minutes": 4,
    "steps": ["Write which part of the slow calls met a pause, in your opinion.",
              "Run the command of the box.",
              "Change `ReportVariants.slow` in `PauseDemo.java` to `ReportVariants.noRegex`. Run it again, and then put `slow` back."],
    "code": demo("PauseDemo"),
    "expect": "On the test Mac, 92 to 99 of 100 slow calls met a pause in three runs, and also in Kotlin. With `noRegex`, which makes no objects, there were 0 pauses. Only 4 to 7 calls were over 0.5 ms then. So the slow calls go away with the pauses."}},
  {"h": "JFR names the allocation, and the first frame in your code names the line", "body": S2, "figure": FIG2,
   "refs": [{"title": "RecordingFile (Java SE 25 API)", "url": REC, "kind": "docs"}],
   "try": {"title": "From a method of the JDK to your line", "minutes": 4,
    "steps": ["Run the first box of this page one time, if you did not do it. It writes the recording.",
              "Run the two commands of the box, in the folder `labs`.",
              f"Run `{run('LineCostDemo')}`, and compare the three numbers with the shares."],
    "code": bash("jfr view allocation-by-site performance/build/report-slow.jfr",
                 "jfr print --events jdk.ObjectAllocationSample --stack-depth 12 performance/build/report-slow.jfr | grep 'ReportVariants.slow' | sort | uniq -c"),
    "expect": "The view has methods of the JDK at the top, such as `Formatter.parse`. The second command counts the samples for each line of `slow`. On the test Mac it was 316 samples for line 21, 299 for line 17 and 241 for line 19. The counts and the shares are not the same, because each sample has its own weight. In the Kotlin file, the lines are 21, 22 and 24."}},
  {"h": "Fix one thing, then profile again", "body": S3, "figure": FIG3,
   "try": {"title": "Round 1", "minutes": 4,
    "steps": ["Run the command of the box.",
              "Divide the number of GCs by the number of calls in 3 seconds, in millions. Do the same with your numbers for `slow`.",
              "Read the new list of lines. Which line do you repair now?"],
    "code": demo("ReportInvestigation", "hoisted"),
    "expect": "On the test Mac, three runs gave 77 to 87 GCs and a p99.99 of 13 to 20 microseconds. `split` had 95 of 100 in each run. For one million calls, that is about 5 GCs, against 15 for `slow`."}},
  {"h": "Stop when you are under the budget", "body": S4,
   "no_figure": "One repair and one number against its limit are sentences. The four versions are in the figures of the parts before and after this one.",
   "try": {"title": "Round 2, and the round that you do not need", "minutes": 4,
    "steps": ["Run the command of the box.",
              f"Run `{run('ReportInvestigation', 'noregex')}`.",
              f"Run the Kotlin version: `{run('ReportInvestigationKt', 'scanned')}`. Which function is left?"],
    "code": demo("ReportInvestigation", "scanned"),
    "expect": "On the test Mac, `scanned` had 8 GCs in each of three runs, and a p99.99 of 9 to 12 microseconds. `noregex` had 0 GCs and 10 to 11 microseconds. Its list shows only lines of `documents`, which make the input before the test. In Kotlin, `ktScanned` with line 52 is left: the matcher."}},
  {"h": "Prove it with JMH, then keep it with an allocation budget", "body": S5, "figure": FIG5,
   "refs": [{"title": "ThreadMXBean (Java SE 25 API): the counter for each thread", "url": TMX, "kind": "docs"},
            {"title": "JMHSample_35_Profilers: the GC profiler", "url": PROF, "kind": "read"}],
   "try": {"title": "The proof, in bytes", "minutes": 4,
    "steps": ["Write the bytes that you expect for each of the four versions.",
              "Run the command of the box. It takes about 15 seconds.",
              "Run the Kotlin twin. It reads the counter of the thread, as the test of the lab does."],
    "code": demo("ReportBench"),
    "expect": "On the test Mac, three runs gave the same bytes each time: 2,464, then 832, 56 and 0. The time of `before` was between 490 and 603 ns. The Kotlin twin gave 2,472, 840, 56 and 0."}}
 ],
 "analogy": "Picture a restaurant on a busy evening. Most dishes come in minutes. But sometimes a table waits for half an hour, and the cooks are not slow.\n\nThen somebody sees it. The clean plates are gone, and the full kitchen stops to wash them. Each table that waits for its dish at that moment waits longer. That is the GC pause.\n\nThe plates are the new objects. One cook uses a plate for each word of the order, only to count the words. A waiter writes a nice card for each dish, and throws it away. Use fewer plates, and the kitchen stops less often.\n\nThe picture breaks in one place. In the kitchen, many dirty plates make the work long. For the JVM, dead objects cost almost nothing. The pause gets long from the objects that are still in use.",
 "in_your_world": "You meet this as a message: \"the p99 is bad, and the average is good\". Ask for three things: the percentiles, the number of GC pauses in the same time, and the work of the program in that time.\n\nSearch your hot methods for `String.format`, `split(` and `Pattern.compile(`. Each one makes new objects in each call. Most of them are no problem. In a method that runs for each request, they add up.\n\nIn a pull request, show the numbers of each round alone. Then the reader sees what each change gave.",
 "mistake": "The usual mistake is to change the GC settings first: a larger heap, a different collector. The pauses get rare or short for some weeks, and the cause stays in the code.\n\nThe second mistake is to make all changes at one time, and to report \"40% better on average\". Nobody can say which change helped, and the average never showed the problem.\n\nThe fix: find the line first. Repair one thing, look at the percentiles and at the GCs for one million calls, and then decide again.",
 "compare": {
  "title": "The step after round 2 in Java and in Kotlin",
  "java": {"title": "ReportVariants.java", "src": jv("ReportVariants", "static long scanned(", "return seconds;") + "\n}"},
  "kotlin": {"title": "ReportInvestigation.kt", "src": kt("ReportInvestigation", "fun ktScanned(", "return seconds") + "\n}"},
  "note": "Both versions need 56 bytes for each call on JDK 25: one `Matcher`. `Regex.matches` of Kotlin makes one too. After round 1, Java needs 832 bytes and Kotlin 840. `split(' ')` of Kotlin gives a `List` and not an array.\n\nOne detail of Kotlin can cost you objects. A function type such as `(KtDocument) -> Long` returns an object, and not a plain number. In a hot loop, call the function directly or use an `inline` function, as `ReportBench.kt` does."
 },
 "worked": {
  "title": "Write the text of the pull request",
  "steps": [
   {"say": "Begin with the symptom, and say how you measured it. Without the conditions, the numbers say nothing.",
    "code": "Symptom: one report step in 10,000 takes 42 microseconds, the p50 is 0.7.\n170 GCs in 3 seconds.\nMeasured: 4 threads, heap 256 MB, JDK 25.0.5, Apple M2 Max.", "lang": "text"},
   {"say": "Then show the cause. Name the lines, and say which tool found them.",
    "code": "Cause: 2,464 bytes of new objects for each call.\nJFR, allocation samples, first frame in our code:\n  line 21  String.format for a log that is off   48%\n  line 17  Pattern.compile in each call          28%\n  line 19  split, only to count words            25%\n94 of 100 calls over 0.5 ms ran during a GC pause.", "lang": "text"},
   {"say": "Show each round alone, with the list of lines that was the reason for the next one.",
    "code": "Round 1: pattern in a static field, log text only when the log is on\n  832 bytes, 5 GCs for 1 million calls (before: 15), p99.99 20 microseconds\n  left: split, 95%\nRound 2: count the words with no split\n  56 bytes, 0.4 GCs for 1 million calls, p99.99 9 microseconds\n  left: one Matcher. Under the budget of 300 bytes, so we stop.", "lang": "text"},
   {"say": "End with the proof and with the test that keeps it.",
    "code": "Proof: JMH with -prof gc, 2,464 -> 56 B/op, the same in 3 runs.\nTest: DocumentReportTest fails above 300 bytes for each call.", "lang": "text"}
  ]
 },
 "lab": {
  "title": "Bring the report step under its allocation budget",
  "minutes": 15,
  "files": [f"{DIR}/DocumentReport.java"],
  "run": "./gradlew :performance:test --tests 'workbench.performance.l07.*'",
  "steps": [
   "Run the tests from the `labs` folder. Three of the four pass. The budget test fails: the step needs about 2,380 bytes for each call, and the limit is 300.",
   "Round 1: compile the pattern one time, and make the log text only when `log.isDebugEnabled()` is true. Run the tests. The budget test still fails, now with about 750 bytes.",
   "Round 2: count the words with no `split`. Look for the places where a word starts.",
   "Run the tests until all four pass. The other three keep the reading times, the error and the log text as they were."
  ],
  "hints": [
   "A pattern in a `static final` field is made one time. The `Matcher` is still new in each call, and that is good enough for this budget.",
   "Keep a `boolean inWord`. A character that is not a space begins a word when `inWord` was false.",
   "Do not change the text of `String.format`. Put the full call into the `if`."
  ],
  "done_when": "All four tests in `DocumentReportTest` pass."
 },
 "drill": {
  "title": "The steps of an investigation, from memory",
  "minutes": 5,
  "prompt": "Close this page. Write the steps from \"the p99.99 is bad\" to a change that is merged. For each step, write the tool and the number that you look at. Then write the center of an allocation budget test.",
  "answer": {"lang": "java", "src": "// 1. Symptom:  percentiles and the number of GCs, under a real load\n// 2. Suspect:  JFR, do the slow calls meet a GC pause?\n// 3. Line:     JFR, allocation samples by the first frame of our code\n// 4. Repair:   one change, then steps 1 and 3 again, GCs for one million calls\n// 5. Stop:     when the bytes for each call are under the budget\n// 6. Proof:    JMH with -prof gc, B/op before and after\n// 7. Keep it:  a test\nvar threads = (com.sun.management.ThreadMXBean) ManagementFactory.getThreadMXBean();\nlong before = threads.getCurrentThreadAllocatedBytes();\nfor (int i = 0; i < 100_000; i++) sink += step(documents[i & 1023]);\ndouble perCall = (threads.getCurrentThreadAllocatedBytes() - before) / 100_000.0;\nassertThat(perCall).isLessThan(300);",
   "alt": {"lang": "kotlin", "src": "// 1. Symptom:  percentiles and the number of GCs, under a real load\n// 2. Suspect:  JFR, do the slow calls meet a GC pause?\n// 3. Line:     JFR, allocation samples by the first frame of our code\n// 4. Repair:   one change, then steps 1 and 3 again, GCs for one million calls\n// 5. Stop:     when the bytes for each call are under the budget\n// 6. Proof:    JMH with -prof gc, B/op before and after\n// 7. Keep it:  a test\nval threads = ManagementFactory.getThreadMXBean() as com.sun.management.ThreadMXBean\nval before = threads.currentThreadAllocatedBytes\nrepeat(100_000) { sink += step(documents[it and 1023]) }\nval perCall = (threads.currentThreadAllocatedBytes - before) / 100_000.0\nassertThat(perCall).isLessThan(300.0)"}}
 },
 "recap": [
  "Read the p99.9 and the p99.99 and count the GCs. The call in the middle hides the problem.",
  "Test the suspect. In `PauseDemo`, 92 to 99 of 100 calls over 0.5 ms ran during a GC pause.",
  "JFR names the method of the JDK that made an object. The first frame of your own code is the line to change.",
  "Change one thing and measure again, because the order of the costs is new. Count GCs for one million calls, and not for one second.",
  "Stop under the budget. Here 56 bytes are left, and the limit is 300.",
  "Show the result with `-prof gc`, and keep it with an allocation budget test."
 ],
 "quiz": [
  {"q": "A pattern is now in a `static final` field. The step still makes 56 bytes in each call, all on the line `LANGUAGE.matcher(text).matches()`. Why?",
   "options": ["The pattern is still compiled in each call", "`matcher()` makes a new `Matcher` each time", "Each thread has its own copy of the field", "C2 does not compile code with a pattern"], "answer": 1,
   "why": "The field keeps the compiled pattern. A `Matcher` has the state of one search, so each call needs a new one. If the budget has no room for it, check the two letters by hand."},
  {"q": "A pull request has three changes and the line \"average time 40% better\". What do you ask for?",
   "options": ["The percentiles and the GCs, for each change alone", "A larger heap for the test", "A flame graph of the test suite", "The same test on a faster computer"], "answer": 0,
   "why": "The average can get better while the slow calls stay slow. And with three changes at one time, nobody knows which one helped."},
  {"q": "`jfr view allocation-by-site` has `Formatter.parse` at the top. How do you find the line to change?",
   "options": ["Search the source code of `Formatter`", "Take a longer recording", "Go down the stack to the first frame of your own code", "Change the settings of the GC"], "answer": 2,
   "why": "The view shows the method that made the object, and that one is in the JDK. The stack of the sample also has the call in your code, with its line number."},
  {"q": "After a repair, a test of 3 seconds has as many GCs as before. The program did three times as many calls. What do you say?",
   "options": ["The repair did not help", "The heap is too small now", "The number of GCs is not exact", "Each call now causes a third of the GCs"], "answer": 3,
   "why": "The time of the test is fixed, so a quicker program does more work in it. Divide the GCs by the calls. The bytes of JMH for one operation show the same with no division."},
  {"q": "Why does the test in the build check bytes for each call, and not nanoseconds?",
   "options": ["Bytes are quicker to measure", "For warm code, the bytes stay the same on a computer with much work", "The JVM rounds the time to full milliseconds", "A test cannot call `System.nanoTime()`"], "answer": 1, "from": "perf-03",
   "why": "The number of new objects comes from the code and its input. The time also comes from all other programs of the computer. A limit for the time fails with no change in the code."}
 ],
 "flashcards": [
  {"front": "What does the p99.99 say?", "back": "Of 10,000 calls, only one is slower than this time."},
  {"front": "How do you test if slow calls wait for the GC?", "back": "Compare the start and the end of each slow call with the `jdk.GCPhasePause` events of JFR."},
  {"front": "JFR shows a method of the JDK. How do you find your line?", "back": "Go down the stack of each sample to the first frame of your own code, and add the `weight` for each line."},
  {"front": "Why do you measure again after each change?", "back": "The order of the costs is new. A small cost comes to the top when the large ones are gone."},
  {"front": "A quicker program has more GCs in 3 seconds. Is that bad?", "back": "Not by itself: it did more calls. Count the GCs for one million calls."},
  {"front": "When do you stop?", "back": "When the number is under the budget that you set before you started."},
  {"front": "How does a test measure the bytes of a call?", "back": "`getCurrentThreadAllocatedBytes()` before and after many calls of warm code, divided by the number of calls."}
 ],
 "terms": [
  {"term": "Percentile", "plain": "The time that a given share of all calls stays under. The p99 is for 99 of 100 calls."},
  {"term": "Tail", "plain": "The rare calls that are much slower than the others."},
  {"term": "GC pause", "plain": "A time in which the JVM stops all threads of the program, to take dead objects away."},
  {"term": "Allocation", "plain": "The memory that a program takes for new objects."},
  {"term": "Weight", "plain": "The number of bytes that one allocation sample of JFR stands for."},
  {"term": "Hoisting", "plain": "To move work that is always the same out of the code that runs in each call."},
  {"term": "Allocation budget", "plain": "The number of bytes that one call can make. A test checks it."}
 ],
 "explain_back": {
  "prompt": "A person on your team says: \"The average is good, so the users are wrong.\" Explain what the average hides, and what you do first.",
  "answer": "The average is the sum of very many fast calls and some very slow ones. The slow ones are so rare that they do not change it. But a user who gets one waits for it. So I look at the p99.9 and the p99.99, and I count the GC pauses in the same time. Then I check if the slow calls ran during a pause. If they did, I look for the lines that make the most new objects, and I repair one at a time."
 },
 "deeper": {
  "minutes": 8,
  "body": "The program that measures must not make garbage too. `ReportInvestigation` puts each time into an array with fixed places, and makes no object for a call. Real services frequently use a library for this, such as HdrHistogram.\n\nA call of `System.nanoTime()` has a price too, and the loop makes three of them for each step. So use this program to find the cause, and JMH to show the result.\n\nMany log libraries take the parts of a message alone: `log.debug(\"document {} words={}\", id, words)`. They make the text only when the log is on. But your code still makes the arguments: numbers become objects, and many arguments need an array. In a hot method, ask `isDebugEnabled()` first."
 },
 "sources": [
  {"title": "RecordingFile (Java SE 25 API)", "url": REC},
  {"title": "ThreadMXBean (Java SE 25 API): getCurrentThreadAllocatedBytes", "url": TMX},
  {"title": "JMHSample_35_Profilers", "url": PROF}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/perf07_stage.py)
from perf07_stage import STAGE
L["stage"] = STAGE
save(L, 5.9)
