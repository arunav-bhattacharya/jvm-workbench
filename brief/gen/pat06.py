"""Lesson pat-06, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/pat06.py

Each output and each compiler message in this lesson comes from a run or a compile of a lab demo on the test Mac
(Apple M2 Max, 12 cores, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21, Gradle with --offline). The runs are listed in
brief/retrofit/pat-06.md. The isometric scene is in brief/gen/iso/pat-06.js.
"""
import json, pathlib, re, sys, textwrap
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, figure, iso

UNIT = "l06"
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
S0 = """Give a group the same type as one item, and let the group ask its contents. Then one function works for an item, a box, and a box in a box. This plan is Composite.

The shop sells a breakfast box. It has bread for 2.50, jam for 3.00, and a small box with tea for 4.50. What does it cost?

A loop in a loop works for this box. With one more box inside, you need one more loop. A better plan has two types of goods and one question:

""" + pair(jv("CompositeDemo", "static long price", "};") + "\n}", kt("CompositeDemo", "private fun price", "is ShopGoods.Box") + "\n}") + """

An `Item` knows its price. An item is a leaf: nothing is in it. A `Box` does not know its price, so it asks each thing in it and adds the answers. Some of these things are boxes, and they do the same. A function that calls itself is recursive.

On """ + MACHINE + """, the demo printed:

```text
box: (bread 2.50 + jam 3.00 + (tea 4.50))
price: 1000 cents
a box of two breakfast boxes: 2000 cents
```

The last line needed no new code.

`Goods` is a sealed type, so the compiler knows each subtype, and the `switch` needs no `default`. Add a third type, `Deal`, and the build stops at each function that forgets it. `CompositeDemo` has two such functions, `price` and `describe`. `javac` gave two errors: `the switch expression does not cover all possible input values`.

This recursion has a limit. A box in a box, 1,000 levels deep, got its price. With 100,000 levels, the program stopped with `StackOverflowError`. If the tree comes from a user, check its depth first.

Next action: run the box below, and then add the type `Deal`."""
L0 = ("The breakfast box as a box with three parts. The big box costs 10.00. In it are bread for 2.50, jam for 3.00, and a small box for 4.50. In the small box is tea for 4.50.")
def tree(wide):
    if wide:
        s = Svg(700, 158, L0)
        s.rect(10, 4, 680, 148, "card sky")
        s.text(26, 27, "The big box asks each thing in it", "lbl", "start"), s.text(674, 27, "10.00", "lbl num", "end")
        w = 208
        for i, (n, v) in enumerate((("Bread", "2.50"), ("Jam", "3.00"))):
            s.card(26 + i * (w + 12), 44, w, 92, n, "peach", sub=v)
        x = 26 + 2 * (w + 12)
        s.rect(x, 44, w, 92, "card acc")
        s.text(x + 14, 66, "The small box", "lbl on-acc", "start"), s.text(x + w - 14, 66, "4.50", "lbl num on-acc", "end")
        s.card(x + 12, 80, w - 24, 44, "Tea", "peach", sub="4.50")
        return s.svg()
    s = Svg(340, 258, L0)
    s.rect(10, 4, 320, 250, "card sky")
    s.text(24, 27, "The big box asks", "lbl", "start"), s.text(316, 27, "10.00", "lbl num", "end")
    for i, (n, v) in enumerate((("Bread", "2.50"), ("Jam", "3.00"))):
        s.card(24, 40 + i * 54, 292, 44, n, "peach", sub=v)
    s.rect(24, 148, 292, 94, "card acc")
    s.text(38, 170, "The small box asks", "lbl on-acc", "start"), s.text(302, 170, "4.50", "lbl num on-acc", "end")
    s.card(36, 184, 268, 46, "Tea", "peach", sub="4.50")
    return s.svg()
FIG0 = figure("The big box adds three answers, and one of them comes from a box", "The breakfast box and its parts. Each number is the answer to one question: what do you cost?",
              tree(True), tree(False), "From `CompositeDemo` and its Kotlin twin on the test Mac: 1000 cents. The big box does not know that the third thing is a box.")

# ------------------------------------------------------------------ part 2
S1 = """Copy the list when you build a box. If you keep the list of the caller, the caller can change your box later.

A box of cardboard is closed with tape. A Java list is not. In `CompositeDemo`, the small box comes from the list `extras`. After the box is ready, somebody adds champagne to `extras`. With no copy in the box, the demo printed:

```text
after editing the source list: (bread 2.50 + jam 3.00 + (tea 4.50 + champagne 30.00))
```

A box that a customer already ordered costs 30.00 more, and no line of code touched the box.

One line repairs it. In Java, put the copy in the compact constructor of the record. It runs before the record keeps its values. In Kotlin, copy in the property:

""" + pair(jv("CompositeDemo", "record Box(List<Goods>", "}") + "\n}", kt("CompositeDemo", "class Box(contents", "val contents") + "\n}") + """

With the copy, the last line of the demo did not change: the small box has only tea.

Why is the Kotlin type `List` not sufficient? `List` has no method `add`, but it can be the same object as the `MutableList` of the caller. `toList()` makes a new list.

A tree from copies gives you two more things:

- No loop is possible. A box gets its contents when you build it, so a box cannot be in itself.
- Many threads can read it with no lock, because nobody writes to it. Part 6 uses that.

Next action: run the box below, and then delete the copy."""
L1 = ("The list of the caller has tea, and later champagne. Left, the box made a copy: it has tea, and it costs 4.50. Right, the box kept the list of the caller: it has tea and champagne, and it costs 34.50.")
def draw1(s, side, x, y, w):
    s.text(x + w / 2, y + 14, ["With the copy", "With no copy"][side], "lbl")
    s.card(x + 20, y + 26, w - 40, 46, "The list of the caller", "stone", sub="tea, and later champagne")
    if side:
        s.line(x + w / 2, y + 112, x + w / 2, y + 78, "ln", True)
        s.text(x + w / 2 + 12, y + 99, "keeps this list", "cap", "start")
    else:
        s.text(x + w / 2, y + 99, "no link after the copy", "cap")
    s.card(x + 20, y + 118, w - 40, 46, "The small box", ["sky", "acc"][side], sub=["tea: 4.50", "tea and champagne: 34.50"][side])
FIG1 = figure("With no copy, champagne goes into a box that is already sold", "The small box after somebody added champagne to the list of the caller.",
              two(L1, 174, True, draw1), two(L1, 174, False, draw1), "From `CompositeDemo` and its Kotlin twin on the test Mac, with the copy and without it.")

# ------------------------------------------------------------------ part 3
S2 = """Find the two things that change for different reasons. Put an interface between them, and let one side have a field with the other side. This plan is Bridge.

The shop sends two notices: "order 7781 is on its way" and "rye bread is sold out". Each one goes by text message or by email. With one class for each pair, you have `OnItsWaySms`, `OnItsWayEmail`, `SoldOutSms` and `SoldOutEmail`. A third channel, a postcard, costs two more classes. They are almost copies.

Think of a remote control and a TV. The remote says what you want: more sound. The TV knows how to do it. Nobody builds a new remote for each TV.

In the shop, the notice says the words, and the channel moves them:

""" + pair(jv("BridgeDemo", "interface Channel", "interface Channel") + "\n\n" + jv("BridgeDemo", "record SoldOut(", "public String send") + "\n}", kt("BridgeDemo", "fun interface NoticeChannel", "fun interface NoticeChannel") + "\n\n" + kt("BridgeDemo", "data class SoldOut(", "override fun send") + "\n}") + """

`BridgeDemo` printed four lines: two notices, each on two channels. With a postcard, it printed six lines, and no notice changed. In Kotlin, the postcard is one lambda.

Is this not an adapter? The structure is the same, and the moment is different:

- You plan a bridge before you write the code, because you know that two things will change.
- You write an adapter after that, because a class that you cannot change does not fit.

The two frequently meet. A channel is usually an adapter for the service of a different company. The worked example shows it.

When do you not need a bridge? If all notices go by email, only one side changes. Then a field with the mail server is sufficient.

Next action: run the box below, and add the postcard."""
L2 = ("Two notices and three channels. Left, one class for each pair: two rows with three classes each, so a postcard costs two new classes, and there are six. Right, with a bridge: two notices, one interface with the name Channel, and three channels. A postcard is one new class, and there are five.")
def draw2(s, side, x, y, w):
    s.text(x + w / 2, y + 14, ["One class for each pair", "With a bridge"][side], "lbl")
    cw, names = (w - 16) / 3, ("SMS", "Email", "Postcard")
    if side == 0:
        for r, n in enumerate(("On its way", "Sold out")):
            s.text(x, y + 40 + r * 62, n + ", by", "cap", "start")
            for c, m in enumerate(names):
                s.card(x + c * (cw + 8), y + 48 + r * 62, cw, 32, m, "stone" if c == 2 else "sky")
    else:
        for c, n in enumerate(("On its way", "Sold out")):
            s.card(x + c * (w / 2 + 4), y + 26, w / 2 - 4, 32, n, "sky")
            s.line(x + w / 4 + c * (w / 2), y + 60, x + w / 4 + c * (w / 2), y + 76, "ln", True)
        s.card(x, y + 81, w, 28, "Channel", "stone")
        for c, m in enumerate(names):
            s.line(x + c * (cw + 8) + cw / 2, y + 136, x + c * (cw + 8) + cw / 2, y + 114, "ln-b")
            s.card(x + c * (cw + 8), y + 140, cw, 32, m, "acc" if c == 2 else "mint")
    s.text(x + w / 2, y + 194, ["6 classes, and 2 of them are new", "5 classes, and 1 of them is new"][side], "cap")
FIG2 = figure("A third channel costs two classes for the pairs, and one with a bridge", "Two notices, and the postcard as the third channel.",
              two(L2, 204, True, draw2), two(L2, 204, False, draw2), "A dotted line means: this class implements `Channel`. In `BridgeDemo`, the new channel printed two more lines, and no notice changed.")

# ------------------------------------------------------------------ part 4
S3 = """Compare two boxed numbers with `equals` in Java, never with `==`. For small numbers, `==` gives the correct answer by accident, because the JDK shares the objects.

A painter of signs has one stencil for the letter A. The word BANANA uses it three times. A flyweight is such a stencil: one object that never changes, and many users share it.

Java has one that surprises people:

```java
Integer a = 127, b = 127;
Integer c = 128, d = 128;
a == b   // true
c == d   // false
```

```kotlin
val a: Any = 127; val b: Any = 127     // Any makes Kotlin box the number
val c: Any = 128; val d: Any = 128
a === b  // true: the same object?
c === d  // false
```

`Integer.valueOf` makes the object from the `int`. Its documentation says that it will "always cache values in the range -128 to 127". So 127 comes from a store of ready objects, and 128 is a new object each time.

On objects, `==` asks "is it the same object?", and not "is it the same value?". Now think of a stock check. The weight 2,500 g is in two maps, and the program compares them with `==`. On the test Mac, the answer was `false`. With 100 g, it was `true`. So the test with a small number passes, and the shop has the error.

In Kotlin, `==` calls `equals`, so this error needs `===`. For two values of type `Long?`, the compiler gives a warning.

The JDK has more flyweights. `FlyweightDemo` shows two:

- `Currency.getInstance("EUR")` gives the same object each time.
- Two equal string literals are one object. A text that comes from outside is a new object, and `intern()` gives you the shared one.

An enum constant is a flyweight too: each one exists one time.

Next action: run the box below, and write the five lines before you look."""
L3 = ("Four variables and the objects that they point to. Left, a and b have 127, and the two point to one object from the cache, so a == b is true. Right, c and d have 128, and each one points to its own object, so c == d is false.")
def draw3(s, side, x, y, w):
    s.text(x + w / 2, y + 14, ["The value is 127", "The value is 128"][side], "lbl")
    for c, n in enumerate(("a", "b") if side == 0 else ("c", "d")):
        cx = x + w * (0.25 + 0.5 * c)
        s.card(cx - 34, y + 26, 68, 32, n, "sky")
        tx = cx if side else x + w / 2 + (-30 if c == 0 else 30)
        s.line(cx, y + 62, tx, y + 98, "ln", True)
        if side:
            s.card(cx - 70, y + 104, 140, 34, "Integer 128", "stone")
    if side == 0:
        s.card(x + w / 4 - 70, y + 104, w / 2 + 140, 34, "Integer 127, shared", "acc")
    s.text(x + w / 2, y + 160, ["a == b is true", "c == d is false"][side], "cap")
FIG3 = figure("With 127, two variables point to one object, and with 128 to two", "The same two lines of Java, with a small number and with a larger one.",
              two(L3, 170, True, draw3), two(L3, 170, False, draw3), "From `FlyweightDemo` on the test Mac. The cache has -128 to 127. A JVM option can make it larger, so do not build on it.")

# ------------------------------------------------------------------ part 5
S4 = """Write one method `of` that gives the shared object for a key, and make the look and the put one step with `computeIfAbsent`.

Thousands of order lines name one of a few hundred products. The shop wants one `Product` object for each code. So the constructor is private, and `of` is the only way in. The objects are in a pool: a map from the code to the object.

This version of `of` looks correct:

""" + pair(jv("PoolRace", "static Product lookThenPut", "return found;") + "\n}", kt("PoolRace", "private fun lookThenPut", "pool[code] ?:")) + """

Two threads can ask for the same new code at the same time. Each thread looks, and each thread finds nothing. Then each thread builds an object. `computeIfAbsent` does the look and the put as one step for the key, so the second thread waits for the object of the first one:

""" + pair(jv("PoolRace", "static Product oneStep", "return pool.compute") + "\n}", kt("PoolRace", "private fun oneStep", "pool.computeIfAbsent")) + """

In `PoolRace`, eight threads ask for 1,000 codes. The correct number is 1,000 objects. On the test Mac, the first version built 1,001 to 1,012 in eight runs. The second version built 1,000 each time. Your number can be different.

The error is rare, so a short test can miss it. And it is not only a memory problem: with two objects for one code, `==` is false again.

Two rules for a pool:

1. The objects must never change. All users see each change.
2. The set of keys must have a limit. A catalog is good. Names that customers type are not: the pool keeps each one while the program runs.

Is the full set known when you compile? Then write an enum, and no pool.

Next action: run the box below three times, and compare the numbers."""
L4 = ("A sequence with two threads and a pool. Thread 1 looks for the code T-7 and finds nothing. Thread 2 looks for T-7 and finds nothing too. Thread 1 puts object 1. Thread 2 puts object 2. The pool built two objects for one code.")
def seq4(wide):
    W = 700 if wide else 340
    s = Svg(W, 262, L4)
    cx, w, c = (W * (0.17 if wide else 0.16), W / 2, W * (0.83 if wide else 0.84)), (150 if wide else 92), "lbl" if wide else "lbl sm"
    for x, name, hue in zip(cx, ("Thread 1", "The pool", "Thread 2"), ("mint", "butter", "mint")):
        s.line(x, 38, x, 220, "ln-b")
        s.card(x - w / 2, 4, w, 32, name, hue, c)
    def msg(y, a, b, t, reply=False):
        d = 6 if cx[b] > cx[a] else -6
        s.line(cx[a] + d, y, cx[b] - d, y, "ln-r" if reply else "ln", True)
        s.text((cx[a] + cx[b]) / 2, y - 6, t, "cap" if wide else "cap sm")
    msg(62, 0, 1, "get T-7"), msg(86, 1, 0, "nothing", True)
    msg(112, 2, 1, "get T-7"), msg(136, 1, 2, "nothing", True)
    msg(168, 0, 1, "put object 1"), msg(200, 2, 1, "put object 2")
    s.card(W / 2 - 105, 226, 210, 32, "2 objects for one code", "acc", c)
    return s.svg()
FIG4 = figure("Two threads look before one of them puts, so each one builds an object", "One bad order of the steps in `lookThenPut`, from the top to the bottom.".replace("`", ""),
              seq4(True), seq4(False), "`PoolRace` counts the objects. With `computeIfAbsent`, the look and the put are one step, so this order is not possible.")

# ------------------------------------------------------------------ part 6
S5 = """Keep in the shared object only what is the same for all users. Each order keeps its own details.

The shop sells the same breakfast box all day. It builds the tree of part 1 one time, and each order points at it. So where does the name of the customer go?

A colleague adds a field `orderedBy` to the shared box. `SharedBoxDemo` does it for the orders of Ana and Ben:

```text
name in the box:   Ben, Ben
```

The order of Ana now has the name Ben. There is one box, so there is one field, and the last write wins. With the name in the order, the demo printed:

```text
name in the order: Ana 1000, Ben 2000
one box for both:  true
```

""" + pair(jv("SharedBoxDemo", "record Order(", "long price() { return boxes") + "\n}", kt("SharedBoxDemo", "data class BoxOrder(", "val price") + "\n}") + """

The two parts have names:

- Intrinsic state is in the shared object: the contents and the prices.
- Extrinsic state belongs to one use: the customer, the address, the number of boxes. The order keeps it, or the caller gives it as an argument.

Think of the stencil. The shape of the A is in it. The place and the color of each letter are not.

Can many threads use the box at the same time? Yes, with no lock. Its fields are final, its list is a copy, and nobody writes to it. Put it in a `static final` field, and each thread sees the complete box. The lesson on immutable objects in the concurrency track shows why.

Next action: run the box below, and then give the box a second name."""
ISO5 = iso("pat-06", "shared")   # the scene is in brief/gen/iso/pat-06.js
FIG5 = figure("Two orders point at one box, and the names are outside it", "The box has what is the same for each order. Each order slip has its own name, address and number.", ISO5["svg"], ISO5["phone"],
              "From `SharedBoxDemo` and its Kotlin twin on the test Mac: the two orders have the same box object.", legend=ISO5["legend"])

# ------------------------------------------------------------------ the record
DJ = """sealed interface Goods permits Item, Box {}
record Item(String name, long cents) implements Goods {}
record Box(List<Goods> contents) implements Goods {
    Box { contents = List.copyOf(contents); }         // a copy of the list of the caller
}

static long price(Goods g) {
    return switch (g) {                                // no default
        case Item i -> i.cents();
        case Box b -> b.contents().stream().mapToLong(x -> price(x)).sum();
    };
}"""
DK = """sealed interface Goods {
    data class Item(val name: String, val cents: Long) : Goods
    class Box(contents: List<Goods>) : Goods {
        val contents: List<Goods> = contents.toList()   // a copy of the list of the caller
    }
}

fun price(g: Goods): Long = when (g) {                  // no else
    is Goods.Item -> g.cents
    is Goods.Box -> g.contents.sumOf { price(it) }
}"""
from pat06_uml import composite as _composite, bridge as _bridge, flyweight as _flyweight
UML0 = {"title": "An item and a box have one type, and a box has a list of that type",
        "lead": "The roles of Composite in CompositeDemo, as a UML class diagram.",
        "svg": _composite(True), "phone": _composite(False),
        "caption": "A dashed line with a hollow triangle means: implements. A filled diamond means: has. The client knows only Goods, so one function prices an item and a box."}

UML2 = {"title": "Each side has its own interface, and one field joins them",
        "lead": "The roles of Bridge in BridgeDemo, as a UML class diagram.",
        "svg": _bridge(True), "phone": _bridge(False),
        "caption": "A dashed triangle means: implements. A filled diamond means: has. The field channel is the bridge, so a new channel needs no new notice."}

UML4 = {"title": "One method gives the shared object, and the pool keeps one for each code",
        "lead": "The roles of Flyweight in FlyweightDemo, as a UML class diagram.",
        "svg": _flyweight(True), "phone": _flyweight(False),
        "caption": "An open arrow means: uses, and a dashed arrow means: shares. A filled diamond means: has. The minus sign marks the private constructor, so of is the only way in."}

L = {
 "id": "pat-06", "format": 2,
 "title": "Composite, Bridge and Flyweight",
 "minutes": 65,
 "goal": "By the end, you can build a tree of goods that one function prices, and separate two things that change for different reasons. You can also share one object between many users and threads, and find the error of `==` on boxed numbers.",
 "before": [{"id": "pat-02", "idea": "A sealed type has a fixed list of subtypes. A `switch` on it needs no `default`."},
            {"id": "pat-04", "idea": "An adapter makes a class that you cannot change fit your own interface."},
            {"id": "conc-11", "idea": "Threads can read an object with no lock if nobody writes to it."}],
 "warmup": {
  "q": "In Java, you write `Integer a = 127, b = 127;` and `Integer c = 128, d = 128;`. What do `a == b` and `c == d` give with the default settings of the JVM?",
  "options": ["true and true", "true and false", "false and false", "The code does not compile"],
  "answer": 1,
  "why": "`FlyweightDemo` printed `true` for 127 and `false` for 128. `Integer.valueOf` always shares the objects from -128 to 127. For 128, it made two objects with the same value, and `==` asks for the same object. Part 4 shows where this error hides."
 },
 "sections": [
  {"h": "A box asks its contents, so one function prices the tree", "body": S0, "uml": UML0, "figure": FIG0,
   "refs": [{"title": "Sealed classes and interfaces (Kotlin documentation)", "url": "https://kotlinlang.org/docs/sealed-classes.html", "kind": "docs"}],
   "try": {"title": "Add a third type of goods", "minutes": 4,
    "steps": ["Write the price of the box and of the box with two boxes. Then run the command, and compare.",
              "Add a type. In Java: `record Deal(Goods inside, long max) implements Goods {}`, and `Deal` after `permits Item, Box`. In Kotlin: `data class Deal(val inside: ShopGoods, val max: Long) : ShopGoods`.",
              "Run again, and count the errors. Then undo the change."],
    "code": demo("CompositeDemo", "CompositeDemo"),
    "expect": "The first run prints `price: 1000 cents` and `2000 cents`. With the third type, the build stops with two errors, one in `price` and one in `describe`. Kotlin says: `'when' expression must be exhaustive. Add the 'is Deal' branch or an 'else' branch.`"}},
  {"h": "Copy the list, and nobody can change a sold box", "body": S1, "figure": FIG1,
   "try": {"title": "Open the box again", "minutes": 3,
    "steps": ["Run the command of the box, and read the last line.",
              "Delete the copy. In Java, delete the line with `List.copyOf`. In Kotlin, change `= contents.toList()` to `= contents`.",
              "Write the last line that you expect, and run. Then undo the change."],
    "code": demo("CompositeDemo", "CompositeDemo"),
    "expect": "With the copy, the last line ends with `(tea 4.50))`. Without it, the line ends with `(tea 4.50 + champagne 30.00))` in the two languages."}},
  {"h": "Two things that change get two sides", "body": S2, "uml": UML2, "figure": FIG2,
   "refs": [{"title": "Functional (SAM) interfaces (Kotlin documentation)", "url": "https://kotlinlang.org/docs/fun-interfaces.html", "kind": "docs"}],
   "try": {"title": "Add a channel, and touch no notice", "minutes": 5,
    "steps": ["Run the command of the box, and count the lines.",
              "Add a postcard. In Java, copy the record `Email`, name it `Postcard`, and change `EMAIL` to `CARD `. In Kotlin, copy the line of `email`.",
              "Put the new channel in the list `channels`. Write the number of lines that you expect, and run. Then undo the change."],
    "code": demo("BridgeDemo", "BridgeDemo"),
    "expect": "Four lines first, and six after the change. The two new lines start with `CARD  to Ana` and `CARD  to Ben`. You changed no notice."}},
  {"h": "The JDK shares small numbers, and `==` hides it", "body": S3, "figure": FIG3,
   "refs": [{"title": "Integer.valueOf (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/lang/Integer.html#valueOf(int)", "kind": "docs"},
            {"title": "Currency (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/Currency.html", "kind": "docs"}],
   "try": {"title": "Which objects are shared?", "minutes": 4,
    "steps": ["Read the file, and write true or false for each of the five lines. Then run the command.",
              "Break the pool: let `Product.of` return `new Product(code)`. In Kotlin, let `CatalogProduct.of` return `CatalogProduct(code)`.",
              "Write the last line that you expect, and run. Then undo the change."],
    "code": demo("FlyweightDemo", "FlyweightDemo"),
    "expect": "127 gives `true`, and 128 gives `false`, but `equals` gives `true`. The text from outside gives `false`, and `true` after `intern()`. The currency gives `true`. The product gives `true   instances built: 1`, and without the pool `false   instances built: 2`."}},
  {"h": "One object for each code, also with eight threads", "body": S4, "uml": UML4, "figure": FIG4,
   "refs": [{"title": "ConcurrentHashMap.computeIfAbsent (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/concurrent/ConcurrentHashMap.html", "kind": "docs"}],
   "try": {"title": "Count the extra objects", "minutes": 4,
    "steps": ["Run the command of the box three times. Write the number of `get, then put` each time.",
              "Change `THREADS` to 2, and run it three times again.",
              "Undo the change."],
    "code": demo("PoolRace", "PoolRace"),
    "expect": "`computeIfAbsent: 1000 objects` in each run. The other line changes from run to run. On the test Mac, it was 1,001 to 1,012 with eight threads, and 1,001 to 1,013 with two. A run with exactly 1,000 is possible, and the code is wrong then too."}},
  {"h": "The box is shared, and the name is on the order", "body": S5, "figure": FIG5,
   "try": {"title": "The last write wins", "minutes": 3,
    "steps": ["Run the command of the box, and compare the first two lines.",
              "In `main`, put the line with `\"Ana\"` after the line with `\"Ben\"`. Write the first line that you expect, and run.",
              "Undo the change."],
    "code": demo("SharedBoxDemo", "SharedBoxDemo"),
    "expect": "The first line changes from `Ben, Ben` to `Ana, Ana`. The other two lines stay the same: each order has its own name, and the two orders have one box."}}
 ],
 "analogy": "Picture a shop with a table near the door. A breakfast box is on it. Ask what it costs, and the box asks the bread, the jam and the small box in it. That is Composite.\n\nThe shop shows one box all day. Each customer gets an order slip with a name and an address, and each slip points at the same box. Nobody writes a name on the box. That is Flyweight.\n\nIn the back room is a remote control that works with each TV. The remote says \"more sound\", and the TV knows how. That is Bridge.\n\nThe picture breaks in one place. The shop must pack a new box for each customer. In a program, a thousand orders can use one box at the same moment, because nobody takes it away.",
 "in_your_world": "Search your Java code for `==` between two values of type `Integer` or `Long`. Each one works until a number is larger than 127. An inspection of your editor can find them.\n\nThen look for a static map that only grows. Ask where its keys come from. If a user can type a new key, the map is not a pool. It is a memory leak, and it needs a limit.",
 "mistake": "The usual mistake is a class name with two words that change for different reasons: `SoldOutEmail`, `MonthlyReportPdf`. The next channel or the next report then costs a full row of new classes.\n\nName the two things. Put an interface between them, and give one side a field with the other side. Do it when the second thing has two versions, and not before.",
 "compare": {
  "title": "A pool that nobody can go around",
  "java": {"title": "FlyweightDemo.java", "src": jv("FlyweightDemo", "static final class Product", "static Product of") + "\n}"},
  "kotlin": {"title": "FlyweightDemo.kt", "src": kt("FlyweightDemo", "class CatalogProduct", "fun of(code") + "\n    }\n}"},
  "note": "Each one counts its objects, and each one has a private constructor. The usual short form does not work in either language.\n\nA Java record cannot have a private canonical constructor. `javac` says: `attempting to assign stronger access privileges`. So anybody can call `new` and go around the pool.\n\nA Kotlin `data class` can have a private constructor, but its `copy()` is still public, and the compiler gives a warning. In a test, `copy(code = \"B\")` made a new object. So use a normal class in the two languages."
 },
 "worked": {
  "title": "From four notice classes to a bridge",
  "steps": [
   {"say": "The shop has one class for each pair of a notice and a channel. Before you read on, count the classes that change when the mail server gets a new method.",
    "code": jv("NoticeSplit", "record OnItsWaySms", "record SoldOutEmail"), "lang": "java",
    "alt_code": kt("NoticeSplit", "class OnItsWaySms", "class SoldOutEmail"), "alt_lang": "kotlin"},
   {"say": "Two: each class with `Email` in its name. And each new notice needs two classes. Put the way of the words behind one interface. Each channel is an adapter for one service, so only `Email` knows that a mail has a subject.",
    "code": jv("NoticeSplit", "interface Channel", "mail.mail(to, \"Your order\", words)") + "\n}", "lang": "java",
    "alt_code": kt("NoticeSplit", "fun interface Channel", "mail.mail(to, \"Your order\", words)") + "\n}", "alt_lang": "kotlin"},
   {"say": "Now each notice has a channel and makes only its words. No notice knows a service.",
    "code": jv("NoticeSplit", "record OnItsWay(Channel", "item + \" is sold out\")", 0) + "\n}", "lang": "java",
    "alt_code": kt("NoticeSplit", "class OnItsWay(private val channel", "$item is sold out") + "\n}", "alt_lang": "kotlin"},
   {"say": "Run `./gradlew :patterns:demo -Pmain=workbench.patterns.l06.NoticeSplit`. The old class and the new pair printed the same line: `SMS   Ana: order 7781 is on its way`. A test of a notice needs no phone and no mail server. The list got `[Ben: rye bread is sold out]`.",
    "code": "List<String> sent = new ArrayList<>();\nnew SoldOut((to, words) -> sent.add(to + \": \" + words), \"rye bread\").send(\"Ben\");", "lang": "java",
    "alt_code": "val sent = mutableListOf<String>()\nSoldOut({ to, words -> sent += \"$to: $words\" }, \"rye bread\").send(\"Ben\")", "alt_lang": "kotlin"}
  ]
 },
 "lab": {
  "title": "A price for each box, and one object for each product",
  "minutes": 15,
  "files": ["labs/patterns/src/main/kotlin/workbench/patterns/l06/Goods.kt", "labs/patterns/src/main/kotlin/workbench/patterns/l06/Product.kt"],
  "run": "./gradlew :patterns:test --tests 'workbench.patterns.l06.*'",
  "steps": [
   "Run the tests from the `labs` folder. All eight fail. Then read the five types in `Goods.kt`, which are complete.",
   "Write `price` as one `when (this)` with five branches and no `else`. `PercentOff` and `Deal` ask the goods in them first.",
   "Write `describe` in the same way. The comment above it has the five formats. Run again: five tests pass.",
   "In `Product`, add a pool to the companion object, and write `of`. Refuse a code that is not in `CATALOG` before you use the pool.",
   "Run the tests until all eight pass."
  ],
  "hints": [
   "`contents.sumOf { it.price() }` gives the price of a box, and 0 for an empty one. A weight is `grams * centsPerKg / 1_000`.",
   "`contents.joinToString(\" + \", \"(\", \")\") { it.describe() }` gives the text of a box. `\"%d.%02d\".format(cents / 100, cents % 100)` gives `0.05` for 5.",
   "`requireNotNull(CATALOG[code]) { \"unknown product: $code\" }` throws the exception that the test wants. Then use `computeIfAbsent`."
  ],
  "done_when": "All eight tests in `CompositeFlyweightTest` pass, also the one with eight threads."
 },
 "drill": {
  "title": "The box from memory",
  "minutes": 5,
  "prompt": "Close this page. Write a sealed type `Goods` with an `Item` and a `Box`, and one function `price` with no `default` or `else`. A later change of the list of the caller must not change the box. Then say the price of a box with bread for 2.50 and a smaller box with jam for 3.00. The answer is 550 cents.",
  "answer": {"lang": "java", "src": DJ, "alt": {"lang": "kotlin", "src": DK}}
 },
 "recap": [
  "In a composite, a group has the same type as one item and answers with the answers of its contents.",
  "Build a tree from copies of the lists. Then no caller can change it later, and threads can share it.",
  "A bridge puts an interface between two things that change for different reasons, so a new channel is one class.",
  "The JDK shares `Integer` objects from -128 to 127. Compare boxed numbers with `equals`.",
  "A pool gives one object for each key. Use `computeIfAbsent`, and only a set of keys with a limit.",
  "The shared object has only what is the same for all users. Each order keeps its own details."
 ],
 "quiz": [
  {"q": "The weight of the coffee is in two maps in Java. `Long onShelf` and `Long ordered` are each 2,500, and each was boxed alone. What does `onShelf == ordered` give?",
   "options": ["true, because the values are equal", "false, because they are two objects", "A compiler error", "A `NullPointerException`"],
   "answer": 1,
   "why": "On objects, `==` asks for the same object. On the test Mac, two maps with 2,500 gave `false`, and two maps with 100 gave `true`. So a test with a small number does not find the error. Use `equals`."},
  {"q": "A box has a card for 1.00 and a deal. The deal costs 8.50 at most, and in it is a cake for 12.00 with 25 percent off. What does the box cost?",
   "options": ["13.00", "10.00", "9.50", "8.50"],
   "answer": 2,
   "why": "The cake costs 9.00 after the 25 percent. The deal makes 8.50 from it, and the box adds 1.00. Each type asks the goods in it first. A test of the lab checks this box."},
  {"q": "The shop plans four notices and three channels: text message, email and postcard. The two lists will grow. Which plan is best?",
   "options": ["Notices with a `Channel` field, and one class for each channel", "Twelve classes, one for each pair of a notice and a channel", "An adapter for each of the four notices", "One singleton for each channel, and the notices extend it"],
   "answer": 0,
   "why": "With a bridge, you have 4 + 3 classes, and a new channel is one more. With the pairs, a new channel costs four more. An adapter makes one class fit an interface, and there are two lists here that grow."},
  {"q": "To use less memory, the shop puts each customer name from the order form into a static `ConcurrentHashMap`, and it uses the shared text again. What goes wrong?",
   "options": ["Two threads can get two objects for one name", "Nothing, because the map is safe for threads", "The map grows with each new name and never gets smaller", "Equal names from the map are not `equals`"],
   "answer": 2,
   "why": "Customers can type any name, so the set of keys has no limit. The map keeps each name while the program runs. A catalog with a few hundred codes is a good set for a pool."},
  {"q": "The breakfast box is built one time, from records with `List.copyOf`, and it is in a `static final` field. 200 threads read its price. What do the threads need?",
   "options": ["A `synchronized` block around each `price` call", "The read lock of a `ReadWriteLock`", "`volatile` on each field of the records", "Nothing, because nobody writes to the box"],
   "answer": 3,
   "why": "The fields of a record are final, and the copy of the list cannot change. The `static final` field gives each thread the complete object. With no write, there is nothing to protect.",
   "from": "conc-11"}
 ],
 "flashcards": [
  {"front": "What is the main idea of Composite?", "back": "A group has the same type as one item, and it answers with the answers of its contents."},
  {"front": "A `Box` keeps the list of the caller. What can go wrong?", "back": "The caller adds an item later, and the box changes. Copy with `List.copyOf` or `toList()`."},
  {"front": "When do you need a bridge?", "back": "When two things change for different reasons, such as the notice and the channel. One side has a field with the other side."},
  {"front": "Bridge or Adapter: what is the difference?", "back": "The moment. You plan a bridge before the code. You write an adapter later, for a class that you cannot change."},
  {"front": "Java: `Integer c = 128, d = 128;`. What is `c == d`?", "back": "false. The JDK always shares only -128 to 127. Use `equals`."},
  {"front": "Why `computeIfAbsent`, and not `get` and then `put`?", "back": "It is one step for the key. Between a `get` and a `put`, a different thread can build a second object."},
  {"front": "Where does the name of the customer go: in the shared box or in the order?", "back": "In the order. The shared object has only what is the same for all users."}
 ],
 "terms": [
  {"term": "Composite", "plain": "A tree where a group and one item have the same type, so one function works for each."},
  {"term": "Leaf", "plain": "A part of a tree with nothing in it, such as a jar of jam."},
  {"term": "Bridge", "plain": "An interface between two things that change for different reasons. One side has a field with the other side."},
  {"term": "Flyweight", "plain": "One object that never changes, and many users share it."},
  {"term": "Pool", "plain": "A map from a key to its one shared object."},
  {"term": "Intrinsic state", "plain": "The data in the shared object, the same for all users."},
  {"term": "Extrinsic state", "plain": "The data of one use, such as the name on an order. It stays outside the shared object."}
 ],
 "explain_back": {
  "prompt": "Explain to a colleague why the name of the customer is on the order, and not in the shared breakfast box. Then explain why many threads can read that box with no lock.",
  "answer": "The box has only what is the same for each order: the items and their prices. The name changes with each order, so it belongs to the order. With a name field in the box, the second order writes over the name of the first one. Then the two orders show the same customer. The box never changes after it is built: its fields are final, and its list is a copy. If nobody writes, there is nothing to protect, so the threads need no lock."
 },
 "deeper": {
  "minutes": 4,
  "body": "Can you move the limit of 127? Yes. Save this class as `C.java`, and run it in two ways:\n\n```java solo\npublic class C {\n    public static void main(String[] args) {\n        Integer c = 1000, d = 1000;\n        System.out.println(c == d);\n    }\n}\n```\n\n- `java C.java` printed `false`.\n- `java -XX:AutoBoxCacheMax=2000 C.java` printed `true`.\n\nSo the same error can be visible on one server and not on a different one. That is one more reason to use `equals`.\n\nThe documentation of `valueOf` promises only the range -128 to 127. It \"may cache other values\" too.\n\nA tree with new types of goods and a tree with new functions are two different problems. With a sealed type, a new function is easy, and a new type stops the build in each function. The pattern Visitor has the same balance. The lesson on Visitor compares the two."
 },
 "sources": [
  {"title": "Sealed classes and interfaces (Kotlin documentation)", "url": "https://kotlinlang.org/docs/sealed-classes.html"},
  {"title": "Integer.java, tag jdk-25-ga (OpenJDK)", "url": "https://raw.githubusercontent.com/openjdk/jdk/jdk-25-ga/src/java.base/share/classes/java/lang/Integer.java"},
  {"title": "Currency.java, tag jdk-25-ga (OpenJDK)", "url": "https://raw.githubusercontent.com/openjdk/jdk/jdk-25-ga/src/java.base/share/classes/java/util/Currency.java"},
  {"title": "Functional (SAM) interfaces (Kotlin documentation)", "url": "https://kotlinlang.org/docs/fun-interfaces.html"}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/pat06_stage.py)
from pat06_stage import STAGE
L["stage"] = STAGE
save(L, 5)
