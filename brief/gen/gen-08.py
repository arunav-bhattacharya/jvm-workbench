"""Lesson gen-08, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/gen-08.py

Each output and each compiler message in this lesson comes from a run or a compile of a lab demo on the test Mac
(Apple M2 Max, 12 cores, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21, Gradle with --offline). The runs are listed in
brief/retrofit/gen-08.md. A line that says "Not run on the test Mac" gives a fact that was read in a source.
"""
import json, pathlib, sys, textwrap
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, compare, figure, flow

lab = "labs/generics/src"
P = "kotlin/workbench/generics/l08/demo"
J = "java/workbench/generics/l08/demo"
read = lambda p: (ROOT / p).read_text()
run = lambda cls: f"./gradlew :generics:demo -Pmain=workbench.generics.l08.demo.{cls}"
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
K_ER = cut(f"{P}/ErasureDemo.kt", "// 1. Two types", "val first: String")
J_ER = cut(f"{J}/ErasureDemoJava.java", "// 1. Two types", "String first")
K_ER = K_ER.replace("\ntry {\n    val first", "\nval first")
J_ER = J_ER.replace("\ntry {\n    String first", "\nString first")

S0 = """Do not expect a type argument at run time. The compiler checks `List<Apple>` in your code, and then writes a plain `List` into the class file. That is type erasure.

Picture the door of the storeroom. Each box comes with a label: "Box of apples". The clerk reads the label, checks what goes into the box, and takes the label off. On the shelf, a box of apples and a box of lemons look the same.

`ErasureDemo` shows it in three steps. The read in step 3 is in a `try` block in the file:

""" + pair(K_ER, J_ER) + """

On the test Mac (Apple M2 Max, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21), the demo printed:

```text
same class: true (java.util.ArrayList)
the cast passed, size = 2
ClassCastException at the read: class java.lang.Integer cannot be cast to class java.lang.String
```

Step 2 is the dangerous one. The cast to `List<String>` passes with a list of numbers, because it checks only the class. The compiler gives a warning for it: `Unchecked cast of 'Any' to 'List<String>'.` The list says "names" now, and holds numbers. That state is heap pollution.

Why does step 3 fail? Look at the class file with `javap -c`, the JDK tool that prints its instructions. For the read of `names[0]`, it printed a call of `List.get`, which returns an `Object`, and then `checkcast class java/lang/String`. The compiler put that cast in. It throws at the first read, and that line can be far from the cast in step 2.

Three lines do not compile, because each one needs the label:

| You write | The answer of Kotlin 2.4.21 |
|---|---|
| `x is List<String>` | `Cannot check for instance of erased type 'List<String>'.` |
| `x is T` | `Cannot check for instance of erased type 'T (of fun <T> isErased)'.` |
| `T()` | `Type parameter 'T' is not an expression.` |

Java gives `Object cannot be safely cast to List<String>`, `Object cannot be safely cast to T` and `unexpected type`.

Next action: run the box below, and say which step throws before you look."""

L0 = ("A flow with four stages. Your code has a List of String. The compiler checks the type argument and erases it. The class file has a plain List. "
      "At the read, a cast to String takes the place of the type argument.")
T0 = [("List<String>", "your code", "sky"), ("erases <String>", "the compiler", "acc"), ("List", "the class file", "lilac"), ("cast to String", "at the read", "mint")]
FIG0 = figure("The compiler erases the type argument, and a cast at the read takes its place",
              "The way of `List<String>` from your code to the run. The compiler checks the code first, and then it erases.",
              flow(L0, T0), flow(L0, T0, wide=False),
              "From `ErasureDemo` on the test Mac: `javap -c` printed the cast as `checkcast class java/lang/String`. An `ArrayList<String>` and an `ArrayList<Int>` have the same class, `java.util.ArrayList`.")

# ------------------------------------------------------------------ part 2
K_RE = cut(f"{P}/ReifiedDemo.kt", "/** inline copies the body", "inline fun <reified T : Any> nameOf") + "\n\n" + cut(f"{P}/ReifiedDemo.kt", "println(\"apples:", "println(\"lemons:")
J_RE = cut(f"{J}/ReifiedDemoJava.java", "static boolean isA", "static String nameOf") + "\n\n" + cut(f"{J}/ReifiedDemoJava.java", "System.out.println(\"apples:", "System.out.println(\"lemons:")

S1 = """Make a function `inline` and its type parameter `reified` when the function needs the class of `T`.

Picture a second clerk at the door. This clerk knows that the label comes off. So the clerk copies the label onto a note first, and pins the note to the job: "this job: apples". Each person on the job can read the note.

Kotlin does that with two words:

1. `inline` copies the body of the function to each place that calls it. At that place, the type argument is in the code: `isA<Apple>()`.
2. `reified` puts the class of the call in the place of `T` in that copy.

`ReifiedDemo` sorts a delivery of two apples, a lemon, a paper bag and a `null`:

""" + pair(K_RE, J_RE) + """

On the test Mac, the demo printed:

```text
Gala isA<Apple>() = true, the bag isA<Apple>() = false
apples: [Gala, Fuji]
lemons: [Eureka]
nameOf<Lemon>() = Lemon
```

Is the class there in the class file? `javap -c` shows the copy. In `main`, there is no call of `isA`. At that place, the instruction is `instanceof class workbench/generics/l08/demo/Apple`.

In a function with a reified `T`, these forms check the real class: `x is T`, `x as T` and `x as? T`. `T::class` gives you the class. `filterIsInstance<T>()` of the standard library has a reified `T` too.

Is `inline` alone sufficient? No. Wrong line 1 has `inline` and no `reified`, and stopped with:

```text
e: .../ReifiedDemo.kt:27:55 Cannot check for instance of erased type 'T (of fun <T> Any?.isOnlyInline)'.
```

`reified` alone does not compile either. Without `inline`, there is one body for all callers, and no place for the class. Wrong line 2 gave `Only type parameters of inline functions can be reified.`

Java has no such word. The caller gives the `Class` object, and the method calls `isInstance` on it.

Next action: run the box below, and predict which items `filterIsInstance` leaves out."""

def bodies(copied):
    """Two calls with two type arguments, and the body or the bodies that they run."""
    def draw(s, x, y):
        s.card(x, y, 148, 34, "a call, <Apple>", "sky").card(x + 172, y, 148, 34, "a call, <Lemon>", "sky")
        if copied:
            s.line(x + 74, y + 40, x + 74, y + 68, "ln", True).line(x + 246, y + 40, x + 246, y + 68, "ln", True)
            s.card(x, y + 74, 148, 50, "its own copy", "acc", sub="instanceof Apple").card(x + 172, y + 74, 148, 50, "its own copy", "mint", sub="instanceof Lemon")
        else:
            s.line(x + 84, y + 40, x + 122, y + 68, "ln", True).line(x + 236, y + 40, x + 198, y + 68, "ln", True)
            s.card(x + 76, y + 74, 168, 50, "one body: x is T", "bad", sub="T is erased: error")
    return draw
L1 = ("A comparison of two kinds of function with two calls, one with Apple and one with Lemon. An ordinary function has one body for the two calls, T is erased there, and x is T is an error. "
      "A function with inline and reified has a copy of the body at each call: instanceof Apple in the first, and instanceof Lemon in the second.")
V1 = [("an ordinary function", bodies(False)), ("inline and reified", bodies(True))]
FIG1 = figure("Each call of an inline function with a reified `T` gets its own copy, with its own class",
              "Two calls with two type arguments. An arrow goes from a call to the body that it uses.",
              compare(L1, 126, *V1), compare(L1, 126, *V1, wide=False),
              "From `javap -c` on `ReifiedDemoKt` on the test Mac, with Kotlin 2.4.21. `filterIsInstance<Lemon>()` gave `instanceof Lemon`.")

# ------------------------------------------------------------------ part 3
K_FW = cut(f"{P}/ForwardDemo.kt", "// Way 1", "fun <T : Any> countOf")
J_FW = cut(f"{J}/ForwardDemoJava.java", "static <T> long countOf", "return items.stream()") + "\n}"

S2 = """Call a reified function with a type that the caller knows. A function with an ordinary `T` does not know it.

Look at wrong line 1 of `ForwardDemo`: `fun <T> countPlain(items: List<*>): Int = items.count { it.isA<T>() }`. It stopped with:

```text
e: .../ForwardDemo.kt:19:64 Cannot use 'T' as reified type parameter. Use a class instead.
```

The clerk of `countPlain` took the label off already, so there is nothing to copy onto the note. Two ways compile:

""" + pair(K_FW, J_FW) + """

On the test Mac, the demo printed:

```text
countOf<Apple>(delivery) = 2
countOf(delivery, Lemon::class.java) = 1
```

Choose between the two ways:

- Way 1 goes up through all the callers. Each one is `inline` with a `reified T`, until a caller writes a real class.
- Way 2 stops the chain. The function is ordinary, and one argument carries the class.

Two more rules come from the copy:

1. `Nothing` has no values and no class to check. Wrong line 2 gave `Cannot use 'Nothing' as reified type parameter.`
2. A public inline function goes into the code of other modules, so it can use only public members. Wrong line 3 uses a private list, and gave `Public-API inline function cannot access non-public-API property.`

In Java, each method in the chain takes a `Class<T>` and gives it on. `T.class` in a generic method stopped with `cannot select from a type variable`.

Next action: run the box below, and predict which of the three wrong lines is about the label."""

def fig3(wide):
    label = ("A table of three callers of the reified function isA. An ordinary function with T: an error, T is erased in the caller. "
             "An inline function with a reified T: it compiles, and the class comes from its own caller. An ordinary function with a parameter of type Class of T: it compiles, and the argument has the class.")
    rows = [("fun <T> countPlain", "T is erased here", "error", "acc"), ("inline fun <reified T> countOf", "the class comes from its caller", "2 apples", "mint"),
            ("fun <T> countOf(type: Class<T>)", "the argument has the class", "1 lemon", "mint")]
    if wide:
        s = Svg(700, 156, label)
        for i, (a, why, r, hue) in enumerate(rows):
            y = 4 + i * 50
            s.card(6, y, 330, 44, a, "stone", sub=why).card(500, y, 190, 44, r, hue)
            s.line(344, y + 22, 492, y + 22, "ln", head=True)
        return s.svg()
    s = Svg(340, 306, label)
    for i, (a, why, r, hue) in enumerate(rows):
        y = 2 + i * 102
        s.card(6, y, 328, 42, a, "stone", sub=why).card(90, y + 58, 160, 28, r, hue)
        s.line(170, y + 43, 170, y + 56, "ln", head=True)
    return s.svg()
FIG2 = figure("A caller with an ordinary `T` has no class to give to a reified function",
              "Three functions that count the items of one class, and the result of each one.",
              fig3(True), fig3(False),
              "From `ForwardDemo` on the test Mac, with Kotlin 2.4.21: two runs, and one compile with an error.")

# ------------------------------------------------------------------ part 4
K_TOK = cut(f"{P}/ClassTokenDemo.kt", "/** The core takes", "inline fun <reified T : Any> defaultOf")
J_TOK = cut(f"{J}/ClassTokenDemoJava.java", "Apple apple =", "String blank =")

S3 = """Give Java callers a function with a `Class<T>` parameter, and make the reified function a short wrapper around it.

A `Class<T>` argument is a class token: an object that does the work that the erased `T` cannot do. `type.isInstance(x)` is the check, and `type.cast(x)` is a cast that checks.

`ClassTokenDemo` gives the standard item of the shop for a class. The core takes the token, and the wrapper has one line. The Java twin calls the same Kotlin core:

""" + pair(K_TOK, J_TOK) + """

On the test Mac, the first line of each demo started with `apple = Gala, lemon = Eureka, blank = ''`.

Java cannot call the wrapper. Wrong line 1 of the Java twin, `ClassTokenDemoKt.<Apple>defaultOf()`, stopped with:

```text
error: method defaultOf in class ClassTokenDemoKt cannot be applied to given types;
  required: Class<T>
  found:    no arguments
```

Why does `javac` not see it? `javap -v` shows the wrapper in the class file with the flag `ACC_SYNTHETIC`. That flag marks a method that the compiler made, and `javac` does not offer it to your code. It sees only the core. For `labelOf`, a reified function with no core, Java gave `cannot find symbol`.

The wrapper is good for Kotlin callers: `val apple: Apple = defaultOf()` takes `T` from the type of the variable.

One trap: `Int` has two class objects. The demo printed:

```text
Int::class.java = int, javaObjectType = class java.lang.Integer
IllegalArgumentException: no default for Integer
```

The table has the key `Int::class.java`, which is `int`. For a reified `T` of `Int`, `T::class.java` is `Integer`, so the table finds nothing. With the key `Int::class.javaObjectType`, the demo printed `defaultOf<Int>() = 0`.

Next action: run the box below, and then repair the key of the table."""

def fig4(wide):
    label = ("Two callers and two functions. A Kotlin caller uses the wrapper, defaultOf with a reified T. The wrapper calls the core, defaultOf with a parameter of type Class of T. "
             "A Java caller calls the core directly. The wrapper is synthetic, so Java does not see it.")
    if wide:
        s = Svg(700, 136, label)
        s.card(4, 8, 184, 44, "Kotlin caller", "sky", sub="defaultOf<Lemon>()").card(4, 84, 184, 44, "Java caller", "peach", sub="defaultOf(Lemon.class)")
        s.card(270, 8, 190, 44, "The reified wrapper", "stone", sub="Java does not see it").card(530, 84, 164, 44, "The core", "acc", sub="takes a Class<T>")
        s.line(194, 30, 262, 30, "ln", head=True).line(194, 106, 522, 106, "ln", head=True).line(466, 40, 565, 78, "ln", head=True)
        return s.svg()
    s = Svg(340, 232, label)
    s.card(4, 4, 162, 44, "Kotlin caller", "sky", sub="defaultOf<Lemon>()").card(174, 4, 162, 44, "Java caller", "peach", "lbl", sub="with Lemon.class")
    s.card(4, 90, 162, 44, "Reified wrapper", "stone", sub="hidden for Java").card(90, 180, 160, 44, "The core", "acc", sub="takes a Class<T>")
    s.line(85, 52, 85, 84, "ln", head=True).line(255, 52, 225, 174, "ln", head=True).line(85, 138, 130, 174, "ln", head=True)
    return s.svg()
FIG3 = figure("The wrapper and the Java caller use one core with a `Class<T>`",
              "The two functions with the name `defaultOf` in `ClassTokenDemo.kt`, and the callers of each one.",
              fig4(True), fig4(False),
              "From `ClassTokenDemo`, its Java twin and `javap -v` on the test Mac: the wrapper has the flag `ACC_SYNTHETIC`.")

# ------------------------------------------------------------------ part 5
K_LIM = cut(f"{P}/LimitsDemo.kt", "val boxes: List<Any>", "println(\"lists of names?")
J_LIM = cut(f"{J}/LimitsDemoJava.java", "List<Object> boxes", "System.out.println(\"lists of names?")

S4 = """Use a reified `T` for the outer class only. The note has space for one word, and `List<String>` becomes `List`.

`LimitsDemo` asks for the lists of names in a list with three items:

""" + pair(K_LIM, J_LIM) + """

`filterIsInstance<List<String>>()` compiles with no warning. On the test Mac, the demo printed:

```text
lists of names? [[180, 150], [Gala]]
ClassCastException at the read: class java.lang.Integer cannot be cast to class java.lang.String
```

The list of weights is in the result. The check in the class file is for `List`, and the `String` is gone. The error comes at the read, as with an unchecked cast.

The Java twin has the same result with `List.class`. Java has no form for more: `List<String>.class` stopped with `<identifier> expected`.

A second limit is about `null`. `inline fun <reified T> klassOf(x: T) = x::class` is wrong line 1. Here, `T` can be a type such as `String?`, and `null` has no class. It stopped with:

```text
e: .../LimitsDemo.kt:27:40 Expression in class literal has nullable type 'T (of fun <T> klassOf)'. Use '!!' to make the type non-nullable.
```

In Kotlin 2.3 this was a warning. That version was not run on the test Mac. Source: the compatibility guide of Kotlin 2.4. The repair is the bound `T : Any`, as in `classOf`. A call with a `String?` then stops the build at the caller: wrong line 2 gave `actual type is 'String?', but 'Any' was expected.`

Java finds a `null` at run time. `maybe.getClass()` threw a `NullPointerException` in the Java twin.

What do you use when the full type is important, `List<Apple>` and not only `List`? You need an object that keeps the type arguments: a `KType`. The lesson on class literals and type tokens has that subject.

Next action: run the box below, and predict the first line of the output."""

ROWS4 = [("[180, 150], a list of numbers", "it is a List: it stays", "acc"), ("[\"Gala\"], a list of names", "it is a List: it stays", "mint"), ("\"Fuji\", a String", "it is no List: it goes", "stone")]
L4 = ("A table of three items and the result of filterIsInstance with List of String. A list of numbers: it is a List, so it stays. A list of names: it is a List, so it stays. A String: it is no List, so it goes.")
FIG4 = figure("`filterIsInstance<List<String>>()` keeps the list of numbers too",
              "The three items of `boxes` in `LimitsDemo`, and the result of the check for each one.",
              rows_fig(ROWS4, L4, True), rows_fig(ROWS4, L4, False),
              "From `LimitsDemo` on the test Mac: it printed `lists of names? [[180, 150], [Gala]]`.")

# ------------------------------------------------------------------ worked example
B = f"{P}/LoadDemo.kt"
BJ = f"{J}/LoadDemoJava.java"
W_K0 = cut(B, "// fun <T : Any> loadPlain", "// fun <T : Any> loadPlain")[3:]
W_J0 = cut(BJ, "// static <T> T loadPlain", "// static <T> T loadPlain")[3:]
W_K1 = cut(B, "/** Version 1", "fun <T : Any> load(text: String, type") + "\n\n" + cut(B, "println(\"load(text", "println(\"load(text")
W_J1 = cut(BJ, "static <T> T load(String", "static <T> T load(String") + "\n\n" + cut(BJ, "Apple apple =", "Apple apple =")
W_K2 = cut(B, "/** Version 2", "inline fun") + "\n\n" + cut(B, "val lemon: Lemon", "println(\"lemon")
W_J2 = "// Java uses the version with the Class object.\n" + cut(BJ, "Lemon lemon =", "Lemon lemon =")
W_K3 = cut(B, "val apples = load", "for (a: Apple")
W_J3 = cut(BJ, "List<Apple> apples", "for (Apple a")
W_K3 = W_K3.replace("\ntry {\n    for", "\nfor"); W_J3 = W_J3.replace("\ntry {\n    for", "\nfor")

# ------------------------------------------------------------------ the record
MSG = "From Kotlin 2.4.21 and OpenJDK 25.0.5 on the test Mac. Another version can print other words."
L = {
 "id": "gen-08",
 "format": 2,
 "title": "Type erasure and reified type parameters",
 "minutes": 60,
 "goal": "By the end, you can say what the compiler erases, and find the line where an unchecked cast fails. You can write an `inline` function with a `reified` type parameter, and give Java callers a version with a `Class<T>`.",
 "before": [
  {"id": "gen-07", "idea": "`is List<Int>` does not compile, so you check with `is List<*>` and then check each element."},
  {"id": "gen-02", "idea": "A bound such as `T : Any` limits the type argument, and keeps `null` out."}
 ],
 "warmup": {
  "q": "`val names = listOf(180, 150) as Any as List<String>` compiles with a warning. What does `println(names.size)` do?",
  "options": ["It throws a `ClassCastException` at the cast, before the `println`", "It prints `2`", "It prints `0`, because no element is a `String`", "Nothing: Kotlin does not allow a cast to `List<String>`"],
  "answer": 1,
  "why": "At run time, the object is a `List`, and the cast checks only that. `size` reads no element, so `ErasureDemo` printed `size = 2`. The `ClassCastException` came at the first read of a `String`."
 },
 "sections": [
  {"h": "The compiler checks a type argument, and then erases it", "body": S0, "figure": FIG0,
   "refs": [{"title": "Generics: type erasure (Kotlin documentation)", "url": "https://kotlinlang.org/docs/generics.html#type-erasure", "kind": "docs"}],
   "try": {"title": "Watch a cast pass and a read fail", "minutes": 4,
    "steps": ["Run the command of the box from the `labs` folder, and read the three lines.",
              "Remove the slashes of wrong line 1, and run. Then put them back.",
              "Do the same with wrong lines 2 and 3, one at a time.",
              "In the Java twin, do the same with its three wrong lines."],
    "code": demo("ErasureDemo"),
    "expect": """The two demos print `same class: true (java.util.ArrayList)`, `the cast passed, size = 2` and `ClassCastException at the read: class java.lang.Integer cannot be cast to class java.lang.String`. Wrong lines 1 and 2 give `Cannot check for instance of erased type`, with `List<String>` and with `T`. Wrong line 3 gives `Type parameter 'T' is not an expression.`

The wrong lines of the Java twin give `Object cannot be safely cast to List<String>`, `Object cannot be safely cast to T` and `unexpected type`. """ + MSG}},
  {"h": "`inline` copies the body, and `reified` puts the class in", "body": S1, "figure": FIG1,
   "refs": [{"title": "Inline functions: reified type parameters (Kotlin documentation)", "url": "https://kotlinlang.org/docs/inline-functions.html#reified-type-parameters", "kind": "docs"}],
   "try": {"title": "Sort a delivery with a reified T", "minutes": 4,
    "steps": ["Run the command of the box, and read the four lines.",
              "Remove the slashes of wrong line 1, and run. Then put them back.",
              "Do the same with wrong line 2.",
              "Run the Java twin, and do the same with its wrong line."],
    "code": demo("ReifiedDemo"),
    "expect": """The demo prints `Gala isA<Apple>() = true, the bag isA<Apple>() = false`, `apples: [Gala, Fuji]`, `lemons: [Eureka]` and `nameOf<Lemon>() = Lemon`. Wrong line 1 gives `Cannot check for instance of erased type 'T (of fun <T> Any?.isOnlyInline)'.` Wrong line 2 gives `Only type parameters of inline functions can be reified.`

The Java twin prints the same results with `Class` arguments. Its wrong line gives `cannot select from a type variable`. """ + MSG}},
  {"h": "A reified function needs a caller that knows the class", "body": S2, "figure": FIG2,
   "try": {"title": "Call a reified function from a generic function", "minutes": 4,
    "steps": ["Run the command of the box, and read the two lines.",
              "Remove the slashes of wrong line 1, and run. Then put them back.",
              "Do the same with wrong lines 2 and 3, one at a time.",
              "In the Java twin, remove the slashes of the wrong line, and run."],
    "code": demo("ForwardDemo"),
    "expect": """The demo prints `countOf<Apple>(delivery) = 2` and `countOf(delivery, Lemon::class.java) = 1`. Wrong line 1 gives `Cannot use 'T' as reified type parameter. Use a class instead.` Wrong line 2 gives `Cannot use 'Nothing' as reified type parameter.` Wrong line 3 gives `Public-API inline function cannot access non-public-API property.`

The wrong line of the Java twin gives `cannot select from a type variable`. """ + MSG}},
  {"h": "Java callers need a function with a `Class<T>`", "body": S3, "figure": FIG3,
   "try": {"title": "Call one function from the two languages", "minutes": 4,
    "steps": ["Run the command of the box, and read the three lines.",
              "Run the Java twin. Then remove the slashes of its wrong line 1, and run.",
              "Put the slashes back, and do the same with wrong line 2.",
              "In `ClassTokenDemo.kt`, change the key `Int::class.java` to `Int::class.javaObjectType`, and run."],
    "code": demo("ClassTokenDemo"),
    "expect": """The demo prints `apple = Gala, lemon = Eureka, blank = '', box of Lemon`, `Int::class.java = int, javaObjectType = class java.lang.Integer` and `IllegalArgumentException: no default for Integer`. With the new key, the last line is `defaultOf<Int>() = 0`.

Wrong line 1 of the Java twin gives `method defaultOf in class ClassTokenDemoKt cannot be applied to given types`. Wrong line 2 gives `cannot find symbol`. """ + MSG}},
  {"h": "A reified `T` gives the outer class only", "body": S4, "figure": FIG4,
   "refs": [{"title": "Compatibility guide for Kotlin 2.4: class literals from reified type parameters", "url": "https://kotlinlang.org/docs/compatibility-guide-24.html#report-errors-for-class-literals-from-reified-type-parameters-with-nullable-upper-bounds", "kind": "docs"}],
   "try": {"title": "Find the limit of a reified T", "minutes": 4,
    "steps": ["Run the command of the box, and read the four lines.",
              "Remove the slashes of wrong line 1, and run.",
              "Change `<reified T>` to `<reified T : Any>` in that line, and run again.",
              "Put the slashes back, and do wrong line 2."],
    "code": demo("LimitsDemo"),
    "expect": """The demo prints `lists of names? [[180, 150], [Gala]]`, `ClassCastException at the read: ...`, `classOf("Gala") = String` and `maybe = Fuji`. Wrong line 1 gives `Expression in class literal has nullable type 'T (of fun <T> klassOf)'.` With the bound, it compiles. Wrong line 2 gives two messages, and one of them is `actual type is 'String?', but 'Any' was expected.`

The Java twin prints `NullPointerException from getClass() on null` in its last line. Its wrong line gives `<identifier> expected`. """ + MSG}}
 ],
 "analogy": "Picture the clerk at the door of the storeroom. The clerk reads the label of each box, checks what goes in, and takes the label off. On the shelf, all the boxes look the same.\n\nThe label is the type argument. The clerk is the compiler, and the shelf is the running program. A second clerk copies the label onto a note before it comes off, and pins the note to the job. That is an `inline` function with a `reified` type parameter.\n\nThe picture breaks in one place: not each label comes off. In `SignatureDemo`, the declaration of a field still had its full type, `java.util.List<java.lang.String>`. Only the object has no label.",
 "in_your_world": "Search your code for `@Suppress(\"UNCHECKED_CAST\")` and Java `@SuppressWarnings(\"unchecked\")`. Each one marks a cast that checks only the class, so the error can come far from it. Does your Kotlin code call a Java library with `X::class.java` again and again? Write one reified wrapper, and each call has only a type argument. For an interface that Java code also calls, keep the version with the `Class<T>`, because Java does not see the reified one.",
 "mistake": "The usual mistake is to read a cast as a check. `value as List<String>` looks like a test of the elements, and it tests only that the value is a `List`. In `ErasureDemo`, the cast passed with two numbers in the list, and the error came at the first read.\n\n`filterIsInstance<List<String>>()` has the same problem, with no warning. To be safe, check each element: `filterIsInstance<String>()` on the inner list has a real class in its check.",
 "compare": {
  "title": "A check for a class that the caller gives",
  "java": {"title": "ReifiedDemoJava.java", "src": cut(f"{J}/ReifiedDemoJava.java", "static boolean isA", "static String nameOf")},
  "kotlin": {"title": "ReifiedDemo.kt", "src": cut(f"{P}/ReifiedDemo.kt", "/** inline copies the body", "inline fun <reified T : Any> nameOf") + "\n\n// filterIsInstance<Apple>() is in the standard library"},
  "note": """The two languages erase `T` in the same way, so each one needs a real class from the caller. In Java, the caller writes it as an argument: `isA(x, Apple.class)`. In Kotlin, the caller writes a type argument, `x.isA<Apple>()`, and the compiler puts the class into the copy of the body.

The result is the same check. The price is different. The Kotlin form works only in an `inline` function, and Java code does not see it. The Java form works in each method, and from the two languages."""
 },
 "worked": {
  "title": "Give a text reader a real type",
  "steps": [
   {"say": "The shop reads delivery notes with a text reader. As many Java libraries do, it takes a `Class` object: `read(text, type)`. The first draft hides that argument. It does not compile: one of the messages is `Cannot use 'T' as reified type parameter. Use a class instead.` Java says `cannot select from a type variable`.",
    "code": W_K0, "lang": "kotlin", "alt_code": W_J0, "alt_lang": "java"},
   {"say": "Make the class an argument. This version works from Kotlin and from Java. `LoadDemo` printed `load(text, Apple::class.java) = Gala`.",
    "code": W_K1, "lang": "kotlin", "alt_code": W_J1, "alt_lang": "java"},
   {"say": "Add the short form for Kotlin: one line, `inline`, with a `reified T`. It calls version 1. The demo printed `lemon = Eureka, 120 g`, and `T` came from the type of the variable.",
    "code": W_K2, "lang": "kotlin", "alt_code": W_J2, "alt_lang": "java"},
   {"say": "Test the limit. `load<List<Apple>>(text)` compiles, and gives `List` to the reader. The reader does not know the element type, so each item stays a `String`. The demo printed `apples has 2 items`. Then the loop threw `class java.lang.String cannot be cast to class workbench.generics.l08.demo.Apple`.",
    "code": W_K3, "lang": "kotlin", "alt_code": W_J3, "alt_lang": "java"}
  ]
 },
 "lab": {
  "title": "Write reified helpers and a parser with a Class token",
  "minutes": 15,
  "files": [f"{lab}/main/kotlin/workbench/generics/l08/Reified.kt", f"{lab}/main/kotlin/workbench/generics/l08/Parsers.kt", f"{lab}/main/kotlin/workbench/generics/l08/Callers.kt"],
  "run": "./gradlew :generics:test --tests 'workbench.generics.l08.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, all seven failed. Read the comment in `Callers.kt`, and do not change that file.",
   "In `Reified.kt`, write `asOrNull` as `this as? T` with no other change, and run. Read the warning, and the `ClassCastException` of one test.",
   "Add `inline` and `reified` to `asOrNull`. Then write `instancesOf` with a loop and `is T`.",
   "In `Parsers.kt`, write `parse(text, type)`. Then make the short `parse` an `inline` function with a `reified T` that calls it.",
   "Run the tests again, until all seven pass."
  ],
  "hints": [
   "In step 2, the warning is `Unchecked cast of 'Any?' to 'T (of fun <T> Any?.asOrNull)'.` A cast that checks nothing does not give `null`.",
   "`type.cast(parser(text))` is a cast that checks. With no parser, throw an `IllegalArgumentException` with `type.simpleName`.",
   "The short `parse` must not read `byType`. A public inline function can use only public members."
  ],
  "done_when": "All seven tests in `ReifiedTest` and `ParsersFromJavaTest` pass."
 },
 "drill": {
  "title": "Write asOrNull and instancesOf",
  "minutes": 4,
  "prompt": "Close this page. Write `asOrNull<T>()` and `instancesOf<T>(items)` in Kotlin with a reified `T`. `asOrNull` gives the value, or `null` if its class is wrong. `instancesOf` gives the items of one class. Then write the two methods in Java with a `Class<T>`. For each Kotlin function, say what happens without `reified`.",
  "answer": {"lang": "kotlin", "src": "// without reified: an unchecked cast, and it never gives null for a wrong class\ninline fun <reified T> Any?.asOrNull(): T? = this as? T\n\n// without reified: Cannot check for instance of erased type\ninline fun <reified T> instancesOf(items: Iterable<*>): List<T> {\n    val out = ArrayList<T>()\n    for (item in items) if (item is T) out += item\n    return out\n}",
   "alt": {"lang": "java", "title": "The Java form", "src": "static <T> T asOrNull(Object x, Class<T> type) {\n    return type.isInstance(x) ? type.cast(x) : null;\n}\n\nstatic <T> List<T> instancesOf(Iterable<?> items, Class<T> type) {\n    List<T> out = new ArrayList<>();\n    for (Object item : items) if (type.isInstance(item)) out.add(type.cast(item));\n    return out;\n}"}}
 },
 "recap": [
  "The compiler checks a type argument and then erases it. A cast to `List<String>` checks only the class, and the error comes at a later read.",
  "`inline` copies the body to each call, and `reified` puts the class of the call into the copy. Then `is T`, `as? T` and `T::class` work.",
  "A function with an ordinary `T` cannot call a reified function with that `T`. Make it `inline` and `reified` too, or take a `Class<T>`.",
  "Java does not see a reified function. Write a core with a `Class<T>`, and a reified wrapper of one line.",
  "A reified `T` gives the outer class only: `filterIsInstance<List<String>>()` keeps each list."
 ],
 "quiz": [
  {"q": "`fun <T> isType(x: Any): Boolean = x is T`. What happens?",
   "options": ["It checks the class that the caller wrote for `T`", "It compiles with a warning, and the result is always `true`", "It compiles, and throws at run time", "It does not compile: `T` is erased"],
   "answer": 3,
   "why": "In an ordinary function, there is no class behind `T`. Kotlin gave `Cannot check for instance of erased type 'T (of fun <T> isErased)'.` With `inline` and `reified`, the check is real."},
  {"q": "`loadAny()` gives a list of two numbers. Line 1: `val names = loadAny() as List<String>`. Line 2: `println(names.size)`. Line 3: `val first: String = names[0]`. Which line throws?",
   "options": ["Line 1", "Line 2", "Line 3", "No line"],
   "answer": 2,
   "why": "The cast checks only that the value is a `List`, and `size` reads no element. At the read, the compiler put a `checkcast` to `String`, and that one throws. The mistake is in line 1."},
  {"q": "Java code also calls your new Kotlin function `parse`. Which form do you publish?",
   "options": ["Only `inline fun <reified T : Any> parse(text: String): T`", "`fun <T : Any> parse(text: String, type: Class<T>): T`, with a reified wrapper", "`fun <T> parse(text: String): T`, with an unchecked cast in the body", "`fun parse(text: String, type: Class<*>): Any`, so that each class works"],
   "answer": 1,
   "why": "Java does not see a reified function, because it is synthetic in the class file. The core with a `Class<T>` works from the two languages, and the wrapper keeps the Kotlin calls short."},
  {"q": "`listOf(listOf(180), listOf(\"Gala\"), \"Fuji\").filterIsInstance<List<String>>()`. What is the result?",
   "options": ["`[[180], [Gala]]`", "`[[Gala]]`", "A compile error for the type argument `List<String>`", "A warning, and then `[[Gala]]`"],
   "answer": 0,
   "why": "A reified `T` gives the outer class, `List`. The `String` is erased, so the two lists pass. `LimitsDemo` printed the same kind of result, and the compiler gave no warning."},
  {"q": "`note: Any?` comes from a file reader. Which code gets the `Int` values out of it with no error later?",
   "options": ["`note as List<Int>`", "`if (note is List<Int>) note else emptyList()`", "`if (note is List<*>) note.filterIsInstance<Int>() else emptyList()`", "`note as? List<Int> ?: emptyList()`"],
   "answer": 2,
   "why": "Check the list with a star, and then check each element. `Int` is a plain class, so the check of `filterIsInstance<Int>()` is real. `is List<Int>` does not compile, and the two casts check only the class of the list.",
   "from": "gen-07"}
 ],
 "flashcards": [
  {"front": "What is type erasure?", "back": "The compiler checks the type arguments and then erases them. At run time, a `List<String>` is a `List`."},
  {"front": "Where does `listOf(180) as Any as List<String>` fail?", "back": "At the first read that needs a `String`, and not at the cast."},
  {"front": "What do `inline` and `reified` do together?", "back": "`inline` copies the body to each call. `reified` puts the class of the call in the place of `T`."},
  {"front": "Why can an ordinary `fun <T>` not call `isA<T>()`?", "back": "Its own `T` is erased, so it has no class to give. Make it inline and reified, or take a `Class<T>`."},
  {"front": "Can Java call a reified function?", "back": "No. It is a synthetic method, and `javac` does not offer it. Write a version with a `Class<T>`."},
  {"front": "Does `filterIsInstance<List<String>>()` check the elements?", "back": "No. It checks only for `List`, and the compiler gives no warning."},
  {"front": "`Int::class.java` and `T::class.java` with `T` as `Int`: are they the same?", "back": "No. The first is `int`, and the second is `java.lang.Integer`. Use `Int::class.javaObjectType` for `Integer`."}
 ],
 "terms": [
  {"term": "Type erasure", "plain": "The compiler checks the type arguments and does not write them into the objects."},
  {"term": "Unchecked cast", "plain": "A cast to a generic type that checks only the class. The compiler gives a warning."},
  {"term": "Heap pollution", "plain": "A variable such as a `List<String>` that holds values of a wrong type."},
  {"term": "inline function", "plain": "A function whose body the compiler copies to each call."},
  {"term": "Reified type parameter", "plain": "A type parameter of an inline function with its real class in each copy."},
  {"term": "Class token", "plain": "A `Class<T>` argument, for a check and a cast to `T` at run time."},
  {"term": "Synthetic method", "plain": "A method that the compiler made. `javac` does not offer it to your code."}
 ],
 "explain_back": {
  "prompt": "A person on your team asks: \"Why can `fun <T : Any> load(text: String): T` not call `read(text, T::class.java)`? With `inline` and `reified` it works.\" Explain it, and say what Java callers use.",
  "answer": "The compiler erases type arguments. An ordinary generic function has one body for all callers, and nothing in that body says which `T` this call has. So there is no class to give to the reader. The body of an `inline` function is copied to each call. At the call, the type argument is in the code, for example `load<Apple>(text)`. With `reified`, the compiler writes `Apple` into that copy. It is the clerk who copies the label onto a note before the label comes off. Java does not see a reified function, so Java callers use a version with a `Class<T>` argument. Also with `reified`, only the outer class is there: `load<List<Apple>>` gives `List`."
 },
 "deeper": {
  "minutes": 8,
  "body": """Look at the two forms of one function in the class file. Run `ClassTokenDemo`, and then this command in the `labs` folder:

```text
javap -c -p -v -cp generics/build/classes/kotlin/demo workbench.generics.l08.demo.ClassTokenDemoKt
```

On the test Mac, the method `defaultOf()` had the flags `ACC_PUBLIC, ACC_STATIC, ACC_FINAL, ACC_SYNTHETIC`. In its body, the class was `java/lang/Object`, next to a call of `Intrinsics.reifiedOperationMarker`. That call marks the place for the class of the caller. In `main`, the copy has `ldc class workbench/generics/l08/demo/Lemon`, and then a call of the core.

The copy is also the reason for `Callers.kt` in the lab. A caller keeps the body that it got when it was compiled. So the tests call your inline functions through a file that Gradle compiles together with your code.

Erasure is for objects, and not for declarations. `SignatureDemo` has `class Shelf { val names: List<String> }`, and reads the type of the field. It printed `the declaration: java.util.List<java.lang.String>`. For the object in that field, it printed `the object: java.util.Collections$SingletonList`, with no `String`.

An array is different. It knows its element type at run time: the demo printed `an array: class java.lang.String`. So a generic function cannot make an array from an ordinary `T`. `arrayOf(x)` gave `Cannot use 'T' as reified type parameter. Use a class instead.` In Java, `new T[] {x}` gave `generic array creation`."""
 },
 "sources": [
  {"title": "Generics: type erasure (Kotlin documentation)", "url": "https://kotlinlang.org/docs/generics.html#type-erasure"},
  {"title": "Inline functions: reified type parameters (Kotlin documentation)", "url": "https://kotlinlang.org/docs/inline-functions.html#reified-type-parameters"},
  {"title": "Compatibility guide for Kotlin 2.4 (Kotlin documentation)", "url": "https://kotlinlang.org/docs/compatibility-guide-24.html"},
  {"title": "Type erasure (The Java Tutorials)", "url": "https://docs.oracle.com/javase/tutorial/java/generics/erasure.html"}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/gen08_stage.py)
from gen08_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/gen-08.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
