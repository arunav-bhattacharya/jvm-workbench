"""Lesson gen-09, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/gen-09.py

Each output and each compiler message in this lesson comes from a run or a compile of a lab demo on the test Mac
(Apple M2 Max, 12 cores, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21, Gradle with --offline). The runs are listed in
brief/retrofit/gen-09.md. A line that says "Not run on the test Mac" gives a fact that was read in a source.
"""
import json, pathlib, sys, textwrap
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, compare, figure

lab = "labs/generics/src"
P = "kotlin/workbench/generics/l09/demo"
J = "java/workbench/generics/l09/demo"
read = lambda p: (ROOT / p).read_text()
run = lambda cls: f"./gradlew :generics:demo -Pmain=workbench.generics.l09.demo.{cls}"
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
S0 = """Ask first what you want to know. "What kind of thing is it?" is a question about a class. "A list of what?" and "can it be `null`?" are questions about a type.

Picture the office of the shop. A card index holds one card for each tool and each shelf. A one-word note says where a card goes: "Shelf". The full label of the thing says more: "Shelf of apples".

A running program has three objects for this:

- A `KClass` describes a class in Kotlin: `String::class`. It is the one-word note. It has no type arguments, and it does not know `null`.
- A `Class` is the Java object for the same class: `String.class`, or `String::class.java` in Kotlin. It is the same note, on Java paper.
- A `KType` describes a full type: the class, its type arguments, and the `?`. The function `typeOf` makes one. It is the full label.

""" + pair(cut(f"{P}/ClassVsTypeDemo.kt", "val k: KClass", "val t: KType"),
           cut(f"{J}/ClassVsTypeDemoJava.java", "Class<String> c", "Type t =")) + """

On the test Mac (Apple M2 Max, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21), the Kotlin demo printed:

```text
KClass: class java.lang.String (Kotlin reflection is not available)
Class:  class java.lang.String
KType:  java.util.List<java.lang.String>? (Kotlin reflection is not available)
ArrayList<String> and ArrayList<Int> share a class: true
String? is backed by the class String: true
but the types differ: false, false
classifier is List::class: true, arguments: 1, nullable: true
```

The two messages about reflection are no error. Part 4 gives the reason.

Where does a `KType` come from? An object cannot give you one, because the compiler erased its type arguments. The compiler writes the `KType` at the place where your code says `typeOf<...>()`.

Java has no `KType`. The nearest thing is a `java.lang.reflect.Type`, and the Java twin reads one from the declaration of a field. A Java type does not say if `null` is permitted.

You cannot write a class literal for a full type. `List<String>::class` stopped with:

```text
e: .../ClassVsTypeDemo.kt:25:13 Only classes are allowed on the left-hand side of a class literal.
```

Next action: run the box below, and find the line that shows one class for two types."""

ROWS0 = [("The class", ("List", "stone"), ("List", "mint")), ("The type argument", ("not there", "stone"), ("String", "acc")), ("The ?", ("not there", "stone"), ("nullable", "mint"))]
L0 = ("A table of what two objects know about the type List of String, nullable. The KClass and the Java Class know the class, List. They do not know the type argument, and they do not know the question mark. "
      "The KType knows the class, List, the type argument, String, and that the type is nullable.")
FIG0 = figure("Only a `KType` knows that the list is a list of `String`",
              "What two objects know about the type `List<String>?`.",
              grid_fig(("KClass and Class", "KType"), ROWS0, L0, True), grid_fig(("KClass and Class", "KType"), ROWS0, L0, False),
              "From `ClassVsTypeDemo` on the test Mac: `arguments: 1, nullable: true` for the `KType`.")

# ------------------------------------------------------------------ part 2
S1 = """Write `Apple::class` when you know the class. Write `fruit::class` to ask a value for its class at run time. The two forms have different types.

`Apple::class` is a class literal, and its type is exact: `KClass<Apple>`. For `fruit::class`, the compiler knows only that the value is some `Fruit`. So its type is `KClass<out Fruit>`: the class of some subtype of `Fruit`.

""" + pair(cut(f"{P}/ClassOfValueDemo.kt", "for (fruit in delivery)", "println(\"${fruit.name}") + "\n}\n\n" + cut(f"{P}/ClassOfValueDemo.kt", "val exact: KClass", "val exact: KClass"),
           cut(f"{J}/ClassOfValueDemoJava.java", "for (Fruit fruit", "System.out.println(fruit.getName()") + "\n}\n\n" + cut(f"{J}/ClassOfValueDemoJava.java", "Class<Apple> exact", "Class<Apple> exact")) + """

On the test Mac, the two demos printed:

```text
Gala: Apple, is an apple: true
Eureka: Lemon, is an apple: false
```

The loop variable has the type `Fruit`, and the answer is the real class. Java says the same with `? extends`: the result of `getClass()` is a `Class<? extends Fruit>`.

What can you not do with the `out`? You cannot give the result to code that needs an exact `KClass<Fruit>`:

```text
e: .../ClassOfValueDemo.kt:24:31 Initializer type mismatch: expected 'KClass<Fruit>', actual 'KClass<out Fruit>'.
```

The rule has no exception for a final class. `"Gala"::class` is a `KClass<out String>`, as wrong line 2 shows.

A value that can be `null` has no class to ask. `note::class` with a `String?` stopped with `Expression in class literal has nullable type 'String?'. Use '!!' to make the type non-nullable.` Write `note?.let { it::class }` in place of that. The result is `null` when there is no value.

The type `KClass<String?>` is wrong too. The declaration is `KClass<T : Any>`, so `T` cannot be nullable: `String?` uses the class `String`.

Java finds the `null` only at run time. In the Java twin, `note.getClass()` threw a `NullPointerException`.

Next action: run the box below, and predict the message of each wrong line."""

ROWS1 = [("Apple::class", "KClass<Apple>", "mint"), ("fruit::class, with fruit: Fruit", "KClass<out Fruit>", "acc"), ("\"Gala\"::class", "KClass<out String>", "mint"), ("note::class, with note: String?", "error: no class for null", "stone")]
L1 = ("A table of four expressions and their types. Apple::class has the type KClass of Apple. fruit::class, with fruit declared as Fruit, has the type KClass of out Fruit. "
      "A String value with ::class has the type KClass of out String. note::class, with a nullable String, is an error.")
FIG1 = figure("A value gives a `KClass` with `out`, and a class literal gives an exact one",
              "Four expressions, and the type that the compiler gives to each one.",
              rows_fig(ROWS1, L1, True), rows_fig(ROWS1, L1, False),
              "From `ClassOfValueDemo` and its wrong lines on the test Mac, with Kotlin 2.4.21.")

# ------------------------------------------------------------------ part 3
S2 = """Keep a `KClass` in Kotlin code, and give `.java` to a Java library. The two objects describe one class, so you can go from one to the other at any time.

""" + pair(cut(f"{P}/ClassApiDemo.kt", "val k: KClass", "val c: Class") + "\nval back: KClass<Apple> = c.kotlin\n\nk.isInstance(fruit)              // a check, as with is\nk.cast(fruit)                    // a cast with a check, as with as\nLemon::class.safeCast(fruit)     // null for a wrong class, as with as?",
           "Class<Apple> c = Apple.class;\n\nc.isInstance(fruit);             // a check, as with instanceof\nc.cast(fruit);                   // a cast with a check\n// Java has no safeCast: call isInstance first, and then cast") + """

On the test Mac, the first three lines of `ClassApiDemo` were:

```text
k.java = Apple, c.kotlin == k: true, fruit.javaClass == c: true
isInstance: true, cast(...).grams: 180, safeCast to Lemon: null
cast failed: Value cannot be cast to workbench.generics.l09.demo.Lemon
```

These checks are real. In the lesson on erasure, `as T` checked nothing, because the program had no class for `T`. Here, the `KClass` object is in the program, so `cast` has something to compare with. A map with values of different types can use it. A read gives an `Any`, and `type.cast(x)` makes a `T` of it or throws an exception.

Two traps:

1. `Int` has two classes. `Int::class.java` printed `int`, the primitive type. `Int::class.javaObjectType` printed `class java.lang.Integer`, the class of an object.
2. `javaClass` is for values. `fruit.javaClass` is the `Class` of the fruit. `k.javaClass` is a mistake, because it asks for the class of the `KClass` object.

The compiler stops the second one:

```text
e: .../ClassApiDemo.kt:30:15 'val <T : Any> KClass<T>.javaClass: Class<KClass<T>>' is deprecated. Use 'java' property ...
```

The names come with the standard library too: `simpleName` gave `Apple`, and `qualifiedName` gave `workbench.generics.l09.demo.Apple`.

Next action: run the box below, and compare the two messages of a failed cast."""

def fig2(wide):
    label = ("An object, fruit, and the two class objects that it can give. fruit::class gives the KClass. fruit.javaClass gives the Class. "
             "From the KClass, the property java gives the Class. From the Class, the property kotlin gives the KClass.")
    if wide:
        s = Svg(700, 172, label)
        s.card(265, 6, 170, 44, "fruit", "peach", sub="an object").card(20, 114, 190, 44, "KClass", "acc", sub="for Kotlin code").card(490, 114, 190, 44, "Class", "lilac", sub="for a Java library")
        s.line(290, 58, 160, 108, "ln", head=True).line(410, 58, 540, 108, "ln", head=True)
        s.line(218, 128, 482, 128, "ln", head=True).line(482, 146, 218, 146, "ln", head=True)
        s.text(130, 80, "fruit::class", "cap").text(570, 80, "fruit.javaClass", "cap").text(350, 120, ".java", "cap").text(350, 164, ".kotlin", "cap")
        return s.svg()
    s = Svg(340, 188, label)
    s.card(100, 4, 140, 44, "fruit", "peach", sub="an object").card(6, 120, 124, 44, "KClass", "acc", sub="in Kotlin").card(210, 120, 124, 44, "Class", "lilac", sub="in Java")
    s.line(130, 56, 80, 112, "ln", head=True).line(210, 56, 260, 112, "ln", head=True)
    s.line(138, 134, 202, 134, "ln", head=True).line(202, 152, 138, 152, "ln", head=True)
    s.text(56, 84, "::class", "cap sm").text(286, 84, ".javaClass", "cap sm").text(170, 126, ".java", "cap sm").text(170, 170, ".kotlin", "cap sm")
    return s.svg()
FIG2 = figure("`.java` and `.kotlin` go between two objects for one class",
              "One object, and the ways to its `KClass` and to its `Class`.",
              fig2(True), fig2(False),
              "From `ClassApiDemo` on the test Mac: `c.kotlin == k` and `fruit.javaClass == c` are both `true`.")

# ------------------------------------------------------------------ part 4
S3 = """Add the library `kotlin-reflect` when you must describe a class: its members, its subclasses, its one instance. You need nothing for names, checks, casts and `typeOf`.

Your code compiles in the two cases, because the standard library has the declarations. The code that gives the answers is in a separate jar. The jar `kotlin-reflect-2.4.21.jar` has 3,808,541 bytes, about 3.8 MB.

`ReflectDemo` makes ten calls. Run it one time with no jar, and one time with the flag `-Preflect`, which adds the jar in this lab. These lines are from the test Mac, with no jar:

```text
simpleName               Fruit
typeOf arguments         1
toString()               class java.lang.String (Kotlin reflection is not available)
objectInstance           KotlinReflectionNotSupportedError: Kotlin reflection implementation is not found at runtime
createInstance()         NoClassDefFoundError: kotlin/reflect/full/KClasses
```

With the jar, the same lines gave `class kotlin.String`, `Storeroom` and `PaperBag()`.

Now you know the reason for the message in part 1. To print the Kotlin name `kotlin.String`, `toString()` needs the jar. With no jar, it prints the Java name, and says so.

The error comes at run time and not at compile time. So a call that works on your computer can fail in a program with a different list of jars. The command-line compiler `kotlinc` adds the library by default, and a Gradle project does not. Not run on the test Mac. Source: the page on reflection of the Kotlin documentation.

Do you need the jar for the fields of a class? No. Java reflection is a part of the JDK, and it reads Kotlin classes too. `ReflectDemoJava` printed `fields:  [grams, name]`. It also found the one instance of the Kotlin `object`, in the static field `INSTANCE`.

Java reflection does not know the ideas of Kotlin. It cannot say if a class is a data class, or which subclasses a sealed interface has. For that, add the jar.

Next action: run the box below two times, and compare the last five lines."""

ROWS3 = [("simpleName", ("Fruit", "mint"), ("Fruit", "mint")), ("typeOf arguments", ("1", "mint"), ("1", "mint")), ("objectInstance", ("error", "stone"), ("Storeroom", "acc")),
         ("isData", ("error", "stone"), ("true", "mint")), ("sealedSubclasses", ("error", "stone"), ("[Apple, Lemon]", "mint"))]
L3 = ("A table of five calls with no jar and with the jar kotlin-reflect. simpleName gives Fruit in the two cases. The number of arguments of typeOf is 1 in the two cases. "
      "objectInstance: an error with no jar, and Storeroom with it. isData: an error with no jar, and true with it. sealedSubclasses: an error with no jar, and Apple and Lemon with it.")
FIG3 = figure("A question about a declaration fails with no `kotlin-reflect`",
              "Five calls of `ReflectDemo`, with no jar and with the jar.",
              grid_fig(("No kotlin-reflect", "With kotlin-reflect"), ROWS3, L3, True), grid_fig(("No jar", "With the jar"), ROWS3, L3, False),
              "From two runs of `ReflectDemo` on the test Mac. The error is `KotlinReflectionNotSupportedError`.")

# ------------------------------------------------------------------ part 5
K_SK = cut(f"{P}/ShelfKeyDemo.kt", "val byClass", "byClass[lemons::class]") + "\n\n" + cut(f"{P}/ShelfKeyDemo.kt", "val byType", "byType[typeOf<Shelf<Lemon>>()]")
J_SK = cut(f"{J}/ShelfKeyDemoJava.java", "Map<Class<?>", "byClass.put(lemons") + "\n\n" + cut(f"{J}/ShelfKeyDemoJava.java", "Map<Type", "byType.put(new TypeRef<Shelf<Lemon>>")

S4 = """Use a `KClass` as the key of a map for plain types. Use a `KType` when the type has a type argument.

The card index of the shop has one card for each tool. The scale and the label printer are plain types, so one word on the note is sufficient. Then the shop opens a second shelf. The note for the shelf of apples says "Shelf". The note for the shelf of lemons says "Shelf" too.

`ShelfKeyDemo` files the two shelves in two maps:

""" + pair(K_SK, J_SK) + """

On the test Mac, the first two lines of each demo were:

```text
by class: cards = 1, and Shelf gives [Lemon(name=Eureka, grams=120)]
by type: cards = 2, and Shelf<Apple> gives [Apple(name=Gala, grams=180)]
```

In the first map, the lemons replaced the apples. No error came, and no warning. You see the problem only when a person asks for apples and gets lemons.

`typeOf` also works in an inline function with a reified `T`. There, `T::class` gives only `Shelf`, and `typeOf<T>()` gives the full `Shelf<Apple>`. `keyOf` in the demo is such a function. An ordinary `T` is not sufficient:

```text
e: .../ShelfKeyDemo.kt:34:38 Cannot use 'T' as reified type parameter. Use a class instead.
```

The limit: the key must be exactly the same type. The demo also asked for `Shelf<Apple>?` and for `Shelf<Fruit>`, and got `null` two times. A map compares keys for equality, and knows nothing about subtypes. So write the key with one function, in one form.

Next action: run the box below, and predict the number of cards in each map."""

def shelves(full):
    """Two shelves go into one map. full: the key is the full type, so there are two keys."""
    def draw(s, x, y):
        s.card(x, y, 148, 32, "the apples", "peach").card(x + 172, y, 148, 32, "the lemons", "peach")
        if full:
            s.line(x + 74, y + 38, x + 74, y + 66, "ln", True).line(x + 246, y + 38, x + 246, y + 66, "ln", True)
            s.card(x, y + 72, 148, 34, "Shelf<Apple>", "butter").card(x, y + 106, 148, 34, "Gala, 180 g", "lilac")
            s.card(x + 172, y + 72, 148, 34, "Shelf<Lemon>", "butter").card(x + 172, y + 106, 148, 34, "Eureka, 120 g", "lilac")
        else:
            s.line(x + 84, y + 38, x + 122, y + 66, "ln", True).line(x + 236, y + 38, x + 198, y + 66, "ln", True)
            s.card(x + 86, y + 72, 148, 34, "Shelf", "acc").card(x + 86, y + 106, 148, 34, "Eureka, 120 g", "lilac")
        s.text(x + 160, y + 166, "cards = 2" if full else "cards = 1, no apples")
    return draw
L4 = ("A comparison of two maps with the same two shelves. byClass has a KClass key: the apples and the lemons have the one key Shelf, so the lemons, Eureka 120 grams, replace the apples, and there is 1 card. "
      "byType has a KType key: Shelf of Apple has Gala, 180 grams, and Shelf of Lemon has Eureka, 120 grams, and there are 2 cards.")
V4 = [("byClass: a KClass key", shelves(False)), ("byType: a KType key", shelves(True))]
FIG4 = figure("A `KClass` key keeps one shelf, and a `KType` key keeps two",
              "The same two shelves go into two maps, the apples first. The upper half of a card is its key, and the lower half is the shelf that the map keeps.",
              compare(L4, 172, *V4), compare(L4, 172, *V4, wide=False),
              "From `ShelfKeyDemo` on the test Mac: `cards = 1` with a `KClass` key, and `cards = 2` with a `KType` key.")

# ------------------------------------------------------------------ part 6
J_TT = cut(f"{J}/TypeTokenDemoJava.java", "static abstract class TypeRef", "ParameterizedType) getClass()") + "\n    }\n}\n\nType t = new TypeRef<List<String>>() {}.type;"
K_TT = cut(f"{P}/TypeTokenDemo.kt", "abstract class TypeRef", "val type: Type") + "\n}\n\nval t: Type = object : TypeRef<MutableList<String>>() {}.type"

S5 = """In Java, write `new TypeRef<List<String>>() {}` to get a full type at run time. Java has no `typeOf`, and this trick does the same work. It has the name super type token.

Why does it work? Erasure takes the type argument from an object. It does not take it from a declaration. A class that says `extends TypeRef<List<String>>` keeps these words in its class file.

The two characters `{}` make such a class: a subclass with no name, at the place where you need it. The constructor of `TypeRef` then asks for the superclass of this new class, and reads the type argument:

""" + pair(K_TT, J_TT) + """

On the test Mac, the Java demo printed:

```text
token:    java.util.List<java.lang.String>
in a generic method: java.util.List<T>
token:    java.util.Map<java.lang.String, java.util.List<java.lang.Integer>>
```

Without the `{}`, there is no subclass. Java stopped with `TypeRef is abstract; cannot be instantiated`.

The second line is the limit. `listToken` is a generic method, and its body has `new TypeRef<List<T>>() {}`. The compiler makes that class one time, with the letter `T` in it. The `String` of the caller does not come in. `typeOf<T>()` with a reified `T` does not have this limit, because its body goes to each caller.

The trick also works in Kotlin code, with one surprise. For `Map<String, List<Int>>`, the Kotlin token printed:

```text
java.util.Map<java.lang.String, ? extends java.util.List<? extends java.lang.Integer>>
```

Kotlin declares `List<out E>` and the value of a `Map` with `out`, and the compiler writes the `out` as a Java wildcard. For the form with no wildcards, use `typeOf<...>().javaType`. It needs `@OptIn(ExperimentalStdlibApi::class)` in Kotlin 2.4.21.

Next action: run the box below, and find the line where the token lost the `String`."""

def fig5(wide):
    label = ("Three steps from the code to the type. Step one: new TypeRef of List of String with braces makes a subclass with no name. "
             "Step two: the class file of the subclass says extends TypeRef of List of String. Step three: the constructor reads the type argument, List of String.")
    cards = [("new TypeRef<...>() {}", "a subclass with no name", "sky"), ("extends TypeRef<...>", "in its class file", "lilac"), ("List<String>", "the type argument", "acc")]
    if wide:
        s = Svg(700, 64, label)
        for i, (a, b, hue) in enumerate(cards):
            s.card(6 + i * 240, 8, 208, 48, a, hue, sub=b)
            if i: s.line(6 + i * 240 - 25, 32, 6 + i * 240 - 8, 32, "ln", head=True)
        return s.svg()
    s = Svg(340, 208, label)
    for i, (a, b, hue) in enumerate(cards):
        s.card(50, 4 + i * 74, 240, 48, a, hue, sub=b)
        if i: s.line(170, 4 + i * 74 - 22, 170, 4 + i * 74 - 7, "ln", head=True)
    return s.svg()
FIG5 = figure("The type is in the declaration of a subclass, and the token reads it there",
              "The way from your line of code to the full type.",
              fig5(True), fig5(False),
              "From `TypeTokenDemo` and its Java twin on the test Mac. `BuildTokenDemo` prints each step.")

# ------------------------------------------------------------------ worked example
B, BJ = f"{P}/BuildTokenDemo.kt", f"{J}/BuildTokenDemoJava.java"

# ------------------------------------------------------------------ the record
MSG = "From Kotlin 2.4.21 and OpenJDK 25.0.5 on the test Mac. Another version can print other words."
L = {
 "id": "gen-09",
 "format": 2,
 "title": "KClass, Class and type tokens",
 "minutes": 65,
 "goal": "By the end, you can say what a `KClass`, a `Class` and a `KType` know, and convert between the first two. You can choose the key of a container for a plain type and for a generic type, and say which calls need `kotlin-reflect`.",
 "before": [
  {"id": "gen-08", "idea": "The compiler erases type arguments, so a `List<Apple>` is only a `List` at run time. A reified `T` has a real class."},
  {"id": "gen-04", "idea": "`out` says that you only take values of the type out, so a `Producer<Apple>` is also a `Producer<Fruit>`."},
  {"id": "gen-03", "idea": "A class and a type are different: the class `String` has two types, `String` and `String?`."}
 ],
 "warmup": {
  "q": "A map has keys of the type `KClass<*>`. You put in a `Shelf<Apple>` with the key `apples::class`, and then a `Shelf<Lemon>` with the key `lemons::class`. How many entries does the map have?",
  "options": ["Two, because the two shelves have different types", "One, because the two shelves have the same class", "None: the second `put` throws an exception", "The code does not compile without a cast"],
  "answer": 1,
  "why": "The two keys are `Shelf::class`, so the second entry replaces the first. `ShelfKeyDemo` printed `by class: cards = 1` on the test Mac, with no error and no warning."
 },
 "sections": [
  {"h": "A `KClass` describes a class, and a `KType` describes a full type", "body": S0, "figure": FIG0,
   "refs": [{"title": "Reflection (Kotlin documentation)", "url": "https://kotlinlang.org/docs/reflection.html", "kind": "docs"}],
   "try": {"title": "Print the three objects", "minutes": 4,
    "steps": ["Run the command of the box from the `labs` folder, and read the seven lines.",
              "Add `-Preflect` to the end of the command, and run again. Compare lines 1 and 3.",
              "Remove the slashes of the wrong line, and run. Then put them back.",
              "Run the Java twin, and do the same with its wrong line."],
    "code": demo("ClassVsTypeDemo"),
    "expect": """The first run prints the lines of the text. With `-Preflect`, line 1 ends with `class kotlin.String`, and line 3 with `kotlin.collections.List<kotlin.String>?`. The wrong line gives `Only classes are allowed on the left-hand side of a class literal.`

The Java twin prints `Type:  java.util.List<java.lang.String> (read from the field declaration)`. Its wrong line gives `<identifier> expected`. """ + MSG}},
  {"h": "A value gives you a `KClass<out T>`", "body": S1, "figure": FIG1,
   "refs": [{"title": "Object.getClass (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/lang/Object.html#getClass()", "kind": "docs"}],
   "try": {"title": "Ask a value for its class", "minutes": 4,
    "steps": ["Run the command of the box, and read the three lines.",
              "Remove the slashes of wrong line 1, and run. Then put them back.",
              "Do the same with wrong lines 2, 3 and 4, one at a time.",
              "In the Java twin, remove the slashes of the wrong line, and run."],
    "code": demo("ClassOfValueDemo"),
    "expect": """The last line of the demo is `exact = Apple, noteClass = String`. Wrong lines 1 and 2 give `Initializer type mismatch`, and `out` is in the actual type. Wrong line 3 gives `Expression in class literal has nullable type 'String?'.` Wrong line 4 gives `Type argument is not within its bounds`.

The Java twin ends with `getClass() on null: NullPointerException`. Its wrong line gives `Class<CAP#1> cannot be converted to Class<Fruit>`. `CAP#1` is the name of `javac` for the unknown subtype. """ + MSG}},
  {"h": "A `KClass` can check, cast and go to Java", "body": S2, "figure": FIG2,
   "refs": [{"title": "KClass (Kotlin standard library)", "url": "https://kotlinlang.org/api/core/kotlin-stdlib/kotlin.reflect/-k-class/", "kind": "docs"}],
   "try": {"title": "Check and cast with a class object", "minutes": 4,
    "steps": ["Run the command of the box, and read the five lines.",
              "Run the Java twin, and compare the line `cast failed`.",
              "Remove the slashes of the wrong line, and run. Then put them back.",
              "In the second `println`, change `safeCast` to `cast`. Predict the result, and run."],
    "code": demo("ClassApiDemo"),
    "expect": """The last line of the demo is `Int::class.java = int, Int::class.javaObjectType = class java.lang.Integer`. The message of Java is `Cannot cast workbench.generics.l09.demo.Apple to workbench.generics.l09.demo.Lemon`. The wrong line gives the message with `Use 'java' property`.

With `cast` in the second `println`, the program stops at that line with a `ClassCastException`. It is outside the `try` block. """ + MSG}},
  {"h": "Some questions need the library `kotlin-reflect`", "body": S3, "figure": FIG3,
   "refs": [{"title": "Reflection: JVM dependency (Kotlin documentation)", "url": "https://kotlinlang.org/docs/reflection.html#jvm-dependency", "kind": "docs"}],
   "try": {"title": "Run one program with and without a jar", "minutes": 4,
    "steps": ["Run the command of the box, and read the two groups of lines.",
              "Add `-Preflect` to the end of the command, and run again.",
              "Run the Java twin. Find the answers that Java gives with no extra jar."],
    "code": demo("ReflectDemo"),
    "expect": """With no jar, four lines of the second group have `KotlinReflectionNotSupportedError`. The line of `createInstance()` has `NoClassDefFoundError: kotlin/reflect/full/KClasses`. With the jar, the second group gives `Storeroom`, `[Apple, Lemon]`, `true`, a list of eight members and `PaperBag()`.

The Java twin prints the fields, the methods and `Storeroom.INSTANCE: Storeroom`. """ + MSG}},
  {"h": "A generic type needs a `KType` key", "body": S4, "figure": FIG4,
   "refs": [{"title": "typeOf (Kotlin standard library)", "url": "https://kotlinlang.org/api/core/kotlin-stdlib/kotlin.reflect/type-of.html", "kind": "docs"}],
   "try": {"title": "File two shelves in two maps", "minutes": 4,
    "steps": ["Run the command of the box, and read the three lines.",
              "Change the first `byClass[apples::class]` to `byClass[Apple::class]`, and run. Say why there are two cards now.",
              "Put it back. Then remove the slashes of the wrong line, and run.",
              "Run the Java twin, and compare the keys."],
    "code": demo("ShelfKeyDemo"),
    "expect": """The third line of the demo is `Shelf<Apple>? gives null, Shelf<Fruit> gives null`. With the key `Apple::class`, the first line says `cards = 2`, because the two keys are different classes. But that key does not say that the card is for a shelf.

The wrong line gives `Cannot use 'T' as reified type parameter. Use a class instead.` The Java twin has the same numbers of cards. """ + MSG}},
  {"h": "Java gets a full type from a subclass with no name", "body": S5, "figure": FIG5,
   "refs": [{"title": "Super Type Tokens (Neal Gafter)", "url": "https://gafter.blogspot.com/2006/12/super-type-tokens.html", "kind": "read"}],
   "try": {"title": "Read a type from a token", "minutes": 4,
    "steps": ["Run the Java twin of the box, and read the three lines.",
              "Remove the slashes of its wrong line, and run. Then put them back.",
              "Run the Kotlin demo, and compare the two last lines of its output.",
              "In the Kotlin demo, do the same with its wrong line."],
    "code": demo("TypeTokenDemo"),
    "expect": """The Java demo prints the three lines of the text. Its wrong line gives `TypeRef is abstract; cannot be instantiated`.

The Kotlin demo prints the token with `? extends` two times. The line `javaType:` has the same type with no wildcard. Its wrong line gives `Cannot create an instance of an abstract class.` """ + MSG}}
 ],
 "analogy": "Picture the card index in the office of the shop. Each card goes into a drawer, and a note with one word says which drawer. The note of the scale says \"Scale\".\n\nThe one-word note is a `KClass`. A Java `Class` is the same note on other paper. The shelf of apples and the shelf of lemons have the same word, \"Shelf\", so the second card replaces the first. The full label, \"Shelf of apples\", is a `KType`, and with it each shelf has its own card.\n\nThe picture breaks in one place. You can read the label of a real shelf at any time. An object in a program has no label, so only the compiler can write a `KType`, in the code that says `typeOf`.",
 "in_your_world": "Search your code for a map with the key `KClass<*>` or `Class<?>`. Is one of its values generic? Then two entries can use one key.\n\nYou meet super type tokens in JSON libraries. The library Jackson has the class `TypeReference`, and you write `new TypeReference<List<Integer>>() { }` to say the full type of the result. Not run on the test Mac. Source: the API page of `TypeReference`. The page names the article of Neal Gafter as the source of the idea.",
 "mistake": "The usual mistake is a generic value with a class as its key. `register(Shelf::class, lemons)` compiles, and it removes the apples with no message. In `ShelfKeyDemo`, the map had one card after two puts.\n\nThe fix is a key with the full type: `typeOf<Shelf<Lemon>>()` in Kotlin, or a super type token in Java. Put the key in one inline function with a reified `T`, so that each caller writes it in the same form.",
 "compare": {
  "title": "One line of code for the full type",
  "java": {"title": "TypeTokenDemoJava.java", "src": J_TT},
  "kotlin": {"title": "ShelfKeyDemo.kt", "src": cut(f"{P}/ShelfKeyDemo.kt", "/** typeOf keeps", "inline fun") + "\n\nval t: KType = keyOf<List<String>>()"},
  "note": """The two lines give an object for `List<String>`. Java gets it from a new class: the `{}` makes a subclass, and reflection reads the declaration of that class. Kotlin gets it from the compiler, which writes the parts of the type at the call.

Two differences are important. `typeOf` with a reified `T` works in a generic function, and a Java token there has only the letter `T`. And a `KType` knows the `?`, but a Java `Type` does not."""
 },
 "worked": {
  "title": "Build a super type token in four steps",
  "steps": [
   {"say": "Ask an object for its class. `BuildTokenDemo` printed `1. class workbench.generics.l09.demo.Box`. The `Apple` is not there, because the compiler erased it.",
    "code": cut(B, "val plain", "println(\"1."), "lang": "kotlin", "alt_code": cut(BJ, "Box<Apple> plain", "System.out.println(\"1."), "alt_lang": "java"},
   {"say": "Ask a declaration. `AppleBox` is a class that extends `Box<Apple>`. The demo printed `2. workbench.generics.l09.demo.Box<workbench.generics.l09.demo.Apple>`. The type argument is in the class file.",
    "code": "class AppleBox : Box<Apple>()\n\n" + cut(B, "println(\"2.", "println(\"2."), "lang": "kotlin", "alt_code": "static class AppleBox extends Box<Apple> {}\n\n" + cut(BJ, "System.out.println(\"2.", "System.out.println(\"2."), "alt_lang": "java"},
   {"say": "Do you need a class with a name for each type? No. An anonymous subclass has a declaration too. Line 3 of the demo has the same type as line 2.",
    "code": cut(B, "val unnamed", "println(\"3."), "lang": "kotlin", "alt_code": cut(BJ, "Box<Apple> unnamed", "System.out.println(\"3."), "alt_lang": "java"},
   {"say": "Take the argument out. The superclass is a `ParameterizedType`, and its first argument is the answer: `4. class workbench.generics.l09.demo.Apple`. Put this line into the constructor of `Box`, and you have the `TypeRef` of part 6.",
    "code": cut(B, "val superclass", "println(\"4."), "lang": "kotlin", "alt_code": cut(BJ, "ParameterizedType superclass", "System.out.println(\"4."), "alt_lang": "java"}
  ]
 },
 "lab": {
  "title": "A card index with a KClass key, and then with a KType key",
  "minutes": 15,
  "files": [f"{lab}/main/kotlin/workbench/generics/l09/CardIndex.kt", f"{lab}/main/kotlin/workbench/generics/l09/Model.kt", f"{lab}/main/kotlin/workbench/generics/l09/Callers.kt"],
  "run": "./gradlew :generics:test --tests 'workbench.generics.l09.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, all seven failed. Read `Model.kt` and `Callers.kt`, and do not change them.",
   "In `CardIndex.kt`, write `register` and `get(type)`. Use `type.cast` for the result, and the message of the comment for a card that is not there.",
   "Make the `get()` with no argument `inline` with a `reified T`. Run the tests. Five pass now.",
   "Write `registerTyped(type, impl)` and `getTyped(type)` with the map `byType`.",
   "Make the two short forms `inline` with a `reified T`, and use `typeOf<T>()`. Run, until all seven tests pass."
  ],
  "hints": [
   "`cast` and `typeOf` need an import: `kotlin.reflect.cast` and `kotlin.reflect.typeOf`. They do not need `kotlin-reflect`.",
   "A public inline function cannot read a private map. Each short form calls the long form.",
   "`getTyped<T>()` needs `as T` and `@Suppress(\"UNCHECKED_CAST\")`. Write a comment that says why the cast is safe."
  ],
  "done_when": "All seven tests in `CardIndexTest` pass."
 },
 "drill": {
  "title": "Write a card index with a KClass key",
  "minutes": 5,
  "prompt": "Close this page. Write a `CardIndex` in Kotlin with `register(type, impl)`, `get(type)` and `get<T>()`. Use `KClass` keys and a cast with a check. Then write the Java form with `Class<T>`. At the end, write one line in each language that gives a key for `List<String>`.",
  "answer": {"lang": "kotlin", "src": "class CardIndex {\n    private val byClass = HashMap<KClass<*>, Any>()\n\n    fun <T : Any> register(type: KClass<T>, impl: T) { byClass[type] = impl }\n\n    fun <T : Any> get(type: KClass<T>): T =\n        type.cast(byClass[type] ?: throw NoSuchElementException(\"no card for ${type.simpleName}\"))\n\n    inline fun <reified T : Any> get(): T = get(T::class)\n}\n\nval key: KType = typeOf<List<String>>()",
   "alt": {"lang": "java", "title": "The Java form", "src": "final class CardIndex {\n    private final Map<Class<?>, Object> byClass = new HashMap<>();\n\n    <T> void register(Class<T> type, T impl) { byClass.put(type, impl); }\n\n    <T> T get(Class<T> type) {\n        Object impl = byClass.get(type);\n        if (impl == null) throw new NoSuchElementException(\"no card for \" + type.getSimpleName());\n        return type.cast(impl);\n    }\n}\n\n// with the TypeRef of this lesson\nType key = new TypeRef<List<String>>() {}.type;"}}
 },
 "recap": [
  "A `KClass` and a Java `Class` describe a class. A `KType` describes a full type: the class, the type arguments and the `?`.",
  "`Apple::class` is an exact `KClass<Apple>`. `fruit::class` is a `KClass<out Fruit>`, because the real class is some subtype.",
  "`.java` and `.kotlin` convert between the two class objects. `isInstance`, `cast` and `safeCast` check the real class.",
  "Names, checks, casts and `typeOf` need no extra jar. Questions about a declaration, such as `isData`, need `kotlin-reflect`.",
  "Use a `KClass` key for a plain type and a `KType` key for a generic type. If not, the second shelf replaces the first.",
  "In Java, `new TypeRef<List<String>>() {}` keeps the full type in the declaration of a subclass. In a generic method, it holds only `T`."
 ],
 "quiz": [
  {"q": "`val fruit: Fruit = pickFruit()`. Which line compiles?",
   "options": ["`val k: KClass<Fruit> = fruit::class`", "`val k: KClass<Apple> = fruit::class`", "`val k: KClass<out Fruit> = fruit::class`", "`val k: KClass<Fruit?> = fruit::class`"],
   "answer": 2,
   "why": "The compiler knows only that the value is some `Fruit`. `Fruit::class` gives the exact `KClass<Fruit>`. `KClass<Fruit?>` breaks the bound `T : Any`."},
  {"q": "A Gradle project has no `kotlin-reflect`. Which line throws at run time?",
   "options": ["`Apple::class.simpleName`", "`Apple::class.isInstance(fruit)`", "`typeOf<List<String>>().arguments`", "`Storeroom::class.objectInstance`"],
   "answer": 3,
   "why": "`objectInstance` is a question about a declaration. `ReflectDemo` gave `KotlinReflectionNotSupportedError` for it. The standard library answers the other three."},
  {"q": "A service locator holds a `Repository<Order>` and a `Repository<Customer>`. Which key do you use?",
   "options": ["`Repository::class`, with a cast at each read", "`typeOf<Repository<Order>>()`, a `KType`", "`Repository::class.java`, because a Java class knows more", "`repository::class.qualifiedName`, a `String` key"],
   "answer": 1,
   "why": "The two repositories have one class, so each key from the class is the same key, and the second entry replaces the first. A `KType` has the type argument, so the two keys are different."},
  {"q": "Java: `static <T> Type listToken() { return new TypeRef<List<T>>() {}.type; }`. What does `Tokens.<String>listToken()` give?",
   "options": ["`java.util.List<T>`", "`java.util.List<java.lang.String>`", "The class `java.util.List`, with no argument", "A `ClassCastException` in the constructor"],
   "answer": 0,
   "why": "The compiler makes the subclass one time, and its declaration has the letter `T`. The `String` of the caller does not come in. `TypeTokenDemoJava` printed `java.util.List<T>`."},
  {"q": "`get<T>()` is an inline function with a reified `T`. A person on your team writes `fun <T : Any> lookup(index: CardIndex): T = index.get<T>()`. What happens?",
   "options": ["It compiles, and gives the tool for each `T`", "It compiles, and always gives the first tool", "It does not compile, because the `T` of `lookup` is erased", "It compiles, and throws a `ClassCastException`"],
   "answer": 2,
   "why": "The message is `Cannot use 'T' as reified type parameter. Use a class instead.` Make `lookup` an `inline` function with a `reified T`, or give it a parameter of the type `KClass<T>`.",
   "from": "gen-08"}
 ],
 "flashcards": [
  {"front": "Which object knows that a type is `List<String>?`, and not only `List`?", "back": "A `KType`, from `typeOf<List<String>?>()`. A `KClass` knows only the class."},
  {"front": "`fruit: Fruit`. What is the type of `fruit::class`, and why?", "back": "`KClass<out Fruit>`. The real class is some subtype of `Fruit`. Java gives `Class<? extends Fruit>`."},
  {"front": "Why does `KClass<String?>` not compile?", "back": "The declaration is `KClass<T : Any>`. `String?` has no class of its own: it uses the class `String`."},
  {"front": "How do you go from a `KClass` to a `Class`, and back?", "back": "`k.java` gives the `Class`, and `c.kotlin` gives the `KClass`. For a value, `x.javaClass` gives the `Class`."},
  {"front": "What does `Storeroom::class.objectInstance` do with no `kotlin-reflect`?", "back": "It throws `KotlinReflectionNotSupportedError` at run time. The code compiles."},
  {"front": "A map has `KClass` keys. You add a `Shelf<Apple>` and a `Shelf<Lemon>`. What is in the map?", "back": "Only the lemons. The two keys are `Shelf::class`. Use `typeOf<Shelf<Apple>>()` as the key."},
  {"front": "What does the `{}` do in `new TypeRef<List<String>>() {}`?", "back": "It makes a subclass with no name. The declaration of that class keeps `List<String>`, and reflection can read it."}
 ],
 "terms": [
  {"term": "KClass", "plain": "The Kotlin object for a class, such as `Apple::class`."},
  {"term": "Class", "plain": "The Java object for a class: `Apple.class`, or `Apple::class.java` in Kotlin."},
  {"term": "KType", "plain": "The Kotlin object for a full type: class, type arguments and `?`. `typeOf<T>()` makes it."},
  {"term": "Class literal", "plain": "The form `Name::class`. Its type is exact."},
  {"term": "Reflection", "plain": "The part of a library that gives a program data about its own classes."},
  {"term": "kotlin-reflect", "plain": "A separate jar that answers questions about Kotlin declarations: members, subclasses, data classes."},
  {"term": "Anonymous subclass", "plain": "A subclass with no name, written at the place of its one use."},
  {"term": "Super type token", "plain": "An object of an anonymous subclass that keeps a full generic type in the declaration of its superclass."}
 ],
 "explain_back": {
  "prompt": "A person on your team asks: \"Why do we need `typeOf`? `T::class` gives us the type.\" Explain the difference with a `Shelf<Apple>` and a `Shelf<Lemon>`, and say what Java uses.",
  "answer": "`T::class` gives the class, and not the type. `Shelf<Apple>` and `Shelf<Lemon>` are two types with one class, so a map with `KClass` keys has space for only one of them. In our demo, the lemons replaced the apples with no message. `typeOf<Shelf<Apple>>()` gives a `KType`. It has the class, the type arguments and the `?`, so the two shelves have two keys. An object does not have this data, because of erasure. The compiler writes it at the place of the `typeOf` call. Java has no `typeOf`. It uses a super type token: `new TypeRef<Shelf<Apple>>() {}` makes a subclass with no name, and its declaration keeps the full type."
 },
 "deeper": {
  "minutes": 6,
  "body": """Look at the parts of a `KType`. Run this command in the `labs` folder:

```text
./gradlew :generics:demo -Pmain=workbench.generics.l09.demo.TypeDetailsDemoKt
```

On the test Mac, it printed:

```text
MutableList<Number>:     INVARIANT
MutableList<out Number>: OUT
List<*>:                 [*]
one key? false
List or MutableList? false, one class? true
```

A `KType` keeps the `out` of each argument and the star. So `MutableList<Number>` and `MutableList<out Number>` are two keys. That is correct, but it can surprise you in a map.

The last line is a surprise too. `List` and `MutableList` are two types of Kotlin, and they are one class on the JVM: `java.util.List`. So `List::class == MutableList::class` is `true`. The two `KType` objects are different.

The Java twin, `TypeDetailsDemoJava`, shows the same for wildcards. `List<Number>` and `List<? extends Number>` are two different `Type` objects.

The container of this lab has a name: a typesafe heterogeneous container. The name is from Joshua Bloch. Source: the article of Neal Gafter on super type tokens. A `Class` key has no space for `List<String>`, and the article starts from that limit."""
 },
 "sources": [
  {"title": "Reflection (Kotlin documentation)", "url": "https://kotlinlang.org/docs/reflection.html"},
  {"title": "typeOf (Kotlin standard library)", "url": "https://kotlinlang.org/api/core/kotlin-stdlib/kotlin.reflect/type-of.html"},
  {"title": "Object.getClass (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/lang/Object.html#getClass()"},
  {"title": "Super Type Tokens (Neal Gafter)", "url": "https://gafter.blogspot.com/2006/12/super-type-tokens.html"},
  {"title": "TypeReference (Jackson API)", "url": "https://fasterxml.github.io/jackson-core/javadoc/2.13/com/fasterxml/jackson/core/type/TypeReference.html"}
 ]
}
out = ROOT / "content/lessons/gen-09.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
