"""Lesson perf-05, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/perf-05.py

Each output in this lesson comes from a run of a lab demo on the test Mac (Apple M2 Max, 12 cores, macOS 27.0.1,
OpenJDK 25.0.5, Kotlin 2.4.21; the redaction with OpenJDK 27.0.1). The runs, the sources and the
choice of each figure are in brief/retrofit/perf-05.md.
"""
import json, pathlib, re, sys, textwrap
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, compare, figure, flow, sequence, tw

UNIT = "l05"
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

MAN = "https://docs.oracle.com/en/java/javase/25/docs/specs/man/"
JAVA, JFR = MAN + "java.html", MAN + "jfr.html"
API = "https://docs.oracle.com/en/java/javase/25/docs/api/jdk.jfr/jdk/jfr/Event.html"
JEP = "https://openjdk.org/jeps/520"
JMC = "https://github.com/openjdk/jmc"

# ------------------------------------------------------------------ part 1 (the video is at this index)
S0 = """Use a log of the whole JVM in place of one timer. JDK Flight Recorder (JFR) is such a log, and it is a part of each OpenJDK.

The report service gets its documents from a document store, a second program. Some calls are slow, so you write the time of each call to a log: `fetch took 46 ms`. This is one number. It does not say what else happened in these 46 ms.

JFR writes events. An event is a small record: a start time, the fields of its type, and often a duration, a thread and a stack trace. The JVM makes most of them:

- pauses of the garbage collector (GC), the part that frees memory
- waits for a lock, which lets one thread at a time into a piece of code
- compiles and deoptimizations
- samples: which method runs now, and which method makes new objects

Your own code can add events too. A recording is one such log, from its start to its end.

`JfrDemo` runs the report service for 4 seconds with a recording. Four threads count words, call a store, and sometimes hold one shared lock. The store is not real: it only sleeps. `jfr summary` counts the events of the file:

```text
 jdk.GCPhaseParallel                      1600         40090
 workbench.StoreCall                      1049         27209
 jdk.ObjectAllocationSample                785         10996
 jdk.ThreadSleep                           618         11123
 ...
 jdk.ExecutionSample                       102          1020
 jdk.JavaMonitorEnter                       32           704
```

The first number is the count, and the second is the size in bytes. `workbench.StoreCall` is our own event. All others come from the JVM.

Look at `ExecutionSample`. In three runs there were only 82 to 102. The threads sleep most of the time, and JFR samples only threads that run.

Next action: run the box below, and look at the counts of your file."""
EV = [("startTime", "16:51:18.994", "when"), ("duration", "6.63 ms", "how long"), ("shelf", '"shelf-0"', "your own data"), ("eventThread", '"report-1"', "who"), ("stackTrace", "callStore, line 28", "which code")]
L0 = "One event of the type workbench.StoreCall and its five parts. The start time says when. The duration of 6.63 milliseconds says how long. The shelf is your own data. The thread, report-1, says who. The stack trace, callStore line 28, says which code."
def event(wide):
    W, x1, x2, x3 = (700, 115, 265, 495) if wide else (340, 8, 108, 252)
    s = Svg(W, 44 + 5 * 38 + 8, L0)
    s.rect(x1 - (12 if wide else 5), 4, x3 - x1 + (4 if wide else -4), 44 + 5 * 38, "card sky")
    s.text((x1 + x3) / 2 - 8, 28, "workbench.StoreCall", "lbl")
    for i, (k, v, n) in enumerate(EV):
        y = 42 + i * 38
        s.card(x1, y, x3 - x1 - (20 if wide else 12), 30, f"{k} {v}" if wide else {"eventThread": "thread", "startTime": "start", "stackTrace": "stack"}.get(k, k) + " " + v.replace("callStore, line 28", "callStore"), "acc" if i == 0 else "stone")
        s.text(x3 + (12 if wide else 2), y + 20, n if wide else n.replace("your own data", "your data"), "cap", "start")
    return s.svg()
FIG0 = figure("The start time puts your event and the events of the JVM on one clock",
              "One event of the demo, part by part.",
              event(True), event(False),
              "From `jfr print --events workbench.StoreCall` on the recording of `JfrDemo`, test Mac, JDK 25.0.5. The fields `words` and `found` are left out.")

# ------------------------------------------------------------------ part 2
S1 = """Leave a recording on all the time. When the service is slow, copy the log to a file, and do not stop the service.

You can start a recording with the JVM, with the flag `-XX:StartFlightRecording`. You can also start it later. The tool `jcmd` sends a command to a running JVM. `LiveRecordingDemo` starts the report service with no flag, and then does this, shortened:

```text
$ jcmd 89658 JFR.start name=reports settings=profile
  Started recording 1. No limit specified, using maxsize=250MB as default.
$ jcmd 89658 JFR.check
  Recording 1: name=reports maxsize=250.0MB (running)
$ jcmd 89658 JFR.dump name=reports filename=.../live.jfr
  Dumped recording "reports", 416.3 kB written to: ...
  is the service still alive? true
$ jcmd 89658 JFR.stop name=reports
  Stopped recording "reports".
```

89658 is the number of the process. `jcmd` with no argument prints the numbers of all JVMs.

The log does not grow without end. JFR throws the oldest part away at a limit. `maxage=1h` keeps the last hour, and `maxsize=500M` keeps 500 MB. With no limit of yours, it keeps 250 MB, as the output says.

The name after `settings` is a file of the JDK with the settings:

| | `default` | `profile` |
|---|---|---|
| Sample of threads that run | each 20 ms | each 10 ms |
| Samples of new objects | 150 in a second | 300 in a second |
| Wait for a lock | from 20 ms | from 10 ms |
| Cost, as the file says | typically less than 1% | typically around 2% |

We did not measure the cost. So leave `default` on, and use `profile` for a short search. A shorter wait than the limit is not in the log.

Next action: run the box below, and find the line that says that the service is still alive."""
P1 = [("you", "stone"), ("the JVM", "sky"), ("a file", "butter")]
R1 = [("call", 0, 1, "JFR.start"), ("note", 1, ("writes its log", "writes a log"), "mint"), ("call", 0, 1, "JFR.dump"), ("call*", 1, 2, ("a copy of the log", "a copy")), ("note", 1, ("the service goes on", "goes on"), "mint"), ("call", 0, 1, "JFR.stop")]
L1 = "You, the JVM and a file. You send JFR.start, and the JVM writes its log. You send JFR.dump, and the JVM writes a copy of the log to the file. The service goes on. Later you send JFR.stop."
FIG1 = figure("A dump copies the log, and the service goes on",
              "The commands of `LiveRecordingDemo`, from the top to the bottom.",
              sequence(L1, P1, R1), sequence(L1, P1, R1, wide=False),
              "From `LiveRecordingDemo` on the test Mac, JDK 25.0.5.")

# ------------------------------------------------------------------ part 3
S2 = """Ask one question at a time. Start with `jfr summary`, and then use one view for each question.

A view is a ready report. The command is `jfr view`, then the name of the view, then the file. It is in the JDK from version 21. These views answer the first questions about a slow service:

| Question | View |
|---|---|
| Did the GC stop all threads? | `gc-pauses` |
| What did the threads wait for? | `latencies-by-type` |
| Which lock did they wait for? | `contention-by-site` |
| Which method makes the most objects? | `allocation-by-site` |
| Which method runs the most? | `hot-methods` |
| Why did C2 code end? | `deoptimizations-by-reason` |

The second view tells most about our service:

```text
Event Type                                 Count Average    P 99 Longest  Total
------------------------------------------ ----- ------- ------- ------- ------
Java Thread Sleep                            618 16.9 ms 46.6 ms 49.5 ms 10.5 s
Java Monitor Wait                              1  4.02 s  4.02 s  4.02 s 4.02 s
Java Monitor Blocked                          32 18.8 ms 36.5 ms 36.5 ms 603 ms
```

`Java Monitor Blocked` is the wait for a `synchronized` block. 32 waits took 603 ms in all. The GC was not the problem: five pauses, and 41.9 ms in all.

Read the names with care. In `allocation-by-site`, `Arrays.copyOfRange` has the first place with 38%. This is code of the JDK. Your method `countWords` calls `String.split`, and `split` calls the copy. So the view says who made the objects, and not who asked for them.

The name of an event is a view too: `jfr view workbench.StoreCall` prints a table with one line for each call. `jfr help view` prints all names.

JDK Mission Control (JMC) is a program with windows for the same files. It is a separate download, and it is not on the test Mac. For this lesson you need only `jfr`.

Next action: run the box below, and answer each question with one number."""

# ------------------------------------------------------------------ part 4
S3 = """Find two events at the same time. This is the one thing that a timer in your code cannot do.

Take the longest wait for the lock. A log line says: "the archive took 36.5 ms". Why? `OneClockDemo` reads the recording, and prints all events of the two threads in this time. The start of the wait is 0:

```text
report-1 waited 36.5 ms, and report-2 had the lock before it
 from ms    to ms  thread    event
    -0.0     16.8  report-2  jdk.JavaMonitorEnter
     0.0     36.5  report-1  jdk.JavaMonitorEnter
    16.8     35.6  report-2  jdk.ThreadSleep
```

Now you see the cause:

1. At 0 ms, both threads want the lock, and a third thread has it.
2. At 16.8 ms, `report-2` gets the lock. It sleeps for 18.8 ms, and it keeps the lock.
3. After that, `report-1` gets the lock.

So the lock is not slow. `report-1` was the second in a queue. And the thread with the lock did no work: it slept. In this demo, the sleep stands for a slow write to the archive.

The repair is clear now: do the slow write before the `synchronized` block, and hold the lock only for a short step. A faster processor changes nothing here.

The event of the wait has a field for this, `previousOwner`. It is the thread that had the lock before.

JFR sees only its own JVM. When the document store is slow, you see a long `StoreCall`, but not the reason. The store needs a recording of its own.

Next action: run the box below, and say who waited for whom in your recording."""
G3 = [("report-1", 0, 36.5, "waits for the lock", "waits", "acc"), ("report-2", 0, 16.8, "waits", "waits", "stone"), ("report-2", 16.8, 35.6, "sleeps, and has the lock", "has the lock", "peach")]
L3 = "Two threads on one time line. Report-1 waits for the lock from 0 to 36.5 milliseconds. Report-2 waits from 0 to 16.8, and then sleeps with the lock until 35.6."
def clock(wide):
    W, left, right = (700, 90, 684) if wide else (340, 74, 330)
    X = lambda t: left + (right - left) * t / 37.5
    s = Svg(W, 134, L3)
    for name, y in (("report-1", 8), ("report-2", 56)): s.text(8, y + 23, name, "lbl", "start")
    for name, a, b, t, tp, hue in G3:
        s.card(X(a), 8 if name == "report-1" else 56, X(b) - X(a) - 2, 36, t if wide else tp, hue)
    s.line(left, 102, right, 102, "axis")
    for v in (0, 16.8, 36.5):
        t = f"{v} ms"; s.text(min(X(v), W - tw(t, "cap sm") / 2 - 4), 122, t, "cap sm")
    return s.svg()
FIG3 = figure("`report-1` was slow because `report-2` slept with the lock",
              "The longest wait of the recording, and what the other thread did at the same time.",
              clock(True), clock(False),
              "From `OneClockDemo` on one recording of the test Mac, JDK 25.0.5. In each of seven recordings, the thread with the lock slept during the longest wait.")

# ------------------------------------------------------------------ part 5
S4 = """Make an event for each call that can be slow, and write it in four steps. With no recording, it costs almost nothing.

An event of your own is a class that extends `jdk.jfr.Event`. Its fields are your data:

""" + pair(jv("StoreCallEvent", '@Name("workbench.StoreCall")', "boolean found;") + "\n}", kt("JfrDemo", '@Name("workbench.StoreCall")', "var found = false") + "\n}") + """

The tools find the event by its `@Name`. They print the text of `@Label`. This is the code around the call:

""" + pair(jv("EventCostDemo", "StoreCallEvent event = new", "event.commit();") + "\n}", kt("EventCostDemo", "val event = KStoreCallEvent()", "event.commit()") + "\n}") + """

1. `begin()` starts the clock. Put it directly before the call.
2. `end()` stops it. Put it directly after the call.
3. `shouldCommit()` asks: does a recording want this event? If not, the work for the fields is not necessary.
4. `commit()` writes the event, with the thread and the stack.

`EventCostDemo` measures these steps with no work between `begin` and `end`:

```text
nobody records       4.4 ns       0 bytes   fields filled 0 times of 1,100,000
recording on      1126.9 ns     616 bytes   fields filled 1,100,000 times of 1,100,000
```

In four runs, it was 2.9 to 6.3 ns with no recording, and 706 to 1,517 ns with one. C2 even left the object out. So an event is fine around a call to a store. With a recording on, do not put one into a loop that runs a million times in a second.

A recording can keep only the slow calls. Add `+workbench.StoreCall#threshold=30ms` to its options. Then the file had 35 to 52 of about 1,100 calls, and all were from `shelf-7`. Do not forget the `+`. Without it, the JVM prints a warning that the setting `doesn't exist`.

Next action: run the box below, and look at the two numbers of bytes."""
R4 = [("nobody records", 4.4, "4.4 ns", "stone"), ("recording on", 1126.9, "1,127 ns", "stone")]
L4 = "The time for one event. Nobody records: 4.4 nanoseconds. A recording is on: 1,127 nanoseconds."
FIG4 = figure("An event costs a microsecond only when a recording writes it",
              "The time for one `StoreCall` event with no work in it, and with a stack trace when it is written.",
              bars(R4, 1126.9, L4, 1), bars(R4, 1126.9, L4, 1, wide=False),
              "From the second of four runs of `EventCostDemo` on the test Mac with other work, JDK 25.0.5. The middle of 11 rounds.")

# ------------------------------------------------------------------ part 6
S5 = """Read events while the program runs, when you want them in a dashboard or an alarm. The class is `RecordingStream`.

You switch on the events that you want, and give a method for each one:

""" + pair(jv("StreamingDemo", "rs.enable(\"workbench.StoreCall\")", "rs.startAsync()"), kt("StreamingDemo", "rs.enable(\"workbench.StoreCall\")", "rs.startAsync()")) + """

`enable` takes the name of an event, and `withThreshold` drops the short ones. `startAsync` returns at once, and a second thread calls your methods. These are some lines of one run:

```text
slow store call: shelf-7, 41 ms
slow store call: shelf-7, 40 ms
GC: G1New, 2.6 ms pause total
```

In two runs of 3 seconds, each slow call was from `shelf-7`. The store of the demo answers for this shelf in up to 40 ms, and for all others in less than 12.

Look at your screen while it runs. The lines come in groups, about one group in each second. JFR first collects the events, and then gives them out. So do not use a stream for a decision in the middle of a request. Use it for numbers that can be one or two seconds old, for example "GC pauses in this minute".

A stream in the same JVM dies with the JVM. For the minutes before a crash, you need a recording in a file.

Next action: run the box below, and look at when the lines come."""

# ------------------------------------------------------------------ part 7
S6 = """Count and time each call of one method, with no change of the code. JDK 25 can do that with one option of the recording.

A sample says: "this method ran at this moment". It does not say how often you called the method. For that, JDK 25 has method timing. You give the name of the method at the start of the JVM:

```text
Timed Method                         Invocations Minimum Time Average Time Maximum Time
------------------------------------ ----------- ------------ ------------ ------------
...ReportWorkload.countWords(String)   2,210,000  0.000041 ms  0.000404 ms 14.200000 ms
```

The table says three things:

- The service called `countWords` 2,210,000 times in 4 seconds.
- One call took 0.4 microseconds on average.
- The slowest call took 14.2 ms. That is not the work of `countWords`. The thread had no processor in this time, or the GC stopped it.

The option `report-on-exit=method-timing` prints the table when the JVM ends. You can use the name of each view there, for example `report-on-exit=gc-pauses` in a test run. JDK 21 does not have these two options. It prints the warning that the setting `doesn't exist`.

The JVM puts extra code into the method to take the times. So use it for some methods, and not for a whole package.

JDK 25 also has a new sampler that counts the time on the processor, the event `jdk.CPUTimeSample`. It is experimental, and works only on Linux. Not measured on the test Mac. Source: JEP 509.

Next action: run the box below, and write the number of calls and the average."""
CP = "performance/build/classes/java/demo"
F = "performance/build/perf05.jfr"
TIMING = f"java '-XX:StartFlightRecording:method-timing=workbench.performance.l05.ReportWorkload::countWords,report-on-exit=method-timing' -cp {CP} workbench.performance.l05.JfrDemo child"
CLEAN = f"jfr scrub --exclude-events InitialEnvironmentVariable,InitialSystemProperty,JVMInformation,SystemProcess {F} performance/build/clean.jfr"

L = {
 "id": "perf-05", "format": 2,
 "title": "JDK Flight Recorder and Mission Control",
 "minutes": 75,
 "goal": "By the end, you can start a recording in a running JVM and copy it to a file. You can answer questions about a slow service with `jfr view`. You can add an event of your own, and see it next to the GC pauses and the lock waits.",
 "before": [{"id": "perf-02", "idea": "Deoptimization: the JVM throws compiled code away, and goes on in the interpreter. JFR counts this too."},
            {"id": "conc-02", "idea": "A `synchronized` block lets one thread in at a time. The others wait."}],
 "warmup": {
  "q": "The log says `fetch took 46 ms` for some slow requests. What can a recording of the same minutes tell you, that this line cannot?",
  "options": ["The exact time of the call, because a log line is never exact", "If a GC pause or a wait for a lock came at the same moment", "Which line of code in the document store was slow", "How the request is faster next time"],
  "answer": 1,
  "why": "All events of a recording have a start time from the same clock, and most have a thread. So you can look at what happened during these 46 ms. The document store is a different program, and it needs its own recording."
 },
 "sections": [
  {"h": "One log for all that the JVM does", "body": S0, "figure": FIG0,
   "refs": [{"title": "The java command, JDK 25: -XX:StartFlightRecording", "url": JAVA, "kind": "docs"}],
   "try": {"title": "Record the report service", "minutes": 4,
    "steps": ["Write which event type has the highest count, in your opinion.",
              "Run the command of the box. The second JVM works for 4 seconds, and the demo prints the name of the file.",
              f"Run `jfr summary {F}` from the `labs` folder. Find `workbench.StoreCall` and `jdk.ExecutionSample`."],
    "code": demo("JfrDemo"),
    "expect": "A file of about 460 KB. `jdk.GCPhaseParallel` came first on the test Mac, with 1,600 to 1,712 events. Then came `workbench.StoreCall` with 1,049 to 1,155. There were only 82 to 102 samples of running code. The Kotlin demo writes `perf05-kt.jfr`."}},
  {"h": "A recording in a running JVM", "body": S1, "figure": FIG1,
   "refs": [{"title": "The java command, JDK 25: maxage, maxsize and settings", "url": JAVA, "kind": "docs"}],
   "try": {"title": "Start a recording from outside", "minutes": 4,
    "steps": ["Run the command of the box. It prints each `jcmd` command and its answer.",
              "Find the size of the file after 2 seconds.",
              "Run `jfr summary performance/build/live.jfr`. It has the events after `JFR.start` only."],
    "code": demo("LiveRecordingDemo"),
    "expect": "The four commands of the text, and `is the service still alive? true`. The file had 416 KB on the test Mac. At the end, the demo stops the service."}},
  {"h": "Ask the file one question at a time", "body": S2,
   "no_figure": "Questions and the names of views are a table.",
   "refs": [{"title": "The jfr command, JDK 25", "url": JFR, "kind": "docs"}, {"title": "JDK Mission Control", "url": JMC, "kind": "docs"}],
   "try": {"title": "Four questions for one file", "minutes": 5,
    "steps": ["Run the first command. How long did the GC stop the service in all?",
              "Run the second and the third command. How many waits for a lock were there, and in which method?",
              "Run the last command. Which method of the JDK has the first place? Find the line in `ReportWorkload` that calls it."],
    "code": bash(f"jfr view gc-pauses {F}", f"jfr view latencies-by-type {F}", f"jfr view contention-by-site {F}", f"jfr view allocation-by-site {F}"),
    "expect": "Some tens of milliseconds of GC pauses, and 20 to 32 waits in `ReportWorkload.reportLoop`. `Arrays.copyOfRange` has the first place for new objects. The line that calls it is `line.split(\" \")` in `countWords`."}},
  {"h": "Two events at the same time show the cause", "body": S3, "figure": FIG3,
   "refs": [{"title": "jdk.jfr.Event (Java 25)", "url": API, "kind": "docs"}],
   "try": {"title": "Who had the lock?", "minutes": 4,
    "steps": ["Run `JfrDemo` first, if you do not have its file.",
              "Run the command of the box, and draw the two threads as two bars.",
              "Say in one sentence why the first thread waited."],
    "code": demo("OneClockDemo"),
    "expect": "Your threads and times are different, but the form is the same. One thread waits for 30 to 40 ms. In this time, the other thread sleeps for 15 to 23 ms."}},
  {"h": "Your own events, in four steps", "body": S4, "figure": FIG4,
   "refs": [{"title": "jdk.jfr.Event (Java 25): begin, end, shouldCommit, commit", "url": API, "kind": "docs"}],
   "try": {"title": "The price of an event", "minutes": 5,
    "steps": ["Write what you expect: how many bytes does an event need when nobody records?",
              "Run the command of the box.",
              f"Keep only the slow calls: `java '-XX:StartFlightRecording:filename=performance/build/slow.jfr,+workbench.StoreCall#threshold=30ms' -cp {CP} workbench.performance.l05.JfrDemo child`. Then run `jfr view workbench.StoreCall performance/build/slow.jfr`."],
    "code": demo("EventCostDemo"),
    "expect": "0 bytes and some nanoseconds when nobody records, and about 600 bytes and 700 to 1,500 ns with a recording. In `slow.jfr`, each call has 30 ms or more, and is from `shelf-7`. On a computer with much other work, some other shelves can come too."}},
  {"h": "Events while the program runs", "body": S5,
   "no_figure": "The events go from the program to one method of yours. The code shows this way in full.",
   "refs": [{"title": "jdk.jfr.Event (Java 25)", "url": API, "kind": "docs"}],
   "try": {"title": "Watch slow calls", "minutes": 3,
    "steps": ["Write which shelf comes the most.",
              "Run the command of the box, and look at when the lines come.",
              "Change 35 to 20 in `withThreshold`, and run it again. Then put the 35 back."],
    "code": demo("StreamingDemo"),
    "expect": "About 30 lines for `shelf-7`, with 35 to 49 ms, and three or four lines for the GC. With 20 ms you get more lines, also mostly from `shelf-7`."}},
  {"h": "Method timing: each call counted, with no change of the code", "body": S6,
   "no_figure": "One line with four numbers is a table.",
   "refs": [{"title": "JEP 520: JFR Method Timing and Tracing", "url": JEP, "kind": "read"}, {"title": "JEP 509: JFR CPU-Time Profiling", "url": "https://openjdk.org/jeps/509", "kind": "read"}],
   "try": {"title": "Time one method", "minutes": 3,
    "steps": ["Write how long one call of `countWords` takes, in your opinion.",
              "Run the command of the box. It needs JDK 25 or later.",
              "Change the name after `::` to `callStore`, and run it again."],
    "code": bash(TIMING),
    "expect": "About two million calls of `countWords`, with an average below one microsecond. `callStore` has about a thousand calls, with an average of some milliseconds, because it sleeps."}}
 ],
 "analogy": "Picture a restaurant after a long night. A guest says: \"my soup took forty minutes\". The cook says: \"I made it in six\". Both are right. The bowl waited for the waiter.\n\nNow picture one book on the wall, next to one clock. Each person writes a line for each thing: who, when, how long. Now you look at the time of the soup, and you see where it was.\n\nThe book has a fixed number of pages. When it is full, the oldest page goes away. And you can take a photo of the book at any time, while the kitchen works. That is `JFR.dump`.\n\nThe picture breaks in one place. The book knows only this kitchen. If the farm brings the vegetables late, the book shows the wait, and not the reason.",
 "in_your_world": "Look in your code for a log line such as `took {} ms`. Each one can be an event. Then you can filter it by its fields, and see it next to the GC and the locks.\n\nFor a service in production, start the JVM with `-XX:StartFlightRecording:maxage=2h`. This uses `default`. The log then has the last two hours on the day when you need it.\n\nIn a test run, the option `report-on-exit=allocation-by-site` writes a report into the output of the build. Nobody needs to open a file for it.",
 "mistake": f"The usual mistake is to send the `.jfr` file to other people without a look into it. A recording keeps the environment variables with their values, where many services have a password. It also keeps the command line. Our file even had the command lines of all 552 other processes on the Mac.\n\nThe fix is to send the output of a view. If somebody needs the file, take these events out first:\n\n```bash\n{CLEAN}\n```\n\nJDK 27 helps with that. It writes `[REDACTED]` for a variable with a name such as `STORE_PASSWORD`. JDK 25 wrote the password in our test.",
 "compare": {
  "title": "An event class in Java and in Kotlin",
  "java": {"title": "StoreCallEvent.java", "src": jv("StoreCallEvent", '@Name("workbench.StoreCall")', "boolean found;") + "\n}"},
  "kotlin": {"title": "JfrDemo.kt", "src": kt("JfrDemo", '@Name("workbench.StoreCall")', "var found = false") + "\n}"},
  "note": "A `var` in Kotlin becomes a private field with a getter and a setter. JFR writes the field. The annotation `@Label` goes to this field too, so the tools print the label.\n\n`@Category` takes an array: braces in Java, and only the values in Kotlin. `shelf` is a `String?`, because the event is empty until you fill it.\n\nBoth events have the same `@Name`. So the same command, `jfr view workbench.StoreCall`, works for both files."
 },
 "worked": {
  "title": "Find out why some reports are slow",
  "steps": [
   {"say": "Some reports of the service take 30 ms longer than others. You have a recording. Ask first if the GC stopped all threads. Five pauses with 41.9 ms in all, and the longest is 17.6 ms. This does not explain 30 ms for some reports only.",
    "code": f"jfr view gc-pauses {F}", "lang": "bash"},
   {"say": "Ask what the threads waited for. There are 32 times `Java Monitor Blocked`, and the longest is 36.5 ms. This fits.",
    "code": f"jfr view latencies-by-type {F}", "lang": "bash"},
   {"say": "Ask where the lock is. All 32 waits are in one method, `reportLoop`. It has one `synchronized` block.",
    "code": f"jfr view contention-by-site {F}", "lang": "bash"},
   {"say": "Ask what the thread with the lock did. It slept for 18.8 ms with the lock in its hand. So the slow step is inside the block.",
    "code": run("OneClockDemo"), "lang": "bash"},
   {"say": "Write the result with the output of the views. If a person needs the file, take the private events out first. The command prints how many it removed.",
    "code": CLEAN, "lang": "bash"}
  ]
 },
 "lab": {
  "title": "Record your own event and read it back",
  "minutes": 18,
  "files": ["labs/performance/src/main/java/workbench/performance/l05/LookupEvent.java",
            "labs/performance/src/main/java/workbench/performance/l05/Librarian.java",
            "labs/performance/src/main/java/workbench/performance/l05/LookupReport.java"],
  "run": "./gradlew :performance:test --tests 'workbench.performance.l05.*'",
  "steps": [
   "Run the tests from the `labs` folder. Five of the six fail. Each test makes a real recording with six lookups, and reads the file back.",
   "Give `LookupEvent` the name `workbench.Lookup`, a label, and a category with `Reports`. Add the fields `shelf`, `title` and `found`, each with a label.",
   "Write one event for each call of `Librarian.lookup`. The duration must cover the call of the store. The shelf `basement` takes 100 ms, and a test looks for it.",
   "Write `missingByShelf` and `slowestShelf` in `LookupReport`. The file has events of the JDK too, so keep only those with your name.",
   "Run the tests until all six pass."
  ],
  "hints": [
   "`begin()` goes directly before `store.fetch(...)`, and `end()` directly after it. Fill the fields inside `if (event.shouldCommit())`.",
   "`RecordingFile.readAllEvents(path)` gives a list. `e.getEventType().getName()` is the name of the event.",
   "`e.getBoolean(\"found\")`, `e.getString(\"shelf\")` and `e.getDuration()` read the data. `map.merge(shelf, 1L, Long::sum)` counts."
  ],
  "done_when": "All six tests in `FlightRecorderTest` pass."
 },
 "drill": {
  "title": "An event and a recording from memory",
  "minutes": 6,
  "prompt": "Close this page. Write an event class `ReportWriteEvent` with the name `workbench.ReportWrite` and one field, `title`. Write the code that times the writing of one report. Then write the two commands that start a recording in the JVM with the number 4711, and copy it to `reports.jfr`.",
  "answer": {"lang": "java", "src": "@Name(\"workbench.ReportWrite\")\n@Label(\"Report Write\")\nclass ReportWriteEvent extends Event {\n    @Label(\"Title\") String title;\n}\n\nReportWriteEvent event = new ReportWriteEvent();\nevent.begin();                      // directly before the work\nwriter.write(report);\nevent.end();                        // directly after it\nif (event.shouldCommit()) {         // does a recording want it?\n    event.title = report.title();\n    event.commit();\n}\n\n// jcmd 4711 JFR.start name=reports\n// jcmd 4711 JFR.dump name=reports filename=reports.jfr",
   "alt": {"lang": "kotlin", "src": "@Name(\"workbench.ReportWrite\")\n@Label(\"Report Write\")\nclass ReportWriteEvent : Event() {\n    @Label(\"Title\") var title: String? = null\n}\n\nval event = ReportWriteEvent()\nevent.begin()                       // directly before the work\nwriter.write(report)\nevent.end()                         // directly after it\nif (event.shouldCommit()) {         // does a recording want it?\n    event.title = report.title\n    event.commit()\n}\n\n// jcmd 4711 JFR.start name=reports\n// jcmd 4711 JFR.dump name=reports filename=reports.jfr"}}
 },
 "recap": [
  "JFR is a log of the JVM and of your own events. Each event has a start time from one clock, so you can see what happened at the same time.",
  "`jcmd <pid> JFR.start` starts a recording in a running JVM, and `JFR.dump` copies it to a file. The service goes on.",
  "Read `jfr summary` first. Then ask one question with one view: `gc-pauses`, `latencies-by-type`, `contention-by-site`.",
  "Your own event has four steps: `begin`, `end`, `shouldCommit`, `commit`. It took 3 to 6 ns in our test when nobody recorded.",
  "A recording has environment variables and command lines in it. Take them out with `jfr scrub` before you send the file."
 ],
 "quiz": [
  {"q": "The service is slow now, and you cannot restart it. It has no recording. What do you do?",
   "options": ["Add `-XX:StartFlightRecording` to its script, and wait for the next start", "Use `jcmd` with `JFR.start`, wait some minutes, and then use `JFR.dump`", "Use `jcmd` with `JFR.dump` at once, to get the last hour", "Stop it with a debugger, and read the stack of each thread"], "answer": 1,
   "why": "`JFR.start` works in a running JVM. The log has only the events after the start. With no recording before, the last hour is lost. For this reason it is good to have one on all the time."},
  {"q": "`jfr summary` shows 40 execution samples for 4 seconds with four threads. What is the most probable reason?",
   "options": ["The recording lost most of its samples", "The threads waited or slept most of the time", "The settings file was the wrong one for Java code", "Four threads are too few for the sampler"], "answer": 1,
   "why": "JFR samples only threads that run. A thread that sleeps or waits gives no sample. Look at `latencies-by-type` to see what they waited for."},
  {"q": "You add an event around each of 20 million calls in a second, and a recording is always on. What do you expect?",
   "options": ["No change, because events are free", "An error, because JFR permits fewer events", "Much extra time and memory, because each written event costs about a microsecond", "Only a larger file, and the same speed"], "answer": 2,
   "why": "In our test, a written event took 706 to 1,517 ns and about 600 bytes. An event that nobody records took 3 to 6 ns. Put events around calls that are slow themselves."},
  {"q": "A view says that `Arrays.copyOfRange` makes 38% of all new objects. What do you do next?",
   "options": ["Find the method of yours that calls it, in the stack of the events", "Write your own version of `copyOfRange`", "Give the JVM a larger heap", "Report a problem to the JDK project"], "answer": 0,
   "why": "The view shows the method that made the object. Your code asked for it, some steps below in the stack. In the demo it was `split` in `countWords`."},
  {"q": "The service runs for hours. You want to know if C2 code still ends because of wrong guesses. Which view helps?",
   "options": ["`gc-pauses`", "`contention-by-site`", "`hot-methods`", "`deoptimizations-by-reason`"], "answer": 3, "from": "perf-02",
   "why": "JFR writes an event for each deoptimization. Some at the start are normal: our demo had 21 to 25 in its first 4 seconds. Compare two recordings, one hour apart."}
 ],
 "flashcards": [
  {"front": "What is an event in JFR?", "back": "A small record with a start time, its own fields, and often a duration, a thread and a stack trace."},
  {"front": "How do you get a recording out of a running JVM?", "back": "`jcmd <pid> JFR.dump name=... filename=...`. The JVM does not stop."},
  {"front": "`default` or `profile`: which one stays on?", "back": "`default`. `profile` takes two times as many samples, so use it for a short search."},
  {"front": "What is the first command for a new `.jfr` file?", "back": "`jfr summary`. It counts the events of each type."},
  {"front": "What does `shouldCommit()` say?", "back": "If a recording wants this event. If not, you skip the work for the fields."},
  {"front": "Why do you need the `+` in `+workbench.StoreCall#threshold=30ms`?", "back": "Your event is not in the settings file. The `+` adds the setting."},
  {"front": "What do you take out of a recording before you send it?", "back": "The environment variables, the system properties, the command line and the list of processes, with `jfr scrub`."}
 ],
 "terms": [
  {"term": "JFR (JDK Flight Recorder)", "plain": "The log of events that is a part of the JVM."},
  {"term": "Event", "plain": "One record in this log: a GC pause, a wait for a lock, or a call of your own."},
  {"term": "Recording", "plain": "One log from its start to its end, with its settings and limits."},
  {"term": "Dump", "plain": "A copy of a running recording in a file."},
  {"term": "View", "plain": "A ready report of the `jfr` tool, for one question."},
  {"term": "Threshold", "plain": "The shortest duration that a recording keeps for an event."},
  {"term": "JMC (JDK Mission Control)", "plain": "A program with windows that reads `.jfr` files. You download it separately."}
 ],
 "explain_back": {
  "prompt": "A person on your team asks: \"We log the time of each call to the store. Why do you want an event too?\" Answer in your own words.",
  "answer": "The log line has one number. The event has the same number, but it is in the same log as the GC pauses and the waits for locks, with the same clock and the name of the thread. So for a slow call I can see what else happened in this time. The event also has fields, so I can ask for one shelf, and I do not need to search in text. I can keep only the calls above 30 ms. And when nobody records, it costs some nanoseconds."
 },
 "deeper": {
  "minutes": 8,
  "body": f"A view is a query. Print the one behind a view, and you see which events and fields it uses:\n\n```bash\njfr view --verbose hot-methods {F}\n```\n\nFor a program that reads events, use `jfr print --json --events workbench.StoreCall {F}`. In Java, `RecordingFile.readAllEvents` does the same, as in `OneClockDemo`.\n\nTwo more changes in JDK 25 and 27 are good to know. JEP 518 made the samples safer inside the JVM, and you do not need to set anything. JEP 536 is the one that writes `[REDACTED]` in JDK 27. With `java -XX:FlightRecorderOptions:help` you see the list of names that it looks for."
 },
 "sources": [
  {"title": "The java command, JDK 25: -XX:StartFlightRecording", "url": JAVA},
  {"title": "The jfr command, JDK 25", "url": JFR},
  {"title": "jdk.jfr.Event (Java 25)", "url": API},
  {"title": "JEP 520: JFR Method Timing and Tracing", "url": JEP},
  {"title": "JDK Mission Control (openjdk/jmc)", "url": JMC}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/perf05_stage.py)
from perf05_stage import STAGE
L["stage"] = STAGE
save(L, 6.0)
