"""Lesson pat-09, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/pat09.py

Each output and each compiler message in this lesson comes from a run or a compile of a lab demo on the test Mac
(Apple M2 Max, 12 cores, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21, Gradle with --offline). The runs are listed in
brief/retrofit/pat-09.md.
"""
import json, pathlib, re, sys, textwrap
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, sequence, compare, figure

UNIT = "l09"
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
S0 = """Put all the rules of an order in one function. The function takes the state of the order and an event, and it gives the next state. This plan is State.

The screen of the shop has four buttons: Pack, Ship, Deliver and Cancel. In the first version, the order has a status field, and each button checks what its author remembered. The author of Cancel forgot the van:

""" + pair(jv("OrderButtonsDemo", "void cancel()", "}"), kt("OrderButtonsDemo", "fun cancel()", "}")) + """

On """ + MACHINE + """, five clicks in `OrderButtonsDemo` printed:

```text
pack     -> PACKED
ship     -> OUT_FOR_DELIVERY
cancel   -> CANCELLED
deliver  -> DELIVERED
pack     -> DELIVERED
```

The customer cancelled a parcel that was on the road, and the driver delivered it. The last click did nothing, and nobody got a message.

Each button knows a different part of the rules. So take the rules out of the buttons:

- A state says where the order is, and it has the data of that place. `OutForDelivery` has a courier. `Placed` has none.
- An event is a thing that happens, such as a click.
- The transition function has the rules.

The states are records under a sealed interface, so the compiler knows the full list. Two of the five states, from `OrderLifeDemo`:

""" + pair(jv("OrderLifeDemo", "case Packed(", "};") + "\n" + jv("OrderLifeDemo", "case OutForDelivery(", "};"), kt("OrderLifeDemo", "is OrderState.Packed ->", "}") + "\n" + kt("OrderLifeDemo", "is OrderState.OutForDelivery ->", "    }")) + """

The outer `case` is the state. The inner `case` is an event that this state accepts. A guard, such as `when !who.isBlank()`, is one more condition: with an empty name, the case does not match. For the same five clicks, the third line is now:

```text
Cancel   -> refused: Cancel not allowed in OutForDelivery
```

The function is pure: it changes nothing outside itself. So a test needs no courier. A loop over the old events gives you the state again.

Next action: run the box below, and then move one click."""
L0 = ("The states of an order. Pack moves it from Placed to Packed, Ship moves it to On the road, and Deliver moves it to Delivered. Cancel moves it from Placed or from Packed to Cancelled. On the road, Cancel is refused.")
def states(wide):
    if wide:
        s, w, gap = Svg(700, 176, L0), 118, 69.33
        X = [10 + i * (w + gap) for i in range(4)]
        for x, n in zip(X, ("Placed", "Packed", "On the road", "Delivered")):
            s.card(x, 24, w, 44, n, "sky")
        for x, e in zip(X, ("Pack", "Ship", "Deliver")):
            s.text(x + w + gap / 2, 36, e, "cap")
            s.line(x + w + 6, 46, x + w + gap - 8, 46, "ln", True)
        for x in X[:3]:
            s.line(x + w / 2, 74, x + w / 2, 118, "ln", True)
            s.text(x + w / 2 + 10, 98, "Cancel", "cap", "start")
        s.card(X[0], 126, 2 * w + gap, 44, "Cancelled", "stone")
        s.card(X[2], 126, 2 * w + gap, 44, "Refused: it stays on the road", "acc")
        return s.svg()
    s = Svg(340, 352, L0)
    Y = [6 + i * 98 for i in range(4)]
    for y, n in zip(Y, ("Placed", "Packed", "On the road", "Delivered")):
        s.card(10, y, 130, 44, n, "sky")
    for y, e in zip(Y, ("Pack", "Ship", "Deliver")):
        s.line(75, y + 50, 75, y + 91, "ln", True)
        s.text(85, y + 74, e, "cap", "start")
    for y in Y[:3]:
        s.line(146, y + 26, 198, y + 26, "ln", True)
        s.text(172, y + 17, "Cancel", "cap sm")
    s.card(206, Y[0], 124, 142, "Cancelled", "stone")
    s.card(206, Y[2], 124, 44, "Refused", "acc")
    return s.svg()
FIG0 = figure("An order can go to Cancelled from two states, and not from the road", "The five states of an order, and the events that can come.", states(True), states(False),
              "From `OrderLifeDemo` and its Kotlin twin on the test Mac. \"On the road\" is the state `OutForDelivery`. Delivered and Cancelled are final.")

# ------------------------------------------------------------------ part 2
S1 = """Write no `default` on a `switch` over the states. Then a new state stops the build at each place that needs a rule.

The shop also has returns. A return waits for approval, and later it goes back on the shelf or into the bin. Now the shop adds a state `OnHold`. Which code must change?

`ReturnStateDemo` has two functions with a `switch` over the states. `next` has the rules, and `label` gives the words for the screen. With `OnHold` in the sealed interface and nothing else, the build stopped with two errors, one for each function:

```text
javac:   the switch expression does not cover all possible input values
kotlinc: 'when' expression must be exhaustive. Add the 'is OnHold' branch or an 'else' branch.
```

These errors are your list of work. When the build is green, each place has an answer. A `switch` that covers each type is exhaustive, and the compiler makes sure of that.

What does a `default` do to this list? `DefaultLabelDemo` has a label with a `default`, and it was correct before `OnHold` came:

""" + pair(jv("DefaultLabelDemo", "static String label", "};") + "\n}", kt("DefaultLabelDemo", "private fun label", "else ->") + "\n}") + """

It printed:

```text
rt-31: binned
rt-33: binned
```

The return rt-33 is on hold, and the screen says that it is in the bin. The build gave no message, because a `default` means "and each other type".

The inner `switch` of part 1 has a `default`. Is that an error? No. Most events are not allowed in most states, and this `default` throws an exception. So the rule is: no `default` on the side that you expect to grow.

The check happens when you compile. A `null` can still come at run time, and it gives a `NullPointerException`. "Go deeper" shows one more value: a type from a jar that is newer than your code.

Next action: run the box below, and count the errors."""
L1 = ("The new state OnHold goes to the function label. Left, each state has a case, so there is no case for OnHold, and the build stops. Right, the last case is a default, so the default takes OnHold, and the screen says binned.")
def label_panel(last):
    def draw(s, x, y):
        rows = (("New state: OnHold", "peach"), (["No case for OnHold", "The default takes it"][last], "sky"), (["The build stops", "The screen says: binned"][last], ["mint", "acc"][last]))
        for i, (t, hue) in enumerate(rows):
            s.card(x + 40, y + i * 62, 240, 36, t, hue)
            if i:
                s.line(x + 160, y + i * 62 - 22, x + 160, y + i * 62 - 6, "ln", True)
    return draw
FIG1 = figure("With a default, the new state gets a wrong label and no error", "The function `label` meets a state that nobody told it about.".replace("`", ""), *both(compare, L1, 162, ("Each state has a case", label_panel(0)), ("The last case is a default", label_panel(1))),
              "From `ReturnStateDemo` with the new state, and from `DefaultLabelDemo`, on the test Mac. The two languages do the same.")

# ------------------------------------------------------------------ part 3 (the video is at this index)
S2 = """Make a list of handlers, and give each handler two choices: answer, or call the next one. This plan is Chain of Responsibility.

A customer comes to the counter with a cracked teapot. The assistant can settle a complaint of 5.00 or less. The manager can go up to 50.00. The rest goes to head office. Nobody must know the full line. Each person knows one job, and that somebody comes after them.

A handler is a function of the complaint and `next`. `next` is the rest of the chain. These are the assistant and the book of complaints:

""" + pair(jv("ComplaintDeskDemo", "Handler assistant =", "Handler assistant =") + "\n" + jv("ComplaintDeskDemo", "Handler book =", "};"), kt("ComplaintDeskDemo", "val assistant =", "val assistant =") + "\n" + kt("ComplaintDeskDemo", "val book =", "    }")) + """

The book is the first handler. It calls `next`, and it writes its line after that. So the place of a line in a handler has a meaning:

- Code before `next` runs on the way in.
- Code after `next` runs on the way back, when the reply is there.
- With no call of `next`, the trip ends here.

The teapot costs 18.00, so the assistant passes it on, and the manager answers. The first two lines of `ComplaintDeskDemo` on the test Mac:

```text
  book: 7781 cracked teapot -> manager
manager: sorted
```

How does each handler get its `next`? Start at the last stop, and put each handler around it, from the last one to the first:

""" + pair(jv("ComplaintDeskDemo", "static Chain chain(", "return next;") + "\n}", kt("ComplaintDeskDemo", "fun desk(", "handlers.foldRight")) + """

You call the result like one function. The caller does not see that five handlers are in it.

Next action: run the box below, and compare the lines of the book with the replies."""
L2 = ("A sequence with three parties. A complaint of 18.00 comes to the book. The book calls next, the assistant calls next, and the manager answers: sorted. The reply goes back through the assistant to the book. Then the book writes its line.")
PARTIES2 = [("The book", "lilac"), ("Assistant", "mint"), ("Manager", "mint")]
ROWS2 = [("note", 0, ("18.00 comes in", "18.00"), "peach"), ("call", 0, 1, "next"), ("call", 1, 2, "next"), ("reply", 2, 1, "sorted"), ("reply", 1, 0, "sorted"),
         ("note", 0, ("Writes its line", "Writes"), "acc")]
FIG2 = figure("The reply goes back through each handler that called next", "The complaint about the teapot, from the top to the bottom. A dashed arrow is the reply.", *both(sequence, L2, PARTIES2, ROWS2),
              "From `ComplaintDeskDemo` and its Kotlin twin on the test Mac. Two more handlers are between the book and the assistant, and they pass this complaint on.")

# ------------------------------------------------------------------ part 4
S3 = """Put a check that turns a customer away before a check that writes something down. The handlers run in the order of the list, so the order is a rule of the shop.

Two checks are between the book and the assistant. `receipt` turns away a customer with no receipt. `oncePerOrder` keeps the order numbers in a set, and it turns away a second complaint about one order.

A customer brings stale bread for 2.50, and her receipt is at home. She comes back with the receipt. With `receipt` first, the demo printed these replies:

```text
assistant: please bring the receipt
assistant: sorted
```

Now exchange the two checks. The code of each handler stays the same. On the test Mac, the same two visits gave:

```text
assistant: please bring the receipt
assistant: we sorted this one already
```

Nobody sorted the bread. At the first visit, `oncePerOrder` wrote 7782 into its set, and after that `receipt` turned the customer away. At the second visit, the number is in the set. The last line of the demo changed from `complaints sorted: 2` to 1.

No compiler finds this error. Each handler is correct, and only the list is wrong. So write a test with the two visits, and keep it next to the list.

Which order is a good start?

1. First, the handlers that must see each request: the book, or a timer.
2. Then the checks that only read, such as `receipt`.
3. Then the checks that write, such as `oncePerOrder`.
4. Last, the handlers that do the work.

The first rule also has a test. With the book after `receipt`, the demo wrote three lines in the book, and not four. The visit with no receipt left no line.

Next action: run the box below, and exchange the two checks."""
L3 = ("Two visits of one customer, with the two checks in two orders. Left, the receipt check is first. At visit 1 it turns her away, and the second check sees nothing. At visit 2 the two checks pass her on, and the reply is sorted. "
      "Right, the once per order check is first. At visit 1 it writes down 7782, and then the receipt check turns her away. At visit 2 it knows 7782, so the reply is: sorted already.")
def visits(swapped):
    R, O = "Receipt", "Once per order"
    rows = ([((R, "turns her away", "sky"), (O, "sees nothing", "lilac")), ((R, "passes her on", "sky"), (O, "passes her on", "lilac"))],
            [((O, "writes down 7782", "lilac"), (R, "turns her away", "sky")), ((O, "knows 7782", "acc"), (R, "sees nothing", "sky"))])[swapped]
    def draw(s, x, y):
        for v, cells in enumerate(rows):
            s.text(x + 160, y + 14 + v * 92, ("Visit 1, with no receipt", "Visit 2, with the receipt")[v], "cap")
            for c, (n, sub, hue) in enumerate(cells):
                s.card(x + c * 164, y + 22 + v * 92, 156, 46, n, hue, sub=sub)
        s.text(x + 160, y + 188, ("Reply: sorted", "Reply: sorted already")[swapped], "lbl")
    return draw
FIG3 = figure("With the wrong order, her first visit uses up her one complaint", "The same two visits and the same two checks. Only the order of the list is different.", *both(compare, L3, 194, ("The receipt check is first", visits(0)), ("Once per order is first", visits(1))),
              "From `ComplaintDeskDemo` and its Kotlin twin on the test Mac, with the list as it is and with the two checks exchanged.")

# ------------------------------------------------------------------ part 5
S4 = """Let each path through a handler do one of two things: return a reply, or call `next` one time.

What happens if a handler calls `next` two times? `next` is not the next person. It is the full rest of the chain. This handler tries again when the line of head office is busy:

""" + pair(jv("RetryDeskDemo", "static final Handler retry", "};"), kt("RetryDeskDemo", "private val retry", "}")) + """

In `RetryDeskDemo`, a different handler puts a new teapot in the post. Head office is busy for the first call. The demo ran one complaint with two lists, and on the test Mac it printed:

```text
retry first: head office says sorted, teapots sent: 2
retry last:  head office says sorted, teapots sent: 1
```

With `retry` at the front, the customer gets two teapots for one complaint. With `retry` at the end, only the call to head office runs again. So put a retry next to the one call that it repeats.

And what happens if a handler has no answer, and does not call `next`? In Java, `return null` compiles. With `null` from the assistant, `ComplaintDeskDemo` stopped, and the message was:

```text
Cannot invoke "workbench.patterns.l09.ComplaintDeskDemo$Reply.from()" because "r" is null
```

The stack trace names a line of the book. The book is correct: it only used the reply first. The error is in the assistant, which the message does not name.

In Kotlin, the same change does not compile, because a `Reply` cannot be `null`. The message is `Return type mismatch: expected 'Reply', actual 'Reply?'`.

So a handler that cannot answer must say that in a reply, such as "ask at the counter". An empty answer is not an answer.

Next action: run the box below, and then write `null` in the assistant."""
L4 = ("A sequence with three parties: the retry handler, the teapot handler and head office. Retry calls next, the teapot handler sends teapot 1 and calls head office. Head office replies: line busy. Retry calls next again, so the teapot handler sends teapot 2. Head office replies: sorted.")
PARTIES4 = [("Retry", "sky"), (("Send a teapot", "Send teapot"), "mint"), ("Head office", "stone")]
ROWS4 = [("call", 0, 1, "next"), ("note", 1, "Teapot 1", "peach"), ("call", 1, 2, "next"), ("reply", 2, 1, "line busy"), ("reply", 1, 0, "line busy"),
         ("call*", 0, 1, ("next, again", "next again")), ("note", 1, "Teapot 2", "peach"), ("call", 1, 2, "next"), ("reply", 2, 1, "sorted"), ("reply", 1, 0, "sorted")]
FIG4 = figure("A retry at the front of the chain sends a second teapot", "One complaint, from the top to the bottom. Head office is busy for the first call.", *both(sequence, L4, PARTIES4, ROWS4),
              "From `RetryDeskDemo` and its Kotlin twin on the test Mac: 2 teapots with the retry first, and 1 with the retry last.")

# ------------------------------------------------------------------ part 6
S5 = """Put the work that must always run in a `finally` block. An exception skips each line after the call of `next`.

The book writes its line when the reply comes back. But what if no reply comes? The manager goes to the cash box, and the box is locked. The handler of the manager throws an exception. In a book of complaints, that is the visit you want to read about.

`BookFinallyDemo` has two books. The plain one is from part 3. The safe one has a `finally`:

""" + pair(jv("BookFinallyDemo", "static final Handler safeBook", "    };"), kt("BookFinallyDemo", "private val safeBook", "    }") + "\n}") + """

On the test Mac, the demo printed:

```text
plain book:   [], and the caller gets: the cash box is locked
with finally: [7781 -> no reply], and the caller gets: the cash box is locked
```

The plain book has no line, and nobody knows that the customer was there. The safe book has one.

Look at the end of the two lines. The caller gets the exception each time. A `finally` block does not catch it. The block does its work, and the exception goes on to the caller.

Three jobs of a handler belong in `finally`:

- write the line in a log
- stop a timer
- give back what you took before `next`: a lock, a connection, a permit.

Do not write `return` in a `finally` block. A test on the same Mac returned a reply there. The caller got that reply, and the exception was gone with no message. The two languages do this.

Where do you change an exception into a reply for the customer? In one handler at the front of the list, after the book. Then the other handlers can stay simple.

Next action: run the box below, and take the `finally` away."""

# ------------------------------------------------------------------ the record
DJ = """static Chain chain(List<Handler> handlers, Chain lastStop) {
    Chain next = lastStop;
    for (int i = handlers.size() - 1; i >= 0; i--) {   // from the last handler to the first
        Handler h = handlers.get(i);
        Chain rest = next;                             // a lambda needs a variable that does not change
        next = c -> h.handle(c, rest);
    }
    return next;
}
// on the way in: a, b, c, and then the last stop; on the way back: c, b, a"""
DK = """fun desk(handlers: List<Handler>, lastStop: (Complaint) -> Reply): (Complaint) -> Reply =
    handlers.foldRight(lastStop) { h, next -> { c -> h.handle(c, next) } }   // from the last handler to the first

// on the way in: a, b, c, and then the last stop; on the way back: c, b, a"""
from pat09_uml import state as _state, chain as _chain
UML0 = {"title": "One function knows the states, and each state is a record",
        "lead": "The roles of State in OrderLifeDemo, as a UML class diagram.",
        "svg": _state(True), "phone": _state(False),
        "caption": "A dashed line with a hollow triangle means: implements. An open arrow means: uses, and a dashed one: depends. OrderState is sealed, so the compiler knows the full list of states."}

UML2 = {"title": "Each handler knows only the rest of the chain",
        "lead": "The roles of Chain of Responsibility in ComplaintDeskDemo, as a UML class diagram.",
        "svg": _chain(True), "phone": _chain(False),
        "caption": "A dashed line with a hollow triangle means: implements. The open arrow next means: a handler uses a Chain. A handler sees one Chain, and not the full list."}

L = {
 "id": "pat-09", "format": 2,
 "title": "State and Chain of Responsibility",
 "minutes": 65,
 "goal": "By the end, you can write the rules of an order as one function, and let the compiler find each place for a new state. You can also build a chain of handlers, and find the errors of order, retry and exceptions in it.",
 "before": [{"id": "pat-06", "idea": "A `switch` over a sealed type needs no `default`, because the compiler knows each subtype."},
            {"id": "pat-05", "idea": "A decorator wraps a call: it can do work before the call and after it."},
            {"id": "pat-07", "idea": "A strategy is a function that the caller chooses and gives to an object."}],
 "warmup": {
  "q": "A desk has a list of handlers. The first one, `retry`, calls the rest of the list again if the reply is `line busy`. The second one puts a new teapot in the post. Head office is last, and it is busy for the first call. How many teapots does one complaint send?",
  "options": ["None, because head office was busy", "One, because it is one complaint", "Two, because the rest of the list runs again", "The program stops with an exception"],
  "answer": 2,
  "why": "`RetryDeskDemo` printed `teapots sent: 2`. The handler `retry` calls the full rest of the list, and the handler with the teapot is in it. With `retry` at the end of the list, the demo printed 1. Part 5 shows the steps."
 },
 "sections": [
  {"h": "One function has all the rules of an order", "body": S0, "uml": UML0, "figure": FIG0,
   "refs": [{"title": "Guard conditions in when (What's new in Kotlin 2.2.0)", "url": "https://kotlinlang.org/docs/whatsnew22.html", "kind": "docs"}],
   "try": {"title": "Click the buttons in two programs", "minutes": 4,
    "steps": ["Read the two programs: the box has the buttons, and `OrderLifeDemo` is in the same folder. Write the line for Cancel that you expect from each one.",
              "Run the command of the box. Then run `" + run("OrderLifeDemo") + "`.",
              "In `OrderLifeDemo`, put `Cancel` before `Ship` in the list of events. Write the five lines that you expect, and run. Then undo the change."],
    "code": demo("OrderButtonsDemo", "OrderButtonsDemo"),
    "expect": "The buttons print `cancel   -> CANCELLED`, and then `deliver  -> DELIVERED`. The function prints `Cancel   -> refused: Cancel not allowed in OutForDelivery`. With `Cancel` before `Ship`, the order is `Cancelled` after the second click, and the function refuses the last three."}},
  {"h": "With no default, the compiler lists your work", "body": S1, "figure": FIG1,
   "refs": [{"title": "Exhaustiveness, unconditionality and remainder (design notes of Java)", "url": "https://raw.githubusercontent.com/openjdk/amber-docs/master/site/design-notes/patterns/exhaustiveness.md", "kind": "read"},
            {"title": "Sealed classes and interfaces (Kotlin documentation)", "url": "https://kotlinlang.org/docs/sealed-classes.html", "kind": "docs"}],
   "try": {"title": "Add a state, and count the errors", "minutes": 5,
    "steps": ["Run the command of the box, and read `next` and `label`.",
              "Add a state. In Java: `record OnHold(String id, String item) implements ReturnState {}`, and `OnHold` after `permits`. In Kotlin: `data class OnHold(val id: String, val item: String) : ReturnState` in the sealed interface.",
              "Write the number of errors that you expect, and run. Then change the last case of `label` to `default -> \"binned\";` or `else -> \"binned\"`, and run again.",
              "Undo the changes."],
    "code": demo("ReturnStateDemo", "ReturnStateDemo"),
    "expect": "The first run ends with `rejected: Collect not allowed in Requested`. With `OnHold`, the build stops with two errors, one in `next` and one in `label`. With the `default` in `label`, one error is left: the compiler no longer tells you about the label."}},
  {"h": "A complaint stops at the first person who can answer it", "body": S2, "uml": UML2, "figure": FIG2,
   "try": {"title": "Follow four complaints", "minutes": 4,
    "steps": ["Read `main`. For each of the four complaints, write who answers. Then run the command of the box.",
              "Count the lines that start with `book:`.",
              "Put `manager` before `assistant` in the list. Write who answers the last complaint now, and run. Then undo the change."],
    "code": demo("ComplaintDeskDemo", "ComplaintDeskDemo"),
    "expect": "The replies are `manager: sorted`, `assistant: we sorted this one already`, `assistant: please bring the receipt` and `assistant: sorted`. The book has four lines: the reply goes back through it each time. With the manager before the assistant, the last reply is `manager: sorted`, for bread that costs 2.50."}},
  {"h": "The order of the list changes the answer", "body": S3, "figure": FIG3,
   "try": {"title": "Exchange two checks", "minutes": 3,
    "steps": ["Run the command of the box, and write the last reply and the last line.",
              "Put `oncePerOrder` before `receipt` in the list. Write the two lines that you expect, and run.",
              "Undo the change."],
    "code": demo("ComplaintDeskDemo", "ComplaintDeskDemo"),
    "expect": "The last reply changes from `assistant: sorted` to `assistant: we sorted this one already`. The last line changes from `complaints sorted: 2` to `complaints sorted: 1`."}},
  {"h": "Answer, or call the next one, exactly one time", "body": S4, "figure": FIG4,
   "try": {"title": "Two teapots and a null", "minutes": 4,
    "steps": ["Run the command of the box, and compare the two lines.",
              "Open `ComplaintDeskDemo`. In the handler `assistant`, write `null` in place of `next.passOn(c)` in Java, or of `next(c)` in Kotlin.",
              "Run `" + run("ComplaintDeskDemo") + "`, or the same command with `ComplaintDeskDemoKt`. Then undo the change."],
    "code": demo("RetryDeskDemo", "RetryDeskDemo"),
    "expect": "`teapots sent: 2`, and then `teapots sent: 1`. With `null`, Java compiles, and the program stops with a `NullPointerException` in the line of the book that calls `r.from()`. Kotlin does not compile: `Return type mismatch: expected 'Reply', actual 'Reply?'`."}},
  {"h": "Work for the way back goes in a finally block", "body": S5,
   "no_figure": "The difference between the two books is one finally block in the code. The code block and the two lines of output show all of it.",
   "try": {"title": "The visit that nobody wrote down", "minutes": 3,
    "steps": ["Run the command of the box, and compare the two lists.",
              "In `run`, put `manager` before `book` in the list of handlers.",
              "Write the two lists that you expect, and run. Then undo the change."],
    "code": demo("BookFinallyDemo", "BookFinallyDemo"),
    "expect": "First `plain book:   []` and `with finally: [7781 -> no reply]`. With the manager first, the two lists are `[]`: a `finally` helps only a handler that the complaint comes to. The caller gets `the cash box is locked` each time."}}
 ],
 "analogy": "Picture a board in the back room of the shop. It has five columns, one for each state, and a card for each order. One card with rules hangs over the board: from here, you can go there. The function of part 1 is that card. Nobody moves an order because a button says so.\n\nAt the counter is a line of people for complaints. The assistant answers, or she says \"please ask the manager\". That is the chain.\n\nThe picture breaks in one place. In the shop, the assistant passes a complaint on, and she never hears the end of it. In code, the reply goes back through each handler that called `next`, and each one can read it or change it.",
 "in_your_world": "You use chains now. A servlet filter calls `chain.doFilter`, and that runs the next filter or your code. An interceptor of OkHttp calls `chain.proceed(request)`, and it can also answer with no call. When a filter seems to do nothing, look at its place in the order first.\n\nThen search your code for a status field that many methods compare with `if (status == ...)`. Each of these methods has a part of the rules. Write the states and the events on paper, and look for an arrow that no method checks.",
 "mistake": "The usual mistake is a `default` that returns a value, on a `switch` over your own states. It makes the compiler quiet on the day you write it. Later, a new state gets the old answer, and you find it on a screen or in a bill.\n\nGive each state its own case. If two states have the same answer, put them in one case with their names.",
 "compare": {
  "title": "A loop in Java, and one line in Kotlin",
  "java": {"title": "ComplaintDeskDemo.java", "src": jv("ComplaintDeskDemo", "interface Chain", "interface Handler") + "\n\n" + jv("ComplaintDeskDemo", "static Chain chain(", "return next;") + "\n}"},
  "kotlin": {"title": "ComplaintDeskDemo.kt", "src": kt("ComplaintDeskDemo", "fun interface Handler", "}") + "\n\n" + kt("ComplaintDeskDemo", "fun desk(", "handlers.foldRight")},
  "note": "The two make the same chain, and the two demos print the same nine lines. `foldRight` is the loop from the last handler to the first.\n\nJava needs the interface `Chain`, because `next` needs a type. In Kotlin, `(Complaint) -> Reply` is a type, so you call `next(c)` like a function.\n\nJava also needs the variable `rest`. A lambda can only use a local variable that does not change, and `next` changes in each turn of the loop."
 },
 "worked": {
  "title": "Nobody is at home: a sixth state",
  "steps": [
   {"say": "Some deliveries fail because nobody is at home. The shop keeps the parcel, and the customer can sign for it there. Start with the data only: one state and one event. Before you read on, write which function must change.",
    "code": jv("WaitingAtShopDemo", "sealed interface OrderState", "sealed interface OrderState") + "\n" + jv("WaitingAtShopDemo", "record WaitingAtShop", "record WaitingAtShop") + "\n\n" + jv("WaitingAtShopDemo", "sealed interface OrderEvent", "sealed interface OrderEvent") + "\n" + jv("WaitingAtShopDemo", "record NobodyHome", "record NobodyHome"), "lang": "java",
    "alt_code": kt("WaitingAtShopDemo", "data class WaitingAtShop", "data class WaitingAtShop") + "\n\n" + kt("WaitingAtShopDemo", "data object NobodyHome", "data object NobodyHome"), "alt_lang": "kotlin"},
   {"say": "Compile before you write a rule. The outer `switch` has no case for the new state, so `javac` stops there. No inner `switch` fails: each one has a `default`, so the old states refuse the new event.",
    "code": "WaitingAtShopDemo.java:23: error: the switch expression does not cover all possible input values\n        return switch (s) {\n               ^\n1 error", "lang": "text"},
   {"say": "Now write the rules. The parcel comes back when nobody is at home. Then it is in the shop, so Cancel is possible again.",
    "code": jv("WaitingAtShopDemo", "case OutForDelivery(", "};") + "\n" + jv("WaitingAtShopDemo", "case WaitingAtShop(", "};"), "lang": "java",
    "alt_code": kt("WaitingAtShopDemo", "is ParcelState.OutForDelivery ->", "    }") + "\n" + kt("WaitingAtShopDemo", "is ParcelState.WaitingAtShop ->", "    }"), "alt_lang": "kotlin"},
   {"say": "The function is pure, so a full delivery is one loop over the events. Run `./gradlew :patterns:demo -Pmain=workbench.patterns.l09.WaitingAtShopDemo`. It printed `Delivered[orderNo=7790, signedBy=Ben]`, and then `Cancelled[orderNo=7790, reason=moved away]`.",
    "code": jv("WaitingAtShopDemo", "System.out.println(replay", "System.out.println(transition"), "lang": "java",
    "alt_code": kt("WaitingAtShopDemo", "val events", "println(transition"), "alt_lang": "kotlin"}
  ]
 },
 "lab": {
  "title": "The life of an order, and a desk for complaints",
  "minutes": 15,
  "files": ["labs/patterns/src/main/java/workbench/patterns/l09/OrderLife.java", "labs/patterns/src/main/java/workbench/patterns/l09/ComplaintDesk.java"],
  "run": "./gradlew :patterns:test --tests 'workbench.patterns.l09.*'",
  "steps": [
   "Run the tests from the `labs` folder. All ten fail. Then read the table of moves in the comment of `OrderLife`.",
   "Write `transition`: a `switch` over the state with no `default`, and in each case a `switch` over the event. Run again: five tests pass.",
   "In `ComplaintDesk`, write `build`. Copy the list, start at the last stop, and go from the last handler to the first. Seven tests pass.",
   "Write `upTo` and `lateDelivery`, each as one lambda `(c, next) -> ...`.",
   "Run the tests until all ten pass."
  ],
  "hints": [
   "`case Delivered d -> throw illegal(s, e);` is a complete case. A `throw` is allowed where the `switch` needs a value.",
   "`Chain next = lastStop::apply;` is the start of the loop. In the loop, copy `next` into a new variable before you write the lambda.",
   "`case Pack(var parcels) when parcels > 0 -> new Packed(p.orderNo(), parcels);` has the rule and the next state in one line."
  ],
  "done_when": "All ten tests in `StateChainTest` pass."
 },
 "drill": {
  "title": "The chain from memory",
  "minutes": 5,
  "prompt": "Close this page. Write a function that makes one chain from a list of handlers and a last stop. Each handler gets the complaint and `next`. Then say the order for the list `[a, b, c]`: who runs on the way in, and who runs on the way back?",
  "answer": {"lang": "java", "src": DJ, "alt": {"lang": "kotlin", "src": DK}}
 },
 "recap": [
  "State: sealed states, events, and one pure function with all the rules. The buttons only send events.",
  "Write no `default` on a `switch` over the states. Then each new state gives you a list of compiler errors.",
  "In a chain, a handler answers or calls `next`. Code after `next` runs on the way back.",
  "The order of the list is a rule. Put a check that only reads before a check that writes, and test the order.",
  "`next` is the full rest of the chain. Call it one time, and put a retry next to the call that it repeats.",
  "Put the log line and the timer in `finally`, because an exception skips the code after `next`."
 ],
 "quiz": [
  {"q": "The screen has a `label` function over the sealed states of an order, and it ends with `default -> \"cancelled\"`. A colleague adds the state `WaitingAtShop`. What does the customer see for a waiting parcel?",
   "options": ["Nothing, because the build stops at `label`", "The word \"cancelled\"", "A `MatchException` on the screen", "The label of the state before it"],
   "answer": 1,
   "why": "A `default` takes each state that has no case, also a state that came later. So the build is green, and the screen is wrong. `DefaultLabelDemo` shows it with a return. With one case for each state, the build stops at `label`."},
  {"q": "A desk has the list `book, oncePerOrder, receipt, assistant`. A customer with no receipt complains about order 7790. She comes back with the receipt. What does she hear?",
   "options": ["Sorted, because the receipt is there now", "Please bring the receipt, for the second time", "That somebody sorted order 7790 already", "Nothing, because the set is full"],
   "answer": 2,
   "why": "`oncePerOrder` wrote down 7790 at the first visit, and only then the receipt check turned her away. Put the check that only reads before the check that writes. Then the first visit leaves no mark."},
  {"q": "Orders go through handlers: a timer, a check of the address, a payment, and a call to the courier. The call to the courier sometimes fails, and you want one more try. Where does the retry go?",
   "options": ["Directly before the call to the courier", "At the front, so that it sees each error", "Before the payment, so that the two run again", "Between the timer and the check of the address"],
   "answer": 0,
   "why": "A retry runs the full rest of the chain again. If the payment is after the retry, the customer pays two times. Put the retry after the payment, so that only the call to the courier runs again."},
  {"q": "A timer handler starts a clock, calls `next`, and then writes the time to a log. For some requests, the log has no line. What is the most probable reason?",
   "options": ["The timer is too slow for these requests", "A handler after it did not call `next`", "The requests had two timers", "A handler after it threw an exception"],
   "answer": 3,
   "why": "An exception skips the code after `next`, so the line is never written. Put it in a `finally` block. A handler that answers with no call of `next` is not a problem: the reply still goes back through the timer."},
  {"q": "The shop chooses the cheapest courier with a strategy. An order has a state. In the code, each one is an object that decides what happens. What is the difference?",
   "options": ["A strategy must be a lambda, and a state must be a class", "A state cannot have data, and a strategy can", "The caller picks the strategy, and events move the state", "There is none: the two names mean the same code"],
   "answer": 2,
   "why": "The structure is almost the same. The control is different. The shop chooses a strategy, and it stays until the shop chooses again. A state moves when an event comes, from `Packed` to `OutForDelivery`, and the transition function says where it goes.",
   "from": "pat-07"}
 ],
 "flashcards": [
  {"front": "What are the three pieces of State with sealed types?", "back": "The states with their data, the events, and one pure function from a state and an event to the next state."},
  {"front": "Why no `default` on a `switch` over your own states?", "back": "A new state then stops the build at each place that needs a rule. A `default` gives it an old answer with no message."},
  {"front": "When is a `default` good in a state machine?", "back": "On the inner `switch` over the events, when it throws: most events are not allowed in most states."},
  {"front": "What can a handler in a chain do?", "back": "Answer with a reply, or call `next` one time. Nothing else."},
  {"front": "Handlers `[a, b, c]`: who runs on the way back?", "back": "c, then b, then a. Each one gets the reply when its call of `next` returns."},
  {"front": "Why must a retry not be at the front of a chain?", "back": "`next` is the full rest of the chain, so each later handler runs again, also the payment."},
  {"front": "A later handler throws. What happens to the code after `next`?", "back": "It does not run. Put a log line, a timer or a lock in `finally`."}
 ],
 "terms": [
  {"term": "State", "plain": "Where an object is in its life, with the data of that place."},
  {"term": "Event", "plain": "A thing that happens to an object, such as a click on a button."},
  {"term": "Transition function", "plain": "A function that takes a state and an event and gives the next state."},
  {"term": "Guard", "plain": "One more condition on a case, such as `when parcels > 0`."},
  {"term": "Exhaustive", "plain": "A `switch` or a `when` that covers each possible type. The compiler makes sure of it."},
  {"term": "Chain of Responsibility", "plain": "A list of handlers. Each one answers a request or passes it to the next one."},
  {"term": "Handler", "plain": "A function of a request and `next`, where `next` is the rest of the chain."}
 ],
 "explain_back": {
  "prompt": "Explain to a colleague why the function for an order has no `default` on the outer `switch`, but has one on each inner `switch`.",
  "answer": "The outer `switch` is over the states, and the shop will add states. With no `default`, a new state stops the build at each `switch` that needs a rule, and the errors are the list of work. The inner `switch` is over the events that one state accepts. Most events are not allowed there, so the `default` throws an exception, and that is the correct rule. A `default` on the outer `switch` gives a new state an old answer, and nobody gets a message."
 },
 "deeper": {
  "minutes": 8,
  "body": "Can an exhaustive `switch` meet a type that it does not know? Yes, if you compile it alone. Put these lines in two files, `State.java` and `Label.java`:\n\n```java solo\nsealed interface State permits Packed {}\nrecord Packed() implements State {}\n\nclass Label { static String of(State s) { return switch (s) { case Packed p -> \"packed\"; }; } }\n```\n\nCompile the two. Then add `OnHold` to `State.java`, compile only that file, and call `Label.of(new OnHold())`. On the test Mac, the program stopped with `java.lang.MatchException`. The same test with `kotlinc` gave `kotlin.NoWhenBranchMatchedException`. This happens with a new jar and old code. You write no code for it, but now you know the name.\n\nA pure function cannot call the courier, so where does that call go? Let the function return two things: the next state, and a list of jobs such as \"book the van\". A thin layer outside does the jobs, and it sends the result back as a new event. A test then reads the list.\n\nIf you keep the events and not the state, a loop over the events gives the state at each moment. That plan is event sourcing. A long list makes the loop slow, so such programs also keep a copy of the state from time to time. That copy is a memento. The lesson *Visitor, Iterator, Mediator and Memento* shows it."
 },
 "sources": [
  {"title": "Exhaustiveness, unconditionality and remainder (design notes of Java)", "url": "https://raw.githubusercontent.com/openjdk/amber-docs/master/site/design-notes/patterns/exhaustiveness.md"},
  {"title": "What's new in Kotlin 2.2.0 (guards are stable)", "url": "https://kotlinlang.org/docs/whatsnew22.html"},
  {"title": "Sealed classes and interfaces (Kotlin documentation)", "url": "https://kotlinlang.org/docs/sealed-classes.html"},
  {"title": "FilterChain.java (Jakarta Servlet)", "url": "https://raw.githubusercontent.com/jakartaee/servlet/master/api/src/main/java/jakarta/servlet/FilterChain.java"},
  {"title": "Interceptor.kt (OkHttp)", "url": "https://raw.githubusercontent.com/square/okhttp/master/okhttp/src/commonJvmAndroid/kotlin/okhttp3/Interceptor.kt"}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/pat09_stage.py)
from pat09_stage import STAGE
L["stage"] = STAGE
save(L, 6)
