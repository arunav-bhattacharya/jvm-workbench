"""Lesson ksp-07, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/ksp-07.py

Each output in this lesson comes from a run of a lab demo or of the real build in labs/ksp/app on the test Mac
(Apple M2 Max, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21, KSP 2.3.14, Gradle 9.8.2). The runs, the sources and the
choice of each figure are in brief/retrofit/ksp-07.md.
"""
import json, pathlib, re, sys, textwrap
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, compare, figure, flow, sequence, tw

UNIT = "l07"
LAB = "labs/ksp/src"
DJ, DK = f"{LAB}/demo/java/workbench/ksp/{UNIT}/demo", f"{LAB}/demo/kotlin/workbench/ksp/{UNIT}/demo"
SOL = f"{LAB}/solution/kotlin/workbench/ksp/{UNIT}"
APP = f"labs/ksp/app/src/{UNIT}"
AK, AJ = f"{APP}/kotlin/workbench/ksp/app/{UNIT}", f"{APP}/java/workbench/ksp/app/{UNIT}"
read = lambda p: (ROOT / p).read_text()
run = lambda cls: f"./gradlew -q :ksp:demo -Pmain=workbench.ksp.{UNIT}.demo.{cls} --offline"
INC = "./gradlew :ksp:app:kspL07Kotlin -Pksp.incremental.log=true --no-build-cache --offline"
PROG = lambda m: f"./gradlew -q :ksp:app:demo -Pmain=workbench.ksp.app.l07.{m} -Pksp.incremental.log=true --no-build-cache --offline"
def demo(name):
    """A KSP demo in Kotlin and its javac twin, read from the lab files."""
    return {"lang": "kotlin", "title": f"{name}.kt", "src": read(f"{DK}/{name}.kt"), "run": run(name + "Kt"), "file": f"{DK}/{name}.kt",
            "alt": {"lang": "java", "title": f"{name}Java.java (javac)", "src": read(f"{DJ}/{name}Java.java"), "run": run(name + "Java"), "file": f"{DJ}/{name}Java.java"}}
def cut(path, first, last):
    """The lines of a lab file from the line that contains `first` to the next line that contains `last`, with no indent."""
    rows = read(path).splitlines()
    a = next(i for i, r in enumerate(rows) if first in r)
    b = next(i for i, r in enumerate(rows) if i >= a and last in r)
    return textwrap.dedent("\n".join(rows[a:b + 1]))
def pair(java, kotlin): return f"```java\n{java}\n```\n\n```kotlin\n{kotlin}\n```"
def bash(*lines): return {"lang": "bash", "title": "terminal", "src": "\n".join(lines), "run": ""}
def save(L, video_min=0.0):
    """Write the record, and print the time estimate: read time, boxes, task, questions, drill, video."""
    words = sum(len(re.sub(r"```.*?```", " ", s["body"], flags=re.S).split()) for s in L["sections"])
    m = words / 130 + sum(s["try"]["minutes"] for s in L["sections"] if "try" in s) + 3 * len(L["lab"]["steps"]) + 6 + L["drill"]["minutes"] + video_min
    out = ROOT / f"content/lessons/{L['id']}.json"
    out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
    print(out, f"{words} words, estimate {m:.0f} min, record says {L['minutes']}")

MASTER = f"{SOL}/MasterListProcessor.kt"
JM = f"{DJ}/MasterListDemoJava.java"
INCR = "https://kotlinlang.org/docs/ksp-incremental.html"
GRADLE = "https://docs.gradle.org/current/userguide/java_plugin.html"
PENV = "https://docs.oracle.com/en/java/javase/25/docs/api/java.compiler/javax/annotation/processing/ProcessingEnvironment.html"
README = "https://github.com/google/ksp/blob/main/README.md"
GENDIR = "ksp/app/build/generated/ksp/l07/kotlin/workbench/ksp/app/l07"
LOGS = "ksp/app/build/kspCaches/l07/logs"

# ------------------------------------------------------------------ part 1
S0 = """After an edit, KSP gives your processor only the files that it must read again. These are the dirty files. Each other output stays as it is.

Two tools decide, one after the other. Gradle looks first. It compares the content of the input files with the last build. If nothing changed, it does not start KSP at all. We ran `touch Lamp.kt`, which changes only the time of the file. The task was `UP-TO-DATE`.

Then KSP looks at the files one by one. The real build of the lesson on tests has two classes in two files, and each class has its own builder. We added a comment to `Lamp.kt`, and KSP wrote this in its log:

```text
Modified
  src/l08/kotlin/workbench/ksp/app/l08/Lamp.kt
Dirty:
  src/l08/kotlin/workbench/ksp/app/l08/Lamp.kt

Dirty / All: 25.00%
```

One file of four. The processor did not see `Bookshelf` at all, and its builder is still there.

How does KSP know which output belongs to which file? You tell it, when you write the output:

""" + pair("// javac: the last argument is the class that the file comes from\nprocessingEnv.getFiler().createSourceFile(\"movemate.LampInventoryCard\", lampClass)",
           cut(MASTER, "inventoryCardFile(cls).writeTo", "inventoryCardFile(cls).writeTo")) + """

This line says: the card comes from the file of this class, and from no other file. KSP calls it an isolating output. If the file is dirty, KSP makes the card again. If not, the card stays.

KSP believes you. It does not check the line. The other parts of this lesson show the result of a wrong line.

A comment is an edit too. KSP compares files and not their meaning.

Next action: run the box below, and compare `touch` with a real edit."""
L0 = ("Five stages. You edit Lamp.kt. Gradle sees that an input changed, and starts KSP. KSP finds one dirty file of four. The processor reads only Lamp. The builder of Lamp is new, and the other output stays.")
F0 = [("an edit", "Lamp.kt", "sky"), ("Gradle", "new input", "stone"), ("KSP", "1 dirty file", "acc"), ("processor", "reads Lamp", "mint"), ("output", "1 builder", "lilac")]
FIG0 = figure("One edit, and the processor reads one file of four",
              "The way of an edit through the build, when each output comes from one file.",
              flow(L0, F0), flow(L0, F0, wide=False),
              "From `kspDirtySet.log` of the source set `l08` on the test Mac, with KSP 2.3.14.")

# ------------------------------------------------------------------ part 2
S1 = """If any file of the project can change an output, write it with `aggregating = true`. A list of all classes is such an output.

The processor of this lesson writes one card for each `@Inventory` class, and one master list:

```java
public class MovingDayList {
    public static final java.util.List<String> NAMES = java.util.List.of("Lamp", "Plant");
}
```
```kotlin
public object MovingDayList {
  public val names: List<String> = listOf("Bookshelf", "Box", "Lamp", "Plant")
  // ... and cardFor(thing), with one branch for each class
}
```

The Java one comes from the javac demo, which has only two classes.

The list comes from four files. A new class in a new file must also change it, and that file has no link to the list yet. So you say two things: the files that the list comes from, and that each other file counts too.

""" + pair(cut(JM, "List<Element> classes", "List<Element> classes") + "\nprocessingEnv.getFiler()\n        .createSourceFile(pkg + \".\" + listName, classes.toArray(new Element[0]));   // each class\n// and in the jar, META-INF/gradle/incremental.annotation.processors: MasterList,aggregating",
           cut(MASTER, "fun listDependencies", "Dependencies(aggregating = true")) + """

Now add a comment to `Lamp.kt`. Only one file changed, and four are dirty:

```text
Dirty:
  Box.kt
  Lamp.kt
  Plant.kt
  Bookshelf.kt
Dirty / All: 66.67%
```

The rule has two steps. An edit makes each aggregating output dirty. A dirty output makes each file that it comes from dirty. The processor needs all four classes, because it writes the full list again. It does not add a line to the old one.

A new file works in the same way. We added `Rug.kt`, and five of seven files were dirty. The list had five names.

This is the price of `aggregating = true`: each edit costs all the files of the list. So use it only for an output that needs it. The cards stay isolating, in the same processor. In Gradle with javac, the category is for the full processor, and not for one output.

Next action: run the box below, and add a box to the list."""
L1 = ("An edit in Lamp.kt makes the master list dirty, because the list is aggregating. The dirty list makes its four files dirty: Bookshelf.kt, Box.kt, Lamp.kt and Plant.kt. The processor reads the four files.")
NAMES = ["Bookshelf.kt", "Box.kt", "Lamp.kt", "Plant.kt"]
def fan(wide):
    if wide:
        s = Svg(700, 196, L1)
        s.card(10, 74, 150, 48, "an edit", "stone", sub="in Lamp.kt")
        s.line(164, 98, 252, 98, "ln", True)
        s.card(258, 70, 184, 56, "MovingDayList", "acc", sub="dirty: aggregating")
        for i, n in enumerate(NAMES):
            y = 8 + i * 48
            s.line(442, 98, 534, y + 18, "ln", True); s.card(540, y, 150, 36, n, "sky")
        return s.svg()
    s = Svg(340, 276, L1)
    s.card(85, 6, 170, 46, "an edit", "stone", sub="in Lamp.kt"); s.line(170, 56, 170, 78, "ln", True)
    s.card(75, 84, 190, 52, "MovingDayList", "acc", sub="dirty: aggregating")
    s.rect(10, 168, 320, 102, "ghost")
    for i, n in enumerate(NAMES):
        x, y = 20 + (i % 2) * 154, 180 + (i // 2) * 44
        s.card(x, y, 146, 34, n, "sky")
    s.line(170, 140, 170, 162, "ln", True)
    return s.svg()
FIG1 = figure("The edit makes the list dirty, and the list makes its four files dirty",
              "One comment in `Lamp.kt`, and the files that the processor reads again.",
              fan(True), fan(False),
              "From `kspDirtySet.log` of the source set `l07` on the test Mac: 4 of 6 files, which is 66.67%.")

# ------------------------------------------------------------------ part 3
S2 = """A wrong `Dependencies` does not stop the build. The list loses its classes later, after a usual edit, and the build is green.

The processor of the lab has a switch for this test. No real processor has one. Write `movemate.listDependencies=isolating` in `ksp.properties`, and the list gets `Dependencies(aggregating = false, *files)`.

It looks correct, because it names each file. An edit of `Lamp.kt` is also good: the list is dirty, and all classes are in it.

Now add a new class in a new file, `Mirror.kt`, and build:

```text
Modified
  Mirror.kt
Dirty:
  Mirror.kt
Dirty / All: 12.50%
```

No output comes from `Mirror.kt`, so nothing marks the list. The processor sees one class. It writes a list of all classes that it sees, over the old list:

```text
MovingDayList: [Mirror]
Exception in thread "main" java.lang.IllegalStateException: MovingDayList has no card for Box
```

The build was green. The error comes when the program runs.

A build from the start repairs the list. With `--rerun`, KSP reads all files, and the six names are there again. This is why the bug is hard to find. Your tests are green, because a test in memory always starts from zero. The build server is green, because it frequently does the same. Only a person with an old build folder sees it.

So do not clean the project and continue. If an output is correct after a clean build and wrong after an edit, its `Dependencies` are wrong.

Next action: break the list in the box below."""
L2 = ("A new file Mirror.kt in two builds. With aggregating = true, the processor reads six files, and the list has six names. With aggregating = false, the processor reads only Mirror.kt, and the list has one name.")
def newfile(good):
    def draw(s, x, y):
        s.card(x + 10, y, 120, 34, "Mirror.kt", "sky")
        if good:
            s.card(x + 190, y, 120, 34, "5 old files", "sky")
            s.line(x + 250, y + 38, x + 206, y + 62, "ln", True)
        else:
            s.rect(x + 190, y, 120, 34, "ghost"); s.text(x + 250, y + 22, "not read", "cap")
        s.line(x + 70, y + 38, x + 114, y + 62, "ln", True)
        s.card(x + 90, y + 68, 140, 34, "processor", "mint")
        s.line(x + 160, y + 106, x + 160, y + 124, "ln", True)
        s.card(x + 60, y + 130, 200, 48, "6 names" if good else "1 name", "lilac" if good else "acc", sub="MovingDayList")
    return draw
P2 = (("aggregating = true", newfile(True)), ("aggregating = false", newfile(False)))
FIG2 = figure("With `aggregating = false`, a new file makes a list of one",
              "The same new file, `Mirror.kt`, with the two values. Five classes were there before.",
              compare(L2, 182, *P2), compare(L2, 182, *P2, wide=False),
              "From `kspDirtySet.log` and the generated list of the source set `l07` on the test Mac.")

# ------------------------------------------------------------------ part 4
S3 = """`Dependencies(false)` with no file is worse: the list can disappear. `Dependencies.ALL_FILES` is always correct, and it makes each build a full one.

We ran the four choices on the test Mac. Each run started from a full build with four classes, and then had one change. The table shows the files that KSP gave to the processor, and the names in the list after that:

| Choice for the list | Edit `Lamp.kt` | New `Mirror.kt` | Edit `MovingDay.kt` | Delete `Plant.kt` |
|---|---|---|---|---|
| `true`, with files | 4 files, 4 names | 5 files, 5 names | 5 files, 4 names | 3 files, 3 names |
| `false`, with files | 4 files, 4 names | 1 file, **1 name** | 1 file, 4 names | 3 files, 3 names |
| `false`, no file | 1 file, 1 name | 1 file, 1 name | 1 file, no list | 0 files, no list |
| `ALL_FILES` | 6 files, 4 names | 7 files, 5 names | 6 files, 4 names | 5 files, 3 names |

Read the third line. `MovingDay.kt` has no annotation. After an edit of it, the processor finds no class, so it writes no list. The old list comes from no file, and KSP deletes it. The compiler then says:

```text
e: .../MovingDay.kt:14:31 Unresolved reference 'MovingDayList'.
```

The message names the file that uses the list. The cause is one argument in a different project, the processor.

Read the second line again. It is correct in three of four columns. So a short test with one edit does not find the bug. Always test with a new file too.

`ALL_FILES` is a good choice when you do not know what an output comes from. With it, a big project loses the advantage of incremental processing.

The javac side has some protection here. Its documentation says that Gradle compiles all source files again if an isolating processor does not name exactly one class. Not measured on the test Mac. Source: [the Gradle documentation](""" + GRADLE + """).

Next action: make the list disappear in the box below."""

# ------------------------------------------------------------------ part 5
S4 = """To give a processor a value from the build, use a processor option. It has a key and a text, and the processor reads it from `environment.options`.

The processor cannot guess the name of the list. One project wants `MovingDayList`, and another one `PackingList`. In a usual project, you write the option in the build file:

```kotlin solo
ksp {
    arg("movemate.listName", "MovingDayList")
}
```

In this lab, each lesson has a file for its options, `ksp.properties`. A line there does the same.

One option is necessary, and one has a default. Make the difference clear in the code:

""" + pair(cut(JM, "String listName =", "String pkg =") + "\n" + cut(JM, "if (listName == null)", "return false;") + "\n}",
           cut(MASTER, "val listName = options", "if (listName == null)") + "\n    logger.error(\"... needs the processor option $LIST_NAME ...\")      // and how to add it\n    return null\n}\n// ...\n" + cut(MASTER, "return ListOptions", "return ListOptions")) + """

An option has no line in your code, so `logger.error` gets no symbol here. The text must say where to repair it. We removed the option and built:

```text
e: [ksp] MasterListProcessor needs the processor option movemate.listName, the name of the list it generates. Add ksp { arg("movemate.listName", "MovingDayList") } to the build file.
e: [ksp] MovingDayJava.java:15: Unresolved reference 'MovingDayList'
```

Four more lines of the second kind follow. They come from the missing list. Repair the first error only.

All processors of the module get all options. So start each key with the name of your project, such as `movemate.`. A key with a typing error gives no message in KSP. javac gives a warning: `The following options were not recognized by any processor: '[movemate.listNmae]'`.

Next action: run the box below, and read the two errors."""
L4 = ("Four stages. The build file has the text MovingDayList. The KSP task passes it on. The processor reads environment.options. The generated file has the name MovingDayList.kt.")
F4 = [(("build file", "build file"), "arg(key, text)", "stone"), ("KSP task", "passes it on", "stone"), ("environment", "options[key]", "acc"), ("new file", "MovingDayList.kt", "lilac")]
FIG4 = figure("An option goes from the build file to the name of the generated file",
              "The way of the value `MovingDayList`.",
              flow(L4, F4), flow(L4, F4, wide=False),
              "From `kspL07Kotlin` on the test Mac. With the value `PackingList`, the new file was `PackingList.kt`.")

# ------------------------------------------------------------------ part 6
S5 = """Pass an option with `arg(key, value)`. Gradle then sees a new value, and it starts KSP again.

An option changes the output. So Gradle must know its value, as it knows the content of the source files. If not, Gradle finds no change, skips the task, and keeps the old output.

We tested three ways on the test Mac. Each time we built with the value `a` and then with the value `b`:

| How the build passes the option | The task after the change |
|---|---|
| `arg("movemate.extra", value)` | runs |
| `arg(provider)`, with a lambda | `UP-TO-DATE` |
| `arg(provider)`, with a class and `@get:Input` | runs |

The second line is the trap. `arg` also accepts a `CommandLineArgumentProvider`, an object that gives a list of texts. Here are the two ways to write one:

```kotlin solo
// a lambda: Gradle does not see the value
ksp { arg(CommandLineArgumentProvider { listOf("movemate.extra=$value") }) }

// a class: Gradle sees it
class Extra(@get:Input val value: String) : CommandLineArgumentProvider {
    override fun asArguments() = listOf("movemate.extra=$value")
}
```

Gradle cannot look into a lambda. Nothing tells it that the value is important. In the class, the annotation `@get:Input` tells it.

Use a provider only if the build knows the value late. A provider has one more limit. A value with a space stopped the task in our test.

A new value costs a full run. KSP cannot know which files an option changes, so all files are dirty. That is correct, and it is a good reason not to put the time of the build in an option.

How do you find an option that Gradle does not see? Change the value, build, and look at the word after the task name. If it is `UP-TO-DATE`, the option is not an input.

Next action: change the name of the list in the box below."""
L5 = ("The same new value in two ways. With arg(key, value), Gradle sees the value b, and the task runs. With a lambda, Gradle sees no value, and the task is UP-TO-DATE with the old output.")
def seen(good):
    def draw(s, x, y):
        s.card(x + 60, y, 200, 34, "new value: b", "sky")
        s.line(x + 160, y + 38, x + 160, y + 56, "ln", True)
        if good: s.card(x + 60, y + 62, 200, 34, "Gradle sees b", "stone")
        else:
            s.rect(x + 60, y + 62, 200, 34, "ghost"); s.text(x + 160, y + 84, "Gradle sees no value", "cap")
        s.line(x + 160, y + 100, x + 160, y + 118, "ln", True)
        s.card(x + 60, y + 124, 200, 48, "KSP runs" if good else "UP-TO-DATE", "mint" if good else "acc", sub="new output" if good else "old output")
    return draw
P5 = (("arg(key, value)", seen(True)), ("arg with a lambda", seen(False)))
FIG5 = figure("Gradle does not see a value in a lambda, so it keeps the old output",
              "The option changes from `a` to `b`, and then you build again.",
              compare(L5, 178, *P5), compare(L5, 178, *P5, wide=False),
              "From two builds of `kspL07Kotlin` for each way, on the test Mac with KSP 2.3.14 and Gradle 9.8.2.")

RUG = "package workbench.ksp.app.l07\n\nimport workbench.ksp.annotations.Inventory\n\n@Inventory\ndata class Rug(val size: String)"
AK8 = "labs/ksp/app/src/l08/kotlin/workbench/ksp/app/l08"
INC8 = INC.replace("L07", "L08")
L = {
 "id": "ksp-07", "format": 2,
 "title": "Incremental builds and processor options",
 "minutes": 75,
 "goal": "By the end, you can read in the log of KSP which files it reads again, and why. You can write the correct `Dependencies` for a card and for a list. You can also read an option of the build in your processor.",
 "before": [{"id": "ksp-02", "idea": "A processor writes one card for each `@Inventory` class, with `Dependencies(false, file)`."},
            {"id": "ksp-04", "idea": "KotlinPoet builds a file, and `writeTo` gives it to KSP."},
            {"id": "ksp-06", "idea": "KSP calls `process()` in rounds, and a processor writes each file one time."}],
 "warmup": {
  "q": "A processor writes one list of all `@Inventory` classes, with `Dependencies(aggregating = false, *filesOfTheClasses)`. The list has five classes. You add `Mirror.kt` with one more class, and you build again. What is in the list?",
  "options": ["All six classes", "Only `Mirror`", "The five old classes, until a clean build", "Nothing, because KSP stops with an error"],
  "answer": 1,
  "why": "No output comes from the new file, so KSP reads only `Mirror.kt` again. The processor sees one class, and it writes a list of one over the old list. The build was green on the test Mac. With `aggregating = true`, all six classes are in the list."
 },
 "sections": [
  {"h": "After an edit, KSP reads only the dirty files", "body": S0, "figure": FIG0,
   "refs": [{"title": "Incremental processing (KSP documentation)", "url": INCR, "kind": "docs"}],
   "try": {"title": "A new time is not an edit", "minutes": 5,
    "steps": ["From the `labs` folder, run the first command of the box. It is a full build, and it writes the logs.",
              "Run the `touch` command and then the last command. Read the word after `kspL08Kotlin`.",
              "Add a comment line to `labs/ksp/app/src/l08/kotlin/workbench/ksp/app/l08/Lamp.kt`, and run the last command again. Then open `ksp/app/build/kspCaches/l08/logs/kspDirtySet.log`.",
              "Remove the comment."],
    "code": bash(INC8 + " --rerun", "touch ksp/app/src/l08/kotlin/workbench/ksp/app/l08/Lamp.kt", INC8 + " --console=plain"),
    "expect": "After `touch`, the task is `UP-TO-DATE`. After the comment, it runs, and the log has one file below `Dirty:` and `Dirty / All: 25.00%`. Keep `--no-build-cache` in each command of this lesson. Without it, Gradle can take an old output from its cache. Then KSP does not run, and the folder with the logs is empty."}},
  {"h": "Write a list of all classes with `aggregating = true`", "body": S1, "figure": FIG1,
   "refs": [{"title": "Incremental processing (KSP documentation)", "url": INCR, "kind": "docs"}, {"title": "The Java plugin: incremental annotation processing (Gradle)", "url": GRADLE, "kind": "docs"}],
   "try": {"title": "Add a box to the list", "minutes": 5,
    "steps": [f"Run `{INC} --rerun`.",
              "Make the file `Rug.kt` of the box in `labs/ksp/app/src/l07/kotlin/workbench/ksp/app/l07`. Write how many files will be dirty.",
              "Run the command of step 1 with no `--rerun`. Then open `" + LOGS + "/kspDirtySet.log`.",
              "Open `kspSourceToOutputs.log`, and find the two outputs of `Rug.kt`. Keep `Rug.kt` for the next box."],
    "code": {"lang": "kotlin", "solo": True, "title": "Rug.kt", "src": RUG, "run": ""},
    "expect": "Five files are dirty: the files with `@Inventory`. `Dirty / All` is 71.43%. `MovingDay.kt` is not dirty. `Rug.kt` has the outputs `RugInventoryCard.kt` and `MovingDayList.kt`. The list is also below the name `<AnyChanges is a virtual file; DO NOT USE.>`. This is how KSP stores `aggregating = true`."}},
  {"h": "A wrong `Dependencies` makes a list of one", "body": S2, "figure": FIG2,
   "refs": [{"title": "Incremental processing (KSP documentation)", "url": INCR, "kind": "docs"}],
   "try": {"title": "Break the list", "minutes": 6,
    "steps": [f"Add the line `movemate.listDependencies=isolating` to `labs/ksp/app/src/l07/ksp.properties`. Run `{INC}`.",
              "Make `Mirror.kt` next to `Rug.kt`, with `@Inventory data class Mirror(val widthCm: Int)`. Run the command again.",
              "Run the program of the box. It has the same flags, because a different flag starts KSP from zero and repairs the list.",
              f"Run `{INC} --rerun`, and then the program again."],
    "code": {"lang": "kotlin", "title": "MovingDay.kt", "src": read(f"{AK}/MovingDay.kt"), "run": PROG("MovingDayKt"), "file": f"{AK}/MovingDay.kt",
             "alt": {"lang": "java", "title": "MovingDayJava.java", "src": read(f"{AJ}/MovingDayJava.java"), "run": PROG("MovingDayJava"), "file": f"{AJ}/MovingDayJava.java"}},
    "expect": "The build with `Mirror.kt` is green, with 12.50% dirty. The program prints `MovingDayList: [Mirror]` and fails with `MovingDayList has no card for Box`. After `--rerun`, it prints six names and four cards."}},
  {"h": "No file, or all files", "body": S3,
   "no_figure": "The part compares four choices with the same four properties. That is a table, and the table is in the text.",
   "refs": [{"title": "The Java plugin: incremental annotation processing (Gradle)", "url": GRADLE, "kind": "docs"}],
   "try": {"title": "Make the list disappear", "minutes": 5,
    "steps": [f"In `ksp.properties`, change `isolating` to `none`. Run `{INC}`.",
              "Add a comment line to `MovingDay.kt`. Run `" + INC.replace("kspL07", "compileL07") + "`.",
              "Change `none` to `all`, and run the command of step 1. Add one more comment, run it again, and read `Dirty / All`.",
              "Remove the line from `ksp.properties`, the comments, `Rug.kt` and `Mirror.kt`."],
    "expect": "With `none`, the compiler fails with `Unresolved reference 'MovingDayList'` at line 14 of `MovingDay.kt`. In `kspSourceToOutputs.log`, the list is below `<This is a virtual key for removed outputs; DO NOT USE>`. With `all`, the log says `Dirty / All: 100.00%` after one comment."}},
  {"h": "Give your processor an option", "body": S4, "figure": FIG4,
   "refs": [{"title": "ProcessingEnvironment (Java SE 25 API)", "url": PENV, "kind": "docs"}],
   "try": {"title": "The same classes with and without the option", "minutes": 4,
    "steps": [f"Run `{run('MasterListDemoKt')}`. Read the second half of the output.",
              f"Run the javac twin: `{run('MasterListDemoJava')}`. Find the message that KSP does not have.",
              f"In `labs/ksp/app/src/l07/ksp.properties`, change `MovingDayList` to `moving-day`. Run `{INC}`, read the first error, and change it back."],
    "code": demo("MasterListDemo"),
    "expect": "With the option, the demo prints the list for `Lamp` and `Plant`. With no option, it prints the error and `generated files: []`. javac has a warning about the wrong key `movemate.listNmae`. With `moving-day`, the first error is `movemate.listName must be a class name such as MovingDayList, but it is 'moving-day'`."}},
  {"h": "An option must be an input of the task", "body": S5, "figure": FIG5,
   "refs": [{"title": "KSP README", "url": README, "kind": "docs"}],
   "try": {"title": "Does Gradle see the new name?", "minutes": 4,
    "steps": [f"In `labs/ksp/app/src/l07/ksp.properties`, change `MovingDayList` to `PackingList` in the line of `movemate.listName`. Run `{INC} --console=plain`.",
              "Read the word after `kspL07Kotlin`. Then list the files of the box.",
              "Change the name back, and run the command again."],
    "code": bash("ls " + GENDIR),
    "expect": "The task runs: there is no word after its name. The folder has `PackingList.kt` and the four cards, and `MovingDayList.kt` is gone. The lab gives each line of `ksp.properties` to the same input of the task as `arg(key, value)`."}}
 ],
 "analogy": "The family lives in the new house now, and they pack one box again: the lamp gets a second bulb. The helper must write the card of the lamp again. He must also write the master list on the door of the fridge again. The other cards stay in their drawer.\n\nOn the back of each paper is a note: made from these boxes. A card says: made from the box of the lamp. The list says: made from each box in the house, also from a box that comes later. These notes are the `Dependencies`. The helper shows you only the boxes that the notes name. An option is different: it is the job sheet that the family gives to the helper on the first day.\n\nThe picture breaks in one place. A real helper adds one line to the list. KSP cannot do this. The processor writes the full list again, from the boxes that it sees.",
 "in_your_world": "Processors for dependency injection, for databases and for JSON all write the two kinds of output. A factory for one class comes from one file. A registry with all modules needs `aggregating = true`. If your build reads all files after each edit, look for an aggregating output that does not need it.\n\nThe sentence \"run a clean build first\" in a project document is a sign. Possibly a processor has wrong `Dependencies`. Turn on the log, add a new class in a new file, and compare the list of dirty files with the output.\n\nOptions are usual too. Room, Moshi and Dagger have their own keys. They use the same `ksp { arg(...) }` in the build file.",
 "mistake": "The usual mistake is to copy `Dependencies(aggregating = false, ...)` from the code of a card to the code of a list. The tests are green, and the first builds are correct, so nobody sees it.\n\nThe list breaks on the day when somebody adds a class in a new file and does not clean. To find the mistake, ask one question for each `writeTo`: can a file that does not exist yet change this output? If yes, write `aggregating = true`, and name the file of each class.",
 "compare": {
  "title": "One list from many classes, with javac and with KSP",
  "java": {"title": "MasterListDemoJava.java (javac)", "src": cut(JM, "@SupportedAnnotationTypes", "openWriter()) {") + "\n            // ... write the class with the names\n        }\n        written = true;\n        return false;\n    }\n}"},
  "kotlin": {"title": "MasterListProcessor.kt (KSP)", "src": cut(MASTER, "fun processList", "for (cls in classes) {").replace("fun processList", "fun processList") + "\n        inventoryCardFile(cls).writeTo(codeGenerator, Dependencies(aggregating = false, cls.containingFile!!))\n    }\n    // 4. Write: one master list for all of them (aggregating)\n    masterListFile(classes, listOptions).writeTo(codeGenerator, listDependencies(classes))\n    listWritten = true\n    return emptyList()\n}"},
  "note": "The two processors write one list, one time, and they name each class that it comes from.\n\n- In KSP, the category is an argument of each output. So one processor writes isolating cards and an aggregating list.\n- With javac, Gradle reads the category from a file in the jar, for the full processor.\n- javac warns about an option that no processor knows. KSP does not.\n\nThe Kotlin code here leaves out the switch of part 3, which is only for the test."
 },
 "worked": {
  "title": "The registry that loses its entries",
  "steps": [
   {"say": "A person adds a class with `@Registered`, and the generated `Registry` has only this one class. A clean build repairs it. Before you read on, say which argument is wrong.", "code": "", "lang": ""},
   {"say": "The output is correct from zero and wrong after an edit. So the cause is the `Dependencies`. Look at the log with the outputs. An aggregating output is below the name `AnyChanges`. Here it is not.",
    "code": "./gradlew :app:kspKotlin -Pksp.incremental.log=true --no-build-cache\ngrep -A3 AnyChanges app/build/kspCaches/main/logs/kspSourceToOutputs.log", "lang": "bash"},
   {"say": "Repair the line that writes the file. The list of files was correct, and the first argument was not.",
    "code": "val files = registered.mapNotNull { it.containingFile }.distinct()\nregistryFile(registered).writeTo(codeGenerator, Dependencies(aggregating = true, *files.toTypedArray()))", "lang": "kotlin",
    "alt_lang": "java", "alt_code": "filer.createSourceFile(\"movemate.Registry\", registered.toArray(new Element[0]));\n// META-INF/gradle/incremental.annotation.processors: movemate.RegistryProcessor,aggregating"},
   {"say": "Prove it in the same way as the bug came. Build one time, add a class in a new file, and build again with no clean. In the lab, the dirty files went from 1 to 6, and the list from 1 name to 6. Then remove the clean build from your document.", "code": "", "lang": ""}
  ]
 },
 "lab": {
  "title": "Write the master list and read its name",
  "minutes": 15,
  "files": ["labs/ksp/src/main/kotlin/workbench/ksp/l07/MasterListProcessor.kt", "labs/ksp/src/test/kotlin/workbench/ksp/l07/MasterListProcessorTest.kt"],
  "run": "./gradlew :ksp:test --tests 'workbench.ksp.l07.*'",
  "steps": [
   "Run the tests from the `labs` folder. All 5 fail. Read `processList` in `MasterListProcessor.kt`: it is ready, and it calls your three functions.",
   "Write `readListOptions`. The exact texts of the two errors are in the tests. Then 2 tests pass.",
   "Write `listDependencies`: aggregating, with the file of each class one time. Then 3 tests pass.",
   "Write `masterListFile`: an object with `names` and `cardFor`, in the order of the names. Run the tests until all 5 pass.",
   f"Run `{INC} -Pmine=l07`. Add `Rug.kt` as in part 2, run it again, and read `kspDirtySet.log`. Then delete `Rug.kt`."
  ],
  "hints": [
   "`classes.mapNotNull { it.containingFile }.distinct().toTypedArray()` gives each file one time. Put `*` before it in the call.",
   "For the branches, use `beginControlFlow(\"return when (thing)\")`, and one `addStatement(\"is %T -> thing.%M()\", ...)` for each class. `%M` writes the import of the function.",
   "For the `else` branch, write the text with `%L`. `%P` makes three quotes, and the test compares the full file."
  ],
  "done_when": "All 5 tests in `MasterListProcessorTest` pass, and the real build has five dirty files after you add `Rug.kt`."
 },
 "drill": {
  "title": "A registry from memory",
  "minutes": 5,
  "prompt": "Close this page. A processor writes one `Registry` with all `@Registered` classes. Write the line with its `Dependencies`. Then read a necessary option `movemate.registryName`, and an option `movemate.registryPackage` with the default `movemate`. Write the javac version too.",
  "answer": {"lang": "kotlin",
   "src": "val name = environment.options[\"movemate.registryName\"]\nif (name == null) {\n    logger.error(\"Add ksp { arg(\\\"movemate.registryName\\\", \\\"Registry\\\") } to the build file.\")\n    return emptyList()\n}\nval pkg = environment.options[\"movemate.registryPackage\"] ?: \"movemate\"\n\nval files = registered.mapNotNull { it.containingFile }.distinct()\nregistryFile(registered, name, pkg)\n    .writeTo(codeGenerator, Dependencies(aggregating = true, *files.toTypedArray()))",
   "alt": {"lang": "java", "src": "String name = processingEnv.getOptions().get(\"movemate.registryName\");\nif (name == null) {\n    processingEnv.getMessager().printMessage(Diagnostic.Kind.ERROR, \"Add -Amovemate.registryName=Registry.\");\n    return false;\n}\nString pkg = processingEnv.getOptions().getOrDefault(\"movemate.registryPackage\", \"movemate\");\n\nprocessingEnv.getFiler().createSourceFile(pkg + \".\" + name, registered.toArray(new Element[0]));\n// and the line \"movemate.RegistryProcessor,aggregating\" in the file for Gradle"}}
 },
 "recap": [
  "Gradle starts KSP only if the content of an input changed. KSP then gives your processor only the dirty files.",
  "A card comes from one file: `aggregating = false`. A list comes from all files: `aggregating = true`.",
  "With `false` for a list, a new file gives a list of one, and the build is green.",
  "With no file, KSP can delete the output. With `ALL_FILES`, each build is a full build.",
  "A processor reads an option from `environment.options`. For a necessary one, write an error that says how to add it.",
  "Pass the option with `arg(key, value)`. Gradle does not see a value in a lambda."
 ],
 "quiz": [
  {"q": "The `Dependencies` of the lab are correct. You add a comment to `Plant.kt`. Which files does the processor read?",
   "options": ["Only `Plant.kt`", "The four files with `@Inventory`", "All files of the source set", "None, because a comment is not code"], "answer": 1,
   "why": "The edit makes the aggregating list dirty. The dirty list makes each of its files dirty. `MovingDay.kt` gives no output, so it stays clean. KSP compares the content of files, so a comment is an edit."},
  {"q": "A generated index is correct after a clean build. After some edits, classes are missing, and the build is green. What do you check first?",
   "options": ["The memory of Gradle", "The version of KSP", "The `Dependencies` of the index", "The order of the processors"], "answer": 2,
   "why": "Correct from zero and wrong after an edit is the sign of a wrong `Dependencies`. KSP did not show the old files to the processor, because the output did not ask for them."},
  {"q": "Which test finds a list that is written with `aggregating = false`?",
   "options": ["Build, add a class in a new file, and build again", "Build two times with no change", "Compile the classes in memory, in a unit test", "Build, change one class of the list, and build again"], "answer": 0,
   "why": "In our table, the wrong list was correct after an edit of a class, and after a delete. Only the new file showed the bug. A test in memory starts from zero each time, so it never shows it."},
  {"q": "A build passes the list name with a lambda: `arg(CommandLineArgumentProvider { ... })`. You change the name, and the task is `UP-TO-DATE`. Why?",
   "options": ["KSP reads options only in a clean build", "The new name has a space", "The processor keeps the old name in a field", "The lambda does not tell Gradle that the value is an input"], "answer": 3,
   "why": "Gradle compares the inputs of the task, and it cannot see the value in a lambda. `arg(key, value)` is an input. A class with `@get:Input` works too. We tested all three."},
  {"q": "A processor writes `MovingDayList.kt` in each call of `process()`. Round 1 also writes four cards. What occurs in round 2?",
   "options": ["KSP keeps the first list and continues", "`FileAlreadyExistsException`, and the build fails", "The second list replaces the first one", "There is no round 2, because the list is complete"], "answer": 1,
   "why": "Round 1 wrote files, so there is a round 2. KSP does not accept the same file two times in one build. The processor of the lab has the field `listWritten` for this reason.",
   "from": "ksp-06"}
 ],
 "flashcards": [
  {"front": "What is a dirty file?", "back": "A source file that KSP gives to the processors again in this build."},
  {"front": "When do you write `aggregating = true`?", "back": "When a file that does not exist yet can change the output. Example: a list of all classes."},
  {"front": "A list has `aggregating = false`. You add a class in a new file. What is in the list?", "back": "Only the new class. The build is green."},
  {"front": "What occurs to an output with `Dependencies(false)` and no file?", "back": "KSP can delete it in a later build, when the processor does not write it again."},
  {"front": "How do you see which files KSP read again?", "back": "Build with `-Pksp.incremental.log=true`, and open `kspDirtySet.log` below `build/kspCaches`."},
  {"front": "How does a processor read an option?", "back": "`environment.options[key]` in KSP, and `processingEnv.getOptions().get(key)` in javac."},
  {"front": "Which way to pass an option does Gradle not see?", "back": "A `CommandLineArgumentProvider` that is a lambda. Use `arg(key, value)`."}
 ],
 "terms": [
  {"term": "Incremental build", "plain": "A build that does again only the work that an edit can change."},
  {"term": "Task input", "plain": "A file or a value that a Gradle task uses. If no input changed, Gradle skips the task."},
  {"term": "Dirty file", "plain": "A source file that KSP gives to the processors again."},
  {"term": "Dependencies", "plain": "The argument that tells KSP which files an output comes from."},
  {"term": "Isolating output", "plain": "An output that comes only from the files that you name, such as a card."},
  {"term": "Aggregating output", "plain": "An output that each file can change, also a new one, such as a list of all classes."},
  {"term": "Processor option", "plain": "A key with a text that the build gives to each processor."}
 ],
 "explain_back": {
  "prompt": "A person on your team says: \"The generated list is sometimes too short. After a clean build it is correct, so we always clean.\" Explain the cause, and say what you change.",
  "answer": "After an edit, KSP gives the processor only the dirty files. It finds them with the Dependencies of each output. Our list says that it comes from its old files, and it does not say that a new file can change it. So after a new file, the processor sees one class, and it writes a list of one over the old list. A clean build reads all files, so it hides the bug and costs time. We write the list with aggregating = true and the file of each class. To prove it, we add a class in a new file, build with no clean, and read the log and the list."
 },
 "deeper": {
  "minutes": 5,
  "body": "KSP does not use only your `Dependencies`. It also stores each name that a processor looked up. `kspLookupGraph.log` has these names:\n\n```text\nLamp.kt -> workbench.ksp.annotations.Inventory\nLamp.kt -> workbench.ksp.app.l07.String\n```\n\nThe second line looks wrong. But a class with the name `String` in the package of `Lamp` has priority over the one of Kotlin. If somebody adds such a class, the answer for `Lamp.kt` changes. So KSP stores the question too.\n\nA type that your processor resolves and does not use has a cost, because it adds names to this list. The documentation calls this resolution tracing.\n\nThe build cache of Gradle is a trap for tests like the ones here. When you undo an edit, Gradle can take the old output from its cache: `FROM-CACHE`. KSP does not run, and its logs and its own copy are gone. The next build then reads all files. On the test Mac, this made 100% from 66.67%. So use `--no-build-cache` when you want to read the logs.\n\nTo turn incremental processing off, use `-Pksp.incremental=false`. It is good for one test: if the problem goes away, look at the `Dependencies`."
 },
 "sources": [
  {"title": "Incremental processing (KSP documentation)", "url": INCR},
  {"title": "The Java plugin: incremental annotation processing (Gradle)", "url": GRADLE},
  {"title": "KSP README", "url": README},
  {"title": "ProcessingEnvironment (Java SE 25 API)", "url": PENV}
 ]
}

# the stage: the lesson in steps, at the top of the page (brief/gen/ksp07_stage.py)
from ksp07_stage import STAGE
L["stage"] = STAGE
save(L, 6)
