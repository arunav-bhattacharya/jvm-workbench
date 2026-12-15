"""Lesson gen-10, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/gen-10.py

Each output and each compiler message in this lesson comes from a run or a compile of a lab demo on the test Mac
(Apple M2 Max, 12 cores, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21, Gradle with --offline). The runs are listed in
brief/retrofit/gen-10.md. A line that says "Not run on the test Mac" gives a fact that was read in a source.
"""
import json, pathlib, sys, textwrap
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, compare, figure

lab = "labs/generics/src"
P = "kotlin/workbench/generics/l10/demo"
J = "java/workbench/generics/l10/demo"
read = lambda p: (ROOT / p).read_text()
run = lambda cls: f"./gradlew :generics:demo -Pmain=workbench.generics.l10.demo.{cls}"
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

# ------------------------------------------------------------------ shared drawings
def rows_fig(rows, label, wide, left=400):
    """Rows of a text and a result card."""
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
def grid_fig(heads, rows, label, wide):
    """A table with two result columns: heads = (a, b), rows = (name, (a, hue), (b, hue))."""
    if wide:
        s = Svg(700, 40 + len(rows) * 36, label)
        s.text(325, 20, heads[0], "lbl").text(575, 20, heads[1], "lbl")
        for i, (name, a, b) in enumerate(rows):
            y = 34 + i * 36
            s.text(10, y + 19, name, "cap", "start")
            s.card(210, y, 230, 28, *a).card(460, y, 230, 28, *b)
        return s.svg()
    s = Svg(340, 28 + len(rows) * 54, label)
    s.text(87, 16, heads[0], "lbl").text(253, 16, heads[1], "lbl")
    for i, (name, a, b) in enumerate(rows):
        y = 24 + i * 54
        s.text(170, y + 15, name, "cap sm")
        s.card(6, y + 21, 162, 28, *a).card(172, y + 21, 162, 28, *b)
    return s.svg()

# ------------------------------------------------------------------ part 1
K_PL = cut(f"{P}/SelfTypeDemo.kt", "open class PlainBuilder", "fun grams") + "\n}"
J_PL = cut(f"{J}/SelfTypeDemoJava.java", "static class PlainBuilder", "PlainBuilder grams") + "\n}"
K_SB = cut(f"{P}/SelfTypeDemo.kt", "abstract class Builder", "protected abstract fun self") + "\n}\n" + cut(f"{P}/SelfTypeDemo.kt", "class GiftBoxBuilder", "override fun self") + "\n}"
J_SB = cut(f"{J}/SelfTypeDemoJava.java", "static abstract class Builder", "protected abstract B self") + "\n}\n" + cut(f"{J}/SelfTypeDemoJava.java", "static final class GiftBoxBuilder", "@Override") + "\n}"

S0 = """Give the base class a type parameter for its own subclass. Then each setter of the base class can return the subclass, and a chain of calls keeps all its methods.

Picture the order forms of the shop. Each form has a line for the weight. A gift-box form has one more line, for the ribbon. A helper writes the weight on a gift-box form, and hands it back with the words "an order form". The ribbon line is still on the paper, but nobody may use it.

In code, the form is a builder: an object that takes one setting at a time, and then makes the result. This is the base class of the first try:

""" + pair(K_PL, J_PL) + """

`PlainGiftBoxBuilder().grams(1_200).ribbon("red")` stopped with:

```text
e: .../SelfTypeDemo.kt:33:48 Unresolved reference 'ribbon' on receiver of type 'PlainBuilder'.
```

`grams` returns a `PlainBuilder`, because that is the only name that the base class knows. The object is correct. On the test Mac (Apple M2 Max, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21), the demo printed `static type PlainBuilder, run-time class PlainGiftBoxBuilder`.

The repair is a blank at the top of the base form: "this is a ___ form". The blank is the type parameter `B`, and each subclass writes its own name there:

""" + pair(K_SB, J_SB) + """

`B : Builder<B>` is a recursive bound: a bound that uses the type parameter itself. Read it as "`B` is a builder that has its own name in the blank". For a `GiftBoxBuilder`, each `B` is `GiftBoxBuilder`, so `grams` returns a `GiftBoxBuilder`. The demo printed `gift box, 1200 g, red ribbon`.

You know the form already. `T : Comparable<T>` is a recursive bound too, and so is the `Enum<E extends Enum<E>>` of Java.

Do you need a builder in Kotlin? Usually not: a data class with default arguments does the work. Write a builder for Java callers, or when you extend a Java class that has one.

Next action: run the box below, and compare the static type with the run-time class."""

def stop(s, x1, y1, x2, y2):
    """A link that does not get through: a line with a bar at its end."""
    s.line(x1, y1, x2, y2)
    s.line(*((x2 - 9, y2, x2 + 9, y2) if x1 == x2 else (x2, y2 - 9, x2, y2 + 9)))
def chain(typ, good):
    """The chain grams, ribbon, and the type that grams gives back."""
    def draw(s, x, y):
        s.card(x + 50, y, 220, 32, "grams(1_200)", "sky")
        s.line(x + 160, y + 38, x + 160, y + 58, "ln-r", True)
        s.card(x + 50, y + 64, 220, 46, typ, "acc" if good else "stone", sub="the type it returns")
        if good:
            s.line(x + 160, y + 116, x + 160, y + 138, "ln", True)
        else:
            stop(s, x + 160, y + 116, x + 160, y + 132)
        s.card(x + 50, y + 144, 220, 46, "ribbon(\"red\")", "sky" if good else "bad", sub="compiles" if good else "does not compile")
        if good:
            s.line(x + 160, y + 196, x + 160, y + 216, "ln", True)
            s.card(x + 20, y + 222, 280, 32, "gift box, 1200 g, red ribbon", "mint")
        else:
            s.card(x + 20, y + 222, 280, 32, "no gift box", "ghost", "cap mute")
    return draw
L0 = ("A comparison of the same chain of calls with two base classes. With PlainBuilder, grams returns a PlainBuilder, and ribbon does not compile. "
      "With Builder of B, grams returns a GiftBoxBuilder, ribbon compiles, and the result is a gift box of 1200 g with a red ribbon.")
V0 = [("PlainBuilder", chain("PlainBuilder", False)), ("Builder<B>", chain("GiftBoxBuilder", True))]
FIG0 = figure("With `B`, the chain keeps `ribbon` after `grams`",
              "The chain `grams(1_200).ribbon(\"red\")` on a gift-box form, with the base class of the first try and with the repair.",
              compare(L0, 256, *V0), compare(L0, 256, *V0, wide=False),
              "From `SelfTypeDemo` on the test Mac: the wrong line gave `Unresolved reference 'ribbon' on receiver of type 'PlainBuilder'.`, and the repair printed `gift box, 1200 g, red ribbon`.")

# ------------------------------------------------------------------ part 2
K_CA = cut(f"{P}/SelfCastDemo.kt", "abstract class CastBuilder", "fun grams") + "\n}\n" + cut(f"{P}/SelfCastDemo.kt", "class CastPickup", "class CastPickup")
J_CA = cut(f"{J}/SelfCastDemoJava.java", "static abstract class CastBuilder", "B grams") + "\n}\n" + cut(f"{J}/SelfCastDemoJava.java", "static final class CastPickup", "static final class CastPickup")

S1 = """Write `self()` as an abstract function, and let each subclass return `this`. Do not write `this as B` in the base class.

Why is `self()` necessary? In the base class, `this` is a `Builder<B>`. The compiler does not know that it is a `B`. A cast makes the code shorter:

""" + pair(K_CA, J_CA) + """

The cast is unchecked, because `B` is erased. Look at `CastPickup`. A person copied the gift-box form for a new order, and did not change the name in the blank. It compiles. On the test Mac, `CastPickup().grams(500).ribbon("red")` gave:

```text
ClassCastException: class workbench.generics.l10.demo.CastPickup cannot be cast to class workbench.generics.l10.demo.CastGiftBox
```

The same mistake with an abstract `self()` does not compile. The compiler sees `this` and the name in the blank next to each other:

```text
e: .../SelfCastDemo.kt:33:85 Return type mismatch: expected 'GiftBoxBuilder', actual 'WrongName'.
```

Java gives `incompatible types: WrongName cannot be converted to GiftBoxBuilder`.

Does the bound stop each wrong name? No. `B : Builder<B>` says only that the name in the blank is the name of some correct builder. The class `Liar` in the demo writes `GiftBoxBuilder` in its blank, and its `self()` makes a new `GiftBoxBuilder`. That compiles too. The demo printed:

```text
the form is a GiftBoxBuilder, the same object? false
```

So `liar.grams(500)` gives you a different form, and the 500 grams are on the first one. The bound cannot say "my own class".

A `self()` with one word in its body, `this`, is the safe form. In a review, look for the name after `Builder<`. It must be the name of the class.

Next action: run the box below, and find the line where the cast fails."""

ROWS1 = [("The correct name in B", ("works", "stone"), ("works", "mint")), ("A wrong name in B", ("fails at run time", "stone"), ("does not compile", "acc"))]
L1 = ("A table of two forms of the base class. With the correct name in B, the two forms work. With a wrong name in B, the cast in the base class fails at run time, "
      "and the abstract self does not compile.")
FIG1 = figure("With `self()`, the compiler finds a wrong name in the blank",
              "Two forms of the base class, with a correct and a wrong name in `B`. The body of `self()` is `this`.",
              grid_fig(("A cast in the base class", "An abstract self()"), ROWS1, L1, True), grid_fig(("A cast", "self()"), ROWS1, L1, False),
              "From `SelfCastDemo` and its wrong line on the test Mac, with Kotlin 2.4.21.")

# ------------------------------------------------------------------ part 3
K_NN = cut(f"{P}/NonNullDemo.kt", "fun <T> elvis", "fun <T> elvis") + "\n\nval note: String? = null\n" + cut(f"{P}/NonNullDemo.kt", "val shown", "val shown")
J_NN = cut(f"{J}/NonNullDemoJava.java", "static <T> T elvis", "static <T> T elvis") + "\n\n" + cut(f"{J}/NonNullDemoJava.java", "String shown", "String shown")
K_UC = cut(f"{P}/NonNullDemo.kt", "class UpperCaser", "override fun") + "\n}"
J_UC = cut(f"{J}/NotNullTransformer.java", "public interface", "@NotNull T transform") + "\n}"

S2 = """Write `T & Any` for a value that is never `null`, also when `T` is a nullable type. Read it as "`T`, with `null` taken out".

A plain `T` can be `String?`, because its default bound is `Any?`. Sometimes you know more. `elvis` gives the first value, or the second one if the first is `null`. The second value must not be `null`, and then the result is never `null`:

""" + pair(K_NN, J_NN) + """

For `T` as `String?`, the type `T & Any` is `String`. So the result goes into a `String` with no `!!`. The demo printed `first = Gala, shown = no note`.

The compiler holds you to it. A function that returns a plain `T` as a `T & Any` stopped with:

```text
e: .../NonNullDemo.kt:31:33 Return type mismatch: expected 'T (of fun <T> forget) & Any', actual 'T (of fun <T> forget)'.
```

A check repairs it. After `if (item != null)`, the compiler knows that `item` is a `T & Any`.

Where do you need this type? The Kotlin documentation gives one main use: you override a Java method with `@NotNull` on a generic parameter. This is such an interface, and a Kotlin class that implements it:

""" + pair(K_UC, J_UC) + """

In a project with only Kotlin code, you will write it rarely, because the compiler finds the type alone. That is also from the documentation.

Two limits:

1. `T` must have a nullable bound. With `<T : Any>`, there is no `null` to take out, and the compiler stops at `T & Any`.
2. Java does not check it. In the class file, the result of `firstNotNullValue` is a plain `T` with the annotation `@NotNull`, and `javac` ignores that. The Java form `elvis(null, null)` compiles, and threw a `NullPointerException` from `Objects.requireNonNull`.

Next action: run the box below, and predict the message of each wrong line."""

ROWS2 = [("firstNotNullValue() on a List<String?>", "the result is a String", "acc"), ("return x, where x is a T", "error: x can be null", "stone"), ("transform(null), with T as String?", "error: a String is not null", "stone"), ("T & Any, with T : Any", "error: no null to take out", "stone")]
L2 = ("A table of four uses of T and Any. firstNotNullValue on a list of nullable strings: the result is a String. Return x, where x is a T: an error, x can be null. "
      "transform with null: an error, a String is not null. T and Any with the bound Any: an error, there is no null to take out.")
FIG2 = figure("For `T` as `String?`, the type `T & Any` is `String`",
              "Four uses of `T & Any` in `NonNullDemo`, and the result of each one.",
              rows_fig(ROWS2, L2, True), rows_fig(ROWS2, L2, False),
              "From `NonNullDemo` and its wrong lines on the test Mac, with Kotlin 2.4.21.")

# ------------------------------------------------------------------ part 4
K_UV = cut(f"{P}/UnsafeVarianceDemo.kt", "class DisplayCase<out T>", "fun last") + "\n}\n\n" + cut(f"{P}/UnsafeVarianceDemo.kt", "val apples: DisplayCase", "anyFruit.add") + "\n" + cut(f"{P}/UnsafeVarianceDemo.kt", "val last: Apple", "val last: Apple")
J_UV = "// Java has no declaration-site variance. An unchecked cast does the same damage.\n" + cut(f"{J}/UnsafeVarianceDemoJava.java", "List<Apple> apples", "((List<Fruit>) view)") + "\n" + cut(f"{J}/UnsafeVarianceDemoJava.java", "Apple last", "Apple last")

S3 = """Use `@UnsafeVariance` only on a parameter that the function compares. Never use it on a parameter that the function keeps.

`List` is `List<out E>`: a display case with a glass front. You take things out, and you put nothing in. An `E` cannot be a parameter. But you call `list.contains(x)` each day, and `x` is an `E`. How is that possible?

This line is from the source of the standard library, version 2.4.21:

```text
public operator fun contains(element: @UnsafeVariance E): Boolean
```

The annotation stops the variance check for this one use of `E`. It is a note on the glass: "you may point at a fruit here". `contains` compares your fruit with the fruits in the case, and keeps nothing. In the demo, a `List<Int>` is a `List<Number>`, and `contains(2.5)` gave `false`. No damage is possible.

Why does `contains` not take an `Any?`? With an `E`, the compiler can find a question that makes no sense. `listOf(180, 150).contains("180")` does not compile. In Java, `contains` takes an `Object`, so the same line compiles and gives `false`.

Now the bad use. `DisplayCase` has a slot in the glass:

""" + pair(K_UV, J_UV) + """

It compiles with no warning. On the test Mac, the last line threw:

```text
ClassCastException: class workbench.generics.l10.demo.Lemon cannot be cast to class workbench.generics.l10.demo.Apple
```

The lemon is in the case of apples. With no annotation, the compiler finds the problem at the declaration of `add`:

```text
e: .../UnsafeVarianceDemo.kt:37:43 Type parameter 'T' is declared as 'out' but occurs in 'in' position in type 'T (of class DisplayCase2<out T>)'.
```

To check a use of the annotation, follow the parameter through the body. Does it go only to `==` or `equals`? Then the use is safe. Does it go into a field or a list? Then remove the annotation, and make the type invariant.

Next action: run the box below, and say which call put the lemon in."""

ROWS3 = [("The body", ("compares", "mint"), ("keeps", "stone")), ("With a wrong type", ("gives false", "mint"), ("puts a lemon in", "stone")), ("The next read", ("correct", "mint"), ("a cast fails", "acc"))]
L3 = ("A table of two functions with the annotation UnsafeVariance. contains of List compares its argument, gives false for a wrong type, and the next read is correct. "
      "add of DisplayCase keeps its argument, puts a lemon in, and a cast fails at the next read with a ClassCastException.")
FIG3 = figure("The annotation is safe on `contains`, and it breaks `add`",
              "Two functions with `@UnsafeVariance`, and what each one does with its argument.",
              grid_fig(("contains of List", "add of DisplayCase"), ROWS3, L3, True), grid_fig(("contains", "add"), ROWS3, L3, False),
              "From `UnsafeVarianceDemo` on the test Mac.")

# ------------------------------------------------------------------ part 5
K_FT = "fun <A, B, C> andThen(first: (A) -> B, second: (B) -> C): (A) -> C\n\n" + cut(f"{P}/FunctionTypesDemo.kt", "val toGrams", "val pipeline")
J_FT = "static <A, B, C> Function<A, C> andThen(Function<A, ? extends B> first, Function<? super B, ? extends C> second)\n\n" + cut(f"{J}/FunctionTypesDemoJava.java", "Function<String, Long> toGrams", "Function<String, CharSequence> pipeline")
K_AL = cut(f"{P}/FunctionTypesDemo.kt", "typealias Listener<E>", "typealias Listener<E>") + "\n\n" + cut(f"{P}/FunctionTypesDemo.kt", "val counter", "forApples(Apple")
J_AL = "// Java has no alias. The caller writes ? super.\n" + cut(f"{J}/FunctionTypesDemoJava.java", "Consumer<Fruit> counter", "forApples.accept")

S4 = """Pass a function that takes more, or that gives something more exact. A function type has an `in` on each parameter and an `out` on its result, so the compiler accepts the two.

`andThen` joins two functions. The second one must take the result of the first one, a `Long`. `describe` takes an `Any`:

""" + pair(K_FT, J_FT) + """

A function that takes each `Any` also takes a `Long`. And a `String` is a `CharSequence`, so the result fits too. On the test Mac, the demo printed `pipeline("1.25") = <1250>`.

In the other direction, it stops. `andThen(toGrams, describe)` takes a `String`, and it cannot be an `(Any) -> String`:

```text
e: .../FunctionTypesDemo.kt:35:36 Initializer type mismatch: expected '(Any) -> String', actual '(String) -> String'.
```

The `Function` of Java has no variance of its own. So each method writes `? super` and `? extends` in its signature. The `andThen` of the JDK does that too.

A long function type makes code hard to read. A type alias gives it a short name:

""" + pair(K_AL, J_AL) + """

An alias is a second name on the label. It makes no new type. So a `Listener<Apple>` is an `(Apple) -> Unit`, and it keeps the `in`: a listener for each fruit is a listener for apples. The demo printed `count Gala`.

In Kotlin 2.3.0, an alias in a class is stable. Source: the release page of Kotlin 2.3.0. Such an alias cannot use the `T` of its class. Wrong line 2 gave `Unresolved reference 'T'.`

Next action: run the box below, and say why wrong line 1 needs a different `toGrams`."""

def fig5(wide):
    label = ("A flow of five cards. The text 1.25, a String, goes into toGrams, which takes a String and gives a Long. The result is 1250, a Long. "
             "It goes into describe, which takes an Any, so it accepts the Long. The result is a String.")
    cards = [("\"1.25\"", "a String", "peach", 84), ("toGrams", "(String) -> Long", "sky", 150), ("1250", "a Long", "peach", 84), ("describe", "(Any) -> String", "acc", 150), ("\"<1250>\"", "a String", "peach", 88)]
    if wide:
        s = Svg(700, 64, label); x = 6
        for i, (a, b, hue, w) in enumerate(cards):
            if i: s.line(x - 27, 32, x - 8, 32, "ln", head=True)
            s.card(x, 8, w, 48, a, hue, sub=b); x += w + 33
        return s.svg()
    s = Svg(340, 356, label)
    for i, (a, b, hue, w) in enumerate(cards):
        s.card(80, 4 + i * 74, 180, 48, a, hue, sub=b)
        if i: s.line(170, 4 + i * 74 - 21, 170, 4 + i * 74 - 7, "ln", head=True)
    return s.svg()
FIG4 = figure("`describe` takes an `Any`, so the `Long` goes in",
              "The way of the text \"1.25\" through the two functions of `pipeline`.",
              fig5(True), fig5(False),
              "From `FunctionTypesDemo` on the test Mac: `pipeline(\"1.25\") = <1250>`.")

# ------------------------------------------------------------------ part 6
K_NO = cut(f"{P}/NothingDemo.kt", "fun fail", "fun fail") + "\n\n" + cut(f"{P}/NothingDemo.kt", "val grams: Long", "val grams: Long") + "\n\n" + cut(f"{P}/NothingDemo.kt", "val empty", "val lemons")
J_NO = cut(f"{J}/NothingDemoJava.java", "static <T> T fail", "static <T> T fail") + "\n\n" + cut(f"{J}/NothingDemoJava.java", "Long read", "Long grams") + "\n\n" + cut(f"{J}/NothingDemoJava.java", "List<Apple> apples", "List<Lemon> lemons")

S5 = """Give a function the result type `Nothing` when it never returns. `Nothing` is a type with no values, and it is a subtype of each other type.

A box with the label "Nothing" can hold no thing. So the label is correct for each shelf: an empty box is a good empty box of apples, and a good empty box of lemons.

""" + pair(K_NO, J_NO) + """

Look at the line with `?:`. The left side is a `Long?`, and the right side calls `fail`. The line needs a `Long`. `fail` gives a `Nothing`, and a `Nothing` is a `Long`, so the types agree. On the test Mac, the demo printed `grams = 180`.

What happens with the result type `Unit`? `Unit` is a type with one value, and it is no `Long`. The line then stopped with `Initializer type mismatch: expected 'Long', actual 'Any'.`

The second use is the empty list. `List` has an `out`, and `Nothing` is a subtype of `Apple`. So a `List<Nothing>` is a `List<Apple>`, and also a `List<Lemon>`. One object is sufficient for all. The demo printed `apples = [], one object? true`.

The literal `null` has the type `Nothing?`. That is the reason why `null` fits each nullable type.

Java has no such type. `fail` in the Java twin is a generic method, and the caller gives the `T`. `Collections.emptyList()` is the same: each call has its own `T`, and the JDK gives one object.

You will use `Nothing` again in the workshop lesson. There, a result has two sides, a problem or a fruit, and `Nothing` is the type of the side that is empty.

Next action: run the box below, and then change the result type of `fail` to `Unit`."""

def fig6(wide):
    label = ("Four types. Nothing is at the bottom, with a line up to each of the three types Long, Apple and Lemon. Nothing is a subtype of each one, and it has no values.")
    if wide:
        s = Svg(700, 152, label)
        for i, (a, hue) in enumerate([("Long", "mint"), ("Apple", "mint"), ("Lemon", "mint")]):
            s.card(60 + i * 215, 6, 150, 40, a, hue)
        s.card(255, 100, 190, 46, "Nothing", "acc", sub="no values")
        s.line(290, 94, 165, 54, "ln", head=True).line(350, 94, 350, 54, "ln", head=True).line(410, 94, 535, 54, "ln", head=True)
        s.text(150, 84, "is a subtype", "cap").text(550, 84, "is a subtype", "cap")
        return s.svg()
    s = Svg(340, 158, label)
    for i, a in enumerate(["Long", "Apple", "Lemon"]):
        s.card(6 + i * 113, 4, 102, 36, a, "mint")
    s.card(90, 106, 160, 46, "Nothing", "acc", sub="no values")
    s.line(130, 100, 70, 48, "ln", head=True).line(170, 100, 170, 48, "ln", head=True).line(210, 100, 270, 48, "ln", head=True)
    s.text(50, 84, "a subtype", "cap sm").text(290, 84, "a subtype", "cap sm")
    return s.svg()
FIG5 = figure("`Nothing` is a subtype of each type, so it fits in each place",
              "Three types of the demo, and the type below them.",
              fig6(True), fig6(False),
              "From `NothingDemo` on the test Mac: a `List<Nothing>` went into a `List<Apple>` and a `List<Lemon>`.")

# ------------------------------------------------------------------ worked example
B, BJ = f"{P}/PickupDemo.kt", f"{J}/PickupDemoJava.java"
W_K0 = "class DraftPickup : Builder<GiftBoxBuilder>() {\n    override fun self(): GiftBoxBuilder = this\n}"
W_J0 = "static class DraftPickup extends Builder<GiftBoxBuilder> {\n    @Override protected GiftBoxBuilder self() { return this; }\n}"
j_short = lambda s: s.replace("SelfTypeDemoJava.Builder", "Builder")

# ------------------------------------------------------------------ the record
MSG = "From Kotlin 2.4.21 and OpenJDK 25.0.5 on the test Mac. Another version can print other words."
L = {
 "id": "gen-10",
 "format": 2,
 "title": "Advanced generics: recursive bounds, T & Any, @UnsafeVariance",
 "minutes": 70,
 "goal": "By the end, you can write a base builder that returns its subclass, in Kotlin and in Java. You can use `T & Any`, `Nothing` and a type alias, and say when `@UnsafeVariance` is safe.",
 "before": [
  {"id": "gen-02", "idea": "A bound such as `T : Comparable<T>` limits the type argument, and gives you the members of the bound."},
  {"id": "gen-04", "idea": "With `out T`, the compiler permits `T` only as a result, so a `List<Apple>` is a `List<Fruit>`."},
  {"id": "gen-08", "idea": "A cast to a type parameter checks nothing, and the error comes at a later line."}
 ],
 "warmup": {
  "q": "`open class Base { fun grams(g: Int): Base = this }` and `class GiftBox : Base() { fun ribbon(c: String): GiftBox = this }`. Which chain compiles?",
  "options": ["`GiftBox().grams(1_200).ribbon(\"red\")`", "`GiftBox().ribbon(\"red\").grams(1_200)`", "The two chains, because the object is a `GiftBox`", "No chain, because `Base` is a different class"],
  "answer": 1,
  "why": "Each call has its declared result type. `ribbon` returns a `GiftBox`, so `grams` can follow. `grams` returns a `Base`, and a `Base` has no `ribbon`. `SelfTypeDemo` shows the message: `Unresolved reference 'ribbon' on receiver of type 'PlainBuilder'.`"
 },
 "sections": [
  {"h": "A recursive bound lets a base class return its subclass", "body": S0, "figure": FIG0,
   "refs": [{"title": "Generics: upper bounds (Kotlin documentation)", "url": "https://kotlinlang.org/docs/generics.html#upper-bounds", "kind": "docs"}],
   "try": {"title": "Break a chain of setters, and repair it", "minutes": 4,
    "steps": ["Run the command of the box from the `labs` folder, and read the two lines.",
              "Remove the slashes of the wrong line, and run. Then put them back.",
              "In the Java twin, do the same with its wrong line."],
    "code": demo("SelfTypeDemo"),
    "expect": """The two demos print `after grams(): static type PlainBuilder, run-time class PlainGiftBoxBuilder` and `gift box, 1200 g, red ribbon`. The wrong line gives `Unresolved reference 'ribbon' on receiver of type 'PlainBuilder'.` Java gives `cannot find symbol`, with `location: class PlainBuilder`. """ + MSG}},
  {"h": "An abstract `self()` finds the wrong name, and a cast does not", "body": S1, "figure": FIG1,
   "try": {"title": "Write the wrong name in the blank", "minutes": 4,
    "steps": ["Run the command of the box, and read the three lines.",
              "Remove the slashes of the wrong line, and run. Then put them back.",
              "Change `CastBuilder<CastGiftBox>` to `CastBuilder<CastPickup>` in `CastPickup`. Predict the message, and run."],
    "code": demo("SelfCastDemo"),
    "expect": """The demo prints `gift box, 1200 g, red ribbon`, the `ClassCastException` and `the form is a GiftBoxBuilder, the same object? false`. The wrong line gives `Return type mismatch: expected 'GiftBoxBuilder', actual 'WrongName'.`

With the correct name in `CastPickup`, the line with `ribbon` does not compile: `Unresolved reference 'ribbon' on receiver of type 'CastPickup'.` That is correct, because a pickup order has no ribbon. """ + MSG}},
  {"h": "`T & Any` takes `null` out of a type", "body": S2, "figure": FIG2,
   "refs": [{"title": "Generics: definitely non-nullable types (Kotlin documentation)", "url": "https://kotlinlang.org/docs/generics.html#definitely-non-nullable-types", "kind": "docs"}],
   "try": {"title": "Take null out of T", "minutes": 4,
    "steps": ["Run the command of the box, and read the two lines.",
              "Remove the slashes of wrong line 1, and run. Then put them back.",
              "Do the same with wrong lines 2 and 3, one at a time.",
              "In the Java twin, remove the slashes of the line with `oops`, and run."],
    "code": demo("NonNullDemo"),
    "expect": """The two demos print `first = Gala, shown = no note` and `transformed = GALA`. Wrong line 1 gives `Return type mismatch`. Wrong line 2 gives `Null cannot be a value of a non-null type 'String'.` Wrong line 3 gives `Intersection types are supported only for definitely non-nullable types: left part must be a type parameter with nullable bounds.`

The Java line compiles. At run time, it throws a `NullPointerException` from `Objects.requireNonNull`. """ + MSG}},
  {"h": "`@UnsafeVariance` is a promise that nobody checks", "body": S3, "figure": FIG3,
   "refs": [{"title": "UnsafeVariance (Kotlin standard library)", "url": "https://kotlinlang.org/api/core/kotlin-stdlib/kotlin/-unsafe-variance/", "kind": "docs"}],
   "try": {"title": "Use the annotation well, and then badly", "minutes": 4,
    "steps": ["Run the command of the box, and read the three lines.",
              "Run the Java twin. Find the answer of `contains` that is different.",
              "Remove the slashes of wrong line 1, and run. Then put them back.",
              "Do the same with wrong line 2."],
    "code": demo("UnsafeVarianceDemo"),
    "expect": """The demo prints `contains(150): true, contains(2.5): false`, `setOf(42L).contains(42): true` and the `ClassCastException`. Java prints `Set.of(42L).contains(42): false` and `contains("180") compiles in Java: false`.

Wrong line 1 gives `Type inference failed. The value of the type parameter 'T' must be mentioned in input types`. Wrong line 2 gives `Type parameter 'T' is declared as 'out' but occurs in 'in' position`. """ + MSG}},
  {"h": "A function type has `in` and `out`, and an alias keeps them", "body": S4, "figure": FIG4,
   "refs": [{"title": "Type aliases (Kotlin documentation)", "url": "https://kotlinlang.org/docs/type-aliases.html", "kind": "docs"}],
   "try": {"title": "Join two functions", "minutes": 4,
    "steps": ["Run the command of the box, and read the four lines.",
              "Remove the slashes of wrong line 1, and run. Then put them back.",
              "Do the same with wrong line 2.",
              "Run the Java twin, and do the same with its wrong line."],
    "code": demo("FunctionTypesDemo"),
    "expect": """The demo prints `pipeline("1.25") = <1250>`, `count Gala`, `count Fuji` and `weigher: 180`. Wrong line 1 gives `Initializer type mismatch: expected '(Any) -> String', actual '(String) -> String'.` Wrong line 2 gives `Unresolved reference 'T'.`

The Java twin also prints `the andThen of the JDK: <350>`. Its wrong line gives `Consumer<Fruit> cannot be converted to Consumer<Apple>`. """ + MSG}},
  {"h": "`Nothing` fits in each place, because it has no values", "body": S5, "figure": FIG5,
   "try": {"title": "Change Nothing to Unit", "minutes": 4,
    "steps": ["Run the command of the box, and read the four lines.",
              "Change the result type of `fail` from `Nothing` to `Unit`, and run.",
              "Put `Nothing` back. Run the Java twin, and compare the two forms of `fail`."],
    "code": demo("NothingDemo"),
    "expect": """The demo prints `grams = 180`, `apples = [], one object? true`, `name = null` and `IllegalArgumentException: not a number: x`. With `Unit`, the two lines with `?: fail(...)` give `Initializer type mismatch: expected 'Long', actual 'Any'.`

The Java twin prints the first two lines. """ + MSG}}
 ],
 "analogy": "Picture a printed order form with a blank at the top: \"this is a ___ form\". A gift-box form has \"gift-box\" in the blank. A helper writes the weight, reads the blank, and hands the paper back as a gift-box form.\n\nThe blank is the type parameter `B`, and the helper is a setter of the base class. `Builder<B>` is the printed paper, and each subclass writes its own name in the blank.\n\nThe picture breaks in one place. A helper in a shop sees a wrong name in the blank. The bound `B : Builder<B>` does not: it accepts the name of each correct builder. Only the line `self() = this` finds the mistake.",
 "in_your_world": "Search your code for `return this as` in Kotlin, and for `return (B) this` or `return (T) this` in Java. Each one is a builder with a cast in its base class. Replace the cast with an abstract `self()`.\n\nDo you look for an `int` in a Java `Set<Long>`? `Set.of(42L).contains(42)` gave `false` in our demo, with no warning. The argument is an `Integer`, and an `Integer` is not equal to a `Long`. Kotlin reads the `42` as a `Long`, because `contains` takes an `E`.",
 "mistake": "The usual mistake is to write `@UnsafeVariance` because the compiler asks for a change. The message says that `T` occurs in `in` position, the annotation removes the message, and the code compiles. But the problem is still there. In `DisplayCase`, the result was a lemon in a case of apples.\n\nThe fix is to ask what the body does with the argument. If the body keeps it, remove the `out`, or put the function into a different class with an invariant `T`.",
 "compare": {
  "title": "A question for a set, with a wrong type",
  "java": {"title": "UnsafeVarianceDemoJava.java", "src": "Set.of(42L).contains(42);              // false: an Integer is not a Long\nList.of(180, 150).contains(\"180\");     // it compiles, and it is always false"},
  "kotlin": {"title": "UnsafeVarianceDemo.kt", "src": "setOf(42L).contains(42)                // true: 42 is a Long here\nlistOf(180, 150).contains(\"180\")       // does not compile"},
  "note": """The `contains` of Java takes an `Object`, so the compiler accepts each argument. A wrong type gives `false`, and you get no message.

The `contains` of Kotlin takes an `E`, with the annotation `@UnsafeVariance`. So the compiler knows the type that you need. It makes a `Long` of the `42`, and it stops the `String`. This is the price and the result of the annotation: one use of `E` with no variance check, and a better check of each call."""
 },
 "worked": {
  "title": "Add a pickup order to the builders",
  "steps": [
   {"say": "A customer takes a pickup order at the counter, at a time of the day. The first draft is a copy of `GiftBoxBuilder`. `PickupDemo` has it as a wrong line: `Return type mismatch: expected 'GiftBoxBuilder', actual 'DraftPickup'.` Java says `DraftPickup cannot be converted to GiftBoxBuilder`.",
    "code": W_K0, "lang": "kotlin", "alt_code": W_J0, "alt_lang": "java"},
   {"say": "The message points at `self()`, and the mistake is in the line above it. Write the name of the class in the blank. Now `this` is a `B`.",
    "code": cut(B, "class PickupBuilder", "override fun self") + "\n}", "lang": "kotlin", "alt_code": j_short(cut(BJ, "static final class PickupBuilder", "@Override protected PickupBuilder") + "\n}"), "alt_lang": "java"},
   {"say": "Add `build()`, with a check for the time. `grams` comes from the base class, and needs no change.",
    "code": cut(B, "fun build()", "fun build()"), "lang": "kotlin", "alt_code": cut(BJ, "Pickup build()", "return new Pickup") + "\n}", "alt_lang": "java"},
   {"say": "Test the chain with the setter of the base class in the first place. `grams` returns a `PickupBuilder`, so `pickupAt` can follow. The demo printed `Pickup(grams=2500, time=17:30)`. With no time, it printed `IllegalStateException: a pickup time is required`.",
    "code": cut(B, "println(PickupBuilder()", "println(PickupBuilder()"), "lang": "kotlin", "alt_code": cut(BJ, "System.out.println(new PickupBuilder()", "System.out.println(new PickupBuilder()"), "alt_lang": "java"}
  ]
 },
 "lab": {
  "title": "A builder with a self type, and functions with variance",
  "minutes": 15,
  "files": [f"{lab}/main/kotlin/workbench/generics/l10/Builders.kt", f"{lab}/main/kotlin/workbench/generics/l10/Functions.kt"],
  "run": "./gradlew :generics:test --tests 'workbench.generics.l10.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, all eight failed. Then read the signatures in `Builders.kt`.",
   "In `OrderBuilder`, write the three setters and `checkCommon()`. Each setter keeps its value and returns `self()`.",
   "Write the bodies in `GiftBoxBuilder` and `DeliveryBuilder`. Run the tests. Four pass now.",
   "In `Functions.kt`, write `andThen` and `fanOut`. Each one returns a lambda.",
   "Write `firstNotNullValue` with a loop. Run, until all eight tests pass."
  ],
  "hints": [
   "`fun grams(grams: Int): B { this.grams = grams; return self() }` is the form of each setter in the base class.",
   "`checkNotNull(ribbon) { \"ribbon is required\" }` gives the value, or throws an `IllegalStateException` with that message.",
   "After `if (item != null)`, the compiler accepts `item` as a `T & Any`. You need no cast."
  ],
  "done_when": "All eight tests in `AdvancedTest` pass."
 },
 "drill": {
  "title": "Write a builder with a self type",
  "minutes": 5,
  "prompt": "Close this page. Write an abstract class `Builder` with a recursive bound, a setter `grams(n)` and an abstract `self()`. Then write `GiftBoxBuilder` with `ribbon(colour)` and `build()`. The chain `GiftBoxBuilder().grams(1_200).ribbon(\"red\").build()` must compile. Do it in Kotlin, and then in Java.",
  "answer": {"lang": "kotlin", "src": cut(f"{P}/SelfTypeDemo.kt", "abstract class Builder", "protected abstract fun self") + "\n}\n" + cut(f"{P}/SelfTypeDemo.kt", "class GiftBoxBuilder", "fun build()") + "\n}",
   "alt": {"lang": "java", "title": "The Java form", "src": cut(f"{J}/SelfTypeDemoJava.java", "static abstract class Builder", "protected abstract B self") + "\n}\n" + cut(f"{J}/SelfTypeDemoJava.java", "static final class GiftBoxBuilder", "String build()") + "\n}"}}
 },
 "recap": [
  "With `B : Builder<B>`, each subclass writes its own name in `B`, and a setter of the base class returns the subclass.",
  "Write an abstract `self()`, and `this` in each subclass. With `this as B`, a wrong name compiles and fails at run time.",
  "`T & Any` is `T` with `null` taken out. Its main use is a Java method with `@NotNull` on a generic parameter.",
  "`@UnsafeVariance` stops the variance check for one use. It is safe when the function compares the argument, and not when it keeps it.",
  "`(P) -> R` has `in P` and `out R`. A type alias is a second name, so it has the same variance.",
  "`Nothing` has no values and is a subtype of each type. It is the type of a function that never returns, and of the elements of `emptyList()`."
 ],
 "quiz": [
  {"q": "`class GiftBoxBuilder : Builder<GiftBoxBuilder>()`, and the base class has `fun grams(n: Int): B`. What is the static type of `GiftBoxBuilder().grams(1_200)`?",
   "options": ["`Builder<GiftBoxBuilder>`", "`GiftBoxBuilder`", "`Builder<*>`", "`B`, a type with no name outside the class"],
   "answer": 1,
   "why": "The declaration of the subclass puts `GiftBoxBuilder` in the place of `B`. So `grams` returns a `GiftBoxBuilder`, and `ribbon` can follow."},
  {"q": "`fun <T> List<T>.firstNotNullValue(): T & Any`. What is the type of `listOf<String?>(null, \"Gala\").firstNotNullValue()`?",
   "options": ["`String`", "`String?`", "`Any`", "`CharSequence?`"],
   "answer": 0,
   "why": "`T` is `String?`. `& Any` takes the `null` out, and `String` stays. So the result can go into a `val first: String`."},
  {"q": "A person on your team writes `class Cache<out V> { fun put(key: String, value: @UnsafeVariance V) { map[key] = value } }`. What do you say in the review?",
   "options": ["It is safe, because the compiler checks the annotation at run time", "It is safe, because `List` of the standard library has the annotation too", "It is wrong: `put` keeps the value, so a wrong type can come in", "It is wrong: the annotation is only for Java callers"],
   "answer": 2,
   "why": "A `Cache<Apple>` is a `Cache<Fruit>`, and then `put` accepts a lemon. `contains` of `List` is different, because it only compares. The annotation has no check at run time. Here, remove the `out`."},
  {"q": "`val toGrams: (String) -> Long` and `val describe: (Any) -> String`. Does `val p: (String) -> CharSequence = andThen(toGrams, describe)` compile?",
   "options": ["No: `describe` must take exactly a `Long`", "No: the result is a `(String) -> String`, a different type", "Only with a cast of `describe` to `(Long) -> String`", "Yes: `in` accepts the `Any`, and `out` accepts the `String`"],
   "answer": 3,
   "why": "A function that takes an `Any` also takes a `Long`. A function that gives a `String` also gives a `CharSequence`. `FunctionTypesDemo` printed `<1250>`."},
  {"q": "`class DisplayCase<out T> { fun add(item: T) {} }` does not compile. What is the problem?",
   "options": ["`T` is a parameter, and `out` permits `T` only as a result", "`add` is public, and it must be `protected`", "A class with `out` cannot have functions with parameters", "`DisplayCase` has no constructor with a `T`"],
   "answer": 0,
   "why": "The message is `Type parameter 'T' is declared as 'out' but occurs in 'in' position`. A parameter puts a value in, and `out` permits only the other direction.",
   "from": "gen-04"}
 ],
 "flashcards": [
  {"front": "What does `B : Builder<B>` give to a base class?", "back": "A name for its own subclass. A setter of the base class can return `B`, and the chain keeps the methods of the subclass."},
  {"front": "Why `self()`, and not `this as B`?", "back": "The cast checks nothing, so a wrong name in `B` fails at run time. `override fun self() = this` does not compile with a wrong name."},
  {"front": "What is `T & Any` for `T` as `String?`", "back": "`String`. It is `T` with `null` taken out."},
  {"front": "When is `@UnsafeVariance` safe?", "back": "When the function only compares the argument, as `contains` does. It is not safe when the function keeps the argument."},
  {"front": "Java: what does `Set.of(42L).contains(42)` give, and why?", "back": "`false`. The argument is an `Integer`, and an `Integer` is not equal to a `Long`."},
  {"front": "Why does `val none: List<Apple> = emptyList<Nothing>()` compile?", "back": "`Nothing` is a subtype of `Apple`, and `List` has `out`. So a `List<Nothing>` is a `List<Apple>`."},
  {"front": "Does `typealias CrateName = String` stop a wrong `String`?", "back": "No. An alias is only a second name. Use a value class for a new type."}
 ],
 "terms": [
  {"term": "Builder", "plain": "An object that takes one setting at a time, and then makes the result."},
  {"term": "Recursive bound", "plain": "A bound that uses the type parameter itself, such as `B : Builder<B>`."},
  {"term": "Self type", "plain": "A type parameter that stands for the subclass, so a function of the base class can return it."},
  {"term": "Definitely non-nullable type", "plain": "The type `T & Any`: `T` with `null` taken out."},
  {"term": "@UnsafeVariance", "plain": "An annotation that stops the variance check for one use of a type parameter."},
  {"term": "Nothing", "plain": "The Kotlin type with no values. It is a subtype of each type."},
  {"term": "Type alias", "plain": "A second name for a type. It makes no new type."}
 ],
 "explain_back": {
  "prompt": "A person on your team reads `abstract class OrderBuilder<B : OrderBuilder<B>>` and says: \"This is a circle. It has no use.\" Explain the problem that it solves, how a subclass uses it, and what it does not stop.",
  "answer": "With no `B`, a setter of the base class can return only the base class. After `GiftBoxBuilder().grams(1_200)`, the compiler sees an `OrderBuilder`, and `ribbon` is out of reach. `B` is a blank for the name of the subclass. `GiftBoxBuilder` writes its own name there: `OrderBuilder<GiftBoxBuilder>`. Then `grams` returns a `GiftBoxBuilder`. The bound says that the name in the blank is the name of a builder of the same kind. It does not say that the name is correct: a pickup builder can write `GiftBoxBuilder` there. With an abstract `self()` that returns `this`, this mistake does not compile. With a cast to `B`, it compiles and fails later."
 },
 "deeper": {
  "minutes": 6,
  "body": """Do you want two types for two kinds of text? A type alias does not give you that. Run this command in the `labs` folder:

```text
./gradlew :generics:demo -Pmain=workbench.generics.l10.demo.AliasDemoKt
```

On the test Mac, it printed:

```text
crate Orchard Hill
crate C-7
the type of the parameter in Java: [String, String]
```

The first line is a mistake: "Orchard Hill" is the name of a supplier. `CrateName` is an alias of `String`, so the compiler accepts it. `CrateId` is a value class, and the same mistake stopped with `Argument type mismatch: actual type is 'String', but 'CrateId' was expected.`

The third line shows the price of the value class. In the class file, the parameter is a plain `String`. So there is no second object for this call.

In the Java twin, a record does the work of the value class. It is a real object at run time.

The annotation of part 4 is on more functions of the standard library. In the source of version 2.4.21, `containsAll` and `indexOf` of `List` have it, and also `containsValue` of `Map`. Each one compares, and keeps nothing."""
 },
 "sources": [
  {"title": "Generics (Kotlin documentation)", "url": "https://kotlinlang.org/docs/generics.html"},
  {"title": "UnsafeVariance (Kotlin standard library)", "url": "https://kotlinlang.org/api/core/kotlin-stdlib/kotlin/-unsafe-variance/"},
  {"title": "Type aliases (Kotlin documentation)", "url": "https://kotlinlang.org/docs/type-aliases.html"},
  {"title": "What's new in Kotlin 2.3.0 (Kotlin documentation)", "url": "https://kotlinlang.org/docs/whatsnew23.html"}
 ]
}
out = ROOT / "content/lessons/gen-10.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
