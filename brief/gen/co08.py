"""Lesson co-08, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/co08.py

Each number and each output in this lesson comes from a run of a lab demo on the test Mac (Apple M2 Max,
12 cores, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21, kotlinx.coroutines 1.11.0, Reactor 3.8.8). The runs
are listed in brief/retrofit/co-08.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, sequence, figure

lab = "labs/coroutines/src"
P = "kotlin/workbench/coroutines/l08"
J = "java/workbench/coroutines/l08"
read = lambda p: (ROOT / p).read_text()
run = lambda cls: f"./gradlew :coroutines:demo -Pmain=workbench.coroutines.l08.{cls}"
def demo(name, kt=None):
    """A Kotlin demo Foo.kt (class FooKt) and its Java twin FooJava.java, read from the lab files."""
    kt = kt or name
    return {"lang": "kotlin", "title": f"{kt}.kt", "src": read(f"{lab}/demo/{P}/{kt}.kt"), "run": run(kt + "Kt"),
            "file": f"{lab}/demo/{P}/{kt}.kt",
            "alt": {"lang": "java", "title": f"{name}Java.java", "src": read(f"{lab}/demo/{J}/{name}Java.java"),
                    "run": run(name + "Java"), "file": f"{lab}/demo/{J}/{name}Java.java"}}
def pair(kotlin, java):
    """A Kotlin fence and its Java twin, side by side, as the validator expects."""
    return f"```kotlin\n{kotlin}\n```\n\n```java\n{java}\n```"

API = "https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-core/kotlinx.coroutines.flow"

# ------------------------------------------------------------------ part 1
K_BOARD = """val board = MutableStateFlow("tomato")     // hot: it has a value from the start
println(board.value)                       // a read with no suspend call
board.value = "leek"                       // a write; no collector is necessary
board.collect { soup -> show(soup) }       // the value of now first, then each change"""
J_BOARD = """// Java equivalent: a Reactor sink that gives its latest value to each new subscriber
Sinks.Many<String> board = Sinks.many().replay().latestOrDefault("tomato");
board.tryEmitNext("leek");
board.asFlux().subscribe(soup -> show(soup));   // the latest value first, then each change"""

S0 = """Use a `StateFlow` for a value that changes and that many readers show. It has a value at each point in time, also with no collector, and a new collector gets that value first.

In the lesson on cold flows, a flow from `flow { }` ran no code until a collector read it. That flow is cold. A `StateFlow<T>` is hot: the object holds a value from its start, and a change of the value needs no collector.

""" + pair(K_BOARD, J_BOARD) + """

Read the value with `.value` from each type of code, because `.value` is not a suspend call. `collect` gives the value of now first, and then each change.

`CurrentValue` has a board with the soup of today. The cook changes the board two times with no collector. Then the hall starts to collect, the cook sets `onion`, and the kitchen starts to collect. The output was the same in three runs on the test Mac (Apple M2 Max, 12 cores, JDK 25, kotlinx.coroutines 1.11.0):

```text
no collector yet: value = tomato, collectors = 0
two changes with no collector: value = pea
   the hall gets pea
   the hall gets onion
   the kitchen gets onion
collectors = 2
200 ms later: the hall is active = true, the kitchen is active = true
```

The hall did not get `tomato` or `leek`. It got `pea`, the value at the time of its start, and then the change to `onion`. The kitchen came later, and it got `onion` first. A `StateFlow` keeps one value and no history.

The last line shows a second rule. `collect` on a `StateFlow` does not return. The two collectors were active 200 ms after the last change, and the line `collect returned` did not print. So code after `collect` in the same coroutine does not run. Start one coroutine for each `collect`, and cancel that coroutine when the screen closes.

Next action: do the box below, and write the lines that you expect before the run."""

def firstfig(wide):
    label = ("A table of CurrentValue. The board had the values tomato, leek, pea and onion, in this order. The hall started to collect when "
             "the value was pea: it got pea first, and then onion. The kitchen started when the value was onion, and it got onion.")
    heads = ("tomato", "leek", "pea", "onion")
    rows = (("The hall", (None, None, "pea", "onion")), ("The kitchen", (None, None, None, "onion")))
    if not wide:   # on the phone, time goes down: a row is one value of the board
        s = Svg(340, 178, label)
        for c, name in enumerate(("The board", "The hall", "The kitchen")):
            s.text(60 + c * 110, 16, name, "cap")
        for r, h in enumerate(heads):
            y = 26 + r * 38
            s.card(10, y, 100, 30, h, "peach")
            for c, (_, row) in enumerate(rows):
                if row[r]:
                    s.card(120 + c * 110, y, 100, 30, row[r], "acc" if (c, r) == (0, 2) else "sky")
        return s.svg()
    s = Svg(700, 150, label)
    x0, w, gap = 150, 127, 9
    for c, h in enumerate(heads):
        s.card(x0 + c * (w + gap), 8, w, 34, h, "peach")
    s.text(10, 30, "The board", "lbl", "start")
    for r, (name, row) in enumerate(rows):
        y = 58 + r * 44
        s.text(10, y + 21, name, "lbl", "start")
        for c, cell in enumerate(row):
            x = x0 + c * (w + gap)
            if cell:
                s.card(x, y, w, 32, "gets " + cell, "acc" if (r, c) == (0, 2) else "sky")
            elif c == (1 if r == 0 else 2):
                s.card(x, y, w, 32, "no collector", "ghost")
    return s.svg()

FIG0 = figure("The hall started to collect after two changes, and the first value that it got was `pea`",
              "The values of the board in `CurrentValue`, from left to right, and the values that each collector got. A column is one value of the board.",
              firstfig(True), firstfig(False),
              "From the output of `CurrentValue` on the test Mac, the same in three runs. The Java twin, a Reactor sink that keeps its latest value, printed the same three `gets` lines.")

# ------------------------------------------------------------------ part 2
K_CONF = """data class Menu(val soup: String)
val board = MutableStateFlow(Menu("tomato"))
board.value = Menu("onion")      // a change: each collector gets the new menu
board.value = Menu("onion")      // equal to the value of now: no collector gets it"""
J_CONF = """// Java equivalent: a Reactor sink that keeps its latest value, a filter for equal values,
// and onBackpressureLatest for a slow subscriber. A StateFlow does the three things with no operator.
record Menu(String soup) {}
Sinks.Many<Menu> board = Sinks.many().replay().latestOrDefault(new Menu("tomato"));
Flux<Menu> shown = board.asFlux().distinctUntilChanged().onBackpressureLatest();"""

S1 = """A slow collector of a `StateFlow` does not get each value. When it is ready, it gets the newest value, and the values between are gone. The name of this behaviour is conflation.

`StateFlowConflation` has a helper who writes the menu on the board in the hall. The helper needs 100 ms for one menu. In that time, the cook sets three menus: leek, pea and onion. After 150 ms the cook sets onion again, as a new object with the same soup.

""" + pair(K_CONF, J_CONF) + """

The output was the same in three runs:

```text
the menu is a data class
the board in the hall shows tomato soup
the board in the hall shows onion soup
the cook sets onion again (a new object, the same soup)
the end: value = onion
```

The board showed tomato and onion. The helper was busy with tomato when the three changes came, and it got only the last one. A `StateFlow` has no queue for a slow collector.

The second `onion` printed no line. A `MutableStateFlow` compares the new value and the value of now with `equals`. When the two are equal, the flow does not change, and no collector gets a value. `Menu` is a data class, so two menus with the same soup are equal.

With the argument `class`, the menu is a plain class with no `equals`. Then a new object is not equal to the old one, and the board showed onion two times:

```text
the menu is a plain class
the board in the hall shows tomato soup
the board in the hall shows onion soup
the cook sets onion again (a new object, the same soup)
the board in the hall shows onion soup
the end: value = onion
```

The two rules are correct for state: a collector needs the value of now, and an equal value is no news. The same rules are wrong for events. An event such as "the dish moved from COOKING to SERVED" must arrive each time, and a `StateFlow` drops such events with no sign. The next part has the type for events.

Next action: do the box below, and write the soups that you expect on the board."""

def skipfig(wide):
    label = ("Five menus that the cook set on a StateFlow, and what a collector that needs 100 ms for each menu showed. Tomato: shown. "
             "Leek: skipped. Pea: skipped. Onion: shown. Onion again, an equal value: no new value.")
    cells = (("tomato", "shown", "sky"), ("leek", "skipped", "ghost"), ("pea", "skipped", "ghost"),
             ("onion", "shown", "acc"), ("onion again", "equal: no line", "ghost"))
    if wide:
        s = Svg(700, 116, label)
        w, gap = 130, 7.5
        s.text(10, 20, "The cook sets", "cap", "start")
        s.text(10, 78, "The board shows", "cap", "start")
        for i, (soup, state, hue) in enumerate(cells):
            x = 10 + i * (w + gap)
            s.card(x, 28, w, 32, soup, "peach")
            s.card(x, 86, w, 26, state, hue, cls="cap")
        return s.svg()
    s = Svg(340, 214, label)
    s.text(10, 16, "The cook sets", "cap", "start")
    s.text(330, 16, "The board shows", "cap", "end")
    for i, (soup, state, hue) in enumerate(cells):
        y = 26 + i * 38
        s.card(10, y, 130, 30, soup, "peach")
        s.line(144, y + 15, 176, y + 15, "ln", head=True)
        s.card(182, y, 148, 30, state, hue, cls="cap")
    return s.svg()

FIG1 = figure("The board showed `tomato` and then `onion`: the slow collector did not get `leek` or `pea`",
              "The five menus that the cook set in `StateFlowConflation`, in the order of time, and what the board showed for each one.",
              skipfig(True), skipfig(False),
              "From the output of `StateFlowConflation` on the test Mac, the same in three runs. The collector needs 100 ms for one menu. With the argument `class`, the last menu was also shown.")

# ------------------------------------------------------------------ part 3
K_BELL = """val bell = MutableSharedFlow<String>()          // no value at the start, and no replay
bell.emit("dinner")                             // each subscriber of now gets it
bell.collect { ring -> log(ring) }              // gets the rings from now on

val kept = MutableSharedFlow<String>(replay = 1)   // a new subscriber gets the last ring first"""
J_BELL = """// Java equivalent: a multicast Reactor sink with no buffer, and a replay sink with a limit of 1
Sinks.Many<String> bell = Sinks.many().multicast().directBestEffort();
bell.tryEmitNext("dinner");
bell.asFlux().subscribe(ring -> log(ring));

Sinks.Many<String> kept = Sinks.many().replay().limit(1);"""

S2 = """Use a `SharedFlow` for events. It has no value of its own. It gives each value to the collectors that listen at that time, and a collector that comes later does not get the old values.

A `MutableSharedFlow<T>` is the bell in the kitchen. The cook rings it with `emit`, and each person in the house hears the ring. A collector of a `SharedFlow` has the name subscriber.

""" + pair(K_BELL, J_BELL) + """

`LateListener` rings a bell four times. Ring `e0` has no listener. One listener is there from ring `e1`, and a second listener comes after ring `e2`. The output was the same in three runs:

```text
the bell has replay = 0
ring e0: tryEmit returned true, listeners = 0
the listener from ring e1 got     [e1, e2, e3]
the listener who came after e2 got [e3]
```

The flow took `e0`, and no listener got it: a value with no subscriber is gone. The first listener got the three rings after its start. The late listener got `e3` only.

`replay` changes this for a new subscriber. With the argument `replay`, the bell has `replay = 1`. It keeps the last value, and it gives that value to each new subscriber first:

```text
the bell has replay = 1
ring e0: tryEmit returned true, listeners = 0
the listener from ring e1 got     [e0, e1, e2, e3]
the listener who came after e2 got [e2, e3]
```

Each listener got one ring from before its start. For a new collector, a `StateFlow` is like a `SharedFlow` with `replay = 1`: the collector gets the last value first. The differences are in the part above. A `StateFlow` drops values for a slow collector, and it ignores an equal value.

The documentation of `SharedFlow` gives one more rule that the two types share: the flow does not complete, so `collect` does not return.

Next action: do the box below, and write the two lists that you expect."""

LABEL2 = ("Three parties: listener 1, the bell, and the late listener. The bell rings e0 and no listener is there. Listener 1 starts to collect, and gets e1 "
          "and then e2. Then the late listener starts to collect. The bell rings e3, and the two listeners get it.")
PARTIES2 = [("Listener 1", "sky"), (("The bell, replay = 0", "The bell"), "butter"), (("The late listener", "Listener 2"), "sky")]
ROWS2 = [("note", 1, ("ring e0: nobody gets it", "e0: nobody"), "stone"),
         ("note", 0, ("starts to collect", "starts"), ""),
         ("call", 1, 0, ("rings e1 and e2", "e1 and e2")),
         ("note", 2, ("starts to collect", "starts"), ""),
         ("call", 1, 0, ("ring e3", "e3")),
         ("call*", 1, 2, ("ring e3", "e3"))]
FIG2 = figure("The listener who came after ring `e2` got `e3` only, and nobody got `e0`",
              "The four rings of `LateListener`, from the top to the bottom. A ring goes to each listener that collects at that time.",
              sequence(LABEL2, PARTIES2, ROWS2), sequence(LABEL2, PARTIES2, ROWS2, wide=False),
              "From `LateListener` with no argument on the test Mac, the same in three runs. With the argument `replay`, the late listener got `e2` and `e3`.")

# ------------------------------------------------------------------ part 4
K_BUF = """val events = MutableSharedFlow<String>(
    replay = 0,                                   // no old value for a new subscriber
    extraBufferCapacity = 64,                     // room for 64 values that a busy subscriber did not take
    onBufferOverflow = BufferOverflow.SUSPEND,    // the default: emit waits when the buffer is full
)
val taken: Boolean = events.tryEmit("dish served")   // does not wait; false = the flow did not take it"""
J_BUF = """// Java equivalent: a multicast Reactor sink with a buffer for a slow subscriber
Sinks.Many<String> events = Sinks.many().multicast().onBackpressureBuffer(64, false);
Sinks.EmitResult result = events.tryEmitNext("dish served");   // FAIL_OVERFLOW = the sink did not take it"""

S3 = """Give a `MutableSharedFlow` a buffer when code sends with `tryEmit`. With the default parameters the flow has no buffer, and `tryEmit` returns `false` each time that a subscriber is there.

A `MutableSharedFlow` has two calls that send a value. `emit` is a suspend call, and it waits when the flow has no room. `tryEmit` is for code that cannot suspend, such as a callback of an old library. It does not wait: it returns `true` when the flow took the value, and `false` when it did not.

Three parameters set the room:

- `replay`: the number of last values that a new subscriber gets first.
- `extraBufferCapacity`: more room, for values that a slow subscriber did not take yet.
- `onBufferOverflow`: the rule for a full buffer. `SUSPEND` is the default, and `DROP_OLDEST` and `DROP_LATEST` drop a value.

""" + pair(K_BUF, J_BUF) + """

`SharedFlowEvents` rings a bell five times with `tryEmit`. One listener is there, and it needs 50 ms to write one ring in the log. The output was the same in three runs:

```text
default (no replay, no buffer)           tryEmit: [false, false, false, false, false]  received: []
extraBufferCapacity = 2                  tryEmit: [true, true, false, false, false]  received: [e1, e2]
extraBufferCapacity = 2, DROP_OLDEST     tryEmit: [true, true, true, true, true]  received: [e4, e5]
extraBufferCapacity = 64                 tryEmit: [true, true, true, true, true]  received: [e1, e2, e3, e4, e5]
a late subscriber to replay = 2 first gets: [e4, e5]
```

The default flow lost each ring, and the listener was idle at ring `e1`. The buffer of 2 took two rings and refused three. `DROP_OLDEST` returned `true` five times, and it dropped `e1`, `e2` and `e3` with no sign. Only the buffer of 64 gave each ring to the listener.

With the argument `emit`, the demo sends the same rings with `emit`. No ring is lost, and the sender pays with time:

```text
default (no replay, no buffer)           emit took: [4, 59, 54, 55, 55] ms  received: [e1, e2, e3, e4, e5]
extraBufferCapacity = 2                  emit took: [0, 0, 0, 55, 57] ms  received: [e1, e2, e3, e4, e5]
```

With no buffer, each `emit` after the first one took 50 to 60 ms in three runs: the time of the listener for one ring. With a buffer of 2, three calls took 0 ms, and then the sender waited again.

So make one decision for each flow of events. The sender waits with `emit`, or the flow has a buffer and the code checks the result of `tryEmit`.

Next action: do the box below, and write the five results of each line before the run."""

def buffig(wide):
    label = ("A table of SharedFlowEvents: four flows and five rings with tryEmit. The default flow with no buffer: tryEmit returned false "
             "five times, and the listener received no ring. A buffer of 2: e1 and e2 received, three times false. A buffer of 2 with "
             "DROP_OLDEST: five times true, e1 to e3 lost, e4 and e5 received. A buffer of 64: all five received.")
    rows = (("Default: no buffer", None),
            ("Buffer of 2", ("ok", "ok", "no", "no", "no")),
            ("Buffer of 2, DROP_OLDEST" if not wide else "DROP_OLDEST, 2", ("lost", "lost", "lost", "ok", "ok")),
            ("Buffer of 64", ("ok", "ok", "ok", "ok", "ok")))
    if wide:
        s = Svg(700, 196, label)
        x0, w, gap, h, step = 170, 98, 6, 32, 42
        word = {"ok": ("received", "sky"), "no": ("false", "ghost"), "lost": ("true, lost", "peach")}
        for c in range(5):
            s.text(x0 + c * (w + gap) + w / 2, 18, f"e{c + 1}", "cap")
        for r, (name, cells) in enumerate(rows):
            y = 28 + r * step
            s.text(10, y + 21, name, "lbl", "start")
            if cells is None:
                s.card(x0, y, 5 * w + 4 * gap, h, "false for each ring: the listener received no ring", "acc")
                continue
            for c, cell in enumerate(cells):
                s.card(x0 + c * (w + gap), y, w, h, word[cell][0], word[cell][1], cls="cap")
        return s.svg()
    s = Svg(340, 252, label)
    x0, w, gap, h = 10, 60, 5, 28
    word = {"ok": ("ok", "sky"), "no": ("false", "ghost"), "lost": ("lost", "peach")}
    for r, (name, cells) in enumerate(rows):
        y = 4 + r * 62
        s.text(10, y + 16, name, "lbl", "start")
        if cells is None:
            s.card(x0, y + 24, 5 * w + 4 * gap, h, "false for each of the five rings", "acc")
            continue
        for c, cell in enumerate(cells):
            s.card(x0 + c * (w + gap), y + 24, w, h, word[cell][0], word[cell][1], cls="cap")
    return s.svg()

FIG3 = figure("With the default `MutableSharedFlow()`, `tryEmit` returned `false` for each of the five rings",
              "The result of `tryEmit` for the rings `e1` to `e5` in `SharedFlowEvents`, for four flows. The one listener needs 50 ms for each ring.",
              buffig(True), buffig(False),
              "From the output of `SharedFlowEvents` on the test Mac, the same in three runs. On the phone, `ok` is a ring that the listener received, and `lost` is a ring that `tryEmit` took and the flow dropped.")

# ------------------------------------------------------------------ part 5
K_SHARE = """val temperature: StateFlow<Int> = thermometerReadings      // a cold flow
    .stateIn(appScope, SharingStarted.WhileSubscribed(5_000), initialValue = 0)

val rings: SharedFlow<String> = doorbellEvents             // a cold flow
    .shareIn(appScope, SharingStarted.WhileSubscribed(5_000), replay = 0)"""
J_SHARE = """// Java equivalent: one shared run that starts with the first subscriber
Flux<Integer> temperature = thermometerReadings            // a cold Flux
    .replay(1)
    .refCount(1, Duration.ofSeconds(5));"""

S4 = """Use `stateIn` or `shareIn` when many collectors need the values of one cold flow. The cold flow then runs one time, and each collector gets its values.

A cold flow runs one time for each collector, as the lesson on cold flows showed. Think of a cold flow that reads the thermometer of the oven each 100 ms. Three screens in the house show the temperature. Each screen collects the flow, so the oven gets three reads where one is sufficient.

""" + pair(K_SHARE, J_SHARE) + """

`stateIn` starts one coroutine in the scope that you give. That coroutine collects the cold flow, and it puts each value in a `StateFlow`. The screens collect the `StateFlow`. `stateIn` needs a first value, because a `StateFlow` has a value at each point in time. `shareIn` does the same work and returns a `SharedFlow`, and its third parameter is `replay`. The cold flow above `stateIn` has the name upstream.

`ShareOneRun` lets three screens collect for 350 ms, in three ways. The output was the same in three runs:

```text
the cold flow        the flow started 3 time(s) and read the oven 12 times; the result is not a StateFlow
stateIn              the flow started 1 time(s) and read the oven  4 times; the result is a StateFlow
shareIn, replay = 1  the flow started 1 time(s) and read the oven  4 times; the result is not a StateFlow
```

The cold flow started three times, and it read the oven 12 times. With `stateIn` and with `shareIn`, the flow started one time and read the oven 4 times, for the same three screens.

The scope is the owner of the shared run. The coroutine of `stateIn` is a child of that scope, so the run ends when the scope ends. The demo of the next part shows this: with two of its three rules, the reading stopped only at the end of the owner scope.

So give a scope that lives as long as the screens need the values, such as the scope of the application. A scope of one short call ends the shared run together with that call.

Next action: do the box below, and write the two numbers of each line before the run."""

rows4 = [("Cold flow, 3 screens", 12, "12 reads", "stone"), ("stateIn, 3 screens", 4, "4 reads", "sky"),
         ("shareIn, 3 screens", 4, "4 reads", "sky")]
aria4 = ("Bars: the reads of the oven in 350 ms with three screens. The cold flow: 12 reads. stateIn: 4 reads. shareIn: 4 reads.")
FIG4 = figure("Three screens on the cold flow read the oven 12 times, and three screens on `stateIn` read it 4 times",
              "The number of reads of the oven in `ShareOneRun`. Three screens collect for 350 ms, and the flow reads the oven each 100 ms.",
              bars(rows4, 12, aria4, accent=1), bars(rows4, 12, aria4, accent=1, wide=False),
              "From the output of `ShareOneRun` on the test Mac, the same in three runs. The Java twin printed 12 reads for the cold `Flux` and 4 reads for `replay(1).refCount()`.")

# ------------------------------------------------------------------ part 6
S5 = """`SharingStarted` is the third argument of `stateIn` and `shareIn`. It sets the time at which the shared run starts and the time at which it stops.

- `SharingStarted.Eagerly`: the run starts at once, before a subscriber is there.
- `SharingStarted.Lazily`: the run starts with the first subscriber.
- `SharingStarted.WhileSubscribed(stopTimeoutMillis)`: the run starts with the first subscriber. It stops when no subscriber was there for that time.

`StateInDemo` shares the thermometer. Two screens subscribe after 200 ms, and they leave 250 ms later. The owner scope ends 500 ms after that. This is one run with `WhileSubscribed(300)` on the test Mac. The times differ by some milliseconds from run to run:

```text
   24 ms  stateIn returned; waiting 200 ms before the first screen
  249 ms  two screens subscribed
  253 ms  thermometer: reading started
  501 ms  both screens left; temperature.value = 182
  804 ms  thermometer: reading stopped
 1006 ms  done
```

The reading started 4 ms after the screens came, one time for the two screens. It stopped 303 ms after the screens left. In six runs, the stop came 302 to 311 ms after the screens left.

With the argument `eagerly`, the reading started at 14 to 20 ms, more than 200 ms before the first screen. With `lazily`, it started 3 to 6 ms after the screens came. With these two rules, the reading did not stop when the screens left. It stopped 1 to 3 ms after the end of the owner scope.

The stop timeout keeps the run for a screen that comes back soon. With the argument `soon`, a screen came back 100 ms after the exit. The reading did not stop, and that screen got 183, 184 and 185.

The source of a shared flow stays cold. With the argument `again`, a screen comes back 200 ms after the stop:

```text
  811 ms  thermometer: reading stopped
 1021 ms  thermometer: reading started
 1021 ms  a screen that came back gets 185
 1022 ms  a screen that came back gets 180
 1129 ms  a screen that came back gets 181
```

The screen got 185 first. The reading went on for 300 ms after the screens left, and the `StateFlow` kept the last value of that run. Then the cold flow started from the top, and its values began at 180 again.

Next action: do the box below, and write the time of `reading started` that you expect for each rule."""

def timefig(wide):
    label = ("A time scale from 0 to 1,000 ms with four rows. Two screens collected from 249 ms to 501 ms. With Eagerly the reading ran from "
             "14 ms to the end of the owner scope at about 1,000 ms. With Lazily it ran from 246 ms to the end of the owner scope. With "
             "WhileSubscribed(300) it ran from 253 ms to 804 ms: it stopped 303 ms after the screens left.")
    rows = (("Eagerly", 14, 1000, "sky", "14 ms to the end of the scope", "14 ms to the end"),
            ("Lazily", 246, 1000, "sky", "246 ms to the end of the scope", "246 ms to the end"),
            ("WhileSubscribed(300)", 253, 804, "acc", "253 to 804 ms", "253 to 804 ms"))
    if wide:
        s = Svg(700, 206, label)
        x = lambda t: 180 + t * 0.51
        s.line(x(249), 12, x(249), 172, "ln-r").line(x(501), 12, x(501), 172, "ln-r")
        s.text(10, 33, "Two screens", "lbl", "start")
        s.card(x(249), 12, x(501) - x(249), 32, "249 to 501 ms", "stone", cls="cap")
        for i, (name, a, b, hue, txt, _) in enumerate(rows):
            y = 54 + i * 40
            s.text(10, y + 21, name, "lbl", "start")
            s.card(x(a), y, x(b) - x(a), 32, txt, hue, cls="cap")
        s.line(x(0), 176, x(1000), 176, "axis")
        for t in (0, 250, 500, 750, 1000):
            s.text(x(t), 196, f"{t:,} ms", "cap mute", "start" if t == 0 else "end" if t == 1000 else "middle")
        return s.svg()
    s = Svg(340, 262, label)
    x = lambda t: 10 + t * 0.32
    s.line(x(249), 24, x(249), 232, "ln-r").line(x(501), 24, x(501), 232, "ln-r")
    s.text(10, 16, "Two screens: 249 to 501 ms", "lbl", "start")
    s.rect(x(249), 24, x(501) - x(249), 24, "card stone")
    for i, (name, a, b, hue, _, txt) in enumerate(rows):
        y = 58 + i * 58
        s.text(330, y + 16, name, "lbl", "end")   # at the right, clear of the two dashed lines
        s.card(x(a), y + 24, x(b) - x(a), 28, txt, hue, cls="cap")
    s.line(x(0), 236, x(1000), 236, "axis")
    for t in (0, 500, 1000):
        s.text(x(t), 254, f"{t:,} ms", "cap sm mute", "start" if t == 0 else "end" if t == 1000 else "middle")
    return s.svg()

FIG5 = figure("`WhileSubscribed(300)` stopped the reading 303 ms after the screens left, and the other two rules read to the end of the scope",
              "The time in which the thermometer was read in `StateInDemo`, for the three rules, on one time scale in milliseconds. The dashed lines are the arrival and the exit of the two screens.",
              timefig(True), timefig(False),
              "One run for each rule on the test Mac; the owner scope ended at 1,006 to 1,016 ms. The screens of the two other runs came at 239 and 243 ms. In six runs with `WhileSubscribed(300)`, the stop came 302 to 311 ms after the exit.")

# ------------------------------------------------------------------ part 7
K_TWO = """class DishTracker {
    // 1. an explicit backing field: one property, and the field has the writable type
    val status: StateFlow<DishStatus>
        field = MutableStateFlow(DishStatus.WAITING)

    // 2. two properties: a private writable flow, and a read-only object around it
    private val _plates = MutableStateFlow(0)
    val plates: StateFlow<Int> = _plates.asStateFlow()

    fun cook() { status.value = DishStatus.COOKING }   // in the class, status is the MutableStateFlow
}"""
J_TWO = """// Java equivalent: a private sink, and a read-only Flux for the callers
class DishTracker {
    private final Sinks.Many<DishStatus> sink = Sinks.many().replay().latestOrDefault(DishStatus.WAITING);

    public Flux<DishStatus> status() { return sink.asFlux().hide(); }   // hide(): a new read-only object

    void cook() { sink.tryEmitNext(DishStatus.COOKING); }
}"""

S6 = """Give callers the read-only type `StateFlow`, and keep the `MutableStateFlow` in the class. Then only the class changes the state.

A tracker for one dish has a status: waiting, cooking or served. The board in the hall reads the status, and only the kitchen can change it. Kotlin has two ways to write this:

""" + pair(K_TWO, J_TWO) + """

A backing field is the storage behind a property. With an explicit backing field, the property has the type `StateFlow` for callers, and the field has the type `MutableStateFlow`. Code in the class gets the type of the field with no cast. Kotlin 2.4.0 made this feature stable, and the lab compiles it with Kotlin 2.4.21 and no compiler option.

For a caller, the two ways look the same. The line `tracker.status.value = ...` does not compile: on the test Mac, the compiler stopped with `'val' cannot be reassigned`.

The two ways are different for a caller that uses a cast. `ReadOnlyDemo` has one class for each way. A caller casts `status` to `MutableStateFlow`, and writes a value if the cast works. The output was the same in three runs:

```text
after cook(): COOKING and COOKING
explicit backing field:  the cast to MutableStateFlow worked; value = CHANGED BY A CALLER
asStateFlow():           the cast to MutableStateFlow failed; value = COOKING
```

With the explicit backing field, the caller got the object of the field. Only the type that the compiler shows was different, so the cast worked. `asStateFlow()` returned a different object with no write function, so the cast failed.

In the code of one application, the explicit backing field is sufficient, and it is shorter. In a library with callers that you do not know, `asStateFlow()` is the safer way.

The Java twin shows the same trap in Reactor. A cast of `asFlux()` to `Sinks.Many` worked, and a cast of `asFlux().hide()` failed.

Next action: do the box below, and write the result of each cast that you expect."""

def castfig(wide):
    label = ("Two ways to give callers a read-only StateFlow. With an explicit backing field, the caller gets the same object as the field, "
             "typed as StateFlow, and a cast to MutableStateFlow worked: the caller changed the value. With asStateFlow(), the caller gets "
             "a read-only object around the private flow, and the cast failed: the value stayed COOKING.")
    if wide:
        s = Svg(700, 126, label)
        rows = (("explicit backing field", "field = MutableStateFlow", "the same object", "typed as StateFlow",
                 "the cast worked", "value: CHANGED BY A CALLER", "acc"),
                ("asStateFlow()", "a second property", "a read-only object", "around the private flow",
                 "the cast failed", "value: COOKING", "mint"))
        for i, (a, a2, b, b2, c, c2, hue) in enumerate(rows):
            y = 10 + i * 60
            s.card(10, y, 212, 46, a, "stone", sub=a2)
            s.line(226, y + 23, 238, y + 23, "ln", head=True)
            s.card(244, y, 212, 46, b, "sky", sub=b2)
            s.line(460, y + 23, 472, y + 23, "ln", head=True)
            s.card(478, y, 212, 46, c, hue, sub=c2)
        return s.svg()
    s = Svg(340, 232, label)
    s.card(10, 6, 320, 48, "explicit backing field", "stone", sub="the caller gets the object of the field")
    s.card(10, 60, 320, 48, "the cast worked", "acc", sub="value: CHANGED BY A CALLER")
    s.card(10, 124, 320, 48, "asStateFlow()", "stone", sub="the caller gets a read-only object")
    s.card(10, 178, 320, 48, "the cast failed", "mint", sub="value: COOKING")
    return s.svg()

FIG6 = figure("A cast gave a caller the writable flow behind the explicit backing field, and the cast failed for `asStateFlow()`",
              "The two classes of `ReadOnlyDemo`: what the class holds, what a caller gets, and the result of a cast to `MutableStateFlow`.",
              castfig(True), castfig(False),
              "From the output of `ReadOnlyDemo` on the test Mac, the same in three runs. Without a cast, a write through `status` does not compile for the two classes.")

# ------------------------------------------------------------------ part 8
K_UP = """val plates = MutableStateFlow(0L)
plates.value = plates.value + 1           // wrong: a read and a write are two steps
plates.update { it + 1 }                  // correct: compare-and-set in a loop

val status = MutableStateFlow("COOKING")
val won = status.compareAndSet("COOKING", "SERVED")   // true for one caller only"""
J_UP = """// Java equivalent: an AtomicReference has the same two calls
AtomicReference<Long> plates = new AtomicReference<>(0L);
plates.set(plates.get() + 1);             // wrong: a read and a write are two steps
plates.updateAndGet(n -> n + 1);          // correct: compare-and-set in a loop

AtomicReference<String> status = new AtomicReference<>("COOKING");
boolean won = status.compareAndSet("COOKING", "SERVED");   // true for one caller only"""

S7 = """Change a `MutableStateFlow` in one step, with `update` or `compareAndSet`. A read of `.value` and then a write are two steps, and a second thread can come between them.

`count.value = count.value + 1` is a read, an addition and a write. Two threads read 41, the two write 42, and one plate is not in the count. This is the race from the lesson on race conditions.

""" + pair(K_UP, J_UP) + """

`update` reads the value, computes the new value, and writes it with compare-and-set. The write occurs only if the value is still the one that `update` read. If not, `update` does the three steps again. `compareAndSet(expect, new)` is the single step, and it returns `true` if it changed the value.

`StateUpdates` has 8 helpers on `Dispatchers.Default`. Each helper adds 1 plate 100,000 times. Then each helper tries to serve each of 100,000 dishes, and only one helper can serve a dish. This is one run on the test Mac:

```text
value = value + 1                      expected 800000, got 189265
update { it + 1 }                      expected 800000, got 800000
if (value == COOKING) value = SERVED   expected 100000 times true, got 116881
compareAndSet(COOKING, SERVED)         expected 100000 times true, got 100000
```

`value = value + 1` lost most of the plates. In three runs, the count was 108,404 to 189,265 of 800,000. `update` counted 800,000 in each run.

The check and then the write let two helpers serve the same dish. In three runs, 116,881 to 120,540 calls returned `true` for 100,000 dishes. `compareAndSet` returned `true` 100,000 times in each run.

The two wrong numbers change from run to run, and they are different on a computer with a different number of cores.

The tracker of the lab uses the same step. A helper serves a dish with `compareAndSet(from, next)`, and it sends the event only when the result is `true`.

Next action: do the box below, and write the two lines that you expect to be wrong."""

rows7 = [("value = value + 1", 189265, "189,265", "stone"), ("update { it + 1 }", 800000, "800,000", "sky")]
aria7 = ("Bars: the count of plates after 8 helpers each added 1 plate 100,000 times. Expected: 800,000. With value = value + 1: 189,265. "
         "With update: 800,000.")
FIG7 = figure("`value = value + 1` counted 189,265 of 800,000 plates, and `update` counted each plate",
              "The count of plates at the end of `StateUpdates`. Eight helpers each added 1 plate 100,000 times. The dashed mark is the expected count.",
              bars(rows7, 800000, aria7, accent=0, ref=(800000, "expected: 800,000")),
              bars(rows7, 800000, aria7, accent=0, wide=False, ref=(800000, "expected: 800,000")),
              "One run of `StateUpdates` on the test Mac. Three runs of `value = value + 1`: 108,404 to 189,265. The Java twin with `set(get() + 1)`: 121,467 to 165,535.")

# ------------------------------------------------------------------ the record
L = {
 "id": "co-08",
 "format": 2,
 "title": "StateFlow, SharedFlow and hot streams",
 "minutes": 75,
 "goal": "By the end, you can select `StateFlow` for state and `SharedFlow` for events, and give a `SharedFlow` the buffer that it needs. You can share one cold flow with `stateIn`, and change a `MutableStateFlow` in one step.",
 "before": [
  {"id": "co-07", "idea": "A flow from `flow { }` is cold: its body runs from the top for each collector."},
  {"id": "co-03", "idea": "A scope is the owner of its coroutines, and they end when the scope ends."},
  {"id": "conc-08", "idea": "Compare-and-set writes a value only if no other thread changed it."}
 ],
 "warmup": {
  "q": "A board is `MutableStateFlow(Menu(\"tomato\"))`, and `Menu` is a data class. One collector needs 100 ms for each menu. The cook sets leek, pea and onion in less than 1 ms, and 150 ms later onion again. Which soups does the collector print?",
  "options": ["tomato, leek, pea, onion, onion", "tomato, leek, pea, onion", "tomato, onion", "onion"],
  "answer": 2,
  "why": "On the test Mac, `StateFlowConflation` printed tomato and onion, the same in three runs. A `StateFlow` holds one value. The collector was busy with tomato when the three changes came, so it got only the last one. The second onion is equal to the value of now, so the flow did not change."
 },
 "sections": [
  {"h": "A `StateFlow` has a value at each point in time, and a new collector gets it first", "body": S0, "figure": FIG0,
   "refs": [{"title": "StateFlow (kotlinx.coroutines API)", "url": f"{API}/-state-flow/", "kind": "read"}],
   "try": {"title": "Start two collectors after the changes", "minutes": 3,
    "steps": ["Read `CurrentValue.kt`, and write the `gets` lines that you expect.",
              "Run the command of the box from the `labs` folder.",
              "Run the Java twin, a Reactor sink that keeps its latest value."],
    "code": demo("CurrentValue"),
    "expect": "The hall gets `pea` and then `onion`. The kitchen gets `onion`. No collector gets `tomato` or `leek`, and the line `collect returned` does not print. The Java twin prints the same three `gets` lines. A sink has no `.value`, so the twin prints the number of subscribers only."}},
  {"h": "A slow collector of a `StateFlow` gets the newest value, and an equal value changes nothing", "body": S1, "figure": FIG1,
   "refs": [{"title": "MutableStateFlow (kotlinx.coroutines API)", "url": f"{API}/-mutable-state-flow/", "kind": "read"}],
   "try": {"title": "See the board skip two soups", "minutes": 3,
    "steps": ["Read `StateFlowConflation.kt`, and write the soups that you expect on the board.",
              "Run the command of the box from the `labs` folder.",
              "Add `-Pargs=class` to the command, and write the number of `onion` lines that you expect. Then run it.",
              "Run the Java twin with no argument and with `-Pargs=class`."],
    "code": demo("StateFlowConflation"),
    "expect": "With no argument, the board shows tomato and then onion, and the second onion prints no line. With `class`, the board shows onion two times, because a plain class has no `equals`. The Java twin needs `distinctUntilChanged` and `onBackpressureLatest` for the same result, and it printed the same soups in the two modes."}},
  {"h": "A `SharedFlow` gives each value to the listeners of that time", "body": S2, "figure": FIG2,
   "refs": [{"title": "SharedFlow (kotlinx.coroutines API)", "url": f"{API}/-shared-flow/", "kind": "read"}],
   "try": {"title": "Ring a bell for a late listener", "minutes": 3,
    "steps": ["Read `LateListener.kt`, and write the list of each listener that you expect.",
              "Run the command of the box from the `labs` folder.",
              "Add `-Pargs=replay` to the command, and write the two lists that you expect. Then run it.",
              "Run the Java twin with no argument and with `-Pargs=replay`."],
    "code": demo("LateListener"),
    "expect": "With no argument, the lists are `[e1, e2, e3]` and `[e3]`. With `replay`, they are `[e0, e1, e2, e3]` and `[e2, e3]`. The Java twin printed the same lists. One line is different: the multicast sink returned `FAIL_ZERO_SUBSCRIBER` for ring `e0`, and the Kotlin flow returned `true`."}},
  {"h": "The buffer of a `SharedFlow` sets which values `tryEmit` takes", "body": S3, "figure": FIG3,
   "refs": [{"title": "MutableSharedFlow (kotlinx.coroutines API)", "url": f"{API}/-mutable-shared-flow/", "kind": "read"}],
   "try": {"title": "Find the rings that the log gets", "minutes": 4,
    "steps": ["Read `SharedFlowEvents.kt`, and write the five results of `tryEmit` for each of the four flows.",
              "Run the command of the box from the `labs` folder.",
              "Add `-Pargs=emit` to the command, and write the time of each `emit` that you expect. Then run it.",
              "Run the Java twin with no argument and with `-Pargs=emit`."],
    "code": demo("SharedFlowEvents"),
    "expect": "The four lines are in the text above: five times `false`, then two rings, then `e4` and `e5`, then all five. With `emit`, no ring is lost, and the calls that wait took 50 to 60 ms on the test Mac.\n\nThe Java twin sends 20 events, because Reactor makes a small buffer larger. With a buffer of 2, the sink took 9 events and returned `FAIL_OVERFLOW` for 11, the same in three runs. With `emit`, a retry after each overflow gave all 20 events, and the sender waited 606 to 648 ms."}},
  {"h": "`stateIn` and `shareIn` run one cold flow one time for all the collectors", "body": S4, "figure": FIG4,
   "refs": [{"title": "stateIn (kotlinx.coroutines API)", "url": f"{API}/state-in.html", "kind": "read"}],
   "try": {"title": "Count the reads of the oven", "minutes": 3,
    "steps": ["Read `ShareOneRun.kt`, and write the number of starts and of reads that you expect for each line.",
              "Run the command of the box from the `labs` folder.",
              "Run the Java twin, a cold `Flux` and `replay(1).refCount()`."],
    "code": demo("ShareOneRun"),
    "expect": "The cold flow starts 3 times and reads the oven 12 times. `stateIn` and `shareIn` start it 1 time, with 4 reads. Only the result of `stateIn` is a `StateFlow`. The Java twin printed 3 starts and 12 reads for the cold `Flux`, and 1 start and 4 reads for `replay(1).refCount()`."}},
  {"h": "`SharingStarted` sets the start and the stop of the shared run", "body": S5, "figure": FIG5,
   "refs": [{"title": "SharingStarted (kotlinx.coroutines API)", "url": f"{API}/-sharing-started/", "kind": "read"}],
   "try": {"title": "Start and stop a shared thermometer", "minutes": 4,
    "steps": ["Read `StateInDemo.kt`, and write the time of `reading started` and of `reading stopped` that you expect.",
              "Run the command of the box from the `labs` folder.",
              "Run it with `-Pargs=eagerly`, and then with `-Pargs=lazily`. Find the line `reading stopped` in each output.",
              "Run it with `-Pargs=soon`, and then with `-Pargs=again`. Write the first value that the screen gets in each run.",
              "Run the Java twin with no argument and with `-Pargs=again`."],
    "code": demo("StateInDemo", kt="StateInDemo"),
    "expect": "With no argument, the reading starts some milliseconds after the screens come, and it stops about 300 ms after they leave. With `eagerly` it starts at once. With `eagerly` and with `lazily`, `reading stopped` is the last line, after `done`. With `soon`, the screen gets 183, and no `reading stopped` line comes before it. With `again`, the screen gets 185 and then 180.\n\nThe Java twin uses `replay(1).refCount(1, Duration.ofMillis(300))`. Its reading stopped 303 to 310 ms after the screens left. With `again`, its screen got 180 first: `refCount` did not keep the last value."}},
  {"h": "The type for callers is `StateFlow`, and the writable flow stays in the class", "body": S6, "figure": FIG6,
   "refs": [{"title": "Explicit backing fields (Kotlin documentation)", "url": "https://kotlinlang.org/docs/properties.html#explicit-backing-fields", "kind": "read"}],
   "try": {"title": "Cast a read-only flow back", "minutes": 3,
    "steps": ["Read `ReadOnlyDemo.kt`, and write the result of the cast that you expect for each class.",
              "Run the command of the box from the `labs` folder.",
              "Remove the `//` in front of `field.status.value = \"SERVED\"`, and run it again. Then put the `//` back.",
              "Run the Java twin, with three types of getter."],
    "code": demo("ReadOnlyDemo"),
    "expect": "The cast works for the explicit backing field, and the value is `CHANGED BY A CALLER`. The cast fails for `asStateFlow()`, and the value stays `COOKING`. The line with no `//` does not compile: `'val' cannot be reassigned`.\n\nIn the Java twin, the cast to `Sinks.Many` worked for the sink as an `Object` and for `asFlux()`. It failed for `asFlux().hide()`."}},
  {"h": "`update` and `compareAndSet` change a value in one step", "body": S7, "figure": FIG7,
   "refs": [{"title": "update (kotlinx.coroutines API)", "url": f"{API}/update.html", "kind": "read"}],
   "try": {"title": "Lose plates with value = value + 1", "minutes": 3,
    "steps": ["Read `StateUpdates.kt`, and write which of the four lines you expect to be wrong.",
              "Run the command of the box from the `labs` folder two times, and compare the numbers.",
              "Run the Java twin, with an `AtomicReference` in the place of the flow."],
    "code": demo("StateUpdates"),
    "expect": "Line 1 is much less than 800,000, and line 3 is more than 100,000. The two numbers change from run to run. Lines 2 and 4 are exact in each run. On the test Mac, the Java twin lost plates in the same way, and its line 3 was 105,352 to 176,175."}}
 ],
 "analogy": "Think of a house at the time of dinner. In the hall is a board with the soup of today. A person who goes past reads the board, and the board has the soup of now. The old soups are not on it. That is a `StateFlow`: one value, for each person who looks.\n\nIn the kitchen is a bell. The cook rings it, and each person in the house hears it. A person who comes through the door later hears nothing. That is a `SharedFlow` with no replay.\n\nThe oven has one thermometer. One helper reads it and writes the temperature on each screen in the house. That is `stateIn`: one run for all the screens.\n\nThe picture has a limit. A bell does not keep a ring for a person in the shower. A `SharedFlow` with a buffer keeps each value until a busy subscriber is ready.",
 "in_your_world": "A `StateFlow` is a usual holder for the state of a screen: a view model has one, and the screen collects it. On a server, a `StateFlow` can hold a configuration or the status of a connection, and each reader gets the value of now. A `SharedFlow` carries events in one process, for example from a service to a log and to a metric. `stateIn` is the usual end of a repository flow that many screens read. All of these are in memory: a value is gone when the process stops.",
 "mistake": "The usual mistake is `MutableSharedFlow()` with the default parameters, and `tryEmit` from a callback. With no subscriber, `tryEmit` returns `true`: `LateListener` printed `true` for ring `e0`. So a test with no subscriber finds no problem. In production a subscriber is there, and `tryEmit` returns `false` for each event. `SharedFlowEvents` printed `false` five times, and its log was empty.\n\nThe stub of the lab has this bug. The repair has two parts: give the flow `extraBufferCapacity`, and check the result of `tryEmit`.",
 "compare": {
  "title": "A dish tracker: Reactor sinks, and StateFlow with SharedFlow",
  "java": {"title": "DishTracker.java", "src": "class DishTracker {\n    private final AtomicReference<DishStatus> current = new AtomicReference<>(DishStatus.WAITING);\n    private final Sinks.Many<DishStatus> status = Sinks.many().replay().latestOrDefault(DishStatus.WAITING);\n    private final Sinks.Many<Transition> transitions = Sinks.many().multicast().onBackpressureBuffer(64, false);\n\n    public DishStatus currentStatus() { return current.get(); }                   // 1. a read with no subscriber\n    public Flux<DishStatus> status() { return status.asFlux().distinctUntilChanged(); }\n    public Flux<Transition> transitions() { return transitions.asFlux(); }\n\n    boolean moveTo(DishStatus next) {\n        DishStatus from = current.get();\n        if (!from.canMoveTo(next) || !current.compareAndSet(from, next)) return false;   // 2. one step\n        synchronized (this) {                                                      // 3. the value and two sinks stay in step\n            status.tryEmitNext(next);\n            transitions.tryEmitNext(new Transition(dish, from, next)).orThrow();\n        }\n        return true;\n    }\n}"},
  "kotlin": {"title": "DishTracker.kt", "src": "class DishTracker(private val dish: String) {\n    val status: StateFlow<DishStatus>                         // 1. .value is a read with no collector\n        field = MutableStateFlow(DishStatus.WAITING)\n    val transitions: SharedFlow<Transition>\n        field = MutableSharedFlow(extraBufferCapacity = 64)\n\n    fun moveTo(next: DishStatus): Boolean {\n        while (true) {\n            val from = status.value\n            if (!from.canMoveTo(next)) return false\n            if (status.compareAndSet(from, next)) {           // 2. one step\n                check(transitions.tryEmit(Transition(dish, from, next)))   // 3. one flow for the events\n                return true\n            }\n        }\n    }\n}"},
  "note": "The Kotlin version has fewer parts, because a `StateFlow` is the holder and the stream. `.value` reads it, `compareAndSet` changes it, and the collectors get the changes. Reactor has no one type for this. The Java version keeps an `AtomicReference` for the value and a sink for the stream, and it must keep the two in step.\n\nThe two libraries refuse a value in different ways. In `SharedFlowEvents`, the Kotlin flow with a buffer of 2 returned `false` for 3 of 5 values. In the Java twin, the sink with a buffer of 2 returned `FAIL_OVERFLOW` for 11 of 20 values. In the two languages, the code must check the result."
 },
 "worked": {
  "title": "Share one oven reading with each phone in the house",
  "steps": [
   {"say": "A family app shows the temperature of the oven on each phone in the house. Each open phone collects `temperatures()`, a cold flow that asks the oven each second. With six phones, the small web server of the oven gets six requests each second. In `ShareOneRun`, three screens on a cold flow made three times the reads.",
    "code": "fun temperatures(): Flow<Int> = flow {\n    while (true) {\n        emit(oven.readCelsius())   // one call to the oven for each collector, each second\n        delay(1.seconds)\n    }\n}\n\n// on the screen of each phone\ntemperatures().collect { show(it) }", "lang": "kotlin",
    "alt_code": "// Java equivalent of the same design: a cold Flux with one subscription for each phone\nFlux<Integer> temperatures() {\n    return Flux.interval(Duration.ZERO, Duration.ofSeconds(1))\n        .concatMap(tick -> oven.readCelsius());   // one call for each subscriber, each second\n}\n\n// on the screen of each phone\ntemperatures().subscribe(this::show);", "alt_lang": "java"},
   {"say": "Select the type first. A phone needs the temperature of now, and a phone that did not get one reading does not need it later. This is state, so the type is `StateFlow`.",
    "code": "", "lang": ""},
   {"say": "Share the upstream in a scope that lives as long as the app, and stop it when no phone looks. A stop timeout of 5 seconds is for a phone that leaves and comes back in less than 5 seconds. In `StateInDemo`, the reading stopped 302 to 311 ms after the exit, with a timeout of 300 ms.",
    "code": "class OvenFeed(oven: SmartOven) : AutoCloseable {\n    private val scope = CoroutineScope(SupervisorJob() + Dispatchers.IO)     // 1. the owner of the shared run\n\n    val celsius: StateFlow<Int?> = flow {\n        while (true) { emit(oven.readCelsius()); delay(1.seconds) }\n    }.stateIn(scope, SharingStarted.WhileSubscribed(5_000), initialValue = null)   // 2. one call for all the phones\n\n    override fun close() = scope.cancel()                                    // 3. the run ends with the app\n}", "lang": "kotlin",
    "alt_code": "class OvenFeed {\n    // 1. and 2.: one shared run; the first subscriber starts it, and it stops 5 s after the last one\n    final Flux<Integer> celsius;\n\n    OvenFeed(SmartOven oven) {\n        this.celsius = Flux.interval(Duration.ZERO, Duration.ofSeconds(1))\n            .concatMap(tick -> oven.readCelsius())\n            .replay(1)\n            .refCount(1, Duration.ofSeconds(5));\n    }\n}", "alt_lang": "java"},
   {"say": "Each phone now collects the shared `StateFlow`. A slow phone gets the newest reading and no queue of old ones. A reading that is equal to the last one does not go to the phones. `StateFlowConflation` showed the two rules.",
    "code": "// on the screen of each phone: no more calls to the oven\novenFeed.celsius.filterNotNull().collect { show(it) }", "lang": "kotlin",
    "alt_code": "// on the screen of each phone: no more calls to the oven\novenFeed.celsius.distinctUntilChanged().onBackpressureLatest().subscribe(this::show);", "alt_lang": "java"},
   {"say": "Why not `SharingStarted.Eagerly`? With `eagerly`, `StateInDemo` started the reading before the first screen came, and stopped it only at the end of the owner scope. The app then asks the oven each second in the night, with no open phone.", "code": "", "lang": ""}
  ]
 },
 "lab": {
  "title": "A dish tracker and a live count of plates",
  "minutes": 15,
  "files": [f"{lab}/main/{P}/DishStatus.kt", f"{lab}/main/{P}/DishTracker.kt", f"{lab}/main/{P}/LiveCount.kt"],
  "run": "./gradlew :coroutines:test --tests 'workbench.coroutines.l08.*'",
  "steps": [
   "Read `DishStatus.kt`, `DishTracker.kt` and `LiveCount.kt`: helpers call `moveTo`, the board reads `status`, and the kitchen log collects `transitions`. Run the tests: on the test Mac, five of seven failed.",
   "Give `transitions` a buffer: `MutableSharedFlow(replay = 0, extraBufferCapacity = 64)`.",
   "Make `moveTo` one step, in a loop: read `status.value`, check `canMoveTo`, call `beforeMove`, then call `status.compareAndSet(from, next)`. After `false`, do the loop again; send the transition only after `true`.",
   "In `LiveCount.kt`, replace `SharingStarted.Eagerly` with `SharingStarted.WhileSubscribed(stopTimeoutMillis = 5_000)`.",
   "Run the tests two times, and write the result of each run."
  ],
  "hints": [
   "In the class, `status` has the type of its field. So `status.compareAndSet(from, next)` and `transitions.tryEmit(...)` compile with no cast.",
   "Check the result of `tryEmit`. With a buffer of 64 it is `true` in these tests, and `check(...)` makes a `false` a failure that you see.",
   "The test of the two helpers holds the two threads in `beforeMove` until the two read `COOKING`. With `compareAndSet`, the second helper gets `false`, reads `SERVED`, and `canMoveTo` returns `false`."
  ],
  "done_when": "All seven tests in `HotFlowsTest` pass in two runs in sequence."
 },
 "drill": {
  "title": "The state of a smoke alarm, from memory",
  "minutes": 4,
  "prompt": "Close this page. Write `class SmokeAlarm`. It has a read-only `state: StateFlow<AlarmState>` that is `QUIET` at first, with a writable flow behind it. `fun trip(): Boolean` moves `QUIET` to `RINGING` in one step, and returns `true` if this call did it. `events: SharedFlow<String>` takes a value from `tryEmit` also when a subscriber is busy.",
  "answer": {"lang": "kotlin", "src": "class SmokeAlarm {\n    val state: StateFlow<AlarmState>\n        field = MutableStateFlow(AlarmState.QUIET)\n\n    val events: SharedFlow<String>\n        field = MutableSharedFlow(extraBufferCapacity = 64)\n\n    fun trip(): Boolean {\n        if (!state.compareAndSet(AlarmState.QUIET, AlarmState.RINGING)) return false\n        check(events.tryEmit(\"alarm rings\"))\n        return true\n    }\n}",
             "alt": {"lang": "java", "title": "Java equivalent", "src": "// Java equivalent: an atomic holder for the state, and a multicast sink with a buffer for the events\nclass SmokeAlarm {\n    private final AtomicReference<AlarmState> state = new AtomicReference<>(AlarmState.QUIET);\n    private final Sinks.Many<String> events = Sinks.many().multicast().onBackpressureBuffer(64, false);\n\n    AlarmState state() { return state.get(); }\n    Flux<String> events() { return events.asFlux().hide(); }\n\n    boolean trip() {\n        if (!state.compareAndSet(AlarmState.QUIET, AlarmState.RINGING)) return false;\n        events.tryEmitNext(\"alarm rings\").orThrow();\n        return true;\n    }\n}"}}
 },
 "recap": [
  "A `StateFlow` is hot: it has a value at each point in time, and a new collector gets that value first. `collect` on it does not return.",
  "A slow collector of a `StateFlow` gets the newest value only, and an equal value changes nothing. Use it for state, and not for events.",
  "A `SharedFlow` gives each value to the subscribers of that time. `replay` keeps the last values for a new subscriber.",
  "A `MutableSharedFlow()` with the default parameters has no buffer, so `tryEmit` returns `false` when a subscriber is there. Add `extraBufferCapacity`, and check the result.",
  "`stateIn` and `shareIn` run one cold flow one time, in a scope that you give. `SharingStarted` sets the start and the stop of that run.",
  "Give callers the type `StateFlow`, and change the value with `update` or `compareAndSet`."
 ],
 "quiz": [
  {"q": "A board is `MutableStateFlow(\"tomato\")`. Code sets `leek` and then `pea`, with no collector. Then a collector starts. Which value does it get first?",
   "options": ["`tomato`, the first value of the flow", "`leek`, the first change", "`pea`, the value at the time of its start", "No value, until the next change"],
   "answer": 2,
   "why": "A `StateFlow` keeps one value and no history, and a new collector gets the value of now first. In `CurrentValue`, the hall got `pea` first, the same in three runs."},
  {"q": "A kitchen log collects `val events = MutableSharedFlow<Transition>()`, and it needs 50 ms for each line. A callback that cannot suspend calls `events.tryEmit(t)` while the log is busy. What occurs?",
   "options": ["`tryEmit` blocks the thread until the log is ready", "`tryEmit` returns `false`, and the transition is lost if the code does not check", "The flow keeps the transition in a queue with no limit", "`tryEmit` throws an `IllegalStateException`"],
   "answer": 1,
   "why": "With the default parameters the flow has no buffer, so `tryEmit` has no place for the value while a subscriber is there. In `SharedFlowEvents`, it returned `false` five times and the log was empty. Add `extraBufferCapacity`, and check the result."},
  {"q": "Each event \"dish served\" must go to the kitchen log and to the sender of thank-you texts. A group of 50 events in one second must lose none. Which type is correct?",
   "options": ["`MutableStateFlow<Served?>(null)`", "A cold `flow { }` that each of the two collects", "`MutableSharedFlow<Served>(extraBufferCapacity = 2, onBufferOverflow = DROP_OLDEST)`", "`MutableSharedFlow<Served>(extraBufferCapacity = 64)` with the default `SUSPEND`"],
   "answer": 3,
   "why": "The events go to two subscribers and none can be lost, so the type is a `SharedFlow` with room for the group. A `StateFlow` skipped two of four values for a slow collector. A cold flow ran one time for each collector. `DROP_OLDEST` with a buffer of 2 dropped three of five rings in `SharedFlowEvents`."},
  {"q": "A screen shows the temperature of the oven from a flow with `stateIn`. A screen that leaves and comes back in 2 seconds must not start the reading again. No code must read the oven after one minute with no screen. Which rule is correct?",
   "options": ["`SharingStarted.Eagerly`", "`SharingStarted.Lazily`", "`SharingStarted.WhileSubscribed(5_000)`", "`SharingStarted.WhileSubscribed()`"],
   "answer": 2,
   "why": "`WhileSubscribed(5_000)` starts with the first subscriber, and it stops 5 seconds after the last one left. In `StateInDemo` with `soon`, a screen that came back in the timeout got the next values, and the reading did not start again. `Eagerly` and `Lazily` read to the end of the owner scope. The documentation gives 0 as the default timeout of `WhileSubscribed()`."},
  {"q": "Three screens each collect the same `val readings = flow { while (true) { emit(readOven()); delay(1_000) } }`. How many times does `readOven()` run each second?",
   "options": ["Three times: a cold flow runs one time for each collector", "One time: the three screens have the same flow object", "One time, for the first screen only; the other two get no value", "It depends on the dispatcher"],
   "answer": 0,
   "why": "The body of a cold flow runs for each collector, also when all of them hold the same `Flow` object. In `ShareOneRun`, three screens on the cold flow read the oven 12 times, and three screens on `stateIn` read it 4 times.",
   "from": "co-07"}
 ],
 "flashcards": [
  {"front": "A new collector starts on a `StateFlow` after three changes. Which value does it get first?", "back": "The value of now. A `StateFlow` keeps one value and no history. In `CurrentValue`, the hall got `pea` first."},
  {"front": "A collector of a `StateFlow` is busy while code sets three new values. What does it get next?", "back": "Only the newest one. The name is conflation: a slow collector does not get the values between."},
  {"front": "What occurs when code sets a `MutableStateFlow` to a value that is equal to its value of now?", "back": "Nothing. The flow compares with `equals`, and no collector gets a value."},
  {"front": "`MutableSharedFlow()` with the default parameters: what does `tryEmit` return when a subscriber is there?", "back": "`false`, also when the subscriber is idle. The flow has no buffer. Add `extraBufferCapacity`, and check the result."},
  {"front": "What is the difference between `replay` and `extraBufferCapacity` of a `MutableSharedFlow`?", "back": "`replay`: the number of last values that a new subscriber gets first. `extraBufferCapacity`: more room for values that a slow subscriber did not take yet."},
  {"front": "What does `SharingStarted.WhileSubscribed(5_000)` do?", "back": "The shared run starts with the first subscriber, and it stops 5 seconds after the last subscriber left."},
  {"front": "How do you add 1 to a `MutableStateFlow<Int>` from many threads?", "back": "`flow.update { it + 1 }`, which is compare-and-set in a loop. `value = value + 1` lost most of 800,000 additions in `StateUpdates`."}
 ],
 "terms": [
  {"term": "Hot flow", "plain": "A flow that holds or sends values with or with no collector."},
  {"term": "StateFlow", "plain": "A hot flow with one value of now. It skips values for a slow collector, and it ignores an equal value."},
  {"term": "SharedFlow", "plain": "A hot flow that gives each value to the subscribers of that time."},
  {"term": "Subscriber", "plain": "A collector of a `SharedFlow` or a `StateFlow`."},
  {"term": "Conflation", "plain": "A slow reader gets the newest value only, and the values between are dropped."},
  {"term": "Replay", "plain": "The last values that a `SharedFlow` keeps and gives to each new subscriber first."},
  {"term": "SharingStarted", "plain": "The rule that tells `stateIn` or `shareIn` when to start and when to stop the shared run."},
  {"term": "Explicit backing field", "plain": "A Kotlin property whose field has a more specific type than the property."}
 ],
 "explain_back": {
  "prompt": "A friend keeps each step of a dish in a `MutableStateFlow<Transition?>`, and the kitchen log collects it. On busy evenings the log has fewer lines than steps. Explain the cause, and say what you use in its place.",
  "answer": "A `StateFlow` holds one value, so it is made to drop history. The log is busy with one transition, two more come, and the log gets only the newest one. `StateFlowConflation` showed this: the board skipped leek and pea. A `StateFlow` also ignores a value that is equal to the value of now. That is correct for state such as the status of now. A transition is an event, and each one must arrive.\n\nI use a `MutableSharedFlow` with no replay and an `extraBufferCapacity` that is large enough for a busy evening. I keep the default `SUSPEND`, and I check the result of `tryEmit`, so a full buffer is an error that I see. All of this is in memory, so a transition that must stay after a restart also goes to a file or a database."
 },
 "deeper": {
  "minutes": 8,
  "body": "The facts of this box are from the documentation. No demo of the lab runs them.\n\n`WhileSubscribed` has a second parameter, `replayExpirationMillis`. The [documentation](" + API + "/-sharing-started/-companion/-while-subscribed.html) says that it sets the time between the stop of the shared run and the reset of the kept value. The default is `Long.MAX_VALUE`: the value stays. With 0, a `StateFlow` from `stateIn` goes back to its `initialValue` at the stop. Use 0 when an old value is worse than no value. The same page gives 0 as the default of `stopTimeoutMillis`.\n\nA `MutableSharedFlow` and a `MutableStateFlow` have a `subscriptionCount`, which is a `StateFlow<Int>`. `CurrentValue` printed it: 0 and then 2. Code can collect it to open a slow device for the first subscriber and to close it after the last one.\n\nThe two hot flows give no value to a time with no subscriber, apart from the replay. If one consumer must get each event, also the events from before its start, a `Channel` is the type. The lesson on channels has it. If an event must stay after a restart, write it to a file or a database."
 },
 "sources": [
  {"title": "StateFlow (kotlinx.coroutines API)", "url": f"{API}/-state-flow/"},
  {"title": "SharedFlow (kotlinx.coroutines API)", "url": f"{API}/-shared-flow/"},
  {"title": "stateIn (kotlinx.coroutines API)", "url": f"{API}/state-in.html"},
  {"title": "SharingStarted.WhileSubscribed (kotlinx.coroutines API)", "url": f"{API}/-sharing-started/-companion/-while-subscribed.html"},
  {"title": "What's new in Kotlin 2.4.0", "url": "https://kotlinlang.org/docs/whatsnew24.html"}
 ]
}
# the stage: the lesson in eight steps, at the top of the page (brief/gen/co08_stage.py)
from co08_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/co-08.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
