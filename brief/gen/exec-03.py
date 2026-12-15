"""Lesson exec-03, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/exec03.py

Each number in this lesson comes from a run on the test Mac (Apple M2 Max, 12 cores, macOS 27.0.1,
OpenJDK 25.0.5), or from a source that the lesson links. The runs are listed in brief/retrofit/exec-03.md.
"""
import json, pathlib, re, sys, textwrap
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, compare, figure

lab = "labs/executors/src"
P = "java/workbench/executors/l03"
K = "kotlin/workbench/executors/l03"
read = lambda p: (ROOT / p).read_text()
demo = lambda name: f"./gradlew :executors:demo -Pmain=workbench.executors.l03.{name}"
def kt(name):
    """The Kotlin twin of a Java demo: Foo.kt with a top-level main, class FooKt."""
    return {"lang": "kotlin", "title": f"{name}.kt", "src": read(f"{lab}/demo/{K}/{name}.kt"),
            "run": demo(f"{name}Kt"), "file": f"{lab}/demo/{K}/{name}.kt"}
def jv(name):
    return {"lang": "java", "title": f"{name}.java", "src": read(f"{lab}/demo/{P}/{name}.java"),
            "run": demo(name), "file": f"{lab}/demo/{P}/{name}.java", "alt": kt(name)}
def pair(java, kotlin):
    """A Java fence and its Kotlin twin, side by side, as the validator expects."""
    return f"```java\n{java}\n```\n\n```kotlin\n{kotlin}\n```"
def body(text, **pairs):
    """Put each code pair in its place: the text has a line @NAME@ for the pair NAME."""
    for k, v in pairs.items():
        assert f"@{k}@" in text, k
        text = text.replace(f"@{k}@", v)
    assert not re.search(r"@[A-Z]+@", text), "a pair has no place"
    return text
def cut(path, first, n):
    """n lines of a lab file, from the line that contains `first`, with the indent removed."""
    lines = read(path).splitlines()
    i = next(k for k, l in enumerate(lines) if first in l)
    return textwrap.dedent("\n".join(lines[i:i + n]))

WALL_J = cut(f"{lab}/demo/{P}/BulkheadDemo.java", "!bank.tryAcquire()", 10)
WALL_K = cut(f"{lab}/demo/{K}/BulkheadDemo.kt", "!bank.tryAcquire()", 10)
assert WALL_J.rstrip().endswith("}") and "bank.release()" in WALL_J
assert WALL_K.rstrip().endswith("}") and "bank?.release()" in WALL_K

# ------------------------------------------------------------------ part 1
S0 = """For work that only computes, give the pool one thread for each core. More threads do not make the work faster.

Work of this kind is CPU-bound: it keeps a core of the processor busy from start to end, and it waits for nothing. `CpuBoundDemo` has 96 such tasks. Each task computes the SHA-256 checksum of 16 MB of data. A checksum is a short number that changes when one byte of the data changes.

The demo runs the same 96 tasks on six pools. The sizes come from the number of cores: 1, 2, 4, the cores, 2 times the cores and 4 times the cores. On the test Mac, one run printed:

```text
availableProcessors() = 12
  1 threads:   631 ms   (checksum 1070)
  2 threads:   316 ms   (checksum 1070)
  4 threads:   159 ms   (checksum 1070)
 12 threads:    78 ms   (checksum 1070)
 24 threads:    68 ms   (checksum 1070)
 48 threads:    77 ms   (checksum 1070)
```

The checksum is the same in each row, so each pool did the same work. Two threads took half the time of one thread, and four threads took a quarter. Then the gain stopped. In three runs, 12 threads took 70 to 79 ms, and 48 threads took 77 to 89 ms.

Why? A core runs one thread at a time. With 12 cores and 48 threads, a thread gets a core only when a second thread gives it up. The operating system changes between the threads, and each change costs time and does no work.

Why are 12 threads only 8 times faster than 1 thread, and not 12 times? The test Mac has 8 fast cores and 4 slow cores that save power. Your curve depends on your cores, and on the other programs that run.

So ask the JVM for the number: `Runtime.getRuntime().availableProcessors()`. Do not take it from the data sheet of the hardware. In a Linux container, the JVM reads the CPU limit of the container, as the documentation of the `java` command says. The option `-XX:ActiveProcessorCount` sets the number by hand: with the value 2, the test Mac printed `availableProcessors() = 2`.

The book *Java Concurrency in Practice* suggests one thread more than the cores. The extra thread uses a core when one thread stops for a page fault. One more thread is fine. Fifty threads for checksums only take turns.

Next action: do the box below, and find the pool size where the time stops getting smaller."""

rows0 = [("1 thread", 631, "631 ms", "sky"), ("2 threads", 316, "316 ms", "sky"), ("4 threads", 159, "159 ms", "sky"),
         ("12 threads", 78, "78 ms", "sky"), ("24 threads", 68, "68 ms", "sky"), ("48 threads", 77, "77 ms", "sky")]
aria0 = ("Bars: the time for 96 checksums on six pools. 1 thread: 631 milliseconds. 2 threads: 316. 4 threads: 159. 12 threads: 78. "
         "24 threads: 68. 48 threads: 77.")
FIG0 = figure("From 12 threads up, more threads did not make the 96 checksums faster",
              "The time for the same 96 checksums on six pools, in milliseconds. The test Mac has 12 cores.",
              bars(rows0, 640, aria0, accent=3), bars(rows0, 640, aria0, accent=3, wide=False),
              "One run of `CpuBoundDemo` on the test Mac. In three runs, 12 threads took 70 to 79 ms, 24 threads 68 to 72 ms and 48 threads 77 to 89 ms.")

# ------------------------------------------------------------------ part 2
S1 = """For work that waits, give each core more than one thread. A thread that waits uses no core, so a second thread can use the core in that time.

Most tasks of a service are I/O-bound. They compute for a small part of their time, and they wait for the network or a disk for the rest. An example: a product page of a shop computes for 20 ms. Then it asks a slow web service for the stock level, and it waits 180 ms for the answer.

One page needs a core for 20 ms of each 200 ms. So one thread keeps a core busy for one tenth of the time, and ten threads keep it busy all the time. The book *Java Concurrency in Practice* gives this as a formula:

```text
threads = cores x target CPU use x (1 + wait time / compute time)
```

For the page, 180 / 20 = 9, and 1 + 9 gives 10 threads for each core. The target CPU use is the fraction of the time that you want the cores to be busy.

`IoBoundDemo` tests the formula. Each of its tasks computes for about 20 ms and then waits 180 ms. On the test Mac, with 12 cores, one run printed:

```text
threads     tasks/s   cores busy   compute part
     12          55     1.5 of 12          29 ms
     60         267     6.0 of 12          25 ms
    120         415     9.4 of 12          74 ms
    240         460    10.5 of 12         275 ms
```

With one thread for each core, most cores were idle: 1.2 to 1.5 of 12 were busy in three runs. Five times the threads ended about five times the tasks. Ten threads for each core kept 9.2 to 9.4 cores busy.

Then the gain stops. From 120 to 240 threads, the pool ended only about 10 percent more tasks. The compute part of a task went from about 70 ms to about 270 ms, because the threads waited for a core. That is the reason for a target below 100 percent. With a target of 0.5, the formula gives 60 threads, and at 60 threads the compute part stayed at 23 to 25 ms.

The formula has two limits:

- It needs measured times. Put a timer around the call that waits, and a second timer around the full task.
- It counts only the cores. It knows nothing about a database that accepts 20 connections.

Next action: do the box below, and compare the row of 120 threads with the row of 240 threads."""

rows1 = [("12 threads", 1.5, "1.5 of 12 cores", "sky"), ("60 threads", 6.0, "6.0 of 12 cores", "sky"),
         ("120 threads", 9.4, "9.4 of 12 cores", "sky"), ("240 threads", 10.5, "10.5 of 12 cores", "sky")]
aria1 = ("Bars: the number of cores that the tasks kept busy, of 12. 12 threads: 1.5 cores. 60 threads: 6.0 cores. 120 threads: 9.4 cores. "
         "240 threads: 10.5 cores.")
FIG1 = figure("One thread for each core kept 1.5 of 12 cores busy, and ten for each core kept 9.4 busy",
              "The cores that the JVM kept busy, for tasks that compute for about 20 ms and wait 180 ms. A full bar is 12 cores.",
              bars(rows1, 12, aria1, accent=0), bars(rows1, 12, aria1, accent=0, wide=False),
              "One run of `IoBoundDemo` on the test Mac. Three runs gave 1.2 to 1.5, 5.6 to 6.0, 9.2 to 9.4 and 10.1 to 10.5 cores.")

# ------------------------------------------------------------------ part 3 (the video is here)
S2 = """Multiply the arrival rate by the time inside. The result is the average number of requests that are inside your program at the same time.

Picture the ticket window of a cinema. Two people join the line in each minute, and each person spends 5 minutes there. How many people do you see at the window? About 10: 2 arrive in a minute, and each one stays 5 minutes.

That multiplication is **Little's law**:

```text
L = λ x W
```

- `L` is the average number of things inside.
- `λ` (lambda) is the arrival rate: the number of things that arrive in each second.
- `W` is the average time that one thing spends inside. For a request, this time is its latency.

The law holds for each stable system: a system where, on average, as many things leave as arrive. JEP 444, the design document of virtual threads, uses the same law for server applications.

Now the shop. At its busiest, the website gets 400 requests in a second, and a request takes 250 ms on average. So 400 x 0.25 = 100 requests are inside at the same time. If each request holds one thread from start to end, 100 threads are busy.

Turn the law around, and it gives the limit of a pool: λ = L / W. Take a pool of 50 threads, with requests that hold a thread for 250 ms. It ends at most 50 / 0.25 = 200 requests in a second. If 400 arrive, 200 more requests go into the queue in each second. The time in the queue is part of `W` also, so the latency grows as long as the load stays.

The picture of the cinema breaks at this point. People who see a long line go away. A queue with no limit sends nobody away.

Next action: do the box below with a pencil."""

def law(wide):
    label = ("Flow from left to right. 400 requests arrive in each second. 100 requests are inside, because each one stays 250 milliseconds. "
             "400 requests leave in each second.")
    cards = [("400 requests", "arrive in each second", "sky"), ("100 requests inside", "each one stays 250 ms", "acc"),
             ("400 requests", "leave in each second", "sky")]
    if wide:
        s = Svg(700, 76, label)
        for i, (t, sub, hue) in enumerate(cards):
            s.card(10 + i * 245, 10, 190, 56, t, hue, sub=sub)
        s.line(202, 38, 253, 38, "ln", True).line(447, 38, 498, 38, "ln", True)
        return s.svg()
    s = Svg(340, 214, label)
    for i, (t, sub, hue) in enumerate(cards):
        s.card(60, 4 + i * 78, 220, 50, t, hue, sub=sub)
    s.line(170, 56, 170, 80, "ln", True).line(170, 134, 170, 158, "ln", True)
    return s.svg()

FIG2 = figure("400 requests in a second that each stay 250 ms keep 100 requests inside",
              "The requests that arrive, are inside and leave, for the busiest hour of the shop. 400 x 0.25 s = 100.",
              law(True), law(False),
              "A calculation with Little's law, and no measurement. The law needs a stable system: as many requests leave as arrive.")

# ------------------------------------------------------------------ part 4
S3 = """Measure `W`, and the law predicts what a pool can do. For work that waits, a pool ends at most its threads divided by the time that a request holds a thread.

Throughput is the work that ends in each second. `LittlesLawDemo` sends 200 requests to pools of 5, 10, 20 and 40 threads. Each request calls `Thread.sleep(50)`, in place of a call to the slow web service. The demo measures two things for each pool: the requests that end in a second, and the average time that a request holds a thread. On the test Mac, one run printed:

```text
threads     measured   time on a thread   threads / time
      5     87 req/s              56 ms         89 req/s
     10    174 req/s              57 ms        176 req/s
     20    339 req/s              57 ms        351 req/s
     40    664 req/s              56 ms        714 req/s
```

Each time the threads doubled, the throughput doubled. For 5, 10 and 20 threads, the measured number was 0 to 4 percent below `threads / time` in three runs. For 40 threads, it was 4 to 7 percent below. A probable cause: 200 requests are only five rounds for 40 threads, so the start of 40 threads has more weight.

Look at the third column. The code says 50 ms, and a request held its thread for 56 to 57 ms. On the test Mac, `Thread.sleep(50)` returned about 7 ms late. A prediction from the 50 ms of the code gives 100, 200, 400 and 800 requests in a second. Each of these numbers was 14 to 20 percent too high.

So measure `W` in the program that runs. Do not take it from the code or from a document.

Faster cores do not help this pool, because its requests wait and do not compute. More threads help, as long as the threads are the smallest limit.

Next action: run the box below, and compare the two `req/s` columns."""

rows3 = [("5 threads", 87, "87 req/s", "sky"), ("10 threads", 174, "174 req/s", "sky"), ("20 threads", 339, "339 req/s", "sky"),
         ("40 threads", 664, "664 req/s", "sky")]
aria3 = ("Bars: the requests that ended in a second. 5 threads: 87. 10 threads: 174. 20 threads: 339. 40 threads: 664.")
FIG3 = figure("Each time the threads doubled, the pool ended twice the requests in a second",
              "The requests that ended in a second, for 200 requests that each held a thread for 56 to 57 ms.",
              bars(rows3, 700, aria3, accent=3), bars(rows3, 700, aria3, accent=3, wide=False),
              "One run of `LittlesLawDemo` on the test Mac. The threads divided by the measured time give 89, 176, 351 and 714 requests in a second.")

# ------------------------------------------------------------------ part 5
S4 = """Find the smallest limit that each request passes, and size the pool from that limit. The threads above this limit only wait.

A request needs more than a thread. Most services read from a database, and a database accepts a fixed number of connections. So a program keeps a connection pool: a fixed set of open connections that the threads borrow and give back.

`LittlesLawDemo` shows the effect. With the argument `db`, each request must also hold one of only 10 connections while it waits. The connection pool of the demo is a `Semaphore` with 10 permits. On the test Mac, one run printed:

```text
threads     measured   time on a thread   threads / time
      5     88 req/s              56 ms         89 req/s
     10    174 req/s              57 ms        177 req/s
     20    173 req/s             112 ms        179 req/s
     40    174 req/s             210 ms        191 req/s
```

Up to 10 threads, nothing changed. Then the throughput stayed at 171 to 175 requests in a second in three runs. That number is 10 connections divided by 0.057 s.

Look at the third column again. With 40 threads, a request held its thread for 207 to 210 ms. About 57 ms of that was work, and the rest was the line for a connection. Little's law still holds, and it shows the cost. More threads made `W` longer, and they added no throughput.

Now picture a team that doubles a slow pool from 20 to 40 threads. In the demo, that change gave 173 and then 174 requests in a second. The thread count is the easiest setting to change, and in this case it is the wrong one.

So start at the far end of the path. The limit can be the connection pool of the database, the connections that a web service allows, or a limit of calls in a second. Divide that limit by the time that a request holds it. The result is the real throughput of the path.

Next action: run the box below, and find the row where the throughput stops."""

rows4 = [("5 threads", 88, "88 req/s", "sky"), ("10 threads", 174, "174 req/s", "sky"), ("20 threads", 173, "173 req/s", "sky"),
         ("40 threads", 174, "174 req/s", "sky")]
aria4 = ("Bars: the requests that ended in a second, with only 10 connections. 5 threads: 88. 10 threads: 174. 20 threads: 173. "
         "40 threads: 174. A mark at 664 shows the result of 40 threads with no connection limit.")
FIG4 = figure("With 10 connections, 40 threads ended no more requests than 10 threads",
              "The requests that ended in a second when each request also held one of 10 connections. The mark is the result with no such limit.",
              bars(rows4, 700, aria4, accent=3, ref=(664, "40 threads, no limit: 664")),
              bars(rows4, 700, aria4, accent=3, wide=False, ref=(664, "no limit: 664")),
              "One run of `LittlesLawDemo` with the argument `db` on the test Mac. In three runs, 10, 20 and 40 threads ended 171 to 175 requests in a second.")

# ------------------------------------------------------------------ part 6
S5 = body("""Give each slow service its own limit. Then one slow service cannot take all threads of a pool that other work shares.

A **bulkhead** is that limit. The name comes from the walls inside a ship: water in one part does not sink the ship. In code, a bulkhead is a separate pool for one service, or a `Semaphore` around the call.

`BulkheadDemo` shows the problem first. One pool of 8 threads gets two kinds of requests in about one second. It gets 100 order history pages of 10 ms each, and 40 card payments. The bank is slow, and each payment waits 500 ms for it. Little's law gives 40 x 0.5 = 20 payments inside, and the pool has 8 threads. On the test Mac, one run printed:

```text
no limit for the bank:  history pages under 50 ms:  18 of 100, slowest 1,297 ms | payments: 40 paid,  0 refused
4 permits for the bank: history pages under 50 ms: 100 of 100, slowest    18 ms | payments: 12 paid, 28 refused
```

With no limit, the payments filled all 8 threads. The history pages never call the bank, and they waited behind the payments. Only 18 of 100 pages came in under 50 ms. The slowest page took 1,297 to 1,322 ms in three runs.

The second line has a `Semaphore` with 4 permits around the call to the bank. A payment that gets no permit fails at once:

@WALL@

Now the payments hold at most 4 threads, and 4 threads stay free. All 100 history pages came in under 50 ms, and the slowest page took 16 to 22 ms.

The bulkhead has a price: the demo refused 28 of 40 payments. Four permits let 4 / 0.5 = 8 payments through in a second, and no pool setting makes the bank faster. A fast refusal lets the shop tell the customer at once, and the other pages stay fast.

Next action: run the box below, and compare the two lines.""", WALL=pair(WALL_J, WALL_K))

def wall(limit):
    """The 8 threads of the pool in two groups of 4, and under them the work that stays outside."""
    def draw(s, x, y):
        s.text(x + 160, y + 14, "the 8 threads of the pool", "cap mute")
        for g in range(2):
            pages = limit and g == 1
            s.rect(x, y + 24 + g * 60, 320, 52, "card acc" if pages else "card", rx=7)
            for i in range(4):
                s.card(x + 8 + i * 77, y + 32 + g * 60, 73, 36, "page" if pages else "payment", "mint" if pages else "stone", cls="cap")
        s.text(x + 160, y + 162, "outside", "cap mute")
        if limit:
            s.card(x + 40, y + 172, 240, 36, "28 of 40 payments refused", "stone", cls="cap")
        else:
            s.card(x + 40, y + 172, 240, 36, "the history pages wait", "mint", cls="cap")
        s.text(x + 160, y + 232, f"{'100' if limit else '18'} of 100 pages under 50 ms", "lbl")
    return draw

aria5 = ("Two panels with the 8 threads of one pool, in two groups of 4. Left, no limit for the bank: payments hold all 8 threads, the history "
         "pages wait outside, and 18 of 100 pages came in under 50 milliseconds. Right, 4 permits for the bank: payments hold 4 threads, "
         "the 4 free threads run history pages, 100 of 100 pages came in under 50 milliseconds, and 28 of 40 payments were refused.")
WALL = ("No limit for the bank", wall(False)), ("4 permits for the bank", wall(True))
FIG5 = figure("With 4 permits for the bank, 4 of the 8 threads stay free for the history pages",
              "Each small card is one thread and the work that it has. The slow bank holds each payment for 500 ms.",
              compare(aria5, 240, *WALL), compare(aria5, 240, *WALL, wide=False),
              "One run of `BulkheadDemo` on the test Mac. Three runs gave the same counts. The price of the limit: 28 of 40 payments refused.")

# ------------------------------------------------------------------ the record
L = {
 "id": "exec-03",
 "format": 2,
 "title": "Sizing a pool: CPU-bound, IO-bound and Little's law",
 "minutes": 65,
 "goal": "By the end, you can size a pool from measured times, for work that computes and for work that waits. You can find the smallest limit of a path, and put a bulkhead around a slow service.",
 "before": [
  {"id": "exec-02", "idea": "A `ThreadPoolExecutor` starts a thread above its core size only when its queue is full, and a queue with no limit is never full."},
  {"id": "conc-10", "idea": "A `Semaphore` holds a fixed number of permits, and `tryAcquire()` returns `false` at once when no permit is free."}
 ],
 "warmup": {
  "q": "A job computes 96 checksums, and it waits for nothing. On the test Mac, with 12 cores, a pool of 12 threads took 70 to 79 ms. How long did a pool of 48 threads take?",
  "options": ["About 20 ms: four times the threads, a quarter of the time", "About 40 ms: half the time", "77 to 89 ms: no gain", "About 300 ms: four times as long"],
  "answer": 2,
  "why": "Three runs of `CpuBoundDemo` on the test Mac gave 77 to 89 ms for 48 threads. A core runs one thread at a time, so 36 of the 48 threads wait for a core. More threads help only when a thread waits for something that is not a core."
 },
 "sections": [
  {"h": "Work that computes: one thread for each core", "body": S0, "figure": FIG0,
   "refs": [{"title": "The java command (JDK 25): -XX:ActiveProcessorCount and container support", "url": "https://docs.oracle.com/en/java/javase/25/docs/specs/man/java.html", "kind": "docs"}],
   "try": {"title": "Find where the curve goes flat", "minutes": 3,
    "steps": ["Write the number of cores of your machine, and the pool size after which you expect no gain.",
              "Run the command of the box from the `labs` folder.",
              "Check that the checksum is the same in each row."],
    "code": jv("CpuBoundDemo"),
    "expect": "The time is about half from 1 to 2 threads, and again from 2 to 4 threads. From the number of cores up, the time stays near one value, or it gets a little longer. On the test Mac, with 12 cores, 12 threads took 70 to 79 ms and 48 threads took 77 to 89 ms. Your times will be different, and they change with the load of the machine."}},
  {"h": "Work that waits: about ten threads can share one core", "body": S1, "figure": FIG1,
   "try": {"title": "See the cores fill up", "minutes": 4,
    "steps": ["Write the pool size that the formula gives for your machine at a target CPU use of 1.0.",
              "Run the command of the box from the `labs` folder. On the test Mac, it took 14 seconds.",
              "Find the first row where the compute part is much longer than 20 ms."],
    "code": jv("IoBoundDemo"),
    "expect": "The column `tasks/s` grows with the threads up to about 10 threads for each core, and then it grows little. The column `cores busy` shows why: one thread for each core keeps about one tenth of the cores busy. On the test Mac, the compute part was 22 to 29 ms for 12 and 60 threads. It was 69 to 74 ms for 120 threads, and 268 to 277 ms for 240 threads. Your numbers depend on your cores."}},
  {"h": "Little's law: count the requests inside", "body": S2, "figure": FIG2,
   "refs": [{"title": "JEP 444: Virtual Threads (the part on Little's law)", "url": "https://openjdk.org/jeps/444", "kind": "read"}],
   "try": {"title": "Count the requests inside", "minutes": 3,
    "steps": ["A service gets 300 requests in a second, and each one spends 400 ms inside. Calculate the number inside.",
              "A pool has 20 threads, and each request holds a thread for 100 ms. Calculate the most requests that it ends in a second.",
              "Write the arrival rate and the latency of one service that you know, and multiply them."],
    "expect": "300 x 0.4 = 120 requests inside. 20 / 0.1 = 200 requests in a second: each thread ends ten requests in a second. Your own two numbers give the threads that your service needs, if each request holds one thread from start to end."}},
  {"h": "Check the law on a pool: threads divided by the time on a thread", "body": S3, "figure": FIG3,
   "try": {"title": "Check Little's law", "minutes": 3,
    "steps": ["Write the throughput that you expect for 40 threads, from the 50 ms in the code.",
              "Run the command of the box from the `labs` folder.",
              "Compare the column `measured` with the column `threads / time`."],
    "code": jv("LittlesLawDemo"),
    "expect": "The two `req/s` columns agree within some percent. On the test Mac, three runs gave 87 to 88, 174, 339 to 345 and 664 to 676 requests in a second. The column `time on a thread` showed 56 to 57 ms, and not the 50 ms of the code. If your sleep is nearer to 50 ms, your numbers are nearer to 100, 200, 400 and 800."}},
  {"h": "The smallest limit wins", "body": S4, "figure": FIG4,
   "refs": [{"title": "About Pool Sizing (HikariCP wiki)", "url": "https://github.com/brettwooldridge/HikariCP/wiki/About-Pool-Sizing", "kind": "read"},
            {"title": "HikariCP README: maximumPoolSize, default 10", "url": "https://github.com/brettwooldridge/HikariCP#frequently-used", "kind": "docs"},
            {"title": "Spring Boot application properties: server.tomcat.threads.max, default 200", "url": "https://docs.spring.io/spring-boot/appendix/application-properties/index.html", "kind": "docs"}],
   "try": {"title": "Reach the connection limit", "minutes": 3,
    "steps": ["Write the four throughput numbers that you expect with only 10 connections.",
              "Add `-Pargs=db` to the command of the `LittlesLawDemo` box, and run it.",
              "Read the column `time on a thread` for 20 and 40 threads."],
    "code": {"lang": "bash", "title": "LittlesLawDemo with 10 connections", "src": demo("LittlesLawDemo") + " -Pargs=db\n"},
    "expect": "Pools of 5 and 10 threads give the same numbers as before. Pools of 20 and 40 threads stay at the number of 10 threads. On the test Mac, that was 171 to 175 requests in a second. The time on a thread grows to about 110 ms and about 210 ms, because the extra threads wait in `connections.acquire()`."}},
  {"h": "A wall for each slow service: the bulkhead", "body": S5, "figure": FIG5,
   "try": {"title": "Move the wall", "minutes": 4,
    "steps": ["Run the command of the box from the `labs` folder, and compare the two lines.",
              "Change `new Semaphore(4)` to `new Semaphore(8)`, and write what you expect for the history pages.",
              "Run the demo again. Then undo the change."],
    "code": jv("BulkheadDemo"),
    "expect": "With 4 permits, all 100 history pages come in under 50 ms, and the demo refuses 28 of 40 payments. With 8 permits, the second line is the same as the first line. On the test Mac, three runs gave 18 of 100 pages, 40 paid and 0 refused. A bulkhead that is as large as the pool is no wall. With 7 permits, one thread stays free: 100 of 100 pages, and 19 payments refused."}}
 ],
 "analogy": "Two kitchens have four chopping boards each. In the first kitchen, the cooks only chop, so four cooks are enough: a fifth cook waits for a board. In the second kitchen, a cook prepares a dish for one minute, and then the dish bakes for nine minutes. A cook who waits for the oven needs no board, so ten cooks can share one board, and forty can share four. The picture breaks at the wait. A real cook prepares the next dish while the first one bakes, and a thread that waits does nothing else.",
 "in_your_world": "Two defaults meet in many Spring Boot services. The documentation of Spring Boot gives 200 as the default of `server.tomcat.threads.max`. The README of HikariCP gives 10 as the default of `maximumPoolSize`. So 200 request threads share 10 database connections. That can be correct, because a request holds a connection for only a part of its time. Measure the time that a request waits for a connection before you change one of the two numbers.",
 "mistake": "The usual mistake is to add threads when a pool is slow. In `LittlesLawDemo` with 10 connections, 20 threads ended 172 to 175 requests in a second, and 40 threads ended 174 to 175. The time on a thread went from about 110 ms to about 210 ms. The sign is a pool where most threads wait in the same call, for example in the method that gets a connection. Find that limit first, and change the thread count last.",
 "compare": {
  "title": "The wall of a bulkhead in Java and Kotlin",
  "java": {"title": "BulkheadDemo.java (the payment task)", "src": WALL_J + "\n"},
  "kotlin": {"title": "BulkheadDemo.kt (the payment task)", "src": WALL_K + "\n"},
  "note": "The two versions ran on the test Mac, and they printed the same counts. With no limit, 18 of 100 history pages came in under 50 ms, and with 4 permits, 100 of 100. A Kotlin lambda leaves with a label: `return@execute`. The call `bank?.release()` is the Kotlin form of the `null` check. The `Bulkhead` class of the lab puts the same three steps into one method: get a permit, call, and release in `finally`."
 },
 "worked": {
  "title": "Size the pool of the product page from measured numbers",
  "steps": [
   {"say": "A load test of the product page gives these numbers. They are an example with round numbers, and no run of this lesson. Write the pool size that you expect before you read on.",
    "code": "busiest hour             400 requests in a second\nCPU for each request     10 ms   (read the request, find the product, add the tax)\nwait for each request    140 ms  (the slow web service)\ncores                    8\nthe web service allows   50 connections from this program", "lang": "text"},
   {"say": "Count the requests inside with Little's law. Each request spends 10 + 140 = 150 ms inside. If each request holds a thread from start to end, the pool needs 60 threads.",
    "code": "L = 400 x 0.150 s = 60 requests inside", "lang": "text"},
   {"say": "Check the cores. 400 requests x 10 ms = 4 seconds of CPU in each second, so 4 of the 8 cores are busy: 50 percent. The formula for work that waits gives the same pool at that target.",
    "code": "8 x 0.5 x (1 + 140 / 10) = 60 threads", "lang": "text"},
   {"say": "Now the limit at the far end of the path. The web service allows 50 connections, and a call holds one for 140 ms. So the path ends at most 357 requests in a second, and 400 arrive. In a pool of 60 threads, 10 threads wait for a connection.",
    "code": "50 / 0.140 s = 357 requests in a second   (400 arrive)", "lang": "text"},
   {"say": "So put the calls to the web service behind a bulkhead of 50 permits, and keep 60 threads for the page. The real capacity of the page is 357 requests in a second. To get to 400, the web service must allow more connections, or the page must call it less. No pool setting does that.",
    "code": "Bulkhead stock = new Bulkhead(\"stock-service\", 50, Duration.ofMillis(100));\nExecutorService pages = new ThreadPoolExecutor(\n        60, 60, 0, TimeUnit.SECONDS,\n        new ArrayBlockingQueue<>(60));   // a queue with a limit", "lang": "java",
    "alt_lang": "kotlin", "alt_code": "val stock = Bulkhead(\"stock-service\", 50, Duration.ofMillis(100))\nval pages: ExecutorService = ThreadPoolExecutor(\n    60, 60, 0, TimeUnit.SECONDS,\n    ArrayBlockingQueue(60))   // a queue with a limit"}
  ]
 },
 "lab": {
  "title": "The arithmetic of a pool, and a bulkhead",
  "minutes": 15,
  "files": [f"{lab}/main/{P}/PoolSizing.java", f"{lab}/main/{P}/Bulkhead.java"],
  "run": "./gradlew :executors:test --tests 'workbench.executors.l03.*'",
  "steps": [
   "Run the tests. On the test Mac, all 9 tests failed before the work.",
   "Write the four methods of `PoolSizing`. Change a `Duration` to seconds with `d.toNanos() / 1e9`.",
   "In `Bulkhead.call`, get a permit with `tryAcquire` and the maximum wait. Throw `BulkheadFullException` if that fails.",
   "Run the work, and release the permit in a `finally` block.",
   "Run the tests again, and write the number of tests that pass."
  ],
  "hints": [
   "Round up with `Math.ceil`, and use `Math.max(1, ...)` so that the result is never 0. The solution subtracts `1e-9` before it rounds up, so floating-point noise adds no thread.",
   "`Semaphore.tryAcquire(long timeout, TimeUnit unit)` with a timeout of 0 returns at once. It throws `InterruptedException`, and `call` can let that exception through.",
   "Do not wrap the exception of the work. One test checks that it gets the same `IOException` object back."
  ],
  "done_when": "All 9 tests in `SizingTest` pass."
 },
 "drill": {
  "title": "The formula and the law from memory",
  "minutes": 4,
  "prompt": "Close this page. Write the formula for work that waits, and Little's law. Then answer three questions. (a) Order history pages arrive at 1,200 in a second, and each one takes 40 ms: how many are inside? (b) The pool for those pages has 32 threads: what is the most that it ends in a second? (c) Each page holds one of 20 database connections for 25 ms: what is the limit of that path?",
  "answer": {"lang": "text", "src": "threads = cores x target CPU use x (1 + wait / compute)\nL = lambda x W\n\n(a) L = 1,200 x 0.040 s = 48 pages inside\n(b) lambda = L / W = 32 / 0.040 s = 800 in a second   (fewer than 1,200: the pool is too small)\n(c) 20 / 0.025 s = 800 in a second                    (the database path has the same limit)\n\nSo 48 threads alone do not help. The connection limit must go up also, or the 25 ms must go down."}
 },
 "recap": [
  "Work that only computes needs about one thread for each core. More threads take turns.",
  "Work that waits can share a core: threads = cores x target CPU use x (1 + wait / compute).",
  "Little's law: the requests inside are the arrival rate times the time inside.",
  "A pool of work that waits ends at most its threads divided by the time on a thread.",
  "The smallest limit of the path is the real limit. The threads above it only wait.",
  "A bulkhead gives one slow service its own limit, so the other work keeps its threads."
 ],
 "quiz": [
  {"q": "A program changes the size of photos. The work only computes, and the JVM sees 8 cores. A teammate changes the pool from 8 to 32 threads. What occurs to the throughput?",
   "options": ["It is about four times as large", "It stays about the same", "It is twice as large", "It goes to zero, because the threads deadlock"],
   "answer": 1,
   "why": "Eight cores run eight threads at a time, and the other 24 threads only take turns. In `CpuBoundDemo` on the test Mac, with 12 cores, 12 threads took 70 to 79 ms and 48 threads took 77 to 89 ms."},
  {"q": "A program gets 300 requests in a second, and each request spends 400 ms inside it. How many requests are inside at the same time, on average?",
   "options": ["75", "750", "120", "40"],
   "answer": 2,
   "why": "L = λ x W = 300 x 0.4 = 120. Write the units: requests in a second times seconds gives requests. The answer 75 divides 300 by 4, and 750 divides it by 0.4."},
  {"q": "A service runs on 4 cores with a target CPU use of 1.0. Each task computes for 10 ms and then waits 90 ms. Which pool size does the formula give?",
   "options": ["40", "4", "36", "400"],
   "answer": 0,
   "why": "4 x 1.0 x (1 + 90 / 10) = 4 x 10 = 40. The answer 36 uses wait / compute with no 1. The 1 counts the time that the task itself uses the core."},
  {"q": "Product pages, card payments and order history pages share one pool of 64 threads. The bank gets slow, and the order history pages, which never call the bank, get timeouts. Which change fixes that?",
   "options": ["Double the pool to 128 threads, so that some stay free", "Give the pool a queue with no limit", "Use `CallerRunsPolicy` for the pool", "Put a bulkhead around the calls to the bank"],
   "answer": 3,
   "why": "The slow calls fill each thread that the three kinds of work share. A bulkhead limits the threads that the bank calls can hold. In `BulkheadDemo`, 4 permits took the history pages from 18 of 100 under 50 ms to 100 of 100. A pool of twice the size only fills later."},
  {"q": "A pool is `new ThreadPoolExecutor(20, 200, 60, SECONDS, new LinkedBlockingQueue<>())`. 400 requests arrive in a second, and each one holds a thread for 250 ms. What occurs?",
   "options": ["It grows to 200 threads, which is enough", "It stays at 20 threads, and the queue grows", "It grows to the 100 threads that Little's law gives", "It rejects the requests that it cannot take"],
   "answer": 1,
   "why": "A queue with no limit is never full, so the pool starts no thread above its core size of 20. Twenty threads end at most 20 / 0.25 = 80 requests in a second. The other 320 go into the queue in each second, and the pool rejects nothing.",
   "from": "exec-02"}
 ],
 "flashcards": [
  {"front": "How many threads does work that only computes need?", "back": "About one for each core: `Runtime.getRuntime().availableProcessors()`. More threads only take turns."},
  {"front": "Give the formula for the size of a pool with work that waits.", "back": "threads = cores x target CPU use x (1 + wait time / compute time). Measure the two times."},
  {"front": "State Little's law.", "back": "L = λ x W: the average number inside is the arrival rate times the average time inside."},
  {"front": "What is the most that a pool of work that waits can end in a second?", "back": "Its threads divided by the time that a request holds a thread. 50 threads at 250 ms: 200 in a second."},
  {"front": "A pool has 40 threads, and each request needs one of 10 connections. What limits the throughput?", "back": "The 10 connections. In `LittlesLawDemo`, 40 threads ended the same 174 requests in a second as 10 threads."},
  {"front": "What is a bulkhead?", "back": "A limit of its own for one slow service: a separate pool, or a `Semaphore` around the call. The other work keeps its threads."}
 ],
 "terms": [
  {"term": "CPU-bound", "plain": "Work that only computes. A core is its limit, so more threads than cores do not help."},
  {"term": "I/O-bound", "plain": "Work that waits for the network or a disk for most of its time, so many tasks can share one core."},
  {"term": "Target CPU use", "plain": "The fraction of the time that you want the cores to be busy, from 0 to 1."},
  {"term": "Little's law", "plain": "The average number inside is the arrival rate times the average time inside."},
  {"term": "Throughput", "plain": "The work that ends in a unit of time, for example requests in a second."},
  {"term": "Latency", "plain": "The time of one request, from its arrival to its answer."},
  {"term": "Connection pool", "plain": "A fixed set of open connections to a database that threads borrow and give back."},
  {"term": "Bulkhead", "plain": "A limit of its own for one slow service, so that it cannot take all the threads."}
 ],
 "explain_back": {
  "prompt": "A teammate wants to set each pool to 500 threads, to be safe. Explain why that does not help. Use the cores, Little's law and the connection pool of the database.",
  "answer": "Threads help only while threads are the smallest limit. For work that computes, the limit is the cores: above one thread for each core, the threads take turns. For work that waits, Little's law gives the threads that the load needs: the arrival rate times the latency. At 400 requests in a second and 250 ms, that is 100 threads, so 400 of the 500 are idle. Each request also needs a database connection. With 20 connections, the threads above that limit wait in a line, and each request takes longer."
 },
 "deeper": {
  "minutes": 6,
  "body": "Why a target of 80 percent CPU use, and not 100? Queueing theory has a short answer. In its simplest model, the [M/M/1 queue](https://en.wikipedia.org/wiki/M/M/1_queue), the average time in the system is W = S / (1 - ρ). `S` is the time of the work alone, and `ρ` (rho) is the fraction of the time that the server is busy. At 50 percent, a request spends 2 x S in the system. At 80 percent, it spends 5 x S, and at 90 percent, 10 x S.\n\nA real service is not this simple, and `IoBoundDemo` shows the same shape. With 5.6 to 6.0 of 12 cores busy, the compute part took 23 to 25 ms. With 10.1 to 10.5 cores busy, it took 268 to 277 ms.\n\nThe `W` of Little's law is the measured time inside, with each wait in a line. With 10 connections in `LittlesLawDemo`, the time on a thread went from 57 ms to about 110 ms and then to about 210 ms. The throughput stayed the same. More threads make the limit higher only while the requests wait for a thread.\n\nThe wiki of HikariCP, a connection pool for Java, has the page [About Pool Sizing](https://github.com/brettwooldridge/HikariCP/wiki/About-Pool-Sizing). It gives a formula as a start: connections = (cores of the database server x 2) + the number of its disks. Its advice is a small pool, with application threads that wait for a connection."
 },
 "sources": [
  {"title": "Java Concurrency in Practice, Goetz et al., section 8.2 (the size of a thread pool)", "url": "https://jcip.net/"},
  {"title": "JEP 444: Virtual Threads (the part on Little's law)", "url": "https://openjdk.org/jeps/444"},
  {"title": "About Pool Sizing (HikariCP wiki)", "url": "https://github.com/brettwooldridge/HikariCP/wiki/About-Pool-Sizing"},
  {"title": "The java command (JDK 25): -XX:ActiveProcessorCount and container support", "url": "https://docs.oracle.com/en/java/javase/25/docs/specs/man/java.html"},
  {"title": "M/M/1 queue (Wikipedia)", "url": "https://en.wikipedia.org/wiki/M/M/1_queue"}
 ]
}
# the stage: the lesson in six steps, at the top of the page (brief/gen/exec03_stage.py)
from exec03_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/exec-03.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
