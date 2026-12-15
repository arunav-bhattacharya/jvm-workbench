"""Lesson flow-07, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/flow-07.py

Each number and each output in this lesson comes from a run of a lab demo on the test Mac (Apple M2 Max,
12 cores, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21, kotlinx.coroutines 1.11.0, Reactor 3.8.8). The runs are
listed in brief/retrofit/flow-07.md. The scene of part 1 is in brief/gen/iso/flow-07.js.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, figure, iso

lab = "labs/flows/src"
P = "kotlin/workbench/flows/l07"
J = "java/workbench/flows/l07"
DOC = "https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-core/kotlinx.coroutines.flow/"
SRC = "https://github.com/Kotlin/kotlinx.coroutines/blob/1.11.0/kotlinx-coroutines-core/common/src/flow/"
read = lambda p: (ROOT / p).read_text()
run = lambda cls: f"./gradlew :flows:demo -Pmain=workbench.flows.l07.{cls}"
def demo(name):
    """A Kotlin demo Foo.kt (class FooKt) and its Java twin FooJava.java, read from the lab files."""
    return {"lang": "kotlin", "title": f"{name}.kt", "src": read(f"{lab}/demo/{P}/{name}.kt"), "run": run(name + "Kt"),
            "file": f"{lab}/demo/{P}/{name}.kt",
            "alt": {"lang": "java", "title": f"{name}Java.java", "src": read(f"{lab}/demo/{J}/{name}Java.java"),
                    "run": run(name + "Java"), "file": f"{lab}/demo/{J}/{name}Java.java"}}
def pair(kotlin, java):
    """A Kotlin fence and its Java twin, side by side, as the validator expects."""
    return f"```kotlin\n{kotlin}\n```\n\n```java\n{java}\n```"

# ------------------------------------------------------------------ part 1
K_BELL = """val bell = MutableSharedFlow<Int>(extraBufferCapacity = 2, onBufferOverflow = BufferOverflow.DROP_LATEST)
backgroundScope.launch { bell.collect { waiter += it } }                // fast
backgroundScope.launch { bell.collect { diary += it; delay(1_000) } }   // 1 s for each line
for (announcement in 1..6) { bell.emit(announcement); delay(10) }"""
J_BELL = """// Java equivalent with Reactor: a multicast sink, and a diary subscriber that requests one item
Sinks.Many<Integer> bell = Sinks.many().multicast().directAllOrNothing();
bell.asFlux().subscribe(waiter::add);          // fast: no limit on its demand
bell.asFlux().subscribe(diaryThatRequestsOne); // slow: request(1), and then nothing
for (int a = 1; a <= 6; a++) bell.tryEmitNext(a);"""

S0 = """Two persons listen to the house bell. The waiter is fast. The diary keeper needs one second for each line. The helper selects `DROP_LATEST`, so that only the diary keeper loses announcements. What does the waiter get?

""" + pair(K_BELL, J_BELL) + """

`FastAndSlow` printed these results in virtual time on the test Mac (Apple M2 Max, 12 cores, JDK 25, kotlinx.coroutines 1.11.0):

| Policy, 2 places | The waiter got | The diary keeper got |
|---|---|---|
| `DROP_LATEST` | 1, 2, 3 | 1, 2, 3 |
| `SUSPEND` | 1 to 6 | 1 to 6 |
| `DROP_OLDEST` | 1 to 6 | 1, 5, 6 |

The waiter lost 4, 5 and 6, and he was never slow. A `MutableSharedFlow` is a hot flow: it gives each value to the collectors of that time, its **subscribers**. It has one buffer for all of them.

Think of one slate with two lines. Each listener reads it at his own pace. A line is free again only when every listener has taken it. So the slowest listener decides when the slate is full.

The diary keeper took 1, and started to write. Announcements 2 and 3 filled the two lines. The waiter read them at once, but the diary keeper did not. For 4 there was no line, and the policy decides for all listeners:

- `DROP_LATEST`: 4 does not go on the slate, and nobody gets it.
- `SUSPEND`, the default: `emit(4)` waits. It returned at 1,000 ms, `emit(5)` at 2,000 ms and `emit(6)` at 3,000 ms. The waiter waits also.
- `DROP_OLDEST`: 4 takes the line of 2. Only the slow listener misses a value.

When no announcement can be lost and the waiter must not wait, give the slow listener its own buffer. With `bell.buffer(64).collect { ... }` on the diary side, both got all six values. Each `emit` returned by 50 ms.

Next action: do the box below, and write the two lists for each policy before you run the demo."""
ISO0 = iso("flow-07", "slate")
FIG0 = figure("One slate for all: the diary keeper still needs 2 and 3, so announcement 4 has no place",
              "The slate after announcement 3. The cook writes, and two listeners read at their own pace.",
              ISO0["svg"], ISO0["phone"],
              "From `FastAndSlow` with `DROP_LATEST`: the waiter and the diary keeper each got `[1, 2, 3]`.",
              legend=ISO0["legend"])

# ------------------------------------------------------------------ part 2
K_TRY = """val bell = MutableSharedFlow<Int>(replay = 1, extraBufferCapacity = 2)   // 3 places
val results = (1..6).map { bell.tryEmit(it) }    // one subscriber waits for a value
// true, true, true, false, false, false"""
J_TRY = """// Java equivalent with Reactor: a subscriber asks for items first, so a sink can give it one directly
Sinks.Many<Integer> bell = Sinks.many().multicast().directAllOrNothing();
EmitResult first = bell.tryEmitNext(1);          // OK: the subscriber has requested 1
EmitResult second = bell.tryEmitNext(2);         // FAIL_OVERFLOW"""

S1 = """`emit` can wait, and `tryEmit` cannot. `tryEmit` returns `true` if the flow took the value, and `false` if `emit` has to wait. One rule gives the two answers: count the values that the slowest subscriber has not taken.

""" + pair(K_TRY, J_TRY) + """

The buffer has `replay + extraBufferCapacity` places. `OneTape` called `tryEmit` six times in sequence, with one subscriber that waits:

| Flow | `true` | The subscriber got |
|---|---|---|
| `MutableSharedFlow()`, no subscriber | 6 of 6 | nobody there |
| `MutableSharedFlow()` | 0 of 6 | nothing |
| `extraBufferCapacity = 2` | 2 of 6 | 1, 2 |
| `replay = 2` | 2 of 6 | 1, 2 |
| `replay = 1, extraBufferCapacity = 2` | 3 of 6 | 1, 2, 3 |
| 2 places, `DROP_OLDEST` | 6 of 6 | 5, 6 |
| 2 places, `DROP_LATEST` | 6 of 6 | 1, 2 |

Read the second row again. `MutableSharedFlow()` has no place. A value can go only from a waiting `emit` to a subscriber, hand to hand. `tryEmit` cannot wait, so it says no, also to a subscriber that does nothing. With three subscribers, the row was the same.

A subscriber takes a value when it reads it, before your lambda runs. The demo has a subscriber with 100 ms of work for each value. `emit(1)`, `emit(2)` and `emit(3)` returned at 0, 100 and 200 ms, each at the time of `subscriber took`.

With no subscriber, each call succeeds. The last `replay` values stay for a later subscriber. With `replay = 2` and ten more places, five values to nobody left `replayCache = [4, 5]`.

A late subscriber gets those values, and then new ones. It does not get the values that a slow subscriber still needs. With `replay = 1`, a subscriber that came after value 5 got `[5]`, while the first one worked through 1 to 5.

A drop policy returns `true` for a value that it drops. So `true` does not mean that each subscriber gets the value.

Next action: do the box below, and fill the second column from the rule before you run the demo."""

def accepted(wide):
    label = ("The number of the 6 tryEmit calls that returned true. No subscriber: 6. MutableSharedFlow() with a subscriber: 0. "
             "extraBufferCapacity 2: 2. replay 2: 2. replay 1 and extraBufferCapacity 2: 3. DROP_OLDEST with 2 places: 6.")
    rows = [("no subscriber", 6, "6", "stone"), ("no place", 0, "0", "sky"), ("extra = 2", 2, "2", "sky"),
            ("replay = 2", 2, "2", "sky"), ("replay = 1, extra = 2", 3, "3", "sky"), ("extra = 2, DROP_OLDEST", 6, "6", "mint")]
    return bars(rows, 6, label, accent=4, wide=wide)

FIG1 = figure("With replay = 1 and extraBufferCapacity = 2, tryEmit took 3 of 6 values: the two numbers add up",
              "The number of `tryEmit` calls that returned `true`, of 6 in sequence. One subscriber waits, but not in the first row.",
              accepted(True), accepted(False),
              "From `OneTape`, the same in three runs on the test Mac. A drop policy returns `true` for each call.")

# ------------------------------------------------------------------ part 3
K_SOUP = """val soup = MutableStateFlow("tomato")
launch { soup.collect { log += it; delay(100) } }   // 100 ms of work for each value
delay(10); soup.value = "leek"
delay(10); soup.value = "tomato"
// log is [tomato]"""
J_SOUP = """// Java equivalent with Reactor: the two operators make a replay sink work as a StateFlow
Sinks.Many<String> soup = Sinks.many().replay().latestOrDefault("tomato");
soup.asFlux().onBackpressureLatest().distinctUntilChanged().subscribe(busyReader);
soup.tryEmitNext("leek");
soup.tryEmitNext("tomato");
// busyReader got [tomato]; with no operator it got all three"""

S2 = """Use a `StateFlow` for the state of a thing, and not for a list of its changes. It is the menu board in the hall, with a place for one card. This reader is busy while the soup changes two times:

""" + pair(K_SOUP, J_SOUP) + """

`NoticeBoard` printed `[t=0 tomato]`. The reader looked at the board after its work, and saw tomato. Its last value was also tomato, so it got nothing. A diary on this flow has no line for the leek. Use a `SharedFlow` when each change counts.

The flow compares with `equals`, in two places:

- A write. An equal value changes nothing. After a write of an equal menu item, the board still had the first object.
- A read. A collector gets a value only if it is different from its last one.

The type decides what is equal. `BigDecimal("4.50")` and `BigDecimal("4.500")` are not equal, so the collector got the two prices.

A write from more than one coroutine needs `update { it + 1 }`. It reads the value, runs your lambda, and calls `compareAndSet`. If a different writer was faster, it starts again. Eight coroutines added 1 a hundred thousand times each on real threads. The value was 800,000 in each run.

The lambda ran 950,198 to 1,019,285 times. So do not write a log line or call a service in that lambda.

`compareAndSet` also uses `equals`. `compareAndSet(11, 11)` on a board with 11 returned `true`, and no collector got a value. Java's `AtomicReference` compares references. The same call with a new `BigDecimal("10")` returned `false`.

One counter in the library keeps each change: `subscriptionCount`, the number of subscribers. A visitor came and left before the observer ran. The observer got `[0, 1, 0]`. A plain `StateFlow` with the same writes gave `[0]`. The next part uses that counter.

Next action: do the box below, and write what the busy collector gets before you run the demo."""

def board(wide):
    label = ("The menu board got three values: tomato at 0 ms, leek at 10 ms, tomato at 20 ms. The busy reader got one value: tomato at 0 ms. "
             "At 100 ms, the board had tomato again, which is equal to its last value, so the reader got nothing.")
    if wide:
        s = Svg(700, 122, label)
        s.text(10, 37, "The board", "lbl", "start"); s.text(10, 91, "The busy reader got", "lbl", "start")
        for x, t, c, hue in ((188, "tomato", "0 ms", "sky"), (358, "leek", "10 ms", "acc"), (528, "tomato", "20 ms", "sky")):
            s.card(x, 10, 160, 44, t, hue, sub=c)
        s.card(188, 64, 160, 44, "tomato", "mint", sub="0 ms")
        s.text(366, 91, "at 100 ms: tomato again, no new value", "cap sm", "start")
        return s.svg()
    s = Svg(340, 168, label)
    s.text(10, 16, "The board", "lbl", "start"); s.text(10, 98, "The busy reader got", "lbl", "start")
    for x, t, c, hue in ((10, "tomato", "0 ms", "sky"), (120, "leek", "10 ms", "acc"), (230, "tomato", "20 ms", "sky")):
        s.card(x, 24, 100, 44, t, hue, sub=c)
    s.card(10, 106, 100, 44, "tomato", "mint", sub="0 ms")
    s.text(122, 132, "100 ms: no new value", "cap sm", "start")
    return s.svg()

FIG2 = figure("The soup was leek for 10 ms, and the busy reader never saw it",
              "The values of the board, and the values that a reader with 100 ms of work got.",
              board(True), board(False),
              "From block B of `NoticeBoard` in virtual time, the same in three runs on the test Mac.")

# ------------------------------------------------------------------ part 4
K_SHARE = """val live: StateFlow<Reading?> = thermometer.stateIn(
    houseScope, SharingStarted.WhileSubscribed(5_000, replayExpirationMillis = 0), initialValue = null)"""
J_SHARE = """// Java equivalent with Reactor: connect with the first subscriber, disconnect 5 s after the last one
Flux<Reading> live = thermometer.replay(1).refCount(1, Duration.ofSeconds(5));"""

S3 = """`stateIn` starts a coroutine in the scope that you give. That coroutine collects the cold flow one time, and writes each value into a `StateFlow`. `shareIn` does the same with a `SharedFlow`. Think of one cook who cooks for all the diners.

""" + pair(K_SHARE, J_SHARE) + """

`started` sets when the cook works. `Eagerly` starts her at once. `Lazily` starts her with the first diner, and she never stops. `WhileSubscribed(5_000)` stops her 5 seconds after the last diner leaves.

`SharingTimeline` ran `WhileSubscribed(5_000)` with one screen, A. The thermometer sends `run * 100 + i` each second, so the first digit is the number of the run:

| Time | Event | A got |
|---|---|---|
| 0 | A opens, run 1 starts | -1, then 100 |
| 2.5 s, 4 s | A leaves, A comes back | 104, from run 1 |
| 6 s | A leaves | |
| 11 s | run 1 stops | |
| 14 s | A comes back, run 2 starts | 111, then 200 |

`WhileSubscribed` watches `subscriptionCount`. At 2.5 s the count went to 0, and the wait of 5 s started. A came back at 4 s, and the wait ended with no stop.

Three things in this run cause errors:

1. Run 2 starts at the top, because the source is a cold flow.
2. A got 111 at 14 s. That value was 3 seconds old. With `replayExpirationMillis = 0`, A got -1, the initial value, in its place.
3. `WhileSubscribed()` has a wait of 0. With it, each short absence of A gave a stop and a new start: 3 runs in place of 2.

Reactor's `refCount` with a wait made the same timeline, ten times faster and in real time. A got 104 from run 1. Run 1 stopped 510 ms after A left. After the new start, A got 200 at once, with no old value.

Next action: do the box below, and write the lines at 4, 11 and 14 seconds before you run the demo."""

def timeline(wide):
    label = ("One time scale from 0 to 16 seconds. Screen A is open from 0 to 2.5 s, from 4 to 6 s and from 14 s. "
             "Run 1 of the upstream goes from 0 to 11 s: it stops 5 s after A left at 6 s. Run 2 starts at 14 s.")
    W, x0, x1 = (700, 130, 686) if wide else (340, 12, 328)
    x = lambda t: x0 + (x1 - x0) * t / 16
    ys = (10, 60) if wide else (24, 82)
    s = Svg(W, (126 if wide else 144), label)
    for name, y in (("Screen A", ys[0]), ("The upstream", ys[1])):
        if wide: s.text(10, y + 21, name, "lbl", "start")
        else: s.text(10, y - 8, name, "lbl", "start")
        s.line(x(0), y + 16, x(16), y + 16, "axis")
    for a, b in ((0, 2.5), (4, 6), (14, 15.5)):
        s.rect(x(a), ys[0] + 1, x(b) - x(a), 30, "card sky", rx=4)
    s.card(x(0), ys[1] + 1, x(11) - x(0), 30, "run 1: stops 5 s after A left" if wide else "run 1: stops at 11 s", "acc")
    s.rect(x(14), ys[1] + 1, x(15.5) - x(14), 30, "card mint", rx=4)
    for t in ((0, 2.5, 4, 6, 11, 14) if wide else (0, 4, 6, 11, 14)):
        s.text(x(t), ys[1] + 50, "0" if t == 0 else f"{t:g} s", "cap sm mute")
    return s.svg()

FIG3 = figure("A came back after 1.5 s to the same run, and after 8 s to a new run",
              "The times at which screen A collects, and the times at which the upstream runs, in seconds.",
              timeline(True), timeline(False),
              "From `SharingTimeline` with `WhileSubscribed(5_000)` in virtual time, the same in three runs on the test Mac.")

# ------------------------------------------------------------------ part 5
K_RETRY = """val readings = thermometer
    .retry { e -> (e is IOException).also { if (it) delay(1_000) } }    // above shareIn
    .shareIn(houseScope, SharingStarted.Eagerly, replay = 1)           // one time, in a field"""
J_RETRY = """// Java equivalent with Reactor: here each subscriber hears the error of the source
Flux<Integer> readings = thermometer
    .retryWhen(Retry.fixedDelay(Long.MAX_VALUE, Duration.ofSeconds(1)).filter(e -> e instanceof IOException))
    .replay(1).refCount(1);"""

S4 = """Check three things each time you write `stateIn` or `shareIn`: who reads, what a failure does, and how many times the line runs. `SharingTraps` has a run for each one.

Who reads. A read of `.value` is not a subscription. Three persons looked at a hall board with `.value` after 3.5 seconds:

| `started` | They read | Readings taken |
|---|---|---|
| `WhileSubscribed(5_000)` | null, null, null | 0 |
| `Lazily` | null, null, null | 0 |
| `Eagerly` | 180, 180, 180 | 4 |

So code that only reads `.value` needs `Eagerly`.

What a failure does. The upstream runs in the sharing coroutine, and not in its subscribers.

The thermometer threw an `IOException` at 200 ms. The handler of the scope got it. The screen got `[100, 101]`, and at 3,000 ms it was still in `collect`, with no error. No new value can come. Put the retry above `shareIn`:

""" + pair(K_RETRY, J_RETRY) + """

With that `retry`, the screen got `[100, 101, 200, 201]`. In Reactor, each subscriber hears the error: `A heard IOException`, `B heard IOException`.

How many times the line runs. Each call of `shareIn` starts one more coroutine. A function had `shareIn` in its body, and 50 callers each took one reading. After 10 seconds, the scope had 50 coroutines, and the thermometer had 500 reads. With one shared flow in a field, it had 1 coroutine and 10 reads. Reactor gave the same numbers for a `replay(1)` in each call.

So write `shareIn` in a field, with a scope that you cancel at the end of the program.

Next action: do the box below, and then search your code for a function that returns `shareIn(...)` or `stateIn(...)`."""

def trap(wide):
    label = ("The upstream throws an IOException. The sharing coroutine ends. The handler of the scope gets the exception. "
             "The screen gets no error and is still in collect.")
    if wide:
        s = Svg(700, 128, label)
        s.card(8, 38, 180, 50, "The upstream", "peach", sub="throws IOException")
        s.card(238, 38, 180, 50, "Sharing coroutine", "sky", sub="ends")
        s.card(466, 6, 226, 50, "Handler of the scope", "mint", sub="gets the IOException")
        s.card(466, 70, 226, 50, "The screen", "acc", sub="still in collect: no error")
        s.line(190, 63, 232, 63, "ln", head=True)
        s.line(420, 56, 460, 37, "ln", head=True)
        s.line(420, 72, 462, 91, "ln-b")
        return s.svg()
    s = Svg(340, 232, label)
    s.card(60, 6, 220, 46, "The upstream", "peach", sub="throws IOException")
    s.card(60, 82, 220, 46, "Sharing coroutine", "sky", sub="ends")
    s.card(6, 172, 160, 50, "The handler", "mint", sub="gets the exception")
    s.card(174, 172, 160, 50, "The screen", "acc", sub="still in collect")
    s.line(170, 54, 170, 78, "ln", head=True)
    s.line(110, 130, 92, 168, "ln", head=True)
    s.line(230, 130, 250, 170, "ln-b")
    return s.svg()

FIG4 = figure("After a failure of the upstream, the handler got the exception, and the screen got nothing",
              "The events at 200 ms. The dotted line has no message.",
              trap(True), trap(False),
              "From block B of `SharingTraps`, the same in three runs on the test Mac. At 3,000 ms the screen was still in `collect`.")

# ------------------------------------------------------------------ record
API = DOC
L = {
 "id": "flow-07",
 "format": 2,
 "title": "Hot flows in depth: SharedFlow, StateFlow and sharing",
 "minutes": 70,
 "goal": "By the end, you can say when `emit` of a `SharedFlow` waits, when `tryEmit` says no, and who loses a value. You can say what a busy collector of a `StateFlow` gets. You can select `started` for `stateIn` from the code that reads the flow, and keep the shared flow alive after a failure.",
 "before": [
  {"id": "co-08", "idea": "A `StateFlow` always has a value, and a `SharedFlow` gives each value to the collectors of that time."},
  {"id": "flow-04", "idea": "A full buffer has three policies: `SUSPEND`, `DROP_OLDEST` and `DROP_LATEST`. `buffer(n)` puts a second coroutine and a channel in front of a slow collector."},
  {"id": "flow-06", "idea": "A `retry` collects the flow again from the top, and it gets only the failures from above it."}
 ],
 "warmup": {
  "q": "The house bell is `MutableSharedFlow<Int>(extraBufferCapacity = 2, onBufferOverflow = DROP_LATEST)`. A fast waiter and a diary keeper who needs 1 s for each line listen. Six announcements come, 10 ms apart. What does the waiter get?",
  "options": ["All six: `DROP_LATEST` drops only the values of the slow subscriber", "1, 2 and 3", "1 and 2: the buffer has two places", "4, 5 and 6: the newest values stay"],
  "answer": 1,
  "why": "`FastAndSlow` printed `[1, 2, 3]` for the waiter and for the diary keeper. All subscribers read from one buffer. The diary keeper took 1, and 2 and 3 filled the two places that it still needed. For 4, 5 and 6 there was no place, and `DROP_LATEST` dropped them for all subscribers."
 },
 "sections": [
  {"h": "One slow subscriber decides what the fast one gets", "body": S0, "figure": FIG0,
   "refs": [{"title": "MutableSharedFlow (kotlinx.coroutines API)", "url": API + "-mutable-shared-flow.html", "kind": "docs"}],
   "try": {"title": "Ring the bell for a fast and a slow listener", "minutes": 5,
    "steps": ["Read `FastAndSlow.kt`. For the first four blocks, write the two lists and the time at which `emit(4)` returns.",
              "Run the command of the box from the `labs` folder, and compare.",
              "Read the two blocks with 3 places. Write which `emit` is the first one that waits, and compare.",
              "Run the Reactor twin, and find the sink that drops values only for the slow subscriber."],
    "code": demo("FastAndSlow"),
    "expect": "`DROP_LATEST`: each listener gets `[1, 2, 3]`. `SUSPEND`: each one gets all six, and `emit(4)`, `emit(5)` and `emit(6)` return at 1,000, 2,000 and 3,000 ms. `DROP_OLDEST`: the waiter gets all six, and the diary keeper gets `[1, 5, 6]`. With `bell.buffer(64)`, each one gets all six, and the last `emit` returns at 50 ms.\n\nWith 3 places, `DROP_LATEST` gives `[1, 2, 3, 4]`, and `emit(5)` is the first one that waits. The output was the same in three runs on the test Mac.\n\nIn Reactor, `directAllOrNothing()` gives each listener `[1]`. `directBestEffort()` gives the waiter all six and the diary keeper `[1]`. `SharedFlow` has no such policy."}},
  {"h": "Count what the slowest subscriber did not take: that number decides each `emit`", "body": S1, "figure": FIG1,
   "refs": [{"title": "tryEmit (kotlinx.coroutines API)", "url": API + "-mutable-shared-flow/try-emit.html", "kind": "docs"}],
   "try": {"title": "Fill the buffer with tryEmit", "minutes": 5,
    "steps": ["Read `OneTape.kt`. For each of the eight flows, write the six results and the values that the subscriber gets.",
              "Run the command of the box, and compare.",
              "In the block with `emit`, compare the time of `subscriber took` with the time of `returned`.",
              "Run the Reactor twin. Find the first result of `directAllOrNothing()` with one subscriber."],
    "code": demo("OneTape"),
    "expect": "The rows are the rows of the table, and three subscribers give the same row as one. `emit(1)`, `emit(2)` and `emit(3)` return at 0, 100 and 200 ms, each at the time of `subscriber took`. The late subscriber gets `[5]`. The last line is `replayCache = [4, 5]`. The output was the same in three runs on the test Mac.\n\nIn Reactor, the first call is `OK`, because the subscriber asked for one item before. The next calls are `FAIL_OVERFLOW`. With no subscriber, Reactor returns `FAIL_ZERO_SUBSCRIBER`, and Kotlin returns `true`. `onBackpressureBuffer(2)` and `replay().limit(2)` took all six values."}},
  {"h": "`StateFlow` has one place, and it compares values with `equals`", "body": S2, "figure": FIG2,
   "refs": [{"title": "StateFlow (kotlinx.coroutines API)", "url": API + "-state-flow/", "kind": "docs"}],
   "try": {"title": "Change the soup two times", "minutes": 4,
    "steps": ["Read `NoticeBoard.kt`. For blocks A and B, write the values that the collector gets.",
              "Write the three results of `compareAndSet` in block C.",
              "Run the command of the box, and compare. Block D uses real threads, so its second number changes.",
              "Run the Java twin, and say why its `compareAndSet` returns `false`."],
    "code": demo("NoticeBoard"),
    "expect": "A: the board still has the first object, and the collector gets `[4.50, 4.500]`. B: `[t=0 tomato]`. C: `true`, `false` and `true`, and the value is 11. D: the value is 800,000 in each run, and the lambda ran 950,198 to 1,019,285 times in three runs on the test Mac. E: `[0, 1, 0]` and `[0]`. Your numbers for D are different.\n\nIn the Java twin, the plain sink gives all three soups, and the sink with the two operators gives `[tomato]`. `updateAndGet` ran its lambda 3,674,799 to 4,469,291 times. `AtomicReference` compares references, and the new `BigDecimal(\"10\")` is a different object."}},
  {"h": "`stateIn` starts one coroutine, and `started` sets its start and its stop", "body": S3, "figure": FIG3,
   "refs": [{"title": "SharingStarted.WhileSubscribed (kotlinx.coroutines API)", "url": API + "-sharing-started/-companion/-while-subscribed.html", "kind": "docs"}],
   "try": {"title": "Switch a screen off and on", "minutes": 5,
    "steps": ["Read `SharingTimeline.kt`. Write the times of each `upstream START` and `upstream STOP`.",
              "Run the command of the box, and compare. Find the value that A gets first at 14,000 ms.",
              "Run it again with `-Pargs=expire`, and then with `-Pargs=stop0`. Write the number of starts before each run.",
              "Run the Reactor twin, and compare its lines after the second return of A."],
    "code": demo("SharingTimeline"),
    "expect": "START 1 at 0, and A gets 104 at 4,000 ms with no new start. STOP 1 at 11,000 ms. At 14,000 ms, A gets 111, then START 2 comes, and then 200. With `expire`, A gets -1 in place of 111. With `stop0`, the upstream starts at 0, 4,000 and 14,000 ms: 3 starts. The output was the same in three runs on the test Mac.\n\nIn the Reactor twin, A got 104 after 432 to 437 ms. Run 1 stopped 510 ms after A left. After the second return, A got 200 with no old value. Your times are different."}},
  {"h": "Three traps of a shared flow: a read of `.value`, a failure, and a new share in each call", "body": S4, "figure": FIG4,
   "refs": [{"title": "shareIn (kotlinx.coroutines API)", "url": API + "share-in.html", "kind": "docs"}],
   "try": {"title": "Find the three traps", "minutes": 4,
    "steps": ["Read block A of `SharingTraps.kt`. Write what three readers of `.value` get for each `started`.",
              "Read block B. Write what the screen gets, with and without the `retry`.",
              "Run the command of the box, and compare. Then read the two lines of block C.",
              "Run the Reactor twin, and find who hears the error."],
    "code": demo("SharingTraps"),
    "expect": "A: `[null, null, null]` with 0 readings for `WhileSubscribed` and `Lazily`, and `[180, 180, 180]` with 4 readings for `Eagerly`. B: the handler gets the `IOException` at 200 ms, and the screen is still in `collect` at 3,000 ms with `[100, 101]`. With the `retry`, it has `[100, 101, 200, 201]`. C: 50 coroutines and 500 reads, and then 1 coroutine and 10 reads. D: the `stateIn` with no `started` returns at 300 ms. The output was the same in three runs on the test Mac.\n\nThe Reactor twin prints `A heard IOException` and `B heard IOException`. Its block C also gives 50 connections with 500 reads, and then 1 with 10."}}
 ],
 "analogy": "The cook rings the house bell for each announcement, and writes it on one slate with two lines. The waiter reads each line at once. The diary keeper copies each line into a book with a slow pen. A line is free again only when the two have read it. So the slow pen decides if the next announcement has a place.\n\nIn the hall hangs the menu board, with a place for one card. Each reader sees the card of this time, and not the cards before it. And one cook can cook one dish for all the diners. She starts with the first diner, and stops five seconds after the last one leaves.\n\nThe picture breaks at the cook with a full slate. A real cook rings and continues. With `SUSPEND`, she stands still until the slowest listener has read a line.",
 "in_your_world": "You meet this in each program with one source and more than one reader: prices, readings, events on a screen. Look at three places in your code.\n\nFirst, find each `MutableSharedFlow()` with no arguments and a `tryEmit` on it. That pair loses each value while a subscriber is there.\n\nSecond, find a slow subscriber: one that writes to a disk or calls a service. Give it its own `buffer`, or it slows all the other subscribers.\n\nThird, read the `started` of each `stateIn`. A value that code reads only with `.value` needs `Eagerly`. A screen that a person opens and closes needs `WhileSubscribed(5_000)`.",
 "mistake": "The usual mistake is a hot event flow with no buffer: `val events = MutableSharedFlow<Event>()`, and `events.tryEmit(e)` in a callback. It works in a test with no subscriber, because each call then returns `true`. In `OneTape`, the same call with one subscriber returned `false` six times, and the subscriber got nothing. Give the flow places, `MutableSharedFlow(extraBufferCapacity = 64)`, and use the result of `tryEmit`.",
 "compare": {
  "title": "One oven thermometer for the hall board and for the kitchen screens",
  "java": {"title": "Reactor", "src": "final class OvenBoard implements AutoCloseable {\n    private final AtomicReference<Reading> latest = new AtomicReference<>();\n    private final Disposable boardConnection;\n    final Flux<Reading> live;\n\n    OvenBoard(Flux<Reading> thermometer) {\n        // the hall board: connect now, retry after a second, keep the newest reading in a field\n        this.boardConnection = thermometer\n            .retryWhen(Retry.fixedDelay(Long.MAX_VALUE, Duration.ofSeconds(1))\n                .filter(e -> e instanceof IOException))\n            .subscribe(latest::set);\n        // the screens: connect with the first one, disconnect 5 s after the last one\n        this.live = thermometer.replay(1).refCount(1, Duration.ofSeconds(5));\n    }\n\n    Reading current() { return latest.get(); }\n\n    @Override public void close() { boardConnection.dispose(); }\n}"},
  "kotlin": {"title": "Kotlin Flow", "src": "class OvenBoard(thermometer: Flow<Reading>, scope: CoroutineScope) {\n    // the hall board: code reads only .value, so start now\n    val board: StateFlow<Reading?> = thermometer\n        .retry { e -> (e is IOException).also { if (it) delay(1_000) } }\n        .stateIn(scope, SharingStarted.Eagerly, null)\n\n    // the screens: an absence of less than 5 s gives no new start, and a stop removes the old reading\n    val live: StateFlow<Reading?> = thermometer\n        .stateIn(scope, SharingStarted.WhileSubscribed(5_000, replayExpirationMillis = 0), null)\n\n    fun current(): Reading? = board.value\n}\n// cancel `scope`, and the two sharing coroutines stop"},
  "note": "The two classes open two connections to the thermometer, one for each view.\n\nA `StateFlow` is the value and the stream in one object. Reactor needs an `AtomicReference` for the value.\n\nThe lifetime is different. In Kotlin, one `scope` owns the two sharing coroutines. In Reactor, the board lives as long as its `Disposable`.\n\nAfter a stop, Reactor starts with an empty cache: the demo gave 200 with no old value. Kotlin keeps the old value, 111 in the demo, if you do not set `replayExpirationMillis = 0`.\n\nThe largest difference is a failure. In Reactor, each subscriber heard the `IOException`. In Kotlin, the handler of the scope heard it, and the screen waited. So the `retry` above `stateIn` is not optional in Kotlin."
 },
 "worked": {
  "title": "Share one order rail between the grill and the dessert station",
  "steps": [
   {"say": "An order leaves the rail when a station reads it. The grill and the dessert station both need each order. So read the rail one time, and share it. The grill starts at 250 ms and the dessert station at 520 ms. Write the orders that each one has at 760 ms.",
    "code": "var next = 0\nval orders = flow { while (true) { delay(100); emit(\"order-${next++}\") } }   // one order each 100 ms\nval shared = orders.shareIn(houseScope, SharingStarted.Eagerly)               // 1. replay = 0\n// the grill subscribes at 250 ms, the dessert station at 520 ms", "lang": "kotlin",
    "alt_code": "// Java equivalent with Reactor: one connection that starts now\nFlux<String> orders = Flux.interval(Duration.ofMillis(100)).map(i -> \"order-\" + i);\nFlux<String> shared = orders.publish().autoConnect(0);                         // 1.\n// the grill subscribes at 250 ms, the dessert station at 520 ms", "alt_lang": "java"},
   {"say": "`OrderRail` printed these lists. With `Eagerly`, order-0 and order-1 came before a station listened, and they are lost. `WhileSubscribed()` helps the grill, but the dessert station still misses two orders. With `replay = 0`, a late subscriber gets no old value.",
    "code": "Eagerly            grill=[order-2, order-3, order-4, order-5, order-6]  desserts=[order-5, order-6]\nWhileSubscribed()  grill=[order-0, order-1, order-2, order-3, order-4]  desserts=[order-2, order-3, order-4]", "lang": "text"},
   {"say": "Start the read only when the two stations are there. `SharingStarted` is an interface with one function. It gets the number of subscribers as a flow, and gives start and stop commands. With this strategy, each station had `[order-0, order-1]`.",
    "code": "// 2. a strategy that counts the subscribers\nval bothStations = SharingStarted { count ->\n    count.map { if (it >= 2) SharingCommand.START else SharingCommand.STOP }\n}\n// 3. the same shareIn with the new strategy\nval shared = orders.shareIn(houseScope, bothStations)", "lang": "kotlin",
    "alt_code": "// Java equivalent with Reactor: connect when two subscribers are there\nFlux<String> shared = orders.publish().autoConnect(2);   // 2. and 3.: [order-0, order-1] for each station", "alt_lang": "java"},
   {"say": "Ask which station sets the pace. `shareIn` has a buffer of 64 places and the policy `SUSPEND`. With a station that stayed on its first order, 65 calls of `emit` returned, and then the rail waited. With 5 ms for the grill and 50 ms for the desserts, the rail gave 464 orders in 20 seconds, and the desserts had 399. \n\nThe slow station sets the pace of the grill also. For orders, that is correct: no order is lost. Run the demo with `./gradlew :flows:demo -Pmain=workbench.flows.l07.OrderRailKt`.",
    "code": "backgroundScope.launch { shared.collect { delay(5); grill++ } }\nbackgroundScope.launch { shared.collect { delay(50); desserts++ } }\n// after 20 s: orders read=464, grill=464, desserts=399", "lang": "kotlin solo"}
  ]
 },
 "lab": {
  "title": "Predict the slate, and share the oven thermometer in two ways",
  "minutes": 15,
  "files": [f"{lab}/main/{P}/SharedFlowRule.kt", f"{lab}/main/{P}/OvenBoard.kt", f"{lab}/main/{P}/Reading.kt"],
  "run": "./gradlew :flows:test --tests 'workbench.flows.l07.*'",
  "steps": [
   "Run the tests: 24 of 25 fail. The test of `screenFeed` with no open screen passes.",
   "In `SharedFlowRule.kt`, write `predictTryEmits` and `predictReceived` from the rule of part 2. The test compares your answer with a real flow. On the test Mac, 5 tests failed after this step.",
   "In `OvenBoard.kt`, correct `hallBoard`, which code reads only with `.value`. After an `IOException`, wait 1,000 ms and collect the feed again. On the test Mac, 3 tests failed after this step.",
   "Correct `screenFeed`. It stops 5 s after the last screen goes off, and an absence of less than 5 s gives no new start. After the stop, its value is `null`.",
   "Run the tests until all 25 pass."
  ],
  "hints": [
   "The rule has three cases: no subscriber, a drop policy, and `SUSPEND`. For `predictReceived`, `SUSPEND` and `DROP_LATEST` keep the first values, and `DROP_OLDEST` keeps the last ones.",
   "The lambda of `retry { e -> ... }` can call `delay(1_000)` before it returns `true`. Put the `retry` before `stateIn`.",
   "With only `WhileSubscribed(5_000)`, one test failed: the late screen showed 107, the old reading, and then 200. The second parameter of `WhileSubscribed` removes the old reading."
  ],
  "done_when": "All 25 tests in `SharedFlowRuleTest` and `OvenBoardTest` pass."
 },
 "drill": {
  "title": "Write a kitchen bell from memory",
  "minutes": 5,
  "prompt": "Close this page and the lab. Write `class KitchenBell` with `fun ring(a: Announcement): Boolean`, for a callback that cannot suspend, and `val announcements: SharedFlow<Announcement>`. It takes 64 announcements in sequence, and no policy drops one. Write the collection of the diary keeper, so that it does not slow the waiter. Then say in a comment when `ring` returns `false`.",
  "answer": {"lang": "kotlin", "src": "class KitchenBell {\n    private val bell = MutableSharedFlow<Announcement>(extraBufferCapacity = 64)   // SUSPEND is the default\n    val announcements: SharedFlow<Announcement> = bell.asSharedFlow()\n\n    // false only when one subscriber has 64 announcements that it did not take.\n    // With no subscriber it is true, and nobody gets the announcement.\n    fun ring(a: Announcement): Boolean = bell.tryEmit(a)\n}\n\n// the diary keeper takes each value from the shared buffer at once, into a channel of its own\nsuspend fun keepDiary(bell: KitchenBell, diary: Diary) =\n    bell.announcements.buffer(1_000).collect { diary.write(it) }",
             "alt": {"lang": "java", "title": "Java equivalent", "src": "// With Reactor: a multicast sink with a buffer, and one more buffer on the diary side\nclass KitchenBell {\n    private final Sinks.Many<Announcement> bell = Sinks.many().multicast().onBackpressureBuffer(64, false);\n\n    Flux<Announcement> announcements() { return bell.asFlux(); }\n\n    // false when the sink has no place; synchronized, because a sink takes one caller at a time\n    synchronized boolean ring(Announcement a) { return bell.tryEmitNext(a).isSuccess(); }\n}\n\nDisposable keepDiary(KitchenBell bell, Diary diary) {\n    return bell.announcements()\n        .onBackpressureBuffer(1_000)\n        .publishOn(Schedulers.boundedElastic())\n        .subscribe(diary::write);\n}"}}
 },
 "recap": [
  "A `SharedFlow` has one buffer for all subscribers, so with `DROP_LATEST` one slow subscriber made the fast one lose 4, 5 and 6.",
  "`tryEmit` says no when the slowest subscriber has `replay + extraBufferCapacity` values that it did not take, and `MutableSharedFlow()` has no place.",
  "A `StateFlow` keeps one value and compares with `equals`, so a busy collector missed the change from tomato to leek and back.",
  "`WhileSubscribed(5_000)` kept run 1 for an absence of 1.5 s, and after a stop the next subscriber first got the old value 111.",
  "A read of `.value` starts nothing, a failure of the upstream does not reach the subscribers, and each call of `shareIn` starts one more coroutine."
 ],
 "quiz": [
  {"q": "Three subscribers wait on `MutableSharedFlow<Int>(replay = 1, extraBufferCapacity = 2)`. Code calls `tryEmit(1)` to `tryEmit(5)` in sequence, and no subscriber runs between the calls. What do the calls return?",
   "options": ["true, true, true, false, false", "true five times, because `replay` keeps the values", "true, true, false, false, false, because only `extraBufferCapacity` counts", "true five times, because each subscriber has three places"],
   "answer": 0,
   "why": "The buffer has 1 + 2 = 3 places, and all subscribers share them. `OneTape` printed `T T T f f f` for this flow with one subscriber. Three subscribers give the same row as one, as the demo showed for the flow with no place."},
  {"q": "A `StateFlow<Status>` goes from READY to SENT_BACK and to READY in 5 ms. Its one collector got READY, and then works for 50 ms. What does it get after its work?",
   "options": ["SENT_BACK, and then READY", "READY a second time", "Nothing new", "Only SENT_BACK"],
   "answer": 2,
   "why": "The flow has one place, and after 50 ms it has READY. That is equal to the last value of the collector, so the collector gets nothing. `NoticeBoard` showed this with tomato, leek and tomato. Use a `SharedFlow` with a buffer when each change counts."},
  {"q": "The kitchen screens share the oven thermometer. A screen that goes off for a second must not start it again. A screen that comes after the stop must not show an old reading. Which `started` is correct for `stateIn(scope, started, null)`?",
   "options": ["`SharingStarted.Eagerly`", "`SharingStarted.Lazily`", "`SharingStarted.WhileSubscribed(stopTimeoutMillis = 5_000)`, with the default expiration", "`WhileSubscribed(5_000, replayExpirationMillis = 0)`"],
   "answer": 3,
   "why": "The wait of 5 seconds is for the short absence. The second parameter sets the flow back to its initial value after the stop. With `-Pargs=expire`, `SharingTimeline` gave -1 in place of the old 111. `Eagerly` and `Lazily` never stop the thermometer."},
  {"q": "`readings.shareIn(houseScope, SharingStarted.Eagerly, replay = 1)` has two subscribers. The upstream sends two readings, and then throws an `IOException`. What occurs?",
   "options": ["The `collect` calls of the two subscribers throw the `IOException`", "The handler of the scope gets the exception, and the subscribers wait", "`shareIn` starts the upstream again after a short wait", "The `collect` calls of the two subscribers return normally"],
   "answer": 1,
   "why": "The upstream runs in the sharing coroutine. In `SharingTraps`, the handler got the exception at 200 ms. The screen had `[100, 101]`, and it was still in `collect` at 3,000 ms. The first answer is the result in Reactor. Put a `retry` above `shareIn`."},
  {"q": "The lesson on buffers measured how far a producer goes ahead of a collector. Orders go through `shareIn` with its default buffer of 64 places, and the one station stays on its first order. How many `emit` calls of the rail return?",
   "options": ["1", "16", "64", "65"],
   "answer": 3,
   "why": "`OrderRail` printed 65. The station took one order, and 64 orders filled the places. The next `emit` waits. It is the same count as `buffer(n)`, which lets the producer go n + 1 values ahead.",
   "from": "flow-04"}
 ],
 "flashcards": [
  {"front": "`MutableSharedFlow()` with one subscriber that does nothing: what does `tryEmit` return?", "back": "`false`. The flow has no place, so a value can go only from a waiting `emit` to the subscriber. With no subscriber, it returns `true`."},
  {"front": "When is the buffer of a `MutableSharedFlow` full?", "back": "When the slowest subscriber has `replay + extraBufferCapacity` values that it did not take. With no subscriber, it is never full."},
  {"front": "One subscriber is slow, and the policy is `DROP_LATEST`. Does the fast subscriber lose values?", "back": "Yes. A dropped value is never in the buffer, so nobody gets it. With `DROP_OLDEST`, only the slow one loses values."},
  {"front": "What does a late subscriber of a `SharedFlow` get first?", "back": "The last `replay` values, and then new values. It does not get the values that a slow subscriber still needs."},
  {"front": "A `StateFlow` goes A, B, A, and its collector is busy. What does the collector get?", "back": "Nothing. The value is equal to its last one."},
  {"front": "Does a read of `stateFlow.value` start a `Lazily` or `WhileSubscribed` upstream?", "back": "No. A read is not a subscription. Use `Eagerly` for code that only reads `.value`."},
  {"front": "The upstream of `shareIn` throws. Who gets the exception?", "back": "The scope and its handler. The subscribers stay in `collect` with no error. Put a `retry` above `shareIn`."}
 ],
 "terms": [
  {"term": "Hot flow", "plain": "A flow that has its values with or without a collector, and gives each value to the collectors of that time."},
  {"term": "Subscriber", "plain": "A coroutine that collects a hot flow. Each one has its own position in the shared buffer."},
  {"term": "replay", "plain": "The number of last values that a `SharedFlow` keeps for a later subscriber. They use places of the one buffer."},
  {"term": "tryEmit", "plain": "The form of `emit` that does not wait. It returns `false` if `emit` has to wait."},
  {"term": "compareAndSet", "plain": "A write that succeeds only if the value is still equal to the one that you expected."},
  {"term": "Sharing coroutine", "plain": "The one coroutine that `shareIn` or `stateIn` starts. It collects the cold flow for all subscribers."},
  {"term": "WhileSubscribed", "plain": "A `started` value: run while a subscriber is there, and stop after a wait when the last one leaves."}
 ],
 "explain_back": {
  "prompt": "A friend asks two things. Why did the fast waiter lose announcements with `DROP_LATEST`, when only the diary keeper was slow? And why does `tryEmit` on `MutableSharedFlow()` return `false`, when the subscriber does nothing? Answer with the slate.",
  "answer": "A `MutableSharedFlow` has one slate for all listeners, with `replay + extraBufferCapacity` lines. Each listener has its own position on it. A line is free again only when the slowest listener has taken it. The diary keeper wrote announcement 1, so 2 and 3 filled the two lines. Announcement 4 had no line. With `DROP_LATEST`, it never came on the slate, so the waiter did not see it. `MutableSharedFlow()` has a slate with no lines. A value can go only from hand to hand, from an `emit` that waits to a listener that takes it. `tryEmit` cannot wait, so it returns `false`, also for a listener that does nothing. With no listener it returns `true`, and the value is lost."
 },
 "deeper": {
  "minutes": 6,
  "body": "The facts of this box are from the source of kotlinx.coroutines 1.11.0, in [`SharedFlow.kt`](" + SRC + "SharedFlow.kt), [`StateFlow.kt`](" + SRC + "StateFlow.kt) and [`operators/Share.kt`](" + SRC + "operators/Share.kt). Only the last one has a run in this lesson.\n\nThe `emit` of a `SharedFlow` is two steps: it calls `tryEmit`, and it suspends only if that returns `false`. Each subscriber has a small object with one number, the index of the next value that it reads. The start of the buffer is the index of the slowest subscriber, or the start of the replay values if that is lower. The documentation says that an `emit` has a cost in proportion to the number of subscribers.\n\n`shareIn` creates a `SharedFlow` with the `replay` that you give. It adds places up to 64 in total. A `buffer(b)` directly above `shareIn` sets `extraBufferCapacity` to b in its place.\n\n`resetReplayCache()` removes the replay values for later subscribers. A `MutableStateFlow` does not support it: it throws an `UnsupportedOperationException`.\n\n`stateIn(scope)` with no `started` is a suspend function. It starts the upstream, waits for the first value, and returns a `StateFlow` with that value. Block D of `SharingTraps` has a source with a first value after 300 ms, and the call returned at 300 ms. Use it for a setting that the program loads one time at its start. The documentation says that an upstream with no value gives a `NoSuchElementException`."
 },
 "sources": [
  {"title": "MutableSharedFlow (kotlinx.coroutines API)", "url": API + "-mutable-shared-flow.html"},
  {"title": "StateFlow (kotlinx.coroutines API)", "url": API + "-state-flow/"},
  {"title": "SharingStarted.WhileSubscribed (kotlinx.coroutines API)", "url": API + "-sharing-started/-companion/-while-subscribed.html"},
  {"title": "SharedFlow.kt at the tag 1.11.0: the shared buffer, tryEmit and the slots (kotlinx.coroutines source)", "url": SRC + "SharedFlow.kt"},
  {"title": "operators/Share.kt at the tag 1.11.0: shareIn and stateIn (kotlinx.coroutines source)", "url": SRC + "operators/Share.kt"}
 ]
}
out = ROOT / "content/lessons/flow-07.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
