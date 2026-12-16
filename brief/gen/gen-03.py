"""Lesson gen-03, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/gen-03.py

Each output and each compiler message in this lesson comes from a run or a compile of a lab demo on the test Mac
(Apple M2 Max, 12 cores, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21, Gradle with --offline). The runs are listed in
brief/retrofit/gen-03.md.
"""
import json, pathlib, sys, textwrap
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, compare, figure, sequence

lab = "labs/generics/src"
P = "kotlin/workbench/generics/l03/demo"
J = "java/workbench/generics/l03/demo"
read = lambda p: (ROOT / p).read_text()
run = lambda cls: f"./gradlew :generics:demo -Pmain=workbench.generics.l03.demo.{cls}"
def demo(name, kt_first=True, jv=None):
    """A Kotlin demo Foo.kt (class FooKt) and its Java twin, read from the lab files."""
    jv = jv or name + "Java"
    k = {"lang": "kotlin", "title": f"{name}.kt", "src": read(f"{lab}/demo/{P}/{name}.kt"), "run": run(name + "Kt"), "file": f"{lab}/demo/{P}/{name}.kt"}
    j = {"lang": "java", "title": f"{jv}.java", "src": read(f"{lab}/demo/{J}/{jv}.java"), "run": run(jv), "file": f"{lab}/demo/{J}/{jv}.java"}
    a, b = (k, j) if kt_first else (j, k)
    a["alt"] = b
    return a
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
K_CLS = cut(f"{P}/ClassVsTypeDemo.kt", "val varieties: MutableList<String>", "val widened: String?")
J_CLS = cut(f"{J}/ClassVsTypeDemoJava.java", "List<String> varieties", "String widened = sure;")

S0 = """Keep two words apart: a class and a type. A class is a declaration, such as `String` or `ArrayList`, and it exists at run time. A type is what the compiler checks: it says which values a variable can hold.

One class gives many types. `String` and `String?` are two types of one class. `MutableList<String>` and `MutableList<Int>` are two types of one class too. `ClassVsTypeDemo` has the two cases:

""" + pair(K_CLS, J_CLS) + """

The first lines of the output on the test Mac (Apple M2 Max, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21):

```text
same runtime class:  true  (java.util.ArrayList)
MutableList::class == List::class:  true
MutableList::class.java:  interface java.util.List
```

The JVM sees one class, `ArrayList`, for the two lists. And the Kotlin types `List` and `MutableList` are one JVM interface, `java.util.List`.

The two words have two relations:

- Subclassing is a relation of classes. `class Apple : Fruit` says that the class `Apple` inherits from `Fruit`.
- Subtyping is a relation of types. A type `A` is a subtype of `B` when a value of type `A` is safe in each place that expects a `B`.

The compiler has one test for each assignment and each argument. It is the substitution test: "I give an `A` where a `B` is expected. Can an allowed operation go wrong?"

Try the test on `String` and `String?`. A `String?` variable can hold a string, so `val widened: String? = sure` compiles. The reverse is not safe, because the value can be `null`. `val narrowed: String = maybe` stopped with:

```text
e: .../ClassVsTypeDemo.kt:28:26 Initializer type mismatch: expected 'String', actual 'String?'.
```

So one class has two types, and one of them is a subtype of the other one. Java has no such pair. The same line compiled in the Java twin, because a Java `String` variable can hold `null`.

Next action: run the box below, and read the first line of the output."""

def fig0(wide):
    label = ("Two assignments between the two types of the class String. A String value to a nullable String variable compiles. "
             "A nullable String value to a String variable does not compile: initializer type mismatch.")
    if wide:
        s = Svg(700, 124, label)
        s.card(10, 8, 310, 48, "val widened: String? = sure", "sky", sub="a String, where a String? is expected")
        s.card(380, 8, 310, 48, "compiles", "mint", sub="a String? can hold a string")
        s.card(10, 68, 310, 48, "val narrowed: String = maybe", "sky", sub="a String?, where a String is expected")
        s.card(380, 68, 310, 48, "Initializer type mismatch", "acc", sub="the value can be null")
        s.line(328, 32, 370, 32, head=True).line(328, 92, 370, 92, head=True)
        return s.svg()
    s = Svg(340, 128, label)
    s.card(10, 6, 320, 54, "String to String?: compiles", "mint", sub="a String? can hold a string")
    s.card(10, 68, 320, 54, "String? to String: mismatch", "acc", sub="the value can be null")
    return s.svg()

FIG0 = figure("A `String` passes where a `String?` is expected, and the reverse does not compile",
              "The two types of the one class `String`, and an assignment in each direction, from `ClassVsTypeDemo`.",
              fig0(True), fig0(False),
              "From `ClassVsTypeDemo` on the test Mac, with Kotlin 2.4.21. The line `val narrowed: String = maybe` gave `expected 'String', actual 'String?'`.")

# ------------------------------------------------------------------ part 2
K_INV = cut(f"{P}/InvarianceDemo.kt", "interface Fruit", "data class Lemon") + "\n\n" + cut(f"{P}/InvarianceDemo.kt", "val apples: MutableList<Apple>", "// val view")
J_INV = cut(f"{J}/InvarianceDemoJava.java", "interface Fruit", "record Lemon") + "\n\n" + cut(f"{J}/InvarianceDemoJava.java", "List<Apple> apples", "// List<Fruit> view")

S1 = """Do not expect a `MutableList<Apple>` to pass as a `MutableList<Fruit>`. An `Apple` is a `Fruit`, and the two lists still have no subtype relation.

Run the substitution test on the crates. A function expects a `MutableList<Fruit>`, and you give it a `MutableList<Apple>`. A `MutableList<Fruit>` allows two operations:

1. Read an item as a `Fruit`. Each apple is a fruit, so this is safe.
2. Add an item of type `Fruit`, such as a lemon. This goes wrong, because the list is a crate of apples.

`InvarianceDemo` starts with that story:

""" + pair(K_INV, J_INV) + """

Suppose that the commented line compiles. Then `view` and `apples` are two names for one list object: one crate with two labels. Through the label "fruit", `add(Lemon("Eureka"))` is correct. Through the label "apples", a reader gets that lemon as an `Apple`. So the two compilers refuse the assignment. With the slashes removed, Gradle printed on the test Mac:

```text
e: .../InvarianceDemo.kt:13:34 Initializer type mismatch: expected 'MutableList<Fruit>', actual 'MutableList<Apple>'.
```

javac printed `incompatible types: List<Apple> cannot be converted to List<Fruit>`.

This rule is invariance. `MutableList<A>` is a subtype of `MutableList<B>` only when `A` and `B` are the same type. The arrow from `Apple` to `Fruit` does not carry over to the lists. A Java `List` follows the same rule.

The title of the lesson is the same story with the widest types. Put `String` in the place of `Apple`, and `Object` in the place of `Fruit`. The lemon is then the number 42 in a list of strings. The last wrong line of the Java twin, `List<Object> anything = varieties`, stopped with `List<String> cannot be converted to List<Object>`. Kotlin printed `expected 'MutableList<Any>', actual 'MutableList<String>'.`

When a call does not compile for this reason, ask what the function does with the list. The worked example gives the two answers.

Next action: do the box below, and stop after the two compile errors."""

def fig1(wide):
    label = ("The substitution test for a crate of apples used as a MutableList of Fruit. The operation read an item as a Fruit is safe: "
             "an Apple is a Fruit. The operation add a Lemon is not safe: it puts a lemon in the crate of apples.")
    if wide:
        s = Svg(700, 136, label)
        s.text(165, 18, "Allowed on a MutableList<Fruit>", "lbl").text(520, 18, "On a crate of apples", "lbl")
        s.card(20, 30, 290, 42, "read an item as a Fruit", "sky").card(390, 30, 290, 42, "safe: an Apple is a Fruit", "mint")
        s.card(20, 84, 290, 42, "add(Lemon(\"Eureka\"))", "sky").card(390, 84, 290, 42, "a lemon among the apples", "acc")
        s.line(318, 51, 380, 51, head=True).line(318, 105, 380, 105, head=True)
        return s.svg()
    s = Svg(340, 128, label)
    s.card(10, 6, 320, 54, "read an item as a Fruit", "mint", sub="safe: an Apple is a Fruit")
    s.card(10, 68, 320, 54, "add(Lemon(\"Eureka\"))", "acc", sub="a lemon among the apples")
    return s.svg()

FIG1 = figure("Through the label `MutableList<Fruit>`, the read is safe, and the `add` is not",
              "The substitution test for a `MutableList<Apple>` in the place of a `MutableList<Fruit>`. Each row is an operation that the wider type allows, and its result on a crate of apples.",
              fig1(True), fig1(False),
              "The compiler refuses the assignment for the second row. `InvarianceDemo` gave `expected 'MutableList<Fruit>', actual 'MutableList<Apple>'` on the test Mac.")

# ------------------------------------------------------------------ part 3
K_CAST = cut(f"{P}/InvarianceDemo.kt", "@Suppress(\"UNCHECKED_CAST\")", "println(\"ClassCastException") + "\n}"
J_CAST = cut(f"{J}/InvarianceDemoJava.java", "List<Fruit> anyFruit = (List<Fruit>)", "System.out.println(\"ClassCastException") + "\n}"

S2 = """Do not force the assignment with a cast. An unchecked cast turns the compile error into a failure at a later read.

An unchecked cast is a cast that the JVM cannot check completely, because a list does not keep its type argument at run time. Kotlin writes `apples as MutableList<Fruit>`. Java goes through a wildcard, `(List<Fruit>) (List<?>) apples`, where `List<?>` is a list of some type that you do not name. The compilers only warn. Without the `@Suppress` line, Kotlin printed:

```text
w: .../InvarianceDemo.kt:16:27 Unchecked cast of 'MutableList<Apple>' to 'MutableList<Fruit>'.
```

`InvarianceDemo` forces the cast, and then adds a lemon:

""" + pair(K_CAST, J_CAST) + """

The demo printed:

```text
one crate, two labels: true
the apple crate holds 2 items, and nothing failed yet
ClassCastException: class workbench.generics.l03.demo.Lemon cannot be cast to class workbench.generics.l03.demo.Apple (...)
```

Read the three lines in order:

1. `anyFruit === apples` is true: two names, and one list.
2. The lemon went in with no error. At run time, the list does not know that it is for apples.
3. The failure came at the read, `apples[1]`. That line has no cast in the source: the compiler put a cast to `Apple` there.

The lesson on type parameters showed this failure with a 12 in a box of `Any`. Here, the check of the compiler is off on purpose. The Java twin printed the same three lines, with its own class names.

The picture of the crate breaks here. In a real crate, you see the lemon when you open the lid. The JVM sees nothing until a reader asks for an `Apple`.

Next action: run the box below, and find the line of the output where the lemon goes in."""

L2 = ("A sequence of three parties: the name anyFruit, the one list, and the name apples. Through anyFruit, a lemon is added. The list has 2 items, and there is no error. "
      "Later, apples[1] asks the list for item 2. The list gives the lemon, and the cast to Apple throws.")
P2 = [(("the name anyFruit", "anyFruit"), "sky"), ("the one list", "lilac"), (("the name apples", "apples"), "sky")]
R2 = [("call", 0, 1, ("add(Lemon(\"Eureka\"))", "add(lemon)")), ("note", 1, "2 items, no error", ""), ("call", 2, 1, "apples[1]"), ("reply", 1, 2, "the lemon"),
      ("note", 2, "cast to Apple: throws", "acc")]
FIG2 = figure("The lemon goes in with no error, and the later read as an `Apple` throws",
              "One list with two names, after the unchecked cast of `InvarianceDemo`. Read from the top to the bottom.",
              sequence(L2, P2, R2, True), sequence(L2, P2, R2, False),
              "From one run of `InvarianceDemo` on the test Mac: `the apple crate holds 2 items, and nothing failed yet`, and then a `ClassCastException` at `apples[1]`.")

# ------------------------------------------------------------------ part 4
K_ARR = cut(f"{P}/ArrayStoreDemo.kt", "val crate: Array<Apple>", "println(\"crate[0] is still")
J_ARR = cut(f"{J}/ArrayStoreDemo.java", "Apple[] crate", "System.out.println(\"ArrayStoreException") + "\n}"

S3 = """Expect a different answer from a Java array: it accepts the wider type, and the JVM checks the store. In Java, an `Apple[]` is a `Fruit[]`. A container whose subtype arrow follows its element type is covariant.

`ArrayStoreDemo` runs the story of the lemon with an array:

""" + pair(K_ARR, J_ARR) + """

In Java, `Fruit[] anyFruit = crate` compiles, and the store of the lemon compiles too. The substitution test says that this is not safe, and Java pays at run time. An array keeps its element type, and the JVM checks a store into an array of objects against that type. The Java demo printed:

```text
ArrayStoreException: workbench.generics.l03.demo.ArrayStoreDemo$Lemon
crate[0] is still Gala
```

The exception came at the store, and the crate still holds its apple. That is better than the list with the cast, where the failure waited for a reader. It is still a failure at run time.

Why do lists not work this way? An array knows its element type when the program runs, so the JVM can check late. A list does not keep its type argument. No late check is possible, so the compiler must say no.

Kotlin makes arrays invariant too: `Array<T>` is a generic class with the same rule as `MutableList<T>`. The line `val refused: Array<Fruit> = crate` stopped with:

```text
e: .../ArrayStoreDemo.kt:10:31 Initializer type mismatch: expected 'Array<Fruit>', actual 'Array<Apple>'.
```

To get into the trap, the Kotlin twin needs an unchecked cast. The JVM check is then the same: the Kotlin demo printed `ArrayStoreException: workbench.generics.l03.demo.Lemon`.

Next action: run the Java demo of the box below, and say which line throws."""

ROWS3 = [("Java array: Apple[] as Fruit[]", "compiles: the store throws", "acc"), ("Kotlin array: Array<Apple> as Array<Fruit>", "compile error", "stone"),
         ("Java list: List<Apple> as List<Fruit>", "compile error", "stone")]
def fig3(wide):
    label = ("A table of three assignments to a wider element type. A Java array of Apple to an array of Fruit compiles, and the store of a lemon throws an ArrayStoreException. "
             "A Kotlin Array of Apple to an Array of Fruit is a compile error. A Java List of Apple to a List of Fruit is a compile error.")
    if wide:
        s = Svg(700, 12 + len(ROWS3) * 36, label)
        for i, (expr, res, hue) in enumerate(ROWS3):
            y = 8 + i * 36
            s.text(10, y + 19, expr, "cap", "start")
            s.card(400, y, 290, 28, res, hue)
        return s.svg()
    s = Svg(340, 6 + len(ROWS3) * 56, label)
    for i, (expr, res, hue) in enumerate(ROWS3):
        y = 4 + i * 56
        s.text(10, y + 14, expr, "cap sm", "start")
        s.card(10, y + 20, 320, 28, res, hue)
    return s.svg()

FIG3 = figure("A Java array takes the wider type, and the JVM stops the lemon at the store",
              "The same assignment to a wider element type, for an array and for a list, in the two languages.",
              fig3(True), fig3(False),
              "From `ArrayStoreDemo` and its Kotlin twin on the test Mac, with OpenJDK 25.0.5 and Kotlin 2.4.21. The Java array gave `ArrayStoreException`.")

# ------------------------------------------------------------------ part 5
K_RO = cut(f"{P}/ReadOnlyListDemo.kt", "val crate: MutableList<Apple>", "// val back")
J_RO = cut(f"{J}/ReadOnlyListDemoJava.java", "List<Apple> crate", "// List<Apple> back")

S4 = """Give a function a read-only `List<Fruit>` when it only reads. A `MutableList<Apple>` passes as a `List<Fruit>`, with no cast.

Picture the shop window. The apples are in a glass display case: a customer sees each one, and has no way to put something in. "A display of fruit" is a correct label, because each item in it is a fruit.

The read-only `List` of Kotlin is that display case. Java has no read-only list type, so it uses a wildcard: a `?` in the angle brackets, for a type that you do not name. `List<? extends Fruit>` is a list of some subtype of `Fruit`.

""" + pair(K_RO, J_RO) + """

Run the substitution test on `List<Fruit>`. A caller can read an item as a `Fruit`, ask the size, and loop. The type has no `add` and no `set`. Each item of a `List<Apple>` is a `Fruit`, so no allowed operation goes wrong. The demo printed `as List<Fruit>: [Apple(name=Gala)], first item is an Apple`.

This is covariance: a type that only gives values out can follow the subtype arrow of its element type. Kotlin declares the interface as `List<out E>`, and the word `out` is that promise.

Each of the four commented lines stops the build:

1. `MutableList<Fruit> = crate`: invariance, as in the second part.
2. `Array<Any> = weights`: a Kotlin array is invariant.
3. `display.add(Lemon("Eureka"))`: `Unresolved reference 'add' on receiver of type 'List<Fruit>'.`
4. `val back: List<Apple> = display`: `expected 'List<Apple>', actual 'List<Fruit>'`. The arrow points one way.

The Java twin differs at two lines. `Object[] anys = weights` compiles, because a Java array is covariant. `display.add(new Lemon("Eureka"))` stopped with `Lemon cannot be converted to CAP#1`. `CAP#1` is the name of javac for the type behind the `?`.

Next action: do the box below, and write your four guesses before the first run."""

def view(add):
    """A crate of apples behind a type that has add (MutableList), or has no add (List)."""
    def draw(s, x, y):
        s.card(x, y, 320, 32, "code that expects fruit", "sky")
        s.card(x, y + 70, 148, 34, "get: a Fruit", "mint")
        s.line(x + 74, y + 64, x + 74, y + 38, "ln", True)
        s.line(x + 74, y + 138, x + 74, y + 110, "ln", True)
        s.card(x + 172, y + 70, 148, 34, "add(Lemon)" if add else "no add", "bad" if add else "acc")
        if add:
            s.line(x + 246, y + 38, x + 246, y + 64, "ln", True)
            s.line(x + 246, y + 110, x + 246, y + 138, "ln", True)
        s.card(x, y + 144, 320, 32, "the crate of apples", "lilac")
        s.text(x + 160, y + 200, "the compiler refuses it" if add else "it compiles", "lbl")
    return draw
L4 = ("A comparison of two types for the same crate of apples. MutableList of Fruit: get gives a Fruit, which is safe, and add puts a Lemon in the crate of apples, so the compiler refuses the assignment. "
      "List of Fruit: get gives a Fruit, and there is no add, so the assignment compiles.")
V4 = [("as MutableList<Fruit>", view(True)), ("as List<Fruit>", view(False))]
FIG4 = figure("A list with no `add` can pass as a list of fruit",
              "The same crate, a `MutableList<Apple>`, behind two types. The arrows show the way of a fruit: out with `get`, and in with `add`.",
              compare(L4, 204, *V4), compare(L4, 204, *V4, wide=False),
              "From `ReadOnlyListDemo` on the test Mac, with Kotlin 2.4.21: `val display: List<Fruit> = crate` compiles, and `val anyCrate: MutableList<Fruit> = crate` does not.")

# ------------------------------------------------------------------ worked example
F = f"{P}/FreeLemonDemo.kt"
FJ = f"{J}/FreeLemonDemoJava.java"
W_K0 = cut(F, "/** Writes to the order", "fun addFreeLemon") + "\n\n" + cut(F, "val apples: MutableList<Apple>", "// addFreeLemon(apples)")
W_J0 = cut(FJ, "/** Writes to the order", "static void addFreeLemon") + "\n\n" + cut(FJ, "List<Apple> apples", "// addFreeLemon(apples);")
W_K1 = cut(F, "/** Only reads the order", "fun namesOf") + "\n\n" + cut(F, "println(\"the crate: ", "println(\"the crate: ")
W_J1 = cut(FJ, "/** Only reads the order", "return order.stream()") + "\n}\n\n" + cut(FJ, "System.out.println(\"the crate: ", "System.out.println(\"the crate: ")
W_K2 = cut(F, "val order: MutableList<Fruit>", "println(\"the crate still")
W_J2 = cut(FJ, "List<Fruit> order = new ArrayList", "System.out.println(\"the crate still")

# ------------------------------------------------------------------ compare, drill
D_K = """val apples: MutableList<Apple> = mutableListOf(Apple("Gala"))
val anyFruit: MutableList<Fruit> = apples   // the compiler refuses this line
anyFruit.add(Lemon("Eureka"))               // correct for a MutableList<Fruit>
val second: Apple = apples[1]               // with a forced cast: ClassCastException here"""
D_J = """List<Apple> apples = new ArrayList<>(List.of(new Apple("Gala")));
List<Fruit> anyFruit = apples;        // javac refuses this line
anyFruit.add(new Lemon("Eureka"));    // correct for a List<Fruit>
Apple second = apples.get(1);         // with a forced cast: ClassCastException here

// the array: it compiles, and it fails at the store
Apple[] crate = { new Apple("Gala") };
Fruit[] fruit = crate;                // allowed: a Java array is covariant
fruit[0] = new Lemon("Eureka");       // ArrayStoreException here"""

# ------------------------------------------------------------------ the record
L = {
 "id": "gen-03",
 "format": 2,
 "title": "Subtyping, and why List<String> is not List<Object>",
 "minutes": 60,
 "goal": "By the end, you can tell subclassing from subtyping. You can use the substitution test to say why a `MutableList<Apple>` is not a `MutableList<Fruit>`. You can say why a Java array throws `ArrayStoreException`, and why a read-only `List<Apple>` is a `List<Fruit>`.",
 "before": [
  {"id": "gen-01", "idea": "A wrong value in a box of `Any` fails at the cast of the reader, far from the line that wrote it."},
  {"id": "gen-02", "idea": "The bound `T : Fruit` accepts `Fruit` and each subtype of it, such as `Apple`."}
 ],
 "warmup": {
  "q": "`Apple` implements `Fruit`. `val apples: MutableList<Apple> = mutableListOf(Apple(\"Gala\"))`. Does `val view: MutableList<Fruit> = apples` compile?",
  "options": ["Yes, because each `Apple` is a `Fruit`", "No: the compiler prints an initializer type mismatch", "Yes, with a warning about an unchecked cast", "Yes, and the line throws a `ClassCastException` when it runs"],
  "answer": 1,
  "why": "This is the first wrong line of `InvarianceDemo`. Kotlin 2.4.21 printed `Initializer type mismatch: expected 'MutableList<Fruit>', actual 'MutableList<Apple>'.` on the test Mac. Through the wider type, a caller can add a lemon to the crate of apples, so the compiler refuses the assignment."
 },
 "sections": [
  {"h": "One class gives many types", "body": S0, "figure": FIG0,
   "try": {"title": "Find one class behind two types", "minutes": 3,
    "steps": ["Run the command of the box from the `labs` folder, and read the five lines.",
              "Remove the slashes of `val narrowed`, and run. Then put them back.",
              "In the Java twin, remove the slashes of `String narrowed = maybe;`, and run."],
    "code": demo("ClassVsTypeDemo"),
    "expect": "The demo prints `same runtime class:  true  (java.util.ArrayList)`, then `MutableList::class == List::class:  true`, then `interface java.util.List`, then the line with `'Gala'` and `'Fuji'`, then `stock: {Gala=12}`. `val narrowed` gives `Initializer type mismatch: expected 'String', actual 'String?'.`\n\nThe Java twin prints three lines. With `String narrowed = maybe;`, it still compiles and prints the same lines. From Kotlin 2.4.21 and OpenJDK 25.0.5 on the test Mac."}},
  {"h": "A list that you can write to takes one exact type argument", "body": S1, "figure": FIG1,
   "refs": [{"title": "Generics, inheritance, and subtypes (The Java Tutorials)", "url": "https://docs.oracle.com/javase/tutorial/java/generics/inheritance.html", "kind": "read"}],
   "try": {"title": "Ask the compiler for two labels", "minutes": 3,
    "steps": ["In `InvarianceDemo.kt`, remove the slashes of `val view`, and run the command of the box.",
              "Put the slashes back. Do the same with `val anything`.",
              "Do the same with the two wrong lines of the Java twin."],
    "code": demo("InvarianceDemo"),
    "expect": "`val view` gives `Initializer type mismatch: expected 'MutableList<Fruit>', actual 'MutableList<Apple>'.` `val anything` gives `expected 'MutableList<Any>', actual 'MutableList<String>'.`\n\nThe Java twin gives `incompatible types: List<Apple> cannot be converted to List<Fruit>` and `List<String> cannot be converted to List<Object>`. From Kotlin 2.4.21 and OpenJDK 25.0.5 on the test Mac."}},
  {"h": "An unchecked cast moves the failure to a later read", "body": S2, "figure": FIG2,
   "try": {"title": "Turn the check off, and find the failure", "minutes": 4,
    "steps": ["Read `InvarianceDemo.kt`, and write the line where you expect the failure.",
              "Run the command of the box, with each wrong line in its comment.",
              "Run the Java twin, and compare the three first lines."],
    "code": demo("InvarianceDemo"),
    "expect": "Four lines on the test Mac: `one crate, two labels: true`, then `the apple crate holds 2 items, and nothing failed yet`, then `ClassCastException: class workbench.generics.l03.demo.Lemon cannot be cast to class workbench.generics.l03.demo.Apple`, then `varieties: [Gala]`.\n\nThe Java twin prints the same lines, with the class names `InvarianceDemoJava$Lemon` and `InvarianceDemoJava$Apple`. The text of the exception can be different on a different JDK."}},
  {"h": "A Java array says yes, and the JVM checks the store", "body": S3, "figure": FIG3,
   "refs": [{"title": "ArrayStoreException (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/lang/ArrayStoreException.html", "kind": "docs"}],
   "try": {"title": "Store a lemon in an array of apples", "minutes": 4,
    "steps": ["Read `ArrayStoreDemo.java`, and write which line throws.",
              "Run the command of the box, and read the two lines.",
              "Remove the slashes of `List<Fruit> fruitList = apples;`, and run. Then put them back.",
              "In the Kotlin twin, remove the slashes of `val refused`, and run."],
    "code": demo("ArrayStoreDemo", kt_first=False, jv="ArrayStoreDemo"),
    "expect": "The Java demo prints `ArrayStoreException: workbench.generics.l03.demo.ArrayStoreDemo$Lemon` and `crate[0] is still Gala`. The line `List<Fruit> fruitList = apples;` gives `incompatible types: List<Apple> cannot be converted to List<Fruit>`.\n\nThe Kotlin twin prints `ArrayStoreException: workbench.generics.l03.demo.Lemon` and `crate[0] is still Gala`. `val refused` gives `Initializer type mismatch: expected 'Array<Fruit>', actual 'Array<Apple>'.`"}},
  {"h": "A read-only `List<Apple>` is a `List<Fruit>`", "body": S4, "figure": FIG4,
   "refs": [{"title": "Generics: variance (Kotlin documentation)", "url": "https://kotlinlang.org/docs/generics.html#variance", "kind": "docs"}],
   "try": {"title": "Predict four lines", "minutes": 5,
    "steps": ["Read `ReadOnlyListDemo.kt`, and write for each line 1 to 4 if it compiles.",
              "Run the command of the box, and read the three lines.",
              "Remove the slashes of line 1, and run. Put them back, and do lines 2 to 4.",
              "Do the four lines of the Java twin, and find the one that compiles."],
    "code": demo("ReadOnlyListDemo"),
    "expect": "The demo prints `as List<Fruit>: [Apple(name=Gala)], first item is an Apple`, `weights: 180, 150` and `no fruit: []`. Lines 1, 2 and 4 give `Initializer type mismatch`, with `'MutableList<Fruit>'`, `'Array<Any>'` and `'List<Apple>'` as the expected type. Line 3 gives `Unresolved reference 'add' on receiver of type 'List<Fruit>'.`\n\nIn the Java twin, line 2 compiles. Line 3 gives `Lemon cannot be converted to CAP#1`, and line 4 gives `List<CAP#1> cannot be converted to List<Apple>`."}}
 ],
 "analogy": "Picture a crate of apples in the storeroom, with the label \"apples\". A helper needs a crate of fruit, and takes this one: each apple is a fruit. The helper reads the crate as \"fruit\", and adds a lemon. The next customer takes an item from the crate of apples, and gets the lemon.\n\nThe crate is a `MutableList<Apple>`. The second label is `MutableList<Fruit>`. The compiler refuses the second label, because it allows the lemon. A glass display case is a read-only `List`: with no way in, the label \"fruit\" is safe.\n\nThe picture breaks at run time. In a real crate, you see the lemon when you open the lid. `InvarianceDemo` printed `nothing failed yet` after the lemon went in, and the exception came at the read.",
 "in_your_world": "You meet invariance when a function takes a `MutableList<Fruit>` or a Java `List<Object>`, and your list has a narrower type argument. You meet array covariance in each Java API that takes an `Object[]`. In a review, search for `@Suppress(\"UNCHECKED_CAST\")` and for `@SuppressWarnings(\"unchecked\")` next to a cast of a collection. Each one is a place where a wrong element can wait for a reader.",
 "mistake": "The usual mistake is to make the compile error go away with a cast: `apples as MutableList<Fruit>`. The call then compiles, with a warning. In `InvarianceDemo`, the lemon went in with no error, and the `ClassCastException` came later, at `apples[1]`. Ask what the function does with the list. A function that only reads takes a read-only `List<Fruit>`. A function that adds needs a list with the type argument `Fruit` from the start.",
 "compare": {
  "title": "The lemon and the array, in the two languages",
  "java": {"title": "ArrayStoreDemo.java", "src": J_ARR},
  "kotlin": {"title": "ArrayStoreDemo.kt", "src": K_ARR},
  "note": "The two languages make a generic type invariant: `List<Apple>` did not pass as `List<Fruit>` in Java, and `MutableList<Apple>` did not pass as `MutableList<Fruit>` in Kotlin.\n\nThey differ in two places. A Java array is covariant, and the JVM checks the store: the demo printed `ArrayStoreException`. A Kotlin `Array<T>` is invariant, and the twin needs an unchecked cast to get that exception. For a view that only reads, Java writes a wildcard at each use, `List<? extends Fruit>`. Kotlin declares `out` one time, on `List`, so a `List<Fruit>` parameter accepts a `List<Apple>`."
 },
 "worked": {
  "title": "Why a crate of apples does not go into addFreeLemon",
  "steps": [
   {"say": "Each order of the shop gets a free lemon, and one function adds it. A caller has a crate of apples. The call stopped with `Argument type mismatch: actual type is 'MutableList<Apple>', but 'MutableList<Fruit>' was expected.` Run the substitution test. The function adds a `Lemon` to the crate of the caller, and a later read as an `Apple` fails. The compiler found a bug.",
    "code": W_K0, "lang": "kotlin", "alt_code": W_J0, "alt_lang": "java"},
   {"say": "Split the read from the write. A function that only reads takes a read-only `List<Fruit>`. In Java, it takes a `List<? extends Fruit>`. The crate of apples passes: `FreeLemonDemo` printed `the crate: Gala, Fuji`.",
    "code": W_K1, "lang": "kotlin", "alt_code": W_J1, "alt_lang": "java"},
   {"say": "The write needs a list with the label \"fruit\" from the start. The caller makes a new `MutableList<Fruit>` from the apples, and gives that list to `addFreeLemon`. The demo printed `the order: Gala, Fuji, Eureka` and `the crate still holds 2 apples`. No cast, and the crate of apples has no lemon.",
    "code": W_K2, "lang": "kotlin", "alt_code": W_J2, "alt_lang": "java"}
  ]
 },
 "lab": {
  "title": "Write a small subtype checker, and two checks for Java arrays",
  "minutes": 15,
  "files": [f"{lab}/main/kotlin/workbench/generics/l03/TypeModel.kt", f"{lab}/main/java/workbench/generics/l03/ArrayChecks.java"],
  "run": "./gradlew :generics:test --tests 'workbench.generics.l03.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, all eleven failed. Read the classes at the top of `SubtypingTest`.",
   "In `TypeModel.kt`, write `isSubclass`: the same class, or one of `sub.supers` is a subclass of `sup`.",
   "Write `isSubtype` with the three rules of its comment, in order: nullability, classes, type arguments.",
   "In `ArrayChecks.java`, write `canStore` and `widenSafely`. Ask the array for its element type.",
   "Run the tests again. When the nested test fails, check that the covariant branch calls `isSubtype`."
  ],
  "hints": [
   "`isSubclass(sub, sup) = sub === sup || sub.supers.any { isSubclass(it, sup) }`.",
   "Rule 1 in code: `if (sub.nullable && !sup.nullable) return false`. For rule 3, compare `sub.args[i]` with `sup.args[i]` for each `i in sup.args.indices`.",
   "`array.getClass().getComponentType()` is the element type of an array, and `isInstance(value)` is the check. `Arrays.copyOf(names, names.length, Object[].class)` makes a real `Object[]`."
  ],
  "done_when": "All seven tests in `SubtypingTest` and all four tests in `ArrayChecksTest` pass."
 },
 "drill": {
  "title": "Write the substitution test from memory",
  "minutes": 4,
  "prompt": "Close this page. Write four lines that show why a `MutableList<Apple>` is not a `MutableList<Fruit>`. Make the list, assign it to the wider type, add a wrong value, and read it. Mark the line that the compiler refuses. Mark the line that throws when a cast forces the assignment. Then write the same story with a Java array, and mark the line that throws.",
  "answer": {"lang": "kotlin", "src": D_K, "alt": {"lang": "java", "title": "Substitution.java", "src": D_J}}
 },
 "recap": [
  "A class exists at run time, and a type is what the compiler checks. One class gives many types, such as `String` and `String?`.",
  "`A` is a subtype of `B` when an `A` is safe in each place that expects a `B`. A `MutableList<Apple>` is not a `MutableList<Fruit>`, because the wider type allows `add(Lemon(...))`.",
  "An unchecked cast forces the assignment, and the failure then comes at a later read, as a `ClassCastException`.",
  "A Java array is covariant, and the JVM checks the store: a lemon in an `Apple[]` gives `ArrayStoreException`. A Kotlin `Array<T>` is invariant.",
  "A read-only `List<Apple>` is a `List<Fruit>`, because the type has no `add`. Kotlin declares `List<out E>`, and Java writes `List<? extends Fruit>` at each use."
 ],
 "quiz": [
  {"q": "`fun labels(order: MutableList<Fruit>): String` only reads the names of the items. A caller has a `MutableList<Apple>`, and the call does not compile. Which change is correct?",
   "options": ["Cast the argument: `labels(apples as MutableList<Fruit>)`", "Change the parameter to a read-only `List<Fruit>`", "Change the list of the caller to a `MutableList<Any>`", "Add `@Suppress(\"UNCHECKED_CAST\")` to the function, so that the compiler accepts each list"],
   "answer": 1,
   "why": "A function that only reads needs no `add`, and a `MutableList<Apple>` passes as a `List<Fruit>`. `FreeLemonDemo` compiles `namesOf(apples)` with a parameter of type `List<Fruit>`. A cast only hides the error, and an annotation does not change the types."},
  {"q": "A Java program runs `Apple[] crate = { new Apple(\"Gala\") }; Fruit[] anyFruit = crate; anyFruit[0] = new Lemon(\"Eureka\");`. What occurs?",
   "options": ["javac stops at `Fruit[] anyFruit = crate`", "javac stops at the store of the lemon", "The lemon goes in, and a later read as an `Apple` throws a `ClassCastException`", "The store throws an `ArrayStoreException`"],
   "answer": 3,
   "why": "A Java array is covariant, so the two lines compile. The array keeps its element type, and the JVM checks the store. `ArrayStoreDemo` printed `ArrayStoreException: ...ArrayStoreDemo$Lemon`, and then `crate[0] is still Gala`."},
  {"q": "Which statement about `String` and `String?` in Kotlin is correct?",
   "options": ["They are two types of one class", "They are two classes, and `String?` is the subclass", "They are one type, and the `?` is a note for the reader", "They are two classes with no relation"],
   "answer": 0,
   "why": "One class, `String`, gives the two types. `String` is a subtype of `String?`: `val widened: String? = sure` compiles in `ClassVsTypeDemo`. The reverse stopped with `expected 'String', actual 'String?'`."},
  {"q": "`val crate: MutableList<Apple>` holds one apple, and `val display: List<Fruit> = crate` compiles. What does the Kotlin compiler say about `display.add(Lemon(\"Eureka\"))`?",
   "options": ["Nothing: it compiles, and the lemon goes in the crate", "Argument type mismatch: actual type is 'Lemon', but 'Apple' was expected", "Unresolved reference 'add' on receiver of type 'List<Fruit>'", "Nothing: it compiles, and the line throws an `UnsupportedOperationException` when it runs"],
   "answer": 2,
   "why": "The read-only `List` has no `add`, and that is the reason why the wider label is safe. This is line 3 of `ReadOnlyListDemo`, with the message of Kotlin 2.4.21 on the test Mac."},
  {"q": "The class is `class SafeCache<K : Any, V : Any>`. What does the Kotlin compiler say about `SafeCache<String, String?>()`?",
   "options": ["Nothing: `String?` is a type, so it passes", "Type argument is not within its bounds", "Null cannot be a value of a non-null type", "Nothing, and each `get` then returns `null`"],
   "answer": 1,
   "why": "The bound `V : Any` shuts out each nullable type argument. `NullBoundDemo` gave `Type argument is not within its bounds`, with `must be subtype of 'Any', but actual: 'String?'`. In the words of this lesson: `String?` is not a subtype of `Any`.",
   "from": "gen-02"}
 ],
 "flashcards": [
  {"front": "What is the difference between a class and a type?", "back": "A class is a declaration that exists at run time. A type is what the compiler checks. One class gives many types: `String` and `String?`, `List<String>` and `List<Int>`."},
  {"front": "What is the substitution test?", "back": "\"I give an `A` where a `B` is expected. Can an allowed operation go wrong?\" When nothing can go wrong, `A` is a subtype of `B`."},
  {"front": "Why is a `MutableList<Apple>` not a `MutableList<Fruit>`?", "back": "A `MutableList<Fruit>` allows `add(Lemon(...))`. The lemon lands in the crate of apples, and a later read as an `Apple` fails."},
  {"front": "What does invariant mean for `MutableList`?", "back": "`MutableList<A>` is a subtype of `MutableList<B>` only when `A` and `B` are the same type."},
  {"front": "What does a Java array do with a lemon in an `Apple[]` that is used as a `Fruit[]`?", "back": "The assignment compiles, and the store throws `ArrayStoreException`. The array keeps its element type, and the JVM checks the store."},
  {"front": "Why is a read-only `List<Apple>` a `List<Fruit>`?", "back": "The type has no `add`, so no wrong value can go in. Kotlin declares `List<out E>`. Java writes `List<? extends Fruit>`."}
 ],
 "terms": [
  {"term": "Class", "plain": "A declaration that exists at run time, such as `String` or `ArrayList`."},
  {"term": "Type", "plain": "What the compiler checks for a variable or an expression. One class gives many types."},
  {"term": "Subtype", "plain": "`A` is a subtype of `B` when a value of type `A` is safe in each place that expects a `B`."},
  {"term": "Substitution test", "plain": "The question behind each assignment: with an `A` in the place of a `B`, can an allowed operation go wrong?"},
  {"term": "Invariant", "plain": "No subtype relation between two types with different type arguments, such as `MutableList<Apple>` and `MutableList<Fruit>`."},
  {"term": "Covariant", "plain": "The subtype arrow follows the element type: a `List<Apple>` is a `List<Fruit>`, and a Java `Apple[]` is a `Fruit[]`."},
  {"term": "Unchecked cast", "plain": "A cast to a generic type that the JVM cannot check completely. The compiler warns, and a wrong element fails at a later read."},
  {"term": "Wildcard", "plain": "The `?` of Java in a type argument, for a type that you do not name: `List<? extends Fruit>`."}
 ],
 "explain_back": {
  "prompt": "A person on your team says: \"An apple is a fruit, so a list of apples is a list of fruit. The compiler is too strict.\" Answer with the substitution test, and say which list type is safe.",
  "answer": "The compiler asks one question: with a `MutableList<Apple>` in the place of a `MutableList<Fruit>`, can an allowed operation go wrong? A `MutableList<Fruit>` allows `add(Lemon(...))`. The two variables are one list, so the lemon lands in the crate of apples, and a later read as an `Apple` fails. `InvarianceDemo` shows it with an unchecked cast: the lemon went in with no error, and the `ClassCastException` came at `apples[1]`. So a list that you can write to needs the exact type argument. A read-only `List<Fruit>` has no `add`, so a `MutableList<Apple>` passes as a `List<Fruit>`, with no cast."
 },
 "deeper": {
  "minutes": 8,
  "body": "An array keeps its element type, and a list does not. Java has a second rule for that reason. The last wrong line of `ArrayStoreDemo.java` is `new List<String>[10]`, and it stopped with `error: generic array creation`. The Java Tutorials give the reason on the page \"Restrictions on generics\": the store check of such an array sees only the class `List`.\n\nA class literal shows the split of class and type. In `ClassVsTypeDemo.kt`, `String?::class` stopped with `Type in a class literal cannot be nullable.` In the Java twin, `Class<List<String>> k = List.class` stopped with `Class<List> cannot be converted to Class<List<String>>`. A class has no `?`, and no type argument.\n\nThe model of the lab is simpler than Kotlin. In the model, a generic class gives its type arguments to its supertypes with no change. A real class can fix one argument, and pass the other one on: `class StringMap<V> : HashMap<String, V>()` in `ClassVsTypeDemo.kt`. The line `val stock: Map<String, Int> = StringMap<Int>()` compiles, and the demo printed `stock: {Gala=12}`. The rules of the lab still hold: the compiler does more work to follow the arguments up.\n\n`Nothing` is a subtype of each type. The last lines of `ReadOnlyListDemo.kt` assign a `List<Nothing>` to a `List<Fruit>`, and the demo printed `no fruit: []`."
 },
 "sources": [
  {"title": "Generics: variance (Kotlin documentation)", "url": "https://kotlinlang.org/docs/generics.html#variance"},
  {"title": "Generics, inheritance, and subtypes (The Java Tutorials)", "url": "https://docs.oracle.com/javase/tutorial/java/generics/inheritance.html"},
  {"title": "ArrayStoreException (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/lang/ArrayStoreException.html"},
  {"title": "Restrictions on generics (The Java Tutorials)", "url": "https://docs.oracle.com/javase/tutorial/java/generics/restrictions.html"}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/gen03_stage.py)
from gen03_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/gen-03.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
