"""Lesson gen-05, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/gen-05.py

Each output and each compiler message in this lesson comes from a run or a compile of a lab demo on the test Mac
(Apple M2 Max, 12 cores, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21, Gradle with --offline). The runs are listed in
brief/retrofit/gen-05.md. A line that says "Not run on the test Mac" gives a fact that was read in a source.
"""
import json, pathlib, sys, textwrap
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, figure

lab = "labs/generics/src"
P = "kotlin/workbench/generics/l05/demo"
J = "java/workbench/generics/l05/demo"
read = lambda p: (ROOT / p).read_text()
run = lambda cls: f"./gradlew :generics:demo -Pmain=workbench.generics.l05.demo.{cls}"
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

# ------------------------------------------------------------------ part 1
K_BIN = cut(f"{P}/BinDemo.kt", "/** A consumer: T only goes in", "for (a in apples) into.drop(a)") + "\n}"
J_BIN = cut(f"{J}/BinDemoJava.java", "interface Bin<T>", "for (Apple a : apples) into.drop(a);") + "\n}"

S0 = """Declare a type parameter `in` when values of `T` only go into the type. A `Bin<Fruit>` then passes as a `Bin<Apple>`.

A type that only takes values of `T` in is a consumer. Picture the compost bin behind the shop. Bruised fruit goes in: apples, lemons, each kind. The bin gives nothing back.

A helper who sorts apples asks for a bin for bruised apples, and you point at the compost bin. Run the substitution test. Some code expects a bin for apples, and gets the bin for each fruit. That code can only call `drop` with an `Apple`. The compost bin takes each `Fruit`, so it takes each `Apple`.

`BinDemo` has the two forms:

""" + pair(K_BIN, J_BIN) + """

`throwOut` takes a `Bin<Apple>`, and the demo gives it the compost bin, a `Bin<Fruit>`. On the test Mac (Apple M2 Max, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21), the demo printed:

```text
compost: Gala, 180 g
compost: Fuji, 150 g
compost: Fuji, 140 g
compost: Eureka, 120 g
plain bin: Gala
```

Line 3 is a `drop` through `val appleBin: Bin<Apple> = compost`. Line 4 is a lemon in the same bin.

Look at the direction. `Apple` is a subtype of `Fruit`, and `Bin<Fruit>` is a subtype of `Bin<Apple>`. The arrow of the generic type runs against the arrow of the element types. This property is contravariance.

`PlainBin<T>` is the same interface with no `in`. Wrong line 1, `throwOutPlain(bruised, plainCompost)`, stopped with:

```text
e: .../BinDemo.kt:51:28 Argument type mismatch: actual type is 'PlainBin<Fruit>', but 'PlainBin<Apple>' was expected.
```

The reverse direction does not compile, with `in` or without it. A `Bin<Apple>` can be the pot for apple sauce, where the cook treats each item as an apple. As a `Bin<Fruit>`, that pot takes a lemon. Wrong line 2, `val back: Bin<Fruit> = appleBin`, stopped with `Initializer type mismatch: expected 'Bin<Fruit>', actual 'Bin<Apple>'.`

Java has no `in` on a declaration. Its `Bin<T>` stays invariant, and the method writes a wildcard: `Bin<? super Apple>`. Read it as "a bin of `Apple`, or of a supertype of `Apple`". Without the wildcard, `throwOutPlain(bruised, COMPOST)` stopped with `Bin<Fruit> cannot be converted to Bin<Apple>`.

Next action: run the box below, and predict the error of each wrong line."""

def arrows(label, box, same, foot, wide):
    """Two subtype arrows side by side: the element types, and the generic type. An arrow goes from the subtype to the supertype."""
    if wide:
        s, w, xs, ax, h = Svg(700, 202, label), 230, (60, 410), (276, 424), 38
    else:
        s, w, xs, ax, h = Svg(340, 222, label), 155, (10, 175), (142, 198), 38
    for x, top, low, hue in ((xs[0], "Fruit", "Apple", "peach"), (xs[1], f"{box}<Fruit>", f"{box}<Apple>", "sky")):
        s.card(x, 8, w, h, top, hue).card(x, 122, w, h, low, hue)
    s.line(ax[0], 115, ax[0], 53, "ln", True)
    s.line(ax[1], *((115, ax[1], 53) if same else (53, ax[1], 115)), "ln", True)
    s.text(ax[0] - 14, 88, "is a subtype of", "cap" if wide else "cap sm", "end")
    t = ("the same direction" if same else "the opposite direction") if wide else ("same way" if same else "opposite way")
    s.card(ax[1] + 14, 69, 204 if wide else 118, 30, t, "acc")
    for i, line in enumerate([" ".join(foot)] if wide else foot):
        s.text(s.w / 2, 190 + 20 * i, line, "cap")
    return s.svg()
L0 = ("A map of four types with two subtype arrows. Apple is a subtype of Fruit: the arrow goes up from Apple to Fruit. Bin of Fruit is a subtype of Bin of Apple: "
      "this arrow goes down, in the opposite direction. drop takes each Fruit, so it takes each Apple.")
T0 = ["drop takes each Fruit,", "so it takes each Apple"]
FIG0 = figure("With `in`, the arrow of the bins points against the arrow of the fruit",
              "Four types of `BinDemo`. Each arrow goes from the subtype to its supertype.",
              arrows(L0, "Bin", False, T0, True), arrows(L0, "Bin", False, T0, False),
              "From `BinDemo` on the test Mac: the compost bin, a `Bin<Fruit>`, went into `throwOut(apples, into: Bin<Apple>)`. The reverse direction, `val back: Bin<Fruit> = appleBin`, did not compile.")

# ------------------------------------------------------------------ part 2
K_CMP = cut(f"{P}/ComparatorDemo.kt", "/** One comparator for all fruit", "fun <T> lightestStrict") + "\n\n" + cut(f"{P}/ComparatorDemo.kt", "// sortedWith takes", "// val lost: Apple")
J_CMP = cut(f"{J}/ComparatorDemoJava.java", "static final Comparator<Fruit> BY_WEIGHT", "static final Comparator<Fruit> BY_WEIGHT") + "\n\n" + cut(f"{J}/ComparatorDemoJava.java", "List<Apple> sortedApples", "// Apple lost = lightestStrict")

S1 = """Sort a list of apples with a comparator for all fruit. A comparator is a consumer: `compare(a, b)` takes two values in, and returns an `Int`.

`ComparatorDemo` has one comparator, `byWeight`, and uses it for apples and for lemons:

""" + pair(K_CMP, J_CMP) + """

On the test Mac, the demo printed:

```text
[Fuji 150 g, Gala 180 g]
[Eureka 95 g, Eureka 120 g]
forApples compares Gala with Fuji: 1
lightest: Fuji, lightestStrict: Fuji
```

A bin of fruit was a bin of apples, with no extra word. A comparator of fruit is not a comparator of apples. Wrong line 1, `val strict: Comparator<Apple> = byWeight`, stopped with:

```text
e: .../ComparatorDemo.kt:28:35 Initializer type mismatch: expected 'Comparator<Apple>', actual 'Comparator<Fruit>'.
```

Why? On the JVM, the `Comparator` of Kotlin is the Java interface `java.util.Comparator`. `javap`, the JDK tool that prints the content of a class file, shows it: the type of `byWeight` in `ComparatorDemoKt` is `java.util.Comparator<Fruit>`. A Java interface has no `in` on its declaration, so Kotlin treats it as invariant.

So the `in` goes on the use. `Comparator<in Apple>` says: a comparator of `Apple`, or of a supertype of `Apple`. The standard library does the same in `sortedWith(comparator: Comparator<in T>)`. That signature was not run on the test Mac. Source: the file `_Collections.kt` in the sources of the Kotlin 2.4.21 standard library.

What does a helper of your own do with no `in`? `lightestStrict(apples, byWeight)` still compiles. A `List<Apple>` is a `List<Fruit>`, so the compiler takes `Fruit` for `T`, and the result is a `Fruit`. Wrong line 2, `val lost: Apple = lightestStrict(apples, byWeight)`, stopped with `Initializer type mismatch: expected 'Apple', actual 'Fruit'.`

Java writes `? super` at each use. `List.sort` takes a `Comparator<? super E>` (not run; source: `List.java` in the `src.zip` of OpenJDK 25.0.5). In the Java twin, the helper with no wildcard does not compile for apples: `inference variable T has incompatible equality constraints Fruit,Apple`.

Next action: run the box below, and predict the type of `loose`."""

def stop(s, x1, y1, x2, y2):
    """A link that does not get through: a line with a bar at its end."""
    s.line(x1, y1, x2, y2)
    s.line(*((x2 - 9, y2, x2 + 9, y2) if x1 == x2 else (x2, y2 - 9, x2, y2 + 9)))
def fig1(wide):
    label = ("One comparator, byWeight, is a Comparator of Fruit, and two lists go through it. The apples Gala 180 g and Fuji 150 g come out as Fuji, Gala. "
             "The lemons Eureka 120 g and Eureka 95 g come out as Eureka 95 g, Eureka 120 g.")
    rows = [(["Gala 180 g", "Fuji 150 g"], "peach"), (["Eureka 120 g", "Eureka 95 g"], "butter")]
    s = Svg(700, 132, label) if wide else Svg(340, 290, label)
    if wide:
        s.card(275, 4, 150, 124, "byWeight", "acc", sub="Comparator<Fruit>")
        for r, (items, hue) in enumerate(rows):
            y = 8 + r * 72
            for k in (0, 1):
                s.card(10 + k * 112, y, 108, 44, items[k], hue, "lbl sm").card(470 + k * 112, y, 108, 44, items[1 - k], hue, "lbl sm")
            s.line(235, y + 22, 268, y + 22, "ln", True).line(431, y + 22, 463, y + 22, "ln", True)
        return s.svg()
    s.card(10, 112, 320, 50, "byWeight", "acc", sub="Comparator<Fruit>")
    for r, (items, hue) in enumerate(rows):
        x = 10 + r * 168
        for k in (0, 1):
            s.card(x, 4 + k * 38, 152, 34, items[k], hue).card(x, 190 + k * 38, 152, 34, items[1 - k], hue)
        s.line(x + 76, 82, x + 76, 106, "ln", True).line(x + 76, 167, x + 76, 184, "ln", True)
    return s.svg()
FIG1 = figure("One `Comparator<Fruit>` puts the apples in order, and the lemons too",
              "Two lists of `ComparatorDemo` before and after `sortedWith(byWeight)`. The lightest fruit comes out first.",
              fig1(True), fig1(False),
              "From one run of `ComparatorDemo` on the test Mac. It works because the parameter of `sortedWith` is a `Comparator<in T>`. A plain `Comparator<Apple>` refuses `byWeight`.")

# ------------------------------------------------------------------ part 3
K_HAND = cut(f"{P}/HandlerDemo.kt", "val weighAny", "// val tooNarrow")
J_HAND = cut(f"{J}/HandlerDemoJava.java", "Consumer<Fruit> weighAny", "// Function<Apple, Object> strictFn")

S2 = """Pass a function for all fruit where a function for apples is expected. A function type takes its parameter in, and gives its result out.

A function type such as `(Fruit) -> Unit` is the type of a function value: a lambda that you keep in a variable and call later. Picture the scale of the shop. A scale that weighs each fruit can do the work of a scale for apples.

`HandlerDemo` has the two sides of the arrow:

""" + pair(K_HAND, J_HAND) + """

On the test Mac, the demo printed:

```text
scale: Gala, 180 g
price card for Fuji
```

`weighApple` is the scale for each fruit, behind the type `(Apple) -> Unit`. `appleLabel` has the type `(Apple) -> Any`: its parameter type is narrower than `Fruit`, and its result type is wider than `String`. The two assignments compile with no extra word.

The two reverse directions stop the build:

1. Wrong line 1 uses a scale for apples as a scale for each fruit. A caller can then give it a lemon. The message: `Initializer type mismatch: expected '(Fruit) -> Unit', actual '(Apple) -> Unit'.`
2. Wrong line 2 promises a `String`, and the function gives an `Any`. The message: `Initializer type mismatch: expected '(Fruit) -> String', actual '(Apple) -> Any'.`

Where does the rule come from? In the standard library, the type `(P) -> R` is the interface `Function1<in P1, out R>`: a consumer of its parameter, and a producer of its result. That declaration was not run on the test Mac. Source: the file `Functions.kt` in the sources of the Kotlin 2.4.21 standard library.

Java has no function types. `Consumer` and `Function` are interfaces of the JDK, and they are invariant. So each use writes its wildcards: `Consumer<? super Apple>`, and `Function<? super Apple, ? extends Object>`. Without them, the Java twin stopped with `Consumer<Fruit> cannot be converted to Consumer<Apple>` and `Function<Fruit,String> cannot be converted to Function<Apple,Object>`.

Next action: run the box below, and predict the two messages."""

def fig2(wide):
    label = ("A function value of type Fruit to String, used where the type Apple to Any is expected. On the left of the arrow, the parameter: "
             "the value has Fruit and the use asks for Apple, a wider parameter type passes. On the right of the arrow, the result: "
             "the value gives String and the use asks for Any, a narrower result type passes.")
    if wide:
        s = Svg(700, 150, label)
        s.text(10, 22, "You have", "lbl", "start").text(10, 112, "The use asks for", "lbl", "start")
        s.card(180, 2, 250, 30, "parameter: Fruit", "acc").card(440, 2, 250, 30, "result: String", "stone")
        s.card(180, 92, 250, 30, "parameter: Apple", "stone").card(440, 92, 250, 30, "result: Any", "stone")
        s.line(305, 84, 305, 40, "ln", head=True).line(565, 40, 565, 84, "ln", head=True)
        s.text(305, 142, "in: an Apple goes in as a Fruit", "cap").text(565, 142, "out: a String comes out as Any", "cap")
        return s.svg()
    s = Svg(340, 250, label)
    s.text(170, 16, "The function that you have", "lbl")
    s.card(10, 26, 152, 30, "parameter: Fruit", "acc").card(178, 26, 152, 30, "result: String", "stone")
    s.line(86, 108, 86, 64, "ln", head=True).line(254, 64, 254, 108, "ln", head=True)
    s.card(10, 116, 152, 30, "parameter: Apple", "stone").card(178, 116, 152, 30, "result: Any", "stone")
    s.text(170, 168, "The type that the use asks for", "lbl")
    s.text(10, 200, "in: an Apple goes in as a Fruit", "cap sm", "start")
    s.text(10, 226, "out: a String comes out as Any", "cap sm", "start")
    return s.svg()

FIG2 = figure("A `(Fruit) -> String` passes as an `(Apple) -> Any`: wider on the left of the arrow, narrower on the right",
              "The function `label` of `HandlerDemo`, and the type of the variable `appleLabel` that takes it. An arrow shows the direction of a value.",
              fig2(True), fig2(False),
              "From `HandlerDemo` on the test Mac: `val appleLabel: (Apple) -> Any = label` compiled, and the demo printed `price card for Fuji`.")

# ------------------------------------------------------------------ part 4
K_SIGN = cut(f"{P}/SignDemo.kt", "interface SortingBin<in T>", "// fun dropInto") + "\n}"
J_SIGN = cut(f"{J}/SignDemoJava.java", "interface SortingBin<T>", "T peek();") + "\n}\n\n" + cut(f"{J}/SignDemoJava.java", "SortingBin<? super Apple> view", "// Apple apple = view.peek();")

S3 = """Use `T` only where values go in, in a type with `in T`. The compiler checks each member, and the rule is the mirror of the rule for `out`.

A parameter type is an in-position: the value comes from the caller. A return type and a `val` are out-positions: the value goes to the caller. Why does a `Bin<in T>` have no `fun peek(): T`? Through the type `Bin<Apple>`, `peek()` promises an `Apple`, and the compost bin can hold a lemon.

`SignDemo` has one line for each case:

""" + pair(K_SIGN, J_SIGN) + """

Line 1 stops the build, and the message names the position:

```text
e: .../SignDemo.kt:8:17 Type parameter 'T' is declared as 'in' but occurs in 'out' position in type 'T (of interface SortingBin<in T>)'.
```

Line 2, the `val`, gave the same message.

A function type turns a position around, because a function takes its parameter in. Follow the value:

- `dropper(): (T) -> Unit` compiles. The caller gets a function, and gives it a `T`: the value goes in.
- Line 3, `forEachInside(f: (T) -> Unit)`, gave `'out' position`. The bin calls `f` with a `T`: the value comes out.

A sign for each position gives the same answer with no trace. An out-position is plus, and an in-position is minus. For a type inside a type, multiply the signs:

1. `dropAll(items: List<T>)` is a parameter with a `List<out E>`: minus times plus is minus. It compiles.
2. Line 3 is the parameter of a parameter: minus times minus is plus. That is an out-position.
3. Line 5, `dropInto(crate: MutableList<T>)`, has an invariant type argument. The message says `occurs in 'invariant' position`.

`Chute<out T>` in the same file has the mirror results: lines 6 and 7 gave `'in' position`.

Here the picture of the bin breaks. A real compost bin has an open top, and each person can look in. A `Bin<in T>` has no member that gives a `T` out.

Java checks at the use. The `SortingBin<T>` of the Java twin has a `drop` and a `peek`. Through `SortingBin<? super Apple> view`, `view.drop(...)` compiles, and `Object top = view.peek()` compiles. The demo printed `top of the bin: Gala`. `Apple apple = view.peek()` stopped with `CAP#1 cannot be converted to Apple`.

Next action: do the box below, and write your guess for lines 1 to 5 first."""

def sides(label, name, rows, wide):
    """One interface and its members. The left side is the way in, and the right side is the way out.
    rows: (member, hue, way in, way out). A way is True (open), False (refused) or None."""
    s = Svg(700 if wide else 340, 52 + 36 * len(rows), label)
    m = -18 if any(r[3] for r in rows) else 14   # the long words at one side move the drawing to the other side
    x, w = (180 + m, 340) if wide else (44, 252)
    if wide:
        s.rect(x, 4, w, 44 + 36 * len(rows), "card stone")
    s.text(x + w / 2, 26, name)
    for i, (member, hue, go_in, go_out) in enumerate(rows):
        y = 38 + i * 36
        s.card(x + (10 if wide else 0), y, w - (20 if wide else 0), 28, member, hue, "lbl" if wide else "lbl sm")
        a, b, c, d = (134 + m, 173 + m, 527 + m, 566 + m) if wide else (10, 38, 302, 330)
        if go_in is not None:
            s.line(a, y + 14, b, y + 14, "ln", True) if go_in else stop(s, a, y + 14, b - 3, y + 14)
        if go_out is not None:
            s.line(c, y + 14, d, y + 14, "ln", True) if go_out else stop(s, c, y + 14, d - 3, y + 14)
        if wide and go_in is not None:
            s.text(124 + m, y + 19, "a T goes in" if go_in else "refused", "cap", "end")
        if wide and go_out is not None:
            s.text(576 + m, y + 19, "a T comes out" if go_out else "refused", "cap", "start")
    return s.svg()
L3 = ("The interface SortingBin with in T and five members. drop has a parameter of type T, and dropper gives a function that takes a T: a T goes in, and the two compile. peek returns a T, and forEachInside gives a T to its function: "
      "the way out is refused. dropInto has a MutableList of T, which goes the two ways, and its way out is refused.")
ROWS3 = [("drop(item: T)", "mint", True, None), ("dropper(): (T) -> Unit", "mint", True, None), ("peek(): T", "acc", None, False),
         ("forEachInside(f: (T) -> Unit)", "bad", None, False), ("dropInto(crate: MutableList<T>)", "bad", True, False)]
FIG3 = figure("In `SortingBin<in T>`, a `T` can go in, and each way out is closed",
              "Five members in `SignDemo`. An arrow at the left is a `T` that goes in. A line at the right is a `T` that cannot come out.",
              sides(L3, "SortingBin<in T>", ROWS3, True), sides(L3, "SortingBin<in T>", ROWS3, False),
              "From `SignDemo` on the test Mac, with Kotlin 2.4.21. `peek` and `forEachInside` gave `occurs in 'out' position`, and `dropInto` gave `occurs in 'invariant' position`.")

# ------------------------------------------------------------------ part 5
K_PECS = cut(f"{P}/PecsDemo.kt", "/** Copy from a producer", "for (x in from) to.add(x)") + "\n}\n\n" + cut(f"{P}/PecsDemo.kt", "copyInto(apples, shelf)", "// copyInto(shelf, mutableListOf<Apple>())")
J_PECS = cut(f"{J}/PecsDemoJava.java", "// the same form as java.util.Collections.copy", "for (T x : from) to.add(x);") + "\n}\n\n" + cut(f"{J}/PecsDemoJava.java", "copyInto(apples, shelf);", "// copyInto(shelf, new ArrayList<Apple>());")

S4 = """Ask one question for each parameter: does it give you values of `T`, or does it take values of `T` from you? The answer gives the word.

Java programmers know this rule as PECS: Producer Extends, Consumer Super. The name is from the book Effective Java by Joshua Bloch, item 31. The Kotlin documentation quotes it in its text about `out` and `in`.

`PecsDemo` has one parameter of each kind. `from` only gives values, and `to` only takes values:

""" + pair(K_PECS, J_PECS) + """

The demo copies two apples onto a shelf with a lemon, and into a list with a paper bag. On the test Mac, it printed:

```text
shelf = [Eureka, Gala, Fuji], anything = [a paper bag, Gala, Fuji]
```

The Kotlin function has one `in`, on `to`. `from` is a read-only `List`, and that type has `out` on its declaration. Java needs the two wildcards, because no Java type has variance on its declaration.

The JDK has the same form: `Collections.copy(List<? super T> dest, List<? extends T> src)`. The Java twin calls it, and printed `slots = [Gala, Fuji]`. The signature is from `Collections.java` in the `src.zip` of OpenJDK 25.0.5.

The wrong line copies the shelf, with its lemon, into a list of apples. It stopped with:

```text
e: .../PecsDemo.kt:33:21 Argument type mismatch: actual type is 'MutableList<Apple>', but 'MutableList<in Fruit>' was expected.
```

A parameter that gives and takes gets the plain `T`. `MutableList` is such a type, so its declaration has no `out` and no `in`. The `MutableList<in T>` of `to` is an `in` for one use. The lesson on use-site variance and type projections has that subject.

Next action: run the box below, and say which parameter is the consumer."""

def fig4(wide):
    label = ("The way of a T through copyInto. The producer, from, gives a T to copyInto, and its word is out, or question mark extends T in Java. "
             "copyInto gives the T to the consumer, to, and its word is in, or question mark super T in Java.")
    parts = [("from: the producer", "it gives a T", "peach", "out, or ? extends"), ("copyInto", "it moves each item", "sky", None), ("to: the consumer", "it takes a T", "lilac", "in, or ? super")]
    if wide:
        s = Svg(700, 126, label)
        for i, (t, sub, hue, word) in enumerate(parts):
            x = 10 + i * 248
            s.card(x, 8, 184, 50, t, hue, sub=sub)
            if i:
                s.line(x - 57, 33, x - 7, 33, "ln", True).text(x - 32, 25, "a T", "cap")
            if word:
                s.line(x + 92, 64, x + 92, 82, "ln-b").card(x, 86, 184, 34, word, "acc" if i == 2 else "stone")
        return s.svg()
    s = Svg(340, 222, label)
    for i, (t, sub, hue, word) in enumerate(parts):
        y = 4 + i * 82
        s.card(10, y, 160, 50, t, hue, "lbl sm", sub=sub)
        if i:
            s.line(90, y - 26, 90, y - 6, "ln", True).text(104, y - 11, "a T", "cap", "start")
        if word:
            s.line(174, y + 25, 184, y + 25, "ln-b").card(188, y + 8, 142, 34, word.replace(", or", " or"), "acc" if i == 2 else "stone", "cap sm")
    return s.svg()
FIG4 = figure("A `T` leaves the producer and goes into the consumer, and the direction gives the word",
              "The two parameters of `copyInto(from, to)` in `PecsDemo`. Follow the arrows of the `T`. A dotted line goes to the Kotlin word and the Java wildcard.",
              fig4(True), fig4(False),
              "In `PecsDemo.kt`, `from` is a `List`, so its `out` is on the declaration of the type. A parameter that gives and takes has no word.")

# ------------------------------------------------------------------ worked example
B = f"{P}/BellDemo.kt"
BJ = f"{J}/BellDemoJava.java"
W_K0 = cut(B, "val appleSign", "val stockCount")
W_J0 = cut(BJ, "static final Consumer<Apple> APPLE_SIGN", "static final Consumer<Fruit> STOCK_COUNT")
W_K1 = cut(B, "class DeliveryBell<E>", "return listeners.size") + "\n    }\n}"
W_J1 = cut(BJ, "static final class DeliveryBell<E>", "return listeners.size();") + "\n    }\n}"
W_K2 = cut(B, "val apples = DeliveryBell<Apple>()", "println(\"listeners called: ${apples.ring")
W_J2 = cut(BJ, "DeliveryBell<Apple> apples", "System.out.println(\"listeners called: \" + apples.ring")
W_K3 = cut(B, "val allFruit", "// allFruit.listen(appleSign)")
W_J3 = cut(BJ, "DeliveryBell<Fruit> allFruit", "System.out.println(\"listeners called: \" + allFruit.ring") + "\n\n" + cut(BJ, "// Wrong line 1", "// allFruit.listen(APPLE_SIGN);")

# ------------------------------------------------------------------ compare, drill
C_K = cut(f"{P}/BinDemo.kt", "interface Bin<in T>", "fun drop(item: T)") + "\n}\n\n" + cut(f"{P}/BinDemo.kt", "/** The job of the helper", "for (a in apples) into.drop(a)") + "\n}"
D_K = cut(f"{P}/PecsDemo.kt", "/** The drill", "crate.add(crate[0])") + "\n}"
D_J = cut(f"{J}/PecsDemoJava.java", "/** The drill", "crate.add(crate.get(0));") + "\n}"

# ------------------------------------------------------------------ the record
L = {
 "id": "gen-05",
 "format": 2,
 "title": "Contravariance with in: consumers",
 "minutes": 65,
 "goal": "By the end, you can say when a generic type is a consumer, and declare it `in` in Kotlin or write `? super` in Java. You can choose `out`, `in` or the plain type for each parameter of a signature.",
 "before": [
  {"id": "gen-04", "idea": "A type that only gives values of `T` out has `out T`, and a `Dispenser<Apple>` then passes as a `Dispenser<Fruit>`."},
  {"id": "gen-03", "idea": "A generic type is invariant until its declaration says more: a `MutableList<Apple>` is not a `MutableList<Fruit>`."}
 ],
 "warmup": {
  "q": "`interface Bin<in T> { fun drop(item: T) }`. `compost` is a `Bin<Fruit>` that takes each fruit. A function takes a `Bin<Apple>`. Does `compost` pass?",
  "options": ["No: `Fruit` is the wider type, so only a `Bin<Apple>` passes as a `Bin<Fruit>`", "Yes: a bin that takes each fruit takes each apple", "Only with the cast `compost as Bin<Apple>`", "Only if the declaration says `Bin<out T>`"],
  "answer": 1,
  "why": "The function can only drop apples into the bin, and a bin for each fruit takes them. `BinDemo` gave a `Bin<Fruit>` to `throwOut(apples, into: Bin<Apple>)` on the test Mac, and printed `compost: Gala, 180 g`. With no `in` on the interface, the same call stopped with an argument type mismatch."
 },
 "sections": [
  {"h": "A type that only takes `T` in can be contravariant", "body": S0, "figure": FIG0,
   "refs": [{"title": "Generics: declaration-site variance (Kotlin documentation)", "url": "https://kotlinlang.org/docs/generics.html#declaration-site-variance", "kind": "docs"}],
   "try": {"title": "Use the compost bin as a bin for apples", "minutes": 4,
    "steps": ["Run the command of the box from the `labs` folder, and read the five lines.",
              "Remove the slashes of wrong line 1, and run. Then put them back.",
              "Do the same with wrong line 2.",
              "In the Java twin, do the same with its two wrong lines, one at a time."],
    "code": demo("BinDemo"),
    "expect": """The demo prints `compost: Gala, 180 g`, `compost: Fuji, 150 g`, `compost: Fuji, 140 g`, `compost: Eureka, 120 g` and `plain bin: Gala`. Wrong line 1 gives `Argument type mismatch: actual type is 'PlainBin<Fruit>', but 'PlainBin<Apple>' was expected.` Wrong line 2 gives `Initializer type mismatch: expected 'Bin<Fruit>', actual 'Bin<Apple>'.`

The Java twin prints the four `compost` lines. Its wrong lines give `Bin<Fruit> cannot be converted to Bin<Apple>` and `Lemon cannot be converted to CAP#1`. From Kotlin 2.4.21 and OpenJDK 25.0.5 on the test Mac. Another version can print other words."""}},
  {"h": "One `Comparator<Fruit>` sorts apples and lemons", "body": S1, "figure": FIG1,
   "refs": [{"title": "sortedWith (Kotlin standard library API)", "url": "https://kotlinlang.org/api/core/kotlin-stdlib/kotlin.collections/sorted-with.html", "kind": "docs"}],
   "try": {"title": "Sort two lists with one comparator", "minutes": 4,
    "steps": ["Run the command of the box, and read the four lines.",
              "Remove the slashes of wrong line 1, and run. Then put them back.",
              "Do the same with wrong line 2, and read the type that the compiler gives to `T`.",
              "In the Java twin, do the same with its two wrong lines, one at a time."],
    "code": demo("ComparatorDemo"),
    "expect": """The demo prints `[Fuji 150 g, Gala 180 g]`, `[Eureka 95 g, Eureka 120 g]`, `forApples compares Gala with Fuji: 1` and `lightest: Fuji, lightestStrict: Fuji`. Wrong line 1 gives `Initializer type mismatch: expected 'Comparator<Apple>', actual 'Comparator<Fruit>'.` Wrong line 2 gives `Initializer type mismatch: expected 'Apple', actual 'Fruit'.`

In the Java twin, wrong line 1 gives `Comparator<Fruit> cannot be converted to Comparator<Apple>`. Wrong line 2 gives `inference variable T has incompatible equality constraints Fruit,Apple`. From Kotlin 2.4.21 and OpenJDK 25.0.5 on the test Mac. Another version can print other words."""}},
  {"h": "A function type takes its parameter in, and gives its result out", "body": S2, "figure": FIG2,
   "try": {"title": "Use a scale for each fruit as a scale for apples", "minutes": 4,
    "steps": ["Run the command of the box, and read the two lines.",
              "Remove the slashes of wrong line 1, and run. Then put them back.",
              "Do the same with wrong line 2.",
              "In the Java twin, do the same with its two wrong lines, one at a time."],
    "code": demo("HandlerDemo"),
    "expect": """The demo prints `scale: Gala, 180 g` and `price card for Fuji`. Wrong line 1 gives `Initializer type mismatch: expected '(Fruit) -> Unit', actual '(Apple) -> Unit'.` Wrong line 2 gives `Initializer type mismatch: expected '(Fruit) -> String', actual '(Apple) -> Any'.`

The Java twin prints the same two lines. Its wrong lines give `Consumer<Fruit> cannot be converted to Consumer<Apple>` and `Function<Fruit,String> cannot be converted to Function<Apple,Object>`. From Kotlin 2.4.21 and OpenJDK 25.0.5 on the test Mac. Another version can print other words."""}},
  {"h": "With `in`, `T` appears only where values go in", "body": S3, "figure": FIG3,
   "try": {"title": "Find the positions that the compiler refuses", "minutes": 5,
    "steps": ["Read `SignDemo.kt`, and write for each line 1 to 7 the sign of the position of `T`.",
              "Remove the slashes of line 1, run the command of the box, and read the position in the message.",
              "Put the slashes back, and do lines 2 to 7, one at a time.",
              "In the Java twin, remove the slashes of the wrong line, and run."],
    "code": demo("SignDemo"),
    "expect": """With no line turned on, the demo prints `the bin holds 470 g`. Lines 1 to 4 give `declared as 'in' but occurs in 'out' position`. Line 5 gives `occurs in 'invariant' position`. Lines 6 and 7, in `Chute<out T>`, give `declared as 'out' but occurs in 'in' position`.

The Java twin prints `top of the bin: Gala`. Its wrong line gives `CAP#1 cannot be converted to Apple`. From Kotlin 2.4.21 and OpenJDK 25.0.5 on the test Mac. Another version can print other words."""}},
  {"h": "PECS: a producer gets `extends`, and a consumer gets `super`", "body": S4, "figure": FIG4,
   "refs": [{"title": "Generics: variance and wildcards, with PECS (Kotlin documentation)", "url": "https://kotlinlang.org/docs/generics.html", "kind": "docs"},
            {"title": "Collections.copy (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/Collections.html", "kind": "docs"}],
   "try": {"title": "Copy from a producer into a consumer", "minutes": 3,
    "steps": ["Run the command of the box, and read the four lines.",
              "Remove the slashes of the wrong line, and run. Then put them back.",
              "Run the Java twin, and do the same with its wrong line."],
    "code": demo("PecsDemo"),
    "expect": """The demo prints `shelf = [Eureka, Gala, Fuji], anything = [a paper bag, Gala, Fuji]`. The next three lines come from `stockUp`, the function of the drill. The wrong line gives `Argument type mismatch: actual type is 'MutableList<Apple>', but 'MutableList<in Fruit>' was expected.`

The Java twin also prints `slots = [Gala, Fuji]`. Its wrong line gives `method copyInto in class PecsDemoJava cannot be applied to given types`, with the reason `inference variable T has incompatible bounds`. From Kotlin 2.4.21 and OpenJDK 25.0.5 on the test Mac. Another version can print other words."""}}
 ],
 "analogy": "Picture the compost bin behind the shop. Bruised fruit goes in: apples, lemons, each kind. The bin gives nothing back. A helper who sorts apples asks for a bin for bruised apples, and the compost bin does that work.\n\nThe open top is a parameter: a `T` goes in. The word `in` is a sticker on the bin: top only, no lever. With the sticker, a bin for each fruit is a bin for apples.\n\nThe picture breaks in one place. A real compost bin has an open top, and each person can look in. A `Bin<in T>` has no member that gives a `T` out: in `SignDemo`, `fun peek(): T` stopped the build.",
 "in_your_world": "You meet consumers each day: a comparator, a listener, a callback, a sink that takes records. In Kotlin, a function type has the variance already. A Java interface such as `Comparator` or `Consumer` does not, so the parameter says `Comparator<in T>` or `Consumer<? super T>`. In a review, look at a parameter of type `Comparator<X>` or `Consumer<X>` with no `in` and no `? super`. In `ComparatorDemoJava`, such a helper refused a comparator for all fruit with a list of apples.",
 "mistake": "The usual mistake is to expect one direction for each generic type. An `Apple` is a `Fruit`, so a dispenser of apples is a dispenser of fruit. That is correct for a producer only. For a consumer, the direction turns around: in `BinDemo`, a `Bin<Fruit>` passed as a `Bin<Apple>`, and `val back: Bin<Fruit> = appleBin` stopped the build. Ask what the type does with `T`. If values only go in, the type for the wider `T` does the work of the type for the narrower `T`.",
 "compare": {
  "title": "A consumer: one word in Kotlin, a wildcard at each use in Java",
  "java": {"title": "BinDemoJava.java", "src": J_BIN},
  "kotlin": {"title": "BinDemo.kt", "src": C_K},
  "note": """The safety rule is the same: through a contravariant type, a value of `T` goes in, and no `T` comes out. The two demos printed `compost: Gala, 180 g`.

The difference is the place of the word. In Kotlin, the author of `Bin` writes `in` one time, and each parameter of type `Bin<Apple>` then accepts a `Bin<Fruit>`. In Java, each method writes `? super`. A method without it refused the compost bin: `Bin<Fruit> cannot be converted to Bin<Apple>`. For Java callers, Kotlin writes the wildcard: `javap` printed `throwOut(List<Apple>, Bin<? super Apple>)` for the Kotlin function, with the package names left out here."""
 },
 "worked": {
  "title": "A delivery bell that accepts a listener for each fruit",
  "steps": [
   {"say": "The shop has a bell by the back door. When an item arrives, the bell calls each listener with that item. The sign writer listens for apples, and the stock keeper counts each fruit. You want the two of them on the bell for apples. Name the roles first: the bell gives each item out, and a listener takes it in.",
    "code": W_K0, "lang": "kotlin", "alt_code": W_J0, "alt_lang": "java"},
   {"say": "Write `listen` with the listener as a consumer of `E`. In Kotlin, the function type `(E) -> Unit` is sufficient, because a function type takes its parameter in. In Java, the parameter is `Consumer<? super E>`. The first draft of the Java class, `listenStrict(Consumer<E> listener)`, refused the stock keeper: `Consumer<Fruit> cannot be converted to Consumer<Apple>`.",
    "code": W_K1, "lang": "kotlin", "alt_code": W_J1, "alt_lang": "java"},
   {"say": "Put the two listeners on the bell for apples, and ring it. `BellDemo` printed `sign: Gala, 180 g`, `stock: Gala` and `listeners called: 2`. The stock keeper is a `(Fruit) -> Unit`, and the bell for apples accepts it.",
    "code": W_K2, "lang": "kotlin", "alt_code": W_J2, "alt_lang": "java"},
   {"say": "The reverse direction stops the build. A bell for each fruit can ring with a lemon, and the sign writer takes apples only. `allFruit.listen(appleSign)` stopped with `Argument type mismatch: actual type is '(Apple) -> Unit', but '(Fruit) -> Unit' was expected.` In Java: `Consumer<Apple> cannot be converted to Consumer<? super Fruit>`.",
    "code": W_K3, "lang": "kotlin", "alt_code": W_J3, "alt_lang": "java"}
  ]
 },
 "lab": {
  "title": "A contravariant Bin, a comparator for all fruit, a delivery bell",
  "minutes": 15,
  "files": [f"{lab}/main/kotlin/workbench/generics/l05/Bin.kt", f"{lab}/main/kotlin/workbench/generics/l05/Sorting.kt", f"{lab}/main/kotlin/workbench/generics/l05/DeliveryBell.kt", f"{lab}/main/kotlin/workbench/generics/l05/Fruit.kt"],
  "run": "./gradlew :generics:test --tests 'workbench.generics.l05.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, all eight failed. One failure says `expected: \"Bin<? super Fruit>\"` and `but was: \"Bin<Fruit>\"`.",
   "In `Bin.kt`, add `in` to the type parameter of `Bin`. Then write `CollectingBin` and `dropAll`.",
   "Add `in` to `CollectingBin` too, and run. Read the position in the message, and then take the `in` away.",
   "Write `highest` in `Sorting.kt` with a loop, and `listen` and `ring` in `DeliveryBell.kt`.",
   "Run the tests again, until all eight pass."
  ],
  "hints": [
   "With `in` on `CollectingBin`, the message says `occurs in 'out' position in type 'List<T (of class CollectingBin<in T>)>'`. The member `items` gives a `T` out, so the class stays invariant.",
   "Keep a private `ArrayList<T>`, and return `dropped.toList()` from `items`. That is a copy, and one test checks it.",
   "`private val listeners = ArrayList<(E) -> Unit>()` is the full storage of `DeliveryBell`. `ring` returns `listeners.size`."
  ],
  "done_when": "All eight tests in `ContravarianceTest` pass."
 },
 "drill": {
  "title": "Choose out or in for five parameters",
  "minutes": 4,
  "prompt": "Close this page. Write the function `stockUp` with five parameters, in Kotlin and then in Java. Give each parameter the type with the correct variance.\n\n`source` is a list that you only read fruit from. `bag` is a mutable list that you only add fruit to. `order` is a comparator of fruit. `onArrival` is a function that you call with each fruit. `crate` is a mutable list that you read and write.",
  "answer": {"lang": "kotlin", "src": D_K, "alt": {"lang": "java", "title": "PecsDemoJava.java", "src": D_J}}
 },
 "recap": [
  "A consumer only takes values of `T` in, so a consumer of fruit is safe as a consumer of apples. That is contravariance, and Kotlin declares it with `in T`.",
  "`java.util.Comparator` is a Java interface, so Kotlin treats it as invariant. A parameter says `Comparator<in T>`, and Java says `Comparator<? super T>`.",
  "A function type takes its parameter in and gives its result out, so a `(Fruit) -> String` passes as an `(Apple) -> Any`.",
  "In a type with `in T`, `T` appears in parameters, and not in return types or `val` properties. A function type turns a position around: multiply the signs.",
  "PECS: a parameter that gives you a `T` gets `out` or `? extends`, and a parameter that takes a `T` gets `in` or `? super`. A parameter that does the two gets the plain type."
 ],
 "quiz": [
  {"q": "`interface Bin<in T> { fun drop(item: T) }`. Which assignment compiles?",
   "options": ["`val a: Bin<Fruit> = appleBin`, with a `Bin<Apple>` on the right", "`val b: Bin<Any> = compost`, with a `Bin<Fruit>` on the right", "`val c: Bin<Apple> = compost`, with a `Bin<Fruit>` on the right", "None of them, because a generic type is invariant"],
   "answer": 2,
   "why": "With `in`, a bin for the wider type passes as a bin for the narrower type. The two other assignments go to a wider type, and then a lemon or a paper bag has a way in. `BinDemo` gave `expected 'Bin<Fruit>', actual 'Bin<Apple>'` for such a line."},
  {"q": "You add one member to `interface SortingBin<in T>`. Which one compiles?",
   "options": ["`fun dropAll(items: List<T>)`", "`fun peek(): T`", "`fun forEachInside(f: (T) -> Unit)`", "`fun dropInto(crate: MutableList<T>)`"],
   "answer": 0,
   "why": "A `List<out E>` in a parameter is minus times plus, so `T` is in an in-position. In `SignDemo`, `peek` and `forEachInside` gave `'out' position`, and `dropInto` gave `'invariant' position`."},
  {"q": "Your Kotlin helper is `fun <T> best(items: MutableList<T>, order: Comparator<T>): T`. A caller has a `MutableList<Apple>` and a `Comparator<Fruit>`. What is the correct change?",
   "options": ["Ask the caller to write a second comparator for `Apple`", "Cast the comparator with `as Comparator<T>` in the body", "Change the parameter to `Comparator<out T>`", "Change the parameter to `Comparator<in T>`"],
   "answer": 3,
   "why": "The comparator takes values in, so it is a consumer. `Comparator` is a Java interface with no variance on its declaration, so the `in` goes on the use. In `ComparatorDemo`, `val forApples: Comparator<in Apple> = byWeight` compiles, and the plain type does not."},
  {"q": "A Java method is `static void onDelivery(Consumer<Apple> listener)`. A person on your team has a `Consumer<Fruit>` that counts the stock. Which parameter type accepts it?",
   "options": ["`Consumer<? extends Apple>`", "`Consumer<? super Apple>`", "`Consumer<Object>`", "`Consumer<? extends Fruit>`, with a cast of each apple"],
   "answer": 1,
   "why": "The method gives apples to the listener, so the listener is a consumer, and PECS says `? super`. In `BellDemoJava`, `listenStrict(Consumer<E>)` gave `Consumer<Fruit> cannot be converted to Consumer<Apple>`, and `listen(Consumer<? super E>)` accepted the same listener."},
  {"q": "`class Tray<out T>` has a member `fun <R> map(f: (T) -> R): Tray<R>`. Why does the compiler accept the `T` in that parameter?",
   "options": ["`map` has a type parameter of its own, and that turns the check off", "The check does not read functions that return a new object", "The class gives the `T` to `f`, so the value goes out", "The compiler reads `T` as `Any?` in a function type"],
   "answer": 2,
   "why": "`T` is the parameter of a parameter: minus times minus is plus, an out-position. The class calls `f` and gives it a `T`. In `PositionsDemo`, a plain parameter of type `T` in a class with `out` gave `'in' position`.",
   "from": "gen-04"}
 ],
 "flashcards": [
  {"front": "What is a consumer?", "back": "A type whose values of `T` only go in: parameters of type `T`, and no return type `T`."},
  {"front": "What does `in T` on a declaration give?", "back": "Contravariance: a `Bin<Fruit>` passes as a `Bin<Apple>`. The compiler then refuses each `T` in an out-position."},
  {"front": "How does Java write \"a bin of Apple, or of a supertype of Apple\"?", "back": "`Bin<? super Apple>`, at each use."},
  {"front": "Is a `(Fruit) -> Unit` an `(Apple) -> Unit`?", "back": "Yes. A function type takes its parameter in, so a function for the wider type passes."},
  {"front": "Why does Kotlin code write `Comparator<in T>`?", "back": "`Comparator` is the Java interface `java.util.Comparator`. It has no variance on its declaration, so Kotlin treats it as invariant."},
  {"front": "What does PECS say?", "back": "Producer Extends, Consumer Super. In Kotlin: a producer gets `out`, and a consumer gets `in`."},
  {"front": "Which position is `T` in `fun each(f: (T) -> Unit)`?", "back": "An out-position: the parameter of a parameter, minus times minus. It compiles with `out T`, and not with `in T`."}
 ],
 "terms": [
  {"term": "Consumer", "plain": "A type that only takes values of `T` in, such as a bin, a comparator or a listener."},
  {"term": "Contravariant", "plain": "The subtype arrow turns around: a `Bin<Fruit>` is a `Bin<Apple>`."},
  {"term": "in", "plain": "The Kotlin word on a type parameter that declares a type contravariant: values of `T` only go in."},
  {"term": "? super T", "plain": "The Java wildcard for a consumer, at one use: `T`, or a supertype of `T`."},
  {"term": "Function type", "plain": "The type of a function value, such as `(Fruit) -> Unit`. It takes its parameter in, and gives its result out."},
  {"term": "Sign rule", "plain": "An out-position is plus, and an in-position is minus. For a type inside a type, multiply the signs."},
  {"term": "PECS", "plain": "Producer Extends, Consumer Super: the Java rule for the choice of a wildcard."}
 ],
 "explain_back": {
  "prompt": "A person on your team asks: \"Why is a bin of `Fruit` a subtype of a bin of `Apple`? That is the wrong direction.\" Answer, and say how Java writes the same idea.",
  "answer": "A subtype is a type that is safe where the other type is expected. Code that expects a bin for apples can only drop apples into it. A bin that takes each fruit takes those apples, so it is safe there. The reverse is not safe: a bin for apples only, used as a bin for each fruit, can get a lemon. So for a type that only takes values in, the type for the wider `T` passes as the type for the narrower `T`. Kotlin declares that one time, with `interface Bin<in T>`. Java writes it at each use: `Bin<? super Apple>`."
 },
 "deeper": {
  "minutes": 8,
  "body": """`Comparable` is a contravariant type too. In `ComparableDemo`, `ByGrams` is a `Comparable<Fruit>`, and `val forApples: Comparable<Apple> = forFruit` compiles with no `in` at the use. The Kotlin declaration is `interface Comparable<in T>`.

That helps with a bound. `LocalDate` implements `Comparable<ChronoLocalDate>`. With `fun <T : Comparable<T>> maxOf2(a: T, b: T): T`, the demo took two `LocalDate` values, kept the type `LocalDate`, and printed `2026-11-20`. `javap` printed the Java form of that bound: `<T extends java.lang.Comparable<? super T>>`. A Java method with the bound `Comparable<T>` gives a `ChronoLocalDate` for the same two dates. `LocalDate lost = maxStrict(...)` stopped with `inference variable T has incompatible bounds`.

The sign rule also works for a type argument. In `Chute<out T>` of `SignDemo`, `fun isBefore(other: Comparable<T>)` compiles: minus for the parameter, times minus for the `in` of `Comparable`, is plus. A `MutableList<T>` has no sign, because it is invariant. It does not compile in a type with `in T`, as line 5 shows.

One caution for Java callers. `javap` printed `listen(kotlin.jvm.functions.Function1<? super E, kotlin.Unit>)` for the Kotlin `DeliveryBell`. A Java lambda fits, and it must return `Unit.INSTANCE`. In `BellDemoJava`, a lambda with no return stopped with `bad return type in lambda expression` and `void cannot be converted to Unit`."""
 },
 "sources": [
  {"title": "Generics: variance, in and out (Kotlin documentation)", "url": "https://kotlinlang.org/docs/generics.html"},
  {"title": "Calling Kotlin from Java: variant generics (Kotlin documentation)", "url": "https://kotlinlang.org/docs/java-to-kotlin-interop.html#variant-generics"},
  {"title": "Sources of the Kotlin standard library: Functions.kt, with Function1<in P1, out R>", "url": "https://github.com/JetBrains/kotlin/blob/master/libraries/stdlib/jvm/runtime/kotlin/jvm/functions/Functions.kt"},
  {"title": "java.util.List, with sort(Comparator<? super E>) (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/List.html"},
  {"title": "Guidelines for wildcard use (The Java Tutorials)", "url": "https://docs.oracle.com/javase/tutorial/java/generics/wildcardGuidelines.html"}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/gen05_stage.py)
from gen05_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/gen-05.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
