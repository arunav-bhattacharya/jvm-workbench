"""Lesson gen-11, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/gen-11.py

Each output and each compiler message in this lesson comes from a run or a compile of a lab demo on the test Mac
(Apple M2 Max, 12 cores, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21, Gradle with --offline). The runs are listed in
brief/retrofit/gen-11.md. A line that says "Not run on the test Mac" gives a fact that was read in a source.
"""
import json, pathlib, sys, textwrap
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, compare, figure

lab = "labs/generics/src"
P = "kotlin/workbench/generics/l11/demo"
J = "java/workbench/generics/l11/demo"
read = lambda p: (ROOT / p).read_text()
run = lambda cls: f"./gradlew :generics:demo -Pmain=workbench.generics.l11.demo.{cls}"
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
# ------------------------------------------------------------------ part 1
K_EI = cut(f"{P}/EitherDemo.kt", "sealed interface Either", "data class Right") + "\n}\n\n" + cut(f"{P}/EitherDemo.kt", "fun <L, R, L2>", "is Either.Right -> this") + "\n}"
J_EI = cut(f"{J}/EitherDemoJava.java", "sealed interface Either", "record Right") + "\n\nstatic <L, R, L2> Either<L2, R> mapLeft(Either<L, R> e, Function<? super L, ? extends L2> f) {\n    return switch (e) {\n        case Left<L, R> l -> new Left<>(f.apply(l.value()));\n        case Right<L, R> r -> new Right<>(r.value());        // a new object\n    };\n}"

S0 = """Give a result type two parameters with `out`, and put `Nothing` on the empty side. Then one object fits each result type, and you return it as it is.

The shop checks each delivery note. The check gives a problem, or it gives a good value. A type for "one of two" is often called `Either`. `Left` holds the problem, and `Right` holds the value:

""" + pair(K_EI, J_EI) + """

An `Either` only gives its values, so `out` is correct for the two parameters. A `Right` has no problem in it, so its `L` is `Nothing`, the type with no values.

Now read `is Either.Right -> this`. The function must return an `Either<L2, R>`, for any `L2`. A `Right<R>` is an `Either<Nothing, R>`. `Nothing` is a subtype of `L2`, and `L` has `out`, so the `Right` is already an `Either<L2, R>`.

Java has no `Nothing` and no `out`, so its `mapLeft` makes a new `Right`. The two demos asked "the same object?". On the test Mac (Apple M2 Max, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21), Kotlin printed `true`, and Java printed `false`.

With `out`, an `Either<String, Long>` is also an `Either<Any, Number>`. So a function that prints each problem and each number takes it.

The word `sealed` helps the caller. The direct subclasses must be in the same package (Kotlin documentation), so the compiler knows them all. It finds a `when` that does not read the problem:

```text
e: .../EitherDemo.kt:34:16 'when' expression must be exhaustive. Add the 'is Right<*>' branch or an 'else' branch.
```

When do you use an `Either`, and when an exception? Use the `Either` when the caller has something to do with the problem. The problem is then in the signature, and each reader of the code sees it.

Next action: run the box below, and count the errors when the `out` words are gone."""

def right(same):
    """The argument and the result of mapLeft for a Right, and the object or the objects that they point to."""
    def draw(s, x, y):
        s.card(x, y, 148, 34, "the argument", "sky").card(x + 172, y, 148, 34, "the result", "sky")
        if same:
            s.line(x + 84, y + 41, x + 124, y + 77, "ln", True).line(x + 236, y + 41, x + 196, y + 77, "ln", True)
            s.card(x + 86, y + 84, 148, 48, "one Right", "acc", sub="its L is Nothing")
        else:
            s.line(x + 74, y + 41, x + 74, y + 77, "ln", True).line(x + 246, y + 41, x + 246, y + 77, "ln", True)
            s.card(x, y + 84, 148, 48, "a Right", "lilac", sub="its L is fixed").card(x + 172, y + 84, 148, 48, "a new Right", "lilac", sub="with a new L")
    return draw
L0 = ("A comparison of mapLeft for a Right in two languages. In Kotlin, the argument and the result are one object, because its L is Nothing. "
      "In Java, the argument and the result are two objects: mapLeft makes a new Right.")
V0 = [("Kotlin", right(True)), ("Java", right(False))]
FIG0 = figure("Kotlin returns the same `Right`, and Java makes a new one",
              "A `Right` goes into `mapLeft`. An arrow goes from a name to the object that it points to.",
              compare(L0, 134, *V0), compare(L0, 134, *V0, wide=False),
              "From `EitherDemo` and `EitherDemoJava` on the test Mac: `same object? true`, and `false`. For a `Left`, the two languages make a new object.")

# ------------------------------------------------------------------ part 2
K_DC = cut(f"{P}/StoreroomDemo.kt", "interface DisplayCase", "interface DisplayCase") + "\n\n" + cut(f"{P}/StoreroomDemo.kt", "interface Storeroom", "fun save") + "\n}\n\n" + cut(f"{P}/StoreroomDemo.kt", "fun printAll", "for (item") + "\n}"
J_DC = cut(f"{J}/StoreroomDemoJava.java", "interface DisplayCase", "interface DisplayCase") + "\n\n" + cut(f"{J}/StoreroomDemoJava.java", "static void printAll", "for (Item") + "\n}"

S1 = """Put the functions that only give a `T` into an interface of their own, and write `out` there. Readers take the small interface, and writers take the full one.

The storeroom of the shop keeps suppliers and crates. You save an item, and you list the items. So the storeroom takes a `T` and gives a `T`, and it can have no `out`. That is a problem for the stock check. It only reads, and it wants to read each kind of item.

A glass display case shows the way. You can see the fruit, and you cannot put fruit in:

""" + pair(K_DC, J_DC) + """

`findAll` only gives a `T`, so the compiler accepts `out` on `DisplayCase`. `save` takes a `T`, so `Storeroom` has no `out`. But each storeroom is a `DisplayCase` too, because of the line `: DisplayCase<T>`.

On the test Mac, one function `printAll` read the suppliers, the crates and a full storeroom:

```text
suppliers:
  item 2
  item 7
crates:
  item c-1
the storeroom, through its display case:
  item 9
```

The full storeroom is as safe as before. An attempt to use it as a storeroom of each item stopped with:

```text
e: .../StoreroomDemo.kt:37:46 Initializer type mismatch: expected 'Storeroom<Item<Long>, Long>', actual 'Storeroom<Supplier, Long>'.
```

And that is correct. Through such a variable, `save` accepts a different item, and it goes in between the suppliers.

In Java, an interface has no `out`. So each reader writes `? extends` in its own signature. One reader that forgets it takes only one kind of storeroom.

How do you find the half that reads? Look at each function, and ask where the `T` is. Is it only in a result? Then the function can go into the display case. Is it in a parameter? Then it stays in the full type.

Next action: run the box below, and then remove the `out`."""

def fig1(wide):
    label = ("One storeroom with two halves. The half DisplayCase with out T has findAll: items come out to the reader, printAll. "
             "The function save takes a T, and it is only in the full Storeroom: an item goes in from a writer.")
    s = Svg(700, 180, label) if wide else Svg(340, 322, label)
    x, y, w = (210, 4, 280) if wide else (30, 78, 280)
    s.rect(x, y, w, 168, "card stone")
    s.text(x + w / 2, y + 24, "Storeroom<T>")
    s.card(x + 16, y + 38, w - 32, 54, "DisplayCase<out T>", "acc", sub="findAll(): List<T>").card(x + 16, y + 102, w - 32, 54, "save(item: T)", "lilac", sub="only in the full type")
    if wide:
        s.line(497, y + 65, 543, y + 65, "ln", True).card(550, y + 40, 140, 50, "printAll", "mint", sub="a reader")
        s.card(10, y + 104, 140, 50, "a writer", "sky", sub="has an item").line(157, y + 129, 203, y + 129, "ln", True)
        return s.svg()
    s.card(80, 4, 180, 48, "printAll", "mint", sub="a reader").line(170, 73, 170, 58, "ln", True)
    s.card(80, 270, 180, 48, "a writer", "sky", sub="has an item").line(170, 265, 170, 251, "ln", True)
    return s.svg()
FIG1 = figure("A reader gets the half that only gives items, and a writer needs the full storeroom",
              "The `Storeroom` of `StoreroomDemo` is also a `DisplayCase`. The arrows show the way of an item: out to a reader, and in from a writer.",
              fig1(True), fig1(False),
              "From `StoreroomDemo` on the test Mac, with Kotlin 2.4.21. `printAll` read the suppliers, the crates and a full storeroom through the display case.")

# ------------------------------------------------------------------ part 3
K_BB = cut(f"{P}/BellBoardDemo.kt", "class Bells", "fun ring").replace("        // adapters.add(listener)                                    // wrong line 1\n", "").replace("    // adapters.add(listener)                                    // wrong line 1\n", "") + "\n}"
assert "wrong line" not in K_BB
J_BB = cut(f"{J}/BellBoardDemoJava.java", "static final class Bells", "void ring") + "\n}"

S2 = """Put a check in front of each listener, and store the check. Do not cast the listener.

A board of bells hangs at the back door. A delivery rings the board, and each person who waits for that kind comes. In code, this is an event bus: an object that gives each event to the functions that asked for it. An event is a message that something happened. Such a function is a listener.

The board has one list, and the list is for functions that take each `Fruit`. The sign-writer takes only an `Apple`. So the listener does not fit:

```text
e: .../BellBoardDemo.kt:16:22 Argument type mismatch: actual type is '(E (of fun <E : Fruit> listen)) -> Unit', but '(Fruit) -> Unit' was expected.
```

The repair is a door with a check, in front of the sign-writer. It takes each delivery, and it lets only an apple go on. In code, it is an adapter, a small function that changes one function type into another:

""" + pair(K_BB, J_BB) + """

`safeCast` gives the fruit as an `E`, or `null`. So a lemon stops at the door, with no error.

Why not a cast? `listener as (Fruit) -> Unit` compiles with a warning, and the cast checks nothing. In `CastListenerDemo`, the apple came, and all was good. Then a lemon came:

```text
ClassCastException: class workbench.generics.l11.demo.Lemon cannot be cast to class workbench.generics.l11.demo.Apple
```

The error is in the code of the sign-writer. The mistake is in the board.

The stock-keeper counts each fruit, so his listener is a `(Fruit) -> Unit`. He can wait for apples with no change, because a function that takes each `Fruit` also takes an `Apple`.

One more rule applies when a function with `inline` stores a lambda. A lambda of an `inline` function is not an object, so you cannot put it in a list or in a pair. The word `noinline` on the parameter makes it an object. With no such word, the function `entry` of the demo gave `Illegal usage of inline parameter`.

Next action: run the box below, and find the adapter in the two languages."""

def fig2(wide):
    label = ("A flow with a check. ring gives each Fruit to the adapter. The adapter asks: is it an Apple? Yes: the sign-writer gets the Apple. "
             "No: a Lemon stops there, with no error.")
    if wide:
        s = Svg(700, 162, label)
        s.card(10, 8, 180, 50, "ring(item)", "sky", sub="each Fruit").card(260, 8, 180, 50, "is it an Apple?", "acc", sub="the adapter")
        s.card(510, 8, 180, 50, "the sign-writer", "mint", sub="gets an Apple").card(260, 106, 180, 50, "a Lemon stops", "stone", sub="no error")
        s.line(197, 33, 252, 33, "ln", True).line(447, 33, 502, 33, "ln", True).line(350, 65, 350, 98, "ln", True)
        s.text(474, 25, "yes", "cap").text(364, 86, "no", "cap", "start")
        return s.svg()
    s = Svg(340, 220, label)
    s.card(70, 4, 200, 50, "ring(item)", "sky", sub="each Fruit").card(70, 84, 200, 50, "is it an Apple?", "acc", sub="the adapter")
    s.card(10, 166, 152, 50, "the sign-writer", "mint", sub="gets an Apple").card(178, 166, 152, 50, "a Lemon stops", "stone", sub="no error")
    s.line(170, 60, 170, 77, "ln", True).line(110, 140, 110, 159, "ln", True).line(230, 140, 230, 159, "ln", True)
    s.text(100, 154, "yes", "cap", "end").text(240, 154, "no", "cap", "start")
    return s.svg()
FIG2 = figure("The adapter takes each `Fruit`, and only an `Apple` goes on",
              "The way of one delivery from the board to the sign-writer.",
              fig2(True), fig2(False),
              "From `BellBoardDemo` on the test Mac: after a lemon, the sign-writer printed no line. The check is `type.safeCast(item)?.let(listener)`.")

# ------------------------------------------------------------------ part 4
K_TK = cut(f"{P}/TypedKeysDemo.kt", "data class Key<T>", "operator fun <T> get") + "\n}\n\n" + cut(f"{P}/TypedKeysDemo.kt", "val varieties: List", "val varieties: List")
J_TK = cut(f"{J}/TypedKeysDemoJava.java", "record Key<T>", "<T> T get") + "\n}\n\n" + cut(f"{J}/TypedKeysDemoJava.java", "List<String> varieties", "List<String> varieties")

S3 = """Put the type of the value into the key. Then one container holds values of many types, and the caller writes no cast.

The shop keeps some facts about each order: the varieties, the weight of each piece, the total weight. Each fact has its own type. With a `Map<String, Any>`, each reader must cast, and a wrong cast fails at run time.

Think of a label on a drawer with two words: the name of the fact, and the type of the fact. The key of this container is such a label:

""" + pair(K_TK, J_TK) + """

`VARIETIES` is a `Key<List<String>>`. So `attrs[VARIETIES]` is a `List<String>?`, and `T` comes from the key. The demo printed `varieties = [Gala, Fuji], total = 330 g`.

The key also controls each write. `attrs[VARIETIES] = 42` stopped with:

```text
e: .../TypedKeysDemo.kt:35:24 Argument type mismatch: actual type is 'Int', but 'List<String>' was expected.
```

Java stops it too: `method set in class Attributes cannot be applied to given types`.

Why is the `KType` in the key, when the `T` is there already? The `T` is for the compiler, and it is erased. The `KType` stays at run time. Two people can use the name "weights" for two facts: the weight of each piece, and the total. With the type in the key, these are two keys. The demo printed:

```text
weights = [180, 150] and 330, equal keys? false
```

There is one unchecked cast in the container, in `get`. It is safe, because there is only one way in. `set` takes a `Key<T>` and a `T` together, so the value for a `Key<T>` is always a `T`. Write that reason in a comment next to the cast.

What does the container not check? It checks types, and not the meaning. A weight of minus 50 grams is an `Int`, so it goes in.

Next action: run the box below, and try to write a number for the varieties."""

ROWS3 = [("\"varieties\" and List<String>", "[Gala, Fuji]", "mint"), ("\"weights\" and List<Int>", "[180, 150]", "mint"), ("\"weights\" and Int", "330", "acc")]
L3 = ("A table of three keys and their values. The name varieties with the type List of String has the value Gala, Fuji. The name weights with the type List of Int has the value 180, 150. "
      "The name weights with the type Int has the value 330.")
FIG3 = figure("Two keys with the name \"weights\" keep two values",
              "Three keys of `TypedKeysDemo`: the name and the type of each one, and its value.",
              rows_fig(ROWS3, L3, True), rows_fig(ROWS3, L3, False),
              "From `TypedKeysDemo` on the test Mac: `equal keys? false`.")

# ------------------------------------------------------------------ part 5
K_LK = cut(f"{P}/LeakyKeyDemo.kt", "data class LeakyKey", "data class LeakyKey") + "\n\n" + cut(f"{P}/LeakyKeyDemo.kt", "operator fun <T> set", "operator fun <T> set") + "\n\n" + cut(f"{P}/LeakyKeyDemo.kt", "val varieties = leakyKey", "leaky[varieties] = 42")
J_LK = "// Java has no out. The same mistake is the ? extends in set.\n" + cut(f"{J}/LeakyKeyDemoJava.java", "<T> void set", "<T> void set") + "\n\n" + cut(f"{J}/LeakyKeyDemoJava.java", "leaky.set", "leaky.set")

S4 = """Do not write `out` on the `T` of a key, also when the compiler accepts it. The key controls what you write, so its type must be exact.

Look at the class `Key`. It has a name and a `KType`, and no member has the type `T`. So the compiler has no reason to stop an `out`. A person adds it, because a `Key<String>` can then go to a function that takes a `Key<Any>`:

""" + pair(K_LK, J_LK) + """

The last line writes a number for the varieties, and it compiles. Read it as the compiler reads it. `set` needs one `T` for the key and the value. The value is an `Int`. With `out`, the label "list of varieties" is also a label "anything". So `T` is `Any`, and all is good for the compiler.

The container then has 42 in the drawer for the varieties. The next read failed:

```text
42 is in the place of the varieties
ClassCastException: class java.lang.Integer cannot be cast to class java.util.List
```

The cast in `get` was safe, and now it is not. Its reason was "the value for a `Key<T>` is always a `T`", and the `out` breaks it.

With no `out`, a `Key<List<String>>` is a `Key<List<String>>`, and nothing else. The line with 42 does not compile.

So the positions in one class are not always sufficient. A key needs one more question. Does a function take this key together with a value to write? If it does, write no `out`.

This question is the last decision of the track. Here are the four designs, and the reason for each type parameter:

| Type | Its parameter | The reason |
|---|---|---|
| `Either<out L, out R>` | `out`, two times | It only gives its values. |
| `DisplayCase<out T>` | `out` | It only gives items. |
| `(E) -> Unit` | `in`, from the function type | A listener only takes. |
| `Key<T>` | no word | It controls a read and a write. |

Next action: run the box below, and then remove the `out` from `LeakyKey`."""

def stop(s, x1, y1, x2, y2):
    """A link that does not get through: a line with a bar at its end."""
    s.line(x1, y1, x2, y2)
    s.line(*((x2 - 9, y2, x2 + 9, y2) if x1 == x2 else (x2, y2 - 9, x2, y2 + 9)))
def meet(leaky):
    """The key and the value of one write must agree on one T."""
    def draw(s, x, y):
        s.card(x, y, 150, 48, "varieties", "sky", sub="the key").card(x + 170, y, 150, 48, "42", "peach", sub="the value")
        s.line(x + 75, y + 54, x + 75, y + 78, "ln", True)
        s.line(x + 245, y + 54, x + 245, y + 78, "ln", True) if leaky else stop(s, x + 245, y + 54, x + 245, y + 70)
        s.card(x, y + 84, 320, 38, "T = Any" if leaky else "T = List<String>", "acc" if leaky else "stone")
        if leaky:
            s.line(x + 160, y + 128, x + 160, y + 148, "ln", True)
            s.card(x + 50, y + 154, 220, 48, "42 is in the drawer", "bad", sub="the next read fails")
        else:
            s.card(x + 50, y + 154, 220, 48, "no write", "ghost", "cap mute")
    return draw
L4 = ("A comparison of one write with two forms of the key. With Key of T, the key for the varieties says that T is List of String, and the value 42 is stopped. "
      "With out T, the key and the value agree on T as Any, so 42 goes into the drawer, and the next read fails.")
V4 = [("Key<T>", meet(False)), ("LeakyKey<out T>", meet(True))]
FIG4 = figure("With `out`, the key and the 42 agree on `Any`, so the wrong value goes in",
              "The write `leaky[varieties] = 42` with the two forms of the key. The wide box is the one `T` that the key and the value must fit.",
              compare(L4, 204, *V4), compare(L4, 204, *V4, wide=False),
              "From `TypedKeysDemo` with its wrong line, and `LeakyKeyDemo`, on the test Mac. The read threw a `ClassCastException`.")

# ------------------------------------------------------------------ worked example
B, BJ = f"{P}/DeliveryDemo.kt", f"{J}/DeliveryDemoJava.java"

# ------------------------------------------------------------------ the record
MSG = "From Kotlin 2.4.21 and OpenJDK 25.0.5 on the test Mac. Another version can print other words."
L = {
 "id": "gen-11",
 "format": 2,
 "title": "Generics workshop: a type-safe container and event bus",
 "minutes": 60,
 "goal": "By the end, you can build four designs: a result type, a storeroom with a reading half, a board of bells and typed keys. You can say for each type parameter why it has `out`, `in` or no word.",
 "before": [
  {"id": "gen-04", "idea": "`out T` is correct when a type only gives a `T`. Then a box of apples is a box of fruit."},
  {"id": "gen-09", "idea": "`typeOf<List<String>>()` gives a `KType`, the full type. `safeCast` gives `null` for a wrong class."},
  {"id": "gen-10", "idea": "`Nothing` has no values and is a subtype of each type. A function type has `in` on its parameter."}
 ],
 "warmup": {
  "q": "`sealed interface Either<out L, out R>` has the class `Right<out R>(val value: R) : Either<Nothing, R>`. A function must return an `Either<Int, Long>`. Can it return a `Right<Long>`?",
  "options": ["No: its `L` is `Nothing`, and not `Int`", "Only with an unchecked cast", "Yes: `Nothing` is a subtype of `Int`, and `L` has `out`", "Only when the value of the `Right` is `null`"],
  "answer": 2,
  "why": "A `Right<Long>` is an `Either<Nothing, Long>`. `Nothing` is a subtype of `Int`. With `out L`, the `Either<Nothing, Long>` is then an `Either<Int, Long>`. `EitherDemo` returns a `Right` in this way."
 },
 "sections": [
  {"h": "One `Right` fits each problem type, with `out` and `Nothing`", "body": S0, "figure": FIG0,
   "refs": [{"title": "Sealed classes and interfaces (Kotlin documentation)", "url": "https://kotlinlang.org/docs/sealed-classes.html", "kind": "docs"}],
   "try": {"title": "Change the problem, then remove out", "minutes": 4,
    "steps": ["Run the command of the box from the `labs` folder, and then the Java twin.",
              "Remove the slashes of the wrong line, and run. Then put them back.",
              "Remove the two `out` words from `sealed interface Either`. Predict the number of errors, and run. Then put them back.",
              "In the Java twin, use the wrong line in the place of the line above it, and run."],
    "code": demo("EitherDemo"),
    "expect": """The demo prints `grams: 180`, the problem in capital letters, `the same object? true` and `wider = Right(value=180)`. Java prints `false` for the same object. The wrong line gives `'when' expression must be exhaustive.`

With no `out`, there are six errors. Two are in `Left` and `Right`: `Type parameter 'L' is declared as 'out' but occurs in 'invariant' position`. The Java line gives `Right<L,R> cannot be converted to Either<L2,R>`. """ + MSG}},
  {"h": "Give the half that reads its own interface", "body": S1, "figure": FIG1,
   "try": {"title": "Read each storeroom with one function", "minutes": 4,
    "steps": ["Run the command of the box, and read the four items.",
              "Remove the slashes of the wrong line, and run. Then put them back.",
              "Remove the `out` from `DisplayCase`, and run. Count the calls of `printAll` that fail. Then put it back.",
              "Run the Java twin, and do the same with its wrong line."],
    "code": demo("StoreroomDemo"),
    "expect": """The demo prints the items 2, 7, c-1 and 9. The wrong line gives `Initializer type mismatch`. With no `out`, the three calls of `printAll` fail, with `Argument type mismatch: actual type is 'DisplayCase<Supplier>', but 'DisplayCase<Item<*>>' was expected.` for the first one.

The Java line gives `DisplayCase<Supplier> cannot be converted to DisplayCase<Item<?>>`. """ + MSG}},
  {"h": "An adapter checks each delivery before the listener gets it", "body": S2, "figure": FIG2,
   "refs": [{"title": "Inline functions: noinline (Kotlin documentation)", "url": "https://kotlinlang.org/docs/inline-functions.html#noinline", "kind": "docs"}],
   "try": {"title": "Ring the bells, then try the cast", "minutes": 5,
    "steps": ["Run the command of the box, and read the three lines.",
              "Run `CastListenerDemoKt` with the same command. Find the line where the lemon goes in.",
              "In `BellBoardDemo`, remove the slashes of the three wrong lines, one at a time.",
              "Run the Java twin, and do the same with its wrong line."],
    "code": demo("BellBoardDemo"),
    "expect": """The demo prints `sign for Gala, 180 g`, `stock: one more Gala` and `lemon tray: Eureka`. `CastListenerDemo` prints `the listener is on the board`, `sign for Gala` and the `ClassCastException`.

Wrong lines 1 and 3 give `Argument type mismatch`. Wrong line 2 gives `Illegal usage of inline parameter 'listener: (E) -> Unit'. Add 'noinline' modifier to the parameter declaration.` The Java line gives `method listen in class Bells cannot be applied to given types`. """ + MSG}},
  {"h": "A typed key gives each value its type back", "body": S3, "figure": FIG3,
   "try": {"title": "Store facts of different types", "minutes": 3,
    "steps": ["Run the command of the box, and read the two lines.",
              "Remove the slashes of the wrong line, and run. Then put them back.",
              "Run the Java twin, and do the same with its wrong line."],
    "code": demo("TypedKeysDemo"),
    "expect": """The two demos print `varieties = [Gala, Fuji], total = 330 g` and `weights = [180, 150] and 330, equal keys? false`. The wrong line gives `Argument type mismatch: actual type is 'Int', but 'List<String>' was expected.` Java gives `method set in class Attributes cannot be applied to given types`. """ + MSG}},
  {"h": "A key for writing has no `out`", "body": S4, "figure": FIG4,
   "refs": [{"title": "Generics: variance (Kotlin documentation)", "url": "https://kotlinlang.org/docs/generics.html#variance", "kind": "docs"}],
   "try": {"title": "Break the container with one word", "minutes": 3,
    "steps": ["Run the command of the box, and read the two lines.",
              "Remove the `out` from `LeakyKey`, and run. Then put it back.",
              "In the Java twin, change `Key<? extends T> key` to `Key<T> key`, and run."],
    "code": demo("LeakyKeyDemo"),
    "expect": """The two demos print `42 is in the place of the varieties` and the `ClassCastException`. With no `out`, the line with 42 does not compile: `Argument type mismatch: actual type is 'Int', but 'List<String>' was expected.` Java gives `method set in class LeakyAttributes cannot be applied to given types`. """ + MSG}}
 ],
 "analogy": "Picture the back door of the shop, with a board of bells. A delivery comes, and the board rings. The sign-writer knows only apples. So there is a door with a check in front of him: it reads the box, and lets only an apple go on.\n\nThe board is the class `Bells`, and the sign-writer is a listener for an `Apple`. The door is the adapter. It takes each `Fruit`, and it gives only an `Apple`.\n\nThe picture breaks in one place. A person at a door can send a lemon to a different room. The adapter does not do that. It drops the lemon for this listener, and nobody gets a message.",
 "in_your_world": "Search your code for `@Suppress(\"UNCHECKED_CAST\")`, and for `@SuppressWarnings(\"unchecked\")` in Java. For each one, ask: which rule makes this cast safe? Write the rule in a comment. If you find no rule, put a check there, as the adapter does.\n\nThen look for a `Map<String, Any>` or a `Map<String, Object>` with a cast at each read. A typed key removes the casts of the callers, and leaves one cast in one private place.\n\nKeep the design small. If it needs more type parameters than you can explain to a person on your team, use a sealed class and a `when`.",
 "mistake": "The usual mistake is to cast the listener, with `@Suppress(\"UNCHECKED_CAST\")`, because the list does not accept it. The first test uses an apple and passes. The error comes with the first lemon, in the code of the sign-writer, and not in the board.\n\nThe fix is the adapter: one line, with `safeCast`. Test the board with a delivery of a different kind too.",
 "compare": {
  "title": "One function that reads each storeroom",
  "java": {"title": "StoreroomDemoJava.java", "src": J_DC},
  "kotlin": {"title": "StoreroomDemo.kt", "src": cut(f"{P}/StoreroomDemo.kt", "interface DisplayCase", "interface DisplayCase") + "\n\n" + cut(f"{P}/StoreroomDemo.kt", "fun printAll", "for (item") + "\n}"},
  "note": """In Kotlin, the person who writes `DisplayCase` writes `out` one time. Each reader then takes a `DisplayCase<Item<*>>`, with no more words.

In Java, the person who writes the reader writes `? extends`, and does it again for each new reader. The two forms are equally safe. The Kotlin form has one place to get right."""
 },
 "worked": {
  "title": "Receive a delivery note with three of the designs",
  "steps": [
   {"say": "A delivery note is a map of texts and numbers. Read it into an `Either`. A field that is not there gives a `Left`, and no exception.",
    "code": cut(B, "fun readNote", "else ->") + "\n    }\n}", "lang": "kotlin", "alt_code": cut(BJ, "static Either<String, Fruit> readNote", "return new Left<>(\"no bell") + "\n}", "alt_lang": "java"},
   {"say": "Use the two cases. A good note rings the bells. A problem goes into the attributes, with a typed key. With no line for the `Left`, the compiler said `'when' expression must be exhaustive.`",
    "code": cut(B, "val LAST_PROBLEM", "val LAST_PROBLEM") + "\n\n" + cut(B, "fun receive", "is Either.Left ->") + "\n    }\n}", "lang": "kotlin", "alt_code": cut(BJ, "static final Key<String> LAST_PROBLEM", "static final Key<String> LAST_PROBLEM") + "\n\n" + cut(BJ, "static void receive", "case Left") + "\n    }\n}", "alt_lang": "java"},
   {"say": "Put the listeners on the board. The sign-writer waits for apples. The stock-keeper waits for each fruit, and the adapter of `Fruit::class` lets each delivery go on.",
    "code": cut(B, "bells.listen(Apple", "bells.listen(Fruit"), "lang": "kotlin", "alt_code": cut(BJ, "bells.listen(Apple", "bells.listen(Fruit"), "alt_lang": "java"},
   {"say": "Send two notes. The second one has no weight. `DeliveryDemo` printed `sign for Gala`, `stock: 180 g more` and `last problem: no weight for Fuji`.",
    "code": cut(B, "receive(mapOf(", "println(\"last problem"), "lang": "kotlin", "alt_code": cut(BJ, "receive(Map.of(", "System.out.println(\"last problem"), "alt_lang": "java"}
  ]
 },
 "lab": {
  "title": "Build Either, a storeroom, a board of bells and typed keys",
  "minutes": 15,
  "files": [f"{lab}/main/kotlin/workbench/generics/l11/{n}.kt" for n in ("Either", "Storeroom", "BellBoard", "Attributes")],
  "run": "./gradlew :generics:test --tests 'workbench.generics.l11.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, all thirteen failed. Then write `map` and `getOrElse` in `Either.kt`.",
   "In `Storeroom.kt`, do TODO 1 to TODO 3. Keep the items in a `java.util.TreeMap<ID, T>`. Run the tests: six pass.",
   "In `BellBoard.kt`, do TODO 4 to TODO 6. This board has one list for each class. Run the tests: ten pass.",
   "In `Attributes.kt`, do TODO 7 and TODO 8. Run, until all thirteen tests pass.",
   "Remove the `out` from `DisplayCase`, and run. One test fails. Read its message, and put the `out` back."
  ],
  "hints": [
   "A `TreeMap` keeps its keys in order. So `byId.values.toList()` gives the items in the order of their ids.",
   "`bells.getOrPut(type) { mutableListOf() }` gives the list for a class, and makes it the first time. Put the adapter in it.",
   "`ring` reads the list for `item::class`. With no list, it returns 0.",
   "In `getOrDefault`, ask `key in values`. Then a value that is `null` is not the same as no value."
  ],
  "done_when": "All thirteen tests in `WorkshopTest` pass."
 },
 "drill": {
  "title": "Write Either and mapLeft",
  "minutes": 5,
  "prompt": "Close this page. Write `Either` with `Left` and `Right` in Kotlin. The function `mapLeft` must return `this` for a `Right`. Then write the two in Java, with a sealed interface and records. Point at the line where Java makes a new object.",
  "answer": {"lang": "kotlin", "src": K_EI, "alt": {"lang": "java", "title": "The Java form", "src": J_EI}}
 },
 "recap": [
  "With `out` and `Nothing`, one `Right` is an `Either` for each problem type. Kotlin returns it as it is, and Java makes a new one.",
  "Put the functions that only give a `T` into an interface with `out`. Readers take it, and the full type stays exact.",
  "Store a listener behind an adapter with `safeCast`. A cast compiles, and it fails at the first wrong delivery.",
  "A `Key<T>` with a `KType` gives each value its type. Two keys with one name and two types are different.",
  "A key controls what you write, so it has no `out`. The compiler accepts the `out`, and the next read fails."
 ],
 "quiz": [
  {"q": "Which interface can have `out T`, and stays safe?",
   "options": ["`interface Storeroom<T> { fun save(item: T): T }`", "`interface Slot<T> { var current: T }`", "`interface DisplayCase<T> { fun findAll(): List<T> }`", "`interface Key<T> { val name: String }`, with a function `set(key: Key<T>, value: T)`"],
   "answer": 2,
   "why": "`findAll` only gives a `T`. `save` takes one, and you can write a `var`. The `Key` compiles with `out`, because it has no member with a `T`. But then `set` accepts a value of the wrong type."},
  {"q": "The list of the board is for `(Fruit) -> Unit`. Why does it not accept a listener of the type `(Apple) -> Unit`?",
   "options": ["A list cannot hold a lambda", "The listener cannot take a lemon, and the list promises that it can", "The type `Apple` is erased, so the list cannot know it", "The listener has no name"],
   "answer": 1,
   "why": "Each function in the list must take each `Fruit`. The other direction works: a `(Fruit) -> Unit` is an `(Apple) -> Unit`, because it takes each fruit."},
  {"q": "The board stores a cast listener: `listener as (Fruit) -> Unit`. When does the program find the mistake?",
   "options": ["When you compile, as an error", "At the cast, when the listener goes on the board", "Never: the lemon goes to the sign-writer as an apple", "At the first delivery of a different kind"],
   "answer": 3,
   "why": "The cast checks nothing, because the type is erased. In `CastListenerDemo`, the apple came with no problem. The lemon gave the `ClassCastException`, in the code of the listener."},
  {"q": "A person on your team removes the `KType` from `Key`, because the name is sufficient. Two modules use the name \"weights\", one for a list and one for a number. What happens?",
   "options": ["The second write replaces the first value, and a read fails", "The code does not compile, because the names are equal", "Nothing changes, because `T` is in the key", "The container keeps the two values in one list"],
   "answer": 0,
   "why": "`T` is erased, so two keys with one name are equal at run time. The two facts then have one place. A read of the list finds a number, and the cast fails."},
  {"q": "A function prints the size of any list in memory, and then clears it. It can be a `MutableList<Apple>` or a `MutableList<String>`. Which parameter type is the best?",
   "options": ["`MutableList<Any?>`", "`MutableList<in Any>`", "`MutableList<Fruit>`", "`MutableList<*>`"],
   "answer": 3,
   "why": "The function reads no element with a type, and writes none. A star accepts each list, and `size` and `clear()` still work. The other types do not accept a `MutableList<Apple>`.",
   "from": "gen-07"}
 ],
 "flashcards": [
  {"front": "Why is `Right<out R>` an `Either<Nothing, R>`?", "back": "It has no problem in it. With `Nothing` and `out`, it is an `Either<L, R>` for each `L`."},
  {"front": "A type reads and writes a `T`. How do you let a reader take each kind?", "back": "Put the functions that read into an interface with `out T`. The full type extends it, and the reader takes the small interface."},
  {"front": "How do you put an `(Apple) -> Unit` in a list of `(Fruit) -> Unit`?", "back": "With an adapter: `{ item -> Apple::class.safeCast(item)?.let(listener) }`."},
  {"front": "When does a lambda parameter need `noinline`?", "back": "When an `inline` function stores the lambda, in a list or in a pair."},
  {"front": "Why is there a `KType` in a typed key?", "back": "`T` is erased. With the `KType`, two keys with one name and two types are different at run time."},
  {"front": "Why does a typed key have no `out`?", "back": "It controls a write. With `out`, the key for a list is also a key for `Any`, and a number goes in."}
 ],
 "terms": [
  {"term": "Either", "plain": "A result with one of two values: a problem (`Left`) or a good value (`Right`)."},
  {"term": "Event bus", "plain": "An object that gives each event to the functions that asked for it."},
  {"term": "Listener", "plain": "A function that you give to an event bus. The bus calls it for each event of its kind."},
  {"term": "Adapter", "plain": "A small function or object that changes one type into another. Here, it checks the class first."},
  {"term": "noinline", "plain": "A word on a lambda parameter of an inline function. The lambda is then an object, and you can store it."},
  {"term": "Typed key", "plain": "A key with the type of its value. The container gives the value back with that type."}
 ],
 "explain_back": {
  "prompt": "A person on your team reads the board of bells and asks two questions. Why is there a lambda around each listener? And why can the stock-keeper, a `(Fruit) -> Unit`, wait for apples? Explain the two with the door and the sign-writer.",
  "answer": "The board has one list, and each function in it must take each fruit. The sign-writer takes only apples, so he does not fit in the list. The lambda is a door in front of him. It takes each fruit, checks the class with `safeCast`, and lets only an apple go on. A cast of the listener compiles too, but it is no door. The first lemon then gives a `ClassCastException` in the code of the sign-writer. The stock-keeper is the other direction. He takes each fruit, so he can also take an apple. A function type has `in` on its parameter, so a `(Fruit) -> Unit` is an `(Apple) -> Unit`. He needs no change."
 },
 "deeper": {
  "minutes": 6,
  "body": """The board of the lab has one list for each class, and it reads the list of `item::class`. That is the exact class. So who hears an apple, when a listener waits for `Fruit::class`? Run this command in the `labs` folder:

```text
./gradlew :generics:demo -Pmain=workbench.generics.l11.demo.BellWalkDemoKt
```

On the test Mac, it printed:

```text
the exact class: [sign-writer]
with the supertypes: [sign-writer, stock-keeper]
```

No delivery has the exact class `Fruit`, because `Fruit` is an interface. So a board with exact classes never calls the stock-keeper under `Fruit::class`. The function `kinds` of the demo goes from the class to its interfaces and its superclass, and finds the two names.

The small board `Bells` of part 3 has no such limit. It asks each adapter, and `safeCast` accepts a subclass. The price is one check for each listener, at each delivery.

Kotlin has a result type in its standard library too: `Result<out T>`. In the source of version 2.4.21, it has one type parameter, with `out`. Its problem is always a `Throwable`. With an `Either`, you choose the type of the problem."""
 },
 "sources": [
  {"title": "Generics (Kotlin documentation)", "url": "https://kotlinlang.org/docs/generics.html"},
  {"title": "Sealed classes and interfaces (Kotlin documentation)", "url": "https://kotlinlang.org/docs/sealed-classes.html"},
  {"title": "Inline functions (Kotlin documentation)", "url": "https://kotlinlang.org/docs/inline-functions.html"}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/gen11_stage.py)
from gen11_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/gen-11.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
