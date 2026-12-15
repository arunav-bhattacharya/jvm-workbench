"""Lesson gen-01, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/gen-01.py

Each output and each compiler message in this lesson comes from a run or a compile of a lab demo on the test Mac
(Apple M2 Max, 12 cores, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21, Gradle with --offline). The runs are listed in
brief/retrofit/gen-01.md. The isometric scene of part 1 is in brief/gen/iso/gen-01.js.
"""
import json, pathlib, sys, textwrap
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, figure, iso

lab = "labs/generics/src"
P = "kotlin/workbench/generics/l01/demo"
J = "java/workbench/generics/l01/demo"
read = lambda p: (ROOT / p).read_text()
run = lambda cls: f"./gradlew :generics:demo -Pmain=workbench.generics.l01.demo.{cls}"
def demo(name, kt_first=True, kt=None, jv=None):
    """A Kotlin demo Foo.kt (class FooKt) and its Java twin FooJava.java, read from the lab files."""
    kt, jv = kt or name, jv or name + "Java"
    k = {"lang": "kotlin", "title": f"{kt}.kt", "src": read(f"{lab}/demo/{P}/{kt}.kt"), "run": run(kt + "Kt"), "file": f"{lab}/demo/{P}/{kt}.kt"}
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
K_ANY = cut(f"{P}/AnyBoxDemo.kt", "class AnyBox", "return \"Today's apple") + "\n}"
J_ANY = cut(f"{J}/AnyBoxDemoJava.java", "static class AnyBox", "return \"Today's apple") + "\n}"

S0 = """Do not keep a value in a field of type `Any` and cast it at the read. The cast fails at the reader, far from the line with the bug.

`Any` is the type of each Kotlin value that is not null. `Object` is the same type in Java. A cast, `as String` or `(String)`, tells the compiler that a value is a `String`. The JVM does the real check later, when the program runs.

`AnyBoxDemo` is the storeroom of a small fruit shop. `restock` is the back room: it fills the box before the shop opens. `signFor` is the counter: it reads the box, and writes the sign for the apple of the day.

""" + pair(K_ANY, J_ANY) + """

One run on the test Mac (Apple M2 Max, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21) printed:

```text
restock() returned. Nothing has failed yet.
ClassCastException: class java.lang.Integer cannot be cast to class java.lang.String (java.lang.Integer and java.lang.String are in module java.base of loader 'bootstrap')
thrown in: workbench.generics.l01.demo.AnyBoxDemoKt.signFor(AnyBoxDemo.kt:13)
```

The bug is in `restock`. It stored the count, 12, where the counter expects a name such as `"Gala"`. An `Int` is an `Any`, so the compiler accepts the line, and `restock` returns with no error.

The exception names `signFor`, line 13: the cast at the counter. The counter did nothing wrong. The Java twin printed the same two first lines, and then `signFor(AnyBoxDemoJava.java:18)`.

So the type check did not go away. It moved to the read, and to run time. In a large program, the read can be in a different module, in code of a different team.

Next action: run the box below, and find the function that the exception names."""

ISO0 = iso("gen-01", "box")   # the scene is in brief/gen/iso/gen-01.js
FIG0 = figure("The back room put 12 in the box, and the exception came at the counter",
              "The storeroom of `AnyBoxDemo`: one box of type `Any`, the back room that writes it, and the clerk who reads it. The numbers give the order of the events.",
              ISO0["svg"], ISO0["phone"],
              "From one run of `AnyBoxDemo` on the test Mac: `restock()` returned with no error, and the `ClassCastException` came in `signFor`, line 13.",
              legend=ISO0["legend"])

# ------------------------------------------------------------------ part 2
K_TYPED = cut(f"{P}/TypedBoxDemo.kt", "// the back room", "fun signForTyped")
J_TYPED = cut(f"{J}/TypedBoxDemoJava.java", "static class Box<T>", "return \"Today's apple") + "\n}"

S1 = """Give the box a type parameter, and the compiler checks each write. A type parameter is a name in angle brackets that stands for a type: the `T` in `class Box<T>(var value: T)`.

Think of a printed label with a gap: "Box of ____". The maker of the box does not know what goes in it. The code that uses the box fills the gap: a `Box<String>` is a box of names. The type in the gap, here `String`, is the type argument.

`TypedBoxDemo` is the same storeroom with a `Box<String>`. The Kotlin class `Box` is in `BoxDemo.kt`, and the Java twin has its own:

""" + pair(K_TYPED, J_TYPED) + """

The demo printed `restockTyped() returned.` and `Today's apple: Fuji`. Two things are different from the box of `Any`:

- The counter has no cast. The value of a `Box<String>` is a `String`.
- The wrong line does not compile.

Remove the two slashes before `box.value = 12`, and the Kotlin build stops. On the test Mac, Gradle printed:

```text
e: .../TypedBoxDemo.kt:8:15 Assignment type mismatch: actual type is 'Int', but 'String' was expected.
```

The Java twin stopped with `error: incompatible types: int cannot be converted to String`, on line 14.

Line 8 is in `restockTyped`: the line with the bug. The program does not start, so no customer sees the failure. The check moved from the read to the write, and from run time to compile time.

The label has a limit. The compiler checks only the code that it compiles with the label. A cast or a Java raw type goes around the check, and the last part shows the result.

Next action: run the box below, and then remove the two slashes."""

def fig1(wide):
    label = ("A comparison of two boxes. A box of Any: the write of 12 compiles and runs, and the read at the counter throws a "
             "ClassCastException. A Box of String: the write of 12 is a compile error, and the read needs no cast.")
    if wide:
        s = Svg(700, 142, label)
        s.text(335, 18, "The write: box.value = 12", "lbl").text(575, 18, "The read at the counter", "lbl")
        s.text(10, 56, "A box of Any", "lbl", "start").text(10, 110, "A Box<String>", "lbl", "start")
        s.card(230, 30, 210, 42, "compiles and runs", "stone").card(470, 30, 210, 42, "ClassCastException", "stone")
        s.card(230, 84, 210, 42, "compile error", "acc").card(470, 84, 210, 42, "no cast in the code", "mint")
        return s.svg()
    s = Svg(340, 124, label)
    s.card(10, 6, 320, 50, "A box of Any", "stone", sub="the write runs, and the read throws")
    s.card(10, 68, 320, 50, "A Box<String>", "acc", sub="the write is a compile error")
    return s.svg()

FIG1 = figure("With a `Box<String>`, the compiler stops the 12 on the line that writes it",
              "The same wrong write, `box.value = 12`, in a box of `Any` and in a `Box<String>`: what the write does, and what the read does.",
              fig1(True), fig1(False),
              "From `AnyBoxDemo` and `TypedBoxDemo` on the test Mac. The compile error is `Assignment type mismatch`, on line 8 of `TypedBoxDemo.kt`.")

# ------------------------------------------------------------------ part 3
K_BOX = cut(f"{P}/BoxDemo.kt", "class Box<T>", "return old") + "\n    }\n}"
J_BOX = cut(f"{J}/BoxDemoJava.java", "static class Box<T>", "return old;") + "\n    }\n}"

S2 = """To predict a call on a generic class, put the type argument in the place of each `T`. Then read the method as if the class had that type from the start.

`BoxDemo` has the box with one more method. `replace` puts a new value in, and returns the old one:

""" + pair(K_BOX, J_BOX) + """

The demo makes two boxes: `val variety = Box("Gala")` and `val count = Box(12)`. The compiler reads the first one as a `Box<String>`, and the second one as a `Box<Int>`.

Does `count.replace("Fuji")` compile? Fill the blank. `count` is a `Box<Int>`, so `replace` is `replace(newValue: Int): Int` for this call. `"Fuji"` is a `String`, so it does not fit. With the line in the code, Gradle printed on the test Mac:

```text
e: .../BoxDemo.kt:23:19 Argument type mismatch: actual type is 'String', but 'Int' was expected.
```

The same call on `variety` is correct, and the demo printed `variety was Gala, now Fuji`.

One class gives you many types. To the compiler, `Box<String>` and `Box<Int>` are as different as `String` and `Int`. The second wrong line of the demo is `val wrong: Box<String> = Box(42)`, and it stopped with:

```text
e: .../BoxDemo.kt:24:28 Initializer type mismatch: expected 'Box<String>', actual 'Box<Int>'.
```

The Java twin stopped at the same two lines. Its messages are `incompatible types: String cannot be converted to Integer` and `incompatible types: cannot infer type arguments for Box<>`.

The many types exist only for the compiler. The last line of the demo asks each box for its class at run time:

```text
at run time: variety is a Box, count is a Box
```

The JVM has one class, `Box`, and the type argument is not in it. The lesson on type erasure shows what this costs.

Next action: run the box below, and predict the error of each wrong line before you remove its slashes."""

def fig2(wide):
    label = ("The method replace of class Box of T takes a T and returns a T. For a Box of String, it takes a String and returns a "
             "String, so the value Fuji fits. For a Box of Int, it takes an Int and returns an Int, so the value Fuji does not fit.")
    if wide:
        s = Svg(700, 150, label)
        s.card(20, 48, 250, 54, "replace(newValue: T): T", "sky", sub="in class Box<T>")
        s.card(370, 12, 310, 54, "replace(newValue: String): String", "mint", sub="for a Box<String>: \"Fuji\" fits")
        s.card(370, 84, 310, 54, "replace(newValue: Int): Int", "acc", sub="for a Box<Int>: \"Fuji\" does not fit")
        s.line(276, 68, 360, 42, head=True).line(276, 82, 360, 108, head=True)
        return s.svg()
    s = Svg(340, 190, label)
    s.card(10, 6, 320, 54, "replace(newValue: T): T", "sky", sub="in class Box<T>")
    s.card(10, 68, 320, 54, "replace(newValue: String): String", "mint", sub="for a Box<String>: \"Fuji\" fits")
    s.card(10, 130, 320, 54, "replace(newValue: Int): Int", "acc", sub="for a Box<Int>: \"Fuji\" does not fit")
    return s.svg()

FIG2 = figure("For a `Box<Int>`, `replace` takes an `Int`, so `\"Fuji\"` does not fit",
              "The method `replace` as you wrote it in `class Box<T>`, and as the compiler reads it for two type arguments.",
              fig2(True), fig2(False),
              "From `BoxDemo` on the test Mac: `variety.replace(\"Fuji\")` ran, and `count.replace(\"Fuji\")` gave `Argument type mismatch: actual type is 'String', but 'Int' was expected.`")

# ------------------------------------------------------------------ part 4
K_FUN = cut(f"{P}/GenericFunDemo.kt", "// <T> declares the blank", "fun <R> refill") + "\n}"
J_FUN = cut(f"{J}/GenericFunDemoJava.java", "// <T> before the return type", "<R> Jar<R> refill") + "\n}"

S3 = """Give a function a type parameter of its own when its result depends on the type of an argument. In Kotlin, `<T>` goes after `fun`. In Java, it goes before the return type.

`GenericFunDemo` has three forms:

""" + pair(K_FUN, J_FUN) + """

1. `firstOrNull` has one blank. `<T>` declares it, and `List<T>` and `T?` use it. The two uses are one type: a `List<String>` goes in, and a `String?` comes out, with no cast.
2. `countBy` has two blanks. `T` is the type of the items, and the lambda of the caller decides `K`.
3. `Jar.refill` has a blank that its class does not have. `T` is the blank of the class. `R` is the blank of one call.

The demo printed:

```text
first on the list: Gala
first of an empty list: null
by first letter: {G=2, F=1}
refill: 200 g
```

What does the tie between the argument and the result buy you? The demo has two wrong lines. The first one is `val text: String? = firstOrNull(listOf(1, 2))`. The list is a `List<Int>`, so the result is an `Int?`:

```text
e: .../GenericFunDemo.kt:30:23 Initializer type mismatch: expected 'String?', actual 'Int?'.
```

The second one is `val name: String = firstOrNull(listOf("Gala"))`. It stopped with `expected 'String', actual 'String?'`. The return type says `T?`, so the caller must handle an empty list.

Java has no `T?`. In the Java twin, `String name = firstOrNull(List.<String>of())` compiles. The next line, `name.length()`, then threw a `NullPointerException` at run time.

The letters are a habit, and the Java Tutorials list them. `T` is a type, `E` is an element, and `K` and `V` are a key and a value. `R` is usual for a result.

Next action: run the box below, and say the type of `first` before you read the comment."""

def fig3(wide):
    label = ("Two calls of firstOrNull. A List of String goes in, the compiler fills T with String, and a nullable String comes out. "
             "A List of Int goes in, the compiler fills T with Int, and a nullable Int comes out, which does not fit a variable of type nullable String.")
    if wide:
        s = Svg(700, 136, label)
        s.text(110, 18, "The argument", "lbl").text(350, 18, "The compiler fills the blank", "lbl").text(590, 18, "The result", "lbl")
        for y, a, b, c, hue in ((30, "List<String>", "T = String", "String?", "mint"), (84, "List<Int>", "T = Int", "Int?", "acc")):
            s.card(20, y, 180, 42, a, "peach").card(260, y, 180, 42, b, "sky").card(500, y, 180, 42, c, hue)
            s.line(206, y + 21, 250, y + 21, head=True).line(446, y + 21, 490, y + 21, head=True)
        return s.svg()
    s = Svg(340, 124, label)
    s.card(10, 6, 320, 50, "List<String> in, String? out", "mint", sub="the compiler fills T with String")
    s.card(10, 68, 320, 50, "List<Int> in, Int? out", "acc", sub="T is Int: no fit for a String?")
    return s.svg()

FIG3 = figure("A `List<Int>` goes in, so an `Int?` comes out, and it does not fit a `String?`",
              "Two calls of `fun <T> firstOrNull(items: List<T>): T?`: the type of the argument, the type that the compiler puts in the blank, and the type of the result.",
              fig3(True), fig3(False),
              "From `GenericFunDemo` on the test Mac: `val text: String? = firstOrNull(listOf(1, 2))` gave `expected 'String?', actual 'Int?'`.")

# ------------------------------------------------------------------ part 5
K_INF = cut(f"{P}/InferenceDemo.kt", "val weights = ", "val alsoNone")
J_INF = cut(f"{J}/InferenceDemoJava.java", "var weights = ", "List<String> alsoNone")

S4 = """Let the compiler fill in the type argument, and check its choice when a type surprises you. Type inference is the work of the compiler to find a type argument from the values and from the type that you expect.

`InferenceDemo` builds seven values with no type argument, or with one:

""" + pair(K_INF, J_INF) + """

How do you see a type that the compiler found? Assign the value to a type that is wrong, such as `val probe2: Int = mixed`. The error message prints the real type. The demo has one such probe for each value. On the test Mac, the Kotlin probes printed these types:

- `weights`: `List<Int>`
- `mixed`: `List<Number & Comparable<*>>`
- `tags`: `List<String?>`
- `prices`: `Map<String, Long>`
- `varieties`: `List<String>`

Two lines need a second look. In `prices`, Kotlin saw the `Long` value `250L`, and made the literal `40` a `Long` too. In `mixed`, 180 and 2.5 have no common number type. So Kotlin used an intersection type: a type that is two types at the same time. You cannot write `Number & Comparable<*>` in your code. When you see one, you usually mixed two types by accident.

Java keeps the type of a literal. Its probes for `mixed` and `prices` printed `List<INT#1>` and `Map<String,INT#1>`, where `INT#1` is the name of javac for an intersection type.

Sometimes the compiler has nothing to infer from. `val probe6 = emptyList()` stopped with:

```text
e: .../InferenceDemo.kt:26:18 Cannot infer type for type parameter 'T'. Specify it explicitly.
```

Give the type argument at the call, as in `none`, or give the variable a type, as in `alsoNone`. Java gives no error here: the probe for `var none = Collections.emptyList()` printed `List<Object>`. That type is correct for the compiler, and it is rarely the type that you want.

Next action: do the box below, and write your six guesses before the first probe."""

ROWS4 = [("listOf(180, 150, 210)", "List<Int>"), ("listOf(180, 2.5)", "List<Number & Comparable<*>>"), ("listOf(\"ripe\", null)", "List<String?>"),
         ("mapOf(\"apple\" to 40, \"mango\" to 250L)", "Map<String, Long>"), ("buildList { add(\"Gala\"); add(\"Fuji\") }", "List<String>")]
def fig4(wide):
    label = ("A table of five Kotlin expressions and the type that the compiler inferred for each. listOf 180, 150, 210: List of Int. "
             "listOf 180 and 2.5: List of Number and Comparable, an intersection type. listOf ripe and null: List of nullable String. "
             "mapOf apple to 40 and mango to 250L: Map of String to Long, so the literal 40 is a Long. buildList with two names: List of String.")
    if wide:
        s = Svg(700, 12 + len(ROWS4) * 36, label)
        for i, (expr, typ) in enumerate(ROWS4):
            y = 8 + i * 36
            s.text(10, y + 19, expr, "cap", "start")
            s.card(400, y, 290, 28, typ, "acc" if i == 3 else "stone")
        return s.svg()
    s = Svg(340, 6 + len(ROWS4) * 56, label)
    for i, (expr, typ) in enumerate(ROWS4):
        y = 4 + i * 56
        s.text(10, y + 14, expr, "cap sm", "start")
        s.card(10, y + 20, 320, 28, typ, "acc" if i == 3 else "stone")
    return s.svg()

FIG4 = figure("Kotlin made the literal `40` a `Long`, so the two prices have one type",
              "Five expressions of `InferenceDemo`, and the type that the Kotlin compiler inferred for each one.",
              fig4(True), fig4(False),
              "Each type is from the error message of a probe, such as `val probe4: Int = prices`, with Kotlin 2.4.21 on the test Mac. The Java twin printed `Map<String,INT#1>` for the prices.")

# ------------------------------------------------------------------ part 6
J_RAW = cut(f"{J}/RawTypeDemo.java", "static void addOldStock", "System.out.println(variety.toUpperCase());") + "\n    }"
K_RAW = cut(f"{P}/RawTypeDemo.kt", "private fun addOldStock", "println(variety.uppercase())") + "\n    }"
J_RAW = J_RAW.replace("\n    public static void main(String[] args) {\n", "\n// in main\n")
K_RAW = K_RAW.replace("\nfun main() {\n", "\n// in main\n")

S5 = """Do not use a Java raw type, and do not trust a `List<String>` that passed through one. A raw type is a generic type with no type argument, such as `List` in place of `List<String>`. Java keeps raw types so that code from before Java 5 still compiles.

`RawTypeDemo` has a helper in the old form. Kotlin has no raw types, so the Kotlin twin turns the check off with an unchecked cast:

""" + pair(K_RAW, J_RAW) + """

javac only warns. On the test Mac, the build printed two `Note:` lines, and then the program ran:

```text
Note: .../RawTypeDemo.java uses unchecked or unsafe operations.
Note: Recompile with -Xlint:unchecked for details.
size = 2, nothing failed yet
GALA
ClassCastException: class java.lang.Integer cannot be cast to class java.lang.String (...)
```

Why does the read fail, and not `add(42)`? At run time, the list holds plain objects, so `add` has nothing to compare with. The failure came in the loop, on a line with no cast in the source. The cast is in the class file, because javac put it there. `javap -c` shows `checkcast java/lang/String` after the call of `Iterator.next`.

This is the box of `Any` again, inside a type that looks safe. With the label on the helper, the bug is a compile error: `varieties.add(42)` stopped with `incompatible types: int cannot be converted to String`.

The Kotlin twin printed the same three lines of output. Without its `@Suppress` line, the Kotlin compiler warned: `Unchecked cast of 'MutableList<*>' to 'MutableList<Any?>'.`

Java has two more differences:

- The diamond. `new ArrayList<>()` asks javac to infer the type argument. Kotlin has no `new` and needs no diamond.
- No primitive type as a type argument. `List<int>` stopped with `error: unexpected type`, `required: reference`, `found: int`. Write `List<Integer>`.

In Kotlin you write `List<Int>`, and the demo printed `a List<Int> holds java.lang.Integer`. The list holds objects in the two languages.

Next action: run the box below, and find the `Note:` line in the output."""

def fig5(wide):
    label = ("Four steps in time. First, names.add(42) on a raw List: no check. Second, the size is 2 and nothing failed. "
             "Third, the read of the first element prints GALA. Fourth, the read of the second element, 42, throws a ClassCastException at the hidden cast.")
    cells = [("add(42)", "raw List: no check", "stone"), ("size = 2", "nothing failed yet", "stone"),
             ("read \"Gala\"", "prints GALA", "mint"), ("read 42", "the cast throws", "acc")]
    if wide:
        s = Svg(700, 70, label)
        for i, (a, b, hue) in enumerate(cells):
            x = 1 + i * 182
            s.card(x, 8, 152, 54, a, hue, sub=b)
            if i:
                s.line(x - 24, 35, x - 8, 35, head=True)
        return s.svg()
    s = Svg(340, 4 + 3 * 78 + 52, label)
    for i, (a, b, hue) in enumerate(cells):
        y = 4 + i * 78
        s.card(10, y, 320, 48, a, hue, sub=b)
        if i:
            s.line(170, y - 25, 170, y - 8, head=True)
    return s.svg()

FIG5 = figure("The raw `add(42)` passed, and the read of the second element threw",
              "The steps of `RawTypeDemo` in the order of the run, from the write through a raw `List` to the two reads.",
              fig5(True), fig5(False),
              "From one run of `RawTypeDemo` on the test Mac, with OpenJDK 25.0.5. The Kotlin twin, with an unchecked cast, printed the same lines.")

# ------------------------------------------------------------------ worked example
W_K0 = """class Storeroom {
    private val boxes = HashMap<String, Any>()

    fun put(label: String, item: Any) { boxes[label] = item }
    fun get(label: String): Any? = boxes[label]
}

// the caller
val gala = room.get("shelf 2") as Apple?   // a cast at each read"""
W_J0 = """class Storeroom {
    private final Map<String, Object> boxes = new HashMap<>();

    void put(String label, Object item) { boxes.put(label, item); }
    Object get(String label) { return boxes.get(label); }
}

// the caller
Apple gala = (Apple) room.get("shelf 2");   // a cast at each read"""
W_K1 = cut(f"{P}/StoreroomDemo.kt", "class Storeroom<T>", "fun get(label") + "\n}"
W_J1 = cut(f"{J}/StoreroomDemoJava.java", "static class Storeroom<T>", "T get(String label)") + "\n}"
W_K2 = cut(f"{P}/StoreroomDemo.kt", "val apples = Storeroom<Apple>()", "println(\"back corner") + "\n\n" + cut(f"{P}/StoreroomDemo.kt", "// Wrong move", "apples.put(\"shelf 2\", Lemon")
W_J2 = cut(f"{J}/StoreroomDemoJava.java", "Storeroom<Apple> apples", "System.out.println(\"back corner") + "\n\n" + cut(f"{J}/StoreroomDemoJava.java", "// Wrong move", "apples.put(\"shelf 2\", new Lemon")
W_K3 = cut(f"{P}/StoreroomDemo.kt", "// no <T> here", "return item") + "\n}"
W_J3 = cut(f"{J}/StoreroomDemoJava.java", "// no <T> here", "return item;") + "\n}"

# ------------------------------------------------------------------ compare, drill
C_K = cut(f"{P}/BoxDemo.kt", "class Box<T>", "println(\"count was")
C_J = cut(f"{J}/BoxDemoJava.java", "static class Box<T>", "System.out.println(\"count was")
D_K = """class Box<T>(var value: T) {
    fun replace(newValue: T): T {
        val old = value
        value = newValue
        return old
    }
}

fun <T> lastOrNull(items: List<T>): T? =
    if (items.isEmpty()) null else items[items.size - 1]"""
D_J = """class Box<T> {
    private T value;

    Box(T value) { this.value = value; }

    T replace(T newValue) {
        T old = value;
        value = newValue;
        return old;
    }

    // <T> before the return type
    static <T> T lastOrNull(List<T> items) {
        return items.isEmpty() ? null : items.get(items.size() - 1);
    }
}"""

# ------------------------------------------------------------------ the record
L = {
 "id": "gen-01",
 "format": 2,
 "title": "Generics from zero: type parameters",
 "minutes": 65,
 "goal": "By the end, you can write a generic class and a generic function in Kotlin and in Java. You can say why a type parameter turns a `ClassCastException` at the read into a compile error at the write.",
 "before": [
  {"id": "conc-03", "idea": "A program can compile and still be wrong: `count++` on two threads lost updates with no error."}
 ],
 "warmup": {
  "q": "A box holds a value of type `Any`. The function `restock` writes the `Int` 12 into it by mistake. Later, the function `signFor` reads the value with `as String`. Where does the program fail?",
  "options": ["The compiler stops at the line that writes 12", "`restock` throws an exception at the line that writes 12", "`signFor` throws a `ClassCastException` at the cast", "Nowhere: the cast changes 12 into the text \"12\""],
  "answer": 2,
  "why": "`AnyBoxDemo` printed `restock() returned. Nothing has failed yet.`, and then a `ClassCastException` in `signFor`, line 13, on the test Mac. An `Int` is an `Any`, so the write compiles and runs. The cast is the only check, and it runs at the reader. A cast never changes a value into a different type."
 },
 "sections": [
  {"h": "A cast from `Any` fails at the read, far from the bug", "body": S0, "figure": FIG0,
   "try": {"title": "Find where a box of Any fails", "minutes": 3,
    "steps": ["Read `AnyBoxDemo.kt`, and write the line where you expect the failure.",
              "Run the command of the box from the `labs` folder.",
              "Run the Java twin, and compare the line that it names."],
    "code": demo("AnyBoxDemo"),
    "expect": "Three lines on the test Mac: `restock() returned. Nothing has failed yet.`, then `ClassCastException: class java.lang.Integer cannot be cast to class java.lang.String`, then `thrown in: workbench.generics.l01.demo.AnyBoxDemoKt.signFor(AnyBoxDemo.kt:13)`.\n\nThe Java twin names `AnyBoxDemoJava.signFor(AnyBoxDemoJava.java:18)`. The text of the exception can be different on a different JDK."}},
  {"h": "A type parameter moves the check to the write", "body": S1, "figure": FIG1,
   "refs": [{"title": "Generics: in, out, where (Kotlin documentation)", "url": "https://kotlinlang.org/docs/generics.html", "kind": "docs"}],
   "try": {"title": "Let the compiler stop the 12", "minutes": 3,
    "steps": ["Run the command of the box, and read the two lines.",
              "In `TypedBoxDemo.kt`, remove the two slashes before `box.value = 12`, and run again.",
              "Put the slashes back. Do the same in the Java twin."],
    "code": demo("TypedBoxDemo"),
    "expect": "The first run prints `restockTyped() returned.` and `Today's apple: Fuji`. With the wrong line, the build stops with `e: ... TypedBoxDemo.kt:8:15 Assignment type mismatch: actual type is 'Int', but 'String' was expected.`, and the program does not start.\n\nThe Java twin stops with `TypedBoxDemoJava.java:14: error: incompatible types: int cannot be converted to String`. From Kotlin 2.4.21 and OpenJDK 25.0.5 on the test Mac."}},
  {"h": "Fill the blank to predict a call", "body": S2, "figure": FIG2,
   "try": {"title": "Predict two compile errors", "minutes": 4,
    "steps": ["Run the command of the box, and read the three lines.",
              "Write the error that you expect for `count.replace(\"Fuji\")`. Remove its slashes, and run.",
              "Put the slashes back. Do the same with `val wrong: Box<String> = Box(42)`.",
              "Do the two wrong lines of the Java twin."],
    "code": demo("BoxDemo"),
    "expect": "The demo prints `variety was Gala, now Fuji`, `count was 12, now 30` and `at run time: variety is a Box, count is a Box`. The first wrong line gives `Argument type mismatch: actual type is 'String', but 'Int' was expected.` The second one gives `Initializer type mismatch: expected 'Box<String>', actual 'Box<Int>'.`\n\nThe Java twin prints the same three lines. Its wrong lines give `incompatible types: String cannot be converted to Integer` and `incompatible types: cannot infer type arguments for Box<>`."}},
  {"h": "A function can have a type parameter of its own", "body": S3, "figure": FIG3,
   "refs": [{"title": "Generic types and the names of type parameters (The Java Tutorials)", "url": "https://docs.oracle.com/javase/tutorial/java/generics/types.html", "kind": "read"}],
   "try": {"title": "Tie a result to an argument", "minutes": 4,
    "steps": ["Run the command of the box, and read the four lines.",
              "Remove the slashes of `val name: String`, and run. Then put them back.",
              "Do the same with `val text: String?`.",
              "In the Java twin, do the same with its two wrong lines."],
    "code": demo("GenericFunDemo"),
    "expect": "The demo prints `first on the list: Gala`, `first of an empty list: null`, `by first letter: {G=2, F=1}` and `refill: 200 g`. The wrong lines give `Initializer type mismatch: expected 'String', actual 'String?'.` and `expected 'String?', actual 'Int?'.`\n\nIn the Java twin, the first wrong line compiles, and the run ends with `NullPointerException: Cannot invoke \"String.length()\" because \"name\" is null`. The second one gives `incompatible types: inference variable T has incompatible bounds`."}},
  {"h": "Type inference fills in the type argument", "body": S4, "figure": FIG4,
   "try": {"title": "Make the compiler print a type", "minutes": 5,
    "steps": ["Read `InferenceDemo.kt`, and write the type that you expect for each of the first six values.",
              "Remove the slashes of `probe1`, run, and read the type in the message. Put the slashes back.",
              "Do the same for `probe2` to `probe6`, one at a time.",
              "Run the six probes of the Java twin, and compare."],
    "code": demo("InferenceDemo"),
    "expect": "With no probe, the demo prints `compiled: 13 values`. The Kotlin probes print `actual 'List<Int>'`, `'List<Number & Comparable<*>>'`, `'List<String?>'`, `'Map<String, Long>'` and `'List<String>'`. `probe6` gives `Cannot infer type for type parameter 'T'. Specify it explicitly.`\n\nThe Java probes print `List<Integer>`, `List<INT#1>`, `List<String>`, `Map<String,INT#1>`, `ArrayList<String>` and `List<Object>`. From Kotlin 2.4.21 and OpenJDK 25.0.5 on the test Mac."}},
  {"h": "A Java raw type turns the check off", "body": S5, "figure": FIG5,
   "refs": [{"title": "Raw types (The Java Tutorials)", "url": "https://docs.oracle.com/javase/tutorial/java/generics/rawTypes.html", "kind": "read"}],
   "try": {"title": "Put an Integer in a list of names", "minutes": 4,
    "steps": ["Read `RawTypeDemo.java`, and write which line fails: the `add(42)` or a later one.",
              "Run the command of the box, and find the `Note:` line of javac.",
              "Remove the slashes of `List<int> grams`, and run. Then put them back.",
              "Do the same with `varieties.add(42)`, and then run the Kotlin twin."],
    "code": demo("RawTypeDemo", kt_first=False, jv="RawTypeDemo"),
    "expect": "Gradle prints `Note: ... RawTypeDemo.java uses unchecked or unsafe operations.` when it compiles the file. The run prints `size = 2, nothing failed yet`, `GALA`, a `ClassCastException` for the `Integer`, `a List<Integer> holds java.lang.Integer` and `the class of an int[] is int[]`.\n\n`List<int>` gives `error: unexpected type`. `varieties.add(42)` gives `incompatible types: int cannot be converted to String`. The Kotlin twin prints the same first three lines, and then `a List<Int> holds java.lang.Integer`."}}
 ],
 "analogy": "Picture the storeroom behind a small fruit shop. Each box on the shelf has a label: Gala apples, lemons, paper bags. The back room fills the boxes, and the clerk at the counter trusts the labels.\n\nA box of `Any` is a box with no label. The back room can put a number in it, and the clerk finds the number at the counter. `class Box<T>` is a printed label with a gap, \"Box of ____\". The code that uses the box fills the gap, and the compiler is a clerk at the storeroom door who reads each label.\n\nThe picture breaks at run time. A real label stays on its box. The compiler reads the label, and the program that runs has one class `Box` with no label on it. `BoxDemo` printed `Box` for a `Box<String>` and for a `Box<Int>`.",
 "in_your_world": "You meet the box of `Any` as a `Map<String, Any>` of settings, or as a message with a payload of type `Any`. Each read of such a value has a cast, and each cast can fail far from the write. You meet type parameters in each collection, in `Result<T>`, and in each repository or client class that works for more than one type. In a review, search for `as String` or `(String)` on a value that comes from a map or a field of type `Any` or `Object`.",
 "mistake": "The usual mistake is a type that is too wide, for the reason that it is flexible: a field of type `Any`, or a `Map<String, Any>`. The code compiles, and each wrong value waits for the reader. `AnyBoxDemo` failed in `signFor`, and the bug was in `restock`. Give the class a type parameter, or write a small class with typed fields. The wrong write is then a compile error on its own line, as in `TypedBoxDemo`.",
 "compare": {
  "title": "One generic box in the two languages",
  "java": {"title": "BoxDemoJava.java", "src": C_J},
  "kotlin": {"title": "BoxDemo.kt", "src": C_K},
  "note": "The model is the same: one class with a blank, a check of each use at compile time, and one class at run time. The two demos printed the same three lines.\n\nThree things differ. Java needs the diamond, `new Box<>(\"Gala\")`, and Kotlin infers the type argument from `Box(\"Gala\")`. Java writes `Box<Integer>`, because `List<int>` gave `unexpected type`, and Kotlin writes `Box<Int>`. And Java keeps raw types for old code, where Kotlin has none: the closest thing is an unchecked cast, with a warning."
 },
 "worked": {
  "title": "Make a storeroom generic",
  "steps": [
   {"say": "The storeroom of the shop keeps items by a label, such as \"shelf 2\". `Apple` and `Lemon` are small data classes with a variety and a weight in grams. This first version stores `Any`, and each caller casts. A wrong type can go in at `put`, and it shows only at a cast. This version is a sketch: it is not in the lab.",
    "code": W_K0, "lang": "kotlin", "alt_code": W_J0, "alt_lang": "java"},
   {"say": "Decide what changes from one storeroom to the next. The label is a `String` each time. The items are apples in one storeroom, and lemons in a different one. So the type of the item is the type parameter. This is the class of the demo `StoreroomDemo`.",
    "code": W_K1, "lang": "kotlin", "alt_code": W_J1, "alt_lang": "java"},
   {"say": "Fill the blank where you use the class. The read has no cast: the demo printed `shelf 2: Apple(variety=Gala, grams=180)` and `back corner: null`. A wrong `put` is a compile error on its own line. With the slashes removed, the build stopped with `Argument type mismatch: actual type is 'Lemon', but 'Apple' was expected.` The Java twin stopped with `incompatible types: Lemon cannot be converted to Apple`.",
    "code": W_K2, "lang": "kotlin", "alt_code": W_J2, "alt_lang": "java"},
   {"say": "Add a function that fills a box when the label is new. It uses the `T` of the class, so it declares no `<T>` of its own. A second `<T>` on the function is a new blank with the same name. With `fun <T> getOrPut`, the build stopped with two errors on the test Mac. One of them was `actual type is 'T#1 (of fun <T> getOrPut)', but 'T#2 (of class Storeroom<T>)' was expected.` The demo printed `shelf 3: Apple(variety=Fuji, grams=150)` two times: the second call found the Fuji, and did not run its lambda.",
    "code": W_K3, "lang": "kotlin", "alt_code": W_J3, "alt_lang": "java"}
  ]
 },
 "lab": {
  "title": "Write a generic Stack, two generic functions and a Duo",
  "minutes": 15,
  "files": [f"{lab}/main/kotlin/workbench/generics/l01/Stack.kt", f"{lab}/main/kotlin/workbench/generics/l01/Search.kt", f"{lab}/main/kotlin/workbench/generics/l01/Duo.kt"],
  "run": "./gradlew :generics:test --tests 'workbench.generics.l01.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, all nine failed with `NotImplementedError`.",
   "In `Stack.kt`, add `private val items = mutableListOf<T>()`, and write the five members. `pop` on an empty stack throws `NoSuchElementException`.",
   "In `Search.kt`, write `firstMatching` with a `for` loop. Then write `indexBy`: it keeps the first item for each key.",
   "In `Duo.kt`, write `swap`, `mapSecond` and `zipToDuos`. Read each return type first: it says what to build.",
   "Run the tests again. Then search your three files for `as `, and write the number of casts."
  ],
  "hints": [
   "`removeAt(lastIndex)` of a `MutableList<T>` returns a `T`, and `lastOrNull()` returns a `T?`.",
   "For `indexBy`, a `LinkedHashMap<K, T>` with `putIfAbsent(key(item), item)` keeps the first item and the order of the input.",
   "`swap()` is one line: `Duo(second, first)`. The compiler checks that it is a `Duo<B, A>`."
  ],
  "done_when": "All nine tests in `GenericsFromZeroTest` pass, and your three files have no cast."
 },
 "drill": {
  "title": "Write Box and lastOrNull from memory",
  "minutes": 4,
  "prompt": "Close this page. Write a class `Box<T>` with a value and a method `replace` that returns the old value. Then write a generic function `lastOrNull(items)`. Write the two in Kotlin, and then in Java. Compare your code with the answer: where is each `<T>`?",
  "answer": {"lang": "kotlin", "src": D_K, "alt": {"lang": "java", "title": "Box.java", "src": D_J}}
 },
 "recap": [
  "A cast from `Any` checks the type at the read, at run time. The exception names the reader, and not the line with the bug.",
  "`class Box<T>` declares a type parameter, and `Box<String>` fills it with a type argument. The compiler then checks each write.",
  "To predict a call, put the type argument in the place of each `T`. `Box<String>` and `Box<Int>` are two types for the compiler, and one class at run time.",
  "A function can have its own `<T>`: after `fun` in Kotlin, before the return type in Java. It ties the type of the result to the type of an argument.",
  "Inference fills in most type arguments. To see its choice, assign the value to a wrong type, such as `val probe: Int = x`.",
  "A Java raw type turns the check off, and the failure comes later, at a cast that javac added. Kotlin has no raw types."
 ],
 "quiz": [
  {"q": "A shop keeps its settings in a `MutableMap<String, Any>`. One function stores `settings[\"openingHour\"] = \"9\"`. A report later runs `val hour = settings[\"openingHour\"] as Int`. What occurs?",
   "options": ["The compiler stops at the line that stores \"9\"", "The line that stores \"9\" throws a `ClassCastException`", "`hour` is 9, because the cast changes the text into a number", "The `as Int` line throws a `ClassCastException` when the report runs"],
   "answer": 3,
   "why": "A `String` is an `Any`, so the write compiles and runs. The cast in the report is the first check. `AnyBoxDemo` showed the same form: the write returned, and the cast in `signFor` threw. A setting with a type, such as `openingHour: Int`, makes the wrong write a compile error."},
  {"q": "The function is `fun <T> firstOrNull(items: List<T>): T?`. What does the compiler say about `val text: String? = firstOrNull(listOf(1, 2))`?",
   "options": ["Initializer type mismatch: expected 'String?', actual 'Int?'", "Nothing: it compiles, and `text` is null", "Nothing: it compiles, and `text` is \"1\"", "Nothing: it compiles, and the line throws a `ClassCastException`"],
   "answer": 0,
   "why": "The argument is a `List<Int>`, so the compiler fills `T` with `Int`, and the call returns an `Int?`. That does not fit a `String?`. This is the message of the wrong line in `GenericFunDemo`. The type parameter ties the result to the argument."},
  {"q": "`val none = emptyList()` stops with `Cannot infer type for type parameter 'T'`. What does the compiler need?",
   "options": ["An element in the list, because an empty list has no type", "A type argument at the call, or a type on the variable", "A cast of the result with `as List<String>` after the call", "A `@Suppress` annotation on the line"],
   "answer": 1,
   "why": "The call has no value and no expected type, so the compiler has nothing to infer `T` from. `InferenceDemo` compiles the two fixes: `emptyList<String>()` and `val alsoNone: List<String> = emptyList()`."},
  {"q": "A Java method `addOldStock(List names)` runs `names.add(42)`. The caller passes a `List<String>` with one name, and then reads each element in a `for (String variety : varieties)` loop. What occurs?",
   "options": ["javac stops at `names.add(42)` with an error", "`names.add(42)` throws a `ClassCastException`", "The build prints a `Note:`, and the loop throws at the second element", "The loop prints the name, and then the text \"42\""],
   "answer": 2,
   "why": "`List` with no type argument is a raw type, so javac only warns. `RawTypeDemo` printed `size = 2, nothing failed yet` and `GALA`, and then a `ClassCastException`. The loop has a cast that javac added, and that cast throws at the `Integer`."},
  {"q": "Two threads run `count++` on one plain `int` field, 1,000,000 times each. The code compiles with no warning. Which statement is correct?",
   "options": ["The total is 2,000,000, because the code compiles", "`count++` is three steps, so an update can be lost with no error", "The JVM throws an exception at the first lost update", "The compiler rejects a field that two threads write"],
   "answer": 1,
   "why": "`count++` is a read, an addition and a write. Two threads can read the same value, and one update is then lost, with no exception. A green build says that the types fit. It does not say that the program is correct.",
   "from": "conc-03"}
 ],
 "flashcards": [
  {"front": "In `class Box<T>`, what is `T`?", "back": "A type parameter: a blank that each user of `Box` fills with a type, such as `Box<String>`."},
  {"front": "Where does a wrong value in a field of type `Any` show?", "back": "At the cast in the code that reads it, at run time. The exception names the reader, not the writer."},
  {"front": "What does the compiler say about `val e = emptyList()`?", "back": "`Cannot infer type for type parameter 'T'. Specify it explicitly.` Write `emptyList<String>()`, or give the variable a type."},
  {"front": "Where does `<T>` go in a generic function, in Kotlin and in Java?", "back": "Kotlin: after `fun`, as in `fun <T> first(xs: List<T>): T`. Java: before the return type, as in `static <T> T first(List<T> xs)`."},
  {"front": "What does the diamond in `new ArrayList<>()` do?", "back": "It asks javac to infer the type argument. `List` with no `<...>` is a raw type, with no check."},
  {"front": "What type does Kotlin infer for `listOf(180, 2.5)`?", "back": "`List<Number & Comparable<*>>`: an intersection type, the nearest type that `Int` and `Double` share."},
  {"front": "How do you see the type that Kotlin inferred for `x`?", "back": "Write `val probe: Int = x`. The compile error prints the real type."}
 ],
 "terms": [
  {"term": "Cast", "plain": "`as String` or `(String)`: it tells the compiler that a value has a type, and the JVM checks it at run time."},
  {"term": "Type parameter", "plain": "The name for a type in a declaration, such as `T` in `class Box<T>`: a blank on the label."},
  {"term": "Type argument", "plain": "The type that fills a type parameter, such as `String` in `Box<String>`."},
  {"term": "Generic function", "plain": "A function with type parameters of its own, such as `fun <T> firstOrNull(items: List<T>): T?`."},
  {"term": "Type inference", "plain": "The work of the compiler to find a type argument from the values and from the expected type."},
  {"term": "Intersection type", "plain": "A type that is two types at the same time, such as `Number & Comparable<*>`. Only the compiler writes it."},
  {"term": "Diamond", "plain": "The `<>` of Java after `new`: it asks javac to infer the type arguments."},
  {"term": "Raw type", "plain": "A generic Java type with no type argument, such as `List`. javac does not check its elements."}
 ],
 "explain_back": {
  "prompt": "A person on your team wants a `Map<String, Any>` for the settings of the shop, \"because it is flexible\". Say what a type parameter or a typed class gives, and use the place of the error in your answer.",
  "answer": "With `Any`, the compiler accepts each value at the write, so only the cast at the read can find a wrong value. That cast runs in the code that reads the setting, possibly much later, and the exception names that code. `AnyBoxDemo` failed in `signFor`, and the bug was in `restock`. With a type parameter, or a small class with typed fields, the compiler checks each write against the declared type. The wrong write is then a compile error on the line with the bug, and the reader needs no cast. The freedom of `Any` is the freedom to store the wrong thing."
 },
 "deeper": {
  "minutes": 8,
  "body": "The last lines of `InferenceDemo` show two more tools, with three more probes.\n\nA `_` as a type argument lets the compiler infer that one argument. `fun <K, V> emptyShelf(firstKey: K): MutableMap<K, V>` gets `K` from its argument, and nothing gives `V`. `emptyShelf<_, Int>(\"Gala\")` gives `V`, and `probe7` printed `MutableMap<String, Int>`.\n\nYou can also make a type wide on purpose. `probe8` printed `List<Comparable<*> & Serializable>` for `listOf(1, \"a\")`: an intersection type that you cannot name. `listOf<Any>(1, \"a\")` is a `List<Any>`, and `probe9` printed that type. The next reader then sees that the mix is your decision.\n\nIn Java, a type argument at a call goes after the dot, as in `Collections.<String>emptyList()` in the Java twin.\n\nTo see the cast that javac adds to a read, build the demos and run this command from the `labs` folder: `javap -c -cp generics/build/classes/java/demo workbench.generics.l01.demo.RawTypeDemo`. On the test Mac, the loop of `main` has `checkcast java/lang/String` after `Iterator.next`.\n\nA `List<Int>` holds objects: `RawTypeDemo.kt` printed `a List<Int> holds java.lang.Integer`. An `IntArray` is an array of the primitive type: the demo printed `the class of an IntArray is int[]`."
 },
 "sources": [
  {"title": "Generics: in, out, where (Kotlin documentation)", "url": "https://kotlinlang.org/docs/generics.html"},
  {"title": "Generics (The Java Tutorials)", "url": "https://docs.oracle.com/javase/tutorial/java/generics/index.html"},
  {"title": "Raw types (The Java Tutorials)", "url": "https://docs.oracle.com/javase/tutorial/java/generics/rawTypes.html"},
  {"title": "Type inference (The Java Tutorials)", "url": "https://docs.oracle.com/javase/tutorial/java/generics/genTypeInference.html"}
 ]
}
out = ROOT / "content/lessons/gen-01.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
