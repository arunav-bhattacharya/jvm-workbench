"""Lesson gen-04, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/gen-04.py

Each output and each compiler message in this lesson comes from a run or a compile of a lab demo on the test Mac
(Apple M2 Max, 12 cores, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21, Gradle with --offline). The runs are listed in
brief/retrofit/gen-04.md.
"""
import json, pathlib, sys, textwrap
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, figure

lab = "labs/generics/src"
P = "kotlin/workbench/generics/l04/demo"
J = "java/workbench/generics/l04/demo"
read = lambda p: (ROOT / p).read_text()
run = lambda cls: f"./gradlew :generics:demo -Pmain=workbench.generics.l04.demo.{cls}"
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
K_PROD = cut(f"{P}/ProducerDemo.kt", "/** A producer: T only comes out", "fun firstGrams")
J_PROD = cut(f"{J}/ProducerDemoJava.java", "interface Dispenser<T>", "return sum;") + "\n}"

S0 = """Declare a type parameter `out` when values of `T` only come out of the type. A `Dispenser<Apple>` then passes as a `Dispenser<Fruit>`.

A type that only gives values of `T` out is a producer. Picture the apple dispenser by the shop door. Pull the lever, and an apple drops out. The machine has no slot.

Run the substitution test. Some code expects a dispenser of `Fruit`, and gets a dispenser of `Apple`. That code can only call `next()`. Each call returns an `Apple`, and each `Apple` is a `Fruit`. No operation takes a fruit in, so a lemon has no way in.

The compiler does not see that without help. A generic type is invariant until you say more. `ProducerDemo` has the two forms:

""" + pair(K_PROD, J_PROD) + """

`totalGrams` takes a `Dispenser<Fruit>`. The demo gives it a `Dispenser<Apple>` with a Gala of 180 g and a Fuji of 150 g. On the test Mac (Apple M2 Max, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21), the demo printed:

```text
apple total: 330 g
first from anything: a paper bag
first from the plain dispenser: Gala
```

`PlainDispenser<T>` is the same interface with no `out`. The wrong line `firstGrams(plainApples)` stopped with:

```text
e: .../ProducerDemo.kt:47:24 Argument type mismatch: actual type is 'PlainDispenser<Apple>', but 'PlainDispenser<Fruit>' was expected.
```

This property is covariance: the subtype arrow of the element types carries over to the generic type, in the same direction. `Apple` is a subtype of `Fruit`, so `Dispenser<Apple>` is a subtype of `Dispenser<Fruit>`.

Java has no `out` on a declaration. Its `Dispenser<T>` stays invariant, and each method that wants the wider use writes a wildcard: `Dispenser<? extends Fruit>`. Without the wildcard, `Dispenser<Fruit> plain = apples` stopped with `Dispenser<Apple> cannot be converted to Dispenser<Fruit>`.

The two forms have names. The word on the declaration is declaration-site variance. The wildcard at each use is use-site variance.

Next action: run the box below, and predict the error of the wrong line."""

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
L0 = ("A map of four types with two subtype arrows. Apple is a subtype of Fruit: the arrow goes up from Apple to Fruit. Dispenser of Apple is a subtype of Dispenser of Fruit: "
      "this arrow also goes up, in the same direction. next gives an Apple, and each Apple is a Fruit.")
T0 = ["next() gives an Apple,", "and each Apple is a Fruit"]
FIG0 = figure("With `out`, the arrow of the dispensers points the same way as the arrow of the fruit",
              "Four types of `ProducerDemo`. Each arrow goes from the subtype to its supertype.",
              arrows(L0, "Dispenser", True, T0, True), arrows(L0, "Dispenser", True, T0, False),
              "From `ProducerDemo` on the test Mac: a `Dispenser<Apple>` went into `totalGrams(dispenser: Dispenser<Fruit>)`, and the demo printed `apple total: 330 g`.")

# ------------------------------------------------------------------ part 2
K_POS = cut(f"{P}/PositionsDemo.kt", "interface Producer<out T>", "// class Mutable<out T>")
J_POS = cut(f"{J}/PositionsDemoJava.java", "interface Producer<T>", "void consume(T item);") + "\n}\n\n" + cut(f"{J}/PositionsDemoJava.java", "Producer<? extends Object> view", "// view.consume(\"Fuji\");")

S1 = """Use `T` only where values come out, in a class with `out T`. The compiler checks each member that outside code can call.

Why can a `Dispenser<out T>` not have `fun refill(item: T)`? With `out`, a `Dispenser<Apple>` passes as a `Dispenser<Fruit>`. Through that type, `refill(Lemon(...))` is correct, because a lemon is a `Fruit`. The apple dispenser then holds a lemon, and the next `next()` gives it to code that expects an `Apple`. So the compiler keeps the wider use, and refuses the parameter.

Each place where `T` appears has a position:

- A return type is an out-position: the value goes to the caller.
- A parameter type is an in-position: the value comes from the caller.
- A `var` property is the two at the same time, with its getter and its setter. That is an invariant position.

`PositionsDemo` has one line for each case:

""" + pair(K_POS, J_POS) + """

Line 1 stops the build, and the message names the position:

```text
e: .../PositionsDemo.kt:7:23 Type parameter 'T' is declared as 'out' but occurs in 'in' position in type 'T (of interface Producer<out T>)'.
```

Line 2, the `var`, gave the same message with `'invariant' position`.

Three cases in `Holder` compile:

1. A constructor parameter, plain or `val`. A `var` in the constructor is a `var`: line 4 gave `'invariant' position`.
2. A private member. No outside code can call `replace` with a wrong type. A `protected` member has the check: line 3 gave `'in' position`.
3. A parameter of a function type, such as `f: (T) -> R` in `map`. The class calls `f`, and gives it a `T`, so the value goes out.

Java checks at the use. The `Producer<T>` of the Java twin has a `consume(T item)`. Through `Producer<? extends Object> view`, the call `view.produce()` compiles. `view.consume("Fuji")` stopped with `String cannot be converted to CAP#1`, where `CAP#1` is the name of javac for the type behind the `?`.

Next action: do the box below, and write your guess for lines 1 to 4 first."""

ROWS1 = [("fun produce(): T", "out-position: it compiles", "mint"), ("val latest: T", "out-position: it compiles", "mint"),
         ("fun consume(item: T)", "in-position: error", "acc"), ("var current: T", "invariant position: error", "stone")]
def rows_fig(rows, label, wide):
    if wide:
        s = Svg(700, 12 + len(rows) * 36, label)
        for i, (expr, res, hue) in enumerate(rows):
            y = 8 + i * 36
            s.text(10, y + 19, expr, "cap", "start")
            s.card(400, y, 290, 28, res, hue)
        return s.svg()
    s = Svg(340, 6 + len(rows) * 56, label)
    for i, (expr, res, hue) in enumerate(rows):
        y = 4 + i * 56
        s.text(10, y + 14, expr, "cap sm", "start")
        s.card(10, y + 20, 320, 28, res, hue)
    return s.svg()
L1 = ("A table of four members of the interface Producer with out T. fun produce returns T: an out-position, it compiles. val latest of type T: an out-position, it compiles. "
      "fun consume with a parameter of type T: an in-position, a compile error. var current of type T: an invariant position, a compile error.")
FIG1 = figure("In `Producer<out T>`, a return type compiles, and a parameter of type `T` does not",
              "Four members of `interface Producer<out T>` in `PositionsDemo`, the position of `T` in each one, and the answer of the compiler.",
              rows_fig(ROWS1, L1, True), rows_fig(ROWS1, L1, False),
              "From `PositionsDemo` on the test Mac, with Kotlin 2.4.21. Line 1 gave `occurs in 'in' position`, and line 2 gave `occurs in 'invariant' position`.")

# ------------------------------------------------------------------ part 3
K_LIST = cut(f"{P}/ListOutDemo.kt", "/** Kotlin's List is declared", "fun totalWeightMutable") + "\n\n" + cut(f"{P}/ListOutDemo.kt", "val apples: MutableList<Apple>", "// println(totalWeightMutable(apples))")
J_LIST = cut(f"{J}/ListOutDemoJava.java", "static int totalWeightJava", "return totalWeightJava(fruit);") + "\n}\n\n" + cut(f"{J}/ListOutDemoJava.java", "List<Apple> apples", "// System.out.println(ListOutDemoKt.totalWeightMutable")

S2 = """Give a function a `List<Fruit>` parameter when it only reads. The read-only `List` of Kotlin is a covariant type: the Kotlin documentation gives the interface as `List<out E>`.

`ListOutDemo` has one function with a `List<Fruit>`, and one with a `MutableList<Fruit>`:

""" + pair(K_LIST, J_LIST) + """

The demo gives a `MutableList<Apple>` to `totalWeight`, and printed `totalWeight(apples) = 330`. The same list does not go into `totalWeightMutable`:

```text
e: .../ListOutDemo.kt:18:32 Argument type mismatch: actual type is 'MutableList<Apple>', but 'MutableList<Fruit>' was expected.
```

The two languages have the same two contracts. `List<Fruit>` in Kotlin and `List<? extends Fruit>` in Java say: a list of `Fruit` or of a subtype, to read. `MutableList<Fruit>` in Kotlin and `List<Fruit>` in Java are the invariant form. In the Java twin, `totalWeightInvariant(apples)` stopped with `List<Apple> cannot be converted to List<Fruit>`.

Kotlin keeps the promise for Java callers. `javap` is the JDK tool that prints the content of a class file. Build the demos, and run it from the `labs` folder: `javap -cp generics/build/classes/kotlin/demo workbench.generics.l04.demo.ListOutDemoKt`. On the test Mac, its output had these four lines, with the package names left out here:

```text
public static final int totalWeight(java.util.List<? extends Fruit>);
public static final int totalWeightMutable(java.util.List<Fruit>);
public static final java.util.List<Fruit> firstTwo(java.util.List<? extends Fruit>);
public static final int countNames(java.util.List<java.lang.String>);
```

The parameter of `totalWeight` has a `? extends`. So the Java twin gives a `List<Apple>` to the Kotlin function, and it printed `Kotlin's totalWeight(apples) from Java = 330`.

Two places have no wildcard: the return type of `firstTwo`, and the parameter `List<String>` of `countNames`. `String` is a final class, so no class extends it.

The tests of the lab use this rule. They read the Java signature of your function, and look for `? extends`.

Next action: run the Java twin of the box below, and find the line that calls Kotlin."""

def fig2(wide):
    label = ("A table of two contracts in two languages, and what each does with a list of apples. To read: Kotlin List of Fruit, Java List of extends Fruit: "
             "a list of apples passes. To read and write: Kotlin MutableList of Fruit, Java List of Fruit: a list of apples is a compile error.")
    if wide:
        s = Svg(700, 126, label)
        s.text(250, 18, "Kotlin", "lbl").text(450, 18, "Java", "lbl").text(615, 18, "A list of apples", "lbl")
        s.text(10, 54, "To read", "lbl", "start").text(10, 100, "To read and write", "lbl", "start")
        s.card(160, 32, 180, 36, "List<Fruit>", "mint").card(350, 32, 200, 36, "List<? extends Fruit>", "mint").card(560, 32, 130, 36, "passes", "acc")
        s.card(160, 78, 180, 36, "MutableList<Fruit>", "stone").card(350, 78, 200, 36, "List<Fruit>", "stone").card(560, 78, 130, 36, "compile error", "stone")
        return s.svg()
    s = Svg(340, 252, label)
    s.card(10, 6, 320, 54, "Kotlin: List<Fruit>", "acc", sub="a list of apples passes")
    s.card(10, 68, 320, 54, "Java: List<? extends Fruit>", "mint", sub="a list of apples passes")
    s.card(10, 130, 320, 54, "Kotlin: MutableList<Fruit>", "stone", sub="a list of apples: compile error")
    s.card(10, 192, 320, 54, "Java: List<Fruit>", "stone", sub="a list of apples: compile error")
    return s.svg()

FIG2 = figure("A Kotlin `List<Fruit>` and a Java `List<? extends Fruit>` take a list of apples",
              "The parameter types of the four functions in `ListOutDemo` and its Java twin, and the result of a call with a list of apples.",
              fig2(True), fig2(False),
              "From `ListOutDemo` and `ListOutDemoJava` on the test Mac. The two calls that pass printed `330`, and the two other calls stopped the build.")

# ------------------------------------------------------------------ part 4
K_MYTH = cut(f"{P}/ImmutableMythDemo.kt", "class Shelf<out T>", "val size: Int") + "\n}\n\n" + cut(f"{P}/ImmutableMythDemo.kt", "val view: MutableList<out Fruit>", "// view.add(Apple")
J_MYTH = cut(f"{J}/ImmutableMythDemoJava.java", "List<Apple> apples", "// view.add(new Apple")

S3 = """Do not read `out` as read-only. `out` limits the types that go in. It does not stop a change of state.

Here the picture of the dispenser breaks. A real dispenser has no slot for customers. A shop assistant can still open it, and take each apple out. `out` says nothing about that.

`ImmutableMythDemo` has a `Shelf<out T>` with a private `MutableList<T>`:

""" + pair(K_MYTH, J_MYTH) + """

`take()` removes an item, and still only gives a `T` out. `clear()` uses no `T`. The two members compile in a class with `out`. The demo printed:

```text
took Gala, 1 left
after clear: 0 left
view after removeAt: 0 left
```

The third line comes from `val view: MutableList<out Fruit>`. That is the same promise, written at the use. `removeAt` works through that type, and only the `add` is refused:

```text
e: .../ImmutableMythDemo.kt:20:14 Receiver type 'MutableList<out Fruit>' contains out projection which prohibits the use of 'fun add(element: E): Boolean'.
```

The Java twin does the same with a `List<? extends Fruit>`. `view.remove(0)` and `view.clear()` compile, and the demo printed `after clear: 0 left, and apples has 0`. The view emptied the list of the caller. `view.add(new Apple(...))` stopped with `Apple cannot be converted to CAP#1`.

When a covariant class needs a method that takes a `T`, you have three options:

1. Move the method out of the class, as an extension function with a `T` of its own. The worked example does this.
2. Give the parameter a function type, as `map` does in `PositionsDemo`.
3. Split the type in two: a covariant type to read, and an invariant type to read and write. `List` and `MutableList` are such a pair.

Next action: run the box below, and count the items that are left after each call."""

ROWS3 = [("shelf.take()", "runs: 1 left", "stone"), ("shelf.clear()", "runs: 0 left", "stone"),
         ("view.removeAt(0)", "runs: 0 left", "stone"), ("view.add(Apple(\"Pink Lady\", 170))", "compile error", "acc")]
L3 = ("A table of four calls through a type with out. shelf.take runs, and 1 item is left. shelf.clear runs, and 0 items are left. "
      "view.removeAt of 0 runs, and 0 items are left. view.add of an Apple is a compile error.")
FIG3 = figure("Through a type with `out`, `clear` and `removeAt` run, and only `add` is refused",
              "Four calls of `ImmutableMythDemo`: two on a `Shelf<Fruit>` of a class with `out T`, and two on a `MutableList<out Fruit>`.",
              rows_fig(ROWS3, L3, True), rows_fig(ROWS3, L3, False),
              "From one run of `ImmutableMythDemo` on the test Mac, and from one compile with the last line of `main` turned on.")

# ------------------------------------------------------------------ worked example
M = f"{P}/MachineDemo.kt"
MJ = f"{J}/MachineDemoJava.java"
W_K0 = cut(M, "class Machine<out T>", "// var lastGiven") + "\n\n" + textwrap.indent(cut(M, "// Wrong move 2", "// fun nextOrElse"), "    ") + "\n}"
W_J0 = cut(MJ, "static class Machine<T>", "T nextOrElse(T fallback)") + "\n}"
W_K1 = cut(M, "private var last: T?", "val lastServed: T?")
W_J1 = cut(MJ, "private T last;", "private T last;") + "\n" + cut(MJ, "T lastServed()", "T lastServed()")
W_K2 = cut(M, "/** An extension has a T of its own", "fun <T> Machine<T>.nextOr")
W_J2 = cut(MJ, "/** A method with a T of its own", "return machine.isEmpty()") + "\n}"
W_K3 = cut(M, "val apples: Machine<Apple>", "println(\"the apple machine is empty")
W_J3 = cut(MJ, "Machine<Apple> apples", "// fruit.nextOrElse")

# ------------------------------------------------------------------ compare, drill
D_K = cut(f"{P}/ProducerDemo.kt", "interface Dispenser<out T>", "override fun next(): T?") + "\n}\n\n" + cut(f"{P}/ProducerDemo.kt", "fun totalGrams(dispenser: Dispenser<Fruit>)", "return sum") + "\n}\n\n// fun refill(item: T) {} in Dispenser:\n// Type parameter 'T' is declared as 'out' but occurs in 'in' position"
D_J = J_PROD

# ------------------------------------------------------------------ the record
L = {
 "id": "gen-04",
 "format": 2,
 "title": "Covariance with out: producers",
 "minutes": 60,
 "goal": "By the end, you can say when a generic type is a producer, and declare it `out` in Kotlin or write `? extends` in Java. You can predict which members the compiler refuses in a class with `out`, and fix them.",
 "before": [
  {"id": "gen-03", "idea": "A `MutableList<Apple>` is not a `MutableList<Fruit>`, because the wider type allows the `add` of a lemon."},
  {"id": "gen-02", "idea": "A type parameter with no bound accepts each type, and the body can use only what each type has."}
 ],
 "warmup": {
  "q": "`interface PlainDispenser<T> { fun next(): T? }` has no method that takes a `T`. A function takes a `PlainDispenser<Fruit>`. Does a `PlainDispenser<Apple>` pass?",
  "options": ["Yes: the compiler sees that the interface only gives values out", "Yes, with a warning about an unchecked cast", "No: the call compiles, and it throws when it runs", "No: the compiler prints an argument type mismatch"],
  "answer": 3,
  "why": "A generic type is invariant until you declare more. The wrong line of `ProducerDemo` gave `actual type is 'PlainDispenser<Apple>', but 'PlainDispenser<Fruit>' was expected.` on the test Mac. With `out T` on the interface, the same call compiles."
 },
 "sections": [
  {"h": "A type that only gives `T` out can be covariant", "body": S0, "figure": FIG0,
   "refs": [{"title": "Generics: declaration-site variance (Kotlin documentation)", "url": "https://kotlinlang.org/docs/generics.html#declaration-site-variance", "kind": "docs"}],
   "try": {"title": "Use a dispenser of apples as a dispenser of fruit", "minutes": 4,
    "steps": ["Run the command of the box from the `labs` folder, and read the three lines.",
              "Remove the slashes of `println(firstGrams(plainApples))`, and run. Then put them back.",
              "In the Java twin, remove the slashes of `Dispenser<Fruit> plain = apples;`, and run."],
    "code": demo("ProducerDemo"),
    "expect": "The demo prints `apple total: 330 g`, `first from anything: a paper bag` and `first from the plain dispenser: Gala`. The wrong line gives `Argument type mismatch: actual type is 'PlainDispenser<Apple>', but 'PlainDispenser<Fruit>' was expected.`\n\nThe Java twin prints the two first lines. Its wrong line gives `incompatible types: Dispenser<Apple> cannot be converted to Dispenser<Fruit>`. From Kotlin 2.4.21 and OpenJDK 25.0.5 on the test Mac."}},
  {"h": "With `out`, `T` appears only where values come out", "body": S1, "figure": FIG1,
   "try": {"title": "Find the positions that the compiler refuses", "minutes": 5,
    "steps": ["Read `PositionsDemo.kt`, and write for each line 1 to 4 the position of `T`.",
              "Remove the slashes of line 1, run the command of the box, and read the position in the message.",
              "Put the slashes back, and do lines 2 to 4, one at a time.",
              "In the Java twin, remove the slashes of `view.consume(\"Fuji\");`, and run."],
    "code": demo("PositionsDemo"),
    "expect": "With no line turned on, the demo prints `Holder<String> used as Holder<Any>: Gala` and `map: 4, holds(42): false`. Lines 1 and 3 give `declared as 'out' but occurs in 'in' position`. Lines 2 and 4 give `occurs in 'invariant' position`.\n\nThe Java twin prints `produced Gala`. Its wrong line gives `incompatible types: String cannot be converted to CAP#1`."}},
  {"h": "`List<out E>` is a producer that you use each day", "body": S2, "figure": FIG2,
   "refs": [{"title": "Calling Kotlin from Java: variant generics (Kotlin documentation)", "url": "https://kotlinlang.org/docs/java-to-kotlin-interop.html#variant-generics", "kind": "docs"}],
   "try": {"title": "Call a Kotlin function from Java", "minutes": 4,
    "steps": ["Run the command of the box, and then run the Java twin.",
              "In `ListOutDemo.kt`, remove the slashes of the wrong line, and run. Then put them back.",
              "In the Java twin, do the same with its two wrong lines, one at a time.",
              "Run the `javap` command of the text, and find the two parameters with `? extends`."],
    "code": demo("ListOutDemo"),
    "expect": "The Kotlin demo prints `totalWeight(apples) = 330`. The Java twin prints `totalWeightJava(apples) = 330` and `Kotlin's totalWeight(apples) from Java = 330`. The Kotlin wrong line gives `actual type is 'MutableList<Apple>', but 'MutableList<Fruit>' was expected.`\n\nThe two wrong lines of Java each give `List<Apple> cannot be converted to List<Fruit>`. In the output of `javap`, `totalWeight` and `firstTwo` have a parameter with `? extends`."}},
  {"h": "`out` does not mean read-only", "body": S3, "figure": FIG3,
   "try": {"title": "Empty a covariant shelf", "minutes": 3,
    "steps": ["Read `ImmutableMythDemo.kt`, and write the number of items after each call.",
              "Run the command of the box, and compare.",
              "Remove the slashes of `view.add(...)`, and run. Then put them back.",
              "Run the Java twin, and read what the view did to the list `apples`."],
    "code": demo("ImmutableMythDemo"),
    "expect": "The demo prints `took Gala, 1 left`, `after clear: 0 left` and `view after removeAt: 0 left`. The wrong line gives `Receiver type 'MutableList<out Fruit>' contains out projection which prohibits the use of 'fun add(element: E): Boolean'.`\n\nThe Java twin prints `took Gala, 1 left` and `after clear: 0 left, and apples has 0`. Its wrong line gives `Apple cannot be converted to CAP#1`."}}
 ],
 "analogy": "Picture the apple dispenser by the shop door. Pull the lever, and an apple drops out. The machine has no slot. A customer who wants a fruit can use it, because each apple is a fruit.\n\nThe lever is a return type: a `T` goes out to the caller. A slot is a parameter: a `T` comes in. The word `out` is a sticker on the machine: lever only, no slot. With the sticker, a dispenser of apples is a dispenser of fruit.\n\nThe picture breaks in one place. A real dispenser has no slot, and a shop assistant can still open it and empty it. In `ImmutableMythDemo`, `clear()` ran on a `Shelf<out T>`, and the shelf had 0 items.",
 "in_your_world": "You meet producers each day. The read-only `List` of Kotlin is one. An interface of your own that only gives values out is one too, such as a page of results. In Java code, you meet the same idea as `? extends` in a parameter type. In a review, look at a generic interface with no parameter of type `T`. Without `out`, a caller with a narrower type argument gets a compile error, as the wrong line of `ProducerDemo` shows.",
 "mistake": "The usual mistake is to read `out` as \"read-only\" or \"this object does not change\". `out` is a rule for types: no `T` comes in. In `ImmutableMythDemo`, `take()` and `clear()` changed a `Shelf<out T>`, and a `MutableList<out Fruit>` lost its only apple through `removeAt`. In the Java twin, a `List<? extends Fruit>` view emptied the list of the caller. When a caller must not change the data, give it a read-only type, such as `List`.",
 "compare": {
  "title": "A producer: one word in Kotlin, a wildcard at each use in Java",
  "java": {"title": "ProducerDemoJava.java", "src": J_PROD},
  "kotlin": {"title": "ProducerDemo.kt", "src": cut(f"{P}/ProducerDemo.kt", "interface Dispenser<out T>", "override fun next(): T?") + "\n}\n\n" + cut(f"{P}/ProducerDemo.kt", "/** Needs a Dispenser<Fruit>", "return sum") + "\n}"},
  "note": "The safety rule is the same: through a covariant type, values come out, and no value goes in. The two demos printed `apple total: 330 g`.\n\nThe difference is the place of the promise. In Kotlin, the author of `Dispenser` writes `out` one time, and the compiler checks each member against it. Each parameter of type `Dispenser<Fruit>` then accepts a `Dispenser<Apple>`. In Java, the type stays invariant, and each method writes `? extends`. A method without it refused the apples: `Dispenser<Apple> cannot be converted to Dispenser<Fruit>`. For Java callers, Kotlin writes the wildcard: `javap` printed `totalGrams(Dispenser<? extends Fruit>)` for the Kotlin function."
 },
 "worked": {
  "title": "Make a machine covariant, and keep its two features",
  "steps": [
   {"say": "The report of the shop takes a `Machine<Fruit>`, and the shop has a `Machine<Apple>`. The machine only gives items out, so declare it `out`. Two members of the first draft then stop the build: the two commented lines. `var lastGiven`, with `private set`, gave `occurs in 'invariant' position`. `fun nextOrElse(fallback: T)` gave `occurs in 'in' position`. The Java class compiles with the two members.",
    "code": W_K0, "lang": "kotlin", "alt_code": W_J0, "alt_lang": "java"},
   {"say": "Split the property. A private `var` has no check, and a public `val` is an out-position. Callers still read `lastServed`, and only the class writes `last`.",
    "code": W_K1, "lang": "kotlin", "alt_code": W_J1, "alt_lang": "java"},
   {"say": "Move the method with the parameter out of the class, as an extension. The extension has a `T` of its own. For `fruit.nextOr(Lemon(...))`, that `T` is `Fruit`: the machine is a `Machine<Fruit>`, and the lemon is a `Fruit`. The lemon is a result of the call, and it does not go into the machine.",
    "code": W_K2, "lang": "kotlin", "alt_code": W_J2, "alt_lang": "java"},
   {"say": "Use it. `val fruit: Machine<Fruit> = apples` compiles. `MachineDemo` printed `next: Gala, last served: Gala`, `nextOr on the empty machine: Eureka` and `the apple machine is empty: true`. In Java, `nextOrElse` stays in the class, and the view refuses it: `fruit.nextOrElse(new Lemon(...))` stopped with `Lemon cannot be converted to CAP#1`.",
    "code": W_K3, "lang": "kotlin", "alt_code": W_J3, "alt_lang": "java"}
  ]
 },
 "lab": {
  "title": "Make Dispenser and Tray covariant",
  "minutes": 15,
  "files": [f"{lab}/main/kotlin/workbench/generics/l04/Dispenser.kt", f"{lab}/main/kotlin/workbench/generics/l04/Tray.kt", f"{lab}/main/kotlin/workbench/generics/l04/Fruit.kt"],
  "run": "./gradlew :generics:test --tests 'workbench.generics.l04.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, eight of nine failed. Two failures say `expected: \"Dispenser<? extends Fruit>\"` and `\"Tray<? extends Fruit>\"`.",
   "In `Dispenser.kt`, add `out` to the type parameter. Run the tests, and read the compile error for `lastServed`.",
   "Split `lastServed` into a private `var` and a public `val`. Then write `hasNext`, `next`, `nextOr`, `drainAll` and `totalGrams`.",
   "In `Tray.kt`, add `out` to `Tray`. Predict if `map` still compiles. Then write `map` and `firstOnTray`.",
   "Run the tests again, until all nine pass."
  ],
  "hints": [
   "`private var last: T? = null` and `val lastServed: T? get() = last` keep the read for callers, and the write for the class.",
   "`next()` on an empty dispenser must throw `NoSuchElementException`. Check `queue.isEmpty()` first, and then call `queue.removeFirst()`.",
   "`map` compiles with `out`: in `f: (T) -> R`, the class gives a `T` to `f`. The body is `Tray(items.map(f), label)`."
  ],
  "done_when": "All nine tests in `CovarianceTest` pass."
 },
 "drill": {
  "title": "Write a producer from memory",
  "minutes": 4,
  "prompt": "Close this page. Write a covariant interface `Dispenser` with one method `next()`, and a class `ListDispenser` over a `List`. Write a function `totalGrams` that accepts a dispenser of apples as a dispenser of fruit. Write the three in Kotlin with `out`, and then in Java with `? extends`. Then add `fun refill(item: T) {}` to the Kotlin interface, and write the error that you expect.",
  "answer": {"lang": "kotlin", "src": D_K, "alt": {"lang": "java", "title": "ProducerDemoJava.java", "src": D_J}}
 },
 "recap": [
  "A producer only gives values of `T` out, so a producer of apples is safe as a producer of fruit. That is covariance, and Kotlin declares it with `out T`.",
  "In a class with `out T`, `T` appears in return types and `val` properties, and not in parameters or `var` properties. Private members and constructor parameters have no check.",
  "The read-only `List<out E>` is the reason why a `List<Apple>` passes as a `List<Fruit>`. Java writes `List<? extends Fruit>` at each use, and Kotlin writes that wildcard for Java callers.",
  "`out` limits the types that go in, and not a change of state: `clear()` and `removeAt` still run."
 ],
 "quiz": [
  {"q": "Which member compiles inside `class Dispenser<out T>`?",
   "options": ["`fun refill(item: T) {}`", "`var current: T? = null`", "`private var last: T? = null`", "`protected fun keep(item: T) {}`"],
   "answer": 2,
   "why": "A private member has no check, because no outside code can call it with a wrong type. In `PositionsDemo`, a parameter of type `T` gave `'in' position`, also on a `protected` function, and a `var` gave `'invariant' position`."},
  {"q": "Kotlin has `interface Dispenser<out T>` and `fun totalGrams(dispenser: Dispenser<Fruit>): Int`. Which parameter type does a Java caller see?",
   "options": ["`Dispenser<Fruit>`", "`Dispenser<? extends Fruit>`", "`Dispenser<? super Fruit>`", "`Dispenser`, a raw type, because Java has no `out`"],
   "answer": 1,
   "why": "For a parameter whose type is declared `out`, Kotlin writes `? extends` in the Java signature. `javap` printed `totalGrams(...Dispenser<? extends ...Fruit>)` for `ProducerDemoKt` on the test Mac. So a Java caller can pass a `Dispenser<Apple>`."},
  {"q": "`class Shelf<out T>(private val items: MutableList<T>) { fun clear() = items.clear() }`. Which statement is correct?",
   "options": ["It does not compile: a class with `out` has no method that changes state", "It does not compile: a `MutableList<T>` is not allowed in a class with `out`", "It compiles, and `clear()` throws when it runs", "It compiles: `out` limits the types that go in"],
   "answer": 3,
   "why": "`clear()` uses no `T`, and the private list has no check. `ImmutableMythDemo` ran `shelf.clear()`, and printed `after clear: 0 left`. `out` is a rule for types, and not a rule for state."},
  {"q": "A Java method has `List<? extends Fruit> view = apples;`, where `apples` is a `List<Apple>` with two apples. Which line does javac refuse?",
   "options": ["`view.add(new Apple(\"Pink Lady\", 170));`", "`Fruit taken = view.remove(0);`", "`view.clear();`", "`System.out.println(view.size() + \" left\");`"],
   "answer": 0,
   "why": "Through a `? extends` view, a value can come out, and no value can go in. `ImmutableMythDemoJava` compiled `remove`, `clear` and `size`, and the `add` stopped with `Apple cannot be converted to CAP#1`. The view is not read-only: it emptied the list."},
  {"q": "`crate` is a `MutableList<Apple>`. `val view: MutableList<Fruit> = crate` does not compile, and `val display: List<Fruit> = crate` compiles. What is the reason?",
   "options": ["A `List` is a different class at run time, so the JVM can check it", "A `MutableList<Fruit>` allows the `add` of a lemon, and a `List` has no `add`", "`Fruit` is not a supertype of `Apple` for a mutable type", "The compiler treats `display` as a copy of the crate, so a change does not reach the crate"],
   "answer": 1,
   "why": "Through a `MutableList<Fruit>`, a caller can add a lemon to the crate of apples, so the compiler refuses the wider type. `InvarianceDemo` gave `expected 'MutableList<Fruit>', actual 'MutableList<Apple>'`. A read-only `List` has no `add`, so the wider type is safe.",
   "from": "gen-03"}
 ],
 "flashcards": [
  {"front": "What is a producer?", "back": "A type whose values of `T` only come out: return types and `val` properties, and no parameter of type `T`."},
  {"front": "What does `out T` on a declaration give?", "back": "Covariance: a `Dispenser<Apple>` passes as a `Dispenser<Fruit>`. The compiler then refuses each `T` in an in-position."},
  {"front": "Which position is a `var` property of type `T`?", "back": "An invariant position: the getter gives a `T` out, and the setter takes a `T` in. `private set` does not help."},
  {"front": "How does Java write \"a dispenser of some subtype of Fruit\"?", "back": "`Dispenser<? extends Fruit>`, at each use. That is use-site variance."},
  {"front": "What does Java see for a Kotlin parameter of type `List<Fruit>`?", "back": "`List<? extends Fruit>`. Kotlin writes the wildcard, because `List` is declared `out`."},
  {"front": "Does `out` mean read-only?", "back": "No. `out` limits the types that go in. `clear()` and `removeAt` still run through a type with `out`."}
 ],
 "terms": [
  {"term": "Producer", "plain": "A type that only gives values of `T` out, such as a dispenser or a read-only list."},
  {"term": "Covariant", "plain": "The subtype arrow carries over in the same direction: a `Dispenser<Apple>` is a `Dispenser<Fruit>`."},
  {"term": "out", "plain": "The Kotlin word on a type parameter that declares a type covariant: values of `T` only come out."},
  {"term": "Out-position", "plain": "A place where a `T` goes to the caller: a return type, or a `val`."},
  {"term": "In-position", "plain": "A place where a `T` comes from the caller: a parameter type."},
  {"term": "Invariant position", "plain": "A place that is the two at the same time, such as a `var` property."},
  {"term": "Declaration-site variance", "plain": "Variance that the author writes one time, on the declaration: `interface Dispenser<out T>`."},
  {"term": "Use-site variance", "plain": "Variance that each user writes at the use: `Dispenser<? extends Fruit>` in Java."}
 ],
 "explain_back": {
  "prompt": "A person on your team asks: \"My `Dispenser<T>` has no method that takes a `T`. Why does the compiler still refuse a `Dispenser<Apple>` where a `Dispenser<Fruit>` is expected?\" Answer, and say what `out` promises and what it does not promise.",
  "answer": "A generic type is invariant until the declaration says more. The compiler reads the declaration, and does not guess from the members. `out T` is the promise that values of `T` only come out. With that promise, a dispenser of apples is safe as a dispenser of fruit: each value that comes out is an apple, and each apple is a fruit. The compiler holds you to it. A parameter of type `T` or a `var` of type `T` is then a compile error, because a lemon has a way in through the wider type. `out` does not promise that the object stays the same: `clear()` and `removeAt` still run."
 },
 "deeper": {
  "minutes": 8,
  "body": "A parameter is an in-position. A parameter of a function type turns that around. In `fun <R> map(f: (T) -> R)` of `Holder`, the class calls `f`, and gives it a `T`: the value goes out to the lambda of the caller. So `map` compiles in a class with `out T`.\n\nA function type as a return type is the reverse. Line 5 of `PositionsDemo.kt`, `fun replay(): (T) -> Unit`, stopped with `occurs in 'in' position in type '(T (of class Holder<out T>)) -> Unit'`. The caller gets a function, and gives it a `T`.\n\nA private member has no check only through `this`. Line 6 reads `o.hidden` of a second `Holder`, and it stopped with `Cannot access 'var hidden: T': it is private/*private to this*/ in 'workbench.generics.l04.demo.Holder'.` The second object can be a `Holder` of a subtype.\n\n`@UnsafeVariance` turns the check off for one position. `fun holds(t: @UnsafeVariance T)` compiles in `Holder<out T>`, and the demo printed `holds(42): false` for a `Holder<String>` that is used as a `Holder<Any>`. The method only compares, so the wrong type does no harm. With that annotation, the promise is yours, and the compiler does not check it.\n\nA final type argument gets no wildcard. `javap` printed `countNames(java.util.List<java.lang.String>)` for `fun countNames(names: List<String>)` in `ListOutDemo.kt`. No class extends `String`, so `? extends String` has no use."
 },
 "sources": [
  {"title": "Generics: declaration-site variance (Kotlin documentation)", "url": "https://kotlinlang.org/docs/generics.html#declaration-site-variance"},
  {"title": "Calling Kotlin from Java: variant generics (Kotlin documentation)", "url": "https://kotlinlang.org/docs/java-to-kotlin-interop.html#variant-generics"},
  {"title": "Wildcards (The Java Tutorials)", "url": "https://docs.oracle.com/javase/tutorial/java/generics/wildcards.html"}
 ]
}
out = ROOT / "content/lessons/gen-04.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
