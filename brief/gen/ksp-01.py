"""Lesson ksp-01, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/ksp-01.py

Each output and each message in this lesson comes from a run on the test Mac (Apple M2 Max, 12 cores, macOS 27.0.1,
OpenJDK 25.0.5, Kotlin 2.4.21, KSP 2.3.14, Gradle 9.8.2 with --offline). The runs are listed in brief/retrofit/ksp-01.md.
"""
import json, pathlib, re, sys, textwrap
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, compare, figure, flow, sequence

UNIT = "l01"
SRC, APP = "labs/ksp/src", f"labs/ksp/app/src/{UNIT}"
J, K = f"{SRC}/demo/java/workbench/ksp/{UNIT}/demo", f"{SRC}/demo/kotlin/workbench/ksp/{UNIT}/demo"
SOL = f"{SRC}/solution/kotlin/workbench/ksp/{UNIT}"
MACHINE = "the test Mac (Apple M2 Max, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21, KSP 2.3.14)"
read = lambda p: (ROOT / p).read_text()
run = lambda cls: f"./gradlew :ksp:demo -Pmain=workbench.ksp.{UNIT}.demo.{cls}"
def demo(name):
    """A Kotlin demo and its Java twin, read from the lab files."""
    return {"lang": "kotlin", "title": f"{name}.kt", "src": read(f"{K}/{name}.kt"), "run": run(name + "Kt"), "file": f"{K}/{name}.kt",
            "alt": {"lang": "java", "title": f"{name}Java.java", "src": read(f"{J}/{name}Java.java"), "run": run(name + "Java"), "file": f"{J}/{name}Java.java"}}
def app(kotlin, java):
    """A program of the real build (labs/ksp/app) and its Java twin."""
    k, j = f"{APP}/kotlin/workbench/ksp/app/{UNIT}/{kotlin}.kt", f"{APP}/java/workbench/ksp/app/{UNIT}/{java}.java"
    r = lambda c: f"./gradlew :ksp:app:demo -Pmain=workbench.ksp.app.{UNIT}.{c}"
    return {"lang": "kotlin", "title": f"{kotlin}.kt", "src": read(k), "run": r(kotlin + "Kt"), "file": k,
            "alt": {"lang": "java", "title": f"{java}.java", "src": read(j), "run": r(java), "file": j}}
def cut(path, first, last, skip=0):
    """The lines of a file from the line that contains `first` to the next line that contains `last`, with no indent."""
    rows = read(path).splitlines()
    a = [i for i, r in enumerate(rows) if first in r][skip]
    b = next(i for i, r in enumerate(rows) if i >= a and last in r)
    return textwrap.dedent("\n".join(rows[a:b + 1]))
def jv(name, first, last, skip=0): return cut(f"{J}/{name}.java", first, last, skip)
def kt(name, first, last, skip=0): return cut(f"{K}/{name}.kt", first, last, skip)
def sol(name, first, last, skip=0): return cut(f"{SOL}/{name}.kt", first, last, skip)
def pair(java, kotlin):
    return f"```java\n{java}\n```\n\n```kotlin\n{kotlin}\n```"
def save(L, video_min=0.0):
    """Write the record, and print the time estimate: read time, boxes, task, questions, drill, video."""
    words = [len(re.sub(r"```.*?```", " ", s["body"], flags=re.S).split()) for s in L["sections"]]
    m = sum(words) / 130 + sum(s["try"]["minutes"] for s in L["sections"] if "try" in s) + 3 * len(L["lab"]["steps"]) + 5 + L["drill"]["minutes"] + video_min
    out = ROOT / f"content/lessons/{L['id']}.json"
    out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
    print(out, words, f"estimate {m:.0f} min, record says {L['minutes']}")

# ------------------------------------------------------------------ part 1
S0 = """Add a property to a class, and look at each function that lists the properties of this class. The compiler does not tell you which of them are now incomplete.

MoveMate is a small program for a family that moves house. Each thing gets a card with its data. There is one function for each card, written by hand:

""" + pair("record Lamp(String name, int bulbs, String shade, int watts) {}\n\n" + jv("DriftDemoJava", "static String inventoryCard", "    }"),
           kt("DriftDemo", "data class Lamp", "data class Lamp") + "\n\n" + kt("DriftDemo", "fun Lamp.inventoryCard", "Lamp: name")) + """

The property `watts` is new. The card is from before. `DriftDemo` prints the lamp and its card:

```text
the lamp: Lamp(name=desk lamp, bulbs=1, shade=null, watts=40)
its card: Lamp: name=desk lamp, bulbs=1, shade=null
```

The build gave no warning. The card does not show the 40 watts.

Why does the compiler say nothing? It checks each name that is in the card, and the three names exist. No line in the code says that the card must have all names. I also changed `bulbs` to `bulbCount` in the class only. Then the build stopped with `Unresolved reference 'bulbs'.` So the compiler finds a name that goes away. It does not find a name that is missing.

A card that does not agree with its class has a name in this lesson: a stale card. Each new class is one more card that can become stale.

A card by hand is also good code. It is easy to read, and it is fast. The problem is the second list of names.

Next action: run the box below, and read the two lines."""
L0 = ("The class Lamp and its card, before and after a change. Left, the class has three names, and an arrow goes from each name to the card. Right, the class has a fourth name, watts. No arrow starts at watts, and the card still has three names.")
def panel0(s, x, y, new):
    s.text(x + 160, y + 10, "the class Lamp", "cap")
    for i, n in enumerate(("name", "bulbs", "shade", "watts")):
        cx = x + i * 81
        if i == 3 and not new:             # an empty place, so the two panels have the same form
            s.rect(cx, y + 20, 75, 34, "card ghost").rect(cx, y + 102, 75, 34, "card ghost")
            continue
        s.card(cx, y + 20, 75, 34, n, "acc" if i == 3 else "sky")
        if i < 3:
            s.line(cx + 37.5, y + 58, cx + 37.5, y + 97, "ln", True)
            s.card(cx, y + 102, 75, 34, n, "lilac")
        else:
            s.rect(cx, y + 102, 75, 34, "card ghost").text(cx + 37.5, y + 123.5, "missing", "cap")
    s.text(x + 160, y + 156, "the card, written by hand", "cap")
A0, B0 = ("Before: three properties", lambda s, x, y: panel0(s, x, y, False)), ("After: watts is new", lambda s, x, y: panel0(s, x, y, True))
FIG0 = figure("The new property has no line in the card, and the build passes", "The names in the class, and the names in the card.",
              compare(L0, 164, A0, B0, True), compare(L0, 164, A0, B0, False), "From `DriftDemo` on the test Mac.")

# ------------------------------------------------------------------ part 2
JREFL = """static String reflectionCard(Object thing) throws IllegalAccessException {
    Class<?> type = thing.getClass();
    if (!type.isAnnotationPresent(Inventory.class))
        throw new IllegalArgumentException(type.getSimpleName() + " has no @Inventory note");
    StringJoiner pairs = new StringJoiner(", ");
    for (Field field : type.getDeclaredFields()) {
        if (Modifier.isStatic(field.getModifiers()) || field.isSynthetic()) continue;
        field.setAccessible(true);                       // the fields are private
        pairs.add(field.getName() + "=" + field.get(thing));
    }
    return type.getSimpleName() + ": " + pairs;
}"""
S1 = """Let the program read the fields of the object while it runs, and no card becomes stale. You pay for this at each call.

A program that looks at its own classes at run time uses reflection. Each JVM has it, in the package `java.lang.reflect`. This is the full card:

""" + pair(JREFL, sol("ReflectionCards", "fun reflectionCard", '"${type.simpleName}: $pairs"') + "\n}") + """

The line with `@Inventory` needs one explanation. An annotation is a note on a class, a function or a property, written with `@`. It does nothing alone. Some tool must read it. Here the tool is this function, at run time, so the annotation must be in the class file. In Kotlin, `@Retention(AnnotationRetention.RUNTIME)` puts it there.

`ReflectionCostDemo` makes the same card in the two ways and takes the time. On """ + MACHINE + """, one run gave:

```text
the same card: true
first call:     hand-written 4,302,958 ns   reflection 35,583,042 ns
round 3 per call: hand-written        17 ns   reflection       221 ns
```

In six runs, the card by hand took 15 to 73 ns. The card by reflection took 191 to 575 ns, and one round had 1,728 ns. Other programs used the Mac at the same time, so your numbers can be different. Reflection was at least three times as slow in each round, and usually about ten times.

Is 221 ns a problem? Not for a family with 200 boxes. It is a problem for a program that makes a million cards in a second.

Reflection has two more limits:

- A class with no note fails only when the line runs: `Wardrobe has no @Inventory note`.
- The order of the fields is no promise. The Javadoc of `getDeclaredFields` says that they "are not sorted". On the test Mac, the order was the order of the source.

Next action: run the box below, and compare the last line of three runs."""

# ------------------------------------------------------------------ part 3 (the video belongs here: index 2)
GEN = '// Generated by InventoryProcessor from Lamp. Do not edit.\npackage workbench.ksp.app.l01\n\nfun Lamp.inventoryCard(): String =\n    "Lamp: name=$name, bulbs=$bulbs, shade=$shade"'
S2 = """Let a program write the card during the build. The card is then as fast as a card by hand, and it has all the names.

The build is all the work from your source files to a program that can run. A program that runs in the build can read your classes and write a new source file. The compiler compiles this file together with your files. This is code generation.

Such a program is an annotation processor. It finds each declaration with a given annotation. A declaration is a thing with a name in your code: a class, a property, a function. Then it writes new files from what it read.

KSP, Kotlin Symbol Processing, is a tool from Google that runs such processors on Kotlin code.

Try it on a real project. The folder `labs/ksp/app/src/l01` has four classes with `@Inventory`, and no card. Run the task of KSP:

```text
./gradlew :ksp:app:kspL01Kotlin
```

Now there are four new files, one for each class. This is `LampInventoryCard.kt`:

```kotlin solo
""" + GEN + """
```

It is an ordinary Kotlin file. The compiler checks it as it checks your code. Java can also call the new function:

""" + pair("System.out.println(LampInventoryCardKt.inventoryCard(new Lamp(\"desk lamp\", 1, null)));", "println(Lamp(\"desk lamp\", 1, null).inventoryCard())") + """

Does this card become stale? I added `watts` to `Lamp` and ran the task again. The card then ended with `watts=$watts`, and nobody wrote that.

Do not edit a generated file. I added a comment to one and ran the task again. The comment was gone.

The processor in this box is ready. You write it yourself in the lesson "Your first processor".

Next action: run the box below, and open the four files."""
ST2 = [(("Your class", "Your class"), "@Inventory Lamp", "sky"), (("Processor", "Processor"), "KSP runs it", "mint"),
       (("New file", "New file"), "the card", "acc"), (("Compiler", "Compiler"), ("takes both files", "takes the class and the card"), "stone")]
L2 = "A flow with four stages. The class Lamp with the annotation Inventory goes to the processor, which KSP runs. The processor writes a new file, the card. Then the compiler takes the class and the card together."
FIG2 = figure("The processor writes the card before the compiler starts", "The way from your class to the compiler.",
              flow(L2, ST2, True), flow(L2, ST2, False), "From `./gradlew :ksp:app:kspL01Kotlin` on the test Mac.")

# ------------------------------------------------------------------ part 4
S3 = """Look for the generated files in `build/generated/ksp/`. They are never in `src`, because that folder is yours.

KSP is a task of Gradle. A task is one step of the build. With the option `-m`, Gradle prints the tasks and does not run them:

```text
$ ./gradlew :ksp:app:compileL01Kotlin -m
:ksp:compileSolutionKotlin SKIPPED
:ksp:l02SolutionJar SKIPPED
:ksp:app:kspL01Kotlin SKIPPED
:ksp:app:compileL01Kotlin SKIPPED
```

I removed the lines that are not important here. Read the rest from the top:

1. Gradle compiles the processor. It is a program, so it must exist first.
2. Gradle packs it into a jar file.
3. KSP runs the processor on your files, and it writes the cards.
4. The Kotlin compiler compiles your files and the cards.

Why does the name have `L01`? Each lesson has its own source set in this project. A source set is a folder of source files that Gradle compiles together. In an ordinary project, it is `main`, and the two tasks are `kspKotlin` and `compileKotlin`.

The path of a generated file has four pieces:

| Piece | In this lesson |
|---|---|
| the module | `labs/ksp/app/` |
| the folder of KSP | `build/generated/ksp/` |
| the source set and the language | `l01/kotlin/` |
| the package | `workbench/ksp/app/l01/` |

An editor can show `inventoryCard()` as an error before the first build. The file does not exist yet. Run the KSP task one time.

KSP is not a part of the Kotlin compiler. Its documentation says that KSP2 "is no longer a compiler plugin". It runs in the Gradle daemon, the process that Gradle keeps between builds. So KSP has its own version: the labs have KSP 2.3.14 and Kotlin 2.4.21.

Next action: run the box below, and find the KSP task in the list."""

# ------------------------------------------------------------------ part 5
S4 = """Ask KSP for names and types. Do not ask it for the code in a function, because a processor cannot see that.

`LimitsDemo` gives one class to a small processor, and the processor prints all that it gets about it:

""" + pair("class Mirror {\n    int widthCm;\n    int heightCm = 60;\n    int areaCm2() { return widthCm * heightCm; }\n}",
           "class Mirror(val widthCm: Int, val heightCm: Int = 60) {\n    fun areaCm2(): Int = widthCm * heightCm\n}") + """

```text
class Mirror
  property widthCm: Int
  property heightCm: Int
  parameter widthCm: Int, hasDefault=false
  parameter heightCm: Int, hasDefault=true
  function areaCm2(): Int
```

Two things are not there. The processor knows that `heightCm` has a default value, and it does not know the 60. It knows that `areaCm2` gives an `Int`, and it does not know the multiplication.

The second limit is about writing. A processor cannot change a file that you wrote. It can only add new files. So it cannot put a function into the class `Lamp`. This is why the card is an extension function in its own file. You call it as `lamp.inventoryCard()`, and the class did not change.

The documentation of KSP gives the same two limits: no view of expressions and statements, and no change of the source code.

Java has the same idea, and it is older. `javac` can run annotation processors since Java 6. The Java twin of the demo is such a processor. It also gets the names and the types, and no body. The Java card is a static method in a new class, because Java has no extension functions.

What if you must change a class? Then you need a compiler plugin, as all-open in the lesson on compiler plugins.

Next action: run the box below, and look for the number 60 in the output."""
L4 = ("The class Mirror in five pieces, and what KSP gives to a processor for each one. The class name, the two properties with their types, and the function name with its result type arrive. For the default value 60, only the fact that it exists arrives. The multiplication in the body does not arrive.")
def anat(wide):
    rows = [("class Mirror", "the name", "sky"), ("widthCm: Int", "name and type", "sky"), ("= 60", ("only that a default exists", "it exists"), "stone"),
            ("areaCm2(): Int", "name and type", "sky"), ("widthCm * heightCm", "nothing", "acc")]
    s = Svg(700 if wide else 340, 5 * 46 + 36, L4)
    x, w, n = (134, 210, 392) if wide else (8, 172, 220)
    s.text(x + w / 2, 18, "in your source", "cap mute")
    s.text(n + 4, 18, "what KSP gives", "cap mute", "start")
    for i, (t, got, hue) in enumerate(rows):
        y = 30 + i * 46
        s.card(x, y, w, 36, t, hue)
        if i < 4:
            s.line(x + w + 6, y + 18, n - 6, y + 18, "ln" if i != 2 else "ln-b", i != 2)
        s.text(n + 4, y + 22.5, got if isinstance(got, str) else got[0 if wide else 1], "lbl", "start")
    return s.svg()
FIG4 = figure("KSP gives the names and the types, and nothing from the body", "Five pieces of the class `Mirror`.", anat(True), anat(False),
              "From `LimitsDemo` on the test Mac. A processor for `javac` also gets nothing from the body.")

# ------------------------------------------------------------------ part 6
S5 = """Take a processor when the same code repeats in many classes. For one class, write the card by hand.

The three ways differ in one thing: who writes the card, and when.

| | By hand | Reflection | Processor |
|---|---|---|---|
| Who writes it | you | nobody: the program reads the fields | a program |
| When | before the build | at each call | in the build |
| A new property | is missing | is there | is there |
| Time for one card | 15 to 73 ns | 191 to 575 ns | as by hand: it is the same code |
| A wrong class fails | not at all | when the line runs | in the build |
| Cost for you | one more list of names | none | one more step in the build |

Use these questions for your own code:

1. Is it one class, or two? Write the code by hand, and add a test.
2. Do you not own the classes, or do they come at run time? Use reflection. A processor reads only the source that it gets in the build.
3. Does it repeat in many classes, or must a mistake stop the build? Use a processor.

A test helper is a good example for the second question. It prints any object, 50 times in a test run. Reflection costs 50 times 221 ns, and that is nothing.

Look at the cost of a processor too. Each build has one more task. A new colleague must learn where the functions come from, because no file in `src` has them.

Can Kotlin also use a processor that was made for Java? Yes, with kapt. It writes a Java outline of each Kotlin class first, so the processor can read it. The README of KSP says that a KSP processor can run "up to 2x faster". Not measured on the test Mac.

Next action: do the lab. There you write the card by hand, and then with reflection."""

# ------------------------------------------------------------------ the record
KDOC = "https://kotlinlang.org/docs/"
L = {
 "id": "ksp-01", "format": 2,
 "title": "Code that writes code: what KSP is and where it runs",
 "minutes": 65,
 "goal": "By the end, you can say what an annotation processor does, and when it runs. You can choose between code by hand, reflection and a processor. You can run a processor in a real build, and find the file that it wrote.",
 "before": [{"id": "kt-06", "idea": "An annotation is only a note. A compiler plugin reads it and changes the class file. KSP reads it and writes a new source file."},
            {"id": "cap4-03", "idea": "Work that depends only on the classes can move from the start of the program to the build."}],
 "warmup": {
  "q": "The class `Lamp` gets a new property, `watts`. Nobody changes the function `inventoryCard()`, which lists the properties by hand. What occurs when you build and run the program?",
  "options": ["The compiler says that the card is not complete", "It builds and runs, and the card does not show `watts`", "It builds, and then stops with an exception at the card", "The card shows `watts`, because it is an extension function"],
  "answer": 1,
  "why": "The compiler checks the names that are in the card, and they all exist. It does not know that the card must have all names. `DriftDemo` in part 1 runs this case."
 },
 "sections": [
  {"h": "A card by hand becomes stale", "body": S0, "figure": FIG0,
   "try": {"title": "Make a stale card", "minutes": 4,
    "steps": ["Before you run the box, say what the two lines show. Then run the command from the `labs` folder.",
              "Run the Java twin. There, `Lamp` is a record.",
              "In `DriftDemo.kt`, change `bulbs` to `bulbCount` in the class only, and run. Undo the change."],
    "code": demo("DriftDemo"),
    "expect": "The lamp has `watts=40`, and its card ends with `shade=null`. The Java twin gives the same card. Step 3 does not build: `Unresolved reference 'bulbs'.`"}},
  {"h": "Reflection reads the fields at run time", "body": S1,
   "no_figure": "The part compares two numbers, and two numbers are a sentence. The rest is code.",
   "refs": [{"title": "Class.getDeclaredFields (Java SE 25)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/lang/Class.html", "kind": "docs"}],
   "try": {"title": "Take the time of the two cards", "minutes": 4,
    "steps": ["Run the command of the box. Is the third line `true`?",
              "Run it two more times, and then the Java twin. Write down round 3 of each run.",
              "Which numbers are almost the same in each run, and which are not?"],
    "code": demo("ReflectionCostDemo"),
    "expect": "The cards are the same. On the test Mac, the first call took 4 to 9 ms by hand, and 36 to 76 ms with reflection. The JVM does one-time work there. After that, reflection was usually about ten times as slow. Your numbers can be different."}},
  {"h": "A processor writes the card in the build", "body": S2, "figure": FIG2,
   "refs": [{"title": "Kotlin Symbol Processing", "url": KDOC + "ksp-overview.html", "kind": "docs"}],
   "try": {"title": "Run a ready processor in a real build", "minutes": 5,
    "steps": ["Run `./gradlew :ksp:app:kspL01Kotlin` from `labs`. Then open the folder `labs/ksp/app/build/generated/ksp/l01/kotlin/workbench/ksp/app/l01/`.",
              "Run the command of the box, and then the Java twin. They call the new functions.",
              "In `MoveMate.kt`, add `val watts: Int = 60` at the end of `Lamp`. Run the command of step 1 again, and open the card.",
              "Undo the change."],
    "code": app("MoveMate", "MoveMateJava"),
    "expect": "Four files, one for each class. The two programs print the same four cards. After step 3, the card of the lamp ends with `watts=$watts`. The Java twin does not compile before you undo: Java has no default values, so it must give `watts` too."}},
  {"h": "KSP is one task, before the compiler", "body": S3,
   "no_figure": "The figure of part 3 already shows the order. The list of tasks and the pieces of the path are a text block and a table.",
   "refs": [{"title": "KSP2 introduction", "url": "https://github.com/google/ksp/blob/main/docs/ksp2.md", "kind": "docs"}],
   "try": {"title": "Find the task, and change the class in memory", "minutes": 5,
    "steps": ["Run `./gradlew :ksp:app:compileL01Kotlin -m` from `labs`. Which task is directly before `compileL01Kotlin`?",
              "Run the command of the box. It does the same work in memory, in one program.",
              "In the source text of the demo, put `{ val heat = watts * 2 }` after the parameters of `Lamp`. Does the card show `heat`? Run, and undo the change."],
    "code": demo("GeneratedCardDemo"),
    "expect": "`:ksp:app:kspL01Kotlin` is directly before. The demo prints `exit code: OK`, the new file, and the card with `watts=40`. `heat` is not in the card: this processor reads only the parameters of the constructor. The Java twin does the same with a processor for `javac`. The Kotlin program also prints a warning about `sun.misc.Unsafe` on JDK 25. Ignore it."}},
  {"h": "What a processor cannot do", "body": S4, "figure": FIG4,
   "refs": [{"title": "Kotlin Symbol Processing", "url": KDOC + "ksp-overview.html", "kind": "docs"}],
   "try": {"title": "Look for the number 60", "minutes": 4,
    "steps": ["Run the command of the box. Find the line for `heightCm`.",
              "Run the Java twin, which is a processor for `javac`.",
              "In the source text of the Kotlin demo, change the body of `areaCm2` to `= 0`. What changes in the output? Run, and undo the change."],
    "code": demo("LimitsDemo"),
    "expect": "The 60 is nowhere. The line is `parameter heightCm: Int, hasDefault=true`. In step 3, the output is the same as before: the body is not in what KSP gives."}},
  {"h": "Which of the three do you take?", "body": S5,
   "no_figure": "Three ways with the same six properties are a table.",
   "refs": [{"title": "The README of KSP", "url": "https://github.com/google/ksp", "kind": "read"}]}
 ],
 "analogy": "A family moves house. Each box is closed, and it has a label: what is in it, and how much. On some boxes there is a sticky note: \"make a card\".\n\nA helper goes through the house with a clipboard. The helper looks for the notes, reads each label, and writes a card. The box is your class, the label is its declarations, and the note is the annotation. The helper is the processor, and the cards are the new files.\n\nWith reflection, nobody writes a card. In the new house, somebody opens the box each time that you ask.\n\nThe picture breaks in one place. A real helper can open a box and look. A processor cannot: it gets only the label.",
 "in_your_world": "Look for a function in your code that lists the properties of a class: a mapper, a copy method, a `toString`, a form. Add a property to the class, in a branch. Does a test or the compiler find the function? If nothing finds it, you have a card that can become stale.\n\nThen open the folder `build/generated` of one project. Some library possibly writes files there already.",
 "mistake": "The usual mistake is to correct a generated file by hand. The change works until the next run of the KSP task, and then it is gone. You do not see an error.\n\nIf the generated code is wrong, correct the class or the processor. The first line of the file says which class it comes from.",
 "compare": {
  "title": "The three cards in Java and in Kotlin",
  "java": {"title": "Cards.java", "src": "// 1. by hand\nstatic String inventoryCard(Lamp lamp) {\n    return \"Lamp: name=\" + lamp.name() + \", bulbs=\" + lamp.bulbs() + \", shade=\" + lamp.shade();\n}\n\n// 2. reflection: a record gives its components in the order of the source\nstatic String reflectionCard(Record thing) throws ReflectiveOperationException {\n    StringJoiner pairs = new StringJoiner(\", \");\n    for (RecordComponent c : thing.getClass().getRecordComponents()) {\n        pairs.add(c.getName() + \"=\" + c.getAccessor().invoke(thing));\n    }\n    return thing.getClass().getSimpleName() + \": \" + pairs;\n}\n\n// 3. a processor for javac writes the class LampInventoryCard,\n//    and you call LampInventoryCard.inventoryCard(lamp)"},
  "kotlin": {"title": "Cards.kt", "src": "// 1. by hand\nfun Lamp.inventoryCard(): String =\n    \"Lamp: name=$name, bulbs=$bulbs, shade=$shade\"\n\n// 2. reflection: the order of the fields is no promise\nfun reflectionCard(thing: Any): String =\n    thing.javaClass.simpleName + \": \" + thing.javaClass.declaredFields\n        .filter { !Modifier.isStatic(it.modifiers) }\n        .joinToString(\", \") { it.isAccessible = true; \"${it.name}=${it.get(thing)}\" }\n\n// 3. a processor for KSP writes LampInventoryCard.kt,\n//    and you call lamp.inventoryCard()"},
  "note": "The three ways are the same in the two languages. Two details are different.\n\nFor a Java record, the Javadoc promises the order of `getRecordComponents()`. A Kotlin data class is an ordinary class for the JVM, so there is no such promise.\n\nIn Java, the generated card is a static method of a new class. In Kotlin, it is an extension function, so the call looks like a member of `Lamp`."
 },
 "worked": {
  "title": "Protect the cards with a test, and see where the test fails",
  "steps": [
   {"say": "You have four classes with cards by hand. First, try a test and no processor. Make one object of each class, and compare its card with the card from reflection. This is the test for two of them.",
    "code": "@Test\nfun `each card has all the names`() {\n    val lamp = Lamp(\"desk lamp\", 1, null, 40)\n    val plant = Plant(\"fern\", 2.5)\n    assertThat(lamp.inventoryCard()).isEqualTo(reflectionCard(lamp))\n    assertThat(plant.inventoryCard()).isEqualTo(reflectionCard(plant))\n}", "lang": "kotlin",
    "alt_code": "@Test\nvoid eachCardHasAllTheNames() throws Exception {\n    var lamp = new Lamp(\"desk lamp\", 1, null, 40);\n    var plant = new Plant(\"fern\", 2.5, 7);\n    assertThat(inventoryCard(lamp)).isEqualTo(reflectionCard(lamp));\n    assertThat(inventoryCard(plant)).isEqualTo(reflectionCard(plant));\n}", "alt_lang": "java"},
   {"say": "The card of the lamp is stale, so the first check fails: one text has `watts=40`, and the other does not. The test finds the mistake before a person does. That is good, and it costs five lines.",
    "code": "", "lang": ""},
   {"say": "Now a colleague adds a fifth class, `Rug`, and a card for it. The colleague does not add it to the test. The test passes. The card of the rug can become stale, and nothing finds it.",
    "code": "", "lang": ""},
   {"say": "So the test has the same problem as the card: it is a list that a person must keep correct. A processor has no such list. It asks for each class with `@Inventory`, in each build.",
    "code": "for (symbol in resolver.getSymbolsWithAnnotation(\"workbench.ksp.annotations.Inventory\")) {\n    // one new card for each class, also for Rug\n}", "lang": "kotlin",
    "alt_code": "for (Element type : round.getElementsAnnotatedWith(Inventory.class)) {\n    // one new card for each class, also for Rug\n}", "alt_lang": "java"}
  ]
 },
 "lab": {
  "title": "Write the cards by hand, and then with reflection",
  "minutes": 15,
  "files": ["labs/ksp/src/main/kotlin/workbench/ksp/l01/HandCards.kt", "labs/ksp/src/main/kotlin/workbench/ksp/l01/ReflectionCards.kt", "labs/ksp/src/main/kotlin/workbench/ksp/l01/MoveMate.kt", "labs/ksp/src/main/kotlin/workbench/ksp/l01/ReadyMadeProcessor.kt"],
  "run": "./gradlew :ksp:test --tests 'workbench.ksp.l01.*'",
  "steps": [
   "Run the tests from the `labs` folder. Three pass and six fail. Then read the four classes in `MoveMate.kt`.",
   "In `HandCards.kt`, write the card for `Lamp`, in the form of the card for `Box`. Run the tests. Four pass.",
   "Write the card for `Plant`, and run. Five pass.",
   "In `ReflectionCards.kt`, write `reflectionCard`. A class with no note must fail with `<Name> has no @Inventory note`. Then all nine tests pass.",
   "Run `./gradlew :ksp:app:kspL01Kotlin`. Open `PlantInventoryCard.kt` in the folder of part 3, and compare it with your card."
  ],
  "hints": [
   "A card is one text with names in it: `\"Lamp: name=$name, bulbs=$bulbs, shade=$shade\"`. A `null` prints as `null`.",
   "`declaredFields` also gives static fields. Leave them out with `Modifier.isStatic(field.modifiers)`, and leave out each field with `isSynthetic`.",
   "Use `require(type.isAnnotationPresent(Inventory::class.java)) { ... }` for the check. Set `field.isAccessible = true` before you read a field."
  ],
  "done_when": "All nine tests in `HandCardsTest`, `ReflectionCardTest` and `CardsAgreeTest` pass. The last one runs the ready processor, and compares its cards with yours."
 },
 "drill": {
  "title": "A card and its folder, from memory",
  "minutes": 4,
  "prompt": "Close this page. Write the card for a class `Bookshelf` with `shelves`, a number, and `books`, a list of texts. Write it in Kotlin and in Java. Then write the full path of the file that the KSP task of this lesson makes for it.",
  "answer": {"lang": "kotlin", "src": "fun Bookshelf.inventoryCard(): String =\n    \"Bookshelf: shelves=$shelves, books=$books\"\n\n// after ./gradlew :ksp:app:kspL01Kotlin\n// labs/ksp/app/build/generated/ksp/l01/kotlin/workbench/ksp/app/l01/BookshelfInventoryCard.kt",
             "alt": {"lang": "java", "src": "record Bookshelf(int shelves, List<String> books) {}\n\nstatic String inventoryCard(Bookshelf shelf) {\n    return \"Bookshelf: shelves=\" + shelf.shelves() + \", books=\" + shelf.books();\n}"}}
 },
 "recap": [
  "A card by hand becomes stale when the class gets a new property. The compiler checks only the names that are in the card.",
  "Reflection reads the fields at run time. It has all the names, and it was usually about ten times as slow on the test Mac.",
  "An annotation processor runs in the build. It finds the classes with an annotation, and writes new source files.",
  "KSP is a Gradle task before the Kotlin compiler. Its files are in `build/generated/ksp/`.",
  "A processor sees names and types, and no body. It adds files, and it does not change your files.",
  "Take code by hand for one class, reflection for classes that you do not own, and a processor for code that repeats."
 ],
 "quiz": [
  {"q": "A processor must copy the default value of a parameter, for example `60` in `val heightCm: Int = 60`, into the new file. What does KSP give it?",
   "options": ["The text `60`", "`hasDefault=true`, and not the value", "The value `60` as an `Int`", "Nothing: a parameter with a default is not there"],
   "answer": 1,
   "why": "A default value is an expression, as the code in a body. KSP gives no expression. `LimitsDemo` prints `parameter heightCm: Int, hasDefault=true`."},
  {"q": "You want to write `lamp.inventoryCard()`, and the class `Lamp` must stay as it is. What does a KSP processor do?",
   "options": ["It adds a function to `Lamp.kt`", "It changes `Lamp.class` after the compiler", "It makes a subclass of `Lamp`, with the function", "It writes a new file with an extension function"],
   "answer": 3,
   "why": "A processor only adds files. An extension function in a new file gives the same call. To change the class itself, you need a compiler plugin."},
  {"q": "The class `Plant` gets a new property. A colleague looks for the new card in `src`, and does not find it. Where is it?",
   "options": ["In `build/generated/ksp/`, after the KSP task", "In the jar file of the processor", "In `build/classes/`, as source text", "Only in memory: KSP writes no file"],
   "answer": 0,
   "why": "KSP writes into `build/generated/ksp/<source set>/kotlin/` and then the folders of the package. `src` is yours. The class files come later, from the compiler."},
  {"q": "A test helper prints each object that a test gives to it. Some objects are from libraries. It runs about 50 times. What do you take?",
   "options": ["A processor, because its code is faster", "A card by hand for each class", "Reflection", "A compiler plugin that adds a card to each class"],
   "answer": 2,
   "why": "A processor reads only the source that it gets in your build, and a library is not source. Fifty calls of reflection take some microseconds, so the time is no reason."},
  {"q": "The container moved its work from the start of the program to a file that the build writes. What do you lose with that?",
   "options": ["The check of types: the compiler does not read the file", "The choice of parts at the start of the program", "Speed in each call", "The use from more than one thread"],
   "answer": 1,
   "why": "The build knows only the classes that exist in the build. So the list of parts is fixed there. The compiler reads the generated file as all other files. A processor for cards has the same limit.",
   "from": "cap4-03"}
 ],
 "flashcards": [
  {"front": "What does an annotation processor do?", "back": "It runs in the build, finds each declaration with a given annotation, and writes new source files."},
  {"front": "When does the KSP task run?", "back": "Before the Kotlin compiler. The compiler then takes your files and the new files together."},
  {"front": "Where are the files from KSP?", "back": "In `build/generated/ksp/<source set>/kotlin/`, and then the folders of the package."},
  {"front": "What can a processor not see?", "back": "Code in a body, and the value of a default. It sees only that a default exists."},
  {"front": "What can a processor not change?", "back": "A file that you wrote. It only adds files."},
  {"front": "Why is a stale card not a compiler error?", "back": "All the names in the card exist. No line says that the card must have all the names."},
  {"front": "When is reflection better than a processor?", "back": "For classes that you do not own or that come at run time, and for code that runs a small number of times."}
 ],
 "terms": [
  {"term": "Annotation", "plain": "A note on a class, a function or a property, written with `@`. It does nothing until a tool reads it."},
  {"term": "Declaration", "plain": "A thing with a name in your code: a class, a property, a function, a parameter."},
  {"term": "Reflection", "plain": "A program reads its own classes and fields while it runs."},
  {"term": "Code generation", "plain": "A program writes source code, and the compiler compiles it with your code."},
  {"term": "Annotation processor", "plain": "A program in the build that reads declarations with an annotation and writes new files."},
  {"term": "KSP", "plain": "Kotlin Symbol Processing: the tool that runs processors on Kotlin code, as a Gradle task."},
  {"term": "Source set", "plain": "A folder of source files that Gradle compiles together. The usual one is `main`."}
 ],
 "explain_back": {
  "prompt": "A colleague asks: \"Why do we need one more step in the build for these cards? Reflection works.\" Give your answer, and say when the colleague is right.",
  "answer": "Reflection reads the fields at each call, and on the test Mac that was usually about ten times as slow as plain code. It also finds a class with no note only when the line runs. A processor does the work one time, in the build. It writes a plain function for each class, and the compiler checks it. The new code is as fast as code by hand, and no name is missing. The colleague is right for code that runs a small number of times, and for classes that we do not own. A processor sees only the source in our build."
 },
 "deeper": {
  "minutes": 5,
  "body": "A processor for `javac` needs one more word about its start. I put a small processor on the class path of `javac` and named it nowhere else. With JDK 21, it ran. With JDK 25, it did not run, and there was no message. With `-proc:full` or `-processorpath`, it ran again. Gradle gives the path in the configuration `annotationProcessor`, so a Gradle build does not change.\n\nThe Java twin `GeneratedCardDemoJava` gives the processor to the compiler with `task.setProcessors(...)`. That is also a clear request, so it runs on JDK 25. These are the same two calls in the two languages:\n\n" + pair("task.setProcessors(List.of(new CardProcessor()));", "configureKsp { symbolProcessorProviders += ReadyMadeInventoryProcessorProvider() }") + "\n\nThe first file in `GeneratedCardDemoJava` calls a class that does not exist yet, `LampInventoryCard`. `javac` waits with this error until the processors end. KSP does the same for Kotlin code: `MoveMate.kt` calls `inventoryCard()`, and KSP reads the file with no error."
 },
 "sources": [
  {"title": "Kotlin Symbol Processing (Kotlin documentation)", "url": KDOC + "ksp-overview.html"},
  {"title": "KSP2 introduction", "url": "https://github.com/google/ksp/blob/main/docs/ksp2.md"},
  {"title": "The README of KSP: versions, and the comparison with kapt", "url": "https://github.com/google/ksp"},
  {"title": "Class (Java SE 25): getDeclaredFields and getRecordComponents", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/lang/Class.html"},
  {"title": "Processor (Java SE 25): since Java 6", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.compiler/javax/annotation/processing/Processor.html"}
 ]
}

# the stage: the lesson in steps, at the top of the page (brief/gen/ksp01_stage.py)
from ksp01_stage import STAGE
L["stage"] = STAGE
save(L, 6)
