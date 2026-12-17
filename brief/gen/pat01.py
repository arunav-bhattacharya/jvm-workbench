"""Lesson pat-01, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/pat01.py

Each output and each compiler message in this lesson comes from a run or a compile of a lab demo on the test Mac
(Apple M2 Max, 12 cores, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21, Gradle with --offline). The runs are listed in
brief/retrofit/pat-01.md.
"""
import json, pathlib, re, sys, textwrap
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, compare, figure, sequence

UNIT = "l01"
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

# ------------------------------------------------------------------ part 1
S0 = """Learn the problem that a pattern solves. Then use the smallest feature of your language that solves it. A design pattern is a name for a design problem that comes back, together with the shape of its solution.

Four authors wrote down 23 patterns in 1994, in the book *Design Patterns*. People call the authors the Gang of Four (GoF). Their examples were in C++ and Smalltalk.

The name is the part that stays useful. A person on your team says: "Put an adapter around the old warehouse program." That is a full design in a few words. A pattern is not a class that you copy.

The languages changed after 1994. So who writes a pattern now? Three groups:

- The language has it. A strategy, an algorithm that you give to other code, was an interface and some classes. It is now a lambda. A singleton is an `enum` in Java and an `object` in Kotlin.
- A library has it. An observer, code that gets news of a change, is a `Flow` in Kotlin.
- You write it. An adapter or a facade is a decision about the parts of your own program. No language feature makes that decision.

You already use patterns of the JDK. `PatternsYouAlreadyUse` prints six lines, and one of them surprises many people. On """ + MACHINE + """, it printed:

```text
2. 127 == 127 (boxed):          true
3. 128 == 128 (boxed):          false
```

`Integer.valueOf` keeps one shared object for each number from -128 to 127. That is the pattern Flyweight. The number 128 is outside, so each box is a new object.

Each lesson of this track uses one program: the orders of a corner shop. Its first need is a price list that each part of the program can read.

Next action: do the box below, and write the six lines before you run the file."""
def boxes(wide):
    label = ("Boxed numbers as variables and objects. For 127, the variables a and b point to one shared object, so a == b is true. "
             "For 128, the variables c and d point to two objects with the same value, so c == d is false.")
    def draw(names, n, result):
        def d(s, x, y):
            for i, v in enumerate(names):
                s.card(x + i * 170, y, 150, 38, f"{v} = {n}", "sky")
            if n == 127:
                s.line(x + 75, y + 41, x + 124, y + 78, "ln", True).line(x + 245, y + 41, x + 196, y + 78, "ln", True)
                s.card(x + 60, y + 84, 200, 46, "Integer 127", "acc", sub="one shared object")
            else:
                for c in (75, 245):
                    s.line(x + c, y + 41, x + c, y + 78, "ln", True)
                    s.card(x + c - 75, y + 84, 150, 46, "Integer 128", "lilac", sub="a new object")
            s.text(x + 160, y + 156, result, "lbl")
        return d
    return compare(label, 164, ("127, a shared number", draw("ab", 127, "a == b is true")), ("128, outside the range", draw("cd", 128, "c == d is false")), wide)

FIG0 = figure("The JDK shares one object for 127 and makes two for 128: that is the pattern Flyweight",
              "Two variables for each number. An arrow goes from a variable to its object, and `==` asks if it is the same object.",
              boxes(True), boxes(False),
              "From lines 2 and 3 of `PatternsYouAlreadyUse` on the test Mac. `Integer.valueOf` shares the objects from -128 to 127.")

# ------------------------------------------------------------------ part 2 (the video is at this index)
S1 = """Do not make a lazy singleton with a plain null check. Two threads can both see `null`, and each one builds an object.

A singleton is a class with one instance and one way to get it. `Runtime` in the JDK is one: its documentation says that a Java application has a single instance of it. In the shop, the price list is one. Its load is slow, because it reads a file. So we want to build it at the first request, and not before. Most of us write this first:

""" + pair(jv("LazyRaceDemo", "static PriceList racy;", "return racy;") + "\n}", kt("LazyRaceDemo", "private var racy", "return racy!!") + "\n}") + """

A thread is a path of work that runs at the same time as other ones. The shop has one for each order. Thread A reads the field and sees `null`. Before A finishes its load, thread B reads the field and sees `null` too. Now there are two price lists. This is the check-then-act race from the lesson on race conditions.

`LazyRaceDemo` sends eight threads at the same moment, and the load takes 20 ms. On the test Mac, each of four runs printed:

```text
racy check-then-act: constructor ran 8 time(s), callers saw 8 instance(s)
holder idiom       : constructor ran 1 time(s), callers saw 1 instance(s)
```

Is a fast load safe? No. With the argument `fast`, the load takes no time, and the racy code gets 1,000 rounds. In three runs, 130, 141 and 176 rounds built more than one price list. So a test with one round usually passes, and the error stays in the program.

The video shows the same race with a town hall: one building that each person knows. The second line of the output is the repair, and the part after this one explains it.

A null check cannot promise one instance. The JVM or a lock must promise it.

Next action: run the box below, first with the slow load and then with `fast`."""
def race(wide):
    label = ("Thread A, the field and thread B, from the top to the bottom. Thread A reads null from the field, and it starts its load of 20 milliseconds. Thread B reads null too, "
             "because the field is still empty. Thread A stores list 1. Then thread B stores list 2 over it. Two lists exist.")
    return sequence(label, [("Thread A", "sky"), ("The field", "lilac"), ("Thread B", "sky")] if wide else [("Thread A", "sky"), ("Field", "lilac"), ("Thread B", "sky")],
                    [("call", 0, 1, "reads null"), ("note", 0, ("builds list 1", "builds 1"), "stone", "20 ms"), ("call*", 2, 1, "reads null"),
                     ("call", 0, 1, "stores list 1"), ("call", 2, 1, "stores list 2")], wide)

FIG1 = figure("Thread B reads `null` before thread A stores its list, so two lists exist",
              "Two threads in the racy getter, from the top to the bottom. Each arrow is a read or a write of the field.",
              race(True), race(False),
              "The order that loses. With a load of 20 ms, all eight threads of `LazyRaceDemo` read `null` before the first store.")

# ------------------------------------------------------------------ part 3
S2 = """Put the instance in a static field of a class, and the JVM makes it one time. The JVM initializes a class at its first use, one thread does the work, and each other thread waits for it.

Java has two good forms. An `enum` with one constant is the short one. The holder idiom is the lazy one:

""" + pair(jv("FirstUse", "enum OrderNumbers {", "static String prefix()") + "\n}\n\n" + jv("FirstUse", "static final class PriceList {", "static String currency()") + "\n}",
           kt("FirstUse", "private object OrderNumbers {", 'fun prefix()') + "\n}\n\n" + kt("FirstUse", "private class HeldList", "fun currency()") + "\n    }\n}") + """

In Kotlin, `object` declares a class and its one instance together. `javap -p` on its class file shows a private constructor and the field `public static final OrderNumbers INSTANCE`. Java code calls `OrderNumbers.INSTANCE.next()`.

When does each form build its object? `FirstUse` calls a different static method first, and then the getter:

```text
static field, currency()     builds the object
holder, currency()           builds nothing
holder, getInstance()        builds the object
enum, prefix()               builds the object
```

So a static field, an `enum` and an `object` are built at the first use of the class, for any reason. The holder waits for `getInstance()`, because no other method touches `Holder`. A value in a Kotlin `companion object` acts as the static field: it is built with its class. Use the holder when the class has other static methods and the object is expensive. If not, use the `enum` or the `object`.

Can code make a second instance? `SecondInstance` tries with reflection and with serialization. A class with a private constructor gave a second object both times. The `enum` did not: reflection threw `Cannot reflectively create enum objects`, and serialization gave the same object. *Effective Java* calls the enum the preferred approach. A Kotlin `object` is not protected, and the two attacks gave a second object.

Next action: run the box below, and find the form that builds nothing at `currency()`."""
def held(wide):
    label = ("Thread A, the class Holder and thread B, from the top to the bottom. Thread A calls getInstance, and the JVM starts to initialize Holder for it. Thread B calls getInstance, and it waits. "
             "Holder builds list 1, one time. Then thread A gets list 1, and thread B gets the same list 1.")
    return sequence(label, [("Thread A", "sky"), ("The class Holder", "lilac"), ("Thread B", "sky")] if wide else [("Thread A", "sky"), ("Holder", "lilac"), ("Thread B", "sky")],
                    [("call", 0, 1, ("getInstance()", "asks first")), ("call", 2, 1, ("getInstance()", "asks too")), ("note", 2, "waits", "acc"),
                     ("note", 1, ("builds list 1", "builds list 1"), "stone", "one time"), ("reply", 1, 0, "list 1"), ("reply", 1, 2, ("the same list 1", "list 1"))], wide)

FIG2 = figure("The JVM lets one thread build the list, and the other thread waits and gets the same one",
              "The same two threads as in the race, with the class `Holder` in the middle. A dashed line is the list that comes back.",
              held(True), held(False),
              "The order is from the Java Language Specification, 12.4. Eight threads in `LazyRaceDemo`: the constructor ran one time, and each thread got the same list.")

# ------------------------------------------------------------------ part 4
S3 = """For a lazy value in each object, write `by lazy` in Kotlin, and double-checked locking in Java. The holder idiom cannot help here, because it has one static field for the full program.

Double-checked locking reads the field with no lock. Only when it is `null`, the thread takes the lock and reads again:

""" + pair(jv("DeliveryChargeDemo", "private final Object lock", "private volatile") + "\n\n" + jv("DeliveryChargeDemo", "@Override public long centsFor", "return t.getOrDefault") + "\n}",
           kt("DeliveryChargeDemo", "// by lazy is", "override fun centsFor")) + """

The second check stops the second load: a thread that waited at the lock finds the table there. `volatile` makes sure that a reader gets the full table. Without it, a thread can read a table that is not complete. The lesson on lazy init measured that: one build had 77 to 492 such tables in a round.

`by lazy` has three modes. `LazyModes` sends eight threads at each one, and the function takes 20 ms:

| Mode | The function ran | The threads saw |
|---|---|---|
| `SYNCHRONIZED`, the default | 1 time | 1 object |
| `PUBLICATION` | 8 times | 1 object |
| `NONE` | 8 times | 6 to 8 objects |

`PUBLICATION` takes no lock. Each thread runs the function, and the first stored value wins. The program looks correct, because each thread sees one map.

But what does the function do? If it opens a connection, eight connections are open, and seven have no owner. Use this mode only for a function with no side effect. Use `NONE` only when one thread reads the value.

What occurs when the load fails? The demo throws at the first read. The second read ran the function again and gave 450. A failure is not stored.

In Kotlin, do not write the double check by hand. The default of `by lazy` is the same thing, and it is correct.

Next action: run the box below, and read the line `PUBLICATION` two times."""
def gates(label, rows, wide):
    """A path with questions, from the top to the bottom. rows: (text, small text or None, hue, way out or None).
    A way out is (answer that leaves, text, small text, hue, answer that goes down). Each text can be a pair (wide, phone)."""
    pick = lambda t: t if t is None or isinstance(t, str) else t[0 if wide else 1]
    n = len(rows)
    if wide:
        h, gap = 44, 28
        s = Svg(700, n * (h + gap) - gap + 8, label)
        for i, (t, sub, hue, out) in enumerate(rows):
            y = 4 + i * (h + gap)
            s.card(14, y, 310, h, pick(t), hue, sub=pick(sub))
            if i < n - 1:
                s.line(169, y + h + 3, 169, y + h + gap - 4, "ln", True)
                if out:
                    s.text(181, y + h + 18, out[4], "cap sm", "start")
            if out:
                s.line(328, y + h / 2, 402, y + h / 2, "ln", True)
                s.text(363, y + h / 2 - 7, out[0], "cap sm")
                s.card(408, y, 278, h, pick(out[1]), out[3], sub=pick(out[2]))
        return s.svg()
    s = Svg(340, sum(106 if r[3] else 66 for r in rows) - 22 + 8, label)
    y = 4
    for i, (t, sub, hue, out) in enumerate(rows):
        s.card(10, y, 320, 44, pick(t), hue, sub=pick(sub))
        step = 106 if out else 66
        if out:
            s.line(76, y + 47, 76, y + 74, "ln").line(76, y + 74, 90, y + 74, "ln", True)
            s.card(96, y + 54, 234, 40, f"{out[0]}: {pick(out[1])}", out[3], "lbl sm", sub=pick(out[2]))
            s.text(42, y + 90, out[4], "cap sm", "start")
        if i < n - 1:
            s.line(36, y + 47, 36, y + step - 4, "ln", True)
        y += step
    return s.svg()

def double(wide):
    label = ("The path of one thread through double-checked locking, from the top to the bottom. 1: is the table null? The thread reads the field with no lock. "
             "If it is not null, the thread returns it: the fast path. If it is null, 2: the thread takes the lock. 3: is the table null again? If it is not null, a "
             "different thread loaded it, and the thread returns it. If it is null, 4: the thread loads the file and stores the table.")
    rows = [("1  Is the table null?", "a read with no lock", "stone", ("no", "Return it", "the fast path", "mint", "yes")),
            ("2  Take the lock", ("one thread at a time", "one thread at a time"), "butter", None),
            ("3  Is it null now?", "the second check, under the lock", "acc", ("no", "Return it", ("a different thread loaded it", "loaded by a different thread"), "mint", "yes")),
            ("4  Load the file, store the table", None, "sky", None)]
    return gates(label, rows, wide)

FIG3 = figure("The second check, under the lock, stops the second load",
              "The path of one thread through `centsFor`. A way to the right leaves with the table, and only the last step loads the file.",
              double(True), double(False),
              "The order is from the code of `DeliveryChargeDemo`. In `LazyModes`, the default of `by lazy` ran the function one time for eight threads.")

# ------------------------------------------------------------------ part 5
S4 = """Make one instance in `main`, and pass it to each class that needs it. Then you have one price list, and no code asks for a global one.

A safe singleton still has two problems. The first one: the need is hidden. `new GlobalPricer()` does not tell you that it reads a price list. The second one: a change stays. `PassItIn` has two small tests. The sale test sets the price of a loaf to 1 cent, and does not set it back:

```text
global list
  basket test, expects 900: 900
  sale test, 1 cent a loaf: 2
global list, the basket test again
  basket test, expects 900: 2
```

The basket test did not change, and its result did. The instance lives as long as the JVM, so the result depends on the order of the tests.

Now give the price list to the constructor, as an interface. This is dependency injection: an object gets what it needs, and does not look for it.

""" + pair(jv("PassItIn", "interface Prices", "interface Prices") + "\n\n" + jv("PassItIn", "static final class OrderPricer {", "return total;") + "\n    }\n}\n// in a test: new OrderPricer(code -> 450)",
           kt("PassItIn", "private fun interface Prices", "basket.entries.sumOf { (code, count) -> prices.priceOf(code) * count }") + "\n}\n// in a test: OrderPricer { 450 }") + """

Each test has its own prices in one lambda. The basket test gave 900 after the sale test. A framework such as Spring does this work for you: it makes one object of each class and gives it to the constructors.

When is a global singleton good? Use it for an object with no state, such as a comparator. Use it also for a thing that the JVM owns, such as `Runtime`. Pass in all that reads a file, uses the network or holds settings.

Next action: run the box below, and find the line that expects 900 and gets 2."""
def lists(wide):
    label = ("Two tests and their price lists. Global: the sale test and the basket test use the same price list. The sale test left a loaf at 1 cent, so the basket test gets 2, and it expects 900. "
             "Passed in: each test has prices of its own, 1 cent and 450 cents, and the basket test gets 900.")
    def draw(shared):
        def d(s, x, y):
            s.card(x, y, 150, 46, "The sale test", "sky", sub="sets 1 cent").card(x + 170, y, 150, 46, "The basket test", "sky", sub="expects 900")
            if shared:
                s.line(x + 75, y + 49, x + 120, y + 80, "ln", True).line(x + 245, y + 49, x + 200, y + 80, "ln", True)
                s.card(x + 40, y + 86, 240, 46, "One price list", "acc", sub="a loaf costs 1 cent now")
            else:
                for c, t in ((75, "a loaf: 1 cent"), (245, "a loaf: 450 cents")):
                    s.line(x + c, y + 49, x + c, y + 80, "ln", True)
                    s.card(x + c - 75, y + 86, 150, 46, "Its own prices", "lilac", sub=t)
            s.text(x + 160, y + 160, "The basket test gets " + ("2" if shared else "900"), "lbl")
        return d
    return compare(label, 168, ("A global list", draw(True)), ("A list that you pass in", draw(False)), wide)

FIG4 = figure("The same test gets 900, and then 2, because one list is global",
              "The two tests, and the prices that each one reads. Two loaves at 450 cents must give 900.",
              lists(True), lists(False),
              "From `PassItIn` and its Kotlin twin on the test Mac. Before the sale test, the basket test got 900 with the global list too.")

# ------------------------------------------------------------------ the record
DJ = """// (a) the holder idiom: lazy, and no lock in your code
final class PriceList {
    private PriceList() { }
    private static final class Holder { static final PriceList INSTANCE = new PriceList(); }
    static PriceList getInstance() { return Holder.INSTANCE; }
}

// (b) double-checked locking for a field of an object
private final Object lock = new Object();
private volatile Map<String, Long> prices;

Map<String, Long> prices() {
    Map<String, Long> p = prices;        // one volatile read
    if (p == null) {
        synchronized (lock) {
            p = prices;                  // the second check, under the lock
            if (p == null) prices = p = loadPrices();
        }
    }
    return p;
}"""
DK = """// (a) the holder of Kotlin: a private object in the companion (or make PriceList an object)
class PriceList private constructor() {
    companion object {
        private object Holder { val INSTANCE = PriceList() }
        fun getInstance(): PriceList = Holder.INSTANCE
    }
}

// (b) by hand, for practice
private val lock = Any()
@Volatile private var prices: Map<String, Long>? = null

fun prices(): Map<String, Long> {
    prices?.let { return it }             // one volatile read
    synchronized(lock) {
        prices?.let { return it }         // the second check, under the lock
        return loadPrices().also { prices = it }
    }
}
// in your own code, all of (b) is: val prices: Map<String, Long> by lazy { loadPrices() }"""
W1J = """class DeliveryCharge {
    long chargeCents(String district, int parcels) {
        long perParcel = Zones.getInstance().centsFor(district);   // global: reads the zones file
        return perParcel * parcels;
    }
}"""
W1K = """class DeliveryCharge {
    fun chargeCents(district: String, parcels: Int): Long {
        val perParcel = Zones.centsFor(district)                   // an object: reads the zones file
        return perParcel * parcels
    }
}"""
from pat01_uml import singleton as _singleton, holder as _holder, pass_in as _pass_in
UML1 = {"title": "Each client calls one static getter, and the class keeps the one instance",
        "lead": "The roles of Singleton in LazyRaceDemo, as a UML class diagram.",
        "svg": _singleton(True), "phone": _singleton(False),
        "caption": "An open arrow means: uses. `-` marks a private member, and `{static}` a member of the class. The constructor is private, so only racyGet() can make the object."}
UML2 = {"title": "Only the getter touches the holder, so the JVM builds the object at that call",
        "lead": "The holder idiom of FirstUse, and the enum with one constant.",
        "svg": _holder(True), "phone": _holder(False),
        "caption": "A dashed open arrow means: depends on. The JVM initializes Holder at the first call of getInstance(), and one thread does the work."}
UML4 = {"title": "The constructor asks for an interface, and main gives the object",
        "lead": "The roles of dependency injection in PassItIn, as a UML class diagram.",
        "svg": _pass_in(True), "phone": _pass_in(False),
        "caption": "A filled diamond means: has a field. A dashed line with a hollow triangle means: implements. OrderPricer knows only Prices, so a test gives its own lambda."}

L = {
 "id": "pat-01", "format": 2,
 "title": "Patterns in a modern language, and Singleton",
 "minutes": 65,
 "goal": "By the end, you can say what a design pattern is. You can build one lazy instance that is safe with many threads, in Java and in Kotlin. You can also replace a global singleton with an instance that you pass in.",
 "before": [{"id": "conc-03", "idea": "Check-then-act is a race: a second thread can come between the check and the act."},
            {"id": "jmm-05", "idea": "Double-checked locking needs a `volatile` field. If not, a thread can read an object that is not complete."}],
 "warmup": {
  "q": "A Kotlin program has `val prices by lazy(LazyThreadSafetyMode.PUBLICATION) { loadPrices() }`. Eight threads read `prices` for the first time together. What occurs?",
  "options": ["`loadPrices()` runs one time, because `lazy` always takes a lock", "`loadPrices()` can run eight times, and each thread gets the same value", "`loadPrices()` can run eight times, and each thread keeps its own value", "Seven of the threads get an exception, because the value is not there"],
  "answer": 1,
  "why": "`PUBLICATION` takes no lock. On the test Mac, the function ran 8 times, and the threads saw 1 object. The first stored value wins. The default mode, `SYNCHRONIZED`, ran the function 1 time."
 },
 "sections": [
  {"h": "A pattern is a name for a problem and its solution", "body": S0, "figure": FIG0,
   "refs": [{"title": "Design Patterns, the book of 1994 (Wikipedia)", "url": "https://en.wikipedia.org/wiki/Design_Patterns", "kind": "read"},
            {"title": "Pattern Matching for Java (Bierman and Goetz)", "url": "https://raw.githubusercontent.com/openjdk/amber-docs/master/site/design-notes/patterns/pattern-matching-for-java.md", "kind": "read"}],
   "try": {"title": "Find the patterns in the JDK", "minutes": 4,
    "steps": ["Open the file of the box. Write what each of the six lines will print.",
              "Run the command of the box from the `labs` folder, and compare.",
              "Give each line a name: singleton, flyweight, proxy (an object that stands before another one) or strategy."],
    "code": demo("PatternsYouAlreadyUse", "PatternsYouAlreadyUse"),
    "expect": "The lines give `true`, `true`, `false`, `true`, `[o-1, o-2]` and `[o-3, o-9]`. Line 1 is a singleton. Lines 2 to 4 are flyweights, and 128 is outside the cache. Line 5 is a proxy: the view reads the list behind it, and it is not a copy. Line 6 is a strategy: the comparator decides the order."}},
  {"h": "A null check builds eight price lists", "body": S1, "uml": UML1, "figure": FIG1,
   "refs": [{"title": "Runtime (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/lang/Runtime.html", "kind": "docs"}],
   "try": {"title": "Build eight singletons by accident", "minutes": 4,
    "steps": ["Write two numbers: how many lists will the racy getter build, and how many will the holder build?",
              "Run the command of the box, and compare.",
              "Add `-Pargs=fast` to the command, and run it. Write the number of wrong rounds."],
    "code": demo("LazyRaceDemo", "LazyRaceDemo"),
    "expect": "The racy getter builds 8 lists, and the holder builds 1. With `fast`, the test Mac gave 130 to 181 wrong rounds of 1,000, in Java and in Kotlin. Your number can be different. If it is 0, the error is still in the code, and the timing hid it."}},
  {"h": "Let the JVM build the one instance", "body": S2, "uml": UML2, "figure": FIG2,
   "refs": [{"title": "Initialization of classes (Java Language Specification, 12.4)", "url": "https://docs.oracle.com/javase/specs/jls/se25/html/jls-12.html#jls-12.4", "kind": "docs"},
            {"title": "Object declarations (Kotlin documentation)", "url": "https://kotlinlang.org/docs/object-declarations.html", "kind": "docs"}],
   "try": {"title": "Find the moment of the build", "minutes": 5,
    "steps": ["Open the file of the box. For each of the six calls of `say`, write if it builds the object.",
              "Run the command of the box, and compare.",
              "Run `./gradlew :patterns:demo -Pmain=workbench.patterns.l01.SecondInstance`. Then run its twin `SecondInstanceKt`, and count the lines with `a second object`."],
    "code": demo("FirstUse", "FirstUse"),
    "expect": "`currency()` builds the object of the static field, and not the object of the holder. The second call of `getInstance()` builds nothing. `SecondInstance` has two lines with `a second object` in Java. In Kotlin it has four: two for `object` and two for `data object`. The `enum` lines never have it."}},
  {"h": "One lazy field in each object", "body": S3, "figure": FIG3,
   "refs": [{"title": "LazyThreadSafetyMode (Kotlin API)", "url": "https://kotlinlang.org/api/core/kotlin-stdlib/kotlin/-lazy-thread-safety-mode/", "kind": "docs"}],
   "try": {"title": "Count the runs of the lazy function", "minutes": 5,
    "steps": ["Open the file of the box. Write two numbers for each mode: the runs of the function and the objects.",
              "Run the command of the box, and compare.",
              "Add `trial(LazyThreadSafetyMode.NONE)` at the end of `main`. In Java, add `trial(\"NONE\", UnsafeLazy::new);`. Run it three times."],
    "code": demo("LazyModesJava", "LazyModes", first="kotlin"),
    "expect": "`SYNCHRONIZED` ran the function 1 time, and `PUBLICATION` ran it 8 times. Both gave 1 object. The new line gave `initializer ran 8 time(s)`, with 6, 7 or 8 objects on the test Mac. It gave no warning and no exception."}},
  {"h": "Pass the one instance in", "body": S4, "uml": UML4, "figure": FIG4,
   "try": {"title": "One test breaks the other one", "minutes": 4,
    "steps": ["Open the file of the box. Write the number of each line before you run it.",
              "Run the command of the box, and compare.",
              "In `main`, move the first `basketTest();` below `saleTest();`, and run. Then put it back."],
    "code": demo("PassItIn", "PassItIn"),
    "expect": "The global list gives 900, 2 and 2. The list passed in gives 2 and 900. With the line moved, each result of the global list is 2, so the first basket test fails too. No line of `GlobalPricer` changed."}}
 ],
 "analogy": "Picture a shop that needs one price list. The list hangs in a small room with one door. Clerk A comes first, goes in, and writes the list. Clerk B comes at the same moment, and waits at the door. Then B reads the list that A wrote.\n\nThe room is the class `Holder`, the clerks are threads, and the JVM keeps the door. With no door, each clerk looks at the empty wall and writes a list. That is the null check.\n\nThe picture breaks in one place. Two clerks at an empty wall see each other, and they talk. Threads see only the field.",
 "in_your_world": "Search your service for `getInstance()`, and for a Kotlin `object` that reads a file or a setting. For each one, ask if a test can give it different data. If not, pass it in. Then search for `if (instance == null)` with no lock. A third search is `LazyThreadSafetyMode.PUBLICATION` with a function that opens a connection. In Spring or Quarkus, the container makes the one instance, so your class needs no singleton code.",
 "mistake": "The usual mistake is to test a lazy singleton one time and to trust the result. With a fast load, the racy getter was correct in more than 800 of 1,000 rounds on the test Mac. It fails when the load is slow and many orders come together.\n\nThe repair has two parts. Let the JVM, a lock or `by lazy` promise the one instance. In the test, start the threads together, make the load slow, and count the objects with `==`.",
 "compare": {
  "title": "A lazy table that loads one time, in Java and Kotlin",
  "java": {"title": "DeliveryChargeDemo.java", "src": jv("DeliveryChargeDemo", "static final class FileZones", "return t.getOrDefault") + "\n    }\n}"},
  "kotlin": {"title": "DeliveryChargeDemo.kt", "src": kt("DeliveryChargeDemo", "private class FileZones", "override fun centsFor") + "\n}"},
  "note": "The two classes do the same work. In the demo, eight orders came together, and each version read the zones file 1 time.\n\n`by lazy` replaces the `volatile` field, the lock and the second check. A Kotlin `object` replaces the holder, if its first use is the correct moment for the build.\n\nOne thing is the same: a global `object` that reads a file is as hard to test as a static singleton in Java."
 },
 "worked": {
  "title": "Change a global singleton into an object that you pass in",
  "steps": [
   {"say": "The shop has a delivery charge for each district. The charges are in a file, and a global singleton reads it. Before you read on, find the thing that stops a test of `chargeCents`.", "code": W1J, "lang": "java", "alt_code": W1K, "alt_lang": "kotlin"},
   {"say": "A test cannot give its own charges. Make the need visible: an interface, and a constructor that takes it. The test is now one line, and it gave 600.", "code": jv("DeliveryChargeDemo", "interface Zones", "long chargeCents") + "\n}\n// test: new DeliveryCharge(d -> 300).chargeCents(\"HARBOUR\", 2) gives 600", "lang": "java",
    "alt_code": kt("DeliveryChargeDemo", "private fun interface Zones", "fun chargeCents") + "\n}\n// test: DeliveryCharge { 300 }.chargeCents(\"HARBOUR\", 2) gives 600", "alt_lang": "kotlin"},
   {"say": "The program still wants one table, and a load at the first use. `main` makes one `FileZones` and passes it in. The table is a field of an object, so Java needs the double check. Kotlin needs one line.", "code": jv("DeliveryChargeDemo", "static final class FileZones", "return t.getOrDefault") + "\n    }\n}", "lang": "java",
    "alt_code": kt("DeliveryChargeDemo", "private class FileZones", "override fun centsFor") + "\n}", "alt_lang": "kotlin"},
   {"say": "Prove it with eight threads and a slow file. `DeliveryChargeDemo` counts the reads. In each of three runs, and in each language, the zones file was read 1 time. A district that is not in the file costs 400.", "code": jv("DeliveryChargeDemo", "CountDownLatch go", "System.out.println(\"OLD TOWN"), "lang": "java",
    "alt_code": kt("DeliveryChargeDemo", "val go = CountDownLatch", "println(\"OLD TOWN"), "alt_lang": "kotlin"}
  ]
 },
 "lab": {
  "title": "A price list that loads one time, and the test tool that proves it",
  "minutes": 15,
  "files": ["labs/patterns/src/main/java/workbench/patterns/l01/PriceList.java", "labs/patterns/src/main/java/workbench/patterns/l01/Contention.java"],
  "run": "./gradlew :patterns:test --tests 'workbench.patterns.l01.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, seven of ten failed: five with `UnsupportedOperationException`, and two because the loader ran too many times.",
   "Write `Contention.distinctInstances`. Start the threads behind two latches, `ready` and `go`. Put each result into its own place in an array.",
   "Join the threads, and count the different objects with `==`. Run the tests. Three of ten still fail, and one says that it expected 1 load and got 8.",
   "Repair `PriceList.prices()` with double-checked locking: a `volatile` field, a private lock object, and a second check. Keep the `Map.copyOf`.",
   "Run the tests until all ten pass. Then run them two more times."
  ],
  "hints": [
   "`Collections.newSetFromMap(new IdentityHashMap<>())` is a `Set` that compares with `==`. A `HashSet` counts eight empty lists as one.",
   "Read the `volatile` field into a local variable one time, and return the local variable.",
   "Write the field only after `loader.get()` returns. Then a load that throws leaves `null`, and the next call tries again."
  ],
  "done_when": "All ten tests in `SingletonTest` pass, in three runs."
 },
 "drill": {
  "title": "The holder and the double check from memory",
  "minutes": 5,
  "prompt": "Close this page. In the language that you use most, write (a) a lazy singleton `PriceList` with the holder idiom. Then write (b) a lazy field `prices: Map<String, Long>`, loaded by `loadPrices()`, with double-checked locking by hand. Compare with the answer. Did you write `volatile` (or `@Volatile`) and the second null check?",
  "answer": {"lang": "java", "src": DJ, "alt": {"lang": "kotlin", "src": DK}}
 },
 "recap": [
  "A pattern is a name for a problem that comes back and the shape of its solution. Use the smallest feature that solves it.",
  "A null check cannot promise one instance. Eight threads built eight price lists.",
  "The JVM initializes a class one time. An `enum`, a Kotlin `object` and the holder idiom use that.",
  "For a lazy field in an object, use `by lazy` in Kotlin, and double-checked locking with `volatile` in Java.",
  "Make one instance in `main`, and pass it in. Then a test can give its own, and no change stays for the next test."
 ],
 "quiz": [
  {"q": "The shop has `val warehouse by lazy(LazyThreadSafetyMode.PUBLICATION) { openConnection() }`. Eight orders come together. What can go wrong?",
   "options": ["The first caller stops, because it waits for its own lock", "A caller gets a connection that is not complete", "Eight connections open, and nobody closes seven of them", "The property stays `null` until the main thread reads it"],
   "answer": 2,
   "why": "`PUBLICATION` lets each thread run the function, and keeps the first stored value. In `LazyModes`, the function ran 8 times. Each run opens a connection. Remove the mode argument: the default runs the function one time."},
  {"q": "A Java class has a static method `currency()` and an expensive price list. The program calls `currency()` at its start, and perhaps never reads a price. Which form does not build the list too early?",
   "options": ["The holder idiom", "A `static final` field in the class", "An `enum` with one constant", "A `companion object` with a `val`"],
   "answer": 0,
   "why": "Only `getInstance()` touches `Holder`, so `currency()` builds nothing. In `FirstUse`, the static field, the `enum` and the `val` in the companion were built at the first call of any static method."},
  {"q": "Java code calls a Kotlin class with `companion object { fun of(cents: Long) = Price() }`. There is no annotation. What does the Java code write?",
   "options": ["`Price.of(100)`", "`Price.INSTANCE.of(100)`", "`new Price().of(100)`", "`Price.Companion.of(100)`"],
   "answer": 3,
   "why": "The function belongs to the companion object, and Java sees that object as the static field `Companion`. The short call does not compile: `cannot find symbol`. With `@JvmStatic` on the function, it compiles. `INSTANCE` is the field of an `object` declaration."},
  {"q": "A test passes alone and fails in the full suite. Its class reads `MessageCounter.INSTANCE.count(\"sent\")`. What is the best repair?",
   "options": ["Make the count `volatile`, because a thread reads an old value", "Pass the counter in, and give each test a new one", "Use the holder idiom, because the enum is built two times", "Add `synchronized` to `count`, because the tests run together"],
   "answer": 1,
   "why": "A global instance lives as long as the JVM, so the counts of an earlier test are still there. `PassItIn` shows the same error: 900 before the sale test, and 2 after it. The enum has one instance in each case."},
  {"q": "A double check has the lock and the second check, but its field is not `volatile`. What can go wrong?",
   "options": ["A thread can get an object that is not complete", "Two threads can each build an object", "The `synchronized` block can stop for ever", "The load runs again at each call"],
   "answer": 0,
   "why": "The second check still stops the second build. The fast path reads the field with no lock, so nothing links that read to the writes of the builder. The lesson on lazy init measured 77 to 492 such objects in a round, with only the C1 compiler.",
   "from": "jmm-05"}
 ],
 "flashcards": [
  {"front": "What is a design pattern, in one sentence?", "back": "A name for a design problem that comes back, together with the shape of its solution."},
  {"front": "Why is a plain null check not safe for a lazy singleton?", "back": "Two threads can both read `null` before one of them stores the object. Then each one builds its own."},
  {"front": "When does the holder idiom build its object?", "back": "At the first call of `getInstance()`, because only that method touches the class `Holder`."},
  {"front": "When do you need double-checked locking and not a holder?", "back": "When each object has its own lazy field. A holder has one static field for the full program."},
  {"front": "`by lazy(PUBLICATION)`: how many times can the function run?", "back": "One time for each thread that reads together. The first stored value wins, but the side effects occur each time."},
  {"front": "What does reflection do with the constructor of an `enum`?", "back": "It throws `IllegalArgumentException: Cannot reflectively create enum objects`."},
  {"front": "Why is an instance that you pass in better than `getInstance()`?", "back": "The constructor shows the need, a test gives its own instance, and no state goes from test to test."}
 ],
 "terms": [
  {"term": "Design pattern", "plain": "A name for a design problem that comes back, together with the shape of its solution."},
  {"term": "Singleton", "plain": "A class with one instance and one way to get it."},
  {"term": "Holder idiom", "plain": "A nested class with one static field for the instance. The JVM builds it at the first use."},
  {"term": "Double-checked locking", "plain": "Read a `volatile` field with no lock. If it is `null`, take the lock and read again."},
  {"term": "Object declaration", "plain": "A Kotlin `object`: a class and its one instance in one declaration."},
  {"term": "Lazy thread-safety mode", "plain": "The rule of `by lazy` for threads that read together: `SYNCHRONIZED`, `PUBLICATION` or `NONE`."},
  {"term": "Dependency injection", "plain": "An object gets what it needs through its constructor, and does not look for it."}
 ],
 "explain_back": {
  "prompt": "A person on your team wants to add `public static Settings getInstance()` with a plain `if (instance == null)`. Explain what you do instead, and why.",
  "answer": "The null check is a race. Two threads can both see `null`, and each one loads the settings. A correct lazy singleton removes the race, but the class is still global. A test cannot give its own settings, and a change in one test stays for the next one. I make `Settings` a plain class, build one in `main`, and pass it to the constructors. If it must load at the first use, I use `by lazy` in Kotlin, or double-checked locking with a `volatile` field in Java."
 },
 "deeper": {
  "minutes": 5,
  "body": "Java gets its own lazy constant. JDK 25 has `StableValue` as a preview API (JEP 502). JDK 26 changed its name to `LazyConstant` (JEP 526), and in JDK 27 it is still a preview (JEP 531). It promises at most one initialization, also with many threads. Not measured on the test Mac, because the labs compile for Java 21 and use no preview API. Source: the three JEPs.\n\nA Kotlin `data object` adds a readable `toString()` and its own `equals`. In `SecondInstance`, the second instance of a plain `object` was not equal to the first one. The second instance of a `data object` was equal with `==`. So the Kotlin documentation says: compare a `data object` with `==`, and never with `===`.\n\nBrian Goetz and Gavin Bierman wrote in a design note of 2018 that pattern matching makes Visitor \"almost completely unnecessary\". The lesson on Visitor in this track compares the two forms."
 },
 "sources": [
  {"title": "Object declarations (Kotlin documentation)", "url": "https://kotlinlang.org/docs/object-declarations.html"},
  {"title": "Initialization of classes (Java Language Specification, 12.4)", "url": "https://docs.oracle.com/javase/specs/jls/se25/html/jls-12.html#jls-12.4"},
  {"title": "Effective Java, item 3: the enum singleton (source code of the book)", "url": "https://raw.githubusercontent.com/jbloch/effective-java-3e-source-code/master/src/effectivejava/chapter2/item3/enumtype/Elvis.java"},
  {"title": "JEP 531: Lazy Constants (Third Preview)", "url": "https://openjdk.org/jeps/531"},
  {"title": "Pattern Matching for Java (Bierman and Goetz, design note)", "url": "https://raw.githubusercontent.com/openjdk/amber-docs/master/site/design-notes/patterns/pattern-matching-for-java.md"}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/pat01_stage.py)
from pat01_stage import STAGE
L["stage"] = STAGE
save(L, 6.0)
