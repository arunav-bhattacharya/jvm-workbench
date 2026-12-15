"""Lesson gen-07, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/gen-07.py

Each output and each compiler message in this lesson comes from a run or a compile of a lab demo on the test Mac
(Apple M2 Max, 12 cores, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21, Gradle with --offline). The runs are listed in
brief/retrofit/gen-07.md. A line that says "Not run on the test Mac" gives a fact that was read in a source.
"""
import json, pathlib, sys, textwrap
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, figure

lab = "labs/generics/src"
P = "kotlin/workbench/generics/l07/demo"
J = "java/workbench/generics/l07/demo"
read = lambda p: (ROOT / p).read_text()
run = lambda cls: f"./gradlew :generics:demo -Pmain=workbench.generics.l07.demo.{cls}"
def demo(name):
    """A Kotlin demo Foo.kt (class FooKt) and its Java twin FooJava.java, read from the lab files."""
    k = {"lang": "kotlin", "title": f"{name}.kt", "src": read(f"{lab}/demo/{P}/{name}.kt"), "run": run(name + "Kt"), "file": f"{lab}/demo/{P}/{name}.kt"}
    j = {"lang": "java", "title": f"{name}Java.java", "src": read(f"{lab}/demo/{J}/{name}Java.java"), "run": run(name + "Java"), "file": f"{lab}/demo/{J}/{name}Java.java"}
    k["alt"] = j
    return k
def cut(path, first, last):
    """The lines of a lab file from the line that contains `first` to the next line that contains `last`, with no indent."""
    rows = read(f"{lab}/demo/{path}").splitlines()
    a = next(i for i, r in enumerate(rows) if first in r)
    b = next(i for i, r in enumerate(rows) if i >= a and last in r)
    return textwrap.dedent("\n".join(rows[a:b + 1]))
def pair(kotlin, java):
    """A Kotlin fence and its Java twin, side by side, as the validator expects."""
    return f"```kotlin\n{kotlin}\n```\n\n```java\n{java}\n```"

# ------------------------------------------------------------------ shared drawing: rows with a result card
def rows_fig(rows, label, wide, left=400):
    if wide:
        s = Svg(700, 12 + len(rows) * 36, label)
        for i, (expr, res, hue) in enumerate(rows):
            y = 8 + i * 36
            s.text(10, y + 19, expr, "cap", "start")
            s.card(left, y, 690 - left, 28, res, hue)
        return s.svg()
    s = Svg(340, 6 + len(rows) * 56, label)
    for i, (expr, res, hue) in enumerate(rows):
        y = 4 + i * 56
        s.text(10, y + 14, expr, "cap sm", "start")
        s.card(10, y + 20, 320, 28, res, hue)
    return s.svg()

# ------------------------------------------------------------------ part 1
K_LIST = cut(f"{P}/StarListDemo.kt", "/** Prints a list", "return n") + "\n}"
J_LIST = cut(f"{J}/StarListDemoJava.java", "static void printAll", "return n;") + "\n}"

S0 = """Write `*` in the place of a type argument that you do not know. `List<*>` is a list of one type, and the code does not know which type.

Picture a box in the storeroom. It stood by the back door in the rain, and its label came off. All the things in it are of one kind, but nobody can read which kind. You can take one thing out and look at it. You can count the things, or empty the box. You cannot put a thing in, because it can be the wrong kind.

The `*` in a type is a star projection. Java writes an unbounded wildcard: `List<?>`. `StarListDemo` has two functions that do not use the element type:

""" + pair(K_LIST, J_LIST) + """

On the test Mac (Apple M2 Max, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21), the demo printed two names, three weights and this line:

```text
first = Gala, emptied 2 names and 3 weights
```

A read gives an `Any?`, or an `Object` in Java. That is all the compiler knows about the element.

Nothing goes in. `unlabeled` is a `MutableList<*>`, and the list behind it can be a list of weights. Wrong line 1, `unlabeled.add("Eureka")`, stopped with:

```text
e: .../StarListDemo.kt:26:19 Receiver type 'MutableList<*>' contains star projection which prohibits the use of 'fun add(element: E): Boolean'.
```

Kotlin also refuses `null`, because the unknown type can be a type without `null`. Wrong line 2, `unlabeled.add(null)`, gave `Null cannot be a value of a non-null type 'CapturedType(*)'.` `CapturedType(*)` is the name of the compiler for the one real element type of this list.

Java is different here. `unlabeled.add(null)` compiles with a `List<?>`, and the Java twin printed `after add(null): [null]`. `unlabeled.add("Eureka")` stopped with `String cannot be converted to CAP#1`.

A call with no element in its parameters stays open: `size`, `removeAt(0)` and `clear()`. So `empty` takes each mutable list. The star closes the way in. It does not stop a change of the list.

Next action: run the box below, and predict the message of each wrong line."""

ROWS0 = [("unlabeled[0]", "mint", "gives an Any?"), ("size", "mint", "gives the count"), ("clear()", "mint", "empties the list"),
         ("add(\"Eureka\")", "acc", "a String: refused"), ("add(null)", "bad", "a null: refused")]
def fig0(wide):
    label = ("The members of one type, MutableList of star. Three are open: unlabeled[0] gives an Any?, size gives the count, and clear empties the list. "
             "Two are closed: add of a String is refused, and add of null is refused in Kotlin.")
    s = Svg(700 if wide else 340, 236, label)
    x, w = (200, 300) if wide else (10, 320)
    s.rect(x, 8, w, 220, "card stone")
    s.text(x + w / 2, 31, "unlabeled: MutableList<*>")
    for i, (member, hue, effect) in enumerate(ROWS0):
        y, use = 44 + i * 36, i < 3
        s.card(x + (16 if wide else 10), y, w - 32 if wide else 140, 28, member, hue)
        if not wide:
            s.text(x + 162, y + 19, effect.split(": ")[-1], "cap sm", "start")
        elif use:
            s.line(506, y + 14, 544, y + 14, "ln", True).text(554, y + 19, effect, "cap", "start")
        else:
            s.text(146, y + 19, effect, "cap", "end").line(154, y + 14, 188, y + 14).line(188, y + 5, 188, y + 23)
    return s.svg()
FIG0 = figure("Through a `MutableList<*>`, a thing comes out and nothing goes in, and `clear()` stays open",
              "One list and five of its members. The first three are open, and the two `add` calls are closed.",
              fig0(True), fig0(False),
              "From `StarListDemo` on the test Mac: `val first: Any? = unlabeled[0]` compiled, and the two `add` lines stopped the build. In Java, `add(null)` compiles.")

# ------------------------------------------------------------------ part 2
K_RULE = cut(f"{P}/StarRulesDemo.kt", "/** out T, with the bound", "fun peek(box: Box<*>)")
J_RULE = cut(f"{J}/StarRulesDemoJava.java", "interface Dispenser<T extends Fruit>", "static Object peek(Box<?> box)")

S1 = """Look at the declaration of the type to know what its star allows. Kotlin reads a `*` as the safest projection for that declaration.

Three types of the shop have three declarations: a dispenser gives fruit, a bin takes things, and a box does the two.

""" + pair(K_RULE, J_RULE) + """

Run the substitution test with each type that the star can be:

- `Dispenser<*>` can be a `Dispenser<Apple>` or a `Dispenser<Lemon>`. Each one gives a `Fruit`, because the bound says so. So `Dispenser<*>` is `Dispenser<out Fruit>`.
- `Bin<*>` can be a `Bin<Fruit>`, a `Bin<Apple>` or a `Bin<String>`. No value fits all of them. So `Bin<*>` is `Bin<in Nothing>`. `Nothing` is the Kotlin type that has no values.
- `Box<*>` is the two at one time. A read gives an `Any?`, and a write takes a `Nothing`.

These three rules are also in the Kotlin documentation of star projections. `StarRulesDemo` shows them. It printed:

```text
peek(dispenser) = Gala, peek(box) = 180
compost: Eureka
same bin: true, someBox.item = 180
```

`peek(dispenser: Dispenser<*>): Fruit` compiles, so the bound stays through the star. Wrong line 3, `val a: Apple = peek(apples)`, shows the limit of it: `expected 'Apple', actual 'Fruit'.`

The word `Nothing` appears in a message. Wrong line 2, `someBox.item = 150`, stopped with:

```text
e: .../StarRulesDemo.kt:38:18 Assignment type mismatch: actual type is 'Int', but 'Nothing' was expected.
```

Wrong line 1, `someBin.drop(Apple("Fuji", 150))`, stopped with `Receiver type 'Bin<*>' contains star projection which prohibits the use of 'fun drop(item: T): Unit'.`

In Java, the `?` also keeps the bound: `Fruit peek(Dispenser<?> dispenser)` compiles. `someBin.drop(null)` compiles too, and the Java twin printed `compost: null`.

Next action: run the box below, and write the type of `peek(apples)` before you read the messages."""

def fig2(wide):
    label = ("A table of three declarations and the meaning of a star for each one. Dispenser with out T and the bound Fruit: a read gives a Fruit, and the type has no way in. "
             "Bin with in T: no read, and a write takes Nothing. Box with an invariant T: a read gives Any?, and a write takes Nothing.")
    rows = [("Dispenser<out T : Fruit>", "a Fruit", "mint", "no such member", "stone"), ("Bin<in T>", "no such member", "stone", "Nothing", "butter"), ("Box<T>", "an Any?", "mint", "Nothing", "acc")]
    if wide:
        s = Svg(700, 150, label)
        s.text(10, 16, "The declaration", "lbl", "start").text(390, 16, "Through *, a read gives", "lbl").text(590, 16, "a write takes", "lbl")
        for i, (a, r, h1, w, h2) in enumerate(rows):
            y = 28 + i * 40
            s.text(10, y + 20, a, "cap", "start").card(295, y, 190, 30, r, h1).card(495, y, 190, 30, w, h2)
        return s.svg()
    s = Svg(340, 236, label)
    s.text(86, 16, "A read gives", "cap sm").text(254, 16, "A write takes", "cap sm")
    for i, (a, r, h1, w, h2) in enumerate(rows):
        y = 24 + i * 70
        s.text(10, y + 15, a, "lbl", "start").card(6, y + 24, 160, 30, r, h1).card(174, y + 24, 160, 30, w, h2)
    return s.svg()
FIG1 = figure("A star keeps the bound for a read, and takes `Nothing` for a write",
              "Three declarations of `StarRulesDemo`, and what the star of each one gives and takes.",
              fig2(True), fig2(False),
              "From the messages of `StarRulesDemo` on the test Mac, with Kotlin 2.4.21, and from the rules in the Kotlin documentation.")

# ------------------------------------------------------------------ part 3
K_ANY = cut(f"{P}/StarVsAnyDemo.kt", "/** Puts a String", "fun countItems")
J_ANY = cut(f"{J}/StarVsAnyDemoJava.java", "static void addPriceTag", "static int countItems")

S2 = """Write `MutableList<Any?>` only when the function puts values of each type into the list. Write `MutableList<*>` when the function does not use the element type.

The two types look the same, and they are opposites. The shop has a drawer for small things: a pencil, a number. You can put each thing into it, so the drawer is a `MutableList<Any?>`. The box with no label holds one kind of thing, so nothing goes in. That box is a `MutableList<*>`.

`StarVsAnyDemo` has one function for each type:

""" + pair(K_ANY, J_ANY) + """

The demo printed:

```text
drawer = [pencil, 3, null, price tag]
countItems(varieties) = 1, countItems(drawer) = 4
a = [Gala], b = [Gala]
```

`countItems` takes the list of names and the drawer. `addPriceTag` takes only the drawer. The wrong line, `addPriceTag(varieties)`, stopped with:

```text
e: .../StarVsAnyDemo.kt:25:17 Argument type mismatch: actual type is 'MutableList<String>', but 'MutableList<Any?>' was expected.
```

`MutableList` is invariant, and `Any?` is one exact type argument. So the type that sounds the most open is the most strict one. Java says `List<String> cannot be converted to List<Object>`.

Can a star fix that call? No. With the parameter `MutableList<*>`, the call compiles, and `list.add("price tag")` in the function stops the build.

For the read-only `List`, the difference is gone. Its declaration has `out`, so `List<Any?>` and `List<*>` accept the same lists. The last line of the output shows the two.

Next action: run the box below, and then change the type of the parameter."""

def fig3(wide):
    label = ("A table of two functions and two lists. addPriceTag takes a MutableList of Any?: the drawer passes, and the list of names is refused. "
             "countItems takes a MutableList with a star: the drawer passes, and the list of names passes.")
    if wide:
        s = Svg(700, 120, label)
        s.text(375, 16, "drawer: list of Any?", "lbl").text(590, 16, "varieties: list of String", "lbl")
        s.text(10, 49, "addPriceTag: MutableList<Any?>", "cap", "start").text(10, 93, "countItems: MutableList<*>", "cap", "start")
        s.card(275, 28, 200, 34, "passes", "mint").card(490, 28, 200, 34, "refused", "acc")
        s.card(275, 72, 200, 34, "passes", "mint").card(490, 72, 200, 34, "passes", "mint")
        return s.svg()
    s = Svg(340, 186, label)
    s.text(10, 16, "addPriceTag: MutableList<Any?>", "cap sm", "start").text(10, 106, "countItems: MutableList<*>", "cap sm", "start")
    s.card(6, 26, 160, 46, "passes", "mint", sub="drawer").card(174, 26, 160, 46, "refused", "acc", sub="list of names")
    s.card(6, 116, 160, 46, "passes", "mint", sub="drawer").card(174, 116, 160, 46, "passes", "mint", sub="list of names")
    return s.svg()
FIG2 = figure("`MutableList<Any?>` refuses a list of names, and `MutableList<*>` takes it",
              "Two functions of `StarVsAnyDemo`, each with the drawer and with the list of names.",
              fig3(True), fig3(False),
              "From `StarVsAnyDemo` on the test Mac: three calls ran, and `addPriceTag(varieties)` stopped the build.")

# ------------------------------------------------------------------ part 4
K_RAW = cut(f"{P}/RawListDemo.kt", "val varieties: MutableList<String>", "println(\"varieties") + "\n\n" + cut(f"{P}/RawListDemo.kt", "val box = RawListDemoJava", "println(\"box =")
J_RAW = cut(f"{J}/RawListDemoJava.java", "@SuppressWarnings({", "static void addRaw") + "\n\n" + cut(f"{J}/RawListDemoJava.java", "@SuppressWarnings(\"rawtypes\")", "static List rawBox()")

S3 = """Write `List<?>` in Java, and not a raw `List`. A raw type is a generic type with no type argument, and the compiler does not check what goes into it.

`List<?>` says "one type that I do not know". A raw `List` says "do not check". It is the box with the clerk sent home.

`RawListDemo` calls two Java methods that use a raw `List`:

""" + pair(K_RAW, J_RAW) + """

`addRaw(varieties)` compiles in the two languages, and puts `42` into a list of names. The Kotlin demo printed:

```text
varieties = [Gala, 42]
ClassCastException: class java.lang.Integer cannot be cast to class java.lang.String (...)
box = [Gala, 42], its first item as Any?: Gala
```

The error comes at `val last: String = varieties[1]`, and not in `addRaw`, where the mistake is. With a `List<?>` in Java, the same `add(42)` stopped the build: `int cannot be converted to CAP#1`.

Kotlin has no raw type. Wrong line 1, `val raw: List = varieties`, gave `One type argument expected for 'interface List<out E> : Collection<E>'.` Wrong line 3 has a `MutableList<*>`, and its `add(42)` stopped the build.

But a raw type can come from Java. `rawBox()` returns a raw `List`, and `box.add(42)` compiled in Kotlin. Why? Make a mistake, and read the type. Wrong line 2, `RawListDemoJava.addRaw("Gala")`, gave:

```text
e: .../RawListDemo.kt:21:28 Argument type mismatch: actual type is 'String', but '(MutableList<Any?>..List<*>?)' was expected.
```

Kotlin reads a raw `List` as a range of types, from `MutableList<Any?>` to `List<*>?`. The first end takes each value. So give such a value a type of your own at the border: `val box: MutableList<*> = RawListDemoJava.rawBox()`. With that type, `box.add(42)` stopped the build.

Next action: run the box below, and find the line that puts the wrong value in."""

ROWS3 = [("Java: List<?>", "it stops the build", "mint"), ("Kotlin: MutableList<*>", "it stops the build", "mint"),
         ("Java: a raw List", "it runs: 42 goes in", "acc"), ("Kotlin: a raw List from Java", "it runs: 42 goes in", "stone")]
L3 = ("A table of four list types, and what add of 42 does. A Java List with a question mark: it stops the build. A Kotlin MutableList with a star: it stops the build. "
      "A raw List in Java: it runs, and 42 goes in. A raw List from Java, used in Kotlin: it runs, and 42 goes in.")
FIG3 = figure("A raw `List` lets `add(42)` through, and a wildcard or a star stops it",
              "Four types for a list of names, and the result of `add(42)` with each one.",
              rows_fig(ROWS3, L3, True), rows_fig(ROWS3, L3, False),
              "From `RawListDemo` and its Java twin on the test Mac, with Kotlin 2.4.21 and OpenJDK 25.0.5.")

# ------------------------------------------------------------------ part 5
K_IS = cut(f"{P}/IsCheckDemo.kt", "/** Checks each element", "return note.mapNotNull") + "\n}"
J_IS = cut(f"{J}/IsCheckDemoJava.java", "static List<Integer> weightsIn", "return out;") + "\n}"

S4 = """Check a value of type `Any?` in two steps: `is List<*>` for the list, and then one check for each element.

A delivery note comes from a text file. The reader knows nothing about apples, so it gives nested maps and lists with the type `Any?`. The direct check does not compile. The wrong line, `if (weights is List<Int>)`, stopped with:

```text
e: .../IsCheckDemo.kt:27:20 Cannot check for instance of erased type 'List<Int>'.
```

When the program runs, the object is an `ArrayList` with no `Int` in its type. So the JVM can check the class, and nothing more. The lesson on type erasure has the full reason.

`IsCheckDemo` does the two steps:

""" + pair(K_IS, J_IS) + """

After `note !is List<*>` returns, the compiler treats `note` as a `List<*>` in the rest of the function. That is a smart cast. In Java, `note instanceof List<?> list` gives you the variable `list`.

The list of weights in the note is `listOf(180, "bruised", 150)`. A person wrote a word in the place of a weight. The demo printed:

```text
a map with keys [supplier, weights]
a list of 3
a single value: 42
weights = [180, 150]
sum: ClassCastException
```

`weightsIn` left out the word. The last line is the other way: `weights as List<Int>`. That cast passes, because the object is a list. The compiler gives a warning for it: `Unchecked cast of 'Any?' to 'List<Int>'.` The error comes later, when `sum` reads `"bruised"` as a number.

Here the picture breaks. In the storeroom, you can open the box, look at one apple, and know the kind of all the others. A program cannot. One element says nothing about the type of the list, and an empty list has no element.

Next action: run the box below, and find the place where the wrong cast fails."""

def fig5(wide):
    label = ("A flow in three steps. A note of type Any? with 180, the word bruised, and 150. Step 1: is List with a star checks the class of the list. "
             "Step 2: as? Int checks each element. The result is a List of Int with 180 and 150, and the word bruised is left out.")
    if wide:
        s = Svg(700, 60, label)
        s.card(4, 4, 190, 48, "weights: Any?", "peach", sub='180, "bruised", 150')
        s.card(236, 4, 130, 48, "is List<*>", "stone", sub="the class").card(408, 4, 130, 48, "as? Int", "acc", sub="each element")
        s.card(580, 4, 114, 48, "List<Int>", "mint", sub="180, 150")
        s.line(200, 28, 230, 28, "ln", head=True).line(372, 28, 402, 28, "ln", head=True).line(544, 28, 574, 28, "ln", head=True)
        return s.svg()
    s = Svg(340, 270, label)
    for i, (a, b, hue) in enumerate([("weights: Any?", '180, "bruised", 150', "peach"), ("is List<*>", "the class", "stone"), ("as? Int", "each element", "acc"), ("List<Int>", "180, 150", "mint")]):
        y = 4 + i * 68
        s.card(60, y, 220, 44, a, hue, sub=b)
        if i < 3:
            s.line(170, y + 46, 170, y + 66, "ln", head=True)
    return s.svg()
FIG4 = figure("A star checks the list, and a second check reads each element",
              "The way of the value `weights` in `weightsIn`, from `Any?` to `List<Int>`.",
              fig5(True), fig5(False),
              "From `IsCheckDemo` on the test Mac: it printed `weights = [180, 150]`.")

# ------------------------------------------------------------------ worked example
B = f"{P}/RenderDemo.kt"
BJ = f"{J}/RenderDemoJava.java"
W_K0 = cut(B, "fun renderAny", "fun renderAny")
W_J0 = cut(BJ, "static String renderAny", "static String renderAny")
W_K1 = cut(B, "fun renderFlat", ".joinToString")
W_J1 = cut(BJ, "static String renderFlat", ".collect") + "\n}"
W_K2 = cut(B, "fun render(map", "\"$k=$shown\"") + "\n        }"
W_J2 = cut(BJ, "static String render(Map", ".collect") + "\n}"

# ------------------------------------------------------------------ the record
MSG = "From Kotlin 2.4.21 and OpenJDK 25.0.5 on the test Mac. Another version can print other words."
L = {
 "id": "gen-07",
 "format": 2,
 "title": "Star projection: when you don't know the type",
 "minutes": 60,
 "goal": "By the end, you can use `List<*>`, `MutableList<*>` and `Map<*, *>` for a value with a type argument that you do not know. You can say what the star allows, and choose between `*`, `Any?` and a raw type.",
 "before": [
  {"id": "gen-06", "idea": "A type projection puts `out` or `in` on one use of a type, and closes one direction."},
  {"id": "gen-03", "idea": "A `MutableList<String>` is not a `MutableList<Any?>`, because a generic type is invariant until its declaration says more."}
 ],
 "warmup": {
  "q": "`val unlabeled: MutableList<*> = mutableListOf(\"Gala\", \"Fuji\")`. Which line compiles?",
  "options": ["`unlabeled.add(\"Eureka\")`, because the list has strings", "`unlabeled.add(null)`, because `*` is the same as `Any?`", "`unlabeled.clear()`", "None of them, because `*` makes the list read-only"],
  "answer": 2,
  "why": "`clear` puts no element in, so the star allows it: `StarListDemo` emptied two lists that way. The two `add` calls stopped the build, also the one with `null`, because the unknown type can be a type without `null`."
 },
 "sections": [
  {"h": "`List<*>` is a list of one type that you do not know", "body": S0, "figure": FIG0,
   "refs": [{"title": "Generics: star projections (Kotlin documentation)", "url": "https://kotlinlang.org/docs/generics.html#star-projections", "kind": "docs"}],
   "try": {"title": "Print and empty a list of each type", "minutes": 4,
    "steps": ["Run the command of the box from the `labs` folder, and read the six lines.",
              "Remove the slashes of wrong line 1, and run. Then put them back.",
              "Do the same with wrong lines 2 and 3, one at a time.",
              "Run the Java twin, and compare its last line with the message of wrong line 2."],
    "code": demo("StarListDemo"),
    "expect": """The demo prints the two names, the three weights, and `first = Gala, emptied 2 names and 3 weights`. Wrong line 1 gives `... contains star projection which prohibits the use of 'fun add(element: E): Boolean'.` Wrong line 2 gives `Null cannot be a value of a non-null type 'CapturedType(*)'.` Wrong line 3 gives `expected 'String', actual 'CapturedType(*)'.`

The Java twin also prints `after add(null): [null]`. Its wrong lines give `String cannot be converted to CAP#1` and `CAP#1 cannot be converted to String`. """ + MSG}},
  {"h": "The declaration decides what a star allows", "body": S1, "figure": FIG1,
   "refs": [{"title": "Generics: star projections, the three rules (Kotlin documentation)", "url": "https://kotlinlang.org/docs/generics.html#star-projections", "kind": "docs"}],
   "try": {"title": "Take from a Dispenser<*>, and try to fill a Bin<*>", "minutes": 4,
    "steps": ["Run the command of the box, and read the three lines.",
              "Remove the slashes of wrong line 1, and run. Then put them back.",
              "Do the same with wrong lines 2 and 3, and find the word `Nothing`.",
              "Run the Java twin, and do the same with its three wrong lines."],
    "code": demo("StarRulesDemo"),
    "expect": """The demo prints `peek(dispenser) = Gala, peek(box) = 180`, `compost: Eureka` and `same bin: true, someBox.item = 180`. Wrong line 1 gives `Receiver type 'Bin<*>' contains star projection which prohibits the use of 'fun drop(item: T): Unit'.` Wrong line 2 gives `actual type is 'Int', but 'Nothing' was expected.` Wrong line 3 gives `expected 'Apple', actual 'Fruit'.`

The Java twin also prints `compost: null`. Its wrong lines give `Apple cannot be converted to CAP#1`, `int cannot be converted to CAP#1` and `Fruit cannot be converted to Apple`. """ + MSG}},
  {"h": "`MutableList<Any?>` takes each value, and `MutableList<*>` takes none", "body": S2, "figure": FIG2,
   "try": {"title": "Give the list of names to two functions", "minutes": 4,
    "steps": ["Run the command of the box, and read the three lines.",
              "Remove the slashes of the wrong line, and run. Then put them back.",
              "Change the parameter of `addPriceTag` to `MutableList<*>`, and run. Find the line that stops now. Then put `Any?` back.",
              "In the Java twin, remove the slashes of the wrong line, and run."],
    "code": demo("StarVsAnyDemo"),
    "expect": """The demo prints `drawer = [pencil, 3, null, price tag]`, `countItems(varieties) = 1, countItems(drawer) = 4` and `a = [Gala], b = [Gala]`. The wrong line gives `actual type is 'MutableList<String>', but 'MutableList<Any?>' was expected.` With `MutableList<*>`, line 5 stops: `... contains star projection which prohibits the use of 'fun add(element: E): Boolean'.`

The Java twin prints the first two lines. Its wrong line gives `List<String> cannot be converted to List<Object>`. """ + MSG}},
  {"h": "A raw type turns the check off", "body": S3, "figure": FIG3,
   "refs": [{"title": "Calling Java from Kotlin: Java generics in Kotlin (Kotlin documentation)", "url": "https://kotlinlang.org/docs/java-interop.html#java-generics-in-kotlin", "kind": "docs"}],
   "try": {"title": "Let a raw type put a number into a list of names", "minutes": 4,
    "steps": ["Run the command of the box, and read the three lines.",
              "Remove the slashes of wrong line 1, and run. Then put them back.",
              "Do the same with wrong lines 2 and 3.",
              "Run the Java twin, and do the same with its wrong line."],
    "code": demo("RawListDemo"),
    "expect": """The demo prints `varieties = [Gala, 42]`, a `ClassCastException` line, and `box = [Gala, 42], its first item as Any?: Gala`. Wrong line 1 gives `One type argument expected for 'interface List<out E> : Collection<E>'.` Wrong line 2 gives `actual type is 'String', but '(MutableList<Any?>..List<*>?)' was expected.` Wrong line 3 gives `Receiver type 'MutableList<*>' contains star projection which prohibits ...`.

The Java twin prints the first two lines. Its wrong line gives `int cannot be converted to CAP#1`. """ + MSG}},
  {"h": "Check the list with a star, and then check each element", "body": S4, "figure": FIG4,
   "try": {"title": "Read a delivery note with a wrong weight", "minutes": 4,
    "steps": ["Run the command of the box, and read the five lines.",
              "Remove the slashes of the wrong line, and run. Then put them back.",
              "Delete the line with `@Suppress`, run, and find the line that starts with `w:`.",
              "In the Java twin, remove the slashes of the wrong line, and run."],
    "code": demo("IsCheckDemo"),
    "expect": """The two demos print `a map with keys [supplier, weights]`, `a list of 3`, `a single value: 42`, `weights = [180, 150]` and `sum: ClassCastException`. The wrong line gives `Cannot check for instance of erased type 'List<Int>'.` Without `@Suppress`, the warning is `Unchecked cast of 'Any?' to 'List<Int>'.`

The wrong line of the Java twin gives `Object cannot be safely cast to List<Integer>`. """ + MSG}}
 ],
 "analogy": "Picture a box in the storeroom that lost its label. All the things in it are of one kind, and nobody can read which kind. You take one thing out, and you know only that it is a thing. You can count and empty the box. You put nothing in.\n\nThe box is the list. The label that came off is the star. The one kind of thing is the real element type: it is still there, and you do not know it.\n\nThe picture breaks in one place. In the storeroom, one apple tells you what the box holds. A program cannot use that: `weightsIn` in `IsCheckDemo` found `\"bruised\"` between two numbers, so it checks each element.",
 "in_your_world": "Use a star for code that does not use the element type: a logger, a size check, a cache that only empties itself. Use it also for each value that comes from outside, such as JSON as nested maps and lists. Check with `is Map<*, *>` first, and then check each value. In a review, look at two things. A parameter `MutableList<Any?>` or `Map<Any?, Any?>` in a function that only reads refuses most callers. A raw `List` in Java lets each value through, and a `List<?>` does not.",
 "mistake": "The usual mistake is to write `MutableList<Any?>` for \"a list of any type\". It is one exact type, the list that takes each value, and in `StarVsAnyDemo` it refused a `MutableList<String>`.\n\nAsk what the function does. Does it put values of each type in? Then `Any?` is correct, and only a real list of `Any?` fits. Does it only count, empty or print? Then write `*`, and each mutable list fits.",
 "compare": {
  "title": "One value with an unknown type in the two languages",
  "java": {"title": "IsCheckDemoJava.java", "src": cut(f"{J}/IsCheckDemoJava.java", "static String shape", "return \"a single value") + "\n}\n\n" + J_IS},
  "kotlin": {"title": "IsCheckDemo.kt", "src": cut(f"{P}/IsCheckDemo.kt", "/** A delivery note comes", "else ->") + "\n}\n\n" + K_IS},
  "note": """The two do the same work, and `javap` shows why: Kotlin writes `empty(MutableList<*>)` as `empty(List<?>)` in the class file.

Three things are different. Java lets `null` into a `List<?>`, and Kotlin refuses it for a `MutableList<*>`. Java has raw types, and Kotlin has none. And Kotlin has declaration-site variance, so the star of a `Bin<in T>` is `in Nothing`, and the star of a `Dispenser<out T : Fruit>` is `out Fruit`."""
 },
 "worked": {
  "title": "Print a delivery note for the shop log",
  "steps": [
   {"say": "A delivery note is a map, and you do not control its types. The first draft takes a `Map<Any?, Any?>`, to accept each map. The call `renderAny(small)` with a `Map<String, Int>` stopped with `actual type is 'Map<String, Int>', but 'Map<Any?, Any?>' was expected.` `Map<K, out V>` is invariant in its key type.",
    "code": W_K0, "lang": "kotlin", "alt_code": W_J0, "alt_lang": "java"},
   {"say": "The function only reads. So write one star for each type parameter. A key is an `Any?`, and `toString()` is open on it. `RenderDemo` printed `flat: {crates=4} {apple={name=Gala, grams=180}, crates=4}`. The keys of the outer map are in order now, and the keys of the inner map are not.",
    "code": W_K1, "lang": "kotlin", "alt_code": W_J1, "alt_lang": "java"},
   {"say": "Check each value with `is Map<*, *>`, and print an inner map the same way. A check for `Map<String, Any?>` does not compile, because the type arguments are not in the object. The demo printed `full: {apple={grams=180, name=Gala}, crates=4} {1=null}`. The last map has an `Int` key and a `null` value, and it fits too.",
    "code": W_K2, "lang": "kotlin", "alt_code": W_J2, "alt_lang": "java"}
  ]
 },
 "lab": {
  "title": "Describe, render and empty values of an unknown type",
  "minutes": 15,
  "files": [f"{lab}/main/kotlin/workbench/generics/l07/Describe.kt", f"{lab}/main/kotlin/workbench/generics/l07/MapPrinter.kt", f"{lab}/main/java/workbench/generics/l07/Nulls.java"],
  "run": "./gradlew :generics:test --tests 'workbench.generics.l07.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, all nine failed. Two of them say `but was: \"List<Object>\"` and `but was: \"List\"`.",
   "In `Describe.kt`, write `describe` with one `when`, and `stringsIn` with a check for the list and for each element.",
   "Change the type of the parameter of `drain` so that each mutable list fits. Then write its body.",
   "In `MapPrinter.kt`, write `render`. Put the keys in order, and print an inner map the same way.",
   "In `Nulls.java`, change the raw `List` to `List<?>`, and count the nulls. Then run, until all nine pass."
  ],
  "hints": [
   "In a `when (value)`, each branch such as `is List<*> ->` gives `value` that type. The comment in the file gives the order of the branches.",
   "`MutableList<Any?>` accepts one exact type. The test looks for `List<?>`, the Java form of a star.",
   "`map.entries.sortedBy { it.key.toString() }.joinToString(\", \", \"{\", \"}\") { (k, v) -> ... }` does most of `render`."
  ],
  "done_when": "All nine tests in `StarProjectionTest` pass."
 },
 "drill": {
  "title": "Use each star in the one way that it allows",
  "minutes": 4,
  "prompt": "Close this page. Write `interface Dispenser<out T : Fruit>`, `interface Bin<in T>` and `class Box<T>(var item: T)`. Then write one function with the parameters `Dispenser<*>`, `Bin<*>`, `Box<*>` and `MutableList<*>`. Use each parameter in a way that compiles, and write in a comment what its star is. Then write the Java form, which allows one more call.",
  "answer": {"lang": "kotlin", "src": "interface Dispenser<out T : Fruit> { fun next(): T }\ninterface Bin<in T> { fun drop(item: T) }\nclass Box<T>(var item: T)\n\nfun useStars(d: Dispenser<*>, b: Bin<*>, x: Box<*>, l: MutableList<*>) {\n    val f: Fruit = d.next()    // Dispenser<*> is Dispenser<out Fruit>\n    println(b)                 // Bin<*> is Bin<in Nothing>: no drop\n    val i: Any? = x.item       // a read gives an Any?, and a write takes a Nothing\n    l.clear()                  // clear takes no element\n}",
   "alt": {"lang": "java", "title": "The Java form", "src": "interface Dispenser<T extends Fruit> { T next(); }\ninterface Bin<T> { void drop(T item); }\nstatic class Box<T> { T item; }\n\nstatic void useStars(Dispenser<?> d, Bin<?> b, Box<?> x, List<?> l) {\n    Fruit f = d.next();    // the bound stays\n    b.drop(null);          // the one more call: Java lets null in\n    Object i = x.item;     // a read gives an Object\n    l.clear();             // clear takes no element\n}"}}
 },
 "recap": [
  "`List<*>` is a list of one type that you do not know. A read gives an `Any?`, nothing goes in, and Java writes `List<?>`.",
  "The declaration decides what a star is: `out Fruit` for `out T : Fruit`, `in Nothing` for `in T`, and the two for an invariant `T`.",
  "`MutableList<Any?>` is the exact list that takes each value. It refuses a `MutableList<String>`, and `MutableList<*>` takes it.",
  "A raw type in Java turns the check off, and the error comes at a later read. Kotlin has no raw type, but a raw `List` from Java still takes each value.",
  "Check an unknown value with `is List<*>`, and then check each element. `is List<Int>` does not compile."
 ],
 "quiz": [
  {"q": "`unlabeled` is a `MutableList<*>` with one name in it. Which line compiles?",
   "options": ["`unlabeled.removeAt(0)`", "`unlabeled.add(\"Fuji\")`", "`unlabeled.add(null)`", "`val s: String = unlabeled[0]`"],
   "answer": 0,
   "why": "`removeAt` takes an index, and no element goes in. The two `add` calls put a value into a list of an unknown type. A read gives a `CapturedType(*)`, and the compiler does not know that it is a `String`."},
  {"q": "`interface Dispenser<out T : Fruit> { fun next(): T }` and `fun f(d: Dispenser<*>)`. What is the type of `d.next()` in `f`?",
   "options": ["`Any?`, as for each star", "`Nothing`, because the type is not known", "No type: a call through a star does not compile", "`Fruit`, the bound of `T`"],
   "answer": 3,
   "why": "For `out T : Fruit`, the star is `out Fruit`, so a read keeps the bound. `peek` in `StarRulesDemo` returns the value as a `Fruit`. `Nothing` is the answer for a write."},
  {"q": "A function puts the text \"price tag\" into a list. Callers have a `MutableList<String>`, a `MutableList<Any>` or a `MutableList<CharSequence>`. Which parameter type fits all of them?",
   "options": ["`MutableList<*>`", "`MutableList<Any?>`", "`MutableList<in String>`", "`List<Any?>`"],
   "answer": 2,
   "why": "The function puts a `String` in, so the list is a consumer. A star closes `add`. `MutableList<Any?>` accepts one exact type, and `List` has no `add`."},
  {"q": "Java: `List<String> names` has one name, and `addRaw(List list)` calls `list.add(42)`. What happens with `addRaw(names); String s = names.get(1);`?",
   "options": ["A compile error in `addRaw`", "A `ClassCastException` at `names.get(1)`", "An `ArrayStoreException` at `list.add(42)`", "`s` is the text `\"42\"`"],
   "answer": 1,
   "why": "A raw type turns the check off, so the number goes in with no error. The error comes at the read. `RawListDemoJava` printed `varieties = [Gala, 42]` first, and then the `ClassCastException`."},
  {"q": "Which signature copies a `MutableList<Apple>` into a `MutableList<Fruit>`?",
   "options": ["`fun copyAll(from: MutableList<*>, to: MutableList<*>)`", "`fun <T> copyAll(from: MutableList<out T>, to: MutableList<in T>)`", "`fun <T> copyAll(from: MutableList<T>, to: MutableList<T>)`", "`fun copyAll(from: MutableList<Any?>, to: MutableList<Any?>)`"],
   "answer": 1,
   "why": "`from` gives values, and `to` takes them. With two stars, the body cannot add. With a plain `T`, the two lists need the same element type.",
   "from": "gen-06"}
 ],
 "flashcards": [
  {"front": "What does `List<*>` say?", "back": "A list of one element type that you do not know. A read gives an `Any?`. Java writes `List<?>`."},
  {"front": "Does `add(null)` compile on a `MutableList<*>`?", "back": "Not in Kotlin. On a `List<?>` in Java, it does."},
  {"front": "`interface Bin<in T>`: what is `Bin<*>`?", "back": "`Bin<in Nothing>`. No value goes in."},
  {"front": "`interface Dispenser<out T : Fruit>`: what is `Dispenser<*>`?", "back": "`Dispenser<out Fruit>`. A read gives a `Fruit`."},
  {"front": "Why does a `MutableList<Any?>` parameter refuse a `MutableList<String>`?", "back": "`MutableList` is invariant, and `Any?` is one exact type argument."},
  {"front": "What is a raw type?", "back": "A Java generic type with no type argument, such as `List`. The compiler does not check what goes in."},
  {"front": "How do you get the numbers out of a value of type `Any?`?", "back": "Check with `is List<*>`, and then use `as? Int` on each element."}
 ],
 "terms": [
  {"term": "Star projection", "plain": "`C<*>`: a `C` with a type argument that you do not know. Kotlin reads it as the safest projection."},
  {"term": "Unbounded wildcard", "plain": "The `?` of Java with no bound, as in `List<?>`."},
  {"term": "Raw type", "plain": "A Java generic type with no type argument. The check is off."},
  {"term": "Nothing", "plain": "The Kotlin type with no values. `in Nothing` says that no value goes in."},
  {"term": "Smart cast", "plain": "After `is List<*>`, the compiler treats the value as a `List<*>` with no cast in your code."},
  {"term": "Unchecked cast", "plain": "A cast such as `as List<Int>` that checks only the class. The compiler gives a warning."}
 ],
 "explain_back": {
  "prompt": "A person on your team wrote `fun logNote(fields: Map<Any?, Any?>)`, and each caller with a `Map<String, Int>` gets a type error. They ask: \"Is `Map<*, *>` only a shorter form of `Map<Any?, Any?>`?\" Answer.",
  "answer": "No. `Map<Any?, Any?>` is one exact type: a map with keys of type `Any?`. `Map` is invariant in its key type, so a `Map<String, Int>` is a different type, and the call stops the build. `Map<*, *>` says: a map of some key type and some value type, and I do not know them. It is a box with no label. Each map fits. In return, the function can only do what is safe for each type: read a key or a value as an `Any?`, count the entries, go through them. A function that writes a log only reads, so the two stars are correct."
 },
 "deeper": {
  "minutes": 8,
  "body": """A generic function accepts a value with a star. `MoreStarsDemo` calls `fun <T> swap(list: MutableList<T>, i: Int, j: Int)` with an `unlabeled: MutableList<*>`, and printed `after swap: [Fuji, Gala]`. For that one call, the compiler uses the unknown type as `T`. The Java twin does the same with a `List<?>`.

Each type parameter gets its own star. A function type `(P) -> R` is `Function1<in P, out R>`. With `Function1<String, *>`, you can call the function with a `String`, and the result is an `Any?`: the demo printed `length: 4`. With `Function1<*, String>`, no call compiles. `label(7)` gave `Receiver type '(*) -> String' contains star projection which prohibits the use of 'fun invoke(p1: P1): R'.`

`Comparable<*>` has the same result, because `Comparable` has an `in T`. `grams.compareTo(150)` stopped the build.

How does `note["crates"]` compile on a `Map<*, *>`? The member `get(key: K)` takes a `K`, and the star closes it. The standard library has an extension for this: `Map<out K, V>.get(key: K)`. The demo printed `note["crates"] = 4`. The declaration was not run. Source: the file `Maps.kt` in the sources of the Kotlin 2.4.21 standard library.

One check with a type argument does compile. With `names: Collection<String>`, the demo has `names is List<String>`. The compiler knows `String` already, so only the class needs a check.

The star is a part of the type in Kotlin reflection too: `typeOf<List<*>>().arguments` printed `[*]`."""
 },
 "sources": [
  {"title": "Generics: star projections (Kotlin documentation)", "url": "https://kotlinlang.org/docs/generics.html#star-projections"},
  {"title": "Calling Java from Kotlin: Java generics in Kotlin (Kotlin documentation)", "url": "https://kotlinlang.org/docs/java-interop.html#java-generics-in-kotlin"},
  {"title": "Sources of the Kotlin standard library: Maps.kt, with the extension get", "url": "https://github.com/JetBrains/kotlin/blob/master/libraries/stdlib/src/kotlin/collections/Maps.kt"}
 ]
}
out = ROOT / "content/lessons/gen-07.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
