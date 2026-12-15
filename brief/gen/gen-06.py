"""Lesson gen-06, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/gen-06.py

Each output and each compiler message in this lesson comes from a run or a compile of a lab demo on the test Mac
(Apple M2 Max, 12 cores, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21, Gradle with --offline). The runs are listed in
brief/retrofit/gen-06.md. A line that says "Not run on the test Mac" gives a fact that was read in a source.
"""
import json, pathlib, sys, textwrap
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, compare, figure

lab = "labs/generics/src"
P = "kotlin/workbench/generics/l06/demo"
J = "java/workbench/generics/l06/demo"
read = lambda p: (ROOT / p).read_text()
run = lambda cls: f"./gradlew :generics:demo -Pmain=workbench.generics.l06.demo.{cls}"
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
K_COPY = cut(f"{P}/ArrayCopyDemo.kt", "/** The first draft", "// from[0] = Lemon") + "\n}"
J_COPY = cut(f"{J}/ArrayCopyDemoJava.java", "static void copyRow", "to[i] = from[i];") + "\n}"

S0 = """Write `out` or `in` on one use of a type. Do it when the type gives and takes values, and your function does only one of the two.

`MutableList<E>` has `get(): E` and `add(element: E)`. `Array<T>` has `get` and `set`. Each one gives values of `T` and takes values of `T`, so its declaration has no `out` and no `in`. The type is invariant: a `MutableList<Apple>` is not a `MutableList<Fruit>`.

Picture a busy crate in the storeroom. Helpers take apples out and put apples in. One helper has one job: copy the apples into the shop window. The clerk at the door says: "For this job, take only." The crate does not change.

`ArrayCopyDemo` has the first draft and the version with the instruction:

""" + pair(K_COPY, J_COPY) + """

`copyPlain(apples, window)` gets an `Array<Apple>` for the parameter `from: Array<Fruit>`. Wrong line 1 stopped on the test Mac (Apple M2 Max, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21) with:

```text
e: .../ArrayCopyDemo.kt:31:15 Argument type mismatch: actual type is 'Array<Apple>', but 'Array<Fruit>' was expected.
```

The compiler has a reason. A function with an `Array<Fruit>` can write a lemon into it. But `copyRow` only reads `from`, and `out` tells the compiler so. `copyRow(apples, window)` compiles, and the demo printed `window: Gala, Fuji`.

`Array<out Fruit>` is a type projection: an `out` or an `in` on one use of a type. Variance at the use of a type is use-site variance. Through this view, `from[i]` gives a `Fruit`, and `set` is closed. Wrong line 2, `from[0] = Lemon("Eureka", 95)`, stopped with:

```text
e: .../ArrayCopyDemo.kt:20:15 Receiver type 'Array<out Fruit>' contains out projection which prohibits the use of 'fun set(index: Int, value: T): Unit'.
```

Java has no such word for an array. A Java array is covariant: an `Apple[]` passes as a `Fruit[]`, and so does a `Lemon[]`. So `copyRow(apples, new Lemon[2])` compiles in the Java twin. The JVM checks each store when the program runs, and the twin printed `ArrayStoreException: workbench.generics.l06.demo.Apple`.

Kotlin stops the same copy before the program runs. Wrong line 3, `copyRow(apples, lemons)`, gave `actual type is 'Array<Lemon>', but 'Array<Fruit>' was expected.`

Next action: run the box below, and predict the message of each wrong line."""

def stop(s, x1, y1, x2, y2):
    """A link that does not get through: a line with a bar at its end."""
    s.line(x1, y1, x2, y2)
    s.line(*((x2 - 9, y2, x2 + 9, y2) if x1 == x2 else (x2, y2 - 9, x2, y2 + 9)))
def copy_call(out):
    """The call with an Array<Apple>, and the parameter with the word out or with no such word."""
    def draw(s, x, y):
        s.card(x + 60, y, 200, 32, "apples: Array<Apple>", "peach")
        if out:
            s.line(x + 160, y + 38, x + 160, y + 66, "ln", True)
        else:
            stop(s, x + 160, y + 38, x + 160, y + 58)
        s.text(x + 178, y + 55, "compiles" if out else "refused", "cap", "start")
        s.rect(x, y + 72, 320, 40, "card sky")
        if out:
            s.text(x + 152, y + 97, "from: Array<", "lbl", "end")
            s.card(x + 158, y + 79, 44, 26, "out", "acc")
            s.text(x + 208, y + 97, "Fruit>", "lbl", "start")
        else:
            s.text(x + 160, y + 97, "from: Array<Fruit>")
        s.line(x + 86, y + 116, x + 86, y + 130, "ln-b").line(x + 254, y + 116, x + 254, y + 130, "ln-b")
        s.card(x, y + 134, 172, 32, "from[i]: a Fruit", "mint").card(x + 188, y + 134, 132, 32, "set: closed" if out else "set: open", "stone" if out else "bad")
        if out:
            s.line(x + 86, y + 172, x + 86, y + 194, "ln", True)
            s.card(x, y + 200, 172, 32, "window: Gala, Fuji", "lilac")
        else:
            s.card(x, y + 200, 172, 32, "no copy", "ghost", "cap mute")
    return draw
L0 = ("A comparison of two parameters for the same call with an Array of Apple. copyPlain has from: Array of Fruit. The call is refused, because set is open and can write a lemon. "
      "copyRow has from: Array of out Fruit. The call compiles, from[i] gives a Fruit, set is closed, and the window gets Gala and Fuji.")
V0 = [("copyPlain(apples, window)", copy_call(False)), ("copyRow(apples, window)", copy_call(True))]
FIG0 = figure("`out` on one parameter lets the apples in as a source, and closes `set`",
              "The two functions of `ArrayCopyDemo` with the same arguments. The wide box is the parameter `from`, and the two boxes under it are what the function can do with it.",
              compare(L0, 234, *V0), compare(L0, 234, *V0, wide=False),
              "From `ArrayCopyDemo` on the test Mac: wrong line 1 is the refused call, and `copyRow` printed `window: Gala, Fuji`.")

# ------------------------------------------------------------------ part 2
K_READ = cut(f"{P}/ReadViewDemo.kt", "/** Weighs a mutable crate", "return sum") + "\n}"
J_READ = cut(f"{J}/ReadViewDemoJava.java", "static int totalGrams", "return sum;") + "\n}"

S1 = """Write `MutableList<out Fruit>` for a parameter that you only take values from. That is an out-projection.

A helper weighs a crate: apples, or lemons. `ReadViewDemo` has one function for the two:

""" + pair(K_READ, J_READ) + """

The demo printed `apples: 330 g, lemons: 120 g`.

Read `MutableList<out Fruit>` as "a mutable list of one subtype of `Fruit`, and I do not know which one". A read gives a `Fruit`, because each element of each such list is a `Fruit`.

An `add` is closed, also for a good apple. The crate can be the crate of lemons, and the compiler cannot see which crate the caller gives. Wrong line 1, `crate.add(Apple("Gala", 180))`, stopped with:

```text
e: .../ReadViewDemo.kt:7:15 Receiver type 'MutableList<out Fruit>' contains out projection which prohibits the use of 'fun add(element: E): Boolean'.
```

Java says it with a different name: `Apple cannot be converted to CAP#1`. `CAP#1` is a captured type: the name that the compiler gives to the one unknown element type of this list. Kotlin has the same idea. Wrong line 2, `val first: Apple = crate[0]`, gave `expected 'Apple', actual 'CapturedType(out Fruit)'.`

Here the picture breaks. A helper who hears "take only" does not empty the crate on the floor. The view allows that: `removeAt(0)` takes an `Int`, and `clear()` takes nothing, so no `T` goes in. The demo printed:

```text
after removeAt through the view: [Fuji]
after clear through the view: []
```

A projection limits the types that go in. It does not stop a change of the list.

Do you only read, and never remove? Then take the read-only `List<Fruit>`. Its declaration already has `out`, so it needs no projection. With `List<out Fruit>`, line 4 of the demo gave a warning: `Projection is redundant: the corresponding type parameter of 'List<out Fruit>' has the same variance.`

Next action: run the box below, and predict which calls the view allows."""

ROWS1 = [("val f: Fruit = crate[0]", "it compiles: a Fruit comes out", "mint"),
         ("crate.removeAt(0)", "it compiles: no T goes in", "mint"),
         ("crate.clear()", "it compiles: no T goes in", "mint"),
         ("crate.add(Apple(...))", "error: a T goes in", "acc"),
         ("val a: Apple = crate[0]", "error: it can be a Lemon", "stone")]
L1 = ("A table of five lines with crate, a MutableList with out Fruit. A read into a Fruit: it compiles, a Fruit comes out. removeAt of 0: it compiles, no T goes in. "
      "clear: it compiles, no T goes in. add of an Apple: an error, a T goes in. A read into an Apple: an error, the element can be a Lemon.")
FIG1 = figure("Through `MutableList<out Fruit>`, only a call that puts a `T` in is closed",
              "Five lines with `crate: MutableList<out Fruit>`, and the answer of the compiler.",
              rows_fig(ROWS1, L1, True), rows_fig(ROWS1, L1, False),
              "From `ReadViewDemo` on the test Mac, with Kotlin 2.4.21. The read into a `Fruit` is the `for` loop of `totalGrams`.")

# ------------------------------------------------------------------ part 3
K_WRITE = cut(f"{P}/WriteViewDemo.kt", "/** Puts [count]", "repeat(count)") + "\n}"
J_WRITE = cut(f"{J}/WriteViewDemoJava.java", "static void restock", "for (int i = 0; i < count; i++)") + "\n}"

S2 = """Write `MutableList<in Apple>` for a parameter that you only put apples into. That is an in-projection.

A helper puts Gala apples into a crate. `WriteViewDemo` uses one function for three crates:

""" + pair(K_WRITE, J_WRITE) + """

`MutableList<in Apple>` means "a mutable list of `Apple`, or of a supertype of `Apple`". Each such list takes an apple, so `add` is open. The demo gave it a list of `Apple`, a list of `Fruit` and a list of `Any`, and printed:

```text
first is Fuji
first is Eureka
first is a paper bag
apples = [Fuji, Gala], fruit = [Eureka, Gala, Gala], anything = [a paper bag, Gala, Gala]
```

A read is the weak side now. The first element was an apple, a lemon and a paper bag. The only type that fits all of them is `Any?`, or `Object` in Java. Wrong line 1, `val firstApple: Apple = crate[0]`, stopped with:

```text
e: .../WriteViewDemo.kt:7:27 Initializer type mismatch: expected 'Apple', actual 'CapturedType(in Apple)'.
```

A crate of lemons does not pass, because it cannot take an apple. Wrong line 2, `restock(lemons, 1)`, gave `actual type is 'MutableList<Lemon>', but 'MutableList<in Apple>' was expected.`

What does the `in` change for the callers? With the plain type `MutableList<Apple>`, only one of the three calls compiled. The calls with `fruit` and `anything` stopped the build.

Next action: run the box below, and read the three `first is` lines."""

def fig3(wide):
    label = ("A tree of types with four lists. Any is at the top, Fruit is below it, and Apple and Lemon are below Fruit. A list of Any, a list of Fruit and a list of Apple pass "
             "as a MutableList with in Apple, because each one takes an apple. A list of Lemon does not pass.")
    if wide:
        s = Svg(700, 176, label)
        s.card(230, 2, 240, 34, "MutableList<Any>: passes", "mint")
        s.card(230, 68, 240, 34, "MutableList<Fruit>: passes", "mint")
        s.card(70, 134, 260, 34, "MutableList<Apple>: passes", "mint").card(370, 134, 260, 34, "MutableList<Lemon>: refused", "acc")
        s.line(350, 66, 350, 38, "ln-b").line(270, 132, 310, 104, "ln-b").line(430, 132, 390, 104, "ln-b")
        return s.svg()
    s = Svg(340, 206, label)
    s.card(85, 2, 170, 48, "MutableList<Any>", "mint", "cap sm", sub="passes")
    s.card(85, 76, 170, 48, "MutableList<Fruit>", "mint", "cap sm", sub="passes")
    s.card(6, 150, 158, 48, "MutableList<Apple>", "mint", "cap sm", sub="passes").card(176, 150, 158, 48, "MutableList<Lemon>", "acc", "cap sm", sub="refused")
    s.line(170, 74, 170, 52, "ln-b").line(110, 148, 140, 126, "ln-b").line(230, 148, 200, 126, "ln-b")
    return s.svg()
FIG2 = figure("Each list above `Apple` in the type tree passes as a `MutableList<in Apple>`",
              "Four lists in the order of their element types: `Any` is above `Fruit`, and `Fruit` is above `Apple` and `Lemon`.",
              fig3(True), fig3(False),
              "From `WriteViewDemo` on the test Mac: three calls of `restock` ran, and `restock(lemons, 1)` stopped the build.")

# ------------------------------------------------------------------ part 4
K_MAP = cut(f"{P}/MappingDemo.kt", "Collections.copy(fruit, apples)", "println(\"after fill")
J_MAP = cut(f"{J}/MappingDemoJava.java", "System.out.println(\"totalGrams from Java", "WriteViewDemoKt.restock(fruit, 1);")

S3 = """Read `? extends` as `out`, and `? super` as `in`. The compilers do this translation in the two directions.

From Kotlin to Java, look at the class files. `javap` prints the signatures that Java sees. For `ReadViewDemoKt` and `WriteViewDemoKt` it printed these lines, without the package names here:

```text
int totalGrams(java.util.List<? extends Fruit>)
void restock(java.util.List<? super Apple>, int)
```

From Java to Kotlin, call the JDK. `java.util.Collections` has two methods with wildcards: `copy(List<? super T> dest, List<? extends T> src)` and `fill(List<? super T> list, T obj)`. Those signatures are from `Collections.java` in the `src.zip` of OpenJDK 25.0.5. `MappingDemo` calls the two from Kotlin, and its Java twin calls Kotlin from Java:

""" + pair(K_MAP, J_MAP) + """

The Kotlin demo copies two apples over a list of three lemons, and then fills the list. It printed:

```text
after copy: [Gala, Fuji, Eureka]
after fill: [Fuji, Fuji, Fuji]
```

How does Kotlin read a wildcard of Java? Make a mistake, and look at the message. Wrong line 1, `Collections.copy(apples, listOf("Gala"))`, gave:

```text
e: .../MappingDemo.kt:16:30 Argument type mismatch: actual type is 'List<String>', but '(Mutable)List<out Apple!>!' was expected.
```

`? extends T` is an `out` here. Wrong line 2 gives lemons for `dest`, and the message has `'MutableList<in Apple!>!'`. The `!` marks a platform type: a type from Java, where Kotlin does not know if `null` is possible. `(Mutable)List` says that Kotlin does not know if Java changes the list.

An array is the exception. Java has no wildcard for an array, so `Array<Fruit>` and `Array<out Fruit>` are the same `Fruit[]` in `javap`. The `out` is only for the Kotlin compiler.

Next action: run the box below, and find the `out` and the `in` in the two messages."""

def fig4(wide):
    label = ("A table of four Kotlin parameter types and the type in the class file. MutableList with out Fruit becomes List with question mark extends Fruit. "
             "MutableList with in Apple becomes List with question mark super Apple. Array with out Fruit becomes a plain Fruit array. Array of Fruit becomes the same plain Fruit array.")
    rows = [("MutableList<out Fruit>", "List<? extends Fruit>", "mint"), ("MutableList<in Apple>", "List<? super Apple>", "butter"),
            ("Array<out Fruit>", "Fruit[]", "acc"), ("Array<Fruit>", "Fruit[]", "stone")]
    if wide:
        s = Svg(700, 176, label)
        s.text(120, 16, "Kotlin", "lbl").text(555, 16, "Java, from javap", "lbl")
        for i, (a, b, hue) in enumerate(rows):
            y = 28 + i * 37
            s.card(10, y, 240, 28, a, "stone").card(430, y, 250, 28, b, hue)
            s.line(258, y + 14, 422, y + 14, "ln", head=True)
        return s.svg()
    s = Svg(340, 274, label)
    s.text(84, 16, "Kotlin", "cap sm").text(256, 16, "Java, from javap", "cap sm")
    for i, (a, b, hue) in enumerate(rows):
        y = 26 + i * 62
        s.card(2, y, 208, 24, a, "stone").card(130, y + 29, 208, 24, b, hue)
    return s.svg()
FIG3 = figure("Kotlin writes `out` as `? extends` and `in` as `? super`, and an array loses the word",
              "Four parameter types in Kotlin, and the type that Java sees for each one.",
              fig4(True), fig4(False),
              "From `javap` on the classes of `ReadViewDemo`, `WriteViewDemo` and `CaptureDemo` on the test Mac, with Kotlin 2.4.21.")

# ------------------------------------------------------------------ part 5
K_CH = cut(f"{P}/ChooseDemo.kt", "/** It takes a T in", "fun top(): T") + "\n}\n\n" + cut(f"{P}/ChooseDemo.kt", "/** Only takes out", "fun putApple")
J_CH = cut(f"{J}/ChooseDemoJava.java", "static final class Crate<T>", "T top()") + "\n}\n\n" + cut(f"{J}/ChooseDemoJava.java", "// only takes out", "crate.put(new Apple(name, grams));") + "\n}"

S4 = """Declare the variance on the type when each member only gives `T`, or each member only takes `T`. Project at the use when the type does the two.

Variance on the class or the interface is declaration-site variance. You write it one time, and each caller gets it. That is why a `List<Apple>` is a `List<Fruit>` in Kotlin with no extra word.

A crate with a `put` and a `top` does the two, so it stays invariant. `ChooseDemo` has such a class, and one function for each direction:

""" + pair(K_CH, J_CH) + """

The demo printed `Gala Fuji`. `topName` took a `Crate<Apple>`, and `putApple` took a `Crate<Fruit>`.

The compiler keeps you from a wrong choice. Line 1 writes `out` on a class with a `put`. It stopped with `Type parameter 'T' is declared as 'out' but occurs in 'in' position in type 'T (of class OutCrate<out T>)'.` Line 2, `val strict: Crate<Fruit> = apples`, also stopped: the projections are on the two functions, not on the class.

Three more lines have a projection or a variance word in the wrong place:

| You write | The answer of Kotlin 2.4.21 |
|---|---|
| `fruit: List<out Fruit>` | a warning: `Projection is redundant` |
| `fruit: List<in Fruit>` | an error: `Projection conflicts with variance of the corresponding type parameter of 'List<in Fruit>'.` |
| `fun <out T> onFunction(t: T)` | an error: `Variance annotations are only allowed for type parameters of classes and interfaces.` |

The last message has a reason. Variance says when one type passes as a different type. A function is not a type with a `T` of its own, so write the `out` on the type of a parameter.

Java has no declaration-site variance. Each Java class is as invariant as `Crate`, and each method writes its own wildcard.

Next action: do the box below, and write "warning" or "error" for lines 3 to 5 first."""

def fig5(wide):
    label = ("A table of three kinds of type. Each member gives T, such as List: write out on the declaration. Each member takes T, such as Bin: write in on the declaration. "
             "The type gives and takes T, such as Crate and MutableList: no word on the declaration, and a projection at each use.")
    rows = [("Each member gives T", "List, Dispenser", "out on the declaration", "mint"), ("Each member takes T", "Comparable, Bin", "in on the declaration", "butter"),
            ("It gives and takes T", "MutableList, Array, Crate", "a projection at the use", "acc")]
    if wide:
        s = Svg(700, 156, label)
        for i, (a, ex, b, hue) in enumerate(rows):
            y = 4 + i * 50
            s.card(10, y, 300, 44, a, "stone", sub=ex).card(430, y, 260, 44, b, hue)
            s.line(318, y + 22, 422, y + 22, "ln", head=True)
        return s.svg()
    s = Svg(340, 306, label)
    for i, (a, ex, b, hue) in enumerate(rows):
        y = 2 + i * 102
        s.card(10, y, 320, 42, a, "stone", sub=ex).card(10, y + 58, 320, 28, b, hue)
        s.line(170, y + 43, 170, y + 56, "ln", head=True)
    return s.svg()
FIG4 = figure("A type that gives and takes `T` gets its variance at each use",
              "Three kinds of type, with examples from the shop and the standard library, and the place of the word.",
              fig5(True), fig5(False),
              "From `ChooseDemo` on the test Mac: `out` on a class with a `put` stopped the build, and `Crate<out Fruit>` compiled.")

# ------------------------------------------------------------------ worked example
B = f"{P}/UnpackDemo.kt"
BJ = f"{J}/UnpackDemoJava.java"
W_K0 = cut(B, "fun unpackPlain", "return grams") + "\n}"
W_J0 = cut(BJ, "static int unpackPlain", "return grams;") + "\n}"
W_K1 = cut(B, "fun unpack(", "return grams") + "\n}"
W_J1 = cut(BJ, "static int unpack(", "return grams;") + "\n}"
W_K2 = cut(B, "println(\"unpacked", "println(\"floor")
W_J2 = cut(BJ, "System.out.println(\"unpacked", "System.out.println(\"floor")

# ------------------------------------------------------------------ compare, drill
C_K = cut(f"{P}/ReadViewDemo.kt", "/** A read-only List", "fun totalGramsOfList") + "\n\n" + K_READ
C_J = J_READ

# ------------------------------------------------------------------ the record
MSG = "From Kotlin 2.4.21 and OpenJDK 25.0.5 on the test Mac. Another version can print other words."
L = {
 "id": "gen-06",
 "format": 2,
 "title": "Use-site variance and type projections",
 "minutes": 60,
 "goal": "By the end, you can add `out` or `in` to one use of an invariant type such as `MutableList` or `Array`. You can say which calls each view allows, translate it to a Java wildcard, and choose between the declaration and the use.",
 "before": [
  {"id": "gen-04", "idea": "A type that only gives values of `T` out has `out T` on its declaration."},
  {"id": "gen-05", "idea": "A type that only takes values of `T` in has `in T` on its declaration, and Java writes `? super T`."}
 ],
 "warmup": {
  "q": "`fun totalGrams(crate: MutableList<Fruit>): Int` only reads the list. You call it with `apples: MutableList<Apple>`. What happens?",
  "options": ["It compiles: an `Apple` is a `Fruit`, so a crate of apples is a crate of fruit", "It does not compile, and the only fix is a copy into a new `MutableList<Fruit>`", "It does not compile, and `MutableList<out Fruit>` in the signature fixes it", "It compiles, and fails at run time at the first read"],
  "answer": 2,
  "why": "`MutableList` gives and takes values, so it is invariant. In `ReadViewDemo`, `val strict: MutableList<Fruit> = apples` stopped the build. But the function only reads. With the parameter `MutableList<out Fruit>`, the demo weighed a crate of apples and a crate of lemons: `apples: 330 g, lemons: 120 g`."
 },
 "sections": [
  {"h": "A projection gives one use of an invariant type its own variance", "body": S0, "figure": FIG0,
   "refs": [{"title": "Generics: type projections (Kotlin documentation)", "url": "https://kotlinlang.org/docs/generics.html#type-projections", "kind": "docs"}],
   "try": {"title": "Copy the apples into the shop window", "minutes": 4,
    "steps": ["Run the command of the box from the `labs` folder, and read the line.",
              "Remove the slashes of wrong line 1, and run. Then put them back.",
              "Do the same with wrong lines 2 and 3, one at a time.",
              "Run the Java twin, and compare its second line with the message of wrong line 3."],
    "code": demo("ArrayCopyDemo"),
    "expect": """Kotlin prints `window: Gala, Fuji`. Wrong line 1 gives `Argument type mismatch: actual type is 'Array<Apple>', but 'Array<Fruit>' was expected.` Wrong line 2 gives `Receiver type 'Array<out Fruit>' contains out projection which prohibits the use of 'fun set(index: Int, value: T): Unit'.` Wrong line 3 gives `actual type is 'Array<Lemon>', but 'Array<Fruit>' was expected.`

The Java twin prints `window: [Gala, Fuji]`, and then `ArrayStoreException: workbench.generics.l06.demo.Apple`. """ + MSG}},
  {"h": "An out-projection only lets values out", "body": S1, "figure": FIG1,
   "try": {"title": "Weigh two crates, and try to add an apple", "minutes": 4,
    "steps": ["Run the command of the box, and read the three lines.",
              "Remove the slashes of wrong line 1, and run. Then put them back.",
              "Do the same with wrong lines 2 and 3, one at a time.",
              "Remove the slashes of line 4, and find the line that starts with `w:` in the output."],
    "code": demo("ReadViewDemo"),
    "expect": """The demo prints `apples: 330 g, lemons: 120 g`, `after removeAt through the view: [Fuji]` and `after clear through the view: []`. Wrong line 1 gives `... contains out projection which prohibits the use of 'fun add(element: E): Boolean'.` Wrong line 2 gives `expected 'Apple', actual 'CapturedType(out Fruit)'.` Wrong line 3 gives `expected 'MutableList<Fruit>', actual 'MutableList<Apple>'.` Line 4 gives the warning `Projection is redundant`.

The wrong lines of the Java twin give `Apple cannot be converted to CAP#1`, `CAP#1 cannot be converted to Apple` and `List<Apple> cannot be converted to List<Fruit>`. """ + MSG}},
  {"h": "An in-projection only lets values in", "body": S2, "figure": FIG2,
   "try": {"title": "Fill three crates with one function", "minutes": 4,
    "steps": ["Run the command of the box, and read the four lines.",
              "Remove the slashes of wrong line 1, and run. Then put them back.",
              "Do the same with wrong line 2.",
              "Change `in Apple` to `Apple` in `restock`, and run. Count the calls that stop. Then put the `in` back."],
    "code": demo("WriteViewDemo"),
    "expect": """The demo prints `first is Fuji`, `first is Eureka`, `first is a paper bag`, and then `apples = [Fuji, Gala], fruit = [Eureka, Gala, Gala], anything = [a paper bag, Gala, Gala]`. Wrong line 1 gives `expected 'Apple', actual 'CapturedType(in Apple)'.` Wrong line 2 gives `actual type is 'MutableList<Lemon>', but 'MutableList<in Apple>' was expected.` With the plain `MutableList<Apple>`, two calls stop: `restock(fruit, 2)` and `restock(anything, 2)`.

The wrong lines of the Java twin give `CAP#1 cannot be converted to Apple` and `List<Lemon> cannot be converted to List<? super Apple>`. """ + MSG}},
  {"h": "`out` is `? extends`, and `in` is `? super`", "body": S3, "figure": FIG3,
   "refs": [{"title": "Calling Java from Kotlin: Java generics in Kotlin (Kotlin documentation)", "url": "https://kotlinlang.org/docs/java-interop.html#java-generics-in-kotlin", "kind": "docs"},
            {"title": "java.util.Collections, with copy and fill (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/Collections.html", "kind": "docs"}],
   "try": {"title": "Call the JDK from Kotlin, and Kotlin from Java", "minutes": 4,
    "steps": ["Run the command of the box, and read the two lines.",
              "Remove the slashes of wrong line 1, run, and find `out` in the message. Then put them back.",
              "Do the same with wrong line 2, and find `in`.",
              "Run the Java twin, and do the same with its wrong line."],
    "code": demo("MappingDemo"),
    "expect": """The demo prints `after copy: [Gala, Fuji, Eureka]` and `after fill: [Fuji, Fuji, Fuji]`. Wrong line 1 gives `actual type is 'List<String>', but '(Mutable)List<out Apple!>!' was expected.` Wrong line 2 gives `actual type is 'MutableList<Lemon>', but 'MutableList<in Apple!>!' was expected.`

The Java twin prints `totalGrams from Java: 330`, `first is Eureka` and `fruit = [Eureka, Gala]`. Its wrong line gives `ArrayList<Lemon> cannot be converted to List<? super Apple>`. """ + MSG}},
  {"h": "Declare the variance one time, or project at each use", "body": S4, "figure": FIG4,
   "try": {"title": "Find the wrong places for out and in", "minutes": 4,
    "steps": ["Run the command of the box, and read the line.",
              "Remove the slashes of line 1, run, and read the position in the message. Then put them back.",
              "Do the same with line 2.",
              "Do lines 3 to 5, one at a time, and compare with your guess."],
    "code": demo("ChooseDemo"),
    "expect": """The demo prints `Gala Fuji`. Line 1 gives `declared as 'out' but occurs in 'in' position`. Line 2 gives `expected 'Crate<Fruit>', actual 'Crate<Apple>'.` Line 3 gives the warning `Projection is redundant`. Line 4 gives `Projection conflicts with variance of the corresponding type parameter of 'List<in Fruit>'. Remove the projection or replace it with '*'.` Line 5 gives `Variance annotations are only allowed for type parameters of classes and interfaces.`

The Java twin prints the same line. Its wrong line gives `Crate<Apple> cannot be converted to Crate<Fruit>`. """ + MSG}}
 ],
 "analogy": "Picture a busy crate in the storeroom. Helpers take apples out and put apples in. For one job, the clerk at the door tells a helper: \"Take only.\" A second helper hears: \"Put only.\" The crate does not change.\n\nThe crate is an invariant type, such as `MutableList`. A helper is a function. The instruction is the `out` or the `in` on the parameter of that function.\n\nThe picture breaks in one place. A helper who hears \"take only\" does not empty the crate on the floor. A view with `out` allows it: in `ReadViewDemo`, `view.clear()` compiled, and the list was empty after it.",
 "in_your_world": "Look at each parameter of type `MutableList<X>`, `Array<X>` or Java `List<X>`. Does the function only read it? Then the plain type refuses each caller with a list of a subtype. `MutableList<out X>`, a read-only `List<X>`, or Java `List<? extends X>` accepts them. The same question applies to your own types with a `get` and a `put`: a cache, a store, a channel with two ends. Keep such a type invariant, and write the projection in the function that uses one side.",
 "mistake": "The usual mistake is to read `MutableList<out Fruit>` as a read-only list. It is not. The `out` closes each call that puts a `T` in, and a call with no `T` in its parameters stays open. In `ReadViewDemo`, `view.removeAt(0)` and `view.clear()` changed the crate of the caller. If your function must not change the list, take the read-only type `List<Fruit>`: it has no `removeAt` and no `clear`.",
 "compare": {
  "title": "A function that only reads a list of fruit",
  "java": {"title": "ReadViewDemoJava.java", "src": C_J},
  "kotlin": {"title": "ReadViewDemo.kt", "src": C_K},
  "note": """For a mutable list, the two languages say the same thing: `MutableList<out Fruit>` is `List<? extends Fruit>` in the class file, as `javap` shows.

The difference is the read-only list. The `List` of Kotlin has `out` on its declaration, so `List<Fruit>` accepts a `List<Apple>`, and an extra `out` gives a warning. Java has one list type and no variance on a declaration, so a Java method needs `? extends` for the same callers. `javap` printed `totalGramsOfList(List<? extends Fruit>)` for the Kotlin function: Kotlin writes the wildcard for you."""
 },
 "worked": {
  "title": "Unpack the delivery onto the shop floor",
  "steps": [
   {"say": "A delivery comes in a crate of apples. A helper puts each apple on the shop floor, adds the weights, and empties the crate. The floor is a `MutableList<Fruit>`, because it also has lemons. The first draft has plain types. The call `unpackPlain(delivery, floor)` stopped with `actual type is 'MutableList<Fruit>', but 'MutableList<Apple>' was expected.`",
    "code": W_K0, "lang": "kotlin", "alt_code": W_J0, "alt_lang": "java"},
   {"say": "Name the role of each parameter. `delivery` gives apples, so it gets `out`. `floor` takes apples, so it gets `in`. `delivery.clear()` still compiles, because `clear` takes no `T`.",
    "code": W_K1, "lang": "kotlin", "alt_code": W_J1, "alt_lang": "java"},
   {"say": "Call it. `UnpackDemo` printed `unpacked 330 g`, and then `floor = [Eureka, Gala, Fuji], delivery = []`. The Java twin printed the same two lines. If a later version reads from `floor`, each read gives an `Any?`. Then the function reads and writes, and the plain type is correct again.",
    "code": W_K2, "lang": "kotlin", "alt_code": W_J2, "alt_lang": "java"}
  ]
 },
 "lab": {
  "title": "Project MutableList at the use, then do it in Java",
  "minutes": 15,
  "files": [f"{lab}/main/kotlin/workbench/generics/l06/Projections.kt", f"{lab}/main/java/workbench/generics/l06/Transfers.java"],
  "run": "./gradlew :generics:test --tests 'workbench.generics.l06.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, all seven failed. One failure says `expected: \"List<? super T>\"` and `but was: \"List<T>\"`.",
   "In `Projections.kt`, add a projection to each parameter of `copyInto`, and write the loop. Then do the same for `fillWith`.",
   "Write `sumAll`. Then change its parameter to `List<out Number>`, run, and find the warning. Put `List<Number>` back.",
   "In `Transfers.java`, add a wildcard to each parameter of `drainTo`. Then take items from the queue until it is empty.",
   "Run the tests again, until all seven pass."
  ],
  "hints": [
   "`for (x in from) to.add(x)` compiles: a read from `MutableList<out T>` gives a `T`, and a `MutableList<in T>` takes a `T`.",
   "`sumAll` accepts a `List<Int>` with no projection, because the declaration of `List` has `out`.",
   "`Queue.poll()` returns `null` when the queue is empty, so a `for` loop can stop at `item != null`."
  ],
  "done_when": "All seven tests in `ProjectionsTest` pass."
 },
 "drill": {
  "title": "Write copyInto and its Java signature",
  "minutes": 4,
  "prompt": "Close this page. Write `copyInto(from, to)` for two `MutableList` parameters in Kotlin. A `MutableList<Apple>` must go into a `MutableList<Fruit>`. Return the number of items. Write `fillWith(target, value, count)` too. Then write the two methods in Java.",
  "answer": {"lang": "kotlin", "src": "fun <T> copyInto(from: MutableList<out T>, to: MutableList<in T>): Int {\n    for (x in from) to.add(x)\n    return from.size\n}\n\nfun <T> fillWith(target: MutableList<in T>, value: T, count: Int) {\n    repeat(count) { target.add(value) }\n}",
   "alt": {"lang": "java", "title": "The Java form", "src": "static <T> int copyInto(List<? extends T> from, List<? super T> to) {\n    for (T x : from) to.add(x);\n    return from.size();\n}\n\nstatic <T> void fillWith(List<? super T> target, T value, int count) {\n    for (int i = 0; i < count; i++) target.add(value);\n}"}}
 },
 "recap": [
  "A type that gives and takes `T`, such as `MutableList` or `Array`, is invariant. A type projection puts `out` or `in` on one use of it.",
  "Through `MutableList<out Fruit>`, a read gives a `Fruit`, and `add` is closed. `clear` and `removeAt` stay open.",
  "Through `MutableList<in Apple>`, an `Apple` goes in, and a read gives only an `Any?`.",
  "`out` is `? extends` in Java, and `in` is `? super`. An array has no wildcard in Java, so the JVM checks each store.",
  "Declare the variance on the type when each member uses one side. Project at the use when the type gives and takes."
 ],
 "quiz": [
  {"q": "In `fun weigh(crate: MutableList<out Fruit>)`, which line does not compile?",
   "options": ["`crate.clear()`", "`crate.removeAt(0)`", "`val f: Fruit = crate[0]`", "`crate.add(Apple(\"Gala\", 180))`"],
   "answer": 3,
   "why": "`add` puts a `T` in, and the crate can be a crate of lemons. `clear` and `removeAt` take no `T`, so the view allows them, and they changed the list in `ReadViewDemo`."},
  {"q": "In `fun restock(crate: MutableList<in Apple>)`, what is the type of `crate[0]`?",
   "options": ["`Apple`, because you put apples in", "`Any?`, or `Object` in Java", "`Fruit`, the nearest supertype of `Apple`", "No type: a read does not compile"],
   "answer": 1,
   "why": "The crate can be a list of `Apple`, of `Fruit` or of `Any`. In `WriteViewDemo`, the first element was an apple, a lemon and a paper bag. `val firstApple: Apple = crate[0]` gave `actual 'CapturedType(in Apple)'`."},
  {"q": "You own `interface Cache<V> { fun get(key: String): V?; fun put(key: String, value: V) }`. A report only calls `get`, and must accept a `Cache<Apple>` for its fruit. What is the correct change?",
   "options": ["Give the parameter of the report the type `Cache<out Fruit>`", "Declare `interface Cache<out V>`, so that each caller gets it", "Give the parameter of the report the type `Cache<in Fruit>`", "Cast the cache of the caller to `Cache<Fruit>`"],
   "answer": 0,
   "why": "`Cache` takes a `V` in `put`, so `out V` on the declaration stops the build, as line 1 of `ChooseDemo` did. The report uses one side only, so the `out` goes on its parameter."},
  {"q": "A Java method has the parameter `List<? super Apple> dest`. You call it from Kotlin with a wrong type. Which type does the message of the compiler name?",
   "options": ["`List<*>`", "`(Mutable)List<out Apple!>!`", "`MutableList<in Apple!>!`", "`MutableList<Apple>`"],
   "answer": 2,
   "why": "`? super` is `in`, and the `!` marks a type from Java. `MappingDemo` printed this type for `dest` of `Collections.copy`, and the type with `out` for `src`."},
  {"q": "`fun <T> highest(items: List<T>, order: Comparator<in T>): T` has an `in` on the comparator and no word on the list. Why?",
   "options": ["The last parameter of a generic function always gets an `in`", "`List` has `out` on its declaration, and `Comparator` is a Java interface with no variance", "A list is never generic at the use", "`Comparator` has `out` on its declaration, and `in` turns it around"],
   "answer": 1,
   "why": "The `out` of `List` is on the Kotlin declaration, so the plain type is sufficient. `Comparator` is `java.util.Comparator`, so the use needs its own word: a projection.",
   "from": "gen-05"}
 ],
 "flashcards": [
  {"front": "What is a type projection?", "back": "An `out` or an `in` on one use of a type, such as `MutableList<out Fruit>`. The declaration of the type does not change."},
  {"front": "What does a read give through `MutableList<out Fruit>`? And `add`?", "back": "A read gives a `Fruit`. `add` is closed: the list can be a `MutableList<Lemon>`."},
  {"front": "What does a read give through `MutableList<in Apple>`?", "back": "An `Any?`. The list can be a list of `Apple`, of `Fruit` or of `Any`."},
  {"front": "Does `clear()` compile through `MutableList<out Fruit>`?", "back": "Yes. `clear` takes no `T`. A projection limits the types that go in, and not the changes."},
  {"front": "How does Kotlin show `List<? extends Apple>` from Java?", "back": "As `(Mutable)List<out Apple!>!`."},
  {"front": "Declaration or use: where does the variance go?", "back": "On the declaration when each member uses one side. At the use when the type gives and takes."},
  {"front": "What does `fruit: List<in Fruit>` give?", "back": "An error: the projection conflicts with the `out` on the declaration of `List`. `List<out Fruit>` gives a warning."}
 ],
 "terms": [
  {"term": "Type projection", "plain": "`out` or `in` on one use of a type: a view with one side closed."},
  {"term": "Use-site variance", "plain": "Variance at the use of a type: a projection in Kotlin, a wildcard in Java."},
  {"term": "Declaration-site variance", "plain": "Variance on the class or the interface, such as `interface List<out E>`. Each use gets it."},
  {"term": "Out-projection", "plain": "`C<out T>`: values of `T` come out, and no `T` goes in."},
  {"term": "In-projection", "plain": "`C<in T>`: values of `T` go in, and a read gives an `Any?`."},
  {"term": "Captured type", "plain": "The name of the compiler for the one unknown type behind a projection or a wildcard: `CAP#1`, `CapturedType(out Fruit)`."},
  {"term": "Platform type", "plain": "A type from Java, such as `Apple!`. Kotlin does not know if `null` is possible."}
 ],
 "explain_back": {
  "prompt": "A person on your team has a `MutableList<Apple>`, and `totalGrams(crate: MutableList<Fruit>)` refuses it. They ask: \"Why is MutableList not covariant, as List is?\" Explain it, and say what to write.",
  "answer": "`MutableList` has `get`, which gives an element, and `add`, which takes one. If a list of apples passes as a list of fruit, a function can add a lemon to the crate of apples. So the type stays invariant. But `totalGrams` only reads. Write that on its parameter: `MutableList<out Fruit>`. Then each crate of a subtype of `Fruit` passes, a read gives a `Fruit`, and `add` is closed. If the function also removes nothing, the read-only `List<Fruit>` is simpler, because its declaration has `out` already. In Java, the parameter is `List<? extends Fruit>`."
 },
 "deeper": {
  "minutes": 8,
  "body": """A compiler gives the unknown type behind a projection a name: a captured type. A generic function can use that name. `CaptureDemo` has `fun <T> swap(list: MutableList<T>, i: Int, j: Int)`, and calls it with a `view: MutableList<out Fruit>`. It compiled, and printed `after swap: [Fuji, Gala]`. In `swap`, the name of the unknown type is `T`, so a value from the list can go back into the same list.

Kotlin 2.4.21 accepts one more line: `view[0] = view[1]`. The value is from the same list, so its captured type fits. The demo printed `after view[0] = view[1]: [Gala, Gala]`. In Java, `view.set(0, view.get(1))` stopped with `Fruit cannot be converted to CAP#1`. A new value is closed in the two languages: `view[0] = Apple("Gala", 180)` stopped the build.

The JDK has the same problem in `Collections.swap(List<?> list, int i, int j)`. Its source assigns the list to a raw `List`, and a comment there says that a capture needs a second, private method. Not run on the test Mac. Source: `Collections.java` in the `src.zip` of OpenJDK 25.0.5.

An array from Java brings the covariance of Java back. Kotlin reads a Java parameter `Object[]` as `Array<(out) Any!>!`: wrong line 2 of `CaptureDemo` printed that type. So an `Array<String>` passes. `java.util.Arrays.fill(names, 42)` compiled in Kotlin, and the demo printed `ArrayStoreException: java.lang.Integer`.

`javap` shows one more difference. `Array<in Fruit>` became `Object[]` in the class file, because each supertype of `Fruit` is possible."""
 },
 "sources": [
  {"title": "Generics: type projections (Kotlin documentation)", "url": "https://kotlinlang.org/docs/generics.html#type-projections"},
  {"title": "Calling Java from Kotlin: Java generics and Java arrays (Kotlin documentation)", "url": "https://kotlinlang.org/docs/java-interop.html#java-generics-in-kotlin"},
  {"title": "Calling Kotlin from Java: variant generics (Kotlin documentation)", "url": "https://kotlinlang.org/docs/java-to-kotlin-interop.html#variant-generics"},
  {"title": "java.util.Collections (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/Collections.html"}
 ]
}
out = ROOT / "content/lessons/gen-06.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
