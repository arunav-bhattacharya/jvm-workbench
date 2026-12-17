"""Lesson pat-11, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/pat11.py

Each output and each compiler message in this lesson comes from a run or a compile of a lab demo on the test Mac
(Apple M2 Max, 12 cores, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21, Gradle with --offline). The runs are listed in
brief/retrofit/pat-11.md. The isometric scene is in brief/gen/iso/pat-11.js.
"""
import json, pathlib, re, sys, textwrap
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, sequence, compare, figure, iso

UNIT = "l11"
SRC = "labs/patterns/src"
J, K = f"{SRC}/demo/java/workbench/patterns/{UNIT}", f"{SRC}/demo/kotlin/workbench/patterns/{UNIT}"
MACHINE = "the test Mac (Apple M2 Max, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21)"
read = lambda p: (ROOT / p).read_text()
run = lambda cls: f"./gradlew :patterns:demo -Pmain=workbench.patterns.{UNIT}.{cls}"
def demo(java, kotlin, first="java"):
    """A Java demo and its Kotlin twin, read from the lab files. first: the language that the box shows first."""
    j = {"lang": "java", "title": f"{java}.java", "src": read(f"{J}/{java}.java"), "run": run(java), "file": f"{J}/{java}.java"}
    k = {"lang": "kotlin", "title": f"{kotlin}.kt", "src": read(f"{K}/{kotlin}.kt"), "run": run(kotlin + "Kt"), "file": f"{K}/{kotlin}.kt"}
    a, b = (j, k) if first == "java" else (k, j)
    a["alt"] = b
    return a
def cut(path, first, last, skip=0):
    """The lines of a demo from the line that contains `first` to the next line that contains `last`, with no indent."""
    rows = read(path).splitlines()
    a = [i for i, r in enumerate(rows) if first in r][skip]
    b = next(i for i, r in enumerate(rows) if i >= a and last in r)
    return textwrap.dedent("\n".join(rows[a:b + 1]))
def jv(name, first, last, skip=0): return cut(f"{J}/{name}.java", first, last, skip)
def kt(name, first, last, skip=0): return cut(f"{K}/{name}.kt", first, last, skip)
def pair(java, kotlin):
    """A Java fence and its Kotlin twin, side by side, as the validator expects."""
    return f"```java\n{java}\n```\n\n```kotlin\n{kotlin}\n```"
def both(kind, label, *args):
    """The wide and the phone drawing of one figure of the kit."""
    return kind(label, *args, wide=True), kind(label, *args, wide=False)
def save(L, video_min=0.0):
    """Write the record, and print the time estimate: read time, boxes, task, questions, drill, video."""
    words = [len(re.sub(r"```.*?```", " ", s["body"], flags=re.S).split()) for s in L["sections"]]
    m = sum(words) / 130 + sum(s["try"]["minutes"] for s in L["sections"] if "try" in s) + 3 * len(L["lab"]["steps"]) + 5 + L["drill"]["minutes"] + video_min
    out = ROOT / f"content/lessons/{L['id']}.json"
    out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
    print(out, words, f"estimate {m:.0f} min, record says {L['minutes']}")

# ------------------------------------------------------------------ part 1
S0 = """Let threads share one queue with a limit, and nothing else. One side puts work in, and the other side takes work out. This plan is Producer-Consumer.

It is Saturday morning in the shop. Orders come faster than anybody can pack them. So the counter puts each order slip on a rail, and four packers take the slips off. The counter knows no packer, and no packer knows the counter. They share only the rail.

In Java, the rail is a `BlockingQueue`. In Kotlin, it is a `Channel`. The two have room for 16 slips:

""" + pair(jv("ProducerConsumerDemo", "while (true) {", "packed.incrementAndGet();") + "\n}\n\n" + jv("ProducerConsumerDemo", "for (int i = 0; i < orders", "rail.put(new Closed())"),
           kt("ProducerConsumerDemo", "for (slip in rail)", "packed") + "\n\n" + kt("ProducerConsumerDemo", "repeat(orders)", "rail.close()")) + """

On """ + MACHINE + """, `ProducerConsumerDemo` printed this in each of three runs:

```text
packed 1000 of 1000, all packers finished: true
```

Why a limit of 16? If the rail is full, `put` waits. A fast counter then gets slower, and the name for that is backpressure. With no limit, the slips use more and more memory, and nobody sees the problem.

How does a packer know that the shop is closed? A thread that waits in `take` sees nothing. So the counter puts a special card on the rail: `Closed`. One `take` removes one card, so each packer needs its own. With one card for four packers, the demo printed:

```text
packed 1000 of 1000, all packers finished: false
```

Kotlin needs no card. `close()` ends each `for` loop when the rail is empty. Do not use `consumeEach` in a team. It cancels the channel when one packer stops. On the test Mac, the demo with it ended with `CancellationException: Channel was cancelled`.

Next action: run the box below, and then put only one card on the rail."""
ISO0 = iso("pat-11", "rail")   # the scene is in brief/gen/iso/pat-11.js
FIG0 = figure("The counter and the packers share only the rail", "The rail is between them. The picture shows one of the four packers.", ISO0["svg"], ISO0["phone"],
              "From `ProducerConsumerDemo`: 1,000 slips, a rail with 16 places, and four packers.", legend=ISO0["legend"])

# ------------------------------------------------------------------ part 2
S1 = """If a job already runs, return immediately. Do not wait, and do not start it again. This plan has the name Balking.

The stock count goes along each shelf and counts. A timer starts it at closing time. The manager has a button for it too. Two counts at the same time are bad: they read the same shelves, and they write two different lists. If a count runs, the button must do nothing.

A flag tells if a count runs. But read this code with two threads in your head:

```java solo
if (running.get()) return false;
running.set(true);
```

The timer reads `false`. Before it writes `true`, the button reads `false` too. Then the two start a count. To look and then to write are two steps, and another thread can come between them.

`compareAndSet` does the two in one step. It writes `true` only if the value is `false`, and it tells you if it did:

""" + pair(jv("StockCountDemo", "boolean runIfIdle", "running.set(false);") + "\n    }\n}", kt("StockCountDemo", "fun runIfIdle", "running.set(false)") + "\n    }\n}") + """

`StockCountDemo` lets eight threads start the count at the same moment. In each of three runs on the test Mac, it printed:

```text
ran 1, balked 7, most counts at once: 1
```

Why is `set(false)` in a `finally`? If the count throws an exception, the flag must still go back. If not, nobody can count again.

In a program with coroutines, you can also use `Mutex.tryLock()`. It gives `false` if another coroutine has the lock, and it does not wait. Not measured on the test Mac. Source: the API of kotlinx.coroutines.

Next action: run the box below, and then put the two steps in."""
L1 = ("A sequence with three parties: the timer, the flag and the button. The timer asks to change the flag from false to true, and the answer is yes. The timer counts. The button asks the same, and the answer is no. So the button returns. At the end, the timer sets the flag to false.")
PARTIES1 = [(("Timer", "Timer"), "sky"), (("Flag: running", "Flag"), "butter"), (("Manager's button", "Button"), "peach")]
ROWS1 = [("call", 0, 1, ("false to true?", "to true?")), ("reply", 1, 0, "yes"), ("note", 0, "counts", "mint"), ("call", 2, 1, ("false to true?", "to true?")),
         ("reply*", 1, 2, "no"), ("note", 2, "returns", "stone"), ("call", 0, 1, "back to false")]
FIG1 = figure("The flag says no, so the button does not start a second count", "Each question is one `compareAndSet(false, true)`.".replace("`", ""), *both(sequence, L1, PARTIES1, ROWS1),
              "From `StockCountDemo` and its Kotlin twin. In the demo, seven threads get a \"no\".")

# ------------------------------------------------------------------ part 3
S2 = """Put a limit around each service that you call, and say no when the limit is full. This plan is Bulkhead.

A service is another program that yours calls over the network. The bike courier, Pedal Post, has 20 telephone lines. When the 20 are busy, the caller hears a busy tone. The caller does not wait, and can try another courier.

Virtual threads and coroutines made this more important. They are cheap, so one for each message is a good plan again. But the courier still has 20 lines. With no limit, 200 cheap threads call 200 times.

In code, the lines are the permits of a semaphore:

""" + pair("if (!permits.tryAcquire()) throw new BulkheadFull();     // busy tone: an answer immediately\ntry {\n    return op.get();\n} finally {\n    permits.release();                                   // always, also after an exception\n}",
           "if (!permits.tryAcquire()) throw BulkheadFull()          // busy tone: an answer immediately\ntry {\n    return op()\n} finally {\n    permits.release()                                    // always, also after an exception\n}") + """

`BulkheadDemo` sends 200 bookings, and each one needs 20 ms. First they wait for a line with `acquire`. Then they take the busy tone with `tryAcquire`. Three runs of the Java demo on the test Mac printed the same counts:

| Plan | Served | Refused | Time of all calls |
|---|---|---|---|
| `acquire`: wait | 200 | 0 | 313, 375 and 315 ms |
| `tryAcquire`: busy tone | 20 | 180 | 32, 30 and 26 ms |

Your times will differ. In the two plans, the courier never had more than 20 calls at once.

Which one is better? For a job at night, let the calls wait. For a customer at the counter, a fast "no" is better than a long wait, and she can ask the vans.

Two rules:

- Use the limit of the service, and not the number of your threads.
- Put `release` in a `finally`. With no release after an exception, you lose one line each time.

The name comes from ships. A bulkhead is a wall in a ship, and water behind one wall does not fill the ship.

Next action: run the box below, and then make the limit 200."""
L2 = ("Bars on one scale, the number of 200 calls. With acquire, 200 calls are served. With tryAcquire, 20 calls are served and 180 are refused.")
ROWS2 = [("Wait: served", 200, "200", "mint"), ("Busy tone: served", 20, "20", "mint"), ("Busy tone: refused", 180, "180", "acc")]
def callbars(label, wide=True):
    return bars(ROWS2, 200, label, 2, wide)
FIG2 = figure("With the busy tone, 180 of 200 callers get a fast no", "200 calls at the same moment, to a courier with 20 lines.", *both(callbars, L2),
              "From `BulkheadDemo` on the test Mac: the same counts in three runs. The callers who wait need about ten times longer.")

# ------------------------------------------------------------------ part 4 (the video is at this index)
S3 = """Count the failures of a service. After too many, stop the calls for a fixed time, and then let one call try. This plan is Circuit Breaker.

At ten o'clock, the booking line of the vans goes quiet. Each call hangs and then fails. The shop calls again for each customer, so each customer waits for a "no" that was clear before.

The shop has a fuse box in the back room. When something is wrong with a wire, the breaker opens, and no power flows. The breaker in a program has three states:

- Closed: calls go through, and it counts failures in a row. A success puts the count back to 0.
- Open: calls get a "no" immediately, and the service gets no call.
- Half-open: the time is over, and one call goes through. This call is the probe.

The names come from the wire. A closed wire lets the power through.

After a failure, one function gives the new state. The form is from the lesson on State:

""" + pair(jv("BreakerStatesDemo", "return switch (s) {", "};"), kt("BreakerStatesDemo", "private fun afterFailure", "is Open -> s") + "\n}") + """

`BreakerStatesDemo` has a limit of 3 failures and an open time of 30 seconds. On the test Mac, the first lines were:

```text
line is down, calls to the vans: 1, Closed[failures=1]
line is down, calls to the vans: 2, Closed[failures=2]
line is down, calls to the vans: 3, Open[until=2026-01-10T10:00:30Z]
the breaker is open, calls to the vans: 3, Open[until=2026-01-10T10:00:30Z]
```

In the last line, the count of the calls stays 3. The fourth customer got a fast answer, and the vans got no call.

How can the demo wait 30 seconds and finish immediately? It does not wait. The breaker gets a `Clock` in its constructor, and the demo gives it a clock that it moves by hand. A test does the same.

Count only failures that mean "the service is sick". An answer such as "no van is free in your area" comes from a healthy service.

Next action: run the box below, and change the limit."""
L3 = ("The states of a circuit breaker. From Closed to Open: 3 failures in a row. From Open to Half-open: 30 seconds later. From Half-open to Closed: the probe works. From Half-open back to Open: the probe fails.")
def breaker(label, wide=True):
    C = [("Closed", "calls go through", "mint"), ("Half-open", "one call: the probe", "acc"), ("Open", "no call goes out", "peach")]
    if wide:
        s, w, X = Svg(700, 142, label), 160, (10, 270, 530)
        for x, (n, sub, hue) in zip(X, C):
            s.card(x, 62, w, 64, n, hue, sub=sub)
        s.line(90, 56, 90, 28); s.line(90, 28, 610, 28); s.line(610, 28, 610, 55, "ln", True)
        s.text(350, 20, "3 failures in a row", "cap")
        s.line(264, 94, 178, 94, "ln", True); s.text(220, 84, "probe works", "cap")
        s.line(524, 82, 438, 82, "ln", True); s.text(480, 73, "30 s later", "cap")
        s.line(436, 108, 522, 108, "ln", True); s.text(480, 124, "probe fails", "cap")
        return s.svg()
    s, w = Svg(340, 316, label), 214
    for y, (n, sub, hue) in zip((8, 130, 252), C):
        s.card(10, y, w, 56, n, hue, sub=sub)
    s.line(117, 124, 117, 71, "ln", True); s.text(127, 102, "probe works", "cap", "start")
    s.line(34, 246, 34, 193, "ln", True); s.text(43, 224, "30 s later", "cap", "start")
    s.line(132, 192, 132, 245, "ln", True); s.text(140, 224, "probe fails", "cap", "start")
    s.line(230, 36, 244, 36); s.line(244, 36, 244, 280); s.line(244, 280, 231, 280, "ln", True)
    s.text(252, 162, "3 failures", "cap", "start")
    return s.svg()
FIG3 = figure("After 3 failures the calls stop, and one probe decides when they start again", "The three states of the breaker, and what moves it.", *both(breaker, L3),
              "From `BreakerStatesDemo` and its Kotlin twin on the test Mac.")

# ------------------------------------------------------------------ part 5
S4 = """Let many threads share the breaker, but let only one of them make the probe. Use `compareAndSet` for the step from open to half-open.

The breaker opened at 10:00:00, for 30 seconds. At 10:00:31, eight customers press the button at the same moment. Eight threads find the state `Open`, and the time is over. How many of them call the vans?

The simple code looks, and then writes. `ProbeRaceDemo` puts eight threads in that situation 500 times. In the simple code, each thread does this:

```java solo
mine = state.get() == State.OPEN;                // look
if (mine) state.set(State.HALF_OPEN);            // and then write
```

The other code has one step, `state.compareAndSet(OPEN, HALF_OPEN)`. One run of the Java demo on the test Mac printed:

```text
get, then set  one call in 443 of 500 rounds, most calls in one round: 3
compareAndSet  one call in 500 of 500 rounds, most calls in one round: 1
```

With the simple code, most rounds were good. That is the danger. In 57 rounds of this run, two or three threads called the vans. In twelve runs, six for each language, we saw 19 to 61 such rounds, and four calls at most. A service that just came back gets many calls at the same moment. `compareAndSet` had no bad round in the twelve runs.

It is the same step as in part 2. There, the prize was the count. Here, it is the probe.

What do the seven others get? The same "no" as in the open state, and they do not wait.

The state after a call must change in one step too. In the lab, `updateAndGet` does that: it takes the old state, calls your function, and writes the new state. If another thread was faster, it starts again with the new old state. So the function must do nothing else than give a state.

The breaker now has three patterns of this track in it. The states are from the lesson on State. `call` takes an operation and puts a rule around it, as a decorator does. The safe holder of the state is an `AtomicReference`.

Next action: run the box below, and compare your counts with a second run."""
L4 = ("Two threads, A and B, find the breaker open. Left, get and then set: A reads open, B reads open too, and the two write half-open. The vans get 2 calls. Right, compareAndSet: A changes open to half-open. B tries the same, and the answer is no. The vans get 1 call.")
def probe_panel(atomic):
    rows = ([("A", "reads: open", "sky"), ("B", "reads: open", "sky"), ("AB", "writes", "stone")], [("A", "open? yes", "sky"), ("B", "open? no", "acc")])[atomic]
    def draw(s, x, y):
        for c, n in enumerate(("Thread A", "Thread B")):
            s.text(x + 75 + c * 170, y + 12, n, "cap")
        for i, (who, t, hue) in enumerate(rows):
            for c in range(2):
                if "AB"[c] in who:
                    s.card(x + c * 170, y + 22 + i * 42, 150, 34, t, hue)
        s.text(x + 160, y + 168, ("The vans get 2 calls", "The vans get 1 call")[atomic], "lbl")
    return draw
FIG4 = figure("If two threads read before one writes, the vans get two probes", "Time goes from the top to the bottom. The wait is over, and the breaker is open.", *both(compare, L4, 174, ("get, then set", probe_panel(0)), ("compareAndSet", probe_panel(1))),
              "The cause of the bad rounds in `ProbeRaceDemo`. With eight threads, up to four read before the first one wrote.")

# ------------------------------------------------------------------ part 6
S5 = """Ask two questions about each thing that threads share. Who can change it? And what does a thread do when it comes too early?

You know most of the answers from other lessons. Here are their names:

| Pattern | The answer | In code |
|---|---|---|
| Immutable object | Nobody can change it | a record with `List.copyOf` |
| Active object | One worker changes it, and the others send messages | an executor with one thread, or a coroutine with a `Channel` |
| Read-write lock | Many can read, or one can write | `ReentrantReadWriteLock` |
| Guarded suspension | Too early: wait until it is ready | `CompletableFuture`, `CompletableDeferred` |
| Balking | It already runs: return | `compareAndSet` |
| Future | The result comes later | `CompletableFuture`, `async` |
| Worker pool | A fixed team takes jobs from a queue | `ExecutorService` |

Look at guarded suspension, because it is the opposite of balking. The counter gives an order to the courier and must know who comes. `PickupDemo` waits for the answer, but not for all time:

```text
7781: Pedal Post
7782: Big Blue Vans
7783: no answer in 100 ms
```

For order 7781, the answer came after the wait started. For 7782, it came before, and the future kept it. For 7783, nobody answered, and the time limit ended the wait. Each wait needs such a limit. Without one, a thread can wait until the program stops.

All the plans in this lesson have one border: the memory of one program. If the shop runs two copies of its program, there are two flags, two limits and two breakers. Then the courier with 20 lines can get 40 calls. For a limit across copies, the copies must share something, such as a row in the database.

Next action: run the box below, and then let the answer come too late."""

# ------------------------------------------------------------------ the record
DJ = """final class Bulkhead {
    static final class BulkheadFull extends RuntimeException {}

    private final Semaphore permits;

    Bulkhead(int limit) { permits = new Semaphore(limit); }

    <T> T call(Supplier<T> op) {
        if (!permits.tryAcquire()) throw new BulkheadFull();   // a fast no; acquire() waits here
        try {
            return op.get();
        } finally {
            permits.release();                                 // without finally, each exception loses a permit
        }
    }
}"""
DK = """class BulkheadFull : RuntimeException()

class Bulkhead(limit: Int) {
    private val permits = Semaphore(limit)                     // kotlinx.coroutines.sync.Semaphore

    suspend fun <T> call(op: suspend () -> T): T {
        if (!permits.tryAcquire()) throw BulkheadFull()        // a fast no; acquire() suspends here
        try {
            return op()
        } finally {
            permits.release()                                  // without finally, each exception loses a permit
        }
    }
}"""
from pat11_uml import producer_consumer as _pc, breaker as _breaker
UML0 = {"title": "The two sides share one queue, and nothing else",
        "lead": "The roles of Producer-Consumer in ProducerConsumerDemo, as a UML class diagram.",
        "svg": _pc(True), "phone": _pc(False),
        "caption": "An open arrow means: uses. A hollow diamond means: keeps a reference. The counter and the packers know only the queue, and the queue holds cards."}

UML3 = {"title": "The breaker has one state at a time, and a clock",
        "lead": "The roles of Circuit Breaker in BreakerStatesDemo, as a UML class diagram.",
        "svg": _breaker(True), "phone": _breaker(False),
        "caption": "A filled diamond means: has. A dashed line with a hollow triangle means: implements. The state is a sealed interface, so each switch over it has all three cases."}

L = {
 "id": "pat-11", "format": 2,
 "title": "Concurrency patterns that tie it all together",
 "minutes": 70,
 "goal": "By the end, you can let threads share work through a queue, and put a limit and a circuit breaker around a service. You can also say why some steps must be one atomic step.",
 "before": [{"id": "pat-09", "idea": "One function takes the old state and gives the new one."},
            {"id": "conc-08", "idea": "`compareAndSet` writes only if the value is still the one that you expect."},
            {"id": "vt-03", "idea": "Virtual threads are cheap, and a semaphore limits the calls to a service."}],
 "warmup": {
  "q": "A circuit breaker is open, and its wait time is over. Eight threads call at the same moment. Each one reads the state, finds `OPEN`, and then writes `HALF_OPEN`. How many of them call the service?",
  "options": ["Always one", "Always eight", "None, because the breaker is open", "One in most cases, and sometimes more"],
  "answer": 3,
  "why": "In `ProbeRaceDemo`, one call went out in 443 of 500 rounds. In the other rounds, two or three threads read `OPEN` before the first one wrote. Part 5 repairs it with one word."
 },
 "sections": [
  {"h": "Threads share a queue, and nothing else", "body": S0, "uml": UML0, "figure": FIG0,
   "refs": [{"title": "consumeEach (kotlinx.coroutines API)", "url": "https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-core/kotlinx.coroutines.channels/consume-each.html", "kind": "docs"}],
   "try": {"title": "Put one card on the rail", "minutes": 4,
    "steps": ["Run the command of the box, and read the line.",
              "In Java, change the last loop to one `rail.put(new Closed());`. In Kotlin, delete `rail.close()`.",
              "Write the line that you expect, and run. Then undo the change."],
    "code": demo("ProducerConsumerDemo", "ProducerConsumerDemo"),
    "expect": "First, `all packers finished: true`. With one card, all 1,000 slips are packed, but the line has `false`: three packers still wait. The demo stops them after two seconds. Kotlin without `close()` prints `false` too, and all four wait."}},
  {"h": "If the job already runs, return", "body": S1, "figure": FIG1,
   "refs": [{"title": "Mutex.tryLock (kotlinx.coroutines API)", "url": "https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-core/kotlinx.coroutines.sync/-mutex/try-lock.html", "kind": "docs"}],
   "try": {"title": "Put the two steps in", "minutes": 5,
    "steps": ["Run the command of the box, and read the line.",
              "Put three lines in place of the line with `compareAndSet`: `if (running.get()) return false;`, a short pause, and `running.set(true);`. The pause is `java.util.concurrent.locks.LockSupport.parkNanos(100_000);`.",
              "Run it, and read `most counts at once`. Then undo the change."],
    "code": demo("StockCountDemo", "StockCountDemo"),
    "expect": "First, `ran 1, balked 7, most counts at once: 1`. With the two steps and the pause, all eight threads read `false` before one writes. Five of six runs on the test Mac printed `ran 8, balked 0, most counts at once: 8`, and one printed 3. With no pause, the error is rare, and that makes it hard to find."}},
  {"h": "A busy tone protects the courier and the caller", "body": S2, "figure": FIG2,
   "refs": [{"title": "BulkheadConfig.java (Resilience4j)", "url": "https://raw.githubusercontent.com/resilience4j/resilience4j/master/resilience4j-bulkhead/src/main/java/io/github/resilience4j/bulkhead/BulkheadConfig.java", "kind": "read"}],
   "try": {"title": "Take the limit away", "minutes": 4,
    "steps": ["Write how many calls the second plan serves. Then run the command of the box.",
              "Change the 20 in the semaphore to 200. Write the new `most at once`, and run.",
              "Undo the change."],
    "code": demo("BulkheadDemo", "BulkheadDemo"),
    "expect": "First, about 20 served and 180 refused in the second plan. With 200 permits, the two plans serve all 200, and `most at once` is 200. The demo is faster now, because it has no real courier. A real one has 20 lines, and nothing protects them."}},
  {"h": "After three failures, stop the calls", "body": S3, "uml": UML3, "figure": FIG3,
   "refs": [{"title": "Circuit Breaker pattern (Azure Architecture Center)", "url": "https://learn.microsoft.com/en-us/azure/architecture/patterns/circuit-breaker", "kind": "read"}],
   "try": {"title": "Move the clock", "minutes": 5,
    "steps": ["Run the command of the box. Find the line where the breaker says no, and the two probes.",
              "Change the second `clock.forward(31)` to 29. Write the last line that you expect, and run.",
              "Change the limit from 3 to 2 in `Breaker(3, ...)`. Write the number of calls after the first three lines, and run. Then undo the changes."],
    "code": demo("BreakerStatesDemo", "BreakerStatesDemo"),
    "expect": "The fourth line says `the breaker is open`, and the two probes come after `31 seconds later`. With 29 seconds, the last line is `the breaker is open`, with 4 calls: one second is missing. With a limit of 2, the first three lines end with 2 calls."}},
  {"h": "One thread wins the probe", "body": S4, "figure": FIG4,
   "try": {"title": "Count the bad rounds", "minutes": 4,
    "steps": ["Run the command of the box. Subtract the first number from 500: these are the bad rounds.",
              "Run it again, and compare the two numbers.",
              "Change the 8 threads to 2, and run. Then undo the change."],
    "code": demo("ProbeRaceDemo", "ProbeRaceDemo"),
    "expect": "On the test Mac, the first code had 19 to 61 bad rounds in 500, and your number will differ. `compareAndSet` has 500 good rounds each time. With two threads, the bad rounds stay: 12 to 31 in four runs."}},
  {"h": "Names for the plans that you know", "body": S5,
   "no_figure": "The part gives names to seven known plans, and each one has the same two properties. A table shows that better than a picture. The only other fact is the border of one program, and one sentence says it.",
   "try": {"title": "Let the answer come too late", "minutes": 4,
    "steps": ["Run the command of the box, and say for each order when the answer came.",
              "For order 7781, change the time limit from 1,000 to 20. Write what you expect, and run. Then undo the change."],
    "code": demo("PickupDemo", "PickupDemo"),
    "expect": "First, the answer for 7781 came after 50 ms, for 7782 before the wait, and for 7783 never. With a limit of 20 ms, the program stops at 7781 with a `TimeoutException`. Kotlin has a `TimeoutCancellationException`. The answer was too late, and nobody caught the exception."}}
 ],
 "analogy": "Picture the back room of the shop on a Saturday. The rail with the order slips is the queue. The sign \"Stock count runs\" on the door is the flag: you read it, and you go away.\n\nThe 20 telephone lines are the bulkhead, and the busy tone is the fast no. The fuse box is the circuit breaker.\n\nThe picture breaks at the fuse box. A real breaker stays off until a person moves it back. The breaker in a program tries again by itself. A real breaker also feels the power in the wire. The one in a program only counts, so you must tell it which failures count.",
 "in_your_world": "Find one call from your program to another program. Ask three questions. Does the call have a time limit? Is there a limit for the number of calls at once? What happens after the tenth failure in a row?\n\nThen look for a `boolean` field that tells if a job runs. If the code reads it and then writes it, put an `AtomicBoolean` there.",
 "mistake": "The usual mistake is to try again when the breaker says no. A retry is good for a lost connection. A \"no\" from the breaker means that the service is down, and the next try gets the same \"no\".\n\nLet the retry pass such an exception to the caller immediately. The worked example does that.",
 "compare": {
  "title": "Wait for the courier, with a time limit",
  "java": {"title": "PickupDemo.java", "src": jv("PickupDemo", "static final class Confirmations", "void confirm(") + "\n}"},
  "kotlin": {"title": "PickupDemo.kt", "src": kt("PickupDemo", "class Confirmations", "fun confirm(") + "\n}"},
  "note": "The two printed the same three lines. `slot` makes the future for the first one who comes: the caller who waits, or the courier who answers.\n\nIn Java, `get` blocks the thread. On a virtual thread, that is cheap. In Kotlin, `await` suspends the coroutine, and no thread waits.\n\nThe two have the same gap. If the answer comes after the time limit, `confirm` makes a new entry, and nobody removes it. A real program must clean these entries."
 },
 "worked": {
  "title": "Retry, breaker and limit in the right order",
  "steps": [
   {"say": "The vans are down. Each customer makes one booking, and each booking has three tries. Three rules go around the call, one in the other: a retry, a breaker, and a limit of 20 lines. This is the limit. Before you read on, write the order that you choose, from the outside to the inside.",
    "code": jv("BookingLayersDemo", "static <T> T limited", "try { return") + "\n}\n\n" + jv("BookingLayersDemo", "static String vans", "static String vans"), "lang": "java",
    "alt_code": kt("BookingLayersDemo", "fun <T> limited", "try { return") + "\n}\n\n" + kt("BookingLayersDemo", "private fun vans", "private fun vans"), "alt_lang": "kotlin"},
   {"say": "The retry is on the outside, so the breaker sees each try. The limit is on the inside, so an open breaker uses no line. The retry must know one more thing: a fast no is not a lost line, so it does not ask again.",
    "code": jv("BookingLayersDemo", "Supplier<String> book", "Supplier<String> book") + "\n\n" + jv("BookingLayersDemo", "static <T> T retrying", "// a lost line") + "\n        }\n    }\n}", "lang": "java",
    "alt_code": kt("BookingLayersDemo", "val book", "val book") + "\n\n" + kt("BookingLayersDemo", "fun <T> retrying", "// a lost line") + "\n        }\n    }\n}", "alt_lang": "kotlin"},
   {"say": "Now three customers come. How many calls do the vans get? Run `./gradlew :patterns:demo -Pmain=workbench.patterns.l11.BookingLayersDemo`.",
    "code": "Ana: line is down, calls to the vans: 3, free lines: 20\nBen: the breaker is open, calls to the vans: 3, free lines: 20\nCarla: the breaker is open, calls to the vans: 3, free lines: 20", "lang": "text"},
   {"say": "Ana used all three failures, and the breaker opened. Ben and Carla got a fast no. Now put the breaker on the outside, around the retry. Three tries are then one failure for the breaker, so it opens only after nine calls.",
    "code": "Ana: line is down, calls to the vans: 3, free lines: 20\nBen: line is down, calls to the vans: 6, free lines: 20\nCarla: line is down, calls to the vans: 9, free lines: 20", "lang": "text"}
  ]
 },
 "lab": {
  "title": "A circuit breaker and a bulkhead for many threads",
  "minutes": 15,
  "files": ["labs/patterns/src/main/java/workbench/patterns/l11/Bulkhead.java", "labs/patterns/src/main/java/workbench/patterns/l11/CircuitBreaker.java"],
  "run": "./gradlew :patterns:test --tests 'workbench.patterns.l11.*'",
  "steps": [
   "Run the tests from the `labs` folder. All ten fail.",
   "In `Bulkhead`, write `call`: `tryAcquire`, run the operation, and `release` in a `finally`. Three tests pass.",
   "In `CircuitBreaker`, write the first half of `call`, before the operation. Throw `CallNotPermitted` if the breaker is open and the time is not over, or if a probe runs. Use `compareAndSet` for the step to `HalfOpen`, then return `op.get()`.",
   "Write the second half. A success gives `Closed(0)`, and a `RuntimeException` gives the state after a failure. Throw the same exception again.",
   "Run the tests until all ten pass. Then run them two more times with `--rerun`, because threads are in them."
  ],
  "hints": [
   "`if (s instanceof Open(var until))` gives you the time. `state.compareAndSet(s, new HalfOpen())` is false for each thread that came too late.",
   "For a success, use `updateAndGet`, and keep an `Open` state. Another thread can open the breaker while your call runs.",
   "The function for a failure is the `switch` of part 4. Put it in `state.updateAndGet(...)`."
  ],
  "done_when": "All ten tests in `ResilienceTest` pass, three times in a row."
 },
 "drill": {
  "title": "A limit with a busy tone, from memory",
  "minutes": 5,
  "prompt": "Close this page. Write a `Bulkhead` with `call`. At most `limit` calls run at once, and one more call gets an exception immediately. Then say what happens if `release` is not in a `finally`.",
  "answer": {"lang": "java", "src": DJ, "alt": {"lang": "kotlin", "src": DK}}
 },
 "recap": [
  "Producer-consumer: threads share one queue with a limit. In Java, put one closing card for each consumer on it, and in Kotlin close the channel.",
  "Balking: if the job runs, return. Ask and write in one step with `compareAndSet`.",
  "Bulkhead: a semaphore with the limit of the service, `tryAcquire` for a fast no, and `release` in a `finally`.",
  "Circuit breaker: after too many failures in a row, calls get a no with no call to the service. Later, one probe decides.",
  "With `get` and then `set`, two threads can make the probe. With `compareAndSet`, one thread wins.",
  "Each of these plans lives in the memory of one program. Two copies of the program have two limits."
 ],
 "quiz": [
  {"q": "Six threads take jobs from a `BlockingQueue` and stop at a special card. After the last job, the program puts two cards on the queue. Then it waits until all the threads end. What happens?",
   "options": ["All six see a card and end", "Two end, and the program waits for the other four", "The queue throws, because two cards are the same", "Two end, and the other four take the cards again"],
   "answer": 1,
   "why": "One `take` removes one card, so two threads end. The other four wait in `take` for a card that never comes. Put six cards on the queue."},
  {"q": "A program uses a virtual thread for each order. It calls a tax service that accepts 50 calls at once. 3,000 orders come in one second. What do you add?",
   "options": ["Nothing, because virtual threads are cheap", "A pool of 50 platform threads for the full program", "A longer time limit for each call", "A semaphore of 50 around the call of the tax service"],
   "answer": 3,
   "why": "The limit belongs to the service, so it goes around that call only. A pool of 50 makes all other work slow too. Cheap threads only bring more calls to the service."},
  {"q": "The limit of a breaker is 3 failures in a row. The calls go: fail, fail, success, fail, fail. What is the state?",
   "options": ["Closed, with 2 failures", "Open, because there were 4 failures", "Half-open, because one call was good", "Closed, with 0 failures"],
   "answer": 0,
   "why": "The success puts the count back to 0. Then two failures come, so the count is 2. The breaker opens only at three in a row."},
  {"q": "A colleague puts the breaker around the retry: `breaker.call(() -> retrying(3, book))`. The limit is 3 failures, and the service is down. How many calls does the service get before the breaker opens?",
   "options": ["1", "3", "9", "It never opens"],
   "answer": 2,
   "why": "The breaker sees the three tries of one booking as one failure. It needs three bookings, and each one makes three calls. With the retry on the outside, the service gets 3 calls."},
  {"q": "A report job has `if (!running) { running = true; build(); }`, and `running` is a `volatile boolean`. Sometimes two reports run at once. Why?",
   "options": ["`volatile` makes the field slower to read", "The JVM can start `build()` two times in one thread", "To read and then to write are two steps, and a thread can come between them", "A `boolean` cannot be `volatile`"],
   "answer": 2,
   "why": "`volatile` lets each thread see the latest value, but it does not join the two steps. Two threads can read `false` before one writes. `compareAndSet(false, true)` on an `AtomicBoolean` is one step.",
   "from": "conc-08"}
 ],
 "flashcards": [
  {"front": "Why one closing card for each consumer?", "back": "One `take` removes one card. Each consumer needs its own card to stop."},
  {"front": "What does a limit on the queue give you?", "back": "Backpressure: a fast producer waits, and the memory does not fill."},
  {"front": "Balking and guarded suspension: what does a thread do when it comes at the wrong time?", "back": "With balking, it returns. With guarded suspension, it waits until the thing is ready."},
  {"front": "`acquire` or `tryAcquire` for a customer who waits at the counter?", "back": "`tryAcquire`: she gets a fast no and can do something else."},
  {"front": "The three states of a circuit breaker?", "back": "Closed: calls go through. Open: a fast no. Half-open: one probe."},
  {"front": "Why does a breaker get a `Clock` in its constructor?", "back": "So that a test can move the time by hand and does not wait."},
  {"front": "Retry and breaker: which one is on the outside?", "back": "The retry. The breaker then counts each try, and the retry stops at a \"no\" of the breaker."}
 ],
 "terms": [
  {"term": "Producer-consumer", "plain": "One side puts work in a queue, and the other side takes it out."},
  {"term": "Backpressure", "plain": "A full queue makes the fast side wait."},
  {"term": "Balking", "plain": "To return immediately when the job already runs."},
  {"term": "Guarded suspension", "plain": "To wait until a thing is ready."},
  {"term": "Bulkhead", "plain": "A limit for the calls to one service at once."},
  {"term": "Circuit breaker", "plain": "It stops the calls to a service after too many failures, and tries again later."},
  {"term": "Half-open", "plain": "The state in which one call, the probe, tests the service."}
 ],
 "explain_back": {
  "prompt": "A colleague says: \"We have virtual threads now, so we need no limits, and we call the courier again until it works.\" Say what goes wrong when the courier is slow, and what you add.",
  "answer": "Virtual threads make our side cheap, and the courier still has 20 lines. With no limit, all our orders call at once, and the courier gets slower. So I put a semaphore of 20 around the call, with `tryAcquire`, and a customer gets a fast no. When the courier is down, more tries only add calls. So I put a circuit breaker around the limit: after three failures in a row, nobody calls for 30 seconds, and then one probe tests the line. The retry stays on the outside, and it stops when the breaker says no."
 },
 "deeper": {
  "minutes": 6,
  "body": "Do not write your own breaker for a real program. A library has more: a rate of failures, slow calls, and events. Learn its defaults first.\n\nNot measured on the test Mac. Source: the configuration classes of Resilience4j. Its breaker needs 100 calls (`minimumNumberOfCalls`) before it calculates a rate, and it opens at 50 percent. So five failures in a unit test do not open it.\n\nIt stays open for 60 seconds and then permits 10 probes. Its bulkhead has 25 calls at once and a wait time of 0, so it says no immediately, like ours.\n\nSpring Framework 7 has `@Retryable` and `@ConcurrencyLimit`. Not measured on the test Mac. Source: the reference of Spring. You switch them on with `@EnableResilientMethods`. `@Retryable` makes up to 3 more tries after the first one, with 1 second between them. At its limit, `@ConcurrencyLimit` makes the callers wait, so it is `acquire` and not `tryAcquire`.\n\nOne more plan gives a group of tasks one end. `StructuredTaskScope` in Java starts tasks and waits for all of them, and when one fails, it cancels the others. It is a preview API in Java 25, so the labs do not use it. Source: the Java SE 25 API. In Kotlin, `coroutineScope` is the stable form. The lesson *Structured concurrency and scoped values* has the details."
 },
 "sources": [
  {"title": "Circuit Breaker pattern (Azure Architecture Center)", "url": "https://learn.microsoft.com/en-us/azure/architecture/patterns/circuit-breaker"},
  {"title": "CircuitBreakerConfig.java (Resilience4j)", "url": "https://raw.githubusercontent.com/resilience4j/resilience4j/master/resilience4j-circuitbreaker/src/main/java/io/github/resilience4j/circuitbreaker/CircuitBreakerConfig.java"},
  {"title": "BulkheadConfig.java (Resilience4j)", "url": "https://raw.githubusercontent.com/resilience4j/resilience4j/master/resilience4j-bulkhead/src/main/java/io/github/resilience4j/bulkhead/BulkheadConfig.java"},
  {"title": "Resilience features (Spring Framework reference)", "url": "https://docs.spring.io/spring-framework/reference/core/resilience.html"},
  {"title": "StructuredTaskScope (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/concurrent/StructuredTaskScope.html"}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/pat11_stage.py)
from pat11_stage import STAGE
L["stage"] = STAGE
save(L, 6)
