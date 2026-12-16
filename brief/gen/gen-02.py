"""Lesson gen-02, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/gen-02.py

Each output and each compiler message in this lesson comes from a run or a compile of a lab demo on the test Mac
(Apple M2 Max, 12 cores, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21, Gradle with --offline). The runs are listed in
brief/retrofit/gen-02.md.
"""
import json, pathlib, sys, textwrap
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, compare, figure

lab = "labs/generics/src"
P = "kotlin/workbench/generics/l02/demo"
J = "java/workbench/generics/l02/demo"
read = lambda p: (ROOT / p).read_text()
run = lambda cls: f"./gradlew :generics:demo -Pmain=workbench.generics.l02.demo.{cls}"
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
K_UNB = cut(f"{P}/UnboundedDemo.kt", "/** An unbounded T", "// fun <T> bigger")
J_UNB = cut(f"{J}/UnboundedDemoJava.java", "static <T> String describe", "// static <T> T bigger")

S0 = """Use only the members of `Any?` on a value of a plain type `T`. A type parameter with no bound stands for each type that a caller can pick, so the body knows nothing more.

`Any?` is the Kotlin type of each value, `null` included. `Object` has that role in Java.

`UnboundedDemo` has one function that compiles, and two that do not:

""" + pair(K_UNB, J_UNB) + """

The demo printed these lines on the test Mac (Apple M2 Max, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21):

```text
value=Gala, hash=2211823
value=180, hash=180
value=null, hash=0
```

`describe` works for a `String`, for an `Int` and for `null`, because each value has a text form and a hash code.

Why does `lengthOf` not compile, when each of your callers passes a `String`? The compiler does not look at your callers. It checks the body one time, for each type that fits the label. A caller can pass 42, and an `Int` has no length. With the line in the code, Gradle printed:

```text
e: .../UnboundedDemo.kt:7:28 Unresolved reference 'length'.
```

The Java twin stopped with `error: cannot find symbol` and `symbol: method length()`. One more line of javac gives the reason: `T extends Object declared in method <T>lengthOf(T)`. For the body, a `T` with no bound is an `Object`.

The second wrong line compares two values with `a > b`. Its message is odd:

```text
e: .../UnboundedDemo.kt:8:39 Candidate 'fun String.compareTo(other: String, ignoreCase: Boolean = ...): Int' is inapplicable because of a receiver type mismatch.
```

You did not write `String`. `a > b` is a call of `compareTo`. The compiler found a function with that name for a `String`, and says that a `T` is not a `String`. When an error names a method of a different type, read it as: a `T` does not have this. javac is more direct: `symbol: method compareTo(T)`.

Next action: run the box below, and predict the two errors before you remove the slashes."""

def fig0(wide):
    label = ("A value x of a type T with no bound. The calls x.toString and x.hashCode compile, because each type has them. "
             "The call x.length does not compile: unresolved reference length. The comparison a greater than b does not compile: a plain T has no compareTo.")
    cells = [("x.toString(), x.hashCode()", "each type has them: it compiles", "mint"), ("x.length", "Unresolved reference 'length'", "acc"),
             ("a > b", "a plain T has no compareTo", "stone")]
    if wide:
        s = Svg(700, 190, label)
        s.card(20, 68, 200, 54, "x: T", "sky", sub="a type with no bound")
        for i, (a, b, hue) in enumerate(cells):
            s.card(330, 6 + i * 62, 350, 54, a, hue, sub=b)
            s.line(228, 95, 320, 33 + i * 62, head=True)
        return s.svg()
    s = Svg(340, 252, label)
    s.card(10, 6, 320, 54, "x: T", "sky", sub="a type with no bound")
    for i, (a, b, hue) in enumerate(cells):
        s.card(10, 68 + i * 62, 320, 54, a, hue, sub=b)
    return s.svg()

FIG0 = figure("With no bound, the body can call `hashCode`, and it cannot call `length`",
              "Three things that a body tries on a value of a plain type `T`, and what the compiler said for each one in `UnboundedDemo`.",
              fig0(True), fig0(False),
              "From `UnboundedDemo` on the test Mac, with Kotlin 2.4.21. `describe` ran for a `String`, an `Int` and `null`. The two wrong lines stopped the build.")

# ------------------------------------------------------------------ part 2
K_HEAVY = cut(f"{P}/HeavierDemo.kt", "interface Fruit", "fun heavierFruit")
J_HEAVY = cut(f"{J}/HeavierDemoJava.java", "interface Fruit", "static Fruit heavierFruit") + "\n    return a.grams() >= b.grams() ? a : b;\n}"

S1 = """Put an upper bound on `T` when the body needs a member that only some types have. An upper bound is a type after a colon, as in `<T : Fruit>`: `T` must be `Fruit` or a subtype of it. For now, read subtype as a class that implements or extends the type. Java writes `<T extends Fruit>`.

Picture a door of the storeroom with a sign: fruit only. The sign does two things. It turns away a person with a hammer. And the person behind the door knows that each item has a weight.

`HeavierDemo` has the fruit of the shop, and two functions:

""" + pair(K_HEAVY, J_HEAVY) + """

`a.grams` compiles in `heavier`, because each `T` is a `Fruit`. The demo printed:

```text
heavier: Apple(name=Gala, grams=180)
heavierFruit: Apple(name=Gala, grams=180)
an apple and a lemon: Apple(name=Gala, grams=180)
```

The sign works at the door. `heavier("Gala", "Fuji")` stopped the build:

```text
e: .../HeavierDemo.kt:24:21 Argument type mismatch: actual type is 'String', but 'Fruit' was expected.
```

The Java twin stopped with `inference variable T has incompatible bounds`, and the lines `upper bounds: Fruit` and `lower bounds: String`.

Why a `T` at all? `heavierFruit` takes two `Fruit`, and it printed the same apple. Look at the types. Two apples go in, and a `Fruit` comes out. `val lost: Apple = heavierFruit(...)` stopped with `Initializer type mismatch: expected 'Apple', actual 'Fruit'.` With `heavier`, two apples in give an `Apple` out, and the caller needs no cast.

The picture breaks in one place. A person at a real door looks at the item. The compiler reads only the declared types. `Pebble` has a name and a weight in grams, and it does not say that it is a `Fruit`. `heavier(Pebble("grey", 200), Pebble("white", 90))` stopped with `actual type is 'Pebble', but 'Fruit' was expected.`

Next action: run the box below, and try the first three wrong lines one at a time."""

def stop(s, x1, y1, x2, y2):
    """A link that does not get through: a line with a bar at its end."""
    s.line(x1, y1, x2, y2)
    s.line(*((x2 - 9, y2, x2 + 9, y2) if x1 == x2 else (x2, y2 - 9, x2, y2 + 9)))
def bound(sign):
    """The door of the storeroom with a sign (T : Fruit), or with no sign."""
    def draw(s, x, y):
        s.card(x, y, 146, 32, "two apples", "peach").card(x + 174, y, 146, 32, "\"Gala\", \"Fuji\"", "peach")
        s.line(x + 73, y + 38, x + 73, y + 72, "ln", True)
        if sign:
            stop(s, x + 247, y + 38, x + 247, y + 60)
            s.text(x + 264, y + 55, "refused", "cap", "start")
        else:
            s.line(x + 247, y + 38, x + 247, y + 72, "ln", True)
        s.card(x, y + 78, 320, 34, "T must be a Fruit" if sign else "T can be each type", "stone")
        s.line(x + 160, y + 118, x + 160, y + 148, "ln", True)
        s.card(x + 60, y + 154, 200, 48, "a.grams", "acc" if sign else "bad", sub="compiles" if sign else "does not compile")
    return draw
L1 = ("A comparison of a type parameter with no bound and with the bound T : Fruit. With no bound, two apples and two strings pass, and a.grams does not compile in the body. "
      "With the bound, two apples pass, the two strings are refused, and a.grams compiles.")
V1 = [("<T>", bound(False)), ("<T : Fruit>", bound(True))]
FIG1 = figure("With `T : Fruit`, two strings are refused, and `a.grams` compiles",
              "The same two callers and the same body, with no bound and with the bound of `heavier`. The box in the middle is the rule for `T`.",
              compare(L1, 204, *V1), compare(L1, 204, *V1, wide=False),
              "From `HeavierDemo` on the test Mac. The call with two apples printed the Gala. `heavier(\"Gala\", \"Fuji\")` gave `actual type is 'String', but 'Fruit' was expected.` With no bound, the body has only the members of `Any?`.")

# ------------------------------------------------------------------ part 3
K_MAX = cut(f"{P}/MaxDemo.kt", "/** The bound T : Comparable<T>", "override fun compareTo") + "\n}"
J_MAX = cut(f"{J}/MaxDemoJava.java", "static <T extends Comparable<T>> T maxOf2", "public int compareTo(Grams other)") + "\n}"

S2 = """Use the bound `T : Comparable<T>` when the body compares two values. `Comparable<T>` is the interface of a type with a natural order, and it has one method, `compareTo`. Read the bound as: a `T` can be compared with a second `T`. A bound that names its own `T` is a recursive bound.

`MaxDemo` has a function with this bound, and one with no bound:

""" + pair(K_MAX, J_MAX) + """

With the bound, `a > b` compiles: it is a call of `compareTo`. The demo printed:

```text
180
Gala
2026-11-02
Grams(value=180)
Apple(name=Gala, grams=180)
```

`Int`, `String` and `LocalDate` have a natural order. `Grams` has one, because the class says `Comparable<Grams>` and compares by value.

What does `maxOf2(Apple("Gala", 180), Apple("Fuji", 150))` do? It does not compile. The first error is `Cannot infer type for type parameter 'T'`, and the second one is:

```text
e: .../MaxDemo.kt:26:20 Argument type mismatch: actual type is 'Apple', but 'Comparable<uninferred T (of fun <T : Comparable<T>> maxOf2)>' was expected.
```

An `Apple` has no natural order. By weight? By name? The compiler does not pick, and you have two ways out:

- Give the type a natural order, as `Grams` does.
- Keep the type plain, and pass a `Comparator`: an object that compares two values. `maxWith` has no bound, and the last line of the output comes from it.

One `T` is one type. `maxOf2(1, "a")` has two values with an order, and it stopped with `actual type is 'String', but 'Int' was expected.`

Java needs one more tool for `LocalDate`. `LocalDate later = maxOf2(...)` stopped with `inference variable T has incompatible bounds`, and javac printed `equality constraints: ChronoLocalDate`. A `LocalDate` is a `Comparable<ChronoLocalDate>`, and not a `Comparable<LocalDate>`. The Java demo has a second version, with the bound `Comparable<? super T>`, and that version printed the date. Kotlin needs no second version, and "Go deeper" shows the reason.

Next action: run the box below, and say the result of each call before you read the output."""

def order(inside):
    """Two values and their order: it is in the type, or the caller brings it."""
    def draw(s, x, y):
        s.rect(x, y, 150, 82, "card peach")
        s.text(x + 75, y + 22, "two Grams" if inside else "two Apples")
        s.card(x + 14, y + 34, 122, 34, "compareTo" if inside else "no order", "butter" if inside else "ghost", "lbl" if inside else "cap on-acc")
        s.line(x + 75, y + 88, x + 75, y + 110, "ln", True)
        if not inside:
            s.card(x + 170, y, 150, 82, "a Comparator", "acc", sub="by weight").line(x + 245, y + 88, x + 245, y + 110, "ln", True)
        s.card(x, y + 116, 320, 46, "maxOf2(a, b)" if inside else "maxWith(a, b, order)", "sky", sub="T : Comparable<T>" if inside else "no bound")
        s.line(x + 160, y + 168, x + 160, y + 188, "ln", True)
        s.card(x + 60, y + 194, 200, 32, "Grams 180" if inside else "Gala, 180 g", "mint")
    return draw
L2 = ("A comparison of two places for the order. maxOf2 with the bound Comparable takes two Grams: compareTo is inside the type, and the result is Grams 180. "
      "maxWith has no bound: an Apple has no order inside, so the caller brings a Comparator by weight, and the result is the Gala with 180 grams.")
V2 = [("the order is in the type", order(True)), ("the caller brings the order", order(False))]
FIG2 = figure("The order comes in the type, or the caller brings it as a `Comparator`",
              "Two functions of `MaxDemo` and what goes into each one. The order is the box with `compareTo`, or the `Comparator`.",
              compare(L2, 228, *V2), compare(L2, 228, *V2, wide=False),
              "From `MaxDemo` on the test Mac. With two apples, `maxOf2` did not compile.")

# ------------------------------------------------------------------ part 4
K_WHERE = cut(f"{P}/WhereDemo.kt", "/** Two bounds at once", "fun <T> clampToZero")
J_WHERE = cut(f"{J}/WhereDemoJava.java", "static <T extends CharSequence & Comparable<T>>", "static <T extends Number & Comparable<T>> T clampToZero")

S3 = """Use a `where` clause when one type parameter needs two bounds. The angle brackets of Kotlin hold one bound at most. The `where` clause goes after the return type, and it lists each bound.

`WhereDemo` has two functions with two bounds each:

""" + pair(K_WHERE, J_WHERE) + """

`sortedLabel` needs `.length` from `CharSequence`, and `<` from `Comparable<T>`. Java writes the two bounds in the angle brackets, with `&`. The demo printed:

```text
fig (3) then kiwi (4)
lime (4) then plum (4)
7
```

Does a `StringBuilder` pass? Yes: the second line comes from two `StringBuilder` values. A `StringBuilder` is a `CharSequence`, and it has a natural order too.

`sortedLabel(42, 7)` does not pass. An `Int` has an order, and it is not a `CharSequence`. The build stopped with three errors, and this is the one to read:

```text
e: .../WhereDemo.kt:16:25 Argument type mismatch: actual type is 'Int', but 'CharSequence' was expected.
```

A type argument must pass each bound.

Two rules limit the bounds:

1. One bound at most can be a class. A class has one superclass, so no type is a `Number` and an `Exception` at the same time. The wrong line `numberOrError` stopped with `Only one of the upper bounds can be a class.`
2. Java wants the class first. `<T extends Comparable<T> & Number>` stopped with `error: interface expected here`. Kotlin accepts the two orders: `clampToZero` has the interface first, and it compiles.

Each bound shuts callers out. Ask only for the members that the body uses.

Next action: run the box below, and predict which of the three calls compile."""

def fig3(wide):
    label = ("Two types come to the two bounds of sortedLabel. A StringBuilder passes the bound CharSequence and the bound Comparable, and the call compiles. "
             "An Int stops at the bound CharSequence, and the call is refused.")
    if wide:
        s = Svg(700, 136, label)
        s.card(206, 8, 144, 120, "CharSequence", "acc", sub="for .length").card(402, 8, 144, 120, "Comparable<T>", "sky", sub="for a < b")
        s.card(10, 8, 144, 44, "StringBuilder", "peach").card(10, 84, 144, 44, "Int", "peach")
        for x in (154, 350, 546):
            s.line(x + 7, 30, x + 45, 30, "ln", True)
        s.card(598, 8, 92, 44, "compiles", "mint", "lbl sm").card(598, 84, 92, 44, "refused", "ghost", "cap mute")
        stop(s, 161, 106, 192, 106)
        return s.svg()
    s = Svg(340, 252, label)
    s.card(10, 4, 152, 40, "StringBuilder", "peach").card(178, 4, 152, 40, "Int", "peach")
    s.card(10, 74, 320, 46, "CharSequence", "acc", sub="for .length").card(10, 144, 320, 46, "Comparable<T>", "sky", sub="for a < b")
    s.line(86, 50, 86, 68, "ln", True).line(86, 125, 86, 139, "ln", True).line(86, 195, 86, 209, "ln", True)
    stop(s, 254, 50, 254, 64)
    s.card(10, 214, 152, 34, "compiles", "mint").card(178, 214, 152, 34, "refused", "ghost", "cap mute")
    return s.svg()
FIG3 = figure("A type must pass each bound: a `StringBuilder` passes the two, and an `Int` stops at the first one",
              "The two bounds of `sortedLabel`, and two types that come to them.",
              fig3(True), fig3(False),
              "From `WhereDemo` on the test Mac, with OpenJDK 25.0.5. `sortedLabel(42, 7)` gave `actual type is 'Int', but 'CharSequence' was expected.` An `Int` passes the second bound alone.")

# ------------------------------------------------------------------ part 5
K_NULL = cut(f"{P}/NullBoundDemo.kt", "/** A small cache", "fun <T : Any> orElse")
J_NULL = cut(f"{J}/NullBoundDemoJava.java", "static class Cache<K, V>", "// null has one meaning here") + "\n}"

S4 = """Put the bound `Any` on a type parameter when `null` must have one meaning in your API. `Any` is the type of each value that is not null. So `T : Any` shuts out each nullable type argument, such as `String?`.

`NullBoundDemo` has a cache with no bound, and the same cache with the bound:

""" + pair(K_NULL, J_NULL) + """

`get` returns `V?`, and `null` means "no entry". Is that true each time? The demo makes a `Cache<String, String?>`. It stores `null` for the apples, with the meaning "we checked the apples: no problem". It printed:

```text
apples -> null
figs -> null
```

The apples have a stored null, and the figs have no entry. The caller sees the same `null` two times.

With `SafeCache<K : Any, V : Any>`, the type argument `String?` does not pass:

```text
e: .../NullBoundDemo.kt:36:33 Type argument is not within its bounds: type parameter 'V (of class SafeCache<K : Any, V : Any>)' must be subtype of 'Any', but actual: 'String?'.
```

And `safe.put("pears", null)` stopped with `Null cannot be a value of a non-null type 'String'.` So a `null` from `get` has one meaning: no entry. For the safe cache, the demo printed `apples -> none` and `figs -> null`.

The bound helps a function too. `orElse` takes a `T?`, and returns a `T`. The difference has a meaning only because `T` is not nullable. `val variety: String = orElse(null, "Gala")` compiles, and the demo printed `orElse -> Gala`.

Java has no such bound. A Java type parameter accepts `null` each time: `describe(null)` compiled in the first part. The nearest tool is a check at run time. The Java `SafeCache` calls `Objects.requireNonNull` in `put`. With `safe.put("pears", null)`, the Java twin compiled, and the run then threw `NullPointerException: no null values` in `put`, line 19.

Next action: run the box below, and find the two lines that print the same `null`."""

def cache(safe):
    """Two keys in a cache, and the answer of get for each one."""
    def draw(s, x, y):
        s.card(x, y, 148, 46, "apples", "lilac", sub="stored: none" if safe else "stored: null").card(x + 172, y, 148, 46, "figs: no entry", "ghost", "cap mute")
        if safe:
            s.line(x + 74, y + 52, x + 74, y + 80, "ln", True).line(x + 246, y + 52, x + 246, y + 80, "ln", True)
            s.card(x, y + 86, 148, 36, "none", "mint").card(x + 172, y + 86, 148, 36, "null", "stone")
        else:
            s.line(x + 84, y + 52, x + 122, y + 80, "ln", True).line(x + 236, y + 52, x + 198, y + 80, "ln", True)
            s.card(x + 86, y + 86, 148, 36, "null", "acc")
        s.text(x + 160, y + 148, "null means: no entry" if safe else "null has two meanings", "cap")
    return draw
L4 = ("A comparison of two caches with the same two keys. In the Cache of String to nullable String, the apples have a stored null and the figs have no entry, and get gives the same null for the two. "
      "In the SafeCache, the apples have the stored value none, and only the figs give null.")
V4 = [("Cache<String, String?>", cache(False)), ("SafeCache<String, String>", cache(True))]
FIG4 = figure("With no bound, a stored null and a missing entry give the same `null`",
              "Two keys in each cache, and what `get` gives back for each key.",
              compare(L4, 154, *V4), compare(L4, 154, *V4, wide=False),
              "From one run of `NullBoundDemo` on the test Mac. With the bound `V : Any`, the type `SafeCache<String, String?>` did not compile.")

# ------------------------------------------------------------------ worked example
W_K0 = cut(f"{P}/SpanDemo.kt", "// class LooseSpan", "// class LooseSpan").replace("// ", "", 1)
W_J0 = cut(f"{J}/SpanDemoJava.java", "// static class LooseSpan", "// static class LooseSpan").replace("// static ", "", 1)
W_K1 = cut(f"{P}/SpanDemo.kt", "class Span<T : Comparable<T>>", "operator fun contains") + "\n}"
W_J1 = cut(f"{J}/SpanDemoJava.java", "static class Span<T extends", "return start.compareTo(value) <= 0 && value") + "\n    }\n}"
W_K2 = cut(f"{P}/SpanDemo.kt", "val frontShelf", "println(\"270 g")
W_J2 = cut(f"{J}/SpanDemoJava.java", "Span<Integer> frontShelf", "System.out.println(\"270 g")
W_K3 = cut(f"{P}/SpanDemo.kt", "try {", "println(\"IllegalArgumentException") + "\n}\n\n// the wrong move\n// val mixed = Span(1, \"z\")"
W_J3 = cut(f"{J}/SpanDemoJava.java", "try {", "System.out.println(\"IllegalArgumentException") + "\n}\n\n// the wrong move\n// Span<Integer> mixed = new Span<>(1, \"z\");"
assert "val mixed = Span(1, \"z\")" in read(f"{lab}/demo/{P}/SpanDemo.kt") and "Span<Integer> mixed = new Span<>(1, \"z\");" in read(f"{lab}/demo/{J}/SpanDemoJava.java")

# ------------------------------------------------------------------ compare, drill
D_K = """fun <T : Comparable<T>> largest(items: List<T>): T = TODO()

fun <T> trimAndSort(items: List<T>): List<T>
    where T : CharSequence, T : Comparable<T> = TODO()

class Registry<K : Any, V : Any>"""
D_J = """class Signatures {
    static <T extends Comparable<T>> T largest(List<T> items) { return null; }

    static <T extends CharSequence & Comparable<T>> List<T> trimAndSort(List<T> items) { return null; }

    // Java has no bound for "not null": the nearest tool is a check at run time
    static class Registry<K, V> {
        void put(K key, V value) {
            Objects.requireNonNull(key);
            Objects.requireNonNull(value);
        }
    }
}"""

# ------------------------------------------------------------------ the record
L = {
 "id": "gen-02",
 "format": 2,
 "title": "Bounds and constraints: upper bounds, where, T : Any",
 "minutes": 60,
 "goal": "By the end, you can put an upper bound, a `where` clause or `T : Any` on a type parameter. For each one, you can say what the body can do and which callers it shuts out. You can read the Java forms `extends` and `&`.",
 "before": [
  {"id": "gen-01", "idea": "`class Box<T>` has a blank that each user fills with a type argument, and the compiler checks each use."}
 ],
 "warmup": {
  "q": "The function is `fun <T> lengthOf(x: T) = x.length`. Each caller in your program passes a `String`. Does the function compile?",
  "options": ["Yes, because each caller passes a `String`", "Yes, with a warning about an unchecked call", "No: the compiler prints `Unresolved reference 'length'`", "Yes, and it throws when a later caller passes an `Int`"],
  "answer": 2,
  "why": "This is the first wrong line of `UnboundedDemo`, and Kotlin 2.4.21 printed `Unresolved reference 'length'.` on the test Mac. The compiler does not look at the callers. It checks the body for each type that a caller can pick, and an `Int` has no length."
 },
 "sections": [
  {"h": "A type parameter with no bound can do only what `Any?` can do", "body": S0, "figure": FIG0,
   "try": {"title": "Find the limit of a plain T", "minutes": 3,
    "steps": ["Run the command of the box from the `labs` folder, and read the four lines.",
              "Remove the slashes of `lengthOf`, and run. Then put them back.",
              "Do the same with `bigger`, and then with the two wrong lines of the Java twin."],
    "code": demo("UnboundedDemo"),
    "expect": "The demo prints `value=Gala, hash=2211823`, `value=180, hash=180`, `value=null, hash=0` and `a plain null prints as null`. `lengthOf` gives `Unresolved reference 'length'.` `bigger` gives a message about `fun String.compareTo`.\n\nThe Java twin prints the same three first lines. Its wrong lines give `error: cannot find symbol`, with `symbol: method length()` and `symbol: method compareTo(T)`. From Kotlin 2.4.21 and OpenJDK 25.0.5 on the test Mac."}},
  {"h": "An upper bound shuts callers out, and gives the body more", "body": S1, "figure": FIG1,
   "refs": [{"title": "Generics: upper bounds (Kotlin documentation)", "url": "https://kotlinlang.org/docs/generics.html#upper-bounds", "kind": "docs"}],
   "try": {"title": "Put a sign on the door", "minutes": 4,
    "steps": ["Run the command of the box, and read the three lines.",
              "Remove the slashes of `heavier(\"Gala\", \"Fuji\")`, and run. Then put them back.",
              "Do the same with the `Pebble` line, and then with `val lost`.",
              "Do the three wrong lines of the Java twin."],
    "code": demo("HeavierDemo"),
    "expect": "The demo prints `heavier: Apple(name=Gala, grams=180)`, the same apple for `heavierFruit`, and the same apple for an apple and a lemon. The wrong lines give `actual type is 'String', but 'Fruit' was expected.`, `actual type is 'Pebble', but 'Fruit' was expected.` and `expected 'Apple', actual 'Fruit'.`\n\nThe Java twin gives `inference variable T has incompatible bounds` two times, and then `incompatible types: Fruit cannot be converted to Apple`."}},
  {"h": "`T : Comparable<T>` lets the body compare two values", "body": S2, "figure": FIG2,
   "refs": [{"title": "Interface Comparable (Java SE 21 API)", "url": "https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/lang/Comparable.html", "kind": "docs"}],
   "try": {"title": "Ask for a natural order", "minutes": 4,
    "steps": ["Run the command of the box, and read the five lines.",
              "Remove the slashes of `maxOf2(1, \"a\")`, and run. Then put them back.",
              "Do the same with the call that has two apples.",
              "In the Java twin, do the same with `LocalDate later`."],
    "code": demo("MaxDemo"),
    "expect": "The demo prints `180`, `Gala`, `2026-11-02`, `Grams(value=180)` and `Apple(name=Gala, grams=180)`. `maxOf2(1, \"a\")` gives `actual type is 'String', but 'Int' was expected.` The two apples give `Cannot infer type for type parameter 'T'`, and then `actual type is 'Apple', but 'Comparable<...>' was expected.`\n\nIn the Java twin, `LocalDate later` gives `inference variable T has incompatible bounds`, with `equality constraints: ChronoLocalDate`."}},
  {"h": "A `where` clause gives one type parameter two bounds", "body": S3, "figure": FIG3,
   "refs": [{"title": "Bounded type parameters (The Java Tutorials)", "url": "https://docs.oracle.com/javase/tutorial/java/generics/bounded.html", "kind": "read"}],
   "try": {"title": "Predict which calls pass two bounds", "minutes": 4,
    "steps": ["Read `WhereDemo.kt`, and write which of the calls in `main` compile.",
              "Run the command of the box, and read the three lines.",
              "Remove the slashes of `sortedLabel(42, 7)`, and run. Then put them back.",
              "Do the same with `numberOrError`, and then with `classSecond` in the Java twin."],
    "code": demo("WhereDemo"),
    "expect": "The demo prints `fig (3) then kiwi (4)`, `lime (4) then plum (4)` and `7`. `sortedLabel(42, 7)` gives `actual type is 'Int', but 'CharSequence' was expected.` `numberOrError` gives `Only one of the upper bounds can be a class.`\n\nThe Java twin prints the same three lines. `classSecond` and `numberOrError` each give `error: interface expected here`."}},
  {"h": "`T : Any` keeps null out of the type argument", "body": S4, "figure": FIG4,
   "refs": [{"title": "Null safety (Kotlin documentation)", "url": "https://kotlinlang.org/docs/null-safety.html", "kind": "docs"}],
   "try": {"title": "Give null one meaning", "minutes": 4,
    "steps": ["Run the command of the box, and find the two lines that print `null` for the first cache.",
              "Remove the slashes of `val bad`, and run. Then put them back.",
              "Do the same with `safe.put(\"pears\", null)`.",
              "In the Java twin, remove the slashes of `safe.put(\"pears\", null);`, and run."],
    "code": demo("NullBoundDemo"),
    "expect": "The demo prints `apples -> null`, `figs -> null`, `apples -> none`, `figs -> null` and `orElse -> Gala`. `val bad` gives `Type argument is not within its bounds`, with `must be subtype of 'Any', but actual: 'String?'`. `safe.put(\"pears\", null)` gives `Null cannot be a value of a non-null type 'String'.`\n\nThe Java twin compiles with its wrong line. The run prints the four lines, and then `NullPointerException: no null values`."}}
 ],
 "analogy": "Picture a door of the storeroom with a sign: fruit only. A person with a hammer does not pass. The person behind the door can put each item on the scales, because each item is a fruit.\n\nThe sign is the bound, `T : Fruit`. The person with the hammer is a caller that the bound shuts out. The scales are the body of the function, which can read `grams`. A second sign on the same door is a `where` clause: an item must pass each sign.\n\nThe picture breaks at the check. A person at a real door looks at the item. The compiler reads only the declared types: `HeavierDemo` turned a `Pebble` away, with a name and a weight, because the class does not say `Fruit`.",
 "in_your_world": "You meet a bound each time a library sorts or compares. The wrong line `listOf(...).sorted()` in `MaxDemo` stopped for two apples, and the message printed the signature: `fun <T : Comparable<T>> Iterable<T>.sorted(): List<T>`. You meet `T : Any` in a cache, a registry or a result type, where `null` means \"no value\". In a review, read each bound and ask one question: does the body use it?",
 "mistake": "The usual mistake is to drop the type parameter and to take the bound as the parameter type: `fun heavierFruit(a: Fruit, b: Fruit): Fruit`. It looks the same, and two apples in give a `Fruit` out. In `HeavierDemo`, `val lost: Apple = heavierFruit(...)` stopped with `expected 'Apple', actual 'Fruit'`, and the next step is a cast at each caller. Keep the `T` when the type of the result depends on the type of an argument: `fun <T : Fruit> heavier(a: T, b: T): T`.",
 "compare": {
  "title": "Two bounds in the two languages",
  "java": {"title": "WhereDemoJava.java", "src": J_WHERE},
  "kotlin": {"title": "WhereDemo.kt", "src": K_WHERE},
  "note": "The model is the same: each bound shuts callers out, and gives the body the members of one type. The two demos printed the same three lines.\n\nThree things differ. Kotlin writes one bound in the angle brackets, and two bounds in a `where` clause. Java writes each bound after `extends`, with `&`, and wants the class first: `Comparable<T> & Number` gave `interface expected here`. And Java has no bound for \"not null\": its nearest tool is `Objects.requireNonNull`, a check at run time."
 },
 "worked": {
  "title": "Make a range that works for each type with an order",
  "steps": [
   {"say": "The shop needs a range with two ends: weights from 150 g to 250 g, or the days of a sale. Start with a plain `T`. The body compares `start` with a value, and the build stops. Kotlin printed the same odd message about `fun String.compareTo`, and javac printed `symbol: method compareTo(T)`. A plain `T` has no order.",
    "code": W_K0, "lang": "kotlin", "alt_code": W_J0, "alt_lang": "java"},
   {"say": "Say what the body needs: an order. So the bound is `Comparable<T>`. Now `<=` compiles, and the `init` block can check that the start is not after the end. The Java twin has the bound `Comparable<? super T>`, so that a `LocalDate` passes.",
    "code": W_K1, "lang": "kotlin", "alt_code": W_J1, "alt_lang": "java"},
   {"say": "Use the class for three types. `SpanDemo` printed `180 g on the front shelf: true`, `4 November in the sale: true` and `270 g between 150 g and 250 g: false`. One class does the work for an `Int`, a `LocalDate` and your own `Grams`.",
    "code": W_K2, "lang": "kotlin", "alt_code": W_J2, "alt_lang": "java"},
   {"say": "Check the two limits. A start after the end is a check at run time: the demo printed `IllegalArgumentException: start b is after end a`. Two ends of different types are a compile error. `Span(1, \"z\")` stopped with `actual type is 'String', but 'Int' was expected.` The Java twin stopped with `cannot infer type arguments for Span<>`.",
    "code": W_K3, "lang": "kotlin", "alt_code": W_J3, "alt_lang": "java"}
  ]
 },
 "lab": {
  "title": "Write maxOfAll, a Window, shortestLabel and coalesce with bounds",
  "minutes": 15,
  "files": [f"{lab}/main/kotlin/workbench/generics/l02/Bounds.kt", f"{lab}/main/kotlin/workbench/generics/l02/Window.kt"],
  "run": "./gradlew :generics:test --tests 'workbench.generics.l02.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, all nine failed.",
   "In `Bounds.kt`, write `maxOfAll` with a loop and `>`. It throws `IllegalArgumentException` for an empty list.",
   "In `Window.kt`, add the `require` in `init`. Then write `contains`, `clamp` and `overlaps` with `<`, `<=` and `>`.",
   "Write `shortestLabel`: `.length` comes from one bound, and `<` from the other one.",
   "Write `coalesce`, and run the tests again. One test assigns its result to a plain `String`."
  ],
  "hints": [
   "`require(condition) { \"message\" }` throws `IllegalArgumentException` when the condition is false.",
   "Two windows do not overlap when one ends before the other one starts: `endInclusive < other.start || other.endInclusive < start`. Negate that.",
   "In `coalesce`, `if (value != null) return value` changes the type of `value` from `T?` to `T`."
  ],
  "done_when": "All nine tests in `BoundsTest` pass."
 },
 "drill": {
  "title": "Write three signatures with bounds from memory",
  "minutes": 4,
  "prompt": "Close this page. Write only the signatures, with no bodies. One: a function `largest` that returns the largest item of a `List<T>`, for each `T` with a natural order. Two: a function `trimAndSort` that takes a `List<T>`, where `T` is a `CharSequence` and has a natural order. Three: a class `Registry` with a key type and a value type that are not nullable. Then write them in Java.",
  "answer": {"lang": "kotlin", "src": D_K, "alt": {"lang": "java", "title": "Signatures.java", "src": D_J}}
 },
 "recap": [
  "A `T` with no bound stands for each type, so the body can use only the members of `Any?`, such as `toString` and `hashCode`.",
  "An upper bound such as `T : Fruit` shuts out each type that is not a `Fruit`, and lets the body read `grams`. Two apples in still give an `Apple` out.",
  "`T : Comparable<T>` gives the body `compareTo`, so `a > b` compiles. A type with no natural order needs a `Comparator`.",
  "Two bounds go in a `where` clause, and a type argument must pass each one. One bound at most is a class. Java writes `<T extends A & B>`, with the class first.",
  "`T : Any` shuts out nullable type arguments, so a `T?` in your API means \"no value\" and nothing more. A Java type parameter accepts `null` each time."
 ],
 "quiz": [
  {"q": "The function is `fun <T : Comparable<T>> maxOf2(a: T, b: T): T`. Which pair of arguments does the compiler reject?",
   "options": ["Two `Int` values, 180 and 150", "Two `LocalDate` values, 2 November and 30 October 2026", "Two `Apple` values, where `Apple` is a plain data class", "Two `Grams` values, where the class `Grams` implements `Comparable<Grams>`"],
   "answer": 2,
   "why": "A plain data class has no natural order, so it does not pass the bound. `MaxDemo` stopped with `actual type is 'Apple', but 'Comparable<...>' was expected`. The demo printed a result for the three other pairs. For apples, pass a `Comparator`, as `maxWith` does."},
  {"q": "A function `cheaper(a: Fruit, b: Fruit): Fruit` returns one of its two arguments. A caller writes `val pick: Apple = cheaper(gala, fuji)` with two apples. What does the Kotlin compiler say?",
   "options": ["Initializer type mismatch: expected 'Apple', actual 'Fruit'", "Nothing: two apples went in, so the result is an `Apple`", "Argument type mismatch: actual type is 'Apple', but 'Fruit' was expected", "Nothing, and the line throws a `ClassCastException` when it runs"],
   "answer": 0,
   "why": "The return type says `Fruit`, and the compiler does not look in the body. `HeavierDemo` gave this message for `heavierFruit`. With `fun <T : Fruit> cheaper(a: T, b: T): T`, two apples in give an `Apple` out."},
  {"q": "A function has the clause `where T : CharSequence, T : Comparable<T>`. Which statement about its type arguments is correct?",
   "options": ["`Int` passes, because it has a natural order", "`StringBuilder` passes, because it passes each bound", "`List<String>` passes, because its elements are text", "Each type passes: a `where` clause is a note for the reader, and the compiler does not check it"],
   "answer": 1,
   "why": "A type argument must pass each bound. `WhereDemo` printed `lime (4) then plum (4)` for two `StringBuilder` values. `sortedLabel(42, 7)` stopped with `actual type is 'Int', but 'CharSequence' was expected.`"},
  {"q": "A `Cache<String, LocalDate?>` stores `null` for a crate that nobody checked. Its `get` returns `V?`. A caller runs `cache.get(\"figs\")`, and gets `null`. What does the caller know?",
   "options": ["That the cache has no entry for the figs, because `null` means \"no entry\"", "That nobody checked the figs, because the cache holds a stored `null` for them", "One of the two, with no way to tell", "That the cache is empty, because `get` returns `null` only for an empty cache"],
   "answer": 2,
   "why": "`NullBoundDemo` printed `apples -> null` for a stored null, and `figs -> null` for a missing entry. With `V : Any`, the type argument `LocalDate?` does not compile, and a `null` from `get` has one meaning."},
  {"q": "You write `val probe: Int = mapOf(\"apple\" to 40, \"mango\" to 250L)` to see the inferred type. Which type does the message of Kotlin 2.4.21 print?",
   "options": ["`Map<String, Int>`", "`Map<String, Any>`", "`Map<String, Number>`", "`Map<String, Long>`"],
   "answer": 3,
   "why": "Kotlin saw the `Long` value `250L`, and made the literal `40` a `Long` too. The probe in `InferenceDemo` printed `Map<String, Long>` on the test Mac.",
   "from": "gen-01"}
 ],
 "flashcards": [
  {"front": "What can the body do with a value of a plain type `T`?", "back": "Only what `Any?` can do: `toString`, `hashCode`, `==`. The value can be `null`."},
  {"front": "What does `<T : Fruit>` say, and how does Java write it?", "back": "`T` is `Fruit` or a subtype of it, so the body can use the members of `Fruit`. Java: `<T extends Fruit>`."},
  {"front": "Why `fun <T : Fruit> heavier(a: T, b: T): T`, and not two `Fruit` parameters?", "back": "With `T`, two apples in give an `Apple` out. With `Fruit`, the result is a `Fruit`, and the caller needs a cast."},
  {"front": "How do you read `T : Comparable<T>`?", "back": "A `T` can be compared with a second `T`. The body can use `compareTo`, and so `<` and `>`."},
  {"front": "How do you write two bounds, in Kotlin and in Java?", "back": "Kotlin: `where T : CharSequence, T : Comparable<T>`. Java: `<T extends CharSequence & Comparable<T>>`, with a class first."},
  {"front": "What does `T : Any` shut out?", "back": "Each nullable type argument, such as `String?`. A `T?` in the API then means \"no value\" and nothing more."}
 ],
 "terms": [
  {"term": "Bound", "plain": "A condition on a type parameter. It shuts out some type arguments, and gives the body more members."},
  {"term": "Upper bound", "plain": "`T : Fruit` or `T extends Fruit`: `T` must be `Fruit` or a subtype of it."},
  {"term": "Default bound", "plain": "The bound of a `T` with no written bound: `Any?` in Kotlin, `Object` in Java."},
  {"term": "Natural order", "plain": "The order that a type gives its own values with `compareTo`, such as the order of numbers."},
  {"term": "Recursive bound", "plain": "A bound that names its own type parameter, such as `T : Comparable<T>`."},
  {"term": "Comparator", "plain": "An object that compares two values. The caller passes it when a type has no natural order."},
  {"term": "where clause", "plain": "The place for two or more bounds of one type parameter in Kotlin. Java uses `&`."},
  {"term": "T : Any", "plain": "The bound that shuts out nullable type arguments."}
 ],
 "explain_back": {
  "prompt": "A person on your team asks: \"I only pass fruit to my generic function. Why can the body not read `grams`?\" Answer, and say what a bound changes for the caller and for the body.",
  "answer": "The compiler does not look at the callers. It checks the body one time, for each type that fits the label, and a plain `T` can be an `Int` or `null`. So the body can use only the members of `Any?`. A bound, `T : Fruit`, is a sign on the door. For the caller, it shuts out each type that is not a `Fruit`: `heavier(\"Gala\", \"Fuji\")` stopped with `actual type is 'String', but 'Fruit' was expected`. For the body, it gives the members of `Fruit`, so `a.grams` compiles. The result keeps the type of the argument: two apples in give an `Apple` out."
 },
 "deeper": {
  "minutes": 8,
  "body": "Why does Kotlin need no second `maxOf2` for a `LocalDate`? Build the demos, and run this command from the `labs` folder: `javap -cp generics/build/classes/kotlin/demo workbench.generics.l02.demo.MaxDemoKt`. On the test Mac, it printed:\n\n```text\npublic static final <T extends java.lang.Comparable<? super T>> T maxOf2(T, T);\n```\n\nThe Kotlin source says `Comparable<T>`, and the class file says `Comparable<? super T>`. That is the bound of the second Java version. Kotlin declares its `Comparable` with the word `in`, and the lesson on contravariance explains that word.\n\nThe JDK writes that bound by hand. The last wrong line of `MaxDemoJava` calls `Collections.max` with two apples. It stopped with `no suitable method found for max(List<Apple>)`, and javac printed the bound of the method: `T#1 extends Object,Comparable<? super T#1>`.\n\nThe bound is what stays in the class file. `javap -s` on `HeavierDemoKt` printed this descriptor for `heavier`: `(Lworkbench/generics/l02/demo/Fruit;Lworkbench/generics/l02/demo/Fruit;)Lworkbench/generics/l02/demo/Fruit;`. Each `T` is a `Fruit` there.\n\nThe Kotlin compiler puts the class first for Java. `clampToZero` has `Comparable<T>` and then `Number` in the source, and javap printed `<T extends java.lang.Number & java.lang.Comparable<? super T>>`.\n\nA type parameter with a type parameter as its bound takes no second bound. The last wrong line of `WhereDemo.kt` has `where U : T, U : Comparable<U>`, and it stopped with `Type parameter cannot have any other bounds if it's bounded by another type parameter.`\n\nThe type of a plain `null` has a name. The probe `val probe: Int = nothing` in `UnboundedDemo.kt` printed `expected 'Int', actual 'Nothing?'`. And the fourth wrong line of `HeavierDemo.kt` shows the `T` of a call with an apple and a lemon: its message printed `actual 'Fruit'`."
 },
 "sources": [
  {"title": "Generics: upper bounds (Kotlin documentation)", "url": "https://kotlinlang.org/docs/generics.html#upper-bounds"},
  {"title": "Bounded type parameters (The Java Tutorials)", "url": "https://docs.oracle.com/javase/tutorial/java/generics/bounded.html"},
  {"title": "Null safety (Kotlin documentation)", "url": "https://kotlinlang.org/docs/null-safety.html"},
  {"title": "Interface Comparable (Java SE 21 API)", "url": "https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/lang/Comparable.html"}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/gen02_stage.py)
from gen02_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/gen-02.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
