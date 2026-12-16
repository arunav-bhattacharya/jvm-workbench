"""Lesson perf-08, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/perf-08.py

Each output in this lesson comes from a run of a lab demo on the test Mac (Apple M2 Max, 12 cores, macOS 27.0.1,
OpenJDK 25.0.5, Kotlin 2.4.21; the two kinds of dump also with OpenJDK 21.0.13). The runs, the sources and the
choice of each figure are in brief/retrofit/perf-08.md.
"""
import json, pathlib, re, sys, textwrap
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, compare, figure, flow, sequence, tw

UNIT = "l08"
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

JCMD = "https://docs.oracle.com/en/java/javase/25/docs/specs/man/jcmd.html"
JEP = "https://openjdk.org/jeps/444"
HOT = "https://docs.oracle.com/en/java/javase/25/docs/api/jdk.management/com/sun/management/HotSpotDiagnosticMXBean.html"
MX = "https://docs.oracle.com/en/java/javase/25/docs/api/java.management/java/lang/management/ThreadMXBean.html"
NID = "https://github.com/openjdk/jdk/commit/a9e201016de119af4b0fd3ebb43768896fb9e5c5"
B = "performance/build/"

# ------------------------------------------------------------------ part 1
S0 = """Take a thread dump before you restart a service that hangs. A restart throws away what you need to know.

A thread dump is a text with all threads of the JVM at one moment. You get it with `jcmd`, a tool of the JDK. `<pid>` is the number of the process:

```bash
jcmd <pid> Thread.print -l > dump-1.txt
```

`FrozenServiceJava` is a report service with five problems at once. `TakeDumps` starts it, and runs `jcmd` for you. This is one thread from its first dump, shortened:

```text
"report-worker-3" #28 [33283] ... cpu=0.13ms elapsed=2.10s ... nid=33283 waiting for monitor entry
   java.lang.Thread.State: BLOCKED (on object monitor)
	at ...FrozenServiceJava.writeReport(FrozenServiceJava.java:75)
	- waiting to lock <0x000000702041b3f0> (a java.lang.Object)
	at ...ThreadPoolExecutor.runWorker(ThreadPoolExecutor.java:1090)
```

Read each thread in this order:

1. The name says which job it is. So give your threads names.
2. The state says if it runs or waits. `BLOCKED` means: it wants to go into a `synchronized` block, and another thread is in there.
3. The first line of your own code says where it is: line 75.
4. The lines with a `-` are about locks. `waiting to lock` means that it wants this lock, and `locked` means that it has it.

The number in `<...>` is the address of the lock object. In one dump, the same address is the same lock. Do not compare addresses of two dumps, because the garbage collector moves objects.

All threads stop while the JVM writes the dump. On the test Mac, this took 5 to 19 ms for 38 threads. So you can do it in a live service.

If `jcmd` does not work, use `kill -3 <pid>`. The JVM then writes the same dump to its own output, and goes on.

Next action: run the box below, and read `report-worker-3` in the four steps."""
AN = [("report-worker-3", "name: which job", "stone"), ("BLOCKED", "state: it waits for a lock", "stone"), ("writeReport, line 75", "the first line of your code", "stone"), ("waiting to lock <...41b3f0>", "the lock that it wants", "acc")]
L0 = "One thread of a dump in four parts. Report-worker-3 is the name, so you know the job. BLOCKED is the state: it waits for a lock. WriteReport, line 75, is the first line of your code. Waiting to lock, with an address that ends with 41b3f0, is the lock that it wants."
def thread(wide):
    if wide:
        s = Svg(700, 4 * 44 + 8, L0)
        for i, (t, n, hue) in enumerate(AN):
            y = 6 + 44 * i
            s.card(96, y, 290, 36, t, hue)
            s.line(394, y + 18, 418, y + 18, "axis")
            s.text(428, y + 23, f"{i + 1}. {n}", "cap", "start")
        return s.svg()
    s = Svg(340, 4 * 64 + 4, L0)
    for i, (t, n, hue) in enumerate(AN):
        y = 4 + 64 * i
        s.card(20, y, 300, 34, t, hue)
        s.text(170, y + 51, f"{i + 1}. {n}", "cap")
    return s.svg()
FIG0 = figure("The last of the four lines says what the thread waits for",
              "The thread `report-worker-3` in the order in which you read it.",
              thread(True), thread(False),
              "From `dump-1.txt` of `TakeDumps` on the test Mac, JDK 25.0.5. The address can be different in your run.")

# ------------------------------------------------------------------ part 2
S1 = """Do not trust the word `RUNNABLE`. Compare the number after `cpu=` in two dumps.

Two threads of the service are `RUNNABLE`. One of them uses a processor all the time, and the other one sleeps:

```text
dump-1  "index-rebuild"    cpu=1381.73ms  elapsed=2.09s
dump-2  "index-rebuild"    cpu=6100.52ms  elapsed=7.48s

dump-1  "catalog-refresh"  cpu=29.67ms    elapsed=2.33s
dump-2  "catalog-refresh"  cpu=29.67ms    elapsed=7.73s
```

`cpu` is the time that this thread worked on a processor since its start. `elapsed` is the time since its start. One value alone tells you little. The change between two dumps tells you what the thread did:

- `index-rebuild` worked for 4,719 ms in 5,390 ms. That is 88% of one processor, so it is a hot thread.
- `catalog-refresh` worked for 0 ms. It does nothing.

Why is the second one `RUNNABLE`? The line at the top of its stack is `SocketDispatcher.read0(Native Method)`. A native method is code of the operating system or in C. The JVM cannot see what happens there. Here the thread waits for an answer from the network, and the operating system let it sleep.

So `RUNNABLE` means only: the thread does not wait for something in Java.

On Linux, `top -H -p <pid>` shows the use of the processor for each thread. Its number in the first column is the `nid` in the dump. Not measured on the test Mac, because this option is for Linux. Two dumps work everywhere.

Next action: run the box below, and calculate the change for both threads."""
R1 = [("index-rebuild", 4719, "4,719 ms", "stone"), ("catalog-refresh", 0, "0 ms", "stone")]
L1 = "The processor time of two threads between two dumps, 5,390 milliseconds apart. Index-rebuild: 4,719 milliseconds. Catalog-refresh: 0. Both are RUNNABLE."
FIG1 = figure("Both threads are `RUNNABLE`, and only one of them works",
              "The processor time that each thread used between dump 1 and dump 2. The time between the dumps was 5,390 ms.",
              bars(R1, 5390, L1, 0), bars(R1, 5390, L1, 0, wide=False),
              "From `TakeDumps` on the test Mac with other work, JDK 25.0.5. The Kotlin service gave 4,332 ms in 5,340 ms, and 0 ms.")

# ------------------------------------------------------------------ part 3
S2 = """Follow the lock to the thread that has it. The threads in the queue are not the problem.

Four `report-worker` threads are `BLOCKED`, and all four wait for the lock with the same address. Search the dump for the line `- locked` with this address. You find one thread:

```text
"catalog-refresh" ... RUNNABLE
	at sun.nio.ch.SocketDispatcher.read0(Native Method)
	...
	at ...FrozenServiceJava.lambda$main$0(FrozenServiceJava.java:28)
	- locked <0x000000702041b3f0> (a java.lang.Object)
```

Now you have the full story. `catalog-refresh` took the lock, and then it called the document store. The store does not answer. All reports need the same lock, so all reports wait for the store.

A `ReentrantLock` looks different. The thread that waits says `- parking to wait for`, with the address. But the thread that has the lock has no line `- locked`, because this lock does not belong to a block of code. For this you need the option `-l`. It adds a list to the end of each thread:

```text
"archive-writer" ...
   Locked ownable synchronizers:
	- <0x000000702041b508> (a java.util.concurrent.locks.ReentrantLock$NonfairSync)
```

Without `-l`, the address was only at the thread that waits. So use `-l` always.

A thread that waits in a pool for work also says `- parking to wait for`. The type is then a `ConditionObject`. Nobody owns such an object, so the search ends there.

A connection pool is a harder case. The threads wait for a free connection, and no lock line says who has them. Look for threads that are in a call to the database.

Next action: run the box below. It finds the thread that has the lock."""
F2 = [(("report-worker-3", "report-worker-3"), ("wants the lock", "wants the lock"), "sky"), (("the lock", "the lock"), "of the catalog", "butter"), (("catalog-refresh", "catalog-refresh"), "has the lock", "acc"), (("the store", "the document store"), "does not answer", "stone")]
L2 = "A chain of four. Report-worker-3 wants the lock of the catalog. Catalog-refresh has this lock. It waits for the document store, and the store does not answer."
FIG2 = figure("The reports wait for `catalog-refresh`, and it waits for the store",
              "Follow the arrows from a blocked thread to the cause.",
              flow(L2, F2), flow(L2, F2, wide=False),
              "From `dump-1.txt` of `TakeDumps` on the test Mac, JDK 25.0.5. Four report workers have the same chain.")

# ------------------------------------------------------------------ part 4
S3 = """Repair the thread that has the lock. Do the slow call first, and take the lock only to put in the result.

This is the code that stopped the service. The call of the store is inside the block:

""" + pair(jv("RefreshDemo", "static void refreshWithLock()", "}").replace("\n}", "") + "\n}", kt("RefreshDemo", "private fun refreshWithLock()", "askStore()")) + """

And this is the repair:

""" + pair(jv("RefreshDemo", "static void refreshThenLock()", "put the new list in") + "\n}", kt("RefreshDemo", "private fun refreshThenLock()", "put the new list in") + "\n}") + """

In `RefreshDemo`, the store needs 1 second for its answer. Four workers write reports, and each report needs the lock for a very short step. The demo counts the reports in 800 ms of this second:

```text
store call inside the lock:  0 reports
store call outside the lock: 240 reports
```

In four runs, it was 0 each time with the call inside, and 231 to 244 with the call outside. The store is as slow as before. But now only the refresh waits for it.

The repair has a second half. A call with no time limit can wait forever, as in our dump. Give each call to the network a limit. For a `Socket` in Java, this is `setSoTimeout(2_000)`: after 2 seconds without an answer, the read throws a `SocketTimeoutException`.

There is one price. Between the answer of the store and the lock, a second refresh can put in a newer list. If that can happen in your service, compare a version number inside the lock.

Next action: run the box below, and then look for a network call inside a `synchronized` block in your own code."""
def hold(inside):
    def draw(s, x, y):
        s.text(x + 2, y + 22, "refresh", "cap", "start"); s.text(x + 2, y + 70, "reports", "cap", "start")
        if inside:
            s.card(x + 62, y + 4, 256, 32, "has the lock: asks the store", "peach")
            s.card(x + 62, y + 50, 256, 32, "0 reports", "acc")
        else:
            s.card(x + 62, y + 4, 202, 32, "asks the store", "sky")
            s.card(x + 267, y + 4, 51, 32, "lock", "peach")
            s.card(x + 62, y + 50, 202, 32, "240 reports", "mint")
    return draw
L3 = "Two versions of the refresh. In the first, it has the lock while it asks the store, and the workers write 0 reports. In the second, it asks the store first and then takes the lock for a short step, and the workers write 240 reports."
A3, B3 = ("the call inside the lock", hold(True)), ("the call outside the lock", hold(False))
FIG3 = figure("With the slow call outside of the lock, the reports go on",
              "One refresh of 1 second, and the work of four report workers at the same time.",
              compare(L3, 92, A3, B3), compare(L3, 92, A3, B3, wide=False),
              "From `RefreshDemo` on the test Mac, JDK 25.0.5. The count is for 800 ms of the second. The width of the box `lock` is not to scale: this step is much shorter.")

# ------------------------------------------------------------------ part 5
S4 = """Look at the end of the dump first. If two threads wait for each other, the JVM has already found it.

Follow the locks from thread to thread. If you come back to the first thread, nobody in this circle can ever go on. This is a deadlock.

In `DeadlockDemo`, two threads merge two chapters of a document. Each one locks its own chapter first, and then wants the other one. The last part of the dump says:

```text
Found one Java-level deadlock:
=============================
"merge-A":
  waiting to lock monitor 0x0000007a4b4a2e60 (object 0x000000702048be58, a java.lang.Object),
  which is held by "merge-B"

"merge-B":
  waiting to lock monitor 0x0000007a4b4a2d80 (object 0x000000702048be48, a java.lang.Object),
  which is held by "merge-A"
```

After that come the two stacks, with the lines of code. So you know the two places in one minute.

A deadlock does not end by itself, and Java has no way to take a `synchronized` lock away from a thread. You must restart the service. But take the dump first.

The repair is an order for the locks. Each thread takes the lock of chapter 1 first, and then that of chapter 2. Then the second thread waits at the first lock, and it holds nothing.

This search works for `synchronized` and for `ReentrantLock`. It does not find all circles. If thread A waits for a result of thread B, and B waits for a lock of A, no owner is known for the result. Then you follow the chain yourself.

Next action: run the box below, and find the line of code where both threads wait."""
def ring(wide):
    W = 700 if wide else 340
    ox = 180 if wide else 4
    s = Svg(W, 176, L4)
    s.card(ox + 4, 8, 120, 44, "merge-A", "sky"); s.card(ox + 208, 8, 120, 44, "chapter 2", "acc")
    s.card(ox + 4, 122, 120, 44, "chapter 1", "butter"); s.card(ox + 208, 122, 120, 44, "merge-B", "sky")
    s.line(ox + 130, 30, ox + 201, 30, "ln", True); s.text(ox + 166, 20, "wants", "cap sm")
    s.line(ox + 268, 57, ox + 268, 115, "ln", True); s.text(ox + 260, 90, "held by", "cap sm", "end")
    s.line(ox + 202, 144, ox + 131, 144, "ln", True); s.text(ox + 166, 162, "wants", "cap sm")
    s.line(ox + 64, 117, ox + 64, 59, "ln", True); s.text(ox + 72, 90, "held by", "cap sm", "start")
    return s.svg()
L4 = "A circle of four. Merge-A wants chapter 2. Chapter 2 is held by merge-B. Merge-B wants chapter 1. Chapter 1 is held by merge-A."
FIG4 = figure("The way from `merge-A` comes back to `merge-A`, so nobody can go on",
              "Follow the arrows: a thread wants a lock, and a lock is held by a thread.",
              ring(True), ring(False),
              "From `DeadlockDemo` on the test Mac, JDK 25.0.5.")

# ------------------------------------------------------------------ part 6
S5 = """Take three dumps, some seconds apart. One dump cannot tell you if a thread is stuck, or only there at this moment.

A thread that waits for a database can be ready one millisecond later. If it is at the same line in three dumps, it did not move. This loop takes the three dumps:

```bash
for i in 1 2 3; do jcmd <pid> Thread.print -l > dump-$i.txt; sleep 5; done
```

Then ask three questions for each thread:

| Same stack in all dumps? | Does `cpu=` grow? | Your code in the stack? | Result |
|---|---|---|---|
| yes | no | yes | stuck: follow its lock |
| yes | yes | yes | hot: a loop that does not end |
| no | yes or no | yes | it works |
| yes | no | no | idle: it waits for a task |

Our service has all but the third kind:

- `report-worker-3` and `catalog-refresh` are stuck.
- `index-rebuild` is hot. It used more than 4 seconds of the processor between two dumps.
- `export-worker-1` is idle. Its stack has `LinkedBlockingQueue.take` and `ThreadPoolExecutor.getTask`, and no line of ours. This is a pool with nothing to do, and it is fine.

People often take idle threads for stuck ones. The third question helps: no code of yours means no work of yours.

For a hot thread, the line at the top is not exact. A dump stops threads at safepoints, as in the lesson on flame graphs. So a dump tells you which thread is hot. For the line, take a profile.

Next action: run the box below, and give each of the four threads one word."""

# ------------------------------------------------------------------ part 7
S6 = """Use a second command for virtual threads. `Thread.print` does not show them.

Our service has 10,200 virtual threads that wait. In `dump-1.txt` there is none of them. You need this command:

```bash
jcmd <pid> Thread.dump_to_file threads.txt
```

The file has the platform threads and the virtual ones. This is one of them on JDK 25, shortened:

```text
#36 "vt-report" virtual WAITING 2026-12-16T00:14:10.959706Z
    at java.base/java.lang.VirtualThread.park(VirtualThread.java:745)
    - parking to wait for <java.util.concurrent.Semaphore$NonfairSync@2cf6f346>
    ...
    at workbench.performance.l08.FrozenServiceJava.lambda$main$4(FrozenServiceJava.java:62)
```

On JDK 21, the first line has no state, and there is no line for the lock.

The file has more than 100,000 lines, so nobody reads it from the top. Count instead. Take the first line of your own code from each virtual thread, and count equal lines. The box below does that with `awk`:

```text
10000     at ...FrozenServiceJava.lambda$main$4(FrozenServiceJava.java:62)
200     at ...FrozenServiceJava.lambda$main$5(FrozenServiceJava.java:65)
```

Now you see it at once: 10,000 threads wait at line 62. This is `permits.acquire()`, the wait for a permit of a `Semaphore`.

Do it again some seconds later. If the first number grows, more requests come in than go out at this line.

Read the counts as close, and not as exact. The documentation of this function says that the file can have only some of the virtual threads.

With `-format=json`, a program can read the file. On JDK 25, it also has the owner of a `ReentrantLock`, without `-l`.

Next action: run the box below, and open your code at the line with the largest number."""
OWNER = f"A=$(grep -m1 'waiting to lock' {B}dump-1.txt | grep -o '0x[0-9a-f]*')"
OWNER2 = f"awk -v a=\"- locked <$A>\" '/^\"/ {{name = $1}} index($0, a) {{print name}}' {B}dump-1.txt"
GROUP = "awk 'BEGIN { RS = \"\"; FS = \"\\n\" } / virtual/ { for (i = 2; i <= NF; i++) if ($i ~ /workbench\\./) { n[$i]++; break } } END { for (k in n) print n[k], k }' " + B + "threads.txt | sort -rn"

L = {
 "id": "perf-08", "format": 2,
 "title": "Reading thread dumps: stuck, blocked and hot threads",
 "minutes": 68,
 "goal": "By the end, you can take thread dumps of a service that hangs, and read each thread in four steps. You can follow a blocked thread to the thread that has the lock. You can tell a stuck thread from a hot one and an idle one, also with 10,000 virtual threads.",
 "before": [{"id": "conc-02", "idea": "A `synchronized` block lets one thread in at a time. The others wait at its start."},
            {"id": "perf-06", "idea": "A safepoint is a place in the code where the JVM can stop a thread and read its stack."}],
 "warmup": {
  "q": "In a dump, a thread is `RUNNABLE`, and the top of its stack is `SocketDispatcher.read0`. Five seconds later, a second dump has the same stack, and the same `cpu=29.67ms`. What does the thread do?",
  "options": ["It runs in a loop that does not end", "It waits for an answer from the network", "It waits for a lock of another thread", "It waits for its turn on a busy processor"],
  "answer": 1,
  "why": "The processor time did not change, so the thread did no work. `read0` is a native method, and the JVM cannot see that it sleeps there. So it says `RUNNABLE`."
 },
 "sections": [
  {"h": "A dump has all threads at one moment", "body": S0, "figure": FIG0,
   "refs": [{"title": "The jcmd command, JDK 25: Thread.print", "url": JCMD, "kind": "docs"}],
   "try": {"title": "Take the dumps", "minutes": 5,
    "steps": ["Run the command of the box. It needs about 15 seconds, and it writes four files that all parts of this lesson use.",
              f"Run `grep -A 8 '^\"report-worker-3\"' {B}dump-1.txt`. Say the name, the state, the first line of our code and the lock.",
              f"Run `grep 'Thread.State' {B}dump-1.txt | sort | uniq -c`. How many threads are `BLOCKED`?"],
    "code": demo("TakeDumps"),
    "expect": "Three files `dump-1.txt` to `dump-3.txt`, and `threads.txt`. Four threads are `BLOCKED`, all in `writeReport` at line 75. The Kotlin demo writes files that end with `-kt.txt`, and there the line is 54."}},
  {"h": "RUNNABLE does not mean busy", "body": S1, "figure": FIG1,
   "refs": [{"title": "ThreadMXBean (Java 25): the processor time of a thread", "url": MX, "kind": "docs"}],
   "try": {"title": "Find the hot thread", "minutes": 4,
    "steps": ["Run the two commands of the box. Each line starts with the name of the file.",
              "For each thread, take `cpu=` of dump 2 minus `cpu=` of dump 1.",
              f"Run `{run('HotThreadsJava')}`. It does the same calculation inside a program."],
    "code": bash(f"grep '^\"index-rebuild\"' {B}dump-[123].txt", f"grep '^\"catalog-refresh\"' {B}dump-[123].txt"),
    "expect": "`index-rebuild` gets some thousand milliseconds more in each dump, and `catalog-refresh` always has the same number. `HotThreadsJava` prints `index-rebuild` first, with 439 to 512 ms for a wait of 500 ms on the test Mac. A busy computer gives less."}},
  {"h": "Follow the lock to its owner", "body": S2, "figure": FIG2,
   "refs": [{"title": "The jcmd command, JDK 25: the option -l", "url": JCMD, "kind": "docs"}],
   "try": {"title": "Who has the lock?", "minutes": 4,
    "steps": ["Run the two lines of the box. The first takes the address from a blocked thread. The second prints the thread that has this lock.",
              f"Run `grep -A 4 '^\"archive-reader\"' {B}dump-1.txt`, and copy the address of the line `parking to wait for`.",
              f"Search this address in `{B}dump-1.txt`. Which thread has it in its list `Locked ownable synchronizers`?"],
    "code": bash(OWNER, OWNER2),
    "expect": "The box prints `\"catalog-refresh\"`. For the second search, it is `archive-writer`. Your addresses can be different from those in the text."}},
  {"h": "Repair the owner: no slow call inside a lock", "body": S3, "figure": FIG3,
   "refs": [{"title": "Socket.setSoTimeout (Java 25)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/net/Socket.html#setSoTimeout(int)", "kind": "docs"}],
   "try": {"title": "Count the reports", "minutes": 3,
    "steps": ["Write how many reports you expect in each version.",
              "Run the command of the box.",
              "Say why the second number is not larger: what does each worker do after a report?"],
    "code": demo("RefreshDemo"),
    "expect": "0 reports with the call inside the lock, and about 240 with the call outside. Each worker sleeps 10 ms after a report, so four workers can write at most about 320 in 800 ms."}},
  {"h": "A deadlock is a circle, and the JVM finds it", "body": S4, "figure": FIG4,
   "refs": [{"title": "ThreadMXBean (Java 25): findDeadlockedThreads", "url": MX, "kind": "docs"}],
   "try": {"title": "Make a deadlock, and repair it", "minutes": 4,
    "steps": ["Run the command of the box, and find the two lines `which is held by`.",
              "In the line of `merge-B`, change the order to `merge(CHAPTER_1, CHAPTER_2)`. Change `new CountDownLatch(2)` to `new CountDownLatch(1)`, so no thread waits for the other one.",
              "Run it again, and then put both lines back."],
    "code": demo("DeadlockDemo"),
    "expect": "`Found one Java-level deadlock`, and at the end `Found 1 deadlock.` After the change, the demo prints `merged` two times, and `no deadlock in the dump`."}},
  {"h": "Three dumps: stuck, hot, or idle", "body": S5,
   "no_figure": "Three questions with yes or no, and a result for each row, are a table.",
   "refs": [{"title": "The jcmd command, JDK 25", "url": JCMD, "kind": "docs"}],
   "try": {"title": "One word for each thread", "minutes": 4,
    "steps": ["Run the command of the box. It prints the first line and some lines of the stack for one thread, in each of the three dumps.",
              "Put `index-rebuild`, `catalog-refresh` and `export-worker-1` in place of `report-worker-3`, one after the other.",
              "Write one word for each thread: stuck, hot or idle."],
    "code": bash(f"for i in 1 2 3; do grep -A 14 '^\"report-worker-3\"' {B}dump-$i.txt | grep -E 'cpu=|workbench|getTask'; done"),
    "expect": "`report-worker-3` and `catalog-refresh`: stuck. `index-rebuild`: hot. `export-worker-1`: idle, with a line `getTask` and no line with `workbench`. The output can also have the first line of the next thread."}},
  {"h": "Virtual threads: a different command, and a count", "body": S6,
   "no_figure": "Two groups with a count each are two lines of output.",
   "refs": [{"title": "JEP 444: Virtual Threads, the part about thread dumps", "url": JEP, "kind": "read"},
            {"title": "HotSpotDiagnosticMXBean.dumpThreads (Java 25)", "url": HOT, "kind": "docs"}],
   "try": {"title": "Group 10,200 threads", "minutes": 4,
    "steps": [f"Run `grep -c vt-report {B}dump-1.txt`. It prints 0.",
              "Run the command of the box.",
              "Open `FrozenServiceJava.java` at the line of the larger group."],
    "code": bash(GROUP),
    "expect": "10000 threads at line 62, and 200 at line 65. For the Kotlin files, the lines are 44 and 45 of `FrozenService.kt`."}}
 ],
 "analogy": "Picture a restaurant where no food comes out. You cannot ask each person, but you can take a photo through the door.\n\nFour waiters stand in a line for the one order book. A cook stands at the back door with the book under his arm. He waits for the delivery of vegetables. The waiters are not the problem. Follow the book, and you find the cook.\n\nOne photo does not show who moves. With three photos, you see it: one cook stirs a pot without an end, and one waits for an order with nothing to do.\n\nThe picture breaks in one place. In a photo, you see if a person sleeps. A dump says `RUNNABLE` also for a thread that sleeps in the network. Look at its processor time.",
 "in_your_world": "Write the three commands into the notes for your service now, before the bad day. Write also who may run them, because `jcmd` needs the same user as the service.\n\nGive names to your threads and pools. `report-worker-3` tells you the job, and `pool-7-thread-3` tells you nothing.\n\nThen search your code for `synchronized` and `lock()`. Look at each block: is there a call to a database, a file or the network inside? This is the most common reason for a queue.",
 "mistake": "The usual mistake is to restart the service first, because users wait. After the restart all is fine, and nobody knows why it happened. So it comes back.\n\nThe fix is a fixed order: three dumps, then the restart. The dumps need 15 seconds.\n\nThe second mistake is to count threads in `WAITING` and to think that the service hangs. Most of them are pools with nothing to do. Look for threads with your own code in the stack.",
 "compare": {
  "title": "Find the hot thread in a program: ThreadMXBean",
  "java": {"title": "HotThreadsJava.java", "src": jv("HotThreadsJava", "static List<Hot> hottest", "return hot.subList") + "\n}"},
  "kotlin": {"title": "HotThreads.kt", "src": kt("HotThreads", "fun hottest(", "sortedByDescending") + "\n}"},
  "note": "Both read the processor time of each thread, wait, and read it again. The difference is the same number that you calculate from two dumps.\n\nIn Kotlin, `associateWith` makes the map, and `mapNotNull` drops the threads that ended or did nothing.\n\nThis works only for platform threads. The documentation says that `ThreadMXBean` does not support virtual threads."
 },
 "worked": {
  "title": "From a service that hangs to the line to change",
  "steps": [
   {"say": "The report service does not answer. Take the dumps before anybody restarts it. Here `TakeDumps` runs `jcmd` for you.",
    "code": run("TakeDumps"), "lang": "bash"},
   {"say": "Count the states. On the test Mac, 14 threads were `RUNNABLE`, 14 were `WAITING (parking)`, and 4 were `BLOCKED`. Threads that are `BLOCKED` are rare in a service that works, so begin there.",
    "code": f"grep 'Thread.State' {B}dump-1.txt | sort | uniq -c | sort -rn", "lang": "bash"},
   {"say": "Ask which lock they want. It is one address, four times. So there is one queue.",
    "code": f"grep 'waiting to lock' {B}dump-1.txt | sort | uniq -c", "lang": "bash"},
   {"say": "Ask who has this lock. It is `catalog-refresh`.",
    "code": OWNER + "\n" + OWNER2, "lang": "bash"},
   {"say": "Does this thread work or wait? It has the same processor time in all three dumps, and a socket read at the top. So it waits for the network, with the lock in its hand.",
    "code": f"grep -o '^\"catalog-refresh\".*cpu=[0-9.]*ms' {B}dump-[123].txt", "lang": "bash"},
   {"say": "Go to the line of our code under the read, line 28. The call of the store is inside `synchronized`. Put it before the block, and give it a time limit.",
    "code": jv("RefreshDemo", "static void refreshThenLock()", "put the new list in") + "\n}", "lang": "java",
    "alt_lang": "kotlin", "alt_code": kt("RefreshDemo", "private fun refreshThenLock()", "put the new list in") + "\n}"}
  ]
 },
 "lab": {
  "title": "Read dumps in code: hot, blocked and stuck threads",
  "minutes": 21,
  "files": ["labs/performance/src/main/kotlin/workbench/performance/l08/DumpReader.kt"],
  "run": "./gradlew :performance:test --tests 'workbench.performance.l08.*'",
  "steps": [
   "Read `ThreadDump.kt`. It is complete. It makes a `DumpedThread` from each thread of a real dump: name, `nid`, state, `cpuMs`, frames and locks.",
   "Run the tests from the `labs` folder. Ten of the eleven fail. The files in `src/test/resources` are real dumps of this service.",
   "Write `hottest`. Find each thread of `after` in `before` with its `nid`. Keep those with more processor time, the largest first.",
   "Write `blockedChain`. Go from the thread to the owner of the lock that it waits for, again and again. Stop when nobody is next, or when a name comes back.",
   "Write `stuck`: the same frames in all dumps, our code in the stack, and almost no new processor time. Run the tests until all eleven pass."
  ],
  "hints": [
   "`before.byNid(now.nid)` finds the same thread in the other dump. Two threads can have the same name, so do not use the name.",
   "`thread.waitsFor?.let(dump::ownerOf)` is the next thread in the chain, or `null`.",
   "Two lists of frames are equal with `==`. For the processor time, compare only the first and the last dump."
  ],
  "done_when": "All eleven tests in `DumpReaderTest` pass."
 },
 "drill": {
  "title": "The first five minutes, from memory",
  "minutes": 5,
  "prompt": "Close this page. A service with the process number 4711 hangs. Write the commands for three dumps with locks, 5 seconds apart, and for one dump with the virtual threads. Then write the four things that you read for each thread, in their order. Then write a method that refreshes a list from a slow store, and does not stop the readers.",
  "answer": {"lang": "java", "src": "// for i in 1 2 3; do jcmd 4711 Thread.print -l > dump-$i.txt; sleep 5; done\n// jcmd 4711 Thread.dump_to_file threads.txt\n// read: the name, the state, the first line of our code, the lock lines\n\nvoid refresh() {\n    List<String> fresh = store.fetch();        // slow: no lock here, and a time limit in the client\n    synchronized (lock) {\n        catalog = fresh;                       // short: only put the result in\n    }\n}",
   "alt": {"lang": "kotlin", "src": "// for i in 1 2 3; do jcmd 4711 Thread.print -l > dump-$i.txt; sleep 5; done\n// jcmd 4711 Thread.dump_to_file threads.txt\n// read: the name, the state, the first line of our code, the lock lines\n\nfun refresh() {\n    val fresh = store.fetch()                  // slow: no lock here, and a time limit in the client\n    synchronized(lock) {\n        catalog = fresh                        // short: only put the result in\n    }\n}"}}
 },
 "recap": [
  "Take three dumps with `jcmd <pid> Thread.print -l` before you restart. Read the name, the state, the first line of your code, and the lock lines.",
  "`RUNNABLE` does not mean busy. Compare `cpu=` in two dumps.",
  "Follow the address of the lock to the thread that has it. Repair that thread, and not the queue.",
  "The same stack with no new processor time is stuck. With more processor time it is hot. With no code of yours it is idle.",
  "Virtual threads are only in `Thread.dump_to_file`. Count them by the first line of your code."
 ],
 "quiz": [
  {"q": "30 threads say `parking to wait for` with the same address of a `ReentrantLock`. No thread says `locked` with this address. What do you do next?",
   "options": ["Nothing, because the lock is free", "Take a dump with `-l`, and look for the address in the lists of owned locks", "Restart the service, because this is a deadlock", "Look for the address in a dump of yesterday"], "answer": 1,
   "why": "A `ReentrantLock` does not belong to a block of code, so there is no line `- locked`. With `-l`, each thread has a list of such locks that it owns."},
  {"q": "A pool thread is in `LinkedBlockingQueue.take` in three dumps. Its processor time is the same, and no line is from your code. What is it?",
   "options": ["Stuck, because its stack did not change", "Hot, because it never leaves this line", "In a deadlock with the thread that gives it work", "Idle, because it waits for a task"], "answer": 3,
   "why": "A stuck thread and an idle thread both stand still. The difference is your code in the stack. Here there is none, so the pool has nothing to do."},
  {"q": "A refresh holds a lock and waits for a slow store. 40 requests wait for the lock. Which repair helps the requests most?",
   "options": ["Call the store first, and take the lock only for the new data", "Give the pool more threads for the requests", "Replace `synchronized` with a `ReentrantLock`", "Run the refresh in a thread with a higher priority"], "answer": 0,
   "why": "The lock is held for as long as the store needs. Move the call out, and the lock is held for a very short step. In our demo, the count went from 0 to about 240 reports. More threads only make the queue longer."},
  {"q": "A service has 8,000 requests on virtual threads. `Thread.print` shows about 40 threads, and none of your request code. Why?",
   "options": ["All requests ended before the dump", "Virtual threads have no stack while they wait", "This command shows only platform threads", "The option `-l` is missing in the command"], "answer": 2,
   "why": "`Thread.print` has only platform threads. `Thread.dump_to_file` has the virtual ones too. In our service, it had all 10,200 of them."},
  {"q": "A dump says that a hot thread is at the end of a short loop. A profile of JFR says that most time is in a method that this loop calls. Which one do you use for the line to change?",
   "options": ["The dump, because it stops the real thread", "The profile, because a dump sees a thread only at a safepoint", "Neither, because the two do not agree", "The dump, because it has the locks too"], "answer": 1, "from": "perf-06",
   "why": "For a dump, the thread goes on to the next safepoint, often the jump back of the loop. So the top line can be wrong. Use a dump to find the hot thread, and a profile to find the line."}
 ],
 "flashcards": [
  {"front": "Which command takes a thread dump with all locks?", "back": "`jcmd <pid> Thread.print -l`"},
  {"front": "In which order do you read a thread in a dump?", "back": "The name, the state, the first line of your code, the lock lines."},
  {"front": "A thread is `RUNNABLE`. How do you see if it works?", "back": "Compare `cpu=` in two dumps. If it grows, the thread works."},
  {"front": "How do you find the thread that has a `synchronized` lock?", "back": "Search the same dump for `- locked` with the same address."},
  {"front": "Why do you need `-l`?", "back": "It shows who owns a `ReentrantLock`. Without it, you see only who waits."},
  {"front": "Stuck or idle: what is the difference in a dump?", "back": "A stuck thread has your code in its stack. An idle one has only code of the pool."},
  {"front": "How do you see virtual threads?", "back": "`jcmd <pid> Thread.dump_to_file <file>`. Then count them by the first line of your code."}
 ],
 "terms": [
  {"term": "Thread dump", "plain": "A text with all threads of a JVM at one moment: name, state, stack and locks."},
  {"term": "BLOCKED", "plain": "The state of a thread that waits to go into a `synchronized` block."},
  {"term": "RUNNABLE", "plain": "The state of a thread that does not wait for something in Java. It can still sleep in the operating system."},
  {"term": "Monitor", "plain": "The lock that belongs to an object, used by `synchronized`."},
  {"term": "Owner", "plain": "The thread that has a lock now."},
  {"term": "Deadlock", "plain": "A circle of threads in which each one waits for a lock of the next one."},
  {"term": "Hot thread", "plain": "A thread that uses a processor all the time."},
  {"term": "Platform thread", "plain": "A Java thread with its own thread of the operating system. A virtual thread has none."}
 ],
 "explain_back": {
  "prompt": "A service does not answer, and a person on your team wants to restart it now. Explain what you do in the next minute, and how you find the thread to repair.",
  "answer": "I take three dumps with `jcmd` and `Thread.print -l`, five seconds apart. After that, we can restart. In the first dump I look at the end for a deadlock. Then I look for threads that are BLOCKED, and at the address of the lock that they want. I search for `- locked` with the same address, and I find the owner. I compare `cpu=` of the owner in the dumps. If it does not grow, the owner waits too, often for the network. The line of our code in its stack is the place to repair: the slow call must go out of the lock, with a time limit."
 },
 "deeper": {
  "minutes": 8,
  "body": "Do it by hand one time. Start the service in one terminal. It prints its number, and hangs for 120 seconds:\n\n```bash\n" + run("FrozenServiceJava") + "\n```\n\nIn a second terminal, run `jcmd <pid> Thread.print -l` with this number. Then try `kill -3 <pid>`, and look at the first terminal.\n\nA program can look for a deadlock itself: `ManagementFactory.getThreadMXBean().findDeadlockedThreads()`.\n\nThe `nid` in a dump is the number that the operating system uses. From JDK 18 on, it is a decimal number, as in `top -H`. In JDK 17 and earlier, it is hexadecimal, for example `nid=0x8203`. Not measured on the test Mac, which has no JDK 17. Source: the change JDK-8268425."
 },
 "sources": [
  {"title": "The jcmd command, JDK 25", "url": JCMD},
  {"title": "JEP 444: Virtual Threads, the part about thread dumps", "url": JEP},
  {"title": "HotSpotDiagnosticMXBean.dumpThreads (Java 25)", "url": HOT},
  {"title": "ThreadMXBean (Java 25)", "url": MX},
  {"title": "JDK-8268425: the nid as a decimal number", "url": NID}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/perf08_stage.py)
from perf08_stage import STAGE
L["stage"] = STAGE
save(L)
