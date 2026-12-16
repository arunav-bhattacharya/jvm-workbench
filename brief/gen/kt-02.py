"""Lesson kt-02, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/kt-02.py

Each output and each compiler message in this lesson comes from a run or a compile of a lab demo on the test Mac
(Apple M2 Max, 12 cores, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21, Gradle with --offline). The runs are listed in
brief/retrofit/kt-02.md.
"""
import json, pathlib, re, sys, textwrap
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, compare, figure, flow

UNIT = "l02"
SRC = "labs/kotlin/src"
J, K = f"{SRC}/demo/java/workbench/kotlin/{UNIT}/demo", f"{SRC}/demo/kotlin/workbench/kotlin/{UNIT}/demo"
MACHINE = "the test Mac (Apple M2 Max, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21)"
read = lambda p: (ROOT / p).read_text()
run = lambda cls: f"./gradlew :kotlin:demo -Pmain=workbench.kotlin.{UNIT}.demo.{cls}"
def demo(name):
    """A Kotlin demo and its Java twin, read from the lab files."""
    return {"lang": "kotlin", "title": f"{name}.kt", "src": read(f"{K}/{name}.kt"), "run": run(name + "Kt"), "file": f"{K}/{name}.kt",
            "alt": {"lang": "java", "title": f"{name}Java.java", "src": read(f"{J}/{name}Java.java"), "run": run(name + "Java"), "file": f"{J}/{name}Java.java"}}
def cut(path, first, last, skip=0):
    """The lines of a demo from the line that contains `first` to the next line that contains `last`, with no indent."""
    rows = read(path).splitlines()
    a = [i for i, r in enumerate(rows) if first in r][skip]
    b = next(i for i, r in enumerate(rows) if i >= a and last in r)
    return textwrap.dedent("\n".join(rows[a:b + 1]))
def jv(name, first, last, skip=0): return cut(f"{J}/{name}.java", first, last, skip)
def kt(name, first, last, skip=0): return cut(f"{K}/{name}.kt", first, last, skip)
def pair(java, kotlin):
    return f"```java\n{java}\n```\n\n```kotlin\n{kotlin}\n```"
def save(L, video_min=0.0):
    """Write the record, and print the time estimate: read time, boxes, task, questions, drill, video."""
    words = [len(re.sub(r"```.*?```", " ", s["body"], flags=re.S).split()) for s in L["sections"]]
    m = sum(words) / 130 + sum(s["try"]["minutes"] for s in L["sections"] if "try" in s) + 3 * len(L["lab"]["steps"]) + 5 + L["drill"]["minutes"] + video_min
    out = ROOT / f"content/lessons/{L['id']}.json"
    out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
    print(out, words, f"estimate {m:.0f} min, record says {L['minutes']}")

# ------------------------------------------------------------------ part 1 (the video is at this index)
S0 = """Give each kind of number its own value class. Then the compiler stops a wrong unit, and the running program still has a plain `long`.

The parcel desk of a print shop has two numbers for each parcel: the weight in grams and the number of sheets. With `Long` for each of them, `ship(sheets)` compiles. The shop then sends a parcel that weighs 500 sheets.

A wrapper class finds this error. In Java, use a record. In Kotlin, use a value class:

""" + pair(jv("ValueClassDemoJava", "record GramsRecord", "negative weight") + "\n    }\n}", kt("ValueClassDemo", "@JvmInline", "toString") + "\n}\n\n" + kt("ValueClassDemo", "fun ship(", "fun ship(")) + """

On """ + MACHINE + """, `ship(sheets)` now gives `Argument type mismatch: actual type is 'Long', but 'Grams' was expected.`

What is left of `Grams` in the class file? `javap` is a tool of the JDK that lists the methods of a class. For the demo, it gave these lines, here with short names:

```text
String ship-P0HeBCA(long)
long   constructor-impl(long)
long   plus-vak4SgM(long, long)
Grams  box-impl(long)
```

So `Grams(150)` is a call of `constructor-impl`. It runs your `init` block and gives the same `long` back. `plus` adds two `long` numbers. No object is made. The class `Grams` is still there, with `box-impl`, for the places where an object is necessary. Part 3 shows them.

The check in `init` works: `Grams(-1)` gave `negative weight: -1`.

Is a type alias not the same? `typealias GramsAlias = Long` is only a second name. In the demo, `shipAlias(sheets)` compiled and printed `shipped 500 g (alias)`.

You use value classes already: `UInt`, `ULong`, `Duration` and `Result` are value classes.

Next action: run the box below, and then send the sheets to `ship`."""
ST0 = [(("ship(Grams(150))", "ship(Grams(150))"), ("your code", "your code"), "sky"),
       (("The compiler", "The compiler"), ("checks the unit", "checks the unit"), "mint"),
       (("ship(150)", "ship(150)"), ("a long at run time", "a long at run time"), "acc")]
L0 = "Three stages in order. First, your code calls ship with Grams of 150. Second, the compiler checks the unit. Third, at run time, ship gets 150, a plain long with no object."
FIG0 = figure("The compiler checks the unit, and then only the number is left", "One call from the source code to the running program.",
              flow(L0, ST0, True), flow(L0, ST0, False), "From `javap` on `ValueClassDemo`. The real name in the class file is `ship-P0HeBCA`. Part 4 explains it.")

# ------------------------------------------------------------------ part 2
S1 = """Use a value class for a number that you keep in many objects. It needs the same memory as a plain `Long` property, and an ordinary wrapper needs more.

`ParcelBytesDemo` makes 100,000 parcels and keeps them. Each parcel knows its weight in one of four ways:

""" + pair(jv("ParcelBytesDemoJava", "record GramsRecord", "record RecordParcel"), kt("ParcelBytesDemo", "data class GramsBox", "class BoxParcel")) + """

The demo counts the bytes of new objects for each parcel. Each of three runs on the test Mac gave the same numbers:

| The weight is | Bytes for each parcel |
|---|---|
| `Long` | 24 |
| `Grams`, a value class | 24 |
| `Grams?` | 40 |
| `GramsBox`, a data class | 40 |

The first two parcels are one object with the number in it. The last parcel is an object with a reference, and the reference points to a second object with the number. For a million parcels, that is 16 MB more.

The surprise is the third line. `Grams?` can be `null`, and a `long` cannot be `null`. So the compiler keeps a reference here, and it makes an object for each weight. Only the question mark is different.

In Java, the record gave 40 bytes, and the `long` gave 24. There is no type between the two.

This demo keeps its objects. An object with a short life is a different case: the JIT compiler can remove it. The lesson on inline functions measures that.

Other JVM options can change the size of an object, so your numbers can be different. The difference between the lines is the point.

Next action: run the box below, and give the cheap parcel a question mark."""
ROWS1 = [("data class GramsBox", 40, "40 bytes", "stone"), ("Grams?", 40, "40 bytes", "stone"), ("value class Grams", 24, "24 bytes", "sky"), ("Long", 24, "24 bytes", "sky")]
L1 = "Bars of the bytes for each parcel. Data class GramsBox: 40. Grams with a question mark: 40. Value class Grams: 24. Long: 24."
FIG1 = figure("A value class needs no more memory than a Long", "The bytes of new objects for each parcel with its weight.",
              bars(ROWS1, 40, L1, 2, True), bars(ROWS1, 40, L1, 2, False), "From `ParcelBytesDemo` on the test Mac, with 100,000 parcels for each bar. Three runs gave the same numbers.")

# ------------------------------------------------------------------ part 3
S2 = """Look at the type of the place where the value goes. If the place has the type of the value class, the value is plain. If the place has a different type, the value gets an object around it.

The word for this step: boxing. Java does the same with `long` and `Long`. `BoxingDemo` has a value class `Sheets`, and it puts one value in four places that box:

""" + pair(jv("BoxingDemoJava", "static Object asGeneric", "static Object asGeneric") + "\n\n" + jv("BoxingDemoJava", "Object boxed", "Object boxed"), kt("BoxingDemo", "class PrintRun", "fun asInterface")) + """

The four places are:

- a type parameter such as `T`
- a type with `?`, such as `Sheets?`
- an interface of the class, here `Counted`
- `Any`, and each element of a collection, also in `listOf(s)`.

For each one, the demo printed the class name `Sheets`. In the class file, `main` has four calls of `Sheets.box-impl`. For the property in `PrintRun`, it printed `long`.

So a `List<Sheets>` has one object for each element, the same as a `List<Long>`. For millions of numbers in a busy loop, use a `LongArray`.

How do you compare two values? `==` compares the numbers: `s == Sheets(1_999)` gave `true`, with no object. `===` asks if two things are the same object, and that has no answer here. The compiler stops you: `Identity equality for arguments of types 'Sheets' and 'Sheets' is prohibited.`

Java permits this question for `Long`. In the Java twin, two `Long` objects with 1,999 gave `false` for `==`, and two with 100 gave `true`. The JDK shares the objects for small numbers.

Next action: run the box below, and count the calls of `box-impl`."""
L2 = ("The value 1,999 in two places. Left, a PrintRun object with a property of the type Sheets: the number is in the object. Right, a list: the list has a reference, and an arrow goes from it to a second object, Sheets, with the number in it.")
def d2(s, x, y, listed):
    if not listed:
        s.rect(x + 2, y + 6, 316, 84, "card sky")
        s.text(x + 160, y + 30, "PrintRun object", "lbl")
        s.card(x + 100, y + 42, 120, 34, "1,999", "peach")
    else:
        s.rect(x + 2, y + 6, 130, 84, "card sky")
        s.text(x + 67, y + 30, "List object", "lbl")
        s.card(x + 12, y + 42, 110, 34, "reference", "stone")
        s.line(x + 136, y + 59, x + 178, y + 59, "ln", True)
        s.rect(x + 184, y + 6, 134, 84, "card acc")
        s.text(x + 251, y + 30, "Sheets object", "lbl on-acc")
        s.card(x + 198, y + 42, 106, 34, "1,999", "peach")
    s.text(x + 160, y + 116, "two objects" if listed else "one object", "cap")
A2, B2 = ("A property of the type Sheets", lambda s, x, y: d2(s, x, y, False)), ("An element of a list", lambda s, x, y: d2(s, x, y, True))
FIG2 = figure("In a property, the number is in the object, and in a list it has its own object", "The same `Sheets(1_999)` in two places.".replace("`", ""),
              compare(L2, 124, A2, B2, True), compare(L2, 124, A2, B2, False), "From `BoxingDemo` on the test Mac. A type parameter, `Sheets?`, an interface and `Any` are the same as the list.")

# ------------------------------------------------------------------ part 4
S3 = """Look for a hyphen in the name when Java cannot find your function. The compiler changes the name of each function that takes a value class.

`MangledNamesDemo` has two functions with the name `describe`:

""" + pair("// Java has no value class. With a record, the two methods have two different parameter types.\nstatic String describe(OrderIdRecord id) { ... }\nstatic String describe(String text) { ... }", kt("MangledNamesDemo", "fun describe(id", "fun describe(text")) + """

At run time, an `OrderId` is a `String`. So the two functions have the same name and the same parameter type, and a class file cannot have that. The demo lists the real names:

```text
String describe-vsk73mk(String)
String describe(String)
long heaviest()
```

The compiler added a hyphen and a stable code. This has the name mangling. It does two things. It keeps the two functions apart. It also keeps Java out, because a Java name cannot have a hyphen. `ValueClassDemoKt.ship(199L)` in Java gives `cannot find symbol`.

The rules for a class are wider. The demo has a class `Scale` with a property and a method of the type `Grams`:

- The getter is `getLast-mYIfdxc`.
- The method that gives a `Grams` is `first-mYIfdxc`.
- The constructor `Scale(long)` is private. `new Scale(2_500L)` in Java gives `Scale(long) has private access in Scale`.

A function outside a class that only gives a `Grams` keeps its name. `heaviest()` gives Java a plain `long`, and the unit is gone.

Libraries see the same names. Some libraries read your classes by reflection: they look for getters by name while the program runs. Try your JSON library and your database library with one value class before you use many.

Next action: run the box below, and find the two names with a hyphen in `Scale`."""
L3 = ("The name ship-P0HeBCA(long) in four parts. ship is your name. The hyphen is not possible in a Java name. P0HeBCA is a stable code from the compiler. long is the real type of the parameter.")
PARTS3 = (("ship", "your name", "sky"), ("-", "not in Java names", "acc"), ("P0HeBCA", "a stable code", "lilac"), ("(long)", "the real type", "stone"))
def name3(wide):
    if wide:
        s = Svg(700, 92, L3)
        for i, (t, n, hue) in enumerate(PARTS3):
            s.card(10 + i * 172, 8, 164, 40, t, hue), s.line(92 + i * 172, 52, 92 + i * 172, 64, "ln-b"), s.text(92 + i * 172, 80, n, "cap")
        return s.svg()
    s = Svg(340, 4 * 48 + 4, L3)
    for i, (t, n, hue) in enumerate(PARTS3):
        s.card(32, 6 + i * 48, 120, 36, t, hue), s.line(156, 24 + i * 48, 174, 24 + i * 48, "ln-b"), s.text(182, 29 + i * 48, n, "cap", "start")
    return s.svg()
FIG3 = figure("The hyphen in the name keeps Java out", "The name of `fun ship(weight: Grams)` in the class file, in four parts.".replace("`", ""),
              name3(True), name3(False), "From `javap` on `ValueClassDemo`. The code after the hyphen is the same in each build of this function.")

# ------------------------------------------------------------------ part 5
S4 = """Open one door for Java, and check the number again behind it. Java gives your function a plain `long`, and no `init` block runs on the way.

The quick door is `@JvmName`. It sets the name in the class file, so there is no hyphen:

""" + pair(jv("ValueClassDemoJava", "System.out.println(ValueClassDemoKt.shipFromJava(199L))", "shipFromJava(-5L)"), kt("ValueClassDemo", "@JvmName", "fun shipJava")) + """

On the test Mac, the second Java line printed `shipped -5 g`. A `Grams` can never be negative in Kotlin, and here is one. Java made no `Grams`. It called the function with a number.

The repair is to build the value again in the function: `Grams(weight.value)`. With this change, the same call gave `negative weight: -5`.

A second way is a function with plain parameters, such as `reprintForJava` in the worked example. It builds the value classes itself, so each check runs.

The third way is `@JvmExposeBoxed`, from Kotlin 2.2. It gives Java a real class with a public constructor:

""" + pair(jv("ExposeBoxedDemoJava", "Copies copies", "describeRun"), kt("ExposeBoxedDemo", "@JvmExposeBoxed", "doubled()") + "\n}\n\n" + kt("ExposeBoxedDemo", "fun describeRun", "fun describeRun")) + """

`new Copies(-1)` in Java gave `negative copies: -1`, because this constructor runs `init`. `describeRun` is now there two times: one with a hyphen for Kotlin, and one that takes a `Copies` object.

This annotation is experimental, so it can change. Without `@OptIn(ExperimentalStdlibApi::class)`, the build stops. The documentation also names an option for a full module, `-Xjvm-expose-boxed`. Not measured on the test Mac.

Next action: run the box below, and then repair the first door."""
L4 = ("A negative number from Java on two ways. Left, with JvmName: the arrow goes past the check of init and straight into the function, so the result is wrong. Right, with the public constructor from JvmExposeBoxed: the arrow goes into the check of init and stops there. No arrow goes to the function.")
def d4(s, x, y, boxed):
    s.card(x + 50, y, 220, 34, "Java: a negative number", "peach")
    s.card(x + 50, y + 72, 220, 46, "init", "butter", sub="no negative number")
    s.card(x + 50, y + 156, 220, 46, "Your function", "sky" if boxed else "acc", sub="no call" if boxed else "shipped -5 g")
    if boxed:
        s.line(x + 160, y + 38, x + 160, y + 67, "ln", True)
    else:
        s.line(x + 274, y + 17, x + 298, y + 17, "ln"), s.line(x + 298, y + 17, x + 298, y + 179, "ln"), s.line(x + 298, y + 179, x + 275, y + 179, "ln", True)
    s.text(x + 160, y + 228, "the call stops at the check" if boxed else "the call goes past the check", "cap")
A4, B4 = ("@JvmName", lambda s, x, y: d4(s, x, y, False)), ("@JvmExposeBoxed", lambda s, x, y: d4(s, x, y, True))
FIG4 = figure("With JvmName, a wrong number goes around the check", "A negative number from Java on its way to a Kotlin function.",
              compare(L4, 236, A4, B4, True), compare(L4, 236, A4, B4, False), "From `ValueClassDemoJava` and `ExposeBoxedDemoJava` on the test Mac. With `@JvmName`, build the value again in the function.")

# ------------------------------------------------------------------ part 6
S5 = """Put exactly one value into a value class. If an idea has two parts, use a data class.

A paper size has a width and a height. Can it be a value class? No. Give `Grams` a second property, and the compiler says:

```text
Value class must have exactly one primary constructor parameter.
```

Why only one? Kotlin keeps the value in a type that the JVM already has, such as `long`. The JVM has no type for two numbers with no object. The notes of the Kotlin team say the same: there is no efficient way yet for more than one field.

A value class has more limits, and each one is a compiler error:

- A property with its own stored value: `Value class cannot have properties with backing fields.`
- A superclass: `Value class cannot extend classes.` An interface is permitted.
- A `var` in the constructor.

The JVM will get objects with no identity from Project Valhalla. Its first step is JEP 401, value objects. Not measured on the test Mac: JDK 25 does not have it. Source: the pages of the project and the code of JDK 28, where it is a preview feature. A preview is off until you use an option.

That is also why you write `@JvmInline`. Without it, the compiler says: `Value classes without '@JvmInline' annotation are not yet supported.` The Kotlin notes keep the form with no annotation for Valhalla.

Where is a value class good today?

- Ids: `CustomerId` and `PrintJobId` are two strings that nobody can swap.
- Measures with one unit: `Grams`, `Sheets`.
- Text with a check: an ISBN.

Where is it bad? In functions that Java calls frequently, and in classes that a library reads by reflection.

Next action: run the box below, and read the first error."""

# ------------------------------------------------------------------ the record
L = {
 "id": "kt-02", "format": 2,
 "title": "Value classes and what they compile to",
 "minutes": 65,
 "goal": "By the end, you can write a value class with a check, and say where it is a plain `long` and where an object. You can also read its changed names in `javap`, and give Java a door that keeps the check.",
 "before": [{"id": "dop-01", "idea": "A Java record is a class for data. Each `new` makes an object."},
            {"id": "gen-08", "idea": "The JVM erases a type parameter, so code with `T` needs an object."},
            {"id": "pat-06", "idea": "`==` on two `Integer` or `Long` objects in Java asks for the same object, and small numbers share one."}],
 "warmup": {
  "q": "`@JvmInline value class Weight(val grams: Long)`. `a` and `b` have the type `Weight`. Which line makes a `Weight` object when the program runs?",
  "options": ["`val total = a + b`, with an operator in the class", "`val both = listOf(a, b)`", "`Parcel(a)`, with `class Parcel(val weight: Weight)`", "None: the JVM never sees a `Weight` object"],
  "answer": 1,
  "why": "A list keeps objects, so each element becomes a `Weight` object. The sum is a static method with two `long` numbers, and `Parcel` has a `long` field. `BoxingDemo` shows the same with `Sheets`. Many people choose the last line, because they read that a value class has no object. Part 3 lists the places that need one."
 },
 "sections": [
  {"h": "A type for the compiler, a number for the JVM", "body": S0, "figure": FIG0,
   "refs": [{"title": "Inline value classes (Kotlin documentation)", "url": "https://kotlinlang.org/docs/inline-classes.html", "kind": "docs"}],
   "try": {"title": "See what is left of Grams", "minutes": 4,
    "steps": ["Run the command of the box. Then run this command in `labs`: `javap -p -cp kotlin/build/classes/kotlin/demo workbench.kotlin.l02.demo.ValueClassDemoKt workbench.kotlin.l02.demo.Grams`.",
              "Find `ship`, `constructor-impl` and `plus`. Write down the type of each parameter.",
              "Remove the `//` before the last line of `main`, and run. Read the message, and undo the change."],
    "code": demo("ValueClassDemo"),
    "expect": "The demo prints `shipped 199 g`, `shipped 500 g (alias)` and `rejected: negative weight: -1`. Each parameter in the list is a `long`. The last line gives `Argument type mismatch: actual type is 'Long', but 'Grams' was expected.`"}},
  {"h": "What a wrapper costs in memory", "body": S1, "figure": FIG1,
   "try": {"title": "Count the bytes for each parcel", "minutes": 3,
    "steps": ["Write the order of the four lines that you expect, from small to large. Then run the command of the box.",
              "Change `class ValueParcel(val weight: Grams)` to `Grams?`. Write the number that you expect, and run.",
              "Undo the change."],
    "code": demo("ParcelBytesDemo"),
    "expect": "24, 24, 40 and 40 bytes. With `Grams?`, the second line also gives 40: the parcel now has a reference to an object."}},
  {"h": "Where the object comes back", "body": S2, "figure": FIG2,
   "try": {"title": "Count the boxes", "minutes": 4,
    "steps": ["Run the command of the box. The first line gives the type of a field, and the next four lines give a class name.",
              "Run this command in `labs`: `javap -c -p -cp kotlin/build/classes/kotlin/demo workbench.kotlin.l02.demo.BoxingDemoKt`. Count the lines with `box-impl`.",
              "Remove the `//` before the last line of `main`, and run. Read the message, and undo the change."],
    "code": demo("BoxingDemo"),
    "expect": "The field is a `long`, and the other four lines print `Sheets`. `javap` shows four calls of `box-impl` and one of `equals-impl0`. The last line gives `Identity equality for arguments of types 'Sheets' and 'Sheets' is prohibited.`"}},
  {"h": "A hyphen in the name", "body": S3, "figure": FIG3,
   "try": {"title": "List the real names", "minutes": 4,
    "steps": ["Run the command of the box. Find the constructor that Java cannot use.",
              "Run the Java twin. Which of the two `describe` functions does Java call?",
              "In the twin, remove the `//` before `new Scale(2_500L);`, and run. Read the message, and undo the change."],
    "code": demo("MangledNamesDemo"),
    "expect": "`Scale` has `first-mYIfdxc()`, `getLast-mYIfdxc()` and `private Scale(long)`. The Java twin prints `text order-7781` and `2500`: the `String` function and a plain `long`. The last step gives `Scale(long) has private access in Scale`."}},
  {"h": "A door for Java that keeps the check", "body": S4, "figure": FIG4,
   "refs": [{"title": "Calling Kotlin from Java (Kotlin documentation)", "url": "https://kotlinlang.org/docs/java-to-kotlin-interop.html", "kind": "docs"},
            {"title": "What's new in Kotlin 2.2.0 (@JvmExposeBoxed)", "url": "https://kotlinlang.org/docs/whatsnew22.html", "kind": "docs"}],
   "try": {"title": "Repair the quick door", "minutes": 4,
    "steps": ["Run the Java twin of `ValueClassDemo`: `./gradlew :kotlin:demo -Pmain=workbench.kotlin.l02.demo.ValueClassDemoJava`. Find the negative parcel.",
              "In `ValueClassDemo.kt`, change `$weight` in `shipJava` to `${Grams(weight.value)}`, and run the twin again. Then undo the change.",
              "Run the two programs of this box. The Java one uses the constructor."],
    "code": demo("ExposeBoxedDemo"),
    "expect": "The twin prints `shipped -5 g` first. After the change, it stops with `IllegalArgumentException: negative weight: -5`. The programs of the box print `a run of 250 copies`, and the Java one also prints `rejected: negative copies: -1`."}},
  {"h": "One value only", "body": S5,
   "no_figure": "The part gives one rule, its compiler errors and a list of good uses. No thing moves, and there are no two versions to compare.",
   "try": {"title": "Try a second property", "minutes": 3,
    "steps": ["In `ValueClassDemo.kt`, change `Grams(val value: Long)` to `Grams(val value: Long, val unit: String)`, and run.",
              "Read the first line that starts with `e:`. Then undo the change.",
              "Delete the line `@JvmInline`, and run. Read the message, and undo the change."],
    "code": demo("ValueClassDemo"),
    "expect": "First: `Value class must have exactly one primary constructor parameter.` The other errors are the calls with one argument. Then: `Value classes without '@JvmInline' annotation are not yet supported.`"}}
 ],
 "analogy": "Picture the parcel desk of a print shop. Each number on a job sheet has a unit: 500 sheets, 2,500 grams. A clerk reads the units. A sheet with \"weight: 500 sheets\" goes back.\n\nIn the back room, the units are gone. The scale and the label printer see only numbers. The clerk is the compiler, and the back room is the JVM.\n\nOne shelf takes only envelopes: the shared shelf for all kinds of things. A number on this shelf goes into an envelope with its unit on the front. The clerk calls this a box.\n\nJava comes in through the side door, past the clerk. It brings a number, and nobody reads the unit.\n\nThe picture breaks in one place. An envelope stays the same envelope on each shelf. A boxed value does not: put it in two lists, and you get two objects.",
 "in_your_world": "Search your code for functions with two `String` parameters that are ids, or two `Long` parameters with different units. Each one is a swap that the compiler cannot find. Start with the pair that caused an error before.\n\nThen look at the classes that go to JSON or to the database. Write one small test with a value class in such a class. The getter has a name such as `getLast-mYIfdxc`, and not each library expects that.",
 "mistake": "The usual mistake is `@JvmName` on a function with a value class, so that Java can call it. The program compiles, and the tests in Kotlin pass. Then Java sends -5, and no `init` block runs.\n\nGive Java a function with plain parameters, and build the value class in it. Then the check is on the only way in.",
 "compare": {
  "title": "A weight with a check: record and value class",
  "java": {"title": "ValueClassDemoJava.java", "src": jv("ValueClassDemoJava", "record GramsRecord", "negative weight") + "\n    }\n}"},
  "kotlin": {"title": "ValueClassDemo.kt", "src": kt("ValueClassDemo", "@JvmInline", "toString") + "\n}"},
  "note": "The two check the number one time, when you build the value. The two compare by value.\n\nEach `new GramsRecord(...)` makes an object. In a parcel that you keep, this was 16 bytes more. `Grams(...)` gives a `long` back, so a function with a `Grams` costs the same as a function with a `long`.\n\nThe price of the value class is on the Java side. Java cannot call `ship`, and it cannot make a `Grams`."
 },
 "worked": {
  "title": "From two strings to two types, with a door for Java",
  "steps": [
   {"say": "The shop prints an old job again for a customer. The function takes two strings. Read the last line: what does it print?",
    "code": kt("ReprintDemo", "fun reprintLoose", "fun reprintLoose") + "\n\n" + kt("ReprintDemo", "println(reprintLoose", "println(reprintLoose"), "lang": "kotlin",
    "alt_code": "static String reprintLoose(String customer, String job) {\n    return \"print \" + job + \" again for \" + customer;\n}\n\nreprintLoose(\"job-42\", \"c-17\");   // swapped, and it compiles", "alt_lang": "java"},
   {"say": "It prints `print c-17 again for job-42`. The ids are swapped, and nobody stopped it. Give each id its own type, with a check.",
    "code": kt("ReprintDemo", "@JvmInline", "fun reprint(customer"), "lang": "kotlin",
    "alt_code": jv("ReprintDemoJava", "record CustomerIdJava", "return \"print") + "\n}", "alt_lang": "java"},
   {"say": "Now swap the two arguments. The compiler stops the call two times: `actual type is 'PrintJobId', but 'CustomerId' was expected`, and the same for the second argument.",
    "code": "reprint(PrintJobId(\"job-42\"), CustomerId(\"c-17\"))   // does not compile", "lang": "kotlin",
    "alt_code": "reprint(new PrintJobIdJava(\"job-42\"), new CustomerIdJava(\"c-17\"));\n// error: incompatible types: PrintJobIdJava cannot be converted to CustomerIdJava", "alt_lang": "java"},
   {"say": "An old Java program also prints jobs again. Give it a door with plain strings. The door builds the two value classes, so the two checks run.",
    "code": kt("ReprintDemo", "fun reprintForJava", "fun reprintForJava"), "lang": "kotlin",
    "alt_code": jv("ReprintDemoJava", "System.out.println(ReprintDemoKt", "swapped"), "alt_lang": "java"},
   {"say": "Run `./gradlew :kotlin:demo -Pmain=workbench.kotlin.l02.demo.ReprintDemoJava`. The swapped call from Java gives `rejected: not a customer id: job-42`. Java finds the error at run time, and Kotlin finds it at compile time.",
    "code": "println(reprint(CustomerId(\"c-17\"), PrintJobId(\"job-42\")))", "lang": "kotlin",
    "alt_code": "ReprintDemoKt.reprintForJava(\"c-17\", \"job-42\");", "alt_lang": "java"}
  ]
 },
 "lab": {
  "title": "Weight and JobId, with a check and a door for Java",
  "minutes": 15,
  "files": ["labs/kotlin/src/main/kotlin/workbench/kotlin/l02/Weight.kt", "labs/kotlin/src/main/kotlin/workbench/kotlin/l02/JobId.kt", "labs/kotlin/src/main/kotlin/workbench/kotlin/l02/Labels.kt"],
  "run": "./gradlew :kotlin:test --tests 'workbench.kotlin.l02.*'",
  "steps": [
   "Run the tests from the `labs` folder. All nine fail.",
   "Write `Weight.kt` (TODO 1 to 5). `parse` reads kilograms and keeps grams. Run again: six tests pass.",
   "Write the `init` block of `JobId.kt` (TODO 6). Run again: seven tests pass.",
   "Write `parcelLabel` in `Labels.kt`, and then the door for Java (TODO 7). The door must refuse a negative number.",
   "Run the tests until all nine pass."
  ],
  "hints": [
   "`init { require(grams >= 0) { \"weight must be non-negative, was $grams\" } }`. `BigDecimal(text).setScale(3)` throws an exception for `1.2345`, and the test wants that.",
   "For ASCII letters only, test each character: `it in 'a'..'z' || it in 'A'..'Z' || it in '0'..'9' || it == '-' || it == '_'`. The function `isLetterOrDigit()` also permits `ö`.",
   "Keep the `: String` after `toString()` in `Weight.kt`. Without it, the compiler stops with an internal error. \"Go deeper\" shows the case."
  ],
  "done_when": "All nine tests in `WeightTest` and `LabelsFromJavaTest` pass, also the one with -500 from Java."
 },
 "drill": {
  "title": "An ISBN from memory",
  "minutes": 5,
  "prompt": "Close this page. Write a value class `Isbn` around a `String`. It must refuse each text that is not 13 digits, and each text that does not start with 978 or 979. Then write the Java record. Which of the two makes an object in a call of `printCover(isbn)`, and which name can Java not call?",
  "answer": {"lang": "kotlin", "src": "@JvmInline\nvalue class Isbn(val value: String) {\n    init {\n        require(value.length == 13 && value.all { it in '0'..'9' }) { \"not 13 digits: $value\" }\n        require(value.startsWith(\"978\") || value.startsWith(\"979\")) { \"not 978 or 979: $value\" }\n    }\n}\n\nfun printCover(isbn: Isbn): String = \"cover of ${isbn.value}\"   // printCover-<code>(String): no object",
             "alt": {"lang": "java", "src": "record Isbn(String value) {\n    Isbn {\n        if (!value.matches(\"[0-9]{13}\"))\n            throw new IllegalArgumentException(\"not 13 digits: \" + value);\n        if (!value.startsWith(\"978\") && !value.startsWith(\"979\"))\n            throw new IllegalArgumentException(\"not 978 or 979: \" + value);\n    }\n}\n\nstatic String printCover(Isbn isbn) { return \"cover of \" + isbn.value(); }   // each Isbn is an object"}}
 },
 "recap": [
  "A value class is a type for the compiler and a plain value for the JVM, so a wrong unit does not compile.",
  "A parcel with a `Grams` needed 24 bytes, the same as with a `Long`. A wrapper object needed 40.",
  "The object comes back for a type parameter, a type with `?`, an interface, `Any` and each element of a list.",
  "The compiler puts a hyphen and a code into the name of a function that takes a value class.",
  "Java gives a plain number, and `init` does not run. Check again behind each door for Java.",
  "A value class has exactly one value. An idea with two parts is a data class."
 ],
 "quiz": [
  {"q": "`@JvmInline value class Weight(val grams: Long)`. Which call makes a `Weight` object?",
   "options": ["`total(w, w)`, with `fun total(a: Weight, b: Weight)`", "`log(w)`, with `fun log(x: Any?)`", "`Parcel(w)`, with `class Parcel(val weight: Weight)`", "`w.grams * 2`, with the result in a `Long`"],
   "answer": 1,
   "why": "`Any?` is a different type, so the compiler calls `box-impl` first. The other three use the weight as a `Weight` or read the `long` directly."},
  {"q": "Kotlin has `fun reprint(id: JobId, copies: Copies): Boolean`. `JobId` is a value class around a `String`, and `Copies` around a `Long`. What can Java call?",
   "options": ["`reprint(JobId, Copies)`", "`reprint(String, long)`", "Nothing, because such a function cannot be at the top level", "Nothing, because the real name has a hyphen in it"],
   "answer": 3,
   "why": "The method in the class file is `reprint-<code>(String, long)`. A Java name cannot have a hyphen, so `javac` cannot find the function. Write a function with plain parameters for Java."},
  {"q": "Kotlin has `@JvmName(\"labelForJava\") fun labelJava(weight: Weight) = \"Parcel ${weight.grams}\"`. The `init` block of `Weight` refuses negative numbers. Java calls `labelForJava(-500L)`. What occurs?",
   "options": ["It gives `Parcel -500`, because no `init` block runs", "`IllegalArgumentException` from the `init` block", "`javac` refuses a `long` for a `Weight`", "`ClassCastException` in the function"],
   "answer": 0,
   "why": "`init` runs only when somebody writes `Weight(...)`. Java gave a plain `long` to the function. `ValueClassDemoJava` shows the same with `shipped -5 g`. Build the value again in the function."},
  {"q": "A shop keeps 10 million parcels in memory. Each one has `val weight: Grams?`, because some parcels have no weight yet. What does the `?` cost?",
   "options": ["Nothing, because `Grams` is a value class", "One bit for each parcel", "One object for each weight", "A compiler warning for each parcel"],
   "answer": 2,
   "why": "A `long` cannot be `null`, so the compiler keeps a reference to an object. `ParcelBytesDemo` measured 40 bytes in place of 24. If the memory is important, keep a special number, such as -1 in a private `Long` property."},
  {"q": "The compiler stops at `inline fun <T> printing(block: () -> T): T = queue.withPrinter(Callable { block() })`. What does it ask for?",
   "options": ["`noinline` on `block`", "`crossinline` on `block`", "`reified` on `T`", "`@PublishedApi` on `queue`"],
   "answer": 1,
   "why": "The `Callable` calls `block`, and not the inline function. So a `return` in the lambda of the caller has no function to leave. `crossinline` forbids it.",
   "from": "kt-01"}
 ],
 "flashcards": [
  {"front": "What is a value class when the program runs?", "back": "Its one value, such as a `long`, in each place with the type of the class. In other places, it is an object."},
  {"front": "Name the places where a value class gets an object.", "back": "A type parameter, a type with `?`, an interface, `Any`, and each element of a collection."},
  {"front": "Type alias or value class: which one stops a wrong unit?", "back": "The value class. A type alias is only a second name."},
  {"front": "Why does Java not find `fun ship(weight: Grams)`?", "back": "The real name is `ship-P0HeBCA`. A Java name cannot have a hyphen."},
  {"front": "Java calls a function with `@JvmName` and a value class. What does not run?", "back": "The `init` block. Java gives a plain number."},
  {"front": "What does `@JvmExposeBoxed` give to Java?", "back": "A public constructor that runs `init`, and functions that take the object. It is experimental."},
  {"front": "How many values can a value class have?", "back": "Exactly one. For two parts, use a data class."}
 ],
 "terms": [
  {"term": "Value class", "plain": "A class with one value. The compiler sees a new type, and the JVM sees the value where possible."},
  {"term": "Boxing", "plain": "The step that puts an object around a plain value, because a place needs an object."},
  {"term": "Type alias", "plain": "A second name for a type. It gives no check."},
  {"term": "Name mangling", "plain": "The change of a function name by the compiler, such as `ship-P0HeBCA`."},
  {"term": "@JvmName", "plain": "Sets the name of a function in the class file, so that Java can call it."},
  {"term": "@JvmExposeBoxed", "plain": "An experimental annotation that gives Java a constructor and functions with the object."},
  {"term": "Project Valhalla", "plain": "The OpenJDK project that adds objects with no identity to the JVM."}
 ],
 "explain_back": {
  "prompt": "A colleague says: \"A value class has no cost, so I use `Grams?` in each parcel and `List<Grams>` for the totals.\" Say what is correct in this, and what the JVM does in the two places.",
  "answer": "The first half is correct for a property with the type `Grams`: the parcel has a `long` in it, and the compiler still checks the unit. But `Grams?` can be `null`, and a `long` cannot, so each weight is an object. A list keeps objects too, so each element is an object. The cost is then the same as for an ordinary wrapper. For many numbers, a `LongArray` or a property with no question mark is better."
 },
 "deeper": {
  "minutes": 5,
  "body": "You can meet one compiler error. In Kotlin 2.4.21, this code stops the compiler with `Backend Internal error: Exception during IR lowering`:\n\n```kotlin solo\n@JvmInline value class W(val grams: Long) {\n    override fun toString() = java.math.BigDecimal.valueOf(grams, 3).toPlainString()\n}\nfun label(w: W) = \"Parcel $w kg\"\n```\n\nWrite `override fun toString(): String`, and it compiles. The call comes from Java, so Kotlin does not know if the result can be `null`. The written type gives the answer. That is a good reason to write the type of each public function.\n\n`value class UserId<T>(val value: T)` is permitted. On the test Mac, its field had the type `Object`. With `<T : Number>`, the field had the type `Number`. So there is no plain `long` in it. Such a class gives you a check of types, and no smaller memory.\n\nOld code has `inline class Grams(val value: Long)`. It still compiles in Kotlin 2.4.21. New code uses `@JvmInline value class`."
 },
 "sources": [
  {"title": "Inline value classes (Kotlin documentation)", "url": "https://kotlinlang.org/docs/inline-classes.html"},
  {"title": "Calling Kotlin from Java (Kotlin documentation)", "url": "https://kotlinlang.org/docs/java-to-kotlin-interop.html"},
  {"title": "Design notes on value classes (Kotlin KEEP)", "url": "https://github.com/Kotlin/KEEP/blob/master/notes/value-classes.md"},
  {"title": "Project Valhalla: status of the JEPs", "url": "https://github.com/openjdk/valhalla-docs/blob/main/site/_index.md"},
  {"title": "PreviewFeature.java of JDK 28: the list of preview features", "url": "https://github.com/openjdk/jdk/blob/jdk28/src/java.base/share/classes/jdk/internal/javac/PreviewFeature.java"}
 ]
}

# the stage: the lesson in steps, at the top of the page (brief/gen/kt02_stage.py)
from kt02_stage import STAGE
L["stage"] = STAGE
save(L, 7)
