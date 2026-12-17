"""Lesson pat-08, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/pat08.py

Each output and each compiler message in this lesson comes from a run or a compile of a lab demo on the test Mac
(Apple M2 Max, 12 cores, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21, Gradle with --offline). The runs are listed in
brief/retrofit/pat-08.md. The isometric scene is in brief/gen/iso/pat-08.js.
"""
import json, pathlib, re, sys, textwrap
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, figure, iso

UNIT = "l08"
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
def grid(label, cols, rows, wide, left=190):
    """The same rows for each column. rows: (name, [(text, hue) or None, ...]). A text can be (wide, phone)."""
    n, pick = len(cols), (lambda t: t if isinstance(t, str) else t[0 if wide else 1])
    if wide:
        s, w = Svg(700, 34 + len(rows) * 42, label), (690 - left - 12 * (n - 1)) / n
        for c, name in enumerate(cols):
            s.text(left + c * (w + 12) + w / 2, 18, pick(name), "lbl")
        for r, (name, cells) in enumerate(rows):
            y = 30 + r * 42
            s.text(10, y + 21, pick(name), "lbl", "start")
            for c, cell in enumerate(cells):
                if cell:
                    s.card(left + c * (w + 12), y, w, 32, pick(cell[0]), cell[1])
        return s.svg()
    s, w = Svg(340, 26 + len(rows) * 62, label), (320 - 8 * (n - 1)) / n
    for c, name in enumerate(cols):
        s.text(10 + c * (w + 8) + w / 2, 16, pick(name), "lbl sm")
    for r, (name, cells) in enumerate(rows):
        y = 26 + r * 62
        s.text(170, y + 14, pick(name), "cap sm")
        for c, cell in enumerate(cells):
            if cell:
                s.card(10 + c * (w + 8), y + 22, w, 30, pick(cell[0]), cell[1], "lbl sm")
    return s.svg()
def flow(label, steps, wide):
    """A path with steps in order. steps: (text, sub, hue), each text can be (wide, phone)."""
    n, pick = len(steps), (lambda t: t if isinstance(t, str) else t[0 if wide else 1])
    if wide:
        s, w = Svg(700, 72, label), (680 - 34 * (n - 1)) / n
        for i, (t, sub, hue) in enumerate(steps):
            x = 10 + i * (w + 34)
            s.card(x, 8, w, 56, pick(t), hue, sub=pick(sub))
            if i:
                s.line(x - 30, 36, x - 6, 36, "ln", True)
        return s.svg()
    s = Svg(340, n * 78 - 14, label)
    for i, (t, sub, hue) in enumerate(steps):
        y = 4 + i * 78
        s.card(10, y, 320, 52, pick(t), hue, sub=pick(sub))
        if i:
            s.line(170, y - 22, 170, y - 5, "ln", True)
    return s.svg()
def gridfig(title, lead, label, cols, rows, caption, left=190):
    return figure(title, lead, grid(label, cols, rows, True, left), grid(label, cols, rows, False), caption)
def save(L, video_min=0.0):
    """Write the record, and print the time estimate: read time, boxes, task, questions, drill, video."""
    words = [len(re.sub(r"```.*?```", " ", s["body"], flags=re.S).split()) for s in L["sections"]]
    m = sum(words) / 130 + sum(s["try"]["minutes"] for s in L["sections"] if "try" in s) + 3 * len(L["lab"]["steps"]) + 5 + L["drill"]["minutes"] + video_min
    out = ROOT / f"content/lessons/{L['id']}.json"
    out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
    print(out, words, f"estimate {m:.0f} min, record says {L['minutes']}")

def two(label, height, wide, draw):
    """Two equal panels: side by side on a wide page, one above the other on a phone. draw(s, side, x, y, w)."""
    if wide:
        s = Svg(700, height, label)
        draw(s, 0, 10, 4, 325), draw(s, 1, 365, 4, 325)
    else:
        s = Svg(340, 2 * height + 14, label)
        draw(s, 0, 10, 4, 320), draw(s, 1, 10, height + 18, 320)
    return s.svg()

# ------------------------------------------------------------------ part 1 (the video is at this index)
S0 = """Let the order desk say "an order came in" one time, and let each interested part listen. The desk then does not know who they are. This plan is Observer.

Three parts of the shop want to hear about an order. The stock view shows what is on the shelves. The sales chart counts. The email goes to the customer.

If `place` calls the three by name, two things go wrong. A chart that fails stops the order. And a fourth part is one more change in `place`.

Think of a list at the door of the shop: "ring me when the bread is here". The shop rings each name on the list. A name can come and go, and the shop changes nothing.

The object with the list is the subject. Each name is a listener. Here the subject is a small event bus:

""" + pair(jv("EventBusDemo", "void publish(E event)", "a listener failed") + "\n        }\n    }\n}", kt("EventBusDemo", "fun publish(event: E)", "a listener failed") + "\n        }\n    }\n}") + """

A listener needs no interface of its own. `Consumer<E>` in Java and `(E) -> Unit` in Kotlin say the same: a function that takes an event.

`EventBusDemo` has three listeners, and the second one always throws an exception. On """ + MACHINE + """, it printed:

```text
stock view got   Ordered[customer=Ana, item=rye bread]
  (a listener failed: the sales chart is down)
email sender got Ordered[customer=Ana, item=rye bread]
```

Look at the `try` around each call. It is in the loop, and not around the loop. Without it, the program printed the first line and then stopped with `IllegalStateException: the sales chart is down`. The email got nothing, and in a shop the order fails too.

So the first rule is: no listener can stop the others.

The name of an event is in the past: `Ordered`. It says what happened, and it does not say what to do. Part 5 has the other kind, a request.

Next action: run the box below, and then delete the `try`."""
ISO0 = iso("pat-08", "bell")   # the scene is in brief/gen/iso/pat-08.js
FIG0 = figure("The desk rings one bell, and a broken listener stops nobody", "One order goes to three listeners through the event bus.", ISO0["svg"], ISO0["phone"],
              "From `EventBusDemo` and its Kotlin twin on the test Mac. The desk does not know the listeners, and the bus calls them in the order of its list.", legend=ISO0["legend"])

# ------------------------------------------------------------------ part 2
S1 = """Give each listener a way to leave, and use it. A listener that stays in the list keeps its owner in memory and runs for each event.

The website of the shop makes one object for each visit. The object subscribes to the bus, because the page shows new orders. Then the customer closes the page. Does the object go away?

No. The bus has the listener in its list, and the listener uses a field of the object. So the garbage collector cannot free it. This is a lapsed listener.

`LapsedDemo` makes 1,000 visits, and each has 100 kB of page data. Then one order comes in. On the test Mac, three runs in each language gave the same calls, and 101 or 102 MB:

```text
nobody leaves: one order makes 1000 calls, and the visits hold 101 MB
each one leaves: one order makes 0 calls, and the visits hold 0 MB
```

The repair is in `subscribe`. It returns a handle, and `close()` on the handle removes the listener:

""" + pair(jv("LapsedDemo", "AutoCloseable subscribe", "return () ->") + "\n}", kt("LapsedDemo", "fun subscribe", "return AutoCloseable") + "\n}") + """

The owner keeps the handle, and closes it when its own life ends.

A listener can also leave while the bus calls it. Ana wants to hear only about the first rye bread. Her listener runs and then closes its own handle, and the loop of `publish` is not at its end. With `CopyOnWriteArrayList`, this works, because the loop reads a copy of the list from its start. With `ArrayList`, the demo stopped with a `ConcurrentModificationException`.

Each `subscribe` makes a new copy of the list. That is slow for a list that changes all the time. For listeners it is a good choice: they come and go rarely, and the events come all day.

Next action: run the box below, and then change the type of the list."""
L1 = ("The bus after 1,000 visits. Left, nobody left: the bus points at visit 1, visit 2, and so on to visit 1,000. One order makes 1,000 calls, and 101 MB stay in memory. Right, each visit left: the bus has an empty list. One order makes 0 calls, and the memory is free.")
def draw1(s, side, x, y, w):
    s.text(x + w / 2, y + 14, ["Nobody leaves", "Each visit closes its handle"][side], "lbl")
    s.card(x + w / 2 - 115, y + 26, 230, 46, "The bus", "butter", sub=["a list with 1,000 listeners", "an empty list"][side])
    c = (w - 16) / 3
    for i, n in enumerate(("Visit 1", "...", "Visit 1000")):
        if side == 0:
            s.line(x + w / 2 + (i - 1) * 60, y + 77, x + c / 2 + i * (c + 8), y + 105, "ln", True)
        s.card(x + i * (c + 8), y + 111, c, 32, n, ["sky", "stone"][side])
    s.card(x + w / 2 - 120, y + 157, 240, 46, ["1,000 calls for one order", "0 calls for one order"][side], ["acc", "mint"][side], sub=["101 MB stay in memory", "the memory is free"][side])
FIG1 = figure("1,000 closed pages still hear each order if nobody leaves", "The event bus after 1,000 visits to the website.",
              two(L1, 212, True, draw1), two(L1, 212, False, draw1), "From `LapsedDemo` on the test Mac. The memory is measured after a garbage collection. Your number can be different.")

# ------------------------------------------------------------------ part 3
S2 = """Keep a listener short. It runs on the thread that publishes, so the order waits for it.

`publish` is a normal loop with normal method calls. There is no second thread in it. So the order desk calls the stock view, waits, calls the chart, waits, and then calls the email.

The mail server needs 300 ms. `SlowListenerDemo` measures one order in three ways. On the test Mac, one of three runs printed:

```text
a fast listener                  0.01 ms for one order
the email as a listener        302.18 ms for one order
the email on its own thread      0.12 ms for one order
```

With the email as a listener, the six runs gave 302 to 310 ms. The customer waits for an email that is not important at that moment. Two emails of this kind gave 620 ms, because the times add up.

The third line gives the slow work to an executor:

""" + pair("handOff.subscribe(item -> mailer.submit(() -> mail(item)));", "handOff.subscribe { item -> mailer.submit { mail(item) } }") + """

The listener now only puts a task in and returns. This has a price, and you must know it:

- An exception in the task does not come to the `try` of the bus. It goes into the `Future` of `submit`, and nobody reads that.
- The order of two emails is not sure, because they can run at the same time.
- If the program stops, the tasks that wait are lost.

So which work can be a listener? Work that is quick, and that you can lose: a number on a screen, a point on a chart. An email to a customer and bread for the bakery are different. Part 6 shows a good place for them.

Next action: run the box below, and then add a second email."""
R2 = [("A fast listener", 0.01, "0.01 ms", "mint"), ("The email as a listener", 302, "302 ms", "sky"), ("The email on its own thread", 0.12, "0.12 ms", "mint")]
L2 = "Time for one order on the test Mac: 0.01 ms with a fast listener, 302 ms with the email as a listener, and 0.12 ms with the email on its own thread."
FIG2 = figure("The order waits 300 ms for an email that is a listener", "Time of one publish on the thread of the order desk.", bars(R2, 302, L2, accent=1), bars(R2, 302, L2, accent=1, wide=False),
              "One run of `SlowListenerDemo` on the test Mac (Apple M2 Max). The mail server is a sleep of 300 ms. Your numbers can be different.")

# ------------------------------------------------------------------ part 4
S3 = """In Kotlin, put events into a `SharedFlow` and the current value into a `StateFlow`. Do not change the two, because a `StateFlow` drops equal values.

These two flows are subjects with the list already in them. You do not write `subscribe` or a `try` for each listener. A collector leaves when its coroutine is cancelled.

A small board near the counter shows the last sale. Somebody sells a rye bread, then one more rye bread, and then jam. Who looks at the board now and then needs only the last value. But the baker must know each sale.

`StateVsShared` sends the same three sales to the two flows:

```text
StateFlow collector saw:  [nothing yet, rye bread, jam]
SharedFlow collector saw: [rye bread, rye bread, jam]
```

The second rye bread is not in the first line. A `StateFlow` compares the new value with the old one, and for an equal value it does nothing. Its documentation also says that "a slow collector skips fast updates". In a test with five quick values and a slow collector, the collector saw only 0, 3 and 5.

For a board, this is correct. For the baker, it is one bread too few, and no error message tells you.

The Java library has no `StateFlow`. `StateVsSharedJava` has a small class with one line that does the same, and the JDK class `SubmissionPublisher` for the events:

""" + pair(jv("StateVsSharedJava", "synchronized void set", "observers.forEach") + "\n}", "state.value = update      // drops an equal value\nevents.emit(update)        // gives each value to each collector") + """

A `SharedFlow` with no replay has one more rule. A collector that starts late gets only new events. In a test, it started after two events and saw only the third.

In the flow track, the lesson on hot flows has more about buffers and replay.

Next action: run the box below, and then put the events into a `StateFlow`."""
L3 = ("Three sales in two flows: rye bread, rye bread, jam. Left, the StateFlow gives rye bread, drops the second rye bread because it is equal, and gives jam. Right, the SharedFlow gives all three.")
def draw3(s, side, x, y, w):
    s.text(x + w / 2, y + 14, ["StateFlow: the last value", "SharedFlow: each event"][side], "lbl")
    c = (w - 44) / 2
    s.text(x + c / 2, y + 38, "sale", "cap"), s.text(x + w - c / 2, y + 38, "the collector gets", "cap")
    for i, n in enumerate(("Rye bread", "Rye bread", "Jam")):
        yy, drop = y + 48 + i * 44, side == 0 and i == 1
        s.card(x, yy, c, 32, n, "peach")
        s.line(x + c + 6, yy + 16, x + c + 38, yy + 16, "ln-b" if drop else "ln", not drop)
        s.card(x + w - c, yy, c, 32, "Dropped: equal" if drop else n, "acc" if drop else "mint")
FIG3 = figure("A StateFlow drops the second rye bread, because it is equal to the first", "The same three sales, sent into the two kinds of flow.",
              two(L3, 178, True, draw3), two(L3, 178, False, draw3), "From `StateVsShared` on the test Mac. The collector of the StateFlow also got the start value, `nothing yet`.")

# ------------------------------------------------------------------ part 5
S4 = """Make a request into an object, and put it into the history only after it worked. This plan is Command.

The shop has paper slips: "put 12 rye breads on the shelf", "sell 5". A slip is a request on paper. You can keep it, give it to a colleague, do it later, or undo it.

In code, a slip is a record with its data. Each type knows how to do its work and how to undo it:

""" + pair(jv("UndoDemo", "record Sell(int units)", "public void undo") + "\n}", kt("UndoDemo", "data class Sell", "override fun undo") + "\n}") + """

A history with the last commands gives you undo. `UndoDemo` puts 12 on the shelf, sells 5, and then tries to sell 40:

```text
rejected: not enough on the shelf
units 7, history [Sell[units=5], Restock[units=12]]
after one undo: units 12, history [Restock[units=12]]
```

The order of two lines in `run` is the important part:

""" + pair(jv("UndoDemo", "void run(Command c", "history.push") + "\n}", kt("UndoDemo", "fun run(c: StockCommand", "history.addFirst") + "\n}") + """

Change the two lines, and the rejected sale of 40 is in the history. One undo then puts back 40 breads that nobody took. The demo printed `after one undo: units 47`. There was no error message.

`Sell` has one more detail. It checks first, and only then it changes the shelf. So a command that fails changes nothing.

An event and a command are similar objects with different directions. An event says "this happened", and many can listen. A command says "do this", and one receiver does it.

Do you always need a class? No. `Runnable` and `() -> Unit` are commands too, for example when you give a task to an executor. Write a record when you need to read it in a log, save it, compare it or undo it.

Next action: run the box below, and then change the two lines."""
L4 = ("The history after a rejected sale of 40. Left, the command goes into the history after it worked: the history has sell 5 and restock 12, and one undo gives 12 units. Right, the command goes into the history first: sell 40 is on top, and one undo gives 47 units.")
def draw4(s, side, x, y, w):
    s.text(x + w / 2, y + 14, ["Do it, and then record it", "Record it, and then do it"][side], "lbl")
    s.text(x + w / 2, y + 36, "the history, the last one on top", "cap")
    rows = [None, "Sell 5", "Restock 12"] if side == 0 else ["Sell 40, rejected", "Sell 5", "Restock 12"]
    for i, n in enumerate(rows):
        if n:
            s.card(x + w / 2 - 110, y + 46 + i * 40, 220, 32, n, "lilac")
        else:
            s.text(x + w / 2, y + 67, "Sell 40 is not here", "cap")
    s.line(x + w / 2, y + 162, x + w / 2, y + 188, "ln", True)
    s.text(x + w / 2 + 12, y + 180, "one undo", "cap", "start")
    s.card(x + w / 2 - 110, y + 194, 220, 34, ["12 on the shelf", "47 on the shelf"][side], ["mint", "acc"][side])
FIG4 = figure("A command that failed must not be in the history", "The history after the shop tried to sell 40 of the 7 rye breads.",
              two(L4, 236, True, draw4), two(L4, 236, False, draw4), "From `UndoDemo` and its Kotlin twin on the test Mac, with the two orders of the lines in `run`.")

# ------------------------------------------------------------------ part 6
S5 = """If a command must not be lost, save it together with the order, and let a job send it later. Then the receiver must know a second copy.

A listener and a history live in memory. If the program stops, they are gone. For the sales chart, that is not important. But the bakery must bake 2 rye breads for order 7781, also after a crash.

So the shop writes a slip for the bakery into a table of its database. It does this in the same transaction as the order: the two are saved, or none of them is. A job then reads the table, sends each slip, and marks it as sent. This plan has the name transactional outbox.

`SlipDemo` stops the job at the worst moment, after it sent the slip and before it made the mark:

```text
the bakery bakes each slip
  bakery: bake 2 for order 7781
  the job stopped before the mark
  bakery: bake 2 for order 7781
  loaves: 4
```

The job starts again, finds no mark, and sends again. The bakery bakes 4 breads for an order of 2. This is at-least-once delivery.

Can the job make the mark first? Then a crash loses the slip. With this order, the demo printed `loaves: 0`. No order of the two steps is good alone.

The repair is at the receiver. The bakery keeps the numbers of the orders that are done:

""" + pair(jv("SlipDemo", "if (checks && !done.add", "return;") + "\n}", kt("SlipDemo", "if (checks && !done.add", "return") + "\n}") + """

Now the demo printed `order 7781 is done, skip it` and `loaves: 2`. The command is safe to repeat.

And how do you undo a command that left the program? You cannot take it from a history. If the bread is already at the customer, the shop sends a new command: "collect the parcel of order 7781". A new command that reverses an old one is a compensation. It can fail too, so save it in the same way.

Next action: run the box below, and then make the mark first."""
L5 = ("A sequence with three parties: the table of slips, the job, and the bakery. 1: the job reads slip 7781. 2: the job sends bake 2 to the bakery. The job stops before it makes the mark, and starts again. 3: the job reads slip 7781 again. 4: the job sends bake 2 again. The bakery sees that order 7781 is done and skips it.")
def seq6(wide):
    W = 700 if wide else 340
    s = Svg(W, 272, L5)
    cx, w, c, m = (W * (0.17 if wide else 0.16), W / 2, W * (0.83 if wide else 0.84)), (150 if wide else 92), "lbl" if wide else "lbl sm", "cap" if wide else "cap sm"
    for x, n, hue in zip(cx, ("The table", "The job", "The bakery"), ("lilac", "sky", "mint")):
        s.line(x, 38, x, 228, "ln-b")
        s.card(x - w / 2, 4, w, 32, n, hue, c)
    def msg(y, a, b, t, reply=False):
        d = 6 if cx[b] > cx[a] else -6
        s.line(cx[a] + d, y, cx[b] - d, y, "ln-r" if reply else "ln", True)
        s.text((cx[a] + cx[b]) / 2, y - 6, t, m)
    msg(64, 0, 1, "1  slip 7781"), msg(90, 1, 2, "2  bake 2")
    s.card(W / 2 - 115, 104, 230, 30, "a crash before the mark", "stone", m)
    msg(164, 0, 1, "3  slip 7781"), msg(190, 1, 2, "4  bake 2")
    s.card(W / 2 - 145, 234, 290, 32, "7781 is done: skip it", "acc", c)
    return s.svg()
FIG5 = figure("The slip comes two times, so the bakery checks the number", "The job stops after it sent the slip, and before it marked the slip as sent.", seq6(True), seq6(False),
              "From `SlipDemo` and its Kotlin twin on the test Mac. Without the check, the bakery baked 4 breads for an order of 2.")

# ------------------------------------------------------------------ the record
DJ = """final class EventBus<E> {
    private final List<Consumer<? super E>> listeners = new CopyOnWriteArrayList<>();   // a listener can leave in the loop

    AutoCloseable subscribe(Consumer<? super E> listener) {
        listeners.add(listener);
        return () -> listeners.remove(listener);              // the way to leave
    }

    void publish(E event) {
        for (Consumer<? super E> l : listeners) {
            try {
                l.accept(event);
            } catch (RuntimeException e) {
                System.out.println("a listener failed: " + e.getMessage());   // the next one still runs
            }
        }
    }
}"""
DK = """class EventBus<E> {
    private val listeners = CopyOnWriteArrayList<(E) -> Unit>()   // a listener can leave in the loop

    fun subscribe(listener: (E) -> Unit): AutoCloseable {
        listeners += listener
        return AutoCloseable { listeners -= listener }        // the way to leave
    }

    fun publish(event: E) {
        for (l in listeners) {
            try {
                l(event)
            } catch (e: RuntimeException) {
                println("a listener failed: ${e.message}")    // the next one still runs
            }
        }
    }
}"""
from pat08_uml import observer as _observer, command as _command
UML0 = {"title": "The bus holds a list of listeners, and each listener is a function",
        "lead": "The roles of Observer in EventBusDemo, as a UML class diagram.",
        "svg": _observer(True), "phone": _observer(False),
        "caption": "A hollow diamond means: holds. A dashed line with a hollow triangle means: implements. The bus knows only Consumer, so a new listener needs no change in the bus."}

UML4 = {"title": "The log holds the commands, and each command changes the shelf",
        "lead": "The roles of Command in UndoDemo, as a UML class diagram.",
        "svg": _command(True), "phone": _command(False),
        "caption": "A hollow diamond means: holds. A dashed triangle means: implements, and an open arrow means: uses. Each command knows its work and its undo, so the log only keeps the order."}

L = {
 "id": "pat-08", "format": 2,
 "title": "Observer and Command",
 "minutes": 70,
 "goal": "By the end, you can write an event bus that a broken listener cannot stop, and that keeps no old listeners. You can select between a `SharedFlow` and a `StateFlow`. You can also write a command with a correct undo, and send one that survives a crash.",
 "before": [{"id": "conc-09", "idea": "`CopyOnWriteArrayList` makes a new copy for each change, so a loop reads a fixed list."},
            {"id": "flow-07", "idea": "A `StateFlow` has one current value. A `SharedFlow` gives each value to each collector."},
            {"id": "pat-07", "idea": "A lambda can be the part of the work that the caller decides."}],
 "warmup": {
  "q": "A Kotlin program sends each order through a `MutableStateFlow`. Ana orders a rye bread, and later she orders one more. The two events are equal. How many of them does the baker see?",
  "options": ["Two", "One", "None", "It depends on the thread of the baker"],
  "answer": 1,
  "why": "A `StateFlow` compares the new value with the old one, and it does nothing for an equal value. In `StateVsShared`, the second rye bread did not come to the collector. For events, where each one counts, use a `SharedFlow`. Part 4 shows the two."
 },
 "sections": [
  {"h": "Ring one bell, and let the others listen", "body": S0, "uml": UML0, "figure": FIG0,
   "try": {"title": "Delete the safety net", "minutes": 5,
    "steps": ["Write the five lines that you expect. Then run the command of the box.",
              "Delete the `try` and the `catch` in `publish`, and keep the call of the listener. Write what you expect, and run.",
              "Undo the change."],
    "code": demo("EventBusDemo", "EventBusDemo"),
    "expect": "First: three lines for Ana, and two lines for Ben, because the email left the list. Without the `try`, there is one line for the stock view, and then `IllegalStateException: the sales chart is down`. The email gets nothing."}},
  {"h": "A listener that never leaves is a memory leak", "body": S1, "figure": FIG1,
   "refs": [{"title": "CopyOnWriteArrayList (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/concurrent/CopyOnWriteArrayList.html", "kind": "docs"}],
   "try": {"title": "Leave in the middle of the loop", "minutes": 4,
    "steps": ["Run the command of the box, and compare the first two lines.",
              "Change the list to an `ArrayList`. In Java, write `new java.util.ArrayList<>()`. In Kotlin, write `ArrayList()`.",
              "Run, and read the last lines. Then undo the change."],
    "code": demo("LapsedDemo", "LapsedDemo"),
    "expect": "1,000 calls and about 101 MB, and then 0 calls and 0 MB. With an `ArrayList`, the listener of Ana prints its line and leaves. Then the loop stops with a `ConcurrentModificationException`, and the stock view gets nothing."}},
  {"h": "The order waits for each listener", "body": S2, "figure": FIG2,
   "try": {"title": "Add a second email", "minutes": 4,
    "steps": ["Run the command of the box, and read the three times.",
              "Write the line `slow.subscribe(...)` one more time. Write the time that you expect, and run.",
              "Undo the change."],
    "code": demo("SlowListenerDemo", "SlowListenerDemo"),
    "expect": "About 0.01 ms, 302 to 310 ms, and 0.1 to 0.2 ms on the test Mac. With two emails, the second line is about 620 ms. The other two lines do not change much."}},
  {"h": "Events in a SharedFlow, the last value in a StateFlow", "body": S3, "figure": FIG3,
   "refs": [{"title": "StateFlow (kotlinx.coroutines API)", "url": "https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-core/kotlinx.coroutines.flow/-state-flow/", "kind": "docs"},
            {"title": "SubmissionPublisher (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/concurrent/SubmissionPublisher.html", "kind": "docs"}],
   "try": {"title": "Lose a sale", "minutes": 5,
    "steps": ["Write the two lines that you expect for the three sales. Then run the command of the box.",
              "In Kotlin, change `MutableSharedFlow<String>()` to `MutableStateFlow(\"nothing yet\")`. In Java, delete the line with `Objects.equals`.",
              "Write the line that changes, and run. Then undo the change."],
    "code": {**demo("StateVsSharedJava", "StateVsShared", first="kotlin")},
    "expect": "First: `[nothing yet, rye bread, jam]` and `[rye bread, rye bread, jam]`. After the change in Kotlin, the events are `[nothing yet, rye bread, jam]`: one sale is gone, and one that never happened is there. After the change in Java, the state is `[nothing yet, rye bread, rye bread, jam]`."}},
  {"h": "Record a command after it worked", "body": S4, "uml": UML4, "figure": FIG4,
   "try": {"title": "Undo a sale that never happened", "minutes": 4,
    "steps": ["Run the command of the box, and read the three lines.",
              "In `CommandLog.run`, put the line of the history first. Write the units after one undo, and run.",
              "Undo the change."],
    "code": demo("UndoDemo", "UndoDemo"),
    "expect": "First: `units 7`, and `after one undo: units 12`. After the change, the history starts with the sale of 40, and the last line says `units 47`."}},
  {"h": "A command that leaves the program can come two times", "body": S5, "figure": FIG5,
   "refs": [{"title": "Pattern: Transactional outbox (microservices.io)", "url": "https://microservices.io/patterns/data/transactional-outbox.html", "kind": "docs"}],
   "try": {"title": "Make the mark first", "minutes": 4,
    "steps": ["Run the command of the box, and compare the two numbers of loaves.",
              "In `job`, change the places of the line \"1. send\" and the line \"2. mark\". The line of the crash stays between them.",
              "Write the number of loaves that you expect, and run. Then undo the change."],
    "code": demo("SlipDemo", "SlipDemo"),
    "expect": "First: `loaves: 4` without the check, and `loaves: 2` with it. With the mark first, the two lines say `loaves: 0`: the slip has a mark, and nobody sent it."}}
 ],
 "analogy": "Picture a shop with a bell on the counter. An order comes in, and the clerk rings it one time. The person at the shelves hears it. The person who writes the emails hears it. Somebody who does not work today hears nothing, and the clerk does not know it. The bell is the event bus, and that is Observer.\n\nNext to the bell is a metal pin with paper slips. Each slip says what to do: \"sell 5\", \"put 12 on the shelf\". A slip goes on the pin only after the work is done. To undo, take the top slip and do the opposite. That is Command.\n\nThe picture breaks in one place. A real bell does not wait. The clerk rings and goes on. A bus calls one listener after the other, and the clerk waits for the slowest of them.",
 "in_your_world": "Search your code for a call of `addListener`, `subscribe` or `on...` where nobody keeps the result. Ask who removes that listener, and when. In a screen or a page that opens and closes, the answer is frequently \"nobody\".\n\nThen look at what your listeners do. If one calls a mail server or a different service, measure the time of the method that publishes. If the result of that call must not be lost, it is not a listener. It is a command that you save.",
 "mistake": "The usual mistake is an important step as a listener: the email with the receipt, the order to the warehouse. It works in each test, because the program does not stop in a test.\n\nAsk one question for each listener: what happens if the program stops one moment after the order is saved? If the answer is \"a point is missing on a chart\", keep the listener. If the answer is \"the customer gets no bread\", save a slip in the same transaction.",
 "compare": {
  "title": "One worker for a queue of commands",
  "java": {"title": "StockWorkerDemo.java", "src": jv("StockWorkerDemo", "private final BlockingQueue", "private final Map") + "\n\n" + jv("StockWorkerDemo", "@Override public void run()", "Thread.currentThread().interrupt()") + "\n    }\n}"},
  "kotlin": {"title": "StockWorkerDemo.kt", "src": kt("StockWorkerDemo", "private val queue", "private val shelves") + "\n\nfun stop() = queue.close()                                    // a channel has an end\n\n" + kt("StockWorkerDemo", "suspend fun run()", "println(\"shelves") + "\n}"},
  "note": "The two demos print `shelves {jam=6, rye bread=7}`. The plan is the same: commands are records, a queue with a limit has them, and one worker does them. Only the worker touches the map, so the map needs no lock.\n\nA Java `BlockingQueue` has no end. So the demo has a command `Stop`, and the worker returns when it gets one. A Kotlin channel has `close()`, and the `for` loop ends after the last command.\n\nWhen the queue is full, `put` blocks the thread and `send` suspends the coroutine. On a virtual thread, as in the Java demo, a blocked `put` does not hold a platform thread."
 },
 "worked": {
  "title": "Take the order desk apart",
  "steps": [
   {"say": "`placeOld` calls each part of the shop by name. Before you read on, say what happens to the bread of Ana when the sales chart fails.",
    "code": jv("DeskSplit", "static void placeOld", "bakery.add") + "\n}", "lang": "java",
    "alt_code": kt("DeskSplit", "private fun placeOld", "bakery +=") + "\n}", "alt_lang": "kotlin"},
   {"say": "The order is in the book, and the bakery hears nothing. Ana sees an error, and she tries again. So ask for each line: is it the order itself, can we lose it, or must it happen? The book is the order. The chart and the stock view can be lost. The bakery must know.",
    "code": "bus.subscribe(DeskSplit::chart);                          // can be lost\nbus.subscribe(o -> System.out.println(\"  stock view: one \" + o.item() + \" less\"));", "lang": "java",
    "alt_code": "bus.subscribe(::chart)                                    // can be lost\nbus.subscribe { println(\"  stock view: one ${it.item} less\") }", "alt_lang": "kotlin"},
   {"say": "The order and the slip for the bakery are saved together. Then the bus tells the others. A job sends the slip later, as in part 6.",
    "code": jv("DeskSplit", "static void placeNew", "bus.publish") + "\n}", "lang": "java",
    "alt_code": kt("DeskSplit", "private fun placeNew", "bus.publish") + "\n}", "alt_lang": "kotlin"},
   {"say": "Run `./gradlew :patterns:demo -Pmain=workbench.patterns.l08.DeskSplit`. The old desk printed `bakery []`: no bread for Ana. With the new desk, the chart fails again, and the stock view gets the order. The slip `bake rye bread` for order 7781 is in the table. The demo keeps the table in memory, and a real shop uses its database.",
    "code": jv("DeskSplit", "bus.subscribe(DeskSplit::chart);", "slips \" + slips"), "lang": "java",
    "alt_code": kt("DeskSplit", "bus.subscribe(::chart)", "slips $slips"), "alt_lang": "kotlin"}
  ]
 },
 "lab": {
  "title": "Orders that others can hear, and a shelf with undo",
  "minutes": 15,
  "files": ["labs/patterns/src/main/kotlin/workbench/patterns/l08/ObservableOrders.kt", "labs/patterns/src/main/kotlin/workbench/patterns/l08/CommandStack.kt"],
  "run": "./gradlew :patterns:test --tests 'workbench.patterns.l08.*'",
  "steps": [
   "Run the tests from the `labs` folder. All eight fail.",
   "In `ObservableOrders`, add a private `MutableSharedFlow` and a private `MutableStateFlow(0)`. Let `events` and `itemsToday` show them as read-only flows.",
   "Write `subscribe` with a list that a listener can leave during the loop. Then write `place`: the count, the listeners, the event. Five tests pass now.",
   "In `CommandStack.kt`, write `apply` and `undo` for the two commands. Then write `run`, `undo` and `redo` with two `ArrayDeque` lists.",
   "Run the tests until all eight pass."
  ],
  "hints": [
   "`_events.asSharedFlow()` and `_itemsToday.asStateFlow()` give the read-only flows. `_itemsToday.update { it + quantity }` reads and writes in one step.",
   "Use `CopyOnWriteArrayList`, and return `AutoCloseable { listeners -= listener }`. Put the `try` in the loop of `place`.",
   "In `run`, call `cmd.apply(shelf)` before you touch a list. A new command also empties the list for `redo`. Use `removeFirstOrNull() ?: return false`."
  ],
  "done_when": "All eight tests in `ObserverCommandTest` pass."
 },
 "drill": {
  "title": "An event bus from memory",
  "minutes": 5,
  "prompt": "Close this page. Write `EventBus<E>` with `subscribe` and `publish`. A listener that throws must not stop the others. A listener can leave, also while the bus calls it. Then compare with the answer, and say which of the three you forgot.",
  "answer": {"lang": "java", "src": DJ, "alt": {"lang": "kotlin", "src": DK}}
 },
 "recap": [
  "With Observer, the subject tells each listener what happened, and it does not know who they are.",
  "Put a `try` around each listener, and give each one a handle to leave.",
  "A listener runs on the thread that publishes. Slow work there makes each order slow.",
  "A `StateFlow` drops equal values. Use it for the current value, and a `SharedFlow` for events.",
  "A command is a request as an object. Record it for undo only after it worked.",
  "A saved command can come two times. The receiver must check for a copy, and a new command reverses an old one."
 ],
 "quiz": [
  {"q": "A screen opens 50 times in one day. Each time, it subscribes to the one bus of the program, and it throws the handle away. What happens?",
   "options": ["The bus removes a listener when its screen closes", "The garbage collector removes the old listeners", "Each order runs all 50 listeners, and the 50 screens stay in memory", "The next `subscribe` throws an exception"],
   "answer": 2,
   "why": "The list of the bus points at each listener, and a listener points at its screen. So nothing can be freed. `LapsedDemo` showed it with 1,000 visits: 1,000 calls for one order, and 101 MB."},
  {"q": "The history gets the command first, and then the command runs. The shelf has 7 breads. A sale of 40 fails. Then somebody clicks undo one time. How many breads does the program show?",
   "options": ["47", "7", "12", "0"],
   "answer": 0,
   "why": "The failed sale is on top of the history. Its undo adds 40 breads that nobody took: 7 + 40. With the correct order in `run`, the undo reverses the sale of 5, and the result is 12."},
  {"q": "Each order must go to the warehouse, also if the program stops one moment after the order is saved. What do you write?",
   "options": ["A listener on the event bus with its own `try`", "A `SharedFlow` with a replay of 1", "A task for an executor in the listener", "A row in the same transaction as the order, and a job that sends it"],
   "answer": 3,
   "why": "A bus, a flow and an executor are in memory, so a crash loses their work. The row is saved with the order, or neither is saved. The job can send it two times, so the warehouse must check the order number."},
  {"q": "The stock view needs 2 ms, and the email needs 300 ms. The two are listeners of one bus. How long does `publish` take for one order?",
   "options": ["About 300 ms, because the two run at the same time", "About 302 ms, because each one waits for the one before it", "Less than 1 ms, because the bus has its own thread", "About 2 ms, because the email is the last one"],
   "answer": 1,
   "why": "`publish` is a loop on the thread of the caller, so the times add up. In `SlowListenerDemo`, two emails of 300 ms gave about 620 ms. Give slow work to an executor, or save it as a command."},
  {"q": "A `MutableSharedFlow` has no replay. It emits three orders, and then a new collector starts. What does the new collector get?",
   "options": ["The three orders", "Only the last order", "Only orders that come after its start", "An exception, because it is late"],
   "answer": 2,
   "why": "Without replay, a `SharedFlow` keeps nothing for a late collector. A `StateFlow` gives it the current value. In a test on the test Mac, a collector that started after two events saw only the third one.",
   "from": "flow-07"}
 ],
 "flashcards": [
  {"front": "What does the subject know about its listeners in Observer?", "back": "Only that each one takes an event. It does not know who they are or what they do."},
  {"front": "Why does `subscribe` return a handle?", "back": "So the listener can leave. If it stays, the bus keeps its owner in memory and calls it for each event."},
  {"front": "Where does the `try` go in `publish`?", "back": "In the loop, around each listener. Then a listener that throws does not stop the next one."},
  {"front": "Why a `CopyOnWriteArrayList` for listeners?", "back": "The loop reads a fixed copy, so a listener can leave while the bus calls it."},
  {"front": "`StateFlow` or `SharedFlow` for orders?", "back": "`SharedFlow`. A `StateFlow` drops a value that is equal to the current one."},
  {"front": "When does a command go into the undo history?", "back": "After it worked. If it goes in first, an undo reverses something that never happened."},
  {"front": "Why must a saved command be safe to repeat?", "back": "The job can stop after it sent the command and before it made the mark. Then it sends it again."}
 ],
 "terms": [
  {"term": "Observer", "plain": "A plan where one object tells each listener in its list what happened."},
  {"term": "Event bus", "plain": "A small object with a list of listeners. It gives each event to each of them."},
  {"term": "Lapsed listener", "plain": "A listener that nobody removed. It holds memory and runs after its owner is gone."},
  {"term": "Command", "plain": "A request as an object, with its data. You can save it, send it or undo it."},
  {"term": "At-least-once delivery", "plain": "Each message arrives, and some arrive two times. The receiver must check."},
  {"term": "Transactional outbox", "plain": "A table for outgoing commands, saved in the same transaction as the change itself."},
  {"term": "Compensation", "plain": "A new command that reverses the effect of an old one."}
 ],
 "explain_back": {
  "prompt": "In the lab, `itemsToday` is a `StateFlow` and `events` is a `SharedFlow`. Explain to a colleague why. Use two equal orders from Ana as your example.",
  "answer": "`itemsToday` is a number on a screen. Who looks at it needs only the last value. If it goes from 1 to 2 to 3 very quickly, it is correct to show only 3. A `StateFlow` does that, and it gives a new collector the current number immediately. The events are different, because each one is bread that somebody must bake. Ana orders one rye bread two times, so there are two equal events. A `StateFlow` compares them and drops the second, and the baker bakes one bread. A `SharedFlow` gives each event to each collector, so the baker gets two."
 },
 "deeper": {
  "minutes": 4,
  "body": "A `StateFlow` is a special `SharedFlow`. From its documentation: it acts like one with `replay = 1` and `DROP_OLDEST`, and with `distinctUntilChanged()` after it. So you can build what is between the two: for example a flow that replays the last value and keeps equal values.\n\nKotlin has an observer for one property:\n\n```java\n// Java has no delegated properties. A setter does the same:\nvoid setStatus(String next) {\n    String old = status;\n    status = next;\n    System.out.println(old + \" -> \" + next);\n}\n```\n\n```kotlin\nvar status: String by Delegates.observable(\"PLACED\") { _, old, new -> println(\"$old -> $new\") }\nstatus = \"PACKED\"      // prints PLACED -> PACKED\n```\n\n`Delegates.vetoable` asks your function before the change, and `false` keeps the old value.\n\nJava had two types for this plan from version 1.0: `Observable` and `Observer`. They are deprecated since Java 9. The documentation says that the order of the notifications is not specified. It points to the `java.util.concurrent` package for threads and to `Flow` for streams.\n\nSome commands have no opposite. An example is \"10 percent off each price\": after the rounding, you cannot calculate the old prices. Then save the old state before the command. That is the pattern Memento, in a later lesson of this track."
 },
 "sources": [
  {"title": "StateFlow (kotlinx.coroutines API)", "url": "https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-core/kotlinx.coroutines.flow/-state-flow/"},
  {"title": "CopyOnWriteArrayList.java, tag jdk-25-ga (OpenJDK)", "url": "https://raw.githubusercontent.com/openjdk/jdk/jdk-25-ga/src/java.base/share/classes/java/util/concurrent/CopyOnWriteArrayList.java"},
  {"title": "Observable.java, tag jdk-25-ga (OpenJDK)", "url": "https://raw.githubusercontent.com/openjdk/jdk/jdk-25-ga/src/java.base/share/classes/java/util/Observable.java"},
  {"title": "Pattern: Transactional outbox (microservices.io)", "url": "https://microservices.io/patterns/data/transactional-outbox.html"}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/pat08_stage.py)
from pat08_stage import STAGE
L["stage"] = STAGE
save(L, 5)
