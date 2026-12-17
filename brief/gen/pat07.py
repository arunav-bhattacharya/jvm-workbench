"""Lesson pat-07, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/pat07.py

Each output and each compiler message in this lesson comes from a run or a compile of a lab demo on the test Mac
(Apple M2 Max, 12 cores, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21, Gradle with --offline). The runs are listed in
brief/retrofit/pat-07.md.
"""
import json, pathlib, re, sys, textwrap
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, figure, iso
from flat import uml

UNIT = "l07"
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
S0 = """Take the one decision that changes, and pass it in as a function. The other code stays the same. This plan is Strategy.

The shop has three offers for a delivery. Most days it wants the cheapest one. For an urgent order, it wants the fastest one. The work is the same each time: put the offers in order, and take the first one. Only the question "which one goes first?" changes.

`sort` in the JDK has the same structure. It has the steps, and it asks you one question. Your answer is a comparator:

""" + pair("Comparator<Quote> cheapest = Comparator.comparingLong(Quote::priceCents);\nComparator<Quote> cheapestThenFastest = cheapest.thenComparingLong(Quote::minutes);\nquotes.stream().sorted(cheapestThenFastest)",
           "val cheapest = compareBy<CourierQuote> { it.priceCents }\nval cheapestThenFastest = cheapest.thenBy { it.minutes }\nquotes.sortedWith(cheapestThenFastest)") + """

The code that uses the decision, here `sorted`, is the context. You need no class for each rule, because a lambda or a method reference is the complete strategy.

On """ + MACHINE + """, `StrategyDemo` printed:

```text
cheapest: [Big Blue Vans, Pedal Post, Kestrel]
fastest: [Kestrel, Pedal Post, Big Blue Vans]
cheapest, then fastest: [Big Blue Vans, Kestrel, Pedal Post]
```

Pedal Post and Kestrel each cost 4.50. In the first line, they stay in the order of the list, because this sort is stable: it does not move equal items. In the third line, the second rule decides between them, and Kestrel needs only 20 minutes.

You know more strategies from the JDK. A `ThreadPoolExecutor` asks a `RejectedExecutionHandler` what to do with a task when the pool is full. `Collectors.groupingBy` asks your function for the group of each item.

A strategy must not remember anything. In a test, a comparator counted its calls and changed its answer with the number. The sort of the numbers 0 to 99 then started with 52, 78, 82, 3. There was no error message.

When is an interface with a name better than a lambda? Use one when the strategy has two methods, such as `book` and `track`. Use one also when the name says more: `PriceStrategy` is easier to read than `ToLongFunction<Parcel>`.

Next action: run the box below, and then add a fourth offer."""
L0 = ("Two lists with the same three offers. Left, with the rule cheapest: Big Blue Vans at 3.50, Pedal Post at 4.50 with 30 minutes, Kestrel at 4.50 with 20 minutes. "
      "Right, with the rule cheapest, then fastest: Big Blue Vans, Kestrel, Pedal Post. Kestrel moved up.")
def draw0(s, side, x, y, w):
    s.text(x + w / 2, y + 14, ["cheapest", "cheapest, then fastest"][side], "lbl")
    v, p, k = ("Big Blue Vans", "3.50, 90 minutes", "sky"), ("Pedal Post", "4.50, 30 minutes", "sky"), ("Kestrel", "4.50, 20 minutes", ["sky", "acc"][side])
    for i, (n, sub, hue) in enumerate((v, p, k) if side == 0 else (v, k, p)):
        s.text(x + 14, y + 53 + i * 54, str(i + 1), "lbl num", "start")
        s.card(x + 34, y + 26 + i * 54, w - 68, 46, n, hue, sub=sub)
FIG0 = figure("The second rule decides only between equal prices", "The same three offers, sorted with two strategies. Pedal Post and Kestrel have the same price.",
              two(L0, 188, True, draw0), two(L0, 188, False, draw0), "From `StrategyDemo` and its Kotlin twin on the test Mac. The code of the sort is the same for the two lists.")

# ------------------------------------------------------------------ part 2
S1 = """Before you change old code, write down what it does now. Run the old code and the new code with the same inputs, and compare each answer.

The price code of the shop is one long `if` and `else` chain. Each year, somebody added a special case. A bike costs 2.00, and 0.30 for each kilogram. Outside the Old Town are hills, so there it costs 0.10 more for each kilogram. A van costs 4.50. If the customer comes to the shop, it is free.

You want to make it shorter. 0.30 and 0.10 are 0.40, so one line looks sufficient:

""" + pair("200 + j.grams() * 40 / 1_000                              // new: one division\n200 + j.grams() * 30 / 1_000 + j.grams() * 10 / 1_000     // old: two divisions",
           "200L + j.grams * 40 / 1_000                               // new: one division\n200L + j.grams * 30 / 1_000 + j.grams * 10 / 1_000        // old: two divisions") + """

`PinDemo` compares the two with 30 parcels. On the test Mac, it printed:

```text
  bike, 999 g, Hilltop: old 238, new 239
one division: 30 parcels, 1 different
```

A division of integers cuts off the part after the point. The old code cuts two times, and the new line cuts one time. So 999 g costs one cent more.

A test that only records what old code does is a characterization test. It does not say that 238 is a good price. It says that 238 is the price now. Then the change of the code and the change of a price are two different decisions.

Select the inputs for their edges, and not for their number:

- 0 and 1.
- A number just below a full step, here 999.
- Each district rule, and each method of delivery.

With 1,000 g in place of 999 g, the same test found no difference. With each weight from 0 to 5,000 g, it found 2,550 differences in 30,006 parcels. So a full range is good when it is quick.

Next action: run the box below, and then repair the short version."""
L1 = ("The price of 999 grams outside the Old Town. Left, the old code makes two divisions: 2.00 plus 0.29 plus 0.09 gives 2.38. Right, the short code makes one division: 2.00 plus 0.39 gives 2.39, one cent more.")
def draw1(s, side, x, y, w):
    s.text(x + w / 2, y + 14, ["Old code: two divisions", "Short code: one division"][side], "lbl")
    if side == 0:
        c = (w - 16) / 3
        for i, (n, sub) in enumerate((("2.00", "start"), ("0.29", "from 29.97"), ("0.09", "from 9.99"))):
            s.card(x + i * (c + 8), y + 26, c, 46, n, "peach", sub=sub)
    else:
        c = (w - 16) / 3
        s.card(x, y + 26, c, 46, "2.00", "peach", sub="start")
        s.card(x + c + 8, y + 26, 2 * c + 8, 46, "0.39", "peach", sub="from 39.96")
    s.line(x + w / 2, y + 78, x + w / 2, y + 98, "ln", True)
    s.card(x + w / 2 - 80, y + 104, 160, 34, ["2.38", "2.39"][side], ["sky", "acc"][side])
FIG1 = figure("One division in place of two costs the customer one cent more", "The price of a parcel of 999 g by bike to Hilltop. Each division cuts off the part after the point.",
              two(L1, 148, True, draw1), two(L1, 148, False, draw1), "From `PinDemo` and its Kotlin twin on the test Mac: old 238, new 239.")

# ------------------------------------------------------------------ part 3
S2 = """If you own the full list of cases, write one `switch` with no `default`. If the list comes from outside, use a map from the case to its strategy.

The `if` chain now has a test, so you can give it a new form. There are two good ones:

""" + pair(jv("RouterDemo", "static final Map<Way", "Way.PICKUP, j -> 0"), kt("RouterDemo", "private val strategies", "Way.PICKUP to") + "\n)") + "\n\n" + pair(jv("RouterDemo", "static long priceSwitch", "};") + "\n}", kt("RouterDemo", "private fun priceWhen", "Way.PICKUP ->") + "\n}") + """

With three ways to deliver, the two give the same prices. The difference comes on the day when the shop buys a drone, and somebody adds `DRONE` to the enum.

The `switch` stops the build. `javac` says: `the switch expression does not cover all possible input values`. Kotlin says: `Add the 'DRONE' branch or an 'else' branch`. The message points at the line with no price.

The map compiles, and the program starts. The first parcel for the drone finds no strategy. Java throws a `NullPointerException`, because `Map.get` gave `null`. Kotlin throws `NoSuchElementException: Key DRONE is missing in the map.`, because `getValue` checks it.

So which one do you select?

- The enum is yours, and it is in the same program. That is a closed set. Use the `switch`.
- The names come from a settings file or from a plug-in. That is an open set. The compiler cannot know the names, so use the map.

If you use a map with an enum, check it when the program starts: does each constant have an entry? Then the error comes before the first customer.

You need no class for each way to deliver. The lambdas in the map are the strategies.

Next action: run the box below, and add the drone."""
L2 = ("What happens after DRONE is added to the enum. Left, with a switch: the build stops with an error, so the program does not start and no customer sees the problem. "
      "Right, with a map: the build is good, the program starts, and the first drone parcel gets an exception.")
def draw2(s, side, x, y, w):
    s.text(x + w / 2, y + 14, ["With a switch", "With a map"][side], "lbl")
    rows = [("Build", "error: no price for DRONE", "sky"), ("Start", "not possible", None), ("First drone parcel", "no customer sees it", None)] if side == 0 else \
           [("Build", "good", "mint"), ("Start", "good", "mint"), ("First drone parcel", "exception", "acc")]
    for i, (n, sub, hue) in enumerate(rows):
        s.card(x + 34, y + 26 + i * 68, w - 68, 46, n, hue or "stone", sub=sub)
        if i:
            s.line(x + w / 2, y + 26 + i * 68 - 18, x + w / 2, y + 26 + i * 68 - 5, "ln" if side else "ln-b", bool(side))
FIG2 = figure("The switch fails in the build, and the map fails at the first customer", "Somebody adds `DRONE` to the enum and forgets the price.".replace("`", ""),
              two(L2, 216, True, draw2), two(L2, 216, False, draw2), "From `RouterDemo` and its Kotlin twin on the test Mac, with a fourth constant in the enum.")

# ------------------------------------------------------------------ part 4
S3 = """Write the fixed steps one time in a base class, and let a subclass write the step that changes. This plan is Template Method.

A baker has one card for all bread: mix, knead, shape, bake. The card is the same each time, and the line "shape" is a blank. For each bread, the baker fills in the blank.

The shop does the same with its calls to the courier. Before each call, it writes a start line in the log. After each call, it writes an end line. The call in the middle changes:

""" + pair(jv("TemplateDemo", "abstract static class CourierCall", "protected abstract T doCall") + "\n}", kt("TemplateDemo", "abstract class CourierCall", "protected abstract fun doCall") + "\n}") + """

`execute` is the template method. `name` and `doCall` are hooks: methods that the base class calls and the subclass writes.

`TemplateDemo` runs two subclasses. `Book` gives a number, and `Cancel` throws an exception:

```text
  start book
  end   book
result: PP-1250
  start cancel
  end   cancel
error:  line busy
```

The end line is there in the two cases, because it is in `finally`. No subclass can forget it. `execute` is `final`, so a subclass cannot write its own version. `javac` refuses it: `overridden method is final`. In Kotlin, a method is final if you do not write `open`.

The JDK uses this plan for its collections. `Couriers` in the demo extends `AbstractList` and writes only `get` and `size`. `indexOf`, `reversed` and `toString` then work, because the base class builds them from these two hooks.

This has a price. A subclass depends on the steps of its parent. If a new version of the parent calls a hook two times or in a different order, the subclass can break, and nobody changed it. This is the problem of the fragile base class. So write down when each hook is called, and keep the number of hooks small.

Next action: run the box below, and then try to go around the steps."""
L3 = "The three steps of execute. The base class writes the start line. Then the subclass makes its call. Then the base class writes the end line, also after an exception."
F3 = [("Write the start line", "the base class", "stone"), ("Make the call", "the subclass: doCall()", "acc"), ("Write the end line", ("base class, in finally", "the base class, in finally"), "stone")]
FIG3 = figure("The base class has the steps, and the subclass fills one blank", "The path of one call of execute().", flow(L3, F3, True), flow(L3, F3, False),
              "In `TemplateDemo`, the third step ran after a good call and after an exception.")

# ------------------------------------------------------------------ part 5
S4 = """Do not call a hook from the constructor of a base class. The hook runs before the subclass has its fields.

`TemplateHookDemo` has a small change. The base class makes its label one time, in the constructor:

""" + pair(jv("TemplateHookDemo", "OutboundCall() {", "}"), kt("TemplateHookDemo", "private val label", "private val label")) + "\n\n" + pair(jv("TemplateHookDemo", "BookingCall(String courier)", "String name()"), kt("TemplateHookDemo", "class BookingCall", "override fun name") + "\n}") + """

You create a `BookingCall("Pedal Post")`. On the test Mac, the log shows:

```text
  start outbound booking via null
```

Java and Kotlin build an object from the top: first the part of the base class, and then the part of the subclass. So the base constructor calls `name()`, and the method of the subclass runs. But `courier` is still empty, because the constructor of the subclass has not started its own work.

Look at the Kotlin version. `courier` has the type `String`, and that type has no `null`. The program reads `null` from it, and the compiler gave no warning. The Kotlin documentation says why, and it gives the same rule: do not use open members in a constructor.

There are three repairs:

1. Make the label later, in `execute`. Then the object is complete. The box below does this.
2. Give the label to the base constructor as an argument.
3. In Java 25, set the field first, and then call `super()`. A small test with this order gave `booking via Pedal Post`. The labs compile for Java 21, and there `javac` says: `flexible constructors is not supported in -source 21`.

Use repair 1 or 2 if you can. They work in the two languages and in old versions.

Next action: run the box below, and then repair the label."""
L4 = ("A sequence with two parts of one object: BookingCall, the subclass, and OutboundCall, the base class. BookingCall calls super. OutboundCall calls name. BookingCall answers: booking via null. The base constructor ends. Only then does BookingCall set its field courier to Pedal Post.")
def seq5(wide):
    W = 700 if wide else 340
    s = Svg(W, 226, L4)
    cx, w, c, m = (W * 0.24, W * 0.76), (190 if wide else 140), "lbl" if wide else "lbl sm", "cap" if wide else "cap sm"
    for x, n, sub, hue in zip(cx, ("BookingCall", "OutboundCall"), ("the subclass", "the base class"), ("sky", "stone")):
        s.line(x, 52, x, 176 if x == cx[0] else 170, "ln-b")
        s.card(x - w / 2, 4, w, 46, n, hue, c, sub=sub)
    def msg(y, a, b, t, reply=False):
        d = 6 if cx[b] > cx[a] else -6
        s.line(cx[a] + d, y, cx[b] - d, y, "ln-r" if reply else "ln", True)
        s.text((cx[0] + cx[1]) / 2, y - 6, t, m)
    msg(78, 0, 1, "1  super()"), msg(106, 1, 0, "2  name()"), msg(134, 0, 1, '3  "via null"', True), msg(162, 1, 0, "4  constructor ends", True)
    s.card(W / 2 - 150, 182, 300, 36, "5  courier = Pedal Post, too late", "acc", c)
    return s.svg()
FIG4 = figure("The base class asks for the name before the subclass has it", "The steps of new BookingCall(\"Pedal Post\"), from the top to the bottom.", seq5(True), seq5(False),
              "From `TemplateHookDemo` and its Kotlin twin on the test Mac. The two names are two parts of one object.")

# ------------------------------------------------------------------ part 6
S5 = """Write the fixed steps as a function, and take the step that changes as a lambda. You then need no subclass. This plan is execute around.

The blank on the card of the baker becomes a parameter. `AroundDemo` writes the same log as part 4:

""" + pair(jv("AroundDemo", "static <T> T logged", "end   \" + name") + "\n    }\n}", kt("AroundDemo", "inline fun <T> logged", "end   $name") + "\n    }\n}") + """

You use this plan each day. `try` with resources opens a resource, runs your block and closes the resource. In Kotlin, `use`, `synchronized` and `measureTimeMillis` do the same with a lambda.

A function like this can go into a different one. Here the log is outside, and three attempts are inside:

""" + pair("logged(\"book\", () -> retrying(3, () -> lib.book(address)))", "logged(\"book\") { retrying(3) { lib.book(address) } }") + """

The demo printed one start line, one failed attempt and one end line. With `retrying` outside, it printed a start line and an end line for each attempt. It is the same choice as with two decorators.

The two languages have different limits:

- Java: `Supplier.get()` cannot throw an `IOException`. `javac` says: `unreported exception IOException; must be caught or declared to be thrown`. So the demo has its own interface `IoCall`.
- Kotlin: `inline` copies the function and your lambda to the place of the call. In the compiled class, `bookOrNull` makes no object for the lambda. And a `return` in the lambda can leave the full function `bookOrNull`.

When do you keep a Template Method? Keep it when there are many hooks that belong together, as in `AbstractList`. For one step, pass a function. A function also has no constructor, so the error of part 5 is not possible.

Next action: run the box below, and then change the order of the two functions."""
L5 = ("The same steps in two forms. Left, Template Method: the class CourierCall has the steps start, blank and end, and the subclass Book fills the blank. Right, execute around: the function logged has the steps start, body and end, and a lambda at the call fills the blank.")
def draw5(s, side, x, y, w):
    s.text(x + w / 2, y + 14, ["Template Method", "Execute around"][side], "lbl")
    s.rect(x, y + 26, w, 88, "card stone")
    s.text(x + 14, y + 48, ["The base class CourierCall", "The function logged"][side], "lbl", "start")
    c = (w - 28 - 16) / 3
    for i, n in enumerate(("start", ["doCall()", "body()"][side], "end")):
        s.card(x + 14 + i * (c + 8), y + 62, c, 38, n, "butter" if i == 1 else "stone")
    s.line(x + w / 2, y + 144, x + w / 2, y + 119, "ln", True)
    s.text(x + w / 2 + 12, y + 133, "fills the blank", "cap", "start")
    s.card(x + w / 2 - 110, y + 150, 220, 46, ["The class Book", "A lambda"][side], ["sky", "acc"][side], sub=["one class for each call", "written at the call"][side])
FIG5 = figure("The steps stay the same, and a lambda replaces the subclass", "The blank in the middle, filled in two ways.",
              two(L5, 206, True, draw5), two(L5, 206, False, draw5), "`TemplateDemo` has the left form, and `AroundDemo` has the right form. Their log lines are the same.")

# ------------------------------------------------------------------ the record
DJ = """static <T> T retrying(int attempts, Supplier<T> body) {
    for (int i = 1; ; i++) {
        try {
            return body.get();                  // the step of the caller
        } catch (RuntimeException e) {
            if (i == attempts) throw e;         // the last error goes to the caller
        }
    }
}"""
DK = """inline fun <T> retrying(attempts: Int, body: () -> T): T {
    var i = 1
    while (true) {
        try {
            return body()                       // the step of the caller
        } catch (e: RuntimeException) {
            if (i++ == attempts) throw e        // the last error goes to the caller
        }
    }
}"""
from pat07_uml import strategy as _strategy, template as _template
UML0 = {"title": "The context asks one interface, and each rule implements it",
        "lead": "The roles of Strategy in `StrategyDemo`, as a UML class diagram.".replace("`", ""),
        "svg": _strategy(True), "phone": _strategy(False),
        "caption": "A dashed line with a hollow triangle means: implements. An open arrow means: uses. The context knows only the interface, so a new rule needs no change in the context."}

UML3 = {"title": "The base class has the final method, and each subclass writes the hooks",
        "lead": "The roles of Template Method in `TemplateDemo`, and the same plan in the JDK.".replace("`", ""),
        "svg": _template(True), "phone": _template(False),
        "caption": "A solid line with a hollow triangle means: extends. `#` marks a protected hook, and `{final}` a method that no subclass can change."}

L = {
 "id": "pat-07", "format": 2,
 "title": "Strategy and Template Method",
 "minutes": 70,
 "goal": "By the end, you can pass one decision into code as a lambda. You can change an old `if` chain with no change in its answers. You can also select between a `switch` and a map, and replace a base class with one function that takes a lambda.",
 "before": [{"id": "fp-02", "idea": "A lambda is a value. You can keep it in a variable and pass it to a function."},
            {"id": "pat-02", "idea": "A `switch` with no `default` on a closed set stops the build when a case is missing."},
            {"id": "pat-05", "idea": "A decorator adds a rule around an object, and the order of two decorators matters."}],
 "warmup": {
  "q": "The shop has its delivery prices in an `EnumMap` from the way of delivery to a price rule. It has them also in a `switch` with no `default`. Somebody adds `DRONE` to the enum and builds. What happens?",
  "options": ["Both stop the build", "The `switch` stops the build, and the map fails later, at the first drone parcel", "The map stops the build, and the `switch` fails later", "Both compile, and a drone parcel costs 0"],
  "answer": 1,
  "why": "The compiler checks that a `switch` on an enum has each constant. It does not know which keys a map must have. `RouterDemo` showed the two results: a build error for the `switch`, and a `NullPointerException` for the map. Part 3 shows when the map is still the correct choice."
 },
 "sections": [
  {"h": "Pass the one decision that changes, and keep the rest", "body": S0, "uml": UML0, "figure": FIG0,
   "refs": [{"title": "Comparator (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/Comparator.html", "kind": "docs"}],
   "try": {"title": "Three rules for the same offers", "minutes": 4,
    "steps": ["Read the three offers in the file, and write the three lines that you expect. Then run the command.",
              "Add a fourth offer at the end of the list: `new Quote(\"Gull Express\", 350, 60)`. In Kotlin, it is `CourierQuote(\"Gull Express\", 350, 60)`.",
              "Write the three lines again, and run. Then undo the change."],
    "code": demo("StrategyDemo", "StrategyDemo"),
    "expect": "With the fourth offer, the first line is `[Big Blue Vans, Gull Express, Pedal Post, Kestrel]`. The second line is `[Kestrel, Pedal Post, Gull Express, Big Blue Vans]`. The third line is `[Gull Express, Big Blue Vans, Kestrel, Pedal Post]`."}},
  {"h": "Pin the old code before you change it", "body": S1, "figure": FIG1,
   "try": {"title": "Find the lost cent", "minutes": 5,
    "steps": ["Run the command of the box, and read the line with two spaces at the start.",
              "Change `999` to `1_000` in the list of weights, and run. Then change it back.",
              "Repair `oneDivision`: use two divisions, as in the version below it. Run until no parcel is different. Then undo the change."],
    "code": demo("PinDemo", "PinDemo"),
    "expect": "First: `one division: 30 parcels, 1 different`, with `old 238, new 239`. With 1,000 g, the test says `0 different`, and the error is still there. With two divisions, it says `0 different` with 999 g too."}},
  {"h": "A `switch` for a closed set, a map for an open one", "body": S2, "figure": FIG2,
   "refs": [{"title": "Conditions and loops: when (Kotlin documentation)", "url": "https://kotlinlang.org/docs/control-flow.html", "kind": "docs"}],
   "try": {"title": "Add the drone", "minutes": 5,
    "steps": ["Run the command of the box. Then add `DRONE` to the enum `Way`. Say which part fails and when, and run.",
              "Add the missing line: `case DRONE -> 990;` in Java, or `Way.DRONE -> 990` in Kotlin. Run again.",
              "Undo the two changes."],
    "code": demo("RouterDemo", "RouterDemo"),
    "expect": "First, three lines with equal prices: 275, 450 and 0. With `DRONE`, the build stops at the `switch`. With the missing line, the program prints `DRONE   switch=990` and then an exception, because the map has no entry. In Kotlin, the line starts with `DRONE   when=990`."}},
  {"h": "A base class with a blank", "body": S3, "uml": UML3, "figure": FIG3,
   "refs": [{"title": "AbstractList (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/AbstractList.html", "kind": "docs"}],
   "try": {"title": "Go around the steps", "minutes": 4,
    "steps": ["Run the command of the box, and find the end line after the error.",
              "Write a method `execute` in `Book`. In Java: `public String execute() { return \"x\"; }`. In Kotlin: `override fun execute() = \"x\"`.",
              "Run, and read the message. Then undo the change."],
    "code": demo("TemplateDemo", "TemplateDemo"),
    "expect": "`end   cancel` comes before `error:  line busy`. With the new method, the build stops. Java says `overridden method is final`. Kotlin says `'execute' in 'Book' is final and cannot be overridden.`"}},
  {"h": "A hook in a constructor reads an empty field", "body": S4, "figure": FIG4,
   "refs": [{"title": "Inheritance: derived class initialization order (Kotlin documentation)", "url": "https://kotlinlang.org/docs/inheritance.html", "kind": "docs"}],
   "try": {"title": "Repair the label", "minutes": 4,
    "steps": ["Run the command of the box, and find the word `null`.",
              "Delete the field `label`, and in Java also the constructor of `OutboundCall`. Make a local variable `label` at the start of `execute`.",
              "Run again. Then undo the change."],
    "code": demo("TemplateHookDemo", "TemplateHookDemo"),
    "expect": "First: `start outbound booking via null`, in the two languages. After the repair: `start outbound booking via Pedal Post`, because `name()` now runs on a complete object."}},
  {"h": "One function with a lambda replaces the base class", "body": S5, "figure": FIG5,
   "refs": [{"title": "Inline functions (Kotlin documentation)", "url": "https://kotlinlang.org/docs/inline-functions.html", "kind": "docs"}],
   "try": {"title": "Log outside, or attempts outside?", "minutes": 4,
    "steps": ["Run the command of the box, and count the start lines for 12 Mill Lane.",
              "In `bookOrNull`, put `retrying` outside and `logged` inside. Write the number of start lines that you expect, and run.",
              "Undo the change."],
    "code": demo("AroundDemo", "AroundDemo"),
    "expect": "First: one start line, `attempt 1: line busy`, and one end line. After the change: two start lines and two end lines, one pair for each attempt. The number is `PP-1250` in the two cases."}}
 ],
 "analogy": "Picture the counter of a shop. A parcel comes in, and the steps are always the same: weigh it, select a courier, book, put a label on. Only the selection changes, and the owner gives a new rule for it each day: \"today the cheapest\", \"today the fastest\". The rule is the strategy.\n\nNext door is a baker with one card for all bread. The card has the steps and one blank. A new helper fills in the blank for each bread. That is Template Method.\n\nLater, the baker keeps no helper for each bread. The customer says the shape at the counter, and the card stays the same. That is execute around.\n\nThe picture breaks in one place. An owner remembers that the van was late yesterday, and changes the rule. A strategy must not remember. With the same inputs, it must give the same answer.",
 "in_your_world": "Search your code for a base class with a constructor that calls an `abstract` or `open` method. Each one can read an empty field of its subclass.\n\nThen look for the longest `if` and `else` chain on one value. Do not change it. First write the test that runs it with 20 inputs on the edges, and keep its answers. That test is useful, also if you never change the chain.",
 "mistake": "The usual mistake is a `default` in a `switch` on your own enum. It looks safe. Then somebody adds a constant, the build is good, and the new case gets the price of the `default`.\n\nA `default` is correct when the value comes from outside, such as a name in a settings file. Then let it throw an exception, and do not let it guess.",
 "compare": {
  "title": "The same wrapper around a library that can fail",
  "java": {"title": "AroundDemo.java", "src": jv("AroundDemo", "@FunctionalInterface", "interface IoCall") + "\n\n" + jv("AroundDemo", "static String bookOrNull", "return ref") + "\n}"},
  "kotlin": {"title": "AroundDemo.kt", "src": kt("AroundDemo", "fun bookOrNull", "return ref") + "\n}"},
  "note": "The steps are the same, and three things are different.\n\nJava checks exceptions. `Supplier` has no `throws`, so a library with an `IOException` needs its own interface. Kotlin does not check exceptions.\n\nIn Java, a `return` in a lambda leaves only the lambda. The empty text goes through the two functions first, and then `bookOrNull` makes `null` from it. In Kotlin, `return null` in an inline lambda leaves `bookOrNull`. The `finally` still runs: the demo printed `end   book`.\n\nIn the compiled Java class, each lambda is an object. In the compiled Kotlin function, there is none. You can see it in the list of calls of an exception: the Kotlin list has no `logged` and no `retrying`."
 },
 "worked": {
  "title": "From an if chain to a strategy that the program selects one time",
  "steps": [
   {"say": "When the line of a courier is busy, the shop waits before it tries again. The name of the rule is in a settings file. Find two problems in this code before you read on.",
    "code": jv("BackoffDemo", "static Duration old(", "means \"fixed\"") + "\n}", "lang": "java",
    "alt_code": kt("BackoffDemo", "private fun oldWait", "means \"fixed\"") + "\n    }", "alt_lang": "kotlin"},
   {"say": "The code selects the rule again for each attempt. And a wrong name, such as `doubeling`, gives 200 ms for each attempt with no message. First give the decision a type with one method, and write each rule as a function that returns a lambda.",
    "code": jv("BackoffDemo", "interface Backoff", "return d.compareTo") + "\n        };\n    }\n}", "lang": "java",
    "alt_code": kt("BackoffDemo", "fun interface Backoff", "minOf(base") + "\n        }\n    }\n}", "alt_lang": "kotlin"},
   {"say": "Select the rule one time, when the program starts. The names come from a file, so this is an open set, and here a `default` is correct. It throws, so a wrong name stops the program at the start.",
    "code": jv("BackoffDemo", "static Backoff fromSettings", "};") + "\n}", "lang": "java",
    "alt_code": kt("BackoffDemo", "fun fromSettings", "else ->") + "\n}", "alt_lang": "kotlin"},
   {"say": "Now compare with the old code: three rules, and attempts 1 to 9. Run `./gradlew :patterns:demo -Pmain=workbench.patterns.l07.BackoffDemo`. It printed `same wait: 27 of 27`. For the wrong name, the old code gave 200 ms, and the new code gave `unknown courier.backoff: doubeling`. That change is on purpose, so write it in the description of your change.",
    "code": jv("BackoffDemo", "for (String policy", "equals(old(") + "\n    }\n}", "lang": "java",
    "alt_code": kt("BackoffDemo", "for (policy in", "== oldWait") + "\n    }\n}", "alt_lang": "kotlin"}
  ]
 },
 "lab": {
  "title": "The price code two times, and one function with a lambda",
  "minutes": 15,
  "files": ["labs/patterns/src/main/java/workbench/patterns/l07/DeliveryPrices.java", "labs/patterns/src/main/java/workbench/patterns/l07/Outbound.java"],
  "run": "./gradlew :patterns:test --tests 'workbench.patterns.l07.*'",
  "steps": [
   "Run the tests from the `labs` folder. All eight fail. Then read `LegacyPricer`, and do not change it: it is the specification.",
   "In `DeliveryPrices`, write `strategies` with an `EnumMap` and three lambdas. Then write `priceByMap` in one line.",
   "Write `priceBySwitch` with no `default`. Then write `cheapestThenFastest` with three rules. Five tests pass now.",
   "In `Outbound`, write `timed`. Read the clock, run the body, and put one line in the log each time, also after an exception.",
   "Run the tests until all eight pass."
  ],
  "hints": [
   "Keep the two divisions of the bike price apart, as `LegacyPricer` does. 999 g outside the Old Town costs 238, and not 239.",
   "`Comparator.comparingLong(Quote::priceCents).thenComparingLong(Quote::minutes).thenComparing(Quote::courier)` has the three rules.",
   "Start with `String outcome = \"ok\";`. In `catch (RuntimeException e)`, set it to `e.getClass().getSimpleName()` and write `throw e;`. Add the record in `finally`."
  ],
  "done_when": "All eight tests in `StrategyTemplateTest` pass."
 },
 "drill": {
  "title": "A retry function from memory",
  "minutes": 5,
  "prompt": "Close this page. Write `retrying(attempts, body)`. It runs `body` until one attempt is good, and it returns that result. After the last attempt, it throws the last exception again. In Kotlin, make it `inline`. Then say why you do not put a booking in it if the courier cannot recognize a second request for the same order.",
  "answer": {"lang": "java", "src": DJ, "alt": {"lang": "kotlin", "src": DK}}
 },
 "recap": [
  "A strategy is one decision that the caller passes in. A lambda or a comparator is sufficient, and it must not remember anything.",
  "Before you change old code, compare the old and the new version with inputs on the edges.",
  "For a closed set, use a `switch` with no `default`. For an open set, use a map, and check it at the start.",
  "In a Template Method, the base class has the steps and the subclass fills the blanks.",
  "Do not call a hook from a constructor. The fields of the subclass are still empty, in Kotlin too.",
  "For one step that changes, write a function that takes a lambda. Then you need no subclass."
 ],
 "quiz": [
  {"q": "The offers are in this order: Hilltop (3.00, 40 minutes), Gull (2.50, 75 minutes), Riverside (3.00, 25 minutes). You sort by price, and then by minutes. What is the result?",
   "options": ["Gull, Hilltop, Riverside", "Gull, Riverside, Hilltop", "Riverside, Hilltop, Gull", "Hilltop, Riverside, Gull"],
   "answer": 1,
   "why": "Gull has the lowest price. Hilltop and Riverside have the same price, so the second rule decides, and Riverside needs fewer minutes. Without the second rule, the sort keeps the order of the list, and Hilltop comes before Riverside."},
  {"q": "You must make a long price method shorter. It has no tests, and you are not sure that each price in it is correct. What do you do first?",
   "options": ["Correct the prices that look wrong, and then write tests for them", "Write tests from the price list on the website", "Make it shorter, and then ask a colleague to read it", "Compare the old and the new code with inputs on the edges, and keep each old answer"],
   "answer": 3,
   "why": "A characterization test records what the code does now, also the prices that look wrong. Then your change of the code cannot change a price by accident. A wrong price is a second decision, with its own change."},
  {"q": "The payment rules come from plug-ins, and each plug-in gives its name when the program starts. How do you find the rule for a name?",
   "options": ["With a map from the name to the rule, and an error for a name with no entry", "With a `switch` with no `default` on an enum of the names", "With a subclass for each name, and one method `execute`", "With a `switch` that has the most usual rule as its `default`"],
   "answer": 0,
   "why": "The set is open: the compiler cannot know the names. So a map is correct, and a missing name must be an error. A `default` that guesses gives a customer the wrong rule with no message."},
  {"q": "The constructor of a base class calls `size()`. The subclass writes it as `return items.size()`, and it sets `items` in its own constructor. What happens when you create the subclass?",
   "options": ["It works, because `items` is final", "The compiler refuses the call in the constructor", "A `NullPointerException`, because `items` is still `null`", "`size()` returns 0 for the empty object"],
   "answer": 2,
   "why": "The base constructor runs first, and it calls the method of the subclass. `items` has no value yet, so `items.size()` fails. In `TemplateHookDemo`, the field was only put in a text, so the result was the word `null` and no exception."},
  {"q": "Each way to deliver has a `DeliveryFee` in a map. Now no delivery can cost more than 8.00. You have the decorator `cappedAt(800)` from the lesson on Decorator. What is the best change?",
   "options": ["Write `Math.min` into each lambda of the map", "Put `cappedAt(800)` around each fee when you build the map", "Give each fee a base class with a template method", "Add a `default` with 8.00 to the `switch`"],
   "answer": 1,
   "why": "The map selects the rule, and the decorator adds one more rule around each of them. The cap is then in one place. With `Math.min` in each lambda, the next way to deliver can forget it.",
   "from": "pat-05"}
 ],
 "flashcards": [
  {"front": "What is a strategy in modern Java or Kotlin?", "back": "One decision that the caller passes in: a lambda, a method reference or a comparator."},
  {"front": "What is a characterization test?", "back": "A test that records what old code does now, also its errors. It shows that a change of the code changed no answer."},
  {"front": "You add a constant to an enum. What happens to a `switch` with no `default`, and to a map?", "back": "The `switch` stops the build. The map compiles and fails at the first use of the new constant."},
  {"front": "What is a hook in a Template Method?", "back": "A method that the base class calls at a fixed point and the subclass writes."},
  {"front": "The base constructor calls a hook that reads a field of the subclass. What does it read?", "back": "An empty field: `null`, 0 or false. Also in Kotlin, for a type with no `null`."},
  {"front": "What is execute around?", "back": "A function that does fixed steps before and after, and runs the lambda of the caller in the middle."},
  {"front": "Why can a Java `Supplier` not wrap a call that throws `IOException`?", "back": "`get()` has no `throws`. Write your own interface with `throws IOException`."}
 ],
 "terms": [
  {"term": "Strategy", "plain": "One decision that the caller passes into code that does the rest of the work."},
  {"term": "Context", "plain": "The code that uses a strategy, such as a sort that asks a comparator."},
  {"term": "Characterization test", "plain": "A test that records what old code does now, so that a change cannot move an answer by accident."},
  {"term": "Template Method", "plain": "A method in a base class with fixed steps. Subclasses write some of the steps."},
  {"term": "Hook", "plain": "A step that the base class calls and the subclass writes."},
  {"term": "Fragile base class", "plain": "A parent class where a change of the steps breaks subclasses that nobody changed."},
  {"term": "Execute around", "plain": "A function that does steps before and after the code that you give it."}
 ],
 "explain_back": {
  "prompt": "A colleague asks: \"Do we keep the delivery prices in a map or in a `switch`?\" Explain how you decide, and what each version does when somebody adds a new way to deliver.",
  "answer": "It depends on who owns the list. Our enum is a closed set in our own program, so I use a `switch` with no `default`. If somebody adds `DRONE`, the build stops at each `switch` with no price for it. If the names come from a settings file or a plug-in, the set is open. Then the compiler cannot know them, and a map is correct. With a map, a missing entry is an error only when a parcel needs it. So I check the map when the program starts. Before I change the old code, I compare the old and the new prices with inputs on the edges."
 },
 "deeper": {
  "minutes": 4,
  "body": "Strategy and State look the same in code: an object has a field with an interface, and it asks that field. The difference is who makes the change. With Strategy, the caller selects. With State, the object goes to its next state by itself. The lesson on State builds one.\n\nKotlin `inline` has two limits, from its documentation:\n\n- You cannot keep an inline lambda in a field or pass it on, because there is no object. Mark that parameter with `noinline`.\n- If the function runs the lambda in a different place, such as a nested object, mark it with `crossinline`. Then a `return` from the outer function is not possible.\n\nJava can also do execute around with no lambda. Write a class with the first step in the constructor and the last step in `close()`. Then use it in a `try` with resources. A checked exception goes through with no extra interface. But the caller must not forget the `try`."
 },
 "sources": [
  {"title": "Inline functions (Kotlin documentation)", "url": "https://kotlinlang.org/docs/inline-functions.html"},
  {"title": "Inheritance (Kotlin documentation)", "url": "https://kotlinlang.org/docs/inheritance.html"},
  {"title": "List.java, tag jdk-25-ga (OpenJDK)", "url": "https://raw.githubusercontent.com/openjdk/jdk/jdk-25-ga/src/java.base/share/classes/java/util/List.java"},
  {"title": "AbstractList.java, tag jdk-25-ga (OpenJDK)", "url": "https://raw.githubusercontent.com/openjdk/jdk/jdk-25-ga/src/java.base/share/classes/java/util/AbstractList.java"}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/pat07_stage.py)
from pat07_stage import STAGE
L["stage"] = STAGE
save(L, 5)
