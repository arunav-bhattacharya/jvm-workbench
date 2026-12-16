"""Lesson ksp-09, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/ksp-09.py

Each output in this lesson comes from a run of a lab demo or of the real build in labs/ksp/app on the test Mac
(Apple M2 Max, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21, KSP 2.3.14, Gradle 9.8.2). The runs, the sources and the
choice of each figure are in brief/retrofit/ksp-09.md.
"""
import json, pathlib, re, sys, textwrap
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, compare, figure, flow, sequence, tw

UNIT = "l09"
LAB = "labs/ksp/src"
DJ, DK = f"{LAB}/demo/java/workbench/ksp/{UNIT}/demo", f"{LAB}/demo/kotlin/workbench/ksp/{UNIT}/demo"
SOL = f"{LAB}/solution/kotlin/workbench/ksp/{UNIT}"
APP = f"labs/ksp/app/src/{UNIT}"
AK, AJ = f"{APP}/kotlin/workbench/ksp/app/{UNIT}", f"{APP}/java/workbench/ksp/app/{UNIT}"
read = lambda p: (ROOT / p).read_text()
run = lambda cls: f"./gradlew -q :ksp:demo -Pmain=workbench.ksp.{UNIT}.demo.{cls} --offline"
KSP = "./gradlew :ksp:app:kspL09Kotlin --offline"
APPRUN = lambda m: f"./gradlew -q :ksp:app:demo -Pmain=workbench.ksp.app.l09.{m} --offline"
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

PORT = f"{SOL}/PackingSlipProcessor.kt"
JP = f"{LAB}/main/java/workbench/ksp/{UNIT}/JavacPackingSlipProcessor.java"
RJ = f"{DJ}/RepackDemoJava.java"
KAPT = "https://kotlinlang.org/docs/ksp-kapt-migration.html"
ANDROID = "https://developer.android.com/build/migrate-to-ksp"
KMP = "https://kotlinlang.org/docs/ksp-multiplatform.html"
KSP2 = "https://github.com/google/ksp/blob/main/docs/ksp2.md"
WHY = "https://kotlinlang.org/docs/ksp-why-ksp.html"
KOIN = "https://insert-koin.io/docs/setup/annotations-ksp"
ARROW = "https://arrow-kt.io/learn/quickstart/setup/"
OPTICS = "https://arrow-kt.io/learn/immutable-data/intro/"
ROOM = "https://developer.android.com/jetpack/androidx/releases/room3"

# ------------------------------------------------------------------ part 1
S0 = """Use reflection for work that runs a small number of times. Generate code for work that runs very frequently, or when an error must stop the build.

With **reflection**, a program looks at its own classes while it runs. It finds the fields, and it reads their values. No processor is necessary:

""" + pair("for (Field field : thing.getClass().getDeclaredFields()) {\n    field.setAccessible(true);\n    pairs.add(field.getName() + \"=\" + field.get(thing));\n}",
           "val fields = type.declaredFields.filter { !Modifier.isStatic(it.modifiers) && !it.isSynthetic }\nfields.joinToString(\", \") { field ->\n    field.isAccessible = true\n    \"${field.name}=${field.get(thing)}\"\n}") + """

What does this cost? The demo makes the same four cards in three ways: with generated code, with reflection, and with reflection that stores the fields of each class. First it checks that the cards are the same. Then it makes one million cards in each way.

One run gave 47, 288 and 211 nanoseconds for each card. A nanosecond is one billionth of a second. In six runs, reflection took 3 to 7 times as long as the generated code. The test Mac had much other work, so your numbers will be different.

The factor looks large, and the time is small. One card costs less than a millionth of a second. If a page shows 100 cards, nobody sees the difference.

The first card costs more than all others. In the same runs, the first generated card took 9 to 30 ms, and the JVM loaded 74 classes for it. Then the first reflection card took 35 to 79 ms, with 124 more classes.

Generated code has one more advantage, and it is more important than speed. An error stops the build, and the user of your program never sees it. With reflection, an error comes when that line runs.

Reflection has one advantage too: it works with classes that the build did not know, such as a plugin that somebody adds later.

Next action: run the box below, and compare the last number of each line."""
L0 = ("Nanoseconds for one card, in one run. Generated code 47, reflection with stored fields 211, reflection 288.")
R0 = [("generated", 47, "47 ns", "mint"), ("stored fields", 211, "211 ns", "sky"), ("reflection", 288, "288 ns", "lilac")]
FIG0 = figure("A card with reflection takes six times as long, and it is still fast",
              "The time for one card, after many cards. A short bar is better.",
              bars(R0, 288, L0, 2), bars(R0, 288, L0, 2, wide=False),
              "One run of `CardTiming` on the test Mac (Apple M2 Max, OpenJDK 25.0.5), with other programs at work. In six runs: 3 to 7 times.")

# ------------------------------------------------------------------ part 2
S1 = """If the job must change a class that you wrote, use a compiler plugin. A processor only adds new files.

You want to write `lamp.inventoryCard()` in Java, so the function must be in the class `Lamp`. A processor cannot open `Lamp`. Can it write `Lamp` again, with the function inside? The demo does this. KSP accepts the file. Then the Kotlin compiler sees two classes with one name:

```text
=== repack Lamp itself: COMPILATION_ERROR
e: LampExtra.kt:3:12 Redeclaration:
data class Lamp : Any
e: Lamp.kt:6:12 Redeclaration:
data class Lamp : Any
```

javac stops it earlier. It does not create the file: `FilerException: Attempt to recreate a file for type movemate.Lamp`.

The correct way is new code next to the class:

""" + pair(cut(RJ, "public final class LampCards", 'lamp.shade();') + "\n    }\n}",
           'fun Lamp.inventoryCard(): String =\n    "Lamp: name=$name, bulbs=$bulbs, shade=$shade"') + """

In Kotlin, the extension function looks like a member. In Java, you write `LampExtraKt.inventoryCard(desk)`. For many jobs this is sufficient: a builder, a list, a mapper.

Some jobs must be in the class itself. A compiler plugin is a jar that the Kotlin compiler loads, and it can change the class files of your code:

- all-open removes `final` from a class.
- no-arg adds a constructor with no parameters.
- kotlinx.serialization adds a serializer to each class with `@Serializable`.

Some libraries moved for this reason. Arrow Optics wants functions on the companion object of a class. KSP cannot add a companion, so each user had to write an empty one ([source](""" + OPTICS + """)). Now Arrow recommends its compiler plugin ([source](""" + ARROW + """)). Koin says that its KSP processor is deprecated, and it has a plugin too ([source](""" + KOIN + """)). We read these pages in December 2026.

A plugin costs trust. The class that you read is not the class that runs.

Next action: run the box below, and read the two errors."""
L1 = ("Two ways to give Lamp a card. On the left, the processor writes Lamp again, and the compiler stops with Redeclaration. On the right, the processor writes a function next to Lamp, and the code compiles.")
def lamps(again):
    def draw(s, x, y):
        s.card(x + 8, y, 140, 48, "Lamp", "sky", sub="your file")
        s.card(x + 172, y, 140, 48, "Lamp" if again else "a function", "acc" if again else "mint", sub="new file")
        s.line(x + 78, y + 52, x + 112, y + 80, "ln", True); s.line(x + 242, y + 52, x + 208, y + 80, "ln", True)
        s.card(x + 40, y + 86, 240, 48, "Redeclaration" if again else "it compiles", "peach" if again else "stone", sub="the build fails" if again else "lamp.inventoryCard()")
    return draw
P1 = (("write Lamp again", lamps(True)), ("write next to it", lamps(False)))
FIG1 = figure("A second `Lamp` stops the build, and a new function next to it does not",
              "Two processors want to give `Lamp` a card.",
              compare(L1, 140, *P1), compare(L1, 140, *P1, wide=False),
              "From `RepackDemo` on the test Mac, with Kotlin 2.4.20 in kctfork.")

# ------------------------------------------------------------------ part 3
S2 = """Use kapt only for a processor that has no KSP version. kapt lets a javac processor read Kotlin classes, and its way is slow.

A javac processor can read only Java. So **kapt** writes a Java copy of each Kotlin class first. This copy is a stub. It has the declarations, and it has no real code. The demo starts the javac processor of this lesson with kapt, and prints the stub of `Lamp`:

```java
public final class Lamp {
    @org.jetbrains.annotations.NotNull()
    private final java.lang.String name = null;
    private final int bulbs = 0;
    // ...
    public final java.lang.String label() {
        return null;
    }
}
```

```kotlin
class Lamp(val name: String, val bulbs: Int = 1, val shade: String?) {
    fun label() = "lamp, " + name
}
```

Compare the two. The text of `label` is gone, and the method returns `null`. The default value of `bulbs` is gone too. The `?` of `shade` is now an annotation. The processor has sufficient information for its work, and the result was correct: `Lamp [living room]: name, bulbs, shade`.

Look at the list of stubs too: `[Ladder.java, Lamp.java, NonExistentClass.java]`. `Ladder` has no annotation, and it got a stub. kapt does this for each class of the module, and this is the cost.

So the number of your processors is not important. If one processor in the module uses kapt, the stubs are still there. The gain comes when you remove the last one ([source](""" + ANDROID + """)). The same page says that KSP is up to 2 times as fast as kapt. We did not measure this.

Some processors have no KSP version. An example is Data Binding of Android, and its KSP version is not planned. For these, keep kapt. Put them into a small module if you can.

Next action: run the box below, and find the class with no annotation."""
L2 = ("Four stages with kapt. Your Kotlin classes, then a Java stub of each class, then the javac processor, then the output. With KSP there is no stub.")
F2 = [("Kotlin", "each class", "sky"), ("stubs", "Java copies", "acc"), ("processor", "reads only Java", "mint"), ("output", "packing slip", "lilac")]
FIG2 = figure("kapt writes a Java copy of each class before the processor starts",
              "The way from your classes to the output with kapt. KSP does not have the second stage.",
              flow(L2, F2), flow(L2, F2, wide=False),
              "From `StubDemo` on the test Mac, with the kapt of Kotlin 2.4.20 in kctfork.")

# ------------------------------------------------------------------ part 4
S3 = """To move a library from kapt to KSP, change its line in the build file. To move your own processor, replace each call of javac with the call of KSP.

For a library, look first if it has a KSP version. For most libraries, this change is enough ([source](""" + KAPT + """)):

```kotlin solo
plugins { id("com.google.devtools.ksp") version "2.3.14" }
dependencies {
    // before: kapt("com.google.dagger:dagger-compiler:2.60.1")
    ksp("com.google.dagger:dagger-compiler:2.60.1")
}
ksp { arg("movemate.household", "Okafor") }     // before: kapt { arguments { arg(...) } }
```

kapt and KSP can work side by side. So you can move one library at a time, and remove kapt at the end. We did not run this build. The lab does not have these libraries.

Your own processor needs a port. The four moves stay, and each line has a partner:

| Move | javac | KSP |
|---|---|---|
| Find | `roundEnv.getElementsAnnotatedWith(...)` | `resolver.getSymbolsWithAnnotation(...)` |
| Check | `element.getKind()` | `symbol.classKind` |
| Report | `messager.printMessage(ERROR, text, element)` | `logger.error(text, symbol)` |
| Read | `type.getAnnotation(Room.class).name()` | `cls.annotations`, then `arguments` |
| Write | `filer.createResource(...)` | `codeGenerator.createNewFile(...)` |

Three things are different:

- In javac, a processor can return `true` to keep an annotation for itself. KSP has nothing like this.
- The category for incremental builds is now the `Dependencies` of each output.
- Kotlin has a kind of class that javac never sees, the `object`. Your port must have an answer for it.

How do you know that the port is correct? Compare the two outputs. The demo runs the KSP port on four Kotlin classes, and compares with the file that javac wrote for four Java classes: `the same, byte for byte: true`.

Next action: run the box below, with the KSP port and with the javac processor."""

# ------------------------------------------------------------------ part 5
S4 = """In a project for more than one platform, give the processor to each target. KSP runs one time for each.

With Kotlin Multiplatform, one project makes programs for different platforms: the JVM, JavaScript, iOS. Each platform is a target, and each one has its own compile. KSP works before a compile, so each target needs its own KSP task.

In the build file, the name of the configuration has the name of the target:

```kotlin solo
kotlin {
    jvm()
    js { browser() }
}
dependencies {
    add("kspJvm", project(":processor"))      // for the JVM
    add("kspJs", project(":processor"))       // for JavaScript
}
```

Do not use `ksp(...)` here, as in a project for one platform. We made a small multiplatform project with this line, and the build stopped:

```text
The 'ksp' configuration is deprecated in Kotlin Multiplatform projects. Please use target-specific configurations like 'kspJvm' instead.
```

With `add("kspJvm", ...)`, the project had the task `kspKotlinJvm`. We tested only the JVM target. The rest of this part comes from [the documentation](""" + KMP + """).

Why is there no line for all targets? A processor for each target costs time, and not each target needs it. The documentation gives this reason.

For you, the result is simple. If a generated class is missing on one platform only, look for its line in the build file first.

This is also a reason why some libraries moved to a compiler plugin. A plugin is part of each compile, so it needs no line for each target.

This part has no box, because the lab has no multiplatform project.

Next action: if you have a multiplatform project, count its targets and its `ksp` lines. The two numbers must agree with your plan."""
L4 = ("Two targets and two KSP tasks. The shared code goes to the KSP task for the JVM, and to the KSP task for JavaScript. Each one writes its own output.")
def targets(wide):
    if wide:
        s = Svg(700, 130, L4)
        s.card(10, 41, 160, 48, "shared code", "sky", sub="Lamp.kt")
        for i, (cfg, out, hue) in enumerate((("kspJvm", "cards for JVM", "acc"), ("kspJs", "cards for JS", "mint"))):
            y = 8 + i * 66
            s.line(170, 65, 254, y + 24, "ln", True); s.card(260, y, 170, 48, cfg, hue, sub="one KSP task")
            s.line(434, y + 24, 494, y + 24, "ln", True); s.card(500, y, 190, 48, out, "lilac")
        return s.svg()
    s = Svg(340, 210, L4)
    s.card(90, 6, 160, 46, "shared code", "sky", sub="Lamp.kt")
    for i, (cfg, out, hue) in enumerate((("kspJvm", "cards for JVM", "acc"), ("kspJs", "cards for JS", "mint"))):
        x = 10 + i * 170
        s.line(130 + i * 80, 56, x + 75, 80, "ln", True); s.card(x, 86, 150, 48, cfg, hue, sub="one KSP task")
        s.line(x + 75, 138, x + 75, 156, "ln", True); s.card(x, 162, 150, 38, out, "lilac")
    return s.svg()
FIG4 = figure("Each target has its own KSP task and its own line",
              "One shared class in a project with two targets.",
              targets(True), targets(False),
              "From the KSP documentation. We ran only the target for the JVM.")

# ------------------------------------------------------------------ part 6
S5 = """Choose the tool with three questions, in this order. Stop at the first yes.

1. Must the job change a class that you wrote? Then use a compiler plugin.
2. Does the work run a small number of times, on a small number of classes? Then use reflection.
3. Is there a KSP processor for the job, or can you write one? Then use KSP.

If all three answers are no, the job has only a javac processor. Use kapt for it.

Why is the plugin first? The answer is not a question of taste. The other tools cannot do it. Reflection and KSP cannot make a final class open.

Why is reflection before KSP? A processor is not free. You write and test it, your build has one more step, and the next person must learn it. For a menu with 12 entries that the program reads one time, this is too much.

Question 2 has two exceptions. Go to question 3 if an error must stop the build. Go to it also if the program becomes a native executable. Such a program needs extra setup for each class that it reads with reflection.

Here is one example. A program must save each box as JSON, and read it again, thousands of times each day. Question 1: a serializer in the class is a change of the class. So kotlinx.serialization is a good answer, and it is a compiler plugin. Other libraries write a new class next to yours, and then the answer is KSP. The two are correct, and the form of the library decides.

Do not choose by speed alone. Speed is in none of the three questions, because the job decides before the clock.

Next action: take the four jobs in the box below, and write one tool for each."""
L5 = ("Three questions in order. Change your class: yes, compiler plugin. Runs a few times: yes, reflection. KSP version possible: yes, KSP. If all answers are no: kapt.")
Q5 = [("change your class?", "compiler plugin", "lilac"), ("small, rare work?", "reflection", "sky"), ("a KSP version?", "KSP", "acc")]
def choose(wide):
    W, qx, qw, ax, aw = (700, 105, 220, 425, 170) if wide else (340, 6, 168, 206, 128)
    s = Svg(W, 262, L5)
    for i, (q, a, hue) in enumerate(Q5):
        y = 8 + i * 66
        s.card(qx, y, qw, 40, q, "stone", cls="lbl" if wide else "lbl sm"); s.line(qx + qw + 2, y + 20, ax - 6, y + 20, "ln", True)
        if wide: s.text((qx + qw + ax) / 2, y + 13 + 0, "yes", "cap sm", "middle")
        s.card(ax, y, aw, 40, a, hue, cls="lbl" if wide else "lbl sm")
        s.line(qx + qw / 2, y + 43, qx + qw / 2, y + 60, "ln", True); s.text(qx + qw / 2 + 12, y + 57, "no", "cap sm", "start")
    s.card(qx, 206, qw, 40, "kapt", "peach")
    return s.svg()
FIG5 = figure("Three questions choose the tool, and the job comes before the speed",
              "Start at the top. Each arrow to the right is a yes, and each arrow down is a no.",
              choose(True), choose(False),
              "A rule of this course, from the measurements and the sources of the five other parts.")

TIMING = {"lang": "kotlin", "title": "CardTiming.kt", "src": read(f"{AK}/CardTiming.kt"), "run": APPRUN("CardTimingKt"), "file": f"{AK}/CardTiming.kt",
          "alt": {"lang": "java", "title": "CardTimingJava.java", "src": read(f"{AJ}/CardTimingJava.java"), "run": APPRUN("CardTimingJava"), "file": f"{AJ}/CardTimingJava.java"}}
L = {
 "id": "ksp-09", "format": 2,
 "title": "Choosing the tool: KSP, reflection, kapt or a compiler plugin",
 "minutes": 65,
 "goal": "By the end, you can choose between reflection, KSP, kapt and a compiler plugin with three questions. You can say what each one cannot do. You can also port a javac processor to KSP, and prove that the output is the same.",
 "before": [{"id": "ksp-02", "idea": "A processor has four moves: find, check, read and write."},
            {"id": "ksp-07", "idea": "`Dependencies` tell KSP which files an output comes from."},
            {"id": "kt-06", "idea": "A compiler plugin such as all-open changes the class files of your code."}],
 "warmup": {
  "q": "Java code must be able to call `lamp.inventoryCard()`, with the function in the class `Lamp` itself. `Lamp` is your Kotlin class. Which tool can do this?",
  "options": ["A KSP processor that writes an extension function", "A KSP processor that writes `Lamp` again", "A compiler plugin", "kapt, because a javac processor can add methods"],
  "answer": 2,
  "why": "A function in the class is a change of the class, and only a compiler plugin can do that. A processor that writes `Lamp` again gives two classes with one name, and the build fails. An extension function is good in Kotlin, and Java sees a static method. A javac processor has the same limit as KSP."
 },
 "sections": [
  {"h": "Reflection or generated code", "body": S0, "figure": FIG0,
   "refs": [{"title": "Why KSP (KSP documentation)", "url": WHY, "kind": "docs"}],
   "try": {"title": "Measure the cards", "minutes": 5,
    "steps": [f"Run `{APPRUN('CardTimingKt')}` from the `labs` folder. Write the last number of each of the last three lines.",
              f"Run `{APPRUN('CardTimingKt')} -Pargs=reflection-first`. Look at the first two lines.",
              f"Run the Java twin: `{APPRUN('CardTimingJava')}`."],
    "code": TIMING,
    "expect": "Each run prints `all three ways agree on all 4 cards: true`. In the last three lines, the generated card has the smallest number. The numbers of nanoseconds change from run to run, and more so when other programs work. With `reflection-first`, the JVM loaded 164 classes for the first reflection card, and then 35 for the generated one."}},
  {"h": "A job that must change your class", "body": S1, "figure": FIG1,
   "refs": [{"title": "Arrow setup: the compiler plug-in and KSP", "url": ARROW, "kind": "docs"}, {"title": "Koin Annotations with KSP (Koin)", "url": KOIN, "kind": "docs"}],
   "try": {"title": "Write Lamp again", "minutes": 4,
    "steps": [f"Run `{run('RepackDemoKt')}`. Read the two errors: which files, and which lines?",
              "Open `labs/ksp/build/kctfork/demo/l09-repack/ksp/sources/kotlin/movemate/LampExtra.kt`. Write the line that Java code needs to call this function.",
              f"Run the javac twin: `{run('RepackDemoJava')}`. Find the moment when javac stops the second `Lamp`."],
    "code": demo("RepackDemo"),
    "expect": "The errors are in `LampExtra.kt:3:12` and in `Lamp.kt:6:12`. The second compile prints `Lamp: name=desk lamp, bulbs=1, shade=null`. Java code writes `LampExtraKt.inventoryCard(desk)`. With javac, `createSourceFile` throws a `FilerException`, so the second file never exists."}},
  {"h": "kapt: a bridge for javac processors", "body": S2, "figure": FIG2,
   "refs": [{"title": "Migrate from kapt to KSP (Android Developers)", "url": ANDROID, "kind": "docs"}],
   "try": {"title": "Read a stub", "minutes": 4,
    "steps": ["Run the demo of the box. It starts a second JVM, because kapt uses internal classes of javac.",
              "Find in the stub: the default value of `bulbs`, the text of `label`, and the `?` of `shade`.",
              "Open the folder `labs/ksp/build/kctfork/demo/l09-kapt/kapt/stubs/movemate`, and read `Ladder.java`."],
    "code": {"lang": "kotlin", "title": "StubDemo.kt", "src": read(f"{DK}/StubDemo.kt"), "run": run("StubDemoKt"), "file": f"{DK}/StubDemo.kt",
             "alt": {"lang": "java", "title": "JavacPackingSlipProcessor.java (the processor that kapt starts)", "src": read(JP), "run": run("PortDemoJava"), "file": JP}},
    "expect": "The default value and the text are gone. The `?` is now `@org.jetbrains.annotations.Nullable()`. `Ladder.java` exists, although `Ladder` has no annotation. The last line of the demo is `Lamp [living room]: name, bulbs, shade`."}},
  {"h": "Move a library or a processor to KSP", "body": S3,
   "no_figure": "The part compares the calls of javac and KSP for the same moves. That is a table, and the table is in the text.",
   "refs": [{"title": "Migrate from kapt to KSP (Kotlin documentation)", "url": KAPT, "kind": "docs"}],
   "try": {"title": "Compare the two outputs", "minutes": 4,
    "steps": [f"Run `{run('PortDemoKt')}`. It runs the KSP port, and compares with the stored file of javac.",
              f"Run `{run('PortDemoJava')}`. It runs the javac processor on the four Java classes now.",
              "In `PortDemo.kt`, change the order of `name` and `bulbs` in `Lamp`. Run the first command again, read the last line, and change it back."],
    "code": demo("PortDemo"),
    "expect": "The two demos print the same five lines, from `# Okafor packing slip. Generated, do not edit.` to `Plant [no room]: kind, potLitres, waterEveryDays`. The last lines are `the same, byte for byte: true` and `the same as the stored slip: true`. With the new order, the KSP slip has `Lamp [living room]: bulbs, name, shade`, and the last line says `false`."}},
  {"h": "Many platforms: one KSP task for each", "body": S4, "figure": FIG4,
   "refs": [{"title": "KSP with Kotlin Multiplatform (Kotlin documentation)", "url": KMP, "kind": "docs"}]},
  {"h": "Three questions choose the tool", "body": S5, "figure": FIG5,
   "try": {"title": "Four jobs, four tools", "minutes": 4,
    "steps": ["Write one tool for each job: (1) a debug screen prints the fields of any object. (2) A framework must make a subclass of your Kotlin class.",
              "Continue: (3) each class with `@Event` needs a converter class, and a missing field must stop the build. (4) A library has only a javac processor.",
              "Write the number of the question that decided each one. Then open the answer."],
    "expect": "(1) Reflection, question 2: rare work, and the classes are not known. (2) The compiler plugin all-open, question 1: the class must lose its `final`. (3) KSP, question 3: new code next to the class, with an error in the build. (4) kapt: all three answers are no."}}
 ],
 "analogy": "On the day of the move, each person has one job. The helper writes new cards from the labels on the boxes: this is KSP. He never opens a box.\n\nThe packer opens a box and changes what is in it: this is a compiler plugin. He can do more, and you must trust him more.\n\nA third person waits at the new house. She opens a box only when somebody asks what is in it: this is reflection. And one old helper reads only Java. For him, somebody must first copy each label into Java. This is kapt, and the copies are the stubs.\n\nThe picture breaks in one place. To open a box at the new house takes minutes. A card with reflection takes less than a millionth of a second.",
 "in_your_world": "Look at the build file of a Kotlin project and find each line with `kapt(`. For each one, look in the documentation of the library for a KSP version. Room 3.0 works only with KSP ([source](" + ROOM + ")). Dagger has a stable KSP version since 2.60.\n\nIf one line must stay, move it into a small module with the classes that need it. Then the other modules lose their stubs.\n\nIn a review, ask the three questions when somebody proposes a new processor. Frequently the answer is a function with reflection of 10 lines. When somebody proposes a compiler plugin of their own, ask question 1 two times: such a plugin must follow each new version of Kotlin.",
 "mistake": "The usual mistake is to choose by a number from a presentation: \"KSP is two times as fast\". This number compares KSP with kapt, at build time. It says nothing about reflection, which works while the program runs.\n\nThe second mistake is to move nine of ten processors from kapt to KSP, and to expect a fast build. The last one keeps the stubs of the full module. Count the `kapt` lines that stay, and not the ones that you moved.",
 "compare": {
  "title": "The packing slip, with javac and with KSP",
  "java": {"title": "JavacPackingSlipProcessor.java", "src": 'for (Element element : roundEnv.getElementsAnnotatedWith(Inventory.class)) {   // 1. Find\n    if (element.getKind() != ElementKind.CLASS) {                              // 2. Check\n        messager.printMessage(Diagnostic.Kind.ERROR, "...", element);\n        continue;\n    }\n    classes.add((TypeElement) element);\n}\n\n// 3. Read\nRoom room = type.getAnnotation(Room.class);\nfor (VariableElement field : ElementFilter.fieldsIn(type.getEnclosedElements())) { ... }\n\n// 4. Write\nprocessingEnv.getFiler().createResource(StandardLocation.CLASS_OUTPUT, "",\n        "META-INF/movemate/packing-slip.txt", classes.toArray(new Element[0]));'},
  "kotlin": {"title": "PackingSlipProcessor.kt", "src": 'val classes = resolver.getSymbolsWithAnnotation(Inventory::class.qualifiedName!!)   // 1. Find\n    .mapNotNull { checkKind(it, logger) }                                           // 2. Check\n    .toList()\n\n// 3. Read\nval room = cls.annotations.firstOrNull { it.shortName.asString() == "Room" }\n    ?.arguments?.firstOrNull { it.name?.asString() == "name" }?.value as String?\nval names = cls.primaryConstructor?.parameters.orEmpty()\n    .filter { it.isVal || it.isVar }.map { it.name!!.asString() }\n\n// 4. Write\ncodeGenerator.createNewFile(slipDependencies(classes), "META-INF/movemate", "packing-slip", "txt")'},
  "note": "The moves are the same, in the same order. So a port is a small job for each line, and not a new design.\n\n- javac gives you a real `Room` object from the annotation. KSP gives you the arguments, and you find the one with the name `name`.\n- javac reads the fields. The KSP port reads the parameters of the constructor, because a Kotlin class keeps its properties there.\n- In javac, the list of classes at the end is for the incremental build. In KSP, this is the `Dependencies`."
 },
 "worked": {
  "title": "The build that did not get faster",
  "steps": [
   {"say": "A team moved two of three processors from kapt to KSP. The build is as slow as before, and they want to go back. Before you read on, say which line of the build file explains it.",
    "code": "dependencies {\n    ksp(\"com.google.dagger:dagger-compiler:2.60.1\")\n    ksp(\"androidx.room3:room3-compiler:3.0.3\")\n    kapt(\"com.example:old-mapper:1.0\")\n}", "lang": "kotlin", "solo": True},
   {"say": "The last line. kapt writes the stubs of the module if one processor needs them. Now KSP works too, so the build has one more step and not one less.", "code": "", "lang": ""},
   {"say": "Ask the three questions for this mapper. It writes new classes, so question 1 is no. It works for each request, so question 2 is no. Is there a KSP version? The library has none, but the mapper is small. You can write one, or write the code by hand.",
    "code": "fun Box.toRow() = BoxRow(label = label, room = room, grams = weightGrams)", "lang": "kotlin",
    "alt_lang": "java", "alt_code": "static BoxRow toRow(Box box) {\n    return new BoxRow(box.getLabel(), box.getRoom(), box.getWeightGrams());\n}"},
   {"say": "With three mappers, the code by hand is the best answer. With 200 of them, port the processor. If neither is possible, move the classes of the mapper to their own module, and keep kapt only there.", "code": "", "lang": ""}
  ]
 },
 "lab": {
  "title": "Port a javac processor to KSP",
  "minutes": 15,
  "files": ["labs/ksp/src/main/kotlin/workbench/ksp/l09/PackingSlipProcessor.kt", "labs/ksp/src/main/java/workbench/ksp/l09/JavacPackingSlipProcessor.java", "labs/ksp/src/test/resources/workbench/ksp/l09/javac-packing-slip.txt"],
  "run": "./gradlew :ksp:test --tests 'workbench.ksp.l09.*'",
  "steps": [
   "Run the tests from the `labs` folder. All 5 fail. Then read `JavacPackingSlipProcessor.java`: you do not change it.",
   "In `PackingSlipProcessor.kt`, write `findInventory` and `checkKind`. The texts of the errors are in the tests. Then 2 tests pass.",
   "Write `slipLine`: the class, the room from `@Room`, and the names of the properties in order. Still 2 tests pass.",
   "Write `slipDependencies`, aggregating, with the file of each class. Run the tests until all 5 pass.",
   f"Run `{KSP} -Pmine=l09`, and then `{APPRUN('PackingSlipKt')} -Pmine=l09`. It prints your slip from a real build."
  ],
  "hints": [
   "`Inventory::class.qualifiedName!!` gives the full name. With the short name, `getSymbolsWithAnnotation` finds nothing.",
   "In `checkKind`, the words are: an interface, an enum, an annotation, an object. Give the symbol to `logger.error`.",
   "`slipLine` returns one line with no line end. `processSlip` adds it, and the first test compares each byte."
  ],
  "done_when": f"All 5 tests pass, and `{run('PortDemoKt')} -Pmine=l09` ends with `the same, byte for byte: true`."
 },
 "drill": {
  "title": "Five calls from memory",
  "minutes": 4,
  "prompt": "Close this page. Write the KSP call for each call of javac: (1) `getElementsAnnotatedWith`, (2) `printMessage(ERROR, text, element)`, (3) `getAnnotation(Room.class).name()`, (4) `getOptions().get(key)`, (5) `createResource(...)`. Which javac idea has no partner in KSP?",
  "answer": {"lang": "kotlin",
   "src": "resolver.getSymbolsWithAnnotation(\"workbench.ksp.annotations.Inventory\")   // 1\nlogger.error(text, symbol)                                                 // 2\ncls.annotations.first { it.shortName.asString() == \"Room\" }                // 3\n    .arguments.first { it.name?.asString() == \"name\" }.value as String\nenvironment.options[key]                                                   // 4\ncodeGenerator.createNewFile(Dependencies(true, *files),                    // 5\n    \"META-INF/movemate\", \"packing-slip\", \"txt\")\n// no partner: a processor that returns true to keep an annotation for itself",
   "alt": {"lang": "java", "src": "roundEnv.getElementsAnnotatedWith(Inventory.class);                 // 1\nmessager.printMessage(Diagnostic.Kind.ERROR, text, element);        // 2\ntype.getAnnotation(Room.class).name();                              // 3\nprocessingEnv.getOptions().get(key);                                // 4\nfiler.createResource(StandardLocation.CLASS_OUTPUT, \"\",\n        \"META-INF/movemate/packing-slip.txt\", elements);            // 5\nreturn true;   // no partner in KSP"}}
 },
 "recap": [
  "Reflection is slower for each card, and still fast. Use it for rare work on a small number of classes.",
  "A processor adds new files. Only a compiler plugin changes a class that you wrote.",
  "kapt writes a Java stub of each class in the module, and then starts a javac processor.",
  "For a library, change `kapt(...)` to `ksp(...)`. For your own processor, replace each call, and compare the outputs.",
  "In a multiplatform project, each target has its own line, such as `kspJvm`.",
  "Ask in order: change my class, rare work, KSP version. If all are no, use kapt."
 ],
 "quiz": [
  {"q": "A program reads the annotation `@MenuEntry` of 12 classes one time at the start, and it builds a menu. Which tool do you choose?",
   "options": ["KSP", "Reflection", "A compiler plugin", "kapt"], "answer": 1,
   "why": "The work is rare and small, so question 2 is yes. A processor needs a module, tests and a step in the build, and nobody sees a gain. The annotation must have the retention `RUNTIME`, so that the program can read it."},
  {"q": "A processor writes a second `data class Lamp` with one more function. What occurs?",
   "options": ["KSP refuses to write the file", "The new class replaces your class", "The compiler joins the two classes", "The Kotlin compiler reports `Redeclaration` in the two files"], "answer": 3,
   "why": "KSP does not check what is in a new file. The Kotlin compiler gets your `Lamp` and the new one, and it accepts only one. With javac, the `Filer` already stops the second file with a `FilerException`."},
  {"q": "You move two of three processors of a module from kapt to KSP. What occurs with the stubs?",
   "options": ["kapt still writes them for the full module", "KSP writes them now", "They are gone", "kapt writes them only for the classes of the third processor"], "answer": 0,
   "why": "In our demo, kapt wrote a stub also for a class with no annotation. It does not know which classes the processor needs. The gain comes when the last kapt line of the module is gone."},
  {"q": "In a multiplatform project, you write `ksp(project(\":processor\"))`. What does KSP 2.3.14 do?",
   "options": ["It runs for each target", "It runs only for the shared code", "The build fails, and the message names `kspJvm`", "It runs only for the JVM"], "answer": 2,
   "why": "We got this error in a small project: `Please use target-specific configurations like 'kspJvm' instead.` Each target has its own KSP task, so each one needs its own line."},
  {"q": "A framework must make a subclass of your Kotlin classes. They are `final`. Which tool helps?",
   "options": ["A KSP processor that writes the subclass", "Reflection at the start of the program", "The compiler plugin all-open", "kapt with a javac processor"], "answer": 2,
   "why": "The class must lose its `final`, so the class file changes. Only a compiler plugin can do this. A subclass that KSP writes does not compile either, because the class is still final.",
   "from": "kt-06"}
 ],
 "flashcards": [
  {"front": "What are the three questions, in order?", "back": "Must the job change my class? Is the work rare and small? Is a KSP version possible?"},
  {"front": "When is reflection the best tool?", "back": "For work that runs a small number of times, or for classes that the build does not know."},
  {"front": "What can a compiler plugin do that KSP cannot?", "back": "Change a class that you wrote: remove `final`, add a constructor, add a member."},
  {"front": "What is a stub?", "back": "A Java copy of a Kotlin class with no real code. kapt writes it for a javac processor."},
  {"front": "What does one kapt processor cost?", "back": "The stubs of all classes in its module."},
  {"front": "What is the KSP partner of `printMessage(ERROR, text, element)`?", "back": "`logger.error(text, symbol)`."},
  {"front": "How do you add a processor in a multiplatform project?", "back": "One line for each target: `add(\"kspJvm\", ...)`, `add(\"kspJs\", ...)`."}
 ],
 "terms": [
  {"term": "Reflection", "plain": "A program that looks at its own classes while it runs: their names, fields and methods."},
  {"term": "Compiler plugin", "plain": "A jar that the Kotlin compiler loads. It can change the class files of your code."},
  {"term": "kapt", "plain": "The tool of Kotlin that lets a javac processor read Kotlin classes."},
  {"term": "Stub", "plain": "A Java copy of the declarations of a class, with no real code."},
  {"term": "Port", "plain": "To write a program again for a different system, with the same result."},
  {"term": "Kotlin Multiplatform", "plain": "One Kotlin project that makes programs for more than one platform."},
  {"term": "Target", "plain": "One platform of a multiplatform project, such as the JVM or JavaScript."}
 ],
 "explain_back": {
  "prompt": "A person on your team says: \"KSP is two times as fast, so we use it in place of kapt and reflection.\" Explain where you agree, where you do not, and how you decide.",
  "answer": "The number compares KSP with kapt, at build time. So I agree with one half: for each kapt library with a KSP version, we change the line. The gain comes when the last kapt processor leaves the module, because one is sufficient for all the stubs. For reflection the number says nothing. Our cards took some hundred nanoseconds with reflection, so for a menu that we read one time, a processor is only more work. I use KSP when the work is frequent, or when an error must stop the build. And some jobs are not for KSP at all: if the class itself must change, we need a compiler plugin."
 },
 "deeper": {
  "minutes": 5,
  "body": "Old articles about KSP describe a different program. KSP 1 was a compiler plugin, and its version had the version of Kotlin in front, such as `2.2.10-2.0.2`. KSP 2 is a program of its own. It runs in the Gradle daemon ([source](" + KSP2 + ")), and since 2.3.0 its version does not depend on the one of Kotlin ([source](" + ANDROID + ")). The first KSP is gone. When we set `ksp.useKSP2=false`, the build stopped with `KSP1 is no longer available`.\n\nFor a big project, this has one effect. The memory of KSP is now the memory of the Gradle daemon. If it is too small, increase `org.gradle.jvmargs`.\n\nWhy does the first card cost so much more than the later ones? The JVM loads classes for it. The generated card also needs them, for the code that joins the text. On the test Mac, the way that came first loaded 74 classes for the generated card, or 164 for reflection. The way that came second found many of them loaded. So when you compare two ways, change the order and measure again.\n\nPlain Java reflection does not know Kotlin. It sees fields, and it does not see a `?` or a default value. The library `kotlin-reflect` can see them, and it is one more jar in your program."
 },
 "sources": [
  {"title": "Migrate from kapt to KSP (Kotlin documentation)", "url": KAPT},
  {"title": "Migrate from kapt to KSP (Android Developers)", "url": ANDROID},
  {"title": "KSP with Kotlin Multiplatform (Kotlin documentation)", "url": KMP},
  {"title": "Arrow Optics: introduction", "url": OPTICS},
  {"title": "Koin Annotations with KSP (Koin)", "url": KOIN}
 ]
}

# the stage: the lesson in steps, at the top of the page (brief/gen/ksp09_stage.py)
from ksp09_stage import STAGE
L["stage"] = STAGE
save(L, 5)
